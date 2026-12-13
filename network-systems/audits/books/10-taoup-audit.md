# 审计报告：10-taoup.md（The Art of Unix Programming, ESR 2003）

- 审计角色：独立事实审计员（与笔记作者分离，不读原书 PDF，以领域知识为基准）
- 审计日期：2026-09-23
- 审计对象：`C:\workspace\network\knowledge\books\10-taoup.md`（155 行）

## 统计

| 维度 | 数量 |
|---|---|
| ❌ 事实错误 | 3 条 |
| ⚠️ 存疑/不精确/内部矛盾 | 6 条 |
| 💡 补充建议 | 3 条 |
| [nn] 书号引用 | 全文无 [nn] 引用，维度④ N/A |
| 结构六要素 | 齐全（见末节） |

重点区域核验结论：**17 条规则**逐条比对，16 条表述忠实（模块/清晰/组合/分离/简单/缄默/补救/经济/生成/优化/多样/扩展/健壮/表示/透明/最少惊讶的措辞与内涵均与原书一致，健壮原则"透明与简洁之子"、补救原则"尽早大声失败"、缄默原则"无话可说即静默"等关键句忠实），1 条成员错误（见 E1）；**SPOT** 定义正确但 DRY 关系表述错误（E2）；**策略/机制分离**（X11 例）正确；**微语言分类**（结构化数据→命令→表达式→完整语言，判定看控制流/递归）与原书分类学一致，仅"共享引擎"一处不精确（S4）；**透明性 vs 可显性**的"实现者/使用者"区分（第 79–83 行）完全正确；**配置五层优先级**方向正确（编译默认 < /etc < ~/.rc < env < 命令行）；**历史判断的现代映射**（XML 乐观、线程悲观、C 偏爱、安全观浅）全部妥善放在"批判性视角/可迁移智慧"两节，未冒充原书观点。全书 20 章四部划分与所有"第 n 章"归属核对无误。

## ❌错误

### E1. [W] 十七条规则表成员错误：用"可显性 Discoverability"顶替了"节俭原则 Parsimony"（第 22–42 行）

原书第 1 章 17 条规则（§1.1–1.17）为：Modularity、Clarity、Composition、Separation、Simplicity、**Parsimony**、Transparency、Robustness、Representation、Least Surprise、Silence、Repair、Economy、Generation、Optimization、Diversity、Extensibility。

- 笔记表完全缺失 **Rule of Parsimony（节俭原则）**："Write a big program only when it is clear by demonstration that nothing else will do."（除非确证别无他法，否则不写大程序）——它与 Simplicity 分工不同：Simplicity 管复杂度要小，Parsimony 管程序体量要小、优先组合现成小程序。
- **Discoverability（可显性）不是 17 条规则之一**。它是第 6 章 Transparency 中与 transparency 配对讨论的设计质量（transparency 面向实现者可看清内部、discoverability 面向使用者可摸索行为）——笔记第 6 节（第 79–83 行）自己正确复述了这一区分，却又把 Discoverability 塞进规则表凑数。条数恰好仍是 17，属"总数对、成员错"的隐蔽张冠李戴，正是本审计重点防范的错误形态。
- 附带：第 41 行"可显性"的注解"好的默认值 + --help 自解释"混入了第 10/11 章接口与配置惯例的内容，与第 6 章可显性的定义（使用者能摸索出程序能力）也不对应。

### E2. [W] "SPOT……DRY 原则的先声"时间线颠倒（第 60 行）

DRY（Don't Repeat Yourself）出自 Hunt & Thomas《The Pragmatic Programmer》（**1999**），早于 TAOUP（2003）；且原书第 4 章 SPOT 小节本身就提到该原则在 XP 社区名为 DRY。二者是同时代的同义表述且 DRY 在先，"先声"说法 doubly 错误。应改为"SPOT 即 DRY 在 Unix 语境下的同义表述"。

### E3. [W] "JSON……2008 IETF 标准化"年份错误（第 131 行）

JSON 的首个 IETF 标准是 **RFC 4627，2006 年 7 月**；2008 年无任何 JSON IETF 事件（后续为 ECMA-404:2013、RFC 7159:2014、RFC 8259:2017）。同句"2002 诞生"（json.org）无误。

## ⚠️存疑

### S1. [R] "四大案例研究对象"含 Samba，归属可疑（第 7 行）

fetchmail、GIMP 插件架构、James Clark 的 XML 软件（expat/jade 一系）确为书中反复解剖的标本；但 **Samba 作为"贯穿全书的四大解剖标本之一"无法从领域知识证实**——书中网络协议案例集中在 SMTP/POP3/IMAP/fetchmail 与 HTTP，Samba 并非显著案例；"（含 shallow 模块设计）"的归属亦不明（第 4 章模块度的核心概念是 compactness/orthogonality/SPOT，"shallow module"非书中核心术语）。疑为与其他文献的案例清单混淆。

### S2. [R] 第 17 章 "Specification as DNA, Code as RNA" 措辞出处不确（第 107 行）

第 17 章（Portability）讲规格/标准（POSIX/IETF）与实现的关系、"标准比单一实现长寿"符合书意；但 "Specification as DNA, Code as RNA" 这一表述无法确认为原书小节标题或原句，疑为笔记作者的比喻却以引号体例呈现，应标注为转述。

