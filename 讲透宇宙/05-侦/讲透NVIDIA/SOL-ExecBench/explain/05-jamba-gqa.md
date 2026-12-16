# 05 · jamba cute_dsl/cutile 双解 + gqa_paged_decode 的 reference-as-solution

> 样本：examples/{cute_dsl,cutile}/jamba_attn_proj/、tests/sol_execbench/samples/gqa_paged_decode/。

## 角色定位

本篇覆盖两个范式：①**新一代 NVIDIA DSL 的双解对照**——同一 jamba attention 输出投影+残差算子分别用 CuTe DSL（Python 嵌入式）与 cuTile（Blackwell 多簇 tile DSL）实现，是「同一契约、两代异构编程模型」的进阶版 rmsnorm；②**reference-as-solution 模式**——gqa_paged_decode 把 definition 的参考实现原样包成一份 pytorch Solution，作为数据集的冒烟基准与 correctness 锚，run_dataset.py 把这个模式泛化到全数据集。

## 内部结构（带行号）

**题面**（examples/cute_dsl/jamba_attn_proj/definition.json == cutile 侧同源）：name=ai21labs_AI21-Jamba-Reasoning-3B_attention_output_projection_with_residual；轴 batch_size/seq_len=var、hidden_size=const 2560；inputs attn_output/residual/o_proj_weight，outputs output；reference 是 matmul+残差加法的 torch 实现。**两份解只优化残差加法，GEMM 仍交 torch.matmul**（cute_dsl/jamba_attn_proj/kernel.py:67、cutile 版同）——务实分层。

**cute_dsl 解**（solution_cute_dsl.json：languages=["cute_dsl"]、DPS=false、entry kernel.py::run）：
- 模块级缓存 `_compiled_add=None`（kernel.py:6），run() 里首调 `cute.compile` 后复用（kernel.py:77-79）。
- `@cute.kernel _add_kernel`（kernel.py:9）：thread/block idx（kernel.py:12-13）、zipped_divide 切 tile 后 `make_tiled_copy_tv` 三套 Universal copy（kernel.py:20-22）、partition 出线程碎片+pred 越界掩码（kernel.py:32-36）、load→加→store（kernel.py:38-41）。
- `@cute.jit _elementwise_add_2d`（kernel.py:40-41，copy_bits=128）：bf16 向量宽 8（kernel.py:43）、线程布局 (4,32)（kernel.py:44）、make_layout_tv 合成 tiler（kernel.py:45-46）。
- 关键模式：三个张量 `from_dlpack(...).mark_layout_dynamic()`（kernel.py:73-75）——布局标记为动态参数，JIT 产物形状无关可跨 workload 复用（官方 docs 推荐写法），配合首调缓存即「编译一次、跑所有 batch/seq」。

**cutile 解**（solution_cutile.json：languages=["cutile"]、DPS=false）：
- swizzle_2d_from_bid 手写分组重排（kernel.py:8-22）：GROUP_SIZE_M 组内先遍历 N 再 M，提升 L2 局部性——Triton 教科书 swizzle 的 cuTile 移植（GROUP_SIZE_M=8，kernel.py:27）。
- `@ct.kernel(num_ctas=ct.ByTarget(sm_100=2))`（kernel.py:25）：**按目标架构声明每 CTA 簇数**，sm_100 上 2-CTA MPC 发射，是 Blackwell 特有写法（cutile 样本在 sm<100 自动 skip，tests/conftest.py:66-73）。

**gqa_paged_decode 样本**（tests/sol_execbench/samples/gqa_paged_decode/）：
- definition：name=gqa_paged_decode_h32_kv8_d128_ps1，GQA decode（32 Q 头/8 KV 头/head_dim 128/page_size 1），inputs 含 q/k_cache/v_cache/kv_indptr/kv_indices/sm_scale，outputs output+lse（-inf LSE 语义依赖 workload 的 allow_negative_inf）。顶层带 `constraints: ["len_indptr == batch_size + 1", "num_kv_indices == kv_indptr[-1].item()"]`——**Definition Pydantic 模型并无此字段**，约束仅存在于数据集 JSON 层。
- solution.json：name=..._ref_test（solution.json:2）、languages=["pytorch"]（:7）、entry solution.py::run（:9）、DPS=false（:11）；sources[0] 就是 reference 原文——里面 `assert len_indptr == batch_size + 1` 等把 constraints 逐条兑现为运行时检查，逐 batch gather 页索引做 attention（自包含 2658 字符）。
- workload.jsonl 首行：随机 q/k_cache/v_cache + **kv_indptr/kv_indices 从 safetensors 加载**（data/flashinfer-trace/ 相对路径）——FlashInfer Trace 真实解码轨迹；config.json 仅 `{"iterations": 1}`（长循环 reference 计时从简）。

## 外部连接

- run_dataset.py 把 reference-as-solution 泛化：build_reference_solution 将 definition.reference 包装成 pytorch 解（run_dataset.py:149-185），`_infer_dps` 按 run() 尾参是否匹配末输出名判 DPS（run_dataset.py:96-111）；'stream'→'strm' 全串替换（run_dataset.py:173-176）自述绕过一个公开仓里不存在的 SourceFile 检测器。
- gqa 样本是 CLI e2e 的素材（tests/sol_execbench/test_e2e.py:309 test_cli_gqa_paged_decode）；safetensors 第二查找根 FLASHINFER_TRACE_DIR（eval_driver.py:251-256）。
- cute_dsl/cutile 解依赖 cutlass 包；cutile 需 sm_100+（requires_cutile 自动 skip，conftest.py:66-73）。

## 数据流

jamba：inputs→torch.matmul 投影→(可选 contiguous/view)→from_dlpack+mark_layout_dynamic→（首调 compile）→tiled copy 加法→返回 output。gqa：workload 轴+safetensors→gen_inputs 组装（indptr 等真实轨迹张量）→reference-as-solution 逐 batch 页 gather attention→10 轮自比对（自己对自己，容差必过）→计时一轮得冒烟基线。

## 设计决策

1. **只优化瓶颈段**：两份 jamba 解都把 GEMM 留给 cuBLAS，只手写 elementwise——示例的教学重心是 DSL 机制而非「全手写最快」。
2. **mark_layout_dynamic+模块级缓存**：JIT 编译是秒级成本，动态布局让一次编译覆盖全部 workload 形状，这是 CuTe DSL 生产用法的关键一招。
3. **reference-as-solution 双用途**：既验证「reference 本身可在框架内跑通」（题面自检），又为 leaderboard 提供对照基线（T_b）。
4. **constraints 放数据集层而非 schema**：跨字段断言本质是运行时语义，Pydantic 静态校验表达不了，退到 solution 的 assert 兜底——是设计取舍也是陷阱（见 onboarding §8-4）。
5. config.json per-problem 覆盖全局 BenchmarkConfig（iterations=1），慢 reference 不拖累 CI。

## 新人提示

- 抄 cute_dsl 解时记住三件套：from_dlpack→mark_layout_dynamic→首调 compile 缓存；漏缓存会在每 workload 重编译。
- cutile 样本本地无 B200 会静默 skip，先 `nvidia-smi --query-gpu=compute_cap` 自查。
- gqa 的 -inf LSE 输出正是 ToleranceSpec.allow_negative_inf 的设计动机（workload.py:96-99）——若你的算子输出含 -inf，记得在 workload 里开这个旗。
- run_dataset 跑全数据集前先用 --limit 5 --max-workloads 3 试水（README.md:123）。
