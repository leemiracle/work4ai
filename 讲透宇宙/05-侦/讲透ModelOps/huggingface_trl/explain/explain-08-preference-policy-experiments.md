# explain-08 · 偏好优化与策略实验族（图谱层 12，25 文件）

## 1. 角色定位

`trl/experimental/` 第一梯队：偏好优化四家（a2po／cpo／orpo／tpo）、在线偏好一家（online_dpo）、GRPO 改造两家（gmpo／minillm）、跨分词器蒸馏一家（gold，2798 行、本层最大），外加 kto 弃用壳。25 文件共 10,081 行，九个子包里八个是 config＋trainer 对。继承分两种：直接继承 `_BaseTrainer` 五家（`trl/experimental/a2po/a2po_trainer.py:48`、`trl/experimental/cpo/cpo_trainer.py:82`、`trl/experimental/online_dpo/online_dpo_trainer.py:103`、`trl/experimental/orpo/orpo_trainer.py:94`、`trl/experimental/tpo/tpo_trainer.py:217`）；二代继承三家——`GOLDTrainer(SFTTrainer)`（`trl/experimental/gold/gold_trainer.py:770`）、`MiniLLMTrainer(GRPOTrainer)`（`trl/experimental/minillm/minillm_trainer.py:48`）、`GMPOTrainer(GRPOTrainer)`（`trl/experimental/gmpo/gmpo_trainer.py:22`）。共同问题是「偏好或策略信号怎么变成损失」。kto 只剩壳——`trl/experimental/kto/__init__.py:26-35` 与 `trl/experimental/kto/__init__.py:39-48` 两个子类只发 FutureWarning（v2.0.0 移除、已晋升 stable API）。

## 2. 内部结构

**a2po（Optimal Advantage Regression，2505.20686）**：两阶段。Stage 1 `_estimate_optimal_values`（`trl/experimental/a2po/a2po_trainer.py:214-278`）对 train＋eval 两数据集（`trl/experimental/a2po/a2po_trainer.py:221`）逐 prompt 从**参考模型**采 N 份 completion（`trl/experimental/a2po/a2po_trainer.py:241-242`），`V*(x) = beta1·(logsumexp(r/beta1) − log n)`（`trl/experimental/a2po/a2po_trainer.py:257-258`）；各 rank 只算自己的分片、`gather_object` 共享（`trl/experimental/a2po/a2po_trainer.py:265-268`）；默认 `filter_all_incorrect=True` 把参考采样全零分的 prompt 从训练集滤掉、eval 保留（`trl/experimental/a2po/a2po_trainer.py:270-277`）。Stage 2 `_prepare_inputs`（`trl/experimental/a2po/a2po_trainer.py:281-335`）每 prompt 从**当前策略**生成一份 completion（`trl/experimental/a2po/a2po_trainer.py:299-300`）；`compute_loss` 是一行 MSE：隐式奖励 `beta2·(policy_logps − ref_logps)` 回归 `rewards − V*`（`trl/experimental/a2po/a2po_trainer.py:344-347`）。关键 mask 细节：completion mask 到首个 EOS **含 EOS** 为 1——pad==eos 分词器下朴素 `!= pad_token_id` 会丢终止 EOS（`trl/experimental/a2po/a2po_trainer.py:311-319`）。默认 N=8、beta1=0.5、beta2=1e-3（`trl/experimental/a2po/a2po_config.py:133-140`、`trl/experimental/a2po/a2po_config.py:147-150`）。

