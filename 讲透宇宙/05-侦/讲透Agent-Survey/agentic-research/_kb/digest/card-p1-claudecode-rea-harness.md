---
unit: card-p1-claudecode-rea-harness
title: P1 Claude Code harness 机制清单卡
type: card
source: projects/p1-claudecode-rea-harness.md
level: 工程
topics: [Claude Code 逆向, harness 机制, agent loop, 工具体系, 权限与沙箱, hooks, MCP, subagents, 上下文管理, 遥测与 RL 信号, Bun 解包]
related: [book-agentic-coding-claude-code, audit-codex, audit-deepseek-harness, card-p6-local-harness-lessons]
---
# Claude Code v2.1.261 全量机制清单（100 条 M-01~M-100，一手逆向实证）
对 claude.exe 做 Bun 解包＋REA 图谱逆向后按 12 个机制域整理的工程卡；每条=描述+关键数字+册号锚。给要设计/审计 harness 的 agent 当机制字典与勘误来源用。

## 根本价值
解决「Claude Code 二进制里到底有哪些机制、与公开文档差在哪」。独特之处是**全为一手 [S] 实证**（[file+偏移] 锚源码直读），附 14 条产品文档 vs 二进制的勘误与 15 条可复用设计决策。

## 关键结论
- 证据链：对象 v2.1.261 claude.exe＝215MB Bun 单文件可执行、ARM64 ELF（L5）；Bun 解包→1,818 模块/57MB 明文 JS＋103 个 zstd 内嵌文档→REA 图谱 38,619 节点/46,027 边→14 册精编报告（L6）。
- 一句话定位：agent loop 概念约 60 行、mini 版 551 行可复刻（L8）；215MB 的 99% 是运行时/安全网/UI/生态，一切机制服务「上下文窗口内信噪比」与「防注入纵深防御」两件事（L8）。
- 循环层：主循环＝OSS query() 递归改写为 `while(!0)` turn 循环（L14）；终止 reason 全集 11 种、终止是枚举不是布尔（L20）；中断按原因生成合成 tool_result，messages 永远闭合无悬空 tool_use（L22）。
- 工具层：80 个工具对象懒加载＋feature gate 装配、核心 8 件套恒在（L38）；勘误＝「工具 80 个非 49 个」，49 是 npm sdk-tools.d.ts 的 SDK 面口径（L245）。
- file-state 快照（M-19）：成功 Read 记 `{content, mtimeMs, offset, limit, isPartialView}`，Edit/Write 前置校验产出 errorCode 6/7/9（L52）；content+mtime 一个机制做免重读＋stale＋去重三件事（L52）。
- 权限层：六种模式（含 dontAsk 与 auto，非公开文档的四模式）（L70、L239）；auto 四级快路径——LLM 审批是最后一档不是第一档（L72）；三沙箱＝macOS seatbelt/Linux bubblewrap/Windows srt-win.exe，grep landlock 全产物零命中（L76）；autoAllowBashIfSandboxed 默认 true——沙箱是权限加速器不是枷锁（L80）。
- hooks 33 个事件、六族，权威清单在插件 hook 注册表（L86、L241）；权限汇合 `sho()` 最关键发现：hook deny 一票否决、confined session 一律忽略 hook allow——扩展不能给自己提权（L98）。
- 子代理：spawn 前置 12 道有序闸，最便宜的检查最先做（L130）；普通子代理只继承「近期用户意图种子」而非全量历史，fork 才全量继承（L136）；task-notification 五段 XML 以 user 消息回传 owner（L142）。
- 上下文层：compact 阈值 `win−13000` 且四档分级（L172）；8 段式摘要模板含 All user messages 近逐字编号保留（L176）；microcompact 仅当可省 ≥20k token 才动旧 tool_result（L180）；checkpoint＝硬链接快照链、与 git 无关、全仓无自动 commit（L188）。
- 遥测层：实验系统＝GrowthBook（无 statsig），feature ≥434/遥测事件 ≥1689（L224）；Edit 采纳事件 tengu_ext_diff_accepted 被官方点名 RLHF 信号（L232）——Claude Code 本体＝百万终端 trajectory collector（L232）。

## 去哪查
- L3-10 来源说明：对象/产物形态/证据等级/一句话定位
- L12-32 一、Agent Loop：M-01~M-10（while 回卷、终止枚举、重试引擎 10 次）
- L34-56 二、工具体系：M-11~M-21（80 工具、执行管线 10 步、file-state、并发屏障）
- L58-82 三、权限与沙箱：M-22~M-33（三态硬序、六模式、三沙箱、静态写守卫）
- L84-100 四、Hooks：M-34~M-41（33 事件、五种 hook 形态、权限汇合 sho()）
- L102-124 五、MCP：M-42~M-52（九种传输、发现缓存、ToolSearch 延迟加载）
- L126-150 六、Subagents：M-53~M-64（12 道闸、注册表五源、通知即消息）
- L152-168 七、Skills 与插件：M-65~M-72（渐进披露三层、marketplace 11 源、plugin eval）
- L170-194 八、上下文管理：M-73~M-84（autocompact、transcript 消息树、checkpoint、CLAUDE.md 五层）
- L196-204 九、API 客户端与模型路由：M-85~M-88（19+1 模型目录、fallback 四层、成本旋钮）
- L206-220 十、系统提示词与防注入：M-89~M-95（身份四变体、防注入三件套、审批传递协议）
- L222-232 十一、遥测与实验：M-96~M-100（GrowthBook、OTel 三通道、RL 轨迹三元组）
- L234-249 十二、勘误清单：14 条产品文档 vs 二进制差集
- L251-267 十三、可直接复用的设计决策：15 条
- L269-272 附：口径与局限（单版本快照声明＋深报告/复刻件路径）

## 何时来查
- 问「Claude Code 某机制（loop/工具/权限/hooks/MCP/subagent/上下文/遥测）真实实现」→ 先读本 digest 对应节，再读源件对应 M 条
- 问「公开文档哪里不可信」→ L234-249 十四条勘误
- 要抄设计决策做自己的 harness → L251-267 十五条，配 L8 定位句
- 问「子代理/复活/通知怎么实现」→ L126-150（M-53~M-64）

## 局限与勘误
- 源件自声明：所有数字（80 工具/33 事件/19+1 模型/40 record/9 传输）为 v2.1.261 单版本快照，随版本演进可能过期（L271）。
- 证据全量版在 `/usr-data/data2/aios/rea-claude/reports/`（含协调者提示词 15,627 字符全文）；手搓复刻＝rl-and-agents/mini_claude.py（551 行全实测）（L272）。
- 本卡是 [S] 实证快照，非官方文档；转述机制名（如 `Vtr`/`sho()`/`DJn`）为压缩标识符，回深报告查展开。
