#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_kb_digest_dump.py — kb_digest_dump.py 单元测试。

自建临时语料根（tempfile.mkdtemp），不依赖、不读写任何真实数据；
通过 subprocess 调用工具本体，覆盖锚解析、宽区间压缩与 --map 判定。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/kb_digest_dump.py"

SRC_LINES = [
    "# 源件标题",
    "第二行普通内容",
    "## 小节标题",
    "alpha beta gamma",
    "delta epsilon",
    "zeta",
    "eta theta iota kappa",
    "long " + "x" * 80,
    "第九行",
    "第十行",
]

DIGEST = """---
unit: t1
title: 测试
type: card
source: research/src.md
level: 前沿
topics: [a, b, c, d, e]
---

# 测试 digest

## 关键结论
- 单行锚引用第二行（L2）
- 区间锚引用第 4-5 行（L4-5）
- 越界锚引用第 99 行（L99）
- 宽区间锚引用第 1-9 行（L1-9）
- 窄区间锚引用第 1-10 行（L1-10）
- 多锚同条（L2、L7）逐个打印

## 去哪查
- L1-2 头部
- L3 小节起点
- L7 非标题起点

## 何时来查
- 无锚条目不打印行
"""

UNITS_TSV = "t1\tcard\tresearch/src.md\t测试单元\n"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


class TestDigestDump(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='kdd-root-')
        write(os.path.join(self.root, 'research', 'src.md'),
              '\n'.join(SRC_LINES) + '\n')
        write(os.path.join(self.root, '_kb', 'units.tsv'), UNITS_TSV)
        write(os.path.join(self.root, '_kb', 'digest', 't1.md'), DIGEST)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_tool(self, *extra):
        return subprocess.run(
            [sys.executable, '-B', TOOL, '--root', self.root] + list(extra),
            capture_output=True, text=True, encoding='utf-8')

    def test_header_line_and_single_range_anchors(self):
        proc = self.run_tool('--id', 't1', '--width', '600')
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertEqual(out[0],
                         '== t1 src=research/src.md src_lines=%d digest_bytes=%d'
                         % (len(SRC_LINES),
                            os.path.getsize(os.path.join(
                                self.root, '_kb', 'digest', 't1.md'))))
        # 单行锚：整行打印、字节数正确
        self.assertIn('   L2(%dB): 第二行普通内容'
                      % len('第二行普通内容'.encode('utf-8')), out)
        # 区间锚：逐行打印
        self.assertIn('   L4(%dB): alpha beta gamma'
                      % len('alpha beta gamma'.encode('utf-8')), out)
        self.assertIn('   L5(%dB): delta epsilon'
                      % len('delta epsilon'.encode('utf-8')), out)
        # 越界锚
        self.assertIn('   L99 OUT_OF_RANGE', out)
        # 条目行
        self.assertIn('### 单行锚引用第二行（L2）', out)

    def test_wide_range_compression(self):
        # 默认 --max-range 12：L1-L9（9 行）逐行；L1-L10（10 行）逐行
        proc = self.run_tool('--id', 't1')
        out = proc.stdout.split('\n')
        self.assertNotIn('[L1-9 宽区间', out)
        self.assertNotIn('[L1-10 宽区间', out)
        # --max-range 5：两个区间都压缩为首尾
        proc = self.run_tool('--id', 't1', '--max-range', '5')
        out = proc.stdout.split('\n')
        self.assertIn('   [L1-9 宽区间 9 行，只印首尾]', out)
        i9 = out.index('   [L1-9 宽区间 9 行，只印首尾]')
        self.assertTrue(out[i9 + 1].startswith('   L1('))
        self.assertTrue(out[i9 + 2].startswith('   L9('))
        self.assertIn('   [L1-10 宽区间 10 行，只印首尾]', out)

    def test_truncation_marker(self):
        proc = self.run_tool('--id', 't1', '--width', '10')
        out = proc.stdout.split('\n')
        hit = [l for l in out if l.startswith('   L8(')]
        self.assertGreaterEqual(len(hit), 1)  # L1-9 与 L1-10 区间都会经过 L8
        for h in hit:
            self.assertTrue(h.endswith('…[截]'))
            self.assertTrue(h.startswith(
                '   L8(%dB): long xxxxx' % len(('long ' + 'x' * 80).encode('utf-8'))))

    def test_map_heading_flag(self):
        proc = self.run_tool('--id', 't1', '--map')
        out = proc.stdout.split('\n')
        self.assertIn('- L1-2 头部\tMAP OK', out)      # L1 是 H1 标题行
        self.assertIn('- L3 小节起点\tMAP OK', out)    # L3 是 H2 标题行
        self.assertIn('- L7 非标题起点\tMAP NOT_HEADING', out)
        # 不加 --map 时不打印 MAP 行
        proc = self.run_tool('--id', 't1')
        self.assertNotIn('- L3 小节起点\tMAP OK', proc.stdout)

    def test_all_and_unknown_id(self):
        proc = self.run_tool('--all')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('== t1 src=', proc.stdout)
        proc = self.run_tool('--id', 'no-such-id')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('!! unknown id: no-such-id', proc.stdout)
        # 缺 digest
        os.remove(os.path.join(self.root, '_kb', 'digest', 't1.md'))
        proc = self.run_tool('--id', 't1')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('!! digest missing:', proc.stdout)


if __name__ == '__main__':
    unittest.main()
