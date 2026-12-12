# explain-01 · 仓根配置与包门面（图谱层 1＋层 2，19 文件）

## 1. 角色定位

这一组是 TRL 的「工程宪法＋包门面」：14 个仓根文件定依赖边界、协作纪律与发布流程，5 个包根文件（`trl/__init__.py`、`trl/_lazy_module.py`、`trl/import_utils.py`、`trl/_compat.py`、`trl/py.typed`）决定 `import trl` 之后发生什么。它是全仓唯一在**任何 trainer 之前**执行的代码路径——`trl/__init__.py:19` 的 `from . import _compat` 意味着兼容补丁在包加载时就位，先于后续任何 `HfArgumentParser` 构造（应用顺序注释见 `trl/_compat.py:168`）。改配置或改门面影响面最大、改动频率最低。

## 2. 内部结构

**仓根 14 件**分四类：
- **构建与发布**：`pyproject.toml`（248 行）、`Makefile`（30 行）、`MANIFEST.in`（9 行）、`RELEASE.md`（172 行）、`VERSION`（单行）。`pyproject.toml:30` 定 `requires-python = ">=3.10"`，`pyproject.toml:31-36` 五项核心依赖（accelerate／datasets／jinja2／packaging／transformers）**不含 torch**；`pyproject.toml:44` 唯一入口 `trl = "trl.cli:main"`。13 个 extras 里 `vllm` 锁 `vllm>=0.20.0,<=0.30.0`（`pyproject.toml:86-87`）、`dev` 刻意不含 vllm（CUDA 错误 GH-4228，注释在 `pyproject.toml:121`）。
- **协作纪律**：`AGENTS.md`＝`CLAUDE.md`（两份 112 行 `cmp` 逐字节相同，另有未入图的 `.ai/AGENTS.md` 与 `.cursor/BUGBOT.md` 同源四副本）。核心是代码复制宪法：trainer 自包含、共享逻辑故意复制不抽基类（`AGENTS.md:22`），「Consistency over correctness」——复制时即使认为原版有 bug 也照抄并上报（`AGENTS.md:33`），改一处必须传播所有 trainer（`AGENTS.md:35`），用 `grep -rn "self._last_loaded_step"` 定位副本（`AGENTS.md:37-40`）、`diff` 对齐验证（`AGENTS.md:43-48`）；反间接层五条禁令在 `AGENTS.md:60-64`（禁注册表／工厂／插件、20 行覆盖 90%、禁防御性代码、禁 `hasattr`／`getattr`、宁少写代码）。
- **元数据**：`CITATION.cff`（41 行，authors 9 人在 `CITATION.cff:8-25`、keywords 5 个）、`VERSION:1` 记 `1.15.0.dev0` 而 `CITATION.cff:40` 记 `'1.14'`——版本双轨，引用时勿混。
- **社区**：`README.md`（228 行，定位句在 `README.md:29`）、`CONTRIBUTING.md`（428 行）、`CODE_OF_CONDUCT.md`（133 行无尾换行，`wc -l` 计 132）、`SECURITY.md`（110 行）、`MIGRATION.md`（40 行，v1 迁移表）。

**包门面 5 件**：`trl/__init__.py`（134 行）定义 `_import_structure` 字典（`trl/__init__.py:28-75`）——5 个子模块共 44 个公共 API（chat_template_utils 4、data_utils 12、models 1、scripts 5、trainer 22）；运行时把 `sys.modules["trl"]` 整个替换成 `_LazyModule` 实例（`trl/__init__.py:128-133`），只把 `__version__` 作为 `extra_objects` 立即可用（版本号取自已安装包元数据，未安装时回落 `"unknown"`，`trl/__init__.py:23-26`）。`trl/_lazy_module.py`（79 行）实现细节：`__getattr__`（`trl/_lazy_module.py:55-67`）先查 `_objects`、再按 `_modules`／`_class_to_module` 两张表定位宿主模块、否则 `AttributeError`，命中后 `setattr` 缓存（每个属性只解析一次）；`__all__` 同时含子模块名与对象名，供 IDE 补全（`trl/_lazy_module.py:37`）；实现灵感注明来自 optuna（`trl/_lazy_module.py:27`）。`trl/py.typed` 是 0 字节 PEP 561 标记。

## 3. 外部连接

