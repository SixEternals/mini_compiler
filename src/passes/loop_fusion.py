from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 循环融合（Loop Fusion）Pass
class LoopFusionPass(Pass):
    def __init__(self):
        super().__init__("LoopFusionPass")
    
    def run(self, ast):
        visitor = LoopFusionVisitor()
        return ast.accept(visitor)

# 循环融合访问器
class LoopFusionVisitor:
    def __init__(self):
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
    
    # 访问块节点（循环融合的核心逻辑）
    def visit_block(self, node):
        # 保存当前状态
        self.block_stack.append([])
        
        # 处理块中的语句，寻找可以融合的循环
        i = 0
        while i < len(node.statements):
            # 检查是否有两个循环，可能中间隔了循环变量的重新初始化
            if i + 2 < len(node.statements):
                stmt1 = node.statements[i]
                mid_stmt = node.statements[i + 1]
                stmt2 = node.statements[i + 2]
                
                # 检查是否是两个while循环，中间是赋值语句
                if (isinstance(stmt1, WhileStatement) and 
                    isinstance(stmt2, WhileStatement) and
                    isinstance(mid_stmt, Assignment)):
                    
                    # 检查中间的赋值语句是否是对循环变量的重新初始化
                    loop_vars1 = self._find_loop_variables(stmt1.condition)
                    loop_vars2 = self._find_loop_variables(stmt2.condition)
                    
                    if loop_vars1 and loop_vars2 and loop_vars1[0] == loop_vars2[0]:
                        counter_var = loop_vars1[0]
                        
                        # 检查中间的赋值是否是对循环变量的初始化
                        if isinstance(mid_stmt.target, Identifier) and \
                           mid_stmt.target.name == counter_var and \
                           isinstance(mid_stmt.expr, Literal):
                            
                            # 检查两个循环是否可以融合
                            if self._are_conditions_equal(stmt1.condition, stmt2.condition):
                                # 创建一个新的循环，包含两个循环的操作
                                # 新循环应该只执行一次，从0到9
                                # 每次迭代同时更新a和b
                                
                                # 找出循环变量的初始值（通常是0）
                                init_val = mid_stmt.expr.value
                                
                                # 创建新的循环体，包含两个循环的操作
                                new_body = Block([])
                                
                                # 添加第一个循环的操作
                                for s in stmt1.body.statements:
                                    if isinstance(s, Assignment):
                                        if isinstance(s.target, Identifier) and s.target.name == counter_var:
                                            # 跳过计数器更新
                                            continue
                                    new_body.statements.append(s)
                                
                                # 添加第二个循环的操作
                                for s in stmt2.body.statements:
                                    if isinstance(s, Assignment):
                                        if isinstance(s.target, Identifier) and s.target.name == counter_var:
                                            # 跳过计数器更新
                                            continue
                                    new_body.statements.append(s)
                                
                                # 添加一次计数器更新
                                # 找出第一个循环的计数器更新语句
                                counter_update = None
                                for s in stmt1.body.statements:
                                    if isinstance(s, Assignment):
                                        if isinstance(s.target, Identifier) and s.target.name == counter_var:
                                            counter_update = s
                                            break
                                
                                if counter_update:
                                    new_body.statements.append(counter_update)
                                
                                # 创建新的循环
                                new_loop = WhileStatement(stmt1.condition, new_body)
                                
                                # 替换原来的三个语句（循环1 + 赋值 + 循环2）为融合后的循环
                                # 保留中间的赋值语句，因为它会重新初始化循环变量
                                # 然后执行新的循环
                                node.statements[i] = new_loop
                                del node.statements[i + 2]
                                
                                # 继续检查下一个语句
                                continue
            
            # 检查当前语句是否是一个循环
            if i + 1 < len(node.statements):
                stmt1 = node.statements[i]
                stmt2 = node.statements[i + 1]
                
                if isinstance(stmt1, WhileStatement) and isinstance(stmt2, WhileStatement):
                    # 检查两个循环是否可以融合
                    if self._can_fuse_loops(stmt1, stmt2):
                        # 融合两个循环
                        fused_loop = self._fuse_two_loops(stmt1, stmt2)
                        
                        # 替换原来的两个循环为融合后的循环
                        node.statements[i] = fused_loop
                        del node.statements[i + 1]
                        
                        # 继续检查下一个语句
                        continue
            
            # 处理当前语句
            node.statements[i] = node.statements[i].accept(self)
            i += 1
        
        # 恢复状态
        self.block_stack.pop()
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
        # 处理循环条件
        node.condition = node.condition.accept(self)
        
        # 处理循环体
        node.body = node.body.accept(self)
        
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
    # 辅助方法：判断两个循环是否可以融合
    def _can_fuse_loops(self, loop1, loop2):
        # 简化条件：只检查两个循环是否是while循环，并且具有相同的循环条件
        if not (isinstance(loop1, WhileStatement) and isinstance(loop2, WhileStatement)):
            return False
        
        # 检查两个循环是否具有相同的循环条件
        if self._are_conditions_equal(loop1.condition, loop2.condition):
            return True
        
        return False
    
    # 辅助方法：分析循环结构
    def _analyze_loop(self, loop_node):
        # 找出循环变量
        loop_vars = self._find_loop_variables(loop_node.condition)
        if not loop_vars:
            return None
        
        # 找出计数器更新语句
        counter_updates = []
        for stmt in loop_node.body.statements:
            if isinstance(stmt, Assignment):
                if isinstance(stmt.target, Identifier) and stmt.target.name in loop_vars:
                    counter_updates.append(stmt)
        
        return {
            'loop_vars': loop_vars,
            'counter_updates': counter_updates
        }
    
    # 辅助方法：找出循环变量
    def _find_loop_variables(self, condition):
        loop_vars = set()
        
        def find_vars(expr):
            if isinstance(expr, BinaryExpr):
                # 简单判断：如果是比较操作，并且有一个操作数是字面量或常量，那么另一个操作数可能是循环变量
                if expr.op in ['<', '<=', '>', '>=']:
                    # 检查左操作数是否是标识符，右操作数是否是字面量
                    if isinstance(expr.left, Identifier) and isinstance(expr.right, (Literal, Identifier)):
                        loop_vars.add(expr.left.name)
                    # 检查右操作数是否是标识符，左操作数是否是字面量
                    elif isinstance(expr.right, Identifier) and isinstance(expr.left, (Literal, Identifier)):
                        loop_vars.add(expr.right.name)
                else:
                    find_vars(expr.left)
                    find_vars(expr.right)
            elif isinstance(expr, UnaryExpr):
                find_vars(expr.expr)
            elif isinstance(expr, Identifier):
                # 不直接将标识符视为循环变量，只处理比较操作中的标识符
                pass
        
        find_vars(condition)
        return list(loop_vars)
    
    # 辅助方法：判断两个条件表达式是否相等
    def _are_conditions_equal(self, cond1, cond2):
        # 简单的条件比较实现
        if type(cond1) != type(cond2):
            return False
        
        if isinstance(cond1, BinaryExpr):
            return (cond1.op == cond2.op and 
                    self._are_expressions_equal(cond1.left, cond2.left) and 
                    self._are_expressions_equal(cond1.right, cond2.right))
        
        return False
    
    # 辅助方法：判断两个表达式是否相等
    def _are_expressions_equal(self, expr1, expr2):
        if type(expr1) != type(expr2):
            return False
        
        if isinstance(expr1, Identifier):
            return expr1.name == expr2.name
        elif isinstance(expr1, Literal):
            return expr1.value == expr2.value and expr1.value_type == expr2.value_type
        elif isinstance(expr1, BinaryExpr):
            return (expr1.op == expr2.op and 
                    self._are_expressions_equal(expr1.left, expr2.left) and 
                    self._are_expressions_equal(expr1.right, expr2.right))
        elif isinstance(expr1, UnaryExpr):
            return (expr1.op == expr2.op and 
                    self._are_expressions_equal(expr1.expr, expr2.expr))
        
        return False
    
    # 辅助方法：判断两个循环的计数器更新是否相等
    def _are_counter_updates_equal(self, loop1, loop2, counter_var):
        # 找出loop1中的计数器更新
        update1 = None
        for stmt in loop1.body.statements:
            if isinstance(stmt, Assignment):
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    update1 = stmt
                    break
        
        # 找出loop2中的计数器更新
        update2 = None
        for stmt in loop2.body.statements:
            if isinstance(stmt, Assignment):
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    update2 = stmt
                    break
        
        if not update1 or not update2:
            return False
        
        # 检查两个更新语句是否相同
        return self._are_assignments_equal(update1, update2)
    
    # 辅助方法：判断两个赋值语句是否相等
    def _are_assignments_equal(self, assign1, assign2):
        if not (isinstance(assign1.target, Identifier) and isinstance(assign2.target, Identifier)):
            return False
        
        if assign1.target.name != assign2.target.name:
            return False
        
        return self._are_expressions_equal(assign1.expr, assign2.expr)
    
    # 辅助方法：检查两个循环之间是否有依赖关系
    def _has_loop_dependencies(self, loop1, loop2):
        # 简单的依赖关系检查
        # 获取loop1中使用和定义的变量
        def1, use1 = self._get_loop_definitions_uses(loop1)
        # 获取loop2中使用和定义的变量
        def2, use2 = self._get_loop_definitions_uses(loop2)
        
        # 检查是否有写后读依赖（loop1定义，loop2使用）
        if def1.intersection(use2):
            return True
        
        # 检查是否有读后写依赖（loop1使用，loop2定义）
        if use1.intersection(def2):
            return True
        
        # 检查是否有写后写依赖（loop1和loop2都定义）
        if def1.intersection(def2):
            return True
        
        return False
    
    # 辅助方法：获取循环中定义和使用的变量
    def _get_loop_definitions_uses(self, loop_node):
        defined = set()
        used = set()
        
        def analyze_statement(stmt):
            if isinstance(stmt, Declaration):
                defined.add(stmt.name)
                if stmt.init_expr:
                    analyze_expression(stmt.init_expr)
            elif isinstance(stmt, Assignment):
                if isinstance(stmt.target, Identifier):
                    defined.add(stmt.target.name)
                analyze_expression(stmt.expr)
            elif isinstance(stmt, IfStatement):
                analyze_expression(stmt.condition)
                analyze_statement(stmt.then_branch)
                if stmt.else_branch:
                    analyze_statement(stmt.else_branch)
            elif isinstance(stmt, Block):
                for s in stmt.statements:
                    analyze_statement(s)
            elif isinstance(stmt, ReturnStatement):
                if stmt.expr:
                    analyze_expression(stmt.expr)
        
        def analyze_expression(expr):
            if isinstance(expr, Identifier):
                used.add(expr.name)
            elif isinstance(expr, BinaryExpr):
                analyze_expression(expr.left)
                analyze_expression(expr.right)
            elif isinstance(expr, UnaryExpr):
                analyze_expression(expr.expr)
            elif isinstance(expr, FunctionCall):
                for arg in expr.args:
                    analyze_expression(arg)
        
        # 分析循环体
        for stmt in loop_node.body.statements:
            analyze_statement(stmt)
        
        return defined, used
    
    # 辅助方法：融合两个循环
    def _fuse_two_loops(self, loop1, loop2):
        # 创建新的循环体，包含两个循环体的语句（除了重复的计数器更新）
        new_statements = []
        
        # 找出循环变量
        loop_vars = self._find_loop_variables(loop1.condition)
        counter_var = loop_vars[0] if loop_vars else None
        
        # 收集loop1中的计数器更新语句
        loop1_counter_updates = []
        for stmt in loop1.body.statements:
            if isinstance(stmt, Assignment) and counter_var:
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    loop1_counter_updates.append(stmt)
        
        # 收集loop2中的计数器更新语句
        loop2_counter_updates = []
        for stmt in loop2.body.statements:
            if isinstance(stmt, Assignment) and counter_var:
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    loop2_counter_updates.append(stmt)
        
        # 添加loop1的所有语句（除了计数器更新）
        for stmt in loop1.body.statements:
            is_counter_update = False
            if isinstance(stmt, Assignment) and counter_var:
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    is_counter_update = True
            if not is_counter_update:
                new_statements.append(stmt)
        
        # 添加loop2的所有语句（除了计数器更新）
        for stmt in loop2.body.statements:
            is_counter_update = False
            if isinstance(stmt, Assignment) and counter_var:
                if isinstance(stmt.target, Identifier) and stmt.target.name == counter_var:
                    is_counter_update = True
            if not is_counter_update:
                new_statements.append(stmt)
        
        # 添加计数器更新语句（只需要一组）
        new_statements.extend(loop1_counter_updates)
        
        # 创建新的循环体
        new_body = Block(new_statements)
        
        # 创建融合后的循环
        fused_loop = WhileStatement(loop1.condition, new_body)
        
        return fused_loop
