; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"test_constants"(i32 %"x")
{
entry:
  %"a" = alloca i32
  %"mul" = mul i32 2, 3
  %"add" = add i32 1, %"mul"
  store i32 %"add", i32* %"a"
  %"b" = alloca i32
  %"sub" = sub i32 5, 1
  %"div" = sdiv i32 %"sub", 2
  store i32 %"div", i32* %"b"
  %"c" = alloca i32
  %"a.1" = load i32, i32* %"a"
  %"b.1" = load i32, i32* %"b"
  %"add.1" = add i32 %"a.1", %"b.1"
  store i32 %"add.1", i32* %"c"
  %"d" = alloca i32
  %"c.1" = load i32, i32* %"c"
  %"mul.1" = mul i32 %"c.1", 2
  store i32 %"mul.1", i32* %"d"
  %"e" = alloca i32
  %"a.2" = load i32, i32* %"a"
  %"add.2" = add i32 %"x", %"a.2"
  store i32 %"add.2", i32* %"e"
  %"f" = alloca i32
  %"e.1" = load i32, i32* %"e"
  %"b.2" = load i32, i32* %"b"
  %"mul.2" = mul i32 %"e.1", %"b.2"
  store i32 %"mul.2", i32* %"f"
  %"f.1" = load i32, i32* %"f"
  ret i32 %"f.1"
}

define i32 @"main"()
{
entry:
  %"constants_result" = alloca i32
  %"call_test_constants" = call i32 @"test_constants"(i32 5)
  store i32 %"call_test_constants", i32* %"constants_result"
  %"constants_result.1" = load i32, i32* %"constants_result"
  ret i32 %"constants_result.1"
}
