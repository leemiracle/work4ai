# VeriSafe Agent：逻辑护栏保卫移动 GUI Agent（MobiCom'25）

## 元信息

- **论文**：VeriSafe Agent: Safeguarding Mobile GUI Agent via Logic-based Action Verification
- **作者**：Jungjae Lee*、Dongjae Lee*（KAIST 共同一作）、Chihun Choi（高丽大）、Youngmin Im、Jaeyoung Wi、Kihong Heo（KAIST）、Sangeun Oh（高丽大）、Sunjae Lee†（成均馆，共同通信）、Insik Shin†（KAIST，共同通信）
- **venue**：ACM MobiCom 2025（香港 2025-11-04~08；DOI 10.1145/3680207.3765248；arXiv:2503.18492v2 [cs.HC]）；代码/数据集/开发者库开源（github.com/VeriSafeAgent）
- **本地 PDF**：`data/venues/pdf/mobicom/2025/0178-verisafe-agent-safeguarding-mobile-gui-agent-via-logic-based.pdf`（15 页，pypdf 全文通读，抽取质量良好）
- **系统定位**：叠在 GUI agent 之上的**事前（pre-action）形式化验证层**——自称首个把形式化验证引入 GUI agent；宿主为 M3A agent（GPT-4o），真机 Google Pixel 8

## 一句话与向外行解释

**一句话**：用 LLM 把自然语言指令**一次性**翻译成 Horn 子句式形式规约（specification），此后 agent 的每个动作由 App 内嵌状态钩子对照规约做**确定性规则校验**——关键动作（下单/发送）前置条件不满足即拦截并给结构化反馈；验证准确率最高 99.2%（LlamaTouch 子集），反馈使任务完成率 +90%~130%，LFM 仅编码阶段调用一次。

**外行版**：给"AI 操作手机"配一名铁面门卫。你说"7 点前订 R 餐厅，订不到就算了"，门卫先把这句话译成硬性检查清单（餐厅名=R、时间<19:00、无空位则放弃）；此后助手每次要按"确定"，门卫先照清单逐条打勾——差一条就拦下并告知缺哪条。门卫自己不"猜"（不用 AI 复核 AI），所以不会跟着 AI 一起犯糊涂，也不随任务变长而变贵。

## 问题（LFM 反思式护栏的三重失效 + 一个根问题）

1. **不可逆动作**：支付/发消息执行后无法撤销，post-action reflection 精度再高也无意义——必须事前拦截；
2. **前向评估悖论**：事前验证需预测动作效果，不比生成动作本身容易（"用更难的问题解更简单的问题"）——pre-action reflection 精度低（Challenge 子集 44%、误报率 72%）；
3. **误差复合 + 成本线性**：每步 LFM 验证使误差逐步累积、开销随步数 O(N) 增长（与 agent 本体相当 = 账单翻倍）；
4. **意图形式化鸿沟（根问题）**：传统软件验证吃"预定义形式规约"，GUI agent 面对的是即兴模糊的自然语言指令 + 动态 App 环境——如何现场形式化（C1/C2/C3 的源头）。

## 设计（四件套）

1. **Horn 子句 DSL**（§4.1，Datalog/Prolog 灵感）：指令 = specification = 若干 rule（`Pred∧…∧Pred → Objective|Done`）；state predicate 挂类型化约束（变量六类型：string/number/boolean/enumeration/date/time；算子 = ≠ ≃ > ≥ < ≤ ⊆ ⊈）；规则目标可作他规则谓词，天然编码步骤先后；`→Done` 编码终态（含"订不到就什么都不做"分支，R1/R2/R3 三规则示例）；
2. **开发者库**（§4.2）：App 开发者 `defineState()`（JSON）声明状态谓词（每状态约 5–10 LoC），用 `VSAOnClickListener` 包装器在**原事件处理器执行前**返回"预期状态更新"——pre-action 拦截点（不可逆动作先验证再放行，也免于"撤销错误输入"）；异步结果（网络回调）走 post-action 触发器补更新；粒度由开发者控制（验证有意义检查点而非每个原子动作，如"整个地址提交"才算一步）；
3. **Intent Encoder（autoformalization）**（§5.1）：GPT-4o 单次把指令 + 候选状态谓词编成 spec，双重自纠错——规则化语法检查（变量类型 vs 算子不符即打回重译）+ 解码式语义检查（decoder LFM 把 spec 译回自然语言，checker LFM 与原指令比对）；experience-driven encoding 缓存历史成功 spec 的谓词并优先复用，缩小候选空间；字符串等价用 text-embedding-3-small 余弦相似度、阈值 0.7；
4. **两级 Verifier + 结构化反馈**（§5.2/§6）：**谓词级**（每次状态更新即查，失败→回滚更新 + soft feedback；agent 坚持重复同一动作则放行——容忍"买 3 个苹果逐个加"的中间态）vs **规则级**（改造 GUI agent 的 prompt 让其给动作自报 critical 标记；critical 动作须整条规则全满足才放行，否则 hard feedback 拦截且重复也不放行）；另有 roadmap feedback 把 spec 反译为"还缺哪几步 + 已到哪步"的导航文本。

