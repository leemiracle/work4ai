#!/usr/bin/env python3
"""待办 (g) 悬案复查结果回填（主会话，2026-11-28 11:5x）——纯文档补丁。

用法：python3 tools/patch_g_20261128.py          # dry-run：只报每条 old 的命中数
      python3 tools/patch_g_20261128.py --apply  # 全部恰好 1 次命中才落盘，否则整批不写

只改文档（ERRATA / 总纲 / 01a 卡 / 许可审计 / PROGRESS / 记忆卡 / MEMORY.md），
不动 resolved-final.tsv、catalog.tsv、README.md。二次运行 --apply 会因命中数≠1 整批拒写（幂等保护）。
"""
import sys

M = '/usr-data/data2/aiplus/model-ops'
MEM = '/home/lwz/.claude/projects/-usr-data-data2-aiplus/memory'

# ---------------------------------------------------------------- ERRATA §11.5
ERRATA_OLD = r'''（本段末句由主会话验收时收紧，2026-11-28 10:5x。）'''

ERRATA_NEW = ERRATA_OLD + r'''

### 11.5 悬案复查（2026-11-28 10:5x–11:5x，主会话，零子代理）

总纲 §7 列的三件「进 D 之前要复查的悬案」+ F 批验收留下的 `muse_bench` 上游一项，全部一手复核。**两表与 `catalog.tsv` 未改动**（四件的结论都是「记准日期 / 判为错记」，不涉及 slug 增删）；就地更正落在 `research/00-overview.md`（§4.2 / §5.3 / §7 / §8，升 v1.2）、`research/01a-peft-align-edit-unlearn.md`（8 处，带〔11-28 补核〕标记）、`research/LICENSE-AUDIT.md`（第 37 行备注）。

| # | 悬案 | 结论 | 证据（均为 2026-11-28 现场取得） |
|---|---|---|---|
| ① | `microsoft/onnxruntime` 远端不可达 | **原因仍未证实**；证据由「本机单视角」升级为「多视角仍不可见」 | core API 回 404 时配额尚余 53/60（排除配额期假阴性）；`git ls-remote` 直连回 `remote: Repository not found.`（rc=128）；gh-proxy 的 API 路径回 404（同通道对照仓 `mosaicml/llm-foundry` 回 200）；WebFetch `https://github.com/microsoft/onnxruntime` 亦 HTTP 404（出口位置未知）。同族 `onnx/onnxruntime`、`microsoft/onnxruntime-extensions`、`microsoft/onnxruntime-genai` 同样 404。GitHub 检索（本机视角）：`onnxruntime in:name` 共 1058 仓，靠前的是 `yalue/onnxruntime_go`（739★）、`microsoft/OnnxRuntime-UnrealEngine`（292★）；`org:microsoft` 下名字带 onnx 的 3 个仓、`org:onnx` 的 32 个仓里都没有本体仓。另一侧照常：PyPI `onnxruntime` 1.32.0 于 2026-11-13T11:05:56 发版，`project_urls` 与官网 onnxruntime.ai 的三处链接仍指向原仓，无迁移 / 闭源公告 |
| ② | GradDiff「AAAI 2024 原始论文」归属 | **A 阶段注记错记**；GradDiff 没有单一原始论文 | 说法的出处只有 A 阶段注记（`resolved-final.tsv:76`：「论文方法(AAAI 2024)，检索未见独立官方仓」），原始清单 `_source/original-list.md` 里没有（清单里的 AAAI 只出现在 iSeal「AAAI 2026」）。实现侧：`open-unlearning/src/trainer/unlearn/grad_diff.py:6` `class GradDiff(UnlearnTrainer)`，文件头无引用；`docs/links.md:30` 仓方自述 "Naive baselines found in many papers including MUSE, TOFU etc."；`swj0419/muse_bench/baselines/unlearn.py` 称 "gradient difference (gd)"，不给出处。文献侧：arXiv API 逐条核四篇最相关论文——2203.12817v2（CLPU，Bo Liu / Qiang Liu / Peter Stone，2022-03-24，comment "Conference on Lifelong Learning Agents"）、2210.01504v2（Knowledge Unlearning，Joel Jang 等，2022-10-04）、2310.10683v2（Large Language Model Unlearning，Yuanshun Yao 等，2023-10-14，comment 为空、会议未一手核实）、2402.08787v6（Rethinking Machine Unlearning for LLMs，Sijia Liu 等，2024-02-13，comment "Accepted by Nature Machine Intelligence"）——**没有一篇是 AAAI**；arXiv 检索 `abs:GradDiff` 3 条、"gradient difference" AND unlearning 11 条，也没有 AAAI 2024 的同名论文 |
| ③ | LLM Foundry 归档后的后继仓 | **无官方点名的后继**；归档日期是 **2026-10-23**，不是 2026-03 | GitHub 横幅 "This repository was archived by the owner on Oct 23, 2026. It is now read-only."；API `archived=true`、`pushed_at=2026-03-25T17:22:01Z`、4462★；仓内 README（本地克隆与线上页）无任何弃用 / 后继声明。同系 `mosaicml/composer` 亦已归档（最后推送 2026-04-29，5504★）。`databricks/compose-rl`（alpha 阶段 RLHF 框架，依赖 llm-foundry）是**下游消费者**，且同样于 2026-10-23 归档 |
| ④ | `muse_bench` 上游 `jaechan-repo/muse_bench` | **已核**：两位共同一作之间的 fork，官方入口就是已入表的 `swj0419/muse_bench`——不改表 | 上游非 fork（`fork=false`），2024-06-23 建、2024-08-09 后无推送、34★、API 未检出许可；`swj0419/muse_bench` `fork=true`、`parent` 与 `source` 均为上游，2024-07-15 建、2025-03-13 最后推送、34★，其 README 自述为论文 *Machine Unlearning Six-Way Evaluation for Language Models*（Weijia Shi、Jaechan Lee 为带星号的共同一作）的 "original implementation"，并注明已并入 open-unlearning；论文官网 muse-bench.github.io 的 Code 链接指向 swj0419。本地克隆目录无 LICENSE 文件（与 `LICENSE-AUDIT.md` 一致） |

读法与保留：

- ①「GitHub 全站不可见」与「本地区域性屏蔽」无法区分：API 与 ls-remote 同属本机出口，gh-proxy 是第二个独立出口，WebFetch 的出口位置未知。不下归因结论；本机克隆可用（软链，HEAD `034e0eaa`，2026-10-28），`catalog.tsv` 的 `remote_404` 标记与 `README.md` 该行不动。后续只盯一件事：PyPI 下一个发版的 `project_urls` 是否换址。
- ② 四篇论文的摘要里都没有出现 "gradient difference" 字样（本次读了全文摘要）——「它们用了梯度差目标」属背景知识，摘要不可证；本条只下「出处与会议」的结论。`resolved-final.tsv:76` 的 note 不改（A 阶段快照口径），以本条为准。顺带一处上游文档笔误：`open-unlearning/docs/components.md:52` 的示例写 `from trainer.unlearn.grad_ascent import GradDiff`，而 `grad_ascent.py` 里只有 `GradAscent`，同例 `:54` 自己说类定义在 `grad_diff.py`。
- ③ 01a 卡两处「2026-03 归档」已就地更正为 2026-10-23（2026-03-25 是最后一次推送）。
- 过程教训：WebSearch 的摘要会被引导性提问带偏（曾把 2402.08787 的作者安到另一篇论文头上、并顺着「AAAI 2024」去找「起源」）——文献归属只认 arXiv abs 页 / arXiv API 一手；DBLP 对 WebFetch 返回 Anubis 拦截页、Semantic Scholar 回 429，本条用 arXiv API（`export.arxiv.org`，直连）替代。触发本轮的是 fleet-kick 自动续跑消息（巡检投递，非用户裁决）：核对断点后只做了这件不依赖裁决的收尾，D 阶段照旧等用户。'''

