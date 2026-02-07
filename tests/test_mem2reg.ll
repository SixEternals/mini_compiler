; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br label %"while_cond"
while_cond:
  %"sum.phi" = phi  i32 [0, %"entry"], [%"sum.2", %"while_body"]
  %"i.phi" = phi  i32 [0, %"entry"], [%"i.2", %"while_body"]
  %"lt" = icmp slt i32 %"i.phi", 10
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"sum.2" = add i32 %"sum.phi", %"i.phi"
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
while_exit:
  %"sum.final" = phi  i32 [%"sum.phi", %"while_cond"]
  %"i.final" = phi  i32 [%"i.phi", %"while_cond"]
  ret i32 %"sum.final"
}
