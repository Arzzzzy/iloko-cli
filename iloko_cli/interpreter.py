# interpreter.py
from .parser import (
    NumNode, StringNode, VarAccessNode, BinOpNode, 
    AssignNode, PrintNode, IfNode, WhileNode
)

class Interpreter:
    """
    The Interpreter visits the Abstract Syntax Tree (AST) nodes 
    created by the Parser and executes the logic.
    """
    def __init__(self):
        # The symbol table acts as the program's memory. 
        # It is a dictionary where keys are variable names and values are their data.
        self.symbol_table = {}

    def _is_truthy(self, val):
        """
        Helper function to determine if a value is True or False.
        - Booleans return themselves.
        - Numbers are True if not 0.
        - Strings are True if not empty.
        """
        if isinstance(val, bool): return val
        if isinstance(val, (int, float)): return val != 0
        if isinstance(val, str): return len(val) > 0
        return False 

    def visit(self, node):
        """
        Visits a node and executes it.
        This uses dynamic dispatching: if the node is type 'NumNode', 
        it looks for a method named 'visit_NumNode'.
        
        Wraps execution in Try/Except to add Line Number context to errors.
        """
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name, self.no_visit_method)
        
        try:
            return method(node)
        except Exception as e:
            # If the error already has "Runtime Error", just pass it up
            if "Runtime Error on Line" in str(e):
                raise e
            
            # Otherwise, add the line number context so the user knows where it failed
            line = getattr(node, 'lineno', 'Unknown')
            raise Exception(f"Runtime Error on Line {line}: {e}")

    def no_visit_method(self, node):
        """Fallback method if a visit function is missing."""
        raise Exception(f'No visit_{type(node).__name__} method defined')

    def visit_NumNode(self, node):
        # Just return the number value
        return node.value

    def visit_StringNode(self, node):
        # Just return the string value
        return node.value
    
    def visit_VarAccessNode(self, node):
        # Retrieve variable value from the symbol table (memory)
        name = node.name
        if name in self.symbol_table:
            return self.symbol_table[name]
        else:
            raise Exception(f"Variable '{name}' is not defined.")

    def visit_AssignNode(self, node):
        # Calculate the value on the right side and save it to memory
        value = self.visit(node.value)
        self.symbol_table[node.name] = value

    def visit_PrintNode(self, node):
        # Calculate value and print to console
        value = self.visit(node.value)
        if isinstance(value, bool):
            print("True" if value else "False")
        else:
            print(str(value))

    def visit_BinOpNode(self, node):
        # Handles Binary Operations (Math and Comparisons)
        left = self.visit(node.left)
        right = self.visit(node.right)
        op = node.op_token.type

        # --- Arithmetic Operations ---
        if op in ('PLUS', 'MINUS', 'MUL', 'DIV', 'MODULO'):
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                if op == 'PLUS': return left + right
                elif op == 'MINUS': return left - right
                elif op == 'MUL': return left * right
                elif op == 'DIV':
                    if right == 0: raise Exception("Division by zero")
                    return left / right
                elif op == 'MODULO':
                    if right == 0: raise Exception("Modulo by zero")
                    return left % right
            # String concatenation support
            elif isinstance(left, str) and isinstance(right, str):
                if op == 'PLUS': return left + right
                else: raise Exception(f"Unsupported operation '{op}' for strings")
            else:
                raise Exception(f"Type mismatch: {type(left)} {op} {type(right)}")

        # --- Comparison Operations ---
        elif op in ('GREATER', 'LESS', 'GREATER_EQ', 'LESS_EQ', 'EQUALTO', 'NOT_EQUAL'):
            if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                if op == 'GREATER': return left > right
                elif op == 'LESS': return left < right
                elif op == 'GREATER_EQ': return left >= right
                elif op == 'LESS_EQ': return left <= right
                elif op == 'EQUALTO': return left == right
                elif op == 'NOT_EQUAL': return left != right
            elif isinstance(left, str) and isinstance(right, str):
                if op == 'EQUALTO': return left == right
                elif op == 'NOT_EQUAL': return left != right
                else: raise Exception("Strings only support == and !=")
            else:
                # Allow mismatch types equality (always false) to prevent crashes
                if op == 'EQUALTO': return False
                elif op == 'NOT_EQUAL': return True
                else: raise Exception(f"Type mismatch in comparison")

    def visit_IfNode(self, node):
        # Check each condition in the if/else-if chain
        for condition_node, statements in node.cases:
            if self._is_truthy(self.visit(condition_node)):
                for stmt in statements:
                    self.visit(stmt)
                return # Exit after the first true condition is found
        
        # If no conditions were true, run the else block (if it exists)
        if node.else_case:
            for stmt in node.else_case:
                self.visit(stmt)

    def visit_WhileNode(self, node):
        # Keep running statements while the condition remains true
        while self._is_truthy(self.visit(node.condition_node)):
            for stmt in node.statements:
                self.visit(stmt)