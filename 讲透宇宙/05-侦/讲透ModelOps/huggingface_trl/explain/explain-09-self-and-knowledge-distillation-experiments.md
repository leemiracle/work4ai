# explain-09 · 自蒸馏与服务器蒸馏实验族（图谱层 13）

## 1. 角色定位

`trl/experimental/` 第二梯队：蒸馏一个词的九种解法，32 文件 12,419 行。按教师来源分三组：**自蒸馏组**——教师是学生自己（ssd／sdft／sdpo）或其统计平均（bema_for_ref_model）；**外部教师组**——gkd／iw_opd／server_distillation／async_distillation，差异在教师 logits 怎么取（本地 forward、vLLM server top-k、异步 worker）；**弃用壳**——`trl/experimental/distillation/__init__.py:29` 与 `trl/experimental/distillation/__init__.py:42` 只发 FutureWarning 后 super()（v2.0.0 移除、已晋升 stable）。规模两极：async_distillation 6 文件 3,126 行（最大）对 bema_for_ref_model 3 文件 269 行（非壳最小；五家直连 `_BaseTrainer` 中最小为 ssd 3 文件 835 行，弃用壳 distillation 48 行）。继承三种姿态：五家直连 `_BaseTrainer`（`trl/experimental/ssd/ssd_trainer.py:74`、`trl/experimental/sdft/sdft_trainer.py:206`、`trl/experimental/sdpo/sdpo_trainer.py:322`、`trl/experimental/iw_opd/iw_opd_trainer.py:349`、`trl/experimental/async_distillation/async_distillation_trainer.py:872`）；GKDTrainer 继承 SFTTrainer（`trl/experimental/gkd/gkd_trainer.py:54`）；ServerDistillationTrainer 继承**稳定 API** 的 DistillationTrainer、只换教师来源（`trl/experimental/server_distillation/server_distillation_trainer.py:130`）。

## 2. 内部结构

**ssd（2604.01193，最简自蒸馏）**：训练温度下采样 → 对**未验证**的原始样本做标准交叉熵，数据集只要 prompt 列（docstring `trl/experimental/ssd/ssd_trainer.py:74-81`）。每 prompt 恒一份补全（`trl/experimental/ssd/ssd_trainer.py:189-190`，论文 N=1）；`filter_empty` 把「strip 后为空、或无换行且长度<10 的单行占位」整行 mask 清零（`trl/experimental/ssd/ssd_trainer.py:445-452`）。`compute_loss`（`trl/experimental/ssd/ssd_trainer.py:496-525`）：`selective_log_softmax` 出 per-token logps、mask 聚合、除以梯度累积数；train／eval 的 IterableDataset 均未支持（`trl/experimental/ssd/ssd_trainer.py:111-116`）。

**sdft（2601.19897）**：教师构建是重点——`_setup_teacher_model` 的 docstring 说 base＋非 PEFT 时教师是 frozen deepcopy（`trl/experimental/sdft/sdft_trainer.py:458`），实际走 `create_model_from_path` 从路径重建（`trl/experimental/sdft/sdft_trainer.py:516`；注释 `trl/experimental/sdft/sdft_trainer.py:510-511`：ZeRO-3 下学生参数已分片，deepcopy 会克隆空片）；服务器路径打分前重同步权重再 `wait_for_everyone()`——只有主进程推权重（`trl/experimental/sdft/sdft_trainer.py:901-906`）。

**sdpo（2601.20802，反馈条件化自教师）**：tokenized feedback 转稠密信号、无外部教师无显式奖励模型——当前模型以 feedback 条件化当自教师、蒸馏其 next-token 预测回策略（docstring `trl/experimental/sdpo/sdpo_trainer.py:322-330`）。`use_teacher_server=True` 四重前置校验（`trl/experimental/sdpo/sdpo_trainer.py:480-504`）：必须 vllm server 模式、`teacher_model_kind='live'`、`distillation_weight=1.0`（凸混合要全词表 logits，服务器不返回）、`distillation_mode` 只认 sampled_token／topk_logits；`importance_sampling_level='sequence'` 配 bnpo／dr_grpo／dapo 告警——复现 GSPO 须 `loss_type='grpo'`（`trl/experimental/sdpo/sdpo_trainer.py:575-581`）。

