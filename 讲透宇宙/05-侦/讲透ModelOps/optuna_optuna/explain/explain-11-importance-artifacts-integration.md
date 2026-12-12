# 11 超参重要性、工件存储与集成垫片（图谱层 13+14，40 文件）

## 1. 角色定位

三个外围子系统拼成「优化之外」的观察与配套层：**importance** 回答「哪些超参最重要」——`get_param_importances`（`optuna/importance/__init__.py:27`）的缺省评估器已换血为 `PedAnovaImportanceEvaluator`（`optuna/importance/__init__.py:127-143` 现行代码，非早年 fANOVA）；**artifacts** 让 trial 能挂任意文件（模型快照、图表），经统一 `ArtifactStore` 协议落到本地/S3/GCS；**integration** 是与 19 个 ML 框架的胶水层——本版最大架构事实是**仓内集成文件全部退化为重定向壳**：真身已迁往独立包 `optuna_integration`，仓内只剩 try-import＋（多数）弃用告警。三层合计 40 文件，是图谱里「连接外部世界」的那一层。

## 2. 内部结构

### 2.1 importance（10 文件）

- **门面**（`optuna/importance/__init__.py`，143 行）：`__all__` 5 名（`optuna/importance/__init__.py:18-24`）；`get_param_importances` 支持换评估器、`normalize=False` 仍挂实验性告警、总和为 0 时归一化返回均匀 `1.0 / n_params`（`optuna/importance/__init__.py:127-143`）。
- **协议**：`BaseImportanceEvaluator`（`optuna/importance/_base.py:23`，180 行文件）。**动态搜索空间防线在这里**：fANOVA 与 MDI 经 `_get_distributions` 拒绝动态空间抛 `ValueError`（`optuna/importance/_base.py:99-106`）。
- **fANOVA 线**（3 文件）：`FanovaImportanceEvaluator`（`optuna/importance/_fanova/_evaluator.py:25`，132 行）默认 64 棵树、最大深度 64，`_SearchSpaceTransform` 关 log 与 step（`optuna/importance/_fanova/_evaluator.py:64-71`）；核心 `_Fanova`（`optuna/importance/_fanova/_fanova.py:31`）在全树零方差时抛 `RuntimeError`（`optuna/importance/_fanova/_fanova.py:70-73`）；`_FanovaTree`（`optuna/importance/_fanova/_tree.py:14`，319 行）做方差分解的树底座。
- **MDI 线**：`MeanDecreaseImpurityImportanceEvaluator`（`optuna/importance/_mean_decrease_impurity.py:29`，102 行），同款 64 树深 64 与关 log/step（`optuna/importance/_mean_decrease_impurity.py:51-60`）。
- **PED-ANOVA 线**（新默认，2 文件）：`PedAnovaImportanceEvaluator`（`optuna/importance/_ped_anova/evaluator.py:51`，398 行最大文件）按 arXiv 2601.20800 的 regime 分区，缺参试次归「None 不活跃桶」，原生支持离散条件搜索空间（`optuna/importance/_ped_anova/evaluator.py:311-312`，分区逻辑 `optuna/importance/_ped_anova/evaluator.py:340-360`，域平滑合并留 TODO 在 `optuna/importance/_ped_anova/evaluator.py:348-351`）；量化过滤器 `_QuantileFilter`（`optuna/importance/_ped_anova/evaluator.py:26`）；多目标无 `target` 时走贪心 HSSP 拆分，给自定义 `target` 则警告并**强制 `is_lower_better = True`**（`optuna/importance/_ped_anova/evaluator.py:193-210`）。带宽伙伴 `ScottParzenEstimator`（`optuna/importance/_ped_anova/scott_parzen_estimator.py:22`）——注释明言 TPE 带宽对 PED-ANOVA 过宽，改用 Scott 规则 `1.059 * min(iqr / 1.34, sigma_est) * weights_sum**-0.2`，最小带宽 `0.5 / 1.64` 保证 90% 置信区间落单格（`optuna/importance/_ped_anova/scott_parzen_estimator.py:77-98`）。

### 2.2 artifacts（10 文件）

