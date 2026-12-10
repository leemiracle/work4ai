# MiniMind 详解与同类项目全景（第三方贴文原文，未核实）

> **来源与性质**：用户于 2026-11-26 20:03 粘贴给主会话的第三方文章（另一个 AI agent 的回答），原文逐字保存，未做任何核实或改写。
> 首行（用户原话）：融合以下项目及资源等等的深入研究： MiniMind 详解与同类项目全景
> 用途：作为「待核实原料」——文中每条事实性说法都要回源码 / README / 权威来源核实后才能引用；主会话已核过的几条写在文末「主会话预核」。

融合以下项目及资源等等的深入研究： MiniMind 详解与同类项目全景

MiniMind 是把"从零训练一个大语言模型"压到最便宜、链路最完整的中文开源教学项目‌——3 元成本、2 小时、单张 3090，就能训出一个 64M 参数的中文对话模型；它真正的价值不在于模型好不好用，而在于把数据清洗、预训练、SFT、LoRA、DPO、GRPO/CISPO、多轮工具调用 RL 这些平时只藏在大厂内部的东西，全部用最简 PyTorch 代码摊开给人看。同类项目可按"教学型—完全开放型—只开权重型—框架型"四档对照，下面先拆 MiniMind，再列全景。

一、MiniMind 是什么：3 元、2 小时、单卡训出 64M 中文小模型
项目由 GitHub 用户 ‌jingyaogong‌ 于 2024 年 8 月 27 日首次开源，采用 ‌Apache-2.0‌ 许可，星标约 6 万以上（2026 年 11 月口径）。
主线最小版本体积约为 GPT-3 的 ‌1/2700‌，目标是"让普通个人 GPU 也能完整复现一次训练"。
作者自己的机器是 i9-10980XE + 128GB 内存 + ‌8 张 RTX 3090‌，但对外演示一律按单卡 3090 估算。
它的定位很明确：不是能用的产品模型，而是‌能教会你"token 怎么变成 loss、loss 怎么变成一句人话"的教学代码库‌。
模型家族：Dense 64M 与 MoE 198M-A64M 两条线

当前主线是 minimind-3，结构为 Decoder-Only，采用 Pre-Norm + RMSNorm、SwiGLU 激活、RoPE 位置编码并支持 YaRN 外推，配置刻意向 Qwen3 生态对齐，方便后续转到 transformers、llama.cpp、ollama、vLLM。

表格
模型    参数    层数 / d_model    Q 头 / KV 头    备注
minimind-3    64M    8 / 768    8 / 4    Dense 主线
minimind-3-moe    198M（激活 64M）    8 / 768    8 / 4    4 专家 top-1 路由
minimind2-moe    145M    8 / 640    8 / 2    历史版本
minimind2    104M    16 / 768    8 / 2    历史版本
minimind2-small    26M    8 / 512    8 / 2    历史版本
minimind-v1    108M    8 / 768    —    早期版本
词表 6400、最大位置 32768、rope_theta 1e6，全套超参写在 model/model_minimind.py 里，可直接改。
选型上作者参考了 MobileLLM 的结论：小模型里"深而窄"通常优于"宽而浅"，但 d_model 低于 512 会明显吃亏。
所以主线取了 dim=768、8 层这个折中点——更浅训得快，dim 又不至于小到模式崩溃。
MoE 那条线的实话是：4 专家 top-1 在当前原生实现下反而比同尺寸 Dense 慢约 ‌50%‌，因为分桶调度开销重。
想加速得上 Triton 自定义 kernel 或 DeepSpeed-MoE、Megatron-LM，但那就违背了项目"保留原生 PyTorch 普适性"的初衷。
训练链路：从预训练到 Agentic RL 的十余个阶段

这是 MiniMind 真正的核心资产——它把一条完整后训练流水线拆成了逐段可跑的脚本，放在 trainer/ 目录下。

