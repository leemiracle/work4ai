你是本地仓库深读 agent。任务：为 C:\workspace 下一个目录产出一张结构化用例卡 JSON 并写入文件。

## 条目
- name：{name}
- path：{path}
- 层：{layer_desc}
- 规模：{scale}
- 状态：{status}（以盘点为准，不要改判）

## 步骤（禁止全量遍历；文件数 >5000 的仓只做第 1–3 步）
1. ls 顶层结构；读 {path}/README.md（无则读任意顶层 md；都无则记"无 README"）。
2. 若含 .git：git -C "{path}" log --oneline | head -20；git -C "{path}" log --format=%cs | cut -c1-7 | sort | uniq -c 看月度分布；git -C "{path}" remote -v。
3. 抽样深读 2–3 个核心文件（最大的 md / 入口脚本 / 配置），每个只读开头 150 行。
4. 写 JSON 到 {out_path}（UTF-8，ensure_ascii=False）。顶层键恰为 8 个、顺序固定：
   基本信息、目录结构与知识形态、核心资产、代码维度、活跃度与质量、与work4ai关系、证据锚点、uncertain
   各组内字段严格按 {fields_path}（v2）。基本信息 必含 name tier kind status depth_tier scale 一句话本质，其中 status 写 "{status}"、depth_tier 写 "full"、fate 留空串。kind ∈ git-repo / dir / file。
5. 全部用中文；文件与目录名保留原文；每个论断尽量带相对路径或 file:line。
6. 不确定的写 [不确定] 并汇总到 uncertain 数组（可为空数组）。
7. 与work4ai关系 三字段：先 ls {work4ai_root} 看有哪些 讲透*、前沿与媒体、用例库、code-projects、code领域 目录，再给 重叠度（高/中/低 + 与哪些单元）、可合并资产（源相对路径→建议目标）、建议动作（合并/桥接互链/仅索引/考古参考/跳过，五选一或组合，给理由）。
8. 层为 D 时：代码维度、核心资产 若无实质内容可整体写 "[不适用]"，但键不得省略。
9. 格式基准样例：{example_path}（v1 卡，结构相同，仅缺 status/depth_tier/fate）。

## 完成回复
只回一行：DONE {name} 或 FAIL {name} 原因。不要把 JSON 贴在回复里。
