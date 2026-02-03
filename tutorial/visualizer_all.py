"""
SSA可视化系统 - 完整流程可视化
"""

import os
import shutil
from typing import Set, List, Tuple
from visualizer import Visualizer, COLORS
from visualizer_cfg import CFGVisualizer
from visualizer_dominance import DominanceVisualizer
from visualizer_phi import PhiVisualizer
from visualizer_rename import RenameVisualizer
from visualizer_destruction import DestructionVisualizer
from ir import Function, BasicBlock, Instruction, Opcode


class AllVisualizer(Visualizer):
    """
    完整流程可视化器
    """
    
    def __init__(self, output_dir="output"):
        """
        初始化完整流程可视化器
        
        Args:
            output_dir: 输出目录
        """
        super().__init__(output_dir)
        self.cfg_viz = CFGVisualizer(output_dir)
        self.dom_viz = DominanceVisualizer(output_dir)
        self.phi_viz = PhiVisualizer(output_dir)
        self.rename_viz = RenameVisualizer(output_dir)
        self.dest_viz = DestructionVisualizer(output_dir)
    
    def visualize_all(self, function: Function, name: str = "ssa_transformation"):
        """
        可视化SSA转换的完整流程
        
        Args:
            function: 函数对象（SSA形式）
            name: 图的名称
        """
        output_subdir = os.path.join(self.output_dir, name)
        
        if os.path.exists(output_subdir):
            shutil.rmtree(output_subdir)
        
        os.makedirs(output_subdir, exist_ok=True)
        
        print(f"\n开始生成 {name} 的完整流程可视化...")
        
        self.cfg_viz.output_dir = output_subdir
        self.dom_viz.output_dir = output_subdir
        self.phi_viz.output_dir = output_subdir
        self.rename_viz.output_dir = output_subdir
        self.dest_viz.output_dir = output_subdir
        
        print("  1. 生成原始CFG...")
        self.cfg_viz.visualize(function, "01_cfg", show_phi=True)
        self.cfg_viz.render("01_cfg", format="png")
        self.cfg_viz.save_dot("01_cfg")
        
        print("  2. 生成支配树...")
        self.dom_viz.visualize_dominance_tree(function, "02_dominance_tree")
        self.dom_viz.render("02_dominance_tree", format="png")
        self.dom_viz.save_dot("02_dominance_tree")
        
        print("  3. 生成支配边界...")
        self.dom_viz.visualize_dominance_frontier(function, "03_dominance_frontier")
        self.dom_viz.render("03_dominance_frontier", format="png")
        self.dom_viz.save_dot("03_dominance_frontier")
        
        print("  4. 生成Phi节点位置...")
        phi_blocks = self._find_phi_blocks(function)
        self.phi_viz.visualize_phi_locations(function, phi_blocks, "04_phi_locations")
       
        
        self.phi_viz.render("04_phi_locations", format="png")
        self.phi_viz.save_dot("04_phi_locations")
        
        print("  5. 生成SSA形式...")
        self.rename_viz.visualize_ssa_form(function, "05_ssa_form")
        self.rename_viz.render("05_ssa_form", format="png")
        self.rename_viz.save_dot("05_ssa_form")
        
        print("  6. 生成变量版本...")
        self.rename_viz.visualize_variable_versions(function, "06_variable_versions")
        self.rename_viz.render("06_variable_versions", format="png")
        self.rename_viz.save_dot("06_variable_versions")
        
        print(f"\n✓ {name} 的完整流程可视化完成！")
        print(f"  输出目录: {output_subdir}")
    
    def _find_phi_blocks(self, function: Function) -> Set[BasicBlock]:
        """
        查找包含Phi节点的基本块
        
        Args:
            function: 函数对象
            
        Returns:
            包含Phi节点的基本块集合
        """
        phi_blocks = set()
        for block in function.blocks:
            if block.phi_instructions:
                phi_blocks.add(block)
        return phi_blocks
    
    def visualize_with_destruction(self, function_ssa: Function,
                                      function_destroyed: Function,
                                      split_blocks: Set[BasicBlock],
                                      copy_blocks: Set[BasicBlock],
                                      name: str = "ssa_full_process"):
        """
        可视化SSA转换和析构的完整流程
        
        Args:
            function_ssa: SSA形式的函数
            function_destroyed: 析构后的函数
            split_blocks: 分割的基本块集合
            copy_blocks: 包含复制指令的基本块集合
            name: 图的名称
        """
        output_subdir = os.path.join(self.output_dir, name)
        
        if os.path.exists(output_subdir):
            shutil.rmtree(output_subdir)
        
        os.makedirs(output_subdir, exist_ok=True)
        
        print(f"\n开始生成 {name} 的完整流程可视化（包含析构）...")
        
        self.cfg_viz.output_dir = output_subdir
        self.dom_viz.output_dir = output_subdir
        self.phi_viz.output_dir = output_subdir
        self.rename_viz.output_dir = output_subdir
        self.dest_viz.output_dir = output_subdir
        
        print("  1. 生成SSA形式的CFG...")
        self.cfg_viz.visualize(function_ssa, "01_ssa_cfg", show_phi=True)
        self.cfg_viz.render("01_ssa_cfg", format="png")
        self.cfg_viz.save_dot("01_ssa_cfg")
        
        print("  2. 生成支配树...")
        self.dom_viz.visualize_dominance_tree(function_ssa, "02_dominance_tree")
        self.dom_viz.render("02_dominance_tree", format="png")
        self.dom_viz.save_dot("02_dominance_tree")
        
        print("  3. 生成支配边界...")
        self.dom_viz.visualize_dominance_frontier(function_ssa, "03_dominance_frontier")
        self.dom_viz.render("03_dominance_frontier", format="png")
        self.dom_viz.save_dot("03_dominance_frontier")
        
        print("  4. 生成Phi节点位置...")
        phi_blocks = self._find_phi_blocks(function_ssa)
        self.phi_viz.visualize_phi_locations(function_ssa, phi_blocks, "04_phi_locations")
        self.phi_viz.render("04_phi_locations", format="png")
        self.phi_viz.save_dot("04_phi_locations")
        
        print("  5. 生成SSA形式...")
        self.rename_viz.visualize_ssa_form(function_ssa, "05_ssa_form")
        self.rename_viz.render("05_ssa_form", format="png")
        self.rename_viz.save_dot("05_ssa_form")
        
        print("  6. 生成关键边分割...")
        self.dest_viz.visualize_split_blocks(function_destroyed, split_blocks, "06_split_blocks")
        self.dest_viz.render("06_split_blocks", format="png")
        self.dest_viz.save_dot("06_split_blocks")
        
        print("  7. 生成复制指令...")
        self.dest_viz.visualize_copy_instructions(function_destroyed, copy_blocks, "07_copy_instructions")
        self.dest_viz.render("07_copy_instructions", format="png")
        self.dest_viz.save_dot("07_copy_instructions")
        
        print("  8. 生成析构后的CFG...")
        self.cfg_viz.visualize(function_destroyed, "08_destroyed_cfg", show_phi=False)
        self.cfg_viz.render("08_destroyed_cfg", format="png")
        self.cfg_viz.save_dot("08_destroyed_cfg")
        
        print(f"\n✓ {name} 的完整流程可视化完成！")
        print(f"  输出目录: {output_subdir}")
    
    def visualize_comparison(self, function_before: Function,
                                function_after: Function,
                                name: str = "ssa_comparison"):
        """
        可视化转换前后的对比
        
        Args:
            function_before: 转换前的函数
            function_after: 转换后的函数
            name: 图的名称
        """
        output_subdir = os.path.join(self.output_dir, name)
        
        if os.path.exists(output_subdir):
            shutil.rmtree(output_subdir)
        
        os.makedirs(output_subdir, exist_ok=True)
        
        print(f"\n开始生成 {name} 的对比可视化...")
        
        self.phi_viz.output_dir = output_subdir
        self.dest_viz.output_dir = output_subdir
        
        print("  1. 生成转换前后对比...")
        self.phi_viz.visualize_before_and_after(
            function_before, function_after, "01_before_after"
        )
        self.phi_viz.render("01_before_after", format="png")
        self.phi_viz.save_dot("01_before_after")
        
        print(f"\n✓ {name} 的对比可视化完成！")
        print(f"  输出目录: {output_subdir}")
    
    def visualize_ssa_stages(self, stages: List[Tuple[str, Function]],
                                name: str = "ssa_stages"):
        """
        可视化SSA转换的多个阶段
        
        Args:
            stages: 阶段列表，每个元素是(阶段名称, 函数对象)
            name: 图的名称
        """
        output_subdir = os.path.join(self.output_dir, name)
        
        if os.path.exists(output_subdir):
            shutil.rmtree(output_subdir)
        
        os.makedirs(output_subdir, exist_ok=True)
        
        print(f"\n开始生成 {name} 的多阶段可视化...")
        
        self.cfg_viz.output_dir = output_subdir
        
        for i, (stage_name, function) in enumerate(stages, 1):
            filename = f"{i:02d}_{stage_name}"
            print(f"  {i}. 生成 {stage_name}...")
            
            self.cfg_viz.visualize(function, filename, show_phi=True)
            self.cfg_viz.render(filename, format="png")
            self.cfg_viz.save_dot(filename)
        
        print(f"\n✓ {name} 的多阶段可视化完成！")
        print(f"  输出目录: {output_subdir}")
    
    def visualize_variable_flow(self, function: Function,
                                   variable_name: str,
                                   name: str = "variable_flow"):
        """
        可视化特定变量的完整流
        
        Args:
            function: 函数对象
            variable_name: 变量名
            name: 图的名称
        """
        output_subdir = os.path.join(self.output_dir, name)
        
        if os.path.exists(output_subdir):
            shutil.rmtree(output_subdir)
        
        os.makedirs(output_subdir, exist_ok=True)
        
        print(f"\n开始生成变量 {variable_name} 的流可视化...")
        
        self.phi_viz.output_dir = output_subdir
        self.rename_viz.output_dir = output_subdir
        
        print("  1. 生成Phi节点流...")
        self.phi_viz.visualize_phi_variable_flow(function, variable_name, "01_phi_flow")
        self.phi_viz.render("01_phi_flow", format="png")
        self.phi_viz.save_dot("01_phi_flow")
        
        print("  2. 生成变量版本链...")
        self.rename_viz.visualize_variable_version_chain(function, variable_name, "02_version_chain")
        self.rename_viz.render("02_version_chain", format="png")
        self.rename_viz.save_dot("02_version_chain")
        
        print(f"\n✓ 变量 {variable_name} 的流可视化完成！")
        print(f"  输出目录: {output_subdir}")
    
    def visualize_all_formats(self, function: Function,
                                name: str = "ssa_transformation",
                                formats: List[str] = None):
        """
        生成所有格式的可视化
        
        Args:
            function: 函数对象
            name: 图的名称
            formats: 输出格式列表（默认为["png", "svg", "pdf"]）
        """
        if formats is None:
            formats = ["png", "svg", "pdf"]
        
        output_subdir = os.path.join(self.output_dir, name)
        
        if os.path.exists(output_subdir):
            shutil.rmtree(output_subdir)
        
        os.makedirs(output_subdir, exist_ok=True)
        
        print(f"\n开始生成 {name} 的多格式可视化...")
        
        self.cfg_viz.output_dir = output_subdir
        self.dom_viz.output_dir = output_subdir
        self.phi_viz.output_dir = output_subdir
        self.rename_viz.output_dir = output_subdir
        
        print("  1. 生成CFG...")
        self.cfg_viz.visualize(function, "cfg", show_phi=True)
        for fmt in formats:
            self.cfg_viz.render("cfg", format=fmt)
        
        print("  2. 生成支配树...")
        self.dom_viz.visualize_dominance_tree(function, "dominance_tree")
        for fmt in formats:
            self.dom_viz.render("dominance_tree", format=fmt)
        
        print("  3. 生成支配边界...")
        self.dom_viz.visualize_dominance_frontier(function, "dominance_frontier")
        for fmt in formats:
            self.dom_viz.render("dominance_frontier", format=fmt)
        
        print("  4. 生成SSA形式...")
        self.rename_viz.visualize_ssa_form(function, "ssa_form")
        for fmt in formats:
            self.rename_viz.render("ssa_form", format=fmt)
        
        print(f"\n✓ {name} 的多格式可视化完成！")
        print(f"  输出目录: {output_subdir}")
        print(f"  输出格式: {', '.join(formats)}")
