from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 全局值编号Pass
class GlobalValueNumberingPass(Pass):
    def __init__(self):
        super().__init__("GlobalValueNumberingPass")
    
    def run(self, ast):
        visitor = GlobalValueNumberingVisitor()
        return ast.accept(visitor)

# 全局值编号访问器
class GlobalValueNumberingVisitor:
    def __init__(self):
        # 值表：value_number -> (表达式类型, 实际值, 表示该值的标识符)
        self.value_table = {}
        # 反向映射：表达式描述 -> value_number
        self.expr_to_value_number = {}
        # 下一个可用的值编号
        self.next_value_number = 0
        # 变量到值编号的映射
        self.var_to_value_number = {}
    
    # 访问程序节点
    def visit_program(self, node):
        node.functions = [func.accept(self) for func in node.functions]
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 为每个函数重置值表
        old_value_table = self.value_table
        old_expr_to_value_number = self.expr_to_value_number
        old_var_to_value_number = self.var_to_value_number
        old_next_value_number = self.next_value_number
        
        self.value_table = {}
        self.expr_to_value_number = {}
        self.var_to_value_number = {}
        self.next_value_number = 0
        
        # 处理函数体
        node.body = node.body.accept(self)
        
        # 恢复旧的值表
        self.value_table = old_value_table
        self.expr_to_value_number = old_expr_to_value_number
        self.var_to_value_number = old_var_to_value_number
        self.next_value_number = old_next_value_number
        
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        # 处理块中的语句
        node.statements = [stmt.accept(self) for stmt in node.statements]
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        if node.init_expr:
            node.init_expr = node.init_expr.accept(self)
            # 如果初始化表达式有值编号，记录变量到值编号的映射
            if hasattr(node.init_expr, '_value_number'):
                self.var_to_value_number[node.name] = node.init_expr._value_number
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        # 处理赋值表达式
        node.expr = node.expr.accept(self)
        
        # 如果是给变量赋值
        if isinstance(node.target, Identifier):
            var_name = node.target.name
            # 如果表达式有值编号，记录变量到值编号的映射
            if hasattr(node.expr, '_value_number'):
                self.var_to_value_number[var_name] = node.expr._value_number
        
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
        node.condition = node.condition.accept(self)
        node.body = node.body.accept(self)
        return node
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            node.expr = node.expr.accept(self)
        return node
    
    # 访问二进制表达式节点
    def visit_binary_expr(self, node):
        # 首先处理左右操作数
        node.left = node.left.accept(self)
        node.right = node.right.accept(self)
        
        # 为左右操作数获取值编号
        left_value_num = getattr(node.left, '_value_number', None)
        right_value_num = getattr(node.right, '_value_number', None)
        
        # 生成表达式描述
        expr_desc = f"binary_{node.op}_{left_value_num}_{right_value_num}"
        
        # 检查是否已经存在相同的表达式
        if expr_desc in self.expr_to_value_number:
            # 如果存在，使用已有的值
            value_num = self.expr_to_value_number[expr_desc]
            expr_type, actual_value, identifier = self.value_table[value_num]
            
            # 如果实际值已知，返回字面量
            if actual_value is not None:
                literal = Literal(actual_value)
                literal._value_number = value_num
                return literal
            # 否则返回标识符
            else:
                return identifier
        else:
            # 如果不存在，为该表达式分配新的值编号
            value_num = self.next_value_number
            self.next_value_number += 1
            
            # 计算实际值（如果可能）
            actual_value = None
            if isinstance(node.left, Literal) and isinstance(node.right, Literal):
                if node.op == '+':
                    actual_value = node.left.value + node.right.value
                elif node.op == '-':
                    actual_value = node.left.value - node.right.value
                elif node.op == '*':
                    actual_value = node.left.value * node.right.value
                elif node.op == '/':
                    if node.right.value != 0:
                        actual_value = node.left.value // node.right.value
                elif node.op == '%':
                    if node.right.value != 0:
                        actual_value = node.left.value % node.right.value
                elif node.op == '==':
                    actual_value = 1 if node.left.value == node.right.value else 0
                elif node.op == '!=':
                    actual_value = 1 if node.left.value != node.right.value else 0
                elif node.op == '<':
                    actual_value = 1 if node.left.value < node.right.value else 0
                elif node.op == '<=':
                    actual_value = 1 if node.left.value <= node.right.value else 0
                elif node.op == '>':
                    actual_value = 1 if node.left.value > node.right.value else 0
                elif node.op == '>=':
                    actual_value = 1 if node.left.value >= node.right.value else 0
            
            # 保存到值表
            self.value_table[value_num] = ("binary", actual_value, node)
            self.expr_to_value_number[expr_desc] = value_num
            
            # 为表达式节点设置值编号
            node._value_number = value_num
            
            return node
    
    # 访问一元表达式节点
    def visit_unary_expr(self, node):
        # 首先处理操作数
        node.expr = node.expr.accept(self)
        
        # 获取操作数的值编号
        expr_value_num = getattr(node.expr, '_value_number', None)
        
        # 生成表达式描述
        expr_desc = f"unary_{node.op}_{expr_value_num}"
        
        # 检查是否已经存在相同的表达式
        if expr_desc in self.expr_to_value_number:
            # 如果存在，使用已有的值
            value_num = self.expr_to_value_number[expr_desc]
            expr_type, actual_value, identifier = self.value_table[value_num]
            
            # 如果实际值已知，返回字面量
            if actual_value is not None:
                literal = Literal(actual_value)
                literal._value_number = value_num
                return literal
            # 否则返回标识符
            else:
                return identifier
        else:
            # 如果不存在，为该表达式分配新的值编号
            value_num = self.next_value_number
            self.next_value_number += 1
            
            # 计算实际值（如果可能）
            actual_value = None
            if isinstance(node.expr, Literal):
                if node.op == '-':
                    actual_value = -node.expr.value
                elif node.op == '!':
                    actual_value = 0 if node.expr.value != 0 else 1
            
            # 保存到值表
            self.value_table[value_num] = ("unary", actual_value, node)
            self.expr_to_value_number[expr_desc] = value_num
            
            # 为表达式节点设置值编号
            node._value_number = value_num
            
            return node
    
    # 访问标识符节点
    def visit_identifier(self, node):
        # 检查变量是否有值编号
        if node.name in self.var_to_value_number:
            value_num = self.var_to_value_number[node.name]
            expr_type, actual_value, identifier = self.value_table[value_num]
            
            # 如果实际值已知，返回字面量
            if actual_value is not None:
                literal = Literal(actual_value)
                literal._value_number = value_num
                return literal
            # 否则返回标识符
            else:
                # 设置值编号
                node._value_number = value_num
        
        return node
    
    # 访问字面量节点
    def visit_literal(self, node):
        # 生成表达式描述
        expr_desc = f"literal_{node.value}"
        
        # 检查是否已经存在相同的字面量
        if expr_desc in self.expr_to_value_number:
            # 如果存在，使用已有的值编号
            value_num = self.expr_to_value_number[expr_desc]
            node._value_number = value_num
        else:
            # 如果不存在，为该字面量分配新的值编号
            value_num = self.next_value_number
            self.next_value_number += 1
            
            # 保存到值表
            self.value_table[value_num] = ("literal", node.value, node)
            self.expr_to_value_number[expr_desc] = value_num
            
            # 为字面量节点设置值编号
            node._value_number = value_num
        
        return node
    
    # 访问函数调用节点
    def visit_function_call(self, node):
        # 处理函数调用的参数
        node.args = [arg.accept(self) for arg in node.args]
        return node
    
    # 访问字符串字面量节点
    def visit_string_literal(self, node):
        # 字符串字面量被视为唯一值，直接返回
        return node