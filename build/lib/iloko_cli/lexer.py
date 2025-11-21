# lexer.py
import re

# --- TOKEN DEFINITIONS ---
# This list defines all the valid patterns in the ILOKO language.
# The order matters! Keywords like 'NO KET DI' must be checked before 'NO'.
TOKEN_TYPES = [
    # Keywords (must come before ID)
    ('PRINT',     r'IPAKITA'),
    ('LET',       r'IKABIL'),
    
    ('NO_KET_DI', r'NO KET DI'),       # 'ELSE IF' - MUST come before 'NO'
    ('NO_KUMA',   r'NO KUMA'),         # 'ELSE'
    
    ('NO',        r'NO'),              # 'IF'
    ('BAYAT',     r'BAYAT'),           # 'WHILE'
    ('NALPAS',    r'NALPAS'),          # 'END' (for IF and WHILE)

    # Identifiers
    ('ID',        r'[a-zA-Z_][a-zA-Z0-9_]*'), # Identifiers (variable names)

    # Literals
    ('NUMBER',    r'\d+(\.\d+)?'),     # Support integers (10) and floats (10.5)
    ('STRING',    r'\"[^\"]*\"|\'[^\']*\'' ), # Support "..." or '...'

    # Comparison Operators
    ('EQUALTO',   r'=='),             # Equals (comparison)
    ('NOT_EQUAL', r'!='),             # Not equals
    ('GREATER_EQ',r'>='),             # Greater than or equals
    ('LESS_EQ',   r'<='),             # Less than or equals
    ('GREATER',   r'>'),              # Greater than
    ('LESS',      r'<'),              # Less than

    # Arithmetic & Assignment
    ('PLUS',      r'\+'),             # Plus sign
    ('MINUS',     r'-'),              # Minus sign
    ('MUL',       r'\*'),             # Multiply sign
    ('DIV',       r'/'),              # Divide sign
    ('MODULO',    r'\%'),             # Modulo sign
    ('EQUALS',    r'='),              # Equals sign (for assignment)
    
    # Delimiters
    ('LPAREN',    r'\('),             # Left parenthesis
    ('RPAREN',    r'\)'),             # Right parenthesis
    ('NEWLINE',   r'\n'),             # Newline
    ('SKIP',      r'[ \t]+'),         # Skip whitespace (tabs/spaces)
    ('COMMENT',   r'#[^\n]*'),        # Skip comments (lines starting with #)
]

class Token:
    """
    Represents a single unit of code (token).
    Stores the type, value, and the line number where it was found.
    """
    def __init__(self, type, value, lineno):
        self.type = type
        self.value = value
        self.lineno = lineno # <--- ADDED: Track line number for error reporting
        
    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, Line:{self.lineno})"

def lex(code):
    """
    Scans the source code string and produces a list of Tokens.
    It uses Regular Expressions to match patterns.
    """
    tokens = []
    # Combine all regex patterns into one master pattern
    tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in TOKEN_TYPES)
    
    lineno = 1 # <--- Start counting lines at 1
    
    # iterate over all matches in the code
    for mo in re.finditer(tok_regex, code):
        kind = mo.lastgroup
        value = mo.group()

        if kind == 'NUMBER':
            value = float(value) if '.' in value else int(value)
        elif kind == 'STRING':
            value = value[1:-1] # Remove quotes from string literals
        elif kind in ('SKIP', 'COMMENT'):
            continue # Ignore whitespace and comments
        elif kind == 'NEWLINE':
            lineno += 1 # <--- Increment line counter when we hit a newline
            pass 

        # <--- Create the token with the current line number
        tokens.append(Token(kind, value, lineno))
        
    return tokens