# recsys-examples ONBOARDING——NVIDIA 生成式推荐系统全栈示例仓导览

> 图谱坐标：4759 节点 / 9369 边 / 14 层 / 15 步 tour，fingerprints 802 文件 @ `37c404d8`（2026-10-27，"fix(dynamicemb): load tables named `<scope>/<name>` without listing per lookup (#509)"）。
> 仓库本地路径：`/usr-data/data2/repos/agent-repos/NVIDIA/recsys-examples`；图谱在仓内 `.understand-anything/knowledge-graph.json`。
> 本文全部行号锚已对源码逐条核实（2026-11-12）。

## 1. 这是什么仓库

NVIDIA 官方的**生成式推荐（Generative Recommenders）端到端示例仓**：上游训练（HSTU 排序/检索、SID-GR 语义 ID 生成）到下游推理（分页 KV、连续批服务、AOTInductor C++ 部署、Triton Server），配五大 GPU 核心库。README.md:9 列 HSTU recommender examples（TorchRec+Megatron-Core+DynamicEmb 训练，优化注意力走 `fbgemm_gpu_hstu`）；README.md:15-17 列三大 GPU 库（DynamicEmb 动态嵌入表、RecSys KVCache Manager、Beam search decode attention）；README.md:20 介绍 Talos——**agent 驱动的 PyTorch 自动优化**（README.md:24：DIN/DIEN/HSTU/OneRec 负载实测 2.22×–3.29× 加速，明文支持 Claude Code/Codex 等 coding agent 驱动）。

**五库三线**是本仓的骨架记忆法：
- **五库**（`corelib/`）：dynamicemb（动态嵌入 KV 表）、hstu（SM90 手写 HSTU 注意力内核）、gr_decode_atten（束解码注意力 CuTe DSL，SM80-120 四代）、recsys_kvcache_manager（KV 分层）、talos（调优 agent）；
- **三线**（`examples/`）：HSTU 训推线（`examples/hstu/`）、SID-GR 训练线（`examples/sid_gr/`）、GR 推理引擎线（`examples/sid-gr-inference/`，仓内一手代码而非子模块——见 README 勘误第 1 条）；
- **四个子模块**（`.gitmodules:1-13`）：`third_party/cutlass`、FBGEMM（**fork** `jiayus-nvidia/FBGEMM` 分支 `recsys-examples-dev`，非上游主线）、FlexKV（分层 KV 存储）、nv-embedding-cache。

体量：802 个分析文件，其中 Python 520 / cpp 31 / c 37 / cu 29 / cuh 13（scan-result.json 实证）——Python 为壳、CUDA/C++ 为核的双层形态。容器基座 `docker/Dockerfile`（389 行）：`:1` 基于 NGC PyTorch 26.07，`:18-21` 起 base_fbgemm/base_triton/devel/build 四阶段构建 Triton Server r26.07。

## 2. 全景地图：14 层速览

| 层 | 名称 | 要点 |
|---|---|---|
| L01 | 仓库治理与 CI | blossom-ci（NVIDIA 内部 CI）、pre-commit、三套 docker 镜像 |
| L02 | dynamicemb 核心 | `key_value_table.py` 4155 行全仓最大 Python 文件 + src/ CUDA 哈希索引 |
| L03 | dynamicemb 测试与基准 | 3646 行表容器主测试、nsys 剖析/旭日图工具链 |
| L04 | hstu Hopper 内核 | 前向 1476/反向 2342 行 TMA+WGMMA+warpspecialization 主循环 |
| L05 | gr_decode_atten | common 基建（五调度器/九流水线）+ sm80/90/100/120 四代内核 |
| L06 | recsys_kvcache_manager | GPU 池/host pinned/FlexKV 三层 + fake 算子（torch.export 兼容） |
| L07 | talos 调优 Agent | 优化循环机制 + veloq profiling observer + 34 技能件 |
| L08 | examples/commons | 三线共享：jagged CUDA/Triton 算子、批构造、分布式工具 |
| L09 | examples/hstu 训练与模型 | Triton HSTU 注意力 3106 行全仓最大 Triton 文件、融合算子 |
| L10 | examples/hstu 推理与 AOTI | Triton Python 后端三模型、AOTInductor C++ 导出 |
| L11 | examples/sid_gr 训练 | GPT 式 SID 模型 + jagged FA 块 + 层级束搜索 |
| L12 | sid-gr-inference 引擎 | `continuous.py` 3904 行连续批调度核心、gr_kernels 七后端 |
| L13 | sid-gr-inference 测试 | 连续批状态机 1889 行全矩阵 + 权重热更四件套 |
| L14 | 示例测试汇总 | TP 正确性/融合注意力/分页 KV 金标 |

