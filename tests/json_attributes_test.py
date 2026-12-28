import json
import unittest

from hdlConvertorAst.hdlAst import (
    HdlContext, HdlIdDef, HdlOp, HdlOpType, HdlValueId, HdlValueInt,
)
from hdlConvertorAst.parse_hdlConvertor_json import parse_hdlConvertor_json_str
from hdlConvertorAst.to.json import ToJson


class JsonAttributesTC(unittest.TestCase):

    def test_attribute_names_and_values_survive_round_trip(self):
        decl = HdlIdDef()
        decl.name = HdlValueId("data")
        decl.type = HdlValueId("wire")
        decl.hdlAttributes = [
            ("keep", None),
            ("mark_debug", "true"),
            ("precision", HdlValueInt(2, None, None)),
            ("size", HdlValueId("WIDTH")),
            ("mask", HdlOp(HdlOpType.ADD, [
                HdlValueId("WIDTH"), HdlValueInt(1, None, None)])),
        ]
        ctx = HdlContext()
        ctx.objs.append(decl)
        serializer = ToJson()
        first = json.loads(json.dumps(serializer.visit_HdlContext(ctx)))
        parsed = parse_hdlConvertor_json_str(json.dumps(first))
        second = json.loads(json.dumps(serializer.visit_HdlContext(parsed)))
        attrs = parsed.objs[0].hdlAttributes
        self.assertEqual(decl.hdlAttributes, attrs)
        self.assertTrue(all(type(pair) is tuple for pair in attrs))
        self.assertTrue(all(type(name) is str for name, _ in attrs))
        self.assertEqual(first, second)

    def test_no_attributes_preserves_existing_representation(self):
        decl = HdlIdDef()
        decl.name = HdlValueId("data")
        decl.type = HdlValueId("wire")
        ctx = HdlContext()
        ctx.objs.append(decl)
        serializer = ToJson()
        first = serializer.visit_HdlContext(ctx)
        parsed = parse_hdlConvertor_json_str(json.dumps(first))
        self.assertIsNone(parsed.objs[0].hdlAttributes)
        self.assertEqual(first, serializer.visit_HdlContext(parsed))
