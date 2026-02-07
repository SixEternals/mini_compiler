; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"str_ptr" = getelementptr [15 x i8], [15 x i8]* @"str_const_139994258211232", i32 0, i32 0
  %"call_printf" = call i32 (i8*, ...) @"printf"(i8* %"str_ptr")
  %"str_ptr.1" = getelementptr [16 x i8], [16 x i8]* @"str_const_139994407796112", i32 0, i32 0
  %"call_printf.1" = call i32 (i8*, ...) @"printf"(i8* %"str_ptr.1", i32 10, i32 20)
  %"str_ptr.2" = getelementptr [12 x i8], [12 x i8]* @"str_const_139994258227600", i32 0, i32 0
  %"call_printf.2" = call i32 (i8*, ...) @"printf"(i8* %"str_ptr.2", i32 30)
  ret i32 0
}

@"str_const_139994258211232" = internal unnamed_addr global [15 x i8] [i8 72, i8 101, i8 108, i8 108, i8 111, i8 44, i8 32, i8 87, i8 111, i8 114, i8 108, i8 100, i8 33, i8 10, i8 0]
@"str_const_139994407796112" = internal unnamed_addr global [16 x i8] [i8 97, i8 32, i8 61, i8 32, i8 37, i8 100, i8 44, i8 32, i8 98, i8 32, i8 61, i8 32, i8 37, i8 100, i8 10, i8 0]
@"str_const_139994258227600" = internal unnamed_addr global [12 x i8] [i8 97, i8 32, i8 43, i8 32, i8 98, i8 32, i8 61, i8 32, i8 37, i8 100, i8 10, i8 0]