from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 常量传播Pass
class ConstantPropagationPass(Pass):
    def __init__(self):
        super().__init__("ConstantPropagationPass")
    
    def run(self, ast):
        visitor = ConstantPropagationVisitor()
        return ast.accept(visitor)

# 常量传播访问器
class ConstantPropagationVisitor:
    def __init__(self):
        # 常量值映射：变量名 -> 常量值
        self.constant_values = {}
    
    # 访问程序节点
    def visit_program(self, node):
        node.functions = [func.accept(self) for func in node.functions]
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 为每个函数创建新的常量值映射
        old_constant_values = self.constant_values
        self.constant_values = {}
        
        # 处理参数
        for param in node.params:
            # 参数不是常量，所以不添加到映射中
            if param.name in self.constant_values:
                del self.constant_values[param.name]
        
        # 处理函数体
        node.body = node.body.accept(self)
        
        # 恢复旧的常量值映射
        self.constant_values = old_constant_values
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        # 为块创建新的常量值映射（块级作用域）
        old_constant_values = self.constant_values.copy()
        
        # 处理块中的语句
        node.statements = [stmt.accept(self) for stmt in node.statements]
        
        # 恢复旧的常量值映射
        self.constant_values = old_constant_values
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        if node.init_expr:
            node.init_expr = node.init_expr.accept(self)
            # 如果初始化表达式是常量，记录变量的常量值
            if isinstance(node.init_expr, Literal):
                self.constant_values[node.name] = node.init_expr.value
            else:
                # 如果不是常量，移除之前的映射
                if node.name in self.constant_values:
                    del self.constant_values[node.name]
        else:
            # 没有初始化表达式，不是常量
            if node.name in self.constant_values:
                del self.constant_values[node.name]
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        # 处理赋值表达式
        node.expr = node.expr.accept(self)
        
        # 如果是给变量赋值
        if isinstance(node.target, Identifier):
            var_name = node.target.name
            # 如果赋值表达式是常量，更新变量的常量值
            if isinstance(node.expr, Literal):
                self.constant_values[var_name] = node.expr.value
            else:
                # 如果不是常量，移除之前的映射
                if var_name in self.constant_values:
                    del self.constant_values[var_name]
        
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 处理then分支（需要保存和恢复常量值映射）
        old_constant_values = self.constant_values.copy()
        node.then_branch = node.then_branch.accept(self)
        
        # 恢复旧的常量值映射，然后处理else分支
        self.constant_values = old_constant_values
        if node.else_branch:
            node.else_branch = node.else_branch.accept(self)
        
        return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 1. 找出循环变量
        loop_vars = self._find_loop_variables(node.condition)
        
        # 2. 保存当前常量值映射
        old_constant_values = self.constant_values.copy()
        
        # 3. 移除循环变量的常量映射（循环变量不是常量）
        for var in loop_vars:
            if var in self.constant_values:
                del self.constant_values[var]
        
        # 4. 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 5. 处理循环体
        node.body = node.body.accept(self)
        
        # 6. 恢复旧的常量值映射
        self.constant_values = old_constant_values
        return node
    
    # 辅助方法：找出循环变量
    def _find_loop_variables(self, condition):
        loop_vars = set()
        
        def traverse(expr):
            if isinstance(expr, BinaryExpr):
                # 简单判断：如果是比较操作，并且有一个操作数是字面量，那么另一个操作数可能是循环变量
                if expr.op in ['<', '<=', '>', '>=']:
                    if isinstance(expr.left, Literal) and isinstance(expr.right, Identifier):
                        loop_vars.add(expr.right.name)
                    elif isinstance(expr.right, Literal) and isinstance(expr.left, Identifier):
                        loop_vars.add(expr.left.name)
                else:
                    traverse(expr.left)
                    traverse(expr.right)
            elif isinstance(expr, UnaryExpr):
                traverse(expr.expr)
            elif isinstance(expr, Identifier):
                # 不直接将所有标识符都视为循环变量，只处理比较操作中的标识符
                pass
        
        traverse(condition)
        return loop_vars
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            node.expr = node.expr.accept(self)
        return node
    
    # 访问二进制表达式节点
    def visit_binary_expr(self, node):
        node.left = node.left.accept(self)
        node.right = node.right.accept(self)
        return node
    
    # 访问一元表达式节点
    def visit_unary_expr(self, node):
        node.expr = node.expr.accept(self)
        return node
    
    # 访问标识符节点
    def visit_identifier(self, node):
        # 如果变量是常量，用常量值替换
        if node.name in self.constant_values:
            return Literal(self.constant_values[node.name])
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
