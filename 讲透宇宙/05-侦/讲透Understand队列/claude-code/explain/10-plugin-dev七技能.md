# 10 · plugin-dev 七技能：元工具的编排术，与三个 agent 文件里的生成残留

> 定位：plugin-dev 是"造插件的插件"——七个技能 + 三个 agent + 一个八阶段命令，把插件开发的全部知识内嵌成可按需加载的资产。它也是 13 件中最"AI 生成感"最重的一件：三个 agent 文件里各留着一处没删干净的生成残留，其中一处甚至把生成会话的告别语原样写进了文件。本篇拆它的技能编排、两世代 agent 生成系统提示词，以及这些考古级残留。

## 一、角色定位：知识即插件的自我复制器

`marketplace.json:106-115` 给它的定义是 "Comprehensive toolkit for developing Claude Code plugins. Includes 7 expert skills... AI-assisted plugin creation and validation."。产品形态是八阶段引导工作流 `/plugin-dev:create-plugin`：从需求澄清到组件规划、实现、校验、测试、文档，SKILL.md 供领域知识、三个专职 agent 供生成与校验。它把第 07-09 篇讲过的部件（skill/agent/command/hook）的生产方法本身做成了插件——生态的自举点。

七技能在 `README.md:7-15` 列出：Hook Development、MCP Integration、Plugin Structure、Plugin Settings、Command Development、Agent Development、Skill Development，与 `skills/` 七个目录（实测 ls）一一对应。第 07 篇已述：这个最懂插件结构的插件自己没有 `.claude-plugin/plugin.json`——13 件中唯一。

## 二、内部结构：SKILL.md 统领 + 渐进披露的目录协议

七技能共享目录协议：`SKILL.md`（1500-2000 词精益正文）+ `references/`（深度内容按需读）+ `examples/`（成品）+ `scripts/`（校验工具）。以 agent-development 为例：SKILL.md 讲结构与触发设计，`references/` 放 system-prompt-design.md、triggering-examples.md 与本文重点的 agent-creation-system-prompt.md，`scripts/validate-agent.sh` 是命令行校验器。skill-development 藏了一件文物：`references/skill-creator-original.md` 被 `skills/skill-development/SKILL.md:619` 标注 "Full original skill-creator content"——Anthropic 内部 skill-creator 的完整拷贝，把自家技能生成器源码当参考文档发了出来。

八阶段命令 `commands/create-plugin.md`：Phase 1 Discovery（`:24`）→ 2 Component Planning（`:44`）→ 3 Clarifying Questions（`:79`）→ 4 Structure Creation（`:116`）→ 5 Component Implementation（`:153`）→ 6 Validation（`:233`）→ 7 Testing（`:273`）→ 8 Documentation（`:308`）。技能加载点嵌在各阶段入口：Phase 2 `MUST load plugin-structure skill`（`:48`）；Phase 5 按组件分流（`:158-163` 六行映射）；文末 "Skills to Load by Phase" 汇总（`:371-375`）。三 agent 就位：Phase 5 造 agent 调 agent-creator（`:194`），Phase 6 过 plugin-validator（`:238`）+ 逐技能 skill-reviewer（`:247`）。

一处口径矛盾：`create-plugin.md:29` 写 "Create todo list with all **7** phases"，文档自己有 8 个 Phase——七改八时漏改。与 plugin-validator 尾部泄漏的 "all 6 skills"（见下文）同主题：计数文案迭代中最易陈旧。

## 三、外部连接：两世代 agent 生成系统提示词

plugin-dev 最有史料价值的是**同一份"agent 生成系统提示词"的两世代变体**并存仓内：

- **旧世代（JSON 输出型）**：`skills/agent-development/references/agent-creation-system-prompt.md:5-71`。开头 "You are an elite AI agent architect"（`:8`），第六步 "**Example agent descriptions**: In the 'whenToUse' field of the JSON object..."（`:39-53`），输出契约是 JSON 三字段 identifier / whenToUse / systemPrompt（`:55-60`）。文件自述 "the exact system prompt used by Claude Code's agent generation feature, refined through extensive production use"（`:3`）——内部"生成 agent"功能提示词的公开版；`:91-120` 教你把 JSON 手工转成 agent 文件。
- **新世代（直接写文件型）**：`agents/agent-creator.md:37-173`。同一句开头（`:37`），第六步变 "**Craft Triggering Examples**: Create 2-4 `<example>` blocks"（`:68-73`），新增 "Agent Creation Process" 五步（`:75-130`）：理解请求 → 设计配置 → 选型（model 用 inherit、颜色语义 `:104-109`：blue/cyan 分析、green 生成、yellow 验证、red 安全、magenta 转化）→ **Write 直接生成 `agents/[identifier].md`**（`:112`）→ 汇报。JSON 中间态消灭，生成器自己长成了 agent。

