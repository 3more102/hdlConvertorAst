"""Regression tests for binary op lowering in Verilog expressions."""
import io
import unittest

from hdlConvertorAst.hdlAst import HdlValueId, HdlOp, HdlOpType
from hdlConvertorAst.to.verilog.expr import ToVerilog2005Expr


def emit(expr):
    out = io.StringIO()
    ToVerilog2005Expr(out).visit_iHdlExpr(expr)
    return out.getvalue()


class VerilogBinaryNandNorTC(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c = map(HdlValueId, ("a", "b", "c"))

    def test_binary_nand_nor(self):
        for op, ref in ((HdlOpType.NAND, "~(a & b)"),
                        (HdlOpType.NOR, "~(a | b)")):
            with self.subTest(op=op):
                self.assertEqual(emit(HdlOp(op, [self.a, self.b])), ref)

    def test_nand_nor_nested_operands(self):
        lhs = HdlOp(HdlOpType.OR, [self.a, self.b])
        rhs = HdlOp(HdlOpType.NAND, [lhs, self.c])
        self.assertEqual(emit(rhs), "~((a | b) & c)")
        lhs = HdlOp(HdlOpType.NOR, [self.a, self.b])
        rhs = HdlOp(HdlOpType.XOR, [lhs, self.c])
        self.assertEqual(emit(rhs), "~(a | b) ^ c")
        rhs = HdlOp(HdlOpType.NEG, [lhs])
        self.assertEqual(emit(rhs), "~(~(a | b))")

    def test_unary_reductions_remain_distinct(self):
        self.assertEqual(emit(HdlOp(HdlOpType.NAND_UNARY, [self.a])), "~&a")
        self.assertEqual(emit(HdlOp(HdlOpType.NOR_UNARY, [self.a])), "~|a")
