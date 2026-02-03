#!/usr/bin/env python3

import sys
import argparse
from src.frontend.parser.ast_builder import parse_file
from src.passes.base_pass import PassManager
from src.passes.constant_propagation import ConstantPropagationPass
from src.passes.constant_folding import ConstantFoldingPass
from src.passes.dead_code_elimination import DeadCodeEliminationPass
from src.passes.common_subexpression_elimination import CommonSubexpressionEliminationPass
from src.passes.global_value_numbering import GlobalValueNumberingPass
from src.passes.loop_fusion import LoopFusionPass
from src.passes.loop_invariant_code_motion import LoopInvariantCodeMotionPass
from src.passes.loop_unrolling import LoopUnrollingPass
from src.backend.llvm.llvm_code_generator import LLVMCodeGenerator
from src.backend.llvm.llvm_code_generator_ssa import LLVMCodeGeneratorSSA
from src.backend.llvm.llvm_code_generator_ssa_improved import LLVMCodeGeneratorSSAImproved

# 分析系统导入
from src.analysis.base_analysis import AnalysisManager
from src.analysis.variable_analysis import VariableAnalysis
from src.analysis.control_flow_analysis import ControlFlowAnalysis
from src.analysis.loop_analysis import LoopAnalysis
from src.analysis.function_analysis import FunctionAnalysis
from src.analysis.report_generator import ReportGenerator

