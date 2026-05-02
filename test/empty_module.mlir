// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify empty module does not crash.

// CHECK: module
module { }
