# 05 · pm-ai-shipping：AI 交付治理包（2 技能 + 5 命令，全仓反差最大的插件）

## 角色定位

面向「对 AI 生成代码负责的 PM 与创始人」的交付治理套件——vibe coding 时代的新问题域：AI 写代码快但不留意图记录（who may do what / secrets 在哪），代码「内部一致」却可能完全偏离本意。本插件的可复现方法论：先把意图写成文档，再审「文档说的」与「代码做的」之间的差距。这是 9 插件中唯一带明确时代标签的（plugin.json 描述直指 "vibe-coded app"），也是技能/命令比最反差的（2 技能配 5 命令——价值在流程编排而非知识堆积）。图谱 L08 层 4 节点。

## 内部结构

仅两个技能，各自是一份完整方法论。**shipping-artifacts**（79 行）：定义「可评审文档集」——每个应用必备的核心五件（architecture / flows / permissions / variables-secrets / test-coverage map）+ 按需追加的条件件（emails / cron / SEO / 内嵌 agent 自动化），并规定每份文档必须捕捉什么、评审人怎么用。**intended-vs-implemented**（41 行，全仓最短技能却最锋利）：五步法——①读 /documentation/*.md 建立意图基线（把文档当待验证的 claim 而非证明）②收集实现证据（cited file and line，"probably handled upstream"不算证据）③逐边界比对（server 端每条路径都要有 enforcement point，注释说 admin-only 必须代码核实）④按「是否跨界」分级（跨 trust/cost/data/tenant 边界才算数，化妆性漂移丢弃）⑤禁手挥式发现（每个 finding 必须同时引用文档侧与代码侧证据+攻击者/受害者+具体修法）。5 命令：/ship-check 总编排 + document-app / derive-tests / security-audit-static / performance-audit-static 四专科。

## 外部连接

/ship-check（76 行）六步序列把它们串成流水线：L24-26 Step1 先保证系统文档在位（缺则跑 /document-app），套 shipping-artifacts 技能定「意图基线」；L28 Step2 wire agent context；L32-34 Step3 安全审计显式调 intended-vs-implemented 技能对照 permissions/flows/architecture 三文档；L36 Step4 性能审计；L40 Step4.5 derive-tests 把意图转测试覆盖图（存量测试/建议测试/未验证缺口三分+unit/guarded-live/manual 标注）；L44 Step6 汇编 shipping packet（文档清单/agent 上下文/测试覆盖/安全摘要四节模板，L47-58）。这是 pm-skills 内最完整的「质量门」设计，与 marketplace.json:62 的插件描述一字对齐。

## 数据流

治理流单向递进：代码仓 → /document-app 逆向工程出 /documentation/*.md 意图层 → 意图层同时喂三条审计线（安全：信任边界映射+自我反驳每个发现，只报有证据的；性能：过度取数/缺索引/缓存机会按 effort×impact 排序；测试：意图→覆盖映射）→ /ship-check 汇编 shipping packet 交人类评审。关键依赖序：intended-vs-implemented 的 README 明言「文档缺席本身就是第一个 finding——你无法审计从未记录的意图」（`pm-ai-shipping/skills/intended-vs-implemented/SKILL.md:16`），所以文档必须先行，审计命令都设计为可单跑但推荐先 /document-app。

## 设计决策

三个高级取舍：①**「意图差距」作为差异化定位**——linter 扫不出这类 bug 因为它没有意图模型（`pm-ai-shipping/skills/intended-vs-implemented/SKILL.md:10` "A linter scans code in a vacuum"），作者直言这是 commodity 工具无法复制的护城河；②**反幻觉审计纪律**——"self-refute every finding"（README 命令描述）与「引用不了两侧证据就降级为待调查问题而非发现」（SKILL.md Method 第 5 步）直接把 LLM 审计的误报风险编码成流程约束，与学术界的 self-verification 思路同构；③**双发现的非对称处理**——documented-but-unenforced 是 finding 要排级，undocumented-but-enforced 通常无害但要标记（文档过期会削弱下一次审计，`pm-ai-shipping/skills/intended-vs-implemented/SKILL.md:37-39`）——精细的元认知。

## 新人提示

这是全仓最值得整篇精读的插件：intended-vs-implemented/SKILL.md 41 行是方法论写作范本（Purpose 用反例立论/Context 讲前置条件/Method 五步可执行/What counts 定边界/Notes 处理边角）。即便不做 AI 交付审计，其「意图先文档化、审计对照文档、发现必须双侧引用」三原则适用于任何 LLM 辅助审查场景。若在自己的仓上试用：先 /document-app 看逆向出的 permissions.md 质量，再 /security-audit-static 感受证据级审计与普通 code review 的差别。注意两个技能被五命令共享依赖，重构需全链看影响。
