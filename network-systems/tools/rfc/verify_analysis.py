# -*- coding: utf-8 -*-
"""verify_analysis.py — L1 深度解析验收器（外部化完成判定）

用法:
  python verify_analysis.py [--dir knowledge/rfc/analysis]
      [--selection knowledge/rfc/selection.numbers] [--summary]

规则: 每个文件——
  1) 文件名 rfcNNNN-slug.md（4-5 位编号 + kebab）
  2) 元信息块（首个 --- 之前）含 T 标签（T1-T8/通用/时代）
  3) 七节结构齐全
  4) 正体汉字数（去元信息块与代码块）>= 2000
  5) 编号与文件名在 selection.numbers 中登记一致
任何一条不满足 → exit 1。
"""
import argparse
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = ['一句话定位', '历史坐标', '核心机制解析', '协议细节精读',
                     '设计权衡与批评', '知识库锚点', '实践速查']
MIN_HANZI = 2000
FNAME_RE = re.compile(r'^rfc(\d{4,5})-[a-z0-9-]+\.md$')


def parse_analysis(path):
    """单个解析文件 → 检查结果字典。"""
    path = Path(path)
    text = path.read_text(encoding='utf-8')
    m = FNAME_RE.match(path.name)
    num = int(m.group(1)) if m else None
    filename_ok = m is not None

    parts = text.split('\n---\n', 1)
    meta = parts[0]
    body = parts[1] if len(parts) > 1 else text
    stripped = re.sub(r'```.*?```', '', body, flags=re.S)  # 代码块不计字数
    stripped = re.sub(r'^#+ .*$', '', stripped, flags=re.M)  # 标题行不计字数

    tm = re.search(r'\b(T[1-8])\b|通用|时代', meta)
    t_tag = tm.group(1) if (tm and tm.group(1)) else (tm.group(0) if tm else '')

    hanzi = len(re.findall(r'[一-鿿]', stripped))
    missing = [s for s in REQUIRED_SECTIONS
               if not re.search(r'^#{2,3}\s*' + s, body, flags=re.M)]
    ok = (filename_ok and t_tag and not missing and hanzi >= MIN_HANZI)
    return {'file': path.name, 'num': num, 't_tag': t_tag, 'hanzi': hanzi,
            'missing_sections': missing, 'filename_ok': filename_ok, 'ok': ok}


def load_selection(path):
    """selection.numbers → {编号: 文件名}"""
    sel = {}
    if path and Path(path).exists():
        for line in Path(path).read_text(encoding='utf-8').splitlines():
            if line.strip():
                n, fn = line.split()
                sel[int(n)] = fn
    return sel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='knowledge/rfc/analysis')
    ap.add_argument('--selection', default='knowledge/rfc/selection.numbers')
    ap.add_argument('--summary', action='store_true')
    args = ap.parse_args()

    root = Path(args.dir)
    files = sorted(root.glob('*.md')) if root.exists() else []
    sel = load_selection(args.selection)
    fails = []
    for f in files:
        r = parse_analysis(f)
        if f.name not in sel.values():
            fails.append(f"{f.name}: 未在 SELECTION 登记")
        elif sel.get(r['num']) != f.name:
            fails.append(f"{f.name}: 与 SELECTION 文件名不一致")
        elif not r['ok']:
            why = []
            if not r['filename_ok']:
                why.append('文件名')
            if not r['t_tag']:
                why.append('T标签')
            if r['missing_sections']:
                why.append(f"缺节{r['missing_sections']}")
            if r['hanzi'] < MIN_HANZI:
                why.append(f"字数{r['hanzi']}")
            fails.append(f"{f.name}: {'; '.join(why)}")

    done = set(sel.values()) & {f.name for f in files}
    print(f'analysis: {len(files)} 篇 / 目标 {len(sel)}'
          f' | 通过 {len(files) - len(fails)}'
          f' | 完成 {len(done)}/{len(sel)}')
    if fails:
        print('FAIL 列表:')
        for x in fails:
            print(' -', x)
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
