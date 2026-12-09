#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_w4_readme.py — w4_readme.py 单元测试。

自建临时目录（tempfile.mkdtemp）造最小 catalog 与单元目录，不依赖、不读写
任何真实数据；覆盖：四层标题齐全、understand 状态列追加、幂等（跳过生成时间行）、
缺产物写「未生成」。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/w4_readme.py"

CATALOG_HEADER = ("slug\tfamily\tsubfamily\tname\tkind\tstars\tlicense\t"
                  "pushed_at\tarchived\tfork\tmethod\tconfidence\tlocal_status\t"
                  "commit\tdw_status\tdw_unit\tgraph\tflags\tnote")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


class TestW4Readme(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='w4r-')
        self.root = os.path.join(self.dir, 'root')
        self.group = os.path.join(self.dir, 'group')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_tool(self):
        return subprocess.run(
            [sys.executable, '-B', TOOL,
             '--root', self.root, '--group', self.group],
            capture_output=True, text=True, encoding='utf-8')

    def build_fixture(self, with_products=True):
        g = self.group
        # 单元：u1=DeepWiki＋understand 全链；u2=repo-docs（无 understand）
        write(os.path.join(g, 'o_u1', 'deepwiki', 'INDEX.md'),
              '# idx\n\n结构 3 页\n')
        write(os.path.join(g, 'o_u1', 'onboarding', 'ONBOARDING.md'), '# ob\n')
        write(os.path.join(g, 'o_u2', 'repo-docs', '_filelist.txt'),
              'a.md\nb.md\n')
        write(os.path.join(g, 'UNDERSTAND.md'),
              '# u\n\n| 仓 | 名 | 图谱 | 文档 | 源件 | 单元目录 |\n|---|---|---|---|---|---|\n'
              '| aa/bb | B | 120 / 340 / 14 / 14（validator 0 issues） | '
              'ONBOARDING 8 节＋explain 6 篇 | `src/x.md` | `o_u1` |\n'
              '| dd/ee | E | 50 / 60 / 14 / 14（validator 0 issues） | '
              '⏳ 图谱已 finalize，DOCS 未做 | — | 待建 |\n')
        rows = [
            'aa/bb\tf1\ts1\tUnitOne\tlib\t10\tMIT\t2026-01-01\t\t\tprobe\tok\t'
            'clone\tabc\tTRUE_100\t%s/o_u1\t\t\t' % g,
            'cc/dd\tf1\ts1\tUnitTwo\tlib\t5\tMIT\t2026-01-01\t\t\tprobe\tok\t'
            'clone\tdef\tREPO_DOCS\t%s/o_u2\t\t\t' % g,
            'ee/ff\tf1\ts1\tUnitOld\tlib\t2\tMIT\t2026-01-01\t\t\tprobe\tok\t'
            'clone\tfff\tEXISTS\t%s/../other\t\t\t' % g,
            'gg/hh\tf1\ts1\tUnitNone\tlib\t1\tMIT\t2026-01-01\t\t\tprobe\tok\t'
            'missing\t\tNOT_INDEXED\tmissing\t\t\t',
        ]
        write(os.path.join(self.root, 'catalog.tsv'),
              CATALOG_HEADER + '\n' + '\n'.join(rows) + '\n')
        if with_products:
            write(os.path.join(self.root, '模型操作手册.md'),
                  '# 手册\n\n## 一\n\n## 二\n')
            write(os.path.join(self.root, 'research', 'card-01.md'), '# c\n')
            write(os.path.join(self.root, '_kb', 'digest', 'd1.md'), '# d\n')
            write(os.path.join(self.root, '_kb', 'INDEX.tsv'),
                  'id\tunit\ttitle\nx\ty\tz\n')
            write(os.path.join(self.root, '_kb', 'XREF.tsv'),
                  'xid\tkind\na\tb\n')
            write(os.path.join(self.root, '_kb', 'REPO-INDEX.tsv'),
                  'slug\tfamily\na\tb\n')

    def read_readme(self):
        with open(os.path.join(self.group, 'README.md'), encoding='utf-8') as fh:
            return fh.read()

    def test_four_layer_titles_and_understand_append(self):
        self.build_fixture(with_products=True)
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = self.read_readme()
        lines = text.split('\n')
        # 四层入口标题按序齐全
        for title in ('## 怎么用（两种读者，两条路）', '## 状态表', '## 目录',
                      '## 1. 知识单元清单（DeepWiki／repo-docs）',
                      '## 2. understand 图谱与精讲',
                      '## 3. 既有单元跨组引用'):
            self.assertIn(title, lines)
        idx = [lines.index(t) for t in ('## 怎么用（两种读者，两条路）',
                                        '## 状态表', '## 目录',
                                        '## 1. 知识单元清单（DeepWiki／repo-docs）',
                                        '## 2. understand 图谱与精讲',
                                        '## 3. 既有单元跨组引用')]
        self.assertEqual(idx, sorted(idx))
        # understand 全链单元：产物列追加 / 图谱精讲、状态列追加＋understand
        self.assertIn('DeepWiki 3 页 / 图谱精讲', text)
        self.assertIn('✅100%＋understand', text)
        # 无 onboarding 的单元不追加
        self.assertIn('repo-docs 2 文件 | docs |', text)
        # §2 链接列表与 UNDERSTAND.md 链接
        self.assertIn('[UNDERSTAND.md](UNDERSTAND.md)', text)
        self.assertIn('- [o_u1](o_u1/)', text)
        # 状态表现算数字（手册 2 节、digest 1、INDEX 1 行数据等）
        self.assertIn('（2 节）', text)
        self.assertIn('digest 1 份 · INDEX.tsv 1 行', text)
        # understand 行：全链／仅图谱分开现算，节点／边为全部行合计（120+50／340+60）
        self.assertIn('全链 1 仓 · 仅图谱 1 仓 · 合计节点 170n／边 400e', text)

    def test_idempotent_rerun(self):
        self.build_fixture(with_products=True)
        self.run_tool()
        first = self.read_readme().split('\n')
        self.run_tool()
        second = self.read_readme().split('\n')
        strip = lambda ls: [l for l in ls if not l.startswith('> 生成时间')]
        self.assertEqual(strip(first), strip(second))

    def test_redact_table_applied(self):
        # fixture 带替换表：EXISTS 行的绝对路径被字面替换，全文不再含原文
        self.build_fixture(with_products=True)
        write(os.path.join(self.root, 'tools', 'mirror-redact.tsv'),
              '# 表头注释\n~\t~\nnot/present\tzzz\n')
        # 把跨组引用行改成真实形态的绝对路径
        cat = os.path.join(self.root, 'catalog.tsv')
        with open(cat, encoding='utf-8') as fh:
            text = fh.read()
        with open(cat, 'w', encoding='utf-8') as fh:
            fh.write(text.replace(self.group + '/../other',
                                  '~/ai/work4ai/other-group/x'))
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        readme = self.read_readme()
        self.assertIn('~/ai/work4ai/other-group/x', readme)
        self.assertNotIn('~', readme)

    def test_missing_products_write_weishengcheng(self):
        self.build_fixture(with_products=False)
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = self.read_readme()
        self.assertIn('未生成', text)
        self.assertIn('未生成', text.split('## 目录')[0])  # 状态表里有未生成
        # 手册缺 → 怎么用表也标未生成
        seg = text.split('## 状态表')[0]
        self.assertIn('未生成', seg)


if __name__ == '__main__':
    unittest.main()
