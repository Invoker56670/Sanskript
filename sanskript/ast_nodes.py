from dataclasses import dataclass
from typing import List, Optional, Any

class ASTNode:
    pass

@dataclass
class Program(ASTNode):
    functions: List['FunctionDecl']

@dataclass
class Parameter(ASTNode):
    type_name: str
    name: str

@dataclass
class Block(ASTNode):
    statements: List[ASTNode]

@dataclass
class FunctionDecl(ASTNode):
    return_type: str
    name: str
    params: List[Parameter]
    body: Block

@dataclass
class VarDecl(ASTNode):
    type_name: str
    name: str
    initializer: Optional[ASTNode]
    # Line number for error reporting in semantics
    line: int = 0

@dataclass
class Assignment(ASTNode):
    name: str
    value: ASTNode
    line: int = 0

@dataclass
class IfStmt(ASTNode):
    condition: ASTNode
    then_branch: Block
    else_branch: Optional[Block]

@dataclass
class WhileStmt(ASTNode):
    condition: ASTNode
    body: Block

@dataclass
class ForStmt(ASTNode):
    init: ASTNode # VarDecl or Assignment
    condition: ASTNode
    update: ASTNode # Assignment
    body: Block

@dataclass
class ReturnStmt(ASTNode):
    value: Optional[ASTNode]
    line: int = 0

@dataclass
class PrintStmt(ASTNode):
    value: ASTNode
    line: int = 0

@dataclass
class BinaryExpr(ASTNode):
    left: ASTNode
    operator: str
    right: ASTNode
    line: int = 0

@dataclass
class UnaryExpr(ASTNode):
    operator: str
    operand: ASTNode
    line: int = 0

@dataclass
class FunctionCall(ASTNode):
    name: str
    arguments: List[ASTNode]
    line: int = 0

@dataclass
class Literal(ASTNode):
    value: Any
    type_name: str # 'sankhya', 'ansh', 'satya', 'varna', 'vakya'
    line: int = 0

@dataclass
class Identifier(ASTNode):
    name: str
    line: int = 0
