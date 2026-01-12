; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br i32 1, label %"then", label %"else"
then:
  br label %"if_cont"
else:
  br label %"if_cont"
if_cont:
  %"result.2" = phi  i32 [30, %"then"], [0, %"else"]
  ret i32 200
}
