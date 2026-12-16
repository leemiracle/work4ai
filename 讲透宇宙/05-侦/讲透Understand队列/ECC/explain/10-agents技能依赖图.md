# 10 · .agents 技能依赖图——openai.yaml 调用契约与跨 harness 副本漂移

## 一、角色定位

`.agents/skills/` 是 ECC 的"工作流技能双 harness 镜像"层：33 个技能目录（`ls` 实测），每个都是 `SKILL.md` + `agents/openai.yaml` 成对（`find .agents -name openai.yaml` 恰 33 个）。它服务的是 Claude Code 之外的 agent 生态——openai.yaml 是给 OpenAI 侧 harness 读的界面声明，让同一张技能卡在两个世界有各自的入口。图谱把这层收为 L14（68 文件、69 节点：35 document + 34 config，config 含 33 个 yaml 加 `.agents/plugins/marketplace.json`）。这一层的特殊价值在于：**它是仓内唯一有真实 skill-to-skill 依赖边的技能域**——skills/ 大目录的技能引用全在 prose 里（组 1 已钉版），而 .agents 的 38 条 depends_on 边让"技能生态结构"第一次可计算。

## 二、内部结构

**openai.yaml 是七行调用契约**。以 mle-workflow 为例（.agents/skills/mle-workflow/agents/openai.yaml 全文 7 行）：`interface` 三件展示元数据（display_name:2/short_description:3/brand_color:4）加 `default_prompt:5`，`policy.allow_implicit_invocation:7`。33 个 yaml 高度同构：default_prompt 清一色 `Use $<skill-name> to ...` 句式且都在第 5 行（grep 实测 33/33），`$skill` 前缀是跨 harness 调用语——用户在对话里打 `$mle-workflow` 即触发；allow_implicit_invocation 33/33 全 true（模型可在判定相关时隐式调用）；brand_color 有 21 个去重值（x-api 用 #000000、brand-voice 用 #0EA5E9）。marketplace.json（.agents/plugins/marketplace.json:1-21）把这包注册为本地插件 "ecc" v2.0.0，installation AVAILABLE、authentication ON_INSTALL。

**依赖图的枢纽是 brand-voice**。38 条 depends_on 的入度排行（图谱实测）：brand-voice 5 条（article-writing/content-engine/crosspost/investor-outreach/x-api 五方指向它）、content-engine 4、x-api 与 verification-loop 各 3。内容生产簇是全图最密的部分：{content-engine, crosspost, x-api} 构成完全三角（互指六条边全在），再共同汇入 brand-voice——一张"素材→风格化→分发"的出版管线拓扑。文档级补边有两条：brand-voice→references/voice-profile-schema.md 与 frontend-slides→STYLE_PRESETS.md（documents 边，各自技能的附属规格文件）。

**mle-workflow 是出度之王（11 条）**，且这 11 条边揭示了一个精细事实：图谱边并非来自 prose 的 Related Skills。SKILL.md:28-34 的 Related Skills 列了 11 个名字（python-patterns/python-testing/pytorch-patterns/eval-harness/ai-regression-testing/database-migrations/postgres-patterns/clickhouse-io/deployment-patterns/docker-patterns/security-review），但其中 9 个不存在于 .agents/skills/（只有 skills/ 大目录里有），扫描器只对域内目录建边；真正的 11 条边（api-design/backend-patterns/dmux-workflows/documentation-lookup/e2e-testing/eval-harness/product-capability/security-review/strategic-compact/tdd-workflow/verification-loop）全部来自 :42-63 的 "Reuse the SWE Surface" 大表——20 行映射表把每个 SWE 工作流面（plan/tdd-workflow/code-reviewer 直到 strategic-compact/dmux-workflows）对应到 MLE 用法。两个"11"只有 eval-harness 与 security-review 交集，读图时别混为一谈。

## 三、外部连接

