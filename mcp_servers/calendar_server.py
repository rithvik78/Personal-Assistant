import asyncio
import json
from datetime import datetime
from typing import Any, Sequence
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
from calendar_core import Calendar


app = Server("calendar-server")
calendar = Calendar()


@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="create_event",
            description="Create a new calendar event",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                    "description": {"type": "string"}
                },
                "required": ["title", "start_time", "end_time"]
            }
        ),
        types.Tool(
            name="get_events",
            description="Get calendar events within a date range",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"}
                }
            }
        ),
        types.Tool(
            name="update_event",
            description="Update an existing calendar event",
            inputSchema={
                "type": "object",
                "properties": {
                    "event_id": {"type": "string"},
                    "title": {"type": "string"},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                    "description": {"type": "string"}
                },
                "required": ["event_id"]
            }
        ),
        types.Tool(
            name="delete_event",
            description="Delete a calendar event",
            inputSchema={
                "type": "object",
                "properties": {
                    "event_id": {"type": "string"}
                },
                "required": ["event_id"]
            }
        ),
        types.Tool(
            name="find_free_time",
            description="Find available time slots",
            inputSchema={
                "type": "object",
                "properties": {
                    "duration_minutes": {"type": "integer"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "working_hours_start": {"type": "integer"},
                    "working_hours_end": {"type": "integer"}
                },
                "required": ["duration_minutes", "start_date", "end_date"]
            }
        ),
        types.Tool(
            name="schedule_meeting",
            description="Schedule a meeting with participants",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "duration_minutes": {"type": "integer"},
                    "participants": {"type": "array", "items": {"type": "string"}},
                    "preferred_start": {"type": "string"},
                    "preferred_end": {"type": "string"}
                },
                "required": ["title", "duration_minutes", "participants", "preferred_start", "preferred_end"]
            }
        )
    ]


@app.call_tool()
async def handle_call_tool(name: str, arguments: dict[str, Any]) -> list[types.TextContent]:
    try:
        if name == "create_event":
            event_id = calendar.create_event(
                title=arguments["title"],
                start_time=datetime.fromisoformat(arguments["start_time"]),
                end_time=datetime.fromisoformat(arguments["end_time"]),
                description=arguments.get("description", "")
            )
            return [types.TextContent(type="text", text=f"Event created with ID: {event_id}")]
        
        elif name == "get_events":
            start_date = datetime.fromisoformat(arguments["start_date"]) if arguments.get("start_date") else None
            end_date = datetime.fromisoformat(arguments["end_date"]) if arguments.get("end_date") else None
            events = calendar.get_events(start_date, end_date)
            return [types.TextContent(type="text", text=json.dumps(events, indent=2))]
        
        elif name == "update_event":
            kwargs = {"event_id": arguments["event_id"]}
            if "title" in arguments:
                kwargs["title"] = arguments["title"]
            if "start_time" in arguments:
                kwargs["start_time"] = datetime.fromisoformat(arguments["start_time"])
            if "end_time" in arguments:
                kwargs["end_time"] = datetime.fromisoformat(arguments["end_time"])
            if "description" in arguments:
                kwargs["description"] = arguments["description"]
            
            success = calendar.update_event(**kwargs)
            return [types.TextContent(type="text", text=f"Event updated: {success}")]
        
        elif name == "delete_event":
            success = calendar.delete_event(arguments["event_id"])
            return [types.TextContent(type="text", text=f"Event deleted: {success}")]
        
        elif name == "find_free_time":
            working_hours = (
                arguments.get("working_hours_start", 9),
                arguments.get("working_hours_end", 17)
            )
            free_slots = calendar.find_free_time(
                duration_minutes=arguments["duration_minutes"],
                start_date=datetime.fromisoformat(arguments["start_date"]),
                end_date=datetime.fromisoformat(arguments["end_date"]),
                working_hours=working_hours
            )
            return [types.TextContent(type="text", text=json.dumps(free_slots, indent=2))]
        
        elif name == "schedule_meeting":
            event_id = calendar.schedule_meeting(
                title=arguments["title"],
                duration_minutes=arguments["duration_minutes"],
                participants=arguments["participants"],
                preferred_start=datetime.fromisoformat(arguments["preferred_start"]),
                preferred_end=datetime.fromisoformat(arguments["preferred_end"])
            )
            if event_id:
                return [types.TextContent(type="text", text=f"Meeting scheduled with ID: {event_id}")]
            else:
                return [types.TextContent(type="text", text="No available time slots found")]
        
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
                server_name="calendar-server",
                server_version="1.0.0",
                capabilities=app.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())