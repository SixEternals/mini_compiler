; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br label %"while_cond"
while_cond:
  %"i.phi" = phi  i32 [0, %"entry"], [%"i.2", %"while_body"]
  %"sum.phi" = phi  i32 [0, %"entry"], [%"sum.6", %"while_body"]
  %"x.phi" = phi  i32 [1, %"entry"], [%"x.2", %"while_body"]
  %"lt" = icmp slt i32 %"i.phi", 5
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"mod.1" = srem i32 %"i.phi", 2
  %"eq.1" = icmp eq i32 %"mod.1", 0
  br i1 %"eq.1", label %"then.1", label %"else.1"
while_exit:
  ret i32 %"sum.phi"
then:
  %"sum.1" = add i32 0, 0
  br label %"if_cont"
else:
  %"sum.2" = add i32 0, 1
  br label %"if_cont"
if_cont:
  %"sum.3" = phi  i32 [%"sum.1", %"then"], [%"sum.2", %"else"]
  %"x.1" = add i32 1, 1
  %"i.1" = add i32 0, 1
then.1:
  %"sum.4" = add i32 %"sum.phi", %"i.phi"
  br label %"if_cont.1"
else.1:
  %"sum.5" = add i32 %"sum.phi", %"x.phi"
  br label %"if_cont.1"
if_cont.1:
  %"sum.6" = phi  i32 [%"sum.4", %"then.1"], [%"sum.5", %"else.1"]
  %"x.2" = add i32 %"x.phi", 1
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
}