推荐阅读序：**库→示例→引擎**（图谱 tour 步 1-15 亦此序）：先 dynamicemb（步 2-4）→ hstu 内核（步 5）→ gr_decode_atten（步 6）→ KV 分层（步 7）→ talos（步 8）→ commons（步 9）→ HSTU 线（步 10-11）→ SID-GR 线（步 12）→ 推理引擎（步 13-14）→ 测试收尾（步 15）。

## 3. dynamicemb：动态嵌入 KV 表核心

**全仓最大 Python 文件** `corelib/dynamicemb/dynamicemb/key_value_table.py`（4155 行）：`DynamicEmbCache`（`:2330`，21 方法）、`DynamicEmbStorage`（`:2462`，32 方法）、`HybridStorage`（`:3092`，27 方法）——多级存储状态机、checkpoint 值布局解析、UVM 张量与表指针管理。

**淘汰评分**是灵魂：`scored_hashtable.py`（1872 行）`ScoredHashTable`（`:86` 抽象基类）/`LinearBucketTable`（`:291`，34 方法）实现 **LruLfu 复合评分——每个 key 双物理分字（时间戳+频次）**，`:541` 明注 "Number of physical score words per key. 2 for the LruLfu (timestamp, frequency)"；`:349` LruLfu 路由把 insert-and-evict 走专用驱逐 cubin；`:1395` 保持多字评分布局的转储兼容。用户自定义评分函数可 **JIT 运行时编译**（`dynamicemb/jit/score_jit.py`，210 行）——README.md:32 的 time-decayed LFU 即此产物。

**准入控制**（哪些 key 配进表）：`embedding_admission.py:43`（`KVCounter`）、`:180`（`FrequencyAdmissionStrategy` 频率准入）、`:307`（`ProbabilisticAdmissionStrategy` 概率准入），策略基类在 `types.py:516`。**训练→服务增量同步**闭环：`incremental_dump.py:29`（`DeltaDumpResult` 结构化记录：keys/values/evicted/slot 索引/元数据）、`:324`（`incremental_dump`）、`:455`（`replay_increment`——免全量 checkpoint 重载同步服务副本，README.md:25 钉版）、`:717`（`pop_evicted_keys` 配合 `EvictedItemMode.RETAIN_KEY`）。**键归属是规则不是元数据**：`key_ownership.py:61`（murmur3_fmix64）、`:132`（`owning_shard`）、`:158`（`owned_key_mask`）——键→rank 现算。

**表容器与配置**：`batched_dynamicemb_tables.py:553`（`BatchedDynamicEmbeddingTablesV2`，45 方法，2388 行）+ `:527`（`_ReplayJob`）；配置权威 `dynamicemb_config.py`（1141 行）。**优化器族不是重造**：`optimizer.py:37` 引 FBGEMM `EmbOptimType`，`:40-54` `DynamicEmbOptimType` 只定义 FBGEMM 没有的成员且字符串值与之同类可 `==` 互比较。**分片与规划**（仿 TorchRec）：`shard/embedding.py:84`（`ShardedDynamicEmbeddingCollection` 扩展 TorchRec 上下文携带 LFU 频率计数器）；`planner/planners.py:558`（`DynamicEmbeddingShardingPlanner`，1083 行）；`planner/plan.py:261`（`fusion_key`）/`:329`（`per_rank_storage`）/`:476`（`topology_minus`——DynamicEmb 先结算自身表容量再让 TorchRec 规划余量）。**CUDA 底座**：`src/dynamic_emb_op.cu`（1028 行 torch 算子桥）、`src/index_calculation.cu`（252 行哈希桶定位）、`src/table_operation/insert_and_evict.cu`（475 行满桶受害者逐出）、`src/lookup_kernel.cuh`（1102 行查表主内核）。

## 4. hstu：Hopper WGMMA 注意力内核

