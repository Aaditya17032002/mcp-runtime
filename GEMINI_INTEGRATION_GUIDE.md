# Using mcp-runtime with Gemini 2.5 Flash

Complete guide for integrating mcp-runtime with Google Gemini 2.5 Flash model.

## Navigation

- **[← Main README](README.md)** - Overview and quick start
- **[Customization Guide →](CUSTOMIZATION_GUIDE.md)** - Customize prompts and output
- **[Quick Answer →](QUICK_ANSWER.md)** - Understanding control and responsibilities
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions
- **[Deployment Guide →](DEPLOY.md)** - Publishing to PyPI

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Complete Example](#complete-example-chat-with-tool-execution)
- [Integration Patterns](#integration-patterns)
- [Key Features for Gemini 2.5 Flash](#key-features-for-gemini-25-flash)
- [API Reference](#api-reference)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)
- [Example: Full Chat Application](#example-full-chat-application)
- [Summary](#summary)

## Installation

```bash
# Install mcp-runtime with Gemini support
pip install mcp-runtime[gemini]

# Or install separately
pip install mcp-runtime
pip install google-generativeai
```

## Quick Start

### Basic Integration

```python
import asyncio
import google.generativeai as genai
from runtime import MCPClient

async def main():
    # 1. Configure Gemini API
    genai.configure(api_key="YOUR_GEMINI_API_KEY")
    
    # 2. Create MCP client with Gemini adapter
    client = MCPClient.remote(
        base_url="https://your-mcp-server.com/mcp",
        adapter="gemini"  # Use Gemini adapter
    )
    
    # 3. Connect to MCP server
    await client.connect()
    
    # 4. Get tools in Gemini format
    tools = client.get_tools()
    
    # 5. Initialize Gemini model with tools
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=tools  # Pass tools from MCP
    )
    
    # 6. Start chat and use tools
    chat = model.start_chat()
    response = chat.send_message("Use the calculator tool to multiply 15 by 23")
    
    # 7. Check for tool calls
    tool_calls = client.parse_tool_calls(response)
    
    if tool_calls:
        # Execute tools and send results back
        for tool_call in tool_calls:
            result = await client.call_tool(
                tool_call["name"],
                tool_call["arguments"]
            )
            # Format result for Gemini
            tool_result = client.format_tool_result(
                tool_call["name"],
                result
            )
            # Send result back to Gemini
            response = chat.send_message(tool_result)
    
    print(response.text)
    
    await client.disconnect()

asyncio.run(main())
```

## Complete Example: Chat with Tool Execution

```python
import asyncio
import google.generativeai as genai
from runtime import MCPClient

async def chat_with_tools():
    """Complete example showing Gemini 2.5 Flash with MCP tools."""
    
    # Step 1: Configure Gemini
    GEMINI_API_KEY = "YOUR_API_KEY_HERE"
    genai.configure(api_key=GEMINI_API_KEY)
    
    # Step 2: Connect to MCP server
    client = MCPClient.remote(
        base_url="https://your-mcp-server.com/mcp",
        adapter="gemini",
        headers={"Authorization": "Bearer YOUR_TOKEN"}  # Optional
    )
    
    try:
        # Step 3: Connect and discover tools
        print("Connecting to MCP server...")
        server_info = await client.connect()
        print(f"Connected to: {server_info.name}")
        
        # Step 4: Get tools in Gemini format
        tools = client.get_tools()
        print(f"Found {len(tools)} tools")
        
        # Step 5: Initialize Gemini model with tools
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=tools
        )
        
        # Step 6: Start conversation
        chat = model.start_chat()
        
        # Step 7: Send user message
        user_message = "Calculate 15 * 23 using the calculator tool"
        print(f"\nUser: {user_message}")
        
        response = chat.send_message(user_message)
        
        # Step 8: Handle tool calls (loop until no more tool calls)
        max_iterations = 10
        iteration = 0
        
        while iteration < max_iterations:
            # Check for tool calls in response
            tool_calls = client.parse_tool_calls(response)
            
            if not tool_calls:
                # No more tool calls, we have final answer
                print(f"\nAssistant: {response.text}")
                break
            
            # Execute all tool calls
            tool_results = []
            for tool_call in tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["arguments"]
                
                print(f"\nExecuting tool: {tool_name} with args: {tool_args}")
                
                # Execute tool via MCP
                result = await client.call_tool(tool_name, tool_args)
                
                # Format result for Gemini
                tool_result = client.format_tool_result(tool_name, result)
                tool_results.append(tool_result)
            
            # Send tool results back to Gemini
            print("Sending tool results to Gemini...")
            response = chat.send_message(tool_results)
            
            iteration += 1
        
    finally:
        await client.disconnect()
        print("\nDisconnected")

# Run the example
asyncio.run(chat_with_tools())
```

## Integration Patterns

### Pattern 1: Simple Tool Execution

```python
import asyncio
import google.generativeai as genai
from runtime import MCPClient

async def simple_example():
    # Setup
    genai.configure(api_key="YOUR_KEY")
    client = MCPClient.remote(
        base_url="https://server.com/mcp",
        adapter="gemini"
    )
    await client.connect()
    
    # Get tools and create model
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools()
    )
    
    # Use model
    chat = model.start_chat()
    response = chat.send_message("Your question here")
    
    # Handle tool calls if any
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
        response = chat.send_message(formatted)
    
    print(response.text)
    await client.disconnect()
```

### Pattern 2: With Conversation History

```python
async def with_history():
    genai.configure(api_key="YOUR_KEY")
    client = MCPClient.remote(
        base_url="https://server.com/mcp",
        adapter="gemini"
    )
    await client.connect()
    
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools()
    )
    
    # Build conversation history
    history = [
        {"role": "user", "parts": ["Hello!"]},
        {"role": "model", "parts": ["Hi there!"]},
    ]
    
    chat = model.start_chat(history=history)
    
    # Continue conversation
    response = chat.send_message("Use calculator to add 10 and 20")
    
    # Handle tool calls...
    await client.disconnect()
```

### Pattern 3: Local MCP Server

```python
async def local_server():
    # Connect to local MCP server (stdio)
    client = MCPClient.local(
        command=["python", "-m", "my_mcp_server"],
        adapter="gemini"
    )
    
    await client.connect()
    
    # Rest is the same...
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools()
    )
    # ...
```

## Key Features for Gemini 2.5 Flash

### 1. Automatic Schema Cleaning
The Gemini adapter automatically cleans JSON schemas to remove unsupported fields:
- Removes `default`, `examples`, `$schema`, `$id`, etc.
- Handles nested schemas recursively
- Ensures proper object structure

### 2. Tool Call Parsing
Supports both response formats:
- **Protobuf format** (Gemini 2.5 Flash native)
- **Dict format** (parsed responses)

```python
# Automatically handles both formats
tool_calls = client.parse_tool_calls(response)
# Returns: [{"name": "tool_name", "arguments": {...}}]
```

### 3. Tool Result Formatting
Automatically formats tool results for Gemini:

```python
result = await client.call_tool("calculator", {"a": 5, "b": 3})
formatted = client.format_tool_result("calculator", result)
# Returns: {"function_response": {"name": "calculator", "response": {...}}}
```

### 4. Robust Error Handling
- Handles missing arguments gracefully
- Type coercion (string numbers → integers)
- Continues execution on non-critical errors

## API Reference

### MCPClient Methods

```python
# Connect to server
await client.connect()

# Get tools in Gemini format
tools = client.get_tools()
# Returns: List[Dict] compatible with genai.GenerativeModel

# Parse tool calls from Gemini response
tool_calls = client.parse_tool_calls(gemini_response)
# Returns: [{"name": str, "arguments": dict}]

# Execute tool
result = await client.call_tool(tool_name, arguments)
# Returns: ToolExecutionResult

# Format tool result for Gemini
formatted = client.format_tool_result(tool_name, result)
# Returns: Dict compatible with Gemini API

# Disconnect
await client.disconnect()
```

### Gemini Model Integration

```python
import google.generativeai as genai

# Configure API
genai.configure(api_key="YOUR_KEY")

# Create model with MCP tools
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",  # or "gemini-2.0-flash-exp"
    tools=client.get_tools()  # From MCP client
)

# Start chat
chat = model.start_chat()

# Send message
response = chat.send_message("Your message")

# Send tool results
response = chat.send_message(tool_results)  # List of formatted results
```

## Troubleshooting

### Issue: "No tools available"
**Solution:** Make sure you call `await client.connect()` before `client.get_tools()`

### Issue: "Schema validation failed"
**Solution:** The adapter automatically cleans schemas. If issues persist, check your MCP server's tool schemas.

### Issue: "Tool calls not detected"
**Solution:** Use `client.parse_tool_calls(response)` - it handles both protobuf and dict formats.

### Issue: "Session ID not available"
**Solution:** Check your MCP server URL and authentication headers.

## Best Practices

1. **Always use async/await** - All MCP operations are async
2. **Handle tool calls in a loop** - Gemini may need multiple tool calls
3. **Format tool results properly** - Use `client.format_tool_result()`
4. **Disconnect when done** - Call `await client.disconnect()`
5. **Use try/finally** - Ensure cleanup even on errors

## Example: Full Chat Application

```python
import asyncio
import google.generativeai as genai
from runtime import MCPClient

class GeminiMCPChat:
    def __init__(self, gemini_key: str, mcp_url: str):
        genai.configure(api_key=gemini_key)
        self.client = MCPClient.remote(
            base_url=mcp_url,
            adapter="gemini"
        )
        self.model = None
        self.chat = None
    
    async def initialize(self):
        await self.client.connect()
        tools = self.client.get_tools()
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=tools
        )
        self.chat = self.model.start_chat()
    
    async def send_message(self, user_message: str) -> str:
        response = self.chat.send_message(user_message)
        
        # Handle tool calls
        max_iterations = 10
        for _ in range(max_iterations):
            tool_calls = self.client.parse_tool_calls(response)
            if not tool_calls:
                break
            
            tool_results = []
            for tool_call in tool_calls:
                result = await self.client.call_tool(
                    tool_call["name"],
                    tool_call["arguments"]
                )
                formatted = self.client.format_tool_result(
                    tool_call["name"],
                    result
                )
                tool_results.append(formatted)
            
            response = self.chat.send_message(tool_results)
        
        return response.text
    
    async def close(self):
        await self.client.disconnect()

# Usage
async def main():
    chat = GeminiMCPChat(
        gemini_key="YOUR_KEY",
        mcp_url="https://server.com/mcp"
    )
    
    await chat.initialize()
    
    response = await chat.send_message("Calculate 10 * 20")
    print(response)
    
    await chat.close()

asyncio.run(main())
```

## Summary

**To use mcp-runtime with Gemini 2.5 Flash:**

1. Install: `pip install mcp-runtime[gemini]`
2. Create client: `MCPClient.remote(..., adapter="gemini")`
3. Connect: `await client.connect()`
4. Get tools: `tools = client.get_tools()`
5. Create model: `genai.GenerativeModel(model_name="gemini-2.5-flash", tools=tools)`
6. Parse tool calls: `client.parse_tool_calls(response)`
7. Format results: `client.format_tool_result(name, result)`

The adapter handles all the complexity of schema cleaning, tool call parsing, and result formatting automatically!

---

## Related Documentation

- **[← Main README](README.md)** - Overview and API reference
- **[Customization Guide →](CUSTOMIZATION_GUIDE.md)** - Custom adapters and prompts
- **[Quick Answer →](QUICK_ANSWER.md)** - Understanding control and responsibilities
- **[Examples →](examples/)** - Working code examples
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions

## Quick Links

| Topic | Link |
|-------|------|
| Main Documentation | [README.md](README.md) |
| Customization | [CUSTOMIZATION_GUIDE.md](CUSTOMIZATION_GUIDE.md) |
| Quick Reference | [QUICK_ANSWER.md](QUICK_ANSWER.md) |
| Installation | [INSTALL_TEST.md](INSTALL_TEST.md) |
| Deployment | [DEPLOY.md](DEPLOY.md) |

## Important: What You Control vs What mcp-runtime Handles

### You Control:
- **Model Creation**: You create `genai.GenerativeModel()` yourself
- **Prompts**: You send all messages/prompts to the model
- **Conversation Flow**: You manage chat history and message flow
- **Response Handling**: You handle model responses

### mcp-runtime Handles:
- **Tool Discovery**: Connects to MCP and discovers tools
- **Tool Format Conversion**: Converts MCP tools to Gemini format
- **Tool Call Parsing**: Extracts tool calls from Gemini responses
- **Tool Result Formatting**: Formats tool results for Gemini

**In short: mcp-runtime is a bridge, but YOU control the LLM interaction.**

## Customizing Prompts and Output

See **[CUSTOMIZATION_GUIDE.md](CUSTOMIZATION_GUIDE.md)** for detailed examples on:
- Customizing prompts and system instructions
- Creating custom adapters for structured output
- Modifying tool result formatting
- Adding metadata and custom fields

## Related Documentation

- **[Main README](README.md)** - Overview and API reference
- **[Customization Guide](CUSTOMIZATION_GUIDE.md)** - Custom adapters and prompts
- **[Quick Answer](QUICK_ANSWER.md)** - Who controls what?
- **[Examples](examples/)** - Working code examples

