#!/usr/bin/env python3
"""finalize_catalog.py — 阶段 A' 产出 1(catalog.tsv)。

输入:resolved-final.tsv(16 列,行数见运行输出)+ link-report.tsv(7 列)+
     repos/<org>/<name>(软链/克隆)+ status/<org>_<name> + dw-batch/status/<org>_<name> +
     $W4/<org>_<name>/{deepwiki/INDEX.md, repo-docs/_filelist.txt}
输出:catalog.tsv(19 列,一行一 slug;空 slug 行以 name 为键独立保留)
幂等可重跑;不联网(git rev-parse 只读本地,软链经 realpath 解析)。

用法:python3 tools/finalize_catalog.py [--no-readme]
"""
import csv, os, subprocess, sys, datetime

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W4 = '~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps'
STALE_CUTOFF = '2024-11-27'

COLS = ['slug', 'family', 'subfamily', 'name', 'other_names', 'kind', 'stars',
        'license', 'pushed_at', 'archived', 'fork', 'method', 'confidence',
        'local_status', 'commit', 'dw_status', 'dw_unit', 'graph', 'flags']


def read_tsv(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def clean(s):
    """字段内禁 tab/换行。"""
    return (s or '').replace('\t', ' ').replace('\n', ' ').replace('\r', ' ').strip()


def git_head(path):
    try:
        r = subprocess.run(['git', '-C', path, 'rev-parse', '--short', 'HEAD'],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return None


def unit_name(slug):
    return slug.lower().replace('/', '_')


def classify_local(slug):
    """返回 (local_status, commit)。"""
    if not slug:
        return 'missing', 'none'
    repopath = os.path.join(M, 'repos', *slug.split('/'))
    if os.path.islink(repopath) or os.path.isdir(repopath):
        real = os.path.realpath(repopath)
        head = git_head(real)
        if os.path.islink(repopath):
            st = 'symlink' if head else 'half_clone'
        else:
            st = 'clone' if head else 'half_clone'
        return st, (head or 'none')
    stfile = os.path.join(M, 'status', unit_name(slug))
    first = None
    if os.path.exists(stfile):
        with open(stfile) as f:
            parts = f.read().split()
        first = parts[0] if parts else None
    if first == 'GONE':
        return 'gone', 'none'
    if first == 'EMPTY':
        return 'empty', 'none'
    if first == 'FAIL':
        return 'fail', 'none'
    # 无 status(status 缺失,或 DONE 但目录不存在=异常):既无目录也无有效 status
    return 'missing', 'none'


def classify_dw(slug, link_dw):
    """返回 (dw_status, dw_unit)。link_dw=组内 link-report 首个非 none 的 dw 值。"""
    if not slug:
        return 'NONE', ''
    stfile = os.path.join(M, 'dw-batch', 'status', unit_name(slug))
    first = None
    if os.path.exists(stfile):
        with open(stfile) as f:
            parts = f.readline().split()
        first = parts[0] if parts else None
    unit = os.path.join(W4, unit_name(slug))
    if first == 'DONE':  # DONE TRUE_100 [reconciled(...)]
        if os.path.isfile(os.path.join(unit, 'deepwiki', 'INDEX.md')):
            return 'TRUE_100', unit
        return 'NOT_INDEXED', unit
    if link_dw:
        if link_dw.startswith('EXISTS_OLD:'):
            seg = link_dw.split(':', 2)
            return 'EXISTS_OLD', (seg[2] if len(seg) > 2 else '')
        if link_dw.startswith('EXISTS:'):
            return 'EXISTS', link_dw.split(':', 1)[1]
    if first == 'NOT_INDEXED':
        fl = os.path.join(unit, 'repo-docs', '_filelist.txt')
        if os.path.isfile(fl) and os.path.getsize(fl) > 0:
            return 'REPO_DOCS', unit
        return 'NOT_INDEXED', unit
    if first == 'ERROR':
        return 'NOT_INDEXED', unit
    return 'NONE', ''


def build():
    resolved = read_tsv(os.path.join(M, 'resolved-final.tsv'))
    linkrep = read_tsv(os.path.join(M, 'link-report.tsv'))
    if len(resolved) != len(linkrep):
        print(f'[warn] 行数不一致 resolved={len(resolved)} link={len(linkrep)}')

    # 聚合:slug(大小写不敏感)为键;空 slug 行以 name 为键。
    groups = {}
    order = []

    def keyof(r):
        s = r['slug'].strip()
        return ('slug', s.lower()) if s else ('name', r['name'])

    mismatch = 0
    for i, (r, l) in enumerate(zip(resolved, linkrep)):
        if r['name'] != l['name'] or r['slug'].strip().lower() != l['slug'].strip().lower():
            mismatch += 1
        k = keyof(r)
        if k not in groups:
            groups[k] = {'first': r, 'rows': [r],
                         'link_dw': None, 'graph': '', 'link_notes': []}
            order.append(k)
            g = groups[k]
        else:
            g = groups[k]
            g['rows'].append(r)
        # link-report 信息(组内首个非 none)
        if l:
            g['link_notes'].append(l.get('note', ''))
            if not g['link_dw'] and l.get('dw', 'none') != 'none':
                g['link_dw'] = l['dw']
            if not g['graph'] and l.get('graph', 'none') != 'none':
                g['graph'] = l['graph']
    if mismatch:
        print(f'[warn] resolved/link name/slug 不一致行数={mismatch}')

    # 空 slug 行 name 唯一性检查
    empty_names = [r['name'] for r in resolved if not r['slug'].strip()]
    dup_names = {n for n in empty_names if empty_names.count(n) > 1}
    if dup_names:
        print(f'[warn] 空 slug 行 name 重复(已按 name 合并): {dup_names}')

    out_rows = []
    for k in order:
        g = groups[k]
        first = g['first']
        slug = first['slug'].strip()
        others = [r['name'] for r in g['rows'][1:]]
        all_notes = '|'.join(r['note'] for r in g['rows'] if r['note']) + '|' + '|'.join(g['link_notes'])
        any_renamed = any(r['method'] == 'RENAMED' for r in g['rows'])
        any_archived = any(r['archived'] == '1' for r in g['rows'])
        any_fork = any(r['fork'] == '1' for r in g['rows'])
        local_status, commit = classify_local(slug)
        dw_status, dw_unit = classify_dw(slug, g['link_dw'])

        flags = []
        if others or 'dup_of=' in all_notes:
            flags.append('dup')
        if any_renamed:
            flags.append('renamed')
        if any_archived:
            flags.append('archived')
        pa = first['pushed_at'].strip()
        if pa and pa < STALE_CUTOFF:
            flags.append('stale_2y')
        if any_fork:
            flags.append('fork')
        if first['kind'] == 'generic':
            flags.append('generic')
        if first['kind'] == 'commercial':
            flags.append('commercial')
        if not slug and first['hf_id'].strip():
            flags.append('hf_only')
        if first['confidence'] == 'unresolved':
            flags.append('unresolved')
        if first['confidence'] == 'review':
            flags.append('review')
        if first['license'] == 'none':
            flags.append('no_license')
        st = first['stars'].strip()
        if st.isdigit() and int(st) < 100:
            flags.append('tiny_lt100')
        if local_status == 'missing':
            flags.append('no_local')
        if dw_status in ('NONE', 'NOT_INDEXED'):
            flags.append('no_dw')
        if any(r['note'].startswith('remote_404:') for r in g['rows']):
            flags.append('remote_404')

        row = [slug, first['family'], first['subfamily'], first['name'],
               ';'.join(others), first['kind'], first['stars'], first['license'],
               first['pushed_at'], first['archived'], first['fork'], first['method'],
               first['confidence'], local_status, commit, dw_status, dw_unit,
               g['graph'], ';'.join(flags)]
        row = [clean(x) for x in row]
        assert len(row) == len(COLS), f'列数断言失败: {row}'
        out_rows.append(row)

    tmp = os.path.join(M, 'catalog.tsv.tmp')
    with open(tmp, 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(COLS)
        for row in out_rows:
            assert len(row) == 19
            w.writerow(row)
    os.replace(tmp, os.path.join(M, 'catalog.tsv'))
    print(f'[ok] catalog.tsv 写入 {len(out_rows)} 数据行(+表头)')

    # ---- 计数(供对账) ----
    from collections import Counter
    nonempty = [r for r in out_rows if r[0]]
    print('非空 slug 行数:', len(nonempty))
    print('local_status(非空 slug):', dict(Counter(r[13] for r in nonempty)))
    print('dw_status(非空 slug):', dict(Counter(r[15] for r in nonempty)))
    print('dw_status(空 slug):', dict(Counter(r[15] for r in out_rows if not r[0])))
    fl = Counter()
    for r in out_rows:
        for x in r[18].split(';'):
            if x:
                fl[x] += 1
    print('flags:', dict(fl.most_common()))
    print('graph 非空行数:', sum(1 for r in out_rows if r[17]))
    print('family:', dict(Counter(r[1] for r in out_rows)))
    return out_rows


FAMILY_ZH = [('A', 'A · 改造(微调/合并/剪枝/量化/蒸馏)'),
             ('M', 'M · Mapping 家族(超网络/网络态射/模型缝合/重基准/潜空间映射/表征对齐)'),
             ('B', 'B · 理解(可解释/归因)'),
             ('C', 'C · 安全合规(水印/对抗鲁棒/红队/护栏/公平/隐私)'),
             ('D', 'D · 自动化管理(HPO/AutoML/提示优化/实验跟踪/数据版本/监控/合成数据/分词器)'),
             ('E', 'E · 转换训练部署(格式转换/推理部署)'),
             ('F', 'F · 获取检索(数据获取与检索)')]
LOCAL_ZH = {'symlink': '软链', 'clone': '克隆', 'missing': '缺', 'half_clone': '半截',
            'empty': '空仓', 'gone': '失效', 'fail': '失效'}
DW_ZH = {'TRUE_100': '新', 'EXISTS': '既有', 'EXISTS_OLD': '旧名', 'REPO_DOCS': 'docs',
         'NOT_INDEXED': '未收录', 'NONE': '无'}


def esc(s):
    return (s or '').replace('|', '\\|').replace('\n', ' ')


def dw_pages(unit):
    """deepwiki 页数:INDEX 头部『结构 N 页』,失败则数 .md 文件(不含 INDEX)。"""
    idx = os.path.join(unit, 'deepwiki', 'INDEX.md')
    if os.path.isfile(idx):
        with open(idx) as f:
            head = f.read(2000)
        import re
        m = re.search(r'结构\s*(\d+)\s*页', head)
        if m:
            return int(m.group(1))
        d = os.path.join(unit, 'deepwiki')
        return len([x for x in os.listdir(d) if x.endswith('.md') and x != 'INDEX.md'])
    return 0


def rd_files(unit):
    fl = os.path.join(unit, 'repo-docs', '_filelist.txt')
    if os.path.isfile(fl):
        with open(fl) as f:
            return sum(1 for _ in f)
    return 0


def write_readme(rows):
    from collections import defaultdict, OrderedDict, Counter
    gen = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    lines = []
    lines.append('# model-ops · 模型操作清单目录(catalog)')
    lines.append('')
    lines.append(f'> 一句话定位:另一 AI 的「模型操作」汇编(314 条)的核实落地目录——每条给 slug/'
                 f'许可/星数/最近推送/本地克隆/知识产物(DW·repo-docs·图谱)的形式化台账。')
    lines.append(f'> 生成时间 {gen} · 由 `tools/finalize_catalog.py` 从 '
                 f'`resolved-final.tsv`({len(read_tsv(os.path.join(M, "resolved-final.tsv")))} 行)+ '
                 f'`link-report.tsv` + 克隆/DW 状态文件生成,幂等可重跑。')
    lines.append('')
    n_slug = sum(1 for r in rows if r[0])
    n_empty = len(rows) - n_slug
    lines.append(f'## 0. 计数')
    lines.append('')
    lines.append(f'- 条目(slug 去重后):**{len(rows)}** = 有 slug {n_slug} + 无 slug(泛称/商业/未解析){n_empty}')
    lines.append('- 本地:' + '、'.join(f'{LOCAL_ZH[k]} {v}' for k, v in
                                          Counter(r[13] for r in rows if r[0]).most_common()))
    lines.append('- 知识产物(有 slug):' + '、'.join(f'{DW_ZH[k]} {v}' for k, v in
                                          Counter(r[15] for r in rows if r[0]).most_common()))
    lines.append(f'- understand 图谱:{sum(1 for r in rows if r[17])} 行(链接见 catalog 的 graph 列)')
    lines.append('')
    lines.append('| 族 | 行数 | 已落地本地 | 有 DeepWiki/repo-docs | 有图谱 | 未解析 |')
    lines.append('|---|---|---|---|---|---|')
    for fam, zh in FAMILY_ZH:
        rs = [r for r in rows if r[1] == fam]
        if not rs:
            continue
        lines.append('| {} | {} | {} | {} | {} | {} |'.format(
            zh, len(rs),
            sum(1 for r in rs if r[13] in ('symlink', 'clone')),
            sum(1 for r in rs if r[15] in ('TRUE_100', 'EXISTS', 'EXISTS_OLD', 'REPO_DOCS')),
            sum(1 for r in rs if r[17]),
            sum(1 for r in rs if 'unresolved' in r[18].split(';'))))
    lines.append('')
    lines.append('## 1. 明细(按族 → 子族)')
    lines.append('')
    for fam, zh in FAMILY_ZH:
        rs = [r for r in rows if r[1] == fam]
        if not rs:
            continue
        lines.append(f'### {zh}')
        lines.append('')
        subs = OrderedDict()
        for r in rs:
            subs.setdefault(r[2] or '(未分)', []).append(r)
        for sub, srs in subs.items():
            lines.append(f'#### {fam} / {sub}({len(srs)})')
            lines.append('')
            lines.append('| 名称 | slug | ★ | 许可 | 最近推送 | 本地 | DW | 图谱 | 标记 |')
            lines.append('|---|---|---|---|---|---|---|---|---|')
            for r in srs:
                name = esc(r[3]) + (f'(={esc(r[4])})' if r[4] else '')
                lines.append('| {} | {} | {} | {} | {} | {} | {} | {} | {} |'.format(
                    name, esc(r[0]), esc(r[6]) or '-', esc(r[7]) or '-', esc(r[8]) or '-',
                    LOCAL_ZH.get(r[13], r[13]), DW_ZH.get(r[15], r[15]),
                    '有' if r[17] else '-', esc(r[18]) or '-'))
            lines.append('')
    lines.append('## 2. 重跑与关联文件')
    lines.append('')
    lines.append('```bash')
    lines.append('M=/usr-data/data2/aiplus/model-ops')
    lines.append('python3 $M/tools/finalize_catalog.py   # 重产 catalog.tsv + README.md(幂等)')
    lines.append('```')
    lines.append('')
    lines.append('- 数据明细:`catalog.tsv`(19 列);形式勘误:`ERRATA-FORMAL.md`;'
                 '阶段验收:`REPORT-A1-resolve.md` / `REPORT-A2-catalog.md`;深研卡:`research/`。')
    lines.append('')
    tmp = os.path.join(M, 'README.md.tmp')
    with open(tmp, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    os.replace(tmp, os.path.join(M, 'README.md'))
    print(f'[ok] README.md 写入({len(lines)} 行)')


if __name__ == '__main__':
    rows = build()
    if '--no-readme' not in sys.argv:
        write_readme(rows)
