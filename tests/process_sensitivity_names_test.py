import os
import unittest

from hdlConvertorAst.hdlAst import HdlAll, HdlIdDef, HdlOp, HdlOpType, HdlStmNop, HdlStmProcess, HdlValueId
from hdlConvertorAst.parse_hdlConvertor_json import parse_hdlConvertor_json_file
from hdlConvertorAst.translate.common.discover_declarations import DiscoverDeclarations
from hdlConvertorAst.translate.common.name_scope import NameScope, LanguageKeyword
from hdlConvertorAst.to.hwt.keywords import HWT_KEYWORDS
from hdlConvertorAst.translate.common.resolve_names import ResolveNames
from hdlConvertorAst.translate.vhdl_to_verilog import link_module_dec_def


class ProcessSensitivityNamesTC(unittest.TestCase):
    def test_existing_multiclock_fixture(self):
        path = os.path.join(os.path.dirname(__file__), "data", "GroupOfBlockrams.hwt.json")
        ctx = parse_hdlConvertor_json_file(path)
        link_module_dec_def(ctx)
        scope = NameScope.make_top(False)
        for kw in HWT_KEYWORDS:
            scope.register_name(kw, LanguageKeyword())
        DiscoverDeclarations(scope).visit_HdlContext(ctx)
        ResolveNames(scope).visit_HdlContext(ctx)
        edge_count, direct_count = 0, 0
        for mod in ctx.objs:
            declarations = {p.name: p for p in mod.dec.ports}
            declarations.update((p.name, p) for p in mod.objs
                                if isinstance(p, HdlIdDef))
            for stm in mod.objs:
                if isinstance(stm, HdlStmProcess) and stm.sensitivity:
                    for expr in stm.sensitivity:
                        if isinstance(expr, HdlOp):
                            self.assertIs(expr.fn, HdlOpType.RISING)
                            identifier = expr.ops[0]
                            edge_count += 1
                        else:
                            identifier = expr
                            direct_count += 1
                        self.assertIsInstance(identifier, HdlValueId)
                        self.assertIs(identifier.obj, declarations[identifier.val])
        self.assertEqual((edge_count, direct_count), (2, 24))

    def test_direct_and_edge_identifiers(self):
        scope = NameScope.make_top(False)
        clock, reset = object(), object()
        scope.register_name("clock", clock)
        scope.register_name("reset", reset)
        process = HdlStmProcess()
        process.body = HdlStmNop()
        edge = HdlOp(HdlOpType.FALLING, [HdlValueId("clock")])
        process.sensitivity = [edge, HdlValueId("reset")]
        ResolveNames(scope).visit_HdlStmProcess(process)
        self.assertIs(edge.ops[0].obj, clock)
        self.assertIs(process.sensitivity[1].obj, reset)
        self.assertIs(process.sensitivity[0], edge)

    def test_no_sensitivity_and_all(self):
        for sensitivity in (None, [], [HdlAll]):
            with self.subTest(sensitivity=sensitivity):
                process = HdlStmProcess()
                process.body = HdlStmNop()
                process.sensitivity = sensitivity
                ResolveNames(NameScope.make_top(False)).visit_HdlStmProcess(process)
                self.assertIs(process.sensitivity, sensitivity)

    def test_unknown_trigger(self):
        process = HdlStmProcess()
        process.body = HdlStmNop()
        process.sensitivity = [HdlValueId("missing")]
        with self.assertRaises(KeyError):
            ResolveNames(NameScope.make_top(False)).visit_HdlStmProcess(process)
