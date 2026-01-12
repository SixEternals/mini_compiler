# 分析框架基础类

from src.passes.base_pass import Pass

# 分析Pass基类
class AnalysisPass(Pass):
    def __init__(self, name):
        super().__init__(name)
        self.results = {}
    
    def run(self, ast):
        # 执行分析，收集结果到self.results
        # 不修改AST
        raise NotImplementedError("Subclasses must implement run method")
    
    def get_results(self):
        return self.results

# 分析管理器
class AnalysisManager:
    def __init__(self):
        self.analyses = []
    
    def add_analysis(self, analysis):
        self.analyses.append(analysis)
    
    def run_analyses(self, ast):
        results = {}
        for analysis in self.analyses:
            analysis.run(ast)
            results[analysis.name] = analysis.get_results()
        return results
