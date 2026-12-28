"""Regression tests for bit-order comparisons and hashable bounds."""

import unittest

from hdlConvertorAst.hdlAst import HdlOp, HdlOpType, HdlTypeBitsDef, HdlValueId, HdlValueInt


def make_bits(msb, lsb=0, signed=False, bigendian=False):
    bits = HdlTypeBitsDef(msb, lsb, signed)
    bits.bit_order_bigendian = bigendian
    return bits


class HdlTypeBitsDefTC(unittest.TestCase):
    def test_equal_ranges_can_be_used_as_keys(self):
        for msb, lsb in [(7, 0), (0, 7), (0, 0), (15, 8)]:
            for signed in (None, False, True):
                for bigendian in (False, True):
                    a = make_bits(msb, lsb, signed, bigendian)
                    b = make_bits(msb, lsb, signed, bigendian)
                    self.assertTrue(a == b)
                    self.assertEqual(hash(a), hash(b))
                    self.assertEqual({a: "value"}[b], "value")
                    self.assertEqual(len({a, b}), 1)

    def test_distinct_ranges_signedness_and_order(self):
        a = make_bits(7, 0)
        for b in (make_bits(6), make_bits(7, 1),
                  make_bits(7, signed=True), make_bits(7, signed=None),
                  make_bits(7, bigendian=True), make_bits(0, 7)):
            self.assertTrue(a != b)
            self.assertEqual(len({a, b}), 2)
        self.assertFalse(a == object())

    def test_mixed_integer_bound_representations(self):
        for bigendian in (False, True):
            raw = make_bits(7, 3, bigendian=bigendian)
            for msb in (7, HdlValueInt(7, None, None), HdlValueInt(7, 4, 10)):
                for lsb in (3, HdlValueInt(3, None, None), HdlValueInt(3, 5, 10)):
                    typed = make_bits(msb, lsb, bigendian=bigendian)
                    self.assertTrue(raw == typed)
                    self.assertTrue(typed == raw)
                    self.assertEqual(hash(raw), hash(typed))
                    self.assertEqual({typed: "typed"}[raw], "typed")
            # Bit-literal metadata on two HdlValueInt objects still follows their
            # existing equality contract; hash collisions are permitted.
            a = make_bits(HdlValueInt(7, 4, 10), 3, bigendian=bigendian)
            b = make_bits(HdlValueInt(7, 5, 10), 3, bigendian=bigendian)
            self.assertFalse(a == b)

    def test_symbolic_identifier_bounds(self):
        a = make_bits(HdlValueId("WIDTH"), HdlValueId("OFFSET"), bigendian=True)
        b = make_bits(HdlValueId("WIDTH"), HdlValueId("OFFSET"), bigendian=True)
        c = make_bits(HdlValueId("WIDTH"), HdlValueId("OFFSET"), bigendian=False)
        self.assertTrue(a == b)
        self.assertEqual(hash(a), hash(b))
        self.assertTrue(a != c)
        self.assertEqual({a: 1}[b], 1)

    def test_symbolic_expression_comparison_without_hashing(self):
        def bound():
            return HdlOp(HdlOpType.SUB, [HdlValueId("WIDTH"), HdlValueInt(1, None, None)])
        a = make_bits(bound())
        b = make_bits(bound())
        self.assertTrue(a == b)
        self.assertFalse(a == make_bits(bound(), bigendian=True))
        # HdlOp has no hash. This change does not invent hashing for an
        # unhashable AST expression.
        with self.assertRaises(TypeError):
            hash(a)


if __name__ == "__main__":
    unittest.main()
