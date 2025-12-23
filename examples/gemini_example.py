"""Complete example: Using mcp-runtime with Gemini 2.5 Flash.

This example shows how to:
1. Connect to an MCP server
2. Integrate with Gemini 2.5 Flash model
3. Handle tool calls automatically
4. Execute tools and send results back to Gemini
"""

import asyncio
import google.generativeai as genai
from runtime import MCPClient


async def gemini_mcp_example():
    """Complete example of Gemini 2.5 Flash with MCP tools."""
    
    # ============================================
    # STEP 1: Configure Gemini API
    # ============================================
    GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"  # Get from https://makersuite.google.com/app/apikey
    genai.configure(api_key=GEMINI_API_KEY)
    
    # ============================================
    # STEP 2: Connect to MCP Server
    # ============================================
    # Option A: Remote MCP server (HTTP/SSE)
    client = MCPClient.remote(
        base_url="https://your-mcp-server.com/mcp",  # Your MCP server URL
        adapter="gemini",  # Use Gemini adapter
        headers={"Authorization": "Bearer YOUR_TOKEN"}  # Optional: if auth required
    )
    
    # Option B: Local MCP server (stdio)
    # client = MCPClient.local(
    #     command=["python", "-m", "examples.demo_mcp_server.simple_server"],
    #     adapter="gemini"
    # )
    
    try:
        # ============================================
        # STEP 3: Connect and Discover Tools
        # ============================================
        print("🔌 Connecting to MCP server...")
        server_info = await client.connect()
        print(f"✅ Connected to: {server_info.name} v{server_info.version}")
        print(f"   Protocol: {server_info.protocol_version}\n")
        
        # ============================================
        # STEP 4: Get Tools in Gemini Format
        # ============================================
        tools = client.get_tools()
        print(f"📋 Discovered {len(tools)} tools:")
        for tool in tools:
            tool_name = tool.get("name", "unknown")
            tool_desc = tool.get("description", "No description")
            print(f"   - {tool_name}: {tool_desc}")
        print()
        
        # ============================================
        # STEP 5: Initialize Gemini Model with Tools
        # ============================================
        print("🤖 Initializing Gemini 2.5 Flash with tools...")
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",  # or "gemini-2.0-flash-exp"
            tools=tools  # Pass MCP tools to Gemini
        )
        print("✅ Model initialized\n")
        
        # ============================================
        # STEP 6: Start Chat Session
        # ============================================
        chat = model.start_chat()
        
        # ============================================
        # STEP 7: Send User Message
        # ============================================
        user_message = "Use the calculator tool to multiply 15 by 23"
        print(f"👤 User: {user_message}")
        
        response = chat.send_message(user_message)
        
        # ============================================
        # STEP 8: Handle Tool Calls (Loop)
        # ============================================
        max_iterations = 10  # Prevent infinite loops
        iteration = 0
        
        while iteration < max_iterations:
            # Check for tool calls in Gemini response
            tool_calls = client.parse_tool_calls(response)
            
            if not tool_calls:
                # No tool calls - we have the final answer!
                print(f"\n🤖 Assistant: {response.text}")
                break
            
            # Execute all tool calls
            print(f"\n🔧 Found {len(tool_calls)} tool call(s):")
            tool_results = []
            
            for tool_call in tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["arguments"]
                
                print(f"   Executing: {tool_name}")
                print(f"   Arguments: {tool_args}")
                
                # Execute tool via MCP
                result = await client.call_tool(tool_name, tool_args)
                
                # Extract text from result
                result_text = ""
                for item in result.content:
                    if item.get("type") == "text":
                        result_text += item.get("text", "")
                
                if result.is_error:
                    result_text = f"Error: {result_text}"
                    print(f"   ❌ Result: {result_text}")
                else:
                    print(f"   ✅ Result: {result_text}")
                
                # Format result for Gemini
                tool_result = client.format_tool_result(tool_name, result)
                tool_results.append(tool_result)
            
            # Send tool results back to Gemini
            print("\n📤 Sending tool results to Gemini...")
            response = chat.send_message(tool_results)
            
            iteration += 1
        
        if iteration >= max_iterations:
            print("\n⚠️  Reached maximum iterations. Final response:")
            print(f"🤖 Assistant: {response.text}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # ============================================
        # STEP 9: Cleanup
        # ============================================
        await client.disconnect()
        print("\n✅ Disconnected from MCP server")


async def interactive_chat():
    """Interactive chat example with Gemini + MCP tools."""
    
    GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
    genai.configure(api_key=GEMINI_API_KEY)
    
    client = MCPClient.remote(
        base_url="https://your-mcp-server.com/mcp",
        adapter="gemini"
    )
    
    try:
        await client.connect()
        tools = client.get_tools()
        
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=tools
        )
        
        chat = model.start_chat()
        
        print("💬 Interactive Chat with Gemini + MCP Tools")
        print("Type 'quit' to exit\n")
        
        while True:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            if not user_input:
                continue
            
            # Send message and handle tool calls
            response = chat.send_message(user_input)
            
            max_iterations = 10
            for _ in range(max_iterations):
                tool_calls = client.parse_tool_calls(response)
                if not tool_calls:
                    break
                
                tool_results = []
                for tool_call in tool_calls:
                    result = await client.call_tool(
                        tool_call["name"],
                        tool_call["arguments"]
                    )
                    formatted = client.format_tool_result(
                        tool_call["name"],
                        result
                    )
                    tool_results.append(formatted)
                
                response = chat.send_message(tool_results)
            
            print(f"Assistant: {response.text}\n")
    
    finally:
        await client.disconnect()


if __name__ == "__main__":
    # Run basic example
    print("=" * 60)
    print("Gemini 2.5 Flash + MCP Runtime Example")
    print("=" * 60)
    print()
    
    # Uncomment one of these:
    asyncio.run(gemini_mcp_example())
    
    # Or run interactive chat:
    # asyncio.run(interactive_chat())

