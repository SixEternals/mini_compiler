; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"test_constants"(i32 %"x")
{
entry:
  %"c.0" = add i32 7, 2
  %"e.0" = add i32 %"x", 7
  %"f.0" = mul i32 %"e.0", 2
  ret i32 %"f.0"
}

define i32 @"main"()
{
entry:
  %"constants_result.0" = call i32 @"test_constants"(i32 5)
  ret i32 %"constants_result.0"
}
