# openclaw/openclaw（仓一页）

> ★ 393384 · 深度 A · 图谱 4646 节点／8293 边 · 知识层 85 页 · 克隆 shallow
> **一句话定位**：把 agent 执行能力架在消息基础设施上的多渠道 AI 网关（"Multi-channel AI gateway with extensible messaging integrations"），本机 agent 版图最高星仓，SYNTHESIS 钉版口径「openclaw=消息基础设施化」（onboarding/ONBOARDING.md L7）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **本机 star 之最且知识链最全**：393384★、图谱 4646n/8293e/16 层/15 步 tour、12 篇 explain 807 锚，是「讲透Understand队列」的队列 driver #1（讲透宇宙/05-侦/讲透Understand队列/openclaw/README.md L1-L3、L16-L17）。
- **消息基础设施化的分层范本**：Channels 管契约+准入+持久队列，Gateway 以 RPC 方法面驱动，agent-turn 是执行内核，模型后端全部插件化——读任何「多渠道接入 agent 网关」的通用框架（CAPABILITY.md b1，L67-71）。
- **持久 ingress 队列兑现"崩溃重启消息不丢"**：入队/claim/完成/失败/墓碑化，claim 三列一次 UPDATE，损坏载荷墓碑化而非静默丢弃（onboarding/ONBOARDING.md L36）。
- **能力萃取密度高**：CAPABILITY 终版 25 条（a9/b6/c2/d4/e4），13 条标「武器库」去向（CAPABILITY.md L7、L169-L175）。裁剪方法论样本：40 批硬预算白名单法 27478→967 文件（README.md L10）。

## 2 · 关键机制
- **chat.send 三段责任**：handler 只 owns「admission、ACK timing、detached dispatch handoff」三件事，头注释即架构声明；ACK 后 dispatch 拥有 turn，ACK 是所有权交接线（onboarding/ONBOARDING.md L38；CAPABILITY.md b3 L80-83）。
- **agent-turn 六阶段管线**：实际顺序 preflight→routing→content→会话准备+persist→delivery→admission→execution；**persist(:429) 在 delivery(:492) 前**——转录先持久化、出站目标后解析，崩溃后可恢复重投（explain/05-agent-turn执行内核.md L7；README.md 勘误 #1 L27；CAPABILITY.md L158-160）。
- **入站准入门控图**：路由门→发送者门→命令门→事件门→激活门依次裁决，产出单一 admission 四值 `drop`/`pairing-required`/`observe`/`dispatch`（onboarding/ONBOARDING.md L34）。
- **generation 代际热重载**：模块级单调递增 generation 号排辈，旧代际延迟回调自弃（`generation <= abortGeneration` 即弃）；5 个语义化错误类（取消/需恢复/无恢复 owner/过期密钥/被取代）按类型分流不靠字符串匹配（onboarding/ONBOARDING.md L50；CAPABILITY.md a4 L30-33）。
- **密钥 revision 快照 IfCurrent 双门**：预备时拍快照+expectedRevision，提交点双检 revision 仍匹配才动，永不部分应用——防 ABA 的标准解（CAPABILITY.md a5 L36-39）。
- **fd3 凭据传输**：密钥装 `secretInput: {fd: 3}`，env 只放描述符编号；randomBytes(32) 做 HMAC 指纹防串换，cleanup `fill(0)` 销毁缓冲——明文不进 env/argv/命令行（CAPABILITY.md a7 L48-51）。
- **表驱动方法目录**：RPC 方法策略集中一张追加式表，handler 由 90 个 family 懒加载器组装；重名 throw、有 handler 无表行启动即 throw（CAPABILITY.md a1 L12-13）。

## 3 · 已知问题与边界
- **图谱覆盖口径**：4646 节点只覆盖 967 个白名单分析文件（src/agents 全部与 ~4700 外围文件被裁），用图谱推断文件总数会严重低估（README.md L10、L23；onboarding/ONBOARDING.md #6 L88）。
- **scanner 在 TS monorepo 全空**：batchImportData 本仓 967 文件仅 1 边；决定性替代=TS Compiler API AST 解析+NodeNext `.js→.ts` 后缀映射（不映射则 238 条全假 unresolved）（README.md #7 L33）。
- **计数口径差一家族**：agent-turn-service 实 712 行非 618、动作词表实测 56 个非 57、GatewayRestartTransaction 实 18 方法非 17、core-descriptors.ts 实 764 行 361 方法行——凡引用计数先源码清点（README.md #1/#2/#4/#5，L27-L31）。
- **`*.test-utils.ts` 名不副实**：实为 vitest 套件非工具库，判据=是否直接依赖 vitest（vi/expect）；统计测试只 grep `*.test.ts` 会漏一整片（README.md #6 L32；onboarding/ONBOARDING.md #2 L84）。
- **DeepWiki 页数两口径**：INDEX 头自述「结构 62 页」，REPOS.tsv dw_pages=85——引言块采 REPOS.tsv（讲透CrossBorder/openclaw_openclaw/deepwiki/INDEX.md L4）。
- **@deprecated 会话 API**：loadSessionStore/saveSessionStore 改 SQLite 会话 API，legacy sessions.json 仅兼容层（onboarding/ONBOARDING.md #4 L86）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/openclaw/onboarding/ONBOARDING.md（8 节 10651 字 102 锚，含 15 步 tour 三档路线） |
| 消息可靠性核心链 | 同目录 explain/03-入站准入与ingress队列.md、04-chat-send主链.md、05-agent-turn执行内核.md |
| 热重载/重启恢复 | 同目录 explain/10-热重载与重启恢复.md |
| 可复用工程模式 | 同目录 CAPABILITY.md（a 工程模式 9 条+去向汇总表） |
| 章节全貌 | 讲透CrossBorder/openclaw_openclaw/deepwiki/INDEX.md（1 Overview/2 Gateway/3 Agent Runtime/4 Messaging Channels/5 Extensions） |
| 图谱元信息 | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/openclaw/.understand-anything/meta.json（commit f6126752、967 文件） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：讲透宇宙/05-侦/讲透Understand队列/openclaw/{README.md、onboarding/ONBOARDING.md、CAPABILITY.md、explain/05-agent-turn执行内核.md、explain/10-热重载与重启恢复.md}；讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md（openclaw 行）；讲透CrossBorder/openclaw_openclaw/deepwiki/INDEX.md；图谱 meta.json。共 8 件。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）；源件内嵌的仓内源码锚（如 `agent-turn-service.ts:429`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
