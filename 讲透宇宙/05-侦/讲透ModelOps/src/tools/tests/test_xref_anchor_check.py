#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_xref_anchor_check.py — xref_anchor_check.py 单元测试。

自建临时目录（tempfile.mkdtemp），不依赖、不读写任何真实数据；
覆盖 OK／文件不存在／越界／a>b／绝对路径五种、一个括号内多锚（省略路径的继承、
各自带路径、中文逗号、解析不了的 WARN UNPARSED、无可沿用路径的 WARN NO_PATH）、
缺 line_root 的 WARN、末行汇总格式。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/xref_anchor_check.py"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


SRC = "one\ntwo\nthree\nfour\n"          # 4 行
SRC2 = "第一行\n第二行\n"                  # 2 行


def make_card(line_root, body):
    fm = ''
    if line_root is not None:
        fm = '---\nunit: c\ntitle: t\ntype: card\nline_root: %s\n---\n' % line_root
    return fm + body


class TestXrefAnchorCheck(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='xac-')
        self.src_dir = os.path.join(self.dir, 'src')
        write(os.path.join(self.src_dir, 'a.py'), SRC)
        write(os.path.join(self.src_dir, 'sub', 'b.md'), SRC2)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def card(self, name, text):
        p = os.path.join(self.dir, name)
        write(p, text)
        return p

    def run_tool(self, *args):
        return subprocess.run([sys.executable, '-B', TOOL] + list(args),
                              capture_output=True, text=True, encoding='utf-8')

    def test_ok_and_show(self):
        card = self.card('ok.md', make_card(
            self.src_dir,
            "# 卡\n见〔a.py:L2〕与〔sub/b.md:L1-2〕。\n"))
        proc = self.run_tool('--show', '--width', '40', card)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertIn('OK\tok.md\ta.py:L2\t3', out)   # 'two' = 3B
        self.assertIn('OK\tok.md\tsub/b.md:L1-2\t9', out)  # '第一行' = 9B
        self.assertIn('   L1: 第一行', out)
        self.assertIn('   L2: 第二行', out)
        self.assertEqual(out[-2], 'ANCHOR result=PASS total=2 fail=0 cards=1')

    def test_fail_modes(self):
        card = self.card('bad.md', make_card(
            self.src_dir,
            "〔a.py:L9〕〔nope.py:L1〕〔a.py:L5-3〕〔a.py:L3-99〕\n"))
        proc = self.run_tool(card)
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout.split('\n')
        self.assertIn('FAIL\tbad.md\ta.py:L9\t-\tOUT_OF_RANGE(max=4)', out)
        self.assertIn('FAIL\tbad.md\tnope.py:L1\t-\tNO_FILE', out)
        self.assertIn('FAIL\tbad.md\ta.py:L5-3\t-\tBAD_RANGE', out)
        self.assertIn('FAIL\tbad.md\ta.py:L3-99\t-\tOUT_OF_RANGE(max=4)', out)
        self.assertEqual(out[-2], 'ANCHOR result=FAIL total=4 fail=4 cards=1')

    def test_absolute_path_anchor(self):
        abs_target = os.path.join(self.dir, 'elsewhere', 'c.txt')
        write(abs_target, 'X\nY\n')
        card = self.card('abs.md', make_card(
            self.src_dir, "〔%s:L2〕\n" % abs_target))
        proc = self.run_tool(card)
        self.assertEqual(proc.returncode, 0)
        self.assertIn('OK\tabs.md\t%s:L2\t1' % abs_target, proc.stdout)
        # 相对路径以 / 开头按绝对路径处理
        card2 = self.card('abs2.md', make_card(self.src_dir,
                                               "〔%s:L1-2〕\n" % abs_target))
        proc = self.run_tool(card2)
        self.assertEqual(proc.returncode, 0)
        self.assertIn('OK\tabs2.md\t%s:L1-2\t1' % abs_target, proc.stdout)

    def test_no_line_root_and_no_anchor_warn(self):
        no_root = self.card('n1.md', make_card(None, "〔a.py:L2〕\n"))
        no_anchor = self.card('n2.md', make_card(self.src_dir, "没有锚\n"))
        proc = self.run_tool(no_root, no_anchor)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tn1.md\tNO_LINE_ROOT', out)
        self.assertIn('WARN\tn2.md\tNO_ANCHORS', out)
        self.assertEqual(out[-2], 'ANCHOR result=PASS total=0 fail=0 cards=2')

    def test_truncation_in_show(self):
        long_line = 'z' * 100 + '\n'
        write(os.path.join(self.src_dir, 'long.txt'), long_line)
        card = self.card('tr.md', make_card(self.src_dir, "〔long.txt:L1〕\n"))
        proc = self.run_tool('--show', '--width', '10', card)
        self.assertIn('   L1: zzzzzzzzzz…[截]', proc.stdout)

    def test_multi_anchor_inherit_and_mixed_paths(self):
        # 真实卡里的形态：〔PROGRESS.md:L18-19, L39〕（后项省略路径沿用前项）
        write(os.path.join(self.src_dir, 'PROGRESS.md'),
              ''.join('line%d\n' % i for i in range(1, 51)))
        card = self.card('multi.md', make_card(
            self.src_dir,
            "〔PROGRESS.md:L18-19, L39〕〔sub/b.md:L1-2, a.py:L3〕\n"))
        proc = self.run_tool(card)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        self.assertIn('OK\tmulti.md\tPROGRESS.md:L18-19\t6', out)  # 'line18'=6B
        self.assertIn('OK\tmulti.md\tPROGRESS.md:L39\t6', out)
        self.assertIn('OK\tmulti.md\tsub/b.md:L1-2\t9', out)
        self.assertIn('OK\tmulti.md\ta.py:L3\t5', out)             # 'three'=5B
        self.assertEqual(out[-2], 'ANCHOR result=PASS total=4 fail=0 cards=1')

    def test_multi_anchor_chinese_comma_and_per_item_check(self):
        # 中文逗号分隔；且逐项检查——同括号内一好一坏，坏项单独 FAIL
        card = self.card('cm.md', make_card(
            self.src_dir, "〔a.py:L1，L2〕〔a.py:L2, L9〕\n"))
        proc = self.run_tool(card)
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout.split('\n')
        self.assertIn('OK\tcm.md\ta.py:L1\t3', out)
        self.assertIn('OK\tcm.md\ta.py:L2\t3', out)
        self.assertIn('FAIL\tcm.md\ta.py:L9\t-\tOUT_OF_RANGE(max=4)', out)
        self.assertEqual(out[-2], 'ANCHOR result=FAIL total=4 fail=1 cards=1')

    def test_multi_anchor_unparsed_and_no_path_warn(self):
        card = self.card('un.md', make_card(
            self.src_dir, "〔a.py:L2, 看不懂的项, L3〕〔L1〕\n"))
        proc = self.run_tool(card)
        self.assertEqual(proc.returncode, 0)          # WARN 不算 FAIL
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tun.md\tUNPARSED\t看不懂的项', out)
        self.assertIn('WARN\tun.md\tNO_PATH\tL1', out)
        self.assertNotIn('WARN\tun.md\tNO_ANCHORS', out)  # 卡内尚有可解析锚
        self.assertIn('OK\tun.md\ta.py:L2\t3', out)
        self.assertIn('OK\tun.md\ta.py:L3\t5', out)
        self.assertEqual(out[-2], 'ANCHOR result=PASS total=2 fail=0 cards=1')

    def test_real_cust_examples_shape(self):
        # 真实卡（experience/exp-offline-vllm-deploy.md）的四种括号形态
        root = os.path.join(self.dir, 'cust')
        write(os.path.join(root, 'PROGRESS.md'),
              ''.join('p%d\n' % i for i in range(1, 201)))
        write(os.path.join(root, '一键部署脚本', 'README.md'),
              ''.join('r%d\n' % i for i in range(1, 31)))
        card = self.card('cn.md', make_card(
            root,
            "〔PROGRESS.md:L18-19, L39〕〔一键部署脚本/README.md:L4, PROGRESS.md:L29〕"
            "〔PROGRESS.md:L112-114〕〔PROGRESS.md:L66-69, L74〕\n"))
        proc = self.run_tool(card)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.split('\n')
        for expect in ('PROGRESS.md:L18-19', 'PROGRESS.md:L39',
                       '一键部署脚本/README.md:L4', 'PROGRESS.md:L29',
                       'PROGRESS.md:L112-114', 'PROGRESS.md:L66-69',
                       'PROGRESS.md:L74'):
            self.assertTrue(any(l.startswith('OK\tcn.md\t' + expect + '\t')
                                for l in out), expect)
        self.assertEqual(out[-2], 'ANCHOR result=PASS total=7 fail=0 cards=1')


if __name__ == '__main__':
    unittest.main()
