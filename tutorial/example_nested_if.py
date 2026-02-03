from ir import IRBuilder, Value
from cfg import CFGBuilder
from dominance import DominanceAnalyzer
from ssa_construction import SSAConstructor
from ssa_destruction import SSADestructor


def create_nested_if_example():
    builder = IRBuilder()
    
    param_x = Value("x", "i32")
    func = builder.create_function("nested_if_example", [param_x])
    
    bb0 = builder.create_block("bb0")
    bb1 = builder.create_block("bb1")
    bb2 = builder.create_block("bb2")
    bb3 = builder.create_block("bb3")
    bb4 = builder.create_block("bb4")
    bb5 = builder.create_block("bb5")
    bb6 = builder.create_block("bb6")
    
    builder.set_block(bb0)
    py = builder.create_alloc("y")
    builder.create_store(Value("0", "i32"), py.result)
    cmp1 = builder.create_cmp_gt(param_x, Value("10", "i32"))
    builder.create_br_cond(cmp1.result, bb1, bb5)
    
    builder.set_block(bb1)
    y0 = builder.create_load(py.result)
    y1 = builder.create_add(y0.result, Value("1", "i32"))
    builder.create_store(y1.result, py.result)
    cmp2 = builder.create_cmp_gt(param_x, Value("20", "i32"))
    builder.create_br_cond(cmp2.result, bb2, bb3)
    
    builder.set_block(bb2)
    y2 = builder.create_load(py.result)
    y3 = builder.create_add(y2.result, Value("10", "i32"))
    builder.create_store(y3.result, py.result)
    builder.create_br(bb4)
    
    builder.set_block(bb3)
    y4 = builder.create_load(py.result)
    y5 = builder.create_add(y4.result, Value("5", "i32"))
    builder.create_store(y5.result, py.result)
    builder.create_br(bb4)
    
    builder.set_block(bb4)
    builder.create_br(bb5)
    
    builder.set_block(bb5)
    y6 = builder.create_load(py.result)
    y7 = builder.create_add(y6.result, Value("2", "i32"))
    builder.create_store(y7.result, py.result)
    builder.create_br(bb6)
    
    builder.set_block(bb6)
    y8 = builder.create_load(py.result)
    builder.create_ret(y8.result)
    
    return func


def create_nested_if_example_ssa():
    func = create_nested_if_example()
    
    cfg_builder = CFGBuilder()
    cfg_builder.build_cfg(func)
    
    dom_analyzer = DominanceAnalyzer()
    dom_analyzer.compute_dominators(func)
    dom_analyzer.compute_dominance_frontier(func)
    
    ssa_constructor = SSAConstructor()
    ssa_constructor.construct_ssa(func)
    
    return func


def main():
    print("=" * 60)
    print("嵌套IF语句SSA转换示例")
    print("=" * 60)
    print()
    
    print("原始IR（非SSA形式）:")
    print("-" * 60)
    func = create_nested_if_example()
    print(func)
    print()
    
    print("构建控制流图...")
    cfg_builder = CFGBuilder()
    cfg_builder.build_cfg(func)
    print(cfg_builder.print_cfg(func))
    print()
    
    print("计算支配关系...")
    dom_analyzer = DominanceAnalyzer()
    dom_analyzer.compute_dominators(func)
    dom_analyzer.compute_dominance_frontier(func)
    print(dom_analyzer.print_dominance_info(func))
    print()
    
    print("构造SSA形式...")
    ssa_constructor = SSAConstructor()
    ssa_constructor.construct_ssa(func)
    print("-" * 60)
    print("SSA形式IR:")
    print(func)
    print()
    
    print("析构SSA形式...")
    ssa_destructor = SSADestructor()
    ssa_destructor.destruct_ssa(func)
    print("-" * 60)
    print("析构后的IR:")
    print(func)
    print()


if __name__ == "__main__":
    main()
