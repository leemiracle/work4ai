---
unit: card-p4a-zju-agent-platforms
title: P4a ZJU-REAL 四仓机制模式卡
type: card
source: projects/p4a-zju-agent-platforms.md
level: 工程
topics: [ZJU-REAL, HugAgentOS, Polaris, ageval, Easel, 自进化审计, 记忆管线, 评测隔离, 发布闸]
related: [card-p4b-zju-gui-agent-rl, audit-deepseek-harness, card-p3-understand-framework-compare]
---
# ZJU-REAL 四仓平台化谱系：自进化 harness／科研立法平台／评测框架／社媒工作台
学术组四条平台型产物的机制深读卡：HugAgentOS（自进化 agent harness）、Polaris（科研 agent 平台）、ageval（评测框架）、Easel（OpenClaw 上内容工作台），给设计与审计 agent 平台的人当机制字典。

## 根本价值
四仓拼成完整谱系「跑 agent 的底座 → 管 agent 纪律的平台 → 评 agent 的尺子 → 把 agent 塞进真实业务的终端形态」（L9），共同回答：当模型能力给定，让 agent 把事做完且可信的工程层长什么样（L9）；全部锚经主会话逐行验收、更正后 247 锚 0 越界（L262），自带 6 条文档 vs 源码勘误（L231-238）。

## 关键结论
- HugAgentOS 自进化审计的底座是 AssetBundle：每次 run 把 7 类资产钉死成 content-addressed 快照，变更检测退化为 bundle_id 字符串比较（L27）；IR 第一道闸做安全不做质量：扩权/跨 scope/改源码/绕审批的候选在人看到之前就被拒（L28）；风险三档 low=replay、medium=+shadow、high 还要 canary＋human_approval（L28）。
- 记忆层只存程序性记忆（怎么做）、不存事实，无 fact extractor 兜底：「事实从写入那一刻就开始腐烂」（L38）；所有写入 infer=False 绕开 mem0 自带抽取，否则已蒸馏规则被「成功写入零条」、结构性不可见（L39）；verified correction 只认双证据链（显式失败→用户改方法→之后成功），裸重试刻意不算（L40）；关键词门已撤——「regex 在模型看到这轮之前就替它决定了这轮没有可学的东西」（L41）。
- 自主循环 maker≠checker：需求账本 feature_list.json 由 driver 独占、worker 不能增删改（L48）；driver 亲自跑 check_cmd 机器检查（exit 0＝客观达成、worker 作弊不了）、只读 reviewer 亲验真实产物不信自报（L48）；审批三档 ask/auto/full，auto 档下 delete/cron_delete 仍要停下来问（L49）。
- Polaris 用确定性代码压缩 LLM 活动范围：护栏写死在代码里、prompt 与 skill 都不可覆盖（L100）；「LLM 永远不编写 shell 命令」＋「每条远程命令都来自固定模板白名单」（L100）；Sextant 判定链确定性短路——检查第一个失败即断、不发 LLM 调用（L81）。
- Polaris 预算哲学＝花在进展上：token 预算耗尽时 wrapup 收尾步仍放行、其余待办标 obsolete，几小时已完成的工作变成可交付物（L94）；重规划按错误签名限次、签名变了计数清零（L96）；golden transcript＝fake LLM＋SQLite 确定性重放、字节级比对、CI 只比对永不录制（L102）。
- ageval 评测可信度来自结构性选择：gold 隔离——evaluation/ 参考材料在 run 阶段不挂载（L134）；PASS/FAIL 只能经 bind_evaluation（L135）；凭据即定位符、invoke 时投影、明文永不进 result/trajectory（L136）；无 mock executor 当证据、skipped 不是 pass（L164）。
- Easel 闸门软硬分层：发布闸 reviewed is not True 直接 raise（L181）；tool-budget 预扣制：限额执行前同步预扣、失败也消耗、同 run 重试不重置（L180）；content_guard 敏感命中 exit 7 硬拦、persona_gate 只 warn 永不阻断（L182）；Codex 自动审批白名单封死注入向量（L183）；公众号接入默认 Playwright 扫码会话，发布链只到建草稿、文章「只发草稿箱，不自动群发」（L185）。
- 可信度与红线：主会话验收通过、就地更正 53 组（L260）；Polaris 钉死 claude-opus-5、Easel 默认 OpenClaw——本机成本红线不能直接跑、只作设计素材（L280）。

## 去哪查
- L1-5 头部：写作口径＋四仓 HEAD
- L7-15 0 图景：四平台谱系＋覆盖清单
- L17-65 1 HugAgentOS：定位 L17-21／自进化 L23-32／记忆管线 L34-44／loop 与权限 L46-51／交互面 L53-57／开发纪律 L59-63
- L69-121 2 Polaris：定位 L69-73／Voyage L75-83／人在回路 L85-90／预算 L92-96／代码闸 L98-103／执行隔离 L105-111／文件记忆 L113-115／纪律 L117-119
- L125-170 3 ageval：定位 L125-129／Attempt 隔离 L131-138／八插件 L140-152／评测坑 L154-160／纪律 L162-168
- L172-192 4 Easel：定位/架构/九机制/纪律
- L194-211 5 横向对照 D1-D14；L213-229 6 启示 15 条；L231-238 7 勘误 6 条；L240-246 8 未覆盖；L248-253 回执；L258-281 验收记录

## 何时来查
- 问「自进化 agent 怎么治理/审计」→ L23-32
- 问「agent 记忆系统的入库门槛怎么设计」→ L34-44
- 问「评测框架怎么隔离被评 agent」→ L131-152
- 问「四仓在某设计维度（D1-D14）各自做法」→ L194-211；要可抄的设计决策 → L213-229

## 局限与勘误
- 勘误 6 条（L233-238）：「逐条确认才生效」与记忆层不符——卡片报已写入、写入门是用户级开关（L233）；mem0 封装实在 procedures.py 而非 source map 指的门面（L234）；ageval 两文档 CLI 清单互不全（L235）；技能徽章 113 实测 118（L236）；openclaw.json5 模板自声明漂移（L237）；identity.md 注入层级两文档不一（L238）。
- 验收提醒（L277-279）：引用 README 徽章/文档清单/配置模板前先对树（L278）；memory.md 实现文件指针不可直接引用（L279）。
- 未覆盖（L240-246）：四仓 git 历史、测试、CI 均未读（L246）；各仓深层实现（frontend/packages/kernel/prompt/阶段代码/118 个 SKILL 内容）均未读（L242-245）。
