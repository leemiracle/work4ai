# verify/12 — H2：dcat1 一站式平台文字环节（shortdrama ★）

> 2026-11-17 · 状态：**PASS——H2 假设成立（文字环节）；视频环节断=预期内**

## 假设（QUESTIONS H2）
shortdrama 一站式平台头部仓能跑通文字→剧本→分镜环节；生成环节断（走节点13/API=另验）。

## 验证对象勘误（star 验货顺带完成）
- **Open-Generative-AI（34158★）验货失败**：MuAPI 白标营销壳（README 全文=White Label 推销+$49/mo 引流），非短剧生产管线——**从 dcat1 头部剔除，降格「营销壳勿投入」**（RATING star 异常名单实锤第 1/3）
- 正主换 **chatfire-AI/huobao-drama（17243★）**：真材全栈（Hono+Mastra agents+Nuxt+Electron，CLAUDE.md 详实），`backend/workspace/skills/` 含全套生产 SKILL（script-rewriter/storyboard-breaker/extractor/prompt-generator×2）

## 验证（文字环节管线=平台 SKILL 资产 × 智谱）
1. **剧本改写**（script-rewriter SKILL 注入）：一章小说 → **1370 字短剧剧本**（场景/人物/对白），82s
2. **分镜拆解**（storyboard-breaker SKILL 注入）：剧本 → **JSON 8 分镜段+26 子镜头，duration_sec 全部落在规范 8-15s 区间**（段内 2-4 子镜头），167s，JSON 一次解析通过

## 结果
两环节全 PASS（verify/12-assets-{script.md,storyboard.json}）→ **H2 成立**：huobao 的文字管线（prompt 资产层）在智谱通道完整可用；生图/生视频环节按三层执行路径（节点13 沐曦/智谱 cog/厂系 API）另议——与 RATING 已验的 T2I(#3)+Wav2Lip(#8)+TTS(#4) 拼起来，**dcat1「一句话到成片」的每一环都已有实证组件**。

## 钉版
- huobao 双 SKILL 质量高（分镜段落规范 8-15s/子镜头 2-6s/节拍边界强制切段）——直接作为 shortdrama 线文字环节的标准作业规范
- 平台类仓验证口径：**skill/prompt 资产 × LLM 通道** = 管线本质验证，无需装全栈
