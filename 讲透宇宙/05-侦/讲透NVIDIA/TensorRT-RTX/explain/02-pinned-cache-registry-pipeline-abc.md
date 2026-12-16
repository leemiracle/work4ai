# 02 · pinned 缓存、ModelRegistry 与 Pipeline 抽象基类

> 对象：`demo/utils/` 的四块地基——`_PinnedWeightCache` 机制、`model_registry.py`（363 行）、`pipeline.py`（395 行 Pipeline ABC）、`base_model.py`/`base_params.py`。

## 角色定位

如果把 managed_weights 比作发动机，这一篇讲的是底盘与行车电脑：**ModelRegistry** 是"有哪些模型、什么精度、什么 IO"的唯一事实源；**Pipeline ABC** 约束 ONNX→TRT-RTX→推理的五步生命周期；**BaseModel/BaseModelParams** 是每个模型组件的契约；**pinned 缓存**（上一篇 `_PinnedWeightCache` 的调度视角）决定"恢复权重要不要碰磁盘"。四者经 `demo/utils/__init__.py:29-36` 的 barrel 重导出构成 demo 公共 API。

## 内部结构（带行号）

**ModelRegistry**（`demo/utils/model_registry.py`）是纯数据+校验层：模块级四张表——`MODELS`（:34-155）按 model_id×precision 记录 ONNX 仓、子目录、输入输出 shapes/dtypes；`PIPELINES`（:158-165）把 flux_1_dev 四角色映射到 model_id；`DEFAULT_PRECISIONS`（:168-176）默认 transformer=fp8（:173）；`SHORT_FORM_PRECISIONS`（:180-188）把短名映射 torch.dtype（fp8→float8_e4m3fn :182）。类构造即 `_validate()`（:201-224）：shape/dtype 键集合必须相等（:206-209），管线角色集与默认精度角色集对齐（:215-216），引用的 model_id、精度可用性逐项断言（:217-224）——**数据表错了在 import 时就炸**。查询 API 十余个（get_model_config :238、get_available_precisions :246、get_io_names :351-359），末尾导出全局单例 `registry = ModelRegistry()`（:363）。

**Pipeline ABC**（`demo/utils/pipeline.py:39`）：docstring :43-49 定死五步用法（创建→load_engines→activate→load_resources→infer）。`__init__`（:51-121）做了五件事：先配集中式日志（`configure_logging` :123-162，直接给所有 rtx_demo.* 子 logger 下发 level :154-160，比继承可靠）；建 PathManager（:85）；校验 cuda_graph_strategy 只许 disabled/whole_graph_capture（:93-95）；决定 runtime cache 路径（:99-102）；从 registry 拿默认精度配置（:113）。计时基建 `_record_cuda_timing`（:171-201）用 cudart 事件对（`_create_cuda_events` :164-169）按模型名累计到 `InferenceTimingData`。`activate_engines`（:220-246）：先 `calculate_max_device_memory`（:258-279）取**各引擎 device_memory_size_v2 的 max 而非 sum**（:271），一次 cudaMalloc 共享给全部引擎（:226），并把 runtime_cache 对象在引擎间链式传递（:234-241，首引擎创建后续复用）。`cleanup`（:290-334）与 `__del__`（:336-337）成对；`calculate_total_gpu_vram_usage`（:339-378）按 weights+workspace+buffers 公式估显存（:367）。

**BaseModel**（`demo/utils/base_model.py:24`）：构造即 `registry.is_model_id` 断言（:35）；`validate_io_names`（:41-56）按精度对照注册表断言输入输出名集合一致，防 ONNX IO 名漂移；两个抽象方法 `get_input_profile`（:58-61）/`get_shape_dict`（:63-66）交给子类。**BaseModelParams**（`demo/utils/base_params.py:21-32`）：`@dataclass(frozen=True)` + ABC 但**无抽象方法**（# noqa: B024 :22），只约定 MIN/MAX_BATCH_SIZE（:31-32），靠 frozen 保证不可变。FluxParams（`demo/flux1.dev/models/flux_params.py:23-45`）扩展 H/W 256..1024、CLIP 77/T5 512、VAE 压缩比 8。

