"""
SSA可视化系统 - CFG可视化
"""

from typing import Set, Optional
from visualizer import Visualizer, COLORS, NODE_STYLE, EDGE_STYLE
from ir import Function, BasicBlock, Instruction, Opcode


class CFGVisualizer(Visualizer):
    """
    控制流图（CFG）可视化器
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化CFG可视化器
        
        Args:
            output_dir: 输出目录
        """
        super().__init__(output_dir)
        self.function = None
        self.entry_block = None
        self.exit_blocks = set()
    
    def identify_blocks(self, function: Function):
        """
        识别入口块和出口块
        
        Args:
            function: 函数对象
        """
        self.function = function
        self.entry_block = function.entry
        self.exit_blocks = set()
        
        for block in function.blocks:
            has_successor = False
            for inst in block.instructions:
                if inst.opcode in [Opcode.BR, Opcode.BR_COND]:
                    has_successor = True
                    break
            
            if not has_successor:
                self.exit_blocks.add(block)
    
    def format_block_label(self, block: BasicBlock, show_phi: bool = True) -> str:
        """
        格式化基本块标签
        
        Args:
            block: 基本块
            show_phi: 是否显示Phi指令
            
        Returns:
            格式化后的标签
        """
        lines = [f"{block.name}"]
        
        if show_phi:
            for inst in block.phi_instructions:
                lines.append(f"  {self.format_instruction(inst)}")
        
        for inst in block.instructions:
            lines.append(f"  {self.format_instruction(inst)}")
        
        return "\\n".join(lines)
    
    def format_instruction(self, instruction: Instruction) -> str:
        """
        格式化指令为可读字符串
        
        Args:
            instruction: 指令对象
            
        Returns:
            格式化后的字符串
        """
        if instruction is None:
            return ""
        
        return str(instruction)
    
    def visualize(self, function: Function, name: str = "cfg", show_phi: bool = True):
        """
        可视化控制流图
        
        Args:
            function: 函数对象
            name: 图的名称
            show_phi: 是否显示Phi指令
        """
        self.identify_blocks(function)
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='box', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_recursive(self.entry_block, visited, show_phi)
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_recursive(block, visited, show_phi)
    
    def _add_block_recursive(self, block: BasicBlock, visited: Set[BasicBlock], show_phi: bool):
        """
        递归添加基本块和边
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            show_phi: 是否显示Phi指令
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self.format_block_label(block, show_phi)
        
        if block == self.entry_block:
            color = COLORS['entry']
        elif block in self.exit_blocks:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        self.add_node(block.name, label=label, color=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                self.add_edge(block.name, target.name)
                self._add_block_recursive(target, visited, show_phi)
            elif inst.opcode == Opcode.BR_COND:
                cond = inst.operands[0]
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_recursive(true_block, visited, show_phi)
                self._add_block_recursive(false_block, visited, show_phi)
    
    def visualize_with_highlights(self, function: Function, name: str = "cfg", 
                                   highlight_blocks: Set[BasicBlock] = None,
                                   highlight_color: str = '#FFD700'):
        """
        可视化控制流图并高亮指定的基本块
        
        Args:
            function: 函数对象
            name: 图的名称
            highlight_blocks: 需要高亮的基本块集合
            highlight_color: 高亮颜色
        """
        if highlight_blocks is None:
            highlight_blocks = set()
        
        self.identify_blocks(function)
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_recursive_with_highlights(
            self.entry_block, visited, highlight_blocks, highlight_color
        )
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_recursive_with_highlights(
                    block, visited, highlight_blocks, highlight_color
                )
    
    def _add_block_recursive_with_highlights(self, block: BasicBlock, 
                                               visited: Set[BasicBlock],
                                               highlight_blocks: Set[BasicBlock],
                                               highlight_color: str):
        """
        递归添加基本块和边（带高亮）
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            highlight_blocks: 需要高亮的块集合
            highlight_color: 高亮颜色
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self.format_block_label(block, show_phi=True)
        
        if block in highlight_blocks:
            color = highlight_color
        elif block == self.entry_block:
            color = COLORS['entry']
        elif block in self.exit_blocks:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        self.add_node(block.name, label=label, color=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                self.add_edge(block.name, target.name)
                self._add_block_recursive_with_highlights(
                    target, visited, highlight_blocks, highlight_color
                )
            elif inst.opcode == Opcode.BR_COND:
                cond = inst.operands[0]
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_recursive_with_highlights(
                    true_block, visited, highlight_blocks, highlight_color
                )
                self._add_block_recursive_with_highlights(
                    false_block, visited, highlight_blocks, highlight_color
                )
    
    def visualize_simplified(self, function: Function, name: str = "cfg_simplified"):
        """
        可视化简化的控制流图（只显示关键信息）
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.identify_blocks(function)
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_simplified_recursive(self.entry_block, visited)
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_simplified_recursive(block, visited)
    
    def _add_block_simplified_recursive(self, block: BasicBlock, visited: Set[BasicBlock]) -> None:
        """
        递归添加简化的基本块和边
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
        """
        if block in visited:
            return
        
        visited.add(block)
        
        if block == self.entry_block:
            color = COLORS['entry']
        elif block in self.exit_blocks:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        self.add_node(block.name, label=block.name, color=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                self.add_edge(block.name, target.name)
                self._add_block_simplified_recursive(target, visited)
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_simplified_recursive(true_block, visited)
                self._add_block_simplified_recursive(false_block, visited)
