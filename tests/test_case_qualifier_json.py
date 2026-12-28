"""Preserve SystemVerilog case qualifiers in the JSON AST interchange."""

import json
import unittest
from io import StringIO

from hdlConvertorAst.hdlAst import (HdlContext, HdlStmCase, HdlStmCaseType,
                                    HdlStmCaseUniqConstrain, HdlStmNop,
                                    HdlValueId, HdlValueInt)
from hdlConvertorAst.parse_hdlConvertor_json import parse_hdlConvertor_json_str
from hdlConvertorAst.to.json import ToJson
from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


def make_case(case_type, qualifier, with_default):
    node = HdlStmCase()
    node.type = case_type
    node.switch_on = HdlValueId("select")
    node.uniq_constrain = qualifier
    node.cases = [(HdlValueInt(0, None, None), HdlStmNop())]
    if with_default:
        node.default = HdlStmNop()
    return node


def export_json(node):
    context = HdlContext()
    context.objs.append(node)
    return ToJson().visit_HdlContext(context)


def import_json(tree):
    return parse_hdlConvertor_json_str(json.dumps(tree)).objs[0]


def render(node):
    out = StringIO()
    ToVerilog2005(out).visit_HdlStmCase(node)
    return out.getvalue()


class CaseQualifierJsonTC(unittest.TestCase):

    def test_qualified_cases_roundtrip(self):
        for case_type in HdlStmCaseType:
            for qualifier in HdlStmCaseUniqConstrain:
                for with_default in (False, True):
                    with self.subTest(case_type=case_type, qualifier=qualifier,
                                      default=with_default):
                        original = make_case(case_type, qualifier, with_default)
                        tree = export_json(original)
                        self.assertEqual(tree[0].get("uniq_constrain"), qualifier.name)
                        restored = import_json(tree)
                        self.assertIs(restored.uniq_constrain, qualifier)
                        self.assertIs(restored.type, case_type)
                        self.assertEqual(export_json(restored), tree)
                        expected = qualifier.name.lower() + " " + case_type.name.lower() + "(select)"
                        self.assertTrue(render(restored).startswith(expected))
                        self.assertEqual(render(original), render(restored))

    def test_import_existing_qualified_json(self):
        for qualifier in HdlStmCaseUniqConstrain:
            with self.subTest(qualifier=qualifier):
                tree = [{"__class__": "HdlStmCase", "labels": [],
                         "type": "CASE", "switch_on": "selector", "cases": [],
                         "uniq_constrain": qualifier.name}]
                restored = import_json(tree)
                self.assertIs(restored.uniq_constrain, qualifier)
                self.assertTrue(render(restored).startswith(
                    qualifier.name.lower() + " case(selector)"))
                self.assertEqual(export_json(restored), tree)

    def test_unqualified_cases_keep_existing_json_and_output(self):
        for case_type in HdlStmCaseType:
            for with_default in (False, True):
                with self.subTest(case_type=case_type, default=with_default):
                    original = make_case(case_type, None, with_default)
                    tree = export_json(original)
                    self.assertNotIn("uniq_constrain", tree[0])
                    restored = import_json(tree)
                    self.assertIsNone(restored.uniq_constrain)
                    self.assertEqual(export_json(restored), tree)
                    self.assertEqual(render(original), render(restored))
                    tree[0]["uniq_constrain"] = None
                    self.assertIsNone(import_json(tree).uniq_constrain)


if __name__ == "__main__":
    unittest.main()
