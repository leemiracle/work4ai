# blader_humanizer 图谱导览（ONBOARDING）

## 1. 这个仓库是什么

本仓是 **humanizer**——一个 Claude Code / OpenCode 双端的 Claude 人格化写作 skill 包：输入 AI 味浓重的文本，输出"像活人写的"文本。它由 blader（Skill Rediscovery 作者）基于 Wikipedia 的 "Signs of AI writing" 指南（WikiProject AI Cleanup 维护）蒸馏而成，方法论出处明确（SKILL.md:580、README.md:83、SKILL.md:24）。

仓库的特别之处在于**形态**：全仓只有三个 Markdown（外加 MIT 许可证，被 .understandignore 合理裁掉），没有一行可执行代码——SKILL.md 的提示词本身就是产品（AGENTS.md:25 "The prompt below the frontmatter is the product"）。三个文件构成一个三角文档系统：

| 文件 | 行数 | 角色 | 一句话定位 |
|---|---|---|---|
| SKILL.md | 582 | 运行时本体 | 唯一事实源（AGENTS.md:11），frontmatter+560 行编辑器提示词 |
| README.md | 197 | 人类界面 | 安装/用法/30 模式速查表/版本史 |
| AGENTS.md | 25 | 维护契约 | 给 AI coding agent 立的同步规矩 |

图谱规模：3 节点 / 3 边 / 3 层 / 13 步 tour，validator 0 issues，fingerprints 3 文件基线 @a2ace14a。

## 2. 仓库结构与分层

```
blader_humanizer/
├── SKILL.md     582 行，skill 运行时本体（L01）
├── README.md    197 行，人类安装/速查界面（L02）
├── AGENTS.md     25 行，agent 维护契约（L03）
└── LICENSE      MIT（scan 被 ignore 裁掉，无图谱节点）
```

三条边全部是 `documents` 类型：AGENTS.md 分别 documents SKILL.md 与 README.md（契约描述两者），README.md documents SKILL.md（人类文档指向产品）。这是一个以 SKILL.md 为根的星形文档图——所有叙述最终收敛到唯一事实源。

图谱设计说明：3 节点为什么配 3 层 13 步而不是压缩成 1 层 3 步？因为层与步回答不同问题——层管"三个文件各自是什么角色"（产品/界面/契约的三分法一行讲完），步管"582 行的 SKILL.md 值得逐段走读"。tour 的 13 步里有 11 步都在 SKILL.md 一个节点内部展开（frontmatter→任务原则→校准→人格→五组模式→检测指南→流程示例），这是单文件重仓的"层薄步厚"范式：节点数少不代表知识量小，值得讲的东西全部由 tour 步骤的语义切分承载。三层 13 步里每步 nodeIds 复用三个节点，validator 只要求引用真实存在，不要求节点多。

## 3. 核心内容走读：SKILL.md 的解剖

### 3.1 frontmatter 契约（SKILL.md:1-20）

agent 运行时加载 skill 时先读元数据：name=humanizer（2 行）、version 2.7.0（3 行）、十行 description（4-10 行，描述触发场景与九类模式）、license MIT（11 行）、compatibility: claude-code opencode（12 行）、allowed-tools 六项（13-19 行：Read/Write/Edit/Grep/Glob/AskUserQuestion）。allowed-tools 是 skill 沙箱声明——humanizer 只需要文件读写与问询，不要 Bash，这是"纯文本加工 skill"的能力面。

### 3.2 任务框架与两段增值设计（SKILL.md:26-86）

Your Task 四原则（26-35 行）中段落数守恒律最关键：原文五段，改写也五段（31 行）——防止"去 AI 味"退化为删内容。两段差异化设计在多数竞品中缺失：

- **声纹校准（38-56 行）**：用户给写作样本时，先分析句长节奏/用词层级/段落起手/标点习惯/口头禅（43-48 行），再用样本模式替换 AI 模式（50 行：用户写 "stuff" 就别升级成 "elements"）；无样本回落默认人格（52 行）。
- **PERSONALITY AND SOUL（59-86 行）**：承认"只去 AI 痕迹会产出干净但没魂的文本"（61 行），给出六条无魂征兆（65-71 行）与三招注魂法——有立场/变节奏/留乱（75/77/79 行）；63 行的重要边界：该节只适用于博客/随笔等表达性文体，百科/技术/法律文本的"中性平实"才是正确人声。

