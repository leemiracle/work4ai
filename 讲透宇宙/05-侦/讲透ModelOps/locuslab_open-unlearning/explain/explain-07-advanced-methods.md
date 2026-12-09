# explain-07 · 九个进阶方法：从加权梯度到单步编辑

## 1 角色定位

本篇覆盖图谱层 9/10 中 GradDiff 家族之外的全部「进阶档」：三个加权/重标定方法（WGA / SatImp / AdaPop）、两个约束优化方法（PDU / CEU）、一个表示空间方法（RMU）、两个**单步更新**方法（RepSelect / KFORGE）、以及最原始的 GradAscent。它们展示了同一框架内的三种范式跃迁：改损失权重（WGA 系）、改优化问题（PDU/CEU）、干脆取消训练循环（RepSelect/KFORGE）。文件行数的分布本身就是信息量——wga.py 38 行、satimp.py 39 行、grad_ascent.py 16 行的「薄方法」与 kforge.py 581 行、repselect.py 175 行、rmu.py 175 行的「厚方法」相差一个数量级，厚薄之差正是「调损失权重」与「自管训练过程」的距离。

## 2 内部结构

**GradAscent**（`src/trainer/unlearn/grad_ascent.py:4` 直连 UnlearnTrainer，16 行全文最薄）：`:8-13` 拆 forget 包、`:14-15` 前向后取负——梯度上升的全部实现，无 retain 项。`configs/trainer/GradAscent.yaml` 全文 4 行零 method_args。最老的基线，容易把模型训崩，用作对照组。

**WGA**（`src/trainer/unlearn/wga.py:5` 继承 GradDiff，38 行）：加权梯度上升——`:11-12` 补建 ref_model、`:23-25` forget 损失调 `compute_wga_loss`（`src/trainer/utils.py:102`，按模型自身概率加权）、`:33` retain 走基类、`:35-37` 合成（行尾注释重申默认 gamma=alpha=1.0）。`configs/trainer/WGA.yaml:2` defaults GradDiff、`:11-14` 四参数（beta 1.0）。社区脚本 `community/methods/WGA/run.sh:27-28` 的网格四参数与此对应。

**SatImp**（`src/trainer/unlearn/satimp.py:5` 继承 GradDiff，39 行）：满意度重要性重加权——`:7-8` 签名双 beta 且带原注释「attention, satimp requires two beta!!!!」（作者自己怕人搞混）、`:14-15` 补建 ref、`:26-28` 调 `compute_satimp_loss`（`src/trainer/utils.py:144`，beta1/beta2 分管难易样本）。`configs/trainer/SatImp.yaml:2` defaults GradDiff、`:11-12` beta1 4.0 / beta2 0.1、`:13` alpha 0.1。README 口径（beta1=5.0 beta2=1.0，`community/methods/SatImp/README.md:7`）与 yaml 默认不同——README 是论文值、yaml 是仓内默认。

**AdaPop**（`src/trainer/unlearn/adapop.py:12`，160 行）：流行度自适应——每条事实按 popularity 换算逐例 β（`src/trainer/utils.py:118` popularity_to_beta），并对 retain 权重做对偶上升（`:130-151` update_retain_weight）；`:154-159` AdaPopCallback 挂进 TrainerCallback。`configs/trainer/AdaPop.yaml:2` **defaults 直连 finetune**（类却继承 GradDiff——yaml 不镜像类继承的又一例）；`:11-15` 流行度参数组（use_popularity false 时全部用 `:12` default_popularity 100.0、`:13` beta_a 58.7 与 `:14` beta_b 0.796 构成 β_i = clip(beta_a · pop^(−beta_b), 0.05, 2.0) 的幂律映射）、`:18-23` 对偶参数组（alpha0 / eps / dual_lr / lambda_max / retain_ema_decay）、`:15` beta_const 逃生口。

**PDU**（`src/trainer/unlearn/pdu.py:7`，150 行）：原-对偶约束优化——forget 侧用 logit-margin 摊平损失（`:123`，max logits 与均方 logits² 之差驱动分布到均匀），retain 侧是硬约束，对偶变量经 `:140-150` DualOptimizationCallback 按 step 或 epoch 更新。`configs/trainer/PDU.yaml:2` defaults GradDiff、`:6` `retain_loss_eps: ???`（**必填占位**，约束容差必须由 CLI 传）、`:8-10` dual_step_size / dual_update_upon / dual_warmup_epochs。

