# 06 医疗影像 + 长尾域与 FAIL 巡礼：目录的诚实面

## 角色定位

两条收官线：L11 医疗 37 技能（bionemo- 19 + nv- 10 + dicom- 3 + digital-health- 4 + medtech 1，ls 实测）把 agent 带进药物发现与临床影像；L14 长尾 16 小族 43 技能收纳科学计算/运筹金融/内核工程/推理服务等散域——12 个非 PASS 技能中 7 个沉在这里，使长尾层同时成为目录诚实性的展窗。

## 内部结构

BioNeMo 19 件分两支：NIM 微服务封装十件——`bionemo-evo2-nim` 生成/分析 DNA 序列（`skills/bionemo-evo2-nim/SKILL.md:3-4`）、`bionemo-rfdiffusion-nim` 从头设计蛋白骨架（contigs 语法/motif scaffolding，`skills/bionemo-rfdiffusion-nim/SKILL.md:3-4`）、openfold2/3 折叠、diffdock 对接、molmim/genmol 生成、proteinmpnn、msa 检索与管线；KerMT 蛋白语言模型训练八阶段（setup→pretrain-scratch→continue-pretrain→add-cmim-pretrain→finetune→embed→infer→monitor），`bionemo-kermt-embed` 从任意 encoder 检查点抽分子嵌入（`skills/bionemo-kermt-embed/SKILL.md:3`）。临床影像线：`nv-segment-ct` 跑 VISTA3D CT 分割并记录 label-map 证据（`skills/nv-segment-ct/SKILL.md:3`）、`nv-reason-cxr` 胸片推理冒烟（"Not for diagnosis or clinical reporting"，`skills/nv-reason-cxr/SKILL.md:3`）、`dicom-series-to-volume` DICOM→HU NIfTI（`skills/dicom-series-to-volume/SKILL.md:3`）、临床 ASR 飞轮四阶段——`digital-health-clinical-asr-finetune` 是第 4 阶段"KER>0.3 触发 Parakeet TDT v2 SFT"（`skills/digital-health-clinical-asr-finetune/SKILL.md:3`）、`medtech-model-evidence-export` 导出证据包到 MLflow（`skills/medtech-model-evidence-export/SKILL.md:3`）。

长尾精选：cuOpt 七件（含故意不收录的 cuopt-developer——"Modify, build, test, debug, and contribute to NVIDIA cuOpt"，`skills/cuopt-developer/SKILL.md:4`，贡献者向）；TileGym 七件（CuTe→Triton/Julia 转换与调优，improve-kernel 版本号 v2026.4.11 日期式）；Earth2Studio 气候七件；RAG 三件；Dynamo 四件；Warp 三件；CUDA-Q 量子两件；单件族 cuDF/DALI/Data Designer/G-Assist/RTX Remix/portfolio-optimization/skill-finder/skill-card-generator。

## 外部连接

BioNeMo NIM 技能面向 build.nvidia.com 托管 API 或自托管双模式；KerMT 走容器化训练并支持 HF_TOKEN 拉检查点（`skills/bionemo-kermt-embed/SKILL.md:3`）。临床线证据链外接 MLflow。cuopt-developer 直连 cuOpt 源仓开发流（components.d 例外注册，`catalog-exceptions.yml:12-16`）。RAG 三件接 NVIDIA RAG Blueprint（`skills/rag-blueprint/SKILL.md:3`：deploy/configure/troubleshoot 全动作面）。

## 数据流

医疗主线双轨：发现轨（Evo2 生成→RFDiffusion 骨架→ProteinMPNN 序列→DiffDock 对接）与临床轨（DICOM 预检→转 NIfTI→VISTA3D 分割/胸片推理→证据导出）。飞轮思想贯穿：临床 ASR 四阶段（setup→build 合成基准→eval KER 评分→finetune 触发）与 TAO 的 DEFT、物理 AI 的 i4h 同构——**数据飞轮是这个仓库的通用组织范式**（`skills/i4h-workflow/SKILL.md:3`：总览路由不执行）。

## 设计决策与 FAIL 巡礼

医疗技能的合规自觉显式化：nv-reason-cxr/dicom 系技能在 description 就声明"Not for diagnosis or clinical use"（`skills/nv-reason-cxr/SKILL.md:3`）——把免责写进触发面。FAIL 巡礼按 tour step-16 走七个样本，三种形态：**缺证据型**（dynamo-recipe-runner/rag-eval 等 6 个，"Tier 3 live agent evaluation: not available"，`skills/dynamo-recipe-runner/BENCHMARK.md:12-13`）；**真 findings 型**（tilegym 三件，`skills/tilegym-cutile-python/BENCHMARK.md:16-17` 要求 owner 修复后重跑；earth2studio-data-fetch；hsb-flash）；**INCOMPLETE**（cudf，"Required evidence is missing"，`skills/accelerated-computing-cudf/BENCHMARK.md:3`）。FAIL 集中在长尾层的原因不难猜：族小、owner 少、评测资源轮不到——12 个非 PASS 里 TAO/DOCA/Jetson/医疗/VSS 大族仅 hsb-flash 一个。

## 新人提示

医疗技能先读免责边界再读用法；长尾引用前必查 benchmarks.json verdict 与 skills_without_results 两份名单（19 个无结果技能多数在长尾：mcore 五件/dynamo 四件/rag 三件/earth2studio 三件/deepstream-generate-pipeline/digital-health-clinical-asr-setup/nemoclaw-user-guide/physical-ai-infra）。cuopt-developer 在目录但不在 393 账本——引用时要说明它的例外身份（`catalog-exceptions.yml:13-16`）。