## 评估（要点，只写读到的数字）

- **数据集**：300 条指令（Correct/Wrong 各 150）；125 条抽自 LlamaTouch + 25 条自建 Challenge（9 app，平均 19.16 步/最长 40 步 vs LlamaTouch 平均 5.67 步）；18 个商业 App；闭源 App 的状态谓词/转移由作者**人工标注**充当开发者库替身；
- **验证准确率**（图 5，Accuracy）：LlamaTouch：Pre-action 反思 73.2 / Post-action 86.0 / VSA-Cold 95.6 / VSA-Warm 99.2；Challenge：44.0 / 62.0 / 88.0 / 94.0（摘要口径 94.33–98.33%、超出 LFM 基线 16.33–30.00 个百分点、引言另报 FP 1.3%/FN 0.3%）；
- **谓词翻译错误**（表 1）：Overall missing Cold 76/250 → Warm 24/250（LlamaTouch），Challenge 24/50 → 14/50；Superfluous 7 → 0；Critical missing 10/250 → 3/250；Constraint mismatch 8 → 4；
- **Majority-at-N**（Challenge 50 条，N=1→9）：Pre 恒 44、Post 62→58 几乎不涨；VSA-Cold 88→96、VSA-Warm 94→100——spec 的多谓词结构使多数投票对消随机性特别有效，但代价是 N 倍编码调用；
- **反馈救活率**（25 条 Challenge，M3A 裸机 10/25=40%）：两种反思法救活 **0/15**；VSA-Cold 9/15（60%）、VSA-Warm 13/15（86%），对应完成率 +90%/+130%；剩余 2 例败于反常规 UI（时钟 App 要求"143000"式连排时间输入）；
- **时延/成本**（图 8，横轴 0–40 步，时延轴至 250s/成本轴至 $6）：反思法线性增长（论文述：与 GUI agent 本体相当，总成本近乎翻倍）；VSA 近常数（LFM 仅编码一次），微小上坡仅因长指令 spec 更复杂；另述 >10 步任务本身即 >$1、近 1 分钟；
- **开发者负担**（§8.5，18 App 估算）：平均 58.77 谓词/App ≈ 437 LoC；全量 1,058 谓词、实验中 51%（540）被激活；Google Tasks 22 vs Instagram 81 / X 91 / Facebook 72（复杂度正相关）。

## 批判性评估（Reviewer#2 视角）

- **"确定性"只覆盖后端**：前端 autoformalization 仍是 GPT-4o 单次概率调用——spec 错则全链错，且作者自认错谓词可让任务**整体停摆**（比反思法 1–3 步可恢复的误伤更致命）；冷启动 VSA-Cold 在 Challenge 仅 88%，与 Warm 的 94% 之差即谓词记忆缺口，而记忆构建又依赖 Cold 先跑通（§10 自认瓶颈，用户反馈回填仅为提案）；
- **评估者双重身份**：闭源 App 的"开发者库"由作者人工标注、谓词 ground-truth P_GT 亦作者手工构造——护栏作者同时出考卷；真实采纳需每家厂商自愿写 ~437 LoC，论文的三条缓解（模板化/复用既有状态管理/只做安全关键谓词）均无实验支撑；
- **信任锚藏在被守护者身上**：规则级硬拦截依赖**改造 agent prompt 让其自报 critical**——agent 漏报（或被注入指令诱导漏报）时不可逆动作退化为仅有 soft feedback（重复即放行）；criticality 判定本身未经任何验证；
- **基线窄 + 样本小**：仅比两种 GPT-4o 反思法，未比 constrained decoding/守护分类器/动作白名单等工程方案；反馈救活实验仅 25 条指令（15 个失败样本）；成本结论绑定 2025 年 GPT-4o 牌价。

