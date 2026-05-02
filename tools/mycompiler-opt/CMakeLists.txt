add_executable(mycompiler-opt mycompiler-opt.cpp)
target_compile_options(mycompiler-opt PRIVATE -fno-rtti -fno-exceptions)
target_link_libraries(
  mycompiler-opt
  PRIVATE
  MiniOpsLib
  MLIROptLib
  MLIRArithDialect
  MLIRFuncDialect
  MLIRSCFDialect
  MLIRMemRefDialect
  MLIRTensorDialect
  MLIRLinalgDialect
  MLIRLLVMDialect
  MLIRMathDialect
  MLIRVectorDialect
  MLIRControlFlowDialect
  MLIRParser
  MLIRPass
  MLIRTransforms
  MLIRSupport
  MLIRIR
  LLVMSupport
  LLVMDemangle
  LLVMTargetParser
  LLVMRemarks
  LLVMBitstreamReader
)
