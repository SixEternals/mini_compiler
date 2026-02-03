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
        
        # Graphviz可视化相关数据结构
        # 控制流图(CFG)相关
        self.cfg_nodes = {}  # CFG节点ID -> 节点属性（仅包含基本块）
        self.cfg_edges = []  # CFG边列表 (from_node, to_node, edge_type, attributes)（仅包含控制流边）
        
        # 数据流图(SSA)相关
        self.dataflow_nodes = {}  # 数据流节点ID -> 节点属性（仅包含值）
        self.dataflow_edges = []  # 数据流边列表 (from_node, to_node, edge_type, attributes)（仅包含数据流边）
        
        # 计数器
        self.cfg_node_counter = 0  # CFG节点计数器
        self.dataflow_node_counter = 0  # 数据流节点计数器
        
        # 映射表
        self.value_to_node_id = {}  # LLVM值 -> 数据流节点ID映射
        self.block_to_node_id = {}  # 基本块 -> CFG节点ID映射
        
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
    
    # Graphviz可视化相关方法
    def _create_cfg_node(self, block):
        """创建CFG节点（仅用于基本块）"""
        if block in self.block_to_node_id:
            return self.block_to_node_id[block]
        
        node_id = f"cfg_n{self.cfg_node_counter}"
        self.cfg_node_counter += 1
        
        self.cfg_nodes[node_id] = {
            "type": "block",
            "label": block.name,
            "shape": "rect",
            "color": "#ADD8E6",
            "style": "filled"
        }
        
        self.block_to_node_id[block] = node_id
        return node_id
    
    def _create_dataflow_node(self, value, operation=""):
        """创建数据流节点（仅用于值）"""
        if value in self.value_to_node_id:
            return self.value_to_node_id[value]
        
        node_id = f"df_n{self.dataflow_node_counter}"
        self.dataflow_node_counter += 1
        
        # 处理常量情况 - 常量没有name属性
        if hasattr(value, 'name'):
            label = f"{value.name}\n{operation}" if operation else value.name
        else:
            const_label = str(value)
            label = f"{const_label}\n{operation}" if operation else const_label
        
        self.dataflow_nodes[node_id] = {
            "type": "value",
            "label": label,
            "shape": "ellipse",
            "color": "#90EE90",
            "style": "filled"
        }
        
        self.value_to_node_id[value] = node_id
        return node_id
    
    def _create_cfg_edge(self, from_block, to_block, edge_type="control", style="solid", color="#FF0000", label=""):
        """创建CFG边（仅用于基本块之间的控制流）"""
        from_node = self._create_cfg_node(from_block)
        to_node = self._create_cfg_node(to_block)
        
        self.cfg_edges.append((from_node, to_node, edge_type, {
            "style": style,
            "color": color,
            "label": label
        }))
    
    def _create_dataflow_edge(self, from_value, to_value, edge_type="dataflow", style="dashed", color="#0000FF", label=""):
        """创建数据流边（仅用于值之间的依赖关系）"""
        from_node = self._create_dataflow_node(from_value)
        to_node = self._create_dataflow_node(to_value)
        
        self.dataflow_edges.append((from_node, to_node, edge_type, {
            "style": style,
            "color": color,
            "label": label
        }))
    
    def _add_block_to_graph(self, block):
        """将基本块添加到图中（现在仅用于CFG）"""
        return self._create_cfg_node(block)
    
    def _add_value_to_graph(self, value, operation=""):
        """将值添加到图中（现在仅用于数据流图）"""
        return self._create_dataflow_node(value, operation)
    
    def _connect_value_to_block(self, value, block):
        """将值连接到其所属的基本块（已不再需要，因为CFG和数据流图分离）"""
        # 由于CFG和数据流图现在是分离的，不再需要这种连接
        pass
    
    def generate_cfg_dot(self, filename="cfg.dot"):
        """生成控制流图(CFG)的DOT文件"""
        with open(filename, 'w') as f:
            f.write("digraph CFG {\n")
            f.write("    rankdir=TB;\n")
            f.write("    node[fontname=\"Courier New\", fontsize=10];\n")
            f.write("    edge[fontname=\"Courier New\", fontsize=9];\n")
            
            # 写入所有CFG节点（仅基本块）
            for node_id, attributes in self.cfg_nodes.items():
                shape = attributes.get("shape", "rect")
                color = attributes.get("color", "#ADD8E6")
                style = attributes.get("style", "filled")
                label = attributes.get("label", "")
                # 转义标签中的换行符和双引号
                label = label.replace('\n', '\\n')
                label = label.replace('"', '\\"')
                f.write(f"    {node_id}[shape={shape}, color=\"{color}\", style={style}, label=\"{label}\"];\n")
            
            # 写入所有CFG边（仅控制流边）
            for from_node, to_node, edge_type, attributes in self.cfg_edges:
                style = attributes.get("style", "solid")
                color = attributes.get("color", "#FF0000")
                label = attributes.get("label", "")
                # 转义边标签中的换行符和双引号
                label = label.replace('\n', '\\n')
                label = label.replace('"', '\\"')
                label_attr = f"label=\"{label}\", " if label else ""
                f.write(f"    {from_node} -> {to_node}[{label_attr}style={style}, color=\"{color}\"];\n")
            
            f.write("}\n")
        
        print(f"CFG DOT file generated: {filename}")
        return filename
    
    def generate_dataflow_dot(self, filename="dataflow.dot"):
        """生成数据流图(SSA)的DOT文件"""
        with open(filename, 'w') as f:
            f.write("digraph SSA {\n")
            f.write("    rankdir=TB;\n")
            f.write("    node[fontname=\"Courier New\", fontsize=10];\n")
            f.write("    edge[fontname=\"Courier New\", fontsize=9];\n")
            
            # 写入所有数据流节点（仅值）
            for node_id, attributes in self.dataflow_nodes.items():
                shape = attributes.get("shape", "ellipse")
                color = attributes.get("color", "#90EE90")
                style = attributes.get("style", "filled")
                label = attributes.get("label", "")
                # 转义标签中的换行符和双引号
                label = label.replace('\n', '\\n')
                label = label.replace('"', '\\"')
                f.write(f"    {node_id}[shape={shape}, color=\"{color}\", style={style}, label=\"{label}\"];\n")
            
            # 写入所有数据流边（仅数据流边）
            for from_node, to_node, edge_type, attributes in self.dataflow_edges:
                style = attributes.get("style", "dashed")
                color = attributes.get("color", "#0000FF")
                label = attributes.get("label", "")
                # 转义边标签中的换行符和双引号
                label = label.replace('\n', '\\n')
                label = label.replace('"', '\\"')
                label_attr = f"label=\"{label}\", " if label else ""
                f.write(f"    {from_node} -> {to_node}[{label_attr}style={style}, color=\"{color}\"];\n")
            
            f.write("}\n")
        
        print(f"Dataflow DOT file generated: {filename}")
        return filename
    
    def generate_dot(self, filename="ssa.dot"):
        """生成旧格式的DOT文件（已废弃，仅为向后兼容）"""
        print("Warning: generate_dot() is deprecated. Use generate_cfg_dot() and generate_dataflow_dot() instead.")
        return filename
    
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
            
            # 将参数添加到图中
            self._add_value_to_graph(param_val, f"param {i}")
        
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
            
            # 将新的变量版本添加到图中
            self._add_value_to_graph(expr_val, f"{var_name} = expr")
            
            # 添加数据流边：从表达式的值到新的变量版本
            if expr_val in self.value_to_node_id:
                new_var_id = self._add_value_to_graph(expr_val)
                # 这里不需要创建新的边，因为expr_val已经是我们要赋值的变量值
            
            return expr_val
        else:
            raise ValueError(f"Invalid assignment target: {type(node.target)}")
    
    # 访问if语句节点
    def visit_if_statement(self, node):
        # 检查条件是否是常量
        is_constant = isinstance(node.condition, Literal)
        cond_value = None
        
        if is_constant:
            cond_value = node.condition.value
        
        # 如果条件是常量，直接生成对应的分支代码
        if is_constant:
            if cond_value != 0:
                # 条件为真，只生成then分支代码
                self.visit(node.then_branch)
            elif node.else_branch:
                # 条件为假，只生成else分支代码
                self.visit(node.else_branch)
            return None
        
        # 条件不是常量，生成正常的if-else分支结构
        # 生成条件表达式
        cond_val = self.visit_expression(node.condition)
        
        # 将条件值添加到图中
        self._add_value_to_graph(cond_val, "if condition")
        self._connect_value_to_block(cond_val, self.current_block)
        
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
        
        # 条件分支 - 确保条件是i1类型
        if not isinstance(cond_val.type, ir.IntType) or cond_val.type.width != 1:
            # 如果不是i1类型，进行截断
            cond_val = self.builder.trunc(cond_val, ir.IntType(1), name='cond_trunc')
            
            # 将截断后的条件值添加到图中
            self._add_value_to_graph(cond_val, "trunc to bool")
        
        # 生成条件分支指令
        self.builder.cbranch(cond_val, then_block, else_block)
        
        # 添加控制流边：当前块 -> then块（条件为真）
        self._create_cfg_edge(self.current_block, then_block, label="T")
        
        # 添加控制流边：当前块 -> else块（条件为假）
        self._create_cfg_edge(self.current_block, else_block, label="F")
        
        # 保存当前变量映射用于then分支
        then_var_map = self.current_var_map.copy()
        
        # 生成then分支代码
        self.current_block = then_block
        self.builder.position_at_end(then_block)
        if node.then_branch:
            self.visit(node.then_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 保存then分支结束时的变量映射
        then_end_var_map = self.current_var_map.copy()
        
        # 添加控制流边：then块 -> merge块
        self._create_cfg_edge(then_block, merge_block)
        
        # 恢复当前变量映射用于else分支
        self.current_var_map = then_var_map.copy()
        
        # 生成else分支代码
        self.current_block = else_block
        self.builder.position_at_end(else_block)
        if node.else_branch:
            self.visit(node.else_branch)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
        
        # 保存else分支结束时的变量映射
        else_end_var_map = self.current_var_map.copy()
        
        # 添加控制流边：else块 -> merge块
        self._create_cfg_edge(else_block, merge_block)
        
        # 移动到合并块
        self.current_block = merge_block
        self.builder.position_at_end(merge_block)
        
        # 在合并块插入φ节点
        self._insert_phi_nodes(merge_block, then_block, else_block, then_end_var_map, else_end_var_map)
        
        return None
    
    # 访问while语句节点
    def visit_while_statement(self, node):
        # 获取当前函数
        func = self.current_func
        
        # 创建基本块
        test_block = func.append_basic_block(name='while_cond')
        body_block = func.append_basic_block(name='while_body')
        exit_block = func.append_basic_block(name='while_exit')
        
        # 添加基本块到列表
        self.basic_blocks.extend([test_block, body_block, exit_block])
        
        # 设置前驱关系
        self.block_predecessors[test_block] = [self.current_block, body_block]
        self.block_predecessors[body_block] = [test_block]
        self.block_predecessors[exit_block] = [test_block]
        
        # 保存进入循环前的变量映射
        entry_var_map = self.current_var_map.copy()
        
        # 跳转到测试块
        self.builder.branch(test_block)
        
        # 添加控制流边：当前块 -> 测试块
        self._create_cfg_edge(self.current_block, test_block)
        
        # 生成测试块代码
        self.current_block = test_block
        self.builder.position_at_end(test_block)
        
        # 首先，我们需要确定哪些变量会在循环体中被修改
        # 为了做到这一点，我们需要先分析循环体
        
        # 创建一个临时的基本块来分析循环体
        temp_body_block = func.append_basic_block(name='temp_while_body')
        self.current_block = temp_body_block
        self.builder.position_at_end(temp_body_block)
        
        # 使用进入循环前的变量值
        self.current_var_map = entry_var_map.copy()
        
        # 访问循环体，分析哪些变量被修改
        self.visit(node.body)
        
        # 保存循环体结束时的变量映射
        body_end_var_map = self.current_var_map.copy()
        
        # 移除临时基本块
        func.basic_blocks.remove(temp_body_block)
        
        # 找出在循环体中被修改的变量
        modified_vars = []
        for var_name in body_end_var_map:
            if var_name in entry_var_map:
                if body_end_var_map[var_name] is not entry_var_map[var_name]:
                    modified_vars.append(var_name)
            else:
                modified_vars.append(var_name)
        
        # 回到测试块
        self.current_block = test_block
        self.builder.position_at_end(test_block)
        
        # 为被修改的变量生成Phi节点
        phi_nodes = {}  
        for var_name in modified_vars:
            # 获取进入循环前的值
            entry_val = entry_var_map[var_name]
            
            # 生成Phi节点
            phi_node = self.builder.phi(entry_val.type, name=f"{var_name}.phi")
            phi_nodes[var_name] = phi_node
            
            # 暂时只设置来自entry的incoming值
            # 来自body的incoming值会在生成循环体代码后设置
            phi_node.add_incoming(entry_val, self.block_predecessors[test_block][0])  # 来自entry
            
            # 将Phi节点添加到图中
            self._add_value_to_graph(phi_node, "phi (loop)")
            
            # 添加数据流边：从entry值到Phi节点
            self._add_value_to_graph(entry_val)
            self._create_dataflow_edge(entry_val, phi_node, label="from entry")
        
        # 更新测试块中的变量映射
        test_var_map = entry_var_map.copy()
        test_var_map.update(phi_nodes)
        self.current_var_map = test_var_map.copy()
        
        # 生成条件表达式（使用Phi节点的值）
        cond_val = self.visit_expression(node.condition)
        
        # 将条件值添加到图中
        self._add_value_to_graph(cond_val, "while condition")
        self._connect_value_to_block(cond_val, test_block)
        
        # 确保条件是i1类型
        if not isinstance(cond_val.type, ir.IntType) or cond_val.type.width != 1:
            cond_val = self.builder.trunc(cond_val, ir.IntType(1), name='cond_trunc')
            
            # 将截断后的条件值添加到图中
            self._add_value_to_graph(cond_val, "trunc to bool")
            self._connect_value_to_block(cond_val, test_block)
        
        # 条件分支
        self.builder.cbranch(cond_val, body_block, exit_block)
        
        # 添加控制流边：测试块 -> 循环体（条件为真）
        self._create_cfg_edge(test_block, body_block, label="T")
        
        # 添加控制流边：测试块 -> 退出块（条件为假）
        self._create_cfg_edge(test_block, exit_block, label="F")
        
        # 生成循环体代码
        self.current_block = body_block
        self.builder.position_at_end(body_block)
        
        # 在循环体开始时，使用测试块中的变量值（包含Phi节点）
        self.current_var_map = test_var_map.copy()
        
        # 访问循环体
        self.visit(node.body)
        
        # 保存循环体结束时的变量映射
        body_end_var_map = self.current_var_map.copy()
        
        # 添加跳转到测试块的指令
        self.builder.branch(test_block)
        
        # 添加控制流边：循环体 -> 测试块
        self._create_cfg_edge(body_block, test_block)
        
        # 更新Phi节点的incoming值
        for var_name in modified_vars:
            if var_name in body_end_var_map:
                phi_node = phi_nodes[var_name]
                body_val = body_end_var_map[var_name]
                phi_node.add_incoming(body_val, body_block)  # 来自body
                
                # 添加数据流边：循环体中的变量值 -> Phi节点
                self._add_value_to_graph(body_val)
                self._add_value_to_graph(phi_node)
                self._create_dataflow_edge(body_val, phi_node, label="from body")
        
        # 移动到退出块
        self.current_block = exit_block
        self.builder.position_at_end(exit_block)
        
        # 检查退出块的前驱数量
        # 在while循环中，退出块通常只有一个前驱（test_block），所以不需要phi节点
        exit_var_map = {}
        for var_name in self.var_versions:
            if var_name in entry_var_map:
                if var_name in modified_vars:
                    # 如果变量在循环中被修改，直接使用测试块中的Phi节点
                    # 不需要为退出块创建新的phi节点，因为只有一个前驱
                    exit_var_map[var_name] = test_var_map[var_name]
                else:
                    # 如果变量在循环中没有被修改，使用进入循环前的值
                    exit_var_map[var_name] = entry_var_map[var_name]
            else:
                # 新变量，使用测试块中的值
                exit_var_map[var_name] = test_var_map[var_name]
        
        # 更新当前变量映射为退出块中的映射
        self.current_var_map = exit_var_map.copy()
        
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
        
        # 生成操作结果
        if node.op == '+':
            result = self.builder.add(left_val, right_val, name='add')
            op_str = '+'
        elif node.op == '-':
            result = self.builder.sub(left_val, right_val, name='sub')
            op_str = '-'
        elif node.op == '*':
            result = self.builder.mul(left_val, right_val, name='mul')
            op_str = '*'
        elif node.op == '/':
            # 整数除法（向下取整）
            result = self.builder.sdiv(left_val, right_val, name='div')
            op_str = '/'
        elif node.op == '%':
            result = self.builder.srem(left_val, right_val, name='mod')
            op_str = '%'
        elif node.op == '==':
            result = self.builder.icmp_signed('==', left_val, right_val, name='eq')
            op_str = '=='
        elif node.op == '!=':
            result = self.builder.icmp_signed('!=', left_val, right_val, name='ne')
            op_str = '!='
        elif node.op == '<':
            result = self.builder.icmp_signed('<', left_val, right_val, name='lt')
            op_str = '<'
        elif node.op == '<=':
            result = self.builder.icmp_signed('<=', left_val, right_val, name='le')
            op_str = '<='
        elif node.op == '>':
            result = self.builder.icmp_signed('>', left_val, right_val, name='gt')
            op_str = '>'
        elif node.op == '>=':
            result = self.builder.icmp_signed('>=', left_val, right_val, name='ge')
            op_str = '>='
        elif node.op == '&&':
            # 逻辑与（短路求值）
            func = self.current_func
            # 创建基本块
            then_block = func.append_basic_block(name='land.then')
            else_block = func.append_basic_block(name='land.else')
            merge_block = func.append_basic_block(name='land.end')
            
            # 计算左操作数
            left_val = self.visit_expression(node.left)
            
            # 将左操作数添加到图中
            # 获取左操作数的名称或表示
            left_name = left_val.name if hasattr(left_val, 'name') else str(left_val)
            self._add_value_to_graph(left_val, left_name)
            self._connect_value_to_block(left_val, self.current_block)
            
            # 检查左操作数是否为真
            left_bool = self.builder.trunc(left_val, ir.IntType(1), name='land.left.bool')
            self.builder.cbranch(left_bool, then_block, else_block)
            
            # 生成then分支代码
            self.builder.position_at_end(then_block)
            right_val = self.visit_expression(node.right)
            
            # 将右操作数添加到图中
            # 获取右操作数的名称或表示
            right_name = right_val.name if hasattr(right_val, 'name') else str(right_val)
            self._add_value_to_graph(right_val, right_name)
            self._connect_value_to_block(right_val, then_block)
            
            # 将右操作数的布尔值作为结果
            right_bool = self.builder.trunc(right_val, ir.IntType(1), name='land.right.bool')
            self.builder.branch(merge_block)
            
            # 生成else分支代码
            self.builder.position_at_end(else_block)
            false_val = ir.Constant(ir.IntType(1), 0)
            self.builder.branch(merge_block)
            
            # 生成合并块代码
            self.builder.position_at_end(merge_block)
            result = self.builder.phi(ir.IntType(1), name='land.result')
            result.add_incoming(right_bool, then_block)
            result.add_incoming(false_val, else_block)
            
            # 将结果添加到图中
            self._add_value_to_graph(result, "&&")
            self._connect_value_to_block(result, merge_block)
            
            # 更新当前块
            self.current_block = merge_block
            
        elif node.op == '||':
            # 逻辑或（短路求值）
            func = self.current_func
            # 创建基本块
            then_block = func.append_basic_block(name='lor.then')
            else_block = func.append_basic_block(name='lor.else')
            merge_block = func.append_basic_block(name='lor.end')
            
            # 计算左操作数
            left_val = self.visit_expression(node.left)
            
            # 将左操作数添加到图中
            # 获取左操作数的名称或表示
            left_name = left_val.name if hasattr(left_val, 'name') else str(left_val)
            self._add_value_to_graph(left_val, left_name)
            self._connect_value_to_block(left_val, self.current_block)
            
            # 检查左操作数是否为真
            left_bool = self.builder.trunc(left_val, ir.IntType(1), name='lor.left.bool')
            self.builder.cbranch(left_bool, then_block, else_block)
            
            # 生成then分支代码
            self.builder.position_at_end(then_block)
            true_val = ir.Constant(ir.IntType(1), 1)
            self.builder.branch(merge_block)
            
            # 生成else分支代码
            self.builder.position_at_end(else_block)
            right_val = self.visit_expression(node.right)
            
            # 将右操作数添加到图中
            # 获取右操作数的名称或表示
            right_name = right_val.name if hasattr(right_val, 'name') else str(right_val)
            self._add_value_to_graph(right_val, right_name)
            self._connect_value_to_block(right_val, else_block)
            
            # 将右操作数的布尔值作为结果
            right_bool = self.builder.trunc(right_val, ir.IntType(1), name='lor.right.bool')
            self.builder.branch(merge_block)
            
            # 生成合并块代码
            self.builder.position_at_end(merge_block)
            result = self.builder.phi(ir.IntType(1), name='lor.result')
            result.add_incoming(true_val, then_block)
            result.add_incoming(right_bool, else_block)
            
            # 将结果添加到图中
            self._add_value_to_graph(result, "||")
            self._connect_value_to_block(result, merge_block)
            
            # 更新当前块
            self.current_block = merge_block
        
        # 将结果添加到图中（如果尚未添加）
        if 'result' in locals():
            # 对于逻辑运算符，已经在各自的分支中处理了图构建
            # 对于其他运算符，现在添加
            if node.op not in ['&&', '||']:
                # 获取左右操作数的名称或表示
                left_name = left_val.name if hasattr(left_val, 'name') else str(left_val)
                right_name = right_val.name if hasattr(right_val, 'name') else str(right_val)
                
                # 将结果添加到图中
                self._add_value_to_graph(result, f"{left_name} {op_str} {right_name}")
                
                # 添加数据流边：从左操作数到结果
                self._add_value_to_graph(left_val)
                self._create_dataflow_edge(left_val, result)
                
                # 添加数据流边：从右操作数到结果
                self._add_value_to_graph(right_val)
                self._create_dataflow_edge(right_val, result)
            
            return result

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
    def _insert_phi_nodes(self, merge_block, then_block, else_block, then_var_map, else_var_map):
        # 找出需要合并的变量
        all_vars = set(then_var_map.keys()) | set(else_var_map.keys())
        
        for var_name in all_vars:
            if var_name in then_var_map and var_name in else_var_map:
                then_val = then_var_map[var_name]
                else_val = else_var_map[var_name]
                
                # 如果变量在两个分支中有不同的值，需要插入φ节点
                if then_val is not else_val:
                    # 创建φ节点
                    phi_node = self.builder.phi(then_val.type, name=f"phi.{var_name}")
                    phi_node.add_incoming(then_val, then_block)
                    phi_node.add_incoming(else_val, else_block)
                    
                    # 将φ节点添加到图中
                    self._add_value_to_graph(phi_node, "phi")
                    self._connect_value_to_block(phi_node, merge_block)
                    
                    # 添加数据流边：从then分支的变量到phi节点
                    self._add_value_to_graph(then_val)
                    self._create_dataflow_edge(then_val, phi_node, label="from then")
                    
                    # 添加数据流边：从else分支的变量到phi节点
                    self._add_value_to_graph(else_val)
                    self._create_dataflow_edge(else_val, phi_node, label="from else")
                    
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
            elif var_name in else_var_map:
                # 变量只在else分支中定义，使用else分支的值
                self.current_var_map[var_name] = else_var_map[var_name]
    
    # 辅助方法：访问表达式
    def visit_expression(self, node):
        return node.accept(self)
    
    # 辅助方法：访问语句
    def visit(self, node):
        return node.accept(self)