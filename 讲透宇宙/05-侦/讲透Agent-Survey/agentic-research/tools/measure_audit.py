#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""measure_audit.py — 审计卡（audits/*-AUDIT.md）篇幅三道线：量＋判＋退出码

口径出处：归档脚本 drafts/_archive/measure.py.20261126（35 行，只许跑不许改）。
两种锚口径（--anchors，2026-12-04 起）：
  legacy＝归档脚本量法一字不改（ANCHOR／CJK／CODE 三条正则、strip()、cjk()），
    前三行输出与归档脚本逐字节相同，外加一行判定与退出码。
  v2（缺省）＝修 legacy 的两个误剥：
    ① 反引号不按顺序配对：一行里反引号不成对时，legacy 的 ANCHOR 第一分支会从
      某个反引号一路吃到下一个反引号，把中间含数字的正文一并剥掉；v2 按出现顺序
      两两配对（第 1 个开、第 2 个闭……），一行里落单的最后一个反引号按字面保留。
    ② 含数字≠锚：legacy 把含数字的任何反引号片段都当锚剥掉（`429`、`glm-5.4`、
      `v1.2`）；v2 只在配对片段是真锚时剥掉，否则整段（含反引号）保留为正文：
      ㈠ 行号引用 `:\d+`（可带 `-N` 范围、逗号／中文逗号／顿号并列，如
        `ledger.py:376-401`、`:5`、`AGENTS.md:12,15`）；
      ㈡ 书页锚 `p.\d+`（可带范围／斜杠并列，如 `p.265`、`p.753-754`、`p.22/p.48`；
        前面紧贴字母或数字的不算，防 `app.5`、`mp.3`）；
      ㈢ `L\d+`（如 `L414`；前面紧贴字母、数字或下划线的不算，防 `HTML5`、`verify_L1.py`）。
    反引号外的裸 `路径.扩展名:行号` 照旧剥（＝ANCHOR 第二分支，逐字抽出）；
    `cjk()` 与找 §3 起止的两行不变。汉字数不受锚口径影响，两口径相同。已知残余（不改）：短名续引的裸行号（如 `74`）、`pp.22` 形书页、中文「第 N 行」不剥，留作正文（四卡仅 qda L196 五处 23 字符）；`:` 后带数字的时间／比例／端口仍当锚剥（与 legacy 同）。
  输出格式四行不变；第一行末尾加「锚口径 v2｜legacy」标记（跑 legacy 做归档对照时，
  这一标记是唯一允许的不同）。

三道线（§＝按 --start／--end 圈出的节区间，缺省第 3–5 节）：
  去锚正文 A（目标线：≥8000，≥15000 照收）／汉字 B（判据：≥4500）／
  后三节去锚正文 C（判据：≥5000）。判定只看两道深度线（B、C），A 不足不判偏薄。

