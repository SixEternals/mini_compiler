; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"a" = alloca i32
  store i32 1, i32* %"a"
  %"b" = alloca i32
  store i32 2, i32* %"b"
  %"c" = alloca i32
  %"a.1" = load i32, i32* %"a"
  %"b.1" = load i32, i32* %"b"
  %"add" = add i32 %"a.1", %"b.1"
  store i32 %"add", i32* %"c"
  %".5" = getelementptr [11 x i8], [11 x i8]* @"str_139858703811648", i32 0, i32 0
  %"c.1" = load i32, i32* %"c"
  %"call_print" = call i32 (i8*, ...) @"printf"(i8* %".5", i32 %"c.1")
  ret i32 0
}

@"str_139858703811648" = internal global [11 x i8] c"Result: %d\00"