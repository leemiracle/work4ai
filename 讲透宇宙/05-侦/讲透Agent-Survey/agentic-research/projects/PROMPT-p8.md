你是技术深读写手。任务：对 MiniMind 项目做一次**详解卡**（源码级），并把一篇第三方贴文对 MiniMind 的说法**逐条核实成账本**。读者是研究 agent 方法学、要给小模型做训练底座选型的工程师——他们要带源码证据的判断。

## 输入（路径均已核实存在；子路径请先 ls 再用）

**贴文原文（待核实原料，不是事实来源）**：`/usr-data/data2/aiplus/agentic-books/projects/source-minimind-article-20261126.md`（185 行；正文在第 7-185 行，下文用「贴文 L12」指该文件行号）。它是另一个 AI agent 的回答，未经过核实；里面的「表格」字样、LaTeX 碎片（`J PO =E …`）是渲染残片，不算事实性说法，账本不收。**任何一条说法，没在源码 / README / 下面的主会话预核数据里找到证据之前，一律不得写进详解正文。**

**主仓（只读）**：`/usr-data/data2/repos/agent-repos/jingyaogong/minimind`（HEAD `96de892`，2026-11-26 16:55 +0800，分支 master；49 个受管文件，其中 22 个 py）。根目录先 `ls`。22 个 py 文件行数：dataset/lm_dataset.py 260 · eval_llm.py 99 · model/model_lora.py 70 · model/model_minimind.py 292 · scripts/chat_api.py 46 · scripts/convert_model.py 144 · scripts/eval_toolcall.py 241 · scripts/serve_openai_api.py 277 · scripts/web_demo.py 425 · trainer/rollout_engine.py 224 · trainer/train_agent.py 484 · trainer/train_distillation.py 242 · trainer/train_dpo.py 220 · trainer/train_full_sft.py 166 · trainer/train_grpo.py 321 · trainer/train_lora.py 180 · trainer/train_ppo.py 442 · trainer/train_pretrain.py 165 · trainer/train_tokenizer.py 189 · trainer/trainer_utils.py 244。
`README.md` 约 2030 行，按节读（行号为 `#` / `##` / `###` 标题所在行）：项目介绍 108（已发布模型列表 132，更新日志 148）· 快速开始 245（CLI 推理 280，第三方推理框架 297）· 模型训练 306 · 数据介绍 400（Tokenizer 402 / Pretrain 429 / SFT 454 / RL 数据 492 / 数据集 515）· 模型 585（结构 587 / 模型配置 617）· 实验 645（训练开销 647；预训练 706 / SFT 734 / KD 768 / LoRA 793 / 工具调用 & 自适应思考 850（Tool Calling 855，Adaptive Thinking 892）/ 强化学习 920（PO 统一视角 943；RLHF 977（DPO 983）；RLAIF 1007（PPO 1114 / GRPO 1155 / CISPO 1193 / Agentic RL 1209）；RL 小结 1302））· 训练结果开源 1317 · 评估 1347（RL 模型对比 1349；测试1 主观问答 1359；测试2 轻 Agent 任务对比 1381；综合评价1 1435；与其他模型对比 1443；RoPE 外推 1567；客观评测 1600）· 模型转换 1661 · API 服务 1667 · 引用 2014 · 许可 2028。另有 `README_en.md`（只在中文表述有歧义时对照）。

**扩展仓（只读）**：`/usr-data/data2/repos/agent-repos/jingyaogong/minimind-v`（HEAD `041d528`，2026-10-27；34 文件 / 11 py）与 `/usr-data/data2/repos/agent-repos/jingyaogong/minimind-o`（HEAD `b5d1bc1`，2026-10-27；79 文件 / 10 py）。两者最新提交都是「port main fixes」，与主仓有版本差。

**已有知识产物（DeepWiki 页，他人先前生成，可作导航，可能与当前源码有版本差，结论必须回源码核实）**：`/data/usershare/ai/work4ai/讲透minimind/minimind/deepwiki/INDEX.md`（56 页）、`/data/usershare/ai/work4ai/讲透minimind/minimind-v/deepwiki/INDEX.md`（23 页）、`/data/usershare/ai/work4ai/讲透minimind/minimind-o/deepwiki/INDEX.md`（22 页）。按需读其中 2-5 页帮助定位即可，不要通读。

