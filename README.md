# MCP Server for PostgreSQL & GitHub

An educational MCP (Model Context Protocol) server that exposes PostgreSQL database operations and GitHub API tools for AI agents like Cursor and Claude Desktop.

## Features

### PostgreSQL Tools
- **list_tables** - List all tables in the database
- **describe_table** - Get schema details (columns, types, constraints, indexes)
- **query** - Execute read-only SELECT queries
- **execute** - Execute write operations (INSERT, UPDATE, DELETE, DDL)

### GitHub Tools
- **list_repos** - List repositories for a user or organization
- **get_repo_info** - Get detailed repository information
- **list_commits** - List recent commits with messages and authors
- **get_commit** - Get details of a specific commit including changed files
- **search_code** - Search code across repositories

## Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker (for PostgreSQL)
- GitHub personal access token (for GitHub tools)

## Quick Start

### 1. Start PostgreSQL

```bash
docker-compose up -d
```

This starts a PostgreSQL 15 instance on port 5433 with:
- Database: `ecommerce`
- User: `user`
- Password: `password`

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment

Copy the example environment file and add your GitHub token:

```bash
cp .env.example .env
```

Edit `.env` and add your GitHub personal access token:

```env
DATABASE_URL=postgresql://user:password@localhost:5433/ecommerce
GITHUB_TOKEN=ghp_your_token_here
```

Create a GitHub token at: https://github.com/settings/tokens
- For public repos: `public_repo` scope
- For private repos: `repo` scope

### 4. Run the Server

**For Cursor/Claude Desktop (stdio transport):**

```bash
uv run python -m mcp_server.server
```

**For MCP Inspector (HTTP transport):**

```bash
uv run python -m mcp_server.server --http
```

Then open MCP Inspector:

```bash
npx -y @modelcontextprotocol/inspector
```

Connect to `http://localhost:8000/mcp`

## Integration with Cursor

Add this to your Cursor MCP settings (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "postgres-github": {
      "command": "/path/to/uv",
      "args": ["run", "--project", "/path/to/this/project", "python", "-m", "mcp_server.server"],
      "env": {
        "DATABASE_URL": "postgresql://user:password@localhost:5433/ecommerce",
        "GITHUB_TOKEN": "ghp_your_token_here"
      }
    }
  }
}
```

**Important:** Replace `/path/to/uv` with the full path to your `uv` binary. Find it with:

```bash
which uv
```

## Integration with Claude Desktop

Add this to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "postgres-github": {
      "command": "/path/to/uv",
      "args": ["run", "--project", "/path/to/this/project", "python", "-m", "mcp_server.server"],
      "env": {
        "DATABASE_URL": "postgresql://user:password@localhost:5433/ecommerce",
        "GITHUB_TOKEN": "ghp_your_token_here"
      }
    }
  }
}
```

## Project Structure

```
mcp/
├── docker-compose.yml      # PostgreSQL container setup
├── pyproject.toml          # uv project configuration
├── .env.example            # Environment template
├── .env                    # Your secrets (gitignored)
├── src/
│   └── mcp_server/
│       ├── __init__.py
│       ├── server.py       # Main FastMCP server
│       ├── config.py       # Configuration management
│       └── tools/
│           ├── __init__.py
│           ├── postgres.py # Database tools
│           └── github.py   # GitHub API tools
└── README.md
```

## Example Usage

Once connected, you can ask the AI agent to:

- "List all tables in my database"
- "Describe the schema of the users table"
- "Run a query to find all orders from last month"
- "Show me the recent commits in the modelcontextprotocol/python-sdk repo"
- "What repos does anthropics have on GitHub?"
- "Search for authentication code in my organization's repos"

## Development

Run with verbose logging:

```bash
uv run python -m mcp_server.server --http 2>&1 | tee server.log
```

## License

MIT - Educational use encouraged!
