import llvmlite.ir as ir
import llvmlite.binding as llvm
from src.backend.llvm.llvm_code_generator import LLVMCodeGenerator

class LLVMCodeGeneratorSSAImproved(LLVMCodeGenerator):
    """
    改进的SSA代码生成器，直接生成符合SSA规范的LLVM IR
    """
    
    def __init__(self):
        super().__init__()
        self.var_versions = {}  # 记录每个变量的当前版本号
        self.var_map = {}       # 记录每个变量版本的LLVM值
        self.current_var_map = {}  # 当前基本块中每个变量的最新版本
    
    def generate(self, ast):
        """生成LLVM IR"""
        return self.visit(ast)
    
    def visit_program(self, node):
        """访问程序节点"""
        # 创建模块
        self.module = ir.Module(name="sysy_module")
        self.module.triple = llvm.get_default_triple()
        
        # 设置类型映射
        self.type_map = {
            'int': ir.IntType(32),
            'void': ir.VoidType()
        }
        
        # 声明函数
        for func in node.functions:
            self.visit_function(func)
        
        return self.module
    
    def visit_function(self, node):
        """访问函数节点"""
        # 保存旧的状态
        old_current_func = self.current_func
        old_builder = self.builder
        old_var_versions = self.var_versions
        old_var_map = self.var_map
        old_current_var_map = self.current_var_map
        
        # 重置状态
        self.var_versions = {}
        self.var_map = {}
        self.current_var_map = {}
        
        # 获取函数返回类型
        return_type = self.type_map[node.return_type]
        
        # 解析函数参数类型
        arg_types = []
        for param in node.params:
            arg_types.append(self.type_map[param.var_type])
        
        # 创建函数类型
        func_type = ir.FunctionType(return_type, arg_types)
        
        # 在模块中声明函数
        func = ir.Function(self.module, func_type, name=node.name)
        self.current_func = func
        
        # 创建入口基本块
        entry_block = func.append_basic_block(name="entry")
        
        # 创建IR构建器
        self.builder = ir.IRBuilder(entry_block)
        
        # 设置函数参数
        for i, param in enumerate(node.params):
            param_val = func.args[i]
            param_val.name = param.name
            
            # 为参数创建初始版本
            self.var_versions[param.name] = 0
            self.var_map[(param.name, 0)] = param_val
            self.current_var_map[param.name] = param_val
        
        # 生成函数体
        self.visit_block(node.body)
        
        # 如果函数没有显式return语句，且返回类型为void，添加隐式return
        if return_type == self.type_map['void'] and not self.builder.block.is_terminated:
            self.builder.ret_void()
        
        # 恢复旧的状态
        self.current_func = old_current_func
        self.builder = old_builder
        self.var_versions = old_var_versions
        self.var_map = old_var_map
        self.current_var_map = old_current_var_map
        
        return func
    
    def visit_block(self, node):
        """访问块节点"""
        for stmt in node.statements:
            self.visit(stmt)
        return node
    
    def visit_declaration(self, node):
        """访问声明节点"""
        # 获取变量类型
        var_type = self.type_map[node.var_type]
        
        # 初始化变量
        var_val = None
        if node.init_expr:
            # 计算初始化值
            var_val = self.visit_expression(node.init_expr)
        else:
            # 默认初始化为0
            var_val = ir.Constant(var_type, 0)
        
        # 为变量创建初始版本
        if node.name not in self.var_versions:
            self.var_versions[node.name] = 0
        else:
            self.var_versions[node.name] += 1
        
        version = self.var_versions[node.name]
        self.var_map[(node.name, version)] = var_val
        self.current_var_map[node.name] = var_val
        
        # 设置变量名
        var_val.name = f"{node.name}.{version}"
        
        return var_val
    
    def visit_assignment(self, node):
        """访问赋值节点"""
        # 计算右侧表达式的值
        rhs_val = self.visit_expression(node.expr)
        
        # 更新变量版本
        if node.target.name not in self.var_versions:
            self.var_versions[node.target.name] = 0
        else:
            self.var_versions[node.target.name] += 1
        
        version = self.var_versions[node.target.name]
        
        # 存储新的变量值
        self.var_map[(node.target.name, version)] = rhs_val
        self.current_var_map[node.target.name] = rhs_val
        
        # 设置变量名
        rhs_val.name = f"{node.target.name}.{version}"
        
        return rhs_val
    
    def visit_if_statement(self, node):
        """访问if语句节点"""
        # 计算条件表达式
        cond_val = self.visit_expression(node.condition)
        
        # 确保条件表达式是i1类型
        if cond_val.type != ir.IntType(1):
            cond_val = self.builder.trunc(cond_val, ir.IntType(1), name="cond_trunc")
        
        # 创建then、else和merge基本块
        then_block = self.current_func.append_basic_block(name="then")
        else_block = self.current_func.append_basic_block(name="else")
        merge_block = self.current_func.append_basic_block(name="if_cont")
        
        # 从当前块分支到then或else块
        self.builder.cbranch(cond_val, then_block, else_block)
        
        # 保存当前变量映射用于then分支
        then_var_map = self.current_var_map.copy()
        
        # 生成then分支代码
        self.builder.position_at_end(then_block)
        if node.then_branch:
            self.visit(node.then_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 保存then分支结束时的变量映射
        then_end_var_map = self.current_var_map.copy()
        
        # 恢复当前变量映射用于else分支
        self.current_var_map = then_var_map.copy()
        
        # 生成else分支代码
        self.builder.position_at_end(else_block)
        if node.else_branch:
            self.visit(node.else_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 保存else分支结束时的变量映射
        else_end_var_map = self.current_var_map.copy()
        
        # 移动到合并块
        self.builder.position_at_end(merge_block)
        
        # 找出在两个分支中都被更新的变量
        common_vars = set(then_end_var_map.keys()) & set(else_end_var_map.keys())
        new_var_map = {}  # 合并后的变量映射
        
        # 处理每个变量
        for var_name in common_vars:
            # 如果变量在两个分支中都被更新，需要插入phi节点
            then_val = then_end_var_map[var_name]
            else_val = else_end_var_map[var_name]
            
            # 如果变量在两个分支中的值相同，不需要phi节点
            if then_val == else_val:
                new_var_map[var_name] = then_val
            else:
                # 创建phi节点
                phi = self.builder.phi(then_val.type, name=f"{var_name}.phi")
                
                # 设置phi节点的入口
                phi.add_incoming(then_val, then_block)
                phi.add_incoming(else_val, else_block)
                
                # 更新变量映射
                new_var_map[var_name] = phi
        
        # 处理只在一个分支中更新的变量
        for var_name, var_val in then_end_var_map.items():
            if var_name not in new_var_map:
                new_var_map[var_name] = var_val
        
        for var_name, var_val in else_end_var_map.items():
            if var_name not in new_var_map:
                new_var_map[var_name] = var_val
        
        # 更新当前变量映射
        self.current_var_map = new_var_map
        
        return merge_block
    
    def visit_while_statement(self, node):
        """访问while语句节点"""
        # 创建循环条件、循环体和出口基本块
        cond_block = self.current_func.append_basic_block(name="while_cond")
        body_block = self.current_func.append_basic_block(name="while_body")
        exit_block = self.current_func.append_basic_block(name="while_exit")
        
        # 保存循环前的变量映射
        pre_loop_var_map = self.current_var_map.copy()
        
        # 从当前块分支到条件块
        self.builder.branch(cond_block)
        
        # 生成条件块代码
        self.builder.position_at_end(cond_block)
        
        # 计算循环条件
        cond_val = self.visit_expression(node.condition)
        
        # 确保条件表达式是i1类型
        if cond_val.type != ir.IntType(1):
            cond_val = self.builder.trunc(cond_val, ir.IntType(1), name="cond_trunc")
        
        # 分支到循环体或循环出口
        self.builder.cbranch(cond_val, body_block, exit_block)
        
        # 生成循环体代码
        self.builder.position_at_end(body_block)
        
        # 访问循环体
        self.visit(node.body)
        
        # 如果循环体没有终止，分支回条件块
        if not self.builder.block.is_terminated:
            self.builder.branch(cond_block)
        
        # 移动到循环出口块
        self.builder.position_at_end(exit_block)
        
        # 在循环出口块中，使用循环前的变量映射
        # 这样可以确保在循环不执行时，所有变量都有定义
        self.current_var_map = pre_loop_var_map.copy()
        
        return exit_block
    
    def visit_return_statement(self, node):
        """访问return语句节点"""
        if node.expr:
            # 计算返回表达式的值
            ret_val = self.visit_expression(node.expr)
            self.builder.ret(ret_val)
        else:
            # 无返回值
            self.builder.ret_void()
        return None
    
    def visit_expression(self, node):
        """访问表达式节点"""
        return node.accept(self)
    
    def visit_binary_expression(self, node):
        """访问二元表达式节点"""
        # 计算左操作数
        left_val = self.visit_expression(node.left)
        
        # 计算右操作数
        right_val = self.visit_expression(node.right)
        
        # 根据操作符生成对应的指令
        if node.operator == '+':
            return self.builder.add(left_val, right_val, name="add")
        elif node.operator == '-':
            return self.builder.sub(left_val, right_val, name="sub")
        elif node.operator == '*':
            return self.builder.mul(left_val, right_val, name="mul")
        elif node.operator == '/':
            return self.builder.sdiv(left_val, right_val, name="div")
        elif node.operator == '%':
            return self.builder.srem(left_val, right_val, name="rem")
        elif node.operator == '<':
            return self.builder.icmp_signed('<', left_val, right_val, name="lt")
        elif node.operator == '<=':
            return self.builder.icmp_signed('<=', left_val, right_val, name="le")
        elif node.operator == '>':
            return self.builder.icmp_signed('>', left_val, right_val, name="gt")
        elif node.operator == '>=':
            return self.builder.icmp_signed('>=', left_val, right_val, name="ge")
        elif node.operator == '==':
            return self.builder.icmp_signed('==', left_val, right_val, name="eq")
        elif node.operator == '!=':
            return self.builder.icmp_signed('!=', left_val, right_val, name="ne")
        elif node.operator == '&&':
            return self.builder.and_(left_val, right_val, name="and")
        elif node.operator == '||':
            return self.builder.or_(left_val, right_val, name="or")
        else:
            raise ValueError(f"Unsupported operator: {node.operator}")
    
    def visit_unary_expression(self, node):
        """访问一元表达式节点"""
        # 计算操作数
        operand_val = self.visit_expression(node.operand)
        
        # 根据操作符生成对应的指令
        if node.operator == '-':
            return self.builder.neg(operand_val, name="neg")
        elif node.operator == '!':
            return self.builder.not_(operand_val, name="not")
        elif node.operator == '&':
            return self.builder.addr_of(operand_val, name="addr_of")
        elif node.operator == '*':
            return self.builder.load(operand_val, name="load")
        else:
            raise ValueError(f"Unsupported operator: {node.operator}")
    
    def visit_identifier(self, node):
        """访问标识符节点"""
        # 获取变量的当前版本值
        if node.name in self.current_var_map:
            return self.current_var_map[node.name]
        else:
            raise ValueError(f"Undefined variable: {node.name}")
    
    def visit_literal(self, node):
        """访问字面量节点"""
        if isinstance(node.value, int):
            return ir.Constant(ir.IntType(32), node.value)
        elif isinstance(node.value, str):
            # 创建字符串常量
            str_val = ir.GlobalVariable(self.module, ir.ArrayType(ir.IntType(8), len(node.value) + 1), name=f"str_const_{id(node)}")
            str_val.initializer = ir.Constant(ir.ArrayType(ir.IntType(8), len(node.value) + 1), bytearray(node.value + '\0', 'utf-8'))
            str_val.global_constant = True
            
            # 获取字符串的指针
            return self.builder.gep(str_val, [ir.Constant(ir.IntType(32), 0), ir.Constant(ir.IntType(32), 0)], name="str_ptr")
        else:
            raise ValueError(f"Unsupported literal type: {type(node.value)}")
    
    def visit_function_call(self, node):
        """访问函数调用节点"""
        # 获取函数
        if node.name not in self.module.functions:
            raise ValueError(f"Undefined function: {node.name}")
        func = self.module.functions[node.name]
        
        # 计算参数值
        arg_vals = []
        for arg in node.args:
            arg_vals.append(self.visit_expression(arg))
        
        # 调用函数
        return self.builder.call(func, arg_vals, name="call")
    
    def visit(self, node):
        """访问节点"""
        if hasattr(node, 'accept'):
            return node.accept(self)
        else:
            raise ValueError(f"Unsupported node type: {type(node)}")