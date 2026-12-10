# DietrichGebert/ponytail（仓一页）

> ★ — · 深度 A · 图谱 184 节点／307 边 · 知识层 40 页 · 克隆 full
> **一句话定位**：把「偷懒的资深开发者」行为准则（"The best code is the code you never wrote"）注入 AI coding agent 的 npm 插件包——本体是一份提示词规则集+各宿主加载适配器，「一份资产、N 个宿主门面」架构的极致样本。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **一份提示词即产品**：产品本体是 52 行 `skills/ponytail/SKILL.md`+32 行 `AGENTS.md`，其余全部代码只是「把这份人格装进不同 agent」的门面——行为注入与工具调用是插件两大家族，本仓是前者的极致（explain/03-规则真源与副本锁.md L5；CAPABILITY.md L44）
- **六级决策梯**：不需要→仓内已有→标准库/平台→已装依赖→一行→最小实现，配 `shortcut: <the limit>, <when to upgrade>` 注释规范与不可裁剪红线（信任边界校验/防数据丢失/安全/可访问性/硬件校准/用户要求）（explain/03-规则真源与副本锁.md L11）
- **成效口径公开**：README.md:81 给出相对无技能基线——代码行 47%、输出 token 55%、成本 74%、耗时 59%；盲测 110:67 胜过 v4，六项安全任务 30/30 全过（onboarding/ONBOARDING.md L15）
- **锁同步工程**：多副本资产不靠纪律靠机器闸——字节锁/金丝雀不变量/生成器三档分级，是任何「一份资产多处副本」仓的模板（CAPABILITY.md L12-14）

## 2 · 关键机制
- **hooks 双形态**：规则注入走 hooks JSON 三事件（SessionStart→activate 写旗标+隐藏上下文注入；UserPromptSubmit→mode-tracker 解析 `/ponytail` 系命令切 lite/full/ultra/off；SubagentStart→给子代理补注入，`PONYTAIL_SUBAGENT_MATCHER` 按 agent_type 正则选择性注入）；band 看板走 modules 段注册 `./band/register.tsx`——两形态并存不合并（onboarding/ONBOARDING.md L46-50、L60）
- **canonical 三档锁分级**：七宿主副本与剥掉自指段的 AGENTS.md 逐字节比对；SKILL.md 因结构性不同降级为 10 条「规则金丝雀」不变量抽查（'grep every caller'、'validation at trust boundaries' 等逐字短语，后者锚 CAPABILITY.md L12）；.openclaw/skills 六份走生成器只重写 frontmatter（explain/03-规则真源与副本锁.md L17-25；CAPABILITY.md L12）
- **SKILL.md 三路消费**：JS 钩子线 `filterSkillBodyForMode` 按 mode 逐行过滤（强度表行按 `| **lite** |` 标签保留当前档）；Hermes Python `_filter_skill_body_for_mode` 是同一逻辑的 Python 镜像；OpenCode 经 `createRequire(import.meta.url)` 桥到 CJS——四宿主单一事实源（explain/03-规则真源与副本锁.md L31-33）
- **钩子进程生存三契约**：stdin 永不阻塞（1s ref'd 兜底定时器+error 恢复——unref'd 定时器在被卡死的 ref'd stdin 边永不排程=兜底成死代码）、stdout 必须 `fs.writeSync` 同步写（管道写异步，进程退出丢输出）、一切解析失败 fail-open 注入（用户正则包在 `vm.runInNewContext` 100ms 超时防回溯炸弹）——每条回退都是付过学费的事故（CAPABILITY.md L36）
- **env 指纹互斥判定+输出方言矩阵**：宿主判定用排他的 env 指纹链（一个 env 组合只命中一个宿主），输出差异收口在单一 `writeHookOutput` 写六种形状（Copilot 只认 additionalContext/Codex 禁 systemMessage/Cursor 要 snake_case+`continue:true`/原生 Claude SubagentStart 必须 JSON 形）（onboarding/ONBOARDING.md L52；CAPABILITY.md L30）
- **版本七文件锁+release tag 外锚**：N 份 manifest 互检一致只能证明「彼此相同」证不了「跟上发布」——补 release tag 外部锚点防集体 stale（源自 v4.8.0 四 manifest 集体停 4.7.0 仍全绿的事故）（onboarding/ONBOARDING.md L109；CAPABILITY.md L17-18）
- **band 看板度量链**：Register API 七事件订阅，每 turn 把 Snapshot 行 upsert 进 `~/.config/ponytail/band/<project>.csv` 台账、重写单文件 board.html——钩子链管规则注入，band 台账管度量这套规则有没有省（onboarding/ONBOARDING.md L62-69；CAPABILITY.md L24）

## 3 · 已知问题与边界
- **「20+ 宿主」要分层理解**：完整 hook 生命周期只有六宿主（Claude Code/Codex/Copilot/Qoder/CodeBuddy/Cursor），其余约 20 宿主只是「规则文件 only」静态接入无档位切换；宿主口径三重——README 徽章 20 vs INSTALL 实数 29 点名 vs ONBOARDING 约 26，按可复核枚举 29 为准（onboarding/ONBOARDING.md L140；README.md L23）
- **review 不是档位**：历史上把它当档位 `setMode('review')` 导致 INDEPENDENT_MODES 整场锁死；`default` 也不接受 review（onboarding/ONBOARDING.md L143）
- **Cursor 双形态互斥**：工作区存在 `.cursor/rules/ponytail.mdc` 时钩子整体退位只发一条 notice（always-on rule 无法被 hook 关掉，双份注入互相矛盾）；且只查第一个 workspace root（onboarding/ONBOARDING.md L144）
- **计数勘误两处**：band CSV 实 16 列非 15（tr 现场计数）；INSTALL 实 21 个 `##` 节非 22（H1 混入）（README.md L24；CAPABILITY.md L6）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（12 层分层表+hooks 双形态） | onboarding/ONBOARDING.md |
| 多宿主插件架构 | explain/01-多宿主插件架构.md |
| hooks 双形态与事件链 | explain/02-hooks双形态.md |
| 规则真源与副本锁（改规则必读） | explain/03-规则真源与副本锁.md |
| 可复用工程模式（18 条能力卡） | CAPABILITY.md（a5/b3/c3/d3/e4 五类） |
| 状态表与勘误清单 | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；★列空写 —）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/03-规则真源与副本锁.md`；`CAPABILITY.md`；图谱元信息 `/usr-data/data2/repos/ai-trending/ponytail/.understand-anything/meta.json`（137 文件@96608e0）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
