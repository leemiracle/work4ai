# MiniMind 源码级详解卡 + 第三方贴文逐条核实账本（P8）

> 定位一句话：MiniMind 是一个把「中文 LLM 从零训练全链路（tokenizer → pretrain → SFT → 蒸馏 → LoRA → DPO/PPO/GRPO/CISPO → Agentic RL）」压缩到单卡 3090、2 小时、3 元人民币成本的教学代码库——它不是 agent harness，而是**训练基座与后训练教材**，其中 train_agent.py 是全仓唯一一段「多轮工具环境 + RL」的 agentic 实现。

## 0. 头部：定位、版本口径、图例、路径对照

**版本口径（本卡全部结论只对以下版本负责）**：

| 仓 | 本地路径 | HEAD | HEAD 日期 |
|---|---|---|---|
| minimind（主仓） | `/usr-data/data2/repos/agent-repos/jingyaogong/minimind` | 96de892（Merge PR #960 warmup one-based steps） | 2026-11-26 |
| minimind-v | `/usr-data/data2/repos/agent-repos/jingyaogong/minimind-v` | 041d528 `[fix] port main fixes` | 2026-10-27 |
| minimind-o | `/usr-data/data2/repos/agent-repos/jingyaogong/minimind-o` | b5d1bc1 `[fix] port main fixes` | 2026-10-27 |

GitHub 元数据（GitHub API，主会话 2026-11-26 核实）：minimind 创建 2024-07-27，71,389 stars / 9,263 forks，最近 push 2026-11-26，Apache-2.0；minimind-v 创建 2024-09-11，8,900 stars；minimind-o 创建 2026-05-01，2,787 stars。

**判定图例**：✅属实（源码/README/本地可核实证据直接支持）· ⚠️部分属实或过时或口径含糊（方向对但数字/版本/口径有出入）· ❌不属实（与源码不符）· ❓本地证据不足（外部事实，本地无法核实）。

**短名→全路径映射**（正文锚一律用短名）：

| 短名 | 全路径 |
|---|---|
| minimind/ | /usr-data/data2/repos/agent-repos/jingyaogong/minimind/ |
| model_minimind.py | minimind/model/model_minimind.py |
| model_lora.py | minimind/model/model_lora.py |
| lm_dataset.py | minimind/dataset/lm_dataset.py |
| trainer_utils.py | minimind/trainer/trainer_utils.py |
| train_*.py | minimind/trainer/train_pretrain/full_sft/distillation/lora/dpo/ppo/grpo/agent/tokenizer.py |
| rollout_engine.py | minimind/trainer/rollout_engine.py |
| eval_toolcall.py | minimind/scripts/eval_toolcall.py |
| serve_openai_api.py | minimind/scripts/serve_openai_api.py |
| convert_model.py | minimind/scripts/convert_model.py |
| chat_template | minimind/model/tokenizer_config.json 内 `chat_template` 字段 |
| minimind-v/ · minimind-o/ | 对应扩展仓（上表） |
| 讲透minimind/ | /data/usershare/ai/work4ai/讲透minimind/（DeepWiki 快照，抓取 2026-11-26，53 页 426,065 字符） |

写作纪律：贴文（`source-minimind-article-20261126.md`）永远不作为证据，只作为待核实条目；一切锚来自本会话打开过的文件。

## 1. 项目画像与模型家族表

**画像**：单人维护（作者 jingyaogong，自述硬件 i9-10980XE + 128GB + 8×3090，README:250-252）的中文 LLM 教学项目，全仓仅 22 个 .py 文件（本地 find 计数），模型、数据集类、训练循环、RL 算法、rollout 引擎全部手写，不依赖训练框架（trl 在 requirements.txt:25 有残留但全仓零 import；peft 被注释掉，requirements.txt:36）。README 自称 2024-08-27 首次开源（README:238），Apache-2.0（LICENSE + README:2028-2030）。成本口径精确：mini 数据 pretrain 1 epoch + SFT 1 epoch = 2.31 小时 / 3.0 元（3090 租用 1.3 元/时，README:664-667），对外宣传取整为「2 小时、3 元」（README:678）。

**模型家族表**（逐格对照贴文 L22-27 与 README:608-614 配置表 + model_minimind.py:41-42）：

| 模型 | 参数 | 层数/d_model | Q头/KV头 | 备注 | 核实 |
|---|---|---|---|---|---|
| minimind-3 | 64M | 8/768 | 8/4 | Dense 主线，2026-04-01 发布（README:136） | ✅ |
| minimind-3-moe | 198M-A64M | 8/768 | 8/4 | 4 专家 top-1 = `num_experts=4`/`num_experts_per_tok=1`（model_minimind.py:41-42） | ✅ |
| minimind2-moe | 145M | 8/640 | 8/2 | 历史版本 | ✅ |
| minimind2 | 104M | 16/768 | 8/2 | 历史版本 | ✅ |
| minimind2-small | 26M | 8/512 | 8/2 | 历史版本 | ✅ |
| minimind-v1 | 108M | 8/768 | —（README 该表未列） | 早期版本，2024-09-01，已下线（README:143,198） | ✅ |

贴文此表五+一行全部与 README/源码一致，无一处数字错误。结构代际要点：minimind-3 与 Qwen3/Qwen3-MoE 对齐（README:120-130），且 convert_model.py:40-96 的默认导出路径就是直接构造 `Qwen3ForCausalLM`/`Qwen3MoeForCausalLM` 官方类加载 state_dict（strict=True，:81），这是「对齐 Qwen3 生态」的最硬证据——不是「兼容」，而是**同一份权重可被官方类直接吃下**。

## 2. 模型结构（源码级）

单文件 model_minimind.py（293 行）承载全部结构，`MiniMindConfig` 默认值即「全家超参写在 model_minimind.py 里」的出处（贴文 L28 ✅）：

- **词表 6400**（:18 vocab_size=6400；train_tokenizer.py:9 同值）、**max_position_embeddings=32768**（:27）、**rope_theta=1e6**（:29）、tie_word_embeddings=True（:33+）；intermediate_size=ceil(hidden×π/64)×64 取整对齐（:22）。
- **Pre-Norm + RMSNorm**：MiniMindBlock 双 norm（input_layernorm→attn、post_attention_layernorm→mlp，:183-199）；RMSNorm 手写（:50-60），eps=1e-6。
- **RoPE + YaRN**：precompute_freqs_cis（:62-78）带 YaRN 线性 ramp（γ 插值 f'=f((1-γ)+γ/s)），config 默认 `inference_rope_scaling=False`，打开后 factor=16/orig=2048（:31-39）；推理期经 `--inference_rope_scaling` 生效（eval_llm.py:48 区域）。rotate_half 手写（:80-84）。
- **GQA**：8 Q 头 / 4 KV 头（:19-20），n_rep=q//kv（:97），repeat_kv 广播（:86-89）；**QK-Norm**：q_norm/k_norm = RMSNorm(head_dim)（:104-105），这是 Qwen3 系的标志性配置，minimind-2 世代没有。
- **SwiGLU FFN**：gate/up/down 三线性层 + SiLU（:136-146）。
- **MoE**：MOEFeedForward（:148-181），softmax 门控 + top-k（k=1）；**straight-through 技巧** `top1 - top1.detach() + 1.0`（:165-166）——前向恒为 1.0、梯度直通门控，这是 top-1 路由唯一能让 gate 收到梯度的写法（扩展仓 fix 历史 `fa36e48 [fix] top-1 router gradient` 正是补这一处）；专家按 index_add_ 分桶执行（:167-173），空专家 training 时补 `0*p.sum()` 保 DDP 通信形状（:174-175）；switch 式 aux loss=load×scores 均值聚合（:176-178，系数 5e-4，:44）。
- **Attention 两路**：flash 路走 SDPA（:125-126），非 flash 路手写 scores+因果 mask；**fp16 溢出修复主仓已落地**：非 flash 路先把 scores 转 `.float()` 再加因果 mask（:127-129）——主仓提交 `ba10c4d`（2026-09-20，`[fix] float16 下 attention mask 的 -1e9 溢出成 -inf，导致整条序列输出 NaN`），扩展仓的 `dacc687 [fix] fp16 attention overflow`（minimind-v）与 `295d681`（minimind-o）是同日的下发拷贝；此处两仓无代差（初稿误写为「主仓未带、扩展仓已带」，主会话用 `git log -S` 核实后更正）。
- **手写 generate**（:260-293，README 注明出自 discussion #611）：temperature/top_p/top_k/repetition_penalty 全部自实现，支持 return KV 与逐 token finished 处理——RL 采样全部依赖它（torch 引擎）。
- tied embedding：`_tied_weights_keys`（:241）+ lm_head 权重绑定（:247），64M 里词表 6400×768 占约 4.9M，tied 省一半。

