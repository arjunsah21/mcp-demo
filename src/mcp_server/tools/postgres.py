"""PostgreSQL database tools for MCP server."""

from typing import Any
import os
from urllib.parse import urlsplit, urlunsplit

import psycopg
from mcp.server.fastmcp import FastMCP

from mcp_server.config import config


def _is_running_in_docker() -> bool:
    return os.path.exists("/.dockerenv") or os.getenv("RUNNING_IN_DOCKER") == "1"


def _replace_db_host(database_url: str, host: str) -> str:
    parts = urlsplit(database_url)
    if not parts.hostname:
        return database_url
    netloc = ""
    if parts.username:
        if parts.password:
            netloc = f"{parts.username}:{parts.password}@"
        else:
            netloc = f"{parts.username}@"
    netloc += host
    if parts.port:
        netloc += f":{parts.port}"
    return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))


def get_connection() -> psycopg.Connection:
    """Get a new database connection."""
    database_url = config.database.url
    try:
        return psycopg.connect(database_url)
    except psycopg.OperationalError as exc:
        # If running locally with a Docker hostname, fall back to localhost.
        parts = urlsplit(database_url)
        if (
            parts.hostname == "db"
            and not _is_running_in_docker()
            and ("Name or service not known" in str(exc) or "could not translate host name" in str(exc))
        ):
            fallback_url = _replace_db_host(database_url, "localhost")
            return psycopg.connect(fallback_url)
        raise


def register_postgres_tools(mcp: FastMCP) -> None:
    """Register all PostgreSQL tools with the MCP server."""

    @mcp.tool()
    def list_tables() -> list[dict[str, str]]:
        """List all tables in the PostgreSQL database.

        Returns a list of tables with their schema and name.
        """
        query = """
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_schema NOT IN ('information_schema', 'pg_catalog')
            ORDER BY table_schema, table_name;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                rows = cur.fetchall()
                return [
                    {"schema": row[0], "table": row[1]}
                    for row in rows
                ]

    @mcp.tool()
    def describe_table(table_name: str, schema: str = "public") -> dict[str, Any]:
        """Get detailed schema information for a specific table.

        Args:
            table_name: Name of the table to describe
            schema: Schema name (default: public)

        Returns:
            Table information including columns, types, and constraints.
        """
        columns_query = """
            SELECT
                column_name,
                data_type,
                character_maximum_length,
                is_nullable,
                column_default
            FROM information_schema.columns
            WHERE table_schema = %s AND table_name = %s
            ORDER BY ordinal_position;
        """

        constraints_query = """
            SELECT
                tc.constraint_name,
                tc.constraint_type,
                kcu.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            WHERE tc.table_schema = %s AND tc.table_name = %s;
        """

        indexes_query = """
            SELECT
                indexname,
                indexdef
            FROM pg_indexes
            WHERE schemaname = %s AND tablename = %s;
        """

        with get_connection() as conn:
            with conn.cursor() as cur:
                # Get columns
                cur.execute(columns_query, (schema, table_name))
                columns = [
                    {
                        "name": row[0],
                        "type": row[1],
                        "max_length": row[2],
                        "nullable": row[3] == "YES",
                        "default": row[4],
                    }
                    for row in cur.fetchall()
                ]

                # Get constraints
                cur.execute(constraints_query, (schema, table_name))
                constraints = [
                    {
                        "name": row[0],
                        "type": row[1],
                        "column": row[2],
                    }
                    for row in cur.fetchall()
                ]

                # Get indexes
                cur.execute(indexes_query, (schema, table_name))
                indexes = [
                    {
                        "name": row[0],
                        "definition": row[1],
                    }
                    for row in cur.fetchall()
                ]

                return {
                    "schema": schema,
                    "table": table_name,
                    "columns": columns,
                    "constraints": constraints,
                    "indexes": indexes,
                }

    @mcp.tool()
    def query(sql: str, params: list[Any] | None = None) -> list[dict[str, Any]]:
        """Execute a read-only SELECT query on the database.

        This tool is for SELECT queries only. Use the 'execute' tool for
        INSERT, UPDATE, DELETE, or DDL operations.

        Args:
            sql: The SELECT SQL query to execute
            params: Optional list of parameters for parameterized queries

        Returns:
            List of rows as dictionaries with column names as keys.
        """
        # Basic safety check - only allow SELECT queries
        sql_upper = sql.strip().upper()
        if not sql_upper.startswith("SELECT"):
            return [{"error": "Only SELECT queries are allowed. Use 'execute' for other operations."}]

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params or [])
                columns = [desc[0] for desc in cur.description] if cur.description else []
                rows = cur.fetchall()
                return [dict(zip(columns, row)) for row in rows]

    @mcp.tool()
    def execute(sql: str, params: list[Any] | None = None) -> dict[str, Any]:
        """Execute a write operation (INSERT, UPDATE, DELETE) or DDL statement.

        WARNING: This tool can modify data. Use with caution.

        Args:
            sql: The SQL statement to execute (INSERT, UPDATE, DELETE, CREATE, etc.)
            params: Optional list of parameters for parameterized queries

        Returns:
            Result information including affected row count.
        """
        # Prevent SELECT queries from using this tool
        sql_upper = sql.strip().upper()
        if sql_upper.startswith("SELECT"):
            return {"error": "Use 'query' tool for SELECT queries."}

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params or [])
                conn.commit()
                return {
                    "success": True,
                    "rows_affected": cur.rowcount,
                    "status_message": cur.statusmessage,
                }
