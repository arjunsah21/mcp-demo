"""OpenAI function calling tool definitions for PostgreSQL and GitHub tools."""

from typing import Any

# PostgreSQL Tools
LIST_TABLES_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "list_tables",
        "description": "List all tables in the PostgreSQL database. Returns a list of tables with their schema and name.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
}

DESCRIBE_TABLE_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "describe_table",
        "description": "Get detailed schema information for a specific table including columns, types, constraints, and indexes.",
        "parameters": {
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Name of the table to describe",
                },
                "schema": {
                    "type": "string",
                    "description": "Schema name (default: public)",
                    "default": "public",
                },
            },
            "required": ["table_name"],
        },
    },
}

QUERY_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "query",
        "description": "Execute a read-only SELECT query on the database. Only SELECT queries are allowed. Use 'execute' for INSERT, UPDATE, DELETE, or DDL operations.",
        "parameters": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "The SELECT SQL query to execute",
                },
                "params": {
                    "type": "array",
                    "items": {},
                    "description": "Optional list of parameters for parameterized queries",
                },
            },
            "required": ["sql"],
        },
    },
}

EXECUTE_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "execute",
        "description": "Execute a write operation (INSERT, UPDATE, DELETE) or DDL statement. WARNING: This tool can modify data. Use with caution.",
        "parameters": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "The SQL statement to execute (INSERT, UPDATE, DELETE, CREATE, etc.)",
                },
                "params": {
                    "type": "array",
                    "items": {},
                    "description": "Optional list of parameters for parameterized queries",
                },
            },
            "required": ["sql"],
        },
    },
}

# GitHub Tools
LIST_REPOS_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "list_repos",
        "description": "List repositories for a GitHub user or organization.",
        "parameters": {
            "type": "object",
            "properties": {
                "username": {
                    "type": "string",
                    "description": "GitHub username or organization name",
                },
                "repo_type": {
                    "type": "string",
                    "description": "Type of repos to list: all, owner, member (default: all)",
                    "enum": ["all", "owner", "member"],
                    "default": "all",
                },
                "sort": {
                    "type": "string",
                    "description": "Sort by: created, updated, pushed, full_name (default: updated)",
                    "enum": ["created", "updated", "pushed", "full_name"],
                    "default": "updated",
                },
                "per_page": {
                    "type": "integer",
                    "description": "Number of repos to return (max 100, default: 30)",
                    "default": 30,
                    "maximum": 100,
                },
            },
            "required": ["username"],
        },
    },
}

GET_REPO_INFO_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "get_repo_info",
        "description": "Get detailed information about a specific GitHub repository.",
        "parameters": {
            "type": "object",
            "properties": {
                "owner": {
                    "type": "string",
                    "description": "Repository owner (username or organization)",
                },
                "repo": {
                    "type": "string",
                    "description": "Repository name",
                },
            },
            "required": ["owner", "repo"],
        },
    },
}

LIST_COMMITS_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "list_commits",
        "description": "List recent commits for a GitHub repository.",
        "parameters": {
            "type": "object",
            "properties": {
                "owner": {
                    "type": "string",
                    "description": "Repository owner (username or organization)",
                },
                "repo": {
                    "type": "string",
                    "description": "Repository name",
                },
                "branch": {
                    "type": "string",
                    "description": "Branch name (default: repository's default branch)",
                },
                "per_page": {
                    "type": "integer",
                    "description": "Number of commits to return (max 100, default: 20)",
                    "default": 20,
                    "maximum": 100,
                },
            },
            "required": ["owner", "repo"],
        },
    },
}

GET_COMMIT_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "get_commit",
        "description": "Get detailed information about a specific commit including changed files.",
        "parameters": {
            "type": "object",
            "properties": {
                "owner": {
                    "type": "string",
                    "description": "Repository owner (username or organization)",
                },
                "repo": {
                    "type": "string",
                    "description": "Repository name",
                },
                "sha": {
                    "type": "string",
                    "description": "Commit SHA (full or abbreviated)",
                },
            },
            "required": ["owner", "repo", "sha"],
        },
    },
}

SEARCH_CODE_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "search_code",
        "description": "Search for code across GitHub repositories. Requires authentication (GITHUB_TOKEN) for most searches.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (code to search for)",
                },
                "owner": {
                    "type": "string",
                    "description": "Limit search to repositories owned by this user/org",
                },
                "repo": {
                    "type": "string",
                    "description": "Limit search to a specific repository (format: owner/repo)",
                },
                "language": {
                    "type": "string",
                    "description": "Limit to files in this programming language",
                },
                "per_page": {
                    "type": "integer",
                    "description": "Number of results to return (max 100, default: 20)",
                    "default": 20,
                    "maximum": 100,
                },
            },
            "required": ["query"],
        },
    },
}

# All tool definitions for OpenAI function calling
TOOL_DEFINITIONS: list[dict[str, Any]] = [
    # PostgreSQL tools
    LIST_TABLES_TOOL,
    DESCRIBE_TABLE_TOOL,
    QUERY_TOOL,
    EXECUTE_TOOL,
    # GitHub tools
    LIST_REPOS_TOOL,
    GET_REPO_INFO_TOOL,
    LIST_COMMITS_TOOL,
    GET_COMMIT_TOOL,
    SEARCH_CODE_TOOL,
]

# Tool name to definition mapping for quick lookup
TOOL_BY_NAME: dict[str, dict[str, Any]] = {
    tool["function"]["name"]: tool for tool in TOOL_DEFINITIONS
}
