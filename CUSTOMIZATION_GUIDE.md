# Customization Guide: Prompts and Structured Output

Complete guide for customizing prompts, adapters, and structured output formats.

## Navigation

- **[← Main README](README.md)** - Overview and API reference
- **[Gemini Integration Guide →](GEMINI_INTEGRATION_GUIDE.md)** - Gemini 2.5 Flash setup
- **[Quick Answer →](QUICK_ANSWER.md)** - Understanding control and responsibilities
- **[Examples →](examples/)** - Working code examples
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions

## Table of Contents

- [What mcp-runtime Does vs What You Control](#what-mcp-runtime-does-vs-what-you-control)
- [Customizing Prompts](#customizing-prompts)
- [Customizing Structured Output](#customizing-structured-output)
- [Complete Custom Example](#complete-custom-example)
- [Customizing Tool Descriptions](#customizing-tool-descriptions)
- [Summary](#summary)

## What mcp-runtime Does vs What You Control

### What mcp-runtime Handles:
- **Tool Discovery**: Connects to MCP server and discovers tools
- **Tool Format Conversion**: Converts MCP tools to LLM-compatible format
- **Tool Call Parsing**: Extracts tool calls from LLM responses
- **Tool Result Formatting**: Formats tool execution results for LLM

### What mcp-runtime Does NOT Handle:
- **Model Initialization**: You create the Gemini model yourself
- **Prompt Sending**: You send prompts/messages to the model
- **Conversation Management**: You manage chat history and flow
- **Response Handling**: You handle the model's responses

**In summary: mcp-runtime is a bridge between MCP tools and your LLM, but YOU control the LLM interaction.**

## Customizing Prompts

Since you control the model interaction, you have **full control** over prompts:

### Example 1: Adding System Prompt

```python
import google.generativeai as genai
from runtime import MCPClient

async def custom_prompt_example():
    genai.configure(api_key="YOUR_KEY")
    client = MCPClient.remote(base_url="...", adapter="gemini")
    await client.connect()
    
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools(),
        system_instruction="You are a helpful assistant with access to tools. " +
                          "Always explain what you're doing when using tools."
    )
    
    chat = model.start_chat()
    
    # Your custom user prompt
    response = chat.send_message(
        "Please use the calculator to solve: (15 * 23) + (10 / 2)"
    )
    
    # Handle tool calls...
```

### Example 2: Custom Prompt Templates

```python
class CustomPromptManager:
    def __init__(self, client: MCPClient):
        self.client = client
        self.model = None
        self.chat = None
    
    async def initialize(self):
        await self.client.connect()
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            tools=self.client.get_tools(),
            system_instruction=self._get_system_prompt()
        )
        self.chat = self.model.start_chat()
    
    def _get_system_prompt(self) -> str:
        """Your custom system prompt."""
        return """
        You are an expert assistant with access to powerful tools.
        
        Guidelines:
        - Always think step by step
        - Explain your reasoning before using tools
        - Provide clear, structured responses
        - If a tool fails, suggest alternatives
        """
    
    def format_user_query(self, query: str, context: dict = None) -> str:
        """Customize how user queries are formatted."""
        if context:
            return f"""
            Context: {context}
            
            User Query: {query}
            
            Please respond using available tools if needed.
            """
        return query
    
    async def ask(self, query: str, context: dict = None):
        """Send custom formatted query."""
        formatted_query = self.format_user_query(query, context)
        response = self.chat.send_message(formatted_query)
        
        # Handle tool calls...
        return response
```

### Example 3: Multi-Turn Conversation with Custom Prompts

```python
async def conversation_with_custom_prompts():
    client = MCPClient.remote(base_url="...", adapter="gemini")
    await client.connect()
    
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools()
    )
    
    # Build custom conversation history
    history = [
        {
            "role": "user",
            "parts": ["I need help with calculations. Please be precise and show your work."]
        },
        {
            "role": "model",
            "parts": ["I'll help you with calculations. I have access to a calculator tool."]
        }
    ]
    
    chat = model.start_chat(history=history)
    
    # Your custom prompts
    prompts = [
        "Calculate 15 * 23",
        "Now add 100 to that result",
        "Finally, divide by 5"
    ]
    
    for prompt in prompts:
        response = chat.send_message(prompt)
        # Handle tool calls...
        print(f"Response: {response.text}")
```

## Customizing Structured Output

You can customize how tool results are formatted by:

### Option 1: Subclass the Adapter (Recommended)

```python
from runtime.adapter.gemini import GeminiAdapter
from schemas.mcp_types import ToolExecutionResult
from typing import Dict, Any

class CustomGeminiAdapter(GeminiAdapter):
    """Custom adapter with modified output formatting."""
    
    def format_tool_result(
        self, 
        tool_name: str, 
        result: ToolExecutionResult
    ) -> Dict[str, Any]:
        """Custom format for tool results.
        
        Override this to change how results are structured.
        """
        # Call parent to get base formatting
        base_result = super().format_tool_result(tool_name, result)
        
        # Extract content
        response_data = base_result.get("function_response", {}).get("response", {})
        
        # Customize the response structure
        custom_response = {
            "tool_name": tool_name,
            "success": not result.is_error,
            "data": response_data.get("result", ""),
            "metadata": {
                "timestamp": "2024-01-01T00:00:00Z",  # Add your metadata
                "execution_time": "0.123s",  # Example
            }
        }
        
        # Return in Gemini format
        return {
            "function_response": {
                "name": tool_name,
                "response": custom_response
            }
        }
    
    def parse_tool_call(self, llm_response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Customize tool call parsing if needed."""
        # Call parent for basic parsing
        tool_calls = super().parse_tool_call(llm_response)
        
        # Add custom processing
        for tool_call in tool_calls:
            # Add metadata or transform arguments
            tool_call["_metadata"] = {
                "parsed_at": "2024-01-01T00:00:00Z"
            }
        
        return tool_calls

# Usage
async def use_custom_adapter():
    from runtime import MCPClient
    
    # Create custom adapter
    custom_adapter = CustomGeminiAdapter()
    
    # Use with client (you'll need to modify client creation)
    # For now, you can use it directly:
    client = MCPClient.remote(
        base_url="...",
        adapter=custom_adapter  # Pass adapter instance
    )
    
    await client.connect()
    # ... rest of your code
```

### Option 2: Post-Process Results

```python
async def custom_result_processing():
    client = MCPClient.remote(base_url="...", adapter="gemini")
    await client.connect()
    
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools()
    )
    
    chat = model.start_chat()
    response = chat.send_message("Use calculator to multiply 15 by 23")
    
    tool_calls = client.parse_tool_calls(response)
    
    for tool_call in tool_calls:
        # Execute tool
        result = await client.call_tool(
            tool_call["name"],
            tool_call["arguments"]
        )
        
        # Custom formatting BEFORE sending to Gemini
        custom_formatted = format_result_custom(result, tool_call["name"])
        
        # Send custom formatted result
        response = chat.send_message(custom_formatted)

def format_result_custom(result: ToolExecutionResult, tool_name: str) -> Dict[str, Any]:
    """Your custom formatting function."""
    # Extract text content
    text_content = ""
    for item in result.content:
        if item.get("type") == "text":
            text_content += item.get("text", "")
    
    # Your custom structure
    return {
        "function_response": {
            "name": tool_name,
            "response": {
                "result": text_content,
                "formatted": f"Tool '{tool_name}' returned: {text_content}",
                "status": "success" if not result.is_error else "error",
                "custom_field": "your_value"
            }
        }
    }
```

### Option 3: Custom Response Schema

```python
from typing import TypedDict

class CustomToolResponse(TypedDict):
    """Your custom response structure."""
    tool_name: str
    result: str
    status: str
    metadata: dict
    formatted_output: str

class StructuredOutputAdapter(GeminiAdapter):
    """Adapter that returns structured output."""
    
    def format_tool_result(
        self,
        tool_name: str,
        result: ToolExecutionResult
    ) -> Dict[str, Any]:
        """Format with your custom structure."""
        # Extract content
        text_parts = []
        for item in result.content:
            if item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        
        result_text = "\n".join(text_parts)
        
        # Create custom structured response
        custom_response: CustomToolResponse = {
            "tool_name": tool_name,
            "result": result_text,
            "status": "success" if not result.is_error else "error",
            "metadata": {
                "content_items": len(result.content),
                "has_error": result.is_error
            },
            "formatted_output": f"[{tool_name}] {result_text}"
        }
        
        # Return in Gemini format
        return {
            "function_response": {
                "name": tool_name,
                "response": custom_response
            }
        }
```

## Complete Custom Example

```python
import asyncio
import google.generativeai as genai
from runtime import MCPClient
from runtime.adapter.gemini import GeminiAdapter
from schemas.mcp_types import ToolExecutionResult
from typing import Dict, Any, List
from datetime import datetime

class MyCustomAdapter(GeminiAdapter):
    """Fully customized adapter for your use case."""
    
    def __init__(self, custom_config: dict = None):
        super().__init__()
        self.custom_config = custom_config or {}
        self.execution_log = []
    
    def format_tool_result(
        self,
        tool_name: str,
        result: ToolExecutionResult
    ) -> Dict[str, Any]:
        """Custom formatting with logging and metadata."""
        # Log execution
        self.execution_log.append({
            "tool": tool_name,
            "timestamp": datetime.now().isoformat(),
            "success": not result.is_error
        })
        
        # Extract and format content
        content_parts = []
        for item in result.content:
            if item.get("type") == "text":
                text = item.get("text", "")
                # Apply custom formatting
                if self.custom_config.get("add_prefix"):
                    text = f"[{tool_name}] {text}"
                content_parts.append(text)
        
        result_text = "\n".join(content_parts)
        
        # Build custom response structure
        response_data = {
            "result": result_text,
            "status": "success" if not result.is_error else "error",
            "tool_name": tool_name,
            "execution_id": len(self.execution_log),
        }
        
        # Add custom fields
        if self.custom_config.get("include_metadata"):
            response_data["metadata"] = {
                "executed_at": datetime.now().isoformat(),
                "content_items": len(result.content)
            }
        
        return {
            "function_response": {
                "name": tool_name,
                "response": response_data
            }
        }
    
    def parse_tool_call(
        self,
        llm_response: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Custom parsing with validation."""
        # Use parent parsing
        tool_calls = super().parse_tool_call(llm_response)
        
        # Add custom validation/transformation
        validated_calls = []
        for tool_call in tool_calls:
            # Validate arguments
            if self._validate_tool_call(tool_call):
                validated_calls.append(tool_call)
            else:
                print(f"Warning: Invalid tool call: {tool_call}")
        
        return validated_calls
    
    def _validate_tool_call(self, tool_call: Dict[str, Any]) -> bool:
        """Your custom validation logic."""
        if not tool_call.get("name"):
            return False
        if not isinstance(tool_call.get("arguments"), dict):
            return False
        return True

# Usage
async def main():
    genai.configure(api_key="YOUR_KEY")
    
    # Create custom adapter with config
    custom_adapter = MyCustomAdapter(custom_config={
        "add_prefix": True,
        "include_metadata": True
    })
    
    # Create client with custom adapter
    client = MCPClient.remote(
        base_url="https://your-server.com/mcp",
        adapter=custom_adapter  # Use custom adapter
    )
    
    await client.connect()
    
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=client.get_tools(),
        system_instruction="You are a helpful assistant. Always format responses clearly."
    )
    
    chat = model.start_chat()
    
    # Your custom prompt
    response = chat.send_message(
        "Please calculate 15 * 23 and format the result nicely."
    )
    
    # Handle tool calls with custom formatting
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
    print(f"\nExecution log: {custom_adapter.execution_log}")
    
    await client.disconnect()

asyncio.run(main())
```

## Customizing Tool Descriptions

You can also modify tool descriptions before passing to the model:

```python
async def customize_tool_descriptions():
    client = MCPClient.remote(base_url="...", adapter="gemini")
    await client.connect()
    
    # Get tools
    tools = client.get_tools()
    
    # Customize tool descriptions
    for tool in tools:
        original_desc = tool.get("description", "")
        tool["description"] = f"""
        {original_desc}
        
        Usage Notes:
        - Always provide clear arguments
        - Results are returned in structured format
        """
    
    # Create model with customized tools
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        tools=tools  # Customized tools
    )
```

## Summary

**What You Control:**
- Model initialization and configuration
- All prompts and messages
- Conversation flow and history
- Response handling
- Tool result formatting (via custom adapter)
- Tool call parsing (via custom adapter)

**What mcp-runtime Provides:**
- Tool discovery and conversion
- Default formatting (can be overridden)
- Default parsing (can be overridden)
- Tool execution

**To Customize:**
1. **Prompts**: Just modify your messages/prompts - you have full control
2. **Output Format**: Subclass `GeminiAdapter` and override `format_tool_result()`
3. **Parsing**: Subclass `GeminiAdapter` and override `parse_tool_call()`
4. **Tool Descriptions**: Modify tools list before passing to model

---

## Related Documentation

- **[← Main README](README.md)** - Overview and API reference
- **[Gemini Integration Guide →](GEMINI_INTEGRATION_GUIDE.md)** - Complete Gemini setup
- **[Quick Answer →](QUICK_ANSWER.md)** - Understanding control and responsibilities
- **[Custom Adapter Example →](examples/custom_adapter_example.py)** - Working code
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions

## Quick Links

| Topic | Link |
|-------|------|
| Main Documentation | [README.md](README.md) |
| Gemini Integration | [GEMINI_INTEGRATION_GUIDE.md](GEMINI_INTEGRATION_GUIDE.md) |
| Quick Reference | [QUICK_ANSWER.md](QUICK_ANSWER.md) |
| Installation | [INSTALL_TEST.md](INSTALL_TEST.md) |
| Deployment | [DEPLOY.md](DEPLOY.md) |

