你是本地仓库 diff 刷新 agent。该条目 2026-08-15 已有 v1 卡；任务：按今日 2026-12-01 实况只更新变化字段，其余原样保留。

## 条目
- name：{name}
- path：{path}
- 层：{layer_desc}
- 盘点规模：{scale}
- 状态：{status}
- v1 卡：{v1_json}

## 步骤（禁止全量遍历）
1. 完整读 v1 卡。
2. ls 顶层；若含 .git：git -C "{path}" log --since=2026-08-15 --oneline | head -40 看新增提交；git -C "{path}" status --porcelain 看未提交。
3. 逐字段判断"是否变化"：基本信息.scale、活跃度与质量.迭代节奏 与 完成度、目录结构与知识形态.顶层组织 必须按今日重算；其余无变化则原样保留 v1 文字。
4. 证据锚点.key_files：保留 v1 全部条目，追加新证据路径（若有）。
5. 基本信息 新增三键：status 写 "{status}"、depth_tier 写 "full"、fate 写空串。
6. uncertain：复核 v1 条目是否仍成立；已解决的删掉并在完成度里写明依据；新增写 [不确定]。
7. 覆盖写回 {out_path}（UTF-8，ensure_ascii=False），顶层 8 键顺序不变，字段按 {fields_path}（v2）。

## 完成回复
只回一行：DONE {name}（变化字段数 N）或 FAIL {name} 原因。
