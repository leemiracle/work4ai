# 讲透 NVIDIA/skills（Agent Skills 生态库）

> 源仓：/usr-data/data2/repos/agent-repos/NVIDIA/skills（GitHub NVIDIA/skills，镜像目录+能力治理框架）
> 采样 commit：392ab8ab2587345a9d86240967f666bd59ac82ca（2026-10-02 内容态）

## 全链状态表

| 阶段 | 状态 | 产物与指标 |
|---|---|---|
| understand 图谱 | ✅ | 829 节点 / 791 边 / 14 层 / 16 步 tour / validator 0 issues / fingerprints 829 文件 @392ab8ab（仓内 `.understand-anything/knowledge-graph.json`） |
| NOTES-DIGEST | ✅ | 205 条批阶段甄别笔记（`.understand-anything/NOTES-DIGEST.md`） |
| onboard-input | ✅ | 247KB 精简输入（14 层+16 步+30 hub） |
| onboarding | ✅ | `onboarding/ONBOARDING.md` 11,760 非空格字符 / 8 节 / 52 行号锚 |
| explain | ✅ | `explain/` 6 篇，非空格 2,549-3,144/篇，六节结构，锚 14-18/篇（合计 95） |
| 勘误清单 | ✅ | 本文 §勘误 14 条（全部本会话盘上实证） |

**图谱层结构**：L01 治理 8 文件 / L02 catalog 账本 5 / L03 信任管线与文档站 12 / L04 插件分发 15 / L05 TAO 75 技能 / L06 DOCA 60 / L07 NeMo 49 / L08 Nemotron+NVFlare 15 / L09 Jetson 38 / L10 Holoscan/Isaac/HSB 17 / L11 医疗 37 / L12 视频分析 28 / L13 物理 AI 31 / L14 长尾 43。技能族实测（ls）：TAO 75、DOCA 60、NeMo 线 49（mbridge 20/relay 10/automodel 4/rl 4/fabric 2/retriever 2/mcore 5/nemoclaw 1/launch-nemo-rl 1）、Nemotron 6+NVFlare 9、Jetson 38、Holoscan 9+HSB 7+Isaac 1、医疗 37（bionemo 19/nv- 10/dicom 3/digital-health 4/medtech 1）、视频 28（deepstream 6/vss 15/rtvi 3/amc 4）、物理 AI 31（i4h 14/paidf 6/physical-ai 6/foundationpose 2/omniverse 3）、长尾 43。

**评测账本**（benchmarks.json）：393 技能 / 3,660 结果行 / PASS 381 / FAIL 11 / INCOMPLETE 1 / 19 无结果。

## 勘误清单（14 条，全部源文件实证）

