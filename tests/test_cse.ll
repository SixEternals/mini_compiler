; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"add" = add i32 225, 0
  %"add.1" = add i32 %"add", 155
  %"add.2" = add i32 %"add.1", 145
  ret i32 %"add.2"
}
