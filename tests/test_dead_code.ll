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
  br i32 1, label %"then", label %"else"
then:
  %"d" = alloca i32
  store i32 40, i32* %"d"
  store i32 40, i32* %"b"
  br label %"if_cont"
else:
  br label %"if_cont"
if_cont:
  ret i32 30
}