`corelib/hstu/hopper/` 是 HSTU 注意力的 **SM90 手写落地**：前向主循环 `mainloop_fwd_sm90_tma_gmma_ws.hpp`（1476 行，TMA 加载+WGMMA+warpspecialization，含 FP8 64×64 共享转置类）、**反向主循环 `mainloop_bwd_sm90_tma_gmma_ws.hpp`（2342 行，HSTU 库最大文件）**——`:577-588` 可见 dO/Q/Rab 多生产者 TMA 流水线（producer_acquire/barrier 协议）。**配置中枢** `kernel_traits.h`（1107 行）：瓦片形状/WGMMA atom/流水线级的编译期 trait；`static_switch.h`（140 行）按 head_dim/dtype 静态分派；`seq_len.h:5`（`VarSeqLenTraits` 变长序列 trait）；`named_barrier.hpp`（100 行）约定 warpspecialization 屏障编号；前后向瓦片调度 `tile_scheduler.hpp`（207 行）/`tile_scheduler_bwd.hpp`（101 行）；TMA 写回 epilogue 前后向双模板（225/370 行）。

**Python 接口** `hstu_attn_interface.py`（1011 行）：`:439`（`HSTUAttnVarlenFunc` autograd）、`:726`（`hstu_attn_varlen_func`）、`:813`（`HstuAttnQKVPackedFunc`）；**FP8 双向量化**入口 `:32`（`quantize_for_two_directions`，e4m3 上限 448.0/e5m2 上限 57344.0 的 descale 计算）。**双实现并存**：`csrc/hstu_attn/src/`（kernel_traits.h 444 行等）是独立一套——hopper/ 与 csrc/ 平行维护，接线看工程侧选择。CMake `corelib/hstu/CMakeLists.txt`（96 行）+ Makefile 测试目标（tt/vt/fm/bm/am）。

示例线的消费侧在 `examples/hstu/`：注意力工厂 `modules/hstu_attention.py:317`（`create_hstu_attention`，`:341` CUTLASS 路径/`:361` TRITON 路径分发）；融合大件 `ops/fused_hstu_op.py:1106`（`fused_hstu_op` 总装，1173 行，`:75` `FusedHSTULayerFunction` autograd）；自研回退内核 `ops/triton_ops/triton_hstu_attention.py`（**3106 行全仓最大 Triton 文件**）：`:45` 引 `triton.language.extra.tlx`、`:704` 起主循环含 **TLX 流水线双版**（`:737-757` local_view/barrier_wait 流水线协议）。注意 `fused_hstu_op.py:69-72`：**Blackwell 路径显式不支持 contextual tokens**（两处 ValueError）。

## 5. gr_decode_atten：四代架构束解码注意力

`corelib/gr_decode_atten/` 用 **CuTe DSL（Python 写 CUDA）**实现生成式推荐的束解码注意力，接口层 `interface.py`（942 行）：`:61`（`num_splits_heuristic`，`:57` 注释明言"ported from FA Hopper C++ heuristics.h"——SM 占用 ≥85% 最小 split 数）；`BeamDecodeAttn`（`:635`，autograd.Function）与 `beam_decode_attn`（`:835`）；**三核管线**=上下文注意力（`:195` `_context_attention`，张量核）+ 稀疏注意力（`:335` `_beam_sparse_attention`，topK 收集 CUDA 核）+ LSE 合并（`:423` `_combine`）；融合单核版 `:514`（`_fused_context_beam`）；算力分发 `:182`（`_get_compute_capability`）。

**四代架构分层**：sm80 `src/sm80/flash_fwd.py`（1456 行，Ampere 张量核）；sm90 `src/sm90/flash_fwd.py`（1911 行，Hopper WGMMA）；**sm100 `src/sm100/flash_fwd.py`（3132 行，Blackwell 主力：张量核+CLC 硬件调度+TMA，14 个共享基建依赖）**；sm120 `src/sm120/flash_fwd.py` **仅 76 行=SM80 逻辑+99KB smem 容量适配，无独立内核**；另有 `src/decode/flash_fwd.py`（540 行，tile_m=1 标量 FMA 路径，无张量核指令，SM80/90/100 通用）。**common 基建**：`tile_scheduler.py`（1161 行）Single/StaticPersistent/LPT/LPTBwd/Varlen 五调度器+CLC 共享态；`pipeline.py`（427 行）九管线类（PipelineAsync/CpAsync/TmaAsync/TmaUmma 等）；`mask.py:34/47`（32 位 R2P 位掩码，注释明言"Uses inline PTX to avoid shift-by-type-width UB"，`:15` 版权行 **"Copyright (c) 2025, Tri Dao"**——FA 系移植）；`pack_gqa.py`（311 行 GQA 打包）；`paged_kv.py`（268 行分页 KV 页表）；`seqlen_info.py`（329 行每 tile 一次 gmem 读齐序列长）；`cute_dsl_utils.py`（154 行可 dump SASS 的修补版 cute.compile）；`utils.py`（843 行源码/闭包哈希作 JIT 缓存键）。

