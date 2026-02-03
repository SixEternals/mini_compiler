from ir import IRBuilder, Value
from cfg import CFGBuilder
from dominance import DominanceAnalyzer
from ssa_construction import SSAConstructor
from ssa_destruction import SSADestructor


def create_multiple_vars_example():
    builder = IRBuilder()
    
    param_a = Value("a", "i32")
    param_b = Value("b", "i32")
    func = builder.create_function("multiple_vars_example", [param_a, param_b])
    
    bb0 = builder.create_block("bb0")
    bb1 = builder.create_block("bb1")
    bb2 = builder.create_block("bb2")
    bb3 = builder.create_block("bb3")
    
    builder.set_block(bb0)
    px = builder.create_alloc("x")
    py = builder.create_alloc("y")
    builder.create_store(param_a, px.result)
    builder.create_store(param_b, py.result)
    cmp1 = builder.create_cmp_gt(param_a, param_b)
    builder.create_br_cond(cmp1.result, bb1, bb2)
    
    builder.set_block(bb1)
    x0 = builder.create_load(px.result)
    x1 = builder.create_add(x0.result, Value("1", "i32"))
    builder.create_store(x1.result, px.result)
    y0 = builder.create_load(py.result)
    y1 = builder.create_add(y0.result, Value("2", "i32"))
    builder.create_store(y1.result, py.result)
    builder.create_br(bb3)
    
    builder.set_block(bb2)
    x2 = builder.create_load(px.result)
    x3 = builder.create_mul(x2.result, Value("2", "i32"))
    builder.create_store(x3.result, px.result)
    y2 = builder.create_load(py.result)
    y3 = builder.create_mul(y2.result, Value("3", "i32"))
    builder.create_store(y3.result, py.result)
    builder.create_br(bb3)
    
    builder.set_block(bb3)
    x4 = builder.create_load(px.result)
    y4 = builder.create_load(py.result)
    x5 = builder.create_add(x4.result, y4.result)
    builder.create_store(x5.result, px.result)
    x6 = builder.create_load(px.result)
    builder.create_ret(x6.result)
    
    return func


def create_multiple_vars_example_ssa():
    func = create_multiple_vars_example()
    
    cfg = CFGBuilder()
    cfg.build_cfg(func)
    
    dom_analyzer = DominanceAnalyzer()
    dom_analyzer.compute_dominators(func)
    dom_analyzer.compute_dominance_frontier(func)
    
    ssa_constructor = SSAConstructor()
    ssa_constructor.construct_ssa(func)
    
    return func


def main():
    print("=" * 60)
    print("多变量SSA转换示例")
    print("=" * 60)
    print()
    
    print("原始IR（非SSA形式）:")
    print("-" * 60)
    func = create_multiple_vars_example()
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
