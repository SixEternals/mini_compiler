from ir import IRBuilder, Value, BasicBlock
from cfg import CFGBuilder
from dominance import DominanceAnalyzer
from ssa_construction import SSAConstructor
from ssa_destruction import SSADestructor


def create_loop_example():
    builder = IRBuilder()
    
    param_n = Value("n", "i32")
    func = builder.create_function("loop_example", [param_n])
    
    bb0 = builder.create_block("entry")
    pi = builder.create_alloc("i")
    psum = builder.create_alloc("sum")
    builder.create_store(Value("0", "i32", True), pi.result)
    builder.create_store(Value("0", "i32", True), psum.result)
    
    bb1 = builder.create_block("loop")
    i0 = builder.create_load(pi.result)
    cmp_inst = builder.create_cmp_lt(i0.result, param_n)
    
    bb2 = builder.create_block("body")
    i1 = builder.create_load(pi.result)
    sum0 = builder.create_load(psum.result)
    sum1 = builder.create_add(sum0.result, i1.result)
    builder.create_store(sum1.result, psum.result)
    i2 = builder.create_load(pi.result)
    i3 = builder.create_add(i2.result, Value("1", "i32", True))
    builder.create_store(i3.result, pi.result)
    
    bb3 = builder.create_block("exit")
    sum2 = builder.create_load(psum.result)
    builder.create_ret(sum2.result)
    
    builder.set_block(bb0)
    builder.create_br(bb1)
    
    builder.set_block(bb1)
    builder.create_br_cond(cmp_inst.result, bb2, bb3)
    
    builder.set_block(bb2)
    builder.create_br(bb1)
    
    return func


def create_loop_example_ssa():
    func = create_loop_example()
    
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
    print("LOOP语句SSA转换示例")
    print("=" * 60)
    print()
    
    print("原始IR（非SSA形式）:")
    print("-" * 60)
    func = create_loop_example()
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