正确性金标 `tests/reference.py`（396 行四参照实现）；测试三件（test_beam 384 用例/test_context 144 用例/test_fwd 端到端）。

## 6. recsys_kvcache_manager 与 talos：KV 分层 + 调优 Agent

**KV 分层**（`corelib/recsys_kvcache_manager/`）回答"推理期 KV 放哪"：用户门面 `kvcache_manager.py:27`（`KVCacheManager` 17 方法，全委托后端）；默认实现 `default_kvcache_backend.py:21`（`DefaultKVCacheBackend`，GPU/主机协调，FlexKV/native 惰性加载）；**FlexKV 后端** `flex_kvcache_manager.py:99`（`FlexKVStorage`，690 行）`:75` 定义运行时布局 **[layer, block, kv, token, head, dim]**；原生主机层 `native_host_kvcache_manager.py:32`（pinned 内存）；GPU 池 `gpu_kvcache_manager.py:25`（`DeviceKVCache` 槽位分配）+ C++ 实现 `src/gpu_kvcache_manager_impl.cpp`（645 行，allocate 175 行/offload 页三路）。**torch.export 兼容**靠 `fake_kvcache_manager_ops.py`——shape-only shim（`:61` `_new_dynamic_size`），不建模可变态但保算子 schema（README.md:30 的"torch.export-compatible backend"）。配置 `kvcache_config.py:65`（`get_kvcache_config`）。基准 `examples/hstu/inference/benchmark/inference_benchmark_flexkv.py`（742 行）覆盖三缓存层命中场景（GPU/主机/SSD，`:187` 起）——README.md:35 钉版。

**talos**（`corelib/talos/`）把 PyTorch 优化做成 agent 循环：`README.md:6-12` 自述"profile the real run → reads the traces → rewrites the hot spots → verifies every change end to end……Nothing is guessed"；技能表 `README.md:55-58`：`torch-optimize`（主循环）/`nsys-profile-analysis`/`ncu-profile-analysis`/profile-query CLI。构建钩子 `corelib/talos/setup.py:16-32`（`BuildWithVeloq`——wheel 构建期从 veloq GitHub Releases 下载二进制+技能 tarball 并 sha256 锁定，`:26` 明言与 veloq 自己的 install.sh 同源）；装包即预编译 C++ profiling observer（`skills/compile_observer.py`，38 行——坏工具链装期暴露）；观测器与分析器 `skills/torch_perf_analysis/python/profiler.py`（464 行，模块钩子+NVTX）与 `correlate.py`（863 行，parquet 每流 GPU 时间线）。**内置被测负载**：`examples/hstu/`（`model.py` 148 行紧凑 HSTU：RMSNorm→UVQK 联合投影→因果 SiLU 注意力→门控输出，刻意轻依赖）与 `examples/onerec/`（`model.py` 274 行带价值头的 SID 生成器）。

## 7. 三条示例线：训练、推理与连续批引擎

**commons 公共层**（`examples/commons/`）：批构造 `datasets/hstu_batch.py:214`（`HSTUBatch`，`:506` `is_batch_valid` 66 行校验；`:28` DistType/`:178` FeatureConfig）与 `gpt_sid_batch.py`（330 行 SID 序列批）；集合通信 `ops/collective_ops.py`（657 行 split/gather/splitv/gatherv+分组 allgatherv+六个 autograd Region）；**Triton jagged 内核集 `ops/triton_ops/triton_jagged.py`（1360 行）**：`:258`（`_JaggedDenseBmmFunction`）/`:480`/`:540` 五个 autograd Function；分布式 `distributed/sharding.py`（297 行 DMP/Megatron-DDP 双路）、`batch_shuffler.py`（667 行按注意力负载均衡）；启动层 `utils/initialize.py:44/60`（分布式初始化与模型并行组）；观测 `utils/nvtx_op.py`（229 行前后向 NVTX 钩子）与 `utils/perf.py`（740 行 NVLink/IB 带宽探测+HSTU FLOPs 公式）。