## 3. 数据体系

**Tokenizer**（model/ 目录成品 + train_tokenizer.py 教学复现）：BPE + ByteLevel pre-tokenizer（train_tokenizer.py:46-47），词表 6400，36 个 special token = 20 个 Qwen 系占位（vision/audio/tts 等）+ 6 个工具/思考标记（`<tool_call>`/`</tool_call>`/`<tool_response>`/`</tool_response>`/`<think>`/`</think>`）+ 9 个 `<|buffer1-9|>` 预留位（:49-63；added_tokens id 27-35 且 special=False）。bos=`<|im_start|>`、eos=`<|im_end|>`、pad/unk=`<|endoftext|>`。压缩率约 1.5~1.7 字符/token（README:552）。脚本首行注释明确「不建议重训 tokenizer，基于不同词典的模型将导致社区复用性下降」（:1）；:14-20 还留了一条真实事故记录：DATA_PATH 指向 pretrain 语料时旧版解析不到 conversations，会静默产出零 merge 空词表——教学价值很高的边界样例。

**数据格式与规模**（README:419-552 + lm_dataset.py）：

| 数据集 | 格式/内容 | 规模 |
|---|---|---|
| pretrain_t2t(_mini) | `{"text": ...}` 单轮文本 | 10GB（mini 1.2GB） |
| sft_t2t(_mini) | conversations 多轮，含 tools/tool_calls/tool role/reasoning_content 字段（lm_dataset.py:66）；toolcall 数据由 qwen3-4b 采样约 10 万条混入（README:462,857） | 14GB（mini 1.6GB） |
| dpo.jsonl | 源自 DPO-En-Zh-20k（README:494） | 53MB |
| rlaif.jsonl | SFT 筛选、末条 assistant 留空作 prompt（README:513） | 24MB |
| agent_rl.jsonl / agent_rl_math.jsonl | (messages, tools, gt) 三元组，math 版用于 RLVR（README:541-548） | 86MB / 18MB |
| lora_medical / lora_identity | LoRA 示例（医疗/自我认知，README:812-824） | 仓内 dataset/ 不含 |

**loss mask 机制**（SFTDataset，lm_dataset.py:61-122）：pre_processing_chat 完整保留 tool_calls 且 20% 概率随机注入 system prompt（:9-29）；post_processing 80% 概率移除空 `<think>\n\n</think>\n\n` 段（:31-38）——这就是「思考开关」的数据侧实现之一。标签生成的锚定串非常巧：bos_id=`{bos_token}assistant\n`、eos_id=`{eos_token}\n`（:68-69），在模板渲染后的 token 流里扫描 bos_id..eos_id 区间，只有 assistant 段（含 tool_call 文本）计入 label，其余 -100（:91-107）——**模板即 mask**，不依赖字符对齐。DPO/RLAIF/AgentRL 各自的 Dataset 类（:125-256）同文件交付；AgentRLDataset 返回 messages[:-1]（去掉末条 assistant 占位）+ tools + gt（:253-256），gt 就是 RLVR 的校验目标。

**重要口径**：README 描述了完整数据清洗方法论（jieba/simhash/datasketch 等在 requirements.txt:5,20,2 有残留依赖），但**仓内不附任何清洗代码**——dataset/ 目录只有 dataset.md（一行「把下载的数据放这里」）+ lm_dataset.py + __init__.py。贴文 L9「数据清洗……全部用最简代码摊开给人看」按「代码在仓里」的读法不成立（⚠️），清洗只存在于 README 文字与外部数据集。

## 4. 训练链路上半段：预训练 → SFT → 蒸馏 → LoRA

trainer/ 共 9 个 train_*.py，共享同一套骨架（trainer_utils.py）：AdamW + 手写 warmup+cosine 调度（get_lr，线性 warmup 按 one-based step——HEAD 96de892 的 Merge PR #960 正是修 warmup 差一步的 off-by-one，:57-63）；bf16 autocast + fp16 GradScaler 双保险；梯度累积；SkipBatchSampler 断点跳批（:161-184）；lm_checkpoint 原子写（.tmp+os.replace）+ 跨 GPU 数量的 step 换算 `step*saved_ws//current_ws`（:89-141，换卡续训不重放）。各段差异：

- **pretrain**（train_pretrain.py）：lr 5e-4、batch 32、累积 8、max_seq_len 340、pretrain_t2t_mini，CE+aux_loss（MoE 时）。
- **full SFT**（train_full_sft.py）：lr 1e-5、max_seq_len 768、from_weight=pretrain。数据 14GB 的定位语即「更接近一种带有 mid training 性质的持续强化过程」（README:736 原话，贴文 L38 ✅）。
- **蒸馏**（train_distillation.py）：白盒损失 `α·CE + (1-α)·T²·KL`（:25-38 distillation_loss 温度缩放 KL + :93 总损失；默认 α=0.5、T=1.5，:166-167），教师 logits 截齐学生词表（:65-66）——**6400 词表的小模型可以直接对大教师做词表截断蒸馏**；默认演示是 MoE 教师蒸 Dense 学生（teacher_use_moe=1，:162），黑盒蒸馏即「对教师输出做普通 SFT」（README:768-771）。贴文 L39 ✅。
- **LoRA**（model_lora.py 70 行 + train_lora.py）：完全手写——LoRA 模块（A 高斯/B 零初始化，scaling=α/r，:6-20）、apply_lora 用闭包 monkey-patch 任意方阵 Linear 的 forward（:23-34，只挂 `in_features==out_features` 的层，即注意力和 MLP 的方阵投影）、freeze 非 LoRA 参数（train_lora.py:134-141）、save/load/merge 全套（:37-70）。peft 零依赖（requirements.txt:36 注释 + 全仓零 import）。与 torch.compile 互斥并自动降级（train_lora.py:159-161）。默认数据 lora_medical（:90），医疗/自我认知双示例（README:812-824）。CPU 可跑（README:799，resolve_dtype 对 CPU 自动用 bfloat16/nullcontext）。贴文 L40 ✅。

值得一提的工程细节：三个 SFT 系脚本顶部都 `import datasets  # noqa: F401`，注释写明是 Windows 下 pyarrow/torch DLL 冲突的 workaround（issue #771）——教学仓真实维护痕迹。

## 5. 工具调用与自适应思考

**时间线钉版**：2026-03（README 2026-04-01 changelog 记载的过渡期）移除独立思考训练脚本 train_reason.py（README:852-853，changelog :156），思考数据并入 sft_t2t 主线（:157），同一 changelog 新增 train_agent.py（:158）并解耦 rollout engine（:159）。trainer/ 目录现状与之一致（无 train_reason.py，本会话 ls 核实）。贴文 L41/L183 ✅。

