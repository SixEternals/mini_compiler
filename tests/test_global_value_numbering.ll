; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  store i32 3, i32* %"a"
  %"b" = alloca i32
  store i32 3, i32* %"b"
  %"c" = alloca i32
  %"add" = add i32 3, 3
  store i32 %"add", i32* %"c"
  %"d" = alloca i32
  store i32 6, i32* %"d"
  %"e" = alloca i32
  %"mul" = mul i32 3, 2
  store i32 %"mul", i32* %"e"
  %"f" = alloca i32
  store i32 6, i32* %"f"
  %"g" = alloca i32
  %"add.1" = add i32 6, 6
  store i32 %"add.1", i32* %"g"
  %"h" = alloca i32
  store i32 12, i32* %"h"
  %"add.2" = add i32 12, 12
  ret i32 %"add.2"
}