- **协议**（`optuna/artifacts/_protocol.py`，56 行）：`ArtifactStore` 是 `Protocol` 类（`optuna/artifacts/_protocol.py:11`），三方法 `open_reader`（`optuna/artifacts/_protocol.py:21`）／`write`（`optuna/artifacts/_protocol.py:37`）／`remove`（`optuna/artifacts/_protocol.py:46`）——静态鸭子类型，后端不用继承。
- **上传**（`optuna/artifacts/_upload.py`，119 行）：元数据类 `ArtifactMeta`（`optuna/artifacts/_upload.py:26`）、入口 `upload_artifact`（`optuna/artifacts/_upload.py:58`）挂 `@convert_positional_args` 维护 v4 前旧位置参数序（`optuna/artifacts/_upload.py:53-57`）；实际流程是先 `artifact_store.write(artifact_id, f)` 落内容（`optuna/artifacts/_upload.py:110-111`），**再**把 `artifacts:<uuid4>` 键的 JSON 元数据写进 system attrs（artifact_id 生成的 `uuid.uuid4()` 在 `optuna/artifacts/_upload.py:101`，trial 侧写 `optuna/artifacts/_upload.py:113-115`、study 侧 `optuna/artifacts/_upload.py:116-118`）。下载与列举：`download_artifact`（`optuna/artifacts/_download.py:12`，27 行小文件）、`get_all_artifact_meta`（`optuna/artifacts/_list_artifact_meta.py:17`）。
- **重试**（`optuna/artifacts/_backoff.py`，118 行）：`Backoff`（`optuna/artifacts/_backoff.py:19`）把 `ArtifactNotFound` 视为不可重试信号直接重抛（`optuna/artifacts/_backoff.py:73`），write 重试前 `content_body.seek(0)` 回卷流（`optuna/artifacts/_backoff.py:88`）；日志文案有复制粘贴小错——write 失败打的是 `"Failed to open artifact=..."`（`optuna/artifacts/_backoff.py:94-95`，对照 remove 的 `"Failed to delete"`）。
- **三后端**：`FileSystemArtifactStore`（`optuna/artifacts/_filesystem.py:15`，91 行）的 `_get_filepath` 双重防路径逃逸——拒绝对路径＋`os.path.commonpath` 校验合成路径仍在 base 内（`optuna/artifacts/_filesystem.py:54-63`）；`Boto3ArtifactStore`（`optuna/artifacts/_boto3.py:21`，107 行）缺省把流全量拷进 `BytesIO` 再 `upload_fileobj`（`optuna/artifacts/_boto3.py:84-90`，`avoid_buf_copy=True` 才跳过，防 boto3 关闭源流），404 判定 `_is_not_found_error`（`optuna/artifacts/_boto3.py:96`）；`GCSArtifactStore`（`optuna/artifacts/_gcs.py:19`，95 行）读写均非流式（`download_as_bytes` 进内存、`upload_from_string`），大文件全驻内存（`optuna/artifacts/_gcs.py:78-84`）。
- **异常与导出**：`ArtifactNotFound(OptunaError)`（`optuna/artifacts/exceptions.py:4`）刻意不在 `optuna/artifacts/__init__.py:11-20` 的 `__all__` 8 名里。

### 2.3 integration（20 文件）

`optuna/integration/__init__.py`（124 行）用 `_import_structure` 表驱动 19 个子模块的**惰性导入**（`optuna/integration/__init__.py:12-32`），`__all__` 列 22 个导出名（`optuna/integration/__init__.py:35-58`），运行时由 `_IntegrationModule(ModuleType)` 的 `__getattr__` 按需 import（`optuna/integration/__init__.py:86` 起）。19 个子模块文件**全部是重定向壳**：从 `optuna_integration` 包 try-import 真身，装了 optuna-integration 才可用，否则按 `_INTEGRATION_IMPORT_ERROR_TEMPLATE` 抛指引性 `ModuleNotFoundError`（如 `optuna/integration/mlflow.py:4-7`）。其中 14 个壳发弃用告警（v4.9.0 弃用／v6.0.0 移除，指引直用 `optuna_integration.*`，模板实参见 `optuna/integration/botorch.py:11-14`）；`cma.py`／`mlflow.py`／`tensorboard.py`／`wandb.py` 四个 10 行壳纯转发无告警；`lightgbm.py`（50 行）最特殊——用 `_LightGBMModule(ModuleType)` 实例整体替换 `sys.modules[__name__]` 做属性转发（`optuna/integration/lightgbm.py:39-50`），因为它还要当包给旧路径 `lightgbm_tuner` 让路。

## 3. 外部连接

