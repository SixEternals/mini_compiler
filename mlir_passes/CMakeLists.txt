cmake_minimum_required(VERSION 3.20)
project(MiniMlirOptTool LANGUAGES CXX C)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

find_package(MLIR REQUIRED CONFIG)
find_package(LLVM REQUIRED CONFIG)

include_directories(${LLVM_INCLUDE_DIRS})
include_directories(${MLIR_INCLUDE_DIRS})
add_definitions(${LLVM_DEFINITIONS})

if(DEFINED LLVM_TOOLS_BINARY_DIR)
  set(_tblgen_hints "${LLVM_TOOLS_BINARY_DIR}")
endif()
find_program(MLIR_TBLGEN_EXE mlir-tblgen HINTS ${_tblgen_hints} REQUIRED)
find_program(MLIR_PDLL_EXE mlir-pdll HINTS ${_tblgen_hints} REQUIRED)

set(MINI_ODS_DIR ${CMAKE_CURRENT_SOURCE_DIR}/ods)
set(MINI_ODS_TD ${MINI_ODS_DIR}/MiniOps.td)
set(MINI_PATTERN_TD ${MINI_ODS_DIR}/MiniPatterns.td)
set(MINI_PATTERN_PDLL ${MINI_ODS_DIR}/MiniPatterns.pdll)
set(MINI_ODS_GEN_DIR ${CMAKE_CURRENT_BINARY_DIR}/ods_gen)
file(MAKE_DIRECTORY ${MINI_ODS_GEN_DIR})

set(TBLGEN_INCLUDES)
foreach(inc_dir ${MLIR_INCLUDE_DIRS})
  list(APPEND TBLGEN_INCLUDES -I ${inc_dir})
endforeach()
list(APPEND TBLGEN_INCLUDES -I ${MINI_ODS_DIR})

set(MINI_ODS_GEN_FILES
    ${MINI_ODS_GEN_DIR}/MiniOps.h.inc
    ${MINI_ODS_GEN_DIR}/MiniOps.cpp.inc
    ${MINI_ODS_GEN_DIR}/MiniDialect.h.inc
    ${MINI_ODS_GEN_DIR}/MiniDialect.cpp.inc
    ${MINI_ODS_GEN_DIR}/MiniPatterns.inc
    ${MINI_ODS_GEN_DIR}/MiniPatternsPdll.inc)

add_custom_command(
  OUTPUT ${MINI_ODS_GEN_FILES}
  COMMAND ${MLIR_TBLGEN_EXE} --gen-op-decls ${TBLGEN_INCLUDES} ${MINI_ODS_TD} -o ${MINI_ODS_GEN_DIR}/MiniOps.h.inc
  COMMAND ${MLIR_TBLGEN_EXE} --gen-op-defs ${TBLGEN_INCLUDES} ${MINI_ODS_TD} -o ${MINI_ODS_GEN_DIR}/MiniOps.cpp.inc
  COMMAND ${MLIR_TBLGEN_EXE} --gen-dialect-decls ${TBLGEN_INCLUDES} ${MINI_ODS_TD} -o ${MINI_ODS_GEN_DIR}/MiniDialect.h.inc
  COMMAND ${MLIR_TBLGEN_EXE} --gen-dialect-defs ${TBLGEN_INCLUDES} ${MINI_ODS_TD} -o ${MINI_ODS_GEN_DIR}/MiniDialect.cpp.inc
  COMMAND ${MLIR_TBLGEN_EXE} --gen-rewriters ${TBLGEN_INCLUDES} ${MINI_PATTERN_TD} -o ${MINI_ODS_GEN_DIR}/MiniPatterns.inc
  COMMAND ${MLIR_PDLL_EXE} ${TBLGEN_INCLUDES} -x=cpp ${MINI_PATTERN_PDLL} -o ${MINI_ODS_GEN_DIR}/MiniPatternsPdll.inc
  DEPENDS ${MINI_ODS_TD} ${MINI_PATTERN_TD} ${MINI_PATTERN_PDLL}
  VERBATIM
)

add_custom_target(mini-ods-gen DEPENDS ${MINI_ODS_GEN_FILES})

add_executable(mini-mlir-opt mini_opt_tool.cpp mini_ops.cpp)
add_dependencies(mini-mlir-opt mini-ods-gen)
target_include_directories(mini-mlir-opt PRIVATE ${CMAKE_CURRENT_SOURCE_DIR} ${MINI_ODS_GEN_DIR})
target_compile_options(mini-mlir-opt PRIVATE -fno-rtti -fno-exceptions)
target_link_libraries(
  mini-mlir-opt
  PRIVATE
  MLIRArithDialect
  MLIRLinalgDialect
  MLIRTensorDialect
  MLIRDialectUtils
  MLIRIR
  MLIRParser
  MLIRPass
  MLIRFuncDialect
  MLIRTransforms
  LLVMSupport
)
