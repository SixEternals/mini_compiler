from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 常量折叠Pass
class ConstantFoldingPass(Pass):
    def __init__(self):
        super().__init__("ConstantFoldingPass")
    
    def run(self, ast):
        visitor = ConstantFoldingVisitor()
        return ast.accept(visitor)

# 常量折叠访问器
class ConstantFoldingVisitor:
    # 访问程序节点
    def visit_program(self, node):
        node.functions = [func.accept(self) for func in node.functions]
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        node.body = node.body.accept(self)
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        node.statements = [stmt.accept(self) for stmt in node.statements]
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        if node.init_expr:
            node.init_expr = node.init_expr.accept(self)
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        node.target = node.target.accept(self)
        node.expr = node.expr.accept(self)
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        node.condition = node.condition.accept(self)
        node.then_branch = node.then_branch.accept(self)
        if node.else_branch:
            node.else_branch = node.else_branch.accept(self)
        return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 循环体内的表达式不进行常量折叠
        # 因为循环变量的值会在每次迭代中变化
        # 所以我们不调用node.body.accept(self)
        # 直接返回node.body
        
        return node
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            node.expr = node.expr.accept(self)
        return node
    
    # 访问二进制表达式节点
    def visit_binary_expr(self, node):
        # 先递归折叠左右子表达式
        node.left = node.left.accept(self)
        node.right = node.right.accept(self)
        
        # 如果左右都是字面量，执行常量折叠
        if isinstance(node.left, Literal) and isinstance(node.right, Literal):
            left_val = node.left.value
            right_val = node.right.value
            
            # 根据操作符执行计算
            if node.op == '+':
                result = left_val + right_val
            elif node.op == '-':
                result = left_val - right_val
            elif node.op == '*':
                result = left_val * right_val
            elif node.op == '/':
                result = left_val // right_val  # 整数除法
            elif node.op == '%':
                result = left_val % right_val
            elif node.op == '==':
                result = 1 if left_val == right_val else 0
            elif node.op == '!=':
                result = 1 if left_val != right_val else 0
            elif node.op == '<':
                result = 1 if left_val < right_val else 0
            elif node.op == '<=':
                result = 1 if left_val <= right_val else 0
            elif node.op == '>':
                result = 1 if left_val > right_val else 0
            elif node.op == '>=':
                result = 1 if left_val >= right_val else 0
            elif node.op == '&&':
                result = 1 if (left_val and right_val) else 0
            elif node.op == '||':
                result = 1 if (left_val or right_val) else 0
            else:
                # 不支持的操作符，返回原表达式
                return node
            
            # 返回计算结果的字面量
            return Literal(result)
        
        # 如果不能折叠，返回原节点
        return node
    
    # 访问一元表达式节点
    def visit_unary_expr(self, node):
        # 先递归折叠子表达式
        node.expr = node.expr.accept(self)
        
        # 如果子表达式是字面量，执行常量折叠
        if isinstance(node.expr, Literal):
            val = node.expr.value
            
            # 根据操作符执行计算
            if node.op == '+':
                result = val
            elif node.op == '-':
                result = -val
            else:
                # 不支持的操作符，返回原表达式
                return node
            
            # 返回计算结果的字面量
            return Literal(result)
        
        # 如果不能折叠，返回原节点
        return node
    
    # 访问标识符节点
    def visit_identifier(self, node):
        return node
    
    # 访问字面量节点
    def visit_literal(self, node):
        return node
    
    # 访问函数调用节点
    def visit_function_call(self, node):
        # 处理函数调用的参数
        node.args = [arg.accept(self) for arg in node.args]
        return node
    
    # 访问字符串字面量节点
    def visit_string_literal(self, node):
        return node
