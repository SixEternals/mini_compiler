from src.frontend.ast.ast_nodes import *
from src.passes.base_pass import Pass

# 公共子表达式消除Pass
class CommonSubexpressionEliminationPass(Pass):
    def __init__(self):
        super().__init__("CommonSubexpressionEliminationPass")
    
    def run(self, ast):
        visitor = CommonSubexpressionEliminationVisitor()
        return ast.accept(visitor)

# 公共子表达式消除访问器
class CommonSubexpressionEliminationVisitor:
    def __init__(self):
        # 第一阶段：收集所有表达式的出现次数
        self.expr_counts = {}
        # 第二阶段：子表达式映射：表达式哈希 -> 临时变量名
        self.subexpr_map = {}
        # 临时变量计数器
        self.temp_counter = 0
        # 块栈，用于跟踪当前块
        self.block_stack = []
        # 当前块的临时变量声明
        self.temp_decls = []
        # 当前阶段（1：收集，2：替换）
        self.phase = 1
    
    # 访问程序节点
    def visit_program(self, node):
        # 第一阶段：收集所有表达式的出现次数
        for func in node.functions:
            func.accept(self)
        
        # 切换到第二阶段：替换公共子表达式
        self.phase = 2
        self.temp_counter = 0
        self.subexpr_map = {}
        
        # 第二阶段：处理所有函数
        for func in node.functions:
            func.accept(self)
        
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 为每个函数创建新的子表达式映射
        old_subexpr_map = self.subexpr_map
        self.subexpr_map = {}
        
        # 为每个函数重置临时变量计数器
        old_temp_counter = self.temp_counter
        self.temp_counter = 0
        
        # 处理函数体
        node.body = node.body.accept(self)
        
        # 恢复旧的子表达式映射和临时变量计数器
        self.subexpr_map = old_subexpr_map
        self.temp_counter = old_temp_counter
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        # 将当前块推入栈中
        self.block_stack.append(node)
        
        # 为块创建新的子表达式映射（块级作用域）
        old_subexpr_map = self.subexpr_map.copy()
        
        # 保存旧的临时变量声明
        old_temp_decls = self.temp_decls.copy()
        self.temp_decls = []
        
        # 首先处理所有语句，收集临时变量声明
        new_statements = []
        for stmt in node.statements:
            processed_stmt = stmt.accept(self)
            new_statements.append(processed_stmt)
        
        # 在块的开头添加临时变量声明
        node.statements = self.temp_decls + new_statements
        
        # 恢复旧的子表达式映射和临时变量声明
        self.subexpr_map = old_subexpr_map
        self.temp_decls = old_temp_decls
        
        # 将当前块从栈中弹出
        self.block_stack.pop()
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        if node.init_expr:
            node.init_expr = node.init_expr.accept(self)
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        node.expr = node.expr.accept(self)
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 处理then分支（需要保存和恢复子表达式映射）
        old_subexpr_map = self.subexpr_map.copy()
        node.then_branch = node.then_branch.accept(self)
        
        # 恢复旧的子表达式映射，然后处理else分支
        self.subexpr_map = old_subexpr_map
        if node.else_branch:
            node.else_branch = node.else_branch.accept(self)
        
        return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 处理条件表达式
        node.condition = node.condition.accept(self)
        
        # 处理循环体（需要保存和恢复子表达式映射）
        old_subexpr_map = self.subexpr_map.copy()
        node.body = node.body.accept(self)
        
        # 恢复旧的子表达式映射
        self.subexpr_map = old_subexpr_map
        
        return node
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            node.expr = node.expr.accept(self)
        return node
    
    # 访问二进制表达式节点
    def visit_binary_expr(self, node):
        if self.phase == 1:
            # 第一阶段：收集表达式出现次数
            # 递归收集左右子表达式
            left = node.left.accept(self)
            right = node.right.accept(self)
            
            # 为表达式创建唯一的哈希
            expr_hash = self._get_expr_hash(node)
            
            if expr_hash not in self.expr_counts:
                self.expr_counts[expr_hash] = 0
            self.expr_counts[expr_hash] += 1
            
            return node
        else:
            # 第二阶段：替换公共子表达式
            # 递归处理左右子表达式
            node.left = node.left.accept(self)
            node.right = node.right.accept(self)
            
            # 为表达式创建唯一的哈希
            expr_hash = self._get_expr_hash(node)
            
            if expr_hash in self.subexpr_map:
                # 如果表达式已经存在，返回对应的临时变量
                return Identifier(self.subexpr_map[expr_hash])
            
            # 检查表达式是否重复出现
            if expr_hash in self.expr_counts and self.expr_counts[expr_hash] > 1:
                # 创建临时变量
                temp_var = f"_temp{self.temp_counter}"
                self.temp_counter += 1
                
                # 创建临时变量声明
                temp_decl = Declaration("int", temp_var, node)
                self._add_temp_declaration(temp_decl)
                
                # 添加到子表达式映射
                self.subexpr_map[expr_hash] = temp_var
                
                # 返回临时变量
                return Identifier(temp_var)
            
            # 不是公共子表达式，返回原始节点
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
    
    # 辅助方法：为表达式创建唯一的哈希
    def _get_expr_hash(self, node):
        if isinstance(node, BinaryExpr):
            left_hash = self._get_expr_hash(node.left)
            right_hash = self._get_expr_hash(node.right)
            return f"({left_hash}{node.op}{right_hash})"
        elif isinstance(node, Identifier):
            return node.name
        elif isinstance(node, Literal):
            return str(node.value)
        elif isinstance(node, UnaryExpr):
            expr_hash = self._get_expr_hash(node.expr)
            return f"{node.op}{expr_hash}"
        else:
            return str(node)
    
    # 辅助方法：添加临时变量声明到当前块
    def _add_temp_declaration(self, decl):
        # 将临时变量声明添加到当前块的临时声明列表中
        self.temp_decls.append(decl)