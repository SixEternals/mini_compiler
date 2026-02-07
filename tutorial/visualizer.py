"""
SSA可视化系统 - 基础可视化类
"""

import os
from graphviz import Digraph


COLORS = {
    'entry': '#90EE90',
    'exit': '#FFB6C1',
    'normal': '#87CEEB',
    'phi': '#FFD700',
    'split': '#FFA500',
    'dominance': '#98FB98',
    'df': '#FF69B4',
}

NODE_STYLE = {
    'shape': 'box',
    'style': 'rounded,filled',
    'fontname': 'Arial',
    'fontsize': '10',
    'margin': '0.2',
}

EDGE_STYLE = {
    'fontname': 'Arial',
    'fontsize': '9',
    'arrowsize': '0.8',
}


class Visualizer:
    """
    可视化基类，提供Graphviz图的基本操作
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化可视化器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        self.graph = None
        self.graph_name = None
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def create_graph(self, name, directed=True, layout="dot"):
        """
        创建一个新的图
        
        Args:
            name: 图的名称
            directed: 是否为有向图
            layout: 布局算法（dot, neato, fdp, sfdp, twopi, circo）
        """
        self.graph_name = name
        
        if directed:
            self.graph = Digraph(name=name, engine=layout)
        else:
            from graphviz import Graph
            self.graph = Graph(name=name, engine=layout)
        
        self.graph.attr('graph', rankdir='TB')
        self.graph.attr('node', **NODE_STYLE)
        self.graph.attr('edge', **EDGE_STYLE)
    
    def add_node(self, node_id, label, color='normal', **attrs):
        """
        添加一个节点
        
        Args:
            node_id: 节点ID
            label: 节点标签
            color: 节点颜色
            **attrs: 额外的节点属性
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        node_attrs = {
            'fillcolor': COLORS.get(color, color),
            **attrs
        }
        
        self.graph.node(str(node_id), label=label, **node_attrs)
    
    def add_edge(self, from_id, to_id, label=None, color='black', style='solid', **attrs):
        """
        添加一条边
        
        Args:
            from_id: 起始节点ID
            to_id: 目标节点ID
            label: 边标签
            color: 边颜色
            style: 边样式（solid, dashed, dotted）
            **attrs: 额外的边属性
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        edge_attrs = {
            'color': COLORS.get(color, color),
            'style': style,
            **attrs
        }
        
        if label is not None:
            self.graph.edge(str(from_id), str(to_id), label=label, **edge_attrs)
        else:
            self.graph.edge(str(from_id), str(to_id), **edge_attrs)
    
    def add_subgraph(self, name, nodes, label=None):
        """
        添加一个子图
        
        Args:
            name: 子图名称
            nodes: 节点ID列表
            label: 子图标签
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        with self.graph.subgraph(name=name) as subgraph:
            if label is not None:
                subgraph.attr(label=label)
            for node_id in nodes:
                subgraph.node(str(node_id))
    
    def render(self, filename, format="png", cleanup=True):
        """
        渲染图并保存为文件
        
        Args:
            filename: 输出文件名（不带扩展名）
            format: 输出格式（png, svg, pdf, dot等）
            cleanup: 是否清理中间文件
            
        Returns:
            输出文件的完整路径
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        output_path = os.path.join(self.output_dir, filename)
        
        self.graph.render(
            filename=output_path,
            format=format,
            cleanup=cleanup,
            directory=None
        )
        
        return f"{output_path}.{format}"
    
    def save_dot(self, filename):
        """
        保存DOT源文件
        
        Args:
            filename: 输出文件名（不带扩展名）
            
        Returns:
            DOT文件的完整路径
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        output_path = os.path.join(self.output_dir, f"{filename}.dot")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(self.graph.source)
        
        return output_path
    
    def get_source(self):
        """
        获取DOT源代码
        
        Returns:
            DOT源代码字符串
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        return self.graph.source
    
    def set_graph_attr(self, **attrs):
        """
        设置图级别的属性
        
        Args:
            **attrs: 图属性
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        self.graph.attr('graph', **attrs)
    
    def set_node_attr(self, **attrs):
        """
        设置节点级别的默认属性
        
        Args:
            **attrs: 节点属性
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        self.graph.attr('node', **attrs)
    
    def set_edge_attr(self, **attrs):
        """
        设置边级别的默认属性
        
        Args:
            **attrs: 边属性
        """
        if self.graph is None:
            raise ValueError("请先调用create_graph()创建图")
        
        self.graph.attr('edge', **attrs)
    
    def clear(self):
        """
        清空当前图
        """
        self.graph = None
        self.graph_name = None
    
    def format_instruction(self, instruction):
        """
        格式化指令为可读字符串
        
        Args:
            instruction: 指令对象
            
        Returns:
            格式化后的字符串
        """
        if instruction is not None:
            return str(instruction)
        return ""
    
    def format_block_label(self) -> str:
        """
        格式化基本块标签（子类实现）
        
        Returns:
            格式化后的标签
        """
        raise NotImplementedError("子类必须实现format_block_label方法")