**CEU**（`src/trainer/unlearn/ceu.py:84` 直连 UnlearnTrainer，98 行单类）：交叉熵遗忘——`:7` cross_entropy_unlearning_loss、`:64` ignore_first_n_answer_tokens 跳过答案前 n 个 token（缓解「答案开头都是 The/Yes 的通用 token」噪声）、`:69` 注释引 arXiv 2503.01224。`configs/trainer/CEU.yaml` 只有 `:6` 一个 method_args（ignore_first_n_answer_tokens: 1）。

**RMU**（`src/trainer/unlearn/rmu.py:9` 继承 GradDiff，175 行）：表示干扰——`:1` docstring 声明借自 centerforaisafety/wmdp 仓的 unlearn.py；`:12-14` 默认参数三件套（module_regex `model\.layers\.7`、trainable_params_regex 列表默认只动 5/6/7 层 down_proj、steering_coeff 20）；`:28-29` 补建 ref；`:38-39` 分别取主/参考模型的 matching module；`:43-48` create_optimizer 的冻结三步（全冻结 → regex 解冻 → 优化器建好后再全冻结）；`:83` forward_with_cache 用 hook 抓中间层；`:119-137` retain 侧用 EMBED_DIFF（hidden 对齐而非 NLL）。`configs/trainer/RMU.yaml:2` defaults GradDiff、`:9` retain_loss_type: EMBED_DIFF、`:11` module_regex（只扰第 7 层）、`:12-13` trainable_params_regex 列表项 `- .*`（更新全部参数——**这是 method_args 的列表项，不是 defaults 第二项**，任务书表述有误见回执）。

**RepSelect**（`src/trainer/unlearn/repselect.py:66` 直连 UnlearnTrainer，175 行）：**单步更新**——`:1-12` docstring 写明算法：forget 梯度中与 retain 梯度共享的分量沿 top 奇异向量按 S² 压缩（collapse），再一次性从 MLP 权重减去；`:50-63` `_collapse` 纯函数；`:146-175` 覆写 train()（无优化器、无 epoch 循环）；`:160` torch.svd_lowrank；`:27-47` MoE 支持按专家逐个 collapse；`:126-144` 可选 LoRA elicitation（peft）；`:90-94` 多进程显式 raise NotImplementedError。`configs/trainer/RepSelect.yaml:2` defaults finetune、`:6-8` 三参数（strength 2.5 是唯一步长；n_pcs 512；lora_learning_rate null 关闭 elicitation）。`community/methods/RepSelect/README.md:24` 明说本实现是优于论文主结果的推荐变体（SVD 在 retain 侧、除 S²、elicit 默认关）。

**KFORGE**（`src/trainer/unlearn/kforge.py:25` 直连 UnlearnTrainer，581 行全仓最长方法文件）：一次性 Kronecker-Fisher 编辑——`:102` 覆写 train()、`:267` `_calibrate` 估计 K-FAC 式 A/B 因子、`:366` `_apply_kforge_edit` 折入负向编辑、`:456` legacy_v1 与 `:480` wiener_v2 两种编辑变体。`configs/trainer/KFORGE.yaml:5-10` args 钉死单步形态（max_steps 1、save/eval 全 no）；`:11-31` 二十一个 method_args（target_modules_regex `.*mlp\.down_proj$`、rank 8、`:29` edit_variant: wiener_v2、`:30` lambda_tradeoff 0.01 等）。`community/methods/KFORGE/run.sh:15-26` 的 stage1（单步编辑）+ `:31-35` stage2（下游 NPO）两段式用法与之配套；`community/methods/KFORGE/README.md:13` 记录「初始化式用法减 22.3% Forget Prob」的论文结论。

## 3 外部连接

- 全部经 `src/trainer/__init__.py:104-125` 注册（GradAscent `:104`、RMU `:109`、CEU `:111`、SatImp `:112`、WGA `:113`、PDU `:114`、AdaPop `:115`、KFORGE `:118`、RepSelect `:125`）；共享损失函数都在 `src/trainer/utils.py`（`compute_wga_loss :102`、`popularity_to_beta :118`、`compute_satimp_loss :144`）。
- AdaPop 的流行度数据从 `src/data/qa.py:42-52` 的 popularity_key 校验进来（DUET 的 pop_sum）；标注工具在 `community/methods/AdaPop/wikidata_popularity.py:4`；collator 侧的转换在 `src/data/collators.py:56-59`。
- RepSelect 依赖 peft==0.18.1（`requirements.txt:18`，`:17` 注释写明用途）；KFORGE 的论文复现脚本 `community/methods/KFORGE/run.sh:17-26` 直接传 `trainer.method_args.*` 覆盖。
- RMU 是 WMDP 基准的默认方法（`configs/experiment/unlearn/wmdp/default.yaml`）；其 corpus 来自 `configs/data/datasets/WMDP_forget.yaml:6` 的本地 jsonl。
- PDU/AdaPop 各带一个 TrainerCallback（`pdu.py:140-150` / `adapop.py:154-159`），挂载点在 transformers Trainer 的 callback 列表——方法侧与训练循环的第二个接缝（第一个是 compute_loss）。