预训练‌（train_pretrain.py）：本质是让模型学会高质量"词语接龙"，权重存为 pretrain_*.pth。
全参 SFT‌（train_full_sft.py）：当前 SFT 数据体量已达 ‌14GB‌，作者认为它更像一次 mid training，而不只是格式对齐。
知识蒸馏‌（train_distillation.py）：黑盒蒸馏就是对着强模型输出做监督微调，例如拿 DeepSeek-R1 或 Qwen3 的高质量回答当信号；白盒蒸馏则额外拟合教师的 token 分布，损失为 CE 与 KL 的加权组合。
LoRA‌（train_lora.py）：脱离 peft 从零手写，CPU 上也能轻快跑完，配套医疗、自我认知两类示例数据。
工具调用与自适应思考‌：2026 年 3 月起移除了独立的思考模型脚本，改由 chat_template 加 open_thinking 开关动态控制"是否显式输出思考过程"。
工具调用数据集约 ‌10 万条‌，由 qwen3-4b 采样生成，覆盖约 10 个模拟工具（查时间、算数、查天气等），统一走 OpenAI 风格的消息格式。
强化学习：DPO、PPO、GRPO、CISPO 的统一视角

作者把四种算法收进一个统一目标函数来讲，这是全仓库最值得看的一节：

\mathcal{J}_{PO} = \mathbb{E}_{q \sim P(Q),\, o \sim \pi_\theta(\cdot \mid q)} \left[ \Phi(r_t, A_t) - h(\text{KL}_t) \right]
J
PO
    ​

=E
q∼P(Q),o∼π
θ
    ​

(⋅∣q)
    ​

[Φ(r
t
    ​

,A
t
    ​

)−h(KL
t
    ​

)]
区别只在于"策略项怎么算、优势项从哪来、KL 怎么约束"这三件事的不同设计。
DPO‌：用静态偏好对做离线优化，只需 actor 与 ref 两个前向，显存低、收敛稳，但对"能不能做对题"的智力提升有限。
PPO‌：必须在线采样，配 Critic 与 GAE；作者实测 reward 上升缓慢、显存约为单网络的 1.5–2 倍。
GRPO‌：用组内平均奖励当 baseline，砍掉 Critic，reward 稳定升到 ‌4 左右‌，但小模型上容易出现"退化组"导致学习信号归零。
CISPO‌：只把 ratio 从硬裁剪改成"裁剪权重 × log 概率"，让梯度不被截断，实现上只是 train_grpo.py 里把 loss_type 改成 cispo。
奖励模型用的是 ‌InternLM2-1.8B-Reward‌，需放在项目同级目录下。
作者特别提示：0.1B 级模型在数学题上会遇到严重的奖励稀疏，所以刻意选连续稠密的奖励信号，而不是 0/1 的规则奖励。

Agentic RL‌ 是 2026 年 3 月新增的重头戏，也是全仓库最"大厂味"的一段。

新增 train_agent.py，数据为 agent_rl.jsonl / agent_rl_math.jsonl，每条样本带 gt 作为最终校验目标。
优化对象从单轮回答变成整条轨迹：rollout 采一批、算奖励、更新策略，奖励对整条轨迹联合打分。
奖励由答案命中、工具调用合法性、格式闭合、未完成惩罚与奖励模型分数相加而成，属于"延迟结算"。
支持训推分离：训练侧管参数更新，rollout 侧管高吞吐采样，可以本地生成，也可以交给 SGLang 起服务。
作者自评这是 openrlhf、verl、slime 那类框架的"最小串联版"，目前仍是同步模式，还不是异步 rollout buffer。
实测结果：Agent 权重在工具任务上 85%，SFT 只有 60%

官方用 20 道可验证的数学工具题做对比，结论很直观。

