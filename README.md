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

## Quick Start (Recommended)

### 1. Configure Environment

Copy the example environment file and add your GitHub token (and OpenAI key if using the UI):

```bash
cp .env.example .env
```

Edit `.env` and add your GitHub personal access token:

```env
DATABASE_URL=postgresql://user:password@localhost:5433/ecommerce
GITHUB_TOKEN=ghp_your_token_here
OPENAI_API_KEY=sk-your_api_key_here
GITHUB_USERNAME=your_github_username
```

Create a GitHub token at: https://github.com/settings/tokens
- For public repos: `public_repo` scope
- For private repos: `repo` scope

Note: keep `DATABASE_URL` pointing to `localhost` for local runs. Docker Compose overrides the DB host inside containers.

### 2. Install Dependencies

```bash
uv sync
```

### 3. Start Everything (DB + MCP + UI)

```bash
docker-compose up --build
```

This starts:
- PostgreSQL on `localhost:5433`
- MCP server on `http://localhost:8000/mcp`
- Streamlit UI on `http://localhost:8501`

### 4. Seed Demo Data (run once)

```bash
uv run python seed_data.py
```

## Manual Setup (Local Postgres)

If you prefer installing PostgreSQL directly on your machine (macOS/Windows/Linux), you can run everything manually:

1. Install PostgreSQL and create a database.
2. Update `DATABASE_URL` in `.env` to your local DB connection string.
3. Install dependencies:

```bash
uv sync
```

4. Seed demo data once:

```bash
uv run python seed_data.py
```

### Run the Server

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

## Streamlit Agent UI

A web-based chat interface that connects to the MCP server and uses OpenAI's function calling to interact with PostgreSQL and GitHub tools.

### Architecture

```mermaid
flowchart LR
    subgraph ui [Streamlit UI]
        Chat[Chat Interface]
        Results[Results Display]
    end
    
    subgraph agent [Agent Layer]
        OpenAI[OpenAI GPT-4]
        Router[Tool Router]
    end
    
    subgraph mcp [MCP Server]
        PG[PostgreSQL Tools]
        GH[GitHub Tools]
    end
    
    subgraph external [External Services]
        DB[(PostgreSQL)]
        API[GitHub API]
    end
    
    Chat -->|User Query| OpenAI
    OpenAI -->|Tool Calls| Router
    Router -->|HTTP| PG
    Router -->|HTTP| GH
    PG --> DB
    GH --> API
    PG -->|Results| Results
    GH -->|Results| Results
```

### Setup & Running

Use the **Quick Start (Recommended)** or **Manual Setup (Local Postgres)** sections above. The Streamlit UI is included in the Docker Compose flow, or you can start it manually after the MCP server is running.

### Features

- **MCP Server Connection**: UI connects to the MCP server for all tool executions
- **Connection Status**: Sidebar shows MCP server and OpenAI connection status
- **Model Selection**: Choose between GPT-4.1-mini or GPT-4o-mini
- **Tool Visibility**: Expandable sections show which tools were called and their results
- **Formatted Results**: Query results displayed as interactive tables
- **Conversation History**: Multi-turn conversations with context

### Configuration

You can configure the MCP server URL via environment variable:

```env
MCP_SERVER_URL=http://localhost:8000
```

## Project Structure

```
mcp/
├── docker-compose.yml      # DB + MCP server + Streamlit UI
├── pyproject.toml          # uv project configuration
├── .env.example            # Environment template
├── .env                    # Your secrets (gitignored)
├── src/
│   ├── mcp_server/         # MCP server for Cursor/Claude
│   │   ├── __init__.py
│   │   ├── server.py       # Main FastMCP server
│   │   ├── config.py       # Configuration management
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── postgres.py # Database tools
│   │       └── github.py   # GitHub API tools
│   └── agent/              # Streamlit agent UI
│       ├── __init__.py
│       ├── app.py          # Streamlit chat interface
│       ├── mcp_client.py   # Client to connect to MCP server
│       ├── openai_agent.py # OpenAI function calling logic
│       └── tool_definitions.py  # Tool schemas for OpenAI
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
