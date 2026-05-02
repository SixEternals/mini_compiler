import os
import sys
import lit.formats

config.name = "mycompiler"
config.test_format = lit.formats.ShTest(not sys.platform.startswith("win32"))
config.suffixes = [".mlir"]
config.test_source_root = os.path.dirname(__file__)

# Tool paths — ordered priority: env var > lit param > default.
build_dir = (
    os.environ.get("MYCOMPILER_BUILD_DIR")
    or lit_config.params.get("MYCOMPILER_BUILD_DIR")
    or os.path.join(os.path.dirname(__file__), "..", "build", "mycompiler")
)

mycompiler_opt = (
    os.environ.get("MYCOMPILER_OPT")
    or lit_config.params.get("MYCOMPILER_OPT")
    or os.path.join(build_dir, "tools", "mycompiler-opt", "mycompiler-opt")
)

mycompiler_runner = (
    os.environ.get("MYCOMPILER_RUNNER")
    or lit_config.params.get("MYCOMPILER_RUNNER")
    or os.path.join(build_dir, "tools", "mycompiler-runner", "mycompiler-runner")
)

filecheck = (
    os.environ.get("FILECHECK")
    or lit_config.params.get("FILECHECK")
    or os.path.join(build_dir, "bin", "FileCheck")
)

# Make FileCheck findable in PATH
os.environ["PATH"] = os.pathsep.join([
    os.path.dirname(filecheck),
    os.environ.get("PATH", "/usr/bin"),
])

# Official MLIR/LLVM tool paths
llvm_build_dir = os.environ.get("LLVM_BUILD_DIR") or "/root/llvm-project/build"
mlir_opt = os.environ.get("MLIR_OPT") or os.path.join(llvm_build_dir, "bin", "mlir-opt")
mlir_translate = os.environ.get("MLIR_TRANSLATE") or os.path.join(llvm_build_dir, "bin", "mlir-translate")
lli = os.environ.get("LLI") or os.path.join(llvm_build_dir, "bin", "lli")

not_cmd = (
    os.environ.get("NOT")
    or lit_config.params.get("NOT")
    or os.path.join(llvm_build_dir, "bin", "not")
)

config.substitutions.append(("%mycompiler-opt", mycompiler_opt))
config.substitutions.append(("%mycompiler-runner", mycompiler_runner))
config.substitutions.append(("%mlir-opt", mlir_opt))
config.substitutions.append(("%mlir-translate", mlir_translate))
config.substitutions.append(("%lli", lli))
config.substitutions.append(("%FileCheck", filecheck))
config.substitutions.append(("%not", not_cmd))

# Add lit built-in: %s → current test file (so no explicit path needed)
# Available for all ShTest runs.

config.environment["FILECHECK_OPTS"] = "--enable-var-scope"
