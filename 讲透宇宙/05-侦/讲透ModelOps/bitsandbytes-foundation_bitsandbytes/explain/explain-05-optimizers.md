# explain-05 · 8-bit 优化器家族

覆盖图谱层 7「8-bit 优化器家族」11 件：`bitsandbytes/optim/__init__.py`、`optimizer.py`（基类）与九个家族文件 `adam.py`、`adamw.py`、`ademamix.py`、`adagrad.py`、`lamb.py`、`lars.py`、`lion.py`、`rmsprop.py`、`sgd.py`。除注明外行号 `nl -ba` 实测。

## 1 角色定位

优化器是 bitsandbytes 的第一大特性「8-bit optimizers」（`README.md:13`）：把 Adam 的动量/二阶矩状态从 32-bit 压到 8-bit 分块量化，显存省 4 倍而精度近乎无损。架构是一个**两层泛型**：`bitsandbytes/optim/optimizer.py:117` `Optimizer8bit(torch.optim.Optimizer)` 管「状态怎么存」（fp32 vs uint8＋qmap＋absmax vs paged 统一内存），两个子类 `Optimizer2State :403`（双状态：adam/lamb/ademamix）与 `Optimizer1State :593`（单状态：momentum/rmsprop/lion/adagrad/sgd）管「状态怎么初始化与更新」；九个家族文件每个只是「向基类传一个内核注册名＋一组默认超参」的薄壳。`bitsandbytes/optim/__init__.py:6-22` 再导出 41 个名字——九家族 × {基础, 8bit, 32bit} ＋ 五个 Paged 变体 ＋ `PytorchLARS` ＋ `GlobalOptimManager`（`:20` 混在优化器类之间）。真正干活的更新数学在原生层（CUDA：`csrc/kernels.cu:606/:807` 等＋`csrc/pythonInterface.cpp:459-504` 宏展开；XPU/CPU：`bitsandbytes/backends/triton/kernels_optim.py`）。

## 2 内部结构

**GlobalOptimManager（`optimizer.py:26-114`）**：进程级单例（`:31` `_instance`、`:34` 构造器直接 RuntimeError 逼走 `get_instance :43-48`）。`:50` `register_parameters` 把参数组的 (group_index, p_index) 映到 `pid2config[id(p)]`；`:60` `override_config` 是官方通道——docstring `:61-66` 说明可覆盖 `lr`/`betas` 也可覆盖 8-bit 专属的 `optim_bits`（典型用法：embedding 层单独放宽 `min_8bit_size`）；`:113` `register_module_override` 按 (module, param_name) 挂配置。**Optimizer8bit 基类**：`:120` 签名 `(params, defaults, optim_bits=32, is_paged=False)`；`:133` `initialized` 惰性标志、`:134` `name2qmap`、`:136` `F.GlobalPageManager.get_instance()`、`:138` 接入 manager、`:139-152` `non_castable_tensor_keys` 十二个键（qmap/absmax/state 等量化张量，FSDP 汇聚时不可 cast）；`:154-155` `optim_bits==8` 时 `fill_qmap()`——`:157-159` 生成 `dynamic`（signed）与 `udynamic`（unsigned）两份动态指数码表（`bitsandbytes/functional.py:296` `create_dynamic_map`）；`:161` `state_dict` 做 FSDP 兼容包装（docstring `:162-165`），`:118` 的 `_FSDP_WRAPPED_QUANT_STATE_KEY` 是打包键名。**step 主循环 `:306`**：`:318-321` 首步 `check_overrides()`＋`to_gpu()`（注释：fairseq 纯 fp16 训练需要）；`:323` 一行被注释的 `prefetch_all`（历史实验痕迹）；`:325-334` 双层循环里 `:331` 惰性 `init_state`、`:333` `prefetch_state`（paged 场景把统一内存页搬到 GPU）、`:334` `update_step`、`:335` 每参数 `sync_gpu`；`:336-339` paged 时末尾再同步一次（注释：所有 paged 操作异步）。**配置合成 `get_config :343-366`**：`:352-355` 从 `self.args` 取 `optim_bits/min_8bit_size/max_unorm/skip_zeros`，`:357-358` 叠加 index 级覆盖，`:360-364` 再叠加 pid 级覆盖（注释 `:360-361`：让 override_config 在 register_parameters 之前或之后调用都生效）。**get_state_buffer `:374-390`**：CPU 上 paged 优雅降级（`:376-381` 警告一次后走普通分配）；GPU 上 `numel() < 1e5`（`:383`）的小参数不进 paged，大参数 `:386-389` 用 `F.get_paged` 分配统一内存并登记到 `page_mng`。

