# 分析报告生成器

import json
from datetime import datetime

class ReportGenerator:
    def __init__(self, results, file_name=None):
        self.results = results
        self.file_name = file_name or "analysis_report"
        self.generated_at = datetime.now().isoformat()
    
    def generate_text_report(self):
        """生成文本格式的分析报告"""
        report = []
        report.append("=" * 60)
        report.append(f"代码分析报告 - {self.generated_at}")
        report.append("=" * 60)
        
        # 遍历所有分析结果
        for analysis_name, result in self.results.items():
            report.append(f"\n{analysis_name}:")
            report.append("-" * 40)
            
            # 根据分析类型格式化结果
            self._format_text_result(analysis_name, result, report)
        
        report_str = "\n".join(report)
        
        # 保存到文件
        with open(f"{self.file_name}.txt", "w") as f:
            f.write(report_str)
        
        return report_str
    
    def _format_text_result(self, analysis_name, result, report):
        """根据分析类型格式化文本结果"""
        if analysis_name == "VariableAnalysis":
            # 变量分析结果
            if "undefined_variables" in result and result["undefined_variables"]:
                report.append("未定义变量:")
                for var, locations in result["undefined_variables"].items():
                    report.append(f"  - {var}: 行 {locations}")
            
            if "unused_variables" in result and result["unused_variables"]:
                report.append("未使用变量:")
                for var, line in result["unused_variables"].items():
                    report.append(f"  - {var}: 行 {line}")
                    
            if "variable_definitions" in result:
                report.append(f"已定义变量数: {len(result['variable_definitions'])}")
            
            if "variable_uses" in result:
                total_uses = sum(len(uses) for uses in result['variable_uses'].values())
                report.append(f"变量总使用次数: {total_uses}")
                
        elif analysis_name == "ControlFlowAnalysis":
            # 控制流分析结果
            if "total_blocks" in result:
                report.append(f"基本块总数: {result['total_blocks']}")
            
            if "total_edges" in result:
                report.append(f"控制流边总数: {result['total_edges']}")
            
            if "max_depth" in result:
                report.append(f"控制流图最大深度: {result['max_depth']}")
                
        elif analysis_name == "LoopAnalysis":
            # 循环分析结果
            if "loop_count" in result:
                report.append(f"循环总数: {result['loop_count']}")
            
            if "nested_loops" in result:
                report.append(f"嵌套循环数: {result['nested_loops']}")
                
        elif analysis_name == "FunctionAnalysis":
            # 函数分析结果
            if "function_count" in result:
                report.append(f"函数总数: {result['function_count']}")
            
            if "recursive_functions" in result and result["recursive_functions"]:
                report.append("递归函数:")
                for func in result["recursive_functions"]:
                    report.append(f"  - {func}")
                    
        else:
            # 默认格式化
            for key, value in result.items():
                if isinstance(value, dict):
                    report.append(f"{key}:")
                    for sub_key, sub_value in value.items():
                        report.append(f"  - {sub_key}: {sub_value}")
                elif isinstance(value, list):
                    report.append(f"{key} ({len(value)}):")
                    for item in value[:5]:  # 只显示前5个
                        report.append(f"  - {item}")
                    if len(value) > 5:
                        report.append(f"  ... 还有 {len(value) - 5} 项")
                else:
                    report.append(f"{key}: {value}")
    
    def generate_json_report(self):
        """生成JSON格式的分析报告"""
        report = {
            "generated_at": self.generated_at,
            "analyses": self.results
        }
        
        # 自定义JSON编码器，处理不可序列化的对象
        class AnalysisJSONEncoder(json.JSONEncoder):
            def default(self, obj):
                # 处理AST节点对象
                if hasattr(obj, '__class__'):
                    return f"{obj.__class__.__name__}({obj.__dict__})"
                return super().default(obj)
        
        # 保存到文件
        with open(f"{self.file_name}.json", "w") as f:
            json.dump(report, f, indent=2, cls=AnalysisJSONEncoder)
        
        return report
    
    def generate_html_report(self):
        """生成HTML格式的分析报告"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>代码分析报告</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }
        h2 {
            color: #555;
            margin-top: 30px;
            border-bottom: 1px solid #ddd;
            padding-bottom: 5px;
        }
        .section {
            margin: 20px 0;
        }
        .result-item {
            margin: 10px 0;
            padding: 10px;
            background-color: #f9f9f9;
            border-radius: 4px;
        }
        .warning {
            color: #e67e22;
            font-weight: bold;
        }
        .error {
            color: #e74c3c;
            font-weight: bold;
        }
        .info {
            color: #3498db;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 10px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #f2f2f2;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>代码分析报告</h1>
        <p class="info">生成时间: {{ generated_at }}</p>
        
        {{ analysis_sections }}
    </div>
</body>
</html>
        """
        
        # 生成分析部分
        analysis_sections = []
        for analysis_name, result in self.results.items():
            section = f"<div class='section'><h2>{analysis_name}</h2>"
            
            # 根据分析类型生成HTML
            section += self._generate_html_section(analysis_name, result)
            section += "</div>"
            
            analysis_sections.append(section)
        
        # 替换模板变量
        html_content = html_template.replace("{{ generated_at }}", self.generated_at)
        html_content = html_content.replace("{{ analysis_sections }}", "\n".join(analysis_sections))
        
        # 保存到文件
        with open(f"{self.file_name}.html", "w") as f:
            f.write(html_content)
        
        return html_content
    
    def _generate_html_section(self, analysis_name, result):
        """根据分析类型生成HTML部分"""
        content = ""
        
        if analysis_name == "VariableAnalysis":
            # 变量分析结果
            if "undefined_variables" in result and result["undefined_variables"]:
                content += "<div class='result-item error'><strong>未定义变量:</strong><ul>"
                for var, locations in result["undefined_variables"].items():
                    content += f"<li>{var}: 行 {locations}</li>"
                content += "</ul></div>"
            
            if "unused_variables" in result and result["unused_variables"]:
                content += "<div class='result-item warning'><strong>未使用变量:</strong><ul>"
                for var, line in result["unused_variables"].items():
                    content += f"<li>{var}: 行 {line}</li>"
                content += "</ul></div>"
                
            if "variable_definitions" in result:
                content += f"<div class='result-item'><strong>已定义变量数:</strong> {len(result['variable_definitions'])}</div>"
            
            if "variable_uses" in result:
                total_uses = sum(len(uses) for uses in result['variable_uses'].values())
                content += f"<div class='result-item'><strong>变量总使用次数:</strong> {total_uses}</div>"
                
        elif analysis_name == "ControlFlowAnalysis":
            # 控制流分析结果
            content += "<table><tr><th>指标</th><th>值</th></tr>"
            
            if "total_blocks" in result:
                content += f"<tr><td>基本块总数</td><td>{result['total_blocks']}</td></tr>"
            
            if "total_edges" in result:
                content += f"<tr><td>控制流边总数</td><td>{result['total_edges']}</td></tr>"
            
            if "max_depth" in result:
                content += f"<tr><td>控制流图最大深度</td><td>{result['max_depth']}</td></tr>"
                
            content += "</table>"
        
        elif analysis_name == "LoopAnalysis":
            # 循环分析结果
            content += "<table><tr><th>指标</th><th>值</th></tr>"
            
            if "loop_count" in result:
                content += f"<tr><td>循环总数</td><td>{result['loop_count']}</td></tr>"
            
            if "nested_loops" in result:
                content += f"<tr><td>嵌套循环数</td><td>{len(result['nested_loops'])}</td></tr>"
                
            content += "</table>"
        
        elif analysis_name == "FunctionAnalysis":
            # 函数分析结果
            content += "<table><tr><th>指标</th><th>值</th></tr>"
            
            if "function_count" in result:
                content += f"<tr><td>函数总数</td><td>{result['function_count']}</td></tr>"
                
            content += "</table>"
            
            if "recursive_functions" in result and result["recursive_functions"]:
                content += "<div class='result-item'><strong>递归函数:</strong><ul>"
                for func in result["recursive_functions"]:
                    content += f"<li>{func}</li>"
                content += "</ul></div>"
                
        else:
            # 默认HTML格式
            content += "<table><tr><th>键</th><th>值</th></tr>"
            for key, value in result.items():
                if isinstance(value, dict):
                    content += f"<tr><td>{key}</td><td>字典 ({len(value)} 项)</td></tr>"
                elif isinstance(value, list):
                    content += f"<tr><td>{key}</td><td>列表 ({len(value)} 项)</td></tr>"
                else:
                    content += f"<tr><td>{key}</td><td>{value}</td></tr>"
            content += "</table>"
        
        return content
