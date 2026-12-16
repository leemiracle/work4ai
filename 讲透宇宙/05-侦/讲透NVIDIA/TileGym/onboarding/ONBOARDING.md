# TileGym Onboarding：NVIDIA cuTile kernel 训练场

> 仓 /usr-data/data2/repos/agent-repos/NVIDIA/TileGym（v1.5.1，__init__.py:74）。多后端算子库+agent 技能包+知识 wiki 三合一；锚均经源码核实，文件首现给全路径，后文短名。

## 1. 定位：cuTile kernel 训练场

README.md："a playground for experimenting with CUDA Tile"——tile 化 GPU kernel 训练场，终点是把 kernel 接进 Llama 3.1、DeepSeek V2 等真实 LLM。门槛 CUDA 13.1+ 且 Blackwell，Ampere 需 13.2+。四条腿：src/tilegym 算子库（一套 API 四后端）、skills/ 九张技能卡、wiki/ 冻结快照库、tests 双档测试+CI 回归门禁。钥匙：**不是推理引擎，是 kernel 健身房**——同一算子四套实现互为对照。

## 2. 核心运行时：_REGISTRY 与四后端探测

src/tilegym/backend/dispatcher.py：全局注册表 `_REGISTRY={算子名:{后端名:实现}}`（dispatcher.py:31）；`register_impl(name,backend)` 注册（dispatcher.py:34）；`dispatch(name,fallback_backend="pytorch")` 装饰公开算子（dispatcher.py:60），按 `get_current_backend()` 查表（dispatcher.py:81），未命中退 fallback 再退默认桩。三道防御：kwargs 显式 `backend=` 供对照实验（dispatcher.py:76）；`DISABLE_FALLBACK=1` 把静默降级变硬报错（dispatcher.py:102）；tilecpp 的 nvcc 探测懒执行且缓存（dispatcher.py:85）。降级告警按三元组去重（dispatcher.py:107）；`get_available_backends_for_op`（dispatcher.py:144）与 `print_registry_info`（dispatcher.py:198）盘点覆盖面。

backend/selector.py：cutile 看 `import cuda.tile as ct`+`cuda.tile.tune` 可导入（selector.py:30），`TILEGYM_DISABLE_CUTILE=1` 强关（selector.py:47）；tilecpp 要 nvcc≥13.3（selector.py:54），先廉价模块导入检查（selector.py:89），`nvcc --version` 子进程懒执行（selector.py:57，TILECPP_NVCC_PATH 可覆盖）；cutile-rs 宽松探测——cargo 在 PATH 或 .so 未过期（selector.py:149）；triton 恒 True，tileir 要 `ENABLE_TILE=1`（selector.py:20）。默认后端 "cutile"（selector.py:185），`set_backend` 切换且 tilecpp 快速失败（selector.py:232），`CUTILE_TUTORIALS_BACKEND` 预载（selector.py:208）。包根 __init__.py:6 先校验 torch；:42 cutile 可用时挂 experimental 一次性警告（experimental.py 的 `@experimental_kernel`）；autotune.py:20 按 (pyfunc,occupancy,num_ctas,device) 缓存编译 kernel。

## 3. ops.py：1370 行算子分派中枢

src/tilegym/ops/ops.py（1370 行）：42 个 `@dispatch`+1 个不分派的 `get_fused_swiglu_module`（ops.py:113，内部自分派）=43 公开算子。RoPE 双式（ops.py:27/44，fallback triton）；SwiGLU（ops.py:81/96）；归一化三式（ops.py:134/247/278）；注意力族 fmha 四式（ops.py:313-456）、mla 三式+sparse（ops.py:484-581）、gemma 两式（ops.py:773/791）、attention_sink 两式（ops.py:995/1041）、swa（ops.py:1244）；GEMM 族（ops.py:633/891/920/963/1092）；MoE（ops.py:820）；线性注意力两式（ops.py:1181/1213）；nvfp4（ops.py:1285）；mamba2 前后向（ops.py:1326/1346，fallback_backend="cutile"=单实现硬失败变体）。默认实现全是 NotImplementedError 桩。注册方式**导入即注册**：src/tilegym/ops/__init__.py:18-58 按 `is_backend_available` 条件导入四后端子包；cutile 失败降 None 仅告警（ops/__init__.py:21），cutile_rs 失败还 discard 出 `_AVAILABLE_BACKENDS` 保持同步（ops/__init__.py:49）。attn_interface.py/moe_interface.py 供 monkey_patch 消费。

## 4. cutile 后端：参照实现源

