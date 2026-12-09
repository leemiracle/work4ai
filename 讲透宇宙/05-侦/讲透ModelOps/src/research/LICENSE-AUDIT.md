# 许可审计 · catalog `license` 列的三态与逐仓实况

> 2026-11-28 · 主会话（glm-5.4）独立核对，**零 API 调用**。证据三类：① GitHub 原始响应 `_raw/api/*.json`、`_raw/f/api-*.json`；② 本地克隆仓根的 LICENSE 类文件原文（锚=仓根相对路径:行号，HEAD 见 `catalog.tsv` 的 `commit` 列）；③ 打包元数据（`pyproject.toml` 等）。
> 起因：写 `00-overview.md` 时发现 `pytorch/ao`、`git-lfs`、`xformers`、`SMAC3`、`langfuse` 这些明显有许可的仓在 `catalog.tsv` 里记成 `none`，追下去发现是列口径问题。
> 适用范围：262 个有 slug 的行里 `license` 不是标准 SPDX id 的全部 **41 行**（`none` 37 + `NOASSERTION` 4）。

## 0. 结论

1. **GitHub API 的 `license.spdx_id` 有三态**：标准 SPDX id / `NOASSERTION`（仓内有许可文件，但 licensee 归不成单一 SPDX——混合、双重、带附加条款都会这样）/ `null`（未检出许可文件）。`catalog.tsv` 的 `none` 在 **F3 之前**把后两态折叠成了一态：`tools/resolve.py:180-181` 的 `meta_of()` 写了 `if lic == 'NOASSERTION': lic = 'none'`。同表的 SEARCH_TOP 路径（`resolve.py:435`、`:462`）和 F 批的 `tools/supplement_f.py` 没有这层折叠，所以留下 4 行 `NOASSERTION`——**同一列两套口径**。
2. **37 个 `none` 的真实构成** = **19 行被折叠的 NOASSERTION**（本地 19/19 有 LICENSE 文件）+ **15 行 API null**（本地 15/15 无 LICENSE 文件）+ **3 行没有 `/repos` 响应记录**（onnxruntime / otfusion / MergeLM）。
3. **"无许可"被高估了一倍**。262 行里真没有许可文件的是 **17 行**（15 + otfusion + MergeLM），不是 37。按仓内原文重算：**宽松许可 234（89%）/ 非宽松 11 / 无许可文件 17**。原总纲写的"Apache + MIT = 209/262 ≈ 80%"是 API 已归类口径，F3 后应读作"宽松许可约九成"。
4. **合规上要单独看的 14 个**（§2 的 ★ 标记行）：非商用 2（stylegan2、StyleMapGAN）、源码可得 3（lakeFS、alibi = BSL 1.1；phoenix = Elastic 2.0）、copyleft 5（deepchecks = AGPL-3.0；另有 4 行 API 已归类的 GPL-3.0 ×2 / LGPL-3.0 ×2）、社区许可 1（PurpleLlama）、以及"主体宽松但有例外"的 3 个（RobustBench 部分模型权重、litellm `enterprise/`、langfuse `ee/`）。其中 **deepchecks = AGPL-3.0、StyleMapGAN = CC BY-NC、alibi = BSL 1.1、PurpleLlama = 社区许可** 四条此前没有任何卡片或台账记录。

## 1. 三态对照

