---
unit: audit-cross-compare
title: 四单审计横向对比（D1-D14）
type: audit
source: audits/CROSS-COMPARE.md
level: 工程
topics: [审计横向对比, D1-D14 维度表, agent harness 对比, 可行性三判断, 速查表并排, 锚点复核, deepseek-harness, openai/codex, pi-mono, qda]
related: [audit-deepseek-harness, audit-codex, audit-pi-mono, audit-qda]
---
# 四张审计卡的 D1-D14 与可行性判断机械并排表（不新增论断）
deepseek-harness / openai/codex / badlogic/pi-mono / humanfia/qda 四个项目在 14 个维度与三个可行性档位上的速查表并排。给要跨项目选型、写对比结论的 agent 当唯一入口：先在本页定位维度与行号，再回卡上读条件与风险全文。

## 根本价值
解决「四张审计卡各自 45-70KB，跨项目对比要开四份文件来回翻」。独特之处是**生成方式可信**：由脚本从四张卡机械生成、不手改，每格判断句是卡上速查表同一格的原样照抄，锚补成仓根相对全路径；卡改了就重新生成。它把对比的「事实层」与「结论层」分开——本页只并排事实，跨项目综合结论须走 AGENT-METHODOLOGY 的版本与审查流程。

## 关键结论
- 本页铁律：不新增论断——§1 每格判断句原样照抄卡上速查表，§2 引号内是卡上「可行性评估」一节原话；条件、风险清单、改进方案都没搬过来，要用按行号回卡读（L5）。
- 四卡口径：deepseek-harness（HEAD 8bd073392e）／openai/codex（7219fd7）／badlogic/pi-mono（db7971285）／humanfia/qda（dc39a02）；生成脚本每次断言 HEAD 与本地克隆一致，不一致就拒绝生成——那说明仓更新了该重新审计（L11-14、L16）。
- 锚只做了四类机械展开（codex 的 `cr/`→`codex-rs/`、pi-mono 短名按文首约定补全、qda 的 `qda_agent/` 写全、同格续引短名补全），文件与行号都没换（L19-23）。
- D8 安全强制点四家四种位置：deepseek-harness 在 prompt 之外的 pipeline；codex 在 OS 沙箱层（bwrap+seccomp/Seatbelt）；pi-mono 在扩展 `tool_call` 事件、无处理器即放行；qda 是 bwrap 加 Landlock 两层墙但默认 `none` 不设防（L39）。
- D2 模型推理两家走极简：codex provider 可配但 wire 仅 Responses、客户端只透传推理档位；qda 把 agent 模型当黑盒只透传 `model` 与 `effort`、重试 3 次指数抖动（L33）。
- D11 评测 codex 是否定性结论：仓内无评测基准、只测 harness 不测模型效果、无可引锚（仓内无 eval/bench 命名的 crate）；qda 的 judge 只回汇总读数、gencheck 默认关闭（L42）。
- D5 记忆四形态：deepseek-harness 会话内记忆即日志、跨会话靠外挂 MCP；codex rollout 全量落盘可 resume/fork、检索为子串匹配；pi-mono JSONL 会话树 v3、无跨会话长期记忆；qda 无 harness 级记忆、agent 的 `notes/` 是唯一跨回合记忆（L36）。
- 可行性三判断各卡都有三档原话并排（直接采用／作为库或子模块集成／仅作学习参考）；pi-mono 另有总结论：「内核库+自选扩展」可行、「默认安全的企业产品」直接铺开不可行除非把 §5 的 P0 三项做完（L53-55、L57）。
- 复核三通道：重新生成比对＋独立复核脚本（不共用解析代码）＋锚扫描；本页应得 100 个锚，其中 2 个非 OK 都是工具已知盲区而非本页写错（qda D10 点开头路径段、D13 指向外部依赖 hmz）（L61-63）。

## 去哪查
- L1-5 文首说明：生成脚本路径、机械生成不手改、「不新增论断」铁律
- L7-27 0 口径：四卡与 HEAD 清单、维度名来源、标签含义（优/偏/险/不命中/不适用）、锚四类展开、无锚格 2 处、读数时点＝各卡审计当天
- L28-45 1 D1-D14 并排：每行一个维度（定位边界/模型推理/Loop/工具层/记忆/规划/多agent/安全/数据底座/开发流程/评测/框架选择/部署运维/落地形态），格内＝判断句＋仓根相对路径锚
- L47-57 2 可行性三判断并排：直接采用／作为库集成／仅作学习参考，引号原话＋卡上行号
- L59-65 3 怎么复核：三条复核命令、100 锚 2 非工具盲区、3 个落点与卡扫描件不同（方向变好）的说明

## 何时来查
- 问「这四个项目在 X 维度（如安全/评测/记忆）各自怎么做」→ 先读 §1 对应行（L30-45），再按格内锚回对应审计卡读全文
- 问「某项目该直接采用、当库集成还是只当学习参考」→ L47-57 三判断并排＋各卡行号
- 问「这页对比表的数字/锚可信吗、怎么验」→ L7-27 口径节＋L59-65 复核节
- 问「跨项目综合结论/方法论提炼」→ 本页不提供（L5），转 doc-agent-methodology

## 局限与勘误
- 本页自身定位即 caveat：不新增论断、不搬条件与风险清单（L5）；格子里的数字（条目数、线程数、行数）是各卡审计当天的读数、本页没有重新量（L26）。
- 锚层面已知异常：2 个锚非 OK 是工具盲区（qda D10 的 `.github/` 点开头路径段、D13 指向 PyPI sdist 的外部依赖 hmz，本机无此仓）（L63）；3 个只写文件名的锚（`README.md`/`AGENTS.md`）页上落仓根、与卡自己扫描件落的文件不同，卡文末补注整行抄了两个文件同一行的原文（L65）。
- 卡写法差异已登记：deepseek-harness 与 qda 卡判断句带标签，codex 与 pi-mono 卡不带；deepseek-harness 卡没写标签含义；pi-mono/qda 卡的 D7 行首写作「多 agent」与维度表不同（L17-18）。
