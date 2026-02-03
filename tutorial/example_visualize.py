"""
SSA可视化系统 - 使用示例
"""

import os
from visualizer_cfg import CFGVisualizer
from visualizer_dominance import DominanceVisualizer
from visualizer_phi import PhiVisualizer
from visualizer_rename import RenameVisualizer
from visualizer_destruction import DestructionVisualizer
from visualizer_all import AllVisualizer
from example_if import create_if_example_ssa
from example_loop import create_loop_example_ssa
from example_call import create_call_example_ssa
from example_nested_if import create_nested_if_example_ssa
from example_multiple_vars import create_multiple_vars_example_ssa
from example_nested_loop import create_nested_loop_example_ssa


def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def example_1_basic_cfg():
    """
    示例1: 基本CFG可视化
    """
    print_header("示例1: 基本CFG可视化")
    
    func = create_if_example()
    print("函数代码:")
    print(func)
    print()
    
    visualizer = CFGVisualizer("output/example1")
    visualizer.visualize(func, "basic_cfg")
    visualizer.render("basic_cfg", format="png")
    visualizer.save_dot("basic_cfg")
    
    print("✓ CFG可视化完成！")
    print("  输出文件: output/example1/basic_cfg.png")
    print("  DOT文件: output/example1/basic_cfg.dot")


def example_2_dominance():
    """
    示例2: 支配关系可视化
    """
    print_header("示例2: 支配关系可视化")
    
    func = create_if_example()
    
    visualizer = DominanceVisualizer("output/example2")
    
    print("生成支配树...")
    visualizer.visualize_dominance_tree(func, "dominance_tree")
    visualizer.render("dominance_tree", format="png")
    
    print("生成支配边界...")
    visualizer.visualize_dominance_frontier(func, "dominance_frontier")
    visualizer.render("dominance_frontier", format="png")
    
    print("生成支配关系（支配树 + 支配边界）...")
    visualizer.visualize_dominance_combined(func, "dominance_combined")
    visualizer.render("dominance_combined", format="png")
    
    print("✓ 支配关系可视化完成！")
    print("  输出目录: output/example2")


def example_3_phi_nodes():
    """
    示例3: Phi节点可视化
    """
    print_header("示例3: Phi节点可视化")
    
    func = create_if_example()
    
    visualizer = PhiVisualizer("output/example3")
    
    print("生成Phi节点位置...")
    phi_blocks = set()
    for block in func.blocks:
        if block.phi_instructions:
            phi_blocks.add(block)
    
    if phi_blocks:
        visualizer.visualize_phi_locations(func, phi_blocks, "phi_locations")
        visualizer.render("phi_locations", format="png")
    else:
        print("  没有找到Phi节点")
        return
    
    print("生成Phi指令详情...")
    visualizer.visualize_phi_instructions(func, "phi_instructions")
    visualizer.render("phi_instructions", format="png")
    
    print("✓ Phi节点可视化完成！")
    print("  输出目录: output/example3")


def example_4_variable_rename():
    """
    示例4: 变量重命名可视化
    """
    print_header("示例4: 变量重命名可视化")
    
    func = create_if_example()
    
    visualizer = RenameVisualizer("output/example4")
    
    print("生成变量版本...")
    visualizer.visualize_variable_versions(func, "variable_versions")
    visualizer.render("variable_versions", format="png")
    
    print("生成SSA形式...")
    visualizer.visualize_ssa_form(func, "ssa_form")
    visualizer.render("ssa_form", format="png")
    
    print("生成使用-定义链...")
    visualizer.visualize_use_def_chains(func, "use_def_chains")
    visualizer.render("use_def_chains", format="png")
    
    print("✓ 变量重命名可视化完成！")
    print("  输出目录: output/example4")


def example_5_complete_flow():
    """
    示例5: 完整流程可视化
    """
    print_header("示例5: 完整流程可视化")
    
    func = create_if_example_ssa()
    
    visualizer = AllVisualizer("output")
    visualizer.visualize_all(func, "example5_complete")
    
    print("\n✓ 完整流程可视化完成！")
    print("  输出目录: output/example5_complete")


