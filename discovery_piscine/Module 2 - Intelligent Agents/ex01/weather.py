import requests


WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"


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

    try:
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

        print("\nThe current weather for this location is:")
        print(f"- Temperature (C): {current['temperature_2m']}")
        print(f"- Humidity: {current['relative_humidity_2m']}%")
        print(f"- Cloud: {current['cloud_cover']}%")
        print(f"- Wind: {current['wind_speed_10m']} km/h")

    except requests.exceptions.Timeout:
        print("Error: The weather service took too long to respond.")
    except requests.exceptions.ConnectionError:
        print("Error: Unable to connect to the weather service.")
    except requests.exceptions.HTTPError:
        print("Error: The weather service returned an invalid response.")
    except (KeyError, ValueError, TypeError):
        print("Error: Invalid weather data received.")
    except requests.exceptions.RequestException:
        print("Error: Something went wrong while retrieving the weather.")


def main():
    try:
        latitude = float(input("Latitude?: "))
        longitude = float(input("Longitude?: "))

        if not -90 <= latitude <= 90:
            print("Error: Latitude must be between -90 and 90.")
            return

        if not -180 <= longitude <= 180:
            print("Error: Longitude must be between -180 and 180.")
            return

        get_weather(latitude, longitude)

    except ValueError:
        print("Error: Please enter valid numeric coordinates.")
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")


if __name__ == "__main__":
    main()