| API 返回 | slug 行数 | 本地有 LICENSE 文件 | catalog（F3 前） | catalog（F3 后） | 说明 |
|---|---|---|---|---|---|
| 标准 SPDX id | 221 | — | 原 id | 不变 | Apache-2.0 114 / MIT 95 / BSD-3-Clause 5 / BSD-2-Clause 2 / LGPL-3.0 2 / GPL-3.0 2 / CC-BY-4.0 1 |
| `NOASSERTION`，被折叠 | **19** | 19 / 19 | `none` | `NOASSERTION` | 13 个实为宽松许可，6 个不是（见 §2-A） |
| `NOASSERTION`，未折叠 | 4 | 4 / 4 | `NOASSERTION` | 不变 | 3 个实为宽松许可，StyleMapGAN 是 CC BY-NC |
| `null` | **15** | 0 / 15 | `none` | `none` | 真无许可文件；1 个在 `pyproject.toml` 里声明了 Apache-2.0 |
| 无 `/repos` 响应记录 | 3 | 1 / 3 | `none` | `none` | onnxruntime 有 MIT LICENSE（远端 404，见 06 卡）；otfusion、MergeLM 无 |

> 合计 221 + 19 + 4 + 15 + 3 = 262。无 slug 的 45 行也挂 `no_license` 标记，那是"没有仓"而非"没有许可"，读数时排除。

## 2. 逐仓证据（41 行）

锚的读法：`LICENSE:3` = `repos/<org>/<name>/LICENSE` 第 3 行。★ = 合规上要单独看。

### A. 被折叠的 19 行（API = NOASSERTION，catalog 记 none）

| # | slug | 族 | 仓根许可文件 | 实况 | 证据 |
|---|---|---|---|---|---|
| 1 | NVIDIA/TensorRT-LLM | E/infer | LICENSE | Apache-2.0（项目主体）；内含第三方分段 MIT / BSD 3-Clause | `LICENSE:3` "This project is licensed under the Apache 2.0 license"；`:21`（Bitcoin Core, MIT）；`:28`（causal-conv1d, BSD 3-Clause） |
| 2 | NVIDIA/Megatron-LM | E/train | LICENSE | BSD 三条款式（"applies to all files unless otherwise noted"）+ 第三方代码 Apache-2.0 | `LICENSE:1-26`；`:28-42`（"LICENSE FOR Facebook, huggingface, Google Research, LLaVA, Mamba, TinyZero and vLLM code — Apache License"） |
| 3 | BerriAI/litellm | E/gw | LICENSE | ★ MIT，`litellm/enterprise/` 目录除外 | `LICENSE:1-4` |
| 4 | langfuse/langfuse | D/mon | LICENSE | ★ MIT（`ee/` 双轨，见 05 卡） | `LICENSE:9` |
| 5 | pytorch/pytorch | B/debug | LICENSE + NOTICE | BSD 三条款式；NOTICE 列第三方（含 Apache） | `LICENSE:59` |
| 6 | pytorch/ao | A/quant | LICENSE | BSD 三条款式 | `LICENSE:5` |
| 7 | facebookresearch/xformers | A/context | LICENSE | BSD 三条款式 | `LICENSE:10` |
| 8 | automl/SMAC3 | D/hpo | LICENSE.txt | BSD 三条款式 | `LICENSE.txt:10` |
| 9 | hyperopt/hyperopt | D/hpo | LICENSE.txt | BSD 三条款式（05 卡：`pyproject.toml:6` 声明 BSD-3-Clause） | `LICENSE.txt:7` |
| 10 | tensorly/tensorly | A/lowrank | LICENSE.txt | BSD 三条款式 | `LICENSE.txt:7` |
| 11 | git-lfs/git-lfs | D/data | LICENSE.md | MIT（附一段 BSD 文本） | `LICENSE.md:1`、`:28` |
| 12 | RobustBench/robustbench | C/adv | LICENSE | ★ 代码 MIT；Model Zoo 部分模型权重另有许可（Hendrycks2019Using / Pang2020Boosting / Gowal2020Uncovering = Apache 2.0；Ding2020MMA = CC BY-NC-SA 4.0；Rony2019Decoupling = BSD 3-Clause） | `LICENSE:1`、`:4-9` |
| 13 | NVIDIA-NeMo/Guardrails | C/guard | LICENSE.md + LICENSE-Apache-2.0.txt + LICENCES-3rd-party | Apache-2.0（第三方分段 MIT） | `LICENSE.md:4`；`LICENSE-Apache-2.0.txt:2`；`LICENCES-3rd-party:3` |
| 14 | Arize-ai/phoenix | D/mon | LICENSE | ★ Elastic License 2.0（ELv2，非 OSI） | `LICENSE:1` |
| 15 | treeverse/lakeFS | D/data | LICENSE | ★ Business Source License 1.1（Change License = Apache-2.0） | `LICENSE:1`、`:63` |
| 16 | SeldonIO/alibi | B/attrib | LICENSE | ★ Business Source License 1.1（Change License = Apache-2.0；Additional Use Grant：非营利教育机构可生产使用） | `LICENSE:1-11` |
| 17 | deepchecks/deepchecks | B/attrib | LICENSE | ★ AGPL-3.0-or-later | `LICENSE:6-8` |
| 18 | NVlabs/stylegan2 | M/latent | LICENSE.txt | ★ NVIDIA Source Code License-NC（非商用；02 卡 L242 已记） | `LICENSE.txt:4` |
| 19 | meta-llama/PurpleLlama | C/guard | LICENSE | ★ Llama 3.2 Community License（自定义社区许可） | `LICENSE:1-3` |

