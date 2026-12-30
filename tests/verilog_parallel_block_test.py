from io import StringIO
import unittest

from hdlConvertorAst.hdlAst import (
    HdlStmAssign, HdlStmBlock, HdlStmBlockJoinType, HdlStmIf,
    HdlStmProcess, HdlStmWait, HdlValueId, HdlValueInt)
from hdlConvertorAst.to.verilog.verilog2005 import ToVerilog2005


def render(stm):
    out = StringIO()
    if ToVerilog2005(out).visit_iHdlStatement(stm):
        out.write(";")
    return out.getvalue()


def make_block(join_type, size, label=None):
    b = HdlStmBlock()
    b.join_t = join_type
    b.body = [HdlStmAssign(HdlValueInt(i, None, None), HdlValueId("q"))
              for i in range(size)]
    if label is not None:
        b.labels = [label]
    return b


class VerilogParallelBlockTC(unittest.TestCase):
    modes = [
        (HdlStmBlockJoinType.PAR_JOIN, "join"),
        (HdlStmBlockJoinType.PAR_JOIN_ANY, "join_any"),
        (HdlStmBlockJoinType.PAR_JOIN_NONE, "join_none"),
    ]

    def test_parallel_keywords(self):
        for join_type, end in self.modes:
            for size in (0, 1, 2):
                with self.subTest(mode=end, size=size):
                    text = render(make_block(join_type, size))
                    self.assertTrue(text.startswith("fork\n"), text)
                    self.assertTrue(text.endswith(end), text)

    def test_parallel_branch_preserves_single_statement(self):
        for join_type, end in self.modes:
            with self.subTest(mode=end):
                stm = HdlStmIf()
                stm.cond = HdlValueId("select")
                stm.if_true = make_block(join_type, 1)
                self.assertEqual(render(stm), "if (select) fork\n    q <= 0;\n" + end)

    def test_initial_parallel_block_keeps_join_and_label(self):
        for join_type, end in self.modes:
            for delay_first in (False, True):
                with self.subTest(mode=end, delay_first=delay_first):
                    proc = HdlStmProcess()
                    proc.body = make_block(join_type, 2, "worker")
                    if delay_first:
                        wait = HdlStmWait()
                        wait.val = [HdlValueInt(2, None, None)]
                        proc.body.body.insert(0, wait)
                    # hdlConvertor marks an initial construct with a terminal
                    # empty wait even when its outermost block is parallel.
                    proc.body.body.append(HdlStmWait())
                    result = render(proc)
                    self.assertTrue(result.startswith("initial fork: worker\n"), result)
                    self.assertTrue(result.endswith(end), result)
                    self.assertEqual("#2;" in result, delay_first)

    def test_sequential_control(self):
        self.assertEqual(render(make_block(HdlStmBlockJoinType.SEQ, 2)),
                         "begin\n    q <= 0;\n    q <= 1;\nend")
