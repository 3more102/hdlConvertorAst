import unittest

from hdlConvertorAst.hdlAst import HdlTypeBitsDef, HdlValueInt


class BitVectorWidthTC(unittest.TestCase):
    def test_inclusive_bounds(self):
        for high, low, width in [(0, 0, 1), (7, 0, 8), (0, 7, 8),
                                 (5, 3, 3), (3, 5, 3), (-2, -5, 4),
                                 (-3, 4, 8), (9, 9, 1)]:
            with self.subTest(high=high, low=low):
                self.assertEqual(HdlTypeBitsDef(high, low).width(), width)

    def test_ast_integer_bounds(self):
        for high, low in [(7, 0), (0, 7), (2, -3), (4, 4)]:
            for wrap_h, wrap_l in [(True, True), (True, False), (False, True)]:
                with self.subTest(high=high, low=low, wrap_h=wrap_h, wrap_l=wrap_l):
                    h = HdlValueInt(high, None, None) if wrap_h else high
                    l = HdlValueInt(low, None, None) if wrap_l else low
                    self.assertEqual(HdlTypeBitsDef(h, l).width(), abs(high-low)+1)
