# 外部来源（capmerc / Mercury 节组语义定性）· 检索与回源 2026-12-07

> 口径：**结构事实以本目录 `capmerc-analysis-20261207.txt` 的本地实测为准**；下述外部来源只用于「语义定性」（它是什么、驱动怎么用）。全部 `curl --noproxy '*'` 直连抓取，原页纯文本快照同目录。

| # | 来源 | 抓取 | 可信度 | 用到的陈述 |
|---|---|---|---|---|
| S1 | gh.evko.io「Capsule Mercury Format — nvlink Reverse Engineering Reference」`https://gh.evko.io/crucible-notes/nvlink/mercury/capmerc-format.html` | 2026-12-07 18:35 CST，HTTP 200，71,802 B；快照 `evko-crucible-notes-capmerc-format.txt` | **中**（第三方逆向笔记，非官方；但其定性陈述与本工作区本地实测逐条相容——见下「交叉印证」） | ① Capsule Mercury (capmerc) 是 nvlink v13 对 SM100+ 目标的**默认二进制输出格式**；② 这些节编码 Mercury 原生指令流、Mercury 专用重定位、调试信息与 ISA 元数据；③ **驱动在加载时由 Mercury 节重建最终 SASS**（或链接器用 `--self-check` 事先做），从而能施加扁平 SASS cubin 模型做不到的「架构专属修正与优化」；④ `--binary-kind` 取 `mercury`／`capmerc`／`sass`，架构 > sm_99 时默认 capmerc；⑤ finalization 兼容性错误码表（0 驱动决定／1 不做机会性 finalization／2 仅族内／3 族内与跨族；24 NULL 架构档／25 ISA 版本过高(>0x101)／26／27／29（同十年内且源<目标）／30） |
| S2 | arXiv **2608.20532v3**「Learning Exact NVIDIA SASS Encoders with 𝔽₂ Linear Algebra」（F2Asm）`https://arxiv.org/html/2608.20532v3` | 2026-12-07 18:38 CST，HTTP 200，357,934 B；快照 `arxiv-2608.20532v3-fulltext.txt`（摘要页另存 `arxiv-2608.20532-abs.txt`） | **中高**（同行可见的预印本；给出语料规模与计数，陈述保守：`consistent with`） | ① SM100 语料里「每个 kernel 一个平行 ELF 命名空间：全部 **30,491** 个 `.text.*` 节都有配对的 `.nv.capmerc.text.*`，并配 `.nv.merc.*` 元数据、重定位、符号与调试数据——与 Blackwell **finalization capsule** 相容」；② F2Asm **原样保留** capmerc、「不依赖其未公开语义」；③ 附带情报：F2Asm 是**开源的 NVIDIA SASS 汇编器**（学习式 𝔽₂ 仿射编码器，覆盖 Hopper SM90/90a、Blackwell SM100 族、Rubin SM107；SM100/100f/100a/103/103a 共用同一套指令编码） |

## 交叉印证（本地实测 ⟷ 外部陈述）

| 本地实测（`capmerc-analysis-20261207.txt`） | 与外部陈述的关系 |
|---|---|
| capmerc 节长度不是 16 的倍数、16 字节整槽与主 `.text` 零重合 | ⟹ 不是 SASS 的拷贝 → 与 S1-②「Mercury 原生指令流」相容 |
| 同一 kernel 的 capmerc 在 sm_100／sm_110／sm_120 **三个样本逐字节相同**，而主 `.text` 不同 | ⟹ 架构中立的编码流，架构差异在加载期施加 → 与 S1-③「驱动重建最终 SASS＋架构专属修正」相容 |
| `.nv.merc.*` 自成 symtab／nv.info／rela.text／debug_frame 一套 | ⟹ 「平行 per-kernel ELF 命名空间」= S2-① 原话 |
| `.nv.merc.rela.text.<kernel>` 接手了主 `.rela.text` 里的 `.nv.reservedSmem` 重定位（主表 0 条） | ⟹ 「Mercury 专用重定位」= S1-② |
| `.nv.merc.nv.info.<kernel>` 比 `.nv.info.<kernel>` **少**寄存器数（attr 0x19）、0x0a、0x36 等 SASS 资源属性，**多**一个 32 B 的 attr 0x5a | ⟹ 资源属性是 finalization 的产物、不在胶囊里（**推断**，UNVERIFIED）；attr 0x5a 的值两 kernel、三架构全同 → 不是逐 kernel 摘要，疑为编译单元/工具链级标识（**推断**，UNVERIFIED） |

## 未解（UNVERIFIED，留给后续）
- Mercury 指令流的**编码格式**（记录边界、操作码表）与「finalization」的具体变换。
- 驱动是否用 capmerc **校验**主 `.text`（二手说法见 megacpp.com GB10 cubin patch 文，经搜索摘要转述，**未回源**，不采信）。
- sm_100a／sm_103 族与 sm_100 的 capmerc 是否仍逐字节相同（本地样本不含 a/f 变体）。
