; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  store i32 0, i32* %"a"
  %"b" = alloca i32
  store i32 0, i32* %"b"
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
  store i32 %"add", i32* %"a"
  %"i.3" = load i32, i32* %"i"
  %"add.1" = add i32 0, %"i.3"
  store i32 %"add.1", i32* %"b"
  %"i.4" = load i32, i32* %"i"
  %"add.2" = add i32 %"i.4", 1
  store i32 %"add.2", i32* %"i"
  %"a.1" = load i32, i32* %"a"
  %"i.5" = load i32, i32* %"i"
  %"add.3" = add i32 %"a.1", %"i.5"
  store i32 %"add.3", i32* %"a"
  %"b.1" = load i32, i32* %"b"
  %"i.6" = load i32, i32* %"i"
  %"add.4" = add i32 %"b.1", %"i.6"
  store i32 %"add.4", i32* %"b"
  %"i.7" = load i32, i32* %"i"
  %"add.5" = add i32 %"i.7", 1
  store i32 %"add.5", i32* %"i"
  br label %"while_test"
while_exit:
  store i32 0, i32* %"i"
  ret i32 0
}