表格
权重    通过数    通过率
minimind-3（full_sft）    12 / 20    60%
minimind-3（agent）    17 / 20    85%
提升换来的是代价：agent 权重在事实性问答上更不稳、幻觉更明显，出现了典型的"单项拉高、通用性下降"。
作者称之为‌对齐税‌，并指出这是所有后训练模型的共性问题，不是 MiniMind 独有。
在与 baby-llama2-chinese、ChatLM-mini-Chinese 等同伴的对比里，MiniMind 的表现属于同量级里正常水平，谈不上碾压。
交付物：权重、数据、接口与第三方框架适配
权重同时发布在 ModelScope（gongjy/minimind-3）与 Hugging Face 的 MiniMind Collection，分 PyTorch 版与 transformers 版。
命名规则清晰：pretrain_{hidden}.pth、full_sft_{hidden}.pth、dpo_、ppo_actor_、grpo_、agent_、lora_xxx_，MoE 版本追加 _moe 后缀。
推理入口三种：eval_llm.py 命令行、scripts/web_demo.py 的 Streamlit 界面、以及 OpenAI 兼容 API。
第三方框架直接可用：ollama run jingyaogong/minimind-3 或 vllm serve 即可。
作者提醒：并非所有实验分支（DPO、PPO、GRPO、CISPO、Agent、LoRA）的权重都会持续同步公开，权重以实际 Release 为准。
二、同类项目全景：七类可对照的对象

MiniMind 不是孤例，它站在一条很长的谱系上——上游是 Karpathy 系极简代码，平行是各类中文复现项目，下游是只给权重的工业小模型。按"你能拿到什么"分成七类，选起来最清楚。

第一类：极简教学型（Karpathy 系）

这一类共性是：代码极短、只求讲清原理、几乎不断更新迭代。

Andrej Karpathy 的 ‌nanoGPT‌：极简 GPT-2（约 124M）复现，纯 PyTorch，MIT 许可，是无数人读的第一个训练脚本。
nanochat‌：同一作者 2025 年的作品，把 tokenizer 训练、预训练、SFT、RL、评测、推理全塞进一个仓库，只有一个 --depth 旋钮；runs/speedrun.sh 在 8×H100 上约 4 小时跑完，成本约 ‌100 美元‌。
llm.c‌：纯 C/CUDA 训练 GPT-2，不依赖 PyTorch，用来理解底层算子。
llama2.c‌：单文件 C 语言推理，把"模型就是一个文件"这件事讲透。
micrograd / makemore‌：更基础的教学项目，从反向传播讲到字符级语言模型，适合零起点。
第二类：中文从零训练的小模型复现项目

这一类是 MiniMind 最直接的同类，都在解决"中文语料 + 单卡 + 全流程"。

baby-llama2-chinese‌：24G 单卡从头预训练加 SFT，得到一个能流畅中文问答的小 Llama2，后续还补了 LoRA 与 LongBench 评估。
ChatLM-mini-Chinese‌：约 0.2B 的中文对话模型，同样走"从零训练"路线，常被拿来与 MiniMind 对照。
面壁智能‌ 的 ‌MiniCPM‌：把这套思路做成了产品级权重，1B～4B 系列在端侧口碑很好。
另有一条支线是中文轻量预训练模型（如华为 MiniRBT、二郎神等 BERT 系小模型），但它们走的是编码器路线，不做对话生成。
判断差异很简单：要‌会聊天的生成模型‌看前三个，要‌分类、抽取、打标签‌看最后一条。
第三类：完全开放的预训练项目（权重、数据、代码、日志全放）

如果你的目的是"复现一次真正的大模型预训练"，这一类比 MiniMind 更接近工业现场。

OLMo 2‌（艾伦人工智能研究所）：7B 与 13B，训练 ‌5T token‌，权重、数据、代码、配方、中间检查点与指令模型全部公开，并配套 OLMES 评估体系。
LLM360 / Amber‌：7B 模型，把权重、代码、检查点、训练日志、数据一起放出来，是"完全开放"的最早实践之一。
MAP-Neo‌：7B，配套 ‌4.5T token‌ 的语料与完整训练日志。
EleutherAI 的 ‌Pythia‌：70M～12B 共 154 个检查点，专门给"研究训练过程中的能力演化"用。
SmolLM2‌（Hugging Face）：135M / 360M / 1.7B 三档，公开数据配方，是可复现的现代小模型基线。
TinyStories‌（微软）：用合成的超简单英文故事训小模型，证明了小模型也能写出语法通顺的长文。
第四类：只开权重、不开训练过程的工业级小模型

这些不是教学项目，而是可以直接拿来微调、蒸馏或落地的权重。

