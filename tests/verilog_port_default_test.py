import unittest
from io import StringIO

from hdlConvertorAst.hdlAst import (
    HdlDirection, HdlIdDef, HdlOp, HdlOpType, HdlValueId, HdlValueInt,
)
from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


def port_text(name, direction, value):
    port = HdlIdDef()
    port.name = name
    port.direction = direction
    port.type = HdlValueId("int")
    port.value = value
    buff = StringIO()
    ToVerilog2005(buff).visit_port_declr(port)
    return buff.getvalue()


class VerilogPortDefaultTC(unittest.TestCase):
    def test_input_default(self):
        for value in (0, 1, 42):
            with self.subTest(value=value):
                self.assertEqual(
                    port_text("a", HdlDirection.IN, HdlValueInt(value, None, None)),
                    "input int a = %d" % value,
                )

    def test_input_expression_default(self):
        expr = HdlOp(HdlOpType.ADD, [
            HdlValueInt(2, None, None), HdlValueInt(3, None, None)
        ])
        self.assertEqual(port_text("a", HdlDirection.IN, expr), "input int a = 2 + 3")

    def test_no_initializer(self):
        self.assertEqual(port_text("a", HdlDirection.IN, None), "input int a")
        self.assertEqual(port_text("y", HdlDirection.OUT, None), "output int y")

    def test_output_initializer(self):
        self.assertEqual(
            port_text("y", HdlDirection.OUT, HdlValueInt(0, None, None)),
            "output int y = 0",
        )