这层的存在意义就是**跨 harness 分发**，而分发副本的漂移是本层最重要的实证。仓内有四个 harness 技能目录：.claude/skills 1 个、.cursor/skills 10 个、.kiro/skills 43 个、.agents/skills 33 个（`ls` 实测），成员各不相同。钉版案例是 everything-claude-code 双副本：.claude 与 .agents 各 442 行（wc 实测），diff 输出 28 行、实质 8 处 16 行变更——①name 字段分叉（.claude 版 :2 是 `everything-claude-code-conventions`，.agents 版 :2 是本名）；②:307 节标题 .claude 版还是 "Add New Command"（commands-first 旧世代），.agents 版已改 "Add New Workflow Surface"；③:314-315 的操作顺序 .claude 版先建 `commands/{command-name}.md` 再选配 backing skill，.agents 版倒过来"先建 canonical skill，仅遗留兼容才加 command shim"（skills-first 新世代）。漂移不止这一对：.cursor/skills/article-writing/SKILL.md（85 行）比 .agents 版（78 行）多出 `origin: ECC`（:4）与整节 "Voice Capture Workflow"（:26 起），而 .agents 版 :8 的文案更激进（"not an LLM smoothing itself into paste"）——同步滞后是系统性的，读任一副本都要意识到它不是权威源。

## 四、数据流

一次跨 harness 调用的完整路径：用户（或模型经 allow_implicit_invocation 自行判定）发出 `$content-engine` → 目标 harness 解析 openai.yaml 的 default_prompt 得到标准触发句 → 加载 SKILL.md 正文 → SKILL.md 的 Related Skills 指向协作面。两条典型管线在图上清晰可见：**出版线** article-writing/investor-outreach → brand-voice（风格档案由 voice-profile-schema.md 约束）→ content-engine → crosspost + x-api（多平台分发+社媒信号）；**工程线** product-capability → tdd-workflow/verification-loop（计划→测试→验证闭环），mle-workflow 则站在工程线顶端把 11 个面编织成 ML 生产检查单。依赖方向总体是"内容技能依赖风格与分发，工程技能依赖验证与计划"，无环。

## 五、设计决策

- **调用契约与知识分离**：SKILL.md 装"何时用+怎么用"，openai.yaml 装"怎么被调用"（名字/颜色/触发句/隐式策略）。七行契约刻意极简——这是把 harness 差异隔离到最小表面积的做法。
- **隐式调用全开是激进取舍**：33/33 allow_implicit_invocation: true 意味着模型可自主决定加载任何技能，信任模型判断、省用户点名成本，代价是误触发面扩大；配合 default_prompt 的窄任务描述（每句只描述一个动作）来兜底。
- **依赖图暴露策展层与 prose 层的裂缝**：mle-workflow 的 prose 推荐（skills/ 大目录技能）与图谱边（.agents 域内技能）是两个世界——harness 分发边界切断了知识引用，想要全生态视角必须手工合并两套清单。
- **副本漂移无治理**：四个 harness 目录间没有同步机器（diff 靠人），.claude 副本停在 commands-first 世代就是证据。对比 install-targets/ 11 适配器从清单生成脚手架的声明式路线，.agents/.cursor/.kiro 这批静态副本是前声明时代的遗产——也是 v2 安装器想取代的东西。

## 六、新人提示

研究技能生态先跑两条命令：`grep -h default_prompt .agents/skills/*/agents/openai.yaml` 看 33 个调用语的全貌，再从图谱 depends_on 边入 brand-voice 开始读出版簇。三个坑：①判断一个"引用"是否真依赖，看两端是否都在 .agents/skills/ 内——prose 里的跨域引用（如 mle-workflow 的 python-patterns）没有边也不该有；②一切跨 harness 副本先 diff 再引用，.claude 版 everything-claude-code 的 name 与工作流都是旧世代；③`$skill` 语法只在 openai.yaml 消费者的 harness 里有效，Claude Code 侧的等价物是插件技能自动加载，两套机制别混写文档。想知道某个技能"属于哪个世界"，看它有没有 agents/openai.yaml——有就是双镜像公民，没有就是 skills/ 单侧资产。