**pinned 缓存的调度视角**：`ManagedWeightsScheduler.configure_memory_pool`（`demo/utils/managed_weights.py:702-713`）在 pinned_host 开启时打日志报"本次会话将钉住多少 GiB 主机 RAM"（:710-713）；`initialize_weights`（:750-776）在备份校验通过后先 `prepare_pinned_weights`（:756-757/:772-773）再恢复。缓存本体 `_PinnedWeightCache`（`managed_weights.py:155`）的 prepare 只在 setup 期允许（:162-183），get 期 miss 即 raise"Pinned managed weights must be prepared during setup"（:190）——**把"恢复路径零磁盘 IO"做成硬保证**。

## 外部连接

registry 被 BaseModel（`base_model.py:21`）、Pipeline（`pipeline.py:31` import + :113 消费）、FluxPipeline（`flux_pipeline.py:38` 以 model_registry 别名）三方共享；PathManager 不碰 registry（分工注释 `model_registry.py:20-22`）。Pipeline 的具体子类目前只有 FluxPipeline（`demo/flux1.dev/pipelines/flux_pipeline.py:57`）与 flux2 的独立管线（后者**不继承** Pipeline，自成体系，见 04 篇）。测试面：`demo/tests/test_flux_pipeline.py`、`test_precision_changes.py`、`test_metadata_shapes.py` 覆盖精度切换与 shape 元数据边界。

## 数据流

import 期：registry 单例自校验 → Pipeline 构造取默认精度 → FluxPipeline.__init__ 再 initialize_models 实例化四个 BaseModel 子类（`flux_pipeline.py:142-171`）。load_engines 期：`_get_model_configs`（`flux_pipeline.py:120-129`）从 registry 拼 (model_id, precision) 表 → PathManager.set_pipeline_models 记账 → 每 role 走 `_prepare_engine`。推理期：`run_engine`（`pipeline.py:281-284`）只是查 dict 转发 engine.infer；计时数据由 `_record_cuda_timing` 自动归集。清理期：cleanup 逐引擎 deallocate_buffers→deactivate→unload（:302-307），释放共享 workspace（:309-312）与 stream。

## 设计决策

1. **注册表与路径管理分家**（`model_registry.py:17-22` docstring 明示）：模型定义 vs 磁盘布局各自单一职责。
2. **构造期 fail-fast 校验**：registry 数据错误在 import 时暴露，而不是推理一半。
3. **max 而非 sum 的 workspace**：顺序执行的多引擎峰值不叠加，共享一块 cudaMalloc 省 VRAM（`pipeline.py:271-277` 有 savings 日志）。
4. **frozen dataclass 做参数**：参数对象跨层传递不可变，避免运行中被改。
5. **pinned 缓存的 setup/get 双阶段**：setup 期读盘、恢复期纯内存——代价是主机 RAM 常驻（有日志明示），换来阶段切换零文件读。

## 新人提示

看 `demo/utils/__init__.py:29-36` 就知道这个包的公共面只有六个名字。想加新模型：先在 MODELS 加条目（shape/dtype 键必须配平，:206-209 会查），再在 PIPELINES/DEFAULT_PRECISIONS 挂角色，然后写 BaseModel 子类实现两个抽象方法。勘误两条：`pipeline.py:94` 的 assert 消息缺 f 前缀（占位符不插值）；`model_registry.py:281` 的 get_onnx_path 恒返回 None（MODELS 从无 onnx_path 键），本地 ONNX 路径是死路——实际全部走 HF 下载。另注意 `base_model.py:20` 用绝对导入 `from utils.…`，靠 conftest 把 demo/ 注入 sys.path 才能跑测试。