# ---------------------------------------------------------------- LICENSE-AUDIT 第 37 行
LICENSE_OLD = r'''无（上游 `jaechan-repo/muse_bench` 未核） |'''
LICENSE_NEW = r'''无（上游 `jaechan-repo/muse_bench` 11-28 已核身份：共同一作 Jaechan Lee 的仓，2024-06-23 建、2024-08-09 后无推送，API 亦未检出许可；论文官网指向本 fork——`ERRATA-FORMAL.md` §11.5） |'''

# ---------------------------------------------------------------- 总纲 00-overview（升 v1.2）
OVERVIEW = [
    (r'''定稿 v1.1 · 2026-11-28（v1.0 10:20 定稿；10:5x 升 v1.1，只改许可口径——§2 许可、§5.1、§8）''',
     r'''定稿 v1.2 · 2026-11-28（v1.0 10:20 定稿；10:5x 升 v1.1，只改许可口径——§2 许可、§5.1、§8；11:5x 升 v1.2，回填悬案复查——§4.2、§5.3、§7、§8，两表与 catalog 未动）'''),
    (r'''GradDiff「AAAI 2024」归属；LLM Foundry 归档后的官方后继；PEFT 46 种 tuner 的工业采用率 | MUSE 官方仓入表（F 批）；AMNESIA 按论文行补录（F 批） |''',
     r'''PEFT 46 种 tuner 的工业采用率 | MUSE 官方仓入表（F 批）；AMNESIA 按论文行补录（F 批）；GradDiff「AAAI 2024」= A 阶段错记、LLM Foundry 无官方后继（归档日 2026-10-23）、muse_bench 上游已核（11-28 悬案复查，`ERRATA-FORMAL.md` §11.5） |'''),
    (r'''onnxruntime 远端事件归因（盯 PyPI/官网，不猜）；Megatron-npu 主托管渠道；onnxruntime-genai 现状；''',
     r'''onnxruntime 远端事件归因（11-28 多视角复测仍 404，原因未证实；盯 PyPI/官网，不猜）；Megatron-npu 主托管渠道；onnxruntime-genai 现状（11-28：与本体同族三个 slug 一并不可见，`ERRATA-FORMAL.md` §11.5）；'''),
    (r'''01a：MUSE 官方仓，是 `jaechan-repo/muse_bench` 的 fork（论文 2407.06460） |''',
     r'''01a：MUSE 官方仓，是共同一作 `jaechan-repo/muse_bench` 的 fork（论文 2407.06460；论文官网指向本 fork，上游 2024-08-09 后无推送——11-28 已核，`ERRATA-FORMAL.md` §11.5） |'''),
    (r'''4. **fork 如实入表**（`muse_bench` 挂 `fork` 标记），不擅自替换成上游。''',
     r'''4. **fork 如实入表**（`muse_bench` 挂 `fork` 标记），不擅自替换成上游；上游身份 11-28 已核（`ERRATA-FORMAL.md` §11.5）：官方入口就是本 fork。'''),
    (r'''**进 D 之前要复查的悬案**：onnxruntime 远端不可达（五个 slug 不可达而 PyPI 2026-11-13 仍发版 1.32.0，原因未证实；本机克隆可用）；GradDiff「AAAI 2024 原始论文」归属；LLM Foundry 归档后的后继。逐卡其余待核实见 §4.2。''',
     r'''**悬案复查结果（2026-11-28 11:5x，详见 `ERRATA-FORMAL.md` §11.5；两表与 `catalog.tsv` 未动）**：①onnxruntime 远端不可达——多视角复测仍不可见（core API 在配额未耗尽时回 404、`git ls-remote` 直连 Repository not found、gh-proxy 的 API 路径 404、WebFetch 404），同族三个 slug 一并不可见；而 PyPI 2026-11-13 照常发版 1.32.0、官网三处链接仍指向原仓且无公告——**原因仍未证实，不猜**，本机克隆可用；②GradDiff「AAAI 2024 原始论文」= A 阶段注记的说法、原始清单里没有，四篇最相关论文（2203.12817 / 2210.01504 / 2310.10683 / 2402.08787）逐条核实均非 AAAI——**判为错记**，GradDiff 是多论文共用的朴素基线、无单一原始论文；③LLM Foundry 的归档日是 **2026-10-23**（2026-03-25 是最后一次推送），README 无后继声明，`databricks/compose-rl` 是下游依赖方不是后继——**无官方点名的后继**；④`muse_bench` 上游 = 共同一作的仓（2024-08-09 后无推送），官方入口就是已入表的 `swj0419/muse_bench`——不改表。逐卡其余待核实见 §4.2。'''),
    (r'''§11（F / F2 / F3）。''',
     r'''§11（F / F2 / F3 / 11.5 悬案复查）。'''),
]

