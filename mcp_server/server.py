# mcp_server/server.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any

from .tools import AVAILABLE_TOOLS

app = FastAPI()

# This is the JSON structure that describes our tools to the AI model.
TOOL_DEFINITIONS = {
    "version": "1.0",
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "list_files",
                # UPDATED: The description is clearer and there are no parameters.
                "description": "Lists all files in the root of the 'sample_code' directory.",
                "parameters": {
                    "type": "object",
                    "properties": {}, # UPDATED: No parameters are needed now
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Reads the full content of a specified file from the 'sample_code' directory.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filepath": {
                            "type": "string",
                            "description": "The name of the file to read (e.g., 'main.py')."
                        }
                    },
                    "required": ["filepath"]
                }
            }
        }
    ]
}

class ToolChoice(BaseModel):
    tool_name: str
    params: Dict[str, Any]

class MCPRequest(BaseModel):
    tool_choice: ToolChoice

@app.api_route("/mcp", methods=["GET", "POST"])
async def handle_mcp_request(request: Request):
    if request.method == "GET":
        return JSONResponse(content=TOOL_DEFINITIONS)
        
    if request.method == "POST":
        try:
            body = await request.json()
            mcp_request = MCPRequest(**body)
            
            tool_name = mcp_request.tool_choice.tool_name
            params = mcp_request.tool_choice.params
            
            if tool_name in AVAILABLE_TOOLS:
                function_to_call = AVAILABLE_TOOLS[tool_name]
                result = function_to_call(**params)
                return JSONResponse(content={"result": result})
            else:
                return JSONResponse(status_code=400, content={"error": f"Tool '{tool_name}' not found."})
        
        except Exception as e:
            return JSONResponse(status_code=500, content={"error": f"An error occurred: {e}"})