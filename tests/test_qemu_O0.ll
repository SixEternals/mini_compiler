; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  store i32 1, i32* %"a"
  %"b" = alloca i32
  store i32 2, i32* %"b"
  %"c" = alloca i32
  %"a.1" = load i32, i32* %"a"
  %"b.1" = load i32, i32* %"b"
  %"add" = add i32 %"a.1", %"b.1"
  store i32 %"add", i32* %"c"
  %"c.1" = load i32, i32* %"c"
  ret i32 %"c.1"
}
