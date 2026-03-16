from __future__ import annotations

from pathlib import Path
import re
import subprocess
from typing import Dict

# 执行命令并检查返回码，相当于日志
def _run_checked(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "Command failed.\n"
            f"cmd: {' '.join(cmd)}\n"
            f"stdout:\n{proc.stdout}\n"
            f"stderr:\n{proc.stderr}"
        )

# 统计MLIR文本中各种mini操作的数量，也是日志
def _count_mini_ops(mlir_text: str) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for op_name in re.findall(r'"(mini\.[A-Za-z0-9_\.]+)"', mlir_text):
        counts[op_name] = counts.get(op_name, 0) + 1
    return counts

# 检查mlir/llvm cmake配置。确定构建目录。执行构建命令，返回构建好的工具路径
def ensure_mini_mlir_opt_tool(llvm_project_root: Path, repo_root: Path) -> Path:
    mlir_dir = llvm_project_root / "build" / "lib" / "cmake" / "mlir"
    llvm_dir = llvm_project_root / "build" / "lib" / "cmake" / "llvm"
    if not mlir_dir.exists() or not llvm_dir.exists():
        raise FileNotFoundError(
            "Cannot find MLIR/LLVM CMake config in llvm-project build tree.\n"
            f"Expected: {mlir_dir} and {llvm_dir}"
        )

    source_dir = repo_root / "mlir_passes"
    build_dir = repo_root / "build" / "mlir_passes"
    binary = build_dir / "mini-mlir-opt"

    build_dir.mkdir(parents=True, exist_ok=True)

    cmake_cache = build_dir / "CMakeCache.txt"
    cmake_lists = source_dir / "CMakeLists.txt"
    needs_reconfigure = (not cmake_cache.exists()) or (
        cmake_cache.exists() and cmake_lists.stat().st_mtime > cmake_cache.stat().st_mtime
    )
    if needs_reconfigure:
        _run_checked(
            [
                "cmake",
                "-S",
                str(source_dir),
                "-B",
                str(build_dir),
                "-G",
                "Ninja",
                f"-DMLIR_DIR={mlir_dir}",
                f"-DLLVM_DIR={llvm_dir}",
            ]
        )

    source_files = [
        p
        for p in source_dir.rglob("*")
        if p.is_file() and p.suffix in {".cpp", ".h", ".td", ".pdll", ".inc", ".txt", ".md"}
    ] + [cmake_lists]
    needs_rebuild = not binary.exists()
    if binary.exists():
        binary_mtime = binary.stat().st_mtime
        needs_rebuild = any(p.stat().st_mtime > binary_mtime for p in source_files)

    if needs_rebuild:
        _run_checked(["cmake", "--build", str(build_dir), "--target", "mini-mlir-opt"])

    if not binary.exists():
        raise FileNotFoundError(f"mini-mlir-opt not found after build: {binary}")
    return binary

