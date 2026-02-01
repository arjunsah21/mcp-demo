"""MCP Server for PostgreSQL and GitHub integration.

This package provides an MCP (Model Context Protocol) server that exposes
PostgreSQL database operations and GitHub API tools for AI agents.
"""

from mcp_server.server import main, mcp

__all__ = ["main", "mcp"]
__version__ = "0.1.0"
