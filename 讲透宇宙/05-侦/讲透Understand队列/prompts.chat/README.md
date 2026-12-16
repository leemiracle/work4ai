# 讲透 prompts.chat（队列 driver #10 · 2026-11-21）

> f/prompts.chat @ba34d09（2026-11-08）· 177792★ · 提示词平台（Next.js 15+prisma+Raycast+Claude 插件）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 两轮 1670→781 文件（src/content 865 提示词 md 数据层留待增补轮） | `.understandignore` |
| prepare | ✅ 38 批/781 文件 | batches.json |
| 批分析 | ✅ 13 组 worker 零事故 | 38 批产物 |
| merge | ✅ 2176n/5025e 零 drop | assembled-graph.json |
| layers/tour | ✅ 16 层/16 步/821 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 781@ba34d090 | knowledge-graph.json |
| onboarding | ✅ 8 节 11602 字符/45 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 59075 字符/879 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 25 条（a6/b5/c4/d4/e6）+9/10 直列 5 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单（精选）

1. **yml model 字段是摆设**：improve-prompt.prompt.yml 声明 gpt-5.1-codex-max，实际用 IMPROVE_MODEL env（默认 gpt-4o）——temperature 读 yml/model 读 env 一半一半；六 yml `.model` 消费 grep 零命中
2. **generate-examples ENOENT 死链**：openai-chat.ts 已于 5810cebf（2025-12-29）删除，重跑必崩
3. **DO NOT EDIT 三文件无再生命令**：api-docs.ts（3337 行）/type-definitions/method-options 头部声称 `npm run docs:generate`——27 个 scripts 里没有它，实为冻结手维护资产
4. **GA 无视 cookie consent**：analytics.tsx 算了 hasConsent 但从未用于渲染条件——点"拒绝"照载
5. getTypeColor 双胞胎漂移（IDE 侧栏版缺 method 分支）；prompt-ide 实 1074 行（图谱 1024 滞后）
6. **文档口径分级审计**：AGENTS.md 11 vs 实 17 locales/taste.md src/pages v1 幽灵路径+61 vs 75 routes/ONBOARDING 29 vs 32 平台（inline grep 只得 29）
7. **数据集双形态漂移**：PROMPTS.md 2960 折叠块 vs csv 2925 记录（TEXT 2526/STRUCTURED 378/IMAGE 21）
8. caret ^0.0.7 对 0.0.x 只锁 patch 解析不到 0.1.1；双 React 代际（根 19.2 vs ink CLI 锁 18.3.1）；csv field_size_limit 陷阱

## 深读发现精选

- **插件三层可选依赖**：双 Map 注册表+env 门控+webpackIgnore 动态加载（SDK 可选）
- **LLM 幻觉清洗管线**：正则取合法方法集+括号计数跳块（generate-example）
- **参数化 unstable_cache 工厂**：cacheKey=JSON.stringify(orderBy,perPage,searchQuery)
- **版本治理三线**：change request+快照 diff LCS 底座（bot/classifier/team 共用）
- **provider 进度模型分界**：checkStatus 可选=轮询（fal）vs WebSocket（wiro wss://）
- SSRF 白名单 assertFalOrigin；手写 CSV 状态机对（escapeCSVField 双层检测）
