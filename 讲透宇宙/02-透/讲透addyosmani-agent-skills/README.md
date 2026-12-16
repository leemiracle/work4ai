# 讲透addyosmani-agent-skills

> addyosmani/agent-skills——Addy Osmani 的 Claude Code 技能插件包：23 技能（22 lifecycle + 1 meta）+ 7 命令双镜像 + 3 persona + 3 组 hooks + validate-skills 校验器 + CI 实装测试。"把 senior 工程师的交付纪律产品化为 agent 可执行资产"的范本仓库。

## 全链状态（2026-11-13 收官）

| 阶段 | 状态 | 产物 |
|---|---|---|
| deepwiki | — | 本仓走 understand 全链（未单独抓 deepwiki，上游已有 ai-trending 组基座） |
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`：**84 节点 / 192 边 / 13 层 / 16 步 tour**，validator 0 issues 0 warnings，fingerprints 74 文件 @5e262b2 |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（8 节，非空白 5941 字符，源码核实锚 24+） |
| explain | ✅ | `explain/` 6 篇（每篇 2451-2947 非空白字符，六节结构，锚全部源码核实并三轮修正） |

## explain 索引

1. [01-README-项目门面与分发设计](explain/01-README-项目门面与分发设计.md)——7 命令表/五工具 Quick Start/42 条 documents 出度枢纽
2. [02-AGENTS-三层编排宪法](explain/02-AGENTS-三层编排宪法.md)——Skills(how)/Personas(who)/Commands(when)+禁 router persona+OpenCode 意图映射
3. [03-validate-skills-校验器执法设计](explain/03-validate-skills-校验器执法设计.md)——五类硬错误/十正则引用检测/豁免权收归校验器
4. [04-hooks-元技能注入链](explain/04-hooks-元技能注入链.md)——SessionStart→jq 转义→IMPORTANT 注入+两级 INFO 降级
5. [05-using-agent-skills-元技能路由器](explain/05-using-agent-skills-元技能路由器.md)——22 发现边流程图+六条操作行为+15 步 lifecycle
6. [06-ship-命令-并行扇出编排](explain/06-ship-命令-并行扇出编排.md)——单 turn 三 persona 并发+主上下文合并+强制回滚计划

## 关键实证与勘误（源码级，详见 ONBOARDING 第 8 节）

- **AGENTS.md zip 死文档**：:102/:174 要求 `{skill-name}.zip` 打包为 Required，全仓 0 个 zip；模板残留 claude.ai 路径 `/mnt/skills/user/`（:127/:166）
- **plan/planning 命令名不对称**：`.claude/commands/plan.md` vs `.gemini/commands/planning.toml` 内容逐字镜像但文件名不同→两平台命令名 `/plan` vs `/planning`；其余 6 对完全一致
- **校验器十正则表格盲区**：Quick Reference 表裸技能名不匹配任何 SKILL_REF_PATTERNS，当前靠 flowchart 箭头形态（validate-skills.js:63）兜底全绿
- **validator 实测**：`23 skills checked — 0 error(s), 0 warning(s) — PASSED`，idea-refine 与 using-agent-skills 双豁免（:46-49，validator-owned）
- **元技能 22 发现边**：using-agent-skills related 边覆盖其余全部技能，为全图最大出度之一
- **工具产物清洁**：工人批分析期插件在 6 个子目录生成的 `.understand-anything/config.json` 副作用已从图谱剔除（90→84 节点）并从原仓删除

## 图谱分层速览（13 层）

L01 门面与插件清单 · L02 技能规范与校验器 · L03 CI 流水线 · L04 hooks 三链（注入/SDD 缓存/simplify 遮蔽） · L05 元技能 · L06 定义阶段 · L07 构建流程 · L08 领域与测试 · L09 调试评审质量 · L10 交付运维 · L11 persona 三剑客 · L12 命令双镜像 · L13 横切参考与多工具指南
