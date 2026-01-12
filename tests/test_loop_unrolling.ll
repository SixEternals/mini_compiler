; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br label %"while_test"
while_test:
  %"lt" = icmp slt i32 0, 10
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"sum.1" = add i32 0, 0
  %"i.1" = add i32 0, 1
  %"sum.2" = add i32 0, 1
  %"i.2" = add i32 1, 1
  br label %"while_test"
while_exit:
  ret i32 0
}
