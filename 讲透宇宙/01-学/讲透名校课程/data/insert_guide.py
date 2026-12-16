#!/usr/bin/env python3
# 把 GUIDE.md 中对应小节插入各校 md 文首（紧跟标题+数据源行之后）
import re, os

BASE = '~/ai/work4ai/讲透宇宙/01-学/讲透名校课程'
guide = open(os.path.join(BASE, 'GUIDE.md')).read()


def section(anchor):
    """取 '### anchor' 小节全文（到下一个同级/更高级标题前）"""
    m = re.search(rf'(### {re.escape(anchor)}\n.*?)(?=\n### |\n## |\Z)', guide, re.S)
    return m.group(1).strip() if m else ''


TARGETS = {
    'STANFORD-CS.md': ['斯坦福 CS：三大支柱 + Track 制'],
    'STANFORD-MATH.md': [],          # 数学导读见 CS 节末"数学配合"行，文首只留指引
    'MIT-EECS.md': ['MIT EECS：新课号谱系下的主线'],
    'MIT-MATH.md': [],
    'CMU-CS.md': ['CMU SCS：三门范式基石 + 15-/10- 双系'],
    'CMU-MATH.md': [],
}

CROSSREF = {
    'STANFORD-CS.md': 'MIT 课号改革对照表',
    'MIT-EECS.md': 'MIT 课号改革对照表',
    'MIT-MATH.md': 'MIT 课号改革对照表',
}

for fname, anchors in TARGETS.items():
    p = os.path.join(BASE, fname)
    if not os.path.exists(p):
        print('skip(不存在):', fname)
        continue
    md = open(p).read()
    # 剥离旧导读（幂等）：从 '<!-- GUIDE:' 到 '<!-- /GUIDE -->'
    md = re.sub(r'<!-- GUIDE:.*?-->\n\n?', '', md, flags=re.S)
    body = '\n\n'.join(section(a) for a in anchors if section(a)).strip()
    hdr = []
    if body:
        hdr.append(f'<!-- GUIDE: {anchors[0]} -->\n{body}\n<!-- /GUIDE -->')
    cx = CROSSREF.get(fname)
    tip = '完整三校路线图与选课逻辑见本目录 [GUIDE.md](GUIDE.md)'
    if cx and fname != 'MIT-EECS.md':
        tip += f'（含[{cx}](GUIDE.md)）'
    elif fname == 'MIT-EECS.md':
        tip += '（文首含 2021-2026 新课号对照表——旧号资料换算必备）'
    hdr.append(f'> 📖 {tip}')
    block = '\n\n'.join(hdr)
    # 插到首行标题后
    lines = md.split('\n')
    if lines and lines[0].startswith('# '):
        out = lines[0] + '\n\n' + block + '\n' + '\n'.join(lines[1:]).lstrip('\n')
    else:
        out = block + '\n\n' + md
    open(p, 'w').write(out)
    print(f'{fname}: 导读已插（{len(block)} 字符）')
