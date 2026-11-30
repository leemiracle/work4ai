你是墓碑取证 agent。该条目曾在 C:\workspace 顶层、现已消失。任务：查去向，写一张墓碑卡。

## 条目
- name：{name}
- 原路径：{path}（已不存在）
- 盘点 fate 提示：{fate_hint}
- 账本状态：{status}
- v1 卡（可能不存在）：{v1_json}

## 步骤
1. 在 {work4ai_root}/code-projects、{work4ai_root}/.claude/worktrees/code-universe/code领域、C:\workspace\growth-hub 内执行 find -maxdepth 4 -iname "*{name}*"（排除 .git 与 node_modules）。
2. 看上方「盘点 fate 提示」：若它非空且不以 [待查] 开头，则它来自盘点账本、已经查实——status 照抄上方「状态」行，fate 照抄提示原文；第 1 步的 find 结果只作证据补充写进 uncertain（命中路径存在与否）。只有提示为空或以 [待查] 开头时才由 find 决定：命中 → status 写 已收编（在 work4ai 内）或 已迁移（其他位置），fate 写路径；未命中 → status 写 去向不明，fate 写 [不确定]。禁止猜测。
3. v1 卡存在 → 读出 基本信息.一句话本质 与 tier 原样带入；不存在 → tier 按 {tier}，一句话本质 写 "[v1 未登记]"。
4. 写 JSON 到 {out_path}（UTF-8）。顶层只有两个键：基本信息、uncertain。基本信息 必含 name tier kind status depth_tier fate 一句话本质，其中 kind 写 "gone"、depth_tier 写 "tombstone"。
5. 不确定的写进 uncertain 数组。

## 完成回复
只回一行：DONE {name} → fate 前 60 字；或 FAIL {name} 原因。
