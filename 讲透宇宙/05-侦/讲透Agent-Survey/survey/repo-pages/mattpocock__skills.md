# mattpocock/skills（仓一页）

> ★ 306683 · 深度 B · 图谱 76 节点／137 边 · 知识层 44 页 · 克隆 shallow
> **一句话定位**：Matt Pocock（Total TypeScript 作者）日常使用的 agent skills 库（Claude Code 插件 `mattpocock-skills`，口号 "Skills For Real Engineers"）——把老派工程纪律（对齐/领域语言/反馈环/模块设计）装回 agent 工作流的可执行经典书。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **用「四大失败模式」组织全部 skill**：①没懂我要什么→grilling；②太啰嗦→共享语言；③代码不工作→反馈环；④烂泥球→关注设计——思想引自《The Pragmatic Programmer》《DDD》《A Philosophy of Software Design》《XP Explained》（onboarding/ONBOARDING.md L9）
- **三层自举实证**：仓库用自己的 CONTEXT.md 术语表+ADR-0001 硬软依赖分级+.out-of-scope/ 拒绝知识库治理自己；README 19 出边=最大治理 hub，setup 5 入边=被引用最多技能（README.md L15）
- **域语言双旗舰是理念密度之巅**：grill-with-docs（生产者，拷问计划中沉淀术语与 ADR）+improve-codebase-architecture（最重消费者，以域词汇+ADR 为输入做架构评审）——分工即 DDD 的「语言先于结构」（explain/01-grill-with-docs-and-architecture.md L9）
- **SKILL.md 结构范式成文**：29 个 SKILL.md 高度同构，write-a-skill 是显式模板（frontmatter 契约/渐进披露/确定性操作配脚本/防过时写作纪律/词汇表驱动五共性）（onboarding/ONBOARDING.md L58-64）
- **可拆装小组件哲学**：README 明示 "Hack around with them. Make them your own."——设计为可拆装而非接管流程的框架（对 GSD/BMAD/Spec-Kit 的批评在前）（onboarding/ONBOARDING.md L84）

## 2 · 关键机制
- **grill-with-docs 无情访谈**：一次一问、每问附推荐答案、代码库能答的自己探索；会话五动作——对质词汇表冲突、收敛模糊词、场景压测域关系、陈述与代码交叉验证、术语解决当场写盘不攒批；ADR-FORMAT.md 主张「单段落即合法 ADR」——价值在记录决策与理由，不在填表（explain/01-grill-with-docs-and-architecture.md L15-19）
- **CONTEXT-FORMAT 术语三元组**：`**术语**+1-2 句定义+_Avoid_ 别名黑名单`，规则第一条 "Be opinionated"——一概念多词时选最佳、其余列禁用，是 token 经济学（explain/01-grill-with-docs-and-architecture.md L19、L46；onboarding/ONBOARDING.md L64）
- **LANGUAGE.md 架构词汇宪法**：定八术语——Module/Interface/Implementation/Depth/Seam/Adapter/Leverage/Locality（源件括号里漏了 Implementation，12-10 回 skills/engineering/improve-codebase-architecture/LANGUAGE.md:7-32 核实），四原则（删除测试/接口即测试面/两适配器才立缝/深度是接口属性），Rejected framings 节明确否决 Ousterhout 的行数比深度定义——理由是「奖励堆实现行数」，改用深度=接口处杠杆率（onboarding/ONBOARDING.md L38；explain/01-grill-with-docs-and-architecture.md L24）
- **质量双环**：/tdd 封杀「水平切片」，正道 tracer bullet 垂直切片、GREEN 后才 refactor，mocking 只许在系统边界；/diagnose 六阶段+10 种反馈环手段，追 2 秒确定性环（onboarding/ONBOARDING.md L40）
- **INTERFACE-DESIGN 的 Design It Twice**：先写问题空间框定，再并行派 3+ 子代理各带互斥设计约束（最小接口/最大灵活/最常见调用者/端口适配器）撑开方案空间（explain/01-grill-with-docs-and-architecture.md L26）
- **六桶生命周期分类**：engineering 10/productivity 5/misc 4/personal 2/in-progress 4/deprecated 4——桶纪律由 CLAUDE.md 强制：公开三桶必进顶层 README+plugin.json（onboarding/ONBOARDING.md L19-30）
- **元技能 write-a-skill**：description 是 agent 选技能唯一信号，必须含 "Use when [触发词]"（onboarding/ONBOARDING.md L52）

## 3 · 已知问题与边界
- **plugin.json 实际仅 15 条目**（engineering 10+productivity 5），misc 4 个 skill 缺席——与 CLAUDE.md:10 自述规则矛盾，以实文件为准（onboarding/ONBOARDING.md L14；README.md L19）
- **write-a-skill 宣称 SKILL.md<100 行但库内 5 个超限**（setup 121/diagnose 117/teach 113/自身 117/triage 103）——指导非存量门槛（onboarding/ONBOARDING.md L92；README.md L20）
- **分发脚本两套排除口径并存**：link-skills.sh 排除 deprecated 但不排除 personal/in-progress；list-skills.sh 连 deprecated 也不排除（README.md L21）
- **文档漂移两处**：README quickstart 提 Linear 而 setup 实际枚举 GitLab（Linear 仅在 other 路径）——以 SKILL.md 为准；deprecated/qa:26 仍引用已被 CONTEXT.md 机制取代的 UBIQUITOUS_LANGUAGE.md 文字化石（onboarding/ONBOARDING.md L92；README.md L22）
- 本仓无 CAPABILITY 能力卡（材料薄：图谱 76 节点+4 篇 explain），转述以 ONBOARDING/explain 为源

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（六桶分类+skills 解剖） | onboarding/ONBOARDING.md |
| 5 分钟理解论（四大失败模式） | README.md（仓 README 四节，见 ONBOARDING L88 指路） |
| 域语言双旗舰（grilling+架构评审） | explain/01-grill-with-docs-and-architecture.md |
| 质量反馈双环（tdd+diagnose） | explain/02-tdd-and-diagnose.md |
| issue 生命周期管线（to-prd/to-issues/triage） | explain/03-issue-lifecycle.md |
| 状态表与勘误精选 | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/01-grill-with-docs-and-architecture.md`；图谱元信息 `/usr-data/data2/repos/ai-trending/skills/.understand-anything/meta.json`（74 文件@e3d8b735）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
