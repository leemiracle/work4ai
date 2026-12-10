#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# verify_L1.py — L1 主文档（AGENT-METHODOLOGY.md）锚校验器
# 三家族：books（书页锚 书名 p.N / （p.N））/ code（仓/路径:行号）/ wiki（DeepWiki 页:行号，照搬 p5 scan2 逻辑）
# 用法：python3 verify_L1.py <卡路径> [--families books,code,wiki]
#       python3 verify_L1.py --add-repo 别名=/绝对路径 [--force] [--roots-tsv 路径] [<卡路径>]
#       python3 verify_L1.py --list-repos [--roots-tsv 路径]
# 输出：逐锚 OK/OOB/MISSING/AMBIG/SKIP ＋ 汇总 TOT= OK= OOB= MISSING= AMBIG= SKIP=；另写 <卡路径>.anchors.txt
import re, os, sys, json, argparse, difflib, bisect, tempfile

AB = '/usr-data/data2/aiplus/agentic-books'
WIKI = '/data/usershare/ai/work4ai/讲透宇宙/'

# ───────────────────────── 家族 1：书页锚 ─────────────────────────
# manifest.json 无书名字段 → 从 src 文件名推：剥目录/扩展名/尾部 (作者)(z-library…) 括号组
def load_books():
    books = {}          # id -> {'title':..,'norm':..,'text':path,'pages':set|int}
    man = json.load(open(os.path.join(AB, 'manifest.json'), encoding='utf-8'))
    for e in man:
        base = os.path.basename(e['src'])
        title = os.path.splitext(base)[0]
        title = re.sub(r'\s*\([^()]*\)\s*$', '', title).strip()   # 尾部括号组（作者/站点）可多轮
        while True:
            t2 = re.sub(r'\s*\([^()]*\)\s*$', '', title).strip()
            if t2 == title: break
            title = t2
        books[e['id']] = {'title': title, 'norm': norm_title(title), 'text': None, 'pages': None}
    return books

def norm_title(s):
    s = s.replace('–', '-').replace('—', '-').replace('‐', '-')
    s = s.replace("'", '').replace('’', '').replace('‘', '')
    s = re.sub(r'[：:，,。.·`"\s]+', ' ', s.strip().lower())
    return s

# 短名表（卡内惯用缩写 → id；未收录短名 → SKIP，属已知局限）
# 上排=本器自拟（codex-AUDIT 卡用小写短名）；下排=L1-books-input §0 全 15 短名（主文档取材表口径）
SHORTMAP = {
 'mesh': 'agentic-mesh', 'security': 'ai-security-engineering',
 'theories': 'agentic-ai-theories-practices', 'retail': 'agentic-ai-retail',
 'dummies': 'agentic-ai-for-dummies', 'catalog': 'enterprise-data-catalog',
 'roadmap': 'roadmap-agentic-ai-engineer-2026', 'sdlc': 'new-sdlc-vibe-coding',
 'langchain-langgraph': 'mastering-langchain-langgraph', 'claude-code': 'agentic-coding-claude-code',
 'codex-cli': 'codex-cli-agentic-engineering', 'data-architectures': 'agentic-ai-data-architectures',
 'aws': 'data-engineering-genai-aws', 'python': 'building-ai-systems-python',
 'agentic-ai-systems': 'building-agentic-ai-systems',
 'cc': 'agentic-coding-claude-code', 'aisec': 'ai-security-engineering',
 'building': 'building-agentic-ai-systems', 'pysys': 'building-ai-systems-python',
 'codex': 'codex-cli-agentic-engineering', 'dataeng-aws': 'data-engineering-genai-aws',
 'dataarch': 'agentic-ai-data-architectures', 'langchain': 'mastering-langchain-langgraph',
}

class Books:
    def __init__(self):
        self.books = load_books()
        self.cache = {}
        self.scache = {}   # L1V4：s.N 节锚缓存（DataArch 类）

    def resolve(self, name):
        """书名→id：剥「（短名）」括注→归一化精确/前缀→短名表；多候选 AMBIG、零候选 None"""
        raw = re.sub(r'（[^（）]*）|\([^()]*\)', '', name).strip()   # 剥括注
        n = norm_title(raw)
        if not n: return None
        ids = list(self.books)
        hit = [i for i in ids if self.books[i]['norm'] == n]
        if len(hit) == 1: return hit[0]
        if len(hit) > 1: return ('AMBIG', hit)
        key = norm_title(re.sub(r'[^A-Za-z0-9一-鿿\- ]', '', raw))
        if key in SHORTMAP: return SHORTMAP[key]     # 短名表先于前缀（Building 类前缀双撞交给短名表）
        pref = [i for i in ids if self.books[i]['norm'].startswith(n) or n.startswith(self.books[i]['norm'])]
        if len(pref) == 1 and n != 'p': return pref[0]
        if len(pref) > 1: return ('AMBIG', pref)
        # 模糊兜底：唯一高相似才收
        ratios = [(difflib.SequenceMatcher(None, n, self.books[i]['norm']).ratio(), i) for i in ids]
        ratios.sort(reverse=True)
        if ratios and ratios[0][0] >= 0.90 and (len(ratios) == 1 or ratios[1][0] < ratios[0][0] - 0.05):
            return ratios[0][1]
        return None

    def pages(self, bid):
        """读 text/<id>.md 的 <!-- p.N --> 页锚集合；文件缺失返回 None"""
        if bid not in self.cache:
            p = os.path.join(AB, 'text', bid + '.md')
            if not os.path.exists(p):
                self.cache[bid] = None
            else:
                s = open(p, encoding='utf-8').read()
                self.cache[bid] = set(int(x) for x in re.findall(r'<!-- p\.(\d+) -->', s))
        return self.cache[bid]

    def sections(self, bid):
        """text/<id>.md 的 <!-- s.N name=… --> 节锚（L1V4，DataArch 类）
        → (节表{ n:(起行,末行) }, 行列表) 或 None（无节锚/文件缺失）"""
        if bid not in self.scache:
            p = os.path.join(AB, 'text', bid + '.md')
            self.scache[bid] = None
            if os.path.exists(p):
                ls = open(p, encoding='utf-8').read().splitlines()
                marks = [(int(m.group(1)), i) for i, l in enumerate(ls, 1)
                         for m in [re.match(r'<!-- s\.(\d+) name=', l)] if m]
                if marks:
                    d = {}
                    for j, (n, st) in enumerate(marks):
                        d[n] = (st, marks[j + 1][1] - 1 if j + 1 < len(marks) else len(ls))
                    self.scache[bid] = (d, ls)
        return self.scache[bid]

    def check_section(self, bid, n, a, b):
        """s.N 节内行号锚校验（含「第 X(-Y) 行」行界）→ (status, detail)"""
        sec = self.sections(bid)
        if sec is None: return 'MISSING', f'text/{bid}.md 不存在或无 s.N 节锚'
        d, ls = sec
        if n not in d: return 'MISSING', f'节锚 <!-- s.{n} --> 缺失（节集 {sorted(d)}）'
        st, en = d[n]
        oob = [x for x in (a, b) if x < st or x > en]
        if oob: return 'OOB', f'行 {oob} 超出 s.{n} 节界（{st}-{en}）'
        ctx = []
        for x in (a, b):
            t = f'L{x}| {ls[x - 1][:100]}'
            if t not in ctx: ctx.append(t)
        return 'OK', f's.{n} 节界 {st}-{en}; ' + ' ; '.join(ctx)

    def card_default(self, txt, card_path):
        """书卡缺省书：卡头 **书名**：X 或 卡文件名==manifest id"""
        stem = os.path.splitext(os.path.basename(card_path))[0]
        if stem in self.books: return stem
        m = re.search(r'\*\*书名\*\*[:：]\s*([^\n]+)', txt)
        if m:
            r = self.resolve(m.group(1))
            if isinstance(r, str): return r
        return None

    def check(self, bid, pgl):
        """校验页码列表（每项 N 或 N-M）→ (status, detail)"""
        pgs = self.pages(bid)
        if pgs is None: return 'MISSING', f'text/{bid}.md 不存在'
        mx = max(pgs) if pgs else 0
        oob, miss = [], []
        for x in pgl:
            a, b = (x.split('-', 1) + [None])[:2] if '-' in x else (x, None)
            for n in ([int(a), int(b)] if b else [int(a)]):
                if n < 1 or n > mx: oob.append(n)
                elif n not in pgs: miss.append(n)
        if oob: return 'OOB', f'页 {oob} 超界（总页 {mx}）'
        if miss: return 'MISSING', f'页锚 <!-- p.N --> 缺失 {miss}'
        return 'OK', f'pages {pgl} / {mx}'