**cpo／orpo 孪生对**：八个同名方法逐字相同（build_tokenized_answer／concatenated_inputs／generate_from_model／evaluation_loop／log／_shift_right 等，AST 比对实证）；差异集中在损失与两处 TPU 适配——ORPO 的 chosen NLL 无条件覆盖 prompt＋response 全序列（CPO 在 `cpo_alpha==0` 跳过）、ORPO 多 TorchXLA 全局填充块（`trl/experimental/orpo/orpo_trainer.py:591-600`）与 `xm.mark_step`（`trl/experimental/orpo/orpo_trainer.py:868-871`）。`cpo_loss`（`trl/experimental/cpo/cpo_trainer.py:676`）带 AlphaPO 奖励变换 `r=(1−p^(−α))/α`（`trl/experimental/cpo/cpo_trainer.py:694-700`），config 的 `loss_type` 另有 simpo（引 2405.14734）与 alphapo（引 2501.03884，选它自动改设 `loss_type="simpo"`＋`cpo_alpha=0.0`，`trl/experimental/cpo/cpo_config.py:47-56`）；学习率默认 1e-6（`trl/experimental/cpo/cpo_config.py:94-97`）。`odds_ratio_loss`（`trl/experimental/orpo/orpo_trainer.py:668-700`）：`log_odds = (chosen−rejected) − (log1mexp(chosen) − log1mexp(rejected))`（`trl/experimental/orpo/orpo_trainer.py:691-693`），`odds_ratio_loss` 返回 `beta·logsigmoid(log_odds)`（`trl/experimental/orpo/orpo_trainer.py:694-695`），调用处以 `policy_nll_loss − losses.mean()` 把它最大化（`trl/experimental/orpo/orpo_trainer.py:846`）——ORPO 不要参考模型，odds 项就是它的内建参照。

**online_dpo（2402.04792）**：chosen/rejected **不是数据集标注而是按奖励现场配对**——每 prompt 生成两份 completion，`first_half >= second_half` 出 mask、chosen/rejected 索引重排成前半后半（`trl/experimental/online_dpo/online_dpo_trainer.py:1238-1247`）；没生成出 EOS 扣 `missing_eos_penalty`（`trl/experimental/online_dpo/online_dpo_trainer.py:1236`）。损失只有两分支：sigmoid `-logsigmoid(beta·logits)` 与 ipo（`trl/experimental/online_dpo/online_dpo_trainer.py:1266-1271`）；`beta` 做成 property，传 list 时按 epoch 取、越界取末值（`trl/experimental/online_dpo/online_dpo_trainer.py:584-589`）。vLLM 走自己的路：server 模式用层 8 的 `VLLMClient`（`trl/experimental/online_dpo/online_dpo_trainer.py:58`），colocate 模式自己写 FSDP1／FSDP2 两套参数同步（`trl/experimental/online_dpo/online_dpo_trainer.py:767` 与 `trl/experimental/online_dpo/online_dpo_trainer.py:876`）——不经过 `VLLMGeneration`。

**gmpo**：`GMPOConfig(GRPOConfig)` 只覆写 `epsilon=0.4`（`trl/experimental/gmpo/gmpo_config.py:41`），裁剪搬到 log 空间、有效比率范围 `(exp(−ε), exp(ε_high))`（`trl/experimental/gmpo/gmpo_config.py:27-35`）。`_compute_loss`（`trl/experimental/gmpo/gmpo_trainer.py:43-155`）五步：log 比率 clamp（`trl/experimental/gmpo/gmpo_trainer.py:87`）→**符号感知单侧裁剪**（正优势 `minimum`、负优势 `maximum`，`trl/experimental/gmpo/gmpo_trainer.py:89-95`）→几何平均 `exp(有效 token 上的均值)`（`trl/experimental/gmpo/gmpo_trainer.py:100-103`）→KL 按序列平均→loss 除以梯度累积数（`trl/experimental/gmpo/gmpo_trainer.py:120-122`）；生成／打分／权重同步全部继承 GRPOTrainer，是「只换损失核」的最小改造样板。

