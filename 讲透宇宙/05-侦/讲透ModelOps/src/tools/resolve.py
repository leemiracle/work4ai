#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W1 · seed.tsv 314 行 → resolved.tsv(16列) + REPORT-A1-resolve.md
任务书: $M/TASKBOOK-A.md §W1。API 原始响应缓存 $M/_raw/api/<sha1(url)>.*；
断点续跑: 已完成行落 $M/_raw/resolve-state.tsv（idx\tjson），重跑自动跳过。
用法:
  python3 tools/resolve.py --limit 5     # 小样本（只打日志，不写最终产物）
  python3 tools/resolve.py               # 全量；全部完成后原子写 resolved.tsv + 报告
  python3 tools/resolve.py --report-only # 从 state 重组 resolved.tsv + 报告（不发请求）
"""
import argparse, datetime, glob, hashlib, json, os, re, subprocess, sys, time
from urllib.parse import quote

M = '/usr-data/data2/aiplus/model-ops'
RAW_API = os.path.join(M, '_raw', 'api')
LOGDIR = os.path.join(M, 'logs')
STATE = os.path.join(M, '_raw', 'resolve-state.tsv')
PROGRESS = os.path.join(M, 'logs', 'W1-progress.txt')
INV = '~/ai/pipeline-bin/git/local-repos-inventory.tsv'
GH = 'https://api.github.com'
HFM = 'https://hf-mirror.com'
CORE_MAX = 30          # 本阶段 core 调用上限（任务书 §0.2）
CORE_REMAIN_MIN = 15   # remaining < 15 → 停用 core
SEARCH_GAP = 6.5
os.makedirs(RAW_API, exist_ok=True)
os.makedirs(LOGDIR, exist_ok=True)

COLS = ['family','subfamily','name','kind','key','slug','stars','license','pushed_at',
        'archived','fork','desc','method','confidence','hf_id','note']
METHODS = ['EXACT','RENAMED','LOCAL_ORIGIN','SEARCH_TOP','SEARCH_ALT','HF','NONE']
CONFS = ['high','review','unresolved','skipped']

# ---------------- 全局统计 ----------------
class S:
    search = 0; core = 0; hf = 0
    rl_hits = 0; rl_sleep = 0.0; net_fail = 0; err_422 = 0
    core_remaining = None; core_disabled = False
    last = {'search': 0.0, 'core': 0.0, 'hf': 0.0}
    anomalies = []
    wall0 = time.time()
_last_prog = [0.0]

def log(msg):
    print('[%s] %s' % (datetime.datetime.now().strftime('%H:%M:%S'), msg), flush=True)

def progress(msg):
    now = time.time()
    if now - _last_prog[0] >= 900:
        _last_prog[0] = now
        with open(PROGRESS, 'a') as f:
            f.write('[%s] %s\n' % (datetime.datetime.now().strftime('%m-%d %H:%M'), msg))

# ---------------- HTTP（curl 子进程） ----------------
def ukey(url):
    return hashlib.sha1(url.encode()).hexdigest()

def _parse_hdr(hf):
    rem, res = None, None
    try:
        for ln in open(hf, encoding='utf-8', errors='replace'):
            ll = ln.lower()
            if ll.startswith('x-ratelimit-remaining:'):
                try: rem = int(ll.split(':', 1)[1].strip())
                except ValueError: pass
            elif ll.startswith('x-ratelimit-reset:'):
                try: res = int(ll.split(':', 1)[1].strip())
                except ValueError: pass
    except OSError:
        pass
    return rem, res

def http_get(url, kind, accept='application/vnd.github+json'):
    """返回 (http_code:int|None, body:str)。缓存 200/404/422 且 body 为 JSON。"""
    k = ukey(url)
    code_f = os.path.join(RAW_API, k + '.code')
    body_f = os.path.join(RAW_API, k + '.json')
    hdr_f = os.path.join(RAW_API, k + '.hdr')
    if os.path.exists(code_f) and os.path.exists(body_f):
        try:
            return int(open(code_f).read().strip()), open(body_f, encoding='utf-8', errors='replace').read()
        except ValueError:
            pass
    gap = SEARCH_GAP if kind == 'search' else (3.0 if kind == 'hf' else 2.0)
    bad_json = 0
    for attempt in range(6):
        w = S.last[kind] + gap - time.time()
        if w > 0:
            time.sleep(w)
        r = subprocess.run(['curl', '--noproxy', '*', '-sS', '-L', '--max-time', '60',
                            '-H', 'User-Agent: Mozilla/5.0', '-H', 'Accept: ' + accept,
                            '-D', hdr_f, '-o', body_f + '.tmp', '-w', '%{http_code}', url],
                           capture_output=True, text=True)
        code = (r.stdout or '').strip()
        if not code.isdigit():
            S.net_fail += 1
            log('  curl fail (%s), retry 10s: %s' % (code[:40] if code else r.stderr.strip()[:80], url[:110]))
            time.sleep(10)
            continue
        c = int(code)
        rem, res = _parse_hdr(hdr_f)
        S.last[kind] = time.time()
        if c in (403, 429):
            S.rl_hits += 1
            now = time.time()
            sl = (res - now + 5) if res else 60
            if sl <= 0: sl = 30
            sl = min(sl, 1250.0)  # 上限 ~21min，防 core 整点重置睡死
            log('  rate-limit %d: sleep %.0fs (rem=%s)' % (c, sl, rem))
            time.sleep(sl)
            S.rl_sleep += sl
            continue
        body = ''
        try:
            body = open(body_f + '.tmp', encoding='utf-8', errors='replace').read()
            json.loads(body)
        except (OSError, ValueError):
            bad_json += 1
            if bad_json <= 3:
                log('  non-JSON body (code=%d), backoff 10s' % c)
                time.sleep(10)
                continue
            S.net_fail += 1
            return c, ''
        # 可缓存结果
        os.replace(body_f + '.tmp', body_f)
        with open(code_f, 'w') as f:
            f.write(str(c))
        if kind == 'search':
            S.search += 1
        elif kind == 'core':
            S.core += 1
            if rem is not None:
                S.core_remaining = rem
                if rem < CORE_REMAIN_MIN and not S.core_disabled:
                    S.core_disabled = True
                    log('  core remaining=%d < %d → core 停用' % (rem, CORE_REMAIN_MIN))
        elif kind == 'hf':
            S.hf += 1
        return c, body
    S.net_fail += 1
    return None, ''

def jload(body):
    try:
        return json.loads(body)
    except ValueError:
        return None

# ---------------- 数据清洗 ----------------
_CN = re.compile(r'[一-鿿　-〿！-～]')
_BR = re.compile(r'[（(][^（）()]*[）)]')

def clean_key(name):
    s = (name or '').lower()
    s = _BR.sub('', s)          # 去括号及内容（半角/全角）
    s = _CN.sub('', s)          # 去中文与全角标点
    s = s.replace(' ', '-').replace('_', '-')
    s = re.sub(r'[^a-z0-9+#._-]', '', s)
    s = re.sub(r'-{2,}', '-', s).strip('-')
    return s

def ascii_part(name):
    s = _BR.sub('', name or '')
    s = _CN.sub('', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def clean_desc(d):
    if not d:
        return 'none'
    s = str(d).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ').replace('|', '/')
    s = re.sub(r'\s{2,}', ' ', s).strip()
    return s[:300] if s else 'none'

def norm_name(s):
    return (s or '').lower().replace('_', '-')

def meta_of(it):
    lic = ((it.get('license') or {}).get('spdx_id')) or 'none'
    # license.spdx_id 三态：SPDX id / NOASSERTION（仓内有许可文件但未归类，保留原值）/ none（API 未检出许可文件）；与下文 SEARCH_TOP 路径及 supplement_f.py 同口径（F3 去折叠）
    return dict(stars=it.get('stargazers_count'), license=lic,
                pushed=(it.get('pushed_at') or '')[:10] or 'none',
                arch=1 if it.get('archived') else 0,
                fork=1 if it.get('fork') else 0,
                desc=clean_desc(it.get('description')))

# ---------------- 本地 origin 候选 ----------------
_inv_slugs = None

def inv_slugs():
    global _inv_slugs
    if _inv_slugs is None:
        _inv_slugs = []
        try:
            for ln in open(INV, encoding='utf-8', errors='replace'):
                p = ln.rstrip('\n').split('\t')
                if p and p[0] and p[0] != 'slug':
                    _inv_slugs.append(p[0])
        except OSError:
            S.anomalies.append('inventory 不可读: ' + INV)
    return _inv_slugs

def local_origin_candidates(key):
    """inventory slug 末段 == key（大小写不敏感）+ /usr-data/data2/aiplus/*/repos/<org>/<name> 目录名 == key → origin 归一 owner/name"""
    out, seen = [], set()
    kl = key.lower()
    for slug in inv_slugs():
        if slug.split('/')[-1].lower() == kl and slug.lower() not in seen:
            out.append(slug)
            seen.add(slug.lower())
    for root in sorted(glob.glob('/usr-data/data2/aiplus/*/repos')):
        try:
            orgs = os.listdir(root)
        except OSError:
            continue
        for org in orgs:
            p = os.path.join(root, org)
            if not os.path.isdir(p):
                continue
            try:
                names = os.listdir(p)
            except OSError:
                continue
            for nm in names:
                if nm.lower() != kl:
                    continue
                d = os.path.join(p, nm)
                if not (os.path.isdir(os.path.join(d, '.git')) or os.path.isfile(os.path.join(d, '.git'))):
                    continue
                r = subprocess.run(['git', '-C', d, 'remote', 'get-url', 'origin'],
                                   capture_output=True, text=True)
                u = (r.stdout or '').strip()
                m = re.search(r'github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$', u)
                if m:
                    s = m.group(1)
                    if s.lower() not in seen:
                        out.append(s)
                        seen.add(s.lower())
    return out