**bema_for_ref_model（最小改造：换参考模型）**：30 行的 DPOTrainer 子类只在 `__init__` 尾部把 `callback_handler` 换成 `CallbackHandlerWithRefModel`（`trl/experimental/bema_for_ref_model/dpo_trainer.py:19-30`）——后者的 `call_event` 逐回调转发时多传一个 `ref_model` 关键字（`trl/experimental/bema_for_ref_model/callback.py:28-56`）。`BEMACallback(_BEMACallback)`（`trl/experimental/bema_for_ref_model/callback.py:59`）实现 BEMA（2508.00180，bias-corrected EMA）：θ′ₜ = αₜ·(θₜ−θ₀)+EMAₜ、αₜ=(ρ+γt)^(−η)（`trl/experimental/bema_for_ref_model/callback.py:68-78`）——核心卖点是可把 BEMA 权重刷进参考模型，得到「滞后的平滑自己」当参照。

**gkd（2306.13649，ICLR 2024）**：`GKDConfig(SFTConfig)` 四个关键参数——`lmbda=0.5` 学生数据比例、`beta=0.5` 广义 JSD 插值（0＝前向 KL、1＝逆 KL）、`seq_kd` 序列级 KD、temperature=0.9（`trl/experimental/gkd/gkd_config.py:22-70`）。数据混合在 trainer 里：`if random.random() <= self.lmbda` 就现场生成学生回复替换训练样本（`trl/experimental/gkd/gkd_trainer.py:413-416`），`elif self.seq_kd` 改用教师生成（`trl/experimental/gkd/gkd_trainer.py:430`）。`generalized_jsd_loss`（`trl/experimental/gkd/gkd_trainer.py:238-320`）：beta 两端点是参数对调的 `F.kl_div`，中间 beta 用 `logsumexp` 建混合分布、`jsd = beta·kl_teacher + (1−beta)·kl_student`（`trl/experimental/gkd/gkd_trainer.py:286-297`，注释点明 PyTorch `F.kl_div` 参数序与论文相反）；batchmean 分母 `clamp_min(1)` 防全截断样本的 0/0（`trl/experimental/gkd/gkd_trainer.py:312-316`）。lmbda=1.0 且 temperature=1.0 时警告「该配置已被稳定 DistillationTrainer 完全覆盖」（`trl/experimental/gkd/gkd_trainer.py:201-213`）。

**iw_opd（2606.22600，冻结快照）**：类 docstring 明说本 trainer 是**重构前 DistillationTrainer 的冻结快照**、充当 IW-OPD（按累积师生前缀差重加权采样 token、下调漂移出分布的晚 token）的家，不积极维护（`trl/experimental/iw_opd/iw_opd_trainer.py:357-360`）。模块级三件套 `_add_tail_bucket`／`_jsd_divergence`／`build_teacher_request_inputs`（`trl/experimental/iw_opd/iw_opd_trainer.py:99-198`）与 server_distillation 的同名函数（`trl/experimental/server_distillation/server_distillation_trainer.py:28-127`）各自逐字节相同（仅前两函数定义序互换），但不互相 import。服务路径里教师覆盖缺失**直接 raise**（`trl/experimental/iw_opd/iw_opd_trainer.py:1594-1601`），与 JSD 服务损失的跳过语义相反。

**server_distillation（教师上服务器）**：教师跑外部 vLLM server，per-token 教师 logprobs 经 `VLLMClient` 拉取（`trl/experimental/server_distillation/server_distillation_trainer.py:175-177`，`connection_timeout=60.0`）；服务器只回 top-k → 散度限制在稀疏支撑（beta>0 只 top-1、beta=0 走 top-k 前向），其余继承稳定 DistillationTrainer（docstring `trl/experimental/server_distillation/server_distillation_trainer.py:130-138`）。头部注释钉明模块级三件套是「基类迁移到 chunked loss 时被删除方法的隔离副本」、待 issue #6449 收编（`trl/experimental/server_distillation/server_distillation_trainer.py:25-27`）。`__post_init__` 六个 raise（`trl/experimental/server_distillation/server_distillation_config.py:88-112`），最反直觉一条：`reverse_kl_top_1_mode='argmax'` 在字段 help 里是可选项、校验却恒拒绝——服务器无法为学生任选 token 打分（`trl/experimental/server_distillation/server_distillation_config.py:103-107`）。

