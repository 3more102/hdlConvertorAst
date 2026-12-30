import unittest
from io import StringIO

from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


class VerilogStringTC(unittest.TestCase):
    def test_string_values(self):
        cases = [
            ("plain", '"plain"'),
            ("", '""'),
            ('a"b', r'"a\"b"'),
            (r"a\b", r'"a\\b"'),
            ("a\nb", r'"a\nb"'),
            ("a\tb", r'"a\tb"'),
            ("a\rb", r'"a\015b"'),
            ("\x00" + "7", r'"\0007"'),
            ("\x7f", r'"\177"'),
            ("a\\\n\"b", r'"a\\\n\"b"'),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                out = StringIO()
                ToVerilog2005(out).visit_iHdlExpr(value)
                self.assertEqual(out.getvalue(), expected)
