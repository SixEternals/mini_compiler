# 控制流分析器

from src.analysis.base_analysis import AnalysisPass
from src.frontend.ast.ast_nodes import *

class ControlFlowAnalysis(AnalysisPass):
    def __init__(self):
        super().__init__("ControlFlowAnalysis")
        self.results = {
            "basic_blocks": [],       # 基本块列表
            "edges": [],              # 边列表 (source, target)
            "block_statements": {},   # 基本块ID -> [语句列表]
            "entry_block": None,      # 入口基本块ID
            "exit_block": None,       # 出口基本块ID
            "max_depth": 0,           # 控制流图最大深度
            "total_blocks": 0,        # 基本块总数
            "total_edges": 0          # 边总数
        }
    
    def run(self, ast):
        """执行控制流分析"""
        visitor = ControlFlowAnalysisVisitor()
        ast.accept(visitor)
        
        # 收集结果
        self.results["basic_blocks"] = visitor.basic_blocks
        self.results["edges"] = visitor.edges
        self.results["block_statements"] = visitor.block_statements
        self.results["entry_block"] = visitor.entry_block
        self.results["exit_block"] = visitor.exit_block
        self.results["total_blocks"] = len(visitor.basic_blocks)
        self.results["total_edges"] = len(visitor.edges)
        
        # 计算控制流图的最大深度
        if visitor.basic_blocks:
            self.results["max_depth"] = self._calculate_max_depth()
        
        return ast
    
    def _calculate_max_depth(self):
        """计算控制流图的最大深度"""
        if not self.results["entry_block"]:
            return 0
        
        visited = set()
        max_depth = 0
        
        def dfs(block_id, depth):
            nonlocal max_depth
            if block_id in visited:
                return
            
            visited.add(block_id)
            max_depth = max(max_depth, depth)
            
            # 查找所有从当前块出发的边
            for source, target in self.results["edges"]:
                if source == block_id:
                    dfs(target, depth + 1)
        
        dfs(self.results["entry_block"], 1)
        return max_depth

class ControlFlowAnalysisVisitor:
    def __init__(self):
        self.basic_blocks = []
        self.edges = []
        self.block_statements = {}
        self.current_block = []
        self.current_block_id = 0
        self.entry_block = None
        self.exit_block = None
        self.function_stack = []  # 跟踪函数调用
    
    def _create_new_block(self):
        """创建一个新的基本块"""
        if self.current_block:
            # 添加当前块到块列表
            block_id = self.current_block_id
            self.basic_blocks.append(block_id)
            self.block_statements[block_id] = self.current_block.copy()
            
            # 如果是第一个块，设置为入口块
            if self.entry_block is None:
                self.entry_block = block_id
            
            # 增加块ID计数器
            self.current_block_id += 1
            
            # 清空当前块
            self.current_block = []
            
            return block_id
        return None
    
    def _add_to_current_block(self, stmt):
        """将语句添加到当前基本块"""
        self.current_block.append(stmt)
    
    def _add_edge(self, source, target):
        """添加一条控制流边"""
        self.edges.append((source, target))
    
    # 访问程序节点
    def visit_program(self, node):
        for func in node.functions:
            func.accept(self)
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 重置控制流图状态
        self.basic_blocks = []
        self.edges = []
        self.block_statements = {}
        self.current_block = []
        self.current_block_id = 0
        self.entry_block = None
        self.exit_block = None
        
        # 开始一个新的基本块作为函数入口
        self.function_stack.append(node.name)
        
        # 处理函数体
        node.body.accept(self)
        
        # 结束最后一个基本块
        last_block = self._create_new_block()
        if last_block is not None:
            self.exit_block = last_block
        
        self.function_stack.pop()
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
        self._add_to_current_block(node)
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        self._add_to_current_block(node)
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 结束当前基本块
        current_block = self._create_new_block()
        if current_block is None:
            current_block = self.current_block_id
            self._create_new_block()
        
        # 创建then分支和else分支的基本块
        # 处理条件
        node.condition.accept(self)
        
        # 处理then分支
        then_start = self.current_block_id
        node.then_branch.accept(self)
        then_end = self._create_new_block()
        
        # 添加从当前块到then分支的边
        self._add_edge(current_block, then_start)
        
        # 处理else分支
        else_start = None
        else_end = None
        if node.else_branch:
            else_start = self.current_block_id
            node.else_branch.accept(self)
            else_end = self._create_new_block()
            # 添加从当前块到else分支的边
            self._add_edge(current_block, else_start)
        
        # 合并点：创建一个新的基本块作为合并点
        merge_block = self.current_block_id
        
        # 添加从then分支到合并点的边
        self._add_edge(then_end, merge_block)
        
        # 添加从else分支到合并点的边
        if else_end:
            self._add_edge(else_end, merge_block)
        
        return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 创建循环的基本块结构
        loop_start = self.current_block_id
        
        # 结束当前基本块
        current_block = self._create_new_block()
        if current_block is None:
            current_block = loop_start
        
        # 添加从当前块到循环头的边
        self._add_edge(current_block, loop_start)
        
        # 处理循环条件
        node.condition.accept(self)
        
        # 循环头块
        loop_header = self._create_new_block()
        
        # 循环体块
        body_start = self.current_block_id
        node.body.accept(self)
        body_end = self._create_new_block()
        
        # 循环结束块
        loop_end = self.current_block_id
        
        # 添加控制流边
        self._add_edge(loop_header, body_start)  # 条件为真，进入循环体
        self._add_edge(loop_header, loop_end)    # 条件为假，退出循环
        self._add_edge(body_end, loop_start)     # 循环体结束，回到循环头
        
        return node
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        self._add_to_current_block(node)
        
        # return语句结束当前基本块
        return_block = self._create_new_block()
        if return_block is not None:
            self.exit_block = return_block
        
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
