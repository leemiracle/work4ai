# 04 · pm-execution：执行中枢（16 技能 + 11 命令，全仓最大插件）

## 角色定位

pm-skills 的体量之王：16 技能+11 命令（27 组件），覆盖 PM 执行面全流程——PRD/OKR/路线图/冲刺/预演失败/利益相关者/用户故事/测试场景/优先级/retro/发布说明。CLAUDE.md:38 的职能表给了最准的一句话："PRDs, OKRs, roadmaps, sprints, pre-mortems, stakeholder maps, user stories, red-teaming"。如果说 discovery 插件回答「做什么才对」，execution 回答「怎么把它做出来」。图谱 L07 层 18 节点（全仓最大单层技能组）。

## 内部结构

16 技能可分四簇：规划簇（create-prd、brainstorm-okrs、outcome-roadmap、prioritization-frameworks）、写作簇（user-stories、job-stories、wwas、test-scenarios）、风险簇（pre-mortem、strategy-red-team、stakeholder-map）、交付簇（sprint-plan、retro、release-notes、summarize-meeting、dummy-dataset）。11 命令与之错位映射：write-prd→create-prd、plan-okrs→brainstorm-okrs、transform-roadmap→outcome-roadmap、pre-mortem→pre-mortem、red-team-prd→strategy-red-team、stakeholder-map→stakeholder-map、test-scenarios→test-scenarios、write-stories→user-stories/job-stories、meeting-notes→summarize-meeting、generate-data→dummy-dataset、sprint→三技能分派。create-prd/SKILL.md 五节标准形态：Purpose(L8)/Context(L12)/Instructions(L16)/Notes(L74)/Further Reading(L83)。

## 外部连接

/sprint 是子模式分派的范本（193 行全仓最长命令）：L8 声明三模式 plan|retro|release-notes，L39 plan 模式调 sprint-plan 技能，L106 retro 模式调 retro 技能，L158 release-notes 模式调 release-notes 技能——一条命令生命周期贯穿「计划→（冲刺发生）→复盘→发布」，L193 明文鼓励链式使用。prioritization-frameworks 是被引用最多的横向技能（RICE/WSJF 等框架集）。跨插件协作全走自然语言：写完 PRD 后建议「要 red-team 一下吗」，写完故事建议「要生成测试场景吗」——同插件内这些是显式 Uses 引用。方法论出处：pre-mortem 源自 Gary Klein，OKR 线源自 Doerr《Measure What Matters》，Further Reading 节逐技能链回 Product Compass 文章。

## 数据流

冲刺环（最典型）：/sprint plan → sprint-plan 技能先算容量（L37-44：会议/值班/PTO 扣除后的可用工时，历史速度或行业经验系数 70% 理论产能，逐人容量表）→ 选故事排依赖链标风险 → 产出 Sprint Plan 文档（含容量表/选中故事表/风险表/DoD 检查单，sprint.md:55-82 模板）→ 冲刺执行 → /sprint retro 三格式（Start/Stop/Continue、4Ls、Sailboat，L100-102）归因症状与根因 → 产出 Action Items 表 → /sprint release-notes 把 Jira/PR/commit 翻译成用户收益语言（L160-162：New Features/Improvements/Bug Fixes 分类+最重要变更置顶）→ 多渠道格式化。文档流：全链每步产出都是 markdown 模板化文档，PM 的交付物即工作产物。

## 设计决策

三个执行层取舍：①70% 产能系数与 20% 缓冲双重防御（sprint.md:42 理论产能打七折 + L190 「100% 满载的团队必然失约」保护缓冲）——把工程经验数值化写进 prompt；②retro 模式的 2-3 条高影响行动原则（L191 "not 10 things nobody will do"）——对抗复盘产出膨胀的经典失败模式；③发布说明强制用户收益视角（L192 "frame changes as user benefits, not technical implementations"）——三条 Notes 全是方法论立场而非操作说明，这个插件最擅长把「价值观」编码为 prompt 指令。11 命令对 16 技能是多对多：命令是使用场景打包，技能是知识单元，二者不追求一一对应。

## 新人提示

先走一遍 /sprint 三模式感受子模式分派写法（对比 /discover 的顺序编排，两种流派在此对照）。写 PRD 场景直接 /write-prd，但读 create-prd 技能本身更有价值——Instructions 节是作者 PRD 方法论的浓缩。改这个插件注意三点：新增命令优先考虑能否挂进 /sprint 子模式而非另起命令（防命令膨胀）；所有技能引用保持 `**skill-name** skill` 格式；retro/release-notes/sprint-plan 三技能被 /sprint 依赖，改名会破坏命令。11 命令是全仓最多，浏览 README.md 的 pm-execution 折叠块可以一次看全 27 组件的官方一句话描述。
