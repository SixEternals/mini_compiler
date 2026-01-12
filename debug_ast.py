from src.frontend.parser.ast_builder import parse_file

# 解析测试文件
ast = parse_file('tests/test_loop_fusion_direct.cpp')

# 打印程序信息
print(f'Program has {len(ast.functions)} functions')

# 获取main函数
main_func = ast.functions[0]
print(f'Main function body type: {type(main_func.body).__name__}')

# 检查函数体是否是Block
if hasattr(main_func.body, 'statements'):
    print(f'Body has {len(main_func.body.statements)} statements')
    for i, stmt in enumerate(main_func.body.statements):
        print(f'Statement {i} type: {type(stmt).__name__}')
        # 如果是WhileStatement，打印更多信息
        if hasattr(stmt, 'condition'):
            print(f'  - Condition type: {type(stmt.condition).__name__}')
            if hasattr(stmt, 'body'):
                print(f'  - Body type: {type(stmt.body).__name__}')
