"""
SSA可视化系统 - 变量重命名可视化
"""

from typing import Set, Dict, List
from visualizer import Visualizer, COLORS
from ir import Function, BasicBlock, Instruction, Opcode, Value


class RenameVisualizer(Visualizer):
    """
    变量重命名可视化器
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化变量重命名可视化器
        
        Args:
            output_dir: 输出目录
        """
        super().__init__(output_dir)
        self.function = None
        self.variable_versions = {}
    
    def analyze_variable_versions(self, function: Function):
        """
        分析变量版本
        
        Args:
            function: 函数对象
        """
        self.function = function
        self.variable_versions = {}
        
        for block in function.blocks:
            for inst in block.phi_instructions:
                if inst.result:
                    self._add_variable_version(inst.result, block)
            
            for inst in block.instructions:
                if inst.result:
                    self._add_variable_version(inst.result, block)
    
    def _add_variable_version(self, value: Value, block: BasicBlock):
        """
        添加变量版本
        
        Args:
            value: 值对象
            block: 定义所在的基本块
        """
        base_name = self._get_base_name(value.name)
        if base_name not in self.variable_versions:
            self.variable_versions[base_name] = []
        self.variable_versions[base_name].append((value, block))
    
    def _get_base_name(self, name: str) -> str:
        """
        获取变量基础名称
        
        Args:
            name: 变量名
            
        Returns:
            基础名称
        """
        if '_' in name:
            return name.split('_')[0]
        return name
    
    def visualize_variable_versions(self, function: Function, 
                                      name: str = "variable_versions"):
        """
        可视化变量版本
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.analyze_variable_versions(function)
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_with_versions_recursive(function.entry, visited, function)
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_with_versions_recursive(block, visited, function)
    
    def _add_block_with_versions_recursive(self, block: BasicBlock,
                                              visited: Set[BasicBlock],
                                              function: Function):
        """
        递归添加基本块（显示变量版本）
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            function: 函数对象
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self._format_block_with_versions(block)
        
        if block == function.entry:
            color = COLORS['entry']
        elif not block.successors:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        self.add_node(block.name, label=label, color=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                self.add_edge(block.name, target.name)
                self._add_block_with_versions_recursive(target, visited, function)
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_with_versions_recursive(true_block, visited, function)
                self._add_block_with_versions_recursive(false_block, visited, function)
    
    def _format_block_with_versions(self, block: BasicBlock) -> str:
        """
        格式化基本块标签（显示变量版本）
        
        Args:
            block: 基本块
            
        Returns:
            格式化后的标签
        """
        lines = [f"{block.name}"]
        
        for inst in block.phi_instructions:
            lines.append(f"  {inst}")
        
        for inst in block.instructions:
            inst_str = self._highlight_variable_versions(inst)
            lines.append(f"  {inst_str}")
        
        return "\\n".join(lines)
    
    def _highlight_variable_versions(self, inst: Instruction) -> str:
        """
        高亮变量版本
        
        Args:
            inst: 指令对象
            
        Returns:
            格式化后的指令字符串
        """
        return str(inst)
    
    def visualize_variable_version_chain(self, function: Function,
                                            variable_name: str,
                                            name: str = "variable_version_chain"):
        """
        可视化特定变量的版本链
        
        Args:
            function: 函数对象
            variable_name: 变量名
            name: 图的名称
        """
        self.analyze_variable_versions(function)
        
        if variable_name not in self.variable_versions:
            print(f"警告: 变量 {variable_name} 未找到")
            return
        
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='filled', margin='0.1')
        
        versions = self.variable_versions[variable_name]
        
        for i, (value, block) in enumerate(versions):
            label = f"{value.name}"
            self.add_node(value.name, label=label, color=COLORS['normal'])
            
            if i > 0:
                prev_value, prev_block = versions[i-1]
                self.add_edge(prev_value.name, value.name, label="flow")
    
    def visualize_use_def_chains(self, function: Function,
                                    name: str = "use_def_chains"):
        """
        可视化使用-定义链
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.analyze_variable_versions(function)
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_with_use_def_recursive(function.entry, visited, function)
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_with_use_def_recursive(block, visited, function)
    
    def _add_block_with_use_def_recursive(self, block: BasicBlock,
                                              visited: Set[BasicBlock],
                                              function: Function):
        """
        递归添加基本块（显示使用-定义链）
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            function: 函数对象
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self._format_block_with_use_def(block)
        
        if block == function.entry:
            color = COLORS['entry']
        elif not block.successors:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        self.add_node(block.name, label=label, color=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                self.add_edge(block.name, target.name)
                self._add_block_with_use_def_recursive(target, visited, function)
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_with_use_def_recursive(true_block, visited, function)
                self._add_block_with_use_def_recursive(false_block, visited, function)
    
    def _format_block_with_use_def(self, block: BasicBlock) -> str:
        """
        格式化基本块标签（显示使用-定义链）
        
        Args:
            block: 基本块
            
        Returns:
            格式化后的标签
        """
        lines = [f"<B>{block.name}</B>"]
        
        for inst in block.phi_instructions:
            lines.append(f"  <FONT COLOR=\"gold\">{inst}</FONT>")
        
        for inst in block.instructions:
            inst_str = self._highlight_use_def(inst)
            lines.append(f"  {inst_str}")
        
        return "|".join(lines)
    
    def _highlight_use_def(self, inst: Instruction) -> str:
        """
        高亮使用-定义关系
        
        Args:
            inst: 指令对象
            
        Returns:
            格式化后的指令字符串
        """
        inst_str = str(inst)
        
        if inst.result:
            base_name = self._get_base_name(inst.result.name)
            if base_name in self.variable_versions:
                return f'<FONT COLOR="red">{inst_str}</FONT>'
        
        for operand in inst.operands:
            if isinstance(operand, Value):
                base_name = self._get_base_name(operand.name)
                if base_name in self.variable_versions:
                    return f'<FONT COLOR="green">{inst_str}</FONT>'
        
        return inst_str
    
    def visualize_ssa_form(self, function: Function,
                              name: str = "ssa_form"):
        """
        可视化SSA形式（完整的变量重命名）
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.analyze_variable_versions(function)
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_with_ssa_recursive(function.entry, visited, function)
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_with_ssa_recursive(block, visited, function)
    
    def _add_block_with_ssa_recursive(self, block: BasicBlock,
                                         visited: Set[BasicBlock],
                                         function: Function):
        """
        递归添加基本块（显示SSA形式）
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            function: 函数对象
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self._format_block_with_ssa(block)
        
        if block == function.entry:
            color = COLORS['entry']
        elif not block.successors:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        self.add_node(block.name, label=label, color=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                self.add_edge(block.name, target.name)
                self._add_block_with_ssa_recursive(target, visited, function)
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_with_ssa_recursive(true_block, visited, function)
                self._add_block_with_ssa_recursive(false_block, visited, function)
    
    def _format_block_with_ssa(self, block: BasicBlock) -> str:
        """
        格式化基本块标签（显示SSA形式）
        
        Args:
            block: 基本块
            
        Returns:
            格式化后的标签
        """
        lines = [f"{block.name}"]
        
        if block.phi_instructions:
            lines.append("  Phi:")
            for inst in block.phi_instructions:
                lines.append(f"    {inst}")
        
        if block.instructions:
            lines.append("  Inst:")
            for inst in block.instructions:
                inst_str = self._colorize_ssa_instruction(inst)
                lines.append(f"    {inst_str}")
        
        return "\\n".join(lines)
    
    def _colorize_ssa_instruction(self, inst: Instruction) -> str:
        """
        为SSA指令着色
        
        Args:
            inst: 指令对象
            
        Returns:
            格式化后的指令字符串
        """
        return str(inst)
