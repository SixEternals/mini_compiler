#!/usr/bin/env python3

from src.frontend.parser.ast_builder import parse_file
from src.passes.base_pass import PassManager
from src.passes.constant_propagation import ConstantPropagationPass
from src.passes.constant_folding import ConstantFoldingPass
from src.passes.common_subexpression_elimination import CommonSubexpressionEliminationPass

def print_ast(node, indent=0):
    """打印AST节点的调试信息"""
    prefix = '  ' * indent
    node_type = type(node).__name__
    
    # 处理Program节点
    if node_type == "Program":
        print(f"{prefix}Program:")
        for i, func in enumerate(node.functions):
            print(f"{prefix}  Function {i}:")
            print_ast(func, indent + 2)
    
    # 处理Function节点
    elif node_type == "Function":
        print(f"{prefix}Function:")
        print(f"{prefix}  name: {node.name}")
        print(f"{prefix}  return_type: {node.return_type}")
        print(f"{prefix}  params:")
        for param in node.params:
            print_ast(param, indent + 2)
        print(f"{prefix}  body:")
        print_ast(node.body, indent + 2)
    
    # 处理Param节点
    elif node_type == "Param":
        print(f"{prefix}Param:")
        print(f"{prefix}  name: {node.name}")
        print(f"{prefix}  param_type: {node.param_type}")
    
    # 处理Block节点
    elif node_type == "Block":
        print(f"{prefix}Block:")
        print(f"{prefix}  statements:")
        for i, stmt in enumerate(node.statements):
            print(f"{prefix}    Statement {i}:")
            print_ast(stmt, indent + 3)
    
    # 处理Declaration节点
    elif node_type == "Declaration":
        print(f"{prefix}Declaration:")
        print(f"{prefix}  var_type: {node.var_type}")
        print(f"{prefix}  name: {node.name}")
        if node.init_expr:
            print(f"{prefix}  init_expr:")
            print_ast(node.init_expr, indent + 2)
    
    # 处理Assignment节点
    elif node_type == "Assignment":
        print(f"{prefix}Assignment:")
        print(f"{prefix}  target:")
        print_ast(node.target, indent + 2)
        print(f"{prefix}  expr:")
        print_ast(node.expr, indent + 2)
    
    # 处理BinaryExpr节点
    elif node_type == "BinaryExpr":
        print(f"{prefix}BinaryExpr:")
        print(f"{prefix}  op: {node.op}")
        print(f"{prefix}  left:")
        print_ast(node.left, indent + 2)
        print(f"{prefix}  right:")
        print_ast(node.right, indent + 2)
    
    # 处理Identifier节点
    elif node_type == "Identifier":
        print(f"{prefix}Identifier:")
        print(f"{prefix}  name: {node.name}")
    
    # 处理Literal节点
    elif node_type == "Literal":
        print(f"{prefix}Literal:")
        print(f"{prefix}  value: {node.value}")
    
    # 处理其他节点类型
    else:
        print(f"{prefix}{node_type}:")
        # 打印所有属性
        for attr in dir(node):
            if not attr.startswith('_'):
                value = getattr(node, attr)
                if not callable(value) and not isinstance(value, list) and not isinstance(value, dict):
                    print(f"{prefix}  {attr}: {value}")
        # 处理列表属性
        for attr in dir(node):
            if not attr.startswith('_'):
                value = getattr(node, attr)
                if isinstance(value, list) and len(value) > 0:
                    print(f"{prefix}  {attr}:")
                    for i, item in enumerate(value):
                        print(f"{prefix}    [{i}]:")
                        print_ast(item, indent + 3)

def main():
    # 解析测试文件
    ast = parse_file('tests/test_cse_no_constants.cpp')
    print("=== 原始AST ===")
    print_ast(ast)
    
    # 创建PassManager并添加Passes - 只运行CSE
    pass_manager = PassManager()
    pass_manager.add_pass(CommonSubexpressionEliminationPass())
    
    # 运行Passes
    optimized_ast = pass_manager.run_passes(ast)
    print("\n=== 优化后的AST ===")
    print_ast(optimized_ast)

if __name__ == '__main__':
    main()