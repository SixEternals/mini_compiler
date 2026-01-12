; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  store i32 7, i32* %"a"
  %"b" = alloca i32
  store i32 5, i32* %"b"
  %"c" = alloca i32
  store i32 15, i32* %"c"
  %"d" = alloca i32
  %"a.1" = load i32, i32* %"a"
  %"c.1" = load i32, i32* %"c"
  %"add" = add i32 %"a.1", %"c.1"
  store i32 %"add", i32* %"d"
  %"d.1" = load i32, i32* %"d"
  ret i32 %"d.1"
}
