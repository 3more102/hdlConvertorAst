import json
import unittest
from io import StringIO

from hdlConvertorAst.hdlAst import (
    HdlClassDef, HdlClassType, HdlContext, HdlIdDef, HdlTypeType,
    HdlValueId, HdlValueInt,
)
from hdlConvertorAst.parse_hdlConvertor_json import parse_hdlConvertor_json_str
from hdlConvertorAst.to.json import ToJson
from hdlConvertorAst.to.vhdl.vhdl2008 import ToVhdl2008


class JsonClassRoundtripTC(unittest.TestCase):

    def test_class_types_and_flags(self):
        for class_type in HdlClassType:
            for virtual in (False, True):
                for packed in (False, True):
                    with self.subTest(class_type=class_type, virtual=virtual, packed=packed):
                        source = HdlClassDef()
                        source.name = HdlValueId("container")
                        source.type = class_type
                        source.is_virtual = virtual
                        source.is_packed = packed
                        source.base_types = [HdlValueId("parent")]
                        member = HdlIdDef()
                        member.name = "payload"
                        member.type = HdlValueId("integer")
                        member.value = HdlValueInt(7, None, None)
                        source.members = [member]
                        ctx = HdlContext()
                        ctx.objs = [source]
                        wire = ToJson().visit_HdlContext(ctx)

                        result_ctx = parse_hdlConvertor_json_str(json.dumps(wire))
                        result = result_ctx.objs[0]
                        self.assertIs(result.type, class_type)
                        self.assertIs(result.is_virtual, virtual)
                        self.assertIs(result.is_packed, packed)
                        self.assertEqual(result.members[0].value, member.value)
                        self.assertEqual(result.base_types, source.base_types)
                        self.assertEqual(json.loads(json.dumps(ToJson().visit_HdlContext(result_ctx))), wire)

    def test_vhdl_record_conversion_after_roundtrip(self):
        source = HdlClassDef()
        source.type = HdlClassType.STRUCT
        source.is_packed = False
        member = HdlIdDef()
        member.name = "payload"
        member.type = HdlValueId("integer")
        source.members = [member]

        record = HdlIdDef()
        record.name = "word_t"
        record.type = HdlTypeType
        record.value = source
        ctx = HdlContext()
        ctx.objs = [record]
        wire = json.dumps(ToJson().visit_HdlContext(ctx))
        result = parse_hdlConvertor_json_str(wire).objs[0]
        buf = StringIO()
        ToVhdl2008(buf).visit_HdlIdDef(result)
        self.assertEqual(buf.getvalue(), "TYPE word_t IS RECORD\n    payload : integer;\nEND RECORD;\n")

    def test_class_flags_are_python_bool(self):
        data = [{"__class__": "HdlClassDef", "is_virtual": True, "is_packed": False}]
        result = parse_hdlConvertor_json_str(json.dumps(data)).objs[0]
        self.assertIs(result.is_virtual, True)
        self.assertIs(result.is_packed, False)

    def test_omitted_class_fields_keep_defaults(self):
        data = [{"__class__": "HdlClassDef"}]
        result = parse_hdlConvertor_json_str(json.dumps(data)).objs[0]
        self.assertIs(result.type, HdlClassType.CLASS)
        self.assertIs(result.is_virtual, False)
        self.assertIs(result.is_packed, True)


if __name__ == "__main__":
    unittest.main()
