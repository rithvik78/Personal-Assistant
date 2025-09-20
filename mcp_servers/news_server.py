import asyncio
import json
from typing import Any
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
from news_core import NewsService


app = Server("news-server")
news_service = NewsService()


@app.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_top_headlines",
            description="Get top news headlines",
            inputSchema={
                "type": "object",
                "properties": {
                    "country": {"type": "string", "default": "us", "description": "Country code (us, gb, ca, etc.)"},
                    "category": {"type": "string", "enum": ["business", "entertainment", "general", "health", "science", "sports", "technology"], "description": "News category"},
                    "page_size": {"type": "integer", "default": 10, "minimum": 1, "maximum": 20}
                }
            }
        ),
        types.Tool(
            name="search_news",
            description="Search for news articles",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "sort_by": {"type": "string", "enum": ["relevancy", "popularity", "publishedAt"], "default": "publishedAt"},
                    "page_size": {"type": "integer", "default": 10, "minimum": 1, "maximum": 20},
                    "language": {"type": "string", "default": "en", "description": "Language code"}
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="get_news_by_source",
            description="Get news from specific sources",
            inputSchema={
                "type": "object",
                "properties": {
                    "sources": {"type": "string", "description": "Comma-separated source IDs (e.g., 'bbc-news,cnn')"},
                    "page_size": {"type": "integer", "default": 10, "minimum": 1, "maximum": 20}
                },
                "required": ["sources"]
            }
        ),
        types.Tool(
            name="get_news_sources",
            description="Get available news sources",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {"type": "string", "enum": ["business", "entertainment", "general", "health", "science", "sports", "technology"], "description": "Filter by category"},
                    "language": {"type": "string", "default": "en", "description": "Language code"},
                    "country": {"type": "string", "default": "us", "description": "Country code"}
                }
            }
        )
    ]


@app.call_tool()
async def handle_call_tool(name: str, arguments: dict[str, Any]) -> list[types.TextContent]:
    try:
        if name == "get_top_headlines":
            news_data = news_service.get_top_headlines(
                country=arguments.get("country", "us"),
                category=arguments.get("category"),
                page_size=arguments.get("page_size", 10)
            )
            formatted_news = news_service.format_articles(news_data)
            return [types.TextContent(type="text", text=formatted_news)]
        
        elif name == "search_news":
            news_data = news_service.search_news(
                query=arguments["query"],
                sort_by=arguments.get("sort_by", "publishedAt"),
                page_size=arguments.get("page_size", 10),
                language=arguments.get("language", "en")
            )
            formatted_news = news_service.format_articles(news_data)
            return [types.TextContent(type="text", text=formatted_news)]
        
        elif name == "get_news_by_source":
            news_data = news_service.get_news_by_source(
                sources=arguments["sources"],
                page_size=arguments.get("page_size", 10)
            )
            formatted_news = news_service.format_articles(news_data)
            return [types.TextContent(type="text", text=formatted_news)]
        
        elif name == "get_news_sources":
            sources_data = news_service.get_news_sources(
                category=arguments.get("category"),
                language=arguments.get("language", "en"),
                country=arguments.get("country", "us")
            )
            formatted_sources = news_service.format_sources(sources_data)
            return [types.TextContent(type="text", text=formatted_sources)]
        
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
                server_name="news-server",
                server_version="1.0.0",
                capabilities=app.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())