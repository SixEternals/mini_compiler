"""
SSA演示程序运行脚本
演示如何运行SSA构造和析构的各种示例
"""

def run_example_with_visualization():
    """
    运行示例并生成可视化图表
    """
    print("=" * 70)
    print("运行SSA示例并生成可视化图表")
    print("=" * 70)
    
    from example_if import create_if_example_ssa
    from example_loop import create_loop_example_ssa
    from example_call import create_call_example_ssa
    from example_nested_if import create_nested_if_example_ssa
    from example_multiple_vars import create_multiple_vars_example_ssa
    from example_nested_loop import create_nested_loop_example_ssa
    from visualizer_all import AllVisualizer
    
    visualizer = AllVisualizer('output')
    
    examples = [
        ('if_example', create_if_example_ssa, 'IF语句SSA转换示例'),
        ('loop_example', create_loop_example_ssa, 'LOOP语句SSA转换示例'),
        ('call_example', create_call_example_ssa, '函数调用SSA转换示例'),
        ('nested_if_example', create_nested_if_example_ssa, '嵌套IF语句SSA转换示例'),
        ('multiple_vars_example', create_multiple_vars_example_ssa, '多变量SSA转换示例'),
        ('nested_loop_example', create_nested_loop_example_ssa, '嵌套循环SSA转换示例'),
    ]
    
    for name, create_func, description in examples:
        print(f"\n{description}")
        print("-" * 70)
        
        func = create_func()
        visualizer.visualize_all(func, name)
        
        print(f"✓ {name} 可视化完成！")
        print(f"  输出目录: output/{name}")
    
    print("\n" + "=" * 70)
    print("所有示例可视化完成！")
    print("=" * 70)
    print("\n生成的可视化文件包括：")
    print("  1. 原始控制流图 (CFG)")
    print("  2. 支配树 (Dominance Tree)")
    print("  3. 支配边界 (Dominance Frontier)")
    print("  4. Phi节点位置 (Phi Locations)")
    print("  5. SSA形式 (SSA Form)")
    print("  6. 变量版本 (Variable Versions)")
    print("\n每个示例都生成了 .dot 和 .dot.png 文件")
    print("可以使用任何支持Graphviz的工具查看 .dot 文件")


def run_interactive_menu():
    """
    运行交互式菜单
    """
    print("=" * 70)
    print("运行交互式菜单")
    print("=" * 70)
    print("\n启动交互式菜单...")
    print("提示: 使用 Ctrl+C 退出交互式菜单\n")
    
    import main
    main.main()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "visualize":
            run_example_with_visualization()
        elif sys.argv[1] == "interactive":
            run_interactive_menu()
        else:
            print("用法:")
            print("  python run_demo.py visualize    # 运行示例并生成可视化")
            print("  python run_demo.py interactive  # 运行交互式菜单")
    else:
        print("SSA演示程序运行脚本")
        print("\n用法:")
        print("  python run_demo.py visualize    # 运行示例并生成可视化")
        print("  python run_demo.py interactive  # 运行交互式菜单")
        print("\n或者直接运行:")
        print("  python main.py                  # 运行交互式菜单")
