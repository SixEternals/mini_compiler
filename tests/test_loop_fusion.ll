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
  %"n" = alloca i32
  store i32 10, i32* %"n"
  %"i" = alloca i32
  store i32 0, i32* %"i"
  store i32 0, i32* %"a"
  store i32 1, i32* %"i"
  br label %"while_test"
while_test:
  br i32 1, label %"while_body", label %"while_exit"
while_body:
  br label %"while_test"
while_exit:
  store i32 0, i32* %"i"
  store i32 0, i32* %"b"
  store i32 1, i32* %"i"
  br label %"while_test.1"
while_test.1:
  br i32 1, label %"while_body.1", label %"while_exit.1"
while_body.1:
  br label %"while_test.1"
while_exit.1:
  ret i32 0
}
