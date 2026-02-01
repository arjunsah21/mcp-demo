"""MCP Server for PostgreSQL and GitHub integration.

This package provides an MCP (Model Context Protocol) server that exposes
PostgreSQL database operations and GitHub API tools for AI agents.
"""

from mcp_server.server import create_mcp_server, main

__all__ = ["main", "create_mcp_server"]
__version__ = "0.1.0"
