# 03 · CLI 与 driver：main + problem_packager + build_ext/eval_driver 模板

> cli=src/sol_execbench/cli、driver=src/sol_execbench/driver、templates=driver/templates。

## 角色定位

这一层是「装配线」：把已经校验过的数据模型变成**隔离环境里的两次子进程执行**——C++ 解先编译、再统一评测。设计取向是让 GPU 子进程尽量自包含：评测模板 eval_driver.py 是一个 657 行、不依赖 CLI 进程任何内存状态的独立脚本，只通过 staging 目录里的 JSON 文件与 stdout JSONL 通信。「文件+管道」解耦支持编译/评测分机部署。

## 内部结构（带行号）

**cli/main.py**（Click 入口 `sol-execbench`）：
- `_resolve_problem_dir` 约定目录四件套：definition.json/workload.jsonl 必须有，config.json/solution.json 可选（cli/main.py:83-100）；也可显式 --definition/--workload/--solution/--config（cli/main.py:184-207）。
- `_load_solution` 的体贴设计：sources 里 content 为空时自动从 solution.json 同目录同名文件补齐（cli/main.py:65-74）——手写 solution 不必内联大段代码。
- Rich Console 定向 stderr（cli/main.py:49），`--json` 时 stdout 纯 JSONL（cli/main.py:380-382）；结果表与失败日志段（cli/main.py:103-177）。
- 两个子进程都注入 `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`（cli/main.py:316），--compile-timeout 120s/--timeout 600s（cli/main.py:209-215）；退出码全 PASSED 才 0（cli/main.py:386-390）。

**driver/problem_packager.py**（ProblemPackager:80）：
- 构造即落盘：definition/workload/solution/config 四件 JSON+全部源文件写入 staging（problem_packager.py:101-110、problem_packager.py:156-161）；`__del__` 里 rmtree（keep_output_dir=False 时，problem_packager.py:112-114）。
- compile()（problem_packager.py:163-189）：`json.loads(model_dump_json())`→改 dict→回写 solution.json（problem_packager.py:177-181）——绕开 frozen 模型注入 -gencode；已有 -gencode/-arch 则不碰（problem_packager.py:130），B200 强制 sm_100a（tcgen05/TMEM 要求，problem_packager.py:136-137），LOCAL 经 nvidia-smi 探测 compute_cap（problem_packager.py:52-71）；返回 `["python","build_ext.py"]` 与 artifact 路径。
- execute()（problem_packager.py:191-214）：C++ 解要求 benchmark_kernel.so 已存在否则 FileNotFoundError（problem_packager.py:202-208）；拷 eval_driver.py 返回 `["python","eval_driver.py"]`。convert_stdout_to_traces 只吃 `{` 开头的行（problem_packager.py:216-227）。

**templates/build_ext.py**（编译子进程脚本）：HERE=Path.cwd()（build_ext.py:24）；先 `Solution(**json…)` 重新过一遍校验（build_ext.py:26-27）；glob 源文件（build_ext.py:36-42）；CUTLASS include 走 CUTLASS_DIR（build_ext.py:44-49）；ext.load 产出后统一改名 benchmark_kernel.so（build_ext.py:51-69）。

**templates/eval_driver.py**（评测子进程脚本）：
- 顶部 os.dup(1) 保真 stdout、dup2(2,1) 把 fd1 改指 stderr（eval_driver.py:40-43）——之后所有库噪声天然落 stderr；`import torch` 必须排在重定向之后（eval_driver.py:45）。
- DPS/return 两种调用约定在 _call_and_collect_outputs 汇合（eval_driver.py:53-87）：DPS 先 allocate_outputs 再传入并 sync，return 式经 normalize_outputs 归一。
- reference 写 `_reference.py` 再 importlib 加载（eval_driver.py:169-183）——为了 @triton.jit 等依赖 inspect.getsourcelines 的装饰器能读到源码。
- 反作弊接线三段：用户 import 前 snapshot 11 个关键函数 id（_CRITICAL_NAMES 含 time_runnable/compute_error_stats/check_* 等，eval_driver.py:185-203），import 后立即比对（eval_driver.py:331-352）；Python 解路径上封禁 torch.utils.cpp_extension.load/load_inline，逼编译走 Phase 1（eval_driver.py:226-239）；每 workload 计时前查 monkey-patch（eval_driver.py:580-582）、计时后查线程注入（eval_driver.py:614-618）。
- 主循环（eval_driver.py:379-657）：每 workload 先释放上轮显存（gc+empty_cache，eval_driver.py:380-389）→safetensors 加载（eval_driver.py:392-411）→**10 轮**新输入正确性，round 0 兼作 JIT 暖身（注释明言 torch.compile/Triton/CuTe 首调会起线程，eval_driver.py:478-481）并做 integrity/线程快照/lazy 输出/shape/dtype 结构检查（eval_driver.py:509-544）→数值每轮查（eval_driver.py:546-575）→time_runnable 计时（eval_driver.py:584-597）→可选 reference 计时（benchmark_reference 旗，输入 clone 不重生成，eval_driver.py:620-635）→speedup 与 PASSED Trace（eval_driver.py:637-657）。
- lock_clocks=True 而时钟未锁：全部 workload 直接 RUNTIME_ERROR 后 exit 0（eval_driver.py:354-372）——错误通过 Trace 流而非进程退出码传递。

## 外部连接

上游：CLI 是 pyproject 的 console_scripts 入口；run_dataset.py 逐题以子进程调它。下游：build_ext 依赖 torch.utils.cpp_extension 与 CUTLASS 头；eval_driver import sol_execbench.core 的 io/correctness/timing/reward_hack 全家（eval_driver.py:114-148），并读 FLASHINFER_TRACE_DIR 作 safetensors 第二查找根（eval_driver.py:251-256）。

## 数据流

problem_dir → CLI 装载四模型 → mkdtemp staging（cli/main.py:287）→ ProblemPackager 落盘 →（C++ 解）build_ext.py 子进程 → .so → eval_driver.py 子进程 → stdout 逐行 Trace JSONL → CLI 解析 → 表/--json/-o 文件。

## 设计决策

1. **模板原样拷贝不渲染**（problem_packager.py:182-184、problem_packager.py:210-212）：不引入字符串模板引擎，模板就是能独立读/独立测的 Python 文件。
2. **两阶段分离**：编译重 CPU、评测重 GPU；分离后同一 .so 可被多 workload/多次评测复用，也匹配云上「编译服务器+GPU 服务器」拓扑。
3. **stdout 即协议**：fd 级重定向+allow_nan=False（eval_driver.py:260-271）保证管道里只有严格 JSON；库噪声无论 print 到哪都进 stderr。
4. **错误内嵌 Trace**：即使所有 workload 全失败，eval_driver 也 exit 0 带 REWARD_HACK/RUNTIME_ERROR Trace——退出码只反映「有没有产出合法 Trace」，CLI 再按 status 定退出码（cli/main.py:386-390）。
5. gencode 注入走「序列化→改 dict→回写」：Solution frozen，绕道也不开口子。

## 新人提示

- 调试用 `--keep-staging`（cli/main.py:226-229）保留 staging 目录，`--verbose` 看子进程 stderr；staging 里 eval_driver.py 可单独 `python` 起以便打断点。
- 报「benchmark_kernel.so not found」= 对 C++ 解没先跑 compile()（problem_packager.py:202-208），CLI 正常会自动做，手动调 API 时别漏。
- 想给评测加环境变量：看 cli/main.py:316 的 env 合成方式，直接改 os.environ 不会传入子进程。
