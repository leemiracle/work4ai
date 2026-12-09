#!/usr/bin/env python3
"""fix_f3.py — 阶段 F3 许可列口径修正（TASKBOOK-F3.md §1.2）。

- 背景：resolve.py meta_of() 曾把 GitHub API 的 license.spdx_id=NOASSERTION 折叠成
  'none'（仓内有许可文件但未归类 ≠ 无许可），与 SEARCH_TOP 路径 / supplement_f.py 两套口径。
- 目标：resolved-final.tsv 中 19 个 slug（含 3 组重复条目，共 22 行）且 license=='none' 的行，
  第 8 列（下标 7）'none' → 'NOASSERTION'；其余 15 列逐字节不动，非目标行逐字节不动。
- 按行读原始文本、'\\t' 切分、只改下标 7 再拼回（不用 DictReader，避免重写引号）。
- 断言：命中恰 22 行、去重后恰 19 个 slug；对不上即停，不为对数硬改。
- 幂等：已全部为 NOASSERTION 时报 [idempotent]、0 行变更。
- 原子写（.tmp + os.replace）；写后断言数据行 323、每行 16 字段、与 link-report.tsv 数据行数相等。
- 默认 dry-run，--apply 落盘。只写 resolved-final.tsv（link-report.tsv 仅读行数）。

用法: python3 tools/fix_f3.py [--apply]
"""
import os
import sys

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(M, 'resolved-final.tsv')
LNK = os.path.join(M, 'link-report.tsv')
APPLY = '--apply' in sys.argv

RES_COLS = 16
EXPECT_ROWS = 323
EXPECT_HITS = 22
EXPECT_SLUGS = 19

# 比较时 strip+lower；表内大小写以表为准
SLUGS = {
    'nvidia/tensorrt-llm', 'nvidia/megatron-lm', 'berriai/litellm',
    'langfuse/langfuse', 'pytorch/pytorch', 'pytorch/ao',
    'facebookresearch/xformers', 'automl/smac3', 'hyperopt/hyperopt',
    'tensorly/tensorly', 'git-lfs/git-lfs', 'robustbench/robustbench',
    'nvidia-nemo/guardrails', 'arize-ai/phoenix', 'treeverse/lakefs',
    'seldonio/alibi', 'deepchecks/deepchecks', 'nvlabs/stylegan2',
    'meta-llama/purplellama',
}


def die(msg):
    print(f'[FAIL] {msg}')
    sys.exit(1)


def read_lines(path):
    with open(path, newline='') as f:
        text = f.read()
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return lines


def main():
    lines = read_lines(RES)
    if len(lines) - 1 != EXPECT_ROWS:
        die(f'resolved-final.tsv 数据行 {len(lines) - 1} != {EXPECT_ROWS}')
    header = lines[0].split('\t')
    if len(header) != RES_COLS:
        die(f'表头列数 {len(header)} != {RES_COLS}')

    hits = []        # (行号, slug)
    already = []     # 目标 slug 且已是 NOASSERTION 的行
    for i, ln in enumerate(lines[1:], start=2):
        fields = ln.split('\t')
        if len(fields) != RES_COLS:
            die(f'L{i} 列数 {len(fields)} != {RES_COLS}')
        slug = fields[5]
        lic = fields[7]
        if slug.strip().lower() in SLUGS:
            if lic == 'none':
                hits.append((i, slug))
            elif lic == 'NOASSERTION':
                already.append((i, slug))
    uniq = {s.strip().lower() for _, s in hits}

    # 已修完的幂等态：19 个 slug 的 22 行全是 NOASSERTION
    if not hits and len(already) == EXPECT_HITS:
        if len({s.strip().lower() for _, s in already}) == EXPECT_SLUGS:
            print(f'[idempotent] {EXPECT_SLUGS} 个 slug / {EXPECT_HITS} 行已全部为 NOASSERTION，0 行变更')
            return
        die(f'[idempotent 检查失败] NOASSERTION 行 {len(already)} 但 slug 去重 '
            f'{len({s.strip().lower() for _, s in already})} != {EXPECT_SLUGS}')
    # 未修完态：必须恰 22 行 / 19 slug（已修一部分 = 状态不干净，停下人工看）
    if len(hits) != EXPECT_HITS:
        die(f'命中 none 行 {len(hits)} != {EXPECT_HITS}（另有目标 slug 已为 NOASSERTION 的行 {len(already)}）'
            f'——不为对数硬改，先查原因')
    if len(uniq) != EXPECT_SLUGS:
        die(f'命中 slug 去重 {len(uniq)} != {EXPECT_SLUGS}')
    if already:
        die(f'目标 slug 中已有 {len(already)} 行为 NOASSERTION（预期 0，混合态需人工核对）')

    # 只改下标 7，逐字节保留其余
    new_lines = [lines[0]]
    hit_set = {i for i, _ in hits}
    for i, ln in enumerate(lines[1:], start=2):
        if i in hit_set:
            fields = ln.split('\t')
            assert fields[7] == 'none'
            fields[7] = 'NOASSERTION'
            ln = '\t'.join(fields)
        new_lines.append(ln)

    # 写后断言（落盘前先验内存态；行数/列数/字段卫生）
    assert len(new_lines) - 1 == EXPECT_ROWS
    for ln in new_lines:
        fields = ln.split('\t')
        assert len(fields) == RES_COLS
        for v in fields:
            assert '\t' not in v and '\n' not in v and '\r' not in v

    if not APPLY:
        for i, s in hits:
            print(f'[will-change] L{i}  slug={s}  license: none -> NOASSERTION')
        print(f'[dry-run] 将改 {len(hits)} 行 / {len(uniq)} 个 slug；数据行保持 {EXPECT_ROWS}。加 --apply 落盘。')
        return

    tmp = RES + '.tmp'
    with open(tmp, 'w', newline='') as f:
        f.write('\n'.join(new_lines) + '\n')
    os.replace(tmp, RES)

    # 落盘后复核：行数/列数/license 分布 + 与 link-report 数据行数相等
    back = read_lines(RES)
    if len(back) - 1 != EXPECT_ROWS:
        die(f'落盘后数据行 {len(back) - 1} != {EXPECT_ROWS}')
    n_na = sum(1 for ln in back[1:] if ln.split('\t')[7] == 'NOASSERTION')
    for ln in back:
        if len(ln.split('\t')) != RES_COLS:
            die('落盘后存在非 16 列行')
    lnk = read_lines(LNK)
    if len(lnk) - 1 != len(back) - 1:
        die(f'与 link-report.tsv 数据行数不相等: {len(back) - 1} vs {len(lnk) - 1}')
    print(f'[apply] 改 {len(hits)} 行 / {len(uniq)} 个 slug: none -> NOASSERTION')
    print(f'[ok] 原子落盘；数据行 {len(back) - 1}，license=NOASSERTION 共 {n_na} 行，'
          f'link-report 数据行 {len(lnk) - 1}（相等）')


if __name__ == '__main__':
    main()
