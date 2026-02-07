; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %".2" = getelementptr [14 x i8], [14 x i8]* @"str_140478700862976", i32 0, i32 0
  %"call_print" = call i32 (i8*, ...) @"printf"(i8* %".2")
  ret i32 0
}

@"str_140478700862976" = internal global [14 x i8] c"Hello, World!\00"