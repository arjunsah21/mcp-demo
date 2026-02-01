"""MCP Server tools for PostgreSQL and GitHub."""

from mcp_server.tools.github import register_github_tools
from mcp_server.tools.postgres import register_postgres_tools

__all__ = ["register_github_tools", "register_postgres_tools"]
