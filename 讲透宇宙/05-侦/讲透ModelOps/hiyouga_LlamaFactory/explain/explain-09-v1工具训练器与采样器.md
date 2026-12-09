# explain-09 · v1 工具箱、训练器与采样器（图谱层 12：19 文件）

> 覆盖 19 个文件级节点：`src/llamafactory/v1/utils/` 十一文件（十个模块＋0 字节 `__init__.py`）＋`utils/callbacks/` 三文件＋`trainers/` 四文件（三个模块＋0 字节 `__init__.py`）＋`samplers/cli_sampler.py`。这一层回答：**v1 的「标准库」长什么样，三个 run_* 把三引擎拼成了什么**。

## 1. 角色定位

utils/ 是 v1 自带的迷你标准库——logging/env/packages/helper/plugin/types 六件与 v0 的 `src/llamafactory/extras/` 同职责但**零共享**（v1 不 import extras，彻底自立门户）；其中 `plugin.py` 的 `BasePlugin` 是整个 v1 插件体系（model_plugins/trainer_plugins/data_plugins/sampler_plugins，explain-10/11）的根。trainers/ 是三个薄装配函数（run_sft/run_dpo/run_rm）＋各自 Trainer；samplers/ 的 `SyncSampler` 把异步推理包成同步生成器供 CLI chat 用。

## 2. 内部结构

**trainers/ 四文件（三个模块共 713 行，另有 0 字节 `__init__.py`）**：

- `src/llamafactory/v1/trainers/sft_trainer.py`（79 行）是 v1 最短闭环的范本：`SFTTrainer(BaseTrainer)`（`src/llamafactory/v1/trainers/sft_trainer.py:26`，唯一覆写 `compute_loss` `:43`）＋`run_sft`（`:59`）——五步装配：`get_args`（`:60`）→ `DistributedInterface`（`:61`）→ `DataEngine`（`:62`）→ `ModelEngine`（`:63`）→ `trainer.fit()`（`:70`）＋`save_model`（`:71`）＋`destroy`（`:72`）；`__main__` docstring 给出单文件直跑示例（`:75-78`：`python -m llamafactory.v1.trainers.sft_trainer --model Qwen/Qwen3-0.6B --train_dataset data/v1_sft_demo.yaml`）。
- `src/llamafactory/v1/trainers/dpo_trainer.py`（450 行，层内最重）：`compute_sigmoid_dpo_loss`（`src/llamafactory/v1/trainers/dpo_trainer.py:35`）＋数据格式校验 `_validate_dpo_dataset_format`（`:68`）＋`DPOTrainer(BaseTrainer)`（`:88`）——参考模型 `_init_ref_model`（`:146`）、logits 提取 `_extract_chosen_rejected_logps`（`:173`）、`_compute_ref_logps`（`:294`）、三种损失 `_sigmoid_dpo_loss`（`:319`）/`_odds_ratio_loss`（`:336`）/`_simpo_loss`（`:344`）统一进 `compute_loss`（`:355`）；`run_dpo`（`:430`）。
- `src/llamafactory/v1/trainers/rm_trainer.py`（184 行）：`_validate_rm_dataset_format`（`src/llamafactory/v1/trainers/rm_trainer.py:32`）＋打分头初始化 `_init_score_head`（`:51`）＋`RMTrainer(BaseTrainer)`（`:70`）＋`run_rm`（`:164`）。
- `src/llamafactory/v1/trainers/__init__.py` 0 字节。

**samplers/（125 行）**：`src/llamafactory/v1/samplers/cli_sampler.py`——`SyncSampler(BaseSampler)`（`src/llamafactory/v1/samplers/cli_sampler.py:28`）：后台线程跑独立 asyncio 事件循环（`:36-43`），`generate`（`:45`）把异步流包成同步生成器；`run_chat`（`:75`）是 v1 `chat` 命令的入口（被 `src/llamafactory/v1/launcher.py:123-126` 引用）。

**utils/ 十一文件（十个模块共 865 行，另有 0 字节 `__init__.py`）**：

