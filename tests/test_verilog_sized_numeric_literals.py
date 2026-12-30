import unittest
from io import StringIO
from hdlConvertorAst.hdlAst import HdlValueInt, HdlOp, HdlOpType
from hdlConvertorAst.to.verilog.expr import ToVerilog2005Expr


def render(value):
    out = StringIO()
    ToVerilog2005Expr(out).visit_iHdlExpr(value)
    return out.getvalue()


class TestSizedNumericLiterals(unittest.TestCase):
    def test_numeric_value_radix(self):
        for base, expected in [(2,"8'b1010"), (8,"8'O12"),
                               (10,"8'd10"), (16,"8'ha"), (None,"8'ha")]:
            with self.subTest(base=base):
                self.assertEqual(render(HdlValueInt(10,8,base)), expected)

    def test_negative_sized_literally_valid(self):
        for base, expected in [(2,"(-8'b1010)"), (8,"(-8'O12)"),
                               (10,"(-8'd10)"), (16,"(-8'ha)"), (None,"(-8'ha)")]:
            with self.subTest(base=base):
                value = HdlValueInt(-10,8,base)
                self.assertEqual(render(value), expected)
                self.assertEqual(render(HdlOp(HdlOpType.MINUS_UNARY,[value])), "-"+expected)

    def test_string_bit_patterns_unmodified(self):
        for val,base,expected in [('10',2,"8'b10"), ('07',8,"8'O07"),
                                  ('12',10,"8'd12"), ('Fz',16,"8'hFz")]:
            with self.subTest(val=val,base=base):
                self.assertEqual(render(HdlValueInt(val,8,base)),expected)

    def test_unsized_numeric_value_unmodified(self):
        self.assertEqual(render(HdlValueInt(42,None,None)),'42')


if __name__ == '__main__':
    unittest.main()
