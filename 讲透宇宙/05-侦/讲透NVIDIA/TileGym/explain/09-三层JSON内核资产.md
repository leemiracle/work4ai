# 09 · 三层 JSON 内核资产：kernel_definitions / kernel_solutions / kernel_workloads 与 # Source 溯源契约

## 角色定位

`src/tilegym/transformers/<模型族>/` 下每族可携带四件套：`kernel_definitions/`（算什么——数学与接口）、`kernel_solutions/`（怎么算——实现与入口）、`kernel_workloads/`（拿什么算——具体形状与容差）加 `kernels/`（Python 实现本体）。这是 TileGym 借 FlashInfer-Bench 元数据形状（`kernel_inventory/__init__.py:60-63` 硬编码 definition.mdx/solution.mdx 两份 schema URL）建成的「kernel 库存系统」，让 agent 在 auto-kernelize 循环里机器可读地盘点、比对、复用 kernel——08 篇 monkey-patch 技能的 Disciplines 节（SKILL.md:36-39）要求一切可复用 transformer-local kernel 必须如此表示。当前四族有库存：qwen3_5 7/7/7、lfm2_moe 2/2/2、olmo3 2/2/2、olmoe 2/2/2（定义/解/负载各层套数）；deepseek2 与 phi3 仅剩 modeling 文件尚无 JSON 层。运行时由 `src/tilegym/kernel_inventory/`（12 模块 3947 行）解释与校验。

## 内部结构（带行号）

**目录即身份**。`layout.py:17-18` 定义 `InventoryKind = Literal["definition","solution","workload"]`；`inventory_coordinate()`(:64) 按锚目录名归类——`kernel_definitions`/`kernel_solutions`/`kernel_workloads` 三个精确字符串，workload 强制文件名 `workload.jsonl`(:69-71)；`InventoryCoordinate.canonical_id`(:47-62) 生成 `src 起算路径::kind::相对路径` 的仓内稳定 ID，不依赖本地命名。另有 `legacy/public/wrapper/leaf` 四级 `InventoryLevel`(:17)，solution 的 `triton/cutile/cutile_rs` 后端子目录(:78-81)是 legacy 形态。

**Definition 层**（qwen3_5_sigmoid_mul.json 为例）：`axes` 符号维度（`D: var`、`N: var`）+ `inputs/outputs` 张量规格（dtype+shape 引用轴名）+ `op_type` 泛类 + `tags` 命名空间标签（`model:qwen3.5/stage:prefill/stage:decode/status:verified/fused`）+ `reference` 可执行 PyTorch 契约。灵魂在 `reference` 首行的 `# Source:` 溯源——`source_contract.py:14` 定义前缀，`:35-39` 的 `is_precise_source_permalink()` 强制 URL 必须是 GitHub/HF 域名 + `/blob/<40位hex commit>/` + `#L起[-L止]` 行锚三要素（正则 :15-17）；`leading_reference_source_urls()`(:74-90) 要求 `# Source:` 必须是 reference **第一行**且可多条（fused kernel 指向多个上游算子）；`make_pinned_source_permalink()`(:42-71) 是生成器。实测：sigmoid_mul 定义指向 `transformers@aad13b87…/modeling_qwen3_5.py#L785-L786`（JSON:40）。schema 文档（kernel-inventory-schema.md:40-47）另规定：优先不可变 commit permalink、Source 指向上游数学而非生成的 cuTile 实现。

**Solution 层**：`author: tilegym-agent`、`definition` 回链名、`spec.language: cuda-tile`、`spec.entry_point: "{file}::{function}"`（sigmoid_mul 解指向 `kernels/sigmoid_mul.py::sigmoid_mul_cutile`）、`spec.target_hardware: [SM100, SM103, SM120]`、`sources.path` 仓相对路径列表。`generation.py` 的 `make_solution`/`materialize_solution_for_fib`（test_kernel_inventory.py:36-37 导入）负责生成与对外物化——仓内库存不需 `sources.content` 嵌入，导出 FlashInfer-Bench 提交时再从 path 物化（schema.md:58）。