importance 在仓内的唯一消费端是可视化层——`optuna/visualization/_param_importances.py:59` 直接调 `get_param_importances`（CLI 没有对应子命令）；fANOVA/MDI 需要 sklearn（optional），PED-ANOVA 零额外依赖——这也是换默认的动机之一。artifacts 的元数据落在存储层（层 5-7）的 system attrs（`artifacts:<uuid>` 键），`get_all_artifact_meta` 遍历的就是这些键；上传入口接受 `Trial`／`Study`／`FrozenTrial` 三种宿主（`optuna/artifacts/_upload.py:93-99` 分流取 storage，`FrozenTrial` 必须显式给 storage）。integration 壳的上游是 `optuna/integration/__init__.py` 的惰性表，下游是 PyPI 独立包 `optuna-integration`；`ShapleyImportanceEvaluator` 走 shap 壳（`optuna/integration/shap.py`）回到 importance 体系，是两层唯一的交叉点。

## 4. 数据流

**重要性流**：`get_param_importances(study, evaluator=None)` → 缺省造 `PedAnovaImportanceEvaluator` → 取完成 trial → （fANOVA/MDI 先 `_get_distributions` 验静态空间，`optuna/importance/_base.py:99-106`）→ 数值参数经 transform 进评估器 → PED-ANOVA 按各参数 regime 分区算 Ped-Anova 值（`optuna/importance/_ped_anova/evaluator.py:340-360`）→ 归一化 dict 返回。**工件流**：目标函数里 `upload_artifact(trial, "model.pkl", artifact_store)` → uuid4 造 id＋mimetypes 猜类型（`optuna/artifacts/_upload.py:101-102`）→ 内容流写后端（失败走 `Backoff` 重试，`ArtifactNotFound` 即时止损）→ JSON 元数据写 system attrs（`optuna/artifacts/_upload.py:113-118`）→ 事后 `download_artifact`／`get_all_artifact_meta` 按 id 取回。**集成流**：用户 `from optuna.integration import MLflowCallback` → `_IntegrationModule.__getattr__` 触发真 import → 命中壳文件的 try-import → `optuna_integration.mlflow` 载入（或抛装包指引）→（多数壳）同时发弃用 FutureWarning。

## 5. 设计决策

1. **默认评估器换代是准确性工程**：PED-ANOVA 支持动态/条件搜索空间且免 sklearn 依赖，fANOVA 被降级为显式选项——「弃旧默认」而非「删旧实现」，三代评估器（fANOVA/MDI/PED-ANOVA）并存（`optuna/importance/__init__.py:18-24`）。
2. **动态空间的支持差距写进防线**：fANOVA/MDI 直接 `ValueError`（`optuna/importance/_base.py:99-106`），PED-ANOVA 用 regime 分区原生消化（`optuna/importance/_ped_anova/evaluator.py:311-312`）——选评估器的第一判据就是搜索空间形态。
3. **工件先写内容后写元数据**（`optuna/artifacts/_upload.py:110-118`）：顺序保证「有元数据的工件必然已落盘」，孤儿文件可容忍、幽灵元数据不可容忍——与 GP/CMA 的 system attrs 分片同一存储哲学。
4. **Protocol 而非 ABC**（`optuna/artifacts/_protocol.py:11`）：三方法鸭子协议让第三方存储后端零继承接入，`Backoff` 再包一层通用重试——组合优于继承的小型示范。
5. **集成整体外迁**：仓内 19 壳＋惰性表（`optuna/integration/__init__.py:12-32`）是迁移期兼容层，v6.0.0 后 `optuna.integration` 名字空间预计清空——核心包依赖面（七项运行依赖）得以守住，集成依赖爆炸转嫁给独立包。

## 6. 新人提示

- 查「哪个超参重要」直接用缺省（PED-ANOVA）即可；要用 fANOVA 记得先确认搜索空间静态，动态空间会在 `optuna/importance/_base.py:99-106` 被拦。
- PED-ANOVA 的多目标语义陷阱：自定义 `target` 时一律按最小化处理（`optuna/importance/_ped_anova/evaluator.py:193-210`），最大化目标须自己乘 -1。
- GCS 后端读写全驻内存（`optuna/artifacts/_gcs.py:78-84`），大模型快照走 `FileSystemArtifactStore` 或 boto3 后端更稳。
- `optuna/integration/botorch.py` 这类壳文件读起来「空」是正常的——真实现去 `optuna_integration` 包找（本仓不含）；写文档/教程应直接引新路径。
- `_base.py ×9` 同名组里 importance 占一个（`optuna/importance/_base.py`），与 storages/samplers/_ga 等并列，grep 必带全路径；`exceptions.py ×2` 同理（artifacts 与顶层各一）。
- 排查上传失败看 `Backoff` 的重试分级：`ArtifactNotFound` 不重试（`optuna/artifacts/_backoff.py:73`），网络类错误按退避重试且每次回卷流（`optuna/artifacts/_backoff.py:90-96`）。
