#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""sig_check.py — 批产物函数摘要的「签名／常量」对账（model-ops T10；2026-12-10）。

背景：摘要闸抓不到「参数表是凭别的版本的印象写的」。本工具用 AST 对账：
① 摘要以「(参数表)」开头的 function 节点，参数表里的标识符必须是该定义的
   形参 ∪ 体内名字（Name／Attribute，含嵌套）里的名字（PARAM_NOT_IN_DEF，FAIL）；
② 摘要正文里的数字常量与引号串要在节点行段（AST lineno–end_lineno，
   装饰器行不算）的源码文本里原样出现（CONST_NOT_IN_RANGE，WARN）。降噪口径：
   - 行号豁免：`L\d+`／`L\d+-\d+`、`path:N`／`:N` 锚里的数字、「第 N 行」「N 行」
     里的数字一律不算常量；
   - 计数豁免：数字后紧跟中文量词（个处条项类种层批件步位列张份组路段家字节
     篇倍维）或前是「第约共近超逾」的不算（计数类主张另有量具）；
   - 数字只认代码语境：反引号代码跨度内，或紧跟在 `=`/`:`/`(`/`,`/`[`/`*`/`/`
     之后的；其余数字不管；
   - 引号串只认直引号 `"…"`／`'…'`（长度 >=3、内部不含中文）；反引号跨度不参与
     常量检查（其标识符真伪由 summary_gate 的 IDENT 检查负责）；
   - 豁免可叠加：4 位年份（19xx/20xx）、x.y.z 版本号、arXiv 式 dddd.ddddd、
     带 % 的百分数、--allow <json> 追加的仓外专名照旧。
同名全路径的重复定义取**全部定义的并集**再判；解析失败的文件跳过并计数，
其节点按 unresolved 计。

用法：/home/lwz/miniforge3/bin/python -W ignore -B tools/sig_check.py \
        --repo <仓根> <part.json> [<part.json> ...] [--allow <json>]
（也接受终图 knowledge-graph.json：取其 nodes）

