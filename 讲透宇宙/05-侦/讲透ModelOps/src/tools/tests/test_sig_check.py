#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_sig_check.py — sig_check.py 单元测试。

临时目录造一个 .py（模块级函数、方法、嵌套闭包、装饰器、同名重复定义）＋批产物
夹具：参数表全对 ⇒ PASS；参数表含不存在的名字 ⇒ PARAM_NOT_IN_DEF 且退出码 1；
反引号代码跨度里的 `5e-2` 不在行段 ⇒ CONST_NOT_IN_RANGE（WARN 不致 FAIL）；
年份豁免；id 指向不存在的定义 ⇒ unresolved；同名重复定义并集语义；类节点走
检查二；常量降噪四条：行号豁免（L44-47／:N 锚／第 N 行）、中文量词与「第约共
近超逾」豁免、数字只认代码语境、反引号跨度不参与常量检查。
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/sig_check.py"

SRC = (
    "import functools\n"
    "\n"
    "\n"
    "def plain(alpha, beta=1.0):\n"
    "    return alpha + beta\n"
    "\n"
    "\n"
    "@functools.lru_cache()\n"
    "def decorated(gamma):\n"
    "    return gamma * 2\n"
    "\n"
    "\n"
    "class Widget:\n"
    "    def __init__(self, size):\n"
    "        self.size = size\n"
    "\n"
    "    def process(self, data, scale=0.5):\n"
    "        def inner(tmp):\n"
    "            return tmp * scale\n"
    "        return inner(data)\n"
    "\n"
    "\n"
    "def keep_cs(eps=1e-8):\n"
    "    return eps\n"
    "\n"
    "\n"
    "def collate_fn(batch, key=lambda x: x, pat=r\"[A-Z]+\"):\n"
    "    return key(batch) and pat\n"
    "\n"
    "\n"
    "def gsm_filter(regex_pattern: str = r\"#### (\\-?[0-9\\.\\,]+)\",\n"
    "               fallback: str = \"[invalid]\"):\n"
    "    return regex_pattern, fallback\n"
    "\n"
    "\n"
    "def twice(x):\n"
    "    return x * 2\n"
    "\n"
    "\n"
    "def twice(y):\n"
    "    return y + 65536\n"
)


def node(nid, ntype, summary):
    return {"id": nid, "type": ntype, "name": nid.rsplit(':', 1)[-1],
            "filePath": nid.split(':', 2)[1], "lineRange": [1, 1],
            "summary": summary, "tags": ["t"], "complexity": "simple"}


def part(path, nodes):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump({"nodes": nodes, "edges": []}, fh)


