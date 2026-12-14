# network 仓完整收编 + 清除 · 设计（2026-12-13）

> 用户指令：「将本目录（`C:\workspace\network`）的内容知识合并提取、优化改善及分析综合到 work4ai 后推送；所有做完清除 network（前提：所有计算机网络相关知识已处理好到 work4ai）」。
> 执行车道：独立部分克隆（`--filter=blob:none --depth 1`，基于 `origin/main` a28b8a6d）+ 稀疏检出；**不碰共享检出**（它在旧结构分支 `feature/github-eco-index`，载他会话未提交改动）。
> 标 **[自动]** 的决策为自动模式默认，用户可事后否决（否决时在 DECISIONS 追加「撤回」行）。

## 1. 事实基线（迁移前实测，2026-12-13）

| 项 | 实测值 |
|---|---|
| 源仓 | 898 跟踪文件 / 952 提交 / `.git` 34 MB / **无 remote**（历史只在本机） |
| knowledge | books 15（271 KB）· topics 8 + TOPICS.md（176 KB）· frontier 282 md（papers 123 篇 + decade 143 篇 + 综合 11）· rfc analysis 258（2.7 MB）+ index 23（4.3 MB）+ synthesis 8 + papers 17 |
| labs / audits / reports / tools | bash labs 10 md + 27 脚本 · py 36 实验 · 审计 19 · 读书报告 2 · 工具 16 |
| 未入库 | `data/` 7 GB（RFC 全量 545 MB + 顶会 PDF 6.5 GB + 元数据 2.3 MB）· `实践.doc`（个人手稿）· sys1 C4 结果 2 件（已补提交 97169a0） |
| 验收基线 | `labs/py/run_all.py` **36/36** exit 0 · `tools/rfc/verify_analysis.py` **258/258** exit 0 · pytest **9 passed** · `tools/venues/verify.py` **ALL-CHECKS-PASSED**（selected 1000 = downloaded 435 + manual 565） |

既有漂移（非本次造成，如实记）：`verify_l0.py` 在动手前即 FAILED——盘有表无 `aimacode` `mirac``mirac-experiments` `work4ai-pre-rewrite-20261201-083401.bundle`。

## 2. 逐项档位（三档原则：全量 / 选粹 / 蒸馏）

| 源 | 档位 | 去向 | 理由 |
|---|---|---|---|
| `knowledge/{books,topics,frontier,rfc}` | **全量** | `network-systems/knowledge/` | 全部为原创撰写/已审计文本；源仓删除后无副本 |
| `labs/`（bash + py 36 + RUN-LOG） | **全量** | `network-systems/labs/` | 与 mini_tcp.py 同栈纯 stdlib（v2 全景表既定落点） |
| `audits/` `reports/` `tools/` | **全量** | `network-systems/{audits,reports,tools}/` | 书笔记可信度依赖审计链；工具是 RFC 层验收器 |
| `DECISIONS.md`（D1–D23） | **全量** | `network-systems/DECISIONS.md` | 价值在理由，原样保留 |
| `PROGRESS.md` | 蒸馏 | `network-systems/PROGRESS.md`（顶部加「定格终态」块，全文留作历史） | 不丢信息，先给读者终态 |
| 根 `README.md` | 合并 | `network-systems/README.md`（= 知识库总览 + 原 CS144/CS162/路由模块） | 数字按实测刷新 |
| `docs/superpowers/{specs,plans}`（知识库工程 7 份） | 全量 | `network-systems/docs/superpowers/` | 相对链接零改写 |
| `data/` 元数据 6 份（2.3 MB） | 选粹 | `network-systems/corpus/` + `corpus/README.md` 语料地图 | 精选决策（打分/引用数）是知识；原始 API 转储可再生 |
| `data/` 语料 7 GB + 原始元数据 | **不进公开仓** | `network-private/corpus/data/`（本地，路径前缀不变） | 版权 + 体积红线；笔记中 `data/...` 指针按语料库根解析 |
| `research/sys1-decision-plane/`（未发表手稿 v0.2.3）+ 其 13 份 plan / 1 份 spec | **不进公开仓 [自动]** | `network-private/sys1-decision-plane/`（独立 git，`git subtree split` 保史） | 「论文在投」（v2 全景表原文）+ 公开仓「内部工作不入库」规范；发表与否是用户决策 |
| `实践.doc` | **不进公开仓** | `_archive-2026-12/`（登记 md5） | 个人手稿《人类实践史》70 页，与网络无关 |
| 重复篇 `rfc3264-offer-answer.md` | 弃 | 仅存 bundle | 与正篇 94% 同文，正篇更全（源仓工作区已删） |
| `.claude/` `.pytest_cache/` `__pycache__` | 弃 | — | 运行时残渣 |

