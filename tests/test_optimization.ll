; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"d.0" = add i32 7, 15
  ret i32 %"d.0"
}
