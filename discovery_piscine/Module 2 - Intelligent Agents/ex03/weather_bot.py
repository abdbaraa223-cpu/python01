import requests
import re


GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"


def find_location(question):
    patterns = [
        r"\bweather\s+(?:in|at|for)\s+(.+)",
        r"\btemperature\s+(?:in|at|for)\s+(.+)",
        r"\b(?:tell me|show me|give me).*?\b(?:weather|temperature)\s+(?:in|at|for)\s+(.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, question, re.IGNORECASE)
        if match:
            location = match.group(1).strip()
            location = re.sub(r"[?.!,]+$", "", location)
            location = re.sub(
                r"\b(?:please|right now|today|currently)\b",
                "",
                location,
                flags=re.IGNORECASE
            ).strip()

            if location:
                return location

    return None


def get_coordinates(location):
    response = requests.get(
        GEOCODING_API_URL,
        params={
            "name": location,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=10
    )
    response.raise_for_status()

    results = response.json().get("results")

    if not results:
        print(f"Sorry, I couldn't find {location}.")
        return None

    return results[0]


def get_weather(place):
    response = requests.get(
        WEATHER_API_URL,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": [
                "temperature_2m",
                "relative_humidity_2m",
                "cloud_cover",
                "wind_speed_10m"
            ]
        },
        timeout=10
    )
    response.raise_for_status()

    current = response.json().get("current")

    if not current:
        print("Sorry, weather information is unavailable.")
        return

    name = place.get("name", "this location")
    country = place.get("country", "")

    print(
        f"\nThe current weather in {name}, {country} is:"
    )
    print(
        f"- Temperature: {current['temperature_2m']} degrees (C)"
    )
    print(f"- Humidity: {current['relative_humidity_2m']}%")
    print(f"- Cloud cover: {current['cloud_cover']}%")
    print(f"- Wind: {current['wind_speed_10m']} km/h\n")


def main():
    print("Weather Bot")
    print("Ask me about the weather in any city.")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            question = input("Ask?: ").strip()

            if question.lower() in ("exit", "quit"):
                print("Goodbye!")
                break

            if not question:
                print("Please enter a question.\n")
                continue

            location = find_location(question)

            if not location:
                print(
                    "Sorry, I can only answer questions about "
                    "the weather in a specific location.\n"
                )
                continue

            place = get_coordinates(location)

            if place:
                get_weather(place)

        except requests.exceptions.Timeout:
            print("Error: The request timed out. Try again.\n")
        except requests.exceptions.ConnectionError:
            print("Error: Unable to connect to the weather service.\n")
        except requests.exceptions.HTTPError:
            print("Error: The weather service returned an error.\n")
        except (KeyError, ValueError, TypeError):
            print("Error: Invalid weather data received.\n")
        except requests.exceptions.RequestException:
            print("Error: Something went wrong. Try again.\n")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
