import json
import unittest

from hdlConvertorAst.hdlAst import (
    HdlContext, HdlIdDef, HdlModuleDec, HdlModuleDef, HdlStmAssign,
    HdlValueId, HdlTypeAuto, HdlDirection,
)
from hdlConvertorAst.parse_hdlConvertor_json import parse_hdlConvertor_json
from hdlConvertorAst.to.json import ToJson
from hdlConvertorAst.translate.common.discover_declarations import DiscoverDeclarations
from hdlConvertorAst.translate.common.name_scope import NameScope, NameOccupiedErr
from hdlConvertorAst.translate.common.resolve_names import ResolveNames


def make_context(name_type):
    dec = HdlModuleDec()
    dec.name = name_type("example")
    for name, direction in (("src", HdlDirection.IN), ("dst", HdlDirection.OUT)):
        port = HdlIdDef()
        port.name = name_type(name)
        port.type = HdlTypeAuto
        port.direction = direction
        dec.ports.append(port)
    module = HdlModuleDef()
    module.dec = dec
    module.module_name = HdlValueId("example")
    module.objs = [HdlStmAssign(HdlValueId("src"), HdlValueId("dst"))]
    context = HdlContext()
    context.objs.append(module)
    return context


class NameScopeIdentifiersTC(unittest.TestCase):
    def test_mixed_identifier_lookup(self):
        for ignorecase in (False, True):
            with self.subTest(ignorecase=ignorecase):
                scope = NameScope.make_top(ignorecase)
                obj, other = object(), object()
                scope.register_name(HdlValueId("Node"), obj)
                lookup = "node" if ignorecase else "Node"
                self.assertIs(scope.get_object_and_scope_by_name(lookup)[1], obj)
                self.assertIs(scope.get_object_and_scope_by_name(HdlValueId(lookup))[1], obj)
                self.assertEqual(scope.get_object_name(obj), lookup)
                with self.assertRaises(NameOccupiedErr):
                    scope.register_name(lookup, other)
                child = scope.level_push(HdlValueId(lookup))
                self.assertIs(scope.get_child(lookup), child)
                self.assertIs(scope.get_child(HdlValueId(lookup)), child)

    def test_parsed_module_names(self):
        for name_type in (str, HdlValueId):
            with self.subTest(name_type=name_type):
                data = json.loads(json.dumps(ToJson().visit_HdlContext(make_context(name_type))))
                context = parse_hdlConvertor_json(data)
                scope = NameScope.make_top(False)
                DiscoverDeclarations(scope).visit_HdlContext(context)
                ResolveNames(scope).visit_HdlContext(context)
                module = context.objs[0]
                assignment = module.objs[0]
                self.assertIs(assignment.src.obj, module.dec.ports[0])
                self.assertIs(assignment.dst.obj, module.dec.ports[1])

    def test_checked_name(self):
        scope = NameScope.make_top(False)
        obj = object()
        self.assertEqual(scope.checked_name(HdlValueId("source"), obj), "source")
        self.assertEqual(scope.get_object_name(obj), "source")
