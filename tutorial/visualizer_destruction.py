"""
SSA可视化系统 - SSA析构可视化
"""

from typing import Set, List, Tuple
from visualizer import Visualizer, COLORS
from ir import Function, BasicBlock, Instruction, Opcode
from visualizer_cfg import CFGVisualizer


class DestructionVisualizer(Visualizer):
    """
    SSA析构可视化器
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化SSA析构可视化器
        
        Args:
            output_dir: 输出目录
        """
        super().__init__(output_dir)
        self.function = None
    
    def visualize_before_and_after_split(self, function_before: Function,
                                            function_after: Function,
                                            split_blocks: Set[BasicBlock],
                                            name: str = "critical_edge_split"):
        """
        可视化关键边分割前后的对比
        
        Args:
            function_before: 分割前的函数
            function_after: 分割后的函数
            split_blocks: 分割的基本块集合
            name: 图的名称
        """
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        with self.graph.subgraph(name='cluster_before') as c_before:
            c_before.attr(label='Before Critical Edge Split')
            self._add_cfg_to_subgraph(c_before, function_before, prefix="before_")
        
        with self.graph.subgraph(name='cluster_after') as c_after:
            c_after.attr(label='After Critical Edge Split')
            self._add_cfg_to_subgraph_with_highlights(
                c_after, function_after, split_blocks, prefix="after_"
            )
    
    def _add_cfg_to_subgraph(self, subgraph, function: Function, prefix: str = ""):
        """
        将CFG添加到子图中
        
        Args:
            subgraph: Graphviz子图对象
            function: 函数对象
            prefix: 节点ID前缀
        """
        visited = set()
        self._add_block_to_subgraph_recursive(
            subgraph, function.entry, visited, function, prefix
        )
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_to_subgraph_recursive(
                    subgraph, block, visited, function, prefix
                )
    
    def _add_block_to_subgraph_recursive(self, subgraph, block: BasicBlock,
                                            visited: Set[BasicBlock],
                                            function: Function,
                                            prefix: str = ""):
        """
        递归添加基本块到子图
        
        Args:
            subgraph: Graphviz子图对象
            block: 当前基本块
            visited: 已访问的块集合
            function: 函数对象
            prefix: 节点ID前缀
        """
        if block in visited:
            return
        
        visited.add(block)
        
        node_id = f"{prefix}{block.name}"
        label = self._format_block_label(block)
        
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
                    subgraph, target, visited, function, prefix
                )
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                subgraph.edge(node_id, f"{prefix}{true_block.name}", label="T")
                subgraph.edge(node_id, f"{prefix}{false_block.name}", label="F")
                
                self._add_block_to_subgraph_recursive(
                    subgraph, true_block, visited, function, prefix
                )
                self._add_block_to_subgraph_recursive(
                    subgraph, false_block, visited, function, prefix
                )
    
    def _add_cfg_to_subgraph_with_highlights(self, subgraph, function: Function,
                                                 highlight_blocks: Set[BasicBlock],
                                                 prefix: str = ""):
        """
        将CFG添加到子图中（带高亮）
        
        Args:
            subgraph: Graphviz子图对象
            function: 函数对象
            highlight_blocks: 需要高亮的块集合
            prefix: 节点ID前缀
        """
        visited = set()
        self._add_block_to_subgraph_with_highlights_recursive(
            subgraph, function.entry, visited, highlight_blocks, prefix
        )
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_to_subgraph_with_highlights_recursive(
                    subgraph, block, visited, highlight_blocks, function, prefix
                )
    
    def _add_block_to_subgraph_with_highlights_recursive(self, subgraph,
                                                            block: BasicBlock,
                                                            visited: Set[BasicBlock],
                                                            highlight_blocks: Set[BasicBlock],
                                                            function: Function,
                                                            prefix: str = ""):
        """
        递归添加基本块到子图（带高亮）
        
        Args:
            subgraph: Graphviz子图对象
            block: 当前基本块
            visited: 已访问的块集合
            highlight_blocks: 需要高亮的块集合
            function: 函数对象
            prefix: 节点ID前缀
        """
        if block in visited:
            return
        
        visited.add(block)
        
        node_id = f"{prefix}{block.name}"
        label = self._format_block_label(block)
        
        if block in highlight_blocks:
            color = COLORS['split']
        elif block == function.entry:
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
                self._add_block_to_subgraph_with_highlights_recursive(
                    subgraph, target, visited, highlight_blocks, function, prefix
                )
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                subgraph.edge(node_id, f"{prefix}{true_block.name}", label="T")
                subgraph.edge(node_id, f"{prefix}{false_block.name}", label="F")
                
                self._add_block_to_subgraph_with_highlights_recursive(
                    subgraph, true_block, visited, highlight_blocks, function, prefix
                )
                self._add_block_to_subgraph_with_highlights_recursive(
                    subgraph, false_block, visited, highlight_blocks, function, prefix
                )
    
    def _format_block_label(self, block: BasicBlock) -> str:
        """
        格式化基本块标签
        
        Args:
            block: 基本块
            
        Returns:
            格式化后的标签
        """
        lines = [f"<B>{block.name}</B>"]
        
        for inst in block.phi_instructions:
            lines.append(f"  <FONT COLOR=\"gold\">{inst}</FONT>")
        
        for inst in block.instructions:
            lines.append(f"  {inst}")
        
        return "|".join(lines)
    
    def visualize_copy_instructions(self, function: Function,
                                      copy_blocks: Set[BasicBlock],
                                      name: str = "copy_instructions"):
        """
        可视化复制指令
        
        Args:
            function: 函数对象
            copy_blocks: 包含复制指令的基本块集合
            name: 图的名称
        """
        cfg_viz = CFGVisualizer(self.output_dir)
        cfg_viz.visualize_with_highlights(
            function,
            name,
            highlight_blocks=copy_blocks,
            highlight_color=COLORS['split']
        )
        self.graph = cfg_viz.graph
    
    def visualize_phi_elimination(self, function: Function,
                                      phi_blocks: Set[BasicBlock],
                                      name: str = "phi_elimination"):
        """
        可视化Phi节点消除
        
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
    
    def visualize_destruction_process(self, function_ssa: Function,
                                          function_destroyed: Function,
                                          split_blocks: Set[BasicBlock],
                                          copy_blocks: Set[BasicBlock],
                                          name: str = "destruction_process"):
        """
        可视化完整的SSA析构过程
        
        Args:
            function_ssa: SSA形式的函数
            function_destroyed: 析构后的函数
            split_blocks: 分割的基本块集合
            copy_blocks: 包含复制指令的基本块集合
            name: 图的名称
        """
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        with self.graph.subgraph(name='cluster_ssa') as c_ssa:
            c_ssa.attr(label='SSA Form')
            self._add_cfg_to_subgraph(c_ssa, function_ssa, prefix="ssa_")
        
        with self.graph.subgraph(name='cluster_split') as c_split:
            c_split.attr(label='After Critical Edge Split')
            self._add_cfg_to_subgraph_with_highlights(
                c_split, function_destroyed, split_blocks, prefix="split_"
            )
        
        with self.graph.subgraph(name='cluster_copy') as c_copy:
            c_copy.attr(label='After Copy Instructions')
            self._add_cfg_to_subgraph_with_highlights(
                c_copy, function_destroyed, copy_blocks, prefix="copy_"
            )
    
    def visualize_critical_edges(self, function: Function,
                                   critical_edges: List[Tuple[BasicBlock, BasicBlock]],
                                   name: str = "critical_edges"):
        """
        可视化关键边
        
        Args:
            function: 函数对象
            critical_edges: 关键边列表
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='filled', margin='0.1')
        
        for block in function.blocks:
            if block == function.entry:
                color = COLORS['entry']
            elif not block.successors:
                color = COLORS['exit']
            else:
                color = COLORS['normal']
            
            self.add_node(block.name, label=block.name, color=color)
        
        for block in function.blocks:
            for succ in block.successors:
                if (block, succ) in critical_edges:
                    self.add_edge(
                        block.name,
                        succ.name,
                        label="critical",
                        color=COLORS['split'],
                        style='bold'
                    )
                else:
                    self.add_edge(block.name, succ.name)
    
    def visualize_split_blocks(self, function: Function,
                                  split_blocks: Set[BasicBlock],
                                  name: str = "split_blocks"):
        """
        可视化分割块
        
        Args:
            function: 函数对象
            split_blocks: 分割的基本块集合
            name: 图的名称
        """
        cfg_viz = CFGVisualizer(self.output_dir)
        cfg_viz.visualize_with_highlights(
            function,
            name,
            highlight_blocks=split_blocks,
            highlight_color=COLORS['split']
        )
        self.graph = cfg_viz.graph
    
    def visualize_ssa_to_non_ssa(self, function_ssa: Function,
                                    function_non_ssa: Function,
                                    name: str = "ssa_to_non_ssa"):
        """
        可视化SSA到非SSA的转换
        
        Args:
            function_ssa: SSA形式的函数
            function_non_ssa: 非SSA形式的函数
            name: 图的名称
        """
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='record', style='rounded,filled', margin='0.1')
        
        with self.graph.subgraph(name='cluster_ssa') as c_ssa:
            c_ssa.attr(label='SSA Form')
            self._add_cfg_to_subgraph(c_ssa, function_ssa, prefix="ssa_", show_phi=True)
        
        with self.graph.subgraph(name='cluster_non_ssa') as c_non_ssa:
            c_non_ssa.attr(label='Non-SSA Form')
            self._add_cfg_to_subgraph(c_non_ssa, function_non_ssa, prefix="non_ssa_", show_phi=False)
    
    def _add_cfg_to_subgraph(self, subgraph, function: Function, prefix: str = "", show_phi: bool = False):
        """
        将CFG添加到子图中
        
        Args:
            subgraph: Graphviz子图对象
            function: 函数对象
            prefix: 节点ID前缀
            show_phi: 是否显示Phi指令
        """
        visited = set()
        self._add_block_to_subgraph_recursive_with_phi(
            subgraph, function.entry, visited, function, prefix, show_phi
        )
        
        for block in function.blocks:
            if block not in visited:
                self._add_block_to_subgraph_recursive_with_phi(
                    subgraph, block, visited, function, prefix, show_phi
                )
    
    def _add_block_to_subgraph_recursive_with_phi(self, subgraph, block: BasicBlock,
                                                     visited: Set[BasicBlock],
                                                     function: Function,
                                                     prefix: str = "",
                                                     show_phi: bool = False):
        """
        递归添加基本块到子图（带Phi指令）
        
        Args:
            subgraph: Graphviz子图对象
            block: 当前基本块
            visited: 已访问的块集合
            function: 函数对象
            prefix: 节点ID前缀
            show_phi: 是否显示Phi指令
        """
        if block in visited:
            return
        
        visited.add(block)
        
        node_id = f"{prefix}{block.name}"
        label = self._format_block_label_with_phi(block, show_phi)
        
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
                self._add_block_to_subgraph_recursive_with_phi(
                    subgraph, target, visited, function, prefix, show_phi
                )
            elif inst.opcode == Opcode.BR_COND:
                true_block = inst.operands[1]
                false_block = inst.operands[2]
                
                subgraph.edge(node_id, f"{prefix}{true_block.name}", label="T")
                subgraph.edge(node_id, f"{prefix}{false_block.name}", label="F")
                
                self._add_block_to_subgraph_recursive_with_phi(
                    subgraph, true_block, visited, function, prefix, show_phi
                )
                self._add_block_to_subgraph_recursive_with_phi(
                    subgraph, false_block, visited, function, prefix, show_phi
                )
    
    def _format_block_label_with_phi(self, block: BasicBlock, show_phi: bool) -> str:
        """
        格式化基本块标签（带Phi指令）
        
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
