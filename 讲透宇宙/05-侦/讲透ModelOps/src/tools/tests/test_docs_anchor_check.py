#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_docs_anchor_check.py — docs_anchor_check.py 单元测试。

自建临时仓（src/mod.py、src/other.py、src/long.py）＋临时 md；覆盖：全锚 OK、
路径提及＋短锚、跨行沿用 CARRIED、无路径 ORPHAN、越界 OOB ⇒ 末行 FAIL 退出码 1、
支撑度 UNSUPPORTED 与不触发对照、区间 >12 行压缩打印、`.shard_model` 边界。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/docs_anchor_check.py"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


MOD = '\n'.join([
    'import os',                      # 1
    '',                               # 2
    '',                               # 3 (空行不打印)
    'def alpha():',                   # 4
    '    return "A_MARK"',            # 5
    '',                               # 6
    'def beta():',                    # 7
    '    return 1',                   # 8
    '# line9',                        # 9
    '# line10',                       # 10
    '# line11',                       # 11
    '# line12',                       # 12
    '# line13',                       # 13
    '# line14',                       # 14
    '# line15',                       # 15
    '# line16',                       # 16
    '# line17',                       # 17
    '# line18',                       # 18
    '# line19',                       # 19
    '# line20',                       # 20
]) + '\n'

OTHER = '\n'.join([
    'x = 1',                          # 1
    'def run():',                     # 2
    '    return RUN_LINE_3',          # 3
    'y = 2',                          # 4
    'z = 3',                          # 5
]) + '\n'

LONG = ''.join('long%d\n' % i for i in range(1, 21))   # 20 行