**审计框架速查表**：`/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14，每维一句定义）。

**主会话预核数据（GitHub API，2026-11-26 直连取得；可直接引用，锚写「GitHub API（主会话 2026-11-26 核实）」）**：
- jingyaogong/minimind：created_at `2024-07-27T04:34:12Z`；71,389 stars / 9,263 forks；pushed_at `2026-11-26T08:55:11Z`；license Apache-2.0；size 39,574 KB；简介「两小时从 0 训出你的 64M 大模型」。
- jingyaogong/minimind-v：created_at `2024-09-11T05:53:54Z`；8,900 stars；pushed_at `2026-10-27T07:03:19Z`；Apache-2.0；简介「Train a 65M-parameter VLM from scratch in just 2h」。
- jingyaogong/minimind-o：created_at `2026-05-01T04:20:16Z`；2,787 stars；pushed_at `2026-10-27T07:03:18Z`；Apache-2.0；简介「A 0.1B Omni model trained from scratch, capable of listening, speaking, and seeing」。
- 贴文对**其他项目**（nanoGPT、OLMo 2、Pythia 等）的描述不在本任务范围，账本不收。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p8-minimind-deepdive.md`。**先写第 0 节与各节占位标题并落盘，再开始深读**；之后每写完一节立即追加写盘（防中断丢稿）。

0. **头部**：一句话定位；版本口径（主仓 / 扩展仓 HEAD 与日期）；核实图例（✅ 属实 / ⚠️ 部分属实或已过时 / ❌ 不属实 / ❓ 本地证据不足未核实）；「短名 → 全路径」对照表（如 `minimind/trainer/train_agent.py` 指 `/usr-data/data2/repos/agent-repos/jingyaogong/minimind/trainer/train_agent.py`）。
1. **项目画像**：定位、体量、成熟度信号；**模型家族表**——贴文 L22-27 的五行逐格核（模型名 / 参数量 / 层数 / d_model / Q 头 / KV 头 / 备注），以 README「已发布模型列表」「模型配置」与源码默认配置为准，多出的或已下线的模型照实列。
2. **模型结构（源码级）**：`model/model_minimind.py` 通读——配置数据类各字段默认值、注意力（GQA 怎么实现）、RoPE / YaRN、FFN、MoE 路由（若有）、前向里的关键取舍；贴文 L28-L32（词表 6400、最大位置 32768、rope_theta 1e6、「深而窄」「MoE 比同尺寸 Dense 慢约 50%」）在这里核。
3. **数据体系**：tokenizer 训练与规格、pretrain / SFT / RL / 工具调用 / agent 各类数据的格式与规模（README 400-585 + `dataset/lm_dataset.py`），样本长什么样、loss mask 怎么做。
4. **训练链路上半段**：预训练 → 全参 SFT → 知识蒸馏 → LoRA。每段：做什么、关键实现（优化器 / 学习率调度 / warmup / 梯度累积 / DDP 等以源码为准）、典型命令与开销（README 647-850）、源码里值得学的写法与坑。贴文 L37-L40 在这里核。
5. **工具调用与自适应思考**：贴文 L41-L42；`scripts/eval_toolcall.py` 通读；chat_template 与 open_thinking 开关在源码的落点。
6. **RL 四算法**：README 943-977 的 PO 统一视角（把公式用 LaTeX 重写并解释符号）；`train_dpo.py` / `train_ppo.py` / `train_grpo.py` 通读——目标函数怎么落地、KL 项、优势估计、裁剪与 `loss_type=cispo` 分支、奖励模型怎么接。贴文 L74-L79 在这里逐条核（含「PPO 显存约 1.5-2 倍」「GRPO reward 升到 4 左右」「InternLM2-1.8B-Reward」「稠密奖励」）。
7. **Agentic RL（本卡最重要的一节）**：`trainer/train_agent.py` 与 `trainer/rollout_engine.py` 通读。讲清：一条轨迹怎么采样（多轮工具调用循环的停止条件 / 最大轮数 / 工具环境怎么模拟）、**奖励怎么算**（各分项、权重、谁对谁打分、最终 `gt` 校验怎么用）、整条轨迹的 credit assignment（优势怎么分到 token）、与 `train_grpo.py` 共用与不同的部分、训推分离（torch rollout vs SGLang rollout）在代码里的接口、同步模式的瓶颈。贴文 L81-L87、L88-L97 在这里核。配一段文字或 mermaid 的流程图。
8. **评测与结果**：README 1347-1600 各实验——样本量、评分方式、是主观对比还是可验证指标；「轻 Agent 任务对比」20 题的题目类型与通过数的证据强度；「对齐税」的说法在 README 的原话；「与 baby-llama2-chinese、ChatLM-mini-Chinese 对比」到底比了什么（贴文 L98）。对 README 的每个结论给一句证据强度评价。
9. **交付物与使用面**：权重命名（贴文 L101）、发布渠道、`eval_llm.py` / `web_demo.py` / OpenAI 兼容 API 三个入口、`convert_model.py` 与第三方框架（ollama / vllm / llama.cpp）适配的现状、许可。贴文 L99-L104 在这里核。
10. **扩展仓 minimind-v 与 minimind-o**：各自定位、结构（视觉 / 音频编解码器怎么接）、训练脚本清单、与主仓的关系（共用了什么、「port main fixes」改了什么——`git -C <仓> log --oneline | head` 与 `git -C <仓> show --stat HEAD` 可看）、明显落后于主仓的地方。贴文 L152 在这里核。
11. **贴文逐条核实账本**：贴文第 9-104 行（MiniMind 部分）的每一条事实性说法，加 L13、L152、L166（「明确坚持纯 PyTorch 手写」）、L171（GGUF）、L180（四个脚本）、L183（2026 年 3 月移除思考训练脚本）里涉及 MiniMind 的说法。**逐条**列表格：`贴文行 | 原说法（可缩写）| 判定 | 证据锚 | 备注`。证据锚用 `minimind/README.md:行`、`minimind/trainer/xxx.py:行-行`、`minimind-v/…`、GitHub API（主会话核实）；一条说法里有两处可分开核的就拆两行。贴文没提、但 README / 源码里对理解项目很重要的事实（如 Agentic RL 的真正奖励分项），在正文相应节里写，并注明「贴文未提」。账本后面给统计（✅ / ⚠️ / ❌ / ❓ 各多少条）与 top 5 勘误。
12. **D1-D14 定位表**：MiniMind 在 14 个设计维度里各占什么位置（一行一维：有内容写「选择 + 锚」，没内容写「不涉及」）。它是训练底座 / 教学件而不是 agent harness，定位要如实。
13. **对 Agent 方法论的启示**：可迁移的机制（如轨迹级奖励的设计、训推分离的最小实现、工具调用数据怎么造）与反模式；局限与风险（个人项目快速迭代、README 与源码漂移、评测样本小等，各带证据）；未覆盖清单（你没读到的文件、没核实的外部事实）。

