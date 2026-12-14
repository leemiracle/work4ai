#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_summary_gate.py — summary_gate.py 单元测试。

自建临时仓（tempfile.mkdtemp），不依赖、不读写任何真实仓；
全部通过 subprocess 调用工具本体，覆盖 CLI 解析与 exit code。
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOL = "/usr-data/data1/aiplus/model-ops/tools/summary_gate.py"
GATE_LINE_RE = re.compile(
    r"^GATE result=(PASS|FAIL) FAIL=(\d+) WARN=(\d+) nodes=(\d+) flagged=(\d+)$")


def core_source(n_filler=22, tail_ref=None):
    """构造 pkg/core.py：upload_file 固定在 L4，_send 固定在 L7，
    尾部 n_filler 行 # filler 注释；总行数 = 9 + n_filler。"""
    head = [
        '"""pkg.core doc."""',
        "import os",
        "",
        "def upload_file(path):",
        "    return path",
        "",
        "def _send(data):",
        "    return data",
    ]
    lines = list(head)
    lines.append("")
    for i in range(1, n_filler + 1):
        lines.append("# filler %d" % i)
    if tail_ref:
        lines[-1] = tail_ref
    return "\n".join(lines) + "\n"


def last_line(stdout):
    lines = [ln for ln in stdout.split("\n") if ln.strip()]
    return lines[-1] if lines else ""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="sgate-test-")
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "pkg"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def w(self, rel, text):
        """在仓内写源码文件，返回仓内相对路径。"""
        p = os.path.join(self.repo, rel)
        d = os.path.dirname(p)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        return rel

    def part(self, name, nodes):
        p = os.path.join(self.tmp, name)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump({"nodes": nodes}, fh, ensure_ascii=False)
        return p

    def jpart(self, name, obj):
        p = os.path.join(self.tmp, name)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False)
        return p

    def gate(self, *extra):
        cmd = [sys.executable, "-B", TOOL, "--repo", self.repo] + list(extra)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run(cmd, capture_output=True, encoding="utf-8",
                           errors="replace", env=env)
        return p.returncode, p.stdout, p.stderr

    @staticmethod
    def file_node(summary, nid="file:pkg/core.py", lr=None, fp=None):
        return {"id": nid, "type": "file", "name": "core.py",
                "filePath": fp or nid.split(":")[-1] if nid.startswith("file:")
                else (fp or "pkg/core.py"),
                "lineRange": lr, "summary": summary}

    @staticmethod
    def cls_node(summary, lr, nid="class:pkg/core.py:Thing"):
        return {"id": nid, "type": "class", "name": "Thing",
                "filePath": "pkg/core.py", "lineRange": lr, "summary": summary}

    @staticmethod
    def fn_node(summary, lr, nid="function:pkg/core.py:upload_file"):
        return {"id": nid, "type": "function", "name": "upload_file",
                "filePath": "pkg/core.py", "lineRange": lr, "summary": summary}


