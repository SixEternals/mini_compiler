; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br label %"while_test"
while_test:
  br i32 1, label %"while_body", label %"while_exit"
while_body:
  %"mul" = mul i32 1, 360
  %"sum.2" = add i32 0, %"mul"
  %"i.2" = add i32 1, 1
  br label %"while_test"
while_exit:
  ret i32 0
}
