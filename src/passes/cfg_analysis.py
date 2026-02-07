# CFG分析Pass
# 该Pass分析函数的控制流图，为每个基本块确定其前驱和后继

import llvmlite.ir as ir

class CFGAnalysisPass:
    def __init__(self):
        self.name = "CFGAnalysisPass"
    
    def run(self, function):
        """分析函数的控制流图
        
        参数:
            function: llvmlite.ir.Function - 要分析的函数
        
        返回:
            dict: 包含CFG信息的字典
                {'predecessors': {block: [pred1, pred2, ...], ...},
                 'successors': {block: [succ1, succ2, ...], ...}}
        """
        print(f"Running {self.name} on function: {function.name}")
        
        # 初始化前驱和后继字典
        predecessors = {}
        successors = {}
        
        # 为每个基本块初始化空列表
        for block in function.basic_blocks:
            predecessors[block] = []
            successors[block] = []
        
        # 直接使用基本块的successors属性来构建CFG
        for block in function.basic_blocks:
            # 获取块的终止指令
            terminator = block.terminator
            if terminator is None:
                continue
            
            try:
                # 处理分支指令
                if hasattr(terminator, 'opname') and terminator.opname == 'br':
                    # 无条件分支: br label %label
                    if len(terminator.operands) == 1:
                        succ = terminator.operands[0]
                        # 检查是否是基本块
                        if hasattr(succ, '__class__') and 'Block' in succ.__class__.__name__:
                            successors[block].append(succ)
                            predecessors[succ].append(block)
                    # 条件分支: br i1 %cond, label %true_label, label %false_label
                    elif len(terminator.operands) == 3:
                        true_succ = terminator.operands[1]
                        false_succ = terminator.operands[2]
                        # 检查是否是基本块
                        if hasattr(true_succ, '__class__') and 'Block' in true_succ.__class__.__name__:
                            successors[block].append(true_succ)
                            predecessors[true_succ].append(block)
                        if hasattr(false_succ, '__class__') and 'Block' in false_succ.__class__.__name__:
                            successors[block].append(false_succ)
                            predecessors[false_succ].append(block)
            except Exception as e:
                print(f"Error analyzing terminator {terminator}: {e}")
                continue
        
        # 输出CFG信息
        print(f"CFG for function {function.name}:")
        for block in function.basic_blocks:
            pred_names = [pred.name for pred in predecessors[block]]
            succ_names = [succ.name for succ in successors[block]]
            print(f"  Block {block.name}: predecessors={pred_names}, successors={succ_names}")
        
        return {
            'predecessors': predecessors,
            'successors': successors
        }