> **2026-12-14 追记**：用户裁决**删除**上表「不进公开仓」一行中的本地语料库（原留 `network-private/corpus/`，约 7 GB，释放约 6 GB）；元数据（`corpus/` 入库快照）与重建步骤不变，见 `network-systems/corpus/README.md` 与 work4ai `DECISIONS.md` 2026-12-14 行。其余处置不变。

**综合层（本次新写，即「合并提取 / 优化改善 / 分析综合」的交付）**：

| 产物 | 位置 | 内容 |
|---|---|---|
| 五问五章 ✅ | `讲透宇宙/01-学/讲透计算机科学技术/讲透计算机系统结构/讲透计算机网络/{00..04}-*.md` | 叶单元由单 README 骨架补厚：体系结构 / 近五年创新 / 语言特征 / 可构造与结构 / 转代码，全部链回知识库本体 |
| 前沿专题卡 | `前沿与媒体/109-…` | 网络 × AI 双向前沿索引与谱系综合 |
| 审计方法论卡 | `工程化手册库/` | 知识库审计范式（生成者/评估者分离、[V]/[R]/[W]、回书核对） |
| 桥接 | `讲透计算机软件/讲透操作系统` ↔ T4/TAOUP/APUE/UNP；`讲透分布式AI系统/06-通信优化` ↔ AI 集群网络前沿 | 「补桥 > 搬内容」；T4/TAOUP **不拆出**知识库（编号体系完整性优先）[自动] |

## 3. 结构约束

- 目标主干 = `origin/main`（讲透宇宙新结构）。落点沿用 v2 全景表（network 行 357–362）的判断，因源仓删除由「精选 + 桥接」升级为「完整迁移」；decade 143 篇由「仅搬索引」升为全量 [自动]。
- 目录名保持兄弟布局（`knowledge/ labs/ audits/ …` 同级），使源仓内部相对链接**零改写**。
- L2 智能体清单：叶单元脱离骨架态后补块；祖先 `讲透计算机系统结构`（11→16 md）与 `讲透计算机科学技术`（77→82 md）按 git 树重算（稀疏检出下 rglob 不可信）。
- 脱敏：个人路径 `C:\Users\mirac\…` → `~/…`；内网 IP / 密钥 / 真名零命中（迁移前扫描）；sys1 不公开。

## 4. 验证门（全部外部化，exit 0 才算完成）

1. 对账：源仓每个跟踪文件（减去弃/私密清单）在目标位置 **blob 哈希相同**，显式编辑清单逐文件列出 diff。
2. `linkcheck.py`：`network-systems/` + 叶单元 + 新卡 0 死链（稀疏未检出的目标以 `git ls-tree` 复核排除假阳性）。
3. 复现基线：`run_all.py` 36/36 · `verify_analysis.py` 258/258 · pytest 9 passed · `NET_DATA_ROOT=<语料库> python tools/venues/verify.py` ALL-CHECKS-PASSED。
4. L2：叶单元与两级祖先块 = 脚本 `render()` 输出逐字相同；`verify_l0.py` 的 MISSED 集合与基线相同、FICTION 为空。
5. 综合层独立复核：五篇的事实性陈述逐条可回溯到所链源文件（评估者独立上下文）。
6. 推送：`git push` 后 `git ls-remote` 确认远端 main = 本地提交。

## 5. 清除步骤（验证门全过后）

`git bundle create network-private/network-final-20261213.bundle --all` + `bundle verify` → 语料与 sys1 迁入 `network-private/` → `实践.doc` 入归档区 → `rm -rf network` → 同步 L0（删 `network/` 行、增 `network-private/` 行、「已不存在」登记去向）→ 两份项目记忆迁出（network 项目目录将不复存在）。
