# 08 · skills 优化与落地四技能：autotuning 模板库、wiki 问诊门、perf 实验环、monkey-patch 落地

## 角色定位

转换链（07 篇）解决「写出来」，这四个技能解决「调得快」与「落得进」：`tilegym-cutile-autotuning` 是穷举搜索配置设计手册（SKILL.md 240 行 + references 七篇，其中 `kernel-type-templates.md` 1252 行是九类 kernel 的复制粘贴模板库）；`tilegym-cutile-optimizing`（360 行）是知识 wiki 的「问题门控路由器」，强制 agent 先自诊再查库；`tilegym-improve-cutile-kernel-perf`（136 行）是单 kernel 迭代优化实验环；`tilegym-monkey-patch-kernels-to-transformers`（SKILL.md 仅 38 行，正文在 references 四篇）是把 kernel 落进 HuggingFace `transformers` 的非侵入集成方案，运行时载体是 `src/tilegym/transformers/monkey_patch.py`——699 行、十一个 `apply_tilegym_kernel_to_*` 模型族函数。

## 内部结构（带行号）

1. **autotuning：tune-once/cache/launch 三段式**。核心模式（SKILL.md:36-73）：模块级 `_autotune_cache` 字典缓存 `(best_cfg, tuned_kernel)` 二元组——关键在 kernel 对象也要缓存，热路径上每次 `replace_hints()` 会重编译慢 100-500×（:87 Pitfall #7）。设计哲学是「自底向上小而精，不是大空间裁剪」（:110）：cuTile 编译 0.5-1s/config 远重于 Triton，最终代码 ≤30 configs、收敛后 ≤8（:16、:20）。决策树（:114-133）按算术强度分流：compute-bound 走 TILE_M×TILE_N×TILE_K×occupancy×num_ctas 全搜，memory-bound 只搜 occupancy `[1,2,4,8]`——因为 `num_ctas>1` 的 TMA multicast 对无 tile 复用的逐元素访存零收益，CE Loss 12-config 实验仅 2.5% 增益且因编译成本被回退（:135-140 实证段）。1252 行模板库按 T1-T9 分章：T1 一维 elementwise（`kernel-type-templates.md:35`）、T2 in-place split-buffer（:143）、T3 标准 matmul（:245）、T4 persistent matmul（:381）、T5 FMHA（:499）、T6 FP8 W8A8（:693）、T7 grouped GEMM（:853）、T8 varlen attention（:923）、T9 dual-GEMM 融合（:1071，双累加器≈2× 寄存器/共享内存压力故低 occupancy 保守 tile）。停机判据诚实（SKILL.md:93-95）：speedup ∈ [0.98,1.02] 说明当前空间无效但先查维度覆盖再放弃；GPU 计时天然 ±5-10% 抖动，pass 后别为「确认」重跑。
2. **optimizing：问题门控的 wiki 路由**。反直觉的设计声明（SKILL.md:26-31）：「不要说『用 optimizing skill 优化』——强制预载会击穿门控、在 wiki 覆盖薄弱的 kernel 上可测地伤结果」，正确姿势是 `/goal` 只给目标。核心规则「Think first. Query second. Measure everything」（:46），开 wiki 前必须填五栏检查点（诊断/下一步/未解问题/什么答案会改变计划，:66-73），填不出「未解问题」就继续独立分析。三路由：Route 0 语言/API 合法性（:81-112）、Route 1 kernel 家族页九分类表（:133-143）、Route 2 实测症状→pattern 页七种（:148-169）、Route 3 技术页十篇（:186-201）。禁搜泛化词 `how to optimize this kernel`（:242-247），读完计划没变就停（:265-266）。教义段（:347-361）把 wiki 定位为「别台机器上的先验证据」：当前板测量与历史证据冲突时信当前。
3. **improve-perf：一次一格的实验环**。Setup 建 `cutile-perf-<kernel>-<date>` 分支并按算术强度分类（SKILL.md:32-35：<10 memory-bound、10-50 balanced、>50 compute-bound——分类只为排优先序，核心指标恒为 latency ms）。纪律：每迭代只改一处、10 分钟一轮（:50-51）、正确性不过立即 revert（:117）、改进 <2% 停（:125-130 决策表）、25 迭代封顶（:134）；进度写 `sandbox/perf_results.md` 五列表（:90-106）。references 六篇共 2515 行：optimization-playbook 413、cutile-api-reference 852（18 条 critical rules）、performance-model 638、ir-dump-guide 252、perf-knobs-catalog 191。
4. **monkey-patch：非侵入集成**。方法论（SKILL.md:17）：不改 transformers 源码，在模型实例化前替换其 submodule/类/init/forward/load 方法。人类入口极简（:21-23）：`/monkey-patch-kernels-to-transformers Qwen/Qwen3.5-0.8B`。四步工作流（:26-32）：环境准备→集成既有 kernel→auto-kernelize 自主造新 kernel（不达停机条件不歇）→汇报。运行时真身 monkey_patch.py 十一族函数：llama(:25)/deepseek_v2(:65)/qwen2(:119)/qwen3(:159)/gpt_oss(:241)/gemma3(:294)/mistral(:351)/phi3(:394)/olmoe(:438)/olmo3(:496)/lfm2_moe(:556)，公共底座 `_apply_tilegym_kernel`(:669)。qwen3.5 混合架构最有代表性（:159-239）：同时 patch 标准注意力层与 gated delta rule 线性注意力层，`use_cutile=True` 时 `Qwen3_5RMSNormGated`、`GatedDeltaNet.forward`、`Attention.forward`、`DecoderLayer.forward` 四连替换成 fused 版（:220-238）；RMSNorm 用 gemma3 变体因 Qwen3.5 是 `(1+w)*norm(x)` 风格（:197）。

