# AST节点基础类
class ASTNode:
    def __init__(self, line=None, col=None):
        self.line = line
        self.col = col
    
    def accept(self, visitor):
        raise NotImplementedError("Subclasses must implement accept method")

# 程序节点
class Program(ASTNode):
    def __init__(self, functions):
        super().__init__()
        self.functions = functions
    
    def accept(self, visitor):
        return visitor.visit_program(self)

# 函数节点
class Function(ASTNode):
    def __init__(self, return_type, name, params, body):
        super().__init__()
        self.return_type = return_type
        self.name = name
        self.params = params
        self.body = body
    
    def accept(self, visitor):
        return visitor.visit_function(self)

# 参数节点
class Param(ASTNode):
    def __init__(self, param_type, name):
        super().__init__()
        self.param_type = param_type
        self.name = name
    
    def accept(self, visitor):
        return visitor.visit_param(self)

# 类型节点
types = {
    'int': 'int',
    'void': 'void'
}

# 块节点
class Block(ASTNode):
    def __init__(self, statements):
        super().__init__()
        self.statements = statements
    
    def accept(self, visitor):
        return visitor.visit_block(self)

# 声明节点
class Declaration(ASTNode):
    def __init__(self, var_type, name, init_expr=None):
        super().__init__()
        self.var_type = var_type
        self.name = name
        self.init_expr = init_expr
    
    def accept(self, visitor):
        return visitor.visit_declaration(self)

# 赋值节点
class Assignment(ASTNode):
    def __init__(self, target, expr):
        super().__init__()
        self.target = target
        self.expr = expr
    
    def accept(self, visitor):
        return visitor.visit_assignment(self)

# If语句节点
class IfStatement(ASTNode):
    def __init__(self, condition, then_branch, else_branch=None):
        super().__init__()
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
    
    def accept(self, visitor):
        return visitor.visit_if_statement(self)

# While语句节点
class WhileStatement(ASTNode):
    def __init__(self, condition, body):
        super().__init__()
        self.condition = condition
        self.body = body
    
    def accept(self, visitor):
        return visitor.visit_while_statement(self)

# Return语句节点
class ReturnStatement(ASTNode):
    def __init__(self, expr=None):
        super().__init__()
        self.expr = expr
    
    def accept(self, visitor):
        return visitor.visit_return_statement(self)

# 表达式基类
class Expression(ASTNode):
    pass

# 二进制表达式节点
class BinaryExpr(Expression):
    def __init__(self, op, left, right):
        super().__init__()
        self.op = op
        self.left = left
        self.right = right
    
    def accept(self, visitor):
        return visitor.visit_binary_expr(self)

# 一元表达式节点
class UnaryExpr(Expression):
    def __init__(self, op, expr):
        super().__init__()
        self.op = op
        self.expr = expr
    
    def accept(self, visitor):
        return visitor.visit_unary_expr(self)

# 标识符节点
class Identifier(Expression):
    def __init__(self, name):
        super().__init__()
        self.name = name
    
    def accept(self, visitor):
        return visitor.visit_identifier(self)

# 字面量节点
class Literal(Expression):
    def __init__(self, value, value_type='int'):
        super().__init__()
        self.value = value
        self.value_type = value_type
    
    def accept(self, visitor):
        return visitor.visit_literal(self)

# 字符串字面量节点
class StringLiteral(Expression):
    def __init__(self, value):
        super().__init__()
        self.value = value  # 包含引号的完整字符串
    
    def accept(self, visitor):
        return visitor.visit_string_literal(self)

# 函数调用节点
class FunctionCall(Expression):
    def __init__(self, name, args):
        super().__init__()
        self.name = name
        self.args = args
    
    def accept(self, visitor):
        return visitor.visit_function_call(self)