### 3.3 30 模式五大分组（SKILL.md:88-484）

模式目录按 H2 分五组：CONTENT（88 行，#1-6 意义膨胀/知名度堆砌/-ing 浅分析/广告腔/模糊归因/套路化挑战节）、LANGUAGE AND GRAMMAR（168 行，#7-13 AI 高频词/系动词回避/负面平行/三段式/同义词轮换/伪范围/被动语态）、STYLE（257 行，#14-19 em dash/粗体/行内标题列表/Title Case/emoji/弯引号）、COMMUNICATION（337 行，#20-22 聊天残留/知识截止免责与脑补/谄媚腔）、FILLER AND HEDGING（382 行，#23-30 填充短语/过度对冲/通用结尾/连字符对/权威套路/signposting/碎片标题/diff 锚定写作）。

其中 #14 em/en 破折号是唯一 hard cut（259 行）：终稿扫描含 — 或 – 即未完成（275 行），替换优先级句号>逗号>冒号>括号>重构（261 行）。

### 3.4 检测指南（SKILL.md:486-517）

防矫枉过正的双清单：十项误报豁免（490-501 行：完美语法/正式词汇/弯引号/em dash 单独出现都不构成证据）+ 聚类原则（503 行："em dash + 三段式 + vibrant tapestry + Conclusion 节 = 招供"）+ 七项人类保留信号（506-516 行：难编造的具体细节/未消解的矛盾情绪/年代梗/可辩护的第一人称选择/句长方差/真实离题/2022-11-30 前的编辑）。

### 3.5 流程与完整示例（SKILL.md:521-575）

交付四步（523-528 行）：识别→初稿→自审（525 行自问 "What makes the below so obviously AI generated?"）→终稿。Full Example（531-575 行）用一篇集齐 30 类模式毛病的示范文走完全流程，575 行的 Changes made 逐类点名修掉的模式——是教学性的端到端样例。

### 3.6 版本演化史（README.md:181-193）

11 个版本勾勒出 skill 的成长路径，三个关键节点值得记住：**1.0.0→2.0.0**（README.md:192-193）是从初版到"基于 Wikipedia 原文整体重写"的断裂点，2.x 的全部方法论基因自此奠定；**2.4.0**（README.md:187）引入声纹校准，把"通用自然"升级为"匹配具体某人的自然"；**2.6.0**（README.md:184）是一次清理整备——合并重复的工作流节、给人格指导加适用门（SKILL.md:63 的文体边界即此版产物）、删除 model-fingerprinting 小节、精简示例，29 个模式未动；**2.7.0**（README.md:183）收尾：新增 #30 diff 锚定写作、把 em/en dash 从"过度使用"升格为 hard cut、扩展 #21 覆盖脑补填空（"maintains a low profile"类无源猜测）。读版本史的收获：模式的增量全是"观察到的失效模式"驱动（2.2.0 加审计二遍改写、2.5.1 加被动语态规则），没有一条是拍脑袋预设——这正是 Wikipedia 观察法（SKILL.md:580 "observations of thousands of instances"）在工程侧的延续。

### 3.7 方法论出处与边界

本 skill 的知识上游是 Wikipedia:Signs of AI writing（SKILL.md:580、README.md:178-179 双处引用），由 WikiProject AI Cleanup 维护。SKILL.md:582 引用的核心洞察值得原文背诵："LLMs use statistical algorithms to guess what should come next. The result tends toward the most statistically likely result that applies to the widest variety of cases."（LLM 用统计算法猜下一个词，结果趋向适用于最广情形的统计最可能结果）——30 个模式几乎都能从这句推导：意义膨胀是最可能的修辞、三段式是最可能的结构、delude/tapestry 是最可能的词汇选择。理解这一句，比背 30 个模式更重要。边界方面：skill 面向英文文本（弯引号/em dash/Title Case 规则均英文特有），中文写作需自行类比取舍；且它治"写作指纹"不治"事实质量"—— hallucination 的修正不在射程内（#21 只处理"承认不知道"的写法，不负责查证）。



