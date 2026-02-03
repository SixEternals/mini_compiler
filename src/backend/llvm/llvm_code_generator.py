from llvmlite import ir
from src.frontend.ast.ast_nodes import *

# LLVM代码生成器
class LLVMCodeGenerator:
    def __init__(self):
        # 创建LLVM模块
        self.module = ir.Module(name='sysy_module')
        self.module.triple = 'x86_64-linux-gnu'  # 设置正确的目标三元组
        
        # 创建函数
        self.current_func = None
        self.builder = None
        
        # 变量映射：变量名 -> LLVM值
        self.variable_map = {}
        
        # 类型映射
        self.type_map = {
            'int': ir.IntType(32),
            'void': ir.VoidType()
        }
        
        # 初始化内置函数
        self.init_builtins()
    
    # 初始化内置函数
    def init_builtins(self):
        # 声明printf函数（用于调试）
        int_type = self.type_map['int']
        char_ptr_type = ir.PointerType(ir.IntType(8))
        
        printf_ty = ir.FunctionType(int_type, [char_ptr_type], var_arg=True)
        ir.Function(self.module, printf_ty, name="printf")
    
    # 生成LLVM IR
    def generate(self, ast):
        return ast.accept(self)
    
    # 获取LLVM IR字符串
    def get_ir(self):
        return str(self.module)
    
    # 获取LLVM模块
    def get_module(self):
        return self.module
    
    # 设置LLVM模块
    def set_module(self, module):
        self.module = module
    
    # 访问程序节点
    def visit_program(self, node):
        for func in node.functions:
            self.visit_function(func)
        return self.module
    
    # 访问函数节点
    def visit_function(self, node):
        # 获取返回类型
        return_type = self.type_map[node.return_type]
        
        # 构建参数类型列表
        param_types = [self.type_map[param.param_type] for param in node.params]
        
        # 创建函数类型
        func_type = ir.FunctionType(return_type, param_types)
        
        # 在模块中创建函数
        func = ir.Function(self.module, func_type, name=node.name)
        
        # 保存当前函数和构建器
        old_func = self.current_func
        old_builder = self.builder
        old_variable_map = self.variable_map
        
        self.current_func = func
        self.builder = ir.IRBuilder(func.append_basic_block(name='entry'))
        self.variable_map = {}
        
        # 处理参数
        for i, param in enumerate(node.params):
            # 参数直接作为值使用，不需要分配内存
            param_val = func.args[i]
            param_val.name = param.name
            # 保存参数值
            self.variable_map[param.name] = param_val
        
        # 生成函数体
        self.visit_block(node.body)
        
        # 如果函数没有显式return语句，且返回类型为void，添加隐式return
        if return_type == self.type_map['void'] and not self.builder.block.is_terminated:
            self.builder.ret_void()
        
        # 恢复旧的函数、构建器和变量映射
        self.current_func = old_func
        self.builder = old_builder
        self.variable_map = old_variable_map
        
        return func
    
    # 访问参数节点
    def visit_param(self, node):
        return self.type_map[node.param_type]
    
    # 访问块节点
    def visit_block(self, node):
        # 创建新的基本块（如果需要）
        for stmt in node.statements:
            self.visit(stmt)
        return node
    
    # 访问声明节点
    def visit_declaration(self, node):
        # 获取变量类型
        var_type = self.type_map[node.var_type]
        
        # 分配内存
        var_alloca = self.builder.alloca(var_type, name=node.name)
        
        # 如果有初始化表达式，生成初始化代码
        if node.init_expr:
            init_val = self.visit_expression(node.init_expr)
            self.builder.store(init_val, var_alloca)
        
        # 将变量添加到映射中
        self.variable_map[node.name] = var_alloca
        return var_alloca
    
    # 访问赋值节点
    def visit_assignment(self, node):
        # 获取目标变量
        if isinstance(node.target, Identifier):
            var_name = node.target.name
            if var_name not in self.variable_map:
                raise ValueError(f"Undefined variable: {var_name}")
            
            var_ptr = self.variable_map[var_name]
            
            # 生成表达式值
            expr_val = self.visit_expression(node.expr)
            
            # 执行赋值
            self.builder.store(expr_val, var_ptr)
            return expr_val
        else:
            raise ValueError(f"Invalid assignment target: {type(node.target)}")
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 生成条件表达式
        cond_val = self.visit_expression(node.condition)
        
        # 确保条件是i1类型
        if not isinstance(cond_val.type, ir.IntType) or cond_val.type.width != 1:
            # 如果不是i1类型，比较是否不等于0来转换为布尔值
            zero = ir.Constant(self.type_map['int'], 0)
            cond_val = self.builder.icmp_signed('!=', cond_val, zero, name='cond_bool')
        
        # 获取当前函数的基本块
        func = self.current_func
        
        # 创建基本块
        then_block = func.append_basic_block(name='then')
        else_block = func.append_basic_block(name='else')
        merge_block = func.append_basic_block(name='if_cont')
        
        # 条件分支
        self.builder.cbranch(cond_val, then_block, else_block)
        
        # 生成then分支代码
        self.builder.position_at_end(then_block)
        if node.then_branch:
            self.visit(node.then_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 生成else分支代码
        self.builder.position_at_end(else_block)
        if node.else_branch:
            self.visit(node.else_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 移动到合并块
        self.builder.position_at_end(merge_block)
        return None
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 获取当前函数的基本块
        func = self.current_func
        
        # 创建基本块
        test_block = func.append_basic_block(name='while_test')
        body_block = func.append_basic_block(name='while_body')
        exit_block = func.append_basic_block(name='while_exit')
        
        # 跳转到测试块
        self.builder.branch(test_block)
        
        # 生成测试块代码
        self.builder.position_at_end(test_block)
        cond_val = self.visit_expression(node.condition)
        
        # 确保条件是i1类型
        if not isinstance(cond_val.type, ir.IntType) or cond_val.type.width != 1:
            # 如果不是i1类型，比较是否不等于0来转换为布尔值
            zero = ir.Constant(self.type_map['int'], 0)
            cond_val = self.builder.icmp_signed('!=', cond_val, zero, name='cond_bool')
        
        self.builder.cbranch(cond_val, body_block, exit_block)
        
        # 生成循环体代码
        self.builder.position_at_end(body_block)
        self.visit(node.body)
        if not self.builder.block.is_terminated:
            self.builder.branch(test_block)
        
        # 移动到退出块
        self.builder.position_at_end(exit_block)
        return None
    
    # 访问return语句节点
    def visit_return_statement(self, node):
        if node.expr:
            # 生成返回值
            ret_val = self.visit_expression(node.expr)
            self.builder.ret(ret_val)
        else:
            # 无返回值（void函数）
            self.builder.ret_void()
        return None
    
    # 访问二进制表达式节点
    def visit_binary_expr(self, node):
        left_val = self.visit_expression(node.left)
        right_val = self.visit_expression(node.right)
        
        if node.op == '+':
            return self.builder.add(left_val, right_val, name='add')
        elif node.op == '-':
            return self.builder.sub(left_val, right_val, name='sub')
        elif node.op == '*':
            return self.builder.mul(left_val, right_val, name='mul')
        elif node.op == '/':
            # 整数除法（向下取整）
            return self.builder.sdiv(left_val, right_val, name='div')
        elif node.op == '%':
            return self.builder.srem(left_val, right_val, name='mod')
        elif node.op == '==':
            return self.builder.icmp_signed('==', left_val, right_val, name='eq')
        elif node.op == '!=':
            return self.builder.icmp_signed('!=', left_val, right_val, name='ne')
        elif node.op == '<':
            return self.builder.icmp_signed('<', left_val, right_val, name='lt')
        elif node.op == '<=':
            return self.builder.icmp_signed('<=', left_val, right_val, name='le')
        elif node.op == '>':
            return self.builder.icmp_signed('>', left_val, right_val, name='gt')
        elif node.op == '>=':
            return self.builder.icmp_signed('>=', left_val, right_val, name='ge')
        elif node.op == '&&':
            # 逻辑与（短路求值）
            func = self.current_func
            then_block = func.append_basic_block(name='land_then')
            else_block = func.append_basic_block(name='land_else')
            merge_block = func.append_basic_block(name='land_merge')
            
            self.builder.cbranch(left_val, then_block, else_block)
            
            # then分支
            self.builder.position_at_end(then_block)
            self.builder.cbranch(right_val, merge_block, else_block)
            
            # else分支
            self.builder.position_at_end(else_block)
            false_val = ir.Constant(self.type_map['int'], 0)
            self.builder.br(merge_block)
            
            # merge块
            self.builder.position_at_end(merge_block)
            phi_node = self.builder.phi(self.type_map['int'], name='land')
            phi_node.add_incoming(false_val, else_block)
            phi_node.add_incoming(right_val, then_block)
            
            return phi_node
        elif node.op == '||':
            # 逻辑或（短路求值）
            func = self.current_func
            then_block = func.append_basic_block(name='lor_then')
            else_block = func.append_basic_block(name='lor_else')
            merge_block = func.append_basic_block(name='lor_merge')
            
            self.builder.cbranch(left_val, then_block, else_block)
            
            # then分支
            self.builder.position_at_end(then_block)
            true_val = ir.Constant(self.type_map['int'], 1)
            self.builder.br(merge_block)
            
            # else分支
            self.builder.position_at_end(else_block)
            self.builder.cbranch(right_val, merge_block, else_block)
            
            # merge块
            self.builder.position_at_end(merge_block)
            phi_node = self.builder.phi(self.type_map['int'], name='lor')
            phi_node.add_incoming(true_val, then_block)
            phi_node.add_incoming(right_val, else_block)
            
            return phi_node
        elif node.op == '=':
            # 赋值表达式（已经在visit_assignment中处理）
            return self.visit_assignment(node)
        else:
            raise ValueError(f"Unknown binary operator: {node.op}")
    
    # 访问一元表达式节点
    def visit_unary_expr(self, node):
        expr_val = self.visit_expression(node.expr)
        
        if node.op == '+':
            return expr_val
        elif node.op == '-':
            return self.builder.neg(expr_val, name='neg')
        else:
            raise ValueError(f"Unknown unary operator: {node.op}")
    
    # 访问标识符节点
    def visit_identifier(self, node):
        if node.name not in self.variable_map:
            raise ValueError(f"Undefined variable: {node.name}")
        
        var_val = self.variable_map[node.name]
        
        # 检查变量是否是指针类型（如果是则需要加载，否则直接使用）
        if hasattr(var_val, 'type') and hasattr(var_val.type, 'is_pointer') and var_val.type.is_pointer:
            # 加载变量值
            return self.builder.load(var_val, name=node.name)
        else:
            # 直接使用变量值（如函数参数）
            return var_val
    
    # 访问字面量节点
    def visit_literal(self, node):
        return ir.Constant(self.type_map['int'], node.value)
    
    # 访问字符串字面量节点
    def visit_string_literal(self, node):
        # 移除字符串两端的引号
        string_value = node.value[1:-1] if node.value.startswith('"') and node.value.endswith('"') else node.value
        
        # 处理转义字符
        string_value = string_value.replace('\\n', '\n')
        string_value = string_value.replace('\\t', '\t')
        string_value = string_value.replace('\\"', '"')
        string_value = string_value.replace('\\\\', '\\')
        
        # 创建字符串常量
        # 计算字符串长度（包括终止符）
        string_length = len(string_value) + 1
        string_type = ir.ArrayType(ir.IntType(8), string_length)
        
        # 创建C风格的字符串常量（带终止符）
        c_string = string_value + '\0'
        string_const = ir.Constant(string_type, bytearray(c_string, 'utf-8'))
        
        # 将字符串常量添加到模块的全局变量
        global_string = ir.GlobalVariable(self.module, string_type, name=f"str_{id(node)}")
        global_string.initializer = string_const
        global_string.linkage = 'internal'
        
        # 获取字符串的指针
        return self.builder.gep(global_string, [ir.Constant(ir.IntType(32), 0), ir.Constant(ir.IntType(32), 0)])
    
    # 访问函数调用节点
    def visit_function_call(self, node):
        # 特殊处理print函数
        if node.name == "print":
            # 确保printf函数已声明
            printf_func = None
            for f in self.module.functions:
                if f.name == "printf":
                    printf_func = f
                    break
            
            if not printf_func:
                # 声明printf函数
                int_type = self.type_map['int']
                char_ptr_type = ir.PointerType(ir.IntType(8))
                printf_ty = ir.FunctionType(int_type, [char_ptr_type], var_arg=True)
                printf_func = ir.Function(self.module, printf_ty, name="printf")
            
            # 处理参数
            args = []
            for arg in node.args:
                args.append(self.visit_expression(arg))
            
            # 调用printf函数
            return self.builder.call(printf_func, args, name=f"call_print")
        
        # 处理其他函数调用
        func = None
        for f in self.module.functions:
            if f.name == node.name:
                func = f
                break
        
        if not func:
            raise ValueError(f"Undefined function: {node.name}")
        
        # 处理参数
        args = [self.visit_expression(arg) for arg in node.args]
        
        # 调用函数
        return self.builder.call(func, args, name=f"call_{node.name}")
    
    # 访问表达式（通用方法）
    def visit_expression(self, node):
        return node.accept(self)
    
    # 通用访问方法
    def visit(self, node):
        return node.accept(self)
