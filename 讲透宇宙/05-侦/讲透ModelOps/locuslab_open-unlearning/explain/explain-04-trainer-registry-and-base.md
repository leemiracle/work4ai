# explain-04 · Trainer 注册表与两层基类：方法层的地基

## 1 角色定位

本篇五个文件（图谱层 8 Trainer 注册与基类）是全部遗忘方法的地基：`src/trainer/__init__.py` 负责「yaml 字符串 → Python 类」的解析与注入；`src/trainer/base.py` 的 `FinetuneTrainer` 提供评测钩子；`src/trainer/unlearn/base.py` 的 `UnlearnTrainer` 处理 deepspeed 与预测步；`src/trainer/utils.py` 收纳九个共享损失函数；`configs/trainer/finetune.yaml` 是全部 trainer yaml 的公共祖先。理解这一层后，任何新方法都只是「继承 + 覆写 compute_loss + 写一份 yaml」三步——17 个目录里的方法文件没有一个越出这个模式。这一层也是全仓「五张名字字符串注册表」中最大的一张（24 次注册），它与 transformers Trainer 的关系是「薄继承、重组合」：训练循环完全复用，只撬开 compute_loss/prediction_step/evaluate 三个接缝。

## 2 内部结构

**`src/trainer/__init__.py`（125 行）** 四段：
- import 段 `:6-30`：`:6` FinetuneTrainer、`:7-14` BalDRO 六类（DrNPO/DrSatImp/DrSimNPO/GroupNPO/GroupSatImp/GroupSimNPO）、`:15-30` 其余 16 个方法类逐个 import——import 顺序即注册段的书写顺序。
- 注册设施 `:37-41`：`TRAINER_REGISTRY :37` 空字典 + `_register_trainer :40-41`（类名作 key、类作 value）。
- `load_trainer_args :44-58`：`:46` pop 出 warmup_epochs、`:47-55` 换算成 warmup_steps（epochs × dataset_len // batch_size × grad_accum × num_devices，`:50` 用 `torch.cuda.device_count()` 取卡数）、`:57` 剩余 kwargs 灌进 transformers 的 TrainingArguments。
- `load_trainer :61-96` 主函数：`:71` 取 trainer.args、`:72` 取 method_args（get 带缺省 {}，所以纯微调不需要 method_args）、`:73` 先合成 TrainingArguments、`:74-77` 取 handler 字符串并断言非空、`:78-81` 查表（查不到抛 NotImplementedError 带方法名——拼错 handler 时唯一诊断线索）、`:82-92` 统一构造（model/train_dataset/eval_dataset/processing_class/data_collator/args/evaluators/template_args 八个位置参数 + `:91` `**method_args` 展开）、`:93-95` logger.info 打印 handler 名与 output_dir、`:96` 返回 (trainer, trainer_args) 二元组。
- 注册段 `:99-125`：`:100` transformers 原生 `Trainer`、`:101` `FinetuneTrainer`、`:104-125` 连续 22 个 unlearn 类（`:104` GradAscent、`:105` GradDiff、`:106` NPO、`:107` DPO、`:108` SimNPO、`:109` RMU、`:110` UNDIAL、`:111` CEU、`:112` SatImp、`:113` WGA、`:114` PDU、`:115` AdaPop、`:116` T3、`:117` PALU、`:118` KFORGE、`:119-124` BalDRO 六子类、`:125` RepSelect）——合计 24 次注册，全部在 import 副作用里完成。

**`src/trainer/base.py`（nl 61 行，末行无换行 wc 60）**：`:1` 头注释声明改自 transformers v4.45.1 的 trainer.py；`:13-14` 注释解释 `_EVAL_PLACEHOLDER :15` 的用途——配自定义 evaluator 而无 eval_dataset 时塞假值防 Trainer 报错；`FinetuneTrainer :18` 继承 transformers Trainer；`:19-24` 构造函数收 evaluators/template_args 两新参并做 placeholder 替换（`:22-23`）；`evaluate :26-60`——`:34` 只在本地主进程跑自定义 evaluator、`:35-39` 多进程时打警告返回空（自定义 evaluator 与分布式不兼容的显式声明）、`:41-44` 结果落盘到 checkpoint-N/evals 目录、`:46-53` 循环 evaluators 注入 output_dir/template_args/model/tokenizer 四件、`:54` self.log 把指标写进训练日志、`:57-58` placeholder 短路返回空、`:60` 有真 eval_dataset 时兜底父类 evaluate。普通微调不需要它，但它让「训练中周期评测遗忘指标」成为一行配置。

