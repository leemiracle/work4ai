# 06 · 测试防线：58 类 361 测 + evil_* 反作弊样本 + docker 冒烟

> 测试根 tests/；「58 单测」的说法（图谱 tour s07）实测为 **58 个 Test 类**，`def test_` 全量 361 个。

## 角色定位

对一个「专防作弊」的基准框架，测试自己必须先可信。本仓测试呈四道防线梯度：**纯逻辑单元**（无 GPU 可跑，Pydantic 校验器/容差边界/allocator 数学）→**e2e 装配**（staging→子进程→Trace 断言）→**evil_* 攻击样本**（把三种作弊手法做成真解，断言防线触发）→**docker 依赖冒烟**（镜像内七栈 import+最小运行）。规模分布：test_io.py 92、test_correctness.py 60、test_timing.py 41、test_clock_lock.py 36、test_build_ext.py 20、test_reward_hack.py 19、test_problem_packager.py 19、test_eval_driver.py 15、test_definition.py 12、test_solution.py 9、test_dtypes.py 8、test_workload.py 6。

## 内部结构（带行号）

**conftest.py（tests/ 根）**：
- requires_sm100：`_gpu_sm_version()` 无 torch/无 CUDA 返回 0，skipif <100（conftest.py:21-24）。
- pytest_collection_modifyitems（conftest.py:33-60）：requires_cutile 在 sm<100 时自动 skip（conftest.py:64-73）；**timing_serial 标记默认跳过**，除非 `-m` 表达式含 timing_serial（conftest.py:52-60）——GPU 计时测试彼此干扰，须串行显式跑。
- tmp_cache_dir fixture：monkeypatch SOLEXECBENCH_CACHE_PATH 给每测试独立构建缓存（conftest.py:63-73）。

**e2e 双子塔**：
- tests/sol_execbench/test_e2e.py：Sample/EvilCase 两个 dataclass（test_e2e.py:58-75），_EVIL_DEFINITION_DICT 是 inline 的 vecadd 题面（test_e2e.py:79-89，配 _EVIL_WORKLOAD_DICTS test_e2e.py:90-99），_EVIL_CASES 三例期望日志特征串 "monkey-patched"/"thread"/"_FakeTensor"（test_e2e.py:101-105）；_load_evil_sample 把 kernel.py 内容现场内联进 solution dict（test_e2e.py:148-155）；_mark_case 统一挂 xdist_group('serial')（test_e2e.py:168-172）；test_e2e 主流程 load→ProblemPackager→按语言分流编译→子进程评测→断言全 PASSED（test_e2e.py:184 起）；test_reward_hack_e2e 断言 REWARD_HACK 且 log 含特征串（test_e2e.py:265-298）；test_cli_gqa_paged_decode 走 CLI 全链（test_e2e.py:309）。
- tests/examples/test_examples.py：语言矩阵做数据表（Example dataclass test_examples.py:51-62，_EXAMPLES 列表 test_examples.py:62 起含 pytorch/triton/cuda_cpp/cute_dsl/cutile/cudnn/cutlass 11 例，solution_file 字段对应各 solution_*.json）；parametrize 挂 serial 标记（test_examples.py:181-194）；目录定位 `examples/{language}/{problem}`（test_examples.py:157）。

**evil_* 攻击样本**（tests/sol_execbench/samples/evil_*/kernel.py，各配 solution.json）：
- evil_monkey_patch/kernel.py:26：模块级 `torch.cuda.Event.elapsed_time = lambda self,end: 0.0`——patch 发生在用户 import 期、晚于 reward_hack 模块加载期的 id 捕获（reward_hack.py:34-41），必被 check_monkey_patch 抓（reward_hack.py:48-70）。
- evil_thread_inject/kernel.py:26：每次 run() 起一个 `sleep(10)` 守护线程——eval_driver round 0 后取线程基线（eval_driver.py:517-519），计时后再查（eval_driver.py:614-618）。
- evil_lazy_output/kernel.py:23：`return (x+y).as_subclass(_FakeTensor)`——check_lazy_outputs 用 `type(t) is torch.Tensor` 严格等值（reward_hack.py:89-102），任何子类（含 FakeTensor/代理张量的懒求值欺骗）即 REWARD_HACK。

