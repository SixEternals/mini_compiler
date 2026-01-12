from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 循环外提（Loop Invariant Code Motion）Pass
class LoopInvariantCodeMotionPass(Pass):
    def __init__(self):
        super().__init__("LoopInvariantCodeMotionPass")
    
    def run(self, ast):
        visitor = LoopInvariantCodeMotionVisitor()
        return ast.accept(visitor)

# 循环外提访问器
class LoopInvariantCodeMotionVisitor:
    def __init__(self):
        # 用于跟踪当前循环中的循环变量
        self.current_loop_vars = set()
        # 用于跟踪循环内被修改的变量
        self.modified_in_loop = set()
    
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
    
    # 访问while语句节点（循环外提的核心逻辑）
    def visit_while_statement(self, node):
        # 1. 找出循环变量
        loop_vars = self._find_loop_variables(node.condition)
        
        # 2. 保存当前状态并设置新的循环变量和被修改变量集合
        old_loop_vars = self.current_loop_vars
        old_modified_in_loop = self.modified_in_loop
        
        self.current_loop_vars = loop_vars
        self.modified_in_loop = set()
        
        # 3. 确保循环体是块
        if not isinstance(node.body, Block):
            node.body = Block([node.body])
        
        # 4. 先处理循环体内部的语句，以便常量折叠等操作先执行
        # 同时跟踪哪些变量在循环内被修改
        for i, stmt in enumerate(node.body.statements):
            # 先分析语句是否修改了变量
            if isinstance(stmt, Assignment):
                if isinstance(stmt.target, Identifier):
                    self.modified_in_loop.add(stmt.target.name)
            elif isinstance(stmt, Declaration):
                self.modified_in_loop.add(stmt.name)
            
            node.body.statements[i] = stmt.accept(self)
        
        # 5. 分析循环体，找出不变语句
        invariant_stmts = []
        variant_stmts = []
        
        for stmt in node.body.statements:
            if self._is_invariant_statement(stmt):
                invariant_stmts.append(stmt)
            else:
                variant_stmts.append(stmt)
        
        # 6. 更新循环体，只保留变化的语句
        node.body.statements = variant_stmts
        
        # 7. 恢复旧的状态
        self.current_loop_vars = old_loop_vars
        self.modified_in_loop = old_modified_in_loop
        
        # 8. 如果有不变语句，返回包含外提语句和循环的新块
        if invariant_stmts:
            return Block(invariant_stmts + [node])
        
        return node
    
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
    
    # 辅助方法：判断一个语句是否是不变的
    def _is_invariant_statement(self, stmt):
        if isinstance(stmt, Declaration):
            # 声明语句如果初始化表达式是不变的，并且变量名不在循环变量中，则是不变的
            if stmt.init_expr and self._is_invariant_expression(stmt.init_expr):
                return stmt.name not in self.current_loop_vars
            return False
        elif isinstance(stmt, Assignment):
            # 赋值语句如果目标不在循环变量中，并且表达式是不变的，则是不变的
            if isinstance(stmt.target, Identifier):
                # 如果是循环变量的赋值，不是不变的
                if stmt.target.name in self.current_loop_vars:
                    return False
                # 其他赋值语句，检查表达式是否不变
                # 注意：这里只外提那些只读取不变变量的赋值语句
                return self._is_invariant_expression(stmt.expr)
        
        return False
    

    
    # 辅助方法：判断一个表达式是否是不变的
    def _is_invariant_expression(self, expr):
        if isinstance(expr, Literal):
            return True
        elif isinstance(expr, Identifier):
            # 如果是循环变量或在循环内被修改的变量，不是不变的
            return expr.name not in self.current_loop_vars and expr.name not in self.modified_in_loop
        elif isinstance(expr, BinaryExpr):
            # 二元表达式如果左右操作数都是不变的，则是不变的
            return (self._is_invariant_expression(expr.left) and 
                    self._is_invariant_expression(expr.right))
        elif isinstance(expr, UnaryExpr):
            # 一元表达式如果操作数是不变的，则是不变的
            return self._is_invariant_expression(expr.expr)
        elif isinstance(expr, FunctionCall):
            # 函数调用如果所有参数都是不变的，则是不变的
            return all(self._is_invariant_expression(arg) for arg in expr.args)
        
        return False
