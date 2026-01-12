from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 循环展开（Loop Unrolling）Pass
class LoopUnrollingPass(Pass):
    def __init__(self, unroll_factor=2):
        super().__init__("LoopUnrollingPass")
        # 默认展开因子为2
        self.unroll_factor = unroll_factor
    
    def run(self, ast):
        visitor = LoopUnrollingVisitor(self.unroll_factor)
        return ast.accept(visitor)

# 循环展开访问器
class LoopUnrollingVisitor:
    def __init__(self, unroll_factor):
        self.unroll_factor = unroll_factor
        # 用于跟踪循环变量
        self.loop_variables = []
        # 用于跟踪嵌套的块
        self.block_stack = []
    
    # 访问程序节点
    def visit_program(self, node):
        node.functions = [func.accept(self) for func in node.functions]
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 处理函数体
        node.body = node.body.accept(self)
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        # 保存当前状态
        self.block_stack.append(self.loop_variables.copy())
        
        # 处理块中的语句
        new_statements = []
        for stmt in node.statements:
            processed_stmt = stmt.accept(self)
            # 如果处理后的语句是一个块，将其语句合并到当前块中
            if isinstance(processed_stmt, Block):
                new_statements.extend(processed_stmt.statements)
            else:
                new_statements.append(processed_stmt)
        
        node.statements = new_statements
        
        # 恢复状态
        self.loop_variables = self.block_stack.pop()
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
    
    # 访问while语句节点（循环展开的核心逻辑）
    def visit_while_statement(self, node):
        # 保存当前的循环变量
        old_loop_variables = self.loop_variables.copy()
        
        # 分析循环条件，找出循环变量
        loop_vars = self._find_loop_variables(node.condition)
        self.loop_variables.extend(loop_vars)
        
        # 尝试识别可以展开的循环（简单的计数器循环）
        loop_info = self._analyze_loop(node)
        
        if loop_info:
            # 可以展开的循环
            unrolled_loop = self._unroll_loop(node, loop_info)
            result = unrolled_loop
        else:
            # 不能展开的循环，正常处理
            node.body = node.body.accept(self)
            result = node
        
        # 恢复旧的循环变量
        self.loop_variables = old_loop_variables
        
        return result
    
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
        
        def find_vars(expr):
            if isinstance(expr, BinaryExpr):
                find_vars(expr.left)
                find_vars(expr.right)
            elif isinstance(expr, UnaryExpr):
                find_vars(expr.expr)
            elif isinstance(expr, Identifier):
                # 简单假设：在条件中使用的变量都是循环变量
                loop_vars.add(expr.name)
        
        find_vars(condition)
        return list(loop_vars)
    
    # 辅助方法：分析循环，判断是否可以展开
    def _analyze_loop(self, loop_node):
        # 简单分析：只处理计数器类型的循环
        # 假设循环形式为：while (i < limit) { ... i++; ... }
        
        loop_vars = self._find_loop_variables(loop_node.condition)
        if not loop_vars:
            return None
        
        counter_var = loop_vars[0]  # 假设第一个变量是计数器
        
        # 检查循环体中是否有计数器的更新
        increment_found = False
        increment_amount = 1  # 默认增量为1
        
        # 检查循环体中的语句
        for stmt in loop_node.body.statements:
            if isinstance(stmt, Assignment):
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    # 检查是否是简单的增量操作
                    if isinstance(stmt.expr, BinaryExpr):
                        if stmt.expr.op == '+':
                            if isinstance(stmt.expr.left, Identifier) and stmt.expr.left.name == counter_var:
                                if isinstance(stmt.expr.right, Literal):
                                    increment_amount = stmt.expr.right.value
                                    increment_found = True
                            elif isinstance(stmt.expr.right, Identifier) and stmt.expr.right.name == counter_var:
                                if isinstance(stmt.expr.left, Literal):
                                    increment_amount = stmt.expr.left.value
                                    increment_found = True
        
        # 尝试获取循环的上限（简化处理，假设上限是一个常量）
        limit = None
        if isinstance(loop_node.condition, BinaryExpr):
            if loop_node.condition.op in ['<', '<=', '>', '>=']:
                # 检查条件的右操作数是否是常量
                if isinstance(loop_node.condition.right, Literal):
                    limit = loop_node.condition.right.value
                # 或者是一个标识符，假设它是一个常量
                elif isinstance(loop_node.condition.right, Identifier):
                    # 这里简化处理，假设标识符是一个常量
                    # 实际应该进行常量传播，但为了简单起见，我们只处理已知的常量
                    pass
        
        # 即使没有找到增量操作，我们仍然返回循环信息，以便进行部分展开
        return {
            'counter_var': counter_var,
            'increment_amount': increment_amount,
            'limit': limit
        }
    
    # 辅助方法：展开循环
    def _unroll_loop(self, loop_node, loop_info):
        unroll_factor = self.unroll_factor
        counter_var = loop_info['counter_var']
        increment_amount = loop_info['increment_amount']
        limit = loop_info['limit']
        
        # 创建一个新的块来保存展开后的代码
        unrolled_code = []
        
        # 简化处理：只进行部分展开，不进行完全展开
        # 创建一个新的块来保存展开后的代码
        unrolled_block = Block([])
        
        # 复制原始循环体多次
        for i in range(unroll_factor):
            # 创建循环体的副本
            body_copy = self._copy_ast_node(loop_node.body)
            
            # 将副本添加到展开后的块中
            if isinstance(body_copy, Block):
                unrolled_block.statements.extend(body_copy.statements)
            else:
                unrolled_block.statements.append(body_copy)
        
        # 创建一个新的循环，迭代次数减少
        new_condition = loop_node.condition
        new_body = unrolled_block
        new_loop = WhileStatement(new_condition, new_body)
        
        return new_loop
    
    # 辅助方法：替换循环体中的循环变量引用
    def _replace_loop_variable(self, node, var_name, value):
        if isinstance(node, Block):
            for i, stmt in enumerate(node.statements):
                node.statements[i] = self._replace_loop_variable(stmt, var_name, value)
        elif isinstance(node, Assignment):
            node.target = self._replace_loop_variable(node.target, var_name, value)
            node.expr = self._replace_loop_variable(node.expr, var_name, value)
        elif isinstance(node, BinaryExpr):
            node.left = self._replace_loop_variable(node.left, var_name, value)
            node.right = self._replace_loop_variable(node.right, var_name, value)
        elif isinstance(node, UnaryExpr):
            node.expr = self._replace_loop_variable(node.expr, var_name, value)
        elif isinstance(node, Identifier):
            if node.name == var_name:
                return Literal(value)
        elif isinstance(node, FunctionCall):
            for i, arg in enumerate(node.args):
                node.args[i] = self._replace_loop_variable(arg, var_name, value)
        
        return node
    
    # 辅助方法：复制AST节点
    def _copy_ast_node(self, node):
        # 简单的AST节点复制实现
        if isinstance(node, Block):
            return Block([self._copy_ast_node(stmt) for stmt in node.statements])
        elif isinstance(node, Declaration):
            init_expr = self._copy_ast_node(node.init_expr) if node.init_expr else None
            return Declaration(node.var_type, node.name, init_expr)
        elif isinstance(node, Assignment):
            target = self._copy_ast_node(node.target)
            expr = self._copy_ast_node(node.expr)
            return Assignment(target, expr)
        elif isinstance(node, IfStatement):
            condition = self._copy_ast_node(node.condition)
            then_branch = self._copy_ast_node(node.then_branch)
            else_branch = self._copy_ast_node(node.else_branch) if node.else_branch else None
            return IfStatement(condition, then_branch, else_branch)
        elif isinstance(node, WhileStatement):
            condition = self._copy_ast_node(node.condition)
            body = self._copy_ast_node(node.body)
            return WhileStatement(condition, body)
        elif isinstance(node, ReturnStatement):
            expr = self._copy_ast_node(node.expr) if node.expr else None
            return ReturnStatement(expr)
        elif isinstance(node, BinaryExpr):
            left = self._copy_ast_node(node.left)
            right = self._copy_ast_node(node.right)
            return BinaryExpr(node.op, left, right)
        elif isinstance(node, UnaryExpr):
            expr = self._copy_ast_node(node.expr)
            return UnaryExpr(node.op, expr)
        elif isinstance(node, Identifier):
            return Identifier(node.name)
        elif isinstance(node, Literal):
            return Literal(node.value, node.value_type)
        elif isinstance(node, FunctionCall):
            args = [self._copy_ast_node(arg) for arg in node.args]
            return FunctionCall(node.name, args)
        else:
            # 如果遇到未知类型的节点，返回原节点
            return node
