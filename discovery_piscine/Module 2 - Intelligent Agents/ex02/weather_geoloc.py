import requests


GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"


def get_coordinates(location):
    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODING_API_URL,
        params=params,
        timeout=10
    )
    response.raise_for_status()

    data = response.json()
    results = data.get("results")

    if not results:
        print(f"Error: Location '{location}' was not found.")
        return None

    return results[0]


def get_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "cloud_cover",
            "wind_speed_10m"
        ]
    }

    response = requests.get(
        WEATHER_API_URL,
        params=params,
        timeout=10
    )
    response.raise_for_status()

    data = response.json()
    current = data.get("current")

    if not current:
        print("Error: Weather information is unavailable.")
        return

    print("\nThe current weather is:")
    print(f"- Temperature (C): {current['temperature_2m']}")
    print(f"- Humidity: {current['relative_humidity_2m']}%")
    print(f"- Cloud: {current['cloud_cover']}%")
    print(f"- Wind: {current['wind_speed_10m']} km/h")


def main():
    try:
        location = input("Location?: ").strip()

        if not location:
            print("Error: Location cannot be empty.")
            return

        place = get_coordinates(location)

        if place is None:
            return

        name = place.get("name", location)
        country = place.get("country", "")

        print(f"\nWeather information for {name}, {country}:")

        get_weather(place["latitude"], place["longitude"])

    except requests.exceptions.Timeout:
        print("Error: The weather service took too long to respond.")
    except requests.exceptions.ConnectionError:
        print("Error: Unable to connect to the weather service.")
    except requests.exceptions.HTTPError:
        print("Error: The weather service returned an invalid response.")
    except (KeyError, ValueError, TypeError):
        print("Error: Invalid data received from the weather service.")
    except requests.exceptions.RequestException:
        print("Error: Unable to retrieve weather information.")
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")


if __name__ == "__main__":
    main()
