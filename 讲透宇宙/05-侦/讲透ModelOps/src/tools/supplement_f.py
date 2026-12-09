#!/usr/bin/env python3
"""supplement_f.py — 阶段 F 补录：改判 3 行 + 新增 9 行（resolved-final.tsv + link-report.tsv 同步）。

- 定位行按 name+key（断言恰好 1 行；断言旧值符合预期再替换）
- 元数据一律从 _raw/f/api-*.json 现读，不手抄数字
- 两表同步改、同步追加；写后断言行数相等、每行 16/7 列、字段内无 tab/换行
- 原子写（.tmp + os.replace）；幂等（重复 --apply 时：改判行已是新值则跳过改写、新行按 key 去重）
- 默认 dry-run，--apply 落盘

用法: python3 tools/supplement_f.py [--apply]
"""
import json
import os
import sys

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(M, 'resolved-final.tsv')
LNK = os.path.join(M, 'link-report.tsv')
RAW = os.path.join(M, '_raw', 'f')
APPLY = '--apply' in sys.argv

RES_COLS = 16
LNK_COLS = 7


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


def api_meta(fname):
    """从 _raw/f/api-*.json 现读元数据。"""
    with open(os.path.join(RAW, fname)) as f:
        d = json.load(f)
    lic = (d.get('license') or {}).get('spdx_id') or 'none'
    return {
        'slug': d['full_name'],
        'stars': str(d.get('stargazers_count', '')),
        'license': lic,
        'pushed_at': (d.get('pushed_at') or '')[:10],
        'archived': '1' if d.get('archived') else '0',
        'fork': '1' if d.get('fork') else '0',
        'desc': d.get('description') or '',
    }


def backup_once(src, dstname):
    dst = os.path.join(RAW, dstname)
    if not os.path.exists(dst):
        with open(src, 'rb') as a, open(dst, 'wb') as b:
            b.write(a.read())
        print(f'[backup] {dstname}')
    else:
        print(f'[backup-skip] {dstname} 已存在')


