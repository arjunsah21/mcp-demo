"""MCP client to connect to the MCP server."""

import json
import httpx
from typing import Any


class MCPClient:
    """Client to communicate with the MCP server via HTTP."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize the MCP client.

        Args:
            base_url: Base URL of the MCP server
        """
        self.base_url = base_url.rstrip("/")
        self.session_id: str | None = None
        self.client = httpx.Client(timeout=60.0)
        self._initialized = False

    def _get_headers(self) -> dict[str, str]:
        """Get headers for MCP requests."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    def _capture_session_id(self, response: httpx.Response) -> None:
        """Capture MCP session ID from response headers, if present."""
        session_id = response.headers.get("mcp-session-id")
        if session_id:
            self.session_id = session_id

    def _initialize(self) -> bool:
        """Initialize the MCP connection."""
        if self._initialized:
            return True
            
        try:
            # Send initialize request
            response = self.client.post(
                f"{self.base_url}/mcp",
                headers=self._get_headers(),
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {},
                        "clientInfo": {
                            "name": "streamlit-mcp-client",
                            "version": "1.0.0"
                        }
                    },
                },
            )
            
            if response.status_code == 200:
                _ = response.json()
                self._capture_session_id(response)
                
                # Send initialized notification
                self.client.post(
                    f"{self.base_url}/mcp",
                    headers=self._get_headers(),
                    json={
                        "jsonrpc": "2.0",
                        "method": "notifications/initialized",
                        "params": {}
                    },
                )
                
                self._initialized = True
                return True
            return False
        except Exception:
            return False

    def is_connected(self) -> bool:
        """Check if the MCP server is reachable by listing tools."""
        try:
            # Initialize connection first
            if not self._initialize():
                return False
            # Try to list tools to verify server is working
            tools = self.list_tools()
            return len(tools) > 0
        except Exception:
            return False

    def list_tools(self) -> list[dict[str, Any]]:
        """Get list of available tools from the MCP server."""
        try:
            # Ensure initialized
            if not self._initialize():
                return []
                
            response = self.client.post(
                f"{self.base_url}/mcp",
                headers=self._get_headers(),
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/list",
                    "params": {},
                },
            )
            if response.status_code == 200:
                result = response.json()
                self._capture_session_id(response)
                return result.get("result", {}).get("tools", [])
            return []
        except Exception:
            return []

    def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """Call a tool on the MCP server.

        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments

        Returns:
            Tool execution result
        """
        try:
            # Ensure initialized
            if not self._initialize():
                return {"error": "Failed to initialize MCP connection"}
                
            response = self.client.post(
                f"{self.base_url}/mcp",
                headers=self._get_headers(),
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": tool_name,
                        "arguments": arguments,
                    },
                },
            )
            
            if response.status_code == 200:
                result = response.json()
                self._capture_session_id(response)
                if "error" in result:
                    return {"error": result["error"].get("message", "Unknown error")}
                # Prefer structured content when available
                result_payload = result.get("result", {})
                structured = result_payload.get("structuredContent")
                if structured and "result" in structured:
                    return structured["result"]

                # Fallback: parse all text content items
                content = result_payload.get("content", [])
                if content:
                    parsed_items: list[Any] = []
                    for item in content:
                        text = item.get("text", "")
                        if not text:
                            continue
                        try:
                            parsed_items.append(json.loads(text))
                        except json.JSONDecodeError:
                            parsed_items.append(text)
                    if len(parsed_items) == 1:
                        return parsed_items[0]
                    if parsed_items:
                        return parsed_items

                return {"result": "No content returned"}
            return {"error": f"HTTP error: {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    def close(self):
        """Close the HTTP client."""
        self.client.close()
