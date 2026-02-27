from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional

class TokenType(Enum):
    KEYWORD = auto()
    TYPE = auto()
    IDENTIFIER = auto()
    INTEGER_LITERAL = auto()
    FLOAT_LITERAL = auto()
    STRING_LITERAL = auto()
    BOOLEAN_LITERAL = auto()
    OPERATOR = auto()
    SYMBOL = auto()
    EOF = auto()

@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int

KEYWORDS = {"karya", "yadi", "anyatha", "punar", "yavat", "pratyarpan", "vaktum"}
TYPES = {"sankhya", "ansh", "satya", "varna", "shunya"}
BOOLEANS = {"satya", "asatya"}

class LexerError(Exception):
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"Lexer Error [Line {line}, Col {column}]: {message}")

class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char = self.source[self.pos] if self.pos < len(self.source) else None

    def advance(self):
        if self.current_char == '\n':
            self.line += 1
            self.column = 0
        self.pos += 1
        self.column += 1
        self.current_char = self.source[self.pos] if self.pos < len(self.source) else None

    def peek(self) -> Optional[str]:
        peek_pos = self.pos + 1
        if peek_pos < len(self.source):
            return self.source[peek_pos]
        return None

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        while self.current_char is not None and self.current_char != '\n':
            self.advance()
        if self.current_char == '\n':
            self.advance()

    def number(self) -> Token:
        start_col = self.column
        result = ''
        is_float = False
        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                if is_float:
                    break
                is_float = True
            result += self.current_char
            self.advance()
        
        token_type = TokenType.FLOAT_LITERAL if is_float else TokenType.INTEGER_LITERAL
        return Token(token_type, result, self.line, start_col)

    def string(self) -> Token:
        start_col = self.column
        self.advance() # Skip opening quote
        result = ''
        while self.current_char is not None and self.current_char != '"':
            result += self.current_char
            self.advance()
        if self.current_char is None:
            raise LexerError("Unterminated string literal", self.line, start_col)
        self.advance() # Skip closing quote
        return Token(TokenType.STRING_LITERAL, result, self.line, start_col)

    def identifier_or_keyword(self) -> Token:
        start_col = self.column
        result = ''
        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char
            self.advance()
        
        if result in KEYWORDS:
            return Token(TokenType.KEYWORD, result, self.line, start_col)
        elif result in TYPES:
            return Token(TokenType.TYPE, result, self.line, start_col)
        elif result in BOOLEANS:
            # satya is both a type and a boolean depending on context,
            # but usually type is 'satya' and boolean literal is 'satya'.
            # If we treat 'satya'/'asatya' in expression as boolean literal:
            if result == "asatya":
                return Token(TokenType.BOOLEAN_LITERAL, result, self.line, start_col)
            # Handle 'satya' mapping in parser, for lexer it could be type/boolean. Let's make it TYPE/LITERAL later, or just IDENTIFIER/KEYWORD.
            return Token(TokenType.KEYWORD if result in KEYWORDS else TokenType.TYPE, result, self.line, start_col)
            
        return Token(TokenType.IDENTIFIER, result, self.line, start_col)

    def get_next_token(self) -> Token:
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            
            if self.current_char == '/' and self.peek() == '/':
                self.skip_comment()
                continue
            
            if self.current_char.isalpha() or self.current_char == '_':
                token = self.identifier_or_keyword()
                # Handle 'satya' overlapping type and bool:
                if token.value == 'satya':
                    token.type = TokenType.TYPE # We will resolve this in Parser
                elif token.value == 'asatya':
                    token.type = TokenType.BOOLEAN_LITERAL
                return token
                
            if self.current_char.isdigit():
                return self.number()
            
            if self.current_char == '"':
                return self.string()
            
            # Multi-character operators
            start_col = self.column
            if self.current_char in ('=', '!', '>', '<'):
                op = self.current_char
                self.advance()
                if self.current_char == '=':
                    op += '='
                    self.advance()
                return Token(TokenType.OPERATOR, op, self.line, start_col)
            
            if self.current_char == '&' and self.peek() == '&':
                self.advance()
                self.advance()
                return Token(TokenType.OPERATOR, '&&', self.line, start_col)
                
            if self.current_char == '|' and self.peek() == '|':
                self.advance()
                self.advance()
                return Token(TokenType.OPERATOR, '||', self.line, start_col)
            
            # Single-character operators
            if self.current_char in ('+', '-', '*', '/', '%'):
                op = self.current_char
                self.advance()
                return Token(TokenType.OPERATOR, op, self.line, start_col)
            
            # Symbols
            if self.current_char in ('(', ')', '{', '}', ';', ','):
                sym = self.current_char
                self.advance()
                return Token(TokenType.SYMBOL, sym, self.line, start_col)
            
            raise LexerError(f"Unexpected character: '{self.current_char}'", self.line, self.column)
            
        return Token(TokenType.EOF, "EOF", self.line, self.column)

    def tokenize(self):
        tokens = []
        while True:
            t = self.get_next_token()
            tokens.append(t)
            if t.type == TokenType.EOF:
                break
        return tokens

if __name__ == "__main__":
    code = '''
    // Test program
    karya sankhya pradhan() {
        sankhya x = 10;
        yadi (x >= 5 && x != 0) {
            vaktum("Bada hai");
        }
        pratyarpan x;
    }
    '''
    try:
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        for t in tokens:
            print(t)
    except LexerError as e:
        print(e)