输出：每个问题一行 `FAIL|WARN\\t<节点 id>\\t<标志>\\t<不在的名字或常量>\\t<真实形参>`；
末行 `SIG result=PASS|FAIL files=<f> nodes=<n> checked=<c> param_bad=<a> const_warn=<b> unresolved=<u>`；
param_bad>0 或 unresolved>0 ⇒ FAIL 且退出码 1（const_warn 只是 WARN）。
nodes＝function＋class 节点数；checked＝做了参数表检查的 function 节点数；
param_bad／const_warn／unresolved 均按**节点**计。只读；仅标准库；
**只保证 miniforge 3.12**（要解析仓内新语法）；同输入同输出。
"""
import argparse
import ast
import json
import keyword
import os
import re
import sys

IDENT_RE = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
# 剥引号串要先认字符串前缀（r/b/u/f 组合，<=2 个）：参数表照抄 def 行的
# r"…" 默认值时，前缀 r 若不连引号一起剥会被当成标识符误报（T11c）
STRIP_STR_RE = re.compile(r'[rRbBuUfF]{0,2}"[^"]*"'
                          r'|[rRbBuUfF]{0,2}\'[^\']*\'')
# 参数表截到第一个「)」可能正好落在 raw-string 内（如 r"#### (\-?[0-9\.]+)"），
# 引号串不闭合、上面的完整串剥不掉——把孤立的「前缀字母＋引号」整段抹掉
# （串内容多为纯符号正则，抹后无可抽标识符）
PREFIX_QUOTE_RE = re.compile(r'[rRbBuUfF]{0,2}["\']')
STR_RE = re.compile(r'"([^"\n]{3,})"' r"|'([^'\n]{3,})'")
NUM_RE = re.compile(r'\d+(?:\.\d+)+(?:[eE][+-]?\d+)?'
                    r'|\d+(?:[eE][+-]?\d+)'
                    r'|\d+')
YEAR_RE = re.compile(r'^(?:19|20)\d{2}$')
VER_RE = re.compile(r'^v?\d+(?:\.\d+){2,}$')
ARXIV_RE = re.compile(r'^\d{4}\.\d{4,5}$')
# 行号形态（先抹掉再抽数字）：L44-47／path:123／:123-125／「N 行」
LINE_NO_RES = (
    re.compile(r'(?<![A-Za-z0-9_])[Ll]\d+(?:-\d+)?'),
    re.compile(r'(?<=:)\d+(?:-\d+)?'),
    re.compile(r'\d+(?:-\d+)?(?=\s*行)'),
)
MEASURE_WORDS = u'个处条项类种层批件步位列张份组路段家字节篇倍维'
ORDINAL_PRE = u'第约共近超逾'
CODE_PREV = '=:,([*/'
SCI_RE = re.compile(r'(?<![A-Za-z_])[0-9]*\.?[0-9]+[eE][+-]?[0-9]+')


def _has_cjk(text):
    return any(0x4E00 <= ord(c) <= 0x9FFF for c in text)


def _mask_line_numbers(summary):
    """把行号形态的数字整段替换成等长空格（保持其余位置不变）。"""
    masked = summary
    for pat in LINE_NO_RES:
        masked = pat.sub(lambda m: ' ' * (m.end() - m.start()), masked)
    return masked


def _backtick_spans(masked):
    """左起成对配对反引号，返回 [(开, 闭)…]（落单的尾部反引号不成跨度）。"""
    opens = [i for i, c in enumerate(masked) if c == '`']
    return [(opens[k] + 1, opens[k + 1]) for k in range(0, len(opens) - 1, 2)]


def summary_consts(summary, allow):
    """抽数字常量与直引号串（含全部豁免判定）。返回未豁免的 token 列表。

    数字：行号豁免 → 计数豁免（量词／第约共近超逾）→ 代码语境门（反引号跨度内
    或紧跟 =:(,[*/）→ 原有年份／版本／arXiv／百分数／allow 豁免。
    串：只认直引号 "…"/'…'（长度 >=3、无中文）＋ allow 豁免；
    反引号跨度不参与常量检查。
    """
    masked = _mask_line_numbers(summary)
    spans = _backtick_spans(masked)
    out = []
    for m in NUM_RE.finditer(masked):
        tok = m.group(0)
        s, e = m.start(), m.end()
        after2 = masked[e:e + 2]
        after = after2[0] if after2 and after2[0] != ' ' else after2[1:2]
        before = masked[:s].rstrip()[-1:]
        if after and after in MEASURE_WORDS:
            continue
        if before and before in ORDINAL_PRE:
            continue
        in_code = any(a <= s < b for a, b in spans)
        prev = masked[s - 1] if s > 0 else ''
        if not in_code and prev not in CODE_PREV:
            continue
        if (YEAR_RE.match(tok) or VER_RE.match(tok) or ARXIV_RE.match(tok)
                or after == '%' or tok in allow):
            continue
        out.append(tok)
    for m in STR_RE.finditer(masked):
        tok = m.group(1) or m.group(2)
        if len(tok) < 3 or _has_cjk(tok) or tok in allow:
            continue
        out.append(tok)
    return out


def parse_args(argv):
    ap = argparse.ArgumentParser(
        description='批产物函数摘要的签名／常量 AST 对账（只读）')
    ap.add_argument('--repo', required=True, help='仓根（节点路径相对它）')
    ap.add_argument('parts', nargs='+', help='批产物 part.json 或终图 json')
    ap.add_argument('--allow', help='豁免名单 json：{token: 理由一句}')
    return ap.parse_args(argv)


def param_table_ids(summary):
    """摘要以「(」开头 ⇒ 取到第一个「)」的参数表，返回其中标识符；否则 None。

    先剥引号串（连同 r/b/u/f 前缀）、再抹科学计数法（eps=1e-8／.5e-8／1E+8——
    否则其中的 e/E 会被当成标识符误报 PARAM_NOT_IN_DEF）、再抹孤立的
    「前缀字母＋引号」（参数表截到第一个「)」落在 raw-string 内时串不闭合），
    最后抽标识符；标识符是 Python 关键字（如照抄 def 行默认值 lambda x: x 的
    lambda）或 self／cls（嵌套闭包参数表里写外层 self 属正常）的豁免（T11c）。"""
    s = summary.strip()
    if not s.startswith('('):
        return None
    head = s[1:s.find(')')] if ')' in s else s[1:]
    seg = PREFIX_QUOTE_RE.sub(' ', SCI_RE.sub(' ',
            STRIP_STR_RE.sub(' ', head)))
    return [x for x in IDENT_RE.findall(seg)
            if x not in ('True', 'False', 'None', 'self', 'cls')
            and not keyword.iskeyword(x)]


class DefMap(object):
    """一个源文件的「全路径 → 定义」表；同名全路径取并集。"""

    def __init__(self):
        self.defs = {}

    def add(self, fullname, params, names, lo, hi):
        if fullname in self.defs:
            d = self.defs[fullname]
            for p in params:
                if p not in d['params']:
                    d['params'].append(p)
            d['names'] |= names
            d['lo'] = min(d['lo'], lo)
            d['hi'] = max(d['hi'], hi)
        else:
            self.defs[fullname] = {'params': list(params), 'names': set(names),
                                   'lo': lo, 'hi': hi}


def parse_source(path):
    """返回 (DefMap, 源码行列表)；读不到／解析失败返回 (None, None)。"""
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            src = fh.read()
        tree = ast.parse(src)
    except Exception:
        return None, None
    dm = DefMap()
    lines = src.split('\n')

    def walk(node, pre):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = pre + ch.name
                a = ch.args
                params = [x.arg for x in
                          list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs)]
                if a.vararg:
                    params.append(a.vararg.arg)
                if a.kwarg:
                    params.append(a.kwarg.arg)
                names = {n.id for n in ast.walk(ch)
                         if isinstance(n, ast.Name)}
                names |= {n.attr for n in ast.walk(ch)
                          if isinstance(n, ast.Attribute)}
                names |= set(params)
                dm.add(q, params, names, ch.lineno, ch.end_lineno)
                walk(ch, q + '.')
            elif isinstance(ch, ast.ClassDef):
                q = pre + ch.name
                names = {n.id for n in ast.walk(ch)
                         if isinstance(n, ast.Name)}
                names |= {n.attr for n in ast.walk(ch)
                          if isinstance(n, ast.Attribute)}
                dm.add(q, [], names, ch.lineno, ch.end_lineno)
                walk(ch, q + '.')
            else:
                walk(ch, pre)

    walk(tree, '')
    return dm, lines


class Repo(object):

    def __init__(self, root):
        self.root = root
        self.cache = {}
        self.failed_files = 0

    def get(self, rel):
        if rel not in self.cache:
            dm, lines = parse_source(os.path.join(self.root, rel))
            if dm is None:
                self.failed_files += 1
            self.cache[rel] = (dm, lines)
        return self.cache[rel]


def real_params_disp(params):
    disp = list(params)
    if disp[:1] in (['self'], ['cls']):
        disp = disp[1:]
    return ', '.join(disp) if disp else '-'


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    allow = {}
    if args.allow:
        with open(args.allow, encoding='utf-8') as fh:
            allow = json.load(fh)
    repo = Repo(args.repo)

    n_nodes = 0
    checked = 0
    param_bad = 0
    const_warn = 0
    unresolved = 0
    for part in args.parts:
        with open(part, encoding='utf-8') as fh:
            data = json.load(fh)
        for n in data.get('nodes', []):
            t = n.get('type')
            if t not in ('function', 'class'):
                continue
            n_nodes += 1
            nid = n.get('id', '')
            summary = n.get('summary') or ''
            rest = nid.split(':', 1)[1] if ':' in nid else ''
            if ':' not in rest:
                unresolved += 1
                print('FAIL\t%s\tUNRESOLVED\tid 缺路径或全路径\t-' % nid)
                continue
            path, fullname = rest.rsplit(':', 1)
            dm, lines = repo.get(path)
            if dm is None or fullname not in dm.defs:
                unresolved += 1
                why = '文件读不到或解析失败' if dm is None else '无该定义'
                print('FAIL\t%s\tUNRESOLVED\t%s\t-' % (nid, why))
                continue
            d = dm.defs[fullname]
            disp = real_params_disp(d['params'])

            # —— 检查一（FAIL）：参数表 ——
            if t == 'function':
                ids = param_table_ids(summary)
                if ids is not None:
                    checked += 1
                    bad = [x for x in ids if x not in d['names']]
                    if bad:
                        param_bad += 1
                        for x in bad:
                            print('FAIL\t%s\tPARAM_NOT_IN_DEF\t%s\t%s'
                                  % (nid, x, disp))

            # —— 检查二（WARN）：常量 ——
            range_text = '\n'.join(lines[d['lo'] - 1:d['hi']])
            badc = [c for c in summary_consts(summary, allow)
                    if c not in range_text]
            if badc:
                const_warn += 1
                for c in badc:
                    print('WARN\t%s\tCONST_NOT_IN_RANGE\t%s\t%s'
                          % (nid, c, disp))

    bad = param_bad + unresolved
    result = 'FAIL' if bad > 0 else 'PASS'
    print('SIG result=%s files=%d nodes=%d checked=%d param_bad=%d '
          'const_warn=%d unresolved=%d'
          % (result, len(args.parts), n_nodes, checked, param_bad,
             const_warn, unresolved))
    if repo.failed_files:
        print('（注：%d 个文件读不到或解析失败，已跳过）' % repo.failed_files,
              file=sys.stderr)
    return 1 if bad > 0 else 0


if __name__ == '__main__':
    sys.exit(main())
