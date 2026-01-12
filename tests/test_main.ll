; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"add"(i32 %"a", i32 %"b")
{
entry:
  %"c.0" = add i32 %"a", %"b"
  ret i32 %"c.0"
}

define i32 @"main"()
{
entry:
  %"d.0" = call i32 @"add"(i32 10, i32 20)
  ret i32 0
}
