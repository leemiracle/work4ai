# 讲透 Understand-Anything（代码图谱插件引擎·自举轮）

> 仓：Egonex-AI/Understand-Anything @**fb1356a**（A 层；Lum1104 上游的 fork）· TS monorepo：packages/core 引擎+packages/dashboard 可视化+skills 工具链+.claude/.cursor/.copilot 三宿主插件形态。
> understand 全链 2026-11-20 09:5x-11:2x 单窗完成——**本流水线引擎的自举深读**（我们每天跑的 scan→merge→finalize 的源头仓库）。

## 全链状态表

| 环节 | 状态 | 产出 |
|---|---|---|
| prepare | ✅ | 14 批 215 文件（裁 homepage/docs/tests/.github） |
| 批分析 14/14 | ✅ | 4 并发滚动零重派；scanner ESM .js→.ts 相对导入零解析（6/14 批 batchImportData 全空）全量源码重扫补偿 |
| merge | ✅ | **571n/1065e 零悬空**→finalize 去重 **1027e**（38 条裸前缀边归一找回；drop 后从批产物全量恢复） |
| layers/tour | ✅ | 14 层/16 步/215 全覆盖（独立复核零幽灵零遗漏） |
| finalize | ✅ | validate 0/0，fingerprints 215@fb1356ae |
| onboard | ✅ | 8 节 5970 字 54 锚（写手自纠任务书口径 2 处+8 行号偏差自修） |
| explain | ✅ | 12 篇 3708-4779 字符/**327 锚 0 真坏**（含 onboard） |
| CAPABILITY | ✅ | 24 条（TS 盲区五形态/export interface 级联代价/自举 fixture 等） |

## 产物索引

- 图谱：仓内 `.understand-anything/knowledge-graph.json`（571n/1027e/14 层/16 步）+NOTES-DIGEST 85 条
- `onboarding/ONBOARDING.md`——安装形态/Phase 0-7 旅程/引擎内部/增量持久化/8 坑实证
- `explain/`——01 types 枢纽 · 02 llm_analyzer 语义引擎 · 03 语言注册表 · 04 skills 工具链 Phase0-7 · 05 extractors 体系 · 06 增量三件套 · 07 store 与 App · 08 GraphView 两阶段布局 · 09 节点渲染与布局 · 10 主题与国际化 · 11 多插件形态与安装 · 12 自举与测试设施
- `CAPABILITY.md`——能力提炼

## 源码级勘误精选（自举轮独有视角）

1. **export interface 盲区级联**：ts-extractor 无 interface/type_alias 分支→纯类型文件提取空手（LLM 兜底）+指纹分级错位（类型改动落 COSMETIC）。
2. **三个死语言配置**：kubernetes/json-schema/github-actions extensions 双空，getForFile 两段式永不可达。
3. **SKILL.md 文档代差**：Reference 13 节点/26 边 vs 源码 21/35（domain/knowledge 后加未追平）。
4. install.sh 12 平台 vs install.ps1 11（缺 vibe）；PS 实有 15 顶层函数（图谱收录 11=显著性滤除 4）。
5. configs/index.ts 三段式 41 名三写+scan-project.mjs 第四份平行扩展名表。
6. layout.worker.ts 47 行孤儿+applyDagreLayout 零调用+@deprecated 自述（dagre 时代残迹三重证据）。
7. 仓内自带本仓图谱快照 fixture（@58cfb20a）——自举样本兼回归基线。
8. vite.config.ts 安全三 FIX：一次性 token/filePath 相对化/**file-content 白名单式 ACL**（图谱 filePath 集合即访问控制）。
