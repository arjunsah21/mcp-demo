"""MCP Server exposing PostgreSQL and GitHub tools for AI agents.

This server provides tools for:
- PostgreSQL database operations (list tables, describe schema, query, execute)
- GitHub API operations (list repos, get repo info, list commits, search code)

Usage:
    # Run with stdio transport (for Cursor/Claude Desktop)
    uv run python -m mcp_server.server

    # Run with HTTP transport (for MCP Inspector)
    uv run python -m mcp_server.server --http

    # Run with HTTP on custom port
    uv run python -m mcp_server.server --http --port 9000
"""

import argparse
import sys

from mcp.server.fastmcp import FastMCP

from mcp_server.tools.github import register_github_tools
from mcp_server.tools.postgres import register_postgres_tools

# Create the MCP server instance
mcp = FastMCP(
    name="PostgreSQL & GitHub MCP Server",
    instructions="""
    This MCP server provides tools for interacting with:

    1. PostgreSQL Database:
       - list_tables: List all tables in the database
       - describe_table: Get schema details for a table
       - query: Execute read-only SELECT queries
       - execute: Execute write operations (INSERT, UPDATE, DELETE)

    2. GitHub API:
       - list_repos: List repositories for a user/org
       - get_repo_info: Get detailed repository information
       - list_commits: List recent commits
       - get_commit: Get details of a specific commit
       - search_code: Search code across repositories

    Use these tools to explore databases, analyze code repositories,
    and gather information for your tasks.
    """,
)

# Register all tools
register_postgres_tools(mcp)
register_github_tools(mcp)


def main() -> None:
    """Main entry point for the MCP server."""
    parser = argparse.ArgumentParser(
        description="MCP Server for PostgreSQL and GitHub",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--http",
        action="store_true",
        help="Run with HTTP transport (default: stdio)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for HTTP transport (default: 8000)",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host for HTTP transport (default: 127.0.0.1)",
    )

    args = parser.parse_args()

    if args.http:
        # Run with HTTP transport for MCP Inspector testing
        print(f"Starting MCP server on http://{args.host}:{args.port}/mcp", file=sys.stderr)
        print("Connect with MCP Inspector: npx -y @modelcontextprotocol/inspector", file=sys.stderr)
        mcp.run(transport="streamable-http", host=args.host, port=args.port)
    else:
        # Run with stdio transport for Cursor/Claude Desktop
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
