# explain-04 · Hydra 训练配置体系（图谱层 7，51 文件）

## 1. 角色定位

`verl/trainer/config/` 是全仓的配置中枢：51 个文件里 44 个 YAML＋3 个 Python（`config.py`/`algorithm.py`/`__init__.py`）＋4 个生成物。它与代码的耦合方式在本图谱里独树一帜——本层对代码几乎没有 imports（仅 6 条），真正的连接是 **65 条 configures 边**指向图谱层 9 的 `verl/workers/config/*.py` 数据类（actor.py 13 条、engine.py 12 条最多），另以 10 条边配置图谱层 6 采集器、5 条边配置图谱层 8 的 skip config；层内 16 条 documents 边互指。一句话定位：**训练后端组合的代数系统**——`model_engine` 一维选择训练引擎，`rollout.name` 一维选择推理引擎，两者的笛卡尔积全部由同一套 YAML 插值机制表达。

## 2. 内部结构

**主配置**：`ppo_trainer.yaml`（540 行）头部 `defaults:`（`verl/trainer/config/ppo_trainer.yaml:8`）列 14 条（13 组件＋`_self_` 收尾），第一条 `- model_engine: dp`（`verl/trainer/config/ppo_trainer.yaml:10`）选定引擎轴，随后 actor（`verl/trainer/config/ppo_trainer.yaml:14`）、ref（`verl/trainer/config/ppo_trainer.yaml:21`）、critic（`verl/trainer/config/ppo_trainer.yaml:30`）三组都写 `${model_engine}_xxx` 形式的间接引用——切 Megatron 训练只需换 `ppo_megatron_trainer.yaml` 里 `model_engine: megatron` 一个值。`_self_`（`verl/trainer/config/ppo_trainer.yaml:50`）放最后，保证主文件字段覆盖一切组件默认。顶层七个节：`actor_rollout_ref`（`verl/trainer/config/ppo_trainer.yaml:53`）、`critic`（`verl/trainer/config/ppo_trainer.yaml:90`）、`algorithm`（`verl/trainer/config/ppo_trainer.yaml:105`）、`trainer`（`verl/trainer/config/ppo_trainer.yaml:177`）、`global_profiler`（`verl/trainer/config/ppo_trainer.yaml:362`）、`skip`（`verl/trainer/config/ppo_trainer.yaml:499`）、`ray_kwargs`（`verl/trainer/config/ppo_trainer.yaml:520`）。

**引擎选择组**：`model_engine/{dp,megatron,torchtitan,veomni}.yaml` 各只有一两行（`megatron.yaml` 仅 1 行；如 `verl/trainer/config/model_engine/dp.yaml:2` 即 `model_engine: dp`）——它们是 Hydra options group，存在意义是让 `${model_engine}_actor/_ref/_critic` 插值能解析到 `actor/` 目录下的同名变体文件。

**角色基座与变体**：`actor/actor.yaml`（339 行）是跨引擎公共层，18 处 `oc.select` 反向插值（15 处生效：13 处吃 `global_profiler`、2 处吃 actor_rollout_ref 公共键）；`rollout/rollout.yaml`（557 行、顶层 60 键）首键 `name: ???`（`verl/trainer/config/rollout/rollout.yaml:5`）必填四选一（hf/vllm/sglang/trtllm），全文件 31 处 `oc.select` 反向承接 trainer/data/actor 三方的值——**rollout 配置大量字段不是自己定义的，而是从训练侧借来的**。`critic/critic.yaml`（252 行）21 处、`ref/ref.yaml`（168 行）17 处同款机制。

**ref 的特殊性**：四个引擎变体的 `_target_` 全部指向 **actor 的配置类**——`dp_ref.yaml` 的 `_target_: verl.workers.config.FSDPActorConfig`（`verl/trainer/config/ref/dp_ref.yaml:14`）、`megatron_ref.yaml` 的 `McoreActorConfig`（`verl/trainer/config/ref/megatron_ref.yaml:11`），再以 `forward_only: True`（`verl/trainer/config/ref/dp_ref.yaml:20`）锁死前向——**没有独立的 RefConfig，ref 就是「不许更新的 actor」**。

**Python 消费入口**：`config.py`（59 行）两个 dataclass——`ProfileConfig`（`verl/trainer/config/config.py:25`，profiling 的秩集合/起止步）与 `HybridRolloutSwitchConfig`（`verl/trainer/config/config.py:44`，把空闲训练卡借给 rollout 的开关族，`__post_init__`（`verl/trainer/config/config.py:55`）校验阈值区间）；`algorithm.py`（117 行）三个 dataclass——`KLControlConfig`（`verl/trainer/config/algorithm.py:25`，fixed/adaptive 两型 KL 控制器）、`FilterGroupsConfig`（`verl/trainer/config/algorithm.py:44`，DAPO 与熵过滤）、主 `AlgoConfig`（`verl/trainer/config/algorithm.py:65`，十三字段），其 `rollout_correction` 字段（`verl/trainer/config/algorithm.py:111`）接 `RolloutCorrectionConfig`（`verl/workers/config/rollout_correction.py:24`，22 个预设工厂类方法加 `disabled`；该行注释举例的 `.tis()`/`.mis()` 两个名字在类里并不存在）；`__init__.py` 把两模块 `*` 再导出并拼 `__all__`。

**四份展平快照**：`_generated_ppo_{,megatron_,torchtitan_,veomni_}trainer.yaml` 由 `scripts/print_cfg.py --cfg job` 生成（`scripts/generate_trainer_config.sh` 挂 pre-commit），头部钉明 `Do not modify`（`verl/trainer/config/_generated_ppo_trainer.yaml:3`）与 `never used`（`verl/trainer/config/_generated_ppo_trainer.yaml:4`）；1058 行的展平结果（如 `verl/trainer/config/_generated_ppo_trainer.yaml:9` 的 `FSDPOptimizerConfig`）仅供人眼对照与 CI 零漂移校验。

