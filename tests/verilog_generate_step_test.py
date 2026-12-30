import unittest
from io import StringIO
from hdlConvertorAst.hdlAst import (HdlStmFor,HdlStmAssign,HdlStmBlock,
    HdlValueId,HdlValueInt,HdlOp,HdlOpType)
from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


def build_for(n=4,step=1,generate=True):
    def integer(v):
        return HdlValueInt(v,None,None)
    def assign(dst,src):
        a=HdlStmAssign(src,HdlValueId(dst));a.is_blocking=True
        return a
    f=HdlStmFor()
    f.in_preproc=generate
    f.init=assign('i',integer(0))
    f.cond=HdlOp(HdlOpType.LT,[HdlValueId('i'),integer(n)])
    f.step=assign('i',HdlOp(HdlOpType.ADD,[HdlValueId('i'),integer(step)]))
    b=HdlStmBlock()
    b.labels=['cells']
    b.body=[assign('y',HdlValueId('a'))]
    f.body=b
    out=StringIO()
    ser=ToVerilog2005(out)
    if not generate:
        top=HdlStmBlock();top.body=[f];f=top
    ser.visit_iHdlStatement(f)
    return out.getvalue()


class VerilogGenerateStepTC(unittest.TestCase):
    def test_genvar_assignment(self):
        text=build_for()
        self.assertIn('generate for (i = 0; i < 4; i = i + 1)',text)
        self.assertIn('assign y = a;',text)
    def test_procedural_unchanged(self):
        text=build_for(generate=False)
        self.assertIn('for (i = 0; i < 4; i = i + 1)',text)
        self.assertIn('y = a;',text)
        self.assertNotIn('assign',text)
