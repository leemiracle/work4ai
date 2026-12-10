#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agent-repos 全仓群结构化解析采集器（SYNTHESIS Phase 2 素材）
输出: repos-parsed.tsv — path/slug/host/last_commit/n_files/top_lang/readme_head
并发 16 线程纯本地 git+find，幂等可重跑（--append 断点续跑用 done 集）。
"""
import os, re, subprocess, sys, json, collections
from concurrent.futures import ThreadPoolExecutor

BASE = '/usr-data/data2/repos/agent-repos'
OUT  = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'repos-parsed.tsv')
TREE = '/tmp/ars2_treeslug_all.txt'

# 语言判定：扩展名 → 语言（覆盖主流 + 本集群常见）
EXT_LANG = {
 '.py':'Python','.ipynb':'Python','.ts':'TypeScript','.tsx':'TypeScript','.js':'JavaScript',
 '.jsx':'JavaScript','.mjs':'JavaScript','.cjs':'JavaScript','.java':'Java','.kt':'Kotlin',
 '.kts':'Kotlin','.rs':'Rust','.go':'Go','.c':'C','.h':'C','.cc':'C++','.cpp':'C++',
 '.cxx':'C++','.hpp':'C++','.hxx':'C++','.cu':'CUDA','.cuh':'CUDA','.cppm':'C++',
 '.swift':'Swift','.m':'Objective-C','.mm':'Objective-C','.rb':'Ruby','.php':'PHP',
 '.cs':'C#','.scala':'Scala','.sh':'Shell','.bash':'Shell','.zsh':'Shell',
 '.lua':'Lua','.r':'R','.R':'R','.jl':'Julia','.dart':'Dart','.vue':'Vue','.svelte':'Svelte',
 '.proto':'Protobuf','.graphql':'GraphQL','.sql':'SQL','.hs':'Haskell','.ex':'Elixir',
 '.exs':'Elixir','.erl':'Erlang','.clj':'Clojure','.nim':'Nim','.zig':'Zig','.v':'Verilog',
 '.sv':'SystemVerilog','.md':'Markdown','.rst':'reStructuredText','.tex':'TeX',
 '.html':'HTML','.css':'CSS','.scss':'CSS','.yml':'YAML','.yaml':'YAML','.toml':'TOML',
 '.json':'JSON','.tf':'Terraform','.dockerfile':'Dockerfile',
}
def lang_of(fn):
    b = os.path.basename(fn).lower()
    if b == 'dockerfile' or b.endswith('.dockerfile'): return 'Dockerfile'
    if b == 'cmakelists.txt': return 'CMake'
    ext = os.path.splitext(fn)[1].lower()
    if ext in ('.h',):
        return 'C/C++ header'  # 与 .c/.cpp 由数量决胜
    return EXT_LANG.get(ext)

SKIP_DIRS = {'.git','node_modules','.venv','venv','__pycache__','.understand-anything',
             'deepwiki-batch','.claude','target','build','dist','.next'}

def sh(cmd, cwd=None, timeout=30):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return -1, str(e)

def parse_one(rel):
    p = os.path.join(BASE, rel)
    row = {'path': rel, 'slug': '', 'host': '', 'last_commit': '', 'n_files': 0,
           'langs': '', 'readme_head': ''}
    rc, url = sh(['git','-C',p,'config','--get','remote.origin.url'])
    if rc == 0 and url.strip():
        u = url.strip()
        m = re.search(r'(?:github\.com[:/]|ghfast\.top[:/]https://github\.com[:/]|kkgithub\.com[:/]|gh-proxy\.com/https://github\.com[:/])([\w.-]+)/([\w.-]+?)(?:\.git)?$', u)
        if m:
            row['slug'] = f'{m.group(1)}/{m.group(2)}'; row['host'] = 'github.com'
        else:
            host_m = re.search(r'@?([^/:]+)[:/]', u)
            row['host'] = host_m.group(1) if host_m else 'unknown'
            row['slug'] = 'NON_GITHUB'
    else:
        row['slug'] = 'NO_REMOTE'; row['host'] = '-'
    rc, lc = sh(['git','-C',p,'log','-1','--format=%cs'])
    if rc == 0: row['last_commit'] = lc.strip()
    else: row['last_commit'] = 'BROKEN_GIT'
    # 工作树文件统计（限深 6 防 node_modules 巨树；SKIP_DIRS 剪枝）
    cnt = collections.Counter()
    n = 0
    for root, dirs, files in os.walk(p):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        depth = root[len(p):].count(os.sep)
        if depth >= 6:
            dirs[:] = []
        for f in files:
            n += 1
            lg = lang_of(f)
            if lg: cnt[lg] += 1
    row['n_files'] = n
    top = cnt.most_common(3)
    row['langs'] = ';'.join(f'{k}:{v}' for k, v in top)
    # README 头部（主题分类素材）
    for rn in ('README.md','README.rst','README.txt','README','readme.md','README.zh.md','README.zh-CN.md'):
        fp = os.path.join(p, rn)
        if os.path.isfile(fp):
            try:
                with open(fp, encoding='utf-8', errors='ignore') as fh:
                    head = fh.read(2000)
                head = re.sub(r'[<#*`_\|\[\]()>]', ' ', head)
                head = re.sub(r'\s+', ' ', head).strip()[:400]
                row['readme_head'] = head
            except Exception:
                pass
            break
    return row

def main():
    rels = [x for x in open(TREE).read().split('\n') if x]
    done = set()
    if os.path.exists(OUT) and '--append' in sys.argv:
        with open(OUT, encoding='utf-8') as f:
            for line in f:
                done.add(line.split('\t', 1)[0])
    todo = [r for r in rels if r not in done]
    print(f'total {len(rels)}, done {len(done)}, todo {len(todo)}', file=sys.stderr)
    rows = []
    with ThreadPoolExecutor(max_workers=16) as ex:
        for i, row in enumerate(ex.map(parse_one, todo)):
            rows.append(row)
            if (i+1) % 250 == 0: print(f'  {i+1}/{len(todo)}', file=sys.stderr)
    cols = ['path','slug','host','last_commit','n_files','langs','readme_head']
    mode = 'a' if done else 'w'
    with open(OUT, mode, encoding='utf-8') as f:
        if mode == 'w': f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(str(r[c]).replace('\t',' ').replace('\n',' ') for c in cols) + '\n')
    print(f'wrote {len(rows)} rows -> {OUT}', file=sys.stderr)

if __name__ == '__main__':
    main()
