from io import StringIO
import unittest
from hdlConvertorAst.hdlAst import (
    HdlStmAssign, HdlStmBlock, HdlStmFor, HdlStmIf,
    HdlStmRepeat, HdlStmWhile, HdlValueId,
)
from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


def assignment(name):
    stm = HdlStmAssign(HdlValueId(name), HdlValueId("y"))
    stm.is_blocking = True
    return stm


def conditional(name, yes, no=None):
    stm = HdlStmIf()
    stm.cond = HdlValueId(name)
    stm.if_true, stm.if_false = yes, no
    return stm


def block(*body):
    stm = HdlStmBlock()
    stm.body = list(body)
    return stm


def render(stm):
    out = StringIO()
    visitor = ToVerilog2005(out)
    visitor.visit_iHdlStatement(block(stm))
    return " ".join(out.getvalue().split())


class VerilogDanglingElseTC(unittest.TestCase):
    def test_nested_ifs_and_loops(self):
        inner = conditional("b", assignment("x"))
        for name, body in [
            ("direct", inner),
            ("single_block", block(inner)),
            ("last_else", conditional("c", assignment("z"), inner)),
            ("repeat", self.loop(HdlStmRepeat, inner)),
            ("while", self.loop(HdlStmWhile, inner)),
            ("for", self.loop(HdlStmFor, block(inner))),
        ]:
            with self.subTest(name=name):
                outer = conditional("a", body, assignment("w"))
                self.assertIn("if (a) begin ", render(outer))
                self.assertIn("end else y = w;", render(outer))

    def test_elif_branches(self):
        outer = conditional("a", conditional("b", assignment("x")),
                            assignment("w"))
        outer.elifs = [("c", conditional("d", assignment("z")))]
        outer.elifs[0] = (HdlValueId("c"), outer.elifs[0][1])
        text = render(outer)
        self.assertIn("if (a) begin ", text)
        self.assertIn("end else if (c) begin ", text)
        self.assertIn("end else y = w;", text)

    def test_closed_statements_remain_unwrapped(self):
        inner = conditional("b", assignment("x"), assignment("z"))
        text = render(conditional("a", inner, assignment("w")))
        self.assertIn("if (a) if (b)", text)
        text = render(conditional("a", self.loop(HdlStmWhile, block(
            conditional("b", assignment("x")))), assignment("w")))
        self.assertIn("if (a) while (c) begin", text)

    def test_generate_if(self):
        outer = conditional("a", conditional("b", assignment("x")),
                            assignment("w"))
        outer.in_preproc = True
        out = StringIO()
        ToVerilog2005(out).visit_iHdlStatement(outer)
        text = " ".join(out.getvalue().split())
        self.assertIn("generate if (a) begin if (b)", text)
        self.assertIn("end else assign y = w; endgenerate", text)

    @staticmethod
    def loop(cls, body):
        stm = cls()
        stm.body = body
        if cls is HdlStmRepeat:
            stm.n = HdlValueId("c")
        else:
            stm.cond = HdlValueId("c")
            if cls is HdlStmFor:
                stm.init = assignment("z")
                stm.step = assignment("x")
        return stm
