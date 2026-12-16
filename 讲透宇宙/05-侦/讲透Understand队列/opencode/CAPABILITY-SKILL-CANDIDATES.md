# opencode 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节。格式对齐 UCCL 先例。
> 评分口径：配方完整性（拿来即用）×可迁移广度（离开本仓还有多少场景）×实证强度（锚与现场计数）。

## 9/10 直列

### 1. LLM 多厂商四轴适配配方（源自 a1，配 b5 正则库）
- **完整配方**：①把「接一家厂商」分解为 Protocol（API 语义）/Endpoint（发到哪）/Auth（怎么认证）/Framing（怎么切帧）四正交轴，公共请求对象在 compile 边界一次性下降成协议体；②`route.with(patch)` 不可变补丁让差异只出现在 patch 里；③纯兼容厂商进 profile 表（一行两字段：provider+baseURL），带 auth 怪癖的走独立文件复用同一协议；④宪章钉死——新 route 不符合四轴模型就写专用构造器，不提前加宽公共面；⑤配套翻译层：19+1 条溢出报错正则（逐厂商标注）+ Usage 双口径换算（总量直传、差值派生、Math.max(0,...) 防负）。
- **为什么 9/10**：opencode 用这一套让 9 家 OpenAI 兼容厂商零 fork（openai-compatible-profile.ts:6-16 一张表）、5 家协议各自独立实现（openai-chat/openai-responses/anthropic-messages/gemini/bedrock-converse），新厂商=加一行数据；宪章原文在 client.ts:304-316。任何自建 LLM 网关/评测框架/agent harness 接多厂商第一天就该按这个骨架搭，晚搭一天重构成本翻一倍。
- **落点**：新 skill `llm-provider-adapter`（或并入现有 infer/api 类 skill 作「多厂商接入」节）；正则库从 error.ts:24-44 直接抄（出处 badlogic/pi-mono 已标注）。

### 2. doom-loop 检测三行防线（源自 a3）
- **完整配方**：每次工具执行完取最近 3 个消息 part，判定 `every(part => part.type==="tool" && part.tool===name && status!=="pending" && JSON.stringify(part.input)===JSON.stringify(currentInput))`——全中即挂起权限请求（permission:"doom_loop"，支持 always 记忆豁免）；阈值常量 3，默认策略 ask。
- **为什么 9/10**：三个原子条件（processor.ts:425-438）比「调用计数+时间窗」精确得多——同名同参才触发，合理重试（参数在变）永不误伤；实现不到 20 行，任何 agent loop 今天就能加；opencode 把它接进权限系统而非硬 abort，用户可以一键放行（agent.ts:108 默认 ask）。我们自己的 mini_claude/cs-ai-agent 引擎都是直接消费者。
- **落点**：并入 harness-engineering skill 新增「loop 防呆」节（MR 系列的 loop 三要素补执行侧防线）；或 agent-development skill 的 Agent 循环章。

### 3. edit 九级渐进替换链（源自 a4）
- **完整配方**：九个 Replacer 按序尝试、任一级唯一命中即止——Simple（精确子串）→LineTrimmed（行级 trim）→BlockAnchor（首尾行锚+中间行 Levenshtein，单候选阈值 0.0/多候选 0.3）→WhitespaceNormalized（空白折叠）→IndentationFlexible（去公共缩进）→EscapeNormalized（反转义 \n\t）→TrimmedBoundary（整体 trim）→ContextAware（首尾锚+50% 中间行命中率）→MultiOccurrence（yield 全部精确命中交 replaceAll）；统一后处理：indexOf!==lastIndexOf 视为多匹配继续、全 miss 报「找不到或多匹配」二选一错误；写入在 Semaphore 文件锁内+保留 BOM+检测行尾风格。
- **为什么 9/10**：这是「LLM 输出不可靠但目标可验证」场景的最完整公开解法（edit.ts:681-691 数组+各实现 711 行），opencode/gemini-cline 系工具编辑成功率的护城河本体；链序即语义优先级的设计（精确永远最先）可平移到 SQL 修复/JSON 修复/路径修正一切 fuzzy-match 场景。
- **落点**：新 skill `edit-tool-fuzzy-match`（算法群+阈值+锁语义完整可抄）；impl-from-scratch 类任务的最佳候选题之一。

