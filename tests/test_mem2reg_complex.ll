; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br label %"while_cond"
while_cond:
  %"result.0" = phi  i32 [0, %"entry"], [%"sum.2", %"while_body"]
  %"i.phi" = phi  i32 [0, %"entry"], [%"i.2", %"while_body"]
  %"lt" = icmp slt i32 %"i.phi", 10
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"sum.2" = add i32 %"result.0", %"i.phi"
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
while_exit:
  %"gt" = icmp sgt i32 %"result.0", 50
  br i1 %"gt", label %"then", label %"else"
then:
  br label %"if_cont"
else:
  br label %"if_cont"
if_cont:
  %"result.2" = phi  i32 [100, %"then"], [%"result.0", %"else"]
  ret i32 %"result.2"
}
