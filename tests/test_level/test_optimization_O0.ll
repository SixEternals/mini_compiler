; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"test_optimizations"(i32 %"a", i32 %"b", i32 %"c")
{
entry:
  %"x" = alloca i32
  %"add" = add i32 %"a", %"b"
  store i32 %"add", i32* %"x"
  %"y" = alloca i32
  %"add.1" = add i32 %"a", %"b"
  store i32 %"add.1", i32* %"y"
  %"z" = alloca i32
  %"x.1" = load i32, i32* %"x"
  %"y.1" = load i32, i32* %"y"
  %"add.2" = add i32 %"x.1", %"y.1"
  store i32 %"add.2", i32* %"z"
  %"const_val" = alloca i32
  %"mul" = mul i32 2, 3
  %"add.3" = add i32 1, %"mul"
  store i32 %"add.3", i32* %"const_val"
  %"dead_var" = alloca i32
  store i32 42, i32* %"dead_var"
  %"cond_bool" = icmp ne i32 0, 0
  br i1 %"cond_bool", label %"then", label %"else"
then:
  store i32 100, i32* %"dead_var"
  br label %"if_cont"
else:
  br label %"if_cont"
if_cont:
  %"gvn1" = alloca i32
  %"mul.1" = mul i32 %"a", %"b"
  %"add.4" = add i32 %"mul.1", %"c"
  store i32 %"add.4", i32* %"gvn1"
  %"gvn2" = alloca i32
  %"mul.2" = mul i32 %"a", %"b"
  %"add.5" = add i32 %"c", %"mul.2"
  store i32 %"add.5", i32* %"gvn2"
  %"z.1" = load i32, i32* %"z"
  %"const_val.1" = load i32, i32* %"const_val"
  %"add.6" = add i32 %"z.1", %"const_val.1"
  %"gvn1.1" = load i32, i32* %"gvn1"
  %"add.7" = add i32 %"add.6", %"gvn1.1"
  %"gvn2.1" = load i32, i32* %"gvn2"
  %"add.8" = add i32 %"add.7", %"gvn2.1"
  ret i32 %"add.8"
}

define i32 @"main"()
{
entry:
  %"call_test_optimizations" = call i32 @"test_optimizations"(i32 5, i32 10, i32 15)
  ret i32 %"call_test_optimizations"
}
