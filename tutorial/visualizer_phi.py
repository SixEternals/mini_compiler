"""
SSA可视化系统 - Phi节点可视化
"""

from typing import Set
from visualizer import Visualizer, COLORS
from ir import Function, BasicBlock, Instruction, Opcode
from visualizer_cfg import CFGVisualizer


class PhiVisualizer(Visualizer):
    """
    Phi节点可视化器
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化Phi节点可视化器
        
        Args:
            output_dir: 输出目录
        """
        super().__init__(output_dir)
        self.function = None
    
    def visualize_before_and_after(self, function: Function, 
                                      function_after: Function,
                                      name: str = "phi_comparison"):
        """
        可视化Phi节点插入前后的对比
        
        Args:
            function: 插入前的函数
            function_after: 插入后的函数
            name: 图的名称
        """
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        with self.graph.subgraph(name='cluster_before') as c_before:
            c_before.attr(label='Before Phi Insertion')
            self._add_cfg_to_subgraph(c_before, function, show_phi=False)
        
        with self.graph.subgraph(name='cluster_after') as c_after:
            c_after.attr(label='After Phi Insertion')
            self._add_cfg_to_subgraph(c_after, function_after, show_phi=True)
    
    def _add_cfg_to_subgraph(self, subgraph, function: Function, show_phi: bool):
        """
        将CFG添加到子图中
        
        Args:
            subgraph: Graphviz子图对象
            function: 函数对象
            show_phi: 是否显示Phi指令
        """
        visited = set()
        self._add_block_to_subgraph_recursive(
            subgraph, function.entry, visited, show_phi, function, prefix="before_"
        )
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_to_subgraph_recursive(
                    subgraph, block, visited, show_phi, function, prefix="before_"
                )
    
    def _add_block_to_subgraph_recursive(self, subgraph, block: BasicBlock,
                                            visited: Set[BasicBlock], 
                                            show_phi: bool,
                                            function: Function,
                                            prefix: str = ""):
        """
        递归添加基本块到子图
        
        Args:
            subgraph: Graphviz子图对象
            block: 当前基本块
            visited: 已访问的块集合
            show_phi: 是否显示Phi指令
            function: 函数对象
            prefix: 节点ID前缀
        """
        if block in visited:
            return
        
        visited.add(block)
        
        node_id = f"{prefix}{block.name}"
        label = self._format_block_label(block, show_phi)
        
        if block == function.entry:
            color = COLORS['entry']
        elif not block.successors:
            color = COLORS['exit']
        else:
            color = COLORS['normal']
        
        subgraph.node(node_id, label=label, fillcolor=color)
        
        for inst in block.instructions:
            if inst.opcode == Opcode.BR:
                target = inst.operands[0]
                subgraph.edge(node_id, f"{prefix}{target.name}")
                self._add_block_to_subgraph_recursive(
                    subgraph, target, visited, show_phi, function, prefix
                )
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                subgraph.edge(node_id, f"{prefix}{true_block.name}", label="T")
                subgraph.edge(node_id, f"{prefix}{false_block.name}", label="F")
                
                self._add_block_to_subgraph_recursive(
                    subgraph, true_block, visited, show_phi, function, prefix
                )
                self._add_block_to_subgraph_recursive(
                    subgraph, false_block, visited, show_phi, function, prefix
                )
    
    def _format_block_label(self, block: BasicBlock, show_phi: bool) -> str:
        """
        格式化基本块标签
        
        Args:
            block: 基本块
            show_phi: 是否显示Phi指令
            
        Returns:
            格式化后的标签
        """
        lines = [f"<B>{block.name}</B>"]
        
        if show_phi:
            for inst in block.phi_instructions:
                lines.append(f"  <FONT COLOR=\"gold\">{inst}</FONT>")
        
        for inst in block.instructions:
            lines.append(f"  {inst}")
        
        return "|".join(lines)
    
    def visualize_phi_locations(self, function: Function, 
                                  phi_blocks: Set[BasicBlock],
                                  name: str = "phi_locations"):
        """
        可视化Phi节点位置（高亮包含Phi节点的块）
        
        Args:
            function: 函数对象
            phi_blocks: 包含Phi节点的基本块集合
            name: 图的名称
        """
        cfg_viz = CFGVisualizer(self.output_dir)
        cfg_viz.visualize_with_highlights(
            function, 
            name, 
            highlight_blocks=phi_blocks,
            highlight_color=COLORS['phi']
        )
        self.graph = cfg_viz.graph
    
    def visualize_phi_instructions(self, function: Function, 
                                     name: str = "phi_instructions"):
        """
        可视化Phi指令（显示Phi节点的详细信息）
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        visited = set()
        self._add_block_with_phi_recursive(function.entry, visited, function)
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_with_phi_recursive(block, visited, function)
    
    def _add_block_with_phi_recursive(self, block: BasicBlock, 
                                        visited: Set[BasicBlock],
                                        function: Function):
        """
        递归添加基本块（显示Phi指令详情）
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            function: 函数对象
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self._format_block_with_phi_details(block)
        
        if block.phi_instructions:
            color = COLORS['phi']
        elif block == function.entry:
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
                self._add_block_with_phi_recursive(target, visited, function)
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_with_phi_recursive(true_block, visited, function)
                self._add_block_with_phi_recursive(false_block, visited, function)
    
    def _format_block_with_phi_details(self, block: BasicBlock) -> str:
        """
        格式化基本块标签（包含Phi指令详情）
        
        Args:
            block: 基本块
            
        Returns:
            格式化后的标签
        """
        lines = [f"<B>{block.name}</B>"]
        
        if block.phi_instructions:
            lines.append("  <B>Phi Instructions:</B>")
            for inst in block.phi_instructions:
                lines.append(f"    <FONT COLOR=\"gold\">{inst}</FONT>")
            lines.append("")
        
        lines.append("  <B>Instructions:</B>")
        for inst in block.instructions:
            lines.append(f"    {inst}")
        
        return "|".join(lines)
    
    def visualize_phi_variable_flow(self, function: Function, 
                                      variable_name: str,
                                      name: str = "phi_variable_flow"):
        """
        可视化特定变量的Phi节点流
        
        Args:
            function: 函数对象
            variable_name: 变量名
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        phi_blocks = set()
        for block in function.blocks:
            for inst in block.phi_instructions:
                if variable_name in str(inst):
                    phi_blocks.add(block)
        
        visited = set()
        self._add_block_with_variable_flow_recursive(
            function.entry, visited, variable_name, phi_blocks, function
        )
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_with_variable_flow_recursive(
                    block, visited, variable_name, phi_blocks, function
                )
    
    def _add_block_with_variable_flow_recursive(self, block: BasicBlock,
                                                   visited: Set[BasicBlock],
                                                   variable_name: str,
                                                   phi_blocks: Set[BasicBlock],
                                                   function: Function):
        """
        递归添加基本块（显示变量流）
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
            variable_name: 变量名
            phi_blocks: 包含该变量Phi节点的块集合
            function: 函数对象
        """
        if block in visited:
            return
        
        visited.add(block)
        
        label = self._format_block_with_variable_flow(block, variable_name)
        
        if block in phi_blocks:
            color = COLORS['phi']
        elif block == function.entry:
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
                self._add_block_with_variable_flow_recursive(
                    target, visited, variable_name, phi_blocks, function
                )
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                self.add_edge(block.name, true_block.name, label="T")
                self.add_edge(block.name, false_block.name, label="F")
                
                self._add_block_with_variable_flow_recursive(
                    true_block, visited, variable_name, phi_blocks, function
                )
                self._add_block_with_variable_flow_recursive(
                    false_block, visited, variable_name, phi_blocks, function
                )
    
    def _format_block_with_variable_flow(self, block: BasicBlock, 
                                           variable_name: str) -> str:
        """
        格式化基本块标签（显示变量流）
        
        Args:
            block: 基本块
            variable_name: 变量名
            
        Returns:
            格式化后的标签
        """
        lines = [f"<B>{block.name}</B>"]
        
        for inst in block.phi_instructions:
            if variable_name in str(inst):
                lines.append(f"  <FONT COLOR=\"gold\">{inst}</FONT>")
        
        for inst in block.instructions:
            inst_str = str(inst)
            if variable_name in inst_str:
                lines.append(f"  <FONT COLOR=\"blue\">{inst_str}</FONT>")
            else:
                lines.append(f"  {inst_str}")
        
        return "|".join(lines)