# ───────────────────────── 家族 2：代码行号锚 ─────────────────────────
# 仓根表＝内置表＋登记文件 tools/code_roots.tsv（每行「别名<TAB>绝对路径」；同名别名以登记文件为准）
ROOTS_TSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'code_roots.tsv')
ROOTS_ALIAS_RE = re.compile(r'[A-Za-z0-9_.\-]+')
ROOTS_TSV_HEADER = [
    '# code_roots.tsv — verify_L1.py 仓根登记表（每行：别名<TAB>绝对路径）',
    "# '#' 开头与空行跳过；格式不对 / 目录不存在的行加载时在 stderr 报一行并跳过（不影响内置表）",
    '# 登记：python3 verify_L1.py --add-repo 别名=/绝对路径 [--force]；查看：--list-repos',
]

def builtin_code_roots():
    roots = {
     'deepseek-harness': '/usr-data/data2/repos/deepseek-ai/deepseek-harness',
     'codex': '/usr-data/data2/repos/agent-repos/openai/codex',
     'pi-mono': '/usr-data/data2/repos/agent-repos/badlogic/pi-mono',
     'qda': '/usr-data/data2/repos/agent-repos/humanfia/qda',
     'mapping-networks': '/usr-data/data2/repos/agent-repos/cxg987/mapping-networks',
    }
    for parent in ('/usr-data/data2/repos/agent-repos/jingyaogong',
                   '/usr-data/data2/repos/agent-repos/Liquid4All'):
        if os.path.isdir(parent):
            for d in sorted(os.listdir(parent)):
                if os.path.isdir(os.path.join(parent, d)): roots[d] = os.path.join(parent, d)
    return roots