**HSTU 训推线**（`examples/hstu/`）：训练入口 `training/pretrain_gr_ranking.py:57/76`（create_ranking_config+main，203 行）；训练器 `examples/hstu/training/trainer/training.py:142`（`train_with_pipeline`）——注意 `:19-31` 全部 `commons.*` 导入（**导入根=examples/ 目录**，多根结构是本仓 import 分析的主要坑）；推理直起 `inference/inference_gr_ranking.py:43`（`RunningMode` 枚举，478 行四段式）；Triton Python 后端三模型（`inference/triton/hstu_model/model.py` 442 行等）；**AOTI 线** `inference_aoti/export_inference_gr_ranking.py:192`（362 行导出器：训练模型→可导出模型→torch.export 打包）、`:390-408`（aoti_compile_and_package+load_aoti 回放）、`cpp_inference/CMakeLists.txt`（224 行匹配 libstdc++ ABI）+ `nve_loader_plugin.h`（NVE 插件）；pytree 注册示例 `register_hstubatch_pytree_example.py`（231 行，HSTUBatch/KJT 序列化为可导出 pytree 节点）。

**SID-GR 训练线**（`examples/sid_gr/`）：`model/gpt_model.py:195`（`SIDGRModel`，1207 行）/`:90`（`SIDGRDecoder`）/`:328`（挂 `BeamSearch`）；层级束搜索 `beam_search/beam_search.py:7`（`BeamSearch` 类，`:20` codebooks 形状 [num_items, num_hierarchies]）；**jagged FA 块 `model/jagged_flash_attn_block.py`**：`:19` 明注"uses the repo-vendored gr_decode_atten CuTe kernel"、`:50-69`（`_ensure_gr_decode_atten_on_path` 运行时把 corelib/gr_decode_atten 注入 sys.path）、`:78`（`JaggedGPTLayer`）——训练/预填走标准 FA2、缓存束解码切仓内 CuTe 内核；基准 `benchmark/benchmark_beam_decode.py`（691 行 padded vs packed 上下文 KV 对比）。

**sid-gr-inference 引擎线**（`examples/sid-gr-inference/src/gr_inference/`）：**心脏是 `gr_serving/continuous.py`（3904 行）**：`:92`（`GRMemoryBudget`）、`:270`（`GRContinuousScheduler` 25 方法）、`:794`（`GRContinuousServingExecutor` 73 方法）——beam 感知连续批调度：预填准入/解码步批规划/CUDA 图桶/池租约/内存预算状态机（19 个直接依赖、154 条被引边全仓最高）；进程内门面 `gr_serving/api.py:20`（`GRInProcessServingFacade` 30 方法，HTTP/gRPC 可外包它）；**内核生态** `gr_kernels/backends.py:38-44`（torch/sgl_kernel/torch.compile/trtllm_aligned/flashinfer/flash_attn/gr_decode_atten 七后端注册）+ `registry.py:32`（`KernelBackendRegistry` 能力注册）；预填抽象 `gr_kernels/prefill/base.py:62`（`PrefillAttention` 契约）；**束路径 KV** `gr_kv/`：`layouts.py:46`（`TensorSpec` 刻意不 import torch 的纯形状契约）+ `beam_kv.py`（109 行短解码 KV）+ `context_kv.py`（75 行共享长上下文）；模型侧 `gr_models/qwen3/layers.py:56`（`Qwen3RMSNorm`）/`:92`（`Qwen3LayerOps`）/`:164-183`（基准后端层：fused RMSNorm+packed QKV GEMM，1863 行）；**权重热更**（盘上/CUDA IPC 双路径+slime RL 工作流，`docs/weight_hot_update.md` 218 行）。

## 8. 测试矩阵与新人上手路线

