# mcp_server/tools.py
import os

# This is the root directory the AI is allowed to see.
CODE_BASE_DIR = "sample_code"

def list_files() -> list[str]:
    """Lists all files in the root of the allowed codebase directory."""
    try:
        # This is simpler and less prone to errors. It only lists the contents
        # of the main sample_code directory.
        return os.listdir(CODE_BASE_DIR)
    except FileNotFoundError:
        return [f"Error: The directory '{CODE_BASE_DIR}' was not found."]
    except Exception as e:
        return [f"An unexpected error occurred: {e}"]

def read_file(filepath: str) -> str:
    """Reads the content of a specified file within the allowed codebase."""
    try:
        # Security: Create the full, absolute path to the requested file.
        full_path = os.path.abspath(os.path.join(CODE_BASE_DIR, filepath))
        
        # Security: Ensure the requested file path is safely inside the CODE_BASE_DIR.
        # This prevents the AI from trying to access files outside this folder (e.g., ../../.../secrets.txt)
        if not full_path.startswith(os.path.abspath(CODE_BASE_DIR)):
            return "Error: Access denied. File is outside the allowed scope."
            
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File '{filepath}' not found."
    except Exception as e:
        return f"An unexpected error occurred: {e}"

# This dictionary maps the function names to the actual function objects.
AVAILABLE_TOOLS = {
    "list_files": list_files,
    "read_file": read_file,
}