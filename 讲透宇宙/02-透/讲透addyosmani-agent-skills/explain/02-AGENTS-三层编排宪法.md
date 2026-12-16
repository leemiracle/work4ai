# explain 02 · AGENTS.md——三层编排宪法

## 角色定位
AGENTS.md（189 行）是跨工具的仓库级 agent 指令（Claude Code/Cursor/Copilot/Antigravity 通读），更是全库的架构宪法：它定义 Skills/Personas/Commands 三层职责边界、唯一背书的编排模式、以及 OpenCode 这类无命令环境的等价执行模型。图谱中它与 CLAUDE.md、agents/README.md、references/orchestration-patterns.md 双向 related，是文档层被引用密度最高的规范节点。

## 内部结构
六段：①Repository Overview（AGENTS.md:8-10，两句话定位：技能=打包的指令与脚本，扩展 agent 能力）；②OpenCode Integration（AGENTS.md:12-58）——Core Rules 四条（AGENTS.md:20-23："If a task matches a skill, you MUST invoke it"/"Never implement directly if a skill applies"/"Always follow the skill instructions exactly"）、Intent→Skill 映射表（AGENTS.md:27-37：Feature→spec-driven-development 然后 incremental-implementation+test-driven-development；Bug→debugging-and-error-recovery……）、DEFINE→PLAN→BUILD→VERIFY→REVIEW→SHIP 六阶段内化生命周期（AGENTS.md:40-47，"OpenCode does not support slash commands"的替代方案）、Execution Model 四步（AGENTS.md:50-56，"Determine if any skill applies (even 1% chance)"）、反合理化条款（AGENTS.md:52-58："This is too small for a skill"、"I can just quickly implement this"、"I'll gather context first" 三个念头被明令视为 incorrect 必须忽略）；③Orchestration 三层模型（AGENTS.md:68-88）；④Creating a New Skill 模板（AGENTS.md:90-175）；⑤脚本要求（AGENTS.md:133-139：shebang/set -e/stderr 状态+stdout JSON/cleanup trap）；⑥终端用户安装双通道。

## 外部连接
向下 related：agents/README.md（persona 决策矩阵）、references/orchestration-patterns.md（编排模式权威目录，AGENTS.md:80 显式指向）、CLAUDE.md（AGENTS.md:84 Claude Code 专用镜像，内容同构）。OpenCode 段的映射表与元技能 flowchart 内容同构——同一分流逻辑的两种载体：一处给无命令环境做意图映射，一处在会话内做路由。

## 数据流
agent 开工读 AGENTS.md → 遇任务先查 Intent→Skill 映射（AGENTS.md:27）→ 命中即调用 skill 工具加载 SKILL.md（AGENTS.md:51-53）→ 按技能步骤严格走 → 想跳过时触发反合理化条款回弹（AGENTS.md:52 的三个"错误念头"清单）。贡献者路径：按 AGENTS.md:90-115 目录/命名模板建技能 → SKILL.md 保持 500 行内（AGENTS.md:129）、超限拆支撑文件渐进披露（AGENTS.md:124-131 五条上下文效率守则）→ 过 validate-skills.js。

## 设计决策
①**编排权归用户/命令**（AGENTS.md:76 "the user (or a slash command) is the orchestrator. Personas do not invoke other personas."）——从制度上杜绝 persona 链式调用失控；②**禁 router persona**（AGENTS.md:78 "Do not build a 'router' persona...that's the job of slash commands and intent mapping"）——与 Claude Code"子代理不能再派子代理"的平台限制互为印证（AGENTS.md:82 还补了平台现实：插件 agents 静默忽略 hooks/mcpServers/permissionMode 字段），把平台约束升格为架构原则；③**反合理化前置**——不在技能里逐个防借口，而在仓库指令层一次性封死"太小不值得走流程"这类共性逃逸；④OpenCode 段证明同一资产可降级适配无命令环境：命令只是入口糖，技能本体才是可移植资产；⑤上下文效率五守则（AGENTS.md:124-131）把"渐进披露"制度化——启动只载 name+description，正文按需加载，脚本执行不耗上下文只有输出耗。

## 新人提示
两个必知陷阱：其一，AGENTS.md:102 "Zip file: Must match directory name exactly: `{skill-name}.zip`" 与 AGENTS.md:174 的 `zip -r` 命令、以及 :96 目录结构图把 zip 标为 Required——全仓实际 **0 个 zip 文件**，且模板残留 claude.ai 运行时路径 `/mnt/skills/user/`（AGENTS.md:127、AGENTS.md:166），这段是从通用模板带来的死文档，贡献时**不要**照做；其二，AGENTS.md:129 "Keep SKILL.md under 500 lines"与 CLAUDE.md:35 的"内容超 100 行才拆支撑文件"是两个不同口径（前者是上限建议，后者是拆分阈值），引用时别混。读懂 AGENTS.md:68-88 这 20 行，全库的调用关系图就自动展开：命令调技能、persona 调技能、命令扇出 persona，没有别的边。