def main():
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='SysY Compiler - A mini compiler for SysY language')
    parser.add_argument('input_file', help='Input SysY/C++ file path')
    parser.add_argument('-o', '--output', help='Output LLVM IR file path', default=None)
    parser.add_argument('-O0', action='store_true', help='Disable all optimizations')
    parser.add_argument('-O1', action='store_true', help='Enable basic optimizations (default)')
    parser.add_argument('-O2', action='store_true', help='Enable more optimizations')
    parser.add_argument('-O3', action='store_true', help='Enable all optimizations')
    
    # 分析系统选项
    parser.add_argument('--analyze', action='store_true', help='Run code analysis')
    parser.add_argument('--analyze-only', action='store_true', help='Only run code analysis, do not generate code')
    parser.add_argument('--analysis-format', choices=['text', 'json', 'html'], default='text', 
                       help='Analysis report format (default: text)')
    parser.add_argument('--analysis-output', help='Analysis report output file path')
    
    # 输出控制选项
    parser.add_argument('--print', action='store_true', help='Print the generated LLVM IR to terminal')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    # 确定输出文件路径
    # 获取输入文件路径
    input_file = args.input_file
    
    if args.output:
        output_file = args.output
    else:
        # 默认输出文件名为输入文件名（去掉扩展名）.ll
        if '.' in input_file:
            output_file = input_file.rsplit('.', 1)[0] + '.ll'
        else:
            output_file = input_file + '.ll'
    
    print(f"Compiling {args.input_file} to {output_file}...")
    
    try:
        # 1. 解析文件并构建AST
        print("Phase 1: Parsing and AST construction...")
        ast = parse_file(args.input_file)
        if ast is None:
            print("ERROR: AST construction returned None!")
            return 1
        
        # 2. 运行优化Passes
        if not args.O0:
            print("Phase 2: Running optimizations...")
            pass_manager = PassManager()
            
            # 添加优化Passes
            # O1是默认优化级别
            if args.O1 or not args.O0:
                # 调整优化Pass顺序：CSE在常量折叠之前运行
                pass_manager.add_pass(ConstantPropagationPass())
                pass_manager.add_pass(CommonSubexpressionEliminationPass())
                pass_manager.add_pass(ConstantFoldingPass())
                pass_manager.add_pass(DeadCodeEliminationPass())
            
            # O2优化级别：添加更多优化
            if args.O2:
                print("Enabling O2 optimizations...")
                # 添加全局值编号优化
                pass_manager.add_pass(GlobalValueNumberingPass())
            
            # O3优化级别：添加所有优化
            if args.O3:
                print("Enabling O3 optimizations...")
                # 添加全局值编号优化
                pass_manager.add_pass(GlobalValueNumberingPass())
                # 添加循环优化
                pass_manager.add_pass(LoopInvariantCodeMotionPass())
                pass_manager.add_pass(LoopUnrollingPass())
                pass_manager.add_pass(LoopFusionPass())
            
            # 运行Passes
            ast = pass_manager.run_passes(ast)
        
        # 执行代码分析
        if args.analyze or args.analyze_only:
            print("Phase X: Running code analysis...")
            
            # 创建分析管理器
            analysis_manager = AnalysisManager()
            
            # 添加分析器
            analysis_manager.add_analysis(VariableAnalysis())
            analysis_manager.add_analysis(ControlFlowAnalysis())
            analysis_manager.add_analysis(LoopAnalysis())
            analysis_manager.add_analysis(FunctionAnalysis())
            
            # 执行分析
            analysis_results = analysis_manager.run_analyses(ast)
            
            # 生成分析报告
            report_filename = args.analysis_output or args.input_file.rsplit('.', 1)[0] + "_analysis"
            generator = ReportGenerator(analysis_results, report_filename)
            
            # 根据用户选择的格式生成报告
            if args.analysis_format == "text":
                report = generator.generate_text_report()
                print("\n" + "=" * 60)
                print("代码分析报告摘要:")
                print("=" * 60)
                # 打印摘要
                for analysis_name, result in analysis_results.items():
                    if analysis_name == "VariableAnalysis":
                        undefined_count = len(result.get("undefined_variables", {}))
                        unused_count = len(result.get("unused_variables", {}))
                        total_definitions = len(result.get("variable_definitions", {}))
                        print(f"{analysis_name}:")
                        print(f"  未定义变量: {undefined_count}")
                        print(f"  未使用变量: {unused_count}")
                        print(f"  总定义变量: {total_definitions}")
                    elif analysis_name == "ControlFlowAnalysis":
                        print(f"{analysis_name}:")
                        print(f"  基本块总数: {result.get('total_blocks', 0)}")
                        print(f"  控制流边总数: {result.get('total_edges', 0)}")
                        print(f"  控制流图最大深度: {result.get('max_depth', 0)}")
                    elif analysis_name == "LoopAnalysis":
                        print(f"{analysis_name}:")
                        print(f"  循环总数: {result.get('loop_count', 0)}")
                        print(f"  嵌套循环数: {len(result.get('nested_loops', []))}")
                    elif analysis_name == "FunctionAnalysis":
                        print(f"{analysis_name}:")
                        print(f"  函数总数: {result.get('function_count', 0)}")
                        print(f"  递归函数数: {len(result.get('recursive_functions', []))}")
                        print(f"  平均参数数量: {result.get('average_parameter_count', 0):.2f}")
            elif args.analysis_format == "json":
                generator.generate_json_report()
            elif args.analysis_format == "html":
                generator.generate_html_report()
            
            print(f"\n分析报告已生成: {report_filename}.{args.analysis_format}")
        
        # 如果只是分析，不生成代码
        if args.analyze_only:
            print("\n分析完成，未生成目标代码。")
            return
        
        # 3. 生成LLVM IR
        print("Phase 3: Generating LLVM IR...")
        
        # 选择代码生成器
        if args.O0:
            # O0级别使用基于内存的代码生成器（不进行SSA转换）
            code_generator = LLVMCodeGenerator()
        else:
            # O1级别使用SSA代码生成器
            code_generator = LLVMCodeGeneratorSSA()
        
        # 生成LLVM IR
        code_generator.generate(ast)
        
        # 4. 运行LLVM IR级别优化
        if not args.O0:
            print("Phase 4: Running LLVM IR optimizations...")
            # 新的SSA实现已经直接生成SSA形式的IR，不需要再运行Mem2RegPass
            # 这里可以添加其他LLVM IR级别的优化
        
        # 5. 写入输出文件
        print("Phase 5: Writing output file...")
        ir_content = code_generator.get_ir()
        with open(output_file, 'w') as f:
            f.write(ir_content)
        
        # 如果使用SSA代码生成器，生成分离的CFG和数据流图DOT文件
        if hasattr(code_generator, 'generate_cfg_dot') and hasattr(code_generator, 'generate_dataflow_dot'):
            import os
            # 获取输入文件的基本名称（不包括路径和扩展名）
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            
            # 生成控制流图(CFG) DOT文件
            cfg_dot_filename = os.path.join(os.path.dirname(output_file), f"{base_name}_CFG.dot")
            code_generator.generate_cfg_dot(cfg_dot_filename)
            print(f"Generated CFG DOT file: {cfg_dot_filename}")
            
            # 生成数据流图(Dataflow) DOT文件
            dataflow_dot_filename = os.path.join(os.path.dirname(output_file), f"{base_name}_DATAFLOW.dot")
            code_generator.generate_dataflow_dot(dataflow_dot_filename)
            print(f"Generated Dataflow DOT file: {dataflow_dot_filename}")
        
        # 如果指定了--print参数，打印LLVM IR内容
        if args.print:
            print("\n=== Generated LLVM IR ===")
            print(ir_content)
            print("=========================")
        
        print(f"Compilation successful! Output written to {output_file}")
        
    except Exception as e:
        print(f"Compilation error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