### 4. cache-policy 三断点经济学（源自 a2）
- **完整配方**：默认 auto 恰打三个断点——最后一个 tool 定义、最后一个 system part、最后一条 user message；判据=回合内多轮 tool 往返时这三样是稳定前缀；成本账写死在注释（Anthropic 5m 写 1.25x/读 0.1x，5 分钟内复用一次即回本）；协议白名单（RESPECTS_INLINE_HINTS）挡掉隐式缓存协议避免无效标注；手放 CacheHint 优先、auto 只填空。
- **为什么 9/10**：一句话可执行（"在回合内不变的最后一样东西上打断点"）、违反即亏钱、适用一切走显式 prompt-cache 的 harness（Anthropic/Bedrock 系）；opencode 把经济学论证与白名单机制都写成代码级事实（cache-policy.ts:18-42），是少见的「决策依据可审计」的缓存实现。
- **落点**：并入 prompt/api 类 skill 的缓存节；一份独立武器卡「断点经济学」。

### 5. cassette 录制回放测试学 + 期望名静态推导（源自 b4+c2）
- **完整配方**：①HTTP/WS 交互抽象成 Cassette（version 字段防 schema 漂移）；②RECORD=true 本地录制（内置 secret 扫描，命中 UnsafeCassetteError 拒写）③CI 无磁带自动 test.skip 不挡流水线、回放时请求不匹配磁带即 transportError（防假绿）；④磁带名三态派生（显式名 > `{provider}-{protocol}/{kebab(target)}-{scenarioId}` > kebab(测试名)）+ Set 防重名；⑤活性审计静态化——按命名规则求期望名集合，盘上磁带不在集合内=遗留（本仓 40 枚中 23 枚两代断代死数据，全靠此法判明而不跑一次测试）。
- **为什么 9/10**：LLM 集成测试去网化的完整闭环（recorded-runner.ts:44-100+recorded-golden.ts:40-77+cassette.ts:41-59），四个痛点（费钱/泄漏/假绿/死磁带）各有对应机制；期望名推导法可平移到一切 fixture/快照资产的活性审计。我们 agentbook 实验线（llm_json 三级加固同族场景）是直接消费者。
- **落点**：新 skill `cassette-testing`（或并入 ml-experiment 的「LLM 测试」节）；understand 流水线 explain 阶段可用 c2 推导法判 fixture 活性。

## 8/10 观察（未达直列，留档）

- **工具三层门控**（a5）：无条件+flag 门控+模型级互斥的模式清晰，但抽象成配方需要先抽 registry 接口，暂留仓内参考。
- **executor 单一词源三通道脱敏+抖动重试**（a6）：词源单一化是好纪律，但正则表要按业务扩充才算完整配方；重试三常量（500ms/×2/10s 封顶/±20% 抖动）可直接抄。
- **Usage 双口径代数**（b5 后半）：「总量直传、差值派生、消费方永不减法」三句是好心智，但体量撑不起独立 skill，并入候选 1 的翻译层。
- **Effect Service/Layer 组合学**（b1）：54 层 mergeAll+全局 memoMap 是读懂 Effect 生态的钥匙，但受众限 Effect 栈，先作纯认知卡。
- **invalid 伪工具（错误即反馈通道）**（a4 姊妹）：InvalidArgumentsError 当协议不当异常的思路极佳，实现仅 13 行（invalid.ts:9-21），可在写 agent 工具系统时随手用，不必成卡。
- **workspace exports AST 重扫+named 键陷阱**（c1）：understand 流水线 TS 仓专用，对我们自己的吞吐质量是 9/10，但按通用性评 8/10——已建议进 pipeline-bin DISPATCH-TEMPLATE 的 TS 特例条款。
- **死资产三重判定法**（d2）：考古利器（本仓三枚全中），但更接近分析规程而非工程配方，适合并入 repo-scan/code-review 类 skill 的审计清单。
- **双写迁移读法**（d1）：TODO(v2) 四处双写=迁移期路标，读法有价值但场景较窄，留档。

## 汇报线

五条 9/10 候选已列完整配方与落点（四条建议新 skill、一条建议并入 harness-engineering）；CAPABILITY.md 是完整五类 22 条底账。
