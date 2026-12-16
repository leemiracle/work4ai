---
unit: verify-12-h2-huobao-text-pipeline
title: 验证 12：huobao 剧本＋分镜双 SKILL 文字管线（H2）
type: record
source: verify/12-h2-huobao-text-pipeline.md
level: 工程
topics: [验证记录, shortdrama 线, H2 假设, huobao-drama, script-rewriter, storyboard-breaker, SKILL 注入, 小说转剧本, 分镜 JSON, star 验货, 营销壳, 平台类仓验证口径]
related: [verify-13-end-to-end, verify-16-episode1, verify-03-torch-maca, verify-08-wav2lip, verify-04-gpt-sovits-cpu, card-shortdrama, card-rating, doc-questions]
---
# 验证 12：把 huobao-drama 的两个生产 SKILL 注入智谱通道，一章小说→1370 字剧本→8 段 26 子镜头分镜 JSON，H2 成立（21 行）
2026-11-17 的 QUESTIONS H2 验证（L3、L6）：不装全栈平台，只取平台仓里的 SKILL 资产接到智谱通道，跑通文字→剧本→分镜两环（L12-14）。对 agent 的用处：一是「平台类仓怎么验」的口径——skill/prompt 资产 × LLM 通道即为管线本质验证（L21）；二是 star 验货的反例——34158★ 的头部仓其实是营销壳（L9）。

## 根本价值
回答「一站式短剧平台的文字环节能不能直接拿来用」（L6）。独特之处是双 SKILL 的实测数字与规范——剧本改写 82s、分镜拆解 167s、duration_sec 全部落在 8-15s 区间、JSON 一次解析通过（L13-14），并顺手完成了验证对象的勘误（L9-10）。

## 关键结论
- 假设（QUESTIONS H2）：shortdrama 一站式平台头部仓能跑通文字→剧本→分镜环节；生成环节断（走节点13/API=另验）（L6）。
- 状态：PASS——H2 假设成立（文字环节）；视频环节断=预期内（L3）。
- 验货失败：Open-Generative-AI（34158★）是 MuAPI 白标营销壳（README 全文=White Label 推销+$49/mo 引流），非短剧生产管线；从 dcat1 头部剔除，降格「营销壳勿投入」（L9）。
- 正主更换：chatfire-AI/huobao-drama（17243★），真材全栈（Hono+Mastra agents+Nuxt+Electron）；`backend/workspace/skills/` 含全套生产 SKILL（script-rewriter/storyboard-breaker/extractor/prompt-generator×2）（L10）。
- 剧本改写（script-rewriter SKILL 注入）：一章小说→1370 字短剧剧本（场景/人物/对白），82s（L13）。
- 分镜拆解（storyboard-breaker SKILL 注入）：剧本→JSON 8 分镜段+26 子镜头，duration_sec 全部落在规范 8-15s 区间（段内 2-4 子镜头），167s，JSON 一次解析通过（L14）。
- 结果：两环节全 PASS（verify/12-assets-{script.md,storyboard.json}）；huobao 的文字管线（prompt 资产层）在智谱通道完整可用（L17）。
- 生图/生视频环节按三层执行路径（节点13 沐曦/智谱 cog/厂系 API）另议（L17）。
- 规范：huobao 双 SKILL 质量高——分镜段落规范 8-15s／子镜头 2-6s／节拍边界强制切段，直接作为 shortdrama 线文字环节的标准作业规范（L20）。
- 验证口径：平台类仓＝skill/prompt 资产 × LLM 通道，即管线本质验证，无需装全栈（L21）。

## 去哪查
- L1-4 文首：日期（2026-11-17）与状态行
- L5-7 假设：QUESTIONS H2
- L8-11 验证对象勘误：营销壳剔除与正主更换
- L12-15 验证：剧本改写与分镜拆解两步
- L16-18 结果：H2 成立与三层执行路径
- L19-21 钉版：作业规范与平台类仓验证口径

## 何时来查
- 问「小说→剧本→分镜有没有现成的 SKILL 可注入」→ 先读本 digest，再读 L12-15、L19-20
- 问「star 很高的短剧平台仓能不能信」→ 读 L8-11
- 问「平台类仓库要不要装全栈再验证」→ 读 L21

## 局限与勘误
- 只验了文字环节；生图/生视频按三层执行路径另议（L17），视频环节断在状态行记为预期内（L3）。
- 结果行把 T2I(#3) 记为「RATING 已验」（L17），而 verify-03-torch-maca 的状态是「调研完成，落地待用户/官方渠道动作」——「每一环都已有实证组件」里的 T2I 一环是渠道调研，不是跑通。
- 所用模型型号本件未写（只写智谱通道，L12、L17）；verify-13-end-to-end 的组件表记为 glm-5.3。
- 「从 dcat1 头部剔除」是本件时点的判定（L9）；card-shortdrama 的 S1 表仍是验证之前的快照。
- 源件未见验收 caveat。
