#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""linecount_check.py — 文件级节点摘要「（N 行」与真实行数对账（model-ops T12；2026-12-10）。

背景：批分析工人给文件级节点写「（N 行）」时用 len(text.split('\n')) 计数，文件以
换行结尾时多算 1（lm-eval 文档工人报「实测 987、你们说 988」才暴露；13 个已收官
终图普查出 60+ 处，机器闸全绿没人发现）。本工具对每个 file／config／document／
service 节点，取摘要前 120 字符里第一个「（N 行」形态的数字（引导字符＝全角／半角
括号、顿号、冒号、空白），与该文件真实行数比：
  OK    N == 真实
  FAIL  N == 真实+1（+1 型——split 口径多算，不可能的行数）
  WARN  其余（多为类／函数长度或「约 N 行」；已知「N＝真实−1」的 wc -l 口径
        条目也落这里，属口径歧义，人工看，不算失败）

真实行数口径＝nl -ba 末行（＝wc -l，末行无换行符时 +1；空文件 0）。

--write：只修 +1 型（把数字改成真实值），写前先备份 <graph>.bak-linecount；
WARN／ok 节点一律不动；没有 +1 型时不写盘、不留备份。图文件写 .tmp 再
os.replace（原子）；json 保持 ensure_ascii=False 无缩进（与既有终图格式一致）。

用法：python3 -B tools/linecount_check.py [--write] <repo> <graph.json> [<graph.json>...]
输出：每个问题一行 `FAIL|WARN\t<图名>\t<节点 id>\tLINECOUNT_PLUS1|LINECOUNT_MISMATCH\tclaimed=<n> real=<r>`；
每图一行小结 `<图名>\tok=<a> plus1=<b> warn=<c>[ fixed=<k>]`；
末行 `LINECOUNT result=PASS|FAIL files=<f> ok=<a> plus1=<b> warn=<c>`；
plus1>0（--write 时按修后余量计）⇒ FAIL、退出码 1。
节点文件不在盘上（或摘要无「（N 行」形态）⇒ 跳过不计数。
只读除 --write 的图文件本身外不动任何文件；仅标准库；Python 3.8 兼容；
同输入同输出（--write 幂等：修完再跑是纯检查）。
"""
import argparse
import json
import os
import re
import shutil
import sys

NODE_TYPES = ('file', 'config', 'document', 'service')
# 引导字符＝全角／半角括号、中文逗号顿号冒号、空白；数字后可空一格再接「行」
CLAIM_RE = re.compile(u'[（(，、：:\\s](\\d{1,6})\\s*行')
WINDOW = 120


def nlines(path):
    """nl -ba 末行口径：空文件 0；否则 '\n' 计数，末行无换行符 +1。"""
    with open(path, 'rb') as fh:
        b = fh.read()
    if not b:
        return 0
    return b.count(b'\n') + (0 if b.endswith(b'\n') else 1)


def parse_args(argv):
    ap = argparse.ArgumentParser(
        description='文件级节点摘要「（N 行」与真实行数对账（+1 型可 --write 修复）')
    ap.add_argument('--write', action='store_true',
                    help='只修 +1 型（claimed==real+1），先备份 .bak-linecount')
    ap.add_argument('repo', help='仓根（节点 filePath 相对它）')
    ap.add_argument('graphs', nargs='+', help='批产物 part.json 或终图 json')
    return ap.parse_args(argv)


def check_graph(repo, graph_path, do_write):
    """返回 (ok, plus1, warn)。do_write 时顺手修 +1 型并落盘（返回的 plus1
    按修后余量计＝0——+1 型都能修）。"""
    with open(graph_path, encoding='utf-8') as fh:
        g = json.load(fh)
    ok = plus1 = warn = 0
    changed = []
    gname = os.path.basename(graph_path)
    for n in g.get('nodes', []):
        if n.get('type') not in NODE_TYPES:
            continue
        s = n.get('summary') or ''
        m = CLAIM_RE.search(s[:WINDOW])
        if not m:
            continue
        nid = n.get('id', '')
        path = n.get('filePath') or (
            nid.split(':', 1)[1] if ':' in nid else nid)
        fp = os.path.join(repo, path)
        if not os.path.isfile(fp):
            continue                      # 节点文件不在盘上：跳过不计数
        real = nlines(fp)
        claimed = int(m.group(1))
        if claimed == real:
            ok += 1
        elif claimed == real + 1:
            plus1 += 1
            print('FAIL\t%s\t%s\tLINECOUNT_PLUS1\tclaimed=%d real=%d'
                  % (gname, nid, claimed, real))
            if do_write:
                a, b = m.start(1), m.end(1)
                n['summary'] = s[:a] + str(real) + s[b:]
                changed.append((nid, claimed, real))
        else:
            warn += 1
            print('WARN\t%s\t%s\tLINECOUNT_MISMATCH\tclaimed=%d real=%d'
                  % (gname, nid, claimed, real))
    fixed = len(changed)
    if do_write:
        plus1 -= fixed                    # +1 型都修了，按修后余量计
        if changed:
            shutil.copy2(graph_path, graph_path + '.bak-linecount')
            tmp = graph_path + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as fh:
                json.dump(g, fh, ensure_ascii=False)
            os.replace(tmp, graph_path)
    line = '%s\tok=%d plus1=%d warn=%d' % (gname, ok, plus1, warn)
    if do_write and fixed:
        line += ' fixed=%d' % fixed
    print(line)
    for nid, claimed, real in changed[:6]:
        print('    fixed %s %d -> %d' % (nid, claimed, real))
    return ok, plus1, warn


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    ok = plus1 = warn = 0
    for gp in args.graphs:
        a, b, c = check_graph(args.repo, gp, args.write)
        ok += a
        plus1 += b
        warn += c
    result = 'FAIL' if plus1 > 0 else 'PASS'
    print('LINECOUNT result=%s files=%d ok=%d plus1=%d warn=%d'
          % (result, len(args.graphs), ok, plus1, warn))
    return 1 if plus1 > 0 else 0


if __name__ == '__main__':
    sys.exit(main())