1. **白名单三件套裁剪口径**：`.understandignore` 只保留每技能 SKILL.md/BENCHMARK.md/README.md；394 目录×2 + 仅 3 个 README（deepstream-import-vision-model/deepstream-profile-pipeline/hsb-ip-def）= 791 白名单文件，图谱 skills/ 下非三件套文件实测 0。技能的 references/evals/assets/scripts 全在图谱外。
2. **bundled 提取器缺失（自写替代实证）**：skill-card-generator 的捆绑脚本 discover_assets.py（32.6KB）/render_card.py/validate_submission.py 在盘存在（`skills/skill-card-generator/scripts/`，SKILL.md:62-66 引用）但不在扫描集——图谱对"技能自带脚本"零覆盖；本图谱阶段的技能卡/结构化事实提取均由分析侧自写替代完成，引用此类内容须回仓核实。
3. **12 非 PASS 技能全名单**（11 FAIL + 1 INCOMPLETE）：accelerated-computing-cudf（INCOMPLETE，`skills/accelerated-computing-cudf/BENCHMARK.md:3`）、dynamo-recipe-runner、dynamo-troubleshoot、earth2studio-create-prognostic、earth2studio-data-fetch、hsb-flash、physical-ai-infrastructure-setup-and-resilient-scaling、rag-blueprint、rag-eval、tilegym-converting-cutile-to-julia、tilegym-cutile-autotuning、tilegym-cutile-python。两种 FAIL 形态：6 个"Tier 3 live agent evaluation: not available"（缺证据）+ 5 个真 findings。
4. **eval-exception 是图谱标签不是仓内标记**：仓内 grep "eval-exception" 零命中；它是图谱对 12 个非 PASS BENCHMARK.md 节点打的标签（tag 分布实测 12 节点）。引用时说"目录保留 FAIL 技能并公开 BENCHMARK.md"即可，勿虚构仓内标签文件。
5. **19 无评测结果技能清单**在 benchmarks.json `skills_without_results`：mcore 全五件、dynamo 四件、rag 三件、earth2studio 三件（datasource/deterministic-forecast/create-diagnostic 之外的两 FAIL 也在）、deepstream-generate-pipeline、digital-health-clinical-asr-setup、nemoclaw-user-guide 等——工程流程类技能是 Tier-3 双跑测评的结构性盲区。
6. **catalog-exceptions 故意不收录的两条**：cuopt-developer（"Contributor-facing skill, intentionally uncataloged, per cuOpt team 2026-06-01"，`catalog-exceptions.yml:12-16`）与 nvidia-skill-finder（直改 PR 维护，:17-21）。注意 cuopt-developer 目录内工件齐全（SKILL/BENCHMARK/skill-card/skill.oms.sig 俱全）——"不收录"指不入 versions/benchmarks 账本（393）与不被 components.d 注册，不是缺件；目录数 394 与账本 393 差 1 即此。
7. **同族链式 related 边占 91%**：图谱 380 条 related 边中 347 条连接同产品前缀技能（TAO↔TAO、DOCA↔DOCA），跨族协作关系主要靠根数据面（versions/benchmarks/README 表）表达——做跨域分析勿把族内链式当跨域信号。
8. **根证书签名链实测**：nv-agent-root-cert.pem 为 ECDSA P-384 / ecdsa-with-SHA384 自签 CA（Subject=Issuer=CN=NVIDIA Agent Capabilities CA, O=NVIDIA Corporation），X509v3 CA:TRUE，有效期 2026-04-01→9999-12-31（事实永不过期，仓内无轮换策略）。验证链：skill.oms.sig（每技能）→ 该根证书（`README.md:249-256` 给 model_signing verify certificate 命令）。
9. **FAIL ≠ 无效**：hsb-flash verdict FAIL（pass threshold 50%，`skills/hsb-flash/BENCHMARK.md:15-16`）但 codex 侧 Correctness +49pp / Effectiveness +69pp / Efficiency +28pp（:55-61）——判决由 Tier 2 抓出 references/phase-details.md 六段重复内容的 HIGH DUPLICATE 主导（:82-95）。读 BENCHMARK 不能只看 verdict 行。
10. **CHANGELOG 日期倒挂笔误**：[0.3.0] 标 2025-05-21（`CHANGELOG.md:10`）早于 [0.2.0] 的 2026-03-31（`CHANGELOG.md:22`）与 [0.1.0] 的 2026-03-23——0.3.0 应为 2026 年笔误。
11. **jetson customize 计数口径**：jetson-customize-* 实为 9 件（camera/clocks/fan/mgbe/nvpmodel/pcie/pinmux/uphy/usb）+ jetson-derive-carrier 才凑成 10 个硬件定制技能；图谱 L09 描述"10 个 customize-*"口径混计。
12. **manual-components.yml 是临时妥协**：文件头自注"TEMPORARY — remove after Computex 2026"（`.github/scripts/manual-components.yml:5`）——Physical AI 源仓私有、pull 会泄未发布材料，改为直改 PR + 手工清单登记（isaac/omniverse/physical-ai 系）。
13. **sync 不删目录的历史坑（官方注释钉版）**：prune-orphans.sh 自述"Teams consistently assume deregistration removes the catalog copy (Dynamo, TAO/tao-run-on-lepton, and cuOpt all hit this)"（`.github/scripts/prune-orphans.sh:11-13`），并设双保险：components.d 解析失败整轮跳过剪枝、超 PRUNE_CAP 全不删仅告警（:22-27）。
14. **skills/ 镜像性的第三方实证**：hsb-flash 的 BENCHMARK.md 引用源路径 `team-skills/holoscan/holoscan-sensor-bridge/hsb-flash/SKILL.md`（:71）——评测跑在产品仓树上，报告随镜像流入本仓。另注意 nvidia-skill-finder 在 plugins/ 内有独立全套副本（含自己的 skill.oms.sig 与 18 条 evals.json 路由评测），与 skills/ 主副本并存。

## 产物索引

- `onboarding/ONBOARDING.md` — 8 节导览：仓库定位 / catalog 三本账 / 信任管线四层 / 插件分发 / 九大族版图 / 同步管线 / FAIL 诚实面 / 上手路径与口径陷阱
- `explain/01-治理与信任管线.md` — 三本账+四层证据+签名链+分发线
- `explain/02-TAO训练生态.md` — 75 技能视觉工厂：发射门+四动词+五平台+DEFT
- `explain/03-DOCA网络栈.md` — 60 技能三层：部署/数据面库/服务工具
- `explain/04-NeMo-Nemotron训练线.md` — mbridge 20 件性能工程+语音/联邦两翼
- `explain/05-Jetson边缘与Holoscan实时.md` — 设备生命周期链+实时感知栈+HSB IP 线
- `explain/06-医疗长尾与FAIL巡礼.md` — BioNeMo/临床影像+长尾 16 族+12 非 PASS 三形态

## 字数口径

本组产物采信"非空格总字符"口径（与 SB3/Gymnasium 轮一致）；explain 系列目标 2,000-3,000、实测 2,549-3,144（锚密度所致微超），onboarding 11,760。锚格式 `文件:行号`，markdown 技能库的行号锚全部经源文件核实（2026-11-13）。