## 纪律（硬性）

- **一切论断带锚**：源码 `仓短名/路径:行号`（打开文件核实，禁止凭记忆或凭贴文猜行号）；README 用 `minimind/README.md:行`。贴文本身**永远不能当证据**。
- **旧知识产物只作导航**：其中的机制描述写入前回源码核实；发现与当前源码不一致处，明确写「DeepWiki 称 X，当前源码为 Y（锚）」。
- **贴文的判断要分清三种情况**：与源码不符（❌，写明源码是什么）；方向对但数字 / 日期 / 版本过时或口径含糊（⚠️）；本地无法核实的外部事实（如作者自述的硬件、第三方项目的数据——❓）。不要为了凑 ❌ 把 ⚠️ 判成 ❌，也不要替贴文圆。
- 读不到的就如实标注「未核实 / 未覆盖」，分析空白不等于可以编造。
- 磁盘让路：仓库很小，但不要做全树递归 grep 以外的大范围扫描；grep 一律带具体子路径。
- **不联网、不安装、不构建、不跑训练、不跑测试**；不修改三个仓与任何既有产物文件；不调用任何外部大模型 API；**不派子代理**。**「不联网」包括：不用 urllib / requests / curl 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone、不 pip / uv 安装。** 回执如实写明是否发生过任何网络调用。
- 中文写作，术语与标识符保留英文。**篇幅口径：去锚正文（不计空格、去代码块、去行号锚）18,000-28,000 字；账本不少于 45 条**。以证据密度为准，不注水；第 7 节与第 11 节是重点。
- 遇限流报错（429 / 1302 / 1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：各节字数（不计空格）/ 源码与 README 锚总数与抽验方式 / 账本条数与 ✅⚠️❌❓ 分布 / top 5 勘误（各一句）/ DeepWiki 与源码的版本差条数 / 最有价值的 3 个发现（各一句）/ 未覆盖项清单 / 是否发生过网络调用。