**`src/trainer/unlearn/base.py`（179 行）**：`UnlearnTrainer :27` 继承 FinetuneTrainer；`:28` 注释声明改编自 HF DPO Trainer；`_prepare_deepspeed :29-65`——`:31-32` 取 deepspeed 插件配置的深拷贝、`:36-40` 探测模型 hidden_size、`:41-57` ZeRO-3 下调三个 bucket 参数（`:45-46` 注释预先解释 DeepSpeed 的 trace cache 消息不是错误）、`:59-62` **非 ZeRO-3 时把参考模型 stage 归 0**（assume 显存装得下）、`:63-65` deepspeed.initialize 后 eval 模式返回——ref_model（参考模型）也包进 deepspeed 引擎，双卡 ZeRO-3 下 forget/retain/ref 三模型共存的兜底；`prediction_step :67-179` 全量覆写——`:141` 注释「overridden compute_loss 不适用于 eval_dataset」（`:142-144` 是被注释掉的自调用版本，留着当反例教材）、`:145-150` 显式调 `super().compute_loss`：子类覆写的 compute_loss 都假设输入是 forget/retain 两包 dict，而 eval 时 DataLoader 出的是普通单包，必须绕回父类语义；`:151` loss detach 取均值、`:153-160` 从 outputs 里剥 logits、`:172-173` prediction_loss_only 早退、`:175-179` nested_detach 后返回三元组。

**`src/trainer/utils.py`（160 行）** 九个函数：`seed_everything :8`（默认 42）；`compute_kl_divergence :17`（retain 保真用 KL 的底座）；`compute_batch_nll :34`；`compute_dpo_loss :47`（DPO/NPO 共用，签名 win_inputs/lose_inputs/beta）；`compute_undial_loss :70`；`compute_wga_loss :102`；`popularity_to_beta :118`（流行度 → 逐例 β 映射，AdaPop/WGA 桥）；`compute_wga_loss_per_example_beta :126`；`compute_satimp_loss :144`。方法文件里的 compute_loss 几乎全是这组函数的加权和——`src/trainer/unlearn/npo.py` 的主逻辑就是调 `:47` 的 compute_dpo_loss。

**`configs/trainer/finetune.yaml`（24 行）**：`:1` handler: FinetuneTrainer；`:3-5` batch 8/16 + grad_accum 4；`:6` learning_rate 1e-5；`:7-8` bf16 训练与评测全开；`:10-11` output_dir/logging_dir 用 ${paths.output_dir} 插值；`:12` report_to tensorboard；`:15` `optim: paged_adamw_32bit`（bitsandbytes 分页优化器，`requirements.txt:10` 的依赖）；`:16-17` save_strategy no + save_only_model；`:19-20` do_train/do_eval 同 True；`:21` eval_on_start: true（训练前先评测一次，拿到遗忘前基线）；`:22` eval_strategy: epoch；`:23` num_train_epochs: 10；`:24` seed 0。所有方法 yaml 经 defaults 链最终都落到这份基线。

**方法 yaml 的最小样例**：`configs/trainer/GradDiff.yaml`（nl 8）——`:1-2` defaults 到 finetune（训练超参全从祖先继承）、`:4` handler: GradDiff（注册表查名）、`:5-8` method_args 三参数（gamma 1.0 / alpha 1.0 / retain_loss_type NLL）。这份 8 行文件就是「新方法配置面」的下限；BalDRO/PALU 只是往 defaults 换成 `@_here_` 包裹、往 method_args 多塞几个键（见 explain-08）。对照 `configs/trainer/finetune.yaml` 的 24 行可知配置体积几乎全部花在祖先上，方法自己只声明差异。

## 3 外部连接

- 唯一消费者是 `src/train.py:48-57` 的 load_trainer 调用；返回的 trainer_args 又被 `:59-62` 的 do_train 分支消费。
- evaluator 的装配另一半在 `src/evals/__init__.py:26-30` 的 get_evaluators：遍历 cfg.eval 逐名构造 dict，其返回值正是 `load_trainer :61` 在 `:82-92` 注入的 evaluators 参数——训练侧与评测侧在这个参数上闭环。
- 下游方法文件全部 import 自这里：`from trainer.unlearn.base import UnlearnTrainer`（如 `src/trainer/unlearn/grad_diff.py` 头部）或 `from trainer.base import FinetuneTrainer`。
- `load_trainer_args` 的 warmup 换算读取 trainer.args 组；method_args 的键因方法而异（GradDiff 的 gamma/alpha/retain_loss_type、BalDRO 的 beta_dv_forget 等），全部由各方法 yaml 声明。yaml 侧的镜像继承与类继承平行推进：`configs/trainer/NPO.yaml:1-2` defaults 到 GradDiff.yaml（正如 NPO 类继承 GradDiff），所以一份方法 yaml 的完整参数面＝自己的 method_args + 父链全部键——查超参要顺着 defaults 链读到 finetune 为止。
- 共享损失与合成公式的落点：`src/trainer/unlearn/grad_diff.py:62` 的 `gamma * forget_loss + alpha * retain_loss` 是全家族的合成终行，`:64` 返回 loss 结束 compute_loss——任何子类的覆写最终都要回到这个形状（NPO 换 forget 侧公式、SimNPO 去 ref、BalDRO 换聚合，合成行不变）。
- `FinetuneTrainer.evaluate`（`src/trainer/base.py:26-60`）连到 `src/evals/` 的 Evaluator 体系（`src/evals/base.py:64` 的 evaluate 主流程），`:46` 的 evaluators 遍历正是 `src/train.py:39-46` get_evaluators 装出来的列表；训练入口与评测入口在这里共享同一个 evaluator dict（`src/train.py:39-46` 训练前装配、`src/eval.py:23-29` 独立评测时重新装配）。
- `_prepare_deepspeed`（`src/trainer/unlearn/base.py:29`）的配置来自 `configs/accelerate/default_config.yaml:3` 的 zero_stage3 json；`:23-24` 的条件 import 对应 `requirements.txt:15` 的 deepspeed==0.15.4。
- `prediction_step` 的回归护栏是未入图的 `tests/prediction_step_regression.py`。
- trainer yaml 的 `:21` eval_on_start 与 `:22` eval_strategy 使 FinetuneTrainer.evaluate 在每 epoch 首尾触发——训练侧与评测侧在这里咬合。

