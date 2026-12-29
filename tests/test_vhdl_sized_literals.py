import unittest
from io import StringIO

from hdlConvertorAst.hdlAst import HdlValueInt
from hdlConvertorAst.to.vhdl.vhdl2008 import ToVhdl2008


class SizedLiteralTest(unittest.TestCase):
    @staticmethod
    def render(value, width):
        result = StringIO()
        ToVhdl2008(result).visit_HdlValueInt(HdlValueInt(value, width, None))
        return result.getvalue()

    def test_hexadecimal_zero_padding(self):
        for value, width, expected in (
                (0, 8, 'X"00"'), (1, 8, 'X"01"'),
                (0x2A, 8, 'X"2a"'), (1, 16, 'X"0001"'),
                (0x1234, 16, 'X"1234"'), (1, 24, 'X"000001"'),
                (0x9a, 32, 'X"0000009a"')):
            with self.subTest(width=width, value=value):
                self.assertEqual(self.render(value, width), expected)

    def test_unchanged_binary_literals(self):
        self.assertEqual(self.render(1, 4), '"0001"')
        self.assertEqual(self.render(1, 7), '"0000001"')
        self.assertEqual(self.render(0xa, 12), '"000000001010"')
