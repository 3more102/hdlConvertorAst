import json
import os
import unittest

from hdlConvertorAst.hdlAst import HdlValueInt, HdlValueIdspace
from hdlConvertorAst.parse_hdlConvertor_json import (
    parse_hdlConvertor_json_str, parse_hdlConvertor_json_file)
from hdlConvertorAst.to.json import ToJson


class DeclarationFlagJsonTC(unittest.TestCase):
    def assert_round_trip(self, ctx):
        encoded = json.dumps(ToJson().visit_HdlContext(ctx))
        again = parse_hdlConvertor_json_str(encoded)
        self.assertEqual(json.loads(encoded),
                         json.loads(json.dumps(ToJson().visit_HdlContext(again))))
        return again

    def test_explicit_namespace_and_module_flags(self):
        for cls in ("HdlValueIdspace", "HdlModuleDec"):
            for flag in (True, False):
                data = [{"__class__": cls, "name": "demo",
                         "declaration_only": flag, "objs": []}]
                with self.subTest(cls=cls, flag=flag):
                    ctx = parse_hdlConvertor_json_str(json.dumps(data))
                    self.assertIs(ctx.objs[0].declaration_only, flag)
                    self.assertIs(self.assert_round_trip(ctx).objs[0].declaration_only, flag)

    def test_default_flag_survives_second_parse(self):
        for cls in ("HdlValueIdspace", "HdlModuleDec"):
            data = [{"__class__": cls, "name": "demo", "objs": []}]
            with self.subTest(cls=cls):
                ctx = parse_hdlConvertor_json_str(json.dumps(data))
                self.assertIs(ctx.objs[0].declaration_only, False)
                self.assertIs(self.assert_round_trip(ctx).objs[0].declaration_only, False)

    def test_existing_module_fixture(self):
        path = os.path.join(os.path.dirname(__file__), "data", "GroupOfBlockrams.Verilog.json")
        ctx = parse_hdlConvertor_json_file(path)
        # Native parser fixtures contain module declarations inside definitions.
        decs = [o.dec for o in ctx.objs if getattr(o, "dec", None) is not None]
        self.assertTrue(decs)
        self.assertTrue(all(isinstance(o, HdlValueIdspace) for o in decs))
        for d in decs:
            self.assertIs(d.declaration_only, False)
        self.assert_round_trip(ctx)

    def test_integer_expression_is_unchanged(self):
        data = [{"__class__": "HdlIdDef", "name": "n", "value": 1}]
        o = parse_hdlConvertor_json_str(json.dumps(data)).objs[0]
        self.assertIsInstance(o.value, HdlValueInt)
        self.assertEqual(int(o.value), 1)
