#!/usr/bin/env python3
# 联合课描述回填（fetch_mit.py 后处理，修两 bug）：
#  1) 源系页 courseblock code 形如 '15.3621[J]'——rstrip('J') 剥不掉 '['，键清洗须去 '[J]'
#  2) 6↔18 主库内互指的联合课（desc "See description under subject 18.405"）不需外部补抓
#  3) 二级跳：目标课自身也是联合课指针时再跳一级（6.C06 ↔ 18.C06 互指）
import json, os, re, sys
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, 'raw')


def clean(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def norm(code):
    """'15.3621[J]'/'15.3621J'/'15.3621' → '15.3621'"""
    return re.sub(r'\[?J\]?$', '', code.strip())


def parse(h):
    out = []
    for el in BeautifulSoup(h, 'lxml').select('div.courseblock'):
        t = el.select_one('h4.courseblocktitle strong')
        if not t:
            continue
        full = clean(t.get_text(' '))
        m = re.match(r'(\S+(?:-\S+)?)\s*(.*)', full)
        code, title = norm(m.group(1)), m.group(2).strip()
        joint = title.startswith('[J]')
        d = el.select_one('p.courseblockdesc')
        prereq = ''
        pe = el.select_one('span.courseblockprereq')
        if pe:
            prereq = re.sub(r'^Prereq:\s*', '', clean(pe.get_text(' ')))
        out.append({'code': code, 'title': title[3:].strip() if joint else title,
                    'desc': clean(d.get_text(' ')) if d else '', 'prereq': prereq})
    return out


def main():
    rows = json.load(open(os.path.join(BASE, 'mit_courses.json')))
    # 外部系页目标池（缓存页全量重解析，键清洗 [J]）
    targets = {}
    for f in sorted(os.listdir(RAW)):
        m = re.match(r'mit_subj_(\w+)\.html', f)
        if not m or m.group(1) in ('6', '18'):
            continue
        p = os.path.join(RAW, f)
        if os.path.getsize(p) < 20_000:
            continue
        try:
            for r in parse(open(p, errors='ignore').read()):
                r['dept'] = m.group(1)
                targets.setdefault(r['code'], r)
        except Exception as e:
            print('解析失败', f, e, file=sys.stderr)

    # 主库 norm 索引：'18.4041[J]' 与 '18.4041' 同键
    rows_idx = {}
    for k, v in rows.items():
        rows_idx.setdefault(norm(k), v)

    def resolve(code, depth=0):
        """返回真身记录或 None；主库优先，外部页次之，二级跳防环"""
        code = norm(code)
        if depth > 2:
            return None
        for pool in (rows_idx, targets):
            r = pool.get(code)
            if r and r.get('desc'):
                m2 = re.match(r'See description (?:under subject|for)\s+([\dA-Za-z.\[\]J-]+)', r['desc'])
                if m2:  # 指针再跳
                    nxt = resolve(m2.group(1), depth + 1)
                    if nxt:
                        return nxt
                return r
        return None

    n_fix = n_ext = 0
    alias_out = {}
    for k, v in rows.items():
        m = re.match(r'See description (?:under subject|for)\s+([\dA-Za-z.\[\]J-]+)', v['desc'])
        if not m:
            continue
        tgt = resolve(m.group(1))
        if tgt:
            v['joint_with'] = tgt['code']
            v['desc'] = tgt['desc']
            if tgt.get('prereq') and not v.get('prereq'):
                v['prereq'] = tgt['prereq']
            if tgt.get('title') and tgt['title'] != v['title']:
                v['canonical_title'] = tgt['title']
            alias_out[k] = {'target': tgt['code'], 'dept': tgt.get('dept', 'MIT-main'),
                            'title': tgt.get('title', '')}
            if tgt.get('dept') == 'MIT-main':
                n_fix += 1
            else:
                n_ext += 1
    json.dump(rows, open(os.path.join(BASE, 'mit_courses.json'), 'w'), ensure_ascii=False, indent=1)
    json.dump(alias_out, open(os.path.join(BASE, 'mit_alias_targets.json'), 'w'), ensure_ascii=False, indent=1)
    left = [k for k, v in rows.items() if v['desc'].startswith('See description')]
    print(f'联合课回填：主库互指 {n_fix} + 外部系页 {n_ext}；残留指针 {len(left)} 门 {left[:8]}')


if __name__ == '__main__':
    main()