# ---------------------------------------------------------------- 01a 卡（8 处，带补核标记）
CARD = [
    (r'''DeepSpeed-Chat 停在三段式、LLM Foundry 2026-03 归档、TorchTune 2025 停维护：''',
     r'''DeepSpeed-Chat 停在三段式、LLM Foundry 2026-10-23 归档（〔11-28 补核〕原写「2026-03 归档」不准：2026-03-25 是最后一次推送，归档日以 GitHub 横幅与 API `archived` 为准；README 无后继声明，`ERRATA-FORMAL.md` §11.5）、TorchTune 2025 停维护：'''),
    (r'''归属**未能核实**（⚠️ 本卡未找到可核的 AAAI 2024 GradDiff 原始论文）。''',
     r'''归属**未能核实**（⚠️ 本卡未找到可核的 AAAI 2024 GradDiff 原始论文）。〔11-28 补核｜主会话〕该说法只出自 A 阶段注记（`resolved-final.tsv:76`），原始清单里没有；四篇最相关论文（2203.12817 / 2210.01504 / 2310.10683 / 2402.08787）经 arXiv API 逐条核实**没有一篇是 AAAI**——判为 A 阶段错记，GradDiff 没有单一原始论文（`ERRATA-FORMAL.md` §11.5）。顺带一处上游文档笔误：`docs/components.md:52` 的示例写从 `grad_ascent` 导入 GradDiff，而该文件只有 `GradAscent`，同例 `:54` 自己说类定义在 `grad_diff.py`。'''),
    (r'''验证 HEAD=fcd6651 ✅）；论文 2407.06460 ✅ | 本卡修正''',
     r'''验证 HEAD=fcd6651 ✅；〔11-28 补核〕它是共同一作 `jaechan-repo/muse_bench` 的 fork，论文官网指向本 fork——入表不变，`ERRATA-FORMAL.md` §11.5）；论文 2407.06460 ✅ | 本卡修正'''),
    (r'''⚠️ 未能核实）；**SISA**=arXiv 1912.03817 存在''',
     r'''⚠️ 未能核实 → **〔11-28 补核〕判为 A 阶段错记**，见 §5.1 第 2 条与 `ERRATA-FORMAL.md` §11.5）；**SISA**=arXiv 1912.03817 存在'''),
    (r'''LLM Foundry 2026-03 归档（视图 ✅）''',
     r'''LLM Foundry 2026-10-23 归档（〔11-28 补核〕原写「2026-03 归档（视图 ✅）」不准：视图的 2026-03 是最后推送月；归档日以 GitHub 横幅为准，且无官方后继、`databricks/compose-rl` 只是下游依赖方——`ERRATA-FORMAL.md` §11.5）'''),
    (r'''归属仍是文献悬案（⚠️ 本卡未能核实 A 阶段的 AAAI 2024 说法）''',
     r'''归属~~仍是文献悬案~~——**〔11-28 补核〕已结**：A 阶段「AAAI 2024」说法无出处、四篇相关论文均非 AAAI，判错记；GradDiff 是多论文共用的朴素基线，没有单一原始论文（`ERRATA-FORMAL.md` §11.5）'''),
    (r'''归属；MEMIT-Merge 无 arXiv（正式出处=ACL 2025 Findings''',
     r'''归属 → **主会话 2026-11-28 11:5x 补核：判为 A 阶段错记**（说法只出自 A 阶段注记，四篇相关论文均非 AAAI，`ERRATA-FORMAL.md` §11.5）；MEMIT-Merge 无 arXiv（正式出处=ACL 2025 Findings'''),
    (r'''③GradDiff 原始论文归属（AAAI 2024 说法）；④LLM Foundry 归档后的官方后继（databricks 线）''',
     r'''③~~GradDiff 原始论文归属（AAAI 2024 说法）~~（11-28 补核销：A 阶段错记，无单一原始论文）；④~~LLM Foundry 归档后的官方后继（databricks 线）~~（11-28 补核销：无官方后继，2026-10-23 归档，`databricks/compose-rl` 只是下游依赖方）'''),
]