小计：宽松 13（#1–13）/ 源码可得 3（#14–16）/ AGPL 1（#17）/ 非商用 1（#18）/ 社区许可 1（#19）。逐行分类依据是归档的原始响应里 `license.spdx_id == "NOASSERTION"`（22 行 22/22 命中，无一条是 null）。

### B. 未折叠的 4 行（API = NOASSERTION，catalog 也记 NOASSERTION）

| # | slug | 族 | 仓根许可文件 | 实况 | 证据 |
|---|---|---|---|---|---|
| 20 | GGZ14/BetterBench | B/eval | LICENSE | Apache-2.0 | `LICENSE:1-3` |
| 21 | contentauth/c2pa-rs | C/wm | LICENSE-APACHE + LICENSE-MIT | 双重许可 Apache-2.0 / MIT | `LICENSE-APACHE:1`；`LICENSE-MIT:1` |
| 22 | EvolvingLMMs-Lab/lmms-eval | B/eval | LICENSE | MIT（主干沿用 lm-evaluation-harness）+ 新增模型/数据集代码 Apache-2.0 | `LICENSE:1`、`:25` |
| 23 | naver-ai/StyleMapGAN | M/latent | LICENSE | ★ CC BY-NC 4.0（非商用） | `LICENSE:2` |

### C. API 返回 null 的 15 行（仓根无 LICENSE / COPYING / NOTICE 文件）

| # | slug | 族 | 本地 | 元数据里的许可声明 |
|---|---|---|---|---|
| 24 | Aaquib111/edge-attribution-patching | B/mech | 克隆 | 无 |
| 25 | adamkarvonen/SAEBench | B/mech | 克隆 | 无 |
| 26 | aimagelab/TransFusion | M/rebasin | 克隆 | 无 |
| 27 | FMInference/H2O | E/kv | 克隆 | 无（06 卡：仅 README 徽章写 MIT） |
| 28 | guy-dar/mini-vec2vec | M/align | 克隆 | 无 |
| 29 | licong-lin/negative-preference-optimization | A/unlearn | 克隆 | 无 |
| 30 | mlfoundations/task_vectors | A/merge | 克隆 | 无 |
| 31 | neptune-ai/neptune-client-scale | D/track | 克隆 | `pyproject.toml:39` `license = "Apache License 2.0"`、`:47` classifier |
| 32 | nlpxucan/WizardLM | D/syn | 克隆 | 无 |
| 33 | NUSTM/MEMIT-Merge | A/edit | 克隆 | 无 |
| 34 | rjha18/vec2vec | M/align | 克隆 | 无 |
| 35 | soumith/net2net.torch | M/morphism | 克隆 | 无 |
| 36 | steerapi/stitchnet | M/stitch | 克隆 | 无（02 卡已标"无许可"） |
| 37 | swj0419/muse_bench | A/unlearn | 克隆 | 无（上游 `jaechan-repo/muse_bench` 11-28 已核身份：共同一作 Jaechan Lee 的仓，2024-06-23 建、2024-08-09 后无推送，API 亦未检出许可；论文官网指向本 fork——`ERRATA-FORMAL.md` §11.5） |
| 38 | zyxxmu/DSnoT | A/prune | 克隆 | 无 |

