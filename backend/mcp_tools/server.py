"""
MCP (Model Context Protocol) Server implementation.
Exposes book search, recommendation, and retrieval tools via MCP protocol.
"""
import asyncio
import json
import logging
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from mcp_tools.tools import (
    search_books_tool, get_book_details_tool, recommend_books_tool,
    search_by_genre_tool, search_by_author_tool, summarize_book_tool,
    get_author_details_tool,
    SearchBooksInput, GetBookDetailsInput, RecommendBooksInput,
    SearchByGenreInput, SearchByAuthorInput, SummarizeBookInput,
    GetAuthorDetailsInput,
    TOOL_REGISTRY
)

logger = logging.getLogger(__name__)

# Create MCP server instance
server = Server("book-education-agent")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available MCP tools."""
    tools = []
    for name, info in TOOL_REGISTRY.items():
        model = info["input_model"]
        schema = model.model_json_schema()
        tools.append(
            Tool(
                name=name,
                description=info["description"],
                inputSchema=schema
            )
        )
    return tools


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle MCP tool calls."""
    try:
        if name not in TOOL_REGISTRY:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

        tool_info = TOOL_REGISTRY[name]
        input_model = tool_info["input_model"]
        tool_func = tool_info["function"]

        # Validate and parse input
        validated_input = input_model(**arguments)

        # Execute tool
        result = await tool_func(validated_input)

        # Format result
        if result is None:
            return [TextContent(type="text", text="No results found.")]

        result_text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
        return [TextContent(type="text", text=result_text)]

    except Exception as e:
        logger.error(f"MCP tool call failed for '{name}': {e}")
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def run_mcp_server():
    """Run the MCP server via stdio."""
    from mcp.server import NotificationOptions
    from mcp.server.models import InitializationOptions

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="book-education-agent",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={}
                )
            )
        )


if __name__ == "__main__":
    asyncio.run(run_mcp_server())
