# 变量分析器

from src.analysis.base_analysis import AnalysisPass
from src.frontend.ast.ast_nodes import *

class VariableAnalysis(AnalysisPass):
    def __init__(self):
        super().__init__("VariableAnalysis")
        self.results = {
            "variable_definitions": {},  # 变量名 -> (类型, 行号)
            "variable_uses": {},        # 变量名 -> [行号列表]
            "undefined_variables": {},  # 变量名 -> [行号列表]
            "unused_variables": {}      # 变量名 -> 行号
        }
        
    def run(self, ast):
        """执行变量分析"""
        visitor = VariableAnalysisVisitor()
        ast.accept(visitor)
        
        # 收集结果
        self.results = visitor.results
        
        # 识别未使用的变量
        for var_name, (_, line) in visitor.variable_definitions.items():
            if var_name not in visitor.variable_uses:
                self.results["unused_variables"][var_name] = line
        
        return ast

class VariableAnalysisVisitor:
    def __init__(self):
        self.variable_definitions = {}
        self.variable_uses = {}
        self.undefined_variables = {}
        self.results = {
            "variable_definitions": {},
            "variable_uses": {},
            "undefined_variables": {},
            "unused_variables": {}
        }
    
    # 访问程序节点
    def visit_program(self, node):
        for func in node.functions:
            func.accept(self)
        
        # 收集结果
        self.results["variable_definitions"] = self.variable_definitions
        self.results["variable_uses"] = self.variable_uses
        self.results["undefined_variables"] = self.undefined_variables
        
        return node
    
    # 访问函数节点
    def visit_function(self, node):
        # 重置局部变量跟踪
        local_definitions = {}
        local_uses = {}
        local_undefined = {}
        
        # 保存全局变量信息
        global_definitions = self.variable_definitions
        global_uses = self.variable_uses
        global_undefined = self.undefined_variables
        
        # 切换到局部变量跟踪
        self.variable_definitions = local_definitions
        self.variable_uses = local_uses
        self.undefined_variables = local_undefined
        
        # 记录函数参数
        for param in node.params:
            self.variable_definitions[param.name] = (param.param_type, 0)  # 行号为0表示参数
        
        # 处理函数体
        node.body.accept(self)
        
        # 合并局部变量和全局变量信息
        for var, (var_type, line) in local_definitions.items():
            if var not in global_definitions:
                global_definitions[var] = (var_type, line)
        
        for var, lines in local_uses.items():
            if var in global_uses:
                global_uses[var].extend(lines)
            else:
                global_uses[var] = lines
        
        for var, lines in local_undefined.items():
            if var in global_undefined:
                global_undefined[var].extend(lines)
            else:
                global_undefined[var] = lines
        
        # 恢复全局变量信息
        self.variable_definitions = global_definitions
        self.variable_uses = global_uses
        self.undefined_variables = global_undefined
        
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
        # 记录变量定义
        self.variable_definitions[node.name] = (node.var_type, node.line or 0)
        
        # 处理初始化表达式
        if node.init_expr:
            node.init_expr.accept(self)
        
        return node
    
    # 访问赋值节点
    def visit_assignment(self, node):
        # 处理目标变量
        if isinstance(node.target, Identifier):
            # 检查变量是否已定义
            if node.target.name not in self.variable_definitions:
                line = node.line or 0
                if node.target.name in self.undefined_variables:
                    self.undefined_variables[node.target.name].append(line)
                else:
                    self.undefined_variables[node.target.name] = [line]
        else:
            # 处理更复杂的目标（如数组访问）
            node.target.accept(self)
        
        # 处理赋值表达式
        node.expr.accept(self)
        
        return node
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 处理条件
        node.condition.accept(self)
        
        # 处理then分支
        node.then_branch.accept(self)
        
        # 处理else分支
        if node.else_branch:
            node.else_branch.accept(self)
        
        return node
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 处理条件
        node.condition.accept(self)
        
        # 处理循环体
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
        # 记录变量使用
        line = node.line or 0
        
        if node.name in self.variable_definitions:
            # 已定义的变量，记录使用位置
            if node.name in self.variable_uses:
                self.variable_uses[node.name].append(line)
            else:
                self.variable_uses[node.name] = [line]
        else:
            # 未定义的变量
            if node.name in self.undefined_variables:
                self.undefined_variables[node.name].append(line)
            else:
                self.undefined_variables[node.name] = [line]
        
        return node
    
    # 访问字面量节点
    def visit_literal(self, node):
        return node
    
    # 访问函数调用节点
    def visit_function_call(self, node):
        # 处理参数
        for arg in node.args:
            arg.accept(self)
        return node