src/tilegym/ops/cutile/（44 模块），cuTile-Python 原生后端+skills 转换链输入参照。范本 matmul.py：`_matmul_kernel`（cutile/matmul.py:215）配 dtype 分档配置（cutile/matmul.py:66）；持久变体 `_static_persistent_matmul_kernel`（cutile/matmul.py:290）；`exhaustive_search` 调参（cutile/matmul.py:434），最优配置 `replace_hints` 固化（cutile/matmul.py:461），持久网格 `min(NUM_SMS//num_ctas,cdiv(M,TM)*cdiv(N,TN))*occupancy`（cutile/matmul.py:438）——SM 有界、tile 步进消化剩余工作。入口 `register_impl("matmul",backend="cutile")`（cutile/matmul.py:494）按 `static_persistent` 分流（cutile/matmul.py:522）。2D swizzle 保 L2 局部性（cutile/matmul.py:43）。

全仓最大 mamba2.py（2021 行）是状态递推范本：八 kernel 对应 chunk 算法各阶段——chunk_cumsum（mamba2.py:833）、fwd_pass_state（mamba2.py:857）、compute_out（mamba2.py:1016）、compute_out_swap（mamba2.py:1055）、bwd_pass_state（mamba2.py:1100）、compute_dd_dcb_dx（mamba2.py:1202）、compute_da_db_dc_ddt（mamba2.py:1303）；tile 逻辑抽成 `_co_tile`（mamba2.py:27）等 host 函数；每 kernel 独立 `*_autotune_configs`（mamba2.py:644-831 八个）。入口 mamba2_chunk_forward/backward（mamba2.py:1951/1971）编排 host 流水。mla.py:285、softmax.py:394 为注册样例；activation 子包（geglu/gelu/relu）最简逐元素范本。

## 5. tilecpp 后端：28 .cuh + 33 .py

src/tilegym/ops/tilecpp/（find 实测 28 .cuh、33 .py）走 CUDA C++：.cuh 写 kernel，薄 Python 调度经 `TileCppKernel` 用 `nvcc -tilecubin` 模板实例化编译成 cubin（_cuda_utils.py:293），三级缓存=进程内 `_global_kernel_cache`（_cuda_utils.py:148）→磁盘 `~/.cache/tilecpp`（_cuda_utils.py:68，TILECPP_CACHE_DIR 可改）→文件锁防写半截（_cuda_utils.py:91）。

**关键勘误：persistent_matmul.cuh 没有同名 persistent_matmul.py**——tilecpp/matmul.py:68 直接 `TileCppKernel(source_path="persistent_matmul.cuh",...)`，同文件调参入口 tilecpp/matmul.py:390、分支 tilecpp/matmul.py:603/622、注册 `register_impl("matmul","tilecpp")(matmul)`（tilecpp/matmul.py:658）统一调度；arch 分层注释明写 sm80/sm100+/sm120,121 三档（tilecpp/matmul.py:82/97/122）。配套 autotuner.py（CUDA 事件截断均值+两阶段搜索）与 _dump_types.py（DUMP_TYPES=1 记录实参类型）。与 §4 对照读同一算子的 DSL 与 C++ 表达最有营养。

## 6. 多语言线：cutile_rs FFI + Triton + Julia

ops/cutile_rs 19 件+ops/triton 6 件+julia/ 9 件，对应技能群四语言链。cutile_rs：五算子（attention_sink/bmm/matmul/silu_and_mul/swiglu）各配 `<op>_kernel/ffi.rs+kernel.rs`，全编进一个 cdylib `libcutile_kernels.so`（backend/cutile_rs/utils.py:44）。Python wrapper 用 cffi `bind_kernel_function_cffi` 绑定，C 声明是 wrapper 内 `_FFI_CDEF` 字符串（cutile_rs/matmul.py:31），须与 ffi.rs 手工同步——FFI 契约双份维护是固有税。构建：`_so_stale` 按 mtime 判过期触发 cargo build --release（cutile_rs/utils.py:85/170），`CUTILE_RS_AUTOBUILD=0` 钉死预编译（cutile_rs/utils.py:78）。matmul 两变体 non_persistent/static_persistent，num_ctas 经 `num_cta_in_cga` 真生效（cutile_rs/matmul.py:7）；backend/cutile_rs/autotuner.py 用 CUPTI kernel 时间计时。triton 线=triton-tileir（rms_norm/rope/layer_norm_legacy/attention_variant/dropout）；julia/ 是 cuTile.jl：列主序+swizzle_2d（julia/kernels/matmul.jl:13）+TFloat32 上 tensor core（matmul.jl:56），三组 test 齐备。

## 7. suites：三方内核套件

