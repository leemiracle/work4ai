#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_kb_build_xref.py — kb_build_xref.py 单元测试。

自建临时语料根与临时 work4ai（tempfile.mkdtemp），不依赖、不读写任何真实数据；
全部通过 subprocess 调用工具本体，覆盖 CLI 解析、输出格式与退出码。
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data2/aiplus/model-ops/tools/kb_build_xref.py"

XREF_RULES_TSV = (
    "xid\tkind\tfamily\tname\tpath\tnote\n"
    "sk-demo\tskill\tA改造\tdemo-skill\t{skill_path}\t技能示范 note\n"
    "gp-demo\tgroup\t相邻·系统\t组目录\t{group_path}\t组目录示范\n"
)

FAMILY_RULES_TSV = (
    "order\tscope\tregex\tfamily\n"
    "10\ttext\tbar\tTFIRST\n"
    "20\ttext\tfoo\tTSECOND\n"
    "900\tdomain\tX域\tDX\n"
    "990\tdomain\t.*\tDOTHER\n"
)

CATALOG_TSV = (
    "slug\tfamily\tsubfamily\tname\tother_names\tkind\tstars\tlicense\t"
    "pushed_at\tarchived\tfork\tmethod\tconfidence\tlocal_status\tcommit\t"
    "dw_status\tdw_unit\tgraph\tflags\n"
    "owner/repo-a\tA\tpeft\tRepoA\t\t\t100\tMIT\t2026-01-01\t0\t0\tEXACT\t"
    "high\tclone\tabc123\tTRUE_100\t~/ai/work4ai/g/owner__repo-a\t"
    "/tmp/kg.json\t\n"
    "owner/repo-b\tB\t\tRepoB\t\t\t50\tMIT\t2026-01-02\t0\t0\tEXACT\t"
    "high\tclone\tdef456\tEXISTS\t~/ai/work4ai/other/unit-b\t\t\n"
)

UNDERSTAND_MD = (
    "# U\n\n"
    "| 仓 | commit | 图谱（节点/边/层/tour 步） | 文档 | 锚验收 | 单元目录 |\n"
    "|---|---|---|---|---|---|\n"
    "| owner/repo-a | abc123 | 181 / 403 / 14 / 14（validator 0） | "
    "ONBOARDING 8 节＋ explain 6 篇 | 804 锚 | [`owner__repo-a/`](owner__repo-a/) |\n"
    "| owner/repo-b | def456 | 100 / 200 / 12 / 12 | 图谱已 finalize，DOCS 未做 | — | "
    "待建（拟 `owner__repo-b/`） |\n"
    "| owner/repo-c | 111 | 10 / 20 / 8 / 8 | ONBOARDING 8 节＋ explain 3 篇 | 9 锚 | "
    "`owner__repo-c/`（备注） |\n"
)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def make_main_table(rows):
    lines = ["# 讲透总索引", "", "## 主表（按领域分组）", "",
             "| 领域 | 讲透单元 | GitHub slug | 页数 | 认知区 |",
             "|---|---|---|---|---|"]
    lines.extend(rows)
    lines.append("")
    lines.append("## 群组型单元速查")
    lines.append("| 组 | 内容 |")
    lines.append("|---|---|")
    lines.append("| G组 | 无链接行不应收录 |")
    return "\n".join(lines) + "\n"


def run_tool(root, work4ai):
    proc = subprocess.run(
        [sys.executable, '-B', TOOL, '--root', root, '--work4ai', work4ai],
        capture_output=True, text=True, encoding='utf-8')
    return proc


def read_rows(path):
    with open(path, 'r', encoding='utf-8') as fh:
        text = fh.read()
    lines = text.split('\n')
    return text, [l.split('\t') for l in lines if l != '']


