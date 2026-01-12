# 函数分析器

from src.analysis.base_analysis import AnalysisPass
from src.frontend.ast.ast_nodes import *

class FunctionAnalysis(AnalysisPass):
    def __init__(self):
        super().__init__("FunctionAnalysis")
        self.results = {
            "functions": [],              # 函数列表
            "function_count": 0,          # 函数总数
            "call_graph": [],             # 调用图 (caller, callee)
            "recursive_functions": [],    # 递归函数列表
            "function_signatures": {},    # 函数签名信息
            "parameter_counts": {},       # 函数参数数量
            "max_parameter_count": 0,     # 最大参数数量
            "average_parameter_count": 0.0  # 平均参数数量
        }
    
    def run(self, ast):
        """执行函数分析"""
        visitor = FunctionAnalysisVisitor()
        ast.accept(visitor)
        
        # 收集结果
        self.results["functions"] = visitor.functions
        self.results["function_count"] = len(visitor.functions)
        self.results["call_graph"] = visitor.call_graph
        self.results["recursive_functions"] = self._find_recursive_functions(visitor.call_graph)
        self.results["function_signatures"] = visitor.function_signatures
        self.results["parameter_counts"] = visitor.parameter_counts
        
        # 计算统计信息
        if visitor.parameter_counts:
            param_counts = list(visitor.parameter_counts.values())
            self.results["max_parameter_count"] = max(param_counts)
            self.results["average_parameter_count"] = sum(param_counts) / len(param_counts)
        
        return ast
    
    def _find_recursive_functions(self, call_graph):
        """识别递归函数"""
        recursive_functions = []
        
        for caller, callee in call_graph:
            if caller == callee:
                if caller not in recursive_functions:
                    recursive_functions.append(caller)
        
        return recursive_functions

class FunctionAnalysisVisitor:
    def __init__(self):
        self.functions = []
        self.call_graph = []
        self.function_signatures = {}
        self.parameter_counts = {}
        self.current_function = None
    
    # 访问程序节点
    def visit_program(self, node):
        for func in node.functions:
            func.accept(self)
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 记录函数信息
        func_name = node.name
        param_count = len(node.params)
        return_type = node.return_type
        
        # 保存当前函数名称
        old_function = self.current_function
        self.current_function = func_name
        
        # 收集函数信息
        self.functions.append({
            "name": func_name,
            "return_type": return_type,
            "parameter_count": param_count,
            "parameters": [(param.name, param.param_type) for param in node.params],
            "start_line": node.line or 0
        })
        
        # 记录函数签名和参数数量
        self.function_signatures[func_name] = {
            "return_type": return_type,
            "parameters": [(param.name, param.param_type) for param in node.params]
        }
        self.parameter_counts[func_name] = param_count
        
        # 处理函数体
        node.body.accept(self)
        
        # 恢复当前函数
        self.current_function = old_function
        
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
        if node.init_expr:
            node.init_expr.accept(self)
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        node.target.accept(self)
        node.expr.accept(self)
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
        node.condition.accept(self)
        node.body.accept(self)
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
        # 记录函数调用关系
        if self.current_function is not None:
            self.call_graph.append((self.current_function, node.name))
        
        # 处理函数参数
        for arg in node.args:
            arg.accept(self)
        
        return node
