# RFC 解析层（第五知识层）

> 全部 9847 篇 RFC 的三层覆盖：L0 机械索引（全量）→ L1 深度解析（258/258 ✅）→ L2 综合（已交付）→ 文献层（papers/，进行中）。
> 源语料：`data/rfc/`（9840 txt + 7 PDF-only，见其 MANIFEST.md）。设计：`docs/superpowers/specs/2026-10-09-rfc-analysis-layer-design.md`。

## 核心观点（本层的世界观）

**RFC 是不断打补丁的过程。**

这是 258 篇 L1 解析 + L2 综合提炼出的首要论断（用户 2026-10-31 立论入典）：正典（如 RFC 793）发布即冻结，一切演化走"选项、解释函数、子协议"三个插槽；每个补丁 RFC 的动机都指向一次具体事故；部署先于正典，文档是收据而非许可证。七条设计公理（头部不可变/选项即插槽/实现先于正典/事故即立法动因/解释函数优先/兼容性即选票/饱和即逃逸）与五波 TCP 补丁潮、失败补丁博物馆的完整论证见 **[synthesis/tcp-patch-archaeology.md](synthesis/tcp-patch-archaeology.md)**。HTTP（1.0→3）、DNS（1035→EDNS→DoH）、邮件（822→MIME→EAI）同款印证。读本库任何单篇解析时，先带着这个观点：**单篇是补丁，谱系才是协议**。

## 目录

| 目录 | 内容 | 生成方式 |
|---|---|---|
| [index/](index/) | L0 全量索引：21 分片 + [stats.md](index/stats.md) + index.jsonl | `tools/rfc/build_index.py`（脚本，勿手改） |
| [SELECTION.md](SELECTION.md) | 深度精选清单：258 篇（T 加权 10 域，含入选理由） | `tools/rfc/build_selection.py` |
| [analysis/](analysis/) | L1 深度解析：258/258 ✅ 每篇 ≥2000 汉字，七节模板 | 主会话逐篇撰写（路线 B） |
| [synthesis/](synthesis/) | L2 ✅：五时代报告 + T 域地图 + [SUMMARY](synthesis/SUMMARY.md) + TCP 补丁考古专题 | 收官会话统稿 |
| [papers/](papers/) | 文献层：258 篇各配高引论文群（解读+扩展+实验设计） | papers2agent 流水线（进行中，见其 PROGRESS.md） |

## 状态

| 指标 | 值 |
|---|---|
| L1 深度解析 | **258/258 ✅**（2026-10-11 完结；verify exit 0） |
| L2 综合层 | ✅ 8 文件（5 时代 + T 域图 + SUMMARY + TCP 补丁考古） |
| 文献层 papers/ | 进行中（见 [papers/PROGRESS.md](papers/PROGRESS.md)） |
| 验收命令 | `python tools/rfc/verify_analysis.py`（exit 0 = 通过） |
| 写作校准 | 纯汉字≈感知长度 55-60%：机制块 6-9 行、全文 8 块起步；引用原文先核（已拦截 2 起记忆错误） |

## 单篇模板（七节）

元信息块（T 标签 · 谱系位置 · 日期 · 状态 · Obsoletes/被取代 · DOI）→ 一句话定位 →
历史坐标 → 核心机制解析（引原文章节号）→ 协议细节精读 → 设计权衡与批评 →
知识库锚点（→ topics/T*.md / books / frontier）→ 实践速查。