**Workload 层**：每 kernel 一目录一 `workload.jsonl`，每行 `{"uuid", "axes": {D:64, N:3}, "inputs": {"gate": {"type":"random"}}, "tolerance": {max_atol: 0.02, max_rtol: 0.02, required_matched_ratio: 1.0}, "eval_mode": "full"}`。`workloads.py` 提供 `load_workload_jsonl`(:85)、`validate_workload_against_definition`(:120)（形状/轴对账）、`validate_workload_catalog`(:176)、`materialize_workload_inputs`(:232)（random/scalar/safetensors 三类物化，:296/:309）。schema 边界双轨：`schema.py:17` 的 `USING_CANONICAL_WORKLOAD_SCHEMA = False` 走 `_workload_schema_compat.py`（222 行）兼容模型，内部 build 才用 pinned canonical 契约（schema.py:5-10）。

## 外部连接

上游契约是 flashinfer-ai/flashinfer-bench 的 definition/solution 文档；`launch.py`（1007 行，全模块最大）把 entry_point 变成真启动——`LaunchArgumentBinding`(:40)、`RawKernelLaunch`(:99)、`LaunchContext`(:153) 提供 tensor/shape/stride/numel 查询；`return_contract.py` 的 `instrument_reference_returns` 捕获 reference 返回结构；`review.py` 的 `file_sha256`/`load_review_manifest` 支撑 leaf 审查清单。测试侧 `tests/kernel_inventory/` 九个 test 文件 + `conftest.py` 的 `--kernel-submodule` 选项（:9-16）把运行时校验限定到单一模型族，`pytest_generate_tests`(:18-25) 将三元组参数化成用例；`test_kernel_inventory.py:16-22` 用 stub module 绕过 `tilegym/__init__.py` 的 CUDA 初始化做纯 JSON 校验。

## 数据流

auto-kernelize 一轮的数据流：agent 读上游 transformers 源码认出未覆盖计算 → 写 draft Definition（首行贴 `# Source:` permalink）→ 在既有 Solutions 里比对——精确匹配则复用、布局有缝提 adapter、全无则造新 kernel（schema.md:66-69）→ kernel 落 `kernels/<name>.py` + 配对 Definition/Solution JSON → `tests/kernel_inventory` 对账 → monkey-patch 接线 → 跑覆盖与吞吐。Workload 独立供数：按 axes 实化输入、按 tolerance 断言。

## 设计决策

- **溯源契约选「不可变行锚」做最小公分母**：40-hex commit + #L 行区间让任何后来者都能逐行核对 Definition 数学是否真是上游那段——对「agent 捏造 reference」的结构性防御；fused kernel 允许多条 Source 首行堆叠，契约随融合度自然扩展。
- **目录布局即 schema**：layout.py 全靠 checked-in 层级路径分类，无中央注册表——加新 kernel 零注册代码，git 即数据库；代价是文件名/位置错误在加载期才爆。
- **Definition 不含实现、Solution 不含数学**（schema.md:36「Definitions describe math and interface. They do not describe implementation source files」）——两层正交使一 Definition 多 Solution（cuTile/Triton/cutile-rs 竞争实现）成为自然结构。
- **canonical_id 用 src 起算相对语义**（layout.py:47-62）而非绝对路径，库存目录搬迁不破 ID。
- **实验废案不出 sandbox**：discarded 的 draft 元数据只留 `sandbox/`，kept 才 check-in 三件套（schema.md:71）——「verified」纯度靠门槛维持。

## 新人提示

读一个族建议从 qwen3_5 入手：七个 kernel 恰好覆盖「elementwise（sigmoid_mul）→ fused norm（residual_add_gemma_rms_norm）→ 线性注意力辅助（gdr_preprocess、causal_conv1d_*_silu）」光谱，tags 标注 prefill/decode 双场景。改 JSON 记住三雷：`# Source:` 必须首行且 permalink 三要素缺一不可（分支链接会被 `validate_reference_source_contract` 拒）；workload 文件名只能叫 `workload.jsonl`；`spec.entry_point` 必须双冒号格式且指向存在的函数。校验不依赖 GPU：`pytest tests/kernel_inventory -q` 走 stub 导入即可。注意 monkey-patch 技能文档 auto-kernelize.md:82 写的校验命令是 `pytest -q tests/transformers/test_kernel_inventory.py`——该路径不存在（`tests/transformers/` 只有 `__init__.py`），真测试在 `tests/kernel_inventory/`，属文档漂移，照跑会 file not found。