**minillm（2306.08543）**：同样只覆写四个方法，但方向是往 GRPO 优势里**加蒸馏信号**：`compute_loss` 把 GRPO 基线优势加上逆向 KL 项（`trl/experimental/minillm/minillm_trainer.py:392`）、过父类裁剪损失（`trl/experimental/minillm/minillm_trainer.py:395`）、再叠单步分解正则（`trl/experimental/minillm/minillm_trainer.py:398-405`）。`F.kl_div(teacher, student, log_target=True)`（`trl/experimental/minillm/minillm_trainer.py:273-275`）参数序＝KL(student‖teacher)——逆向、mode-seeking。`__post_init__` 刻意直调 `_BaseConfig.__post_init__` 绕开 GRPOConfig 的校验（`trl/experimental/minillm/minillm_config.py:89`）：MiniLLM 允许 `num_generations<2`，且 `scale_rewards` 必须置 `"none"` 防 NaN（`trl/experimental/minillm/minillm_config.py:87-88`）；五个 raise 里末个是 `delta` 与 `use_liger_kernel` 同开（Liger 不支持双裁剪 GRPO 损失，`trl/experimental/minillm/minillm_config.py:137`）。

**gold**：`GOLDTrainer(SFTTrainer)` 做「任意模型族」的 on-policy 蒸馏（`_paper` 无 arXiv、指向 HF space，`trl/experimental/gold/gold_trainer.py:773-784`）。核心 `ULDLoss`（`trl/experimental/gold/gold_trainer.py:256-295`）：hybrid 模式建跨词表映射——teacher 词表逐 token 字符串去 student 词表找同名 id（`trl/experimental/gold/gold_trainer.py:350-369`），matched token 走 JSD（`trl/experimental/gold/gold_trainer.py:724`）、unmatched 靠字节偏移对齐组合并概率（`trl/experimental/gold/gold_trainer.py:530`、`trl/experimental/gold/gold_trainer.py:555`）。学习率默认 1e-7（`trl/experimental/gold/gold_config.py:175-178`）。vLLM 用层 8 的 `VLLMGeneration`（`trl/experimental/gold/gold_trainer.py:1080-1084`），另有四处 `@profiling_decorator`（`trl/experimental/gold/gold_trainer.py:59`）。

**tpo（2405.16681）**：三路分支（chosen／rejected／gold 参考响应）。「不减参考模型 log-probs」写进注释——TPO 的 "reference" 是 NLL 项用的 gold 响应、非参考策略（`trl/experimental/tpo/tpo_trainer.py:670-671`）。损失四分支（`trl/experimental/tpo/tpo_trainer.py:674-699`）：sigmoid（label_smoothing 双项）／hinge `relu(1−βΔ)`／ipo `(Δ−1/(2β))²`／tpo-l（先减 margin γ/β，`trl/experimental/tpo/tpo_trainer.py:687-694`）；第三分支的 NLL 乘 `tpo_alpha` 折进总损失（`trl/experimental/tpo/tpo_trainer.py:707-713`），`tpo_alpha=0.0` 跳过对应 forward。config 默认 `learning_rate=5e-7`（`trl/experimental/tpo/tpo_config.py:95`）、`beta=0.01`、`loss_type="sigmoid"`（choices 四值，`trl/experimental/tpo/tpo_config.py:145-158`）。

## 3. 外部连接

- 基座消费分层：五家直接吃层 5 `_BaseTrainer`；gold 吃层 6 `SFTTrainer`；gmpo／minillm 吃层 7 `GRPOTrainer`。
- 五家偏好线里四家（a2po／cpo／orpo／online_dpo）从 `trl/experimental/utils.py`（图谱层 14）取公共件（tpo 不从它取，直接用 `data_utils` 与 `trainer/utils`，`trl/experimental/tpo/tpo_trainer.py:36-38`）：a2po 的 `create_reference_model`（`trl/experimental/a2po/a2po_trainer.py:37`）、online_dpo 的 `DPODataCollatorWithPadding`／`prepare_peft_model` 等（`trl/experimental/online_dpo/online_dpo_trainer.py:63`）。
- 层 8 生成后端两种接法：gold 整体用 `VLLMGeneration`；online_dpo 只借 `VLLMClient`、colocate 同步自己写——同一层对同一后端的两种集成深度。
- 层 5 数值工具：a2po 的 logps 用 `selective_log_softmax`（`trl/experimental/a2po/a2po_trainer.py:36`）、生成包 `unwrap_model_for_generation`（`trl/experimental/a2po/a2po_trainer.py:34`）。
- 包内除 `trl/experimental/` 自身外零消费（git grep 实证）——消费方是用户代码与 examples〔未入图〕／tests〔未入图〕。import `trl.experimental` 会发 `TRLExperimentalWarning`，`TRL_EXPERIMENTAL_SILENCE=1` 静默（`trl/experimental/__init__.py`，图谱层 14）。

