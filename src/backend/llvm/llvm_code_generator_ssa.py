from llvmlite import ir
from src.frontend.ast.ast_nodes import *

# LLVM代码生成器（SSA版本）
class LLVMCodeGeneratorSSA:
    def __init__(self):
        # 创建LLVM模块
        self.module = ir.Module(name='sysy_module')
        self.module.triple = 'x86_64-linux-gnu'  # 设置正确的目标三元组
        
        # 当前函数和构建器
        self.current_func = None
        self.builder = None
        
        # SSA变量管理
        self.var_versions = {}  # 变量名 -> 当前版本号
        self.var_map = {}       # (变量名, 版本号) -> LLVM值
        self.current_var_map = {}  # 变量名 -> 当前版本值
        
        # 基本块管理
        self.basic_blocks = []  # 当前函数的基本块列表
        self.current_block = None  # 当前基本块
        self.block_phis = {}    # 基本块 -> 需要的φ节点 {var_name: phi_node}
        self.block_predecessors = {}  # 基本块 -> 前驱基本块列表
        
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
        
        # 保存当前状态
        old_current_func = self.current_func
        old_builder = self.builder
        old_var_versions = self.var_versions
        old_var_map = self.var_map
        old_current_var_map = self.current_var_map
        old_basic_blocks = self.basic_blocks
        old_current_block = self.current_block
        old_block_phis = self.block_phis
        old_block_predecessors = self.block_predecessors
        
        # 初始化函数特定的状态
        self.current_func = func
        self.var_versions = {}
        self.var_map = {}
        self.current_var_map = {}
        self.basic_blocks = []
        self.block_phis = {}
        self.block_predecessors = {}
        
        # 创建入口基本块
        entry_block = func.append_basic_block(name='entry')
        self.basic_blocks.append(entry_block)
        self.current_block = entry_block
        self.builder = ir.IRBuilder(entry_block)
        
        # 处理参数（作为初始版本的变量）
        for i, param in enumerate(node.params):
            param_val = func.args[i]
            param_val.name = param.name
            # 添加参数到变量映射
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
        self.basic_blocks = old_basic_blocks
        self.current_block = old_current_block
        self.block_phis = old_block_phis
        self.block_predecessors = old_block_predecessors
        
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
        
        # 初始化变量
        var_val = None
        if node.init_expr:
            # 计算初始化值
            var_val = self.visit_expression(node.init_expr)
        else:
            # 默认初始化为0
            var_val = ir.Constant(var_type, 0)
        
        # 为变量创建初始版本
        self.var_versions[node.name] = 0
        self.var_map[(node.name, 0)] = var_val
        self.current_var_map[node.name] = var_val
        
        # 设置变量名
        var_val.name = node.name + ".0"
        
        return var_val
    
    # 访问赋值节点
    def visit_assignment(self, node):
        # 获取目标变量
        if isinstance(node.target, Identifier):
            var_name = node.target.name
            if var_name not in self.var_versions:
                raise ValueError(f"Undefined variable: {var_name}")
            
            # 计算新值
            expr_val = self.visit_expression(node.expr)
            
            # 为变量创建新版本
            new_version = self.var_versions[var_name] + 1
            self.var_versions[var_name] = new_version
            self.var_map[(var_name, new_version)] = expr_val
            self.current_var_map[var_name] = expr_val
            
            # 设置版本化的变量名
            expr_val.name = f"{var_name}.{new_version}"
            
            return expr_val
        else:
            raise ValueError(f"Invalid assignment target: {type(node.target)}")
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 生成条件表达式
        cond_val = self.visit_expression(node.condition)
        
        # 获取当前函数
        func = self.current_func
        
        # 创建基本块
        then_block = func.append_basic_block(name='then')
        else_block = func.append_basic_block(name='else')
        merge_block = func.append_basic_block(name='if_cont')
        
        # 添加基本块到列表
        self.basic_blocks.extend([then_block, else_block, merge_block])
        
        # 设置前驱关系
        self.block_predecessors[then_block] = [self.current_block]
        self.block_predecessors[else_block] = [self.current_block]
        self.block_predecessors[merge_block] = [then_block, else_block]
        
        # 条件分支
        self.builder.cbranch(cond_val, then_block, else_block)
        
        # 保存当前变量映射用于then分支
        then_var_map = self.current_var_map.copy()
        
        # 生成then分支代码
        self.current_block = then_block
        self.builder.position_at_end(then_block)
        self.visit(node.then_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 保存then分支结束时的变量映射
        then_end_var_map = self.current_var_map.copy()
        
        # 恢复当前变量映射用于else分支
        self.current_var_map = else_var_map = then_var_map.copy()
        
        # 生成else分支代码
        self.current_block = else_block
        self.builder.position_at_end(else_block)
        if node.else_branch:
            self.visit(node.else_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 保存else分支结束时的变量映射
        else_end_var_map = self.current_var_map.copy()
        
        # 移动到合并块
        self.current_block = merge_block
        self.builder.position_at_end(merge_block)
        
        # 在合并块插入φ节点
        self._insert_phi_nodes(merge_block, then_end_var_map, else_end_var_map)
        
        return None
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 获取当前函数
        func = self.current_func
        
        # 创建基本块
        test_block = func.append_basic_block(name='while_test')
        body_block = func.append_basic_block(name='while_body')
        exit_block = func.append_basic_block(name='while_exit')
        
        # 添加基本块到列表
        self.basic_blocks.extend([test_block, body_block, exit_block])
        
        # 设置前驱关系
        self.block_predecessors[test_block] = [self.current_block, body_block]
        self.block_predecessors[body_block] = [test_block]
        self.block_predecessors[exit_block] = [test_block]
        
        # 跳转到测试块
        self.builder.branch(test_block)
        
        # 生成测试块代码
        self.current_block = test_block
        self.builder.position_at_end(test_block)
        cond_val = self.visit_expression(node.condition)
        self.builder.cbranch(cond_val, body_block, exit_block)
        
        # 生成循环体代码
        self.current_block = body_block
        self.builder.position_at_end(body_block)
        self.visit(node.body)
        if not self.builder.block.is_terminated:
            self.builder.branch(test_block)
        
        # 移动到退出块
        self.current_block = exit_block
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
            
            # 创建基本块
            then_block = func.append_basic_block(name='land_then')
            else_block = func.append_basic_block(name='land_else')
            merge_block = func.append_basic_block(name='land_merge')
            
            # 添加基本块到列表
            self.basic_blocks.extend([then_block, else_block, merge_block])
            
            # 设置前驱关系
            self.block_predecessors[then_block] = [self.current_block]
            self.block_predecessors[else_block] = [self.current_block, then_block]
            self.block_predecessors[merge_block] = [then_block, else_block]
            
            # 条件分支
            self.builder.cbranch(left_val, then_block, else_block)
            
            # then分支
            self.current_block = then_block
            self.builder.position_at_end(then_block)
            
            # 保存then分支的变量映射
            then_var_map = self.current_var_map.copy()
            
            # 在then分支中评估右操作数
            then_right_val = self.visit_expression(node.right)
            
            if not self.builder.block.is_terminated:
                self.builder.cbranch(then_right_val, merge_block, else_block)
            
            # else分支
            self.current_block = else_block
            self.builder.position_at_end(else_block)
            
            # 使用else分支的变量映射
            else_var_map = self.current_var_map.copy()
            false_val = ir.Constant(self.type_map['int'], 0)
            
            if not self.builder.block.is_terminated:
                self.builder.branch(merge_block)
            
            # merge块
            self.current_block = merge_block
            self.builder.position_at_end(merge_block)
            
            # 创建φ节点
            phi_node = self.builder.phi(self.type_map['int'], name='land')
            phi_node.add_incoming(false_val, else_block)
            phi_node.add_incoming(then_right_val, then_block)
            
            # 合并变量映射
            self._insert_phi_nodes(merge_block, then_var_map, else_var_map)
            
            return phi_node
        elif node.op == '||':
            # 逻辑或（短路求值）
            func = self.current_func
            
            # 创建基本块
            then_block = func.append_basic_block(name='lor_then')
            else_block = func.append_basic_block(name='lor_else')
            merge_block = func.append_basic_block(name='lor_merge')
            
            # 添加基本块到列表
            self.basic_blocks.extend([then_block, else_block, merge_block])
            
            # 设置前驱关系
            self.block_predecessors[then_block] = [self.current_block]
            self.block_predecessors[else_block] = [self.current_block]
            self.block_predecessors[merge_block] = [then_block, else_block]
            
            # 条件分支
            self.builder.cbranch(left_val, then_block, else_block)
            
            # then分支
            self.current_block = then_block
            self.builder.position_at_end(then_block)
            true_val = ir.Constant(self.type_map['int'], 1)
            
            # 保存then分支的变量映射
            then_var_map = self.current_var_map.copy()
            
            if not self.builder.block.is_terminated:
                self.builder.branch(merge_block)
            
            # else分支
            self.current_block = else_block
            self.builder.position_at_end(else_block)
            
            # 保存else分支的变量映射
            else_var_map = self.current_var_map.copy()
            
            # 在else分支中评估右操作数
            else_right_val = self.visit_expression(node.right)
            
            if not self.builder.block.is_terminated:
                self.builder.branch(merge_block)
            
            # merge块
            self.current_block = merge_block
            self.builder.position_at_end(merge_block)
            
            # 创建φ节点
            phi_node = self.builder.phi(self.type_map['int'], name='lor')
            phi_node.add_incoming(true_val, then_block)
            phi_node.add_incoming(else_right_val, else_block)
            
            # 合并变量映射
            self._insert_phi_nodes(merge_block, then_var_map, else_var_map)
            
            return phi_node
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
        if node.name not in self.current_var_map:
            raise ValueError(f"Undefined variable: {node.name}")
        
        # 直接返回当前版本的变量值
        return self.current_var_map[node.name]
    
    # 访问字面量节点
    def visit_literal(self, node):
        return ir.Constant(self.type_map['int'], node.value)
    
    # 访问字符串字面量节点
    def visit_string_literal(self, node):
        # 去除字符串的引号
        string_value = node.value[1:-1]  # 去掉首尾的引号
        
        # 处理转义序列
        string_value = string_value.replace('\\n', '\n')
        string_value = string_value.replace('\\t', '\t')
        string_value = string_value.replace('\\r', '\r')
        string_value = string_value.replace('\\"', '\"')
        string_value = string_value.replace('\\\\', '\\')
        
        # 创建字符串数组，包括null终止符
        string_bytes = string_value.encode('utf-8') + b'\0'
        
        # 创建LLVM数组类型
        string_type = ir.ArrayType(ir.IntType(8), len(string_bytes))
        
        # 创建全局字符串常量
        global_str = ir.GlobalVariable(self.module, string_type, name=f"str_const_{id(node)}")
        
        # 正确的方式创建LLVM数组常量
        # 创建一个int值列表，然后转换为Constant对象
        int_values = [int(byte) for byte in string_bytes]
        llvm_constants = [ir.Constant(ir.IntType(8), val) for val in int_values]
        
        global_str.initializer = ir.Constant(string_type, llvm_constants)
        global_str.linkage = 'internal'
        global_str.unnamed_addr = True
        
        # 获取字符串指针
        zero = ir.Constant(ir.IntType(32), 0)
        return self.builder.gep(global_str, [zero, zero], name="str_ptr")
    
    # 访问函数调用节点
    def visit_function_call(self, node):
        # 特殊处理printf函数
        if node.name == "printf":
            # 检查函数是否已声明
            func = None
            for f in self.module.functions:
                if f.name == "printf":
                    func = f
                    break
            
            if not func:
                # 声明printf函数
                int_type = self.type_map['int']
                char_ptr_type = ir.PointerType(ir.IntType(8))
                printf_ty = ir.FunctionType(int_type, [char_ptr_type], var_arg=True)
                func = ir.Function(self.module, printf_ty, name="printf")
            
            # 处理参数
            args = [self.visit_expression(arg) for arg in node.args]
            
            # 调用函数
            return self.builder.call(func, args, name=f"call_printf")
        else:
            # 获取函数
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
    
    # 辅助方法：在合并块插入φ节点
    def _insert_phi_nodes(self, merge_block, then_var_map, else_var_map):
        # 找出需要合并的变量
        all_vars = set(then_var_map.keys()) | set(else_var_map.keys())
        
        for var_name in all_vars:
            if var_name in then_var_map and var_name in else_var_map:
                then_val = then_var_map[var_name]
                else_val = else_var_map[var_name]
                
                # 如果变量在两个分支中有不同的值，需要插入φ节点
                if then_val is not else_val:
                    # 创建φ节点
                    phi_node = self.builder.phi(self.type_map['int'], name=f"phi.{var_name}")
                    phi_node.add_incoming(then_val, self.block_predecessors[merge_block][0])
                    phi_node.add_incoming(else_val, self.block_predecessors[merge_block][1])
                    
                    # 将φ节点的输出作为变量的新版本
                    new_version = self.var_versions.get(var_name, -1) + 1
                    self.var_versions[var_name] = new_version
                    self.var_map[(var_name, new_version)] = phi_node
                    self.current_var_map[var_name] = phi_node
                    
                    # 设置φ节点的名称
                    phi_node.name = f"{var_name}.{new_version}"
            elif var_name in then_var_map:
                # 变量只在then分支中定义，使用then分支的值
                self.current_var_map[var_name] = then_var_map[var_name]
            else:
                # 变量只在else分支中定义，使用else分支的值
                self.current_var_map[var_name] = else_var_map[var_name]
    
    # 辅助方法：访问表达式
    def visit_expression(self, node):
        return node.accept(self)
    
    # 辅助方法：访问语句
    def visit(self, node):
        return node.accept(self)