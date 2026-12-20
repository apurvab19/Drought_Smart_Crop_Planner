import requests


def get_weather(latitude, longitude):
    """
    Fetch 7-day precipitation forecast and current soil moisture
    from Open-Meteo for the given coordinates.

    Returns a dict with keys: dates, precipitation, soil_moisture_pct
    Returns None if the API call fails.
    """
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "precipitation_sum",
        "hourly": "soil_moisture_0_to_1cm",
        "forecast_days": 7,
        "timezone": "auto",
    }

    try:
        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()

            dates = data["daily"]["time"]
            precipitation = data["daily"]["precipitation_sum"]

            # Use the first hourly reading as "current" soil moisture
            soil_moisture_raw = data["hourly"]["soil_moisture_0_to_1cm"][0]
            soil_moisture_pct = round(soil_moisture_raw * 100, 2) if soil_moisture_raw is not None else None

            return {
                "dates": dates,
                "precipitation": precipitation,
                "soil_moisture_pct": soil_moisture_pct,
            }

        return None

    except Exception:
        return None


# ── Standalone test (not executed on import) ────────────────────────────────
if __name__ == "__main__":
    weather = get_weather(18.5204, 73.8567)

    if weather:
        print("Precipitation Forecast:")
        for date, rain in zip(weather["dates"], weather["precipitation"]):
            print(date, "→", rain, "mm")

        print("\nCurrent Soil Moisture:")
        print(weather["soil_moisture_pct"], "%")
    else:
        print("Failed to fetch weather data.")
