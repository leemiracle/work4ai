#!/usr/bin/env python3
"""fix_f2.py — 阶段 F2 验收修正（TASKBOOK-F2.md §1.1-1.3；§1.4/1.5 是 w4_readme.py /
finalize_catalog.py 的手工源码编辑，不在本脚本内）。

- §1.1 Magpie 两行并一行：新增行(key=magpie-gateway)内容并回旧行(key=magpie,slug 空)，
      两表同一行号同步改写、同步删新增行；旧行 family/subfamily 保持 E/gw
- §1.2 link-report.tsv PyRIT 行补 status=VERIFIED/path/note（resolved 行不动）
- §1.3 resolved-final.tsv MUSE 行 note 末尾追加 fork 母仓说明（其余列不动）
- 定位断言恰好 1 行；改前断言旧值；幂等（已为新值则 [idempotent] 跳过）
- 原子写（.tmp + os.replace）；写后断言两表数据行数相等、每行 16/7 列、字段无 tab/换行
- 默认 dry-run，--apply 落盘

用法: python3 tools/fix_f2.py [--apply]
"""
import os
import sys

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(M, 'resolved-final.tsv')
LNK = os.path.join(M, 'link-report.tsv')
APPLY = '--apply' in sys.argv

RES_COLS = 16
LNK_COLS = 7

MAGPIE_NOTE = ('card_supplement: 同名异物甄别收口——合成数据 Magpie=magpie-align/magpie（ICLR 2025）；'
               '"调度台"Magpie 主仓= yetone/magpie（06 卡 §6.1 + 审收 2026-11-28：GitHub API 200 + ls-remote 双证）；'
               'A 阶段"主仓 slug 待定"作废；F 批曾以新增行入表，F2 并回本行')
PYRIT_PATH = os.path.join(M, 'repos', 'microsoft', 'PyRIT')
PYRIT_NOTE = 'card_supplement; clone'
MUSE_APPEND = ('；fork 关系：本仓是 jaechan-repo/muse_bench 的 fork（API parent/source；'
               '论文 2407.06460 第一作者 Jaechan Lee），open-unlearning links.md:87 指向的是本 fork')


def die(msg):
    print(f'[FAIL] {msg}')
    sys.exit(1)


def read_rows(path, ncols):
    with open(path, newline='') as f:
        lines = f.read().split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    header = lines[0].split('\t')
    rows = []
    for ln in lines[1:]:
        fields = ln.split('\t')
        if len(fields) != ncols:
            die(f'{os.path.basename(path)} 存在 {ncols} 列之外的行({len(fields)} 列): {fields[:3]}')
        rows.append(fields)
    return header, rows


def write_rows(path, header, rows, ncols):
    for r in rows:
        assert len(r) == ncols
        for v in r:
            assert '\t' not in v and '\n' not in v and '\r' not in v, f'字段混入 tab/换行: {v!r}'
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    os.replace(tmp, path)


