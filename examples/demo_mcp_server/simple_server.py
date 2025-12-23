"""Simple MCP server implementation.

This is a basic MCP server that implements the protocol directly
via stdio JSON-RPC. It demonstrates tools, resources, and prompts.
"""

import json
import sys
from typing import Any, Dict


class MCPServer:
    """Simple MCP server implementation."""
    
    def __init__(self):
        self.initialized = False
        self.tools = {
            "calculator": {
                "name": "calculator",
                "description": "Perform a calculation",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "operation": {
                            "type": "string",
                            "enum": ["add", "subtract", "multiply", "divide"],
                            "description": "Operation to perform"
                        },
                        "a": {"type": "number", "description": "First number"},
                        "b": {"type": "number", "description": "Second number"}
                    },
                    "required": ["operation", "a", "b"]
                }
            },
            "echo": {
                "name": "echo",
                "description": "Echo text multiple times",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "Text to echo"},
                        "repeat": {"type": "integer", "description": "Number of times to repeat", "default": 1}
                    },
                    "required": ["text"]
                }
            }
        }
        
        self.resources = [
            {
                "uri": "file://{path}",
                "name": "file",
                "description": "Read a file from the filesystem",
                "mimeType": "text/plain"
            }
        ]
        
        self.prompts = [
            {
                "name": "greeting",
                "description": "Generate a greeting",
                "arguments": [
                    {"name": "name", "description": "Name to greet", "required": True},
                    {"name": "language", "description": "Language code", "required": False, "default": "en"}
                ]
            }
        ]
    
    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a JSON-RPC request."""
        method = request.get("method")
        params = request.get("params", {})
        request_id = request.get("id")
        
        try:
            if method == "initialize":
                return self.handle_initialize(params, request_id)
            elif method == "notifications/initialized":
                return None  # Notification, no response
            elif method == "tools/list":
                return self.handle_tools_list(request_id)
            elif method == "tools/call":
                return self.handle_tool_call(params, request_id)
            elif method == "resources/list":
                return self.handle_resources_list(request_id)
            elif method == "resources/read":
                return self.handle_resource_read(params, request_id)
            elif method == "prompts/list":
                return self.handle_prompts_list(request_id)
            elif method == "prompts/get":
                return self.handle_prompt_get(params, request_id)
            else:
                return self.error_response(-32601, "Method not found", request_id)
        except Exception as e:
            return self.error_response(-32603, f"Internal error: {e}", request_id)
    
    def handle_initialize(self, params: Dict[str, Any], request_id: Any) -> Dict[str, Any]:
        """Handle initialize request."""
        self.initialized = True
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "serverInfo": {
                    "name": "demo-mcp-server",
                    "version": "1.0.0"
                }
            }
        }
    
    def handle_tools_list(self, request_id: Any) -> Dict[str, Any]:
        """Handle tools/list request."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": list(self.tools.values())
            }
        }
    
    def handle_tool_call(self, params: Dict[str, Any], request_id: Any) -> Dict[str, Any]:
        """Handle tools/call request."""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name == "calculator":
            result = self.execute_calculator(arguments)
        elif tool_name == "echo":
            result = self.execute_echo(arguments)
        else:
            return self.error_response(-32602, f"Unknown tool: {tool_name}", request_id)
        
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(result)
                    }
                ],
                "isError": result.get("error") is not None
            }
        }
    
    def execute_calculator(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Execute calculator tool."""
        operation = args.get("operation")
        a = args.get("a")
        b = args.get("b")
        
        operations = {
            "add": lambda x, y: x + y,
            "subtract": lambda x, y: x - y,
            "multiply": lambda x, y: x * y,
            "divide": lambda x, y: x / y if y != 0 else None
        }
        
        if operation not in operations:
            return {"error": f"Unknown operation: {operation}", "result": None}
        
        try:
            result = operations[operation](a, b)
            return {"result": result, "operation": operation, "a": a, "b": b}
        except Exception as e:
            return {"error": str(e), "result": None}
    
    def execute_echo(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Execute echo tool."""
        text = args.get("text", "")
        repeat = args.get("repeat", 1)
        return {
            "text": text,
            "repeated": (text + " ") * repeat,
            "count": repeat
        }
    
    def handle_resources_list(self, request_id: Any) -> Dict[str, Any]:
        """Handle resources/list request."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "resources": self.resources
            }
        }
    
    def handle_resource_read(self, params: Dict[str, Any], request_id: Any) -> Dict[str, Any]:
        """Handle resources/read request."""
        uri = params.get("uri", "")
        # Simple implementation - just return placeholder
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "text/plain",
                        "text": f"Resource content for {uri}"
                    }
                ]
            }
        }
    
    def handle_prompts_list(self, request_id: Any) -> Dict[str, Any]:
        """Handle prompts/list request."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "prompts": self.prompts
            }
        }
    
    def handle_prompt_get(self, params: Dict[str, Any], request_id: Any) -> Dict[str, Any]:
        """Handle prompts/get request."""
        name = params.get("name")
        arguments = params.get("arguments", {})
        
        if name == "greeting":
            name_arg = arguments.get("name", "User")
            language = arguments.get("language", "en")
            
            greetings = {
                "en": f"Hello, {name_arg}! How can I help you today?",
                "es": f"¡Hola, {name_arg}! ¿Cómo puedo ayudarte hoy?",
                "fr": f"Bonjour, {name_arg}! Comment puis-je vous aider aujourd'hui?"
            }
            
            message = greetings.get(language, greetings["en"])
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": message
                                }
                            ]
                        }
                    ]
                }
            }
        
        return self.error_response(-32602, f"Unknown prompt: {name}", request_id)
    
    def error_response(self, code: int, message: str, request_id: Any) -> Dict[str, Any]:
        """Create error response."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": code,
                "message": message
            }
        }
    
    def run(self):
        """Run server, reading from stdin and writing to stdout."""
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                
                request = json.loads(line.strip())
                response = self.handle_request(request)
                
                if response:  # Notifications don't have responses
                    print(json.dumps(response), flush=True)
            except json.JSONDecodeError:
                continue
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32603,
                        "message": f"Internal error: {e}"
                    }
                }
                print(json.dumps(error_response), flush=True)


if __name__ == "__main__":
    server = MCPServer()
    server.run()

