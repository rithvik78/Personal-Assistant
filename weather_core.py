import requests
from typing import Dict, Optional
from config import OPENWEATHER_API_KEY


class WeatherService:
    def __init__(self):
        self.api_key = OPENWEATHER_API_KEY
        self.base_url = "http://api.openweathermap.org/data/2.5"
    
    def get_current_weather(self, city: str, units: str = "metric") -> Dict:
        url = f"{self.base_url}/weather"
        params = {
            "q": city,
            "appid": self.api_key,
            "units": units
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_weather_forecast(self, city: str, units: str = "metric") -> Dict:
        url = f"{self.base_url}/forecast"
        params = {
            "q": city,
            "appid": self.api_key,
            "units": units
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_weather_by_coordinates(self, lat: float, lon: float, units: str = "metric") -> Dict:
        url = f"{self.base_url}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": units
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    def format_weather_data(self, weather_data: Dict) -> str:
        main = weather_data["main"]
        weather = weather_data["weather"][0]
        wind = weather_data.get("wind", {})
        
        result = f"Weather in {weather_data['name']}, {weather_data['sys']['country']}:\n"
        result += f"Temperature: {main['temp']}°C (feels like {main['feels_like']}°C)\n"
        result += f"Condition: {weather['description'].title()}\n"
        result += f"Humidity: {main['humidity']}%\n"
        result += f"Pressure: {main['pressure']} hPa\n"
        
        if wind.get("speed"):
            result += f"Wind: {wind['speed']} m/s"
            if wind.get("deg"):
                result += f" at {wind['deg']}°"
            result += "\n"
        
        return result.strip()
    
    def format_forecast_data(self, forecast_data: Dict) -> str:
        city_name = forecast_data["city"]["name"]
        country = forecast_data["city"]["country"]
        
        result = f"5-Day Weather Forecast for {city_name}, {country}:\n\n"
        
        for item in forecast_data["list"][:5]:
            dt_txt = item["dt_txt"]
            main = item["main"]
            weather = item["weather"][0]
            
            result += f"{dt_txt}: {main['temp']}°C, {weather['description'].title()}\n"
        
        return result.strip()