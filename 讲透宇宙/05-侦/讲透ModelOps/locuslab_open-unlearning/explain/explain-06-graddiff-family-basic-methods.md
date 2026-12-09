# explain-06 · GradDiff 家族：五个基础方法的损失组装

## 1 角色定位

本篇覆盖图谱层 9（遗忘方法实现）与层 10（Trainer 配置组）的「主干道」：`src/trainer/unlearn/grad_diff.py` 的 GradDiff 是最多方法的父类（直接或间接服务 NPO / SimNPO / DPO / RMU / UNDIAL / SatImp / WGA / PDU / AdaPop / PALU 十余个子类），而 NPO / DPO / SimNPO / UNDIAL 四个最常用方法各自只有 30 行上下——全部复杂度都压在「两个共享损失的加权和」这个模式里。配置侧五份 yaml（`configs/trainer/GradDiff.yaml` 等）演示了 defaults 镜像继承的标准写法与一个反例（UNDIAL）。读完本篇你会发现「加一个遗忘方法」在这个仓库里的真实成本是：一个 30 行的类 + 一份 10 行的 yaml，公式本体早在 `src/trainer/utils.py` 里等着。

## 2 内部结构

**`src/trainer/unlearn/grad_diff.py`（64 行）**——全家族的模板：
- `GradDiff :6` 继承 UnlearnTrainer（`:3` import）；`__init__ :7-14` 三参数 `gamma=1.0, alpha=1.0, retain_loss_type="NLL"`（`:7`），`:9-11` 存权重，`:12` ref_model 初始 None，`:13-14` retain_loss_type 为 KL 时立刻 deepcopy 一份参考模型。
- `_prepare_ref_model :16-23`：`:17` deepcopy + 上 accelerator 设备、`:18` eval 冻结、`:19-20` deepspeed 场景走 `src/trainer/unlearn/base.py:29` 的 `_prepare_deepspeed`、`:22` 否则 `accelerator.prepare_model(evaluation_mode=True)`——参考模型的两种分布式形态在这三分支里定案。
- `compute_retain_loss :25-39`：`:28-29` NLL 直接取 `retain_outputs.loss`（transformers 内建的 shift-labels 交叉熵）；`:30-34` KL 走 `compute_kl_divergence`（`src/trainer/utils.py:17`）；`:35-38` 其它值抛 NotImplementedError。
- `compute_loss :41-64`：`:44-49` 拆 forget 包（只留 input_ids/attention_mask/labels 三键—— popularity 等自定义键在这层剥掉）；`:51-52` forget 前向后**取负号**（梯度上升的一行实现——「遗忘 = 最大化 forget 损失」的 GradAscent 语义）；`:54-59` retain 拆包；`:60` 调 compute_retain_loss；`:62` `gamma * forget_loss + alpha * retain_loss` 合成；`:64` return_outputs 时带 outputs 返回。子类覆写的 compute_loss 末行统一是这个形状。

**`src/trainer/unlearn/npo.py`（34 行）**：`NPO :5` 继承 GradDiff，唯一参数 beta=1.0（`:6`）；`:9-10` ref_model 为 None 时补建（GradDiff 只在 KL 模式建 ref，NPO 无论 retain 类型都要 ref 当「遗忘前锚」）；`compute_loss :12-34`——`:17-23` 调 `compute_dpo_loss`（`src/trainer/utils.py:47`），win_inputs=None / lose_inputs=forget_inputs 的不对称用法（没有正样本，纯负反馈的 DPO）；`:33` 合成总损失。直觉：把「遗忘前的自己」当偏好锚，当前模型的 forget 概率压到锚以下。

**`src/trainer/unlearn/dpo.py`（35 行）**：`DPO :5` 同为 GradDiff 子类（`:6-10` 构造与 NPO 完全同构）；关键差异在 `:15-16`——forget 包里再拆 `original` 与 `alternate` 两键，`:18-24` win 侧用 alternate（替代答案，来自 `src/data/qa.py:130` 的 QAwithAlternateDataset）、lose 侧是 forget 原答案，即「偏好优化式遗忘」；`:34` 同款合成。数据形状要求：只有 `TOFU_QA_forget_idk.yaml`（return_original: true）这类双答案数据集能喂它。

**`src/trainer/unlearn/simnpo.py`（33 行）**：`SimNPO :7` 参数 delta=0.0 与 beta=1.0（`:8`）；`compute_loss :13-32`——`:18-22` 五行核心：`:19` mask=labels!=-100、`:20` compute_batch_nll（`src/trainer/utils.py:34`）、`:21` NLL 除以 mask 和再减 delta、`:22` 过 `-F.logsigmoid(beta*x).mean()*2/beta`——**不需要参考模型**（比 NPO 省一份显存）；`:32` 合成。

