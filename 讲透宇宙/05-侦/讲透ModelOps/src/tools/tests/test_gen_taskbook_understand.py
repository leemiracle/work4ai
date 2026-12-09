#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_gen_taskbook_understand.py — gen_taskbook_understand.py 单元测试。

自建临时仓（batches.json + import-map.json 两批），进程内 import 生成器并注入
expect_fn 桩（不真跑 pipeline-bin 量具）；覆盖：批表数据行＝批数、批号 1..N 各一次、
§6 划分全覆盖不重复、必备标题齐全、--facts 原文嵌入、除生成时间行外幂等、
TASKBOOK ok 行、划分断言冲突批号退出码 1。
"""

import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import gen_taskbook_understand as gtu  # noqa: E402


BATCHES = {
    "batches": [
        {"batchIndex": 1, "files": [
            {"path": "src/a.py"}, {"path": "src/b.py"}]},
        {"batchIndex": 2, "files": [
            {"path": "src/c.py"}, {"path": "README.md"}]},
    ]
}

IMPORT_MAP = {
    "importMap": {
        "src/a.py": ["src/b.py", "src/c.py"],
        "src/c.py": ["src/a.py"],
    }
}

FACTS = "## 事实\n\n- `src/a.py` 是入口，共 2 个类。\n- 别信 `--expect`，以量具为准。\n"


def stub_expect(repo, n):
    return n * 10


class TestGenTaskbook(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='gtu-')
        self.repo = os.path.join(self.dir, 'fakerepo')
        inter = os.path.join(self.repo, '.understand-anything', 'intermediate')
        os.makedirs(inter)
        with open(os.path.join(inter, 'batches.json'), 'w', encoding='utf-8') as fh:
            json.dump(BATCHES, fh)
        with open(os.path.join(inter, 'import-map.json'), 'w', encoding='utf-8') as fh:
            json.dump(IMPORT_MAP, fh)
        self.out = os.path.join(self.dir, 'tb.md')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_main(self, extra=None):
        argv = ['--repo', self.repo, '--slug', 'acme/fakerepo', '--tier', 'L',
                '--head', 'deadbee', '--out', self.out] + (extra or [])
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = gtu.main(argv, expect_fn=stub_expect)
        return rc, buf.getvalue()

    def read_out(self):
        with open(self.out, 'r', encoding='utf-8') as fh:
            return fh.read()

    def test_generate_and_selfcheck(self):
        rc, printed = self.run_main()
        self.assertEqual(rc, 0)
        self.assertEqual(printed.strip(), 'TASKBOOK ok batches=2 workers=1')
        text = self.read_out()

        rows = [ln for ln in text.split('\n') if ln.startswith('| ')]
        self.assertEqual(len(rows), 2)
        nums = [int(ln.split('|')[1]) for ln in rows]
        self.assertEqual(sorted(nums), [1, 2])

        # 每批对数：批 1 有 a.py 的 2 对；批 2 有 c.py 的 1 对
        self.assertIn('| 1 | 2 | 2 | 10 |', rows[0])
        self.assertIn('| 2 | 2 | 1 | 20 |', rows[1])

        for head in ('## 0. 必读与输入', '## 1. ', '## 2. 批次表',
                     '## 3. 特例与契约', '## 4. 硬条款', '## 5. 纪律',
                     '## 6. 分工', '## 7. 回执'):
            self.assertIn(head, text)

        # 概览行带真实统计与 HEAD
        self.assertIn('deadbee', text)
        self.assertIn('2 批 4 文件', text)
        self.assertIn('3 对 / 2 个源', text)

        # §6 划分：全覆盖、不重复
        got = []
        for m in re.finditer(r'- \*\*([^\*]+)\*\*：批 ([0-9 →]+)（对数', text):
            worker = m.group(1)
            for tok in m.group(2).split('→'):
                got.append((int(tok.strip()), worker))
        self.assertEqual(sorted(n for n, _ in got), [1, 2])
        self.assertEqual(len(set(n for n, _ in got)), 2)

        # 附录两条坑按节号引用进 §3
        self.assertIn('附录 §7', text)
        self.assertIn('附录 §8', text)

    def test_facts_embedded_verbatim(self):
        facts_path = os.path.join(self.dir, 'facts.md')
        with open(facts_path, 'w', encoding='utf-8') as fh:
            fh.write(FACTS)
        rc, _ = self.run_main(['--facts', facts_path])
        self.assertEqual(rc, 0)
        self.assertIn(FACTS.rstrip('\n'), self.read_out())

    def test_idempotent_except_time_line(self):
        rc, _ = self.run_main()
        self.assertEqual(rc, 0)
        first = self.read_out()
        rc, _ = self.run_main()
        self.assertEqual(rc, 0)
        second = self.read_out()
        strip = lambda t: [ln for ln in t.split('\n')
                           if not ln.startswith('生成时间：')]
        self.assertEqual(strip(first), strip(second))
        self.assertTrue(second.rstrip('\n').split('\n')[-1].startswith('生成时间：'))

    def test_partition_conflict_exits_1(self):
        # 构造冲突划分：批 1 出现在两个工人、批 3 缺失
        conflicts = gtu.check_partition([[1, 1], [2]], 3)
        self.assertIn('1', conflicts)
        self.assertTrue(any(c.startswith('缺:') for c in conflicts))
        # self_check 把冲突转成退出码 1 的问题行
        problems = gtu.self_check('x', [(1, []), (2, []), (3, [])],
                                  [('W-A', [1, 1]), ('W-B', [2])])
        self.assertTrue(any('§6 分工冲突' in p for p in problems))

    def test_worker_prefix(self):
        self.assertEqual(gtu.worker_prefix('dspy'), 'DSPY')
        self.assertEqual(gtu.worker_prefix('LlamaFactory'), 'LF')
        self.assertEqual(gtu.worker_prefix('peft'), 'PEFT')

    def test_stale_graph_files_fail(self):
        # scanner 吞了自己旧批产物（含 .understand-anything.stale-* 改名目录）⇒ 拒生成
        inter = os.path.join(self.repo, '.understand-anything', 'intermediate')
        with open(os.path.join(inter, 'batches.json'), 'w', encoding='utf-8') as fh:
            json.dump({"batches": [
                {"batchIndex": 1, "files": [
                    {"path": "src/a.py"},
                    {"path": ".understand-anything/intermediate/batch-3.json"}]},
                {"batchIndex": 2, "files": [
                    {"path": ".understand-anything.stale-20261209/batch-1.json"}]},
            ]}, fh)
        calls = []

        def expect(repo, n):
            calls.append(n)
            return 1
        argv = ['--repo', self.repo, '--slug', 'acme/fakerepo', '--tier', 'L',
                '--head', 'deadbee', '--out', self.out]
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = gtu.main(argv, expect_fn=expect)
        self.assertEqual(rc, 1)
        self.assertEqual(buf.getvalue().strip(),
                         'TASKBOOK FAIL stale-graph-files=2')
        self.assertFalse(os.path.exists(self.out))   # 不生成任务书
        self.assertEqual(calls, [])                  # 也不跑量具


if __name__ == '__main__':
    unittest.main()