# ---------------- 候选验证 ----------------
def verify_github(cand, local=False):
    """a) search user 限定 → b) core GET /repos/<cand>。
    返回 (status, slug, method, meta, note)：status ∈ hit|next|quota|fail"""
    owner, _, name = cand.partition('/')
    if not name:
        return 'next', None, None, None, ''
    q = quote(name, safe='') + '+in:name+user:' + quote(owner, safe='')
    code, body = http_get(GH + '/search/repositories?q=' + q + '&per_page=10', 'search')
    if code is None:
        return 'fail', None, None, None, 'net_fail'
    obj = jload(body)
    if code == 422:
        S.err_422 += 1
        return 'next', None, None, None, 'search_422'
    if code == 200 and isinstance(obj, dict) and isinstance(obj.get('items'), list):
        for it in obj['items']:
            if (it.get('full_name') or '').lower() == cand.lower():
                m = 'LOCAL_ORIGIN' if local else 'EXACT'
                return 'hit', it['full_name'], m, meta_of(it), ''
    # 未命中 → core
    if S.core_disabled or S.core >= CORE_MAX:
        return 'quota', None, None, None, 'core_quota'
    code, body = http_get(GH + '/repos/' + quote(cand, safe='/'), 'core')
    if code is None:
        return 'fail', None, None, None, 'net_fail'
    obj = jload(body)
    if code == 200 and isinstance(obj, dict) and obj.get('full_name'):
        fn = obj['full_name']
        if fn.lower() == cand.lower():
            return 'hit', fn, ('LOCAL_ORIGIN' if local else 'EXACT'), meta_of(obj), ''
        return 'hit', fn, 'RENAMED', meta_of(obj), 'renamed_from=' + cand
    if code == 404:
        return 'next', None, None, None, ''
    if code == 422:
        S.err_422 += 1
        return 'next', None, None, None, 'core_422'
    return 'fail', None, None, None, 'net_fail(code=%s)' % code

