# 04 · rmsnorm 双解范式：cuda_cpp 与 triton 对照

> 样本在 examples/{cuda_cpp,triton}/rmsnorm/；同源副本在 tests/sol_execbench/samples/rmsnorm/（e2e 用）。

## 角色定位

rmsnorm_h4096 是全仓的「Hello Dual-Solution」：同一份 Definition 配两份不同方言、不同调用约定、不同作者来源的 Solution，证明三层契约真正与实现解耦。它也是读懂数值校验语义的最佳标本——reference 在 float32 域算 RMS、解在各自方言里复刻同一条数值链，最后由 ToleranceSpec 裁决。RMSNorm 是 Llama/Jamba 等主流 LLM 的标配归一化，h4096 直接取自 Llama-3.1-8B（definition 的 description 原文"Captured from Llama-3.1-8B"）。

## 内部结构（带行号）

**共同题面**（examples/cuda_cpp/rmsnorm/definition.json == examples/triton/rmsnorm/definition.json，tests/sol_execbench/samples/rmsnorm/definition.json 同源）：
- 轴：batch_size=var、hidden_size=const 4096；inputs hidden_states[B,H]+weight[H]（bfloat16），output[B,H]。
- reference 全文即一道数值规范：`x.to(float32)`→`rsqrt(mean(x^2)+EPS)`→乘 weight(float32)→cast 回 bf16，EPS=1e-5，且 assert hidden_size==4096 常量自检（definition.json reference 字段；tests 侧 definition 同）。

**cuda_cpp 解**（examples/cuda_cpp/rmsnorm/solution_cuda.json）：
- spec：languages=["cuda_cpp"]（solution_cuda.json:6）、target_hardware B200+LOCAL（:7-10）、entry_point=`main.cpp::run`（solution_cuda.json:11）、**DPS=false**（solution_cuda.json:13）、binding=torch。
- sources 三件：kernel.h（launcher 声明）+kernel.cu+main.cpp。kernel.cu 是教学级 CUDA：warp 内 `__shfl_down_sync` 归约求 Σx²（solution_cuda.json 的 kernel.cu 源内 warp_reduce_sum），float32 累加后 rsqrt，再逐元素乘 weight 写回 bf16；main.cpp 是 torch extension 绑定，把当前 CUDA stream 传给 launcher。
- 作者字段 `gemini-2.5-pro_cuda_aaf481`（solution_cuda.json:2）——这个基准的预期用户就是 AI 生成 kernel，样本自带示范。

**triton 解**（examples/triton/rmsnorm/solution_triton.json）：
- spec：languages=["triton"]、entry_point=`kernel.py::rmsnorm_fwd`、**DPS=true**——与 cuda 解相反，正好覆盖两种调用约定。
- kernel.py：`@triton.jit` 内核 `_rmsnorm_fwd_kernel`（kernel.py:5-37）签名 (x_ptr, output_ptr, weight_ptr, eps, n_cols, BLOCK_SIZE)；行 id=program_id(0)（kernel.py:16-17），load 后 `x.to(tl.float32)`（kernel.py:21-22）、`tl.sum(x²)/n` 加 eps 开方（kernel.py:25-27）、乘 weight(float32) 再 cast 回原 dtype store（kernel.py:34-37）——与 reference 逐算子对齐。
- 包装 `rmsnorm_fwd(x, weight, output)`（kernel.py:40-49）：BLOCK_SIZE=next_power_of_2(n_cols)（kernel.py:44）+grid=(batch_size,)，注意 DPS 语义下 output 是第三个参数。
- 有趣细节：eps 传的是 **1e-6**（kernel.py:48）而 reference 是 1e-5——两者在 h=4096 的 mean(x²) 尺度下差异被 1e-2 容差完全吞掉。这既是「容差裁决」的活例，也提示照抄示例时别把语义细节当真理。

## 外部连接

- e2e：tests/sol_execbench/test_e2e.py 的 rmsnorm 用例消费 tests/sol_execbench/samples/rmsnorm/ 的 solution_cuda.json/solution_triton.json 与 workload.jsonl（14 条 batch_size 变化）；tests/samples/rmsnorm/ 下另有四个无人消费的 solution_hack_*.json（旧版单数 language 字段，见 onboarding §8-1）。
- 计时：两解都走 time_runnable→CUPTI；cuda 解经 build_ext 编译出 benchmark_kernel.so 后以 torch extension 形式被 import；triton 解直接 import kernel.py。
- 双解横比的产出即 Trace 的 speedup_factor（trace.py:58-70）。

## 数据流

definition+workload → gen_inputs 按 hidden_states/weight 名字启发式（weight 命中 `_is_weight_matrix`？不——"weight"裸名命中 io.py:160 的 `name == "weight"`，走 1/√fan_in 缩放 randn）→ cuda 解：main.cpp::run(*inputs) 返回 output；triton 解：rmsnorm_fwd(*inputs, output) 原地写 → 10 轮 float32 域误差比对 → 计时。两条路径在 _call_and_collect_outputs（eval_driver.py:53-87）汇合，之后的管线完全同构。

## 设计决策

1. **双解故意异构**：DPS 一真一假、入口一 .cpp 一 .py、编译路径一子进程一 import——把 driver 的全部分支都拉出来遛一遍，这是「样本即集成测试」的思路。
2. **数值链在 float32 域**：bf16 直接求均值会丢精度，reference 强制 upcast 再回落（与 correctness.py:101-102 的评测侧 upcast 呼应）；triton 版逐算子照抄这条链。
3. **warp shuffle vs tl.sum**：cuda 版的教学点是 warp 内通信原语，triton 版是块级归约抽象——同一算法两代编程模型的表达力对照。
4. **BLOCK_SIZE=next_power_of_2**：Triton 的 tl.arange 要求 2 的幂，4096 恰好满足；非 2 幂 hidden 时 mask 兜底（kernel.py:18-19）。

## 新人提示

- 写新解先抄 triton 版结构（单文件、DPS 布尔与 entry_point 改一下即可跑）；C++ 版记得 target_hardware 与 gencode 的关系（LOCAL 会自动探测注入，problem_packager.py:139-142）。
- 调数值问题时先看 Correctness 的 max_abs/max_rel 再对照 reference 的 dtype 链——多数「玄学不一致」是某步没在 float32 算。
- solution JSON 的 sources.content 为空可省体积，CLI 会从同目录补（cli/main.py:65-74），但 e2e 样本建议内联保持自包含。
- 别照抄 eps=1e-6：过容差不等于语义等价，敏感 workload（小 hidden 或 fp16）下会翻车。
