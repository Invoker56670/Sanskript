import ast_nodes as ast

class SemanticError(Exception):
    def __init__(self, message: str, line: int):
        self.message = message
        self.line = line
        super().__init__(f"Semantic Error [Line {line}]: {message}")

class SemanticAnalyzer:
    def __init__(self):
        self.scopes = [{}]
        self.functions = {
            # Built-in functions can go here conceptually, but `vaktum` is handled as statement
        }
        self.current_function_return = None
        
        # Valid type operations
        self.numeric_types = {"sankhya", "ansh"}

    def enter_scope(self):
        self.scopes.append({})
        
    def leave_scope(self):
        self.scopes.pop()
        
    def declare_variable(self, name: str, type_name: str, line: int):
        if name in self.scopes[-1]:
            raise SemanticError(f"Variable '{name}' already declared in this scope", line)
        self.scopes[-1][name] = type_name
        
    def get_variable_type(self, name: str, line: int) -> str:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise SemanticError(f"Undeclared variable '{name}'", line)

    def analyze(self, node: ast.ASTNode):
        method_name = f'analyze_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_analyze)
        return visitor(node)
        
    def generic_analyze(self, node):
        raise Exception(f"No analyze method for {type(node).__name__}")

    def analyze_Program(self, node: ast.Program):
        # First pass: declare all functions
        for func in node.functions:
            if func.name in self.functions:
                # Need to grab line somehow, let's just use 0 as we don't have func decl line
                raise SemanticError(f"Function '{func.name}' already declared", 0)
            self.functions[func.name] = {
                "return_type": func.return_type,
                "params": [(p.name, p.type_name) for p in func.params]
            }
            
        if "pradhan" not in self.functions:
            raise SemanticError("Entry point 'pradhan' function is missing", 0)
            
        # Second pass: analyze function bodies
        for func in node.functions:
            self.analyze(func)

    def analyze_FunctionDecl(self, node: ast.FunctionDecl):
        self.current_function_return = node.return_type
        self.enter_scope()
        
        for p in node.params:
            self.declare_variable(p.name, p.type_name, 0)
            
        self.analyze(node.body)
        
        self.leave_scope()
        self.current_function_return = None

    def analyze_Block(self, node: ast.Block):
        self.enter_scope()
        for statement in node.statements:
            self.analyze(statement)
        self.leave_scope()

    def analyze_VarDecl(self, node: ast.VarDecl):
        if node.initializer:
            init_type = self.analyze(node.initializer)
            if init_type != node.type_name:
                # Allow int to float promotion explicitly? Or strict match.
                if node.type_name == "ansh" and init_type == "sankhya":
                    pass # Promotion allowed
                else:
                    raise SemanticError(f"Type mismatch: cannot assign '{init_type}' to '{node.type_name}'", node.line)
        self.declare_variable(node.name, node.type_name, node.line)

    def analyze_Assignment(self, node: ast.Assignment):
        var_type = self.get_variable_type(node.name, node.line)
        val_type = self.analyze(node.value)
        if var_type != val_type:
            if var_type == "ansh" and val_type == "sankhya":
                pass
            else:
                raise SemanticError(f"Type mismatch: cannot assign '{val_type}' to '{var_type}'", node.line)
        return var_type

    def analyze_IfStmt(self, node: ast.IfStmt):
        cond_type = self.analyze(node.condition)
        if cond_type != "satya":
            # line number would be on cond
            raise SemanticError(f"If condition must be 'satya' (bool), got '{cond_type}'", 0)
        
        self.analyze(node.then_branch)
        if node.else_branch:
            self.analyze(node.else_branch)

    def analyze_WhileStmt(self, node: ast.WhileStmt):
        cond_type = self.analyze(node.condition)
        if cond_type != "satya":
            raise SemanticError(f"While condition must be 'satya' (bool), got '{cond_type}'", 0)
        self.analyze(node.body)

    def analyze_ForStmt(self, node: ast.ForStmt):
        self.enter_scope()
        self.analyze(node.init)
        
        cond_type = self.analyze(node.condition)
        if cond_type != "satya":
            raise SemanticError(f"For loop condition must be 'satya' (bool), got '{cond_type}'", 0)
            
        self.analyze(node.update)
        self.analyze(node.body)
        self.leave_scope()

    def analyze_ReturnStmt(self, node: ast.ReturnStmt):
        if node.value:
            val_type = self.analyze(node.value)
        else:
            val_type = "shunya"
            
        if val_type != self.current_function_return:
            if self.current_function_return == "ansh" and val_type == "sankhya":
                pass
            else:
                raise SemanticError(f"Return type mismatch. Expected '{self.current_function_return}', got '{val_type}'", node.line)

    def analyze_PrintStmt(self, node: ast.PrintStmt):
        self.analyze(node.value)

    def analyze_BinaryExpr(self, node: ast.BinaryExpr) -> str:
        left_type = self.analyze(node.left)
        right_type = self.analyze(node.right)
        
        expr_type = None
        if node.operator in ("+", "-", "*", "/", "%"):
            if left_type not in self.numeric_types or right_type not in self.numeric_types:
                raise SemanticError(f"Operator '{node.operator}' expects numeric types", node.line)
            if node.operator == "%" and (left_type == "ansh" or right_type == "ansh"):
                raise SemanticError("Modulo operator '%' only valid for sankhya (int)", node.line)
            if left_type == "ansh" or right_type == "ansh":
                expr_type = "ansh"
            else:
                expr_type = "sankhya"
            
        elif node.operator in ("==", "!=", ">", "<", ">=", "<="):
            if left_type != right_type and not (left_type in self.numeric_types and right_type in self.numeric_types):
                raise SemanticError(f"Cannot compare '{left_type}' and '{right_type}'", node.line)
            expr_type = "satya"
            
        elif node.operator in ("&&", "||"):
            if left_type != "satya" or right_type != "satya":
                raise SemanticError(f"Logical operators require 'satya' (bool) type", node.line)
            expr_type = "satya"
        else:
            raise SemanticError(f"Unknown operator '{node.operator}'", node.line)
            
        node._type = expr_type
        return expr_type

    def analyze_UnaryExpr(self, node: ast.UnaryExpr) -> str:
        operand_type = self.analyze(node.operand)
        if node.operator == "-":
            if operand_type not in self.numeric_types:
                raise SemanticError("Unary '-' requires numeric type", node.line)
            node._type = operand_type
            return operand_type
        if node.operator == "!":
            if operand_type != "satya":
                raise SemanticError("Unary '!' requires 'satya' (bool) type", node.line)
            node._type = "satya"
            return "satya"
        raise SemanticError(f"Unknown unary operator '{node.operator}'", node.line)

    def analyze_Literal(self, node: ast.Literal) -> str:
        node._type = node.type_name
        return node.type_name

    def analyze_Identifier(self, node: ast.Identifier) -> str:
        node._type = self.get_variable_type(node.name, node.line)
        return node._type

    def analyze_FunctionCall(self, node: ast.FunctionCall) -> str:
        if node.name not in self.functions:
            raise SemanticError(f"Undeclared function '{node.name}'", node.line)
            
        func_info = self.functions[node.name]
        if len(node.arguments) != len(func_info["params"]):
            raise SemanticError(f"Function '{node.name}' expects {len(func_info['params'])} args, got {len(node.arguments)}", node.line)
            
        for i, arg in enumerate(node.arguments):
            arg_type = self.analyze(arg)
            param_type = func_info["params"][i][1]
            if arg_type != param_type:
                if param_type == "ansh" and arg_type == "sankhya":
                    pass
                else:
                    raise SemanticError(f"Argument mismatch: expected '{param_type}', got '{arg_type}' in function '{node.name}'", node.line)
                    
        node._type = func_info["return_type"]
        return func_info["return_type"]