**chat_template（tokenizer_config.json，Qwen3 风格）**：工具定义挂在 system 消息（`# Tools` + `<tools>` XML 包 JSON schema + `<tool_call>` JSON 示例）；assistant 消息统一展开为 `<think>\n…\n</think>\n\n+content`，tool_calls 展开 `<tool_call>{"name":…}</tool_call>`；tool role 的回复合并进 user turn 用 `<tool_response>` 包裹（连续 tool 消息共享一个 user 壳，模板内 last_query_index/multi_step_tool 逻辑）。关键开关在模板末尾：add_generation_prompt 时若 `open_thinking is true` 只输出 `<think>\n`（留模型续写思考），否则输出空思考段 `<think>\n\n</think>\n\n`（直接进答案区）——**开关在模板层，不动模型结构**。同一模板字符串也内嵌在 train_tokenizer.py:121，是模板的唯一权威源。

**open_thinking 语义**（README:894-900）：0=预填空 think 段（不思考直接答），1=留 `<think>` 开口。数据侧 RLAIFDataset 以 thinking_ratio=0.5 随机开思考（lm_dataset.py:200,214-218），train_agent.py 的 thinking_ratio=0.1（:398）——**agent RL 时 90% 轨迹强制不思考**，README:918 解释：toolcall 与思考同开不稳定（缺联合蒸馏样本）。

**工具消息链路**：SFT 数据格式含 tools/tool_calls/tool role（README:472-490）；推理侧 eval_toolcall.py local 后端解析 `<tool_call>` 正则→MOCK_RESULTS 执行→以 tool role 回填 messages 再循环（:178-200）；API 后端（serve_openai_api.py 或 ollama）走标准 OpenAI tools 字段。serve_openai_api.py 的 parse_response 从生成文本里剥 `<think>…</think>`→reasoning_content、剥 `<tool_call>…</tool_call>`→tool_calls（:84-103），ChatRequest 原生支持 open_thinking/tools/chat_template_kwargs（:51-69）——与 ollama 的 chat_template_kwargs 透传（scripts/chat_api.py:20）形成完整闭环。贴文 L35（OpenAI 风格消息格式）✅。

**工具口径勘误（本卡贡献）**：README:857 与贴文 L42 都说「约 10 个模拟工具」，源码实测 **train_agent.py:34-41 的 TOOLS 只有 6 个**（calculate_math/unit_converter/get_current_weather/get_current_time/get_exchange_rate/translate_text），eval_toolcall.py:18-27 为 8 个（多 random_number/text_length）。「约 10 个」与两处源码均不符（⚠️，README 自述口径，贴文忠实转述）。

## 6. RL 四算法：DPO / PPO / GRPO / CISPO

**统一视角（README:943-975）**：作者把偏好优化收进一个目标函数

$$\mathcal{J}_{PO} = \mathbb{E}_{q \sim P(Q),\, o \sim \pi_\theta(\cdot \mid q)} \left[ \Phi(r_t, A_t) - h(\mathrm{KL}_t) \right]$$

其中 $r_t = \pi_\theta(o_t|q,o_{<t})/\pi_{old}(o_t|q,o_{<t})$ 为 token 级概率比、$A_t$ 为优势、$\mathrm{KL}_t$ 为对参考策略的逐 token KL。四算法 = 策略项 Φ、优势来源、正则 h 的不同实例化（README 附符号表 :949-975；贴文 L47 公式与 README:949 逐字一致 ✅）。README:1306-1311 的 RL 小结表再收拢为「三组件（policy loss/advantage/regularizer）+ 参与训练的模型数」。

- **DPO**（train_dpo.py）：`-logsigmoid(β·(pi_logratios - ref_logratios))`（:34-50），β=0.15（:144）、lr 4e-8（:128，argparse help 原话「建议<=5e-8避免遗忘」；README 无此句，初稿把它记成了 README 的行号，主会话验收时更正）；chosen+rejected 拼成一个 forward（batch 4）。**源码实证：ref_model 每个 step 在 no_grad 下重新前向（:72-75）——README:995 的「Ref 模型固定（预先缓存输出）」与源码不符**（README 漂移发现#1；对 64M 小模型重算远比缓存省事，代码是对的）。贴文 L74 未转述该句，不受影响；「显存低、智力提升有限」✅（README:994,996）。
- **PPO**（train_ppo.py，443 行）：CriticModel = MiniMindForCausalLM + value_head（:30-42）；rollout 经引擎（num_generations=1）；token_rewards **只在末 token 挂外部奖励**（:130-132，稀疏终末奖励）→ GAE(γ=1.0, λ=0.95) 回传（:134-141）→ 优势 whitening（:143-145）；inner loop ppo_update_iters=2、ratio clip 0.2、value clip、k3 KL 惩罚（kl_coef 0.02，:198-207）；DDP 全卡 all_reduce 防早停死锁（:187-193），触发 early_stop_kl=0.25 时 loss×0 保通信闭环（:212-216）——分布式细节密度是全仓最高。显存约为单网络 1.5-2 倍 + reward 上升缓慢（README:1153）✅。奖励函数与 GRPO/Agent 共用一套启发式（长度±0.5、思考长度分、思考闭合±0.25、重复惩罚、RM 分，:45-69）。
- **GRPO**（train_grpo.py）：组内相对优势 `(R-mean)/(std+1e-4)`（:115-118，std unbiased=False），砍掉 Critic；num_generations=6；k3 逐 token KL；**单次更新无 inner epoch**（与 PPO 的另一差异）。reward 稳定升到 4 左右（README:1189）、小模型退化组（组内全对/全错→σ=0→优势零，README:1170）均 README 实测口径 ✅。
- **CISPO**（arXiv 2506.13585，README:1193-1207）：核心实现仅 3 行——`clamped_ratio = clamp(ratio, max=ε_high).detach()`，`loss = -(clamped_ratio × A × logπ) + β·KL`（train_grpo.py:129-131）；ratio 只当「裁剪后的权重」不作可微量，避免截断丢梯度。**默认 loss_type 就是 cispo**（:215），README:1207 明说「只需在 train_grpo.py 把 loss_type 配置为 cispo，不单列实验」——所以贴文 L180「DPO/GRPO/CISPO/Agent 四个脚本」中 CISPO 不是独立脚本（⚠️；trainer/ 实际四脚本 = dpo/ppo/grpo/agent）。

**奖励模型**：InternLM2-1.8B-Reward，README:1041-1053 要求放同级目录，三个 RL 脚本默认路径 `../../internlm2-1_8b-reward`（train_ppo.py:331 / train_grpo.py:219 / train_agent.py:399）✅。包装类 LMForRewardModel 取 score 后 clamp 到 [-3,3]（trainer_utils.py:188-205）。稀疏性论证（README:1081-1094）：0.1B 模型数学题 0/1 奖励几乎全零 → 选 model-based 连续分（-2.5~+3.0 连续区间）而非 rule-based 二元 ✅——但 Agentic 分支反过来以 gt 可验证奖励为主（见第 7 节），两套哲学并存。

## 7. Agentic RL：train_agent.py + rollout_engine.py（重点节）

484 行的 train_agent.py 是全仓唯一把「多轮 × 工具环境 × RL」串起来的地方。README 给的形式化（:1215-1219）：给定 (x, T, gt)，轨迹 τ = 模型与工具环境 T 交互的完整 token 序列，目标最大化 R(τ)。

### 7.1 工具环境（静态模拟）

TOOLS 共 6 个（:34-41）。环境 = 纯静态字典：WEATHER_DATA 15 城、TIME_DATA 固定 "2025-03-07 14:30:00"、EXCHANGE_DATA/TRANSLATE_DATA/UNIT_DATA 硬编码（:44-48）；MOCK_RESULTS 查表返回（:51-58），CHECK_ARGS 做参数校验（:61-68），execute_tool 对未知工具/样本未提供/参数无效/执行失败四类错误返回结构化 error（:85-93）。**没有任何真实外部调用**——训练时的「环境」是一个确定性查表器。对照 eval_toolcall.py 的 MOCK（:29-38）：时间用真 datetime.now、random_number 真随机、unit_converter 恒 ×0.621371、翻译恒返回 "hello world"——评测环境比训练环境「更真但更糙」，两套 mock 并不一致（训练 TIME 固定 2025-03-07，评测是当前时刻），这是一个潜在的训评分布差，README 未讨论。

