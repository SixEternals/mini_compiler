import graphviz

try:
    # 从文件加载DOT内容
    with open('/home/pama/code/only_test/tests/ssa.dot', 'r') as f:
        dot_content = f.read()
    
    # 创建graphviz Source对象，这会验证语法
    source = graphviz.Source(dot_content)
    
    print('DOT file syntax is valid!')
    print('Content preview:')
    print(dot_content[:500] + '...' if len(dot_content) > 500 else dot_content)
    
except Exception as e:
    print(f'Error in DOT file: {e}')