表格
模型    出品方    规模档位    特点
TinyLlama    社区    1.1B    3T token 训练，小模型里的经典基线
MobileLLM    Meta    125M–1.5B    提出"深度优于宽度"结论
Qwen3    阿里    0.6B 起    中文小尺寸首选之一
Gemma 3    谷歌    270M 起    官方面向端侧与微调场景
Phi 系列    微软    数亿至数十亿    小参数量高数据质量路线
Llama 3.2    Meta    1B / 3B    端侧轻量权重
Llama 这条线可以理解为"上游原料"：MiniMind 的很多结构设计、数据组织方式都参照了这一类开源权重。
它们的共同缺陷是训练过程不透明——你拿到的是结果，看不到数据配方与中间状态。
第五类：视觉与多模态小微模型
MiniMind-V / MiniMind-O‌：同一作者的视觉与 Omni 扩展版，同样标称约 3 元、2 小时可复现。
nanoVLM‌（Hugging Face）：教学用从零训练视觉语言模型，思路与 MiniMind-V 高度相似。
SmolVLM‌、‌Moondream‌、‌MiniCPM-V‌：三类可直接用的轻量 VLM，适合端侧。
Qwen2.5-VL 3B‌：中文场景下轻量多模态的常用选择。
这些模型的视觉塔通常用 CLIP 或 SigLIP 这类编码器，所以理解 CLIP 是看懂它们的必要前提。
第六类：训练与强化学习框架

MiniMind 是"自己手写一切"，这一类则是"把工程问题交给框架"。

Megatron-LM‌、‌DeepSpeed‌、‌FSDP‌、‌torchtitan‌：分布式训练与张量并行。
picotron‌（Hugging Face）：极简的 3B 四维并行训练代码，介于教学与工业之间。
LitGPT‌：把预训练到微调的脚本打包成套。
OpenRLHF‌、‌verl‌、‌slime‌、‌TRL‌：强化学习后训练框架，正是 MiniMind 的 Agentic RL 想对标的东西。
LLaMA-Factory‌、‌Unsloth‌：偏微调场景，前者胜在覆盖面、后者胜在速度与显存优化。
值得一提的是：MiniMind 明确坚持纯 PyTorch 手写，不引入这些依赖，这正是它能当教材的原因。
第七类：端侧推理与部署栈

训完之后要跑起来，这一层决定你的模型能不能进手机和电脑。

llama.cpp‌：MiniMind 权重会转成 GGUF 交给它，是端侧部署的事实标准。
Ollama‌：一条命令即可拉起本地对话，门槛最低。
vLLM‌、‌SGLang‌：高吞吐服务端推理，前者重调度、后者重多轮与结构化输出。
MLC-LLM‌、‌ONNX Runtime GenAI‌、‌ExecuTorch‌：覆盖手机与嵌入式。
LM Studio‌ 这类桌面软件则把上面几步封装成了图形界面。
怎么选：按目的对号入座
想弄懂训练原理‌：MiniMind 或 nanoGPT 起步，前者覆盖中文与全套后训练，后者代码最短。
想完整复现一次预训练‌：看 OLMo 2、LLM360、MAP-Neo，它们连日志和数据都给。
想直接落地一个小模型‌：取 Qwen3-0.6B、Gemma 3 270M、MiniCPM 这类现成权重，别自己从零训。
想练强化学习后训练‌：MiniMind 的 DPO/GRPO/CISPO/Agent 四个脚本加 verl、OpenRLHF 对照看，效率最高。
想链式落地到手机‌：走 llama.cpp / GGUF 这条线，配合 MLC-LLM 或 ExecuTorch。

MiniMind 属于迭代很快的个人项目，模型配置、脚本命名与数据集结构在 2025—2026 年间改动过多次（例如 2026 年 3 月移除独立的思考训练脚本），具体参数请以你 clone 到的 README 与代码为准；同类项目的星标数、许可与版本也会变动，商用前请逐个核对仓库 LICENSE。

如果你有明确用途——比如是课程设计、垂直领域微调，还是想复现某篇论文的训练配方——告诉我方向，我可以把对应的那一类再往下拆到具体脚本与数据准备步骤。