class TestDocsAnchorCheck(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='dac-')
        self.repo = os.path.join(self.dir, 'repo')
        write(os.path.join(self.repo, 'src', 'mod.py'), MOD)
        write(os.path.join(self.repo, 'src', 'other.py'), OTHER)
        write(os.path.join(self.repo, 'src', 'long.py'), LONG)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def md(self, name, text):
        p = os.path.join(self.dir, name)
        write(p, text)
        return p

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, '-B', TOOL, '--repo', self.repo] + list(args),
            capture_output=True, text=True, encoding='utf-8')

    def hits(self, proc, prefix):
        return [l for l in proc.stdout.split('\n')
                if l.startswith(prefix)]

    def contains(self, proc, needle):
        return [l for l in proc.stdout.split('\n') if needle in l]

    def test_full_anchor_ok_and_show(self):
        m = self.md('ok.md', "入口在 `src/mod.py:4`，别名见 `src/mod.py:7`。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertEqual(len(self.hits(proc, 'OK\tok.md:L1\tsrc/mod.py:4\t')), 1)
        self.assertEqual(len(self.hits(proc, 'OK\tok.md:L1\tsrc/mod.py:7\t')), 1)
        self.assertIn('  4: def alpha():', out)
        self.assertIn('  7: def beta():', out)
        self.assertIn('DOCS-ANCHOR result=PASS files=1 total=2 nofile=0 '
                      'oob=0 orphan=0 carried=0 unsupported=0', out)

    def test_mention_plus_short_anchor(self):
        m = self.md('short.md',
                    "`src/other.py`（5 行）的 `run`（`:2`）返回处 `:3` 也是。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(len(self.hits(proc, 'OK\tshort.md:L1\tsrc/other.py:2\t')), 1)
        self.assertEqual(len(self.hits(proc, 'OK\tshort.md:L1\tsrc/other.py:3\t')), 1)
        # 两锚均非 CARRIED
        self.assertFalse([l for l in proc.stdout.split('\n')
                          if l.startswith('CARRIED')])
        self.assertIn('  3:     return RUN_LINE_3',
                      proc.stdout.split('\n'))

    def test_carried_from_previous_doc_line(self):
        m = self.md('carry.md',
                    "先看 `src/other.py:2`。\n"
                    "短锚 `:5` 沿用上一行的路径。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 0)   # CARRIED 不计入 FAIL
        self.assertEqual(
            len(self.hits(proc, 'CARRIED\tcarry.md:L2\tsrc/other.py:5\t')), 1)
        self.assertIn('  5: z = 3', proc.stdout.split('\n'))
        self.assertIn('DOCS-ANCHOR result=PASS files=1 total=2 nofile=0 '
                      'oob=0 orphan=0 carried=1 unsupported=0',
                      proc.stdout.split('\n'))

    def test_orphan_when_no_path_anywhere(self):
        m = self.md('orph.md', "开头的孤立短锚 `:7` 没有路径。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(len(self.hits(proc, 'ORPHAN\torph.md:L1\t-:7\t')), 1)
        self.assertIn('DOCS-ANCHOR result=FAIL files=1 total=1 nofile=0 '
                      'oob=0 orphan=1 carried=0 unsupported=0',
                      proc.stdout.split('\n'))

    def test_nofile_and_oob_fail(self):
        m = self.md('bad.md',
                    "坏路径 `src/ghost.py:1`；越界 `src/mod.py:99` 与 `src/mod.py:5-3`。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(len(self.hits(proc, 'NOFILE\tbad.md:L1\tsrc/ghost.py:1\t')), 1)
        self.assertTrue(any(l.endswith('(file 20 lines)')
                            for l in self.hits(proc, 'OOB\tbad.md:L1\tsrc/mod.py:99\t')))
        self.assertEqual(len(self.hits(proc, 'OOB\tbad.md:L1\tsrc/mod.py:5-3\t')), 1)
        self.assertIn('DOCS-ANCHOR result=FAIL files=1 total=3 nofile=1 '
                      'oob=2 orphan=0 carried=0 unsupported=0',
                      proc.stdout.split('\n'))

    def test_unsupported_fires_and_control(self):
        # 触发：句号之后的支撑段里 `alpha_x` 不在被引行 ±1 行
        m1 = self.md('u1.md', "旧的提法。这里 `alpha_x`（`src/mod.py:7`）回源。\n")
        p1 = self.run_tool(m1)
        self.assertEqual(p1.returncode, 0)     # UNSUPPORTED 不计入 FAIL
        h1 = self.contains(p1, '\tu1.md:L1\tsrc/mod.py:7\t')  # 判定列为 OK UNSUPPORTED …
        self.assertEqual(len(h1), 1)
        self.assertTrue(h1[0].startswith('OK UNSUPPORTED'), h1[0])
        self.assertIn('alpha_x', h1[0])
        # 对照：标识符出现在被引行 ⇒ 不追加 UNSUPPORTED
        m2 = self.md('u2.md', "提到 `beta` 时看 `src/mod.py:7`。\n")
        p2 = self.run_tool(m2)
        self.assertEqual(p2.returncode, 0)
        h2 = self.hits(p2, 'OK\tu2.md:L1\t')
        self.assertEqual(len(h2), 1)
        self.assertNotIn('UNSUPPORTED', h2[0])

    def test_support_segment_bounded_by_punctuation(self):
        # 句号之前的标识符不进本锚的支撑段：段内无标识符 ⇒ 不判 UNSUPPORTED
        m = self.md('seg.md', "前面 `ghost_thing` 无关。锚点（`src/mod.py:4`）。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 0)
        h = self.hits(proc, 'OK\tseg.md:L1\tsrc/mod.py:4\t')
        self.assertEqual(len(h), 1)
        self.assertNotIn('UNSUPPORTED', h[0])
        self.assertNotIn('UNSUPPORTED ghost_thing', h[0])

    def test_range_compression_over_12_lines(self):
        m = self.md('rng.md', "整段 `src/long.py:1-20`。\n")
        proc = self.run_tool(m)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertIn('  1: long1', out)
        self.assertIn('  20: long20', out)
        self.assertIn('  … (20 lines)', out)
        self.assertNotIn('  2: long2', out)

    def test_boundary_no_false_path_from_dotted_attribute(self):
        # `DistributedPlugin.shard_model` 不得被当成路径 DistributedPlugin.sh
        m = self.md('bnd.md', "插件 `DistributedPlugin.shard_model` 的 `:1`。\n")
        proc = self.run_tool(m)
        out = proc.stdout.split('\n')
        # 不得出现把 DistributedPlugin.sh 当路径列（NOFILE/OOK 判定行）的输出；
        # 上下文列含原文 shard_model 属正常
        self.assertFalse([l for l in out if 'DistributedPlugin.sh:' in l
                          or 'DistributedPlugin.sh\t' in l])
        self.assertFalse([l for l in out if l.startswith('NOFILE')])
        # 边界生效 ⇒ 该行无路径提及、无 carry ⇒ 短锚 ORPHAN（而非 NOFILE）
        self.assertEqual(len(self.hits(proc, 'ORPHAN\tbnd.md:L1\t-:1\t')), 1)

    def test_from_to_filter(self):
        m = self.md('flt.md',
                    "第一行锚 `src/mod.py:4`。\n"
                    "第二行锚 `src/mod.py:7`。\n"
                    "第三行锚 `src/mod.py:8`。\n")
        proc = self.run_tool('--from', '2', '--to', '2', m)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertTrue([l for l in out
                         if l.startswith('OK\tflt.md:L2\tsrc/mod.py:7\t')])
        self.assertFalse([l for l in out if 'flt.md:L1' in l])
        self.assertFalse([l for l in out if 'flt.md:L3' in l])
        self.assertTrue(out[-2].startswith(
            'DOCS-ANCHOR result=PASS files=1 total=1 '), out[-2])


if __name__ == '__main__':
    unittest.main()
