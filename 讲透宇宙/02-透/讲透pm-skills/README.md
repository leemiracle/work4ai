# 讲透 pm-skills（phuryn/pm-skills）

产品经理 skills 集市全链知识库：Claude Code/Cowork marketplace 形态的 PM 方法论仓库（9 插件 / 68 技能 / 42 命令 / 110 组件，作者 Paweł Huryn·The Product Compass）。全仓唯一代码是 507 行插件校验器，核心资产是结构化 markdown「知识组件」与 command→skill 分派机制。

## 全链状态

| 步骤 | 状态 | 产物 |
|------|------|------|
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`：**159 节点 / 252 边 / 14 层 / 16 步 tour**，validator 0 issues 0 warnings，fingerprints 146 文件基线 @d384f0c9 |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（8 节，4919 字不计空格，锚 25+） |
| explain | ✅ | `explain/` 6 篇（每篇六节结构，2268-2645 字不计空格，合计 14,496 字；51 锚全源码核实零坏） |

## explain 索引

1. `explain/01-市场骨架与治理线.md` — marketplace.json + 四根文档：三级架构、可见性矩阵、版本同步纪律
2. `explain/02-validate-plugins校验器.md` — 全仓唯一 507 行 Python：五段校验、手写 YAML 解析、error/warn/note 三级执法
3. `explain/03-pm-product-discovery产品发现.md` — 13 技能最大发现链：existing/new 双轨、/discover 七技能编排、Opportunity Score
4. `explain/04-pm-execution执行中枢.md` — 16 技能+11 命令执行全流程：/sprint 三子模式、70% 产能系数、方法论价值观 prompt 化
5. `explain/05-pm-ai-shipping-AI交付治理.md` — vibe-coded 应用交付治理：意图差距审计、反幻觉审计纪律、shipping packet
6. `explain/06-命令分派机制与其余五插件.md` — 42 命令编排学横切（75 条 depends_on 分派边）+ research/strategy/analytics/GTM/growth/toolkit 概览

## 图谱分层速览（14 层）

L01 市场门面与根配置(2) · L02 治理规范与门面文档(4) · L03 插件校验器(1) · L04 发现与规划·产品发现(15) · L05 发现与规划·市场研究(9) · L06 发现与规划·产品战略(14) · L07 交付执行·执行中枢(18) · L08 交付执行·交付质量(4) · L09 交付执行·数据分析(5) · L10 增长治理·上市(8) · L11 增长治理·营销增长(7) · L12 写作工具箱(6) · L13 命令入口层(42) · L14 孤儿资源与流水线自引用(11)——146 文件级节点全覆盖。

## 关键勘误与实证

- **计数零漂移**：marketplace.json:5 自述 / README badge / validate_plugins.py 真跑 Summary（9/68/42/110，ALL CHECKS PASSED 0 warnings）/ 文件系统实测，四方一致。
- **add-marketplace.webp 真孤儿**：全仓 grep 零引用（README 实际引用另四张图）。
- **argument-hint 口径差**：CLAUDE.md:53 称 required，校验器 L41 实为 recommended（缺失仅 WARN）。
- **图谱自引用污染**：9 个 `pm-*/.understand-anything/config.json` 为流水线自身产物，已隔离入 L14 层（非仓库原生内容）。
- **75 条 depends_on 全为 command→skill 分派边**（分插件：discovery 19 / execution 17 / strategy 13 / shipping 6 / gtm 6 / research 6 / toolkit 5 / analytics 3）。

*生成于 2026-11-13，图谱 commit d384f0c9，主会话直跑（14 批产物由前序 worker 落盘）。*