**async_distillation（本层最大，2306.13649）**：架构照抄 async_grpo——后台 rollout worker 生成学生 on-policy 补全并对照教师 server 打分、训练并行；但**只支持 HTTP 教师 server**（docstring `trl/experimental/async_distillation/async_distillation_trainer.py:872-885`）。worker 侧：教师打分走 `POST /v1/completions` 且 `max_tokens=1`——教师从不被采样（`trl/experimental/async_distillation/async_rollout_worker.py:569-606`）；解析保留整份 top-k 映射不截回、按 rank 排序使 top-1 恒在下标 0（`trl/experimental/async_distillation/async_rollout_worker.py:151-170`）；多教师（MOPD）路由里 `teacher_id` 缺失或不在配置表直接 ValueError（`trl/experimental/async_distillation/async_rollout_worker.py:486-504`）。trainer 侧：分块投影限制峰值 logits 为 `chunk×vocab`（`_CHUNKED_LM_HEAD_CHUNK_SIZE = 256`，`trl/experimental/async_distillation/async_distillation_trainer.py:181`）；`_compute_loss` 用 `has_teacher_signal` 剔除教师没给信号的位置——否则尾桶会造出「两侧 100% 尾质量」的伪零散度（`trl/experimental/async_distillation/async_distillation_trainer.py:1283`），`n_valid==0` 时返回 `(hidden_states.sum()+lm_head_weight.sum())·0.0`（有 bias 时并入 `lm_head_bias.sum()·0.0`）保住 autograd 图、防 DDP/FSDP 挂死（`trl/experimental/async_distillation/async_distillation_trainer.py:1341-1347`）；`_sync_weight` 里非主进程也要空转消费 `_streaming_iter()`——FSDP2 `full_tensor()` 是集合通信、缺 rank 会挂（`trl/experimental/async_distillation/async_distillation_trainer.py:1535-1555`）。

## 3. 外部连接

- 五家 `_BaseTrainer` 直连族吃层 5 基座；gkd 吃层 6 `SFTTrainer`＋`unwrap_model_for_generation`（`trl/experimental/gkd/gkd_trainer.py:40`）；server_distillation 吃稳定 `DistillationTrainer`＋层 8 `VLLMClient`——后者还是 async_distillation 的镜像源头：其 `_jsd_divergence`（`trl/experimental/async_distillation/async_distillation_trainer.py:106`）docstring 自述「Ported verbatim from server_distillation_trainer」（`trl/experimental/async_distillation/async_distillation_trainer.py:109`）。
- **三份拷贝的同一套 JSD 机件**：server_distillation（正主，隔离副本）→ iw_opd（三件套各自逐字节相同）→ async_distillation（只移植 `_add_tail_bucket` 与 `_jsd_divergence` 两件，后者去掉 `support_mask=None` 默认值并删去稠密 `F.kl_div` 分支，仅留 masked 分支，`trl/experimental/async_distillation/async_distillation_trainer.py:106-132`）——三个包互不 import。
- sdft／sdpo 共享件两份逐字节相同（cmp 实证）：`teacher_sync.py` 各 184 行（`trl/experimental/sdft/teacher_sync.py:54` `SyncTeacherModelCallback(SyncRefModelCallback)`）、`loss_utils.py` 各 135 行（`trl/experimental/sdft/loss_utils.py:23` `compute_divergence` α 插值）。两个 `DistillationLogits` 只差一个字段：sdpo 版多 `completion_mask`（`trl/experimental/sdpo/sdpo_trainer.py:116` 与 `trl/experimental/sdft/sdft_trainer.py:111`，diff 实证）。
- async_distillation 对 async_grpo（图谱层 14）的**不完整移植**：两份 `weight_transfer.py` diff 16 行（`diff | grep -cE '^[<>]'` 口径）——GRPO 版用 `Counter` 比对训练端 dtype 与 `vllm.get_dtype()`（`trl/experimental/async_grpo/weight_transfer.py:85-86`），蒸馏版（`trl/experimental/async_distillation/weight_transfer.py:82`）没有这道对账、其 `VLLMClient`（`trl/experimental/async_distillation/vllm_client.py:24`）也无 `get_dtype`。
- 包内消费（git grep）：`teacher_sync` 唯二消费方是 sdft（`trl/experimental/sdft/sdft_trainer.py:66`）与 sdpo（`trl/experimental/sdpo/sdpo_trainer.py:71`）；gkd／ssd／bema／iw_opd 在 `trl/experimental/` 外零 import 消费（`trl/trainer/base_trainer.py:45-60` 仅以类名字符串登记，不 import）——消费方是用户代码与 examples〔未入图〕／tests〔未入图〕。