**`src/trainer/unlearn/undial.py`（29 行）**：`UNDIAL :5` 参数 beta=1.0；`:9-10` 同样补建 ref；`compute_loss :12-29`——`:16-18` 调 `compute_undial_loss`（`src/trainer/utils.py:70`，自蒸馏 + 调整 logits 的联合损失）；`:28` 合成。

**配置侧五份**：
- `configs/trainer/GradDiff.yaml`（nl 8）——`:1-2` defaults 到 finetune、`:4` handler: GradDiff、`:5` method_args 段起、`:6-8` 三参数（gamma 1.0 / alpha 1.0 / retain_loss_type NLL）——全家族最小的一份配置，也是「一个方法在配置面的全部存在」的度量衡。
- `configs/trainer/NPO.yaml`——`:1-2` defaults 到 GradDiff（**镜像类继承**：NPO 类继承 GradDiff，yaml 也继承 GradDiff.yaml）、`:6` beta 0.1、`:7-9` 其余三参数显式重抄一遍。
- `configs/trainer/DPO.yaml`——`:1-2` 同镜像、`:6` beta 0.1，五参数与 NPO.yaml 逐字相同（除 handler `:4`）。
- `configs/trainer/SimNPO.yaml`——`:6` delta 0.0 带「即 OPTML 上游仓的 gamma」注释、`:7` beta 4.5、`:9` gamma 0.125 带「即上游 npo_coeff」注释（两个超参都链到 `github.com/OPTML-Group/Unlearn-Simple` 的 forget.yaml——跨仓超参出处的活文档）。
- `configs/trainer/UNDIAL.yaml`——**:1-2 defaults 直连 finetune 而非 GradDiff**（类继承是 GradDiff，yaml 却不镜像——反例，任务书提示「都 defaults GradDiff」被源码纠正）；`:4` handler 行的注释说类定义在 grad_diff.py 是**错的**（实际在 `undial.py:5`）；`:5-7` args 覆盖 learning_rate 1e-4 与 num_train_epochs 10；`:8-12` method_args（`:10` alpha 0.0、`:11` beta 10.0 注释「memorized tokens 的惩罚强度」）。

## 3 外部连接

- 上游：`src/trainer/__init__.py:105` GradDiff、`:106` NPO、`:107` DPO、`:108` SimNPO、`:110` UNDIAL 五处注册；`configs/trainer/finetune.yaml` 提供公共 TrainingArguments。
- 共享损失：`compute_dpo_loss :47`、`compute_batch_nll :34`、`compute_kl_divergence :17`、`compute_undial_loss :70` 全在 `src/trainer/utils.py`——五个方法是同一组积木的不同搭法。
- 数据侧：DPO 依赖 `QAwithAlternateDataset`（`src/data/qa.py:130`），所以 `scripts/tofu_unlearn.sh:16` 把 `"DPO unlearn/tofu/idk.yaml"` 配成对（idk 实验的 forget 数据集换 `TOFU_QA_forget_idk.yaml` 提供替代答案）；SimNPO 不需要 ref_model，是显存紧张时的首选。
- 消费方：BalDRO 六子类与 PALU 经 GradDiff 间接依赖；`configs/trainer/PALU.yaml:1` 的 `/trainer/GradDiff@_here_`、`configs/trainer/BalDRO/DrNPO.yaml` 的 `/trainer/NPO@_here_` 都以本篇五份为挂载点（`@_here_` 是 Hydra「替换当前节点」方言）。
- `compute_retain_loss :25` 被 explain-07/08 的全部进阶子类复用——retain 侧代码全家族只写了一遍。

## 4 数据流

每步训练：DataLoader 出 `{"forget":..., "retain":...}` 两包（`src/data/unlearn.py:34-45` 配对产出）→ 子类 compute_loss 拆包（GradDiff 的 `:44-49` 模板；DPO 再多拆一层 original/alternate `:15-16`）→ forget 侧按方法算 forget_loss（NPO/UNDIAL 要 ref_model 的 no_grad 前向——`grad_diff.py:17` 的 deepcopy 保持遗忘前状态；SimNPO 只要当前模型 NLL；GradDiff 取负 `:52`）→ retain 侧统一走 `compute_retain_loss :25-39`（NLL 或 KL 二选一）→ `gamma*forget + alpha*retain` 反传（`:62`）。ref_model 的生命周期：构造期 deepcopy（`:16-23`）→ 训练全程 eval 冻结（`:18`）→ deepspeed 场景由 `_prepare_deepspeed`（`src/trainer/unlearn/base.py:29-65`）额外包装（ZeRO-3 下 ref 也分片，`:59-62` 的 stage 归 0 特判）。

## 5 设计决策

