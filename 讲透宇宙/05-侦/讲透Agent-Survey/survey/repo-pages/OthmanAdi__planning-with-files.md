# OthmanAdi/planning-with-files（仓一页）

> ★ 27750 · 深度 B · 图谱 49 节点／127 边 · 知识层 54 页 · 克隆 shallow
> **一句话定位**：Gemini "planning with files" 技能正本仓（v2.23.0，MIT）——把 Manus 团队公开的「上下文工程」方法论复刻成可安装的 Claude Code 规划技能插件：用三个 markdown 规划文件（task_plan.md/findings.md/progress.md）把文件系统当持久 Disk、上下文窗口当易失 RAM，对抗长任务中 agent 的目标漂移与上下文重置；仓库形态是「一个方法+16 个 IDE 的适配工程」（README.md L3-L5；onboarding/ONBOARDING.md L7-L9）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **上下文工程方法论的可安装实现**：核心隐喻上下文窗口=RAM（断电即失）、文件系统=Disk（持久），一切围绕关键状态落盘——「文件系统即外部记忆」是 Manus 六原则之一（onboarding/ONBOARDING.md L50、L57）。
- **量化效果与代价都有数**：with_skill 96.7% vs without 6.7%（skill-creator 框架 5 任务 30 断言，v2.22.0），盲测 A/B 3/3 全胜；代价 +68% token/+17% 时间（onboarding/ONBOARDING.md L58）。
- **16 平台适配工程**：方法核心不足 10 个文件，其余全是平台变体、安装设施与评测复盘——同一方法在钩子/自动发现/纯手动三类平台上的降级路径全样本（onboarding/ONBOARDING.md L9、L43-L45）。
- **安全复盘一手材料**：PreToolUse 逐次重读 task_plan.md 与 WebFetch/WebSearch 组合曾构成间接 prompt injection 放大链（WebSearch 内容落盘→每回合被重注入），v2.21.0 已从 allowed-tools 移除 web 工具修复——「allowed-tools 是攻击面分类信号」（onboarding/ONBOARDING.md L74、L81）。

## 2 · 关键机制
- **四组内挂钩子**：UserPromptSubmit（检测 task_plan.md 存在则提醒先读三件套）/PreToolUse（Write/Edit/Bash/Read/Glob/Grep 前自动 cat task_plan.md | head -30，把计划逐次重注入上下文）/PostToolUse（Write/Edit 后提醒沉淀）/Stop（收尾校验完成度）（onboarding/ONBOARDING.md L13-L18）。
- **三件套分工**：task_plan.md=磁盘上的工作记忆（单句 Goal+五阶段三态状态机+关键问题/决策/错误三张表）；findings.md=上下文外的知识库；progress.md=会话时间线（带时间戳错误日志）（onboarding/ONBOARDING.md L51）。
- **六条关键规则**：2-Action Rule（最硬的落盘纪律）——每 2 次 view/browser/search 类操作后必须回写 findings.md，防内容随上下文重置丢失；Read-Before-Decide——重大决策前重读 task_plan.md，本质是注意力刷新机制（出处=Manus「复诵操纵注意力」原则）（onboarding/ONBOARDING.md L52-L54）。
- **错误与恢复协议**：3-Strike 错误升级（同一错误第三次出现必须停下换路并记录进错误表）；5-Question Reboot Check（我在哪/去哪/目标/学到什么/做了什么）把三件套绑成可自检的断点恢复系统（onboarding/ONBOARDING.md L55-L56）。
- **用户入口三命令**：/plan（一键创建三文件）、/start（原始入口，支持 /clear 后会话恢复）、/plan:status（单屏状态速览）——commands/ 三件薄入口（onboarding/ONBOARDING.md L20）。
- **脚本四件**：init-session.sh（建文件）/check-complete.sh（收尾校验）/session-catchup.py（会话恢复）/sync-ide-folders.py（跨 IDE 同步，三变体非逐字拷贝须同步多处）（onboarding/ONBOARDING.md L27、L73）。

## 3 · 已知问题与边界
- **README 滞后**：版本区块停在 v2.18.2（CHANGELOG 已至 2.23.0），目录树声称的根级 planning-with-files/ 目录磁盘上已不存在——以源码为准（onboarding/ONBOARDING.md L71）。
- **CHANGELOG 含大量历史路径**（docs/moltbot.md、.kilocode/rules/ 等多已删除），引用前先验证（onboarding/ONBOARDING.md L72）。
- **三变体 SKILL.md 非逐字拷贝**：.factory 版独有 Read vs Write 决策矩阵；.agent 版模板在 references/ 子目录而 .factory/.kilocode 在 templates/（onboarding/ONBOARDING.md L73）。
- **安全红线**：fork 时慎把 web 工具加回 allowed-tools（见第 1 节注入放大链）（onboarding/ONBOARDING.md L74）。
- **无钩子平台降级**：Continue/Pi/Codex 上方法退化为纯人工三步纪律（先建文件、决策前重读、阶段后更新），效果依赖自觉；opencode 会话恢复解析有限（onboarding/ONBOARDING.md L76、L45）。
- **成本敏感**：+68% token 开销是效果的代价，短任务（<5 工具调用）不该触发（onboarding/ONBOARDING.md L77）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/planning-with-files/onboarding/ONBOARDING.md（8 节 40 锚，15 步 tour 压成 6 里程碑） |
| 方法正本 | 仓内 skills/planning-with-files/SKILL.md+reference.md（Manus 六原则一手转述） |
| 三件套模板 | 同目录 explain/03-三件套模板体系.md |
| workflow 与六原则 | 同目录 explain/04-workflow方法主文档与Manus六原则.md |
| 安装与沙箱 | 同目录 explain/05-安装枢纽与BoxLite沙箱运行时.md |
| 钩子矩阵/平台分册 | 同目录 explain/06-钩子矩阵与会话恢复及平台分册.md |
| 章节全貌 | 同目录 deepwiki/（12 章，11 Internationalization 含中/德/西/阿变体） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/01-学/讲透Agent/讲透agent-projects/planning-with-files/{README.md、onboarding/ONBOARDING.md}（explain 篇名经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `scripts/init-session.sh`）系原写手逐条回源核实（本仓 264/264 锚经 2026-11-01 主会话独立终验 0 坏），本页照抄未重验。转述声明：未重跑任何基准。