### 7.2 轨迹采样（rollout_single，:96-158）

```mermaid
flowchart LR
    A["AgentRLDataset\n(messages[:-1], tools, gt)"] --> B["apply_chat_template\n(open_thinking 按 0.1 采样)"]
    B --> C["engine.rollout\n(num_generations=1, max_gen_len=768)"]
    C --> D{response 含\n<tool_call>?}
    D -- 否 --> E["轨迹结束\n(response_ids/mask/logps 定稿)"]
    D -- 是 --> F["execute_tool\n静态 mock 查表"]
    F --> G["marker 技巧:\n在 assistant 尾插唯一标记\n<|agent_observation_{id(messages)}_{len(response_ids)}|>\n重渲染模板定位 observation 增量"]
    G --> H["obs_delta 拼入 response\n但 mask=0 / logps=0\n(环境 token 不进 loss)"]
    H --> I{"turn < max_turns=3?"}
    I -- 是 --> B
    I -- 否 --> J["unfinished=True\n奖励扣分"]
    J --> E
    E --> K["rollout_batch\n逐样本×逐generation 两层串行 for"]
    K --> L["calculate_rewards\n双分支 (7.3)"]
    L --> M["GRPO 组内归一化优势"]
    M --> N["CISPO/GRPO loss\n(与 train_grpo.py 同构)"]
```

停止条件三重：模型不再发出 tool_call 即 break（:130-131）；命中 eos；硬上限 max_turns=3。**unfinished 判定 = 最后一轮仍在调工具**（turn==max_turns-1，:132），奖励里扣 0.5。多轮结果不是 messages 列表，而是一条**拼接 completion 序列**：每轮的 response_ids 跨轮累积，工具回包 token 用 marker 技巧以 mask=0 拼进来——在 assistant 文本尾部插入唯一标记 `<|agent_observation_{id}_{len}|>` 后重渲染整个对话模板，对比新旧 token 流切出 observation 增量段（:140-154）。这个手法解决了「工具回包 token 必须出现在上下文里、但不能算作模型行为」的 credit 边界问题：**上下文里有它们，loss 里没有**。

### 7.3 奖励计算（calculate_rewards，:189-237）——互斥双分支

README:1232 给的公式是 R(τ)=R_answer+R_tool+R_format+R_rm−R_unfinished 五项相加（贴文 L85 忠实转述），**但源码是按「轨迹里有没有 tool_call」分成两条互斥路径**：

- **共同项**：每个 turn 的 `<tool_call>`/`</tool_call>` 数量每差 1 个扣 0.5（:202）；−rep_penalty（CJK 感知 3-gram，trainer_utils.py:239-244）。
- **无 tool_call 分支**（:204-219）：答案（整个 response）长度 5~800 奖 0.5 否则 −0.5（:205）；**含 `</think>` 时**再看 think 段：长度 20~300 奖 1.0 否则 −0.5、`</think>` 恰好一个 ±0.25（:206-209）——response 里没有 `</think>` 则这两项都不计（不是扣分；初稿误写成「无 think −0.5」，主会话验收时更正）；**RM（InternLM2-1.8B-Reward）分仅在此分支出现**（:211-217，clamp ±3）。
- **有 tool_call 分支**（:220-236）：tool_gap = |有效调用数 − len(gt)| + max(0, 总调用数 − 有效调用数)，gap=0 奖 0.5、否则每差 1 个扣 0.5（:228-229；**该项不单独封顶**，只有总分 clip 到 ±3，:236——初稿误写成「±0.5 封顶」，主会话验收时更正）；**GT 命中分 = 2.5 × len(verified)/len(gt)**（:233，validate_gt_in_text 支持数字 1e-6 容差匹配或大小写不敏感子串，:184-187）——权重 2.5 是全表最高单项，gt 校验是主要学习信号；unfinished −0.5（:234）；**无 RM 分**。

所以精确说：**RM 分与 GT 分永不同时出现在一条轨迹上**；「延迟结算」属实——整条多轮轨迹跑完后一次性算标量奖励（README:1096-1107,1235），没有逐步奖励。

### 7.4 信用分配与更新

轨迹级标量奖励 → GRPO 组内归一化 `(R−μ)/(σ+1e-4)`（num_generations=4，:309-312，同 train_grpo.py:115-118）→ **均匀广播到该轨迹全部 completion token**（无逐步 credit、无过程奖励模型）。loss 与 train_grpo.py:126-138 逐行同构：cispo 分支（clamp 权重×A×logπ−β·k3KL）与 grpo clip 分支二选一，默认 cispo（:314-328，valid_rows 过滤空轨迹）。打包时 prompt+response 拼接送代、max_total_len=2500 左截断保尾部（:241-268），prompt_len 取首个 mask==1 位置。超参（:365-404）：batch 2、lr 3e-7、num_generations 4、β 0.1、thinking_ratio 0.1。**与 train_grpo.py 的完整差集**：多轮 rollout + 工具执行 + packed 序列 + gt 验证 + 双分支奖励 + turn 解析；**共享**：loss 代码、优势归一化、RM、rollout_engine、训练骨架——「GRPO 换上轨迹采样器和 gt 奖励就是 Agentic RL」是准确的一句话总结。

### 7.5 训推分离与同步瓶颈

rollout_engine.py 定义 RolloutEngine ABC（rollout + update_policy 两方法，:50-60）：
- **TorchRolloutEngine**（:64-95）：model.generate + repeat_interleave 复制 prompt，logps 由 compute_per_token_logps 用 `logits_to_keep=n+1` 切片逐行 gather（:24-36，显存友好）。
- **SGLangRolloutEngine**（:99-198）：HTTP POST /generate（input_ids + sampling_params + return_logprob），logprob 对齐兜底补零/截尾（:147-150）；**update_policy = save_pretrained 到共享目录 + POST /update_weights_from_disk**，rank0 执行后 broadcast ok + barrier，失败 raise（:175-194）——权重同步走磁盘文件而非 NCCL。

「训推分离」✅（README:1263）。但**同步模式实证**：rollout_batch 是两层串行 for（逐样本 × 逐 generation，:160-181），每条轨迹最多 3 轮逐轮单样本 generate——没有异步 rollout buffer、没有样本级并行；README:1263 自认「目前是同步模式（采样完一批再更新），不是纯 rollout buffer 异步」✅（贴文 L87 同）。这也是自称 openrlhf/verl/slime「最小串联版」（README:1269-1276）的准确含义：把三框架里「rollout 引擎 / 奖励 / 策略更新」三件事各用最小代码立起来，工程完备性（异步管道、KL controller、大 batch 调度）全部让位。

### 7.6 贴文 L81-97 小结

L81 新增时间 ✅；L83 数据与 gt ✅；L84 轨迹级联合打分 ✅；L85 五项相加 ⚠️（README 公式如此，源码互斥双分支）；L86 训推分离 ✅；L87 同步模式+最小串联 ✅；L88 85%/60% 数字 ✅（第 8 节展开证据强度）。

## 8. 评测与结果

**轻 Agent 任务对比（README:1381-1433）**：20 道可验证数学工具题（gt 为数值，逐题列出 pred/gt 明细，:1387-1428）。结果 full_sft 12/20=60.00%、agent（CISPO）17/20=85.00%（:1430 区域汇总表）。**证据强度三限制**（本卡判断，README 亦有自认）：①样本仅 20，单题=5pp，差值 25pp 在二项噪声下方向可信但具体幅度不可过度解读；②该测试集**未随仓发布**——eval_toolcall.py 内置的是 8 个通用 TEST_CASES（:45-54），README:1383 自述测试是「基于 eval_toolcall 脚本改出来的」，不可一键复现；③无多种子重复。贴文 L88/L90 数字 ✅，但引用时应带这三条口径。