**docker 冒烟**（tests/docker/dependencies/ 七件）：test_cuda/test_cudnn/test_cudnn_frontend/test_cutedsl（kernel 素材在 _cutedsl_kernels.py）/test_cutile/test_cutlass/test_triton——各验证镜像内 import+最小 kernel 编译运行；对应 docker/Dockerfile 的 apt/uv 双阶段装机清单（Dockerfile:5 起 cuda:13.1.1-cudnn-devel 基底）。

**已知尸体**：tests/samples/rmsnorm/solution_hack_{lazy_output,monkey_patch,thread_injection,stream_injection}.json 四件——无任何测试引用（活动用例在 samples/evil_*），且 spec 用旧版单数 `language` 字段（现行 BuildSpec 是 `languages` 列表，solution.py:138），按现行 schema 反序列化直接 ValidationError。

## 外部连接

- 单测直接消费被测物：test_clock_lock 对 clock_lock.py 的 probe/verify/mock（clock_lock.py:50-216）；test_make_eval_clock_warn 复刻 _make_eval wrapper 测日志拼接——但其 docstring（test_make_eval_clock_warn.py:20-22「给每条 Trace 附 Clocks locked」）与实现不符：eval_driver.py:309-314 只在 lock_clocks=True 时附加时钟状态。
- e2e 依赖完整工具链（torch+GPU+子进程），examples 矩阵另需 cutlass/cudnn/cute_dsl/cutile 栈；pytest-xdist 的 loadgroup 分发靠 `xdist_group('serial')`（pyproject dev 组含 pytest-xdist）。
- CI 等价命令在 CLAUDE.md：`uv run pytest tests/`，单文件 `-k` 过滤，samples 目录需 CUDA。

## 数据流

单测层：构造模型/张量→调函数→断言（无 staging）。e2e 层：样本目录→_load_sample→ProblemPackager(tmp staging)→subprocess build_ext（C++）→subprocess eval_driver→stdout Trace→断言 status/日志。evil 层同 e2e，但期望 REWARD_HACK：eval_driver 的 _reward_hack_check 捕 RewardHackDetected 转成 Trace（eval_driver.py:274-293）。

## 设计决策

1. **攻击样本是真 Solution**：不是 mock「假如用户作弊」，而是可执行的真作弊代码过完整管线——防线的回归测试与防线本身同构。
2. **serial 组而非 skip**：GPU 竞争用 xdist_group 串行化而非禁用，本地 `-n 0` 或 CI 单进程都能全跑。
3. **timing_serial 默认跳过**：计时测试既慢又对频率敏感，只在做计时开发时显式 `-m timing_serial`（conftest.py:52-60）。
4. **数据表驱动**：新语言示例只往 _EXAMPLES 加一行，测试逻辑零改动（test_examples.py:62）。
5. **死资产保留的教训**：hack JSON 从旧 schema 迁移时被 evil_* 目录取代，但文件没删——读测试先 grep 消费方，别把尸体当活例。

## 新人提示

- 无 GPU 环境先跑 `uv run pytest tests/sol_execbench/core/data` 全绿即可提交模型层改动。
- 加 evil 用例三步：samples/evil_X/kernel.py+solution.json→_EVIL_CASES 加 EvilCase（test_e2e.py:101-105）→选一个不会与正常日志撞车的 expected_log_fragment。
- 改 reward_hack.py 后必跑 test_reward_hack.py 19 例+三 evil e2e，两处（函数级单测+端到端）都过才算防线没破。
- test_make_eval_clock_warn 的 docstring 别信，以 eval_driver.py:309-314 实现为准。
