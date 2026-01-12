; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"add"(i32 %"a", i32 %"b")
{
entry:
  %"c" = alloca i32
  %"add" = add i32 %"a", %"b"
  store i32 %"add", i32* %"c"
  %"c.1" = load i32, i32* %"c"
  ret i32 %"c.1"
}

define i32 @"main"()
{
entry:
  %"x" = alloca i32
  store i32 5, i32* %"x"
  %"y" = alloca i32
  store i32 10, i32* %"y"
  %"z" = alloca i32
  %"x.1" = load i32, i32* %"x"
  %"y.1" = load i32, i32* %"y"
  %"call_add" = call i32 @"add"(i32 %"x.1", i32 %"y.1")
  store i32 %"call_add", i32* %"z"
  %"z.1" = load i32, i32* %"z"
  ret i32 %"z.1"
}