### D. 没有 `/repos` 响应记录的 3 行（归档里找不到它们的 `/repos` 响应；`resolved-final.tsv` 的 license 直接落 `none`）

| # | slug | 族 | 本地 | 实况 | 证据 |
|---|---|---|---|---|---|
| 39 | yule-BUAA/MergeLM | A/merge | 克隆 | 仓根无 LICENSE 文件 | — |
| 40 | sidak/otfusion | M/rebasin | 克隆 | 仓根无 LICENSE 文件 | — |
| 41 | microsoft/onnxruntime | E/conv | 软链 | MIT；远端 API 404（`remote_404`，06 卡"五证"） | `LICENSE:1` |

> 行号口径：本节按 **slug** 计数（与 `catalog.tsv` 一行一 slug 对齐）。`resolved-final.tsv` 里 §2-A 的 19 个 slug 占 **22 行**——`pytorch/pytorch`（L148、L284）、`deepchecks/deepchecks`（L126、L316）、`meta-llama/PurpleLlama`（L192、L195）各有一个同名重复条目；§2-C/D 的 18 个 slug 各 1 行。合计 40 行 license=none。

## 3. 读数与处置

- **读数**：`catalog.tsv` 的 `license` 列是"GitHub API 口径"。`NOASSERTION` = 有许可文件但未归类，**不等于没有许可**，要查本文件 §2；`none` = API 没检出许可文件（或没有记录）。引用任何仓的许可前以仓内 LICENSE 原文为准。
- **已做（F3，fixer glm-5.3）**：去掉 `resolve.py:180-181` 的折叠；把 §2-A 的 19 个 slug（`resolved-final.tsv` 里 22 行）从 `none` 还原为 `NOASSERTION`；重跑 `finalize_catalog.py` + `w4_readme.py`；`ERRATA-FORMAL.md` §11.4 记录前后计数。任务书 `TASKBOOK-F3.md`，结果 `REPORT-F3.md`。预期重跑后 `catalog.tsv` 的 slug 行：`none` 37→18、`NOASSERTION` 4→23、`no_license` 标记 74→55，其余计数不变。
- **不做**：不把 §2 的人工判定回写成 SPDX id（会混淆"API 口径"与"人工口径"）；§2-C/D 的 18 行保持 `none`。
- **对既有文档的影响**：各卡里的"license=none / 无 SPDX"表述是 F3 前的列口径，其中关于仓内实况的陈述不变（06 卡六行、05 卡 Hyperopt、04 卡 RobustBench、02 卡 stylegan2、03 卡 alibi 均与本审计一致）；新增事实四条见 §0 第 4 点，已写入总纲 §2。
- **方法教训**：① 元数据列的"空值"要问是哪种空——本例 `none` 混了三种状态，直到把原始响应、本地文件、catalog 三方对齐才看清；② 粗关键词分类器 41 行里错了 4 行（alibi、lakeFS 被判成 Apache-2.0——BSL 文本含 "Change License: Apache"；deepchecks 被判成 GPL——"GNU Affero" 含 "GNU"；TensorRT-LLM 被判成 MIT——文件里并列三种），**许可判定必须读到条款首行**；③ 软链仓的本地 HEAD 可能早于 API 读数日（如 phoenix 05-28、Megatron-LM 09-07），许可变更发生在其间的话本地读不到——本审计未发现这种情形，但口径要写明。
