# 循环分析Pass
# 该Pass分析函数中的循环结构，识别循环头、循环体和其他循环相关信息

class LoopAnalysisPass:
    def __init__(self):
        self.name = "LoopAnalysisPass"
    
    def run(self, function, cfg, dominator_tree):
        """分析函数中的循环结构
        
        参数:
            function: llvmlite.ir.Function - 要分析的函数
            cfg: dict - CFG分析结果
            dominator_tree: dict - 支配树分析结果
        
        返回:
            dict: 包含循环信息的字典
                {'loops': [loop1, loop2, ...],
                 'loop_headers': {block: loop, ...}}
            其中loop是一个字典:
                {'header': loop_header_block,
                 'body': {body_block1, body_block2, ...},
                 'exiting': {exiting_block1, exiting_block2, ...},
                 'latch': loop_latch_block,
                 'nested_loops': [nested_loop1, nested_loop2, ...]}
        """
        print(f"Running {self.name} on function: {function.name}")
        
        predecessors = cfg['predecessors']
        successors = cfg['successors']
        dominators = dominator_tree['dominators']
        
        # 1. 查找所有回边
        back_edges = self._find_back_edges(function, successors, dominators)
        
        # 2. 从回边构建循环
        loops = self._build_loops(function, back_edges, predecessors, successors)
        
        # 3. 确定循环嵌套关系
        self._determine_nesting(loops)
        
        # 4. 为每个循环头创建映射
        loop_headers = {loop['header']: loop for loop in loops}
        
        # 输出循环信息
        self._print_loop_info(loops)
        
        return {
            'loops': loops,
            'loop_headers': loop_headers
        }
    
    def _find_back_edges(self, function, successors, dominators):
        """查找所有回边
        
        回边定义：边 (A, B) 是回边，如果 B 支配 A
        """
        back_edges = []
        
        for block in function.basic_blocks:
            for succ in successors[block]:
                # 检查succ是否支配block
                if block in dominators[succ]:
                    back_edges.append((block, succ))
        
        print(f"Found {len(back_edges)} back edges: {[(b.name, s.name) for b, s in back_edges]}")
        return back_edges
    
    def _build_loops(self, function, back_edges, predecessors, successors):
        """从回边构建循环
        
        对于每个回边 (A, B)，其中 B 是循环头：
        1. 循环头 B 是循环的入口点
        2. 循环体包含所有可以到达 A 而不经过 B 的块
        3. 循环退出块是那些有后继在循环体外的块
        """
        loops = []
        
        # 为每个回边构建一个循环
        for back_edge in back_edges:
            from_block, header = back_edge
            
            # 检查是否已经处理过这个循环头
            if any(loop['header'] == header for loop in loops):
                continue
            
            # 收集循环体中的所有块
            body = self._collect_loop_body(header, from_block, predecessors)
            
            # 查找退出块和循环尾
            exiting_blocks = self._find_exiting_blocks(body, predecessors, successors)
            latch = self._find_loop_latch(body, predecessors, successors, header)
            
            # 创建循环信息
            loop = {
                'header': header,
                'body': body,
                'exiting': exiting_blocks,
                'latch': latch,
                'nested_loops': []
            }
            
            loops.append(loop)
        
        return loops
    
    def _collect_loop_body(self, header, latch, predecessors):
        """收集循环体中的所有块
        
        使用反向CFG遍历，从latch开始，不经过header，收集所有可以到达的块
        """
        body = {header, latch}
        worklist = [latch]
        
        while worklist:
            current = worklist.pop()
            
            for pred in predecessors[current]:
                if pred not in body:
                    body.add(pred)
                    worklist.append(pred)
        
        return body
    
    def _find_exiting_blocks(self, loop_body, predecessors, successors):
        """查找循环退出块
        
        退出块是循环体中那些有后继不在循环体中的块
        """
        exiting_blocks = set()
        
        for block in loop_body:
            for succ in successors[block]:
                if succ not in loop_body:
                    exiting_blocks.add(block)
                    break
        
        return exiting_blocks
    
    def _find_loop_latch(self, loop_body, predecessors, successors, header):
        """查找循环尾
        
        循环尾是循环体中指向循环头的块
        """
        for block in loop_body:
            if header in successors[block]:
                return block
        
        # 如果没有找到，返回header
        return header
    
    def _determine_nesting(self, loops):
        """确定循环嵌套关系
        
        将每个循环添加到其最内层的包含它的循环中
        """
        # 按循环大小排序（从小到大）
        loops.sort(key=lambda loop: len(loop['body']))
        
        for i, outer_loop in enumerate(loops):
            for j, inner_loop in enumerate(loops):
                if i == j:
                    continue
                
                # 检查inner_loop是否完全包含在outer_loop中
                if inner_loop['header'] in outer_loop['body'] and inner_loop['body'].issubset(outer_loop['body']):
                    # 检查是否已经有更内层的循环包含它
                    already_nested = False
                    for nested_loop in outer_loop['nested_loops']:
                        if inner_loop['header'] in nested_loop['body'] and inner_loop['body'].issubset(nested_loop['body']):
                            already_nested = True
                            break
                    
                    if not already_nested:
                        outer_loop['nested_loops'].append(inner_loop)
    
    def _print_loop_info(self, loops):
        """打印循环信息"""
        print(f"Found {len(loops)} loops in function:")
        
        for i, loop in enumerate(loops):
            header_name = loop['header'].name
            body_names = [block.name for block in loop['body']]
            exiting_names = [block.name for block in loop['exiting']]
            latch_name = loop['latch'].name if loop['latch'] else "None"
            nested_count = len(loop['nested_loops'])
            
            print(f"  Loop {i+1}:")
            print(f"    Header: {header_name}")
            print(f"    Body: {body_names}")
            print(f"    Exiting blocks: {exiting_names}")
            print(f"    Latch: {latch_name}")
            print(f"    Nested loops: {nested_count}")