## 4 数据流

装配流：`load_trainer`（`src/trainer/__init__.py:61`）先 `load_trainer_args`（`:44-58`，warmup_epochs 换算在 `:52-55`）合成 TrainingArguments → `:78` 用 handler 名查表 → `:82-92` `cls(model=..., args=..., train_dataset=ForgetRetainDataset实例, data_collator=..., evaluators=..., **method_args)` 注入 → trainer.train() 走 transformers 循环，每步把 collator 产出的 `{"forget":..., "retain":...}` batch 交子类 compute_loss（GradDiff 的 `:41-64` 是标准拆包模板：`src/trainer/unlearn/grad_diff.py:44-49` 先剥掉自定义键，子类再调 `src/trainer/utils.py` 的共享损失）。评测流：eval_on_start（`configs/trainer/finetune.yaml:21`）与 eval_strategy=epoch 触发 `FinetuneTrainer.evaluate :26-60` → `UnlearnTrainer.prediction_step :67-179` 用父类 compute_loss（`:145-150`）走单包前向 → 指标经 `:41-44` 的目录规则落盘 checkpoint-N/evals/。多卡时 `:35-39` 的警告短路保证不产生错数据（宁缺毋错）。

## 5 设计决策

(a) **import 副作用注册**：注册表填充写在 `__init__.py` 尾部（`:99-125`），任何 `import trainer` 都触发全量注册——简单可靠，代价是注册顺序即文件书写顺序、无懒加载、新增方法必须回这里加一行。(b) **method_args 单通道注入**：所有方法超参只走 `trainer.method_args` 一个命名空间，`load_trainer :72/:91` 两行完成——避免每方法一套解析代码，代价是超参键拼错在 Trainer 构造器报 TypeError 而非配置期。(c) **warmup 换算放装配期**（`:46-55`）：论文习惯写 epochs、transformers 只认 steps，换算集中一处。(d) **prediction_step 全量覆写而非小补丁**：因为输入形状（两包 dict vs 单包）根本不同，覆写里 `:141-145` 回调父类 compute_loss 是唯一正确姿势——`:142-144` 保留的错误版本注释是给后来者的路标。(e) **eval_on_start 默认开**（`configs/trainer/finetune.yaml:21`）：遗忘实验的「第 0 步」数字（未遗忘基线）与训练后数字同样重要。(f) **placeholder 而非空数据集**（`src/trainer/base.py:15/:22-23`）：用哨兵字符串骗过 Trainer 的 eval_dataset=None 检查，比造空 Dataset 更轻。(g) **参考模型 deepspeed 特判**（`src/trainer/unlearn/base.py:59-62`）：ref 模型在非 ZeRO-3 时整卡常驻——承认「参考模型显存」是研究机的真实约束。

## 6 新人提示

- 加新方法最小闭环：`src/trainer/unlearn/my_method.py` 继承 GradDiff 或 UnlearnTrainer → `src/trainer/__init__.py:104-125` 区加一行 `_register_trainer(MyMethod)` → `configs/trainer/MyMethod.yaml` defaults 到 GradDiff 或 finetune → CLI `trainer=MyMethod`。
- 查「某方法有哪些超参」直接看它的 yaml 而非构造函数签名——yaml 才是可传面。
- compute_loss 报 KeyError 'forget'：你在 eval 路径上调到了覆写版——检查是否该走 `src/trainer/unlearn/base.py:145` 的父类分支语义。
- `configs/trainer/finetune.yaml:15` 的 paged_adamw_32bit 在无 bitsandbytes 环境会崩（依赖 `requirements.txt:10`）；Dockerfile 路线已覆盖。
- method_args 的默认值以构造函数签名为准（yaml 缺省时），两处可能不同步——以代码为准。
- 24 个注册名里有 22 个 unlearn 类 + Trainer + FinetuneTrainer；`README.md:87` 说 18 个方法，差额来自 BalDRO 家族六子类与 GradDiff 家族的拆分口径（详见 explain-06/07/08）。
- 多卡训练时训练中评测会被 `src/trainer/base.py:35-39` 跳过（只警告不报错）——发现指标缺失先查是不是分布式跑的；要评测就单卡或训完用 `src/eval.py`。
- `load_trainer` 返回二元组（`src/trainer/__init__.py:96`），`src/train.py` 那侧解包成 trainer + trainer_args 两变量——写自己的装配代码时别只接一个。