## 4. 数据流

**配对流（cpo／orpo／tpo）**：偏好数据集 → 模板渲染＋拆 prompt → chosen／rejected 分别 tokenize 拼接 → 策略 forward 出两路序列 logps → 损失（cpo：NLL＋偏好项按 `cpo_alpha` 加权；orpo：odds ratio＋chosen NLL；tpo：再添第三路 gold 响应 NLL）。**在线流（online_dpo）**：prompt → 双份生成 → 奖励打分＋EOS 惩罚 → 现场定 chosen/rejected → 策略与 ref 两路 logps → sigmoid／ipo。**回归流（a2po）**：离线预计算 V* → 训练时单份 on-policy 生成 → 隐式奖励 MSE 回归 `r − V*`。**蒸馏流（gold／minillm）**：gold＝学生 on-policy 生成 → 教师 logits（跨词表对齐）→ ULD/JSD；minillm＝教师／学生 logps 差当奖励进 GRPO 管线。

## 5. 设计决策

- **同一层三种「复用基座」的姿态**：gmpo／minillm 只换损失核（继承 GRPO 全部外围）、gold 继承 SFT 换数据生成、五家偏好线从零搭 `_BaseTrainer`——外围越值钱越倾向二代继承，损失核差异越大越倾向重写。
- **cpo／orpo 孪生是复制宪法的又一次落地**：八方法逐字相同仍不抽公共基类，两文件独立演进（ORPO 加 TPU 块不碰 CPO）。
- **online_dpo 的动态配对改变数据契约**：数据集只出 prompt，chosen/rejected 语义由运行时奖励决定——复现实验必须连奖励定义一起钉。
- **minillm 直调祖父类 `__post_init__` 是「校验不适用」的显式表达**：不是绕过安全检查，而是声明 GRPOConfig 的组内生成不变量对本算法不成立——继承链上跳一级比复制校验诚实。
- **a2po 把最优值估计做成一次性离线阶段**：V* 缓存后 Stage 2 不再碰参考模型采样——与 GRPO 每窗口重打分形成两端。

## 6. 新人提示

- 选型先看数据形态：静态偏好对选 cpo／orpo／tpo（参考模型：cpo 可无、orpo 无、tpo 用 gold 响应代替）；只有 prompt＋奖励函数选 online_dpo／a2po；有教师 logits 选 gold／minillm。
- a2po 的 V* 字典按**模板渲染后的 prompt 文本**做键（`trl/experimental/a2po/a2po_trainer.py:260-261`），改 chat template 会让缓存失效重算 Stage 1。
- pad==eos 的模型（Llama 系）留意 a2po 的 mask 写法（`trl/experimental/a2po/a2po_trainer.py:311-319`），自己的 trainer 抄朴素 `!= pad_token_id` 会悄悄丢终止 token。
- gmpo 的 `epsilon` 是 log 空间量纲，与 GRPO 的概率空间 epsilon 不可互换数值；调参先算 `exp(±ε)`。
- minillm 报 NaN 先查 `scale_rewards` 是否被设回 `"group"`（`trl/experimental/minillm/minillm_config.py:87-88` 明写必须 `"none"`）。
- 这层 `_paper` 引用有两个特例：gold 无 arXiv（HF space）、gmpo 没有 `_paper` 键——写引用去 config help 文本找 GMPO 出处（`trl/experimental/gmpo/gmpo_config.py:28-30`）。
