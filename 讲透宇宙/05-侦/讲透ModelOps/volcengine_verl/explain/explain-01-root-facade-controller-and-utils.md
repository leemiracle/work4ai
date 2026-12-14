# explain-01 · 仓根配置、包入口、单控制器与通用工具（图谱层 1＋2＋3，42 文件）

## 1. 角色定位

这三层是 verl 的「地基」：图谱层 1（15 文件）是工程外壳——`pyproject.toml`（544 行）、`setup.py`、`manage_envs.py`（938 行）与 12 个元数据／文档文件；图谱层 2（12 文件）定义全仓的数据协议与分布式编排——`verl/protocol.py` 的 `DataProto` 与 `verl/single_controller/` 的 Worker 骨架；图谱层 3（15 文件）是张量与杂项工具箱。图谱层 1 是全图唯一不 import 任何代码层的层（仅 `setup.py:23` 以两条 depends_on 边指向 `verl/version/version` 与 `README.md`），而图谱层 3 被其余 11 层共 153 条 imports 指向、图谱层 2 被 10 层共 62 条指向——越往下越被依赖。

## 2. 内部结构

**工程外壳**：`pyproject.toml:28` 起 13 个 PEP 621 extras 表达后端组合，互斥集 4 组登记在 `pyproject.toml:378` 的 `[tool.uv].conflicts`；`manage_envs.py:15` 自述「Universal-lock uv environment driver」——单一 `uv.lock` 通用锁按任务把无冲突 extras 物化进命名 venv，不维护每后端独立锁。`README.md:9` 是项目名号门面，`README.md:57` 的 News 行钉明 2026/11 起主线 PPO 只走 V1、V0 训练器已移除。

**包入口**：`verl/__init__.py`（135 行）几乎全是导入期副作用，五段：`verl/__init__.py:30` 先 `setdefault("RAY_ENABLE_UV_RUN_RUNTIME_ENV","0")`（Ray≥2.47 的 uv runtime-env 钩子与显式 `working_dir=None` 冲突）；`verl/__init__.py:49` 读 `VERL_USE_EXTERNAL_MODULES` 非空时按逗号切分交给 `import_external_libs` 注入外部模块；`verl/__init__.py:60` 读 `VERL_USE_EXTERNAL_PLUGINS`（缺省 auto）经 setuptools entry_points 组 `verl.plugins` 自动发现外部插件；`verl/__init__.py:79` 的 `VERL_USE_MODELSCOPE` 把模型下载切魔搭；第五段 NPU 双补丁里 `verl/__init__.py:125` 的 `_sync_all_patch` 修 tensordict<0.10 设备到 CPU 传输非阻塞的精度问题（上游修复只覆盖 CUDA 与 MPS）。

**协议**：`verl/protocol.py`（1306 行）三层结构——`verl/protocol.py:295` 的 `DataProto`（TensorDict 批＋non_tensor_batch＋meta_info）、`verl/protocol.py:1135` 的 `DataProtoFuture`（driver 侧零取数）、`verl/protocol.py:1192` 的 `BatchData`（分发型统一入口）；模块级工具如 `verl/protocol.py:86` 的 `union_tensor_dict` 与 pad/union/fold 族。

**单控制器**：`verl/single_controller/base/decorator.py:473` 的 `@register` 装饰器把 Worker 方法升级为 WorkerGroup 级 RPC，dispatch 元数据经 `MAGIC_ATTR`（`verl/single_controller/base/decorator.py:24`，字面值 `attrs_3141562937`）挂上函数对象；`Dispatch` 枚举（`verl/single_controller/base/decorator.py:27`）共 8 种模式，但 `DISPATCH_MODE_FN_REGISTRY`（`verl/single_controller/base/decorator.py:321`）只登记 7 种（无 `RANK_ZERO`）。Ray 侧骨架是 `RayResourcePool`（`verl/single_controller/ray/base.py:108`）与 `RayWorkerGroup`（`verl/single_controller/ray/base.py:425`；所在文件 1148 行）。

**工具箱**：`torch_functional.py`（1064 行）的 `logprobs_from_logits`（`verl/utils/tensor/torch_functional.py:74`）按 batch_invariant／flash-attn／NPU／v2 四路分派；`model.py` 是 HF 模型工厂（`verl/utils/tensor/model.py:63` 配置递归覆盖、`verl/utils/tensor/model.py:242` 键名映射反向替换）；`seqlen_balancing.py` 做 DP 组内负载均衡（`verl/utils/tensor/seqlen_balancing.py:49` 的 Karmarkar-Karp 差分法）；`misc/` 收文件系统（`verl/utils/misc/fs.py:61`）、配置转换（`verl/utils/misc/config.py:23` 的 `omega_conf_to_dataclass` 四路转换）、动态导入（`verl/utils/misc/import_utils.py:248`）与纯 Python 工具（`verl/utils/misc/py_functional.py:259` 的 `DynamicEnum` 跨进程反序列化复用既有类）。

## 3. 外部连接

- `DataProto` 在全仓 62 个 `.py` 文件里被提到（主代码加 `scripts/` 25 个，其余在 `tests/`、`examples/`）；`protocol.py` 有 12 个文件级消费方。
- `tensordict_utils.py` 消费方 23 文件（主代码 22＋脚本 1），别名 `tu` 遍布训练器基类、流式数据加载器、引擎多后端与 rollout。
- `base_config.py`（`verl/base_config.py:22`，实现 Mapping 抽象基类协议）是全部 worker 与 trainer 配置数据类的公共父类，被 15 文件 import。
- 训练线（图谱层 8）12 条、实验线（图谱层 14）11 条 imports 指向图谱层 2；`verl/utils/misc/config.py:23` 的转换工具在主代码加 `scripts/` 的 19 个文件里共 50 处调用（含测试与示例全仓 41 个文件；训练器基类、跳过管理器、教师环、rollout 副本等）。
- 图谱层 1 的 `manage_envs.py` 与 `setup.py` 无代码消费方——它们是开发期驱动件，不被运行时 import。

