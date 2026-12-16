# 讲透 blader-humanizer

> blader/humanizer —— Claude Code/OpenCode 双端"去 AI 味"写作 skill 包：纯 Markdown 实现（提示词即产品），基于 Wikipedia "Signs of AI writing"（WikiProject AI Cleanup）蒸馏的 30 个编号模式 + 声纹校准 + 人格注入 + 误报豁免。
> 本地仓：/usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/blader_humanizer（HEAD a2ace14a）

## 状态（2026-11-12 全链完成 ✅）

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 中文图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（**3 节点/3 边/3 层/13 步 tour**，validator 0 issues，fingerprints 3 文件@a2ace14a；"层薄步厚"范式：3 层管文件角色三分，13 步中 11 步在 SKILL.md 单节点内逐段走读） |
| onboarding | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md)（2033 汉字/47 行号锚/6 节+版本演化史+方法论边界） |
| explain 系列 | ✅ | [explain/](explain) 6 篇（每篇 1550-1976 字符，锚全源码核实） |
| DeepWiki | — | 未收录（skills-repos 集群，非本任务范围） |

## explain 6 篇索引

| # | 篇 | 主角 |
|---|---|---|
| 01 | [frontmatter 契约与 skill 加载机制](explain/01-frontmatter契约与skill加载机制.md) | 六项元数据/allowed-tools 无 Bash/双端加载链 |
| 02 | [三十模式目录学](explain/02-三十模式目录学：五大分组与编号体系.md) | 五大 H2 分组/编号稳定性契约/每条模式固定结构 |
| 03 | [em dash 硬约束与风格模式组](explain/03-em-dash硬约束与风格模式组.md) | #14 唯一 hard cut/替换优先级/检测端宽容 vs 输出端严格 |
| 04 | [声纹校准与人格注入](explain/04-声纹校准与人格注入.md) | 五维样本分析/反无菌六征兆/2.6.0 适用门 |
| 05 | [检测指南：误报豁免与人类保留信号](explain/05-检测指南：误报豁免与人类保留信号.md) | 十项豁免/聚类原则/七项人类信号/2022-11-30 分界 |
| 06 | [三角文档系统与维护契约](explain/06-三角文档系统与维护契约.md) | AGENTS.md 治理术/三条硬契约/契约执行瑕疵实证 |

## 实证勘误（5 条钉版）

1. **README 模式表分组口径与 SKILL.md 不一致**：SKILL.md 的 STYLE 组只含 #14-19、FILLER AND HEDGING 组含 #23-30；README.md:116-130 的 Style 表却塞入 #26-30（126-130 行），Filler 表（140-146）只剩 #23-25——分组归属以 SKILL.md 为准（AGENTS.md:11 source of truth）；
2. **README.md:125 模式 #19 表格行 Before/After 相同**：两侧都是弯引号，After 本应示直引号；2.1.1 修过 SKILL.md 同款示例（README.md:190）而 README 表漏同步——AGENTS.md:18 维护契约执行瑕疵的实证；
3. **README 与 SKILL.md 的 Full Example 是不同版本**：README.md:167-174 是四段精简 After，SKILL.md:531-575 是 draft→audit→final 完整教学版，内容也不同；
4. **LICENSE 无图谱节点是预期**：文件存在（MIT 全文）但 scan 被 .understandignore 过滤（filteredByIgnore=6）；
5. **版本史分水岭**：2.0.0（README.md:192）是对 Wikipedia 原文整体重写起点；2.6.0（184 行）删 model-fingerprinting 小节并给人格指导加适用门；2.7.0（183 行）把 em dash 升格为 hard cut。

## 一句话

"纯 Markdown skill"的最小完整样本仓：frontmatter 契约 + 提示词即产品（AGENTS.md:25）+ 三角同步文档系统，也是 30 个 AI 写作模式 + 误报豁免 + 声纹校准的方法论载体。
