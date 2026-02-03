from ir import IRBuilder, Value, BasicBlock
from cfg import CFGBuilder
from dominance import DominanceAnalyzer
from ssa_construction import SSAConstructor
from ssa_destruction import SSADestructor


def create_called_function():
    builder = IRBuilder()
    
    param_x = Value("x", "i32")
    func = builder.create_function("called_func", [param_x])
    
    bb0 = builder.create_block("bb0")
    py = builder.create_alloc("y")
    builder.create_store(param_x, py.result)
    y0 = builder.create_load(py.result)
    y1 = builder.create_add(y0.result, Value("1", "i32"))
    builder.create_store(y1.result, py.result)
    y2 = builder.create_load(py.result)
    builder.create_ret(y2.result)
    
    return func


def create_caller_function():
    builder = IRBuilder()
    
    param_a = Value("a", "i32")
    func = builder.create_function("caller_func", [param_a])
    
    bb0 = builder.create_block("bb0")
    pb = builder.create_alloc("b")
    builder.create_store(param_a, pb.result)
    b0 = builder.create_load(pb.result)
    call_inst = builder.create_call("called_func", [b0.result])
    builder.create_store(call_inst.result, pb.result)
    b1 = builder.create_load(pb.result)
    builder.create_ret(b1.result)
    
    return func


def create_call_example_ssa():
    caller_func = create_caller_function()
    
    cfg_builder = CFGBuilder()
    cfg_builder.build_cfg(caller_func)
    
    dom_analyzer = DominanceAnalyzer()
    dom_analyzer.compute_dominators(caller_func)
    dom_analyzer.compute_dominance_frontier(caller_func)
    
    ssa_constructor = SSAConstructor()
    ssa_constructor.construct_ssa(caller_func)
    
    return caller_func


def main():
    print("=" * 60)
    print("函数调用SSA转换示例")
    print("=" * 60)
    print()
    
    print("被调用函数的原始IR（非SSA形式）:")
    print("-" * 60)
    called_func = create_called_function()
    print(called_func)
    print()
    
    print("调用函数的原始IR（非SSA形式）:")
    print("-" * 60)
    caller_func = create_caller_function()
    print(caller_func)
    print()
    
    print("构造被调用函数的SSA形式...")
    ssa_constructor = SSAConstructor()
    ssa_constructor.construct_ssa(called_func)
    print("-" * 60)
    print("被调用函数的SSA形式IR:")
    print(called_func)
    print()
    
    print("构造调用函数的SSA形式...")
    ssa_constructor = SSAConstructor()
    ssa_constructor.construct_ssa(caller_func)
    print("-" * 60)
    print("调用函数的SSA形式IR:")
    print(caller_func)
    print()
    
    print("析构被调用函数的SSA形式...")
    ssa_destructor = SSADestructor()
    ssa_destructor.destruct_ssa(called_func)
    print("-" * 60)
    print("被调用函数析构后的IR:")
    print(called_func)
    print()
    
    print("析构调用函数的SSA形式...")
    ssa_destructor = SSADestructor()
    ssa_destructor.destruct_ssa(caller_func)
    print("-" * 60)
    print("调用函数析构后的IR:")
    print(caller_func)
    print()


if __name__ == "__main__":
    main()
