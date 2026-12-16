# 02 · gr_decode_atten：SM80-120 四代束解码注意力

## 角色定位

`corelib/gr_decode_atten/`（图谱 L05，43 文件）用 **CuTe DSL（Python 写 CUDA 内核）**实现生成式推荐束解码阶段的注意力：上下文注意力 + topK 稀疏注意力 + LSE 合并三核管线，覆盖 Ampere→Hopper→Blackwell→SM120 四代架构（README.md:17）。它是 SID-GR 线缓存束解码的内核供应商（`examples/sid_gr/model/jagged_flash_attn_block.py:19` 明注 "uses the repo-vendored gr_decode_atten CuTe kernel"）。

## 内部结构

**接口层** `interface.py`（942 行）：`BeamDecodeAttn`（`:635` autograd.Function）/`beam_decode_attn`（`:835`）；三核=`_context_attention`（`:195`，张量核路径，tile 128/64 按 head_dim 选 `:253-254`）+`_beam_sparse_attention`（`:335`，topK 收集 CUDA 核）+`_combine`（`:423`，split-KV 部分累加 LSE 合并）；融合单核版 `_fused_context_beam`（`:514`）；split 数启发式 `num_splits_heuristic`（`:61`，`:57` 注释明言 ported from FA Hopper C++ heuristics.h——SM 占用 ≥85% 最小 split）；算力分发 `_get_compute_capability`（`:182`）。

**四代内核**：sm80 `src/sm80/flash_fwd.py`（1456 行）；sm90 `src/sm90/flash_fwd.py`（1911 行 WGMMA）；**sm100 `src/sm100/flash_fwd.py`（3132 行 Blackwell 主力：张量核+CLC 集群调度+TMA，19 方法 14 基建依赖）**；sm120 `src/sm120/flash_fwd.py`（**仅 76 行：SM80 逻辑+99KB 共显存容量适配，无独立内核**）；`src/decode/flash_fwd.py`（540 行 tile_m=1 标量 FMA 路径，无张量核指令，三代通用）。

**common 基建**：`tile_scheduler.py:183`（`SingleTileScheduler`）/`:305`（`StaticPersistentTileScheduler`）/`:51`（`ClcState` CLC 硬件调度共享态，1161 行五调度器）；`pipeline.py:213`（`PipelineAsync`）/`:412`（`PipelineUmmaAsync`）/`:423`（`PipelineAsyncUmma`，427 行九流水线类的生产者消费者 warpspecialization）；`softmax.py:33`（`Softmax`）/`:193`（`SoftmaxSm100`）；`mask.py:34/47`（32 位 R2P 位掩码，注释明言 inline PTX 避免移位 UB；`:15` 版权 "Copyright (c) 2025, Tri Dao"=FA 系移植）；`pack_gqa.py:140`（`PackGQA`，311 行 GQA 折叠）；`paged_kv.py:31`（`PagedKVManager`，268 行页表）；`seqlen_info.py:85`（`SeqlenInfoQK`）/`:238`（`SeqlenInfoQKNewK`，每 tile 一次 gmem 读齐序列长）；`cute_dsl_utils.py:61`（`load_cubin_module_data_patched`，154 行可 dump SASS 的修补版 cute.compile）；`common/utils.py:253`（`smid`）与源码/闭包哈希（843 行，JIT 缓存键）。

## 外部连接

上游被 SID-GR 训练/基准线消费（`jagged_flash_attn_block.py:50-69` 运行时注入 sys.path；`benchmark_beam_decode.py` 691 行 padded vs packed KV 对比）；引擎线注册为七后端之一（`gr_kernels/backends.py:44` `gr_decode_atten_backend_info`）；测试金标 `tests/reference.py:117`（`beam_context_attention_ref`）/`:183`（`beam_sparse_attention_ref`）/`:264`（`beam_attention_combine_ref`）/`:307`（`beam_attention_ref` 整体参照，396 行四参照+`:42` `generate_test_data`）+ test_beam（384 用例）/test_context（144 用例）/test_fwd（端到端）。

## 数据流

束解码一步：query（束宽 W 个位置）+ 上下文 KV（长序列，padded seqused_k 或 packed cu_seqlens_k 两形态 `interface.py:257-258`）→ 上下文注意力核按 SM 版本分派（tile_scheduler 持久化派发，pipeline 异步预取 KV 块，mask R2P 位掩码裁因果）→ 若 KV 太长按 num_splits 切片并发 → 各片产 (out_partial, lse_partial) → `_combine` 按 LSE 加权合并 → 与 topK 稀疏分支（每束收集的候选 KV）结果二次 LSE 合并。JIT 编译以 utils 的源码哈希为缓存键，同配置零重编译。

## 设计决策

1. **一代一文件而非宏分派**：四代张量核差异（Ampere mma.sync/Hopper WGMMA/Blackwell tcgen05+CLC）大到值得平行实现；sm120 反证——容量近似 SM80 时直接复用（76 行）。
2. **三核可拆可融合**：默认三核（可插中间逻辑），`_fused_context_beam` 提供融合出口——吞吐与灵活性二选一。
3. **CuTe DSL 而非 CUTLASS C++**：内核逻辑 Python 化便于 agent 时代维护，SASS 可 dump 验证（cute_dsl_utils）。
4. **诚实的移植标注**：heuristics/mask 等注明 FA/Tri Dao 来源——追上游 bug 修复时按 FA 仓对账。

## 新人提示

先读 `tests/reference.py` 四参照（数学形态最清楚）再进 interface.py；四代文件按 sm80→sm90→sm100 顺序读（复杂度递增）；调试用 `fa_logging.py` 的 FA_LOG_LEVEL 分级日志与 cute_dsl_utils 的 SASS dump；变长序列语义看 `seqlen_info.py`——padded/packed 双形态的选择影响所有上游调用方。