**对齐税（README:1437-1441）**：agent 权重在事实性问答上稳定性下降、幻觉更明显（:1439 原话），「单项拉高、通用性下降」，作者称为**对齐税**并注明「这是所有后训练模型的共性，不是 MiniMind 独有」（:1441 原话）。RL 小结处另有一条诚实提示：RL 权重转 transformers 版发布时注明存在 reward hacking 与 capability trade-off（README:1341-1343）。贴文 L96/L97 ✅。

**同伴对比（README:1443-1563）**：A=minimind-3(0.06B)、B=minimind-3-moe、C=baby-llama2-chinese(0.2B)、D=ChatLM-mini-Chinese(0.2B)，裁判=GPT-5.4 Thinking（主观评测），排名 B 68 / D 62 / A 61 / C 21（:1553-1558）。结论「同量级正常水平，谈不上碾压」与 README 综合评价一致 ✅（贴文 L98）。注意这是 **LLM-as-judge 主观对比**，非客观基准。

**客观评测（README:1600-1655）**：lm-evaluation harness，C-Eval/CMMLU/ARC/PIQA/OBQA/HellaSwag/Social-IQa 七件套，minimind-3 典型值 ceval 24.89 等（:1626-1635）。两条极有价值的诚实声明：①「随机作答是强下界」，minimind-3 多数集长期徘徊在随机线附近（:1622）——**0.06B 模型的客观分本质上没有信息量**；②附 stderr 分辨率表（obqa±1.9 … cmmlu±0.4，差值需 √2 倍才显著，排序不宜过度解读，:1637-1644）。**lora_exam 实验（:1646-1654）**：minimind-3-exam 用 lora_exam.jsonl（ceval+mmlu test 抽样 + 前后缀增强）做格式对齐 LoRA，无样本交集无污染，平均提升约 2.9pp——证明其基准分中相当部分是格式损失而非能力；有污染子集曾跑到约 97%，作者自评无参考意义。这段「测出来的是格式还是能力」的自省，比分数本身更有教学价值。

**YaRN 外推（README:1567-1596）**：`--inference_rope_scaling` 开 YaRN（factor16/orig2048），附 PPL 对比表。

## 9. 交付物与使用面

**权重命名（README:1327-1337，贴文 L101 ✅）**：Torch 版 `pretrain_{hidden}.pth / full_sft_ / dpo_ / ppo_actor_ / grpo_ / agent_ / lora_xxx_`，MoE 追加 `_moe` 后缀（源码各脚本 save 逻辑一致，如 train_agent.py:346-359）。并非所有分支权重持续同步公开，以实际 Release 为准（README:1321 ✅）。

**发布渠道**：ModelScope gongjy/minimind-3（PyTorch 版与 transformers 版双格式，README:1319）+ Hugging Face / ModelScope 的 MiniMind Collection（README:1341，Transformers 模型节；README:275-277 是 ModelScope 下载命令与 `git clone https://huggingface.co/jingyaogong/minimind-3`——初稿锚错，主会话验收时更正）；transformers 版「通常由 full_sft 权重转换」+ RL 权重的 reward hacking 注记（README:1341-1343）✅。

**三个推理入口**（贴文 L102 ✅）：①eval_llm.py 命令行——双加载路径（model/ 目录=原生 torch 权重 strict=True；其他路径=transformers trust_remote_code），支持 lora_weight 挂载、open_thinking、YaRN 开关（:25-48 区域）；②scripts/web_demo.py——Streamlit（:10 import streamlit）流式界面；③scripts/serve_openai_api.py——FastAPI OpenAI 兼容服务，支持 reasoning_content 工具调用流式输出（:84-129 区域）。scripts/chat_api.py 是最小 OpenAI 客户端测试（默认打 localhost:11434 即 ollama）。

**第三方框架**：`ollama run jingyaogong/minimind-3`（README:301）、`vllm serve`（README:303,1730）开箱即用 ✅；llama.cpp 走 GGUF 转换——README:1749-1773 给出手动路径：在 llama.cpp 的 convert_hf_to_gguf.py 的 get_vocab_base_pre 末尾插入适配 + `python convert_hf_to_gguf.py` + llama-quantize（贴文 L171 ✅，但注意**转换脚本在 llama.cpp 侧，本仓不附**）；另有 MNN 4-bit HQQ 量化节。tokenizer 与 qwen2 兼容项复用（README llama.cpp 节）。

**格式转换（convert_model.py）**：四个方向——torch→transformers 原生格式（MiniMindForCausalLM 注册 auto class，:16-36）；torch→**Qwen3/Qwen3-MoE 官方类**（含 transformers-5.0 的专家权重重排兼容层，:72-79）；transformers→torch；convert_merge_base_lora 基模+LoRA 合并导出（:105-112，LoRA 训练产物可直接合回主线）。

**许可证**：Apache-2.0（LICENSE 11,357 字节 + README:2028-2030）✅。依赖卫生（贴文 L166）：训练核心零框架——trainer/ 全部 import 仅 torch/transformers/datasets/swanlab；peft 被注释（requirements.txt:36），trl==0.13.0 残留在 requirements.txt:25 但全仓零 import（grep 实证）——判 ✅ 带「依赖清单有残留」备注。

## 10. 扩展仓 minimind-v 与 minimind-o

两仓与主仓同一作者、同一设计语言（手写、教学、单文件模型定义），HEAD 都停在 2026-10-27 的 `[fix] port main fixes`，比主仓 HEAD（2026-11）**滞后约一个月**。

**minimind-v（VLM，8,900★）**：定位「从 0 训练 65M 多模态 VLM」，README:36 明标「3 块钱成本 + 2 小时」，:43 给精确口径（2 小时=SFT 1 epoch 单 3090 实测；3 块钱=对应时段租卡成本）——贴文 L152 对 V 的一半 ✅。当前代 minimind-3v(65M)/minimind-3v-moe(200M-A65M)（2026-04-20，README:64-68 模型表）。结构（model_vlm.py）：VLMConfig 继承 MiniMindConfig（model_type "minimind-v"，:13-21）；视觉塔 = **SigLIP2 冻结**（SiglipVisionModel，P32/256×256，:39-59）；MMVisionProjector = LayerNorm+两层 MLP+GELU（:23-33，2026-04-20 changelog 加 LayerNorm 去 reshape 合并）；图像特征按 `<|image_pad|>`（id 12）占位 run **在 embedding 层拼接**（count_vision_proj，:75-96）；vision_proj 补 dummy 梯度保 DDP（:152，与主仓 MoE 空专家同款手法）。**口径诚实度示范**：README:342 主动拆解宣传语——「从 0 训练」指 VLM 本身（Projection 随机初始化 + LLM 首末层微调），LLM 主干基于主仓权重续训非从零；65M=可训练主干（LLM~64M+Proj~1M），SigLIP2 另有 ~95M 冻结，推理整机 ~160M dense/294M MoE。语言主干=主仓 llm_768.pth（:340）。

