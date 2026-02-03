; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"n" = alloca i32
  store i32 5, i32* %"n"
  %"i" = alloca i32
  store i32 0, i32* %"i"
  %"sum" = alloca i32
  store i32 0, i32* %"sum"
  %"x" = alloca i32
  store i32 1, i32* %"x"
  br label %"while_test"
while_test:
  %"i.1" = load i32, i32* %"i"
  %"n.1" = load i32, i32* %"n"
  %"lt" = icmp slt i32 %"i.1", %"n.1"
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"i.2" = load i32, i32* %"i"
  %"mod" = srem i32 %"i.2", 2
  %"eq" = icmp eq i32 %"mod", 0
  br i1 %"eq", label %"then", label %"else"
while_exit:
  %"sum.3" = load i32, i32* %"sum"
  ret i32 %"sum.3"
then:
  %"sum.1" = load i32, i32* %"sum"
  %"i.3" = load i32, i32* %"i"
  %"add" = add i32 %"sum.1", %"i.3"
  store i32 %"add", i32* %"sum"
  br label %"if_cont"
else:
  %"sum.2" = load i32, i32* %"sum"
  %"x.1" = load i32, i32* %"x"
  %"add.1" = add i32 %"sum.2", %"x.1"
  store i32 %"add.1", i32* %"sum"
  br label %"if_cont"
if_cont:
  %"x.2" = load i32, i32* %"x"
  %"add.2" = add i32 %"x.2", 1
  store i32 %"add.2", i32* %"x"
  %"i.4" = load i32, i32* %"i"
  %"add.3" = add i32 %"i.4", 1
  store i32 %"add.3", i32* %"i"
  br label %"while_test"
}
