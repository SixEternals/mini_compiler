"""
SSA可视化系统 - 支配关系可视化
"""

from typing import Set
from visualizer import Visualizer, COLORS
from ir import Function, BasicBlock


class DominanceVisualizer(Visualizer):
    """
    支配关系可视化器
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化支配关系可视化器
        
        Args:
            output_dir: 输出目录
        """
        super().__init__(output_dir)
        self.function = None
    
    def visualize_dominance_tree(self, function: Function, name: str = "dominance_tree"):
        """
        可视化支配树
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='filled', margin='0.1')
        
        entry = function.entry
        if entry:
            self._add_dominance_tree_recursive(entry, set())
    
    def _add_dominance_tree_recursive(self, block: BasicBlock, visited: Set[BasicBlock]):
        """
        递归添加支配树节点和边
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
        """
        if block in visited:
            return
        
        visited.add(block)
        
        self.add_node(block.name, label=block.name, color=COLORS['normal'])
        
        for child in self.function.blocks:
            if child.idom == block:
                self.add_edge(block.name, child.name, color=COLORS['dominance'])
                self._add_dominance_tree_recursive(child, visited)
    
    def visualize_dominance_frontier(self, function: Function, name: str = "dominance_frontier"):
        """
        可视化支配边界
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='filled', margin='0.1')
        
        for block in function.blocks:
            self.add_node(block.name, label=block.name, color=COLORS['normal'])
        
        for block in function.blocks:
            for df_block in block.dominance_frontier:
                self.add_edge(
                    block.name, 
                    df_block.name, 
                    label="DF",
                    color=COLORS['df'],
                    style='dashed'
                )
    
    def visualize_dominance_combined(self, function: Function, name: str = "dominance_combined"):
        """
        可视化支配关系（支配树 + 支配边界）
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='filled', margin='0.1')
        
        for block in function.blocks:
            self.add_node(block.name, label=block.name, color=COLORS['normal'])
        
        entry = function.entry
        if entry:
            self._add_dominance_edges_recursive(entry, set())
        
        for block in function.blocks:
            for df_block in block.dominance_frontier:
                self.add_edge(
                    block.name, 
                    df_block.name, 
                    label="DF",
                    color=COLORS['df'],
                    style='dashed'
                )
    
    def _add_dominance_edges_recursive(self, block: BasicBlock, visited: Set[BasicBlock]):
        """
        递归添加支配树边
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
        """
        if block in visited:
            return
        
        visited.add(block)
        
        for child in self.function.blocks:
            if child.idom == block:
                self.add_edge(
                    block.name, 
                    child.name, 
                    label="idom",
                    color=COLORS['dominance'],
                    style='solid'
                )
                self._add_dominance_edges_recursive(child, visited)
    
    def visualize_dominance_sets(self, function: Function, name: str = "dominance_sets"):
        """
        可视化支配集（显示每个块的支配集）
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='box', style='rounded,filled', margin='0.2')
        
        for block in function.blocks:
            label = self._format_block_with_dominance(block)
            self.add_node(block.name, label=label, color=COLORS['normal'])
        
        for block in function.blocks:
            for succ in block.successors:
                self.add_edge(block.name, succ.name)
    
    def _format_block_with_dominance(self, block: BasicBlock) -> str:
        """
        格式化基本块标签（包含支配集信息）
        
        Args:
            block: 基本块
            
        Returns:
            格式化后的标签
        """
        lines = [f"<B>{block.name}</B>"]
        
        if block.idom:
            lines.append(f"  idom: {block.idom.name}")
        
        if block.dominance_frontier:
            df_names = [b.name for b in block.dominance_frontier]
            df_str = ", ".join(df_names)
            lines.append(f"  DF: {{{df_str}}}")
        
        return "|".join(lines)
    
    def visualize_post_dominance_tree(self, function: Function, name: str = "post_dominance_tree"):
        """
        可视化后支配树
        
        Args:
            function: 函数对象
            name: 图的名称
        """
        self.function = function
        self.create_graph(name, directed=True, layout="dot")
        
        self.graph.attr('node', shape='ellipse', style='filled', margin='0.1')
        
        exit_blocks = self._find_exit_blocks(function)
        
        for exit_block in exit_blocks:
            self._add_post_dominance_tree_recursive(exit_block, set())
    
    def _find_exit_blocks(self, function: Function) -> Set[BasicBlock]:
        """
        查找出口块
        
        Args:
            function: 函数对象
            
        Returns:
            出口块集合
        """
        exit_blocks = set()
        
        for block in function.blocks:
            if not block.successors:
                exit_blocks.add(block)
        
        return exit_blocks
    
    def _add_post_dominance_tree_recursive(self, block: BasicBlock, visited: Set[BasicBlock]):
        """
        递归添加后支配树节点和边
        
        Args:
            block: 当前基本块
            visited: 已访问的块集合
        """
        if block in visited:
            return
        
        visited.add(block)
        
        self.add_node(block.name, label=block.name, color=COLORS['normal'])
        
        for child in self.function.blocks:
            if hasattr(child, 'ipdom') and child.ipdom == block:
                self.add_edge(block.name, child.name, color=COLORS['dominance'])
                self._add_post_dominance_tree_recursive(child, visited)
