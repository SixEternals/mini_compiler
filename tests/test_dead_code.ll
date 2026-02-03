; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  ret i32 30
}

define i32 @"test_if_constant"()
{
entry:
  ret i32 10
}

define i32 @"test_if_false"()
{
entry:
  ret i32 40
}
