; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"sum" = alloca i32
  store i32 0, i32* %"sum"
  %"i" = alloca i32
  store i32 0, i32* %"i"
  br label %"while_test"
while_test:
  %"i.1" = load i32, i32* %"i"
  %"lt" = icmp slt i32 %"i.1", 10
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"i.2" = load i32, i32* %"i"
  %"add" = add i32 0, %"i.2"
  store i32 %"add", i32* %"sum"
  %"i.3" = load i32, i32* %"i"
  %"add.1" = add i32 %"i.3", 1
  store i32 %"add.1", i32* %"i"
  %"sum.1" = load i32, i32* %"sum"
  %"i.4" = load i32, i32* %"i"
  %"add.2" = add i32 %"sum.1", %"i.4"
  store i32 %"add.2", i32* %"sum"
  %"i.5" = load i32, i32* %"i"
  %"add.3" = add i32 %"i.5", 1
  store i32 %"add.3", i32* %"i"
  br label %"while_test"
while_exit:
  ret i32 0
}
