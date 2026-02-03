from ir import *
from ssa_construction import SSAConstructor
from visualizer_cfg import CFGVisualizer

def create_simple_if_example():
    builder = IRBuilder()
    
    x = Value("x", "i32")
    y = Value("y", "i32")
    const1 = Value("1", "i32")
    
    func = builder.create_function("test_if", [x, y])
    
    bb1 = builder.create_block("bb1")
    bb2 = builder.create_block("bb2")
    bb3 = builder.create_block("bb3")
    
    builder.set_block(bb1)
    cond = builder.create_cmp_lt(x, y)
    builder.create_br_cond(cond, bb2, bb3)
    
    builder.set_block(bb2)
    result1 = builder.create_add(x, const1)
    builder.create_br(bb3)
    
    builder.set_block(bb3)
    result2 = builder.create_phi([(result1, bb2), (x, bb1)])
    builder.create_ret(result2)
    
    return func

if __name__ == "__main__":
    print("创建简单的if示例...")
    func = create_simple_if_example()
    
    print("\n构建SSA...")
    ssa = SSAConstructor()
    ssa.construct_ssa(func)
    
    print("\n可视化CFG...")
    visualizer = CFGVisualizer("output")
    visualizer.visualize(func, "test_cfg")
    
    print("\n渲染图片...")
    visualizer.render("test_cfg", format="png")
    
    print("\n完成！")
