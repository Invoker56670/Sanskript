import ast_nodes as ast
from semantic_analyzer import SemanticError

class CodeGenerator:
    def __init__(self):
        self.c_code = []
        self.indent_level = 0
        
        self.type_map = {
            "sankhya": "int",
            "ansh": "float",
            "satya": "bool",
            "varna": "char",
            "shunya": "void",
            "vakya": "char*"
        }

    def emit(self, code: str):
        self.c_code.append("    " * self.indent_level + code)

    def generate(self, node: ast.ASTNode) -> str:
        self.emit("#include <stdio.h>")
        self.emit("#include <stdbool.h>")
        self.emit("")
        
        # We assume SemanticAnalyzer already attached node._type to expressions
        self.visit(node)
        
        return "\n".join(self.c_code)
        
    def visit(self, node: ast.ASTNode):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
        
    def generic_visit(self, node):
        raise Exception(f"No code generation logic for {type(node).__name__}")

    def visit_Program(self, node: ast.Program):
        for func in node.functions:
            self.visit(func)
            self.emit("")

    def visit_FunctionDecl(self, node: ast.FunctionDecl):
        c_ret_type = self.type_map[node.return_type]
        c_name = "main" if node.name == "pradhan" else node.name
        
        if c_name == "main":
            c_ret_type = "int"
        
        params = []
        for p in node.params:
            params.append(f"{self.type_map[p.type_name]} {p.name}")
            
        param_str = ", ".join(params)
        if not param_str and c_name == "main":
            param_str = "int argc, char** argv"
            
        self.emit(f"{c_ret_type} {c_name}({param_str}) {{")
        self.indent_level += 1
        
        for stmt in node.body.statements:
            self.visit(stmt)
            
        if c_name == "main":
            # Auto return 0 for main if not present (simplified)
            self.emit("return 0;")
            
        self.indent_level -= 1
        self.emit("}")

    def visit_VarDecl(self, node: ast.VarDecl):
        c_type = self.type_map[node.type_name]
        if node.initializer:
            expr_code = self.visit_expr(node.initializer)
            self.emit(f"{c_type} {node.name} = {expr_code};")
        else:
            self.emit(f"{c_type} {node.name};")

    def visit_Assignment(self, node: ast.Assignment):
        expr_code = self.visit_expr(node.value)
        self.emit(f"{node.name} = {expr_code};")

    def visit_IfStmt(self, node: ast.IfStmt):
        cond_code = self.visit_expr(node.condition)
        self.emit(f"if ({cond_code}) {{")
        self.indent_level += 1
        for stmt in node.then_branch.statements:
            self.visit(stmt)
        self.indent_level -= 1
        
        if node.else_branch:
            self.emit("} else {")
            self.indent_level += 1
            for stmt in node.else_branch.statements:
                self.visit(stmt)
            self.indent_level -= 1
        self.emit("}")

    def visit_WhileStmt(self, node: ast.WhileStmt):
        cond_code = self.visit_expr(node.condition)
        self.emit(f"while ({cond_code}) {{")
        self.indent_level += 1
        for stmt in node.body.statements:
            self.visit(stmt)
        self.indent_level -= 1
        self.emit("}")

    def visit_ForStmt(self, node: ast.ForStmt):
        init_code = ""
        if isinstance(node.init, ast.VarDecl):
            init_code = f"{self.type_map[node.init.type_name]} {node.init.name}"
            if node.init.initializer:
                init_code += f" = {self.visit_expr(node.init.initializer)}"
        else:
            init_code = f"{node.init.name} = {self.visit_expr(node.init.value)}"
            
        cond_code = self.visit_expr(node.condition)
        update_code = f"{node.update.name} = {self.visit_expr(node.update.value)}"
        
        self.emit(f"for ({init_code}; {cond_code}; {update_code}) {{")
        self.indent_level += 1
        for stmt in node.body.statements:
            self.visit(stmt)
        self.indent_level -= 1
        self.emit("}")

    def visit_ReturnStmt(self, node: ast.ReturnStmt):
        if node.value:
            self.emit(f"return {self.visit_expr(node.value)};")
        else:
            self.emit("return;")

    def visit_PrintStmt(self, node: ast.PrintStmt):
        expr_code = self.visit_expr(node.value)
        expr_type = getattr(node.value, "_type", "sankhya")
        
        format_spec = "%d"
        if expr_type == "sankhya":
            format_spec = "%d"
        elif expr_type == "ansh":
            format_spec = "%f"
        elif expr_type == "satya":
            format_spec = "%d"
        elif expr_type == "varna":
            format_spec = "%c"
        elif expr_type == "vakya":
            format_spec = "%s"
            
        self.emit(f'printf("{format_spec}\\n", {expr_code});')

    # Expression visitors return string of C code instead of emitting
    def visit_expr(self, node: ast.ASTNode) -> str:
        if isinstance(node, ast.BinaryExpr):
            return f"({self.visit_expr(node.left)} {node.operator} {self.visit_expr(node.right)})"
        if isinstance(node, ast.UnaryExpr):
            return f"({node.operator}{self.visit_expr(node.operand)})"
        if isinstance(node, ast.Literal):
            if node.type_name == "satya":
                return "true" if node.value else "false"
            if node.type_name == "vakya":
                return f'"{node.value}"'
            return str(node.value)
        if isinstance(node, ast.Identifier):
            return node.name
        if isinstance(node, ast.FunctionCall):
            args = ", ".join(self.visit_expr(arg) for arg in node.arguments)
            return f"{node.name}({args})"
        
        # If it's something weird
        return "0" 