## 外部连接

autotuning 的 references 与 `src/tilegym/suites/unsloth/cutile/` 强耦合——`ct_ops.py:46` 的共享 `autotune_configs()`（occupancy=[1,2,4,8]）被全 suite 复用（SKILL.md:230 列出 rope_embedding.py 的 split-buffer、grouped_gemm.py 的 persistent 等源码锚）。optimizing 直接消费 `wiki/cutile-knowledge-wiki/`（SKILL.md:44-46，详见 10 篇）。improve-perf 的正反判据挂在 `tests/suites/.../test_<kernel>.py` 与 `--print-record`。monkey-patch 与 09 篇的三层 JSON 库存共生（kernel-inventory-schema.md:14-22 目录布局），auto-kernelize 的北极星指标是「cuTile kernel coverage（GPU 时间占比）且端到端吞吐不降」（auto-kernelize.md:26-27），进度表五列 commit/coverage/throughput/status/description（:55-70）。

## 数据流

autotuning 数据流：kernel 分类→选 T 模板→`exhaustive_search(configs, stream, grid_fn, kernel, args_fn, hints_fn)`→缓存命中即 `ct.launch` 直发。improve-perf 数据流：baseline(iteration 0)→单变量改动→pytest 正确性→`--print-record` 取 latency→keep/revert 决策→git commit 留痕。monkey-patch 数据流：model_id 进 `tilegym_patch.py:25` 的子串分派（`"qwen3.5" in model_name.lower()` 等）→族函数按 bool 开关逐项替换 transformers 命名空间符号→模型实例化时拾取 TileGym 实现→运行时真调 tilegym kernel。

## 设计决策

- **编译成本预算思维**是 autotuning 全篇底色：≤30/≤8 config 阶梯、有向探测（30-100 config 一次性诊断不入源码，SKILL.md:112）都是对 cuTile 重编译的定价。
- **optimizing 与 improve-perf 分工**：前者管「何时查知识」的元认知门，后者管「怎么改代码」的实验纪律——叠加防住 agent 两大病：乱翻资料与乱堆改动。
- **coverage 而非 speedup 作 monkey-patch 主指标**：auto-kernelize 允许某次实验变慢只要不降吞吐（约束）且覆盖提升（目标），把「kernel 化程度」变成可单调追踪的量。
- **Schema 先行**：monkey-patch 强制新 kernel 以 FlashInfer Definition/Solution 元数据入库（SKILL.md:36-39），使 agent 跨 run 可盘点可复用——「auto-research 式 harness loop」能滚雪球的前提。

## 新人提示

调参先读 autotuning 的 Quick Reference（SKILL.md:32-98）+ 你的 T 模板章节即可，别通读 1252 行模板库；三大高频坑自查表在 :86-89（热路径 replace_hints/in-place 无 split-buffer/空搜索空间）。用 optimizing 前先写五栏检查点，否则门控失效。跑 monkey-patch 记住两个「只改」：monkey_patch.py 只动 `apply_tilegym_kernel_to_<name>` 函数、tilegym_patch.py 只动分派参数（auto-kernelize.md:34-35），扩散改动会破坏 auto-kernelize 的 git 基线假设（每实验一 commit）。十一族函数签名高度同构（rope/rms_norm/swiglu/attn/moe + use_cutile），读通 qwen3 一个即可举一反三。