## 4 数据流

WGA 系（WGA/SatImp/AdaPop）：collator 附 popularity 张量（`src/data/collators.py:56-59`）→ compute_loss 里逐 token/逐例加权 → gamma/alpha 合成（`wga.py:35-37`）。PDU：forget 前向出 logits → margin 摊平损失 + retain NLL → callback 按对偶变量调 alpha。CEU：跳过答案首 token 后算加权 CE。RMU：hook 抓 module_regex 层 hidden（`:83`）→ 放大后与目标 MSE → retain 侧 hidden 对齐（EMBED_DIFF）。RepSelect：retain 全集一遍梯度 → 每 MLP 权重 SVD（`:160`）→ forget 全集一遍梯度 → 双侧 collapse（`:166-170`）→ 权重一次性更新，global_step 置 1（`:174`）。KFORGE：calibration batch 估因子（`:267`）→ 闭式 Wiener 滤波（`:480` 变体）→ 折入权重，同样一步完成。三条数据流的分岔点都在 compute_loss 或 train() 的覆写处——基类提供的地板（拆包、retain loss、评测钩子）九个方法无一重造。

## 5 设计决策

(a) **单步更新的两套实现路径**：RepSelect 手写 DataLoader 循环（`:99-109` `_batches`，因 ForgetRetainDataset 的配对采样不适合「全量 retain」语义）；KFORGE 借 max_steps=1 的 transformers 循环（`configs/trainer/KFORGE.yaml:7`）——前者彻底、后者省代码，但都要绕开「配对采样」这个为梯度法设计的机制。(b) **PDU 的 retain_loss_eps 占位 ???**（`PDU.yaml:6`）：约束容差强依赖数据集，强迫用户显式选择。(c) **RMU 的两套冻结选项**（`RMU.yaml:12-13` 注释）：全参 vs 只动 down_proj，两条注释各带上游 commit 锚链。(d) **AdaPop 的 beta_const 逃生口**（`AdaPop.yaml:15`）：置常数即退化为 plain WGA——消融实验一键完成。(e) **CEU 的 ignore_first_n**（`ceu.py:64`）：答案首 token 多为填充词，跳过显著降噪；这也是它唯一超参的原因。(f) **RepSelect 禁多进程**（`repselect.py:90-94` 显式 raise）：SVD 在单卡语义下才可复现——宁拒服务不出错数。(g) **SatImp 双 beta 的命名防线**（`satimp.py:8` 的四个感叹号注释）：作者预判了「只设一个 beta」的误用，把警告写进签名。

## 6 新人提示

- 跑 PDU 必须带 `trainer.method_args.retain_loss_eps=0.3` 之类 CLI 覆盖（`community/methods/PDU/run.sh:19` 有论文值），否则 Hydra 直接报 ??? 未解析。
- RepSelect 后看 `trainer.args.learning_rate` 无效是设计如此（`configs/trainer/RepSelect.yaml:6` 注释），调强度动 strength。
- KFORGE 两段式用法见 `community/methods/KFORGE/run.sh:4-8`：先 one-shot 编辑存 checkpoint，再从它起步跑 NPO/SimNPO。
- RMU 的 module_regex 换模型要重调（Llama-2 的 layer 7 不等于 Qwen 的，`rmu.py:12` 默认值按 Llama 层号写死）；WMDP 实验配置是现成参考。
- AdaPop 想用真流行度：`+data.forget.<DATASET>.args.popularity_key=pop_sum`（`community/methods/AdaPop/wikidata_popularity.py:22` 的用法）。
- 九份 yaml 的 defaults 分两阵营：到 GradDiff 的（PDU/RMU/SatImp/WGA——需要 gamma/alpha 继承）与到 finetune 的（AdaPop/CEU/GradAscent/KFORGE/RepSelect——要么自带全套参数要么不需要训练循环）；查一个方法的「继承口径」要同时看类定义行与 yaml defaults 行，两边可能不一致（AdaPop/UNDIAL 都是类继承 GradDiff、yaml 直连 finetune）。
- SatImp/WGA 的社区 run.sh 有 bash 数组坑（`community/methods/SatImp/run.sh:27-29`、`community/methods/WGA/run.sh:27-28`），照抄网格前先看 explain-12 的钉版。
