import sys
import json  
from .lexer import lex
from .parser import Parser
from .interpreter import Interpreter

def main():
    """
    The main entry point for the ILOKO CLI.
    It reads the file, runs the interpreter pipeline, and handles errors
    by outputting them as JSON (for integration with other tools).
    """
    if len(sys.argv) < 2:
        print("Error: Please provide a file to run.")
        print("Usage: iloko <filename.iloko>")
        sys.exit(1)

    file_path = sys.argv[1]

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
    except FileNotFoundError:
        print(json.dumps({"error": f"File not found: {file_path}"}))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": f"Error reading file: {str(e)}"}))
        sys.exit(1)

    try:
        # 1. LEX: Convert source code text into a list of tokens
        tokens = lex(code)
        
        # 2. PARSE: Organize tokens into an Abstract Syntax Tree (AST)
        parser = Parser(tokens)
        ast_statements = parser.parse()
        
        # 3. INTERPRET: Traverse the AST and execute the instructions
        interpreter = Interpreter() 
        for stmt in ast_statements:
            interpreter.visit(stmt)
            
    except Exception as e:
        # <--- Output errors strictly as JSON string for frontend parsing
        error_message = str(e)
        print(json.dumps({"error": error_message}))
        sys.exit(1)

if __name__ == "__main__":
    main()