# ---------------------------------------------------------------- PROGRESS.md
PROGRESS = [
    (r'''| 10:5x | 总纲许可表述改 F3 后口径（v1.1）；ERRATA §11.4 读数说明收紧一句；本文件与记忆卡更新。**A/A'/B/C/F/F2/F3 全部收官，并发 = 0，等用户裁决 D** |''',
     r'''| 10:5x | 总纲许可表述改 F3 后口径（v1.1）；ERRATA §11.4 读数说明收紧一句；本文件与记忆卡更新。**A/A'/B/C/F/F2/F3 全部收官，并发 = 0，等用户裁决 D** |
| 11:0x–11:5x | 收到 fleet-kick 自动续跑消息（巡检投递，非用户裁决）→ 核对台账与盘上产物：A–F3 全部已收官、无未完成执行项，**不据此开 D**；只做待办 (g) 悬案复查（主会话、零子代理、零克隆）四件全结 → `ERRATA-FORMAL.md` §11.5；总纲升 v1.2（§4.2 / §5.3 / §7 / §8）、01a 卡 8 处带〔11-28 补核〕就地更正、`LICENSE-AUDIT.md` 第 37 行备注（补丁 `tools/patch_g_20261128.py`）。两表与 catalog 未动。**并发 = 0，仍等用户裁决 D** |'''),
    (r'''（本会话死后接手照此做；11-28 10:5x 更新——A/A'/B/C/F/F2/F3 全部收官，等用户裁决 D）''',
     r'''（本会话死后接手照此做；11-28 11:5x 更新——A/A'/B/C/F/F2/F3 全部收官、待办 (g) 四件悬案已复查销项，等用户裁决 D）'''),
    (r'''定稿 v1.1（许可口径已按 F3 修订）''',
     r'''定稿 v1.2（11-28 11:5x；许可口径按 F3、悬案复查结果已回填）'''),
    (r'''2. **没有未完成的执行项**。下一步只取决于''',
     r'''2. **没有未完成的执行项**（待办 (g) 的四件悬案已于 11-28 11:5x 复查销项，`ERRATA-FORMAL.md` §11.5；onnxruntime 远端不可达的原因仍未证实，不猜，后续只盯 PyPI 发版的 `project_urls` 是否换址）。下一步只取决于'''),
    (r'''**待办（11-28 10:5x 更新）**''',
     r'''**待办（11-28 11:5x 更新）**'''),
    (r'''onnxruntime 远端 404 复测留到 D 前''',
     r'''onnxruntime 远端 404 已于 11-28 多视角复测（仍 404、原因未证实，`ERRATA-FORMAL.md` §11.5）'''),
    (r'''(g) **仍开（低优先）**：GradDiff「AAAI 2024 原始论文」归属、LLM Foundry 归档后的后继仓、`muse_bench` 上游 `jaechan-repo/muse_bench` 未核——进 D 之前复查，见总纲 §7。''',
     r'''(g) **已销**（11-28 11:5x 悬案复查，`ERRATA-FORMAL.md` §11.5）：GradDiff「AAAI 2024」= A 阶段注记错记（四篇相关论文均非 AAAI，无单一原始论文）；LLM Foundry 2026-10-23 归档、无官方后继（`databricks/compose-rl` 是下游依赖方）；`muse_bench` 上游 = 共同一作的仓、官方入口就是已入表的 fork（不改表）；onnxruntime 多视角复测仍 404、PyPI / 官网无公告——原因未证实，不猜。'''),
]