class TestSigCheck(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='sig-')
        self.repo = os.path.join(self.dir, 'repo')
        os.makedirs(os.path.join(self.repo, 'src'))
        with open(os.path.join(self.repo, 'src', 'mod.py'), 'w',
                  encoding='utf-8') as fh:
            fh.write(SRC)
        self.part = os.path.join(self.dir, 'batch-1.json')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_tool(self):
        return subprocess.run(
            [sys.executable, '-B', '-W', 'ignore', TOOL,
             '--repo', self.repo, self.part],
            capture_output=True, text=True, encoding='utf-8')

    def test_all_good_passes(self):
        part(self.part, [
            node('function:src/mod.py:plain', 'function',
                 '(alpha, beta) 相加。'),
            node('function:src/mod.py:Widget.process', 'function',
                 '(data, scale, inner) 内嵌闭包。'),
            node('function:src/mod.py:twice', 'function', '(x, y) 并集。'),
            node('class:src/mod.py:Widget', 'class', '2019 年就有了的类。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        out = proc.stdout.split('\n')
        self.assertNotIn('PARAM_NOT_IN_DEF', proc.stdout)
        self.assertNotIn('CONST_NOT_IN_RANGE', proc.stdout)
        self.assertIn('SIG result=PASS files=1 nodes=4 checked=3 param_bad=0 '
                      'const_warn=0 unresolved=0', out)

    def test_param_not_in_def_fails(self):
        part(self.part, [
            node('function:src/mod.py:plain', 'function',
                 '(pre, post, q_mask, labels, correction=1.0) KL。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout.split('\n')
        for name in ('pre', 'post', 'q_mask', 'labels', 'correction'):
            self.assertIn('FAIL\tfunction:src/mod.py:plain\t'
                          'PARAM_NOT_IN_DEF\t%s\talpha, beta' % name, out)
        self.assertIn('SIG result=FAIL files=1 nodes=1 checked=1 param_bad=1 '
                      'const_warn=0 unresolved=0', out)

    def test_const_not_in_range_is_warn_only(self):
        part(self.part, [
            node('function:src/mod.py:decorated', 'function',
                 '(gamma) 系数 `5e-2`。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0)      # WARN 不致 FAIL
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tfunction:src/mod.py:decorated\t'
                      'CONST_NOT_IN_RANGE\t5e-2\tgamma', out)
        self.assertIn('SIG result=PASS files=1 nodes=1 checked=1 param_bad=0 '
                      'const_warn=1 unresolved=0', out)

    def test_const_in_range_and_exemptions(self):
        part(self.part, [
            # 2048 在 twice 第二定义行段内（并集行段）；反引号代码语境
            node('function:src/mod.py:twice', 'function', '(x) 常量 `65536`。'),
            # 年份豁免；0.5 紧跟 = 之后且在 process 的默认参行（def 行属行段）
            node('function:src/mod.py:Widget.process', 'function',
                 '(data) 2019 年引入，默认 scale=0.5。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('CONST_NOT_IN_RANGE', proc.stdout)
        self.assertIn('const_warn=0', proc.stdout.split('\n')[-2])

    def test_unresolved_definition(self):
        part(self.part, [
            node('function:src/mod.py:no_such_fn', 'function', '(x) 幽灵。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        out = proc.stdout.split('\n')
        self.assertIn('FAIL\tfunction:src/mod.py:no_such_fn\tUNRESOLVED\t'
                      '无该定义\t-', out)
        self.assertIn('SIG result=FAIL files=1 nodes=1 checked=0 param_bad=0 '
                      'const_warn=0 unresolved=1', out)

    def test_string_const_checked_on_class_node(self):
        part(self.part, [
            node('class:src/mod.py:Widget', 'class',
                 '持有 "ghost_field" 与系数=0.0625。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0)      # WARN 不致 FAIL
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tclass:src/mod.py:Widget\t'
                      'CONST_NOT_IN_RANGE\tghost_field\t-', out)
        self.assertIn('WARN\tclass:src/mod.py:Widget\t'
                      'CONST_NOT_IN_RANGE\t0.0625\t-', out)
        self.assertTrue(out[-2].split(' ')[-4:] and
                        'const_warn=1' in out[-2], out[-2])   # 按节点计

    def test_allow_list_exempts(self):
        allow_path = os.path.join(self.dir, 'allow.json')
        with open(allow_path, 'w', encoding='utf-8') as fh:
            json.dump({'0.0625': '论文常数，代码在别处'}, fh)
        part(self.part, [
            node('function:src/mod.py:plain', 'function', '(alpha) 系数=0.0625。'),
        ])
        proc = subprocess.run(
            [sys.executable, '-B', '-W', 'ignore', TOOL,
             '--repo', self.repo, '--allow', allow_path, self.part],
            capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('CONST_NOT_IN_RANGE', proc.stdout)

    # —— 常量降噪四条 ——

    def test_line_number_exemption(self):
        # L44-47／path:N／:N 锚／第 N 行——全是行号主张，不算常量
        # （这些数字都不在 plain 行段里，若无豁免必 WARN）
        part(self.part, [
            node('function:src/mod.py:plain', 'function',
                 '(alpha) 首见 L44-47；锚 `cli.py:123` 与 `:9`；第 3 行。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('CONST_NOT_IN_RANGE', proc.stdout)
        self.assertIn('const_warn=0', proc.stdout.split('\n')[-2])

    def test_measure_word_exemption(self):
        # 数字后紧跟量词（个／步／层），或前是「共／约／近」——计数主张不算常量
        part(self.part, [
            node('function:src/mod.py:plain', 'function',
                 '(alpha) 共 3 个钩子、约 2048 步、近 16 层。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('CONST_NOT_IN_RANGE', proc.stdout)
        self.assertIn('const_warn=0', proc.stdout.split('\n')[-2])

    def test_number_only_in_code_context(self):
        # 512 前是空格＝叙述数字，不管；65536 紧跟 = 之后＝代码语境，要查
        part(self.part, [
            node('function:src/mod.py:plain', 'function',
                 '(alpha) 大小 512，阈值=65536。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0)      # WARN 不致 FAIL
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tfunction:src/mod.py:plain\t'
                      'CONST_NOT_IN_RANGE\t65536\talpha, beta', out)
        self.assertNotIn('\t512\t', proc.stdout)
        self.assertIn('const_warn=1', out[-2])

    def test_backtick_span_not_a_string(self):
        # 反引号跨度不参与常量检查：旧实现会把「`P` 作前缀（L44-47）；L52 …返回」
        # 当成一个引号串整体 WARN；新实现只看行号豁免后的数字与直引号串
        part(self.part, [
            node('function:src/mod.py:decorated', 'function',
                 '(gamma) `P` 作前缀（L44-47）；L52 调 compute_x，返回 `q`。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('CONST_NOT_IN_RANGE', proc.stdout)
        self.assertIn('const_warn=0', proc.stdout.split('\n')[-2])

    # —— T11a：科学计数法 ——

    def test_sci_notation_in_param_table(self):
        # 参数表里的 eps=1e-8：旧版把其中的 e 当标识符报 PARAM_NOT_IN_DEF
        part(self.part, [
            node('function:src/mod.py:keep_cs', 'function', '(eps=1e-8) 结构保持。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('PARAM_NOT_IN_DEF', proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('SIG result=PASS files=1 nodes=1 checked=1 param_bad=0 '
                      'const_warn=0 unresolved=0', out)

    def test_sci_notation_consts_still_checked(self):
        # 常量检查不受影响：tau=0.07 不在行段 ⇒ WARN；eps=1e-8 在 def 行 ⇒ 不报
        part(self.part, [
            node('function:src/mod.py:keep_cs', 'function',
                 '(eps) 步长 tau=0.07, eps=1e-8。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0)      # WARN 不致 FAIL
        out = proc.stdout.split('\n')
        self.assertIn('WARN\tfunction:src/mod.py:keep_cs\t'
                      'CONST_NOT_IN_RANGE\t0.07\teps', out)
        self.assertNotIn('\t1e-8\t', proc.stdout)
        self.assertIn('const_warn=1', out[-2])

    # —— T11c：lambda 关键字／raw-string 前缀／外层 self·cls ——

    def test_lambda_keyword_not_flagged(self):
        # 参数表逐字抄 def 行：key=lambda x: x 的 lambda 旧版被当标识符报
        # PARAM_NOT_IN_DEF（lm-eval Collator.__init__ 场景）；x 在体内名字里，不报
        part(self.part, [
            node('function:src/mod.py:collate_fn', 'function',
                 '(batch, key=lambda x: x) 取默认键。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('PARAM_NOT_IN_DEF', proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('SIG result=PASS files=1 nodes=1 checked=1 param_bad=0 '
                      'const_warn=0 unresolved=0', out)

    def test_raw_string_prefix_not_flagged(self):
        # 参数表抄 def 行的 raw-string 默认值：r"[A-Z]+" 的前缀 r 旧版被当标识符
        part(self.part, [
            node('function:src/mod.py:collate_fn', 'function',
                 '(pat=r"[A-Z]+") 正则模式。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('PARAM_NOT_IN_DEF', proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('SIG result=PASS files=1 nodes=1 checked=1 param_bad=0 '
                      'const_warn=0 unresolved=0', out)

    def test_raw_string_with_paren_truncated(self):
        # 参数表截取到第一个「)」落在 raw-string 内（lm-eval RegexFilter 场景）：
        # 引号串不闭合剥不掉，r" 的前缀+开引号要整段抹掉，串内容是纯符号无标识符
        part(self.part, [
            node('function:src/mod.py:gsm_filter', 'function',
                 '(self, regex_pattern: str = r"#### (\\-?[0-9\\.\\,]+)", '
                 'group_select: int = 0, fallback: str = "[invalid]") 取数。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('PARAM_NOT_IN_DEF', proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('SIG result=PASS files=1 nodes=1 checked=1 param_bad=0 '
                      'const_warn=0 unresolved=0', out)

    def test_outer_self_cls_not_flagged(self):
        # 嵌套闭包的参数表里写外层 self（体内未用到 ⇒ 不在名字集）属正常
        part(self.part, [
            node('function:src/mod.py:Widget.process.inner', 'function',
                 '(self, tmp) 内层闭包。'),
        ])
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn('PARAM_NOT_IN_DEF', proc.stdout)
        out = proc.stdout.split('\n')
        self.assertIn('SIG result=PASS files=1 nodes=1 checked=1 param_bad=0 '
                      'const_warn=0 unresolved=0', out)


if __name__ == '__main__':
    unittest.main()