# 获取mini-mlir-opt工具，执行优化命令，读取优化后的MLIR文本→生成优化报告
# 相当于执行优化套壳+统计+日志
def run_first_mlir_optimization(
    input_mlir: Path,
    output_mlir: Path,
    report_path: Path,
    llvm_project_root: Path,
    repo_root: Path,
) -> None:
    tool = ensure_mini_mlir_opt_tool(llvm_project_root=llvm_project_root, repo_root=repo_root)
    _run_checked([str(tool), str(input_mlir), "-o", str(output_mlir)])

    # 读取优化前后的MLIR文本并分析
    before_text = input_mlir.read_text(encoding="utf-8")
    after_text = output_mlir.read_text(encoding="utf-8")
    before_counts = _count_mini_ops(before_text)
    after_counts = _count_mini_ops(after_text)

    fused_linear_relu = max(
        0,
        before_counts.get("mini.linear", 0) - after_counts.get("mini.linear", 0),
    )
    fused_add_relu = max(
        0,
        before_counts.get("mini.add", 0) - after_counts.get("mini.add", 0),
    )
    relu_reduction = max(0, before_counts.get("mini.relu", 0) - after_counts.get("mini.relu", 0))
    linear_relu_increase = max(
        0, after_counts.get("mini.linear_relu", 0) - before_counts.get("mini.linear_relu", 0)
    )
    add_relu_increase = max(
        0, after_counts.get("mini.add_relu", 0) - before_counts.get("mini.add_relu", 0)
    )
    redundant_relu_removed = max(0, relu_reduction - linear_relu_increase - add_relu_increase)

    lines = [
        "MLIR First Optimization Report",
        f"input: {input_mlir}",
        f"output: {output_mlir}",
        f"tool: {tool}",
        "",
        "before op counts:",
    ]
    for name in sorted(before_counts):
        lines.append(f"- {name}: {before_counts[name]}")

    lines.append("")
    lines.append("after op counts:")
    for name in sorted(after_counts):
        lines.append(f"- {name}: {after_counts[name]}")

    lines.append("")
    lines.append(f"estimated_fused_linear_relu: {fused_linear_relu}")
    lines.append(f"estimated_fused_add_relu: {fused_add_relu}")
    lines.append(f"estimated_redundant_relu_removed: {redundant_relu_removed}")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

# 获取mini-mlir-opt工具
# 构建命令，添加--lower-to-func-calls
def run_lower_to_func_calls(
    input_mlir: Path,
    output_mlir: Path,
    llvm_project_root: Path,
    repo_root: Path,
    skip_first_optimize: bool = False,
) -> None:
    tool = ensure_mini_mlir_opt_tool(llvm_project_root=llvm_project_root, repo_root=repo_root)
    cmd = [
        str(tool),
        "--lower-to-func-calls",
        str(input_mlir),
        "-o",
        str(output_mlir),
    ]
    if skip_first_optimize:
        cmd.insert(2, "--skip-first-optimize")
    _run_checked(cmd)

# 使用llvm/mlir官方工具，将mini操作转换为标准的张量和linalg操作
def run_lower_to_std_tensor(
    input_mlir: Path,
    output_mlir: Path,
    llvm_project_root: Path,
    repo_root: Path,
    skip_first_optimize: bool = False,
) -> None:
    tool = ensure_mini_mlir_opt_tool(llvm_project_root=llvm_project_root, repo_root=repo_root)
    cmd = [
        str(tool),
        "--lower-to-std-tensor",
        str(input_mlir),
        "-o",
        str(output_mlir),
    ]
    if skip_first_optimize:
        cmd.insert(2, "--skip-first-optimize")
    _run_checked(cmd)

def run_lower_to_std_tensor_dynamic(
    input_mlir: Path,
    output_mlir: Path,
    llvm_project_root: Path,
    repo_root: Path,
    skip_first_optimize: bool = False,
) -> None:
    tool = ensure_mini_mlir_opt_tool(llvm_project_root=llvm_project_root, repo_root=repo_root)
    cmd = [
        str(tool),
        "--lower-to-std-tensor-dynamic",
        str(input_mlir),
        "-o",
        str(output_mlir),
    ]
    if skip_first_optimize:
        cmd.insert(2, "--skip-first-optimize")
    _run_checked(cmd)


def run_std_tensor_to_std_memref(
    input_mlir: Path,
    output_mlir: Path,
    llvm_project_root: Path,
) -> None:
    mlir_opt = llvm_project_root / "build" / "bin" / "mlir-opt"
    if not mlir_opt.exists():
        raise FileNotFoundError(f"mlir-opt not found: {mlir_opt}")

    _run_checked(
        [
            str(mlir_opt),
            str(input_mlir),
            "--empty-tensor-to-alloc-tensor",
            "--one-shot-bufferize",
            "--convert-linalg-to-loops",
            "--canonicalize",
            "--cse",
            "-o",
            str(output_mlir),
        ]
    )