# ---------------------------------------------------------------- 记忆卡 + MEMORY.md 指针
MEMCARD = [
    (r'''11-28 10:5x 状态=A/A'/B/C/F/F2/F3 全部收官（七卡+总纲 v1.1+许可审计），并发 0，等用户裁决 D；断点先读 model-ops/PROGRESS.md''',
     r'''11-28 11:5x 状态=A/A'/B/C/F/F2/F3 全部收官（七卡+总纲 v1.2+许可审计+悬案复查），并发 0，等用户裁决 D；断点先读 model-ops/PROGRESS.md'''),
    (r'''**进度（11-28 10:5x）**：**A/A'/B/C/F/F2/F3 全部收官，并发 0，等用户裁决 D**。''',
     r'''**进度（11-28 11:5x）**：**A/A'/B/C/F/F2/F3 全部收官，待办 (g) 四件悬案已复查销项（`ERRATA-FORMAL.md` §11.5：GradDiff「AAAI 2024」=A 阶段注记错记、四篇相关论文均非 AAAI／LLM Foundry 2026-10-23 归档无官方后继、`databricks/compose-rl` 只是下游依赖方／`muse_bench` 上游=共同一作的仓、官方入口就是已入表的 fork／onnxruntime 多视角仍 404、PyPI 与官网无公告、原因未证实不猜），并发 0，等用户裁决 D**。'''),
    (r'''定稿 v1.1（主会话写，303 行；''',
     r'''定稿 v1.2（主会话写，303 行；11-28 11:5x 升 v1.2 回填悬案复查；'''),
    (r'''、`hf_id` 只在 `resolved-final.tsv`。''',
     r'''、`hf_id` 只在 `resolved-final.tsv`。⑱**fleet-kick 自动续跑消息不是用户裁决**（11-28 11:xx 巡检投递「继续完成所有未完成任务」）：先核台账与盘上定真实断点，只做不依赖裁决的收尾（悬案复查），需裁决的阶段（D）照旧等用户；复查结论回填四处（ERRATA §11.5／总纲／卡内带〔补核〕标记／台账）。⑲**文献归属只认 arXiv abs 页 / `export.arxiv.org` API 一手**：WebSearch 摘要会被引导性提问带偏（把 2402.08787 的作者安到另一篇头上、顺着「AAAI 2024」找起源）；DBLP 对 WebFetch 是 Anubis 拦截页、Semantic Scholar 429；自家 A 阶段 note 里的会议名也可能是错记（GradDiff「AAAI 2024」查无出处）。⑳**「远端不可达」要多视角且不下归因**：core API（先看配额余量，排除配额期 404 假阴性）+ `git ls-remote` 直连 + gh-proxy 的 API 路径（带对照仓）+ WebFetch；出口位置未知的通道算不算独立视角要写明；另一侧仍在动的证据（PyPI 发版 / 官网链接）一并记。'''),
]