class TestGate(Base):

    def test_clean_pass(self):
        """干净输入：PASS、exit 0、末行格式正确。"""
        self.w("pkg/core.py", core_source())
        part = self.part("batch-1.json", [
            self.file_node("upload_file（L4）负责上传，_send 发送数据。")])
        rc, out, err = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(
            last_line(out), "GATE result=PASS FAIL=0 WARN=0 nodes=1 flagged=0")
        self.assertNotIn("LREF", out)
        self.assertNotIn("IDENT", out)

    def test_a_fabricated_ident_fail(self):
        """(a) 捏造标识符 -> IDENT_NOT_IN_REPO FAIL。"""
        self.w("pkg/core.py", core_source())
        part = self.part("batch-1.json", [
            self.file_node("调用 XGBRegressor 训练模型。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 1)
        self.assertIn("IDENT_NOT_IN_REPO: XGBRegressor", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertTrue(m)
        self.assertEqual(m.group(1), "FAIL")
        self.assertEqual(m.group(2), "1")

    def test_b_underscore_tolerance(self):
        """(b) 摘要写 w_adv、源码是 _w_adv -> 下划线前缀容差，不报。"""
        self.w("pkg/py2.py", '"""py2."""\n_w_adv = 3\n')
        part = self.part("batch-2.json", [
            self.file_node("计算 w_adv 梯度项。",
                           nid="file:pkg/py2.py")])
        rc, out, err = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(
            last_line(out), "GATE result=PASS FAIL=0 WARN=0 nodes=1 flagged=0")

    def test_c_lref_hit_near_miss(self):
        """(c) 行锚命中不报 / 偏 3 行 LREF_NEAR / 偏 10 行 LREF_MISS。"""
        self.w("pkg/core.py", core_source())  # upload_file 在 L4
        hit = self.part("b-hit.json", [self.file_node("upload_file（L4）上传。")])
        near = self.part("b-near.json", [self.file_node("upload_file（L7）上传。")])
        miss = self.part("b-miss.json", [self.file_node("upload_file（L20）上传。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", hit)
        self.assertEqual(rc, 0)
        self.assertNotIn("LREF", out)
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", near)
        self.assertEqual(rc, 0, "LREF_NEAR 是 WARN，不应 exit 1: " + out)
        self.assertIn("LREF_NEAR: L7", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(1), m.group(2), m.group(3)), ("PASS", "0", "1"))
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", miss)
        self.assertEqual(rc, 1)
        self.assertIn("LREF_MISS: L20", out)

    def test_d_cross_file_anchor(self):
        """(d) 跨文件锚 `hf.py L3 load_item` 解析到 pkg/hf.py 而非节点自身文件。

        core.py 只在 L31（±6 窗口外）提到 load_item：若解析退回自身文件会
        LREF_MISS，命中 pkg/hf.py L3 才 PASS。"""
        self.w("pkg/core.py",
               core_source(tail_ref="# uses load_item here"))  # load_item 只在 L31
        self.w("pkg/hf.py", '"""hf helpers."""\n\ndef load_item(x):\n    return x\n')
        part = self.part("batch-3.json", [
            self.file_node("hf.py L3 load_item 的实现入口。")])
        rc, out, err = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("LREF_MISS", out)
        self.assertNotIn("IDENT_NOT_IN", out)

    def test_e_oob_and_inv(self):
        """(e) 越界行号 LREF_OOB、RANGE_OOB、RANGE_INV。"""
        self.w("pkg/core.py", core_source())  # 31 行
        part = self.part("batch-4.json", [
            self.file_node("大入口见 L99 处理。"),
            self.file_node("覆盖（L10-99）全部。"),
            self.file_node("倒置（L30-20）区间。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 1)
        self.assertIn("LREF_OOB", out)
        self.assertIn("RANGE_OOB", out)
        self.assertIn("RANGE_INV", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(1), m.group(2), m.group(4)),
                         ("FAIL", "3", "3"))

    def test_f_L_anchor_not_ident(self):
        """(f) `L45` 这类锚本身不被当成标识符。"""
        self.w("pkg/core.py", core_source(n_filler=60))  # 69 行
        part = self.part("batch-5.json", [
            self.file_node("详见 L45 的说明。")])
        rc, out, err = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(out,
                         "GATE result=PASS FAIL=0 WARN=0 nodes=1 flagged=0\n")

    def test_xfile(self):
        """跨文件锚引用不存在的 .py -> XFILE（WARN）。"""
        self.w("pkg/core.py", core_source())
        part = self.part("batch-6.json", [
            self.file_node("见 ghost.py L5 的入口。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0)
        self.assertIn("XFILE: ghost.py", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(1), m.group(3)), ("PASS", "1"))

    def test_no_range_evidence(self):
        """class/function 摘要标识符无一落在 lineRange -> NO_RANGE_EVIDENCE。"""
        self.w("pkg/core.py",
               core_source(tail_ref="# download_thing ref"))  # 只在 L31
        part = self.part("batch-7.json", [
            self.fn_node("负责 download_thing 下载（见 L31）。", lr=[4, 8])])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertIn("NO_RANGE_EVIDENCE", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(1), m.group(3)), ("PASS", "1"))

    def test_g_anchors(self):
        """(g) 锚点表：正确 PASS / 行内无子串 ANCHOR_BAD / 越出 lineRange
        ANCHOR_BAD / 缺节点 ANCHOR_MISSING / --no-anchors 不检查。"""
        self.w("pkg/core.py", core_source())
        nodes = [self.cls_node("Thing 封装 upload_file。", lr=[4, 8]),
                 self.file_node("核心模块。")]
        part = self.part("batch-9.json", nodes)
        adir = os.path.join(self.tmp, "anchors")
        os.makedirs(adir)
        cls_id, file_id = "class:pkg/core.py:Thing", "file:pkg/core.py"

        def anchors(table):
            return self.jpart(os.path.join(adir, "batch-9.json"), table)

        # 正确：class 锚在 lineRange 内且该行含子串；file 节点任意行
        anchors({cls_id: [[4, "def upload_file"]], file_id: [[30, "filler 21"]]})
        rc, out, err = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 0, out + err)

        # 行内无该子串 -> ANCHOR_BAD
        anchors({cls_id: [[4, "def download_file"]], file_id: [[30, "filler 21"]]})
        rc, out, _ = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 1)
        self.assertIn("ANCHOR_BAD", out)

        # class 锚行不在 lineRange 内（行本身存在）-> ANCHOR_BAD
        anchors({cls_id: [[20, "filler 11"]], file_id: [[30, "filler 21"]]})
        rc, out, _ = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 1)
        self.assertIn("ANCHOR_BAD", out)
        self.assertIn("不在节点 lineRange", out)

        # 表里缺节点 -> ANCHOR_MISSING
        anchors({file_id: [[30, "filler 21"]]})
        rc, out, _ = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 1)
        self.assertIn("ANCHOR_MISSING", out)

        # --no-anchors 显式关闭（同一张坏表）-> 不检查
        rc, out, err = self.gate("--vocab", "pkg", "--anchors", adir,
                                 "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)

    def test_h_allow(self):
        """(h) allow 表命中 -> ALLOWED（INFO），不计 FAIL。"""
        self.w("pkg/core.py", core_source())
        part = self.part("batch-8.json", [
            self.file_node("调用 XGBRegressor 训练模型。")])
        allow = self.jpart("allow.json", {"XGBRegressor": "上游库 API，源码不引用"})
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors",
                               "--allow", allow, part)
        self.assertEqual(rc, 0)
        self.assertIn("ALLOWED: XGBRegressor", out)
        self.assertNotIn("IDENT_NOT_IN_REPO", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(1), m.group(2), m.group(5)), ("PASS", "0", "0"))

    def test_i_exit_code_and_last_line(self):
        """(i) exit code、末行格式、多 part 合计、--quiet、--report。"""
        self.w("pkg/core.py", core_source())
        bad = self.part("b-bad.json", [self.file_node("调用 XGBRegressor 训练。")])
        good = self.part("b-good.json", [
            self.file_node("upload_file（L4）上传。")])
        # FAIL 用例：exit 1，末行匹配固定格式，段落格式齐全
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", bad)
        self.assertEqual(rc, 1)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertTrue(m, out)
        self.assertIn("## b-bad.json | file:pkg/core.py [-]", out)
        self.assertIn("   S: 调用 XGBRegressor 训练。", out)
        self.assertIn("   - IDENT_NOT_IN_REPO:", out)
        # PASS 用例：exit 0
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", good)
        self.assertEqual(rc, 0)
        self.assertEqual(last_line(out),
                         "GATE result=PASS FAIL=0 WARN=0 nodes=1 flagged=0")
        # 多 part：逐个出报告、只有一条合计 GATE 行；干净 part 不出段落
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", good, bad)
        self.assertEqual(rc, 1)
        self.assertEqual(out.count("GATE result="), 1)
        self.assertEqual(out.count("## "), 1)
        self.assertIn("## b-bad.json | ", out)
        self.assertNotIn("## b-good.json | ", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(2), m.group(4)), ("1", "2"))
        # --quiet：只有最后一行
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", "--quiet", bad)
        self.assertEqual(rc, 1)
        self.assertEqual(len([ln for ln in out.split("\n") if ln.strip()]), 1)
        self.assertTrue(GATE_LINE_RE.match(out.strip()))
        # --report：完整报告落文件、终端只剩最后一行
        rep = os.path.join(self.tmp, "rep.txt")
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors",
                               "--report", rep, bad)
        self.assertEqual(rc, 1)
        self.assertEqual(len([ln for ln in out.split("\n") if ln.strip()]), 1)
        with open(rep, encoding="utf-8") as fh:
            body = fh.read()
        self.assertIn("IDENT_NOT_IN_REPO: XGBRegressor", body)
        self.assertTrue(body.rstrip("\n").endswith(
            "GATE result=FAIL FAIL=1 WARN=0 nodes=1 flagged=1"))

    def test_vocab_dot_whole_repo(self):
        """`--vocab .`＝整仓口径：.md 里的标识符也计入仓词汇表。"""
        self.w("pkg/core.py", core_source())
        self.w("docs/notes.md", "上游用法：`XGBRegressor` 见官方文档。")
        part = self.part("batch-d.json", [
            self.file_node("调用 XGBRegressor 训练模型。")])
        # 整仓口径：XGBRegressor 出现在 docs/notes.md -> 不再是 NOT_IN_REPO，
        # 但不在节点自身文件 -> IDENT_NOT_IN_FILE（WARN）
        rc, out, _ = self.gate("--vocab", ".", "--no-anchors", part)
        self.assertEqual(rc, 0)
        self.assertIn("IDENT_NOT_IN_FILE: XGBRegressor", out)
        self.assertNotIn("IDENT_NOT_IN_REPO", out)

    def test_t1_xfile_window_cut(self):
        """T1：路径 token 被 45 字符窗口起点切断时向左扩窗——不再误报
        XFILE，行锚按该 .py 文件核对。"""
        self.w("pkg/core.py", core_source())
        self.w("pkg/utils/check_static_imports.py",
               '"""static import checks."""\n'
               'def _check_imports():\n'
               '    return True\n')
        path_txt = "utils/check_static_imports.py"
        gap = "，此处略去若干说明文字，" * 2      # 非 ASCII、非路径字符
        summary = "说明" + path_txt + gap + "（见 L2）。"
        # 前置断言：行锚距路径起点超过 45 字符（未扩窗必被切断）
        self.assertGreater(summary.index("L2") - summary.index(path_txt), 45)
        part = self.part("batch-t1.json", [self.file_node(summary)])
        rc, out, err = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("XFILE", out)
        self.assertNotIn("LREF_MISS", out)
        self.assertNotIn("IDENT_NOT_IN_REPO", out)

    def test_t2_acronym_downgrade(self):
        """T2：全大写无下划线缩写（IDE/WASD）降级 WARN；含下划线（HF_SKILLS）
        照旧 FAIL。"""
        self.w("pkg/core.py", core_source())
        part = self.part("batch-t2.json", [
            self.file_node("兼容 IDE 与 WASD 模式，读取 HF_SKILLS 配置。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 1)
        self.assertIn("ACRONYM_NOT_IN_REPO: IDE（全大写缩写，不在 --vocab 词汇表）", out)
        self.assertIn("ACRONYM_NOT_IN_REPO: WASD", out)
        self.assertIn("IDENT_NOT_IN_REPO: HF_SKILLS", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(2), m.group(3)), ("1", "2"))

    def test_t3_basename_stems(self):
        """T3：文件名词干入词汇表（整仓与子目录口径）。"""
        # 整仓口径：CLAUDE.md 的词干 CLAUDE 入表 -> file:CLAUDE.md 节点零报
        self.w("CLAUDE.md", "# 本仓约定\n遵守规范。\n")
        self.w("pkg/core.py", core_source())
        part = self.part("batch-t3.json", [
            self.file_node("本仓遵循 CLAUDE 约定。", nid="file:CLAUDE.md")])
        rc, out, err = self.gate("--vocab", ".", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("IDENT", out)
        # 子目录口径：pkg/global_config.py 词干 global_config 仅在文件名 ->
        # 在仓词汇表但不在本文件（IDENT_NOT_IN_FILE，而非 NOT_IN_REPO）
        self.w("pkg/global_config.py", '"""global config."""\nDEFAULT = 1\n')
        part = self.part("batch-t3b.json", [
            self.file_node("读取 global_config 模块。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0)
        self.assertIn("IDENT_NOT_IN_FILE: global_config", out)
        self.assertNotIn("IDENT_NOT_IN_REPO", out)

    def test_t4_no_line_anchor(self):
        """T4：class/function 摘要无任何行锚 -> NO_LINE_ANCHOR WARN；
        file 节点不查。"""
        self.w("pkg/core.py", core_source())
        part = self.part("batch-t4.json", [
            self.fn_node("负责 upload_file 上传。", lr=[4, 8]),
            self.file_node("核心模块，含 upload_file 与 _send。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0)
        self.assertIn("NO_LINE_ANCHOR: 摘要没有任何行锚，无法回源核对", out)
        m = GATE_LINE_RE.match(last_line(out))
        self.assertEqual((m.group(1), m.group(3), m.group(5)), ("PASS", "1", "1"))

    def test_t5_version(self):
        """T5：--version 打印版本号并退出 0（不带 --repo 也可用）。"""
        p = subprocess.run([sys.executable, "-B", TOOL, "--version"],
                           capture_output=True, encoding="utf-8", errors="replace",
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.strip(), "summary_gate 1.1.2")

    def test_t6_prefix_shorthand(self):
        """T6：`_prepare_` 前缀缩写（词汇表有 _prepare_route/_prepare_pool）
        -> PREFIX_SHORTHAND WARN；无前缀词照旧 FAIL。"""
        self.w("pkg/core.py", core_source())
        self.w("pkg/routes.py",
               "def _prepare_route():\n    pass\n\ndef _prepare_pool():\n    pass\n")
        part = self.part("batch-t6.json", [
            self.file_node("内部经 _prepare_ 两族函数处理。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0)
        self.assertIn("PREFIX_SHORTHAND: _prepare_（前缀缩写，词汇表里有 2 个词以它开头）", out)
        part = self.part("batch-t6b.json", [
            self.file_node("内部经 _nosuchprefix_ 处理。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 1)
        self.assertIn("IDENT_NOT_IN_REPO: _nosuchprefix_", out)

    def test_t7_suffix_shorthand(self):
        """T7：`_gradient` 后缀缩写（词汇表有 _apply_preprocessing_gradient）
        -> SUFFIX_SHORTHAND WARN；无后缀词照旧 FAIL。"""
        self.w("pkg/core.py", core_source())
        self.w("pkg/pytorch.py",
               "def _apply_preprocessing(x):\n"
               "    return _apply_preprocessing_gradient(x)\n"
               "\n"
               "def _apply_preprocessing_gradient(x):\n"
               "    return x\n")
        part = self.part("batch-t7.json", [
            self.file_node("调用 _apply_preprocessing(_gradient) 反传。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0)
        self.assertIn("SUFFIX_SHORTHAND: _gradient（后缀缩写，词汇表里有 1 个词以它结尾）", out)
        self.assertNotIn("IDENT_NOT_IN_REPO: _gradient", out)
        self.assertIn("IDENT_NOT_IN_FILE: _apply_preprocessing", out)
        part = self.part("batch-t7b.json", [
            self.file_node("调用 _nosuchsuffix 反传。")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 1)
        self.assertIn("IDENT_NOT_IN_REPO: _nosuchsuffix", out)

    def test_t8_zero_byte_file_exempt(self):
        """T8：0 字节文件节点豁免锚点表检查——锚点表无条目不出
        ANCHOR_MISSING，有坏条目也不查；摘要里的 L 锚照常查（0 行文件必
        OOB）；文件不存在不豁免。"""
        self.w("pkg/core.py", core_source())
        self.w("pkg/empty/__init__.py", "")            # 0 字节文件
        adir = os.path.join(self.tmp, "anchors")
        os.makedirs(adir)
        nid = "file:pkg/empty/__init__.py"

        def anchors(table):
            return self.jpart(os.path.join(adir, "batch-t8.json"), table)

        # 锚点表无条目 -> 豁免，不出 ANCHOR_MISSING / ANCHOR_BAD
        anchors({})
        part = self.part("batch-t8.json", [
            self.file_node("空文件（0 字节）：pkg.empty 的包标记。", nid=nid)])
        rc, out, err = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("ANCHOR_MISSING", out)
        self.assertNotIn("ANCHOR_BAD", out)
        self.assertEqual(
            last_line(out), "GATE result=PASS FAIL=0 WARN=0 nodes=1 flagged=0")
        # 锚点表里有它的条目也不查（0 行文件不可能有合法行号）
        anchors({nid: [[5, "任意子串"]]})
        rc, out, err = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("ANCHOR_BAD", out)
        # 同文件摘要含 L5 -> 豁免只免锚点表，不免 LREF，仍报 OOB 类 FAIL
        part = self.part("batch-t8.json", [
            self.file_node("空文件，见 L5 说明。", nid=nid)])
        rc, out, _ = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 1)
        self.assertIn("LREF_OOB", out)
        self.assertNotIn("ANCHOR_MISSING", out)
        # 文件不存在 -> 不豁免，照报 ANCHOR_MISSING
        anchors({})
        part = self.part("batch-t8.json", [
            self.file_node("缺失文件的包标记。", nid="file:pkg/nope/__init__.py")])
        rc, out, _ = self.gate("--vocab", "pkg", "--anchors", adir, part)
        self.assertEqual(rc, 1)
        self.assertIn("ANCHOR_MISSING", out)

    def test_t9_long_ident_before_lref(self):
        """T9：50 字符长标识符紧邻行锚、被 45 字符窗口起点切断时向左扩
        到词首——目标行确有该全名则不报；行上只有别的名字仍报 LREF_MISS。"""
        ident = "_evaluate_brendel_bethge_attack_pipeline_runner_v2"
        self.assertEqual(len(ident), 50)
        self.w("pkg/long.py",
               '"""pkg.long doc."""\ndef %s():\n    return None\n' % ident)
        self.w("pkg/other.py",
               '"""pkg.other doc."""\ndef _another_entrypoint_here():\n    return None\n')
        summary = "本文件提供超长名称的入口函数 " + ident + "（L2）作为唯一入口。"
        posL2 = summary.index("L2")
        # 前置断言：45 字符窗口起点落在标识符中间且是标识符字符（未扩窗
        # 必取到截断 token -> LREF_MISS 假阳性）
        self.assertGreater(posL2 - 45, summary.index(ident))
        self.assertTrue(re.match(r"[A-Za-z0-9_]", summary[posL2 - 45]))
        part = self.part("batch-t9.json", [
            self.file_node(summary, nid="file:pkg/long.py")])
        rc, out, err = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("LREF_MISS", out)
        self.assertNotIn("LREF_NEAR", out)
        # 目标行（other.py L2）只有别的名字 -> 仍报 LREF_MISS
        part = self.part("batch-t9b.json", [
            self.file_node(summary, nid="file:pkg/other.py")])
        rc, out, _ = self.gate("--vocab", "pkg", "--no-anchors", part)
        self.assertEqual(rc, 1)
        self.assertIn("LREF_MISS: L2", out)

    def test_t10_source_exts_in_vocab(self):
        """T10：`--vocab .` 整仓词汇表收 .cc/.ts 等源码扩展名（v1.1.2）——
        C++/TS 仓里真实存在的标识符不再被误判 IDENT_NOT_IN_REPO。"""
        self.w("a.cc", "int mflashkv_token_xyz = 1;\n")
        self.w("b.ts", "export const tsTokenAbc = 1;\n")
        part = self.part("batch-t10.json", [
            self.file_node("mflashkv_token_xyz 计数与 tsTokenAbc 导出常量。",
                           nid="file:a.cc")])
        rc, out, err = self.gate("--vocab", ".", "--no-anchors", part)
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn("IDENT_NOT_IN_REPO", out)
        # tsTokenAbc 在仓词汇表（b.ts）但不在节点自身文件 a.cc -> WARN 而非 FAIL
        self.assertIn("IDENT_NOT_IN_FILE: tsTokenAbc", out)
        self.assertEqual(
            last_line(out), "GATE result=PASS FAIL=0 WARN=1 nodes=1 flagged=1")

    def test_dump(self):
        """(j) --dump：真实行号前缀、长区间省略标记、id 子串过滤。"""
        big = []
        for i in range(1, 201):
            big.append("MARKER_LINE_SEVEN = 7" if i == 7 else "# big %03d" % i)
        self.w("pkg/big.py", "\n".join(big) + "\n")
        self.w("pkg/core.py", core_source())
        part = self.part("batch-big.json", [
            {"id": "class:pkg/big.py:Big", "type": "class", "name": "Big",
             "filePath": "pkg/big.py", "lineRange": [1, 200],
             "summary": "大区间节点 Big"},
            self.fn_node("上传入口。", lr=[4, 8])])
        rc, out, err = self.gate("--dump", part)
        self.assertEqual(rc, 0, err)
        self.assertIn("### class:pkg/big.py:Big [1,200]", out)
        self.assertIn("S: 大区间节点 Big", out)
        # 行号与 awk 一致（big.py 第 7 行内容整行核对）
        self.assertIn("0007| MARKER_LINE_SEVEN = 7", out)
        self.assertIn("0200| # big 200", out)
        # 200 行区间 > 120：头 60 + 省略 110 + 尾 30
        self.assertIn("...（省略 110 行）...", out)
        self.assertIn("0060| # big 060", out)
        self.assertIn("0171| # big 171", out)
        self.assertNotIn("0061| ", out)
        self.assertNotIn("0170| ", out)
        # 短区间全量打印，且行号对齐源文件
        self.assertIn("### function:pkg/core.py:upload_file [4,8]", out)
        self.assertIn("0004| def upload_file(path):", out)
        self.assertIn("0008|     return data", out)
        # 短区间止于 0008：0009| 只允许来自 big.py 的头 60 行（那里合法）
        self.assertEqual(out.count("0009| "), 1)
        self.assertTrue(out.rstrip("\n").endswith("0008|     return data"))
        # id 子串过滤
        rc, out, _ = self.gate("--dump", part, "big.py")
        self.assertEqual(rc, 0)
        self.assertIn("### class:pkg/big.py:Big", out)
        self.assertNotIn("### function:pkg/core.py:upload_file", out)
        rc, out, _ = self.gate("--dump", part, "zzz_no_match")
        self.assertEqual(rc, 0)
        self.assertNotIn("###", out)


if __name__ == "__main__":
    unittest.main()
