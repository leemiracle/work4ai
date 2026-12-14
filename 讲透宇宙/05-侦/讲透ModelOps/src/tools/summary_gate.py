#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""summary_gate.py — understand 图谱流水线·批产物摘要机械闸（只读）。版本 1.1.2。

对照源码机械检查批产物 JSON（<repo>/.understand-anything/intermediate/
batch-N[-part-K].json）里各节点 summary 的行锚与代码标识符。
只读：不写任何仓内文件、不联网、不调用任何模型 API。

用法：
  python3 summary_gate.py --repo <仓根> --vocab <.|子目录[,子目录2]> \
      [--allow <allow.json>] [--anchors <dir>] [--no-anchors] \
      [--report <out.txt>] [--quiet] <part.json>...
  python3 summary_gate.py --repo <仓根> --dump <part.json> [id子串...]
  python3 summary_gate.py --version

--vocab 推荐默认写法是 `.`（整仓口径：walk 整仓并剪掉 .git /
.understand-anything / node_modules / __pycache__ / build / dist / .venv，
收 .py .pyi .md .yaml .yml .toml .cfg .ini .sh .txt .in .rst 以及
Makefile / Dockerfile 等无扩展名文本文件）；也支持逗号分隔的子目录口径
（只收 .py）。词汇表启动时一次建好，全程复用，不逐节点重扫。

检查项（FLAG / 级别）：
  LREF_MISS / FAIL          单行锚 L123 的紧邻标识符不在 ±2 也不在 ±6 行窗口
                            （T9：紧邻标识符超长、被 45 字符窗口起点切断时自动
                            向左扩窗至词首，至多 200 字符）
  LREF_NEAR / WARN          紧邻标识符只在 ±6 行窗口命中
  LREF_OOB  / FAIL          锚行号超过目标文件行数
  RANGE_OOB / FAIL          区间锚 L123-456 终点超过目标文件行数
  RANGE_INV / FAIL          区间锚终点小于起点
  XFILE / WARN              跨文件锚提到的 xxx.py 三种候选路径均未找到（规格
                            未标级别，本工具定为 WARN；路径匹配遇窗口切断
                            路径 token 时自动向左扩窗至多 200 字符）
  ACRONYM_NOT_IN_REPO / WARN 全大写缩写（无下划线）不在词汇表，降级 WARN；
                            含下划线的全大写常量名仍走 IDENT_NOT_IN_REPO
  PREFIX_SHORTHAND / WARN   以下划线结尾的前缀缩写（如 `_prepare_` 实指
                            `_prepare_route`）在词汇表有前缀词，降级 WARN
  SUFFIX_SHORTHAND / WARN   以下划线开头的后缀缩写（如 `_gradient` 实指
                            `_apply_preprocessing_gradient`）在词汇表有后缀
                            词，降级 WARN；判定顺序 allow > T2 > T6 > T7 > FAIL
  IDENT_NOT_IN_REPO / FAIL  摘要代码标识符不在词汇表（allow 表命中转 ALLOWED）
  IDENT_NOT_IN_FILE / WARN  标识符在仓词汇表但不在节点自身文件
  NO_RANGE_EVIDENCE / WARN  class/function 摘要的全部代码标识符无一落在
                            lineRange 行范围内的源码里
  NO_LINE_ANCHOR / WARN     class/function 摘要没有任何行锚，无法回源核对
  ANCHOR_MISSING / FAIL     锚点表缺少带 summary 的 file/class/function 节点
  ANCHOR_BAD / FAIL         锚点行越界 / 不在节点 lineRange / 该行不含字面子串
                            （T8 豁免：file/config/document 级节点且源文件存在
                            且 0 字节时跳过锚点表检查——0 行文件不可能有合法
                            行号；文件不存在不豁免；摘要 LREF/RANGE 照常查）
  ALLOWED / INFO            allow 表豁免（不计 FAIL）

节点 id 三种形态 file:<路径> / class:<路径>:<类名> / function:<路径>:<限定名>，
路径取 id.split(':')[1]（filePath 字段优先）。--dump 为人工复核模式：按节点
顺序打印带真实行号的源码区间（行前缀 NNNN| 与 awk 一致；区间超过 120 行打
头 60 行 + 省略标记 + 尾 30 行）。