- `src/llamafactory/v1/utils/plugin.py`（109 行）：`BasePlugin`（`src/llamafactory/v1/utils/plugin.py:40`）——docstring 写明「每个插件子类家族持有隔离的注册表」（`:43`）；`ensure_methods_implemented`（`:29`）在注册期校验方法齐全；params 必须是 dataclass（`:75`）。**这是 v1 扩展体系的宪法文件**。
- `src/llamafactory/v1/utils/types.py`（200 行）：TypedDict 全家——`Message`（`src/llamafactory/v1/utils/types.py:88`）、`SFTSample`（`:97`）、`DPOSample`（`:108`）、`ToolCall`（`:124`）、`ModelInput`（`:131`）、`BatchInput`（`:160`）、`BatchInfo`（`:189`）、`ModelOutput`（`:198` NamedTuple）＋`DatasetInfo`（`:64`）＋`AttentionFunction` StrEnum（`:58`）——v1 全链路的数据契约集中地。
- `src/llamafactory/v1/utils/logging.py`（123 行）：`_Logger`（`src/llamafactory/v1/utils/logging.py:31`）＋`get_logger`（`:84`）＋三个 rank0 方法（`:105`/`:110`/`:116`）——与 v0 `src/llamafactory/extras/logging.py` 的 monkey-patch 不同，v1 用子类 `_Logger` 而不改标准库。
- `src/llamafactory/v1/utils/env.py`（38 行）：`find_available_port`（`src/llamafactory/v1/utils/env.py:19`）、`is_env_enabled`（`:28`）、`use_ray`（`:33`）、`use_kt`（`:37`）。
- `src/llamafactory/v1/utils/packages.py`（69 行）：`_is_package_available`（`src/llamafactory/v1/utils/packages.py:37`）、`check_version`（`:53`）、`is_transformers_version_greater_than`（`:49`）。
- `src/llamafactory/v1/utils/helper.py`（108 行）：`set_seed`（`src/llamafactory/v1/utils/helper.py:45`）与 `enable_full_determinism`（`:29`）、processor/tokenizer 判别（`:58`/`:70`）、`compute_valid_tokens`（`:82`）、`model_uses_mrope`（`:99`）。
- `src/llamafactory/v1/utils/dtype.py`（91 行）：`DtypeRegistry`（`src/llamafactory/v1/utils/dtype.py:26`）＋`DtypeInterface`（`:32`）——dtype 策略注册。
- `src/llamafactory/v1/utils/objects.py`（71 行）：`StatefulBuffer`（`src/llamafactory/v1/utils/objects.py:21`，默认容量十亿样本 `:24`）——训练侧的样本缓冲。
- `src/llamafactory/v1/utils/constants.py`（21 行）、`src/llamafactory/v1/utils/pytest.py`（35 行，`dist_env` `:20` 供测试伪造分布式环境）、`src/llamafactory/v1/utils/__init__.py` 0 字节。

**utils/callbacks/ 三文件（245 行）**：`src/llamafactory/v1/utils/callbacks/trainer_callback.py`（147 行）——`TrainerState`（`src/llamafactory/v1/utils/callbacks/trainer_callback.py:26`）＋`TrainerCallback` 钩子基类（`:48`，无基类的普通类，按需覆写钩子）＋`CallbackHandler`（`:98`）；`src/llamafactory/v1/utils/callbacks/logging_callback.py`（74 行）——`LoggingCallback`（`src/llamafactory/v1/utils/callbacks/logging_callback.py:32`）在 `on_log`（`:39`）把指标写 stdout（rank0）并**追加 JSON 行到 `<output_dir>/trainer_log.jsonl`**（`src/llamafactory/v1/utils/callbacks/logging_callback.py:35-36` 的 docstring 明言「让训练史在崩溃后幸存」）；`callbacks/__init__.py`（24 行）导出。

## 3. 外部连接

- **上游**：三个 run_* 由 `src/llamafactory/v1/launcher.py:143-145`（train/sft）与 dpo/rm 分支调用；`run_chat` 被 `:123-126` 调用。它们是 v1 命令行到 core 三引擎的胶水。
- **下游**：trainers 消费 explain-08 的 `DataEngine`/`ModelEngine`/`BaseTrainer`/`DistributedInterface`；DPOTrainer 的损失族对应 v0 `src/llamafactory/train/dpo/trainer.py` 的同职能段（两代对照阅读的最佳标本）。
- **横向**：`BasePlugin`（`src/llamafactory/v1/utils/plugin.py:40`）被 explain-10 的 model_plugins 与 explain-11 的 data/trainer/sampler plugins 共同继承——v1 所有扩展的公共祖先；`types.py` 的 `BatchInput` 被 `src/llamafactory/v1/core/utils/collation.py:250` 产出、被 `SFTTrainer.compute_loss`（`src/llamafactory/v1/trainers/sft_trainer.py:43`）消费——契约两端都在本层可见。
- 与 v0 extras 的平行关系：`utils/logging.py` ↔ `src/llamafactory/extras/logging.py`、`utils/packages.py` ↔ `src/llamafactory/extras/packages.py`、`utils/env.py` ↔ `src/llamafactory/extras/misc.py` 的 env 段——同名不同实现，迁移时别 import 错代。

