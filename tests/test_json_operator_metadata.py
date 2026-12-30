import json
import unittest

from hdlConvertorAst.hdlAst import CodePosition, HdlOp, HdlOpType, HdlValueId, HdlValueInt
from hdlConvertorAst.to.json import ToJson
from hdlConvertorAst.parse_hdlConvertor_json import _parse_hdlConvertor_json


def position(line):
    p = CodePosition()
    p.start_line, p.start_column, p.stop_line, p.stop_column = line, 3, line, 14
    return p


def roundtrip(expr):
    return _parse_hdlConvertor_json(json.loads(json.dumps(ToJson().visit_iHdlExpr(expr))))


class OperatorMetadataTest(unittest.TestCase):
    def test_operator_doc_and_position(self):
        expr = HdlOp(HdlOpType.ADD, [HdlValueId("a"), HdlValueInt(3, None, None)])
        expr.doc = "source comment"
        expr.position = position(11)
        result = roundtrip(expr)
        self.assertEqual(result.doc, expr.doc)
        self.assertEqual(ToJson().visit_CodePosition(result.position),
                         ToJson().visit_CodePosition(expr.position))

    def test_nested_operator_attributes(self):
        child = HdlOp(HdlOpType.ADD, [HdlValueId("x"), HdlValueId("y")])
        child.hdlAttributes = [("keep", None), ("weight", HdlValueInt(5, None, None))]
        parent = HdlOp(HdlOpType.MUL, [child, HdlValueInt(2, None, None)])
        result = roundtrip(parent)
        self.assertEqual([(str(k), None if v is None else int(v)) for k,v in result.ops[0].hdlAttributes],
                         [("keep", None), ("weight", 5)])

    def test_plain_operator_wire_shape_unchanged(self):
        expr = HdlOp(HdlOpType.ADD, [HdlValueId("a"), HdlValueId("b")])
        self.assertEqual(ToJson().visit_iHdlExpr(expr),
                         {"__class__": "HdlOp", "ops": ["a", "b"], "fn": "ADD"})
