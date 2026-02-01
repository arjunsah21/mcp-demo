"""Streamlit chat UI for the OpenAI agent that connects to MCP server."""

import json
import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Load environment variables from .env file
_env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(_env_path)

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.mcp_client import MCPClient
from agent.openai_agent import OpenAIAgent

# Page configuration
st.set_page_config(
    page_title="Database & GitHub Agent",
    page_icon="🤖",
    layout="wide",
)

# MCP Server URL (can be configured via environment)
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000")


def get_api_key() -> str | None:
    """Get OpenAI API key from environment."""
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and not api_key.startswith("sk-your"):
        return api_key
    return None


@st.cache_resource
def get_mcp_client() -> MCPClient:
    """Get a cached MCP client instance."""
    return MCPClient(base_url=MCP_SERVER_URL)


def check_mcp_server() -> bool:
    """Check if MCP server is running."""
    client = get_mcp_client()
    return client.is_connected()


def format_tool_result(result: dict | list) -> str:
    """Format tool result for display."""
    if isinstance(result, list):
        if len(result) == 0:
            return "No results found."
        if len(result) > 0 and isinstance(result[0], dict):
            # Check for error
            if "error" in result[0]:
                return f"Error: {result[0]['error']}"
            # Format as table
            return json.dumps(result, indent=2, default=str)
    elif isinstance(result, dict):
        if "error" in result:
            return f"Error: {result['error']}"
        return json.dumps(result, indent=2, default=str)
    return str(result)


def render_sidebar():
    """Render the sidebar with connection status and controls."""
    with st.sidebar:
        st.header("Connection Status")

        # LED indicator style using colored circles
        led_on = "🟢"
        led_off = "🔴"

        # MCP Server status
        mcp_connected = check_mcp_server()
        if mcp_connected:
            st.markdown(f"{led_on} **MCP Server** — Connected")
        else:
            st.markdown(f"{led_off} **MCP Server** — Not running")

        # OpenAI status
        if get_api_key():
            st.markdown(f"{led_on} **OpenAI** — Configured")
        else:
            st.markdown(f"{led_off} **OpenAI** — No API key")

        st.divider()

        # Model selection
        st.subheader("Settings")
        model = st.selectbox(
            "Model",
            ["gpt-4.1-mini", "gpt-4o-mini"],
            index=0,
            help="Select the OpenAI model to use",
        )
        st.session_state.model = model

        # Debug toggle
        st.session_state.debug_raw = st.checkbox(
            "Show raw MCP responses",
            value=st.session_state.get("debug_raw", False),
            help="Display raw tool results for debugging",
        )

        # MCP Server URL display
        st.caption(f"MCP Server: {MCP_SERVER_URL}")

        st.divider()

        # Clear conversation button
        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            if "agent" in st.session_state:
                st.session_state.agent.reset_conversation()
            st.rerun()

        st.divider()

        # Available tools
        st.subheader("Available Tools")
        st.markdown(
            """
**PostgreSQL:**
- `list_tables` - List all tables
- `describe_table` - Get table schema
- `query` - Run SELECT queries
- `execute` - Run write operations

**GitHub:**
- `list_repos` - List user repos
- `get_repo_info` - Get repo details
- `list_commits` - List commits
- `get_commit` - Get commit details
- `search_code` - Search code
"""
        )


def render_message(message: dict):
    """Render a chat message with optional tool calls."""
    role = message["role"]
    content = message["content"]
    tool_calls = message.get("tool_calls", [])

    with st.chat_message(role):
        st.markdown(content)

        # Show tool calls in expandable sections
        if tool_calls:
            for i, tool_call in enumerate(tool_calls):
                tool_name = tool_call["tool"]
                args = tool_call["arguments"]
                result = tool_call["result"]

                with st.expander(f"Tool: {tool_name}", expanded=False):
                    st.markdown("**Arguments:**")
                    st.code(json.dumps(args, indent=2), language="json")

                    st.markdown("**Result:**")
                    formatted_result = format_tool_result(result)

                    # Try to display as a dataframe if it's tabular data
                    if isinstance(result, list) and len(result) > 0 and isinstance(result[0], dict):
                        if "error" not in result[0]:
                            try:
                                import pandas as pd
                                df = pd.DataFrame(result)
                                st.dataframe(df, width="stretch")
                            except Exception:
                                st.code(formatted_result, language="json")
                        else:
                            st.error(formatted_result)
                    else:
                        st.code(formatted_result, language="json")

                    if st.session_state.get("debug_raw"):
                        st.markdown("**Raw MCP Result:**")
                        st.code(json.dumps(result, indent=2, default=str), language="json")


def main():
    """Main Streamlit app."""
    st.title("Database & GitHub Agent")

    # Check for API key
    api_key = get_api_key()
    if not api_key:
        st.error("OpenAI API key not configured. Please set OPENAI_API_KEY in your .env file.")
        st.info("Get your API key at: https://platform.openai.com/api-keys")
        return

    # Render sidebar
    render_sidebar()

    # Check MCP server connection
    if not check_mcp_server():
        st.error("MCP Server is not running. Please start the MCP server first.")
        st.code("uv run python -m mcp_server.server --http", language="bash")
        st.info(f"Expected server URL: {MCP_SERVER_URL}")
        return

    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "agent" not in st.session_state:
        model = st.session_state.get("model", "gpt-4.1-mini")
        st.session_state.agent = OpenAIAgent(
            api_key=api_key,
            model=model,
            mcp_server_url=MCP_SERVER_URL,
        )

    # Update agent model if changed
    current_model = st.session_state.get("model", "gpt-4.1-mini")
    if st.session_state.agent.model != current_model:
        st.session_state.agent.model = current_model

    # Display chat messages
    for message in st.session_state.messages:
        render_message(message)

    # Chat input
    if prompt := st.chat_input("Ask about your database or GitHub repos..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response, tool_calls = st.session_state.agent.chat(prompt)

                    # Display tool calls
                    if tool_calls:
                        for tool_call in tool_calls:
                            tool_name = tool_call["tool"]
                            args = tool_call["arguments"]
                            result = tool_call["result"]

                            with st.expander(f"Tool: {tool_name}", expanded=False):
                                st.markdown("**Arguments:**")
                                st.code(json.dumps(args, indent=2), language="json")

                                st.markdown("**Result:**")
                                formatted_result = format_tool_result(result)

                                if isinstance(result, list) and len(result) > 0 and isinstance(result[0], dict):
                                    if "error" not in result[0]:
                                        try:
                                            import pandas as pd
                                            df = pd.DataFrame(result)
                                            st.dataframe(df, width="stretch")
                                        except Exception:
                                            st.code(formatted_result, language="json")
                                    else:
                                        st.error(formatted_result)
                                else:
                                    st.code(formatted_result, language="json")

                                if st.session_state.get("debug_raw"):
                                    st.markdown("**Raw MCP Result:**")
                                    st.code(json.dumps(result, indent=2, default=str), language="json")

                    # Display response
                    st.markdown(response)

                    # Save to session state
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": response,
                            "tool_calls": tool_calls,
                        }
                    )

                except Exception as e:
                    error_msg = f"Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": error_msg}
                    )


if __name__ == "__main__":
    main()
