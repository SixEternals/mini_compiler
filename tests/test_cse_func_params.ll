; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"add"(i32 %"a", i32 %"b")
{
entry:
  %"y.0" = add i32 %"a", %"b"
  %"z.0" = add i32 %"y.0", %"y.0"
  ret i32 %"z.0"
}

define i32 @"main"()
{
entry:
  %"call_add" = call i32 @"add"(i32 5, i32 10)
  ret i32 %"call_add"
}