## 4. 数据流

v1 一次 DPO 的完整装配：`llamafactory-cli dpo cfg.yaml`（USE_V1=1）→ `launch()`（`src/llamafactory/v1/launcher.py:34`）→ `run_dpo`（`src/llamafactory/v1/trainers/dpo_trainer.py:430`）→ `get_args` 四元组 → `DistributedInterface` 建进程组 → `DataEngine` 加载 YAML 描述的数据（`_validate_dpo_dataset_format` `:68` 先验校验 chosen/rejected 列存在）→ `ModelEngine`＋`_init_ref_model`（`:146`）双模型 → `DPOTrainer.fit()`（继承 `src/llamafactory/v1/core/base_trainer.py:56`）循环内 `compute_loss`（`src/llamafactory/v1/trainers/dpo_trainer.py:355`）按 loss_type 选 sigmoid/odds-ratio/simpo（`:319`/`:336`/`:344`），参考 logits 经 `_compute_ref_logps`（`:294`）→ `LoggingCallback.on_log`（`src/llamafactory/v1/utils/callbacks/logging_callback.py:39`）逐行落 trainer_log.jsonl → `TrainingCheckpointCoordinator` 存档。

## 5. 设计决策

- **run_* 是薄装配**（sft_trainer.py 全文 79 行）：五步线性装配无分支——对比 v0 `src/llamafactory/train/sft/workflow.py`（160 行）还有 collator/回调等适配，v1 把这些下沉进 core/plugins，装配层做到最薄。
- **DPO 三损失同居一文件**（`src/llamafactory/v1/trainers/dpo_trainer.py:319-344`）：v0 的损失变体分散在 trainer_utils，v1 按训练器聚合——「一个训练器自带它的全部损失」更内聚。
- **logging 不碰标准库**：v1 `_Logger` 子类（`src/llamafactory/v1/utils/logging.py:31`）替代 v0 的 monkey-patch（`src/llamafactory/extras/logging.py` 文件尾）——重写代顺手修掉了全局污染。
- **trainer_log.jsonl 追加式**（`src/llamafactory/v1/utils/callbacks/logging_callback.py:35-36`）：JSON 行文件在崩溃后仍保留历史——与 `src/llamafactory/v1/core/utils/checkpoint.py:228` 的完成标记设计同一哲学：持久状态假设进程随时会死。
- **插件宪法独立成文件**（`src/llamafactory/v1/utils/plugin.py`，全文 109 行）：注册表隔离、params 强制 dataclass、方法完整性校验三条规则集中在一处——v1 的所有扩展都受同一约束。
- 勘误口径：`sync sampler` 名字里的 Sync 不是「同步推理引擎」而是**接口形态同步**——底层仍是 asyncio（`src/llamafactory/v1/samplers/cli_sampler.py:36-43` 的后台线程），只是给 CLI 暴露同步生成器。

## 6. 新人提示

- 想快速看懂 v1 装配，读 `src/llamafactory/v1/trainers/sft_trainer.py` 全文（79 行，五分钟）——它是 v1 的「hello world」，比任何文档都直白；`__main__` 示例（`:75-78`）可直接 `python -m` 跑。
- 写新插件（不管哪类）先读 `src/llamafactory/v1/utils/plugin.py:40` 的 BasePlugin——注册表怎么隔离、params 怎么转，违反任何一条都会在注册期被 `ensure_methods_implemented`（`:29`）拦下。
- DPO 调参先看 `compute_loss`（`src/llamafactory/v1/trainers/dpo_trainer.py:355`）的分派——loss_type/参考模型冻结策略/长度归一都在这一屏内能定位。
- 排查 v1 日志问题注意双体系：v0 的 `LLAMAFACTORY_VERBOSITY` 环境变量与 v1 的 `_get_default_logging_level`（`src/llamafactory/v1/utils/logging.py:44`）是两套开关，混设会出现「日志时有时无」。
- 数据契约变动（改 ModelInput/BatchInput 字段）从 `src/llamafactory/v1/utils/types.py:131`/`:160` 开始改——TypedDict 是全链路的类型锚点，IDE 能顺藤摸到所有消费方。
