#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_linecount_check.py — linecount_check.py 单元测试（model-ops T12）。

临时目录造三个文件（带尾换行／不带／空）＋一个 100 行文件＋图夹具：
+1 型 ⇒ FAIL 且退出码 1；相等 ⇒ PASS；类长度（N 与真实、真实+1 都不等）⇒ WARN
不致 FAIL；空文件 0 行；--write 只改 +1 型、备份存在、WARN／ok 节点不动；
写后再查 ⇒ 恢复 PASS。前 120 字符外的「N 行」不取。
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/linecount_check.py"


def node(nid, ntype, summary, path=None):
    return {"id": nid, "type": ntype, "name": nid.rsplit(':', 1)[-1],
            "filePath": path or nid.split(':', 2)[1],
            "summary": summary, "tags": ["t"], "complexity": "simple"}


def graph(path, nodes):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump({"nodes": nodes, "edges": []}, fh, ensure_ascii=False)


def read_summary(path, nid):
    with open(path, encoding='utf-8') as fh:
        for n in json.load(fh)['nodes']:
            if n['id'] == nid:
                return n['summary']
    return None


class TestLinecountCheck(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='lc-')
        self.repo = os.path.join(self.dir, 'repo')
        os.makedirs(os.path.join(self.repo, 'src'))
        with open(os.path.join(self.repo, 'src', 'a.py'), 'wb') as fh:
            fh.write(b"x = 1\n")                    # 1 行，带尾换行
        with open(os.path.join(self.repo, 'src', 'b.py'), 'wb') as fh:
            fh.write(b"x = 1")                      # 1 行，无尾换行
        with open(os.path.join(self.repo, 'src', 'c.py'), 'wb') as fh:
            fh.write(b"")                           # 空文件 0 行
        with open(os.path.join(self.repo, 'src', 'd.py'), 'wb') as fh:
            fh.write(b"line\n" * 100)               # 100 行
        self.graph = os.path.join(self.dir, 'graph.json')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_tool(self, *extra):
        return subprocess.run(
            [sys.executable, '-B', '-W', 'ignore', TOOL]
            + list(extra) + [self.repo, self.graph],
            capture_output=True, text=True, encoding='utf-8')

    def test_plus1_fails(self):
        # claimed=2、真实=1（split('\n') 口径多算）⇒ +1 型 FAIL、退出码 1
        graph(self.graph, [
            node('file:src/a.py', 'file', '模块（2 行）,提供常量。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout.split('\n')
        self.assertIn('FAIL\tgraph.json\tfile:src/a.py\tLINECOUNT_PLUS1\t'
                      'claimed=2 real=1', out)
        self.assertIn('LINECOUNT result=FAIL files=1 ok=0 plus1=1 warn=0', out)

    def test_equal_passes(self):
        graph(self.graph, [
            node('file:src/b.py', 'file', '（1 行）单行文件。'),
            node('file:src/d.py', 'file', '（100 行）百行文件。'),
            node('file:src/c.py', 'file', '（0 行）空文件。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        out = proc.stdout.split('\n')
        self.assertNotIn('FAIL', proc.stdout)
        self.assertIn('LINECOUNT result=PASS files=1 ok=3 plus1=0 warn=0', out)

    def test_class_length_warn_only(self):
        # claimed=60、真实=100：类长度主张 ⇒ WARN，不致 FAIL
        graph(self.graph, [
            node('file:src/d.py', 'file', '核心类（60 行）实现。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tgraph.json\tfile:src/d.py\tLINECOUNT_MISMATCH\t'
                      'claimed=60 real=100', out)
        self.assertIn('LINECOUNT result=PASS files=1 ok=0 plus1=0 warn=1', out)

    def test_empty_file_plus1(self):
        # 空文件真实 0 行，写「（1 行）」也是 +1 型
        graph(self.graph, [
            node('file:src/c.py', 'file', '（1 行）占位。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout.split('\n')
        self.assertIn('FAIL\tgraph.json\tfile:src/c.py\tLINECOUNT_PLUS1\t'
                      'claimed=1 real=0', out)
        self.assertIn('LINECOUNT result=FAIL files=1 ok=0 plus1=1 warn=0', out)

    def test_beyond_120_chars_ignored(self):
        # 第一个「N 行」在 120 字符窗内才取；窗外的不数
        summary = '本文件实现若干工具函数。' * 12 + '（999 行）'
        graph(self.graph, [node('file:src/b.py', 'file', summary)])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('LINECOUNT result=PASS files=1 ok=0 plus1=0 warn=0', out)

    def test_write_fixes_plus1_only(self):
        graph(self.graph, [
            node('file:src/a.py', 'file', '模块（2 行）,提供常量。'),   # +1 → 修
            node('file:src/d.py', 'file', '核心类（60 行）实现。'),     # WARN → 不动
            node('file:src/b.py', 'file', '（1 行）单行文件。'),        # ok → 不动
        ])
        with open(self.graph, encoding='utf-8') as fh:
            original = fh.read()
        proc = self.run_tool('--write')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        # +1 型被修回真实值；WARN 与 ok 节点原样
        self.assertEqual(read_summary(self.graph, 'file:src/a.py'),
                         '模块（1 行）,提供常量。')
        self.assertEqual(read_summary(self.graph, 'file:src/d.py'),
                         '核心类（60 行）实现。')
        self.assertEqual(read_summary(self.graph, 'file:src/b.py'),
                         '（1 行）单行文件。')
        # 备份存在且等于写前内容
        bak = self.graph + '.bak-linecount'
        self.assertTrue(os.path.isfile(bak))
        with open(bak, encoding='utf-8') as fh:
            self.assertEqual(fh.read(), original)
        # 写后再查：恢复 PASS（修复后的 a.py 计入 ok）
        proc2 = self.run_tool()
        self.assertEqual(proc2.returncode, 0, proc2.stdout)
        self.assertIn('LINECOUNT result=PASS files=1 ok=2 plus1=0 warn=1',
                      proc2.stdout.split('\n'))

    def test_write_clean_graph_makes_no_backup(self):
        # 没有 +1 型时 --write 不写盘也不留备份（幂等：不产生新文件）
        graph(self.graph, [
            node('file:src/b.py', 'file', '（1 行）单行文件。'),
        ])
        proc = self.run_tool('--write')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertFalse(os.path.exists(self.graph + '.bak-linecount'))
        self.assertFalse(os.path.exists(self.graph + '.tmp'))
        self.assertEqual(read_summary(self.graph, 'file:src/b.py'),
                         '（1 行）单行文件。')


if __name__ == '__main__':
    unittest.main()