## 3. 外部连接

- 向下 65 条 configures 边落到 `verl/workers/config/`（图谱层 9）：每个带 `_target_` 的 YAML 都是一次 `omega_conf_to_dataclass` 的实例化声明；`_target_: verl.workers.config.*` 是包再导出路径，真数据类文件在 `verl/workers/config/{actor,engine,optimizer,...}.py`。
- 引擎变体组 `engine/{automodel,fsdp,megatron,torchtitan,veomni}.yaml` 五条 configures 边全部指向 `verl/workers/config/engine.py`；defaults 消费方合计 13 处——`fsdp` 被 4 处引用（dp_actor/dp_critic/dp_ref＋`sft_trainer_engine.yaml`），megatron/torchtitan/veomni 各 3 处，`automodel` 零引用（与 `optim/automodel.yaml` 同为孤岛）。
- `profiler/profiler.yaml` 以 `_target_` 直指包入口再导出的 `verl.utils.profiler.ProfilerConfig` 配置图谱层 6 采集器（`npu_profile/npu_profile.yaml` 不带 `_target_`，不产生 configures 边）；`trainer:` 节（`verl/trainer/config/ppo_trainer.yaml:177`）里的 skip 块由 5 条边连到图谱层 8 的 skip config。
- `sft_trainer_engine.yaml`（90 行）是 SFT 线的独立小主配置，defaults（`verl/trainer/config/sft_trainer_engine.yaml:9`）只挂 model/engine(fsdp)/optim(fsdp)/profiler 四组件——SFT 不需要 ref/critic/algorithm。
- `legacy_reward_impl.yaml` 从首键 `custom_reward_function:`（`verl/trainer/config/legacy_reward_impl.yaml:1`）起 38 个 null 叶，纯向后兼容占位。

## 4. 数据流

启动时 Hydra 按 `main_ppo.py` 的 `@hydra.main(config_path="config", config_name="ppo_trainer")` 进入主配置 → 解析 defaults 树：先取 `model_engine` 组定轴 → 按 `${model_engine}_*` 展开三组角色变体 → 各组件基座先载入 → `_self_` 用主文件字段压轴覆盖 → OmegaConf 解析全部 `${...}` 插值（正向：trainer 节流向 actor；反向：`oc.select` 让 rollout/critic/ref 从训练侧借值，借不到用缺省）→ `print_cfg.py` 可把终态展平成 `_generated_*` 快照供校验。运行期 `omega_conf_to_dataclass` 按 `_target_` 把每个节转成冻结 dataclass 实例，`forward_only` 等字段由此进入 worker。

## 5. 设计决策

- **一轴定全局**：训练后端选择被压缩成 `model_engine` 单值，角色变体文件名＝`{engine}_{role}.yaml` 的命名约定＋插值＝零 Python 代码的多后端装配。代价：想看某引擎下 actor 最终长什么样，得顺着 defaults 树人肉追四层文件。
- **反向插值偏好 oc.select**：`oc.select` 与裸 `${}` 的区别是「取不到给缺省」——rollout 31 处全用它，让 rollout 组件在脱离训练器单测时仍可解析。
- **弃用键指向新家**：`dp_actor.yaml` 的 `ulysses_sequence_parallel_size: 1`（`verl/trainer/config/actor/dp_actor.yaml:34`）标 DEPRECATED，注释明指新家在 `engine/fsdp.yaml`（`verl/trainer/config/engine/fsdp.yaml:48`）——不是失效指引，迁移路径写在注释里。
- **生成物进版本库**：四份 1058 行级快照入库并由 pre-commit 跑 `generate_trainer_config.sh` 做 `git diff` 零漂移校验——配置回归在提交时就被抓住，而不是等 CI 挂了才发现。
- **optim 变体不齐整是有信息量的**：`optim/fsdp.yaml` 的 `override_optimizer_config` 缺省 `null` 而另三家是 `{}`；torchtitan 用的键名是 `name` 而非 `optimizer`；veomni 写小写 `adamw`——各引擎上游约定不同，verl 不强行统一，读配置时别假定五个 optim 文件同构。
- **快照声明「never used」却入库**：矛盾吗？不——它的消费者是 CI 与人，不是运行时。

## 6. 新人提示

1. 改任何训练行为前先跑一次 `print_cfg.py` 展平，对着 `_generated_*` 快照看你的改动落在终态哪一层——插值链条里「你以为改了」和「实际生效」经常差一层 `_self_` 优先级。
2. 找某个字段的真身：先在 `ppo_trainer.yaml` 顶层七节里搜，搜不到再进对应组件目录的基座 yaml，最后查引擎变体；`_generated_ppo_trainer.yaml` 是终态快照，反向定位最快。
3. rollout 配置缺值报错时，答案常在训练侧——`oc.select` 的路径第一段（trainer/data/actor_rollout_ref）告诉你值该从哪借。
4. ref 行为怪异先想起「ref 就是 actor」：`_target_` 同类、只多一个 `forward_only: True`（`verl/trainer/config/ref/dp_ref.yaml:20`）；想给 ref 加独有字段没有现成类挂靠。
5. 写新引擎支持时文件清单是固定的：`engine/<name>.yaml`＋`optim/<name>.yaml`＋`model_engine/<name>.yaml` 两行＋`{name}_actor/_critic/_ref` 三个变体＋一份 `_generated_<name>_trainer.yaml` 快照＋主配置变体。
6. 51 文件里四个 `_generated_*`（共 4,282 行：1,026–1,112）是死重——读代码时全部跳过，它们不参与运行时。
