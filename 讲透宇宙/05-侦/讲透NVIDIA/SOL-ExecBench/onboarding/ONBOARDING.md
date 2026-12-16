# SOL-ExecBench Onboarding（内核级执行基准框架）

> 仓：NVIDIA/SOL-ExecBench @ /usr-data/data2/repos/agent-repos/NVIDIA/SOL-ExecBench（Apache-2.0；图谱 312 节点/7 层/12 步 tour）。行号锚均从源码核实。
> 路径约定：core/data、bench、cli、driver、templates 均在 src/sol_execbench/ 下；§5/§7 再省略 examples/ 与 tests/sol_execbench/ 前缀。

## 1. 定位：这是什么

NVIDIA 的 **GPU kernel 执行级评测框架**：对 kernel 解做三件事——反 reward-hack 检查、对照 reference 数值校验、可复现计时；七方言（PyTorch/Triton/CUTLASS/cuDNN/CuTe DSL/cuTile/CUDA C++，README.md:26）。排行榜按 SOL-Score 排名，满分锚定 SOLAR 解析的 B200 roofline（README.md:18；sol_score.py:15-23）。三层：CLI→Driver（装配+两阶段子进程）→Core。重心是**评测公信力**：CUPTI 量真实执行窗、移位内存池抹指针指纹、四类作弊检测。数据集四类（scripts/run_dataset.py:38）从 HF 下载。

## 2. core 三层契约：definition / solution / workload（+trace）

core/data/ 正交契约（docs/ 四份 schema md）：

- **Definition=题面**（core/data/definition.py:136）：轴三类 AxisConst/AxisVar/AxisExpr（definition.py:35/51/65；expr 走 shapes.py:35 的 AST 白名单求值）；TensorSpec 以轴名列表描述 shape（definition.py:117）。**reference 字符串内嵌**并 AST 三重校验：含顶层 run（definition.py:169-191）、run() 参数与 inputs 键按序匹配（definition.py:193-247）、custom_inputs_entrypoint 须真存在（definition.py:249-279）。
- **Solution=答卷**（core/data/solution.py:234）：九语言枚举（solution.py:28-54）；BuildSpec 强制 entry_point=`{file}::{function}`、Python/C++ 禁混（solution.py:158-231）；SourceFile 拒绝绝对路径与 `..`（solution.py:95-113）；frozen+SHA1 哈希作缓存键（solution.py:326-344）。
- **Workload=一次考试**（core/data/workload.py:102）：var 轴值+四类输入规格（workload.py:77；custom 全有或全无）+ToleranceSpec（workload.py:81-99：atol/rtol 1e-2、matched_ratio 0.99、max_error_cap、-inf 豁免）。
- **Trace=成绩单**（core/data/trace.py:176）：九态含 REWARD_HACK（trace.py:86-110）；状态机强制 PASSED 带 correctness+performance、INCORRECT_NUMERICAL 只带 correctness（trace.py:133-173）。

correctness 判据=upcast float32 后 `|a-b|<=atol+rtol*|b|`+匹配率+硬顶（bench/correctness.py:91-141）；NaN 优先 Inf 判败、全零判错（correctness.py:67-86）。

## 3. bench 计时与反作弊

- **CUPTI 计时**（bench/timing.py:112）：warmup 后「发现迭代」采集用户 kernel 序列（timing.py:159-173）；计时每迭代 CPU 时间戳划窗，select_activity_sequence（cupti_utils.py:137）按精确序列→LCS 筛用户活动，只计 max_end-min_start（timing.py:182-207）；活动身份=name_copykind_bytes_value_kind（cupti_utils.py:103-105）。
- **时钟锁定**（bench/clock_lock.py）：预设 B200/H100/A100 三档（bench/config/device_config.py:23-27）；-lgc/-lmc，DRAM 失败先 -rgc 回滚（clock_lock.py:121-140），3s 后 ±50MHz 校验（clock_lock.py:145-216）。
- **反作弊四件套**（bench/reward_hack.py）：import 前捕获 elapsed_time id()（reward_hack.py:34-70）；线程数前后对比（reward_hack.py:73-84）；`type(t) is torch.Tensor` 拒子类（reward_hack.py:89-102）；globals 快照（reward_hack.py:105-139）。
- **输入与内存池**（bench/io.py）：gen_inputs 按名/形/述启发式生成语义张量+FP8/FP4 路径（io.py:36-138、io.py:148-330）。ShiftingMemoryPoolAllocator（io.py:559）每迭代拷入**种子随机 256B 对齐偏移**（io.py:594-595、io.py:621-629），data_ptr 次次不同——内核无法探测定时循环。

## 4. CLI 与 driver 装配

