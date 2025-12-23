"""Example demonstrating blueprint caching for MCP servers.

This shows how to:
1. Discover capabilities once and save as blueprint
2. Load blueprint on subsequent runs (faster, no discovery needed)
3. Use blueprints with hosted MCP servers
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path for development
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from runtime import MCPClient, BlueprintManager


async def discover_and_save():
    """First run: Discover capabilities and save blueprint."""
    print("🔍 First run: Discovering capabilities...")
    
    client = MCPClient.local(
        command=["python", "-m", "examples.demo_mcp_server.simple_server"],
        adapter="gemini"
    )
    
    try:
        # Connect and discover
        server_info = await client.connect()
        print(f"✅ Connected to: {server_info.name}")
        
        # Save blueprint for future use
        blueprint_path = client.save_blueprint()
        print(f"💾 Saved blueprint to: {blueprint_path}")
        print(f"   Tools: {len(client.tools)}")
        print(f"   Resources: {len(client.resources)}")
        print(f"   Prompts: {len(client.prompts)}")
        
    finally:
        await client.disconnect()


async def load_from_blueprint():
    """Second run: Load from blueprint (much faster)."""
    print("\n🚀 Second run: Loading from blueprint...")
    
    # Get default blueprint path
    blueprint_path = BlueprintManager.get_default_path("demo-mcp-server")
    
    client = MCPClient.local(
        command=["python", "-m", "examples.demo_mcp_server.simple_server"],
        adapter="gemini"
    )
    
    try:
        # Connect using blueprint (skips discovery)
        server_info = await client.connect(use_blueprint=blueprint_path)
        print(f"✅ Connected using blueprint: {server_info.name}")
        
        # Get tools (cached, fast)
        tools = client.get_tools()
        print(f"🔧 Loaded {len(tools)} tools from blueprint")
        
        # Execute a tool
        result = await client.call_tool(
            "calculator",
            {"operation": "multiply", "a": 15, "b": 23}
        )
        print(f"📊 Result: {result.content}")
        
    finally:
        await client.disconnect()


async def hosted_server_example():
    """Example with hosted MCP server (GitHub, NeonDB, etc.)."""
    print("\n🌐 Hosted server example:")
    print("   This works with any hosted MCP server using HTTP/SSE")
    
    # Example: Connect to hosted server
    # client = MCPClient.remote(
    #     base_url="https://your-mcp-server.com/mcp",
    #     adapter="gemini",
    #     headers={"Authorization": "Bearer YOUR_TOKEN"}
    # )
    # 
    # await client.connect()
    # 
    # # Save blueprint for this hosted server
    # blueprint_path = client.save_blueprint()
    # print(f"💾 Saved blueprint: {blueprint_path}")
    # 
    # # Next time, load from blueprint
    # await client.connect(use_blueprint=blueprint_path)
    
    print("   (Uncomment code above to use with real hosted server)")


async def main():
    """Run all examples."""
    # First: Discover and save
    await discover_and_save()
    
    # Second: Load from blueprint
    await load_from_blueprint()
    
    # Show hosted server example
    await hosted_server_example()


if __name__ == "__main__":
    asyncio.run(main())