输出末行固定：GATE result=PASS|FAIL FAIL=<n> WARN=<n> nodes=<n> flagged=<n>
（flagged 只计有 FAIL/WARN 的节点；纯 INFO 段落照打但不计数）。FAIL>0 时
exit 1，否则 exit 0；参数/文件错误 exit 2。

版本记录：
  1.1.2（2026-12-14）：整仓词汇表补收 C/C++/CUDA、TS/JS、Go、Rust、C#、Java 等源码扩展名与 json/xml/xsd/css/scss/html——此前这些语言的仓会被大面积误判 IDENT_NOT_IN_REPO。
"""

import argparse
import bisect
import json
import os
import re
import sys

NODE_PREFIXES = ("file:", "class:", "function:")

# 停用词（大小写不敏感匹配；规格列举拼写均被小写形式覆盖）
STOPWORDS = {
    "todo", "note", "mit", "faq", "gpu", "cpu", "api", "url", "uri", "http",
    "https", "json", "yaml", "xml", "html", "sql", "llm", "cli",
    "type_checking", "docstring", "the", "and", "for", "with", "from",
    "this", "that", "type", "ignore", "pragma", "cover",
}

IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
# 区间锚 L123-456（- / – / ~ 分隔，允许空白）
RANGE_RE = re.compile(r"(?<![\w.])L(\d{1,5})\s*[-–~]\s*(\d{1,5})(?!\d)")
# 单行锚 L123（后随 -数字/~数字 视为区间锚，不在此匹配）
LREF_RE = re.compile(r"(?<![\w.])L(\d{1,5})(?![-–~]?\d)")
# 锚左侧 45 字符内提到的 .py 文件名（跨文件锚目标）
PYFILE_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_./-]*\.py")
# 锚左/右紧邻标识符（引号、反引号、中英文括号后括号可越）
LEFT_IDENT_RE = re.compile(r"([A-Za-z_]\w*)\s*[`'\"（(]?\s*$")
RIGHT_IDENT_RE = re.compile(r"^\s*[`'\"）)]*\s*([A-Za-z_]\w*)")

FLAG_LEVEL = {
    "XFILE": "WARN",
    "LREF_OOB": "FAIL", "LREF_NEAR": "WARN", "LREF_MISS": "FAIL",
    "RANGE_OOB": "FAIL", "RANGE_INV": "FAIL",
    "IDENT_NOT_IN_REPO": "FAIL", "IDENT_NOT_IN_FILE": "WARN",
    "ACRONYM_NOT_IN_REPO": "WARN",
    "PREFIX_SHORTHAND": "WARN", "SUFFIX_SHORTHAND": "WARN",
    "NO_RANGE_EVIDENCE": "WARN", "NO_LINE_ANCHOR": "WARN",
    "ANCHOR_MISSING": "FAIL", "ANCHOR_BAD": "FAIL",
    "ALLOWED": "INFO",
}

# 整仓口径（--vocab .）的目录剪枝与文本文件收录
PRUNE_DIRS = {".git", ".understand-anything", "node_modules", "__pycache__",
              "build", "dist", ".venv"}
TEXT_EXTS = (".py", ".pyi", ".md", ".yaml", ".yml", ".toml", ".cfg", ".ini",
             ".sh", ".txt", ".in", ".rst",
             # C / C++ / CUDA
             ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".hxx",
             ".cu", ".cuh",
             # TypeScript / JavaScript / 前端组件与样式
             ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte",
             ".css", ".scss", ".sass", ".less", ".html", ".htm",
             # Go / Rust / C# / JVM / 苹果系
             ".go", ".rs", ".cs", ".java", ".kt", ".kts", ".swift", ".m", ".mm",
             # 其他脚本与结构化描述
             ".rb", ".php", ".scala", ".lua", ".sql", ".proto",
             ".json", ".xml", ".xsd")
TEXT_BASENAMES = {"Makefile", "makefile", "GNUmakefile", "Dockerfile",
                  "CMakeLists.txt"}


def die(msg):
    sys.stderr.write("summary_gate: error: %s\n" % msg)
    sys.exit(2)


def is_code_like(tok):
    r"""「像代码」：长度>=3、非 ^L\d 行锚、不在停用词表（大小写不敏感），
    且（含下划线 或 t[1:] 同含大小写 或 全大写）。"""
    if len(tok) < 3 or tok.isdigit():
        return False
    if re.match(r"^L\d", tok):
        return False
    if tok.lower() in STOPWORDS:
        return False
    if "_" in tok:
        return True
    if re.search(r"[a-z]", tok) and re.search(r"[A-Z]", tok[1:]):
        return True
    if tok.isupper():
        return True
    return False


def word_hit(tok, text):
    return re.search(r"\b" + re.escape(tok) + r"\b", text) is not None


def fmt_lr(lr):
    if isinstance(lr, list) and len(lr) == 2:
        return "[%s,%s]" % (lr[0], lr[1])
    return "[-]"


def node_source_rel(node):
    fp = node.get("filePath")
    if isinstance(fp, str) and fp:
        return fp
    nid = node.get("id", "")
    parts = nid.split(":")
    return parts[1] if len(parts) > 1 else ""


# 文件级节点 id 前缀（T8 豁免判定）：除 file: 外还包括批产物生态里
# 偶见的 config: / document: 文件级形态
FILE_LEVEL_PREFIXES = ("file:", "config:", "document:")


def _zero_byte_file(node, nid, repo):
    """T8：文件级节点且源文件存在且字节数为 0 —— 0 行文件不可能有合法
    锚行号（1<=行号<=nlines 恒假），锚点表检查整体豁免（表里有条目也不
    查）；文件不存在不豁免（getsize 抛 OSError 返回 False，保持原行为）。"""
    if not nid.startswith(FILE_LEVEL_PREFIXES):
        return False
    try:
        return os.path.getsize(repo.abspath(node_source_rel(node))) == 0
    except OSError:
        return False


class Repo(object):
    """仓源码只读访问：行列表缓存 + 每文件标识符缓存。行按 \\n 切分，与
    awk 的 NR 口径一致（结尾空元素不计入行数）。"""

    def __init__(self, root):
        self.root = os.path.abspath(root)
        self._lines = {}
        self._fvocab = {}

    def abspath(self, rel):
        p = rel if os.path.isabs(rel) else os.path.join(self.root, rel)
        return os.path.normpath(p)

    def lines(self, rel):
        ap = self.abspath(rel)
        if ap not in self._lines:
            try:
                with open(ap, "r", encoding="utf-8", errors="replace") as fh:
                    self._lines[ap] = fh.read().split("\n")
            except OSError:
                self._lines[ap] = None
        return self._lines[ap]

    @staticmethod
    def nlines(ls):
        if not ls:
            return 0
        return len(ls) - (1 if ls[-1] == "" else 0)

    def fvocab(self, rel):
        ap = self.abspath(rel)
        if ap not in self._fvocab:
            ls = self.lines(rel)
            if ls is None:
                self._fvocab[ap] = None
            else:
                toks = IDENT_RE.findall("\n".join(ls))
                # 文件名词干（T3）：CLAUDE.md -> CLAUDE，使其零误报
                toks.extend(IDENT_RE.findall(os.path.basename(ap)))
                self._fvocab[ap] = frozenset(toks)
        return self._fvocab[ap]


def _vocab_files_walk(base, whole_repo):
    """yield 词汇表文件绝对路径；剪枝 PRUNE_DIRS。whole_repo 收全部文本源
    文件，否则只收 .py。"""
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in PRUNE_DIRS]
        for fn in filenames:
            if whole_repo:
                if os.path.splitext(fn)[1].lower() in TEXT_EXTS or fn in TEXT_BASENAMES:
                    yield os.path.join(dirpath, fn)
            elif fn.endswith(".py"):
                yield os.path.join(dirpath, fn)


def build_repo_vocab(repo, vocab_dirs):
    """启动时一次建好。'.'＝整仓口径；子目录口径只收 .py。"""
    vocab = set()
    for vd in vocab_dirs:
        whole_repo = vd in (".", "./")
        base = repo.root if whole_repo else repo.abspath(vd)
        if not os.path.isdir(base):
            die("--vocab 目录不存在: %s" % base)
        for path in _vocab_files_walk(base, whole_repo):
            ls = repo.lines(path)
            if ls is not None:
                vocab.update(IDENT_RE.findall("\n".join(ls)))
            # 文件名词干（T3）：CLAUDE.md -> CLAUDE，AGENTS.md -> AGENTS，
            # Makefile -> Makefile（整仓与子目录口径都收）
            vocab.update(IDENT_RE.findall(os.path.basename(path)))
    return vocab


class VocabIndex(object):
    """词汇表 + 前缀/后缀匹配索引（缩写降级用），启动时一次建好。
    前缀用正序有序表二分；后缀用词尾反转有序表二分（w 以 tok 结尾
    <==> w[::-1] 以 tok[::-1] 开头）。"""

    def __init__(self, vocab):
        self.vocab = vocab
        self._fwd = sorted(vocab)
        self._rev = sorted(w[::-1] for w in vocab)

    def has(self, tok):
        return tok in self.vocab or ("_" + tok) in self.vocab

    def prefix_matches(self, tok):
        i = bisect.bisect_left(self._fwd, tok)
        n = 0
        while i < len(self._fwd) and self._fwd[i].startswith(tok):
            n += 1
            i += 1
        return n

    def suffix_matches(self, tok):
        rt = tok[::-1]
        i = bisect.bisect_left(self._rev, rt)
        n = 0
        while i < len(self._rev) and self._rev[i].startswith(rt):
            n += 1
            i += 1
        return n


PATH_CHAR_RE = re.compile(r"[A-Za-z0-9_./-]")
IDENT_CH_RE = re.compile(r"[A-Za-z0-9_]")


def _py_target(summary, pos):
    r"""取锚（绝对位置 pos）左侧紧邻的 .py 路径。基础窗口 45 字符；若匹配
    起点前一字符仍是路径字符（token 被窗口起点切断），向左扩窗——至多到
    pos-200 或遇到非路径字符为止——再取完整匹配。无 .py 提及返回 None。"""
    off = max(0, pos - 45)
    ms = list(PYFILE_RE.finditer(summary[off:pos]))
    if not ms:
        return None
    m = ms[-1]
    start = off + m.start()
    lo = start
    limit = max(0, pos - 200)
    while lo > limit and PATH_CHAR_RE.match(summary[lo - 1]):
        lo -= 1
    if lo < start:
        ms2 = list(PYFILE_RE.finditer(summary[lo:pos]))
        if ms2:
            return ms2[-1].group(0)
    return m.group(0)


def resolve_target(summary, pos, node_rel, repo):
    """锚左窗口出现 xxx.py 则跨文件：候选＝原样 / 相对节点文件目录 / 相对
    其上级目录。返回 (目标rel, 未命中文件名)。"""
    cand = _py_target(summary, pos)
    if cand is None:
        return node_rel, None
    nd = os.path.dirname(node_rel)
    for c in (cand, os.path.join(nd, cand), os.path.join(os.path.dirname(nd), cand)):
        if repo.lines(c) is not None:
            return os.path.normpath(c), None
    return None, cand


def _left_window(summary, pos, width=45, limit=200):
    r"""锚左侧窗口（T9）：基础 width 字符；若窗口首字符是标识符字符且在
    原串里不是词首（长标识符被窗口起点切断），起点向左扩到该标识符的
    词首，上限 limit 字符。"""
    start = max(0, pos - width)
    if start > 0 and IDENT_CH_RE.match(summary[start]):
        lo = max(0, pos - limit)
        while start > lo and IDENT_CH_RE.match(summary[start - 1]):
            start -= 1
    return summary[start:pos]


def check_lref(m, summary, node_rel, repo):
    n = int(m.group(1))
    left = _left_window(summary, m.start())
    right = summary[m.end():m.end() + 40]
    target, missing = resolve_target(summary, m.start(), node_rel, repo)
    if missing is not None:
        return [("XFILE", "%s（三种候选路径均未命中）" % missing)]
    ls = repo.lines(target)
    if ls is None:
        return [("XFILE", "%s 源文件不可读" % target)]
    nl = Repo.nlines(ls)
    if n > nl:
        return [("LREF_OOB", "L%d 超过 %s 的行数 %d" % (n, target, nl))]
    idents = []
    mm = LEFT_IDENT_RE.search(left)
    if mm:
        idents.append(mm.group(1))
    mm = RIGHT_IDENT_RE.match(right)
    if mm:
        idents.append(mm.group(1))
    idents = [t for t in dict.fromkeys(idents) if is_code_like(t)]
    if not idents:
        return []
    joined = ",".join(idents)
    w2 = "\n".join(ls[max(0, n - 3):n + 2])
    if all(word_hit(t, w2) for t in idents):
        return []
    w6 = "\n".join(ls[max(0, n - 7):n + 6])
    if all(word_hit(t, w6) for t in idents):
        return [("LREF_NEAR", "L%d @%s: %s 仅在 ±6 行窗口命中" % (n, target, joined))]
    return [("LREF_MISS", "L%d @%s: %s 不在 L%d-L%d 也不在 L%d-L%d" % (
        n, target, joined, max(1, n - 2), n + 2, max(1, n - 6), n + 6))]


def check_range(m, summary, node_rel, repo):
    a, b = int(m.group(1)), int(m.group(2))
    target, missing = resolve_target(summary, m.start(), node_rel, repo)
    if missing is not None:
        return [("XFILE", "%s（三种候选路径均未命中）" % missing)]
    ls = repo.lines(target)
    if ls is None:
        return [("XFILE", "%s 源文件不可读" % target)]
    out = []
    nl = Repo.nlines(ls)
    if b > nl:
        out.append(("RANGE_OOB", "L%d-%d 终点超过 %s 的行数 %d" % (a, b, target, nl)))
    if b < a:
        out.append(("RANGE_INV", "L%d-%d 终点小于起点" % (a, b)))
    return out


def _check_anchors(node, nid, ls, table, anchor_file, add):
    entries = table.get(nid)
    if not entries:
        add("ANCHOR_MISSING", "锚点表缺少该节点（表文件: %s）" % (anchor_file or "?"))
        return
    nl = Repo.nlines(ls)
    lr = node.get("lineRange")
    bounded = (not nid.startswith("file:")) and isinstance(lr, list) and len(lr) == 2
    for ent in entries:
        if (not isinstance(ent, (list, tuple)) or len(ent) != 2
                or not isinstance(ent[0], int) or not isinstance(ent[1], str)):
            add("ANCHOR_BAD", "锚点条目格式非法: %r" % (ent,))
            continue
        ln, sub = ent
        if ls is None:
            add("ANCHOR_BAD", "行 %d：源文件不可读" % ln)
            continue
        if ln < 1 or ln > nl:
            add("ANCHOR_BAD", "行 %d 越界（文件共 %d 行）" % (ln, nl))
            continue
        if bounded and not (int(lr[0]) <= ln <= int(lr[1])):
            add("ANCHOR_BAD", "行 %d 不在节点 lineRange [%s,%s] 内" % (ln, lr[0], lr[1]))
            continue
        if sub not in ls[ln - 1]:
            add("ANCHOR_BAD", "行 %d 不含子串 %r（该行: %r）"
                % (ln, sub, ls[ln - 1].strip()[:60]))


def check_node(node, repo, vidx, allow, anchor_table, anchor_file):
    """返回该节点的 [(FLAG, detail), ...]（去重、保持出现顺序）。"""
    nid = node.get("id", "")
    if not nid.startswith(NODE_PREFIXES):
        return []
    summary = node.get("summary") or ""
    node_rel = node_source_rel(node)
    findings = []
    seen = set()

    def add(flag, detail):
        if (flag, detail) not in seen:
            seen.add((flag, detail))
            findings.append((flag, detail))

    ls = repo.lines(node_rel)
    if summary:
        ranges = list(RANGE_RE.finditer(summary))
        for m in LREF_RE.finditer(summary):
            if any(r.start() <= m.start() and m.end() <= r.end() for r in ranges):
                continue
            for flag, detail in check_lref(m, summary, node_rel, repo):
                add(flag, detail)
        for m in ranges:
            for flag, detail in check_range(m, summary, node_rel, repo):
                add(flag, detail)
        # 标识符：仓词汇表 -> 本文件词汇表两级；下划线前缀容差（w == '_' + tok）
        fv = repo.fvocab(node_rel)
        for tok in dict.fromkeys(IDENT_RE.findall(summary)):
            if not is_code_like(tok):
                continue
            if vidx.has(tok):
                if fv is not None and tok not in fv and ("_" + tok) not in fv:
                    add("IDENT_NOT_IN_FILE", "%s（在仓词汇表，但不在本文件）" % tok)
                continue
            if tok in allow:
                add("ALLOWED", "%s（allow: %s）" % (tok, allow[tok]))
                continue
            # T2：全大写缩写（无下划线）降级 WARN
            if "_" not in tok and tok.isupper():
                add("ACRONYM_NOT_IN_REPO", "%s（全大写缩写，不在 --vocab 词汇表）" % tok)
                continue
            # T6：前缀缩写——token 以下划线结尾，词汇表里有词以它开头
            if tok.endswith("_") and len(tok) >= 3:
                n = vidx.prefix_matches(tok)
                if n:
                    add("PREFIX_SHORTHAND",
                        "%s（前缀缩写，词汇表里有 %d 个词以它开头）" % (tok, n))
                    continue
            # T7：后缀缩写——token 以下划线开头，词汇表里有词以它结尾
            #（'_' + tok 容差已在 vidx.has 里查过，走到这里必不满足）
            if tok.startswith("_") and len(tok) >= 4:
                n = vidx.suffix_matches(tok)
                if n:
                    add("SUFFIX_SHORTHAND",
                        "%s（后缀缩写，词汇表里有 %d 个词以它结尾）" % (tok, n))
                    continue
            add("IDENT_NOT_IN_REPO", "%s（不在 --vocab 词汇表）" % tok)
        # T4：class/function 摘要无任何行锚，无法回源核对（file 节点不查）
        if nid.startswith(("class:", "function:")) and not (
                LREF_RE.search(summary) or RANGE_RE.search(summary)):
            add("NO_LINE_ANCHOR", "摘要没有任何行锚，无法回源核对")
        # 区间证据：class/function 的全部「像代码」标识符都不在 lineRange 内
        lr = node.get("lineRange")
        if (nid.startswith(("class:", "function:")) and isinstance(lr, list)
                and len(lr) == 2 and ls is not None):
            a0, b0 = int(lr[0]), int(lr[1])
            cl = [t for t in dict.fromkeys(IDENT_RE.findall(summary)) if is_code_like(t)]
            if cl:
                rng = "\n".join(ls[max(0, a0 - 1):max(a0 - 1, b0)])
                if not any(word_hit(t, rng) for t in cl):
                    add("NO_RANGE_EVIDENCE",
                        "L%d-%d 内未见任何摘要标识符（%s）" % (a0, b0, ",".join(cl[:6])))
    if anchor_table is not None and summary and not _zero_byte_file(node, nid, repo):
        _check_anchors(node, nid, ls, anchor_table, anchor_file, add)
    return findings


def _load_json(path, what):
    if not os.path.isfile(path):
        die("%s 不存在: %s" % (what, path))
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        die("%s 解析失败 %s: %s" % (what, path, exc))


def run_gate(args):
    if not args.vocab:
        die("gate 模式需要 --vocab <.|子目录[,子目录2]>")
    vocab_dirs = [v.strip() for v in args.vocab.split(",") if v.strip()]
    if not vocab_dirs:
        die("--vocab 为空")
    if not args.paths:
        die("gate 模式需要至少一个 <part.json> 位置参数")
    repo = Repo(args.repo)
    if not os.path.isdir(repo.root):
        die("--repo 不是目录: %s" % repo.root)
    vocab = build_repo_vocab(repo, vocab_dirs)
    vidx = VocabIndex(vocab)
    allow = {}
    if args.allow:
        allow = _load_json(args.allow, "--allow 表")
        if not isinstance(allow, dict):
            die("--allow 必须是 {token: 理由} JSON 对象")

    sections = []
    n_fail = n_warn = n_nodes = n_flagged = 0
    for part in args.paths:
        data = _load_json(part, "part 文件")
        nodes = data.get("nodes", []) if isinstance(data, dict) else []
        base = os.path.basename(part)
        anchor_table = None
        anchor_file = None
        if args.anchors and not args.no_anchors:
            anchor_file = os.path.join(args.anchors, base)
            try:
                with open(anchor_file, "r", encoding="utf-8-sig") as fh:
                    anchor_table = json.load(fh)
            except FileNotFoundError:
                anchor_table = {}
            except (OSError, ValueError) as exc:
                die("锚点表解析失败 %s: %s" % (anchor_file, exc))
            if not isinstance(anchor_table, dict):
                die("锚点表必须是 {node id: [[行号, 子串], ...]} JSON 对象")
        for node in nodes:
            if not isinstance(node, dict):
                continue
            n_nodes += 1
            findings = check_node(node, repo, vidx, allow, anchor_table, anchor_file)
            if not findings:
                continue
            if any(FLAG_LEVEL[f] in ("FAIL", "WARN") for f, _d in findings):
                n_flagged += 1
            n_fail += sum(1 for f, _d in findings if FLAG_LEVEL[f] == "FAIL")
            n_warn += sum(1 for f, _d in findings if FLAG_LEVEL[f] == "WARN")
            sec = ["## %s | %s %s" % (base, node.get("id", "?"),
                                      fmt_lr(node.get("lineRange"))),
                   "   S: %s" % (node.get("summary") or "")]
            for flag, detail in findings:
                sec.append("   - %s: %s" % (flag, detail))
            sections.append("\n".join(sec))

    final = "GATE result=%s FAIL=%d WARN=%d nodes=%d flagged=%d" % (
        "FAIL" if n_fail else "PASS", n_fail, n_warn, n_nodes, n_flagged)
    body = "\n\n".join(sections)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write((body + "\n\n" if body else "") + final + "\n")
    if args.quiet or args.report:
        print(final)
    else:
        if body:
            print(body)
            print()
        print(final)
    return 1 if n_fail else 0


def run_dump(args):
    data = _load_json(args.dump, "--dump part 文件")
    repo = Repo(args.repo)
    if not os.path.isdir(repo.root):
        die("--repo 不是目录: %s" % repo.root)
    subs = args.paths  # dump 模式：位置参数是 id 子串
    nodes = data.get("nodes", []) if isinstance(data, dict) else []
    for node in nodes:
        if not isinstance(node, dict):
            continue
        nid = node.get("id", "")
        if not nid.startswith(NODE_PREFIXES):
            continue
        if subs and not any(s in nid for s in subs):
            continue
        node_rel = node_source_rel(node)
        ls = repo.lines(node_rel)
        nl = Repo.nlines(ls)
        lr = node.get("lineRange")
        print("### %s %s" % (nid, fmt_lr(lr)))
        print("S: %s" % (node.get("summary") or ""))
        if ls is None:
            print("   （源文件不可读: %s）" % node_rel)
            continue
        if isinstance(lr, list) and len(lr) == 2:
            a, b = int(lr[0]), int(lr[1])
        else:
            a, b = 1, max(nl, 1)
        a = max(1, a)
        b = min(b, nl)
        if b < a:
            print("   （区间无效 a=%d b=%d，文件共 %d 行）" % (a, b, nl))
            continue
        total = b - a + 1
        if total <= 120:
            for i in range(a, b + 1):
                print("%04d| %s" % (i, ls[i - 1]))
        else:
            for i in range(a, a + 60):
                print("%04d| %s" % (i, ls[i - 1]))
            print("...（省略 %d 行）..." % (total - 90))
            for i in range(b - 29, b + 1):
                print("%04d| %s" % (i, ls[i - 1]))
    return 0


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(
        prog="summary_gate.py",
        description="understand 批产物摘要机械闸（只读）")
    ap.add_argument("--version", action="version", version="summary_gate 1.1.2")
    ap.add_argument("--repo", required=True, help="仓根目录")
    ap.add_argument("--vocab", help="词汇表口径：'.'＝整仓（推荐默认），或逗号分隔"
                                    "子目录（只收 .py）")
    ap.add_argument("--allow", help="allow 表 JSON：{\"<token>\": \"<理由>\"}")
    ap.add_argument("--anchors", help="锚点表目录（读 <dir>/<part 文件名>.json）")
    ap.add_argument("--no-anchors", action="store_true", help="关闭锚点表检查")
    ap.add_argument("--report", help="完整报告写入该文件，终端只打最后一行")
    ap.add_argument("--quiet", action="store_true", help="只打最后一行")
    ap.add_argument("--dump", help="复核模式：给定 part 文件，按节点打印源码区间")
    ap.add_argument("paths", nargs="*",
                    help="gate 模式＝part 文件列表；dump 模式＝id 子串（可多个）")
    args = ap.parse_args(argv)
    if args.dump:
        return run_dump(args)
    return run_gate(args)


if __name__ == "__main__":
    sys.exit(main())
