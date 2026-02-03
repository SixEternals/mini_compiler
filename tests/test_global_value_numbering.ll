; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"e.0" = mul i32 3, 2
  %"f.0" = mul i32 3, 2
  %"g.0" = add i32 %"e.0", %"f.0"
  %"mul.2" = mul i32 3, 2
  %"mul.3" = mul i32 3, 2
  %"h.0" = add i32 %"mul.2", %"mul.3"
  %"add.2" = add i32 %"g.0", %"h.0"
  ret i32 %"add.2"
}
