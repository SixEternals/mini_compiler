from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 死代码消除Pass
class DeadCodeEliminationPass(Pass):
    def __init__(self):
        super().__init__("DeadCodeEliminationPass")
    
    def run(self, ast):
        visitor = DeadCodeEliminationVisitor()
        return ast.accept(visitor)

# 死代码消除访问器
class DeadCodeEliminationVisitor:
    def __init__(self):
        # 标记当前块是否已经遇到return语句
        self.has_return = False
        
        # 变量使用跟踪
        self.variable_stack = []  # 栈结构，支持块级作用域
        self.var_used = set()  # 已使用的变量集合
        self.var_declared = set()  # 已声明的变量集合
        self.var_to_declaration = {}  # 变量名到声明语句的映射
    
    # 访问程序节点
    def visit_program(self, node):
        node.functions = [func.accept(self) for func in node.functions]
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        old_has_return = self.has_return
        self.has_return = False
        
        node.body = node.body.accept(self)
        
        self.has_return = old_has_return
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        old_has_return = self.has_return
        self.has_return = False
        
        # 进入新的作用域
        self.variable_stack.append({
            'declared': set(),
            'used': set()
        })
        
        # 处理块中的语句，移除return之后的代码
        new_statements = []
        for stmt in node.statements:
            if self.has_return:
                # 跳过return之后的语句
                continue
            
            # 访问当前语句
            new_stmt = stmt.accept(self)
            if new_stmt is not None:
                new_statements.append(new_stmt)
        
        # 离开作用域，处理该作用域内的未使用变量
        scope = self.variable_stack.pop()
        
        # 标记未使用的变量
        unused_vars = scope['declared'] - scope['used'] - self.var_used
        
        # 再次遍历语句，移除未使用变量的声明
        final_statements = []
        for stmt in new_statements:
            if isinstance(stmt, Declaration) and stmt.name in unused_vars:
                # 跳过未使用变量的声明
                # 但保留有初始值且初始值有副作用的声明（如函数调用）
                if stmt.init_expr and isinstance(stmt.init_expr, FunctionCall):
                    # 有副作用，保留
                    final_statements.append(stmt)
                continue
            final_statements.append(stmt)
        
        node.statements = final_statements
        
        self.has_return = old_has_return
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        # 处理初始化表达式
        if node.init_expr:
            node.init_expr = node.init_expr.accept(self)
        
        # 记录变量声明
        var_name = node.name
        self.var_declared.add(var_name)
        self.var_to_declaration[var_name] = node
        
        # 在当前作用域中记录声明
        if self.variable_stack:
            self.variable_stack[-1]['declared'].add(var_name)
        
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        # 处理目标和表达式
        node.target = node.target.accept(self)
        node.expr = node.expr.accept(self)
        
        # 检查是否是无用赋值
        # 简单版本：如果赋值的表达式没有副作用，且目标变量从未被使用
        # 注意：这是一个保守的实现，更复杂的情况需要更高级的分析
        
        # 检查表达式是否有副作用（目前只检查函数调用）
        has_side_effect = isinstance(node.expr, FunctionCall)
        
        if not has_side_effect:
            # 检查目标变量是否是标识符
            if isinstance(node.target, Identifier):
                var_name = node.target.name
                
                # 如果变量从未被使用过，则可以消除此赋值
                # 注意：这不会处理变量被多次赋值的情况
                if var_name not in self.var_used:
                    return None
        
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 检查条件是否是常量
        condition_is_constant = isinstance(node.condition, Literal)
        
        if condition_is_constant:
            # 条件是常量，只保留会执行的分支
            if node.condition.value != 0:  # 条件为真
                # 只保留then分支，移除else分支
                node.else_branch = None
                # 处理then分支
                node.then_branch = node.then_branch.accept(self)
                return node
            else:  # 条件为假
                if node.else_branch:
                    # 只保留else分支，移除then分支
                    node.then_branch = None
                    # 处理else分支
                    node.else_branch = node.else_branch.accept(self)
                    return node
                else:
                    # 没有else分支，移除整个if语句
                    return None
        else:
            # 条件不是常量，正常处理两个分支
            node.then_branch = node.then_branch.accept(self)
            if node.else_branch:
                node.else_branch = node.else_branch.accept(self)
            return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 检查条件是否是常量
        if isinstance(node.condition, Literal):
            if node.condition.value == 0:  # 条件永远为假，移除整个循环
                return None
        
        # 保存当前的has_return状态
        old_has_return = self.has_return
        self.has_return = False
        
        # 处理循环体，注意循环体内部的return不会影响外部块
        node.body = node.body.accept(self)
        
        # 恢复原来的has_return状态
        self.has_return = old_has_return
        
        return node
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            node.expr = node.expr.accept(self)
        
        # 标记遇到了return语句
        self.has_return = True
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
        # 标记变量为已使用
        var_name = node.name
        self.var_used.add(var_name)
        
        # 在当前作用域中记录使用
        if self.variable_stack:
            self.variable_stack[-1]['used'].add(var_name)
        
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
