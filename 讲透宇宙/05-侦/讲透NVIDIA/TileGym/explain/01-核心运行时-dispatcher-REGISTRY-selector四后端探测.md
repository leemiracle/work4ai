# 01 核心运行时：dispatcher._REGISTRY 与 selector 四后端探测

## 角色定位

src/tilegym/backend/ 是「一套算子 API、四个可切换后端」的发动机：dispatcher.py 提供注册与分派机制，selector.py 探测 cutile/tilecpp/cutile-rs/triton 四后端可用性并维护全局当前后端。全仓所有算子（ops 层 43 个公开算子、suites 套件算子）都经过这里路由——它不是某个功能的模块，而是所有功能的公共底座。backend/__init__.py:9-24 把两侧 API 汇成统一门面 re-export（dispatch/register_impl/set_backend/is_backend_available…），另有 make_missing_backend_handler（backend/__init__.py:28）为 cutile 包生成 `__getattr__`，在后端缺货时给出带 `pip install cuda-tile` 指引的 ImportError 而非裸 AttributeError。

## 内部结构（带行号）

dispatcher.py 全文仅 213 行，核心是三件套：

- `_REGISTRY: Dict[str, Dict[str, Callable]]`（dispatcher.py:31）——嵌套字典「算子名→后端名→实现」，进程级单例。
- `register_impl(name, backend)`（dispatcher.py:34）——装饰器工厂，内层 decorator 按 name 建桶后塞实现（dispatcher.py:46-50），注册成功打 debug 日志。
- `dispatch(name, fallback_backend="pytorch")`（dispatcher.py:60）——装饰公开算子。wrapper 先解析后端：kwargs 里的显式 `backend=` 优先（dispatcher.py:76-79），否则 `get_current_backend()`（dispatcher.py:81）；tilecpp 特殊处理——若后端是 tilecpp 但 `is_tilecpp_available()` 为假则改走 fallback（dispatcher.py:91-92），把昂贵的 nvcc 探测推迟到首次真实分派。随后三级查找：当前后端实现（dispatcher.py:95-97）→fallback 实现（dispatcher.py:100-115，DISABLE_FALLBACK=1 时改抛 NotImplementedError，dispatcher.py:102-106；否则告警一次后执行）→被装饰的默认实现（dispatcher.py:117-126，通常就是 NotImplementedError 桩）。装饰时还会把默认实现注册为 `_REGISTRY[name]["default"]`（dispatcher.py:129-132），并挂 `wrapper._tilegym_op_name = name`（dispatcher.py:137）供测试收集器反查。

查询面：get_available_backends_for_op（dispatcher.py:144）、has_backend_impl（dispatcher.py:160，显式忽略合成 "default" 条目）、get_registry_info（dispatcher.py:178）与 print_registry_info（dispatcher.py:198，打印全表）。

selector.py 272 行，探测函数族+全局态：cutile 探测=`import cuda.tile as ct` 与 `cuda.tile.tune`（后者是 ops/cutile/ 每个算子的硬依赖，selector.py:30-32），失败降 CUTILE_AVAILABLE=False 并 warning（selector.py:37-43）；`TILEGYM_DISABLE_CUTILE=1` 强制关（selector.py:47-51）。tilecpp 的 nvcc≥13.3 判定分两层：模块加载时做廉价检查 `_check_tilecpp_module_importable`（selector.py:89-113，用 importlib.util 按文件路径 exec `ops/tilecpp/utils/_cuda_utils.py`），昂贵的 `nvcc --version` 子进程包在 `@functools.cache is_tilecpp_available`（selector.py:119-120）里懒执行——`_nvcc_version_supported`（selector.py:57-86）解析 release 版本号比对 `_TILECPP_MIN_NVCC=(13,3)`（selector.py:54），nvcc 路径可用 `TILECPP_NVCC_PATH` 覆盖（selector.py:68）。cutile-rs 探测走宽松规则（selector.py:149-181）：crate 目录存在，且 cargo 在 PATH（可懒构建）或预编译 `libcutile_kernels.so` 存在且未过期。triton 恒可用；tileir 变体需 `triton.backends.tileir` 可导入且 `ENABLE_TILE=1`（selector.py:20-27）。全局态 `_AVAILABLE_BACKENDS` 集合与 `_CURRENT_BACKENDS="cutile"`（selector.py:184-185）在模块尾部初始化（selector.py:270-271：_initialize_available_backends+_load_from_environment，后者读 CUTILE_TUTORIALS_BACKEND，selector.py:208-215）。set_backend 校验成员并对 tilecpp 快速失败（selector.py:232-248）；is_backend_available 对 tilecpp 做二级懒校验（selector.py:251-261）。