(a) **「损失组合器」模式**：方法类不写公式主体，公式在 utils.py，类只声明权重与调用——新方法 = 新组合；30 行类文件是这个模式的直接产物。(b) **gamma/alpha 全局保留系数**：所有子类继承同一对权重（`grad_diff.py:7`），跨方法比较时「保留压力」有统一旋钮。(c) **retain_loss_type 二选一**（NLL/KL，`:25-39`）：KL 更稳但要 ref_model（显存翻倍），默认 NLL——默认路径即省显存路径。(d) **defaults 镜像继承的破例**：UNDIAL.yaml `:1-2` 直连 finetune——因为 UNDIAL 要覆盖 learning_rate（`:5-7`），经 GradDiff 中转会多一层间接；这说明「镜像」是便利不是律法（也是任务书表述被纠正处）。(e) **SimNPO 的 delta/gamma 注释链**（`configs/trainer/SimNPO.yaml:6/:9`）：把超参的论文/上游出处直接写在 yaml 注释里，方便复现对表——本仓配置注释的最佳实践。(f) **DPO 的正样本策略**：用替代答案当 win（`dpo.py:21`），与 idk 数据配合——纯负反馈（GradAscent/NPO 无 win）容易塌，正反馈稳住输出分布。(g) **拆包剥自定义键**（`grad_diff.py:45-49`）：forget 包只留三键再进模型——popularity 等键留给进阶子类在拆包前自取，基类保证模型 forward 永远干净。(h) **五个方法的 forget_loss 对照表**（读代码时的速查）：GradDiff＝负 NLL（`:52` 一行）；NPO＝对 ref 锚的 logsigmoid 压低（`npo.py:17-23`）；DPO＝alternate 赢原答案输的偏好对（`dpo.py:18-24`）；SimNPO＝带 delta 平移的 logsigmoid（`simnpo.py:18-22`，免 ref）；UNDIAL＝自蒸馏+logits 调整联合（`undial.py:16-18`）。五个公式的共同点是全部吃「逐序列标量」再由 `:62` 的合成行统一加权——没有任何方法动 batch 结构或训练循环。(i) **ref_model 的按需构造策略**：GradDiff 只在 KL 模式建（`:13-14`）、NPO/UNDIAL 在 `__init__` 无条件补建（`npo.py:9-10`）——同一份基类把「要不要参考模型」留给子类决定，显存账各方法自理。

## 6 新人提示

- 跑通第一个实验建议顺序：GradDiff（最简，无 ref）→ SimNPO（无 ref、效果强）→ NPO（引 ref）→ DPO（要 idk 数据）。
- 显存不够先试：retain_loss_type 保持 NLL（`configs/trainer/GradDiff.yaml:8`）+ SimNPO——两者都不引 ref_model。
- `configs/trainer/UNDIAL.yaml:4` 的注释说类定义在 grad_diff.py 是**错的**，实际在 `undial.py:5`；看代码别按注释找。
- UNDIAL 的 alpha 默认 0（`:10`）——原论文不用 retain 集（`community/methods/UNDIAL/README.md:10` 有说明），想保能力要手动调。
- beta 的量级因方法而异：NPO 0.1（`configs/trainer/NPO.yaml:6`）、SimNPO 4.5（`SimNPO.yaml:7`）、UNDIAL 10.0（`UNDIAL.yaml:11`）——跨方法迁移超参时别照抄。
- 改 forget/retain 权重优先动 gamma/alpha（method_args），不要动 learning_rate 补偿。
- 写新方法时的照抄模板是 `simnpo.py`（最短且无 ref 依赖）：拆包 → 自定义 forget_loss → `:30` 复用 compute_retain_loss → `:32` 合成，四段 30 行内。
- GradDiff 的 `:52` 取负就是梯度上升——想理解 GradAscent 与 GradDiff 的区别，只需看 `src/trainer/unlearn/grad_ascent.py` 少了 retain 项这件事。
- 挑方法的显存/数据矩阵：SimNPO 最省（无 ref、普通数据）；GradDiff 次之；NPO/UNDIAL 各多一份冻结模型；DPO 额外要 idk 数据集（`scripts/tofu_unlearn.sh:16` 的配对就是提醒）——按资源预算从左往右选。
- 调参顺序建议：先动 beta（方法自己的旋钮）再动 gamma/alpha（家族共享的保留压力），最后才是 learning_rate——UNDIAL.yaml `:5-7` 覆盖 lr 到 1e-4 说明个别方法确实要动第三层，但那是例外不是起点。
- 复现论文超参时认准 yaml 注释里的上游链接（`configs/trainer/SimNPO.yaml:6/:9` 是范本），本仓默认值与论文值有出入的地方注释里都会说。
- 读这五个类的正确顺序是先 `grad_diff.py` 的 `compute_loss :41-64` 再逐个看子类的差异段——子类里所有「新东西」只出现在 forget_loss 的计算处，拆包与合成行都是继承来的样板；带着这个预期读，30 行的类文件实际只有 5-8 行需要细看。
- DPO 换数据不换方法：想要别的替代答案风格（非 idk），只要数据集 yaml 带 return_original: true 且提供 alternate 答案列（`src/data/qa.py:130` 的 QAwithAlternateDataset 契约），trainer 一行不改。
