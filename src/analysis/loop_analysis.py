# 循环分析器

from src.analysis.base_analysis import AnalysisPass
from src.frontend.ast.ast_nodes import *

class LoopAnalysis(AnalysisPass):
    def __init__(self):
        super().__init__("LoopAnalysis")
        self.results = {
            "loops": [],              # 循环列表
            "loop_count": 0,          # 循环总数
            "nested_loops": [],       # 嵌套循环信息
            "loop_variables": {},     # 循环变量 -> 循环ID
            "invariants": {},         # 循环ID -> [不变表达式]
            "loop_entry_points": {},  # 循环ID -> 入口基本块
            "loop_exit_points": {}    # 循环ID -> 出口基本块
        }
    
    def run(self, ast):
        """执行循环分析"""
        visitor = LoopAnalysisVisitor()
        ast.accept(visitor)
        
        # 收集结果
        self.results["loops"] = visitor.loops
        self.results["loop_count"] = len(visitor.loops)
        self.results["nested_loops"] = self._find_nested_loops(visitor.loops)
        self.results["loop_variables"] = visitor.loop_variables
        self.results["invariants"] = visitor.invariants
        self.results["loop_entry_points"] = visitor.loop_entry_points
        self.results["loop_exit_points"] = visitor.loop_exit_points
        
        return ast
    
    def _find_nested_loops(self, loops):
        """识别嵌套循环"""
        nested_loops = []
        
        # 简单的嵌套检测，基于循环的起始行号
        for i, loop1 in enumerate(loops):
            for j, loop2 in enumerate(loops):
                if i != j and loop1["start_line"] < loop2["start_line"] < loop1["end_line"]:
                    nested_loops.append({
                        "outer_loop": i,
                        "inner_loop": j,
                        "outer_depth": loop1["depth"],
                        "inner_depth": loop2["depth"]
                    })
        
        return nested_loops

class LoopAnalysisVisitor:
    def __init__(self):
        self.loops = []
        self.loop_variables = {}
        self.invariants = {}
        self.loop_entry_points = {}
        self.loop_exit_points = {}
        self.loop_depth = 0
        self.current_loop_id = 0
    
    # 访问程序节点
    def visit_program(self, node):
        for func in node.functions:
            func.accept(self)
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 重置循环分析状态
        self.loop_depth = 0
        self.current_loop_id = 0
        
        node.body.accept(self)
        return node
    
    # 访问参数节点
    def visit_param(self, node):
        return node
    
    # 访问块节点
    def visit_block(self, node):
        for stmt in node.statements:
            stmt.accept(self)
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        node.condition.accept(self)
        node.then_branch.accept(self)
        if node.else_branch:
            node.else_branch.accept(self)
        return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 增加循环深度
        self.loop_depth += 1
        
        # 记录循环信息
        loop_id = self.current_loop_id
        loop = {
            "id": loop_id,
            "type": "while",
            "start_line": node.line or 0,
            "depth": self.loop_depth
        }
        
        # 找出循环变量
        loop_vars = self._find_loop_variables(node.condition)
        for var in loop_vars:
            self.loop_variables[var] = loop_id
        
        # 分析循环条件是否包含不变量
        invariants = self._find_invariants(node.condition, loop_vars)
        if invariants:
            self.invariants[loop_id] = invariants
        
        # 记录循环入口点（条件判断）
        self.loop_entry_points[loop_id] = loop_id
        
        # 处理循环体
        node.body.accept(self)
        
        # 记录循环结束行号
        if isinstance(node.body, Block):
            if node.body.statements:
                last_stmt = node.body.statements[-1]
                loop["end_line"] = getattr(last_stmt, "line", node.line or 0)
            else:
                loop["end_line"] = node.line or 0
        else:
            loop["end_line"] = getattr(node.body, "line", node.line or 0)
        
        # 记录循环出口点
        self.loop_exit_points[loop_id] = loop_id + 1
        
        # 添加循环到列表
        self.loops.append(loop)
        self.current_loop_id += 1
        
        # 减少循环深度
        self.loop_depth -= 1
        
        return node
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            node.expr.accept(self)
        return node
    
    # 访问二进制表达式节点
    def visit_binary_expr(self, node):
        node.left.accept(self)
        node.right.accept(self)
        return node
    
    # 访问一元表达式节点
    def visit_unary_expr(self, node):
        node.expr.accept(self)
        return node
    
    # 访问标识符节点
    def visit_identifier(self, node):
        return node
    
    # 访问字面量节点
    def visit_literal(self, node):
        return node
    
    # 访问函数调用节点
    def visit_function_call(self, node):
        for arg in node.args:
            arg.accept(self)
        return node
    
    def _find_loop_variables(self, condition):
        """找出循环变量"""
        loop_vars = set()
        
        def find_vars(expr):
            if isinstance(expr, BinaryExpr):
                # 简单判断：如果是比较操作，其中一个操作数是字面量，另一个是标识符
                if expr.op in ['<', '<=', '>', '>=', '==', '!=']:
                    if isinstance(expr.left, Identifier) and isinstance(expr.right, Literal):
                        loop_vars.add(expr.left.name)
                    elif isinstance(expr.right, Identifier) and isinstance(expr.left, Literal):
                        loop_vars.add(expr.right.name)
                    # 处理变量比较的情况（如 i < n）
                    elif isinstance(expr.left, Identifier) and isinstance(expr.right, Identifier):
                        # 简单处理：假设左边是循环变量
                        loop_vars.add(expr.left.name)
                
                # 递归处理子表达式
                find_vars(expr.left)
                find_vars(expr.right)
            elif isinstance(expr, UnaryExpr):
                find_vars(expr.expr)
        
        find_vars(condition)
        return list(loop_vars)
    
    def _find_invariants(self, expr, loop_vars):
        """找出循环不变量"""
        invariants = []
        
        def check_invariant(expr):
            if isinstance(expr, BinaryExpr):
                # 检查是否包含循环变量
                has_loop_var = False
                
                def has_var(e):
                    nonlocal has_loop_var
                    if isinstance(e, Identifier) and e.name in loop_vars:
                        has_loop_var = True
                    elif isinstance(e, BinaryExpr):
                        has_var(e.left)
                        has_var(e.right)
                    elif isinstance(e, UnaryExpr):
                        has_var(e.expr)
                
                has_var(expr)
                
                if not has_loop_var:
                    invariants.append(expr)
                
                # 递归检查子表达式
                check_invariant(expr.left)
                check_invariant(expr.right)
            elif isinstance(expr, UnaryExpr):
                check_invariant(expr.expr)
        
        check_invariant(expr)
        return invariants