**Optimizer2State（`:403`）**：构造首参 `optimizer_name`（`:405-406`，字符串内核注册名）；`:458-470` 一组超参校验（含 `:462-465` 把 `"(0.9, 0.999)"` 字符串解析成元组的容错）。`init_state`（`:368` 基类抽象，本类实现约 `:490` 起）：`:500` 不支持的 `optim_bits` 抛 NotImplementedError；**:502-503 `p.numel() < min_8bit_size` 时强制 fp32**——小参数（<4096 元素默认）不量化，这是 8-bit 精度护栏之一；`:508-510` fp32 路径建两个 float buffer；`:511-522` uint8 路径建两个 uint8 buffer＋`qmap1=dynamic`/`qmap2=udynamic`（`:519/:522`）；`:524-529` `blocksize=256`、按块数建 `absmax1/absmax2`；`:531-532` `max_unorm>0` 时加 `unorm_vec`（块级归一化上限）。`update_step :534-590`：`:537-538` 先 `contiguous()`（注释 `:536`：防非连续内存更新出错）；`:545` step 计数；**:548-567 fp32 状态走 `F.optimizer_update_32bit`、:569-590 uint8 走 `F.optimizer_update_8bit_blockwise`**——两者首参都是 `self.optimizer_name`（`:550/:571`）。**Optimizer1State（`:593`）**同构，单状态＋无 beta3 通路。

**九家族薄壳**（同一模板）：`adam.py` 六类 `:9 Adam/:62 Adam8bit/:126 Adam32bit/:179 PagedAdam/:232 PagedAdam8bit/:296 PagedAdam32bit` 全部继承 `Optimizer2State`；`ademamix.py` 最厚——`:11` `_ReferenceAdEMAMix(torch.optim.Optimizer)` 是纯 PyTorch 参考实现（docstring `:13` 引 arXiv 2409.03137，三 beta `(0.9, 0.999, 0.9999)`＋`alpha=5.0`、`:24-25` `t_beta3/t_alpha` 调度），`:107` 起才是 `AdEMAMix(Optimizer2State)` 的量化版；`lamb.py:8`（`bias_correction=True`、`adam_w_mode=True` 等专属参数）、`lars.py:11`、`lion.py:8`（`lr=1e-4`、`weight_decay=0` 的 Lion 惯例）、`rmsprop.py:8`（`alpha=0.99` 复用 beta 槽）、`adagrad.py:8`（`lr_decay`、`initial_accumulator_value` 存进 args）。

## 3 外部连接

- **functional 层**：`optimizer.py:549/:570` 调 `bitsandbytes/functional.py:1080` `optimizer_update_32bit` 与 `:1169` `optimizer_update_8bit_blockwise`，二者内部按设备走 `torch.ops.bitsandbytes.optimizer_update_*` 算子（schema 见 `bitsandbytes/_ops.py:452-455`，含 `(a0!)` 可变注记）。
- **内核注册名协议（跨三处对齐）**：类名≠注册名。`adamw.py` 六个类的 super 首参全是 `"adam"`（`bitsandbytes/optim/adamw.py:49/:113/:166/:216/:277/:327`）——AdamW 与 Adam 共用内核，decoupled weight decay 只是构造差异；`sgd.py:44-45` 无 momentum 直接 `NotImplementedError`，`:47/:95/:143` 传 `"momentum"`，全仓无 `"sgd"` 注册名。下游两套查表都以注册名为键：CUDA 的 ctypes 表 `str2optimizer32bit`（`bitsandbytes/backends/cuda/ops.py:986`）与其后的 8-bit 版；Triton 的 `name2optimizer_id`（`bitsandbytes/backends/triton/kernels_optim.py:25-34`）——`"lars"→MOMENTUM`、`"lamb"→ADAM`，即 LARS 复用 momentum 内核、LAMB 复用 adam 内核。
- **GlobalPageManager**：`functional.py:25` 定义的单例持有 paged 张量清单；`cget_managed_ptr`（`csrc/pythonInterface.cpp:557`）分配的统一内存经 `prefetch_state`（`optimizer.py:392-400`）逐参数预取。
- **FSDP**：`state_dict :161` 的包装与 `non_castable_tensor_keys :139` 都为 FSDP full_optim_state_dict 汇聚设计。
- `bitsandbytes/utils.py:204` `sync_gpu` 被 `:15` 导入、`:335/:339` 消费。

## 4 数据流

