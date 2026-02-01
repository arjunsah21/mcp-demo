"""OpenAI agent with function calling that connects to MCP server."""

import json
import os
import sys
from pathlib import Path
from typing import Any

from openai import OpenAI

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.mcp_client import MCPClient
from agent.tool_definitions import TOOL_DEFINITIONS


class OpenAIAgent:
    """Agent that uses OpenAI function calling and MCP server for tool execution."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4.1-mini",
        mcp_server_url: str = "http://localhost:8000",
    ):
        """Initialize the agent.

        Args:
            api_key: OpenAI API key
            model: Model to use for completions
            mcp_server_url: URL of the MCP server
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.mcp_client = MCPClient(base_url=mcp_server_url)
        self.conversation_history: list[dict[str, Any]] = []

        # Get configured GitHub username
        self.github_username = os.getenv("GITHUB_USERNAME")

        # System prompt that explains the agent's capabilities
        github_user_info = ""
        if self.github_username:
            github_user_info = f"""
IMPORTANT: The configured GitHub user is "{self.github_username}". 
When the user asks about "my repos", "my commits", or similar personal requests, use "{self.github_username}" as the username."""

        self.system_prompt = f"""You are a helpful assistant with access to PostgreSQL database tools and GitHub API tools via an MCP server.

PostgreSQL Tools:
- list_tables: List all tables in the database
- describe_table: Get schema details for a table
- query: Execute SELECT queries (read-only)
- execute: Execute INSERT, UPDATE, DELETE, or DDL statements

GitHub Tools:
- list_repos: List repositories for a user/organization
- get_repo_info: Get detailed repository information
- list_commits: List recent commits
- get_commit: Get details of a specific commit
- search_code: Search code across repositories
{github_user_info}
Always use the appropriate tools to answer user questions. Format results clearly and concisely.
When showing query results, present them in a readable table format when appropriate."""

    def is_mcp_connected(self) -> bool:
        """Check if MCP server is connected."""
        return self.mcp_client.is_connected()

    def reset_conversation(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []

    def _execute_tool(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """Execute a tool via the MCP server.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            Tool execution result
        """
        return self.mcp_client.call_tool(tool_name, arguments)

    def chat(self, user_message: str) -> tuple[str, list[dict[str, Any]]]:
        """Send a message and get a response, potentially with tool calls.

        Args:
            user_message: The user's message

        Returns:
            Tuple of (assistant response text, list of tool calls made)
        """
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": user_message})

        # Build messages with system prompt
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)

        tool_calls_made: list[dict[str, Any]] = []

        # Loop to handle multiple rounds of tool calls
        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOL_DEFINITIONS,
                tool_choice="auto",
            )

            assistant_message = response.choices[0].message

            # If no tool calls, we're done
            if not assistant_message.tool_calls:
                final_response = assistant_message.content or ""
                self.conversation_history.append(
                    {"role": "assistant", "content": final_response}
                )
                return final_response, tool_calls_made

            # Process tool calls
            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in assistant_message.tool_calls
                    ],
                }
            )

            # Execute each tool call via MCP server
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                try:
                    arguments = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    arguments = {}

                # Execute the tool via MCP server
                result = self._execute_tool(tool_name, arguments)

                # Record the tool call
                tool_calls_made.append(
                    {
                        "tool": tool_name,
                        "arguments": arguments,
                        "result": result,
                    }
                )

                # Add tool result to messages
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, default=str),
                    }
                )