## 外部连接

上游消费者三层：ops/ops.py 的 43 个 `@dispatch` 算子；ops/__init__.py 的条件导入链（is_backend_available 决定四个后端子包是否加载）；suites/* 的 `@register_impl`（带 liger./flashinfer. 前缀）。下游依赖 tilegym.logger（warn_once 去重告警）与 experimental.py——后者 monkey-patch `ct.launch`（experimental.py:68-73 包装检查 kernel 的 _tracked_message，打印一次即清），`@experimental_kernel` 装饰器挂标记（experimental.py:25），`_apply_patch`（experimental.py:76）由包根 __init__.py:42-46 在 cutile 可用时调用。autotune.py 的 get_cached_ct_kernel（autotune.py:20）按 (pyfunc,occupancy,num_ctas,device) 缓存编译产物，供各算子 wrapper 调用。

## 数据流

一次典型调用：用户 `set_backend("cutile")` → 调 `tilegym.ops.matmul(...)` → wrapper 取 _CURRENT_BACKENDS → 查 _REGISTRY["matmul"]["cutile"] 命中 → 执行注册实现。若切到 tilecpp 而环境无 nvcc 13.3：首次分派触发 is_tilecpp_available()（缓存）→回退 _REGISTRY["matmul"]["pytorch"] 或默认桩+一次性告警。注册数据流发生在 import 期：tilegym/__init__.py 先 `_check_torch_dependencies`（__init__.py:6-21）→import backend（__init__.py:34 注释明言 selector 必须先行避免顺序问题）→import ops 触发四后端子包按可用性加载→各模块 @register_impl 填表。版本 1.5.1（__init__.py:74）。

## 设计决策

①**注册表全局单例而非依赖注入**——训练场场景里「切换后端跑对照」是高频操作，全局态+装饰器把注册成本压到 import 期一次；代价是并发多后端混用须靠 kwargs backend= 显式指定。②**fallback 显式化**：dispatch 的 fallback_backend 参数让每个算子声明自己的退路（RoPE 退 triton、mamba2 退 cutile），DISABLE_FALLBACK=1 供 CI 验证「真有实现而非悄悄走了 PyTorch」。③**探测成本分级**：import 时间敏感（无 GPU 主机也要能 import），故子进程探测全部懒执行+缓存；tilecpp 拆「模块可导入」与「nvcc 版本」两级正是为此。④**告警去重**（dispatcher.py:107-113 按 name_backend_fallback 三元组记 _LOGGED_WARNINGS）防止长训练循环里刷屏。

## 新人提示

改这个包时记住三点：_REGISTRY 是进程级可变全局，测试间会泄漏注册项——写测试先 get_registry_info() 快照；新增后端只需让 selector 探测函数认它+ops 子包里 register_impl，dispatch 零改动；诊断「为什么走了慢路径」最快的办法是设日志级别看 "[Backend Dispatch]" debug 行（dispatcher.py:83/96/114），或直接 print_registry_info()（dispatcher.py:198）看某算子到底哪些后端有实现。selector 的探测函数在任何主机上都可安全调用（无子进程），只有 is_tilecpp_available 首调会起 nvcc。