def example_6_multiple_examples():
    """
    示例6: 批量可视化多个示例
    """
    print_header("示例6: 批量可视化多个示例")
    
    examples = [
        ("if_example", create_if_example_ssa),
        ("loop_example", create_loop_example_ssa),
        ("call_example", create_call_example_ssa),
    ]
    
    visualizer = AllVisualizer("output")
    
    for name, create_func in examples:
        print(f"\n处理 {name}...")
        func = create_func()
        visualizer.visualize_all(func, f"example6_{name}")
        print(f"✓ {name} 完成")
    
    print("\n✓ 所有示例可视化完成！")
    print("  输出目录: output/example6_*")


def example_7_advanced_examples():
    """
    示例7: 高级示例可视化
    """
    print_header("示例7: 高级示例可视化")
    
    examples = [
        ("nested_if", create_nested_if_example),
        ("multiple_vars", create_multiple_vars_example),
        ("nested_loop", create_nested_loop_example),
    ]
    
    visualizer = AllVisualizer("output")
    
    for name, create_func in examples:
        print(f"\n处理 {name}...")
        func = create_func()
        visualizer.visualize_all(func, f"example7_{name}")
        print(f"✓ {name} 完成")
    
    print("\n✓ 所有高级示例可视化完成！")
    print("  输出目录: output/example7_*")


def example_8_all_formats():
    """
    示例8: 生成所有格式
    """
    print_header("示例8: 生成所有格式")
    
    func = create_if_example_ssa()
    
    visualizer = AllVisualizer("output")
    visualizer.visualize_all_formats(
        func,
        name="example8_all_formats",
        formats=["png", "svg", "pdf"]
    )
    
    print("\n✓ 所有格式可视化完成！")
    print("  输出目录: output/example8_all_formats")


def example_9_simplified_cfg():
    """
    示例9: 简化CFG可视化
    """
    print_header("示例9: 简化CFG可视化")
    
    func = create_nested_loop_example()
    
    visualizer = CFGVisualizer("output/example9")
    
    print("生成详细CFG...")
    visualizer.visualize(func, "detailed_cfg")
    visualizer.render("detailed_cfg", format="png")
    
    print("生成简化CFG...")
    visualizer.visualize_simplified(func, "simplified_cfg")
    visualizer.render("simplified_cfg", format="png")
    
    print("✓ 简化CFG可视化完成！")
    print("  输出目录: output/example9")


def example_10_variable_flow():
    """
    示例10: 变量流可视化
    """
    print_header("示例10: 变量流可视化")
    
    func = create_if_example()
    
    visualizer = AllVisualizer("output")
    
    print("生成变量流可视化...")
    visualizer.visualize_variable_flow(func, "x", "example10_variable_flow")
    
    print("\n✓ 变量流可视化完成！")
    print("  输出目录: output/example10_variable_flow")


def main():
    """
    主函数
    """
    print("=" * 70)
    print("  SSA可视化系统 - 使用示例")
    print("=" * 70)
    
    examples = {
        '1': ("基本CFG可视化", example_1_basic_cfg),
        '2': ("支配关系可视化", example_2_dominance),
        '3': ("Phi节点可视化", example_3_phi_nodes),
        '4': ("变量重命名可视化", example_4_variable_rename),
        '5': ("完整流程可视化", example_5_complete_flow),
        '6': ("批量可视化多个示例", example_6_multiple_examples),
        '7': ("高级示例可视化", example_7_advanced_examples),
        '8': ("生成所有格式", example_8_all_formats),
        '9': ("简化CFG可视化", example_9_simplified_cfg),
        '10': ("变量流可视化", example_10_variable_flow),
        '0': ("运行所有示例", "all"),
    }
    
    print("\n可用示例:")
    for key, (name, _) in examples.items():
        print(f"  {key}. {name}")
    
    print("\n请选择要运行的示例 (0-10，或输入'all'运行所有):")
    choice = input("> ").strip()
    
    if choice.lower() == 'all' or choice == '0':
        print("\n运行所有示例...")
        for key, (name, func) in examples.items():
            if key != '0':
                try:
                    func()
                except Exception as e:
                    print(f"✗ 示例 {name} 失败: {e}")
                    import traceback
                    traceback.print_exc()
    elif choice in examples:
        name, func = examples[choice]
        try:
            func()
        except Exception as e:
            print(f"✗ 示例 {name} 失败: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("无效的选择！")
    
    print("\n" + "=" * 70)
    print("  完成！")
    print("=" * 70)


if __name__ == "__main__":
    main()
