"""Example: Custom Adapter for Structured Output

This example shows how to create a custom adapter that:
1. Formats tool results in your custom structure
2. Adds metadata and logging
3. Customizes how results are sent back to Gemini
"""

import asyncio
import google.generativeai as genai
from runtime import MCPClient
from runtime.adapter.gemini import GeminiAdapter
from schemas.mcp_types import ToolExecutionResult
from typing import Dict, Any, List
from datetime import datetime


class StructuredOutputAdapter(GeminiAdapter):
    """Custom adapter that formats outputs in a structured way."""
    
    def __init__(self, include_metadata: bool = True):
        super().__init__()
        self.include_metadata = include_metadata
        self.execution_count = 0
    
    def format_tool_result(
        self,
        tool_name: str,
        result: ToolExecutionResult
    ) -> Dict[str, Any]:
        """Format tool result with custom structure.
        
        This is where you customize how results are formatted
        before sending back to Gemini.
        """
        self.execution_count += 1
        
        # Extract text content
        text_parts = []
        for item in result.content:
            if item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        
        result_text = "\n".join(text_parts) if text_parts else ""
        
        # Build your custom structure
        structured_response = {
            "result": result_text,
            "status": "success" if not result.is_error else "error",
            "tool": tool_name,
            "execution_id": self.execution_count,
        }
        
        # Add metadata if requested
        if self.include_metadata:
            structured_response["metadata"] = {
                "executed_at": datetime.now().isoformat(),
                "content_items": len(result.content),
                "has_error": result.is_error
            }
        
        # Return in Gemini-compatible format
        return {
            "function_response": {
                "name": tool_name,
                "response": structured_response
            }
        }


class VerboseAdapter(GeminiAdapter):
    """Adapter that adds verbose formatting to results."""
    
    def format_tool_result(
        self,
        tool_name: str,
        result: ToolExecutionResult
    ) -> Dict[str, Any]:
        """Add verbose formatting."""
        # Get base result
        base_result = super().format_tool_result(tool_name, result)
        
        # Extract response data
        response_data = base_result.get("function_response", {}).get("response", {})
        result_text = response_data.get("result", "")
        
        # Create verbose format
        verbose_result = f"""
        ┌─ Tool Execution Result ──────────────────────
        │ Tool: {tool_name}
        │ Status: {'✅ Success' if not result.is_error else '❌ Error'}
        │ Result: {result_text}
        └──────────────────────────────────────────────
        """
        
        return {
            "function_response": {
                "name": tool_name,
                "response": {
                    "result": verbose_result.strip(),
                    "raw_result": result_text
                }
            }
        }


async def example_with_custom_adapter():
    """Example using custom adapter."""
    
    # Configure Gemini
    genai.configure(api_key="YOUR_GEMINI_API_KEY")
    
    # Create custom adapter
    custom_adapter = StructuredOutputAdapter(include_metadata=True)
    
    # Create client with custom adapter
    client = MCPClient.remote(
        base_url="https://your-mcp-server.com/mcp",
        adapter=custom_adapter  # Use custom adapter
    )
    
    try:
        await client.connect()
        tools = client.get_tools()
        
        # Create model with custom system prompt
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=tools,
            system_instruction="""
            You are a helpful assistant with access to tools.
            When using tools, explain what you're doing.
            Format your responses clearly and professionally.
            """
        )
        
        chat = model.start_chat()
        
        # Your custom user prompt
        user_message = """
        Please use the calculator tool to solve:
        1. Multiply 15 by 23
        2. Add 100 to the result
        3. Divide by 5
        
        Show each step clearly.
        """
        
        print(f"👤 User: {user_message.strip()}\n")
        
        response = chat.send_message(user_message)
        
        # Handle tool calls
        max_iterations = 10
        for iteration in range(max_iterations):
            tool_calls = client.parse_tool_calls(response)
            
            if not tool_calls:
                break
            
            print(f"\n🔧 Iteration {iteration + 1}: Found {len(tool_calls)} tool call(s)")
            
            tool_results = []
            for tool_call in tool_calls:
                print(f"   Executing: {tool_call['name']}")
                print(f"   Arguments: {tool_call['arguments']}")
                
                result = await client.call_tool(
                    tool_call["name"],
                    tool_call["arguments"]
                )
                
                # This uses our custom formatting!
                formatted = client.format_tool_result(
                    tool_call["name"],
                    result
                )
                
                print(f"   ✅ Result formatted with custom adapter")
                tool_results.append(formatted)
            
            response = chat.send_message(tool_results)
        
        print(f"\n🤖 Assistant: {response.text}")
        print(f"\n📊 Total tool executions: {custom_adapter.execution_count}")
        
    finally:
        await client.disconnect()


async def example_with_verbose_adapter():
    """Example using verbose adapter."""
    
    genai.configure(api_key="YOUR_GEMINI_API_KEY")
    
    # Use verbose adapter
    verbose_adapter = VerboseAdapter()
    
    client = MCPClient.remote(
        base_url="https://your-mcp-server.com/mcp",
        adapter=verbose_adapter
    )
    
    await client.connect()
    
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools()
    )
    
    chat = model.start_chat()
    response = chat.send_message("Calculate 10 * 20")
    
    # Tool results will be formatted verbosely
    tool_calls = client.parse_tool_calls(response)
    for tool_call in tool_calls:
        result = await client.call_tool(
            tool_call["name"],
            tool_call["arguments"]
        )
        formatted = client.format_tool_result(
            tool_call["name"],
            result
        )
        # formatted will have verbose structure
        response = chat.send_message(formatted)
    
    print(response.text)
    await client.disconnect()


if __name__ == "__main__":
    print("=" * 60)
    print("Custom Adapter Example")
    print("=" * 60)
    print()
    
    # Run example
    asyncio.run(example_with_custom_adapter())