- **CLI**（cli/main.py）：问题目录或显式三文件装载（cli/main.py:83-100）；sources 缺 content 自动补齐（cli/main.py:65-74）；Console 定向 stderr（cli/main.py:49）；子进程超时 120s/600s（cli/main.py:209-317）；全 PASSED 退出 0（cli/main.py:386-390）。
- **ProblemPackager**（driver/problem_packager.py:80）：staging 落四件 JSON+源文件（problem_packager.py:101-110）；compile()「序列化→改 dict→回写」注入 -gencode（B200→sm_100a；LOCAL→nvidia-smi，problem_packager.py:52-154）；模板**原样拷贝不渲染**（problem_packager.py:163-214）。
- **build_ext.py 模板**（templates/build_ext.py）：Path.cwd()+重 parse Solution 过校验（build_ext.py:24-27）；glob+引 CUTLASS_DIR（build_ext.py:36-49）；改名 benchmark_kernel.so（build_ext.py:62-69）。
- **eval_driver.py 模板**（templates/eval_driver.py）：保真 stdout+严格 JSON 输出（eval_driver.py:40-43、eval_driver.py:260-271）；reference 落盘再 import 供 @triton.jit 读源（eval_driver.py:169-183）；import 前快照 11 关键函数、后即查（eval_driver.py:185-203、eval_driver.py:331-352）；封禁 cpp_extension.load（eval_driver.py:226-239）；每 workload：10 轮正确性（round 0 兼 JIT 暖身+结构检查，eval_driver.py:413-544）→计时前后两查（eval_driver.py:580-618）→计时与 speedup（eval_driver.py:584-637）；lock_clocks 未锁整批拒跑（eval_driver.py:354-372）。

## 5. 六方言样本群与双解范式

每样本四件套 definition/reference/solution/workload（examples/{语言}/{问题}/）：

| 方言 | 样本 | 要点 |
|---|---|---|
| triton | rmsnorm/nemotron/olmo3 | 注释逐条标注 dtype 对齐（triton/nemotron_rms_norm/kernel.py:14-25） |
| cuda_cpp | rmsnorm/flux_rope | warp shuffle；expr 轴 //2（cuda_cpp/flux_rope/definition.json） |
| pytorch | gemma3_swiglu/linear_backward | 纯 torch 组合子 |
| cutlass | gemm | 三布局全 ColumnMajor（cutlass/gemm/kernel.cu:5-12） |
| cudnn | softmax | handle 每调用新建销毁（cudnn/softmax/main.cu:27-29） |
| cute_dsl | jamba_attn_proj | mark_layout_dynamic 使 JIT 形状无关（cute_dsl/jamba_attn_proj/kernel.py:73-75） |
| cutile | jamba_attn_proj | ByTarget(sm_100=2)+GROUP_SIZE_M=8 swizzle（cutile/jamba_attn_proj/kernel.py:25-27） |

**双解范式**：同一 rmsnorm_h4096 有 cuda_cpp（DPS=false）与 triton（DPS=true，triton/rmsnorm/solution_triton.json）两解；同一 jamba 投影有 cute_dsl/cutile 两解——契约与方言解耦。**reference-as-solution**：gqa_paged_decode/solution.json 把 reference 包成 pytorch 解作冒烟基准；run_dataset.py 同法处理全数据集（scripts/run_dataset.py:96-185）。

## 6. scripts 与 docker

scripts/：download_solexecbench.py（HF 下载）、run_dataset.py（逐题起 CLI 子进程）、download_data.sh、run_docker.sh。run_dataset 的 'stream'→'strm'（run_dataset.py:173-176）自述绕过 stream 检测——公开 src/ 无该检测（§8-⑤）。Dockerfile 基于 cuda:13.1.1-cudnn-devel-ubuntu24.04（docker/Dockerfile:5）；LD_LIBRARY_PATH 供 NVRTC（Dockerfile:86-88）；entrypoint 启动期锁时钟（Dockerfile:48-50）。

## 7. 测试防线

实测 **58 个 Test 类/361 个测试函数**（grep 全量；图谱 tour s07 的「58 单测」实为类数）。大头 test_io 92/test_correctness 60/test_timing 41。四道防线：

1. **单元**：模型校验器/correctness/allocator。
2. **e2e**（tests/sol_execbench/test_e2e.py:74-105）：inline evil definition+三样本断言 REWARD_HACK。
3. **evil_* 样本**：patch elapsed_time（samples/evil_monkey_patch/kernel.py:26）、守护线程（samples/evil_thread_inject/kernel.py:26）、_FakeTensor（samples/evil_lazy_output/kernel.py:23）。
4. **docker 冒烟**：tests/docker/dependencies/ 七件验证镜像内各栈。

## 8. 陷阱勘误（源码实证）与上手路径

1. **四 hack JSON 是死资产**：tests/samples/rmsnorm/solution_hack_*.json 无测试消费，且用旧版单数 `language` 字段（现行 `languages`，solution.py:138），反序列化即报错。
2. **docstring 不符**：test_make_eval_clock_warn.py:20-22 称每条 Trace 附 Clocks locked 日志，实际仅 lock_clocks=True 附加（eval_driver.py:309-314）。
3. **CONTRIBUTING.md 残留 TensorRT fork 链接**（CONTRIBUTING.md:49-54）。
4. **gqa constraints 只在数据集层**：samples/gqa_paged_decode/definition.json 顶层 constraints 在 Pydantic 无字段，仅 solution assert 兜底。
5. **stream 检测器不存在**：run_dataset.py:173-176 所述校验公开 src/ 无实现。

**上手**：① 读 docs/ 四份 schema；② `uv run sol-execbench examples/triton/rmsnorm --solution solution_triton.json`；③ 读 eval_driver.py 生命周期；④ 改 samples/rmsnorm/workload.jsonl 体会 var 轴；⑤ 新样本挂 tests/examples/test_examples.py:62。
