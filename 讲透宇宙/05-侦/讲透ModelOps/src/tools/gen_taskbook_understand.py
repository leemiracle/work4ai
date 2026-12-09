#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_taskbook_understand.py — understand 批分析任务书生成器（model-ops D 阶段 L 档用；2026-12-10）。

批次表、分工表、应建符号数都可机算（来自 batches.json / import-map.json /
pipeline-bin 的 py_symbol_coverage.py），只有「仓库事实」由主会话经 --facts 附上。
§3–§5／§7 的通用文本存放在同目录 taskbook_sections_generic.md（<!--GEN:SECTION6-->
为 §6 插入点），生成器读它拼装。

用法：
  gen_taskbook_understand.py --repo <仓真身绝对路径> --slug <owner/name> --tier L \
      [--facts <仓库事实 md>] [--head <短哈希>] [--via-symlink <软链路径>] \
      [--python </path/to/python>] --out <输出路径>

  --head 不传就自己 `git -C <repo> rev-parse --short HEAD` 现取（只读）。
  --python 是跑量具的解释器（默认 /home/lwz/miniforge3/bin/python）。

输出确定性：同输入同输出；唯一例外是文末「生成时间」单独一行。
生成后自检：批表数据行数＝批数、批号 1..N 各出现一次；通过则打印
`TASKBOOK ok batches=N workers=K`；§6 断言失败（批号不在恰好一个工人的批序里）
打印冲突批号并退出码 1。开工前自检：batches.json 里任一文件路径以
`.understand-anything` 开头（含改名成 `.understand-anything.stale-*` 的旧产物——
scanner 会吞自己的旧批产物成垃圾批）⇒ 打印 `TASKBOOK FAIL stale-graph-files=<n>`
并退出码 1，不生成任务书、不跑量具。Python 3.8 兼容、仅标准库。
"""
import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(TOOLS_DIR, 'taskbook_sections_generic.md')
COVERAGE = '~/ai/pipeline-bin/understand/py_symbol_coverage.py'
ADDENDUM = '/usr-data/data2/aiplus/model-ops/TASKBOOK-D-GATE-ADDENDUM.md'
ANALYZER_SPEC = '/home/lwz/.understand-anything-plugin/agents/file-analyzer.md'
DISPATCH_TEMPLATE = '~/ai/pipeline-bin/understand/DISPATCH-TEMPLATE.md'
DEFAULT_PY = '/home/lwz/miniforge3/bin/python'
SECTION6_MARK = '<!--GEN:SECTION6-->'

EXPECT_RE = re.compile(r'应建符号\s+(\d+)')


def read_text(path):
    with open(path, 'r', encoding='utf-8') as fh:
        return fh.read()


def load_batches(repo):
    """返回 [(batchIndex, [file path, ...]), ...]（按 batchIndex 升序）。"""
    data = json.loads(read_text(os.path.join(
        repo, '.understand-anything', 'intermediate', 'batches.json')))
    out = []
    for b in data.get('batches', []):
        out.append((int(b['batchIndex']), [f['path'] for f in b.get('files', [])]))
    out.sort(key=lambda x: x[0])
    return out


def load_import_map(repo):
    """返回 (总对数, 源文件数, {src: set(dst)})，(src,dst) 去重。"""
    data = json.loads(read_text(os.path.join(
        repo, '.understand-anything', 'intermediate', 'import-map.json')))
    imap = data.get('importMap', {})
    per_src = {}
    for src, targets in imap.items():
        per_src[src] = set(targets if isinstance(targets, list) else [targets])
    pairs = sum(len(v) for v in per_src.values())
    return pairs, len(per_src), per_src


def batch_pair_counts(batches, per_src):
    """每批的 importMap 对数（源文件在本批的去重 (src,dst) 对）。"""
    out = {}
    for idx, paths in batches:
        s = set(paths)
        n = 0
        for p in paths:
            n += len(per_src.get(p, ()))
        out[idx] = n
    return out


def short_head(repo):
    try:
        r = subprocess.run(['git', '-C', repo, 'rev-parse', '--short', 'HEAD'],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return 'nogit'


def make_expect_fn(python_bin):
    """真实量具：subprocess 调 py_symbol_coverage.py --expect N，解析「应建符号」行。"""
    def expect(repo, n):
        cmd = [python_bin, '-W', 'ignore', '-B', COVERAGE, repo, '--expect', str(n)]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        except Exception as e:
            raise SystemExit('!! 量具执行失败 %s: %s' % (' '.join(cmd), e))
        m = EXPECT_RE.search(r.stdout or '')
        if not m:
            raise SystemExit('!! 量具输出里找不到「应建符号」行（exit=%s）：%s'
                             % (r.returncode, (r.stdout or '')[-500:]))
        return int(m.group(1))
    return expect


def worker_prefix(repo_name):
    """仓名 → 工人前缀：按 -/_/驼峰切词取首字母；不足 2 字符则整词大写。"""
    words = re.findall(r'[A-Za-z0-9]+', repo_name)
    parts = []
    for w in words:
        parts.extend(re.findall(r'[A-Z][a-z0-9]*|[a-z0-9]+', w))
    if not parts:
        return 'UG'
    initials = ''.join(p[0].upper() for p in parts)
    if len(initials) >= 2:
        return initials
    return parts[0].upper()


def plan_workers(batches, pair_counts):
    """按 importMap 对数降序轮转分批；返回 [(代号, [批号…]), …]（代号 A 起）。"""
    n = len(batches)
    workers_n = min(6, max(1, int(math.ceil(n / 8.0))))
    order = sorted([idx for idx, _ in batches],
                   key=lambda i: (-pair_counts.get(i, 0), i))
    buckets = [[] for _ in range(workers_n)]
    for k, idx in enumerate(order):
        buckets[k % workers_n].append(idx)
    prefix = None  # 由调用方注入仓名
    return buckets, order


def check_partition(buckets, expected_n):
    """断言每个批号恰好出现在一个工人的批序里；返回冲突批号列表。"""
    seen = {}
    for bucket in buckets:
        for idx in bucket:
            seen[idx] = seen.get(idx, 0) + 1
    conflicts = [str(i) for i, c in sorted(seen.items()) if c != 1]
    missing = [str(i) for i in range(1, expected_n + 1) if i not in seen]
    if missing:
        conflicts.append('缺:' + ','.join(missing))
    return conflicts


def repr_files(paths):
    """代表文件：批内路径最短的 1–2 个；批里含 __init__.py 则标注。"""
    shortest = sorted(paths, key=lambda p: (len(p), p))[:2]
    cell = '、'.join('`%s`' % p for p in shortest)
    n_init = sum(1 for p in paths if os.path.basename(p) == '__init__.py')
    if n_init:
        cell += '（含 __init__.py ×%d）' % n_init
    return cell


def render(repo, slug, tier, head, facts_text, batches, pair_counts,
           expects, total_pairs, total_srcs, targets_outside, via_symlink):
    name = slug.split('/')[-1]
    prefix = worker_prefix(name)
    nbatches = len(batches)
    nfiles = sum(len(p) for _, p in batches)
    buckets, _ = plan_workers(batches, pair_counts)
    workers = [('%s-%s' % (prefix, chr(ord('A') + k)), b) for k, b in enumerate(buckets)]

    lines = []
    lines.append('# TASKBOOK-D-%s：%s understand 批分析任务书（model-ops D 阶段 %s 档）'
                 % (name, slug, tier))
    lines.append('')
    lines.append('> **质量闸追加（所有批分析工人都适用；与下文叠加生效）**：`%s`——'
                 '**每片落盘前必跑 summary_gate**（锚点表＋`GATE result=PASS`），三样缺一不收。'
                 % ADDENDUM)
    lines.append('')
    lines.append('> 仓真身 `%s`，HEAD `%s`（--head 现取）。批分析分 %d 个工人（§6），'
                 '**全舰队同一时刻只跑 2 个**，由主会话按槽位派发。`batches.json` 的 '
                 '`sizeLines` 是 `wc -l` 口径。importMap 只是底稿非真值（§0.3、§3.2）。'
                 % (repo, head, len(workers)))
    lines.append('')
    lines.append('## 0. 必读与输入')
    lines.append('')
    lines.append('1. 规范：`%s`（节点 / 边 schema、summary 写法、可选符号规则）。'
                 % ANALYZER_SPEC)
    sym_note = ''
    if via_symlink:
        sym_note = ('；model-ops 里的 `%s` 是指向真身的软链，**别用软链路径跑工具**'
                    % via_symlink)
    lines.append('2. 派发模板：`%s`，占位符填充：`{REPO}`＝`%s`（真身目录%s）；'
                 '`{N}`＝你分到的批号；`{SPECIAL}`＝本任务书 §3。'
                 % (DISPATCH_TEMPLATE, repo, sym_note))
    if targets_outside:
        tgt_note = ('；有 %d 个目标不在 `batches.json` 文件集里（外部库／已裁剪，'
                    '建边时跳过）' % targets_outside)
    else:
        tgt_note = '；目标全在图内'
    lines.append('3. 输入：`%s/.understand-anything/intermediate/batches.json`'
                 '（%d 批 %d 文件，`batches[].files[].path` 是相对仓根的路径，'
                 '**不要猜路径，从这里取**）；`%s/.understand-anything/intermediate/'
                 'import-map.json`（`importMap` 字典：%d 对 / %d 个源%s；'
                 '**扫描器漏函数体内延迟导入与 `importlib` 动态导入，还会把 '
                 '`from pkg import 子模块` 解析成包 `__init__`——只能当底稿**）。'
                 % (repo, nbatches, nfiles, repo, total_pairs, total_srcs, tgt_note))
    lines.append('4. 产物：`%s/.understand-anything/intermediate/batch-N.json` 或 '
                 '`batch-N-part-K.json`（**文件名只能是这两种，别带 slug**——merge 脚本的'
                 '正则会丢弃 `batch-N-slug.json`）。临时文件一律放 `intermediate/` 下并以 '
                 '`_UG-<你的代号>_` 开头；**不要写 /tmp**（会被清空）。' % repo)
    lines.append('5. **一切解析仓内源码的 Python 工具都用 miniforge**：`%s -W ignore`'
                 '（3.12）——系统 `python3` 是 3.8，仓内常含 3.10+ 语法，3.8 会静默跳过'
                 '文件而少报。`verify_batches.py` / `imports_truth.py` 两个验收脚本用系统 '
                 '`python3` 跑即可（它们不解析仓内源码版本）。' % DEFAULT_PY)
    lines.append('')
    if facts_text is not None:
        lines.append('## 1. 主会话已核的仓库事实；与源码冲突以源码为准并写进回执')
        lines.append('')
        lines.append(facts_text.rstrip('\n'))
    else:
        lines.append('## 1. 仓库事实')
        lines.append('')
        lines.append('本仓未附事实节，写摘要前先读源码。')
    lines.append('')
    lines.append('## 2. 批次表（%d 批；imports＝importMap 对数，非真值；'
                 '`--expect N`＝应建符号数）' % nbatches)
    lines.append('')
    lines.append('|批|文件数|importMap 对数（源在本批）|--expect 应建符号|代表文件（最短 1–2 个）|')
    lines.append('|---|---|---|---|---|')
    for idx, paths in batches:
        lines.append('| %d | %d | %d | %d | %s |'
                     % (idx, len(paths), pair_counts.get(idx, 0),
                        expects.get(idx, 0), repr_files(paths)))
    lines.append('')

    template = read_text(TEMPLATE)
    if SECTION6_MARK not in template:
        raise SystemExit('!! 模板缺 %s 插入点：%s' % (SECTION6_MARK, TEMPLATE))

    section6 = []
    section6.append('## 6. 分工（%d 个工人，主会话每次只放 2 个上机；'
                    '批数÷8 向上取整、上限 6；按 importMap 对数降序轮转分批，'
                    '枢纽批先分；括号内为该批 importMap 对数）' % len(workers))
    section6.append('')
    maxpairs = {}
    for code, bucket in workers:
        maxpairs[code] = max([pair_counts.get(i, 0) for i in bucket]) if bucket else 0
        seq = ' → '.join(str(i) for i in sorted(
            bucket, key=lambda i: (-pair_counts.get(i, 0), i)))
        detail = ' / '.join(str(pair_counts.get(i, 0))
                            for i in sorted(bucket, key=lambda i: (-pair_counts.get(i, 0), i)))
        if not bucket:
            section6.append('- **%s**：（无批次）' % code)
        else:
            section6.append('- **%s**：批 %s（对数 %s）' % (code, seq, detail))
    section6.append('')
    dispatch = ' → '.join(c for c, _ in sorted(
        workers, key=lambda cw: (-maxpairs[cw[0]], cw[0])))
    section6.append('派发顺序：%s（工人按其最大批对数降序）。断言：每个批号恰好出现在'
                    '一个工人的批序里（生成器已验证）。' % dispatch)
    section6.append('')

    body = template.replace(SECTION6_MARK, '\n'.join(section6).rstrip('\n'))
    lines.append(body.rstrip('\n'))
    lines.append('')
    lines.append('生成时间：%s（本行随生成时刻变化；其余内容同输入同输出）'
                 % datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    lines.append('')
    return '\n'.join(lines), workers


def self_check(text, batches, workers):
    """批表数据行数＝批数、批号 1..N 各出现一次、§6 划分无冲突。"""
    rows = [ln for ln in text.split('\n') if ln.startswith('| ')]
    problems = []
    batch_cells = []
    for ln in rows:
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if cells and re.fullmatch(r'\d+', cells[0]):
            batch_cells.append(int(cells[0]))
    if len(batch_cells) != len(batches):
        problems.append('批表数据行 %d ≠ 批数 %d' % (len(batch_cells), len(batches)))
    want = [idx for idx, _ in batches]
    if sorted(batch_cells) != sorted(want):
        problems.append('批表批号不全：得到 %s 期望 %s' % (sorted(batch_cells), sorted(want)))
    buckets = [b for _, b in workers]
    conflicts = check_partition(buckets, max(want) if want else 0)
    if conflicts:
        problems.append('§6 分工冲突批号：%s' % ','.join(conflicts))
    return problems


def main(argv=None, expect_fn=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = {}
    i = 0
    positional = []
    while i < len(argv):
        a = argv[i]
        if a in ('--repo', '--slug', '--tier', '--facts', '--out', '--head',
                 '--via-symlink', '--python'):
            if i + 1 >= len(argv):
                print('!! %s 缺参数' % a)
                return 2
            opts[a] = argv[i + 1]
            i += 2
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        else:
            positional.append(a)
            i += 1
    for req in ('--repo', '--slug', '--out'):
        if req not in opts:
            print('!! 缺必选参数 %s\n%s' % (req, __doc__))
            return 2
    repo = os.path.abspath(opts['--repo'])
    slug = opts['--slug']
    tier = opts.get('--tier', 'L')
    out = opts['--out']

    batches = load_batches(repo)
    if not batches:
        print('!! batches.json 里没有批次：%s' % repo)
        return 1
    stale = sum(1 for _, paths in batches for p in paths
                if p.startswith('.understand-anything'))
    if stale:
        print('TASKBOOK FAIL stale-graph-files=%d' % stale)
        return 1
    total_pairs, total_srcs, per_src = load_import_map(repo)
    all_files = set()
    for _, paths in batches:
        all_files.update(paths)
    targets_outside = 0
    for src, dsts in per_src.items():
        targets_outside += sum(1 for d in dsts if d not in all_files)
    pair_counts = batch_pair_counts(batches, per_src)

    if expect_fn is None:
        expect_fn = make_expect_fn(opts.get('--python', DEFAULT_PY))
    expects = {}
    for idx, _ in batches:
        expects[idx] = expect_fn(repo, idx)

    facts_text = None
    if '--facts' in opts:
        facts_text = read_text(opts['--facts'])
    head = opts.get('--head') or short_head(repo)

    text, workers = render(repo, slug, tier, head, facts_text, batches,
                           pair_counts, expects, total_pairs, total_srcs,
                           targets_outside, opts.get('--via-symlink'))
    problems = self_check(text, batches, workers)
    if problems:
        for p in problems:
            print('!! %s' % p)
        return 1
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(text)
    print('TASKBOOK ok batches=%d workers=%d' % (len(batches), len(workers)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
