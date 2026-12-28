import unittest
from hdlConvertorAst.hdlAst import HdlStmWait, HdlStmAssign, HdlValueId, HdlOp, HdlOpType
from hdlConvertorAst.to.hdl_ast_visitor import HdlAstVisitor
from hdlConvertorAst.to.hdl_ast_modifier import HdlAstModifier


class Collector(HdlAstVisitor):
    def __init__(self):
        super().__init__()
        self.names = []

    def visit_iHdlExpr(self, obj):
        if isinstance(obj, HdlValueId):
            self.names.append(obj.val)
        return super().visit_iHdlExpr(obj)


class Renamer(HdlAstModifier):
    def visit_iHdlExpr(self, obj):
        if isinstance(obj, HdlValueId):
            return HdlValueId("r_" + obj.val)
        return super().visit_iHdlExpr(obj)


class EventExpressionTraversalTC(unittest.TestCase):
    def expressions(self):
        return [HdlValueId("clock"),
                HdlOp(HdlOpType.ADD, [HdlValueId("a"),
                      HdlOp(HdlOpType.ADD, [HdlValueId("b"), HdlValueId("c")])])]

    def test_wait_traverses_and_modifies_list(self):
        obj = HdlStmWait()
        obj.val = self.expressions()
        old_list = obj.val
        v = Collector()
        self.assertIs(v.visit_HdlStmWait(obj), obj)
        self.assertEqual(v.names, ["clock", "a", "b", "c"])
        self.assertIs(Renamer().visit_HdlStmWait(obj), obj)
        self.assertIs(obj.val, old_list)
        v = Collector()
        v.visit_HdlStmWait(obj)
        self.assertEqual(v.names, ["r_clock", "r_a", "r_b", "r_c"])

    def test_assignment_event_list_traversal(self):
        obj = HdlStmAssign(HdlValueId("src"), HdlValueId("dst"),
                           HdlValueId("time"), self.expressions())
        old_list = obj.event_delay
        v = Collector()
        v.visit_HdlStmAssign(obj)
        self.assertEqual(v.names, ["src", "dst", "clock", "a", "b", "c", "time"])
        Renamer().visit_HdlStmAssign(obj)
        self.assertIs(obj.event_delay, old_list)
        v = Collector()
        v.visit_HdlStmAssign(obj)
        self.assertEqual(v.names, ["r_src", "r_dst", "r_clock", "r_a",
                                   "r_b", "r_c", "r_time"])

    def test_empty_and_absent_lists(self):
        wait = HdlStmWait()
        self.assertEqual(Renamer().visit_HdlStmWait(wait).val, [])
        for delay in (None, []):
            stmt = HdlStmAssign(HdlValueId("src"), HdlValueId("dst"),
                                event_delay=delay)
            v = Collector()
            v.visit_HdlStmAssign(stmt)
            self.assertEqual(v.names, ["src", "dst"])
            self.assertIs(Renamer().visit_HdlStmAssign(stmt).event_delay, delay)


if __name__ == "__main__":
    unittest.main()