一次 `Adam8bit.step()`：`step :306` → 首步 `check_overrides`＋`to_gpu`（`:318-321`）→ 首参数触发 `init_state`：`name2qmap` 已在构造期由 `fill_qmap :157-159` 填好，此处建 `state1/state2`（uint8）、挂 `qmap1/qmap2`、按 `n/256` 建 `absmax1/absmax2`（`:511-529`）→ 每参数 `prefetch_state :333`（paged 时搬页）→ `update_step :534`：contiguous 化 → `get_config :343` 合并默认值＋两级覆盖 → `F.optimizer_update_8bit_blockwise("adam", grad, p, state1, state2, betas, ..., qmap1, qmap2, absmax1, absmax2, weight_decay, gnorm_scale=1.0, skip_zeros)`（`:570-590`）→ 算子按设备路由：CUDA 走 ctypes `cadam_8bit_blockwise_grad_bf16`（`pythonInterface.cpp:487-504` 宏展开）→ `kOptimizerStatic8bit2StateBlockwise`（`kernels.cu:915`）；XPU/CPU 走 Triton `kernels_optim.py:1099` 的实现 → 内核内完成动量更新＋把新状态重新量化回 8-bit → paged 场景末尾 `sync_gpu :339` 保证统一内存落定。8-bit 状态的数值路径：state 值 ÷ 块 absmax 归一化 → 查 dynamic 码表（256 桶非线性分布，小值密大值疏）→ uint8 存储；更新时反向查表。

## 5 设计决策

- **两层泛型（存的状态数 × 位的宽度）**：`Optimizer2State`/`Optimizer1State` 只差状态数与 beta3 通路，`optim_bits ∈ {32, 8}` 只差 init/update 的分支——九家族因此退化成配置声明，`ademamix.py` 的参考实现（`:11`）留下可对照的正确性基线。
- **小参数豁免（`:502-503`）**：`min_8bit_size=4096` 以下参数保持 fp32——小张量的量化相对误差大且省不了多少显存，成本收益不对称。
- **注册名而非类名路由**：「adam 内核＋不同构造参数」覆盖 AdamW，「momentum 内核」覆盖 SGD/LARS——内核集合最小化，代价是排错时不能从类名推断内核（见 §6）。
- **paged 优化器的统一内存策略**：状态常驻 CPU 侧 managed memory、step 时预取（`:333`）、末尾同步（`:336-339`）——用 PCIe 带宽换显存容量，且小参数直接豁免（`:383`）避免频繁换页。
- **坑①（已核实）**：`bitsandbytes/optim/__init__.py:6-22` 41 个名字中 `:20` `GlobalOptimManager` 混排在优化器类之间——`from bitsandbytes.optim import *` 的使用者容易误以为它是优化器。
- **坑②（已核实）**：Triton 侧 `name2optimizer_id`（`kernels_optim.py:25-34`）是注册名的第二份映射（lars→MOMENTUM、lamb→ADAM），与 CUDA 侧 `str2optimizer*` 平行维护——加新优化器要同时改两处。
- **坑③（推断）**：`step :323` 注释掉的 `prefetch_all` 表明「整批预取」曾试验过又被放弃（与逐参数 `prefetch_state :333` 并存）——推测是预取全部会挤爆统一内存带宽。
- **疑似 bug（推断，跨文件）**：`kernels_optim.py:920-921` 注释 `# LION` 但条件 `OPTIMIZER_ID == 2`（ADAGRAD，见 `:19`），导致 8-bit 分块 Triton 内核里 ADAGRAD 走 LION 式解耦衰减（`:921-922`）、真 LION 反走耦合式（`:924-925`）；32-bit 内核 `:277` 用 `!= 4` 正确排除 LION（`:273-276` 有详注、`:21` 还有「LION should be larger ... due to comparison in kernels」的提醒）。仅按源码陈述。

## 6 新人提示

1. 读顺序：`optimizer.py` 的 `:306-341`（step）→ `:502-532`（init_state 的 8-bit 分支）→ `adam.py` 全文（最标准的薄壳样板）→ 回头看 `get_config :343-366` 的两级覆盖。
2. 查「我的 AdamW 到底跑哪个内核」：看类构造里传的注册名（`adamw.py:49` "adam"）→ CUDA 查 `bitsandbytes/backends/cuda/ops.py:986` 起的分发表 → 对应 `pythonInterface.cpp:487-504` 的宏展开名 `cadam_8bit_blockwise_grad_<dtype>` → 内核 `kernels.cu:915/:1153`。
3. 想给某层参数关 8-bit：`GlobalOptimManager.get_instance().override_config(model.embed_tokens.weight, optim_bits=32)`——`override_config :60` 同时吃 `key=value` 与 `key_value_dict`（`:70` 起签名），覆盖在 step 首次的 `check_overrides` 生效。
4. paged 变体只在 CUDA 有意义：CPU 上会警告并降级（`optimizer.py:376-381`），别在 CPU 测试里期待 paged 行为。
5. 排 8-bit 精度问题先查三个护栏是否被绕过：`min_8bit_size`（`:502`）、`blocksize=256`（`:524`）、`max_unorm`（`:531`）；再确认 qmap 是 `dynamic`（state1）与 `udynamic`（state2，`:519/:522`）——符号性不同，装反会静默错。
6. `AdEMAMix` 有两套实现可交叉验证：`ademamix.py:11` 的 `_ReferenceAdEMAMix` 是慢而准的对照组，量化版行为可疑时用它对答案。
