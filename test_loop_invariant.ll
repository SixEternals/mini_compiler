; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  store i32 10, i32* %"a"
  %"b" = alloca i32
  store i32 20, i32* %"b"
  %"sum" = alloca i32
  store i32 0, i32* %"sum"
  %"n" = alloca i32
  store i32 50, i32* %"n"
  %"x" = alloca i32
  store i32 5, i32* %"x"
  %"y" = alloca i32
  store i32 7, i32* %"y"
  %"i" = alloca i32
  store i32 0, i32* %"i"
  br label %"while_test"
while_test:
  br i32 1, label %"while_body", label %"while_exit"
while_body:
  store i32 0, i32* %"sum"
  store i32 1, i32* %"i"
  %"sum.1" = load i32, i32* %"sum"
  %"i.1" = load i32, i32* %"i"
  %"mul" = mul i32 %"i.1", 360
  %"add" = add i32 %"sum.1", %"mul"
  store i32 %"add", i32* %"sum"
  %"i.2" = load i32, i32* %"i"
  %"add.1" = add i32 %"i.2", 1
  store i32 %"add.1", i32* %"i"
  br label %"while_test"
while_exit:
  ret i32 0
}