## 4. 数据流

**自蒸馏三家的公共骨架**：prompt → 学生自己生成补全 → 构造「教师目标」→ 距离损失。分叉在第三步：ssd 的教师目标就是采样到的 token 本身（交叉熵，`trl/experimental/ssd/ssd_trainer.py:518-522`）；sdft 的教师是独立实例化的自己，目标是教师分布（α 插值散度）；sdpo 的教师是「以 feedback 条件化的自己」，目标压到 top-k。**外部教师两家**：gkd 本地教师 forward 出全词表 logits；server_distillation 换成 HTTP 拉 top-k。**异步线**：学生 vLLM server 生成 → worker 异步向教师 server 要逐位置 top-k logprobs → 轨迹按 policy version 进队列 → 训练循环消费、分块投影算广义 JSD。**bema 不在损失层**：数据流与 DPO 一致，插的是回调总线——BEMA 权重周期性刷新参考模型。

## 5. 设计决策

- **「复制宪法」在蒸馏层的三次落地**：sdft／sdpo 共享件各持逐字节副本、JSD 核心函数三份拷贝（两份三件套逐字节相同、async 版移植两件并精简掉稠密分支）、`DistillationLogits` 只差一字段仍不共享——与 cpo／orpo 孪生同款哲学：宁可重复也不抽公共基类，一个实验的改动不波及另一个。
- **iw_opd 是「快照式归档」**：重构前的 DistillationTrainer 冻结保活、充当不再维护的 IW-OPD 之家（`trl/experimental/iw_opd/iw_opd_trainer.py:357-360`）。
- **教师覆盖缺失的两种政策**：JSD 服务损失跳过缺失位置、iw_opd 直接 raise（`trl/experimental/iw_opd/iw_opd_trainer.py:1594-1601`）——重要性加权依赖每个 token 的教师概率，缺一个链就断；跳过只对可加性损失安全。
- **server_distillation 的继承是「只换 IO」**：训练外围全部继承稳定 DistillationTrainer，新代码只有「从服务器取教师 logits」——与 gmpo「只换损失核」互为对偶。
- **async_distillation 的分布式自保三件**：`n_valid==0` 假损失保 autograd 图、非主 rank 空转消费流、wait_for_everyone 挡半更新权重——都是「集合通信对缺席者不宽容」的防御（`trl/experimental/async_distillation/async_distillation_trainer.py:1341-1347`、`trl/experimental/async_distillation/async_distillation_trainer.py:1543`、`trl/experimental/async_distillation/async_distillation_trainer.py:1555`）。
- **gkd 主动指路稳定 API**：lmbda=1.0＋temperature=1.0 时警告「DistillationTrainer 已完全覆盖且支持 vLLM 与 chunked loss」（`trl/experimental/gkd/gkd_trainer.py:201-213`）。

## 6. 新人提示

- 选型先问三个问题：教师可得吗（无外部教师 → ssd／sdft／sdpo／bema）、要教师分布还是 token（token → ssd 的交叉熵最省）、教师放哪（本地显存紧 → server_distillation；要吞吐 → async_distillation）。
- sdft 教师在 ZeRO-3 下**不要** deepcopy 学生——会克隆空分片；走 `create_model_from_path` 重建（`trl/experimental/sdft/sdft_trainer.py:510-516`）。
- async_distillation 的 dtype 一致性只靠 config 默认值兜底（`trl/experimental/async_distillation/weight_transfer.py:82` 没有 GRPO 版的对账）——训练与 server 精度不一致不报警，起服务时自己核对。
- iw_opd 明确不维护：新项目直接用稳定 `DistillationTrainer`。
- `reverse_kl_top_1_mode='argmax'` 在 server_distillation 里 help 与校验矛盾（字段说可选、校验恒拒，`trl/experimental/server_distillation/server_distillation_config.py:103-107`）。
- sdpo 复现 GSPO 须 `loss_type='grpo'`（`trl/experimental/sdpo/sdpo_trainer.py:575-581`）。
- ssd 的 `filter_empty`（默认 `True`，`trl/experimental/ssd/ssd_config.py:233-235`）是最小语法过滤（`trl/experimental/ssd/ssd_trainer.py:445-452`）——开启时把空或单行短占位（<10 字符）补全行的 `completion_mask` 乘 0 清零；关掉它则这类退化样本保留原 mask 直接进交叉熵训练。