用法：python3 -B tools/measure_audit.py <卡> [--anchors {v2,legacy}] [--start RE] [--end RE]
退出码：0＝不偏薄；1＝偏薄（含没找到 §3 起始标题）；2＝用法或文件错误。"""
import argparse
import re
import sys

# ── legacy 量法：与归档脚本逐字相同（不许改）──────────────────────────
ANCHOR = re.compile(r"`[^`\n]*?\d+[^`\n]*?`|(?<![A-Za-z0-9_./\-])(?:[A-Za-z0-9_.\-]+/)*[A-Za-z0-9_.\-]+\.(?:py|md|yml|yaml|toml|json|jsonl|txt|cfg|ini|sh):\d+(?:-\d+)?")
CJK = re.compile(r"[一-鿿]")
CODE = re.compile(r"```.*?```", re.S)


def strip(src: str) -> str:
    src = CODE.sub("", src)
    src = ANCHOR.sub("", src)
    return re.sub(r"\s+", "", src)


def cjk(src: str) -> int:
    return len(CJK.findall(CODE.sub("", src)))


# ── v2 量法（2026-12-04）：反引号按顺序配对、只剥真锚 ──────────────────
# ANCHOR_BARE＝ANCHOR 第二分支逐字抽出：反引号外的裸 `路径.扩展名:行号` 照旧剥。
ANCHOR_BARE = re.compile(r"(?<![A-Za-z0-9_./\-])(?:[A-Za-z0-9_.\-]+/)*[A-Za-z0-9_.\-]+\.(?:py|md|yml|yaml|toml|json|jsonl|txt|cfg|ini|sh):\d+(?:-\d+)?")

# 配对片段是不是锚的判据（满足其一即整段剥掉，含两侧反引号；都含数字，
# 所以 legacy 必剥它们——v2 与 legacy 的差只在 legacy 多剥的非锚片段）：
#   ㈠ :\d+（行号，可带 -N 与逗号／中文逗号／顿号并列）；
#   ㈡ p.\d+（书页，前面贴字母/数字的不算）；
#   ㈢ L\d+（前面贴字母/数字的不算）。
BT_ANCHOR = re.compile(
    r":\d+(?:-\d+)?(?:[,，、]\d+(?:-\d+)?)*"
    r"|(?<![A-Za-z0-9])p\.\d+"
    r"|(?<![A-Za-z0-9_])L\d+"
)


def strip_v2(src: str) -> str:
    src = CODE.sub("", src)                # 先照旧剥 ``` 代码块
    out = []
    for line in src.split("\n"):
        if "`" in line:
            # parts[0]＝第 1 个反引号之前；parts[1]＝第 1–2 个反引号之间（第 1 对）；
            # parts[2]＝第 2–3 个之间；parts[3]＝第 3–4 个之间（第 2 对）……
            parts = line.split("`")
            rebuilt = [parts[0]]
            k = 1
            while k + 1 < len(parts):      # 第 2k-1 个开、第 2k 个闭，两两配对
                seg = parts[k]
                if not BT_ANCHOR.search(seg):
                    rebuilt.append("`" + seg + "`")   # 配对但非锚：整段（含反引号）保留为正文
                # 是锚：整段剥掉（含两侧反引号，与 legacy 剥 `` `锚` `` 同重）
                rebuilt.append(parts[k + 1])   # 每对闭引号之后、下一开引号之前的正文
                k += 2
            if k < len(parts):             # 反引号落单：最后一个按字面保留
                rebuilt.append("`" + parts[k])
            line = "".join(rebuilt)
        line = ANCHOR_BARE.sub("", line)   # 反引号外的裸锚照旧剥（含无反引号的行）
        out.append(line)
    return re.sub(r"\s+", "", "\n".join(out))


# ── 判定与输出 ────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser(description='审计卡篇幅三道线：去锚正文/汉字/后三节去锚正文，量＋判＋退出码（口径出处：drafts/_archive/measure.py.20261126；--anchors legacy 复现旧口径）')
    ap.add_argument('card', help='审计卡路径（如 audits/codex-AUDIT.md）')
    ap.add_argument('--anchors', choices=['v2', 'legacy'], default='v2',
                    help='锚口径：v2＝反引号按顺序配对、只剥行号/书页/L 形锚（缺省）；legacy＝归档脚本的旧量法原样')
    ap.add_argument('--start', default=r"^##+\s*3\b", metavar='RE',
                    help='§3 起始标题的正则（逐行 re.match；缺省 ^##+\\s*3\\b）')
    ap.add_argument('--end', default=r"^##+\s*(附|6\b|参考|Appendix)", metavar='RE',
                    help='结束标题的正则、不含该行（缺省 ^##+\\s*(附|6\\b|参考|Appendix)）')
    args = ap.parse_args()
    measure = strip if args.anchors == 'legacy' else strip_v2
    # 先读文件、先编译正则，再输出第一行（错误路径 stdout 不出任何东西）
    try:
        text = open(args.card, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError, ValueError):
        sys.stderr.write('ERROR: 读不到文件：%s\n' % args.card)
        sys.exit(2)
    try:
        re.compile(args.start)
    except re.error as exc:
        sys.stderr.write('ERROR: --start 不是合法的正则：%s\n' % exc)
        sys.exit(2)
    try:
        re.compile(args.end)
    except re.error as exc:
        sys.stderr.write('ERROR: --end 不是合法的正则：%s\n' % exc)
        sys.exit(2)
    lines = text.splitlines()

    # 章界（与归档脚本逐字相同）
    s = next((i for i, l in enumerate(lines) if re.match(args.start, l)), None)
    e = next((i for i, l in enumerate(lines) if i > (s or 0) and re.match(args.end, l)), len(lines))
    mid = "\n".join(lines[s:e]) if s is not None else ""

    print(f"文件: {args.card}  行数 {len(lines)}  wc -m {len(text)}  锚口径 {args.anchors}")
    print(f"§3 起始行 {None if s is None else s + 1} / 结束行(不含) {e}")
    print(f"去锚正文 {len(measure(text))} / 汉字 {cjk(text)} / §3-§5 去锚正文 {len(measure(mid))} / §3-§5 汉字 {cjk(mid)}")
    # 第 4 行：三道线判定（只看汉字、后三节两道深度线；去锚正文是目标不是判据）
    A, B, C = len(measure(text)), cjk(text), len(measure(mid))
    a = '<8000 ✗' if A < 8000 else ('≥8000 ✓' if A < 15000 else '≥15000，照收 ✓')
    b = '<4500 ✗' if B < 4500 else '≥4500 ✓'
    c = '<5000 ✗' if C < 5000 else '≥5000 ✓'
    if B >= 4500 and C >= 5000:
        verdict, rc = '不偏薄', 0
        tail = '（去锚正文不足 8000：未达目标，不判偏薄）' if A < 8000 else ''
    elif B < 4500 and C < 5000:
        verdict, rc, tail = '偏薄（汉字、后三节）', 1, ''
    elif B < 4500:
        verdict, rc, tail = '偏薄（汉字）', 1, ''
    else:
        verdict, rc, tail = '偏薄（后三节）', 1, ''
    if s is None:   # 没找到 §3 起始标题：后三节按 0 计（必偏薄），行尾追加 ⚠ 提示
        verdict += '；⚠ 没找到 §3 起始标题（--start 的正则没对上任何一行），后三节按 0 计——先确认标题写法'
    print(f"三道线：去锚正文 {A}（{a}）／汉字 {B}（{b}）／后三节去锚正文 {C}（{c}）→ {verdict}{tail}")
    sys.exit(rc)


if __name__ == '__main__':
    main()
