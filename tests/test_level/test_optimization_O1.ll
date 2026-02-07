; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"test_optimizations"(i32 %"a", i32 %"b", i32 %"c")
{
entry:
  %"y.0" = add i32 %"a", %"b"
  %"_temp1.0" = mul i32 %"a", %"b"
  %"z.0" = add i32 %"y.0", %"y.0"
  %"gvn1.0" = add i32 %"_temp1.0", %"c"
  %"gvn2.0" = add i32 %"c", %"_temp1.0"
  %"add.4" = add i32 %"z.0", 7
  %"add.5" = add i32 %"add.4", %"gvn1.0"
  %"add.6" = add i32 %"add.5", %"gvn2.0"
  ret i32 %"add.6"
}

define i32 @"main"()
{
entry:
  %"call_test_optimizations" = call i32 @"test_optimizations"(i32 5, i32 10, i32 15)
  ret i32 %"call_test_optimizations"
}
