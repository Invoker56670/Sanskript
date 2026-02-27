from lexer import Lexer, Token, TokenType, LexerError
import ast_nodes as ast

class ParserError(Exception):
    def __init__(self, message: str, token: Token):
        self.message = message
        self.token = token
        super().__init__(f"Parser Error [Line {token.line}, Col {token.column}]: {message} (got '{token.value}')")

class Parser:
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def advance(self):
        self.current_token = self.lexer.get_next_token()

    def consume(self, expected_type: TokenType, expected_value: str = None):
        if self.current_token.type == expected_type:
            if expected_value is None or self.current_token.value == expected_value:
                token = self.current_token
                self.advance()
                return token
        
        expected = f"{expected_type.name}"
        if expected_value:
            expected += f" '{expected_value}'"
        raise ParserError(f"Expected {expected}", self.current_token)

    def parse(self) -> ast.Program:
        functions = []
        while self.current_token.type != TokenType.EOF:
            functions.append(self.parse_function())
        return ast.Program(functions)

    def parse_function(self) -> ast.FunctionDecl:
        self.consume(TokenType.KEYWORD, "karya")
        
        # return type
        if self.current_token.type != TokenType.TYPE:
            raise ParserError("Expected return type", self.current_token)
        return_type = self.current_token.value
        self.advance()
        
        name_token = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.SYMBOL, "(")
        
        params = []
        if self.current_token.type != TokenType.SYMBOL or self.current_token.value != ")":
            params.append(self.parse_parameter())
            while self.current_token.type == TokenType.SYMBOL and self.current_token.value == ",":
                self.consume(TokenType.SYMBOL, ",")
                params.append(self.parse_parameter())
                
        self.consume(TokenType.SYMBOL, ")")
        body = self.parse_block()
        
        return ast.FunctionDecl(return_type, name_token.value, params, body)

    def parse_parameter(self) -> ast.Parameter:
        if self.current_token.type != TokenType.TYPE:
            raise ParserError("Expected parameter type", self.current_token)
        type_name = self.current_token.value
        self.advance()
        
        name_token = self.consume(TokenType.IDENTIFIER)
        return ast.Parameter(type_name, name_token.value)

    def parse_block(self) -> ast.Block:
        self.consume(TokenType.SYMBOL, "{")
        statements = []
        while getattr(self.current_token, "value", None) != "}" and self.current_token.type != TokenType.EOF:
            statements.append(self.parse_statement())
        self.consume(TokenType.SYMBOL, "}")
        return ast.Block(statements)

    def parse_statement(self) -> ast.ASTNode:
        if self.current_token.type == TokenType.TYPE:
            return self.parse_var_decl(expect_semi=True)
        if self.current_token.type == TokenType.KEYWORD:
            val = self.current_token.value
            if val == "yadi":
                return self.parse_if_stmt()
            elif val == "yavat":
                return self.parse_while_stmt()
            elif val == "punar":
                return self.parse_for_stmt()
            elif val == "pratyarpan":
                return self.parse_return_stmt()
            elif val == "vaktum":
                return self.parse_print_stmt()
            
        # Fallback to assignment or expression statement
        expr = self.parse_expression()
        
        # If the expression was an identifier and next is '=', it's assignment
        if isinstance(expr, ast.Identifier) and getattr(self.current_token, "value", None) == "=":
            line = expr.line
            self.advance() # consume '='
            value = self.parse_expression()
            self.consume(TokenType.SYMBOL, ";")
            return ast.Assignment(expr.name, value, line)
            
        self.consume(TokenType.SYMBOL, ";")
        return expr

    def parse_var_decl(self, expect_semi: bool = True) -> ast.VarDecl:
        line = self.current_token.line
        type_name = self.current_token.value
        self.advance() # consume type
        
        name_token = self.consume(TokenType.IDENTIFIER)
        
        initializer = None
        if getattr(self.current_token, "value", None) == "=":
            self.advance()
            initializer = self.parse_expression()
            
        if expect_semi:
            self.consume(TokenType.SYMBOL, ";")
        return ast.VarDecl(type_name, name_token.value, initializer, line)

    def parse_if_stmt(self) -> ast.IfStmt:
        self.consume(TokenType.KEYWORD, "yadi")
        self.consume(TokenType.SYMBOL, "(")
        condition = self.parse_expression()
        self.consume(TokenType.SYMBOL, ")")
        
        then_branch = self.parse_block()
        else_branch = None
        
        if self.current_token.type == TokenType.KEYWORD and self.current_token.value == "anyatha":
            self.advance()
            else_branch = self.parse_block()
            
        return ast.IfStmt(condition, then_branch, else_branch)

    def parse_while_stmt(self) -> ast.WhileStmt:
        self.consume(TokenType.KEYWORD, "yavat")
        self.consume(TokenType.SYMBOL, "(")
        condition = self.parse_expression()
        self.consume(TokenType.SYMBOL, ")")
        body = self.parse_block()
        return ast.WhileStmt(condition, body)

    def parse_for_stmt(self) -> ast.ForStmt:
        self.consume(TokenType.KEYWORD, "punar")
        self.consume(TokenType.SYMBOL, "(")
        
        # init (no semi)
        if self.current_token.type == TokenType.TYPE:
            init = self.parse_var_decl(expect_semi=False)
        else:
            ident = self.consume(TokenType.IDENTIFIER)
            self.consume(TokenType.OPERATOR, "=")
            expr = self.parse_expression()
            init = ast.Assignment(ident.value, expr, ident.line)
            
        self.consume(TokenType.SYMBOL, ";")
        
        # condition
        condition = self.parse_expression()
        self.consume(TokenType.SYMBOL, ";")
        
        # update (no semi)
        update_ident = self.consume(TokenType.IDENTIFIER)
        self.consume(TokenType.OPERATOR, "=")
        update_expr = self.parse_expression()
        update = ast.Assignment(update_ident.value, update_expr, update_ident.line)
        
        self.consume(TokenType.SYMBOL, ")")
        body = self.parse_block()
        
        return ast.ForStmt(init, condition, update, body)

    def parse_return_stmt(self) -> ast.ReturnStmt:
        line = self.current_token.line
        self.consume(TokenType.KEYWORD, "pratyarpan")
        
        value = None
        if self.current_token.type != TokenType.SYMBOL or self.current_token.value != ";":
            value = self.parse_expression()
            
        self.consume(TokenType.SYMBOL, ";")
        return ast.ReturnStmt(value, line)

    def parse_print_stmt(self) -> ast.PrintStmt:
        line = self.current_token.line
        self.consume(TokenType.KEYWORD, "vaktum")
        self.consume(TokenType.SYMBOL, "(")
        expr = self.parse_expression()
        self.consume(TokenType.SYMBOL, ")")
        self.consume(TokenType.SYMBOL, ";")
        return ast.PrintStmt(expr, line)

    # Precedence climbing for expressions
    def get_precedence(self, token: Token) -> int:
        if token.type != TokenType.OPERATOR:
            return 0
        v = token.value
        if v == "||": return 1
        if v == "&&": return 2
        if v in ("==", "!="): return 3
        if v in (">", ">=", "<", "<="): return 4
        if v in ("+", "-"): return 5
        if v in ("*", "/", "%"): return 6
        return 0

    def parse_expression(self, min_precedence=0) -> ast.ASTNode:
        left = self.parse_unary()
        
        while True:
            prec = self.get_precedence(self.current_token)
            if prec == 0 or prec < min_precedence:
                break
                
            op_token = self.current_token
            self.advance() # consume operator
            
            # Left associative
            right = self.parse_expression(prec + 1)
            left = ast.BinaryExpr(left, op_token.value, right, op_token.line)
            
        return left

    def parse_unary(self) -> ast.ASTNode:
        if self.current_token.type == TokenType.OPERATOR and self.current_token.value in ("-", "!"):
            op_token = self.current_token
            self.advance()
            operand = self.parse_unary()
            return ast.UnaryExpr(op_token.value, operand, op_token.line)
            
        return self.parse_primary()

    def parse_primary(self) -> ast.ASTNode:
        tok = self.current_token
        
        if tok.type in (TokenType.INTEGER_LITERAL, TokenType.FLOAT_LITERAL, TokenType.STRING_LITERAL):
            self.advance()
            type_map = {
                TokenType.INTEGER_LITERAL: "sankhya",
                TokenType.FLOAT_LITERAL: "ansh",
                TokenType.STRING_LITERAL: "vakya"
            }
            # Need correct typing! Actually strings might be "vakya" or "varna" array, lets use "vakya"
            val = int(tok.value) if tok.type == TokenType.INTEGER_LITERAL else (float(tok.value) if tok.type == TokenType.FLOAT_LITERAL else tok.value)
            return ast.Literal(val, type_map[tok.type], tok.line)
            
        if tok.type == TokenType.BOOLEAN_LITERAL or (tok.type == TokenType.KEYWORD and tok.value in ("satya", "asatya")):
            self.advance()
            return ast.Literal(tok.value == "satya", "satya", tok.line)
            
        if tok.type == TokenType.IDENTIFIER:
            self.advance()
            
            # Check if function call
            if self.current_token.type == TokenType.SYMBOL and self.current_token.value == "(":
                self.advance() # consume (
                args = []
                if self.current_token.type != TokenType.SYMBOL or self.current_token.value != ")":
                    args.append(self.parse_expression())
                    while self.current_token.type == TokenType.SYMBOL and self.current_token.value == ",":
                        self.advance() # consume ,
                        args.append(self.parse_expression())
                self.consume(TokenType.SYMBOL, ")")
                return ast.FunctionCall(tok.value, args, tok.line)
                
            return ast.Identifier(tok.value, tok.line)
            
        if tok.type == TokenType.SYMBOL and tok.value == "(":
            self.advance() # consume (
            expr = self.parse_expression()
            self.consume(TokenType.SYMBOL, ")")
            return expr
            
        raise ParserError(f"Unexpected token in expression", tok)
