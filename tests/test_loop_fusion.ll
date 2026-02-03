; ModuleID = "sysy_module"
target triple = "x86_64-linux-gnu"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  br label %"while_cond"
while_cond:
  %"a.phi" = phi  i32 [0, %"entry"], [%"a.2", %"while_body"]
  %"i.phi" = phi  i32 [0, %"entry"], [%"i.2", %"while_body"]
  %"lt" = icmp slt i32 %"i.phi", 10
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"a.2" = add i32 %"a.phi", %"i.phi"
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
while_exit:
  %"a.final" = phi  i32 [%"a.phi", %"while_cond"]
  %"i.final" = phi  i32 [%"i.phi", %"while_cond"]
  br label %"while_cond.1"
while_cond.1:
  %"b.phi" = phi  i32 [0, %"while_exit"], [%"b.2", %"while_body.1"]
  %"i.phi.1" = phi  i32 [0, %"while_exit"], [%"i.5", %"while_body.1"]
  %"lt.1" = icmp slt i32 %"i.phi.1", 10
  br i1 %"lt.1", label %"while_body.1", label %"while_exit.1"
while_body.1:
  %"b.2" = add i32 %"b.phi", %"i.phi.1"e
  %"i.5" = add i32 %"i.phi.1", 1
  br label %"while_cond.1"
while_exit.1:
  %"b.final" = phi  i32 [%"b.phi", %"while_cond.1"]
  %"i.final.1" = phi  i32 [%"i.phi.1", %"while_cond.1"]
  %"add.8" = add i32 %"a.final", %"b.final"
  ret i32 %"add.8"
}