def hf_check(repo_id):
    """HF API models→datasets。返回 (meta, note) 或 None。"""
    for ep in ('models', 'datasets'):
        code, body = http_get('%s/api/%s/%s' % (HFM, ep, quote(repo_id, safe='/')), 'hf',
                              accept='application/json')
        if code == 200:
            obj = jload(body)
            if isinstance(obj, dict) and (obj.get('id') or obj.get('likes') is not None):
                lic = 'none'
                for t in obj.get('tags') or []:
                    if t.startswith('license:'):
                        lic = t[8:] or 'none'
                        break
                meta = dict(stars=obj.get('likes'), license=lic,
                            pushed=(obj.get('lastModified') or '')[:10] or 'none',
                            arch=0, fork=0,
                            desc=clean_desc(obj.get('description') or obj.get('pipeline_tag')))
                note = 'downloads=%s gated=%s' % (obj.get('downloads'), obj.get('gated'))
                return meta, note
    return None

# ---------------- 行解析 ----------------
def resolve_row(cols, cands, idx):
    family, subfamily, name, mkey, kind = [c.strip() for c in cols]
    key = mkey if (mkey and mkey != '-') else (clean_key(name) or '-')
    row = dict(family=family, subfamily=subfamily, name=name, kind=kind or '', key=key,
               slug='', stars='none', license='none', pushed_at='none', archived=0, fork=0,
               desc='none', method='NONE', confidence='unresolved', hf_id='', note='')

    # 0) 疑似同名异物 → 直接裁决
    if '疑似同名异物' in name:
        row.update(method='NONE', confidence='review', note='疑似同名异物，待裁决')
        return row

    # 1) generic/commercial 且无候选 → skip
    if kind in ('generic', 'commercial') and not cands:
        row.update(confidence='skipped', note='skip_%s' % kind)
        return row

    cand_list = list(cands)
    local_mode = False
    if not cand_list:
        if kind == '':
            cand_list = [c for c in local_origin_candidates(key)]
            local_mode = True
        elif kind == 'hf':
            pass  # 无候选的 hf 行：留 unresolved
        if not cand_list and kind != '':
            row.update(note='no_hint_kind_%s' % kind)
            return row
        if not cand_list:
            cand_list = []  # 落到名称检索

    slug = None; method = None; meta = None; conf = 'high'
    notes = []
    also = []
    hf_meta = None

    for c in cand_list:
        if c.startswith('hf:'):
            hid = c[3:]
            if row['hf_id']:
                also.append(c)
                continue
            r = hf_check(hid)
            if r:
                hf_meta, n = r
                row['hf_id'] = 'hf:' + hid
                notes.append(n)
            else:
                notes.append('hf_404:' + c)
                if conf == 'high':
                    conf = 'unresolved'
            continue
        if slug is not None:
            also.append(c)
            continue
        if '/' not in c:  # owner-only（当前数据未出现，防御）
            q = quote(clean_key(name) or name, safe='') + '+in:name+user:' + quote(c, safe='')
            code, body = http_get(GH + '/search/repositories?q=' + q + '&per_page=10', 'search')
            obj = jload(body) if code else None
            hit = None
            if code == 200 and isinstance(obj, dict):
                for it in obj.get('items') or []:
                    if norm_name(it.get('name')) == norm_name(clean_key(name) or name):
                        hit = it
                        break
                if hit is None and (obj.get('items') or []):
                    top = sorted(obj['items'], key=lambda x: -(x.get('stargazers_count') or 0))
                    notes.append('cand_org=%s(★%s)' % (top[0]['full_name'], top[0].get('stargazers_count')))
            if hit:
                slug, method, meta = hit['full_name'], ('LOCAL_ORIGIN' if local_mode else 'EXACT'), meta_of(hit)
            continue
        st, s2, m2, mt, nt = verify_github(c, local=local_mode)
        if st == 'hit':
            slug, method, meta = s2, m2, mt
            if nt:
                notes.append(nt)
        elif st == 'quota':
            row.update(method='NONE', confidence='review',
                       note='core_quota: 候选=%s' % (';'.join(cand_list)))
            return row
        elif st == 'fail':
            notes.append('net_fail@%s' % c)
        # next → 试下一候选

    if slug is not None and meta:
        row.update(slug=slug, method=method, confidence=('high' if conf == 'high' else conf),
                   stars=meta['stars'], license=meta['license'], pushed_at=meta['pushed'],
                   archived=meta['arch'], fork=meta['fork'], desc=meta['desc'])
        if hf_meta and not row['stars'] and row['stars'] != 0:
            row.update(stars=hf_meta['stars'], license=hf_meta['license'],
                       pushed_at=hf_meta['pushed'], desc=hf_meta['desc'])
        if also:
            notes.append('also=' + ' '.join(also))
        row['note'] = '; '.join(notes)
        return row

    # 纯 HF 命中（无 GitHub slug）
    if row['hf_id'] and hf_meta:
        row.update(method='HF', confidence='high',
                   stars=hf_meta['stars'], license=hf_meta['license'],
                   pushed_at=hf_meta['pushed'], desc=hf_meta['desc'],
                   note='; '.join(notes))
        return row
    if row['hf_id']:  # hf 命中但另有 github 候选全落空 → 已 unresolved
        row.update(method='HF', note='; '.join(notes + ['github_cands_miss']))
        return row

    # 4) 名称检索（hints=none 或候选全落空；kind='' 或 hf 无候选时 kind==''才检索 github）
    if kind != '':
        row.update(note='; '.join(notes) if notes else 'no_hit_kind_%s' % kind)
        return row
    notes = [n for n in notes if not n.startswith('cand=')]
    k = norm_name(key)
    q = quote(key, safe='') + '+in:name&sort=stars&order=desc&per_page=10'
    code, body = http_get(GH + '/search/repositories?q=' + q, 'search')
    obj = jload(body) if code else None
    exacts = []
    if code == 200 and isinstance(obj, dict) and isinstance(obj.get('items'), list):
        for it in obj['items']:
            if norm_name(it.get('name')) == k:
                exacts.append(it)
    if exacts:
        exacts.sort(key=lambda x: -(x.get('stargazers_count') or 0))
        top = exacts[0]
        nm_ascii = ascii_part(name).lower()
        strong = (len(exacts) == 1 and
                  ((top.get('description') and len(nm_ascii) >= 4 and nm_ascii in top['description'].lower())
                   or (top.get('stargazers_count') or 0) >= 500))
        if cands:  # hints 给过候选但全落空才落到检索 → 一律 review，防同名异物误判
            strong = False
        row.update(slug=top['full_name'], method='SEARCH_TOP',
                   confidence='high' if strong else 'review',
                   stars=top.get('stargazers_count'), license=((top.get('license') or {}).get('spdx_id') or 'none'),
                   pushed_at=(top.get('pushed_at') or '')[:10] or 'none',
                   archived=1 if top.get('archived') else 0, fork=1 if top.get('fork') else 0,
                   desc=clean_desc(top.get('description')),
                   note='; '.join(notes + (['exact_hits=%d' % len(exacts)] if len(exacts) > 1 else [])))
        return row
    # 第二轮：原文 ASCII 短语 in:name,description,readme
    ph = ascii_part(name)
    if len(ph) < 2:
        row.update(confidence='unresolved', note='; '.join(notes + ['no_ascii_key']))
        return row
    q = quote('"%s"' % ph, safe='') + '+in:name,description,readme&sort=stars&order=desc&per_page=10'
    code, body = http_get(GH + '/search/repositories?q=' + q, 'search')
    obj = jload(body) if code else None
    items = (obj.get('items') or []) if (code == 200 and isinstance(obj, dict)) else []
    if items:
        cand_str = ';'.join('%s(★%s)' % (it['full_name'], it.get('stargazers_count')) for it in items[:5])
        pl = ph.lower()
        alt = None
        for it in items:
            d = (it.get('description') or '').lower()
            if len(pl) >= 3 and pl in d:
                alt = it
                break
        if alt:
            row.update(slug=alt['full_name'], method='SEARCH_ALT', confidence='review',
                       stars=alt.get('stargazers_count'),
                       license=((alt.get('license') or {}).get('spdx_id') or 'none'),
                       pushed_at=(alt.get('pushed_at') or '')[:10] or 'none',
                       archived=1 if alt.get('archived') else 0, fork=1 if alt.get('fork') else 0,
                       desc=clean_desc(alt.get('description')),
                       note='; '.join(notes + ['cand=' + cand_str]))
        else:
            row.update(confidence='unresolved', note='; '.join(notes + ['cand=' + cand_str]))
    else:
        row.update(confidence='unresolved', note='; '.join(notes + ['no_search_hit']))
    return row

