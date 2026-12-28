import unittest
from io import StringIO

from hdlConvertorAst.hdlAst import HdlOp, HdlOpType, HdlValueId
from hdlConvertorAst.to.verilog.expr import ToVerilog2005Expr


class VerilogPrecedenceTC(unittest.TestCase):
    def render(self, expr):
        stream = StringIO()
        ToVerilog2005Expr(stream).visit_iHdlExpr(expr)
        return stream.getvalue()

    def test_xnor_or_left_operand(self):
        a, b, c = map(HdlValueId, ("a", "b", "c"))
        expr = HdlOp(HdlOpType.XNOR, [HdlOp(HdlOpType.OR, [a, b]), c])
        self.assertEqual(self.render(expr), "(a | b) ~^ c")

    def test_xnor_or_right_operand(self):
        a, b, c = map(HdlValueId, ("a", "b", "c"))
        expr = HdlOp(HdlOpType.XNOR, [a, HdlOp(HdlOpType.OR, [b, c])])
        self.assertEqual(self.render(expr), "a ~^ (b | c)")

    def test_or_xnor_right_operand(self):
        a, b, c = map(HdlValueId, ("a", "b", "c"))
        expr = HdlOp(HdlOpType.OR, [a, HdlOp(HdlOpType.XNOR, [b, c])])
        self.assertEqual(self.render(expr), "a | b ~^ c")

    def test_xor_xnor_left_operand(self):
        a, b, c = map(HdlValueId, ("a", "b", "c"))
        expr = HdlOp(HdlOpType.XOR, [HdlOp(HdlOpType.XNOR, [a, b]), c])
        self.assertEqual(self.render(expr), "a ~^ b ^ c")

    def test_xor_or_control(self):
        a, b, c = map(HdlValueId, ("a", "b", "c"))
        expr = HdlOp(HdlOpType.XOR, [HdlOp(HdlOpType.OR, [a, b]), c])
        self.assertEqual(self.render(expr), "(a | b) ^ c")

    def test_xnor_and_control(self):
        a, b, c = map(HdlValueId, ("a", "b", "c"))
        expr = HdlOp(HdlOpType.XNOR, [HdlOp(HdlOpType.AND, [a, b]), c])
        self.assertEqual(self.render(expr), "a & b ~^ c")
