from io import StringIO
import unittest

from hdlConvertorAst.hdlAst import (
    HdlOp, HdlOpType, HdlStmAssign, HdlStmBlock, HdlStmProcess, HdlStmWait,
    HdlValueId, HdlValueInt)
from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


def render(stm):
    buf = StringIO()
    serializer = ToVerilog2005(buf)
    if serializer.visit_iHdlStatement(stm):
        buf.write(";")
    return buf.getvalue()


class VerilogDelayTC(unittest.TestCase):

    def test_compound_delays(self):
        delay = HdlOp(HdlOpType.ADD, [HdlValueId("a"), HdlValueId("b")])
        wait = HdlStmWait()
        wait.val = [delay]
        assignment = HdlStmAssign(HdlValueId("d"), HdlValueId("q"), time_delay=delay)
        assignment.is_blocking = True

        initial = HdlStmProcess()
        initial.body = HdlStmBlock()
        initial.body.body = [assignment, wait, HdlStmWait()]

        periodic = HdlStmProcess()
        periodic.body = HdlStmBlock()
        periodic.body.body = [wait, HdlStmAssign(HdlValueId("d"), HdlValueId("q"))]

        self.assertEqual(render(wait), "#(a + b);")
        self.assertTrue(render(initial).startswith("initial begin"))
        self.assertIn("q = #(a + b) d;", render(initial))
        self.assertIn("#(a + b);", render(initial))
        self.assertIn("always #(a + b)", render(periodic))

    def test_continuous_and_simple_delays(self):
        q, d = HdlValueId("q"), HdlValueId("d")
        cases = [
            (HdlValueInt(7, None, None), "#7"),
            (HdlValueId("a"), "#a"),
            (HdlOp(HdlOpType.MUL, [HdlValueId("a"), HdlValueId("b")]), "#(a * b)"),
        ]
        for delay, text in cases:
            with self.subTest(delay=text):
                wait = HdlStmWait()
                wait.val = [delay]
                self.assertEqual(render(wait), text + ";")
                self.assertEqual(render(HdlStmAssign(d, q, time_delay=delay)),
                                 "assign " + text + " q = d;")
        self.assertEqual(render(HdlStmAssign(d, q)), "assign q = d;")