# ---------------- IO ----------------
def load_seed():
    rows = []
    for ln in open(os.path.join(M, 'seed.tsv'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if not ln or ln.startswith('#'):
            continue
        cols = ln.split('|')
        assert len(cols) == 5, 'seed 列数!=5: %r' % ln
        rows.append(cols)
    return rows

def load_hints():
    h = {}
    for ln in open(os.path.join(M, 'hints.tsv'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if not ln or ln.startswith('#'):
            continue
        p = ln.split('\t')
        if len(p) < 2:
            continue
        name, cands = p[0].strip(), p[1].strip()
        h[name] = [] if cands == 'none' else cands.split()
    return h

def load_state():
    st = {}
    if os.path.exists(STATE):
        for ln in open(STATE, encoding='utf-8'):
            p = ln.rstrip('\n').split('\t', 1)
            if len(p) == 2:
                try:
                    st[int(p[0])] = json.loads(p[1])
                except ValueError:
                    pass
    return st

def fmt_row(r):
    out = []
    for c in COLS:
        v = r.get(c, '')
        v = str(v).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
        out.append(v if v != '' else '')
    assert len(out) == 16
    for v in out:
        assert '\t' not in v and '\n' not in v
    return '\t'.join(out)

def write_outputs(state, rows, limited=False):
    # dup_of：同一 slug（小写）第二次出现起追加
    seen = {}
    for i, cols in enumerate(rows, 1):
        r = state.get(i)
        if not r:
            continue
        sl = (r.get('slug') or '').lower()
        if sl:
            if sl in seen:
                add = 'dup_of=%s' % seen[sl]
                if 'dup_of=' not in r.get('note', ''):
                    r['note'] = (r['note'] + ';' + add).lstrip(';') if r['note'] else add
            else:
                seen[sl] = r['name']
    lines = ['\t'.join(COLS)]
    for i, cols in enumerate(rows, 1):
        r = state.get(i)
        if not r:
            continue
        lines.append(fmt_row(r))
    tmp = os.path.join(M, 'resolved.tsv.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    os.replace(tmp, os.path.join(M, 'resolved.tsv'))
    write_report(state, rows, limited)
    return len(lines) - 1

def write_report(state, rows, limited=False):
    rs = [state[i] for i in range(1, len(rows) + 1) if state.get(i)]
    cross = {}
    for r in rs:
        cross[(r['method'], r['confidence'])] = cross.get((r['method'], r['confidence']), 0) + 1
    fam = {}
    for r in rs:
        d = fam.setdefault(r['family'], {'high': 0, 'review': 0, 'unresolved': 0, 'skipped': 0})
        d[r['confidence']] += 1
    L = []
    L.append('# REPORT-A1 · resolve.py（W1）')
    L.append('')
    L.append('- 生成: %s  行数: %d/314%s' % (datetime.datetime.now().strftime('%F %T'), len(rs),
                                             '（LIMIT 小样本！）' if limited else ''))
    L.append('- search=%d core=%d hf=%d 限流次数=%d 累计限流睡眠=%.0fs net_fail=%d 422=%d 墙钟=%.0fs' %
             (S.search, S.core, S.hf, S.rl_hits, S.rl_sleep, S.net_fail, S.err_422, time.time() - S.wall0))
    L.append('- core_remaining=%s core_disabled=%s' % (S.core_remaining, S.core_disabled))
    L.append('')
    L.append('## method × confidence')
    L.append('')
    L.append('| method \\ confidence | high | review | unresolved | skipped | 合计 |')
    L.append('|---|---|---|---|---|---|')
    for m in METHODS:
        cs = [cross.get((m, c), 0) for c in CONFS]
        if sum(cs):
            L.append('| %s | %d | %d | %d | %d | %d |' % (m, cs[0], cs[1], cs[2], cs[3], sum(cs)))
    L.append('| **合计** | %d | %d | %d | %d | %d |' % tuple(
        sum(cross.get((m, c), 0) for m in METHODS) for c in CONFS))
    L.append('')
    L.append('## 按 family')
    L.append('')
    L.append('| family | high | review | unresolved | skipped | 合计 |')
    L.append('|---|---|---|---|---|---|')
    for f in sorted(fam):
        d = fam[f]
        L.append('| %s | %d | %d | %d | %d | %d |' % (f, d['high'], d['review'], d['unresolved'], d['skipped'],
                                                       sum(d.values())))
    def sec(title, pred, fields):
        L.append('')
        L.append('## ' + title)
        L.append('')
        sub = [r for r in rs if pred(r)]
        if not sub:
            L.append('（无）')
        for r in sub:
            L.append('- ' + ' | '.join(fields(r)))
    sec('review', lambda r: r['confidence'] == 'review',
        lambda r: '%s | %s | ★%s | %s' % (r['name'], r['slug'] or r['note'][:80], r['stars'], r['note'][:120]))
    sec('unresolved', lambda r: r['confidence'] == 'unresolved',
        lambda r: '%s | key=%s | %s' % (r['name'], r['key'], r['note'][:160]))
    sec('renamed', lambda r: r['method'] == 'RENAMED',
        lambda r: '%s | %s' % (r['name'], r['note']))
    dups = [r for r in rs if 'dup_of=' in (r.get('note') or '')]
    L.append('')
    L.append('## dup')
    L.append('')
    if not dups:
        L.append('（无）')
    for r in dups:
        m = re.search(r'dup_of=([^;]+)', r['note'])
        L.append('- %s (%s) ← %s' % (r['slug'], r['name'], m.group(1) if m else '?'))
    L.append('')
    L.append('## quota')
    L.append('')
    L.append('- search 调用 %d 次（含缓存未命中真实请求）；core 调用 %d 次（上限 %d，remaining<%d 停用）' %
             (S.search, S.core, CORE_MAX, CORE_REMAIN_MIN))
    L.append('- 限流 %d 次，累计睡 %.0f 秒；net_fail=%d；墙钟 %.0f 秒' %
             (S.rl_hits, S.rl_sleep, S.net_fail, time.time() - S.wall0))
    L.append('')
    L.append('## anomalies')
    L.append('')
    if not S.anomalies:
        L.append('（无）')
    for a in S.anomalies:
        L.append('- ' + a)
    L.append('')
    L.append('## 跑过的命令')
    L.append('')
    L.append('```bash')
    L.append('nohup python3 tools/resolve.py > logs/resolve.log 2>&1 & echo $! > logs/resolve.pid')
    L.append('# 小样本验证: python3 tools/resolve.py --limit 5')
    L.append('# 重组产物:   python3 tools/resolve.py --report-only')
    L.append('```')
    with open(os.path.join(M, 'REPORT-A1-resolve.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')

# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--report-only', action='store_true')
    a = ap.parse_args()
    rows = load_seed()
    hints = load_hints()
    state = load_state()
    log('seed=%d hints=%d state_done=%d' % (len(rows), len(hints), len(state)))
    for cols in rows:
        if cols[2].strip() not in hints:
            S.anomalies.append('hints 缺失: %s' % cols[2].strip())
    if a.report_only:
        n = write_outputs(state, rows)
        log('report-only: resolved.tsv %d 行' % n)
        return
    todo = [i for i in range(1, len(rows) + 1) if i not in state]
    if a.limit:
        todo = todo[:a.limit]
    total = len(rows)
    for n_done, i in enumerate(todo, 1):
        cols = rows[i - 1]
        name = cols[2].strip()
        cands = hints.get(name, [])
        r = resolve_row(cols, cands, i)
        state[i] = r
        with open(STATE, 'a', encoding='utf-8') as f:
            f.write('%d\t%s\n' % (i, json.dumps(r, ensure_ascii=False)))
        log('%s → %s [%s/%s]' % (name, r['slug'] or r['hf_id'] or '-', r['method'], r['confidence']))
        if n_done % 20 == 0 or n_done == len(todo):
            msg = '进度 %d/%d（done=%d） search=%d core=%d core_rem=%s rl=%d 睡%.0fs netfail=%d' % (
                n_done, len(todo), len(state), S.search, S.core, S.core_remaining, S.rl_hits, S.rl_sleep, S.net_fail)
            log('### ' + msg)
            progress(msg)
    log('循环结束: state=%d/%d' % (len(state), total))
    if not a.limit and len(state) >= total:
        n = write_outputs(state, rows)
        log('resolved.tsv 写入 %d 数据行；REPORT-A1-resolve.md 已生成' % n)
    elif a.limit:
        log('LIMIT 模式：不写最终产物（state 已留存）')

if __name__ == '__main__':
    main()
