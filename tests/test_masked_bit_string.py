import unittest

from hdlConvertorAst.to.hdlUtils import bit_string


class MaskedBitStringTC(unittest.TestCase):
    def test_partially_valid_hex(self):
        for value, width, mask, expected in (
            (0xab, 8, 0xf0, "ax"),
            (0xab, 8, 0x0f, "xb"),
            (0xf6a, 12, 0xf0f, "fxa"),
            (-1, 8, 0xf0, "fx"),
            (0x80, 8, 0xf0, "8x"),
        ):
            with self.subTest(value=value, width=width, mask=mask):
                literal = bit_string(value, width, mask)
                self.assertEqual((literal.val, literal.bits, literal.base),
                                 (expected, width, 16))

    def test_controls(self):
        cases = (
            (0xab, 8, 0xff, ("ab", 8, 16)),
            (0xab, 8, 0, ("xx", 8, 16)),
            (0xab, 8, 0x3c, ("xx1010xx", 8, 2)),
            (5, 3, 0b110, ("10x", 3, 2)),
        )
        for value, width, mask, expected in cases:
            with self.subTest(value=value, mask=mask):
                literal = bit_string(value, width, mask)
                self.assertEqual((literal.val, literal.bits, literal.base),
                                 expected)
