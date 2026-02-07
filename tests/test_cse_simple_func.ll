; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"foo"(i32 %"a", i32 %"b")
{
entry:
  %"_temp0.0" = add i32 %"a", %"b"
  %"x.0" = mul i32 %"_temp0.0", %"_temp0.0"
  %"y.0" = sub i32 %"_temp0.0", 1
  %"z.0" = mul i32 2, %"_temp0.0"
  %"add.1" = add i32 %"x.0", %"y.0"
  %"add.2" = add i32 %"add.1", %"z.0"
  ret i32 %"add.2"
}

define i32 @"main"()
{
entry:
  %"result.0" = call i32 @"foo"(i32 5, i32 10)
  ret i32 %"result.0"
}
