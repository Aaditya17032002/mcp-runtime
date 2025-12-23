# Quick Answer: Who Controls What?

Quick reference guide explaining what you control vs what mcp-runtime handles.

## Navigation

- **[← Main README](README.md)** - Overview and API reference
- **[Gemini Integration Guide →](GEMINI_INTEGRATION_GUIDE.md)** - Complete Gemini setup
- **[Customization Guide →](CUSTOMIZATION_GUIDE.md)** - Custom adapters and prompts
- **[Examples →](examples/)** - Working code examples
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions

## Your Question: Does mcp-runtime handle model calling and prompts?

## Answer: NO - You Control Everything!

### What YOU Control (100%):
- **Model Creation**: You create `genai.GenerativeModel()` yourself
- **Prompts**: You send all messages/prompts to Gemini
- **System Instructions**: You set `system_instruction` parameter
- **Conversation History**: You manage `chat.start_chat(history=...)`
- **Message Flow**: You control when/what to send
- **Response Handling**: You handle all responses from Gemini

### What mcp-runtime Provides (Helper Functions):
- **Tool Discovery**: Gets tools from MCP server
- **Tool Formatting**: Converts tools to Gemini format
- **Tool Call Parsing**: Extracts tool calls from responses (helper)
- **Result Formatting**: Formats tool results (helper, can customize)

## Example: Who Does What

```python
# YOU do this:
import google.generativeai as genai
genai.configure(api_key="YOUR_KEY")  # ← YOU configure

# mcp-runtime helps here:
from runtime import MCPClient
client = MCPClient.remote(..., adapter="gemini")
await client.connect()
tools = client.get_tools()  # ← mcp-runtime gets tools

# YOU do this:
model = genai.GenerativeModel(  # ← YOU create model
    model_name="gemini-2.5-flash",
    tools=tools,
    system_instruction="Your custom prompt here"  # ← YOU control prompt
)

# YOU do this:
chat = model.start_chat()  # ← YOU start chat
response = chat.send_message("Your message")  # ← YOU send prompt

# mcp-runtime helps here:
tool_calls = client.parse_tool_calls(response)  # ← Helper function

# YOU do this:
for tool_call in tool_calls:
    result = await client.call_tool(...)  # ← Execute tool
    
    # mcp-runtime helps here (but you can customize):
    formatted = client.format_tool_result(...)  # ← Helper function
    
    # YOU do this:
    response = chat.send_message(formatted)  # ← YOU send back to Gemini
```

## Customizing Prompts

**You have FULL control** - just modify your messages:

```python
# Custom system prompt
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    tools=tools,
    system_instruction="Your custom system prompt here"
)

# Custom user messages
chat.send_message("Your custom prompt with instructions")
```

## Customizing Structured Output

**Override the adapter** to change output format:

```python
from runtime.adapter.gemini import GeminiAdapter

class MyCustomAdapter(GeminiAdapter):
    def format_tool_result(self, tool_name, result):
        # Your custom formatting here
        return {
            "function_response": {
                "name": tool_name,
                "response": {
                    "result": "...",
                    "your_custom_field": "..."
                }
            }
        }

# Use custom adapter
client = MCPClient.remote(
    base_url="...",
    adapter=MyCustomAdapter()  # Your custom adapter
)
```

## Summary

| Aspect | Who Controls? |
|--------|---------------|
| Model Creation | **YOU** |
| Prompts/Messages | **YOU** |
| System Instructions | **YOU** |
| Conversation Flow | **YOU** |
| Tool Discovery | mcp-runtime (helper) |
| Tool Formatting | mcp-runtime (can customize) |
| Result Formatting | mcp-runtime (can customize) |

**Bottom Line**: mcp-runtime is a **helper library** that bridges MCP tools with Gemini. You control all LLM interactions, prompts, and can customize output formatting.

---

## Related Documentation

- **[← Main README](README.md)** - Overview and API reference
- **[Gemini Integration Guide →](GEMINI_INTEGRATION_GUIDE.md)** - Complete Gemini setup
- **[Customization Guide →](CUSTOMIZATION_GUIDE.md)** - Detailed customization examples
- **[Custom Adapter Example →](examples/custom_adapter_example.py)** - Working code
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions

## Quick Links

| Topic | Link |
|-------|------|
| Main Documentation | [README.md](README.md) |
| Gemini Integration | [GEMINI_INTEGRATION_GUIDE.md](GEMINI_INTEGRATION_GUIDE.md) |
| Customization | [CUSTOMIZATION_GUIDE.md](CUSTOMIZATION_GUIDE.md) |
| Installation | [INSTALL_TEST.md](INSTALL_TEST.md) |
| Deployment | [DEPLOY.md](DEPLOY.md) |