## 与知识库关联

- **端侧 GUI agent 三部曲**：[autodroid-mobicom24.md](autodroid-mobicom24.md)（UTG 图记忆）/ [mobilegpt-mobicom24.md](mobilegpt-mobicom24.md)（函数调用式分层记忆）解决"做得动"，VeriSafe 补第三面"做得对"；血缘直接——MobileGPT 一作 Sunjae Lee 即本文共同通信（同 Insik Shin/Sangeun Oh 阵营，KAIST×高丽大），本文引 MobileGPT 为 [6]；
- **护栏哲学对照**：[meshagent-sigmetrics26.md](meshagent-sigmetrics26.md) 用"领域不变量→约束"收窄生成+校验空间、低置信**弃答**；VeriSafe 用"逐条指令→Horn 子句"运行时**硬校验+反馈导回**。同属运行时逻辑约束路线（vs 训练时约束内化），分叉在约束粒度：MeshAgent 一套不变量管全域（省适配），VeriSafe 每指令现编 spec + 依赖 App 方供状态语义（换精度）；
- **TOPICS T6（意图/自动化）**：autoformalization 是"意图翻译"的最严格形态；**T1（协议/状态机）**：开发者库 = App 行为的状态机形式化（状态谓词 + 转移触发器），运行时对照规约的监控属 runtime verification 谱系（论文 §2 自引 LTL/自动机/SMT）；
- **与 Mooncake 的哲学共振**（[mooncake-fast25.md](mooncake-fast25.md)）："宁可拒绝、不可出错"的准入控制前移到不可逆动作执行前——goodput 式思维在端侧安全面的投影。

## snowball 待读清单

- **Autoformalization with LLMs**（Wu et al., NeurIPS 2022，本文 [17]）——整套方法的技术源头；
- **SELP / SafePlan / Plug in the safety chip**（本文 [20][21][19]）——机器人域 LTL 安全约束先行工作，对照"预定义安全约束 vs 即兴指令现场形式化"；
- **LlamaTouch**（UIST'24，本文 [15]）——数据集母体 + 移动 UI 自动化测试床；
- **AndroidWorld / M3A**（本文 [12]）——宿主 agent 与动态基准环境；
- **AppAgent v2 / Mobile-Agent-v2**（本文 [16][8]）——两种反思基线的原论文（pre-/post-action reflection 出处）。

## 实验扩展设计（挂 labs/T6，E 级草案）

**E-VS1 spec 损伤→验证失效的传导律**（stdlib + 其开源数据集，无 GPU）
- 假设 H1：验证失效主要由 **critical 规则**上的谓词翻译错误传导，soft 层谓词错误的边际影响小；
- 方法：复现验证管线，对 spec 做受控变异（删谓词/改约束/加冗余，按 critical 与否分层注入），测 FN/FP 随变异类型与位置的弹性曲线；
- 判据/证伪点：若 soft 层错误同样显著抬升 FN，则"两级验证隔离错误"的设计宣称被证伪——autoformalization 自身需要第二个验证器（spec-of-spec 问题）。
**E-VS2 critical 自报信任锚的攻击面**（Android 模拟器/WSL2）
- 假设 H2：去掉或伪造 agent 的 critical 自报标记，不可逆错误动作的拦截率显著塌缩；
- 方法：改造 M3A prompt（漏报/全报/注入诱导三种模式），在 Wrong 子集上测 block rate——把论文"信任 agent 自报"的隐含假设变成可测量；
- 判据/证伪点：若谓词级 soft + roadmap 仍拦截 >80%，设计鲁棒；若塌缩，信任锚必须从 agent prompt 移到开发者库侧（如按动作类型白名单定 critical）。
**E-VS3（远期）冷启动记忆的用户反馈引导**（论文 §10 自提方向的定量版）
- 假设 H3：以"任务成败"用户反馈为 ground truth 回填谓词记忆，比 VSA-Cold 自然成功更快收敛到 Warm 水平；
- 方法：LlamaTouch 回放 + 合成用户（按混淆矩阵采样反馈），对比 k 条指令内 Challenge 准确率的爬升曲线；
- 判据/证伪点：若反馈通道收敛不快于 Cold 自然成功，则 Warm/Cold 差距并非记忆效应而是指令分布效应——动摇 experience-driven encoding 的价值叙事。
