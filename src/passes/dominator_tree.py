# 支配树分析Pass
# 该Pass计算基本块之间的支配关系，包括直接支配者和支配前沿

class DominatorTreePass:
    def __init__(self):
        self.name = "DominatorTreePass"
    
    def run(self, function, cfg):
        """计算函数的支配树
        
        参数:
            function: llvmlite.ir.Function - 要分析的函数
            cfg: dict - CFG分析结果
        
        返回:
            dict: 包含支配关系信息的字典
                {'dominators': {block: {dom1, dom2, ...}, ...},
                 'idoms': {block: immediate_dominator, ...},
                 'dominance_frontier': {block: {frontier1, frontier2, ...}, ...}}
        """
        print(f"Running {self.name} on function: {function.name}")
        
        predecessors = cfg['predecessors']
        successors = cfg['successors']
        
        # 1. 计算支配者
        dominators = self._compute_dominators(function, predecessors)
        
        # 2. 计算直接支配者
        idoms = self._compute_immediate_dominators(function, dominators)
        
        # 3. 计算支配前沿
        dominance_frontier = self._compute_dominance_frontier(function, successors, idoms)
        
        # 输出支配关系信息
        self._print_dominance_info(function, dominators, idoms, dominance_frontier)
        
        return {
            'dominators': dominators,
            'idoms': idoms,
            'dominance_frontier': dominance_frontier
        }
    
    def _compute_dominators(self, function, predecessors):
        """使用迭代算法计算每个基本块的支配者
        
        算法：
        1. 初始化：entry块的支配者只有自己，其他块的支配者是所有块
        2. 迭代更新：对于每个块，其支配者是所有前驱支配者的交集加上自身
        3. 直到没有变化
        """
        blocks = list(function.basic_blocks)
        if not blocks:
            return {}
        
        entry_block = blocks[0]
        
        # 初始化支配者集合
        dominators = {}
        for block in blocks:
            if block == entry_block:
                dominators[block] = {entry_block}
            else:
                dominators[block] = set(blocks)
        
        # 迭代更新直到收敛
        changed = True
        while changed:
            changed = False
            
            for block in blocks:
                if block == entry_block:
                    continue
                
                # 计算所有前驱支配者的交集
                pred_doms = None
                for pred in predecessors[block]:
                    if pred_doms is None:
                        pred_doms = dominators[pred].copy()
                    else:
                        pred_doms.intersection_update(dominators[pred])
                
                # 如果没有前驱，块的支配者只有自己
                if pred_doms is None:
                    new_doms = {block}
                else:
                    # 新的支配者是前驱支配者的交集加上自身
                    new_doms = pred_doms.union({block})
                
                # 检查是否有变化
                if new_doms != dominators[block]:
                    dominators[block] = new_doms
                    changed = True
        
        return dominators
    
    def _compute_immediate_dominators(self, function, dominators):
        """计算每个基本块的直接支配者
        
        直接支配者(idom)是该块的支配者集合中，除了自身之外的最大支配者
        """
        blocks = list(function.basic_blocks)
        idoms = {}
        
        for block in blocks:
            if block == blocks[0]:  # 入口块没有直接支配者
                idoms[block] = None
                continue
            
            # 所有支配者（除了自身）
            doms = dominators[block] - {block}
            
            # 寻找直接支配者：是其他所有支配者的支配者
            idom = None
            for dom in doms:
                is_idom = True
                for other_dom in doms:
                    if dom != other_dom and dom not in dominators[other_dom]:
                        is_idom = False
                        break
                if is_idom:
                    idom = dom
                    break
            
            idoms[block] = idom
        
        return idoms
    
    def _compute_dominance_frontier(self, function, successors, idoms):
        """计算每个基本块的支配前沿
        
        支配前沿(DF)的定义：
        DF(b) = { y | b doms pred(y) but b does not strictly dom y }
        或者更简单地说：y在b的支配前沿中，如果b支配y的一个前驱，但b不严格支配y
        """
        blocks = list(function.basic_blocks)
        df = {block: set() for block in blocks}
        
        # 对于每个块b
        for b in blocks:
            # 如果b有多个前驱，那么b在每个前驱的支配前沿中
            if len(successors[b]) > 1:
                for succ in successors[b]:
                    runner = succ
                    while runner is not None and runner != idoms[b]:
                        df[b].add(runner)
                        if runner == idoms[runner]:  # 到达入口块
                            break
                        runner = idoms[runner]
        
        return df
    
    def _print_dominance_info(self, function, dominators, idoms, dominance_frontier):
        """打印支配关系信息"""
        print(f"Dominance information for function {function.name}:")
        
        # 打印支配者
        print("  Dominators:")
        for block in function.basic_blocks:
            dom_names = [dom.name for dom in dominators[block]]
            print(f"    Block {block.name}: {dom_names}")
        
        # 打印直接支配者
        print("  Immediate Dominators:")
        for block in function.basic_blocks:
            idom_name = idoms[block].name if idoms[block] else "None"
            print(f"    Block {block.name}: {idom_name}")
        
        # 打印支配前沿
        print("  Dominance Frontier:")
        for block in function.basic_blocks:
            frontier_names = [frontier.name for frontier in dominance_frontier[block]]
            print(f"    Block {block.name}: {frontier_names}")