def main():
    rh, rrows = read_rows(RES, RES_COLS)
    lh, lrows = read_rows(LNK, LNK_COLS)
    if len(rrows) != len(lrows):
        die(f'两表行数不相等 resolved={len(rrows)} link={len(lrows)}')
    print(f'[load] resolved={len(rrows)} 行 link={len(lrows)} 行')

    changes = []   # (描述) 已发生的改动
    pending = []   # (描述) dry-run 将发生的改动

    def plan(desc, changed_now):
        if APPLY:
            changes.append(desc)
        else:
            pending.append(desc)

    # ================= §1.1 Magpie 两行并一行 =================
    old_hits = [i for i, r in enumerate(rrows) if r[4] == 'magpie' and r[5] == '']
    new_hits = [i for i, r in enumerate(rrows) if r[4] == 'magpie-gateway']
    if len(old_hits) == 1 and len(new_hits) == 1:
        oi, ni = old_hits[0], new_hits[0]
        old, new = rrows[oi], rrows[ni]
        # 断言
        if new[5] != 'yetone/magpie':
            die(f'magpie-gateway 行 slug 异常: {new[5]!r}')
        if lrows[oi][0] != old[2] or lrows[ni][0] != new[2]:
            die(f'两表 Magpie 行号不同步: L{oi+2}/{ni+2}')
        if old[0] != 'E' or old[1] != 'gw':
            die(f'旧行 family/subfamily 异常: {old[0]}/{old[1]}')
        if old[14] != '' or new[14] != '':
            die(f'Magpie hf_id 应保持空: {old[14]!r}/{new[14]!r}')
        # 合并（旧行对象上改，保 E/gw）
        merged = list(old)
        merged[2] = new[2]                       # name
        merged[4] = 'magpie-gateway'             # key
        for j in (5, 6, 7, 8, 9, 10, 11):        # slug..desc
            merged[j] = new[j]
        merged[12] = 'CARD_SUPPLEMENT'
        merged[13] = 'high'
        merged[15] = MAGPIE_NOTE
        rrows[oi] = merged
        lrows[oi] = list(lrows[ni])              # link 旧行整行 ← 新增行整行
        del rrows[ni]
        del lrows[ni]
        plan(f'Magpie 并行：L{oi+2} 旧行(key=magpie,slug 空,method=NONE,confidence=review) ← '
             f'L{ni+2} 新增行内容(key=magpie-gateway,slug=yetone/magpie,method=CARD_SUPPLEMENT,confidence=high，'
             f'name=Magpie（AI 套餐调度台）)，note 整段替换为 F2 收口版；两表删除 L{ni+2}；旧行保持 E/gw',
             True)
    elif not old_hits and len(new_hits) == 1:
        r = rrows[new_hits[0]]
        if r[5] == 'yetone/magpie' and r[15] == MAGPIE_NOTE and r[0] == 'E' and r[1] == 'gw':
            print('[idempotent] Magpie 已并回单行（key=magpie-gateway, slug=yetone/magpie），跳过')
        else:
            die(f'magpie-gateway 单行但内容非合并态: slug={r[5]!r} note={r[15][:60]!r}...')
    else:
        die(f'Magpie 行定位异常: old(key=magpie,slug空)={len(old_hits)} 行, new(key=magpie-gateway)={len(new_hits)} 行')

    # ================= §1.2 PyRIT link 行 =================
    ph = [i for i, l in enumerate(lrows) if l[0] == 'PyRIT' and l[1] == 'microsoft/PyRIT']
    if len(ph) != 1:
        die(f'PyRIT link 行命中 {len(ph)} 行（要求恰好 1）')
    pi = ph[0]
    pl = lrows[pi]
    if rrows[pi][2] != 'PyRIT':
        die(f'PyRIT 两表行号不同步: resolved L{pi+2} name={rrows[pi][2]!r}')
    if pl[2] == 'VERIFIED' and pl[3] == PYRIT_PATH and pl[6] == PYRIT_NOTE:
        print('[idempotent] PyRIT link 行已是 VERIFIED+path+note，跳过')
    elif pl[2] == 'MISSING' and pl[3] == '':
        pl[2] = 'VERIFIED'
        pl[3] = PYRIT_PATH
        pl[6] = PYRIT_NOTE
        plan(f'PyRIT link 行(L{pi+2})：status MISSING→VERIFIED, path 空→{PYRIT_PATH}, '
             f'note card_supplement→{PYRIT_NOTE}；resolved 行不动', True)
    else:
        die(f'PyRIT link 行现值非预期旧态也非新态: status={pl[2]!r} path={pl[3]!r}')

    # ================= §1.3 MUSE note 追加 =================
    mh = [i for i, r in enumerate(rrows) if r[4] == 'muse' and r[5] == 'swj0419/muse_bench']
    if len(mh) != 1:
        die(f'MUSE 行命中 {len(mh)} 行（要求恰好 1）')
    mr = rrows[mh[0]]
    if not mr[15].startswith('card_supplement:'):
        die(f'MUSE note 开头异常: {mr[15][:40]!r}')
    if mr[15].endswith(MUSE_APPEND):
        print('[idempotent] MUSE note 已含 fork 母仓说明，跳过')
    else:
        before_len = len(mr[15])
        mr[15] = mr[15] + MUSE_APPEND
        plan(f'MUSE note(L{mh[0]+2})：末尾追加 fork 母仓说明（{before_len}→{len(mr[15])} 字符），'
             f'其余列不动', True)

    # ================= 终检 + 落盘 =================
    if len(rrows) != len(lrows):
        die(f'终检失败：两表行数不相等 {len(rrows)} vs {len(lrows)}')
    for r in rrows:
        if len(r) != RES_COLS:
            die(f'resolved 行列数 {len(r)} != {RES_COLS}')
    for l in lrows:
        if len(l) != LNK_COLS:
            die(f'link 行列数 {len(l)} != {LNK_COLS}')
    for rows in (rrows, lrows):
        for r in rows:
            for v in r:
                if '\t' in v or '\n' in v or '\r' in v:
                    die(f'字段混入 tab/换行: {v!r}')

    if APPLY:
        for d in changes:
            print(f'[apply] {d}')
        print(f'[summary] 改 {len(changes)} 处；两表现各 {len(rrows)} 数据行（+表头 {len(rrows)+1} 行）')
        write_rows(RES, rh, rrows, RES_COLS)
        write_rows(LNK, lh, lrows, LNK_COLS)
        print('[ok] 两表已原子落盘')
    else:
        for d in pending:
            print(f'[will-change] {d}')
        print(f'[dry-run] 将改 {len(pending)} 处；两表将各 {len(rrows)} 数据行。加 --apply 落盘。')


if __name__ == '__main__':
    main()
