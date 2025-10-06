# client/chat.py

import os
import json
import requests
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)
api_key_from_env = os.environ.get("GROQ_API_KEY")
print(f"--- DEBUG: Attempting to use API Key ending in: ...{str(api_key_from_env)[-4:]} ---")

MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"

def get_tool_definitions():
    """Fetches the tool definitions from our MCP server."""
    try:
        response = requests.get(MCP_SERVER_URL)
        response.raise_for_status()
        return response.json().get("tools", [])
    except requests.RequestException as e:
        print(f"Error: Could not connect to the MCP server at {MCP_SERVER_URL}.")
        print("Please make sure the server is running.")
        return None

def main():
    print("AI Code Assistant (powered by Groq)")
    print("Ask me questions about the code in the 'sample_code' directory.")
    print("Type 'exit' to quit.")
    print("-" * 20)

    tools = get_tool_definitions()
    if tools is None:
        return

    messages = [
        {
            "role": "system",
            "content": "You are an expert AI code assistant. You can use the provided tools to list files and read their contents to answer user questions about a codebase."
        }
    ]

    while True:
        user_input = input("You: ")
        if user_input.lower() == 'exit':
            break

        messages.append({"role": "user", "content": user_input})

        try:
            response = client.chat.completions.create(
                model="gemma2-9b-it", ### UPDATED MODEL ###
                messages=messages,
                tools=tools,
                tool_choice="auto",
                max_tokens=4096
            )
            response_message = response.choices[0].message
            
            if response_message.tool_calls:
                print("AI is thinking... (using a tool)")
                messages.append(response_message)
                
                tool_call = response_message.tool_calls[0]
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                mcp_response = requests.post(
                    MCP_SERVER_URL,
                    json={
                        "tool_choice": {
                            "tool_name": function_name,
                            "params": function_args
                        }
                    }
                )
                tool_result = mcp_response.json()
                
                messages.append(
                    {
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": json.dumps(tool_result),
                    }
                )
                
                final_response = client.chat.completions.create(
                    model="gemma2-9b-it", ### UPDATED MODEL ###
                    messages=messages,
                )
                print("AI:", final_response.choices[0].message.content)
                messages.append(final_response.choices[0].message)

            else:
                final_answer = response_message.content
                print("AI:", final_answer)
                messages.append(response_message)

        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()