suites/__init__.py:28 try-import 探测 flashinfer/liger/unsloth（`list_available()`）；注册名带前缀防撞。**liger/cutile/grpo_loss.py（1277 行）**：单 kernel 编译期分支覆盖七种 loss_type——`_str_to_loss_type`（grpo_loss.py:43）把 grpo/dapo/bnpo/dr_grpo 归并 GRPO=0、cispo=1、sapo=2、vespo=3，**七个字符串名收敛四个 kernel 分支码**（前向 grpo_loss.py:143、反向 grpo_loss.py:274 各 if 链）；fwd/bwd kernel（grpo_loss.py:55/209）；occupancy `ByTarget(sm_100=4/12)` 特化（grpo_loss.py:349）；入口 `register_impl("liger.grpo_loss")`（grpo_loss.py:1228）；序列变体（grpo_loss.py:574/672/814/900）与 dapo normalizer（grpo_loss.py:776）补 batch 规约。liger/ops.py 824 行 25 个 @dispatch。**flashinfer/cutile/fmha_decode_bsr.py（1853 行）**：分页 KV 解码注意力 GQA/MLA 双管线——`_load_page`（fmha_decode_bsr.py:250，block_tables 页表 gather，含 1/2/4 页批量变体）与 `_load_page_mla`（fmha_decode_bsr.py:712）喂两 decode kernel（fmha_decode_bsr.py:448/883）；split-KV 由 LSE 加权归并（fmha_decode_bsr.py:83，htile 变体 :131）；capability 渐进探测——`_supports_trans_qk`（fmha_decode_bsr.py:53）与 `_supports_gather_page_load`（fmha_decode_bsr.py:62）按设备能力门控：gather-TMA 在 sm100 提速 10-74%、sm120/121 回退 29-83%（:44-80 实测注释），故 `_SM120_LIKE` 显式排除；注册 :1336/:1581。unsloth 12 件（ops.py 390 行 15 算子）。

## 8. 陷阱与勘误（必读）

**① agent-first 第 14 例——9 skills 四语言转换链**。skills/ 九卡是产品本体：转换链五张（cutile-python v1.3.0 主卡 Step0-6 工作流；converting-cutile-to-triton；converting-cutile-to-julia——0/1 索引、行主序→列主序；converting-cutile-triton-to-cutile-rs——preflight+A→B→D→E 有界流水线按单行 VERDICT 路由；adding-cutile-kernel 准入卡）+优化落地四张（autotuning 七坑/improve-kernel-perf/monkey-patch-to-transformers/cutile-optimizing 路由卡）。每卡 SKILL.md+BENCHMARK.md+evals.json+skill.oms.sig 签名。

**② 三层 JSON「# Source:」溯源契约**。模型子包 kernel_definitions（契约）→kernel_solutions（实现指向）→kernel_workloads（形状档）三层分离（FlashInfer-Bench 形状）。definition 的 reference 必以 `# Source:` 永久链接开头——qwen3_5_sigmoid_mul.json 直指 huggingface/transformers commit aad13b87 的 modeling_qwen3_5.py#L785-L786（跨仓锚定）。kernel_inventory/__init__.py:109/141/295（validate_definition/validate_solution/materialize_solution_sources）与 source_contract.py:42 `make_pinned_source_permalink`（强制 40-hex commit source_contract.py:57、`#Lstart-Lend` 锚 source_contract.py:70）构成执行端：无精确溯源过不了校验。

**③ wiki 冻结快照可发现性**。wiki/cutile-knowledge-wiki 的 reference/ 18 页是标注挖掘批次的不可变快照（attention-exp2-ftz、bmm-group-swizzle 等），**刻意不进 index.md**——须经引用页或 `run.py page` 获取；run.py:12 先 `sys.path.insert` 注入 tools/ 再导入（run.py:14）；index.md 是 lint 生成物禁手改。

**④ 其余钉版**：transformers/monkey_patch.py（699 行）`apply_tilegym_kernel_to_*` 十一族（monkey_patch.py:25-556）按 MODEL_TYPE_TO_APPLY_FN 分发（monkey_patch.py:669），陌生 model_type 只 log 不炸（monkey_patch.py:686）；CI infra_tests 与 wiki run.py 都靠 sys.path.insert 注入而非装包，改目录会静默断；selector 须先于包根其他导入（__init__.py:34 注释明言）。

## 新人三步

①读 §2 三文件+`print_registry_info()`；②对照 matmul 三后端 ops.py:891→cutile/matmul.py:494→tilecpp/matmul.py:658；③跑 test_silu_and_mul.py，再按 adding-cutile-kernel/SKILL.md 走准入。
