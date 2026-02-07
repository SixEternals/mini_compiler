from ir import IRBuilder, Value, BasicBlock
from cfg import CFGBuilder
from dominance import DominanceAnalyzer
from ssa_construction import SSAConstructor
from ssa_destruction import SSADestructor


def create_if_example():
    builder = IRBuilder()
    
    param_a = Value("a", "i32")
    func = builder.create_function("if_example", [param_a])
    
    bb0 = builder.create_block("bb0")
    pb = builder.create_alloc("b")
    builder.create_store(param_a, pb.result)
    cmp_inst = builder.create_cmp_gt(param_a, Value("10", "i32"))
    
    bb1 = builder.create_block("bb1")
    b0 = builder.create_load(pb.result)
    b1 = builder.create_add(b0.result, param_a)
    builder.create_store(b1.result, pb.result)
    
    bb2 = builder.create_block("bb2")
    b0 = builder.create_load(pb.result)
    b1 = builder.create_mul(b0.result, param_a)
    builder.create_store(b1.result, pb.result)
    
    bb3 = builder.create_block("bb3")
    b1 = builder.create_load(pb.result)
    builder.create_ret(b1.result)
    
    builder.set_block(bb0)
    builder.create_br_cond(cmp_inst.result, bb1, bb2)
    
    builder.set_block(bb1)
    builder.create_br(bb3)
    
    builder.set_block(bb2)
    builder.create_br(bb3)
    
    return func


def create_if_example_ssa():
    func = create_if_example()
    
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
    print("IF语句SSA转换示例")
    print("=" * 60)
    print()
    
    print("原始IR（非SSA形式）:")
    print("-" * 60)
    func = create_if_example()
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
