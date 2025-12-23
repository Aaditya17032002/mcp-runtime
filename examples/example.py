"""Simple example demonstrating mcp-runtime usage.

This example shows how to:
1. Connect to an MCP server
2. Discover tools, resources, and prompts
3. Execute tools
4. Read resources
5. Expand prompts
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path for development
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from runtime import MCPClient


async def main():
    """Simple example using MCPClient."""
    
    # Create client for local MCP server
    client = MCPClient.local(
        command=["python", "-m", "examples.demo_mcp_server.simple_server"],
        adapter="openai"  # or "gemini", "claude"
    )
    
    try:
        # Connect to server
        print("Connecting to MCP server...")
        server_info = await client.connect()
        print(f"✅ Connected to: {server_info.name} v{server_info.version}")
        print(f"   Protocol: {server_info.protocol_version}\n")
        
        # Discover capabilities
        print("📋 Discovered capabilities:")
        print(f"   Tools: {len(client.tools)}")
        for tool in client.tools:
            print(f"     - {tool.name}: {tool.description}")
        
        print(f"\n   Resources: {len(client.resources)}")
        for resource in client.resources:
            print(f"     - {resource.name}: {resource.uri}")
        
        print(f"\n   Prompts: {len(client.prompts)}")
        for prompt in client.prompts:
            print(f"     - {prompt.name}: {prompt.description}")
        
        # Get tools in LLM format
        print("\n🔧 Tools in LLM format:")
        llm_tools = client.get_tools()
        for tool in llm_tools:
            print(f"   - {tool.get('function', {}).get('name', 'unknown')}")
        
        # Execute a tool
        print("\n⚙️  Executing tool: calculator")
        result = await client.call_tool(
            "calculator",
            {"operation": "multiply", "a": 15, "b": 23}
        )
        print(f"   Result: {result.content}")
        print(f"   Is error: {result.is_error}")
        
        # Execute another tool
        print("\n⚙️  Executing tool: echo")
        result = await client.call_tool(
            "echo",
            {"text": "Hello MCP!", "repeat": 3}
        )
        print(f"   Result: {result.content}")
        
        # Expand a prompt
        print("\n💬 Expanding prompt: greeting")
        messages = await client.expand_prompt(
            "greeting",
            {"name": "Alice", "language": "en"}
        )
        print(f"   Messages: {messages}")
        
        # Read a resource (if available)
        if client.resources:
            print("\n📄 Reading resource:")
            resource = client.resources[0]
            try:
                content = await client.read_resource(
                    resource.name,
                    {"path": "example.txt"}
                )
                print(f"   Content: {content}")
            except Exception as e:
                print(f"   Error: {e}")
        
    finally:
        await client.disconnect()
        print("\n✅ Disconnected")


if __name__ == "__main__":
    asyncio.run(main())

