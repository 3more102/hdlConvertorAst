import os
import unittest
from io import StringIO

from hdlConvertorAst.hdlAst import (
    HdlContext, HdlModuleDec, HdlModuleDef, HdlOp, HdlOpType, HdlValueId,
)
from hdlConvertorAst.parse_hdlConvertor_json import parse_hdlConvertor_json_file
from hdlConvertorAst.to.hdl_ast_modifier import HdlAstModifier
from hdlConvertorAst.to.json import ToJson
from hdlConvertorAst.to.vhdl.vhdl2008 import ToVhdl2008


class ModuleModifierTC(unittest.TestCase):
    def test_existing_vhdl_fixture_noop_modifier(self):
        path = os.path.join(os.path.dirname(__file__), "data",
                            "GroupOfBlockrams.Vhdl2008.json")
        ctx = parse_hdlConvertor_json_file(path)
        before = ToJson().visit_HdlContext(ctx)
        original = StringIO()
        ToVhdl2008(original).visit_HdlContext(ctx)
        self.assertIs(HdlAstModifier().visit_HdlContext(ctx), ctx)
        self.assertEqual(ToJson().visit_HdlContext(ctx), before)
        modified = StringIO()
        ToVhdl2008(modified).visit_HdlContext(ctx)
        self.assertEqual(modified.getvalue(), original.getvalue())

    def test_component_and_assertion_replacement(self):
        class Replace(HdlAstModifier):
            def visit_HdlModuleDec(self, obj):
                replacement = HdlModuleDec()
                replacement.name = HdlValueId("replacement")
                return replacement

            def visit_iHdlExpr(self, obj):
                if isinstance(obj, HdlValueId) and obj.val == "old":
                    return HdlValueId("new")
                return super().visit_iHdlExpr(obj)

            def visit_HdlOp(self, obj):
                obj = super().visit_HdlOp(obj)
                if obj.fn == HdlOpType.CALL:
                    return HdlOp(obj.fn, obj.ops[:])
                return obj

        component = HdlModuleDec()
        component.name = HdlValueId("component")
        assertion = HdlOp(HdlOpType.CALL, [
            HdlValueId("assert"),
            HdlOp(HdlOpType.EQ, [HdlValueId("old"), HdlValueId("expected")]),
        ])
        module = HdlModuleDef()
        module.objs = [component, assertion]
        ctx = HdlContext()
        ctx.objs = [module]
        self.assertIs(Replace().visit_HdlContext(ctx), ctx)
        self.assertIsNot(module.objs[0], component)
        self.assertEqual(module.objs[0].name, HdlValueId("replacement"))
        self.assertIsNot(module.objs[1], assertion)
        self.assertEqual(module.objs[1].ops[1].ops,
                         [HdlValueId("new"), HdlValueId("expected")])

    def test_unsupported_module_expression_still_rejected(self):
        module = HdlModuleDef()
        module.objs = [HdlOp(HdlOpType.CALL, [HdlValueId("unrelated")])]
        with self.assertRaises(NotImplementedError):
            HdlAstModifier().visit_HdlModuleDef(module)