**minimind-o（Omni，2,787★，2026-05-01 建仓）**：Thinker–Talker 双路径端到端 Omni（文/音/图输入，文本+24kHz 流式语音输出），minimind-3o ~0.1B（115M 主干）/3o-moe 312M-A115M（README:80-90 模型表+changelog）。README 只标「mini 数据集单卡 3090 约 2 小时跑通」（:32,37），**未标 3 元**——贴文 L152「同样标称约 3 元、2 小时」对 O 是半对（⚠️）。结构（model_omni.py）：OmniConfig 带 talker 参数（4 层/768、audio_vocab 2112 即 Mimi 码本、spk_emb 192、bridge_layer=num_layers//2−1，:10-29，README:250 同述）；Thinker=主仓 LLM（别名 self.thinker，:110）；音频塔=SenseVoice-Small 冻结（funasr 加载，:123-135）；Talker=MTP 一次预测 8 层 Mimi codebook，TalkerHead/TalkerEmbedding 共享主体+rank256 轻量 adapter（:57-76，README:254 同述）；训练 loss=text CE + 8 层音频 CE 均值（stop token 额外加权 9 倍、即有效权重 10）+ aux（minimind-o/trainer/train_sft_omni.py:73-94），分阶段管线 t2a→a2a(audio_proj)→a2a 全参→i2t(vision_proj)（trainer/train.sh，mini 三步 ≈60+15+15min）；webui/web_demo.py 为 Flask+WebSocket 实时语音（VAD 打断）。附 arXiv 2605.03937 技术报告（README:238）。mini 数据集=「英文+无视觉」筛选，跑通链路但**不能复现中文语音能力**（README:301 诚实声明）。

**「port main fixes」内容（git show 实证，两仓同构四连击）**：①`fp16 attention overflow`——scores 先 `.float()` 再 softmax 防 fp16 溢出；②`top-1 router gradient`——MoE top-1 加 straight-through（即主仓 model_minimind.py:165-166 同款）；③`residual step order`——训练循环去 last_step 冗余 + 梯度累积边界补 `or step == iters`；④`port main fixes`——eval 脚本小修。**滞后证据**：两仓停在 10-27，主仓 11 月的 warmup off-by-one 修复（96de892）尚未下发；扩展仓的 model_minimind.py 是主仓的旧拷贝，但 attention 非 flash 路的 `.float()` 两边都有（主仓 ba10c4d 与扩展仓 dacc687/295d681 同日，见第 2 节）；初稿曾拿它当「双向代差」的例子，方向记反，主会话验收时更正——实证的代差只有 warmup off-by-one 这一处。

## 11. 贴文逐条核实账本

覆盖贴文 L9-104 全部涉及 MiniMind 的事实性说法 + L13/L152/L166/L171/L180/L183（同类项目 nanoGPT/OLMo/Pythia 等条目按任务书不收；「表格」字样与 LaTeX 渲染残渣非说法）。

| 贴文行 | 原说法（缩写） | 判定 | 证据锚 | 备注 |
|---|---|---|---|---|
| L9 | 3元/2小时/单3090训64M中文对话模型 | ✅ | minimind/README.md:664-667,678 | mini 数据实测 2.31h/3.0￥；「2小时」为取整口径 |
| L9 | 数据清洗→…→多轮工具RL 全部最简代码摊开 | ⚠️ | minimind/dataset/（仅 dataset.md+lm_dataset.py） | 训练链路✅；但清洗代码不在仓内，清洗只存在于 README 文字与成品数据集 |
| L9 | 十余个阶段 | ⚠️ | minimind/trainer/（ls 实证 9 个 train_*.py） | 算上 tokenizer/评测勉强 10，轻微夸大 |
| L11 | jingyaogong 2024-08-27 首次开源 | ⚠️ | minimind/README.md:238（更新日志最早条目）；GitHub API created=2024-07-27 | repo 建仓早一个月，8-27 为 README 自称的公开发布日 |
| L11 | Apache-2.0 | ✅ | minimind/LICENSE + README.md:2028-2030 | |
| L11 | 星标约6万以上（2026-11口径） | ⚠️ | GitHub API 主会话 2026-11-26 | 实际 71,389；「6万以上」仍真但数字过时保守 |
| L13 | 最小版本≈GPT-3 的 1/2700 | ⚠️ | 算术 64M/175B≈1/2734；主 README 无此表述 | 换算方向对；minimind-v README:37 自标 1/2600（65M） |
| L14 | 作者 i9-10980XE+128GB+8×3090 | ✅ | README.md:250-252 | |
| L14 | 对外按单卡 3090 估算 | ✅ | README.md:647-678 | 开销表全按单 3090 |
| L18 | Decoder-Only/Pre-Norm+RMSNorm/SwiGLU/RoPE+YaRN | ✅ | model_minimind.py:50-199 | |
| L18 | 配置对齐 Qwen3 生态，方便转 transformers/llama.cpp/ollama/vLLM | ✅ | convert_model.py:40-96；README.md:120-130 | 导出直接构造 Qwen3ForCausalLM 官方类 |
| L22 | minimind-3 64M 8层/768 8Q/4KV Dense | ✅ | README.md:608-614 | |
| L23 | minimind-3-moe 198M-A64M 4专家 top-1 | ✅ | README.md:610；model_minimind.py:41-42 | |
| L24 | minimind2-moe 145M 8/640 8/2 | ✅ | README.md:611 | |
| L25 | minimind2 104M 16/768 8/2 | ✅ | README.md:612 | |
| L26 | minimind2-small 26M 8/512 8/2 | ✅ | README.md:613 | |
| L27 | minimind-v1 108M 8/768 早期版本 | ✅ | README.md:143,198 | 已下线 |
| L28 | 词表 6400 | ✅ | model_minimind.py:18；train_tokenizer.py:9 | |
| L28 | 最大位置 32768 | ✅ | model_minimind.py:27 | |
| L28 | rope_theta 1e6 | ✅ | model_minimind.py:29 | |
| L28 | 全套超参写在 model_minimind.py 可直接改 | ✅ | model_minimind.py:12-45 | |
| L29 | MobileLLM「深而窄优于宽而浅」/d_model<512 吃亏 | ✅ | README.md:619-641（引 2402.14905；:632,:635） | |
| L30 | 主线 dim=768、8 层折中 | ✅ | README.md:621 | |
| L31 | MoE 比同尺寸 Dense 慢约 50%（分桶调度开销） | ✅ | README.md:599 | |
| L32 | Triton/DeepSpeed-MoE/Megatron 可加速；保留原生 PyTorch 普适性 | ✅ | README.md:599 | 项目自述取舍 |
| L37 | pretrain 权重存 pretrain_*.pth | ✅ | train_pretrain.py 保存逻辑；README.md:718 | |
| L38 | SFT 数据 14GB，更像 mid training | ✅ | README.md:535,736 | 736 为原话 |
| L39 | 黑盒蒸馏=对强模型输出 SFT（DeepSeek-R1/Qwen3 类信号） | ✅ | README.md:768-784（:771）；sft 合成源 qwen3-4b :462 | |
| L39 | 白盒蒸馏=CE 与 KL 加权组合 | ✅ | train_distillation.py:25-38,93,166-167 | αCE+(1-α)T²KL |
| L40 | LoRA 脱离 peft 手写 | ✅ | model_lora.py 全文；requirements.txt:36；全仓零 peft import | |
| L40 | CPU 上轻快跑完 | ✅ | README.md:799 | |
| L40 | 配套医疗/自我认知两类示例数据 | ✅ | README.md:812-824；train_lora.py:90 | |
| L41 | 2026-03 移除独立思考训练脚本 | ✅ | README.md:852-853,156；trainer/ 现状 | |
| L41 | 改由 chat_template+open_thinking 动态控制 | ✅ | tokenizer_config.json chat_template 末段；lm_dataset.py:214-218 | 开关在模板层 |
| L42 | 工具调用数据约 10 万条、qwen3-4b 采样 | ✅ | README.md:462,857 | |
| L42 | 覆盖约 10 个模拟工具 | ⚠️ | train_agent.py:34-41（6 个）；eval_toolcall.py:18-27（8 个） | README:857 自称约 10 个，与两处源码均不符；贴文忠实转述 README |
| L42 | OpenAI 风格消息格式 | ✅ | README.md:472-490；serve_openai_api.py:51-69 | |
| L47/L73 | PO 统一目标函数 | ✅ | README.md:949 逐字一致 | |
| L74 | DPO 静态偏好对离线、actor+ref 两前向、显存低、智力提升有限 | ✅ | train_dpo.py:72-75,176-181；README.md:994-996 | |
| L75 | PPO 在线采样+Critic+GAE；reward 上升缓慢；显存 1.5-2 倍 | ✅ | train_ppo.py:30-42,124-145；README.md:1135,1153 | |
| L76 | GRPO 组内平均 baseline 砍 Critic；reward 升到 4 左右；退化组 | ✅ | train_grpo.py:115-118；README.md:1165,1170,1189 | |
| L77 | CISPO=裁剪权重×log 概率；train_grpo.py 改 loss_type=cispo | ✅ | train_grpo.py:129-131,215；README.md:1203,1207 | 补充：默认值已是 cispo |
| L78 | InternLM2-1.8B-Reward 放同级目录 | ✅ | README.md:1041-1053；train_ppo.py:331 等 | 三脚本默认 ../../internlm2-1_8b-reward |
| L79 | 0.1B 数学题奖励稀疏→选连续稠密奖励非 0/1 | ✅ | README.md:1088-1094；trainer_utils.py:188-205 | clamp ±3 |
| L81 | Agentic RL 2026-03 新增 | ✅ | README.md:1213,158 | |
| L83 | train_agent.py + agent_rl(.jsonl/_math.jsonl) 带 gt | ✅ | README.md:526-548；lm_dataset.py:230-256 | math 版用于 RLVR |
| L84 | rollout 采一批算奖励更新策略；整条轨迹联合打分 | ✅ | train_agent.py:160-181,189-237 | |
| L85 | 奖励=答案命中+工具合法性+格式闭合+未完成惩罚+RM 分相加 | ⚠️ | README.md:1232（公式如此）；train_agent.py:189-237 | 源码为互斥双分支：RM 分仅无工具分支（:211-217）、GT 分仅有工具分支（:220-236） |
| L86 | 训推分离；本地或 SGLang | ✅ | rollout_engine.py:64-198；README.md:1241-1263 | 权重同步走磁盘 + /update_weights_from_disk |
| L87 | openrlhf/verl/slime 最小串联版；同步模式非异步 rollout buffer | ✅ | README.md:1263,1269-1276；train_agent.py:160-181 | 两层串行 for 实证同步 |
| L88 | Agent 85% vs SFT 60% | ✅ | README.md:1387-1433（17/20 vs 12/20） | 证据强度限制见第 8 节 |
| L90 | 20 道可验证数学工具题 | ✅ | README.md:1381-1433 | 测试集未随仓发布，不可一键复现 |
| L96 | 事实问答更不稳、幻觉更明显 | ✅ | README.md:1439 | |
| L97 | 「对齐税」+所有后训练模型共性 | ✅ | README.md:1441 | 原话吻合 |
| L98 | 与 baby-llama2-chinese/ChatLM 对比同量级正常 | ✅ | README.md:1443-1563（B68/D62/A61/C21） | LLM-as-judge 主观评测口径 |
| L100 | ModelScope gongjy/minimind-3 + HF Collection；PyTorch/transformers 双版本 | ✅ | README.md:275-277,1319,1341 | |
| L101 | 权重命名规则+MoE _moe 后缀 | ✅ | README.md:1327-1337 | |
| L102 | 三推理入口：eval_llm/web_demo(Streamlit)/OpenAI 兼容 API | ✅ | eval_llm.py；scripts/web_demo.py:10；serve_openai_api.py | |
| L103 | ollama run jingyaogong/minimind-3 或 vllm serve | ✅ | README.md:301,303 | |
| L104 | 并非所有实验分支权重持续公开 | ✅ | README.md:1321 | |
| L152 | MiniMind-V/O 同样标称约 3 元 2 小时 | ⚠️ | minimind-v/README.md:36（3元+2小时✅）；minimind-o/README.md:32,37,301 | O 只标「约 2 小时」，无 3 元标称 |
| L166 | 明确坚持纯 PyTorch 手写，不引入 RL 框架依赖 | ✅ | trainer/ imports 全查；requirements.txt:36 | 备注：requirements.txt:25 残留 trl==0.13.0 但全仓零 import |
| L171 | 权重转 GGUF 给 llama.cpp | ✅ | README.md:1749-1773 | 转换脚本在 llama.cpp 侧，本仓不附 |
| L180 | DPO/GRPO/CISPO/Agent 四个脚本 | ⚠️ | minimind/trainer/（ls） | 实际四脚本=dpo/ppo/grpo/agent；CISPO 是 train_grpo.py 内 loss_type 非独立脚本，且漏了 PPO |
| L183 | 2026-03 移除独立思考脚本（版本迭代快提醒） | ✅ | README.md:852-853 | 与 L41 同源重复 |

