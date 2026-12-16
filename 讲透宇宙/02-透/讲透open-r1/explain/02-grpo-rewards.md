# 02 | grpo.py + rewards.py：GRPO 装载骨架与 13 键奖励注册表

## 一、角色定位

src/open_r1/grpo.py 是 RL 阶段（GRPO）的唯一训练入口，图谱 layer-3 的总装配车间；src/open_r1/rewards.py 是 open-r1 的灵魂——RLVR（可验证奖励强化学习）的"验证器弹药库"。open-r1 的立场：推理 RL 不需要奖励模型，规则可验证奖励就够——rewards.py 落成 13 个即插即用函数；grpo.py 则只管装载、装配 GRPOTrainer 与收尾保存。

## 二、内部结构

grpo.py 的 main()（src/open_r1/grpo.py:35）是线性流水：get_dataset → get_tokenizer → get_model → get_reward_funcs（grpo.py:74-88）→ GRPOTrainer（grpo.py:112）。中间的 make_conversation（grpo.py:91）把数据集裸 prompt 列组装成对话：system_prompt 非空时插 system 消息、缺 prompt_column 直接 ValueError、再 append user 消息（grpo.py:94-101），经 dataset.map 应用并删自带 messages 列防冲突（grpo.py:103-107）。GRPOTrainer 装配时把 reward_funcs 作为构造参数传入（grpo.py:112-121）——奖励函数与训练器彻底解耦，这是 trl GRPO 的核心扩展点。

rewards.py 主体是 13 键注册表 REWARD_FUNCS_REGISTRY（src/open_r1/rewards.py:647），get_reward_funcs（rewards.py:646）按名单查表。分四类：

数学正确性——accuracy（rewards.py:40）：math_verify 的 parse/verify 两步，金标 parse 失败或 verify 异常都返回 None 跳过（rewards.py:75、rewards.py:77-79），只有干净对比才产出 0/1 浮点（rewards.py:72）。

格式——format（rewards.py:85）：正则 ^<think>\n.*?\n</think>\n<answer>\n.*?\n</answer>$ 全文匹配（rewards.py:87）给 1/0；tag_count（rewards.py:93，改编自 willccbb 的 gist）：四个标签各恰好一次各得 0.25；code_format（rewards.py:595）：format 的代码版，要求 answer 内嵌指定语言代码块。

长度塑形——reasoning_steps（rewards.py:115）：数 Step 标记/编号列表/过渡词命中数，min(1.0, count / 3)（rewards.py:129）鼓励至少三步；len（rewards.py:132，源自 Kimi 1.5 报告）：组内归一化 lambda_val = 0.5 - (length - min_len) / (max_len - min_len)（rewards.py:193），答对拿 lambda、答错拿 min(0, lambda)（rewards.py:195-198）——正确的短答案高分，错误的短答案重罚；cosine（rewards.py:205）：加余弦调度，progress = gen_len / max_len（rewards.py:266），答错时交换 min/max（rewards.py:273-275）实现"长而错少罚、短而错重罚"；repetition_penalty（rewards.py:285，DAPO 2502.03373 附录 C.2 的 n-gram 惩罚）：英文按空格分词、中文走 jieba（rewards.py:313），scaling = 1 - len(ngrams) / total 乘 max_penalty（rewards.py:349-350）；soft_overlong_punishment（rewards.py:620，DAPO Eq.13）：三段线性（rewards.py:635-640）——软区前 0 分、软区内线性跌向负、超上限 -1。

代码执行——code（rewards.py:511）：把内嵌 evaluate_code 脚本模板（rewards.py:529）format 上代码与测试用例（rewards.py:575）交沙箱执行（rewards.py:592）返回通过率；判分是逐行 stdout 精确匹配，rewards.py:552 的 TODO 注释明说尚未实现 proper validator；binary_code（rewards.py:485）：code 的 0/1 化，0.99 阈值（rewards.py:499）；ioi_code（rewards.py:367）与 cf_code（rewards.py:420）：竞赛题专用，走 piston / morph 异步执行按 subtask 计分（rewards.py:388）。

## 三、外部连接

rewards.py 挂四类重依赖：math_verify + latex2sympy2_extended、utils/code_providers（沙箱抽象）、utils/competitive_programming（IOI / CF 评分件）、jieba（中文分词）。grpo.py 上游接 configs.py 三个 dataclass（grpo.py:24），下游接 trl.GRPOTrainer 与 utils 的 callbacks / wandb_logging（grpo.py:27-28）。TrlParser 三元组（grpo.py:179）打通 CLI 与 YAML 两条传参路。

## 四、数据流

训练步内：GRPOTrainer 为每个 prompt 采 num_generations 个 completion → 数据集额外列（solution 等）作为 kwargs 与 completions 一起喂进奖励函数——签名统一为 (completions, **kwargs)，新列自动变 kwargs → 各返回等长 list[float]，由 reward_weights 加权进优势。参数烘焙在启动期：cosine（rewards.py:651）、code（rewards.py:663-671）等键用 partial 冻结 script_args 超参、update_wrapper 拷贝元数据（保住 __name__ 供 wandb 区分），训练循环拿到零配置闭包。

收尾两步：eos 对齐 generation_config.eos_token_id = tokenizer.eos_token_id（grpo.py:145）防 pipeline() 无界生成；主进程恢复 use_cache=True 回存 config（grpo.py:157）——训练期关掉的 KV cache 交付推理前必须打开。

## 五、设计决策

其一，金标不可解析返回 None 而非 0，是刻意区分"未评分"与"答错"——0 分会惩罚无辜样本，None 让 trl 跳过，不污染组内优势。其二，默认三件套里格式奖励是早期"脚手架"：先学会输出结构，正确性奖励才有抓手。其三，cosine 对错答交换 min/max：错而长说明探索过罚得轻，错而短大概率敷衍罚得重。其四，code 奖励把判分脚本内嵌成模板（rewards.py:529-567）而非本地函数——要在远端沙箱执行，必须自包含。其五，soft_overlong_punishment 接收 completion_ids 而非文本（rewards.py:630）——超长惩罚按 token 数才算得准。

## 六、新人提示

加自定义奖励三步：写 (completions, **kwargs) -> list[float] 函数、塞进 REWARD_FUNCS_REGISTRY、YAML 名单点名；数据集新列自动以 kwargs 传入可直接消费。调试奖励先单测 math_verify 的 parse——很多"奖励全零"其实是金标解析失败。用 code 奖励前确认沙箱配额：parallel_code_exec_per_proc 默认 2 是按 E2B 免费档 + 8 卡调的（configs.py:286）。tag_count 与 format 都要求标签后紧跟换行，模型多输出一个空行就拿不到分。wandb 奖励曲线按 __name__ 分线，别让 update_wrapper 丢了名字。