def parse_roots_tsv(tsv_path):
    """登记文件 → [(别名, 路径, 行号)]；'#' 与空行跳过；格式不对的行 stderr 报一行并跳过。"""
    out = []
    if not tsv_path or not os.path.isfile(tsv_path):
        return out
    for i, raw in enumerate(open(tsv_path, encoding='utf-8').read().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        cells = [c.strip() for c in line.split('\t')]
        if len(cells) != 2 or not ROOTS_ALIAS_RE.fullmatch(cells[0]) or not os.path.isabs(cells[1]):
            sys.stderr.write('code_roots.tsv 行 %d 格式不对，跳过：%s\n' % (i, raw))
            continue
        out.append((cells[0], cells[1], i))
    return out

def merged_roots(tsv_path, keep_missing=False):
    """内置表＋登记文件 → (roots, 来源表)。同名别名以登记文件为准（改指内置别名时 stderr 一行）；
    登记目录不存在 → stderr 一行；keep_missing=False 跳过该行（扫描口径，内置表不受影响），
    keep_missing=True 保留（--list-repos 标「目录不存在」用）。"""
    roots = builtin_code_roots()
    src = {a: '内置表' for a in roots}
    builtin = set(roots)
    for alias, path, i in parse_roots_tsv(tsv_path):
        if not os.path.isdir(path):
            sys.stderr.write('code_roots.tsv 行 %d：目录不存在，跳过 %s -> %s\n' % (i, alias, path))
            if keep_missing:
                roots[alias] = path; src[alias] = 'code_roots.tsv'
            continue
        if alias in roots:
            msg = ('别名 %s 由 %s 改指 %s\n' % (alias, roots[alias], path)) if alias in builtin \
                else ('code_roots.tsv 行 %d：别名 %s 重复登记，取后者\n' % (i, alias))
            sys.stderr.write(msg)
        roots[alias] = path; src[alias] = 'code_roots.tsv'
    return roots, src

def load_code_roots(tsv_path=None):
    return merged_roots(tsv_path)[0]

def cmd_add_repo(specs, tsv_path, force):
    """--add-repo 别名=/绝对路径（可多个）：先全部校验，再统一写盘（同目录 tmp＋os.replace）。→ 退出码"""
    taken = builtin_code_roots()                       # 别名占用＝内置表＋登记文件现存行（含目录不存在的行）
    for alias, path, _i in parse_roots_tsv(tsv_path):
        taken[alias] = path
    parsed = []
    for spec in specs:
        if '=' not in spec:
            sys.stderr.write('ERROR: --add-repo 需「别名=/绝对路径」，得到 %r\n' % spec)
            return 2
        alias, path = (x.strip() for x in spec.split('=', 1))
        if not ROOTS_ALIAS_RE.fullmatch(alias):
            sys.stderr.write('ERROR: 别名 %r 不合法（只许 [A-Za-z0-9_.-]+）\n' % alias)
            return 2
        if alias in CODE_ALIAS:
            sys.stderr.write('ERROR: 别名 %r 是 CODE_ALIAS 惯用缩写（→ %s），请用正式名登记\n'
                             % (alias, CODE_ALIAS[alias]))
            return 2
        if not os.path.isabs(path):
            sys.stderr.write('ERROR: 路径须为绝对路径：%r\n' % path)
            return 2
        if not os.path.isdir(path):
            sys.stderr.write('ERROR: 目录不存在：%r\n' % path)
            return 2
        clash = sorted(a for a in taken if a.lower() == alias.lower() and a != alias)
        if clash:
            sys.stderr.write('ERROR: 别名 %r 与已有别名 %s 仅大小写不同，拒绝\n' % (alias, '、'.join(clash)))
            return 2
        parsed.append((alias, path))
    lines = open(tsv_path, encoding='utf-8').read().splitlines() if os.path.isfile(tsv_path) \
        else list(ROOTS_TSV_HEADER)
    def alias_last_index(cur_lines):
        """登记文件现存别名 → 最后一次出现的行号（宽松匹配，不校验格式；与加载口径「后者为准」对齐）"""
        last = {}
        for idx, ln in enumerate(cur_lines):
            s = ln.strip()
            if not s or s.startswith('#'):
                continue
            a = s.split('\t')[0].strip()
            if a:
                last[a] = idx
        return last
    changed = False
    for alias, path in parsed:
        old = taken.get(alias)
        if old == path:
            print('已登记 %s -> %s（路径相同，文件未改动）' % (alias, path))
            continue
        if old is not None and not force:
            sys.stderr.write('ERROR: 别名 %s 已登记为 %s，要改指 %s 须加 --force（文件未改动）\n'
                             % (alias, old, path))
            return 2
        alias_last = alias_last_index(lines)           # 每个别名都按当前文件重找行号（前一别名可能已删行）
        if alias in alias_last and force:
            keep = alias_last[alias]                   # L3B5 补丁 F：改写「生效的那一行」＝最后一次出现
            new_lines, merged = [], 0
            for i2, ln2 in enumerate(lines):
                if i2 == keep:
                    new_lines.append(alias + '\t' + path)
                else:
                    s2 = ln2.strip()
                    if s2 and not s2.startswith('#') and s2.split('\t')[0].strip() == alias:
                        merged += 1                    # 前面同名旧行删掉（并入生效行）
                    else:
                        new_lines.append(ln2)          # 注释/空行/别的别名原样保留、顺序不变
            lines = new_lines
            if merged:
                print('已改写 %s -> %s（--force；另有 %d 行同名旧行已并入）' % (alias, path, merged))
            else:
                print('已改写 %s -> %s（--force）' % (alias, path))
        else:
            lines.append(alias + '\t' + path)
            print('已登记 %s -> %s' % (alias, path))
        taken[alias] = path
        changed = True
    if changed:
        d = os.path.dirname(os.path.abspath(tsv_path)) or '.'
        fd, tmp = tempfile.mkstemp(prefix='.code_roots-', dir=d)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines) + '\n')
                f.flush(); os.fsync(f.fileno())
            os.replace(tmp, tsv_path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
    return 0

def cmd_list_repos(tsv_path):
    """--list-repos：每行 别名<TAB>路径<TAB>目录存在｜目录不存在<TAB>内置表｜code_roots.tsv；只打印。"""
    roots, src = merged_roots(tsv_path, keep_missing=True)
    for alias in sorted(roots):
        path = roots[alias]
        print('%s\t%s\t%s\t%s' % (alias, path, '目录存在' if os.path.isdir(path) else '目录不存在', src[alias]))

PREFIX_FIX = {'codex': [('cr/', 'codex-rs/')]}   # 卡内省略前缀 → 真路径
CODE_ALIAS = {'dsh': 'deepseek-harness'}          # L1V4：主文档惯用裸仓名 → ROOT 表键

class Code:
    EXT = r'(?:rs|py|ts|tsx|js|mjs|jsx|go|java|c|h|cpp|hpp|cc|toml|json|ya?ml|sh|bash|proto|txt|md|lock|cfg|ini|sql|tf)'
    def __init__(self, tsv_path=None):
        self.roots = load_code_roots(tsv_path)
        self.cache = {}
        self.bidx = {}     # repo -> {basename: [abs,...]}（懒建，排除 target/.git）

    def read(self, path):
        if path not in self.cache:
            try:
                self.cache[path] = open(path, encoding='utf-8', errors='replace').read().splitlines()
            except OSError:
                self.cache[path] = None
        return self.cache[path]

    def index(self, repo):
        if repo not in self.bidx:
            idx = {}
            for dp, dns, fns in os.walk(self.roots[repo]):
                dns[:] = [d for d in dns if d not in ('target', '.git', 'node_modules')]
                for f in fns: idx.setdefault(f, []).append(os.path.join(dp, f))
            self.bidx[repo] = idx
        return self.bidx[repo]

    def find(self, repo, rel):
        """rel → abs：精确 join → PREFIX_FIX → 仓内后缀唯一匹配（中截路径）；→ abs / AMBIG 列表 / None"""
        root = self.roots[repo]
        cands = [rel]
        for a, b in PREFIX_FIX.get(repo, []):
            if rel.startswith(a): cands.append(b + rel[len(a):])
        for c in cands:
            p = os.path.join(root, c)
            if os.path.isfile(p): return p
        # 后缀匹配（卡内中截路径，如 config/permissions.rs → core/src/config/permissions.rs）
        tail = '/' + rel
        hits = [p for base in self.index(repo).values() for p in base if p.endswith(tail)]
        if len(hits) == 1: return hits[0]
        if len(hits) > 1: return ('AMBIG', hits)
        return None

    def default_repo(self, txt, card_path):
        """缺省仓：卡文本含唯一 root 绝对路径，或卡名==root 名"""
        stem = os.path.splitext(os.path.basename(card_path))[0]
        for r in self.roots:
            if stem == r or stem.startswith(r + '-'): return r
        seen = [r for r, p in self.roots.items() if p in txt]
        return seen[0] if len(seen) == 1 else None

    def check(self, path, ranges):
        """→ (status, detail)；ranges=[(a,b),..]"""
        ls = self.read(path)
        if ls is None: return 'MISSING', '文件不可读'
        nn = len(ls)
        oob = [(a, b) for a, b in ranges if a < 1 or b > nn or a > b]
        ctx = []
        for a, b in ranges:
            if 1 <= a <= nn: ctx.append(f'L{a}| {ls[a-1][:100]}')
            if b > a and 1 <= b <= nn: ctx.append(f'L{b}| {ls[b-1][:100]}')
        if oob: return 'OOB', f'行 {oob} 超界 nlines={nn}'
        return 'OK', f'nlines={nn}; ' + ' ; '.join(ctx)

# ───────────────────────── 家族 3：DeepWiki 页锚（照搬 scan2） ─────────────────────────
REPOS = {
 'hermes-agent': '05-侦/讲透AI-10K/NousResearch__hermes-agent',
 'CLI-Anything': '05-侦/讲透AI-10K/HKUDS__CLI-Anything',
 'hello-agents': '05-侦/讲透AI-10K/datawhalechina__hello-agents',
 'smolagents': '05-侦/讲透AI-10K/huggingface__smolagents',
 'onnxruntime': '05-侦/讲透AI-10K/microsoft__onnxruntime',
 'TensorRT-LLM': '05-侦/讲透AI-10K/NVIDIA__TensorRT-LLM',
 'agent-lightning': '05-侦/讲透AI-10K/microsoft__agent-lightning',
 'open-r1': '05-侦/讲透AI-10K/huggingface__open-r1',
 'ART': '05-侦/讲透AI-10K/OpenPipe__ART',
 'learn-claude-code': '05-侦/讲透AI-10K/shareAI-lab__learn-claude-code',
 'agents-course': '05-侦/讲透AI-10K/huggingface__agents-course',
 'generative-ai-for-beginners': '05-侦/讲透AI-10K/microsoft__generative-ai-for-beginners',
 'evals': '05-侦/讲透AI-10K/openai__evals',
 'garak': '05-侦/讲透NVIDIA/garak',
 'simple-evals': '05-侦/讲透openai/simple-evals',
 'ragflow': '05-侦/讲透AI-10K/infiniflow__ragflow',
 'OpenHands': '05-侦/讲透AI-10K/OpenHands__OpenHands',
 'FastGPT': '05-侦/讲透AI-10K/labring__FastGPT',
 'owl': '05-侦/讲透AI-10K/camel-ai__owl',
 'lobehub': '05-侦/讲透AI-10K/lobehub__lobehub',
 'speech-to-speech': '05-侦/讲透AI-10K/huggingface__speech-to-speech',
 'Isaac-GR00T': '05-侦/讲透RL/NVIDIA_Isaac-GR00T',
 'android_env': '05-侦/讲透google-deepmind/android_env',
 'open_x_embodiment': '05-侦/讲透google-deepmind/open_x_embodiment',
 'opencode': '05-侦/讲透AI-10K/anomalyco__opencode',
 'healthcare': '05-侦/讲透anthropics/healthcare',
 'alphafold3': '05-侦/讲透google-deepmind/alphafold3',
 'adk-python': '05-侦/讲透AI-10K/google__adk-python',
 'agent-framework': '05-侦/讲透AI-10K/microsoft__agent-framework',
 'openai-agents-python': '05-侦/讲透AI-10K/openai__openai-agents-python',
 'crewAI': '05-侦/讲透AI-10K/crewAIInc__crewAI',
 'cline': '05-侦/讲透AI-10K/cline__cline',
 'aider': '05-侦/讲透AI-10K/Aider-AI__aider',
 'SWE-agent': '05-侦/讲透AI-10K/SWE-agent__SWE-agent',
 'openwork': '05-侦/讲透AI-10K/different-ai__openwork',
 'TradingAgents': '05-侦/讲透AI-10K/TauricResearch__TradingAgents',
 'marketingskills': '05-侦/讲透AI-10K/coreyhaines31__marketingskills',
 'executive-ai-assistant': '05-侦/讲透langchain-ai/executive-ai-assistant',
 'graphrag': '05-侦/讲透AI-10K/microsoft__graphrag',
 'openagent': '05-侦/讲透Harness/the-open-agent_openagent',
 'MiniRAG': '05-侦/讲透HKUDS/MiniRAG',
 'DeepResearch': '05-侦/讲透Agent/Alibaba-NLP_DeepResearch',
 'AI-Scientist': '05-侦/讲透AI-10K/SakanaAI__AI-Scientist',
 'open_deep_research': '05-侦/讲透AI-10K/langchain-ai__open_deep_research',
 'asta-theorizer': '05-侦/讲透allenai/asta-theorizer',
 'humanizer': '05-侦/讲透AI-10K/blader__humanizer',
 'AI-Research-SKILLs': '05-侦/讲透AI-10K/Orchestra-Research__AI-Research-SKILLs',
 'PromptKit': '05-侦/讲透microsoft/PromptKit',
 'openai-cua-sample-app': '05-侦/讲透openai/openai-cua-sample-app',
 'agent-skills': '01-学/讲透Agent/讲透awesome-agent-skills/LambdaTest--agent-skills',
 'openai-testing-agent-demo': '05-侦/讲透openai/openai-testing-agent-demo',
 'autodiscovery-neurips': '05-侦/讲透allenai/autodiscovery-neurips',
 'action_piece': '05-侦/讲透google-deepmind/action_piece',
 # 审计家族仓的 DeepWiki 页（审计卡内 `页文件名.md:行号` 指此处）
 'openai_codex': '05-侦/讲透Agent/openai_codex',
 'jingyaogong__minimind': '05-侦/讲透AI-10K/jingyaogong__minimind',
}
ALIAS = {
 'hermes-agent':'hermes-agent','NousResearch/hermes-agent':'hermes-agent',
 'CLI-Anything':'CLI-Anything','HKUDS/CLI-Anything':'CLI-Anything',
 'hello-agents':'hello-agents','datawhalechina/hello-agents':'hello-agents',
 'smolagents':'smolagents','huggingface/smolagents':'smolagents',
 'onnxruntime':'onnxruntime','microsoft/onnxruntime':'onnxruntime',
 'TensorRT-LLM':'TensorRT-LLM','NVIDIA/TensorRT-LLM':'TensorRT-LLM',
 'agent-lightning':'agent-lightning','microsoft/agent-lightning':'agent-lightning',
 'open-r1':'open-r1','huggingface/open-r1':'open-r1',
 'ART':'ART','OpenPipe/ART':'ART',
 'learn-claude-code':'learn-claude-code','shareAI-lab/learn-claude-code':'learn-claude-code',
 'agents-course':'agents-course','huggingface/agents-course':'agents-course',
 'generative-ai-for-beginners':'generative-ai-for-beginners','microsoft/generative-ai-for-beginners':'generative-ai-for-beginners',
 'evals':'evals','openai/evals':'evals',
 'garak':'garak','NVIDIA/garak':'garak',
 'simple-evals':'simple-evals','openai/simple-evals':'simple-evals',
 'ragflow':'ragflow','infiniflow/ragflow':'ragflow',
 'OpenHands':'OpenHands','OpenHands/OpenHands':'OpenHands',
 'FastGPT':'FastGPT','labring/FastGPT':'FastGPT',
 'owl':'owl','camel-ai/owl':'owl',
 'lobehub':'lobehub','lobehub/lobehub':'lobehub',
 'speech-to-speech':'speech-to-speech','huggingface/speech-to-speech':'speech-to-speech',
 'Isaac-GR00T':'Isaac-GR00T','NVIDIA/Isaac-GR00T':'Isaac-GR00T',
 'android_env':'android_env','google-deepmind/android_env':'android_env',
 'open_x_embodiment':'open_x_embodiment','google-deepmind/open_x_embodiment':'open_x_embodiment',
 'opencode':'opencode','anomalyco/opencode':'opencode',
 'healthcare':'healthcare','anthropics/healthcare':'healthcare',
 'alphafold3':'alphafold3','google-deepmind/alphafold3':'alphafold3',
 'adk-python':'adk-python','google/adk-python':'adk-python','adk':'adk-python',
 'agent-framework':'agent-framework','msaf':'agent-framework','microsoft/agent-framework':'agent-framework',
 'openai-agents-python':'openai-agents-python','openai':'openai-agents-python',
 'crewAI':'crewAI','crewAIInc/crewAI':'crewAI',
 'cline':'cline','aider':'aider','Aider-AI/aider':'aider',
 'SWE-agent':'SWE-agent','openwork':'openwork','different-ai/openwork':'openwork',
 'TradingAgents':'TradingAgents','TauricResearch/TradingAgents':'TradingAgents',
 'marketingskills':'marketingskills','coreyhaines31/marketingskills':'marketingskills',
 'executive-ai-assistant':'executive-ai-assistant','executive':'executive-ai-assistant',
 'graphrag':'graphrag','microsoft/graphrag':'graphrag',
 'openagent':'openagent','the-open-agent/openagent':'openagent',
 'MiniRAG':'MiniRAG','HKUDS/MiniRAG':'MiniRAG',
 'DeepResearch':'DeepResearch','Alibaba-NLP/DeepResearch':'DeepResearch',
 'AI-Scientist':'AI-Scientist','SakanaAI/AI-Scientist':'AI-Scientist',
 'open_deep_research':'open_deep_research','langchain-ai/open_deep_research':'open_deep_research',
 'asta-theorizer':'asta-theorizer','allenai/asta-theorizer':'asta-theorizer','asta':'asta-theorizer',
 'humanizer':'humanizer','blader/humanizer':'humanizer',
 'AI-Research-SKILLs':'AI-Research-SKILLs','Orchestra-Research/AI-Research-SKILLs':'AI-Research-SKILLs',
 'PromptKit':'PromptKit','microsoft/PromptKit':'PromptKit',
 'openai-cua-sample-app':'openai-cua-sample-app','cua-sample-app':'openai-cua-sample-app',
 'agent-skills':'agent-skills','LambdaTest':'agent-skills','LambdaTest/agent-skills':'agent-skills',
 'openai-testing-agent-demo':'openai-testing-agent-demo','testing-agent-demo':'openai-testing-agent-demo',
 'autodiscovery-neurips':'autodiscovery-neurips','allenai/autodiscovery-neurips':'autodiscovery-neurips','autodiscovery':'autodiscovery-neurips',
 'action_piece':'action_piece','google-deepmind/action_piece':'action_piece',
 'TRT-LLM':'TensorRT-LLM','GR00T':'Isaac-GR00T','OXE':'open_x_embodiment',
 'BrowseComp':'simple-evals','openai__evals':'evals','OpenPipe__ART':'ART',
 'openai_codex':'openai_codex','openai/codex':'openai_codex',
 'jingyaogong__minimind':'jingyaogong__minimind',
}

RE_WFULL = re.compile(r'(?P<repo>[\w\-\./]+)?/(?P<file>[\w][\w.\-]*\.md):(?P<lines>\d[\d、,\-]*)')
RE_WNOMD = re.compile(r'(?<![\w§/.])(?P<file>[A-Za-z0-9][\w\-]*\-[\w\-]+):(?P<lines>\d[\d、,\-]*)(?![\w.\-])')
RE_WFILEMD = re.compile(r'(?<![\w§/.])(?P<file>[\w][\w.\-]*\.md):(?P<lines>\d[\d、,\-]*)')
RE_WSHORT = re.compile(r'(?<![\w§.])(?P<page>x\d+|\d+(?:\.\d+)?):(?P<lines>\d[\d、,\-]*)(?![A-Za-z])')
RE_WBARE = re.compile(r'（[:：](?P<lines>\d[\d、,\-]*)）')

class Wiki:
    def __init__(self):
        self.pages = {}
        self.cache = {}
        for k, v in REPOS.items():
            d = os.path.join(WIKI, v, 'deepwiki')
            self.pages[k] = (sorted(f for f in os.listdir(d) if f.endswith('.md')
                                    and f not in ('INDEX.md', 'wiki_full.md'))
                             if os.path.isdir(d) else [])

    def read_lines(self, repo, fn):
        key = (repo, fn)
        if key not in self.cache:
            p = os.path.join(WIKI, REPOS[repo], 'deepwiki', fn)
            self.cache[key] = open(p, encoding='utf-8').read().splitlines() if os.path.exists(p) else None
        return self.cache[key]

    def resolve_file(self, repo, stem):
        if repo is None: return None
        if stem.endswith('.md'): stem = stem[:-3]
        c = [f for f in self.pages[repo] if f.startswith(stem + '-')]
        if len(c) == 1: return c[0]
        if len(c) > 1: return ('AMBIG', c)
        c = [f for f in self.pages[repo] if f == stem + '.md']
        return c[0] if c else None

def parse_lines(spec):
    out = []
    for part in re.split(r'[、,]', spec):
        part = part.strip()
        if not part: continue
        if '-' in part:
            a, b = part.split('-', 1)
            if a.isdigit() and b.isdigit(): out.append((int(a), int(b)))
        elif part.isdigit():
            out.append((int(part), int(part)))
    return out

def trim_spec(spec, rest):
    # 链式锚：spec 尾部吞了下一锚的页号前缀（如 "230-244、1" + ".1:233"）
    if rest[:1] == '.' and re.match(r'^\.\d+:', rest):
        return re.sub(r'[、,]?\d+$', '', spec), True
    return spec, False

# ───────────────────────── 汇总扫描器 ─────────────────────────
def ln_of(txt, pos): return txt.count('\n', 0, pos) + 1

def scan_wiki(txt, fam_out, results, blocked):
    def blocked_at(p):
        return any(a <= p < b for a, b in blocked)
    wk = fam_out['wiki']
    # 缺省 wiki 仓：卡文本含 REPOS 相对路径（审计卡头部「…/<repo>/deepwiki/」显式提及）
    hits_def = [(txt.find(v), k) for k, v in REPOS.items() if v in txt]
    hits_def = [(p, k) for p, k in hits_def if p >= 0]
    default_repo = min(hits_def)[1] if hits_def else None
    alias_sorted = sorted(ALIAS.items(), key=lambda kv: -len(kv[0]))
    hits = []
    for name, repo in alias_sorted:
        for m in re.finditer(re.escape(name), txt):
            hits.append((m.start(), m.end(), repo))
    hits.sort(key=lambda t: (t[0], -(t[1] - t[0])))
    kept, last_end = [], -1
    for s, e, r in hits:
        if s < last_end: continue
        kept.append((s, e, r)); last_end = e
    alias_pos = [(s, r) for s, e, r in kept]

    def repo_at(pos):
        cur = None
        for s, r in alias_pos:
            if s < pos: cur = r
            else: break
        return cur

    def emit(start, status, raw, repo, fn, rngs, nn, ctx=None, why=''):
        results.append(dict(pos=start, fam='wiki', status=status, raw=raw, tgt=f'{repo}/{fn}' if repo else '?',
                            rngs=rngs, nn=nn, ctx=ctx or [], why=why))

    pos, last_file, n = 0, None, len(txt)
    while pos < n:
        m = None; kind = None
        for rex, k in ((RE_WFULL, 'A'), (RE_WFILEMD, 'F'), (RE_WNOMD, 'N'), (RE_WSHORT, 'B')):
            m = rex.match(txt, pos)
            if m: kind = k; break
        if m is None:
            mb = RE_WBARE.match(txt, pos)
            if mb:
                spec = mb.group('lines'); rngs = parse_lines(spec)
                if last_file and rngs and not blocked_at(mb.start()):
                    repo, fn = last_file
                    ls = wk.read_lines(repo, fn); nn = len(ls) if ls else 0
                    oob = [(a, b) for a, b in rngs if ls is None or a < 1 or b > nn or a > b]
                    emit(mb.start(), 'BARE-OK' if not oob else 'OOB', f'（:{spec}）', repo, fn, rngs, nn)
                pos = mb.end(); continue
            pos += 1; continue
        if blocked_at(m.start()):
            pos = m.end() - (len(m.groupdict()['lines']) - len(trim_spec(m.groupdict()['lines'], txt[m.end():])[0]))
            continue
        # L3B8 g′：时：分：秒占位窄情形（07:38:5x）——B 形整段恰为「时:分」且紧跟「:数字x」→ 整段不计锚；
        # 纯数字时刻（20:10 等）不属本窄情形，行为不变
        if kind == 'B' and re.fullmatch(r'\d{1,2}:\d{2}', m.group(0)) \
                and re.match(r':\d{1,2}[A-Za-z]', txt[m.end():]):
            pos = m.end(); continue
        g = m.groupdict()
        spec, _ = trim_spec(g['lines'], txt[m.end():])
        if kind == 'A':
            repo = None; repo_raw = g.get('repo')
            if repo_raw:
                if repo_raw in ALIAS: repo = ALIAS[repo_raw]
                else:
                    for name, r in alias_sorted:
                        if repo_raw.endswith(name): repo = r; break
            if repo is None: repo = repo_at(m.start())
            f = wk.resolve_file(repo, g['file']) if repo else None
            if f is None and default_repo and default_repo != repo:
                f2 = wk.resolve_file(default_repo, g['file'])
                if isinstance(f2, str): repo, f = default_repo, f2
            raw = m.group(0)[:len(g['file']) + (len(repo_raw) + 1 if repo_raw else 0) + 1 + len(spec)]
        else:
            page_or_file = g['page'] if kind == 'B' else g['file']
            repo = repo_at(m.start())
            f = wk.resolve_file(repo, page_or_file) if repo else None
            if f is None and default_repo and default_repo != repo:
                f2 = wk.resolve_file(default_repo, page_or_file)
                if isinstance(f2, str): repo, f = default_repo, f2
            raw = f'{page_or_file}:{spec}'
        if isinstance(f, tuple):
            emit(m.start(), 'AMBIG', raw, repo, str(f), [], 0, why=f'候选 {f[1]}')
            pos = m.end() - (len(g['lines']) - len(spec)); continue
        if f is None:
            emit(m.start(), 'SKIP', raw, repo, '-', [], 0, why='页文件未解析')
            pos = m.end() - (len(g['lines']) - len(spec)); continue
        fn = f; rngs = parse_lines(spec)
        ls = wk.read_lines(repo, fn); nn = len(ls) if ls else 0
        oob = [(a, b) for a, b in rngs if ls is None or a < 1 or b > nn or a > b]
        ctx = []
        if ls:
            for a, b in rngs:
                if 1 <= a <= nn: ctx.append(f'L{a}| {ls[a-1][:105]}')
                if b > a and 1 <= b <= nn: ctx.append(f'L{b}| {ls[b-1][:105]}')
        emit(m.start(), 'OK' if not oob else 'OOB', raw, repo, fn, rngs, nn, ctx)
        if kind in ('A', 'N', 'B'): last_file = (repo, fn)
        pos = m.end() - (len(g['lines']) - len(spec))

def cell_spans(txt):
    """表格行按 | 切单元格；非表格行整行一个 cell（L1V4：续引上下文边界）"""
    out, off = [], 0
    for line in txt.split('\n'):
        n = len(line)
        if line.lstrip().startswith('|'):
            pipes = [k for k, ch in enumerate(line) if ch == '|']
            prev = pipes[0] if pipes else 0
            for pv in pipes[1:]:
                out.append((off + prev + 1, off + pv)); prev = pv
        else:
            out.append((off, off + n))
        off += n + 1
    return out

def scan_books(txt, card_path, fam_out, results):
    """L1V4 版。
    A) 无括号显式形「书名 p.N[, p.M…]」（链式吸收，大小写不敏感）
    B) 括号段：段内每个页码记号单独成锚（记号前最近书名＝显式；逗号紧邻＝链式同书；
       无书名→卡缺省书→同单元格上一个显式书名=CONT 续引推定→SKIP）
    C) DataArch 类 s.N 节锚（`s.N 第 X(-Y) 行` 节界+行界双校验），先行占段
    D) 无括号裸 p.N（如「＋p.113-114」接续形）→ 同 B 的无书名归宿链"""
    bk = fam_out['books']
    default_bid = bk.card_default(txt, card_path)
    cspans = cell_spans(txt)
    cstarts = [a for a, _ in cspans]
    def cell_of(p):
        i = bisect.bisect_right(cstarts, p) - 1
        return i if 0 <= i < len(cspans) and cspans[i][0] <= p < cspans[i][1] else -1
    paren_spans = [(m.start(), m.end(), m.group(0)) for m in
                   re.finditer(r'[（(][^（）()\n]*[ps]\.\d[^（）()\n]*[）)]', txt)]
    def in_paren(p):
        return any(a <= p < b for a, b, _ in paren_spans)
    used = set()
    def take(a, b):
        for i in range(a, b): used.add(i)
    def used_at(p):
        return p in used
    def emit(pos, raw, status, tgt, ctx=(), why=''):
        results.append(dict(pos=pos, fam='books', status=status, raw=raw,
                            tgt=tgt, rngs=[], nn=0, ctx=list(ctx), why=why))
    # 名字命中器（标题+短名，大小写不敏感，同位最长优先防互吞）
    pats = [(len(info['title']), info['title'], bid) for bid, info in bk.books.items() if info['title']]
    pats += [(len(sh), sh, sb) for sh, sb in SHORTMAP.items()]
    pats.sort(key=lambda t: -t[0])
    def name_hits(seg, off):
        raw = []
        for L, s, bid in pats:
            for m in re.finditer(r'(?<![\w\-])' + re.escape(s) + r'(?![\w\-])', seg, re.I):
                raw.append((m.start() + off, m.end() + off, bid))
        raw.sort(key=lambda t: (t[0], -(t[1] - t[0])))
        out, last = [], -1
        for s, e, b in raw:
            if s < last: continue
            out.append((s, e, b)); last = e
        return out
    explicit = []   # (pos, bid)：显式书名锚，供单元格续引找上文
    bare = []       # (pos, pg, raw)：无书名记号，最后统一归宿
    # ── C) DataArch 类 s.N 节锚（先行占段，防 A/B 节按页码口径重复解析）──
    for bid, info in bk.books.items():
        if bk.sections(bid) is None: continue
        names = ([info['title']] if info['title'] else []) + [sh for sh, sb in SHORTMAP.items() if sb == bid]
        names.sort(key=len, reverse=True)
        if not names: continue
        rx = (r'(?<![\w\-])(?:' + '|'.join(re.escape(x) for x in names) + r')\s+'
              r's\.(\d+)(?:\s*第\s*(\d+)(?:\s*-\s*(\d+))?\s*行)?')
        for m in re.finditer(rx, txt, re.I):
            if used_at(m.start()): continue
            n = int(m.group(1)); a = int(m.group(2) or 0); b2 = int(m.group(3) or a)
            if a:
                st, det = bk.check_section(bid, n, a, b2)
            else:
                d = bk.sections(bid)[0]
                st, det = ('MISSING', f'节锚 <!-- s.{n} --> 缺失') if n not in d \
                    else ('OK', f's.{n} 节界 {d[n][0]}-{d[n][1]}')
            emit(m.start(), m.group(0), st, f'{bid} s.{n}' + (f' 行{a}-{b2}' if a else ''), [det])
            take(m.start(), m.end()); explicit.append((m.start(), bid))
    # ── A) 无括号显式形：书名 p.N（含 p.N, p.M 链式）──
    for s, e, bid in name_hits(txt, 0):
        if in_paren(s) or used_at(s): continue
        mm = re.match(r'\s*[（(]?\s*(p\.\d+(?:-\d+)?)', txt[e:e + 24])
        if not mm: continue
        marks = [(e + mm.start(1), mm.group(1))]
        cur = e + mm.end()
        while True:
            mc = re.match(r'\s*[、,/]\s*(p\.\d+(?:-\d+)?)', txt[cur:cur + 24])  # L3B8 f：/ 并列（p.22/p.48）
            if not mc: break
            marks.append((cur + mc.start(1), mc.group(1))); cur += mc.end()
        for k, (mp, mk) in enumerate(marks):
            st, det = bk.check(bid, [mk[2:]])
            raw = txt[s:marks[0][0] + len(marks[0][1])] if k == 0 else mk
            emit(s if k == 0 else mp, raw, st, f'{bid} p.{mk[2:]}', [det],
                 '' if k == 0 else '链式续页（同前书名）')
            take(mp, mp + len(mk)); explicit.append((mp, bid))
    # ── B) 括号段：逐记号归属 ──
    for a, b, seg in paren_spans:
        inner = seg[1:-1]
        off = a + 1
        hits = name_hits(inner, off)
        marks = []
        for m in re.finditer(r'(?<![\w.])[ps]\.(\d+(?:-\d+)?)(?!\d)', inner):
            ms = off + m.start()
            if not used_at(ms):
                marks.append((ms, m.group(1), m.start(), m.end()))
        if not marks: continue
        prev_end, chain_bid = 0, None
        for ms, pg, rel, rel_end in marks:
            mlen = rel_end - rel
            gap = inner[prev_end:rel]
            if chain_bid and re.fullmatch(r'\s*[、,/]\s*', gap):  # L3B8 f：/ 并列（p.22/p.48）
                bid = chain_bid
            else:
                ub = []
                for h in hits:
                    if prev_end <= (h[0] - off) < rel and h[2] not in ub: ub.append(h[2])
                if len(ub) > 1:
                    emit(ms, f'p.{pg}', 'AMBIG', str(sorted(set(ub))), (),
                         f'段内并列书名 {sorted(set(ub))}')
                    take(ms, ms + mlen); prev_end = rel_end; chain_bid = None
                    continue
                bid = ub[0] if ub else None
            if bid:
                st, det = bk.check(bid, [pg])
                emit(ms, f'p.{pg}', st, f'{bid} p.{pg}', [det], '括号段显式书名')
                take(ms, ms + mlen); explicit.append((ms, bid)); chain_bid = bid
            elif default_bid:
                st, det = bk.check(default_bid, [pg])
                emit(ms, f'p.{pg}', st, f'{default_bid} p.{pg}（卡缺省书）', [det])
                take(ms, ms + mlen); chain_bid = None
            else:
                bare.append((ms, pg, f'p.{pg}'))
                take(ms, ms + mlen); chain_bid = None
            prev_end = rel_end
    # ── D) 无括号裸 p.N 记号（未被 A 节消费的）→ 并入 bare ──
    for m in re.finditer(r'(?<![\w.])p\.(\d+(?:-\d+)?)(?!\d)', txt):
        if used_at(m.start()) or in_paren(m.start()): continue
        bare.append((m.start(), m.group(1), m.group(0)))
    # ── bare 归宿：卡缺省书 → 同单元格上一个显式书名（CONT，界内才算）→ SKIP ──
    explicit.sort()
    for ms, pg, raw in bare:
        if default_bid:
            st, det = bk.check(default_bid, [pg])
            emit(ms, raw, st, f'{default_bid} p.{pg}（卡缺省书）', [det])
            continue
        c = cell_of(ms)
        lb = None
        if c >= 0:
            for p, b2 in explicit:
                if p >= ms: break
                if cell_of(p) == c: lb = b2
        if lb:
            st, det = bk.check(lb, [pg])
            emit(ms, raw, 'CONT' if st == 'OK' else st, f'{lb} p.{pg}（续引推定）', [det],
                 f'续引←同单元格上一个显式书名 {lb}')
        else:
            emit(ms, raw, 'SKIP', '?', (), '裸页码无书名可归（无卡缺省书、同单元格无上文）')

def scan_code(txt, card_path, fam_out, results, blocked):
    cd = fam_out['code']
    default_repo = cd.default_repo(txt, card_path)
    lower_roots = {r.lower(): r for r in cd.roots}
    def repo_of_word(w):
        wl = w.lower()
        if wl in CODE_ALIAS: return CODE_ALIAS[wl]
        return lower_roots.get(wl)
    cspans = cell_spans(txt)
    cstarts = [a for a, _ in cspans]
    def cell_of(p):
        i = bisect.bisect_right(cstarts, p) - 1
        return i if 0 <= i < len(cspans) and cspans[i][0] <= p < cspans[i][1] else -1
    paren_spans = [(m.start(), m.end(), m.group(0)) for m in re.finditer(r'[（(][^（）()\n]*[）)]', txt)]
    def paren_hint(s, e):
        """L1V4 缺口 2 旁证：锚所在/紧随的全角括号内 `仓名§` 短引 → 唯一仓"""
        zones = [z for a, b, z in paren_spans if a <= s < b]
        if txt[e:e + 1] in '（(':
            mm = re.match(r'[（(][^（）()]*[）)]', txt[e:])
            if mm: zones.append(mm.group(0))
        rs = set()
        for z in zones:
            for sig in re.findall(r'([A-Za-z0-9_\-.]+)§', z):
                r = repo_of_word(sig)
                if r: rs.add(r)
        return next(iter(rs)) if len(rs) == 1 else None
    def rescue(base, rngs):
        """L1V4 缺口 3：全部仓 basename 索引按「该锚全部行号区间界内」消歧
        → ('OK', item, 界外) / ('AMBIG', 界内列表, 界外) / ('OOB', [], 界外) / None"""
        if not rngs: return None
        inb, outb = [], []
        for r in cd.roots:
            for p in cd.index(r).get(base, []):
                ls = cd.read(p); nn = len(ls) if ls else 0
                okb = ls is not None and all(1 <= a <= b <= nn for a, b in rngs)
                rel = os.path.relpath(p, cd.roots[r])
                cx = ls[rngs[0][0] - 1][:80] if ls and 1 <= rngs[0][0] <= nn else ''
                (inb if okb else outb).append((r, rel, p, nn, cx))
        if len(inb) == 1: return ('OK', inb[0], outb)
        if inb: return ('AMBIG', inb, outb)
        if outb: return ('OOB', [], outb)
        return None
    rex = re.compile(r'(?<![\w/])(?P<pre>[A-Za-z0-9_\-]+/)?(?P<path>(?:[A-Za-z0-9_]|\.[A-Za-z0-9_])[\w./\-]*\.' + Code.EXT +
                     r'):(?P<spec>\d+(?:\-\d+)?(?:[、,]\s*\d+(?:\-\d+)?)*)')  # L3B8 a：path 允许 . 开头目录段（.github/…）
    rex_bare = re.compile(r'`:(?P<spec>\d+(?:\-\d+)?(?:[、,]\s*\d+(?:\-\d+)?)*)`')  # 反引号裸行号续引
    rex_mention = re.compile(r'(?<![\w/])[A-Za-z0-9_.\-/]+\.(?:' + Code.EXT + r')(?![\w:.:])')
    # L3B8 d：带扩展名、后不接行号的「文件名提及」记号（锚之间的正文提及，非锚本身）
    evs = [(m.start(), 'M', m) for m in rex.finditer(txt)]
    evs += [(m.start(), 'B', m) for m in rex_bare.finditer(txt)]
    evs.sort(key=lambda t: t[0])
    last_abs = None
    known = {}   # basename -> abs（卡级「首次全路径引入，短名续引」运行映射）
    known_all = {}   # L3B8 c：basename -> 本卡出现过的全部 abs（同名 ≥2 时短名续引报提示）
    cell_repo = {}   # L1V4 缺口 2：cell_id → 仓（本单元格上一个显式归属）
    def put(s, status, raw, tgt, rngs, ctx=None, why='', free=False, warn=False):
        # L3B8 c/d：warn=True 时结论行照旧，但 main 末尾按「!」行提示（why 带提示语）
        results.append(dict(pos=s, fam='code', status=status, raw=raw, tgt=tgt,
                            rngs=rngs, nn=0, ctx=ctx or [], why=why, free=free, warn=warn))
    hint_n = [0]                                       # L3B5 补丁 G：锚前词提示计数（闭包可变）
    hint_stop = ('see', 'in', 'at', 'of', 'and', 'or', 'the', 'via', 'from', 'to', 'line',
                 'lines', 'file', 'cf', 'e.g', 'i.e', 'vs', 'per', 'by', 'on', 'for',
                 'with', 'is', 'are')
    def anchor_hint(s, src):
        """L3B5 补丁 G：结论 OK 且归属非显式时，锚前紧邻 ASCII 词不是已登记仓/惯用缩写 → 提示语。
        w1＝锚前紧邻词、w2＝再前一词（「仓名 目录词 文件名」三词式时中间目录词不是仓）；
        停用词/带 . 或 / /纯数字/单字符不提示；命中提示才计数。返回 ''＝不提示（只加不改）。"""
        tail = txt[max(0, s - 64):s]
        if txt[s - 1:s] == '`':          # L3B6：锚写在反引号里时，锚前词在开反引号之前，取词前先去掉这一个字符
            tail = tail[:-1]
        w1 = w2 = None
        mwb = re.search(r'([A-Za-z0-9_.\-]+)[ \t]+([A-Za-z0-9_.\-]+)[ \t]+$', tail)
        if mwb: w2, w1 = mwb.group(1), mwb.group(2)
        else:
            mw = re.search(r'([A-Za-z0-9_.\-]+)[ \t]+$', tail)
            if mw: w1 = mw.group(1)
        if not w1: return ''
        if repo_of_word(w1): return ''
        if w2 and repo_of_word(w2): return ''
        if '.' in w1 or '/' in w1: return ''
        if w1.isdigit() or len(w1) <= 1: return ''
        if w1.lower() in hint_stop: return ''
        hint_n[0] += 1
        return '锚前词「%s」不是已登记仓/惯用缩写；归属取自%s（疑似未登记仓，需人工核）' % (w1, src)
    prev_ev_end = 0                                     # L3B8 d：上一锚结尾位置（裸行号续引的间隔检查）
    for s, ev, m in evs:
        gap_txt = txt[prev_ev_end:s]                # L3B8 d：上一锚结尾到本锚之间的正文
        prev_ev_end = m.end()
        if any(a <= s < b for a, b in blocked): continue
        spec = m.group('spec'); rngs = parse_lines(spec)
        if ev == 'B':   # `:N` 续引上一文件
            if last_abs:
                st, det = cd.check(last_abs, rngs)
                why = ''; warn = False
                ms = [t for t in rex_mention.findall(gap_txt)     # L3B8 d：别的文件名提及 → 提示
                      if os.path.basename(t) != os.path.basename(last_abs)]
                if ms:
                    why = f'与上一锚之间出现别的文件名（{"、".join(ms[:3])}），裸行号仍按最近文件归位'
                    warn = True
                put(s, st, f'`:{spec}`', os.path.basename(last_abs) + f'（续引）', rngs, [det], why, warn=warn)
            continue
        pre, path = m.group('pre'), m.group('path')
        full = (pre or '') + path
        # L3B8 b：前接「字.」的中截省略式路径（…/presets/cordis.patch.yml:34 读成 patch.yml:34）
        # —— 不按截出的短名接文件，报 SKIP 省略式路径
        if txt[s - 1:s] == '.' and s >= 2 and re.match(r'\w', txt[s - 2:s]):
            put(s, 'SKIP', m.group(0), '?', rngs, why='省略式路径（前接「字.」中截形态，不接文件）')
            last_abs = None; continue
        # _structure.txt＝DeepWiki 附件（审计卡导航）：按卡文本提及的仓过滤到唯一
        if path == '_structure.txt':
            pairs = [(k, v) for k, v in REPOS.items()
                     if os.path.isfile(os.path.join(WIKI, v, 'deepwiki', '_structure.txt'))]
            hits = [(k, v) for k, v in pairs if v in txt]
            if not hits: hits = pairs
            if len(hits) == 1:
                k, v = hits[0]
                st, det = cd.check(os.path.join(WIKI, v, 'deepwiki', '_structure.txt'), rngs)
                put(s, st, m.group(0), f'{k}/_structure.txt', rngs, [det]); continue
            put(s, 'AMBIG' if len(hits) > 1 else 'MISSING', m.group(0), '?', rngs,
                why=f'_structure.txt 多仓候选 {[k for k, _ in hits][:5]}' if len(hits) > 1 else '_structure.txt 未定位')
            continue
        cid = cell_of(s)
        repo = None; full_try = full; expl = False
        # ── L1V4 缺口 2：裸仓名前缀（「仓名 路径」/「仓名 目录词 文件名」）＝显式归属 ──
        tail = txt[max(0, s - 64):s]
        if txt[s - 1:s] == '`':          # L3B6：锚写在反引号里时，锚前词在开反引号之前，取词前先去掉这一个字符
            tail = tail[:-1]
        w1 = w2 = None
        mwb = re.search(r'([A-Za-z0-9_.\-]+)[ \t]+([A-Za-z0-9_.\-]+)[ \t]+$', tail)
        if mwb: w2, w1 = mwb.group(1), mwb.group(2)
        else:
            mw = re.search(r'([A-Za-z0-9_.\-]+)[ \t]+$', tail)
            if mw: w1 = mw.group(1)
        if w1:
            r1 = repo_of_word(w1)
            if r1:
                repo = r1; expl = True
            elif w2 and re.search(r'[.\-/]', w1):
                r2 = repo_of_word(w2)
                if r2: repo, full_try, expl = r2, w1 + '/' + full, True
        if repo is None and pre and pre.rstrip('/') in cd.roots:
            repo = pre.rstrip('/'); full_try = path; expl = True
        def try_rescue(tag):
            """basename-only 锚跨仓行界消歧；处理了返回 True（含 AMBIG/OOB 结论）"""
            nonlocal last_abs
            if '/' in full or not rngs: return False
            rr = rescue(os.path.basename(full), rngs)
            if not rr: return False
            if rr[0] == 'OK':
                r0, rel0, p0, nn0, cx0 = rr[1]
                gh = anchor_hint(s, '行界消歧')
                put(s, 'OK', m.group(0), f'{r0}/{rel0}（行界消歧）', rngs,
                    [f'nlines={nn0}; L{rngs[0][0]}| {cx0}'], tag + ('；' + gh if gh else ''))
                known[os.path.basename(p0)] = p0
                known_all.setdefault(os.path.basename(p0), set()).add(p0)
                last_abs = p0
                cell_repo[cid] = r0
                return True
            if rr[0] == 'AMBIG':
                put(s, 'AMBIG', m.group(0),
                    str([f'{r_}/{rel}' for r_, rel, _, _, _ in rr[1]]), rngs,
                    [f'{r_}/{rel}（{nn}行）L{rngs[0][0]}| {cx[:60]}' for r_, rel, _, nn, cx in rr[1]],
                    f'basename 多仓界内并列（另有 {len(rr[2])} 个界外候选未列）')
                last_abs = None
                return True
            put(s, 'OOB', m.group(0), str([f'{r_}/{rel}' for r_, rel, _, _, _ in rr[2]]), rngs,
                [f'{r_}/{rel}（{nn}行）' for r_, rel, _, nn, _ in rr[2]],
                'basename 跨仓候选全部界外')
            last_abs = None
            return True
        # 仓解析链：显式前缀（裸仓名/斜杠）> 已引入 basename > 括号旁证 > 单元格续引 > 缺省仓
        # > 单元格仓名词标签（最弱，如「dsh「…」（path）」散文标签形，L1V4）
        cand = None
        prose_repo = False
        repo_src = None                                   # L3B5 补丁 G：非显式归属来源（单元格续引/缺省仓）
        if repo is None:
            bn = os.path.basename(full)
            if '/' not in full and bn in known:
                cand = known[bn]
            else:
                rh = paren_hint(s, m.end())
                if rh:
                    repo = rh; expl = True; cell_repo[cid] = repo
                elif cid in cell_repo:
                    repo = cell_repo[cid]; repo_src = '单元格续引'
                elif default_repo:
                    repo = default_repo; repo_src = '缺省仓'
                elif cid >= 0:
                    for wtxt in re.findall(r'(?<![\w\-])[A-Za-z0-9_.\-]+(?![\w\-])',
                                           txt[cspans[cid][0]:s]):
                        r = repo_of_word(wtxt)
                        if r: repo, prose_repo = r, True   # 锚前最后一个可解析仓名词
        if cand is not None:
            abs_p = cand
            repo_used = next((r for r, p in cd.roots.items() if abs_p.startswith(p + os.sep)), None)
            st, det = cd.check(abs_p, rngs)
            gh = anchor_hint(s, '短名续引') if (not expl and st == 'OK') else ''
            dup_n = len(known_all.get(os.path.basename(abs_p), ()))   # L3B8 c
            if dup_n >= 2:
                gh = (gh + '；' if gh else '') + f'同名文件有 {dup_n} 个，按最近一次归位'
            put(s, st, m.group(0), f'{repo_used}/{os.path.relpath(abs_p, cd.roots[repo_used])}（短名续引）'
                if repo_used else abs_p, rngs, [det], gh, warn=dup_n >= 2)
            last_abs = abs_p; continue
        if repo is not None:
            f = cd.find(repo, full_try)
            cell_fb = False                            # L3B8 e：单元格续引未命中 → 回落缺省仓
            if not f and repo_src == '单元格续引' and default_repo and default_repo != repo:
                f2 = cd.find(default_repo, full_try)
                if isinstance(f2, str):
                    repo, f, cell_fb = default_repo, f2, True
            if isinstance(f, tuple):
                if try_rescue('仓内多候选→跨仓行界消歧'): continue
                put(s, 'AMBIG', m.group(0), str([os.path.relpath(x, cd.roots[repo]) for x in f[1]]),
                    rngs, why=f'仓内后缀多候选'); last_abs = None; continue
            if f:
                st, det = cd.check(f, rngs)
                if st == 'OOB' and try_rescue('仓内文件行界不符→跨仓行界消歧'): continue
                tgt = f'{repo}/{os.path.relpath(f, cd.roots[repo])}'
                if prose_repo: tgt += '（单元格仓名词缺省）'
                if cell_fb: tgt += '（单元格续引未命中→缺省仓）'   # L3B8 e：落点注明回落
                gh = ''
                if not expl and st == 'OK':
                    gh = anchor_hint(s, '正文仓名词' if prose_repo else repo_src)
                put(s, st, m.group(0), tgt, rngs, [det], gh)
                known[os.path.basename(f)] = f
                known_all.setdefault(os.path.basename(f), set()).add(f)
                last_abs = f
                if expl: cell_repo[cid] = repo
                continue
            if try_rescue('仓内未定位→跨仓 basename 行界消歧'): continue
            if path.endswith('.md'):   # 未解析 .md → 疑似 DeepWiki 页锚，留给 wiki 家族
                put(s, 'SKIP', m.group(0), '?', rngs, why='code 侧未定位（.md 疑似 DeepWiki 页锚，归 wiki 家族）', free=True)
            else:
                put(s, 'MISSING', m.group(0), '?', rngs, why=f'路径未定位（ctx 仓={repo}）')
            last_abs = None; continue
        # 无显式归属/缺省仓：多仓唯一探测
        uniq = {}
        for r in cd.roots:
            f = cd.find(r, full_try)
            if isinstance(f, str): uniq[r] = f
        if len(uniq) == 1:
            repo, abs_p = next(iter(uniq.items()))
            st, det = cd.check(abs_p, rngs)
            if st == 'OOB' and try_rescue('多仓唯一命中但行界不符→跨仓行界消歧'): continue
            gh = anchor_hint(s, '多仓唯一命中') if st == 'OK' else ''
            put(s, st, m.group(0), f'{repo}/{os.path.relpath(abs_p, cd.roots[repo])}', rngs, [det], gh)
            known[os.path.basename(abs_p)] = abs_p
            known_all.setdefault(os.path.basename(abs_p), set()).add(abs_p)
            last_abs = abs_p; continue
        if len(uniq) > 1:
            if try_rescue('多仓同名→跨仓行界消歧'): continue
            put(s, 'AMBIG', m.group(0), str(list(uniq)), rngs, why='多仓同名路径')
        else:
            if try_rescue('无仓可归→跨仓 basename 行界消歧'): continue
            if path.endswith('.md'):   # L1V4 缺口 4：.md 无仓可归 → 让位 wiki 家族（DeepWiki 页文件锚）
                put(s, 'SKIP', m.group(0), '?', rngs, why='code 侧未定位（.md 疑似 DeepWiki 页锚，归 wiki 家族）', free=True)
            else:
                put(s, 'SKIP', m.group(0), '?', rngs, why='无仓可归（无显式前缀/缺省仓/唯一命中）')
        last_abs = None
    return hint_n[0]                                  # L3B5 补丁 G：锚前词提示数（main 打 ? 行用）

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('card', nargs='?', default=None,
                    help='待扫卡路径；给了 --add-repo/--list-repos 可省（只做那件事）')
    ap.add_argument('--families', default='books,code,wiki')
    ap.add_argument('--add-repo', action='append', default=None, metavar='别名=/绝对路径',
                    help='登记一个仓根到登记文件（可重复多个）；与 card 同给时先登记再扫')
    ap.add_argument('--list-repos', action='store_true', help='列出全部仓根（别名/路径/存在性/来源）')
    ap.add_argument('--roots-tsv', default=ROOTS_TSV, help='仓根登记文件（默认 tools/code_roots.tsv）')
    ap.add_argument('--force', action='store_true', help='--add-repo 同别名换路径时允许改写该行')
    args = ap.parse_args()
    if not args.card and not args.add_repo and not args.list_repos:
        ap.error('必须给 card，或用 --add-repo／--list-repos')
    if args.add_repo:
        rc = cmd_add_repo(args.add_repo, args.roots_tsv, args.force)
        if rc:
            sys.exit(rc)
        if not args.card and not args.list_repos:
            return
    if args.list_repos:
        cmd_list_repos(args.roots_tsv)
        if not args.card:
            return
    fams = [f.strip() for f in args.families.split(',') if f.strip()]
    txt = open(args.card, encoding='utf-8').read()
    fam_out = {}
    if 'wiki' in fams: fam_out['wiki'] = Wiki()
    if 'books' in fams: fam_out['books'] = Books()
    if 'code' in fams: fam_out['code'] = Code(args.roots_tsv)
    results = []
    blocked = []
    code_hints = 0
    if 'books' in fams:
        scan_books(txt, args.card, fam_out, results)
        blocked = [(r['pos'], r['pos'] + len(r['raw'])) for r in results if r['fam'] == 'books']
    if 'code' in fams:
        code_hints = scan_code(txt, args.card, fam_out, results, blocked)
        blocked += [(r['pos'], r['pos'] + len(r['raw']))
                    for r in results if r['fam'] == 'code' and not r.get('free')]
    if 'wiki' in fams:
        scan_wiki(txt, fam_out, results, blocked)
        # code 的 free-SKIP 若已被 wiki 解析接手，则去重（同锚只留 wiki 侧结论）
        wspans = [(r['pos'], r['pos'] + len(r['raw'])) for r in results if r['fam'] == 'wiki']
        results = [r for r in results
                   if not (r['fam'] == 'code' and r.get('free')
                           and any(a <= r['pos'] < b for a, b in wspans))]
    results.sort(key=lambda r: r['pos'])
    # 回执自引：文末「## 回执」节里自引的锚只标注不并入正文口径
    receipt_ln = None
    for m in re.finditer(r'(?m)^#{1,3}\s*回执', txt):
        receipt_ln = ln_of(txt, m.start())
        break
    cnt = {k: 0 for k in ('TOT', 'OK', 'CONT', 'OOB', 'MISSING', 'AMBIG', 'SKIP', 'RECEIPT')}
    uniq = set()
    lines = []
    for r in results:
        st = r['status'].replace('BARE-OK', 'OK')
        ln = ln_of(txt, r['pos'])
        in_receipt = receipt_ln is not None and ln >= receipt_ln
        if in_receipt:
            cnt['RECEIPT'] += 1
            continue                      # 正文口径：回执自引不计入 TOT，仅记数
        cnt['TOT'] += 1
        cnt[st] = cnt.get(st, 0) + 1
        uniq.add((r['fam'], r['tgt'], tuple(r['rngs'])))
        head = f"[card L{ln}] {st:>7} [{r['fam']}] {r['raw']}  ->  {r['tgt']}"
        if r['rngs']: head += f'  ranges={r["rngs"]}'
        if r['nn']: head += f'  (nlines={r["nn"]})'
        lines.append(head)
        for c in r['ctx']: lines.append(f'         {c}')
        if r['why']: lines.append(f'         # {r["why"]}')
    for r in results:                     # 回执自引附于文件尾，备查
        ln = ln_of(txt, r['pos'])
        if receipt_ln is not None and ln >= receipt_ln:
            lines.append(f"[card L{ln}] （回执自引，不计入） [{r['fam']}] {r['raw']}  ->  {r['tgt']}")
    out_path = args.card + '.anchors.txt'
    with open(out_path, 'w', encoding='utf-8') as fo:
        fo.write('\n'.join(lines) + '\n')
    summary = ' '.join(f'{k}={v}' for k, v in cnt.items()) + f' UNIQ={len(uniq)}'
    print(f'== verify_L1: {os.path.basename(args.card)} families={",".join(fams)}')
    print(summary)
    print('anchors ->', out_path)
    if code_hints:                                    # L3B5 补丁 G：提示数为 0 时不加这行
        print('  ? 锚前词提示 %d 处（OK 但锚前词不是已登记仓：疑似未登记仓，见 .anchors.txt 的 # 行）'
              % code_hints)
    for r in results:
        ln = ln_of(txt, r['pos'])
        if (r['status'] not in ('OK', 'BARE-OK') or r.get('warn')) \
                and not (receipt_ln is not None and ln >= receipt_ln):
            print(f"  ! {r['status']} [{r['fam']}] {r['raw']}  -> {r['tgt']}  {r['why']}")

if __name__ == '__main__':
    main()