**统计**：共 65 条。✅ 56 · ⚠️ 9 · ❌ 0 · ❓ 0。

**Top 5 勘误**（按对读者的误导风险排序）：
1. **L85 奖励「五项相加」掩盖了互斥双分支**——RM 分与 GT 命中分永不同时出现（train_agent.py:204-236）；照着「五项相加」去改 reward 会直接写错。
2. **L42/README「约 10 个模拟工具」与源码不符**——训练环境 6 个、评测环境 8 个，且两套 mock 语义不一致（训练时间固定 2025-03-07、评测取实时）。
3. **L180「CISPO 脚本」不存在**——CISPO 是 train_grpo.py 的 loss_type 配置项（默认值即 cispo），真正的第四个 RL 脚本是 PPO。
4. **L152 对 minimind-o 的「3 元」标称为过度泛化**——O 仓 README 只承诺「约 2 小时」（且 mini 数据=英文+无视觉，跑通链路≠复现中文语音能力）。
5. **L9「数据清洗…摊开」口径**——清洗方法论只在 README 文字里，仓内零清洗代码，复现者拿到的是成品 jsonl。

## 12. D1-D14 定位表

按 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md` 的 14 维框架定位。**先亮底牌：MiniMind 不是 agent harness，是训练基座/教材**——D3/D4/D5 等 harness 维度它只有「给被训模型用的最小环境」，审计按「它作为 agent 方法论样本能提供什么」来定位，不按产品要求苛责。

| 维度 | MiniMind 的选择 | 锚 | 定位 |
|---|---|---|---|
| D1 定位边界 | job=「教会人 LLM 全链路」，非自动化任务执行；无任务过滤概念 | README.md:120-130 | 教学仓，D1 不适用其原意 |
| D2 模型推理 | 单一 64M/198M 模型；温度/top_p 手写在 generate 里；无路由 | model_minimind.py:260-293 | 无多尺寸混用 |
| D3 Loop/Harness | 唯一 loop=rollout_single 的最多 3 轮工具循环；无上下文管理/压缩/断点（训练续训除外） | train_agent.py:96-158 | **教学级 agent loop，非生产 harness** |
| D4 工具层 | 6 个 mock 工具、schema 手写 JSON、无 MCP；工具定义即上下文（挂 system 模板） | train_agent.py:34-58；chat_template | 原生私有格式（Qwen 风格） |
| D5 记忆 | 无跨会话记忆；轨迹=单条 packed 序列 | train_agent.py:241-268 | 不适用 |
| D6 规划分解 | 无显式规划；「思考」由 open_thinking 开关控制且 agent RL 时 90% 关闭 | train_agent.py:398 | 反例样本：小模型上思考×工具不稳定（README:918） |
| D7 多 agent | 单 agent 单环境 | — | 不适用 |
| D8 安全 | 无权限层；工具为静态 mock 故无真实攻击面；正则解析 tool_call JSON 容错 | train_agent.py:71-93 | 教学取舍可接受 |
| D9 数据底座 | 无 RAG；gt 硬校验（数字容差/子串）是唯一「检索」 | train_agent.py:184-187 | RLVR 路线 |
| D10 开发流程 | 无测试套件；eval_toolcall=交互式脚本非 CI；但 README 诚实度高（自曝 reward hacking/对齐税/随机下界） | eval_toolcall.py:227；README.md:1341,1441,1622 | 教学仓典型 |
| D11 评测 | 客观=lm-eval 七件套（附 stderr 分辨率表）；主观=GPT-5.4 Thinking 裁判；轻 agent=20 题自建（未随仓发布） | README.md:1600-1655,1381-1433 | 评测自省意识强于多数同规模项目 |
| D12 框架选择 | 极端自研（手写 generate/LoRA/RL loss），rollout 引擎留了 SGLang 接口 | rollout_engine.py:99-224 | 教材属性决定；与 D12 书籍推荐（框架优先）相反但目的不同 |
| D13 部署运维 | 断点续训/原子写检查点/跨卡 step 换算齐备；SGLang 同步失败 raise 无重试 | trainer_utils.py:89-184；rollout_engine.py:175-194 | 训练侧运维>服务侧 |
| D14 落地形态 | 个人学习/课程设计；商用需自担（Apache-2.0 允许） | LICENSE | 非产品 |

**三判断**：采用（当 agent 框架用）=不合适；集成（借模块）=合适——rollout_engine.py 抽象、chat_template 的 tool 格式、marker 技巧、双分支奖励都是可直接搬的部件；学习价值=极高——它是少数能逐行读完的「多轮工具 RL」端到端实现。

## 13. 对 Agent 方法论的启示

**可迁移机制（按含金量排序）**：
1. **环境观测与模型行为的 loss 边界（marker 技巧）**——工具回包 token 必须进上下文、不能进 loss，train_agent.py:140-154 用「尾部插唯一标记→重渲染模板→diff 出观测段→mask=0」实现。任何自建多轮 agent RL 的人都绕不开这个问题，这是最干净的最小解。
2. **可验证奖励的优先级设计**——GT 命中分单项上限 2.5 居首，tool 对齐分是「gap=0 才 +0.5、否则每差一个 −0.5」（train_agent.py:228-233）：满额命中 gt 的收益高于只把工具数对齐，「答对」优先于「调了工具」。注意它并不直接压制「为调工具而调工具」——多余调用的扣分是线性的，且两分支互斥使 RM 分与 GT 分不可兼得（初稿写「±0.5 封顶」有误，主会话验收时更正）。与 PPO/GRPO 侧的 RM 连续分（模型太小 0/1 稀疏）形成两条互补哲学。
3. **训推分离的最小抽象**——RolloutEngine 两方法接口（rollout+update_policy）+ 两实现（torch/sglang），权重同步=save_pretrained+HTTP update_weights_from_disk（rollout_engine.py:50-198）。不到 200 行讲清 verl/OpenRLHF 用一整套系统做的事。
4. **组内基线消 Critic**——GRPO 组内归一化直接复用在轨迹级标量上（train_agent.py:309-312），64M 模型跑 RL 的显存可行性前提。
5. **模板即 mask/模板即开关**——chat_template 一个字符串同时决定 tool 注入格式、think 开关、SFT label 区间（lm_dataset.py:68-107），单一权威源避免训练/推理格式漂移。

**反模式警示（作者自己踩坑并记录的）**：
- 小模型上「思考×工具调用」同开不稳定，缺联合蒸馏样本（README:918），agent RL 干脆 thinking_ratio=0.1——**复杂 agent 行为要靠数据先教，RL 只负责选择放大**。
- 对齐税：单项 RL 拉高、通用性下降，且转 transformers 发布时明确存在 reward hacking（README:1441,1341-1343）。
- 退化组：小模型组内全对/全错→优势归零（README:1170）——组大小与任务难度的匹配是 GRPO 类算法的实操关键。
- README:995「ref 预缓存」与源码不符——**文档漂移连最细致的教学项目也难免**，引用任何项目文档都应回源码。

**局限与风险**：环境是静态字典（时间恒为 2025-03-07），学到的「工具使用」是格式与流程，不是真实世界的 API 能力；轨迹级均匀 credit（无过程奖励）在 3 轮短轨迹上可行，长轨迹会稀释信号；两层串行 for 的同步 rollout 在批量场景吞吐不可用（作者自认非异步 buffer，README:1263）；20 题自建测试未随仓发布，85%/60% 不可一键复现。

**未覆盖清单（如实声明）**：README_en.md（153KB 英文版）未逐行核，假定与中文版同代；images/ 目录图未读；ModelScope/HF 权重实际存在性（外部站点，不联网未验）；ollama/vllm/llama.cpp/MNN 实机运行未验证（不构建不跑训练）；minimind-v 的 train_pretrain_vlm.py/train_sft_vlm.py 仅读 diff 未逐行；minimind-o 的 model_omni.py 仅读前 150 行、omni_dataset.py/eval_omni.py 未读；讲透minimind/ DeepWiki 53 页仅抽查 3 页（5.6/6.4/6.5），其余页未逐一对照——抽查发现的差异见回执。

## 验收记录（主会话 glm-5.4，2026-11-26 21:0x）

- **篇幅**：去锚正文（不计空格、去代码块、去行号锚与表格符号）27,322；全文 342 行。工人自报 22,452 是更严的口径（连表格一并去除），两者不矛盾。
- **锚**：唯一带行号锚 173，机械扫描（文件存在 + 行号界内）0 坏。
- **抽验**：约 150 处源码 / README 锚逐条对读——`train_agent.py` 的 :34-58、:85-93、:96-181、:184-237、:241-268、:309-328、:346-359、:369-398 全部关键段；train_dpo / train_grpo / train_ppo / train_distillation / train_lora / model_lora / model_minimind / lm_dataset / trainer_utils / rollout_engine / eval_toolcall / train_tokenizer / convert_model / serve_openai_api / model_vlm / model_omni / train_sft_omni 的被引区间；minimind README 约 100 处、minimind-v / minimind-o README 被引各行；三仓 `git log -S`。WEATHER_DATA 15 城、trainer/ 9 个 train_*.py、全仓 22 个 .py 均复数属实。
- **工人纪律**：transcript 317 行，工具调用 Read 32 / Bash 21 / Write 1 / Edit 15；零网络、零安装、零子代理。
- **更正清单**（均已就地改写，正文留「主会话验收时更正」标记）：
  1. §7.3 无 tool_call 分支：答案长度下界是 5 不是 20（`train_agent.py:205`）；response 里没有 `</think>` 时，think 长度分与闭合分都不计，不是 −0.5（:206-209）。
  2. §7.3 与 §13 启示 2：tool 对齐分不封顶——gap=0 才 +0.5，否则 −0.5×gap，只有总分 clip 到 ±3（:229、:236）；启示 2 里「直接抑制为调工具而调工具」相应降调为静态推断。
  3. §2 与 §10：attention `.float()` 修复方向记反——主仓 `ba10c4d`（2026-09-20）已带，扩展仓 `dacc687` / `295d681` 是同日下发；实证的代差只剩 warmup off-by-one 一处。
  4. §6 DPO：β=0.15 与「建议<=5e-8避免遗忘」出自 `train_dpo.py:144` / `:128` 的 argparse 默认值与 help，README 无此句。
  5. 锚与计数小修：minimind-3 发布日期在 README:136（132 是标题行）；HF Collection 在 README:1341（275-277 是 ModelScope 下载与 git clone）；账本 L11 行与 stop token 权重的出处写全路径；`train_agent.py` 484 行；mermaid 标记写成字面量；stop token 权重写成「额外 9 倍、即 10」；共同项写成「每差 1 个扣 0.5」。
- **GitHub 元数据复测**（验收时点）：minimind 71,424★ / minimind-v 8,901★ / minimind-o 2,788★。卡内 71,389 / 8,900 / 2,787 是工人写作时点的数字，同日漂移，未改。
- **未做**：未运行任何训练或推理；README_en.md 与 minimind-v / minimind-o 的训练脚本未逐行核（与工人「未覆盖清单」一致）；贴文账本 65 条里对回贴文原文抽读了 ⚠️ 9 条与 ✅ 约 15 条，其余按证据锚抽验。