```
用户输入文本（+/humanizer 命令或直接请求，README.md:41-63）
   │ 可选：附写作样本（README.md:65-77 → SKILL.md:54-56）
   ▼
agent 加载 SKILL.md（frontmatter 元数据 → 提示词整体注入）
   ▼
改写循环：识别模式（30 目录为扫描清单）
   → 初稿（段落数守恒 SKILL.md:31）
   → 自审（"What makes the below so obviously AI generated?" SKILL.md:525）
   → 终稿（em/en dash 零容忍扫描 SKILL.md:275）
   ▼
交付四件套：draft + still-AI bullets + final + 变更摘要（SKILL.md:528）
```

维护侧数据流由 AGENTS.md 钉死：改 SKILL.md → 同步 README 模式表与计数标题（AGENTS.md:18）→ 版本双 bump（19 行）→ 非显然修复留版本史说明（21 行）。

## 5. 勘误与坑

1. **README 模式表分组口径与 SKILL.md 不一致**：SKILL.md 的 STYLE 组只有 #14-19，FILLER AND HEDGING 组含 #23-30；README.md:116-130 的 Style Patterns 表却把 #26-30（连字符对/权威套路/signposting/碎片标题/diff 锚定）也塞进去（126-130 行），Filler 表（README.md:140-146）只剩 #23-25。表格分组是展示重排，两处 30 模式本体一致，但"分组归属"以 SKILL.md 为准；
2. **README.md:125 的 curly quotes 示例翻车**：模式 #19 的表格行 Before 与 After 显示相同（`said "the project"` 两边都是弯引号，After 本应展示直引号）——2.1.1 版本修过 SKILL.md 的同款示例（README.md:190），README 表格却没同步，恰是维护契约（AGENTS.md:16-21）执行瑕疵的实证；
3. **README 的 Full Example 与 SKILL.md 不同版本**：README.md:167-174 的 After 是四段精简版，SKILL.md:531-575 的示例则是 draft→audit→final 完整版（内容也不同）——README 展示的是结果，SKILL.md 教的是过程，对齐阅读时勿混淆；
4. **LICENSE 无图谱节点是预期行为**：文件真实存在（MIT 全文），但 scan 被 .understandignore 过滤（filteredByIgnore=6），非图谱缺陷；
5. **版本史的 2.6.0 是分水岭**：README.md:184 记录 2.6.0"合并重复工作流节、给人格指导加适用门、删 model-fingerprinting 小节"——想考古 skill 形态演化的看 2.6.0 前后 diff 最有效率；2.0.0（192 行）是对 Wikipedia 原文的整体重写起点。

## 6. 上手路线

1. **5 分钟版**：读 README.md:1-39（定位+双端安装）→ 跑一次 `/humanizer`（README.md:45-49）→ 对照 SKILL.md:88-382 的五组 H2 扫一遍模式名；
2. **30 分钟版**：走图谱 13 步 tour——T02 frontmatter 契约 → T03/T04 任务原则与声纹校准 → T05 人格注入 → T06-T10 五组模式（内容/语言/风格/沟通填充）→ T11 误报豁免 → T12 流程示例 → T13 三角文档系统；
3. **写作者版**：直接把 SKILL.md:92/105/118/131/144/172/185/341/354/419/432/445 的 watch-words 表当自查清单用（另有 #23 的填充短语改写对照表在 SKILL.md:386-392）——写作后逐表扫描比记 30 个模式名实用；交稿前跑一次 em dash 零容忍自检（SKILL.md:275）；
4. **skill 开发者版**：本仓是"纯 Markdown skill"的最小完整样本——frontmatter 契约（SKILL.md:1-20）、AGENTS.md 维护契约（14-21 行）、双端兼容策略（README.md:39 OpenCode 兼容扫 ~/.claude/skills）都可直接抄作模板；
5. **贡献者版**：任何模式增删改先改 SKILL.md（source of truth），再按 AGENTS.md:18 同步 README 表与 "30 Patterns Detected" 标题（README.md:91），双 bump 版本（AGENTS.md:19）。

（完 · 2026-11-12 · 图谱 3n/3e/3 层/13 步 tour @a2ace14a）