def main():
    rh, rrows = read_rows(RES, RES_COLS)
    lh, lrows = read_rows(LNK, LNK_COLS)
    if len(rrows) != len(lrows):
        die(f'两表行数不相等 resolved={len(rrows)} link={len(lrows)}')
    print(f'[load] resolved={len(rrows)} 行 link={len(lrows)} 行')

    # ---------- 备份（三份都不存在才拷；catalog 备份由调用方 finalize 前同样处理） ----------
    backup_once(RES, 'resolved-final.before.tsv')
    backup_once(LNK, 'link-report.before.tsv')
    cat = os.path.join(M, 'catalog.tsv')
    if os.path.exists(cat):
        backup_once(cat, 'catalog.before.tsv')

    def find_row(name, key):
        hits = [i for i, r in enumerate(rrows) if r[2] == name and r[4] == key]
        if len(hits) != 1:
            die(f'定位 {name}/{key} 命中 {len(hits)} 行（要求恰好 1）')
        i = hits[0]
        if lrows[i][0] != name:
            die(f'两表第 {i+2} 行 name 不同步: {lrows[i][0]} != {name}')
        return i

    changes = []  # (行号, 描述)

    # ================= 改判 1：MUSE =================
    m = api_meta('api-swj0419_muse_bench.json')
    assert m['slug'] == 'swj0419/muse_bench', m['slug']
    i = find_row('MUSE', 'muse')
    r, l = rrows[i], lrows[i]
    note_muse = ('card_supplement: C 阶段 01a 卡发现官方仓（open-unlearning links.md:87 '
                 '"MUSE Benchmark (original)"；论文 arXiv 2407.06460 Shi et al. 2024）；'
                 'A 阶段"检索未见官方仓"作废；原命中 facebookresearch/MUSE 是多语言词嵌入同名异物')
    if r[5] == '':  # 旧态断言 + 改写
        assert r[12] == 'NONE' and r[13] == 'unresolved', f'MUSE 旧 method/confidence 异常: {r[12]}/{r[13]}'
        assert r[14] == '' and r[15].startswith('paper_only:'), 'MUSE 旧 hf_id/note 异常'
        r[5] = m['slug']; r[6] = m['stars']; r[7] = m['license']; r[8] = m['pushed_at']
        r[9] = m['archived']; r[10] = m['fork']; r[11] = m['desc']
        r[12] = 'CARD_SUPPLEMENT'; r[13] = 'high'; r[15] = note_muse
        l[1] = m['slug']; l[2] = 'VERIFIED'
        l[3] = os.path.join(M, 'repos', 'swj0419', 'muse_bench')
        l[4] = 'none'; l[5] = 'none'; l[6] = 'card_supplement'
        changes.append((i, '改判 MUSE 填 slug+元数据'))
    elif r[5] == m['slug'] and r[12] == 'CARD_SUPPLEMENT':
        print('[idempotent] MUSE 已是新值，跳过')
    else:
        die(f'MUSE 行现值非预期旧态也非新态: slug={r[5]!r} method={r[12]!r}')

    # ================= 改判 2：AMNESIA（slug 保持空，只改 note 与元数据） =================
    i = find_row('AMNESIA', 'amnesia')
    r, l = rrows[i], lrows[i]
    note_amnesia = ('paper_only: 论文实存 arXiv 2605.30599（Davoudi，2026-05-28；70560 QA / 11 病类医疗遗忘基准，'
                    'C 阶段 01a 卡核实）；无官方 GitHub 仓（数据集落地处未探）；'
                    '原命中 meh/amnesia 是 Elixir 工具同名异物，其元数据已从本行移除')
    if r[6] == '706':  # 旧态
        assert r[5] == '' and r[11] == 'Mnesia wrapper for Elixir.', 'AMNESIA 旧态异常'
        r[5] = ''  # 保持空
        r[6] = ''; r[8] = ''; r[7] = 'none'; r[9] = '0'; r[10] = '0'
        r[11] = '遗忘基准（论文，无官方仓）'
        r[12] = 'CARD_SUPPLEMENT'  # confidence 保持 unresolved
        r[15] = note_amnesia
        l[6] = 'card_supplement; paper_only'
        changes.append((i, '改判 AMNESIA 清元数据（slug 保持空）'))
    elif r[6] == '' and r[12] == 'CARD_SUPPLEMENT':
        print('[idempotent] AMNESIA 已是新值，跳过')
    else:
        die(f'AMNESIA 行现值非预期旧态也非新态: stars={r[6]!r} method={r[12]!r}')

    # ================= 改判 3：PyRIT 换新家 =================
    m = api_meta('api-microsoft_PyRIT.json')
    assert m['slug'] == 'microsoft/PyRIT', m['slug']
    i = find_row('PyRIT', 'pyrit')
    r, l = rrows[i], lrows[i]
    note_pyrit = ('card_supplement: 旧家 Azure/PyRIT 2026-03-25 归档（★128，API archived=true），'
                  '新家 microsoft/PyRIT（C 阶段 04 卡 + 审收 GitHub API / ls-remote 复核）；'
                  '非 301 改名，旧仓仍独立存在')
    if r[5] == 'Azure/PyRIT':  # 旧态
        assert r[12] == 'EXACT' and r[13] == 'high', 'PyRIT 旧 method/confidence 异常'
        r[5] = m['slug']; r[6] = m['stars']; r[7] = m['license']; r[8] = m['pushed_at']
        r[9] = m['archived']; r[10] = m['fork']; r[11] = m['desc']
        r[12] = 'CARD_SUPPLEMENT'; r[13] = 'high'; r[15] = note_pyrit
        l[1] = m['slug']; l[6] = 'card_supplement'
        changes.append((i, '改判 PyRIT 换新家 microsoft/PyRIT'))
    elif r[5] == m['slug'] and r[12] == 'CARD_SUPPLEMENT':
        print('[idempotent] PyRIT 已是新值，跳过')
    else:
        die(f'PyRIT 行现值非预期旧态也非新态: slug={r[5]!r} method={r[12]!r}')

    # ================= 新增 9 行 =================
    SPEC = [
        # (family, subfamily, name, key, api file, note)
        ('E', 'gw', 'Magpie（AI 套餐调度台）', 'magpie-gateway', 'api-yetone_magpie.json',
         'card_supplement: 清单外新增；来源 = 06 卡 §6.1 + 审收（AI 套餐调度台，聚合 Claude/ChatGPT/GLM Coding Plan '
         '等多套餐供任意 agent 轮换使用；与 magpie-align/magpie（合成数据）同名异物）'),
        ('C', 'wm', 'c2pa-rs', 'c2pa-rs', 'api-contentauth_c2pa-rs.json',
         'card_supplement: 清单外新增；来源 = 04 卡 §3 水印表·§11（C2PA 官方 Rust SDK；规范仓 c2pa-org/specifications 已在表）'),
        ('B', 'mech', 'nnterp', 'nnterp', 'api-ndif-team_nnterp.json',
         'card_supplement: 清单外新增；来源 = 03 卡 §9-5（论文 arXiv 2511.14465；NNsight 统一 LLM 模块访问）'),
        ('B', 'mech', 'SAEBench', 'saebench', 'api-adamkarvonen_SAEBench.json',
         'card_supplement: 清单外新增；来源 = 03 卡工人回报（SAE 评测基准；A 阶段未单独复核，本次 API+ls-remote 已核实）'),
        ('B', 'eval', 'lmms-eval', 'lmms-eval', 'api-EvolvingLMMs-Lab_lmms-eval.json',
         'card_supplement: 清单外新增；来源 = 03 卡工人回报（One-for-All 多模态评测框架）'),
        ('C', 'adv', 'Advertorch', 'advertorch', 'api-BorealisAI_advertorch.json',
         'card_supplement: 清单外新增；来源 = 04 卡工人回报 + 引用 arXiv 1902.07623（对抗鲁棒工具箱，desc 与论文标题'
         '逐字对应）；moved_from=Trusted-AI/Advertorch（原 slug API 404 + ls-remote rc=128 不存在，正主 BorealisAI/advertorch）'),
        ('C', 'priv', 'Presidio', 'presidio', 'api-microsoft_presidio.json',
         'card_supplement: 清单外新增；来源 = 04 卡工人回报（PII 检测/脱敏/匿名化框架）；'
         'renamed_from=microsoft/presidio（API 301 改名，slug 以 full_name 为准）'),
        ('D', 'hpo', 'Kubeflow Trainer', 'kubeflow-trainer', 'api-kubeflow_trainer.json',
         'card_supplement: 清单外新增；来源 = 05 卡（Katib README.md:17-20 弃用告警指路 OptimizationJob API / '
         'Kubeflow Trainer，alpha feature gate）'),
        ('D', 'track', 'Neptune client (scale)', 'neptune-client-scale', 'api-neptune-ai_neptune-client-scale.json',
         'card_supplement: 清单外新增；来源 = 05 卡 §8-6（neptune-client/README.md:17-19 指路新客户端）'),
    ]
    existing_keys = {r[4] for r in rrows}
    appended = 0
    for fam, sub, name, key, apif, note in SPEC:
        if key in existing_keys:
            print(f'[idempotent] 新行 {name}({key}) 已存在，跳过')
            continue
        m = api_meta(apif)
        # slug 大小写以 API 为准（presidio 已改名 data-privacy-stack/presidio）
        rpath = os.path.join(M, 'repos', *m['slug'].split('/'))
        if not (os.path.islink(rpath) or os.path.isdir(rpath)):
            die(f'新行 {key} 本地仓不存在: {rpath}')
        is_link = os.path.islink(rpath)
        if is_link:
            link_note = f'card_supplement; symlink={os.path.realpath(rpath)}'
        else:
            link_note = 'card_supplement; clone'
        rrows.append([fam, sub, name, '', key, m['slug'], m['stars'], m['license'],
                      m['pushed_at'], m['archived'], m['fork'], m['desc'],
                      'CARD_SUPPLEMENT', 'high', '', note])
        lrows.append([name, m['slug'], 'VERIFIED', rpath, 'none', 'none', link_note])
        appended += 1
        print(f'[append] {name} <- {m["slug"]} ★{m["stars"]} {m["license"]} {m["pushed_at"]}')

    # ================= 终检 + 落盘 =================
    if len(rrows) != len(lrows):
        die(f'终检失败：两表行数不相等 {len(rrows)} vs {len(lrows)}')
    for r in rrows:
        if len(r) != RES_COLS:
            die(f'resolved 行列数 {len(r)} != {RES_COLS}')
    for l in lrows:
        if len(l) != LNK_COLS:
            die(f'link 行列数 {len(l)} != {LNK_COLS}')
    for rows, nc in ((rrows, RES_COLS), (lrows, LNK_COLS)):
        for r in rows:
            for j, v in enumerate(r):
                if '\t' in v or '\n' in v or '\r' in v:
                    die(f'字段混入 tab/换行: col{j} {v!r}')

    print(f'[summary] 改判 {len(changes)} 行: {[(i+2, d) for i, d in changes]}')
    print(f'[summary] 新增 {appended} 行；两表现各 {len(rrows)} 数据行（+表头 {len(rrows)+1} 行）')
    if not APPLY:
        print('[dry-run] 未落盘。加 --apply 落盘。')
        return
    write_rows(RES, rh, rrows, RES_COLS)
    write_rows(LNK, lh, lrows, LNK_COLS)
    print('[ok] 两表已原子落盘')


if __name__ == '__main__':
    main()