**深水区测试**：dynamicemb 表容器主测试 `corelib/dynamicemb/test/test_batched_dynamic_embedding_tables_v2.py`（**3646 行**：严格容量扩张/LFU 加权/混合存储尺寸/批次对照+`PyDictStorage` 参照实现）；LFU 黄金对照 `test/unit_tests/test_lfu_scores.py`（389 行确定性频次校验）；**引擎连续批状态机全矩阵 `examples/sid-gr-inference/tests/test_continuous_scheduler.py`（1889 行，全测试区最大）**；HTTP 服务全链 `test_serving_http.py`（913 行）；权重热更四件套（model/coordination/disk/tensor，含 pickle RCE 阻断断言）；束解码生成五测试类 `examples/sid_gr/tests/test_beam_decode_generate.py`（1035 行：索引正确性/预填解码冒烟/seqused_k 掩码/端到端/束隔离）。TP 正确性底座 `examples/hstu/test_utils.py`（595 行）+ `test/tensor_parallel/` 三件；分页注意力金标 `test_paged_hstu_attn_kernel.py`（541 行）。

**新人路线（建议两周）**：第 1 天读 README+跑 `corelib/dynamicemb/example/example.py`（1142 行 MovieLens 全流程：LRU-LFU 衰减评分/训练/增量转储回放）；第 2-4 天 dynamicemb 三件（key_value_table 主类→scored_hashtable 评分→incremental_dump 增量同步）；第 5-7 天 gr_decode_atten（先 tests/reference.py 金标再看 interface.py 三核管线，四代内核按 sm80→sm100 顺序）；第 2 周 HSTU 线（hstu_config→triton_hstu_attention→fused_hstu_op→inference_gr_ranking）+ 引擎线（continuous.py 状态机→backends 注册→Qwen3 层）。性能调试三件套：`examples/commons/utils/nvtx_op.py` 钩子 + nsys + talos torch-optimize 技能。

---

### 附：锚点索引（60 处，全部源码核实）

README.md:9/15/16/17/20/24/25/30/32/35 · .gitmodules:1-13 · docker/Dockerfile:1/18-21 · key_value_table.py:2330/2462/3092(4155 行) · scored_hashtable.py:86/291/349/541/1395 · batched_dynamicemb_tables.py:527/553 · incremental_dump.py:29/324/455/717 · optimizer.py:37/40-54 · embedding_admission.py:43/180/307 · types.py:516 · key_ownership.py:61/132/158 · shard/embedding.py:84 · planners.py:558 · plan.py:261/329/476 · dynamic_emb_op.cu(1028 行) · insert_and_evict.cu(475 行) · mainloop_fwd(1476 行)/mainloop_bwd:577-588(2342 行) · kernel_traits.h(1107 行) · hopper/hstu_attn_interface.py:32/439/726/813 · interface.py:57/61/182/195/335/423/514/635/835 · sm100/flash_fwd.py(3132 行) · sm120/flash_fwd.py(76 行) · decode/flash_fwd.py(540 行) · tile_scheduler.py(1161 行) · mask.py:15/34/47 · cute_dsl_utils.py(154 行) · kvcache_manager.py:27 · default_kvcache_backend.py:21 · flex_kvcache_manager.py:75/99 · native_host_kvcache_manager.py:32 · gpu_kvcache_manager.py:25 · gpu_kvcache_manager_impl.cpp(645 行) · fake_kvcache_manager_ops.py:61 · kvcache_config.py:65 · inference_benchmark_flexkv.py:187(742 行) · talos/README.md:6-12/55-58 · talos/setup.py:16-32/26 · compile_observer.py(38 行) · correlate.py(863 行) · hstu_batch.py:28/178/214/506 · triton_jagged.py:258/480/540(1360 行) · initialize.py:44/60 · pretrain_gr_ranking.py:57/76 · hstu/training/trainer/training.py:19-31/142 · hstu_attention.py:317/341/361 · triton_hstu_attention.py:45/704/737-757(3106 行) · fused_hstu_op.py:69-72/75/1106(1173 行) · inference_gr_ranking.py:43 · export_inference_gr_ranking.py:192/390-408 · gpt_model.py:90/195/328(1207 行) · examples/sid_gr/beam_search/beam_search.py:7/20 · jagged_flash_attn_block.py:19/50-69/78 · continuous.py:92/270/794(3904 行) · api.py:20 · backends.py:38-44 · registry.py:32 · layouts.py:46 · qwen3/layers.py:56/92/164-183(1863 行) · test_batched_dynamic_embedding_tables_v2.py(3646 行) · test_continuous_scheduler.py(1889 行) · example.py(1142 行)
