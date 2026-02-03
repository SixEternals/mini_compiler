from ir import IRBuilder, Value
from cfg import CFGBuilder
from dominance import DominanceAnalyzer
from ssa_construction import SSAConstructor
from ssa_destruction import SSADestructor


def create_nested_loop_example():
    builder = IRBuilder()
    
    param_n = Value("n", "i32")
    func = builder.create_function("nested_loop_example", [param_n])
    
    bb0 = builder.create_block("bb0")
    pi = builder.create_alloc("i")
    pj = builder.create_alloc("j")
    psum = builder.create_alloc("sum")
    builder.create_store(Value("0", "i32"), pi.result)
    builder.create_store(Value("0", "i32"), pj.result)
    builder.create_store(Value("0", "i32"), psum.result)
    
    bb1 = builder.create_block("bb1")
    i0 = builder.create_load(pi.result)
    cmp1 = builder.create_cmp_lt(i0.result, param_n)
    
    bb2 = builder.create_block("bb2")
    j0 = builder.create_load(pj.result)
    cmp2 = builder.create_cmp_lt(j0.result, param_n)
    
    bb3 = builder.create_block("bb3")
    sum0 = builder.create_load(psum.result)
    i1 = builder.create_load(pi.result)
    j1 = builder.create_load(pj.result)
    temp1 = builder.create_add(i1.result, j1.result)
    sum1 = builder.create_add(sum0.result, temp1.result)
    builder.create_store(sum1.result, psum.result)
    j2 = builder.create_load(pj.result)
    j3 = builder.create_add(j2.result, Value("1", "i32"))
    builder.create_store(j3.result, pj.result)
    builder.create_br(bb2)
    
    bb4 = builder.create_block("bb4")
    i2 = builder.create_load(pi.result)
    i3 = builder.create_add(i2.result, Value("1", "i32"))
    builder.create_store(i3.result, pi.result)
    builder.create_br(bb1)
    
    bb5 = builder.create_block("bb5")
    sum2 = builder.create_load(psum.result)
    builder.create_ret(sum2.result)
    
    builder.set_block(bb0)
    builder.create_br(bb1)
    
    builder.set_block(bb1)
    builder.create_br_cond(cmp1.result, bb2, bb5)
    
    builder.set_block(bb2)
    builder.create_br_cond(cmp2.result, bb3, bb4)
    
    return func


def create_nested_loop_example_ssa():
    func = create_nested_loop_example()
    
    cfg = CFGBuilder()
    cfg.build_cfg(func)
    
    dom_analyzer = DominanceAnalyzer()
    dom_analyzer.compute_dominators(func)
    dom_analyzer.compute_dominance_frontier(func)
    
    ssa = SSAConstructor()
    ssa.construct_ssa(func)
    
    return func


def main():
    print("=" * 60)
    print("嵌套循环SSA转换示例")
    print("=" * 60)
    print()
    
    print("原始IR（非SSA形式）:")
    print("-" * 60)
    func = create_nested_loop_example()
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
    ssa = SSAConstructor()
    ssa.construct_ssa(func)
    print("-" * 60)
    print("SSA形式IR:")
    print(func)
    print()
    
    print("析构SSA形式...")
    destructor = SSADestructor()
    destructor.destruct_ssa(func)
    print("-" * 60)
    print("析构后的IR:")
    print(func)
    print()


if __name__ == "__main__":
    main()
