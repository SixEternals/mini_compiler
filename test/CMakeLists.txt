# Locate lit from the LLVM source tree
find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(LIT_SCRIPT "${LLVM_BUILD_MAIN_SRC_DIR}/utils/lit/lit.py")

if(NOT EXISTS "${LIT_SCRIPT}")
  message(WARNING "lit script not found at ${LIT_SCRIPT} — check-mycompiler target will not work")
else()
  add_custom_target(check-mycompiler
    COMMAND ${CMAKE_COMMAND} -E env
      MYCOMPILER_BUILD_DIR=${CMAKE_BINARY_DIR}
      MYCOMPILER_OPT=${CMAKE_BINARY_DIR}/tools/mycompiler-opt/mycompiler-opt
      MYCOMPILER_RUNNER=${CMAKE_BINARY_DIR}/tools/mycompiler-runner/mycompiler-runner
      FILECHECK=${LLVM_TOOLS_BINARY_DIR}/FileCheck
      ${Python3_EXECUTABLE} ${LIT_SCRIPT}
      -v ${CMAKE_CURRENT_SOURCE_DIR}
    COMMENT "Running mycompiler lit tests"
    USES_TERMINAL
  )
endif()
