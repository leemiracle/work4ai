#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_imports_truth.py — imports_truth.py 嵌套包根解析的单测（model-ops T13）。

用 importlib.util.spec_from_file_location 按路径加载 pipeline-bin 里的脚本
（顶层读 UA_REPO 定仓根，加载前设置）。三组夹具各一条：
(a) 嵌套 vendored 包根（真上级目录有 __init__.py）不劫持树外文件的裸包名
    导入——`from pkg import x` 零候选 ⇒ 不进 MISSING（修前会待补 1）；
(b) src/ 布局仓：非嵌套包根仍是候选根，仓根脚本的 `from pkg import x` ⇒ TRUE；
(c) vendored 树内部：相对导入与裸包名导入按源文件自身包根解析 ⇒ 都 TRUE。
"""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

TOOL = "~/ai/pipeline-bin/understand/imports_truth.py"


def load_tool(repo):
    """按路径加载 imports_truth（顶层读 UA_REPO），返回模块对象。"""
    old = os.environ.get('UA_REPO')
    os.environ['UA_REPO'] = repo
    try:
        spec = importlib.util.spec_from_file_location('imports_truth_t13', TOOL)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        if old is None:
            os.environ.pop('UA_REPO', None)
        else:
            os.environ['UA_REPO'] = old


def run_main(repo):
    mod = load_tool(repo)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod.main()
    return buf.getvalue()


class TestImportsTruthNestedRoots(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='it-')
        self.repo = os.path.join(self.dir, 'repo')
        self.inter = os.path.join(self.repo, '.understand-anything',
                                  'intermediate')
        os.makedirs(self.inter)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, rel, text):
        fp = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, 'w', encoding='utf-8') as fh:
            fh.write(text)

    def batch(self, paths, edges):
        nodes = [{'id': 'file:' + p} for p in paths]
        es = [{'source': 'file:' + a, 'target': 'file:' + b,
               'type': 'imports'} for a, b in edges]
        with open(os.path.join(self.inter, 'batch-1.json'), 'w',
                  encoding='utf-8') as fh:
            json.dump({'nodes': nodes, 'edges': es}, fh, ensure_ascii=False)

    MISSING_LINE_HEAD = ('===== MISSING import 语句×名字 的全部候选目标'
                         '与源文件间无任何边：待补 ')

    def test_vendored_nested_root_not_hijacking(self):
        # (a) a/pkg 与 a/vendor/src/pkg 同名包；a/use.py 的裸 `from pkg import x`
        #     不该解析到嵌套 vendored 根（其真上级 a/vendor/ 有 __init__.py）
        self.write('a/__init__.py', '')
        self.write('a/pkg/__init__.py', 'x = 1\n')
        self.write('a/vendor/__init__.py', '')
        self.write('a/vendor/src/pkg/__init__.py', 'x = 2\n')
        self.write('a/use.py', 'from pkg import x\n')
        self.batch(['a/__init__.py', 'a/pkg/__init__.py',
                    'a/vendor/__init__.py', 'a/vendor/src/pkg/__init__.py',
                    'a/use.py'], [])
        out = run_main(self.repo)
        line = [ln for ln in out.split('\n')
                if ln.startswith(self.MISSING_LINE_HEAD)]
        self.assertEqual(line[-1], self.MISSING_LINE_HEAD + '0 =====',
                         '嵌套 vendored 根不应把裸包名导进 MISSING：\n' + out)
        self.assertNotIn('a/vendor/src/pkg', out)

    def edge_line(self, out):
        return [ln for ln in out.split('\n')
                if ln.startswith('imports 边（两端均为扫描集 py 文件）')][-1]

    def test_src_layout_repo_root_script_true(self):
        # (b) cli.py 在仓根、包在 src/（src/ 不带 __init__.py ⇒ 非嵌套包根）
        self.write('cli.py', 'from pkg import x\n')
        self.write('src/pkg/__init__.py', 'x = 1\n')
        self.batch(['cli.py', 'src/pkg/__init__.py'],
                   [('cli.py', 'src/pkg/__init__.py')])
        out = run_main(self.repo)
        self.assertEqual(self.edge_line(out),
                         'imports 边（两端均为扫描集 py 文件）1 | TRUE=1')
        self.assertIn('待补 0 =====', out)

    def test_vendored_tree_internal_imports_true(self):
        # (c) vendored 树内部：相对导入与裸包名按源文件自身包根解析
        self.write('a/__init__.py', '')
        self.write('a/vendor/__init__.py', '')
        self.write('a/vendor/src/pkg/__init__.py', 'x = 1\n')
        self.write('a/vendor/src/pkg/k.py', 'y = 2\n')
        self.write('a/vendor/src/pkg/m.py',
                   'from . import x\nfrom pkg.k import y\n')
        self.batch(['a/__init__.py', 'a/vendor/__init__.py',
                    'a/vendor/src/pkg/__init__.py', 'a/vendor/src/pkg/k.py',
                    'a/vendor/src/pkg/m.py'],
                   [('a/vendor/src/pkg/m.py', 'a/vendor/src/pkg/__init__.py'),
                    ('a/vendor/src/pkg/m.py', 'a/vendor/src/pkg/k.py')])
        out = run_main(self.repo)
        self.assertEqual(self.edge_line(out),
                         'imports 边（两端均为扫描集 py 文件）2 | TRUE=2')
        self.assertIn('待补 0 =====', out)


if __name__ == '__main__':
    unittest.main()