- `trl/import_utils.py:97-111` 的 `is_vllm_available(min_version)` 是包内判断 vLLM 是否可用的公共入口（例外：`trl/_compat.py:84` 的日志补丁直接用 `_is_package_available("vllm")`）：支持窗 0.20.0–0.30.0，用 `base_version` 剥掉 `+cu129` 本地段再比区间；窗外只 `warnings.warn` 不返回 `False`（用户自己装的版本自己负责），`min_version` 才影响返回值。消费方遍布 trainer 与 experimental（如 async_distillation 的 worker 要求 `min_version="0.22.0"`）。
- `trl/_compat.py` 三补丁对接三个上游：`_patch_vllm_logging` 把 `VLLM_LOGGING_LEVEL` 缺省压到 ERROR（`trl/_compat.py:82-87`）；`_patch_transformers_hybrid_cache` 修 peft 在 transformers>=5.0.0 下 import 已删除的 HybridCache（`trl/_compat.py:99` 的条件＝transformers>=5.0.0 且 peft<0.18.0，补丁本体在 `trl/_compat.py:106-118`：别名＋改 transformers 惰性结构）；`_patch_transformers_parallelism_config` 在 transformers<4.57.0 且 accelerate<1.10.1 时补 `ParallelismConfig = Any`（`trl/_compat.py:151-158`，上游 40818）。
- `MANIFEST.in` 决定 sdist 带什么：yaml 预设、templates 的 md、chat_templates 的 jinja 与 README 全部随包分发（`MANIFEST.in:4-7`），`prune tests`（`MANIFEST.in:9`）。
- `.pre-commit-config.yaml` 两组三个 hook：ruff-pre-commit v0.13.3（check＋format，`.pre-commit-config.yaml:2-9`）与 doc-builder-style（行宽 119，`.pre-commit-config.yaml:11-16`）。

## 4. 数据流

这层没有训练数据流，只有两条控制流：
- **import 流**：`import trl` → `trl/__init__.py:19` 先执行 `_compat` 三补丁 → `trl/__init__.py:128` 替换模块对象 → 用户访问 `trl.GRPOTrainer` 时 `trl/_lazy_module.py:55` 触发 `importlib.import_module(".trainer", "trl")` → 首次访问后 `setattr` 缓存。效果：`import trl` 不拉起 vllm／torch 重依赖，`from trl import GRPOTrainer` 才加载 trainer 链。
- **发布流**：`RELEASE.md:59-61` 合并 release PR 不发布任何东西 → `RELEASE.md:63-70` 打 tag 推送 → PyPI workflow 校验 tag 所指 commit 的 `VERSION`：主发布必须恰为 `{major}.{minor}.0`（`RELEASE.md:72`）、patch 发布精确匹配 `{major}.{minor}.{patch}`（`RELEASE.md:164`）→ 发布后 `VERSION` 回到 `.dev0` 后缀，该后缀是强制的——历史上丢后缀把空的 v1.12.0 发到了 PyPI（`RELEASE.md:108`）。

## 5. 设计决策

- **惰性加载而非全量 import**：TRL 公共 API 44 个，背后挂着 vllm／peft／deepspeed 等可选重依赖；`_LazyModule` 方案（optuna 同款）让「装了什么才导什么」成为缺省行为，且保留 IDE 补全（`__all__` 与 `__dir__` 都为此服务）。
- **补丁集中一处、条件写成精确版本区间**：`_compat.py` 的两个 transformers 补丁都注明上游 issue 与修复版本、注释明说「TRL 要求 x>=y 后可删」（如 `trl/_compat.py:97`）。排查「同样代码行为不一致」先来这里。
- **宪法选择复制而非抽象**：动机是每个 trainer 可独立阅读修改（`AGENTS.md:24`）。代价是副本群——sdft/sdpo 有整文件逐字节相同的 `teacher_sync.py` 与 `loss_utils.py`，cpo/orpo 有八个逐字相同的同名方法——一致性靠流程（grep＋diff）而非类型系统保证。
- **发布纪律从事故学来**：VERSION 门与 `.dev0` 强制都是历史事故的直接产物；`Makefile:6` 的重试正则（OSError／Timeout／HTTPError 502/504／OOM）则是 Hub 抖动与 GPU 显存压力的经验沉淀。
- **CONTRIBUTING.md:422 与实态不符**：文档说四份 agent 规范「all point to `.ai/AGENTS.md`」（指针结构），源码是四副本同源分发（全量复制）——以盘上字节为准。

## 6. 新人提示

- 读代码前先读 `AGENTS.md:20-52`，否则会把大量「故意复制」误判为待重构坏味道；给 PR 前确认改动是否命中复制块、是否已传播（`AGENTS.md:37-48` 给了现成命令）。
- 装环境看 `pyproject.toml` 而不是 README 的安装段：13 个 extras 各有语义，`dev` 没有 vllm 是故意的（GH-4228）。
- `import trl` 报 `RuntimeError: Failed to import trl.xxx` 时，真实 traceback 在包装错误的上方（`trl/_lazy_module.py:72-76` 把原异常包成 RuntimeError 重新抛出，消息里明写 look up to see its traceback）。
- vLLM 版本警告不致命：窗外只是 warn（`trl/import_utils.py:103-108`），但 `min_version` 检查失败会静默返回 `False` 走降级路径，排查「vLLM 没被启用」先查版本窗。
- 引用版本号注意双轨：`VERSION` 是主干开发版，`CITATION.cff:40` 是上一发布版；写论文引用用后者。
- `make test`（`Makefile:9`）自动跳过 slow／low_priority 并对瞬时错误重跑五次；`make precommit`（`Makefile:11-13`）会先跑版权头脚本再全量 pre-commit。