### S3. [R] 健壮原则注"输入越怪越要稳——Rob Pike 的话"疑张冠李戴（第 38 行）

"对输入宽容、对输出保守"是 **Postel 鲁棒性法则**，原书在协议设计语境引用的是 Postel；Rob Pike 在书中被引的名言属表示原则一系（"Data dominates……数据结构而非算法是编程核心"）。无法完全排除第 1 章该节另引过 Pike，故列存疑。

### S4. [R] "让 grep/sed/awk 共享同一个引擎"技术上不成立（第 74 行）

三家工具各有独立正则实现，历史上风味互不兼容（BRE vs ERE，PCRE 另立）。原书的观点是**同一种表示法（notation）被许多工具复用**，应改"引擎"为"表示法"。

### S5. [R] "好设计只保留第一类（本质复杂度）并压缩第三类"表述过强，与自身定义紧张（第 61 行，维度③）

同句已定义"可选复杂度＝用户要的功能"，原书立场是 optional complexity 可因用户价值有条件接受，并非一概不保留；"只保留第一类"读作"可选复杂度也不保留"则与定义自相矛盾。

### S6. [R] 出版元数据细节不可核实（第 5、154 行）

Addison-Wesley 2003 年 9 月付梓正确（AW Professional Computing Series，Kernighan 主编）；但"Prentice Hall 原约 2001，实际 AW 付梓"无法核实，"549 页"页数同样未核实。属低风险元数据存疑。

## 💡补充

### B1. [V] 修复 E1 的同时补回 Parsimony 原文

在规则表"简单原则"之后补一行：**节俭原则 Parsimony——除非确证别无他法，否则不写大程序**（ch 1 第 6 条），并可注一句与 Simplicity 的分工（体量 vs 复杂度），使 17 条名副其实。

### B2. [V] 版本控制线最有分量的后续注脚：BitKeeper→Git

笔记第 104 行提到"（当时新兴的）BitKeeper 展望"。2005 年 BitKeeper 免费许可被撤销直接催生了 Git（Torvalds 数周内做出原型），既是"RCS→CVS→BitKeeper"叙事最戏剧性的续篇，也是对书中判断的历史反讽，建议在"批判性视角"补一句。

### B3. [V] JSON 时间线完整版（修 E3 用）

json.org 2002 → RFC 4627（2006-07）→ ECMA-404（2013-10）→ RFC 8259（2017-12，现行 STD）。另 [R] 一点措辞建议：原书第 5 章对 XML 的态度其实是分场景的（文档标记如 DocBook 合适、简单数据交换嫌其笨重），"对 XML 工具链乐观过头"可再精确半格。

## 结构与引用检查

- **[nn] 书号引用（维度④）**：全文无任何 `[nn]` 跨书引用 → 无 01–15 越界问题，N/A（与 09-apue 等姊妹笔记同口径；04 中的 grep 命中为 tcpdump 过滤表达式 `tcp[13]` 假阳性）。
- **结构六要素（维度⑤）**：齐全且与模板同构——① 书籍元信息 ② 全书结构脉络 ③ 核心知识提炼 ④ 可迁移的设计智慧（对应他笔记"精髓/速查"位） ⑤ 批判性视角 ⑥ 推荐精读章节。
- **章节号逐一核对**：ch1 十七格言、"The Unix Philosophy in One Lesson"一节、ch2–3 历史与 OS 对比（VMS/MacOS/OS-2/NT/BeOS/MVS/VM-CMS/Linux 名单属实）、ch4 模块度、ch5 文本化（五种元格式＋XML 批判性讨论）、ch6 透明性、ch7 多道（"Threads: Threat or Menace?"确为该章小节题）、ch8 微语言、ch9 生成、ch10 配置、ch11 接口模式（filter/cantrip/roguelike/引擎-界面分离确为 ch11 内容）、ch12 优化、ch13 复杂度（ed/vi/Sam/Emacs/Wily 五编辑器对比属实）、ch14 语言八种（C/C++/shell/Perl/Tcl/Python/Java/Emacs Lisp 名单正确）、ch15 工具、ch16 复用、ch17 可移植、ch18 文档、ch19 开源实践（好补丁/命名/开发/发布/沟通五组最佳实践清单属实）、ch20 未来——全部正确，无张冠李戴的章节号；"四部 20 章＋Rootless Root 禅宗寓言附录"亦正确。
- **配置五层优先级（重点区域）**：编译期默认 → /etc → ~/.rc → 环境变量 → 命令行，优先级递增——与原书 ch 10 一致 [V]。
- **现代映射标注（重点区域）**：合规。"可迁移的设计智慧"与"批判性视角（2003 年的局限）"两节明确为笔记作者视角（Istio/12-Factor/Go/Rust/JSON 胜出等均未冒充原书观点）；SQL 一处亦诚实标注"书中间接引用"；第 67 行"（2003 年视角）"标注得当。唯一轻微混合点为第 131 行"ESR 对 HTTP 的推崇是对的"（原书观点＋作者裁断同句），但语境在批判节内，可辨。
- **内部一致性小瑕疵（维度③）**：第 17 行 Part III（第 14–16 章）描述末尾"复用**与开源**"越界——开源在第 19 章 Part IV，与第 18 行重复；建议删去"与开源"三字。
