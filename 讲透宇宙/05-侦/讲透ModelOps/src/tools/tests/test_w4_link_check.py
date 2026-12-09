#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_w4_link_check.py — w4_link_check.py 单元测试。

自建临时目录（tempfile.mkdtemp）：好链／坏链／带锚点／外链忽略。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/w4_link_check.py"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


class TestW4LinkCheck(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='wlc-')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_tool(self, readme):
        return subprocess.run([sys.executable, '-B', TOOL, readme],
                              capture_output=True, text=True, encoding='utf-8')

    def test_good_links_and_directory_links(self):
        write(os.path.join(self.dir, 'sub', 'page.md'), '# p\n')
        write(os.path.join(self.dir, 'sub', 'README.md'), '# r\n')
        write(os.path.join(self.dir, 'UNDERSTAND.md'), '# u\n')
        write(os.path.join(self.dir, 'README.md'), (
            '# t\n'
            '- [x](sub/page.md) 好链\n'
            '- [x](sub/README.md) 文件链\n'
            '- [x](sub/) 目录链\n'
            '- [x](UNDERSTAND.md)\n'))
        proc = self.run_tool(os.path.join(self.dir, 'README.md'))
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, 'LINKS total=4 broken=0\n')

    def test_broken_link_exit_one(self):
        write(os.path.join(self.dir, 'README.md'),
              '# t\n- [x](no/such.md)\n- [x](also-missing.md)\n')
        proc = self.run_tool(os.path.join(self.dir, 'README.md'))
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout,
                         'BROKEN\tno/such.md\nBROKEN\talso-missing.md\n'
                         'LINKS total=2 broken=2\n')

    def test_anchor_and_external_ignored(self):
        write(os.path.join(self.dir, 'sub', 'page.md'), '# p\n')
        write(os.path.join(self.dir, 'README.md'), (
            '# t\n'
            '- [节](#section) 纯锚点忽略\n'
            '- [页](sub/page.md#head) 带锚点查文件\n'
            '- [外](https://example.com/a) 外链忽略\n'
            '- [外2](http://example.com/b) 外链忽略\n'))
        proc = self.run_tool(os.path.join(self.dir, 'README.md'))
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, 'LINKS total=1 broken=0\n')

    def test_anchor_stripped_target_still_checked(self):
        write(os.path.join(self.dir, 'README.md'),
              '# t\n- [x](ghost.md#head) 锚点剥掉后文件仍不存在\n')
        proc = self.run_tool(os.path.join(self.dir, 'README.md'))
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, 'BROKEN\tghost.md\nLINKS total=1 broken=1\n')


if __name__ == '__main__':
    unittest.main()