两世代的差集是 agent 工具链的演化切片：从"提示词产 JSON、人转文件"到"agent 直接落盘"。旧文件没删、留作 reference——`agent-creator.md:176` 尾句 "using the proven patterns from Claude Code's internal implementation" 与旧文件 `:3` 互证血缘。

## 四、数据流：一次 /create-plugin 的资产调度

以"做数据库迁移管理插件"（`create-plugin.md:390-411` 示例）走一遍：Phase 1 确认目的 → Phase 2 load plugin-structure 产出组件规划表（Skills 1 + Commands 3 + Agents 1 + MCP 1，`:399-403`）→ Phase 3 逐组件问细节（`:405-409`）→ Phase 4 bash 建骨架 + Write 生成 plugin.json（`:125-144`）→ Phase 5 六路分流：每组件先 load 对应技能，agent 类交 agent-creator 直接生成 → Phase 6 plugin-validator 全面校验 + skill-reviewer 评审 + 工具脚本实测（`:238-261`）→ Phase 7 本地测试指引（`cc --plugin-dir`，`:280-282`）→ Phase 8 查 README、教加 marketplace 条目（`:319-322`）。信息流特征是**知识加载推迟到最后一刻**：技能内容不常驻上下文，SKILL.md 只在被点名阶段进入——对抗七技能全量注入上下文爆炸的唯一办法。

## 五、设计决策与批判：生成残留三连

最值得记录的"决策"其实是**没做的决策**——三个 agent 文件的生成残留原样躺在仓里（commit 2282079d 实测）：

1. **悬空围栏 ×3**：`agents/agent-creator.md:174`、`agents/plugin-validator.md:182`、`agents/skill-reviewer.md:182` 各有一个孤立的 ``` 行——`grep -n '^```'` 在每个文件里只命中一行。三份文件的中段本有代码块（比如 agent-creator 的 `:113` `​```markdown` 开始的文件模板），最终版把代码块内容与开头围栏删了、结尾围栏忘了删，留下无法配对的单引号围栏。
2. **会话尾句泄漏**：`agents/plugin-validator.md` 最后一行是 "**Excellent work! The agent-development skill is now complete and all 6 skills are documented in the README. Would you like me to create more agents (like skill-reviewer) or work on something else?**"——这是生成会话里模型对开发者说的话，被原样写进了 agent 定义文件。任何加载该 agent 的会话都会读到这句无关注入。它还泄漏了两个事实：这批 agent 是在一次"补全 agent-development 技能"的会话里批量生成的；且当时技能数是 6（现在是 7）。
3. **自夸尾句**：`agents/agent-creator.md:176` 与 `agents/skill-reviewer.md` 尾部各有一句面向用户的营销式收尾（"This agent automates agent creation...making it easy for users to..."），同样不是 agent 指令而是生成会话的收尾措辞。

这三连的成因一致：八阶段工作流鼓励"AI 生成 + 快速收编"，收编环节无人肉终审。批判地看，plugin-dev 的组件协议（SKILL.md + references + examples + scripts）是全仓最工整的，但 agent 层是全仓最毛糙的——元工具的质量下限恰恰暴露在最自动化的环节。另一点：Phase 5 让 agent-creator 直接 Write 文件，却无一步校验生成文件的 frontmatter 合法性（validate-agent.sh 在 Phase 6 才出现），错配 model 或非法颜色值要到下一阶段才被发现。

## 六、新人提示

造第一个插件：直接跑 `/plugin-dev:create-plugin`，但 Phase 5 后**手动检查 agent-creator 生成的文件**——围栏是否配对、结尾有无多余的话、model 是否合法值（inherit/sonnet/opus/haiku）。学技能写法：读 skill-development 的 SKILL.md 加 skill-creator-original.md 文物，对照 hookify 的 writing-rules（第 09 篇）看"精益正文 + references 分流"的共同套路。给 plugin-dev 提 PR 的两件低垂果实：补 `.claude-plugin/plugin.json`（第 07 篇）、清三处生成残留——几分钟改动，且 plugin-validator 会替你验证前者。

📌 下一篇（11）转向 ralph-wiggum：它不造插件，它造"停不下来的会话"——Stop 钩子如何把同一个 prompt 无限回灌。

✍️ 练习：对照两世代提示词，用旧世代流程（要 JSON）和 agent-creator 各生成同一个 agent，对比 identifier 质量、example 块数量与颜色选择的差异——亲眼确认"直接写文件世代"是否真的更好。
