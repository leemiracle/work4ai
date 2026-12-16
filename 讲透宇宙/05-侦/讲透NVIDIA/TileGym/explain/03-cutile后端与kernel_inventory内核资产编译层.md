# 03 cutile 后端与 kernel_inventory 内核资产编译层

## 角色定位

两个模块合成一条线：**src/tilegym/ops/cutile/**（44 模块）是 cuTile-Python（`import cuda.tile as ct`）原生后端——全仓参照实现源，skills 四语言转换链的输入端；**src/tilegym/kernel_inventory/**（12 件）是「三层 JSON 静态资产→可运行/可审计内核」的编译层，把 FlashInfer-Bench 形状的 kernel_definitions/solutions/workloads 变成经过校验、可物化的执行物。前者生产 kernel，后者管理 kernel 资产。

## 内部结构（带行号）

**cutile 后端**。ops/cutile/__init__.py 按 is_backend_available 守门后线性 import 全部 44 个算子模块（activation/attention/bmm/matmul/mamba2/mla 族/rms_norm/rope/softmax…），导入即触发各模块的 @register_impl。两件代表文件：

- matmul.py（528 行）：`@ct.kernel _matmul_kernel`（cutile/matmul.py:215）+dtype 分档配置 `_matmul_autotune_configs`（cutile/matmul.py:66）；持久变体 `_static_persistent_matmul_kernel`（cutile/matmul.py:290）与更大的搜索空间（cutile/matmul.py:104）。调参入口 `_cutile_autotune_static_persistent_matmul`（cutile/matmul.py:429）用 exhaustive_search（cutile/matmul.py:434）扫描，网格由 `min(NUM_SMS//num_ctas, cdiv(M,TM)*cdiv(N,TN))*occupancy` 有界化（cutile/matmul.py:438），最优配置缓存后 `replace_hints(num_ctas,occupancy)` 固化（cutile/matmul.py:461-463），ct.launch 携带全部 tile 参数（cutile/matmul.py:466-490）。公开入口 `@register_impl("matmul",backend="cutile")`（cutile/matmul.py:494）按 static_persistent 分流两条调参路径（cutile/matmul.py:522-527）。L2 局部性靠 `_swizzle_2d`/`_compute_bid`（cutile/matmul.py:43/57）——与 wiki reference/ 的 bmm-group-swizzle 快照同源。
- mamba2.py（2021 行，全仓最大）：八个 `@ct.kernel` 对应 chunk 算法各阶段——chunk_cumsum（mamba2.py:833）、fwd_pass_state（:857）、compute_out（:1016）、compute_out_swap（:1055）、bwd_pass_state（:1100）、compute_dd_dcb_dx（:1202）、compute_da_db_dc_ddt（:1303）；tile 数据结构抽成 `_co_tile`（mamba2.py:27）/`_co_swap_tile`（:98）/`_compute_out_tiles`（:173）等 host 函数复用；每 kernel 配独立 autotune 配置函数（:644-831 八个，按 state/head/chunk size 收缩空间，搜索空则抛 ValueError，:1472）。入口 mamba2_chunk_forward/backward（mamba2.py:1951/1971）编排：前向 cumsum→fwd state→out；反向 dual fwd state（:1606）→bwd state→dd_dcb_dx→da_db_dc_ddt，narrow_dtype（:1438）控制状态精度收窄。utils.py 的 cached_replace_hints 按 kernel+hints 组合缓存替换编译。

**kernel_inventory**（12 件）：__init__.py 是校验总装——load_json（kernel_inventory/__init__.py:63）、iter_kernel_definition_paths（:72）/iter_kernel_solution_paths（:83）、validate_definition（:109，含组合校验 validate_definition_composition :136）、validate_solution（:141）、_assert_backend_registration_scope（:181）、validate_solution_entry_point（:231）、normalize_solution_source_paths（:263）、materialize_solution_sources（:295，把引用源码物化到本地）。layout.py（283 行）定义目录坐标：InventoryCoordinate（layout.py:19）、inventory_coordinate 解析（:45）、definition↔solution↔workload 镜像路径映射（solution_paths_for_definition :135、mirrored_workload_path :182、mirrored_definition_path :192）与 validate_hierarchical_operation_topology（:214）。generation.py 提供 pydantic 模型与生成器：TileGymDefinition/TileGymSolution（generation.py:60/127）、make_definition/make_solution（:235/264）、materialize_solution_for_fib（:318）、稳定 JSON 写盘 _write_stable_json（:378）。source_contract.py 是溯源契约执行端：make_pinned_source_permalink（source_contract.py:42）强制 commit 为 40-hex（:57-58）、start_line 正整数（:64）、生成 `#Lstart-Lend` 锚（:70-71）；leading_reference_source_urls（:74）与 validate_reference_source_contract（:93）检查 reference 字段首行必须是受支持仓库的精确永久链接。配套 return_contract.py（instrument_reference_returns :20 用 AST 改写参考实现的返回，_ReturnTransformer :52）、review.py（file_sha256 :29 评审清单）、workloads.py+schema.py（惰性引用 FlashInfer-Bench 共享 schema）、composition.py、launch.py、triton_backend.py。

## 外部连接

上游：kernel_definitions/solutions/workloads 三层 JSON 存放在 transformers 各模型子包（qwen3_5 七组、lfm2_moe/olmo3/olmoe 各两组，属于 monkey_patch 集成线的资产侧）。样例 qwen3_5_sigmoid_mul.json：axes 声明形状变量 N/D（type:"var"）、inputs/outputs 带 dtype+shape、reference 字段以 `# Source: https://github.com/huggingface/transformers/blob/aad13b87.../modeling_qwen3_5.py#L785-L786` 开头——**跨仓锚定 huggingface/transformers 的精确 commit**。下游：cutile 实现被 skills 转换链当参照源（converting-cutile-to-triton/julia/rs 都以 ops/cutile/ 的 kernel 为输入）；kernel_inventory 被 CI 与 monkey-patch 技能卡消费（references/kernel-inventory-schema.md）。

## 数据流

资产侧：模型子包里的 definition JSON →validate_definition（校验 axes/inputs/outputs/reference 溯源）→solution JSON 指向具体后端实现源码 →validate_solution+entry_point 校验 →materialize_solution_sources 物化源码 →workload.jsonl 形状档驱动测试。运行侧：ops.py 的算子调用 →cutile 子包实现 →autotune 首调 exhaustive_search →replace_hints 固化 →ct.launch 上 GPU。

## 设计决策

①**参照实现定位**：cutile 后端的代码质量直接决定转换链技能的产出质量，故 mamba2 把 tile 逻辑抽成可复用 host 函数、每 kernel 独立调参空间——这些结构性习惯会被技能卡教给 agent。②**三层分离**：definition（契约）/solution（实现）/workload（负载）解耦，同一 definition 可挂多 solution（不同后端）、同一 solution 可跑多 workload——评测矩阵天然正交。③**溯源契约硬门槛**：`# Source:` permalink 必须指向受支持仓库的精确 commit+行号，frozen 快照不可变——这是「资产可审计」的根基，与 wiki 冻结快照层同一哲学。④**物化而非引用**：materialize_solution_sources 把外部源码拷进本地，离线可跑且不受上游改名影响。

## 新人提示

读 cutile 后端从 activation 子包（geglu/gelu/relu）入门逐元素最简形态，再上 matmul.py 看 GEMM 全要素（swizzle/autotune/persistent），最后啃 mamba2.py。改 kernel 前先看 wiki 对应 kernels 页（如 kernel-gemm.md）有没有已知优化模式。写新 definition 记住三硬校验：reference 首行 # Source: 永久链接、axes 变量与 shape 引用一致、solution 的 entry_point 必须落在其声明的 scope 内——校验器报错信息很友好，直接按提示修。autotune 关掉用 TILEGYM 相关 is_autotune_disabled（autotune.py:52）路径可省调试时间。