class TestBuildXref(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='kbx-root-')
        self.w = tempfile.mkdtemp(prefix='kbx-w-')
        self.kb = os.path.join(self.root, '_kb')
        os.makedirs(os.path.join(self.kb, 'digest'), exist_ok=True)

        skill_path = os.path.join(self.root, 'skill.md')
        write(skill_path, '# skill\n')
        group_path = os.path.join(self.w, 'group-dir')
        write(os.path.join(group_path, 'README.md'), '# group\n')
        write(os.path.join(group_path, 'sub1', 'x.md'), 'x\n')

        write(os.path.join(self.kb, 'xref-rules.tsv'),
              XREF_RULES_TSV.format(skill_path=skill_path, group_path=group_path))
        write(os.path.join(self.kb, 'xref-family-rules.tsv'), FAMILY_RULES_TSV)
        write(os.path.join(self.root, 'catalog.tsv'), CATALOG_TSV)
        write(os.path.join(self.w, '讲透宇宙', '05-侦', '讲透ModelOps',
                          'UNDERSTAND.md'), UNDERSTAND_MD)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.rmtree(self.w, ignore_errors=True)

    def add_unit(self, domain, name, slug, pages, suffix='', exists=True):
        rel = '讲透宇宙/03-查/%s/deepwiki/INDEX.md' % name
        if exists:
            write(os.path.join(self.w, rel), '# idx\n')
        cell = '[%s](%s)%s' % (name, rel, suffix)
        return '| %s | %s | %s | %s | L查 |' % (domain, cell, slug, pages)

    def test_main_table_two_forms_and_filters(self):
        rows = [
            self.add_unit('X域', '讲透alpha', 'owner/alpha', 12),
            self.add_unit('X域', '讲透beta', 'owner/beta', 34, suffix='✅已蒸馏'),
            '| X域 | [外链](https://example.com/a) | owner/ext | 9 | L查 |',
            '| X域 | 纯文本无链接 | owner/plain | 9 | L查 |',
        ]
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        proc = run_tool(self.root, self.w)
        self.assertIn('XREF rows=4 missing=0', proc.stdout)
        text, xrows = read_rows(os.path.join(self.kb, 'XREF.tsv'))
        # 表头 + 末尾换行
        self.assertTrue(text.endswith('\n'))
        self.assertEqual(xrows[0],
                         ['xid', 'kind', 'domain', 'family', 'name', 'slug',
                          'path', 'exists', 'entry', 'size', 'note'])
        self.assertEqual(len(xrows), 5)  # header + 2 主表 + 2 规则
        dw = [r for r in xrows[1:] if r[1] == 'deepwiki-unit']
        self.assertEqual(len(dw), 2)
        alpha = dw[0]
        self.assertEqual(alpha[0], 'dw-alpha')
        self.assertEqual(alpha[2], 'X域')
        self.assertEqual(alpha[3], 'DX')
        self.assertEqual(alpha[6], '讲透宇宙/03-查/讲透alpha/deepwiki/INDEX.md')
        self.assertEqual(alpha[7], '1')
        self.assertEqual(alpha[8], alpha[6])
        self.assertEqual(alpha[9], '12')
        self.assertEqual(alpha[10], '')  # 无后缀 → note 空
        beta = dw[1]
        self.assertEqual(beta[0], 'dw-beta')
        self.assertEqual(beta[10], '✅已蒸馏')  # 带后缀

    def test_family_priority_and_order(self):
        rows = [
            self.add_unit('X域', '讲透both', 'owner/bar-foo', 5),
            self.add_unit('X域', '讲透nomatch', 'owner/zzz', 5),
            self.add_unit('Y域', '讲透other', 'owner/yyy', 5),
        ]
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        proc = run_tool(self.root, self.w)
        # 主表行数 <160 → 按退出码约定返回 1，但产物仍正确
        self.assertEqual(proc.returncode, 1)
        _text, xrows = read_rows(os.path.join(self.kb, 'XREF.tsv'))
        fam = {r[0]: r[3] for r in xrows[1:] if r[1] == 'deepwiki-unit'}
        self.assertEqual(fam['dw-both'], 'TFIRST')  # text 命中且 order 小者优先
        self.assertEqual(fam['dw-nomatch'], 'DX')   # 无 text 命中 → domain
        self.assertEqual(fam['dw-other'], 'DOTHER')  # domain 990 兜底

    def test_understand_three_forms(self):
        rows = [self.add_unit('X域', '讲透alpha', 'owner/repo-a', 5)]
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        proc = run_tool(self.root, self.w)
        self.assertIn('REPO-INDEX rows=2 understand=2', proc.stdout)
        _text, rrows = read_rows(os.path.join(self.kb, 'REPO-INDEX.tsv'))
        self.assertEqual(rrows[0][:2], ['slug', 'family'])
        self.assertEqual(len(rrows), 3)
        byslug = {r[0]: r for r in rrows[1:]}
        a = byslug['owner/repo-a']
        self.assertEqual(a[11], 'g/owner__repo-a')  # dw_unit 去掉前缀
        self.assertEqual(a[12], 'Y')
        self.assertEqual(a[13], '181n/403e')
        self.assertEqual(a[14], 'owner__repo-a')
        self.assertEqual(a[15], 'onboarding+explain6')
        b = byslug['owner/repo-b']
        self.assertEqual(b[12], '')
        self.assertEqual(b[13], '100n/200e')
        self.assertEqual(b[14], '')               # 待建 → 空
        self.assertEqual(b[15], 'graph-only')     # 未做 → graph-only

    def test_rule_rows_entry_size_and_tab_sanitize(self):
        # 检索表后缀里塞 tab → 输出 note 字段里必须是空格
        rows = [self.add_unit('X域', '讲透alpha', 'owner/alpha', 5,
                              suffix='带\t制表符')]
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        run_tool(self.root, self.w)
        text, xrows = read_rows(os.path.join(self.kb, 'XREF.tsv'))
        self.assertEqual(len(xrows), 4)  # header + 1 主表 + 2 规则
        dw = xrows[1]
        sk = xrows[2]
        gp = xrows[3]
        self.assertEqual(dw[10], '带 制表符')
        skill_path = os.path.join(self.root, 'skill.md')
        group_path = os.path.join(self.w, 'group-dir')
        self.assertEqual(sk[0], 'sk-demo')
        self.assertEqual(sk[7], '1')
        self.assertEqual(sk[8], skill_path)
        self.assertEqual(sk[9], str(os.path.getsize(skill_path)))
        self.assertEqual(gp[8], os.path.join(group_path, 'README.md'))
        self.assertEqual(gp[9], '1')  # 一级子目录个数（sub1）
        # 行内字段数恒等于 11（tab 已被替换）
        for r in xrows:
            self.assertEqual(len(r), 11)

    def test_idempotent_and_exit_zero_on_full_fixture(self):
        rows = []
        for i in range(160):
            rows.append(self.add_unit('X域', '讲透unit%03d' % i,
                                      'owner/u%03d' % i, 3 + i))
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        p1 = run_tool(self.root, self.w)
        self.assertEqual(p1.returncode, 0, p1.stdout + p1.stderr)
        self.assertIn('XREF rows=162 missing=0', p1.stdout)
        with open(os.path.join(self.kb, 'XREF.tsv'), 'rb') as fh:
            b1 = fh.read()
        with open(os.path.join(self.kb, 'REPO-INDEX.tsv'), 'rb') as fh:
            r1 = fh.read()
        p2 = run_tool(self.root, self.w)
        self.assertEqual(p2.returncode, 0)
        with open(os.path.join(self.kb, 'XREF.tsv'), 'rb') as fh:
            b2 = fh.read()
        with open(os.path.join(self.kb, 'REPO-INDEX.tsv'), 'rb') as fh:
            r2 = fh.read()
        self.assertEqual(b1, b2)
        self.assertEqual(r1, r2)

    def test_exit_one_on_missing_or_too_few_rows(self):
        # 主表行数不足 160 → 退出码 1（文件仍写出）
        rows = [self.add_unit('X域', '讲透alpha', 'owner/alpha', 5)]
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        proc = run_tool(self.root, self.w)
        self.assertEqual(proc.returncode, 1)
        self.assertTrue(os.path.isfile(os.path.join(self.kb, 'XREF.tsv')))
        # 路径不存在 → missing>0 → 退出码 1
        rows.append(self.add_unit('X域', '讲透ghost', 'owner/ghost', 5,
                                  exists=False))
        write(os.path.join(self.w, '讲透总索引-deepwiki检索表.md'),
              make_main_table(rows))
        proc = run_tool(self.root, self.w)
        self.assertEqual(proc.returncode, 1)
        self.assertIn('missing=1', proc.stdout)
        _text, xrows = read_rows(os.path.join(self.kb, 'XREF.tsv'))
        ghost = [r for r in xrows if r[0] == 'dw-ghost'][0]
        self.assertEqual(ghost[7], '0')


if __name__ == '__main__':
    unittest.main()
