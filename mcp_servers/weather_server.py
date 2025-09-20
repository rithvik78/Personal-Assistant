import asyncio
import json
from typing import Any
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
from weather_core import WeatherService


app = Server("weather-server")
weather_service = WeatherService()


@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_current_weather",
            description="Get current weather for a city",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"},
                    "units": {"type": "string", "enum": ["metric", "imperial", "kelvin"], "default": "metric"}
                },
                "required": ["city"]
            }
        ),
        types.Tool(
            name="get_weather_forecast",
            description="Get 5-day weather forecast for a city",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"},
                    "units": {"type": "string", "enum": ["metric", "imperial", "kelvin"], "default": "metric"}
                },
                "required": ["city"]
            }
        ),
        types.Tool(
            name="get_weather_by_coordinates",
            description="Get current weather by coordinates",
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {"type": "number", "description": "Latitude"},
                    "lon": {"type": "number", "description": "Longitude"},
                    "units": {"type": "string", "enum": ["metric", "imperial", "kelvin"], "default": "metric"}
                },
                "required": ["lat", "lon"]
            }
        )
    ]


@app.call_tool()
async def handle_call_tool(name: str, arguments: dict[str, Any]) -> list[types.TextContent]:
    try:
        if name == "get_current_weather":
            weather_data = weather_service.get_current_weather(
                city=arguments["city"],
                units=arguments.get("units", "metric")
            )
            formatted_weather = weather_service.format_weather_data(weather_data)
            return [types.TextContent(type="text", text=formatted_weather)]
        
        elif name == "get_weather_forecast":
            forecast_data = weather_service.get_weather_forecast(
                city=arguments["city"],
                units=arguments.get("units", "metric")
            )
            formatted_forecast = weather_service.format_forecast_data(forecast_data)
            return [types.TextContent(type="text", text=formatted_forecast)]
        
        elif name == "get_weather_by_coordinates":
            weather_data = weather_service.get_weather_by_coordinates(
                lat=arguments["lat"],
                lon=arguments["lon"],
                units=arguments.get("units", "metric")
            )
            formatted_weather = weather_service.format_weather_data(weather_data)
            return [types.TextContent(type="text", text=formatted_weather)]
        
        else:
            return [types.TextContent(type="text", text=f"Unknown tool: {name}")]
    
    except Exception as e:
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]


async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="weather-server",
                server_version="1.0.0",
                capabilities=app.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())