## 4. 数据流

训练全链路的批数据都以 `DataProto` 为载体：trainer 侧组批（含 `non_tensor_batch` 的工具调用原始串）→ 经 `@register` 装饰的方法按 `Dispatch` 模式切分/广播到各 WorkerGroup → worker 计算后 collect 回 driver。分发信息经 `verl/single_controller/base/worker.py:144` 的 `set_dispatch_collect` 登记到 Worker 实例。配置流是反向的：Hydra yaml → `omega_conf_to_dataclass` → 继承 `BaseConfig`（字段默认不可变，白名单 `verl/base_config.py:30` 的 `_mutable_fields` 才可改）的 dataclass 实例，一路传进 trainer 与 worker。微批切分则由 `rearrange_micro_batches`（`verl/utils/tensor/seqlen_balancing.py:348`）驱动：`calculate_workload`（`verl/utils/tensor/seqlen_balancing.py:27`）按 `24576*seqlen+seqlen²` 折叠负载（7B 模型 hidden_size=4096 的常数折叠，相对量而非真 FLOPs），三处分布式共识（微批数 MAX 对齐、约束张量先约后断、within_limit MIN 全体共识）保证各 rank 切法一致，奇偶切片首尾放小批减气泡。

## 5. 设计决策

- **配置对象字典化**：`BaseConfig` 实现 Mapping 协议让 dataclass 可像字典一样用，`__getitem__` 键不存在抛 `AttributeError`（`getattr(self, key)` 直通）而非字典惯例的 `KeyError`——写 `except KeyError` 的代码会漏接。
- **导入期副作用换零配置**：`verl/__init__.py` 五段副作用（Ray 环境变量、外部模块注入、插件发现、魔搭切换、NPU 双补丁）让上层代码不必感知环境差异；代价是 `import verl` 即触发全部补丁，排障时要知道这些行为在 import 时就发生。
- **四路 logprobs 分派**：`verl/utils/tensor/torch_functional.py:74` 的总入口按 batch_invariant（2048 分块 checkpoint）→ flash-attn CE（模块标志 `verl/utils/tensor/torch_functional.py:38`，常量名拼写少 S 的 `FLAH_ATTN_CROSS_ENTROPY_LOSS_AVAILABLE`）→ NPU CE → v2 逐行省内存的顺序选择，温度低于 `1e-5` 时按 1.0 处理对齐 vLLM 贪心。
- **弃用垫片保留**：`verl/single_controller/ray/base.py:1009` 的 `create_colocated_worker_cls` 标注 deprecated（切换到 FusedWorker）但主链仍在调用——读代码时别以为注释了就没人用。
- **HDFS 工具的裸执行**：`verl/utils/misc/hdfs_io.py:140` 的 `_run_cmd` 直接 `os.system(cmd)`，`timeout` 形参被静默忽略——传超时参数没有效果。
- **WSD 调度器文档漂移**：`verl/utils/tensor/torch_functional.py:885` 的签名默认 `stable_ratio=0.9`，docstring 却写 `defaults to 0.0`——以签名为准。
- **上下文管理器无 finally**：`verl/utils/tensor/torch_functional.py:1044` 的 `use_original_torch_compile` 在 `try` 里 `yield` 且不用 `finally` 复原补丁，块内抛异常会触发生成器二次 yield 错误。

## 6. 新人提示

1. 改配置结构先读 `verl/base_config.py:22`——冻结语义（`_mutable_fields` 白名单外的已存在字段赋值抛 `FrozenInstanceError`）决定了哪些字段能热改。
2. `set_dispatch_collect` 的两层 for 循环（`verl/single_controller/base/worker.py:163` 起）反复给同一 `mesh_name` 键赋值，一次登记传入多元素 dict 时只留最后一项；而同一 `mesh_name` 再登记一次会被 `verl/single_controller/base/worker.py:159` 的断言拒绝——多源分发信息用这两种写法都登记不上。
3. `torch_unpad_input`（`verl/utils/tensor/padding.py:101`）返回**五元组**（末项 used_seqlens）；无 flash_attn 或 NPU 环境回落纯 torch 四件套。
4. `tensordict_utils` 的 `get_keys`（`verl/utils/tensor/tensordict_utils.py:671`）做 `.data` 解包而 `pop_keys`（`verl/utils/tensor/tensordict_utils.py:745`）把 `NonTensorData` 原样放入输出——同名风格函数返回形态不对称。
5. `verl/utils/tensor/torch_dtypes.py:41` 的 `supported_type`/`supported_types` 迭代已去枚举化的普通类，调用即 `TypeError`（两方法全仓零调用方）——别从 docstring 示例推断它们能用。
6. 本地缓存工具 `get_local_temp_path` 的注释（`verl/utils/misc/fs.py:74`）写 base64 编码、实作（`verl/utils/misc/fs.py:75`）是 MD5——排查缓存目录名时按 MD5 找。
7. transfer queue 的降级桩 `_MockTQ`（`verl/utils/misc/transferqueue_utils.py:51`）对任意属性访问返回抛 `RuntimeError` 的函数——环境缺 TransferQueue 时错误会迟到属性访问时才爆。
