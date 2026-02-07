#!/usr/bin/env python3

import os
import subprocess

def run_optimization_test(test_file, optimization_level):
    """使用指定的优化级别编译测试文件"""
    print(f"\n=== 测试优化级别: {optimization_level} ===")
    
    # 构建输出文件路径
    base_name = test_file.rsplit('.', 1)[0]
    output_path = f"{base_name}_{optimization_level}.ll"
    
    # 构建命令
    cmd = ["python3", "compiler.py", test_file, f"-{optimization_level}", "-o", output_path]
    
    print(f"执行命令: {' '.join(cmd)}")
    
    # 执行命令
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # 打印输出
    if result.stdout:
        print("输出:")
        print(result.stdout)
    
    if result.stderr:
        print("错误:")
        print(result.stderr)
    
    # 检查是否成功生成输出文件
    if os.path.exists(output_path):
        print(f"成功生成: {output_path}")
        return True
    else:
        print(f"错误: 未生成输出文件: {output_path}")
        return False

def analyze_optimization_effects(test_file):
    """分析不同优化级别的效果"""
    print(f"\n" + "=" * 80)
    print(f"分析优化效果: {test_file}")
    print("=" * 80)
    
    # 测试不同优化级别
    optimization_levels = ["O0", "O1", "O2", "O3"]
    
    for level in optimization_levels:
        success = run_optimization_test(test_file, level)
        if not success:
            print(f"测试 {level} 失败！")
    
    print(f"\n" + "=" * 60)
    print("优化级别测试完成！")
    print("=" * 60)
    
    # 提示用户如何比较结果
    print("\n提示: 您可以使用以下命令比较不同优化级别的效果:")
    base_name = test_file.rsplit('.', 1)[0]
    for i in range(len(optimization_levels) - 1):
        level1 = optimization_levels[i]
        level2 = optimization_levels[i + 1]
        file1 = f"{base_name}_{level1}.ll"
        file2 = f"{base_name}_{level2}.ll"
        print(f"diff {file1} {file2}")

def main():
    """运行所有优化级别测试"""
    print("开始测试不同优化级别...")
    
    # 测试文件列表
    test_files = [
        "tests/test_level/test_optimization.cpp",
        "tests/test_level/test_advanced_optimizations.cpp"
    ]
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"错误: 测试文件不存在: {test_file}")
            continue
        
        analyze_optimization_effects(test_file)
    
    print("\n所有测试完成！")

if __name__ == "__main__":
    main()
