; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  %"mul" = mul i32 2, 3
  %"add" = add i32 1, %"mul"
  store i32 %"add", i32* %"a"
  %"b" = alloca i32
  store i32 5, i32* %"b"
  %"c" = alloca i32
  %"b.1" = load i32, i32* %"b"
  %"add.1" = add i32 %"b.1", 10
  store i32 %"add.1", i32* %"c"
  %"d" = alloca i32
  %"a.1" = load i32, i32* %"a"
  %"c.1" = load i32, i32* %"c"
  %"add.2" = add i32 %"a.1", %"c.1"
  store i32 %"add.2", i32* %"d"
  %"gt" = icmp sgt i32 2, 3
  br i1 %"gt", label %"then", label %"else"
then:
  %"e" = alloca i32
  store i32 100, i32* %"e"
  %"e.1" = load i32, i32* %"e"
  store i32 %"e.1", i32* %"d"
  br label %"if_cont"
else:
  br label %"if_cont"
if_cont:
  %"d.1" = load i32, i32* %"d"
  ret i32 %"d.1"
}