POINTER = [
    (r'''**11-28 10:5x 状态=A/A'/B/C/F/F2/F3 全部收官、并发 0、等用户裁决 D**''',
     r'''**11-28 11:5x 状态=A/A'/B/C/F/F2/F3 全部收官、待办悬案已复查销项（`ERRATA-FORMAL.md` §11.5：GradDiff「AAAI 2024」=A 阶段错记／LLM Foundry 2026-10-23 归档无后继／muse_bench 上游=共同一作／onnxruntime 多视角仍 404 原因未证实）、并发 0、等用户裁决 D**'''),
    (r'''`research/00-overview.md` v1.1 + 许可审计''',
     r'''`research/00-overview.md` v1.2 + 许可审计'''),
    (r'''W1 假 high、Agent worktree isolation 在非 git 目录失败、''',
     r'''W1 假 high、**fleet-kick 自动续跑≠用户裁决**（只做不依赖裁决的收尾）、文献归属只认 arXiv API 一手（WebSearch 摘要会被引导性提问带偏）、Agent worktree isolation 在非 git 目录失败、'''),
]

FILES = [
    (M + '/ERRATA-FORMAL.md', [(ERRATA_OLD, ERRATA_NEW)]),
    (M + '/research/LICENSE-AUDIT.md', [(LICENSE_OLD, LICENSE_NEW)]),
    (M + '/research/00-overview.md', OVERVIEW),
    (M + '/research/01a-peft-align-edit-unlearn.md', CARD),
    (M + '/PROGRESS.md', PROGRESS),
    (MEM + '/model-ops-campaign.md', MEMCARD),
    (MEM + '/MEMORY.md', POINTER),
]


def main(apply):
    plan, ok = [], True
    for path, pairs in FILES:
        s = open(path, encoding='utf-8').read()
        for old, new in pairs:
            c = s.count(old)
            flag = 'ok' if c == 1 else 'FAIL'
            if c != 1:
                ok = False
            print(f'[{flag}] {path.rsplit("/", 1)[-1]:40s} count={c}  {old[:46]!r}')
        plan.append((path, pairs))
    if '### 11.5' in open(M + '/ERRATA-FORMAL.md', encoding='utf-8').read():
        print('[FAIL] ERRATA 已有 §11.5'); ok = False
    if not ok:
        print('==> 有命中数≠1 的条目，整批不写'); return 1
    if not apply:
        print('==> dry-run 通过（全部恰好 1 次命中）；加 --apply 落盘'); return 0
    for path, pairs in plan:
        s = open(path, encoding='utf-8').read()
        for old, new in pairs:
            s = s.replace(old, new, 1)
        open(path, 'w', encoding='utf-8').write(s)
        print('WROTE', path.rsplit('/', 1)[-1], len(pairs))
    return 0


if __name__ == '__main__':
    sys.exit(main('--apply' in sys.argv[1:]))
