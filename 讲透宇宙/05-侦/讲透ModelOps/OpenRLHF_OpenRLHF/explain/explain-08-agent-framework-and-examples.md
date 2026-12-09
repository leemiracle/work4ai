# explain-08 · Agent RL 执行器框架与示例（图谱层「Agent RL 执行器框架」＋「示例」）

覆盖：`openrlhf/utils/agent.py`（365 行）；示例六件——`examples/python/agent_func.py`、`reward_func.py`、`math_reward_func.py`、`agent_func_gem_multiturn.py`、`vlm_multiturn_agent.py`、`agent_func_openai_server_executor.py`。

## 1 角色定位

Agent 框架是 OpenRLHF 走向「Agent RL」（README.md:97-98）的执行层：`AgentExecutorBase`（`openrlhf/utils/agent.py:13`）定执行器契约（抽象 `execute`），`AgentInstanceBase`（`openrlhf/utils/agent.py:19`）定环境契约（默认 reset＋抽象 step，`:24-29`）。`MultiTurnAgentExecutor`（`openrlhf/utils/agent.py:32`）跑多轮循环；`SingleTurnAgentExecutor`（`openrlhf/utils/agent.py:188`）是单轮版＋奖励后处理双通道。示例三层次：`agent_func.py` 最小随机环境模板；`reward_func.py`/`math_reward_func.py` 奖励三键契约；gem 版接游戏环境、VLM 版多模态多轮、`agent_func_openai_server_executor.py` 把执行器改造成 OpenAI 兼容服务收 token 级 trace。

## 2 内部结构

**MultiTurn 主循环**（`openrlhf/utils/agent.py:37`）：execute 里**每条 prompt 独立实例化环境**（`:38-39`「isolated environment」）→ reset 传 observation/label（`:42-43`）→ 初始观测 tokenize（VLM 走 process_prompt_with_images `:50-55`；文本 `:57`）→ VLM 超长直接 ValueError（`:64-70`，截断破坏 image token 对齐），文本保尾截断（`:75`）→ `while True`（`:92`）：每轮动态设 max_tokens（`:94`，预算耗尽 ≤0 即 break `:96`）→ `llm_engine.generate`（`:101-103`，token 进 token 出）→ 记 token 空间动作区间表 action_ranges（`:109-111`）→ 组 states 调 `await agent_instance.step(states)`（`:114-120`）→ 消费六键（`:122-127`：rewards 累加/scores/反馈/新图/done/extra_logs）→ 反馈 tokenize：带新图走 accumulate_mm_inputs 增量合并（`:130-139`），超长溢出**丢图**剥 mm pad token（`:141-146`）→ 文本/token 双轨拼接观测（`:153-154`）→ rollout logprobs：动作 token 取真值、反馈 token 补 0.0（`:157-162`）→ 环境可换 sampling_params（`:165-166`）→ done break（`:168`）→ 十二键 final_response（`:172-184`：observation_tokens/action_ranges/rollout_log_probs/mm_train_inputs/reward/scores/truncated/extra_logs 等）。

**SingleTurn**（`openrlhf/utils/agent.py:188`）：`__init__(remote_rm_url=None)`（`:191`）规范化端点列表并用 cycle 轮转（`:192-194`）；**`.py` 结尾的端点按本地奖励函数加载**（`:198-205`，importlib spec_from_file_location 取模块级 reward_func）。execute（`:207`）：tokenize → max_tokens 未设时动态补（`:220-224`）→ 单次 generate（`:245-247`）→ 单区间 action_ranges（`:255-256`）；prompt 超长同样先截断（VLM 拒截断 ValueError `:230-234`、文本保尾 `:239`）→ 生成后奖励：decode 整序列，按有无 reward_func 分派（`:286-292`），scores 缺失回落 rewards（`:295-297`），远程 RM 异常只 log 不炸（`:303-304`）。两通道：`_fetch_rewards_via_func`（`:308`，batch_size=1 分块＋asyncio.to_thread 卸线程 `:318`）；`_fetch_rewards_via_http`（`:327`，按服务器数分片＋180s 超时 `:331`＋端点轮转 `:339`＋重试 5 次 `:347-348`，耗尽 raise RuntimeError `:360-362`）。

**示例三层次**：①`agent_func.py`：随机环境——`AgentInstance`（`examples/python/agent_func.py:10`）的 `max_steps=random.randint(1,3)`（`:13`），done 给随机 0/1 奖励（`:48-49`），反馈 `[CORRECT]`/`[INCORRECT]`（`:52-56`），六键返回带逐键注释（`:60-67`）＋`AgentExecutor(MultiTurnAgentExecutor)`（`:70-72`）。②`reward_func(queries, prompts, labels, **kwargs)`（`examples/python/reward_func.py:4`）随机奖励（`:25`）三键返回（`:27-31`）；math 版**只认 \boxed{}**（`examples/python/math_reward_func.py:1-3`），复用 math_utils 判分核（`:10`），response 按 prompt 前缀切出（`:30-33`）、抽 boxed＋判分（`:36-38`）、extra_logs 带 math_accuracy（`:49-50`）。③gem 版 Copy from axon-rl/gem train_openrlhf 分支（`examples/python/agent_func_gem_multiturn.py:1-2`）、`import gem`（`:7`）、三模板函数（`:17`/`:25`/`:29`）、**整块注释的 TEMPLATE_FACTORY 是死资产**（`:37-42`，引用未定义的 apply_code_template）、模块中段 `import time`（`:44`）、reset 内再 import random（`:63`）、`gem.make("game:GuessTheNumber-v0", ...)`（`:51`）、step 五元组解包（`:96`）＋reward 夹到 −1（`:98-99`）＋未完局观测包 Qwen 模板（`:120`）＋turn_count 日志（`:135-136`）＋AgentExecutor 收尾（`:141-143`）。VLM 版：28×28 随机噪声图占位（`examples/python/vlm_multiturn_agent.py:42-53`）、子串判分 evaluate_action（`:64-66`）、Qwen 风格模板常量（`:74-76`）、`max_steps=random.choice([3,4])`（`:94`）、step 三分支——终局判分奖励（`:139-150`）、偶数步带新截图（`:152-165`，environment_images 键触发框架多模态分支）、奇数步纯文本（`:168-174`）；类注释点明「vllm_engine.py loads this class by name」（`:178`）。

**OpenAI 服务器执行器**：docstring（`:1-9`）定两前提——把 vLLM 包成本机 OpenAI 兼容服务、收集 token 级 trace（IDs＋logprobs `:4-5`）；多轮用 **delta-tokenization 保持前缀稳定**（假设无 BPE 边界合并，`examples/python/agent_func_openai_server_executor.py:8-9`）。`_init_server`（`:61`）绑回环地址＋空闲端口（`:62-63`）、双缓冲 `_token_traces`/`_session_buffers`（`:67-68`）、起 FastAPI 后建 AsyncOpenAI 客户端（`:70-74`）。路由：/health（`:83`）、/v1/models（`:87`）、/tokenize 供外部框架查 tokenization（`:94`）、/v1/chat/completions（`:101`，trace 核心）；uvicorn 跑 daemon 线程（`:209`）。多轮挂点 `run_agent`（`:222`，默认单轮可覆写，用 `extra_body={"session_id":...}` 累积 trace，`:229`）；`_stitch_session` 把会话全部 trace 缝成单条训练样本（`:241`）；`execute`（`:285`）懒初始化、uuid4 造 session（`:292`）、finally 双清缓冲（`:296`）。

## 3 外部连接

- **上游加载点**：`openrlhf/trainer/ray/vllm_engine.py:19-30` 的 `_load_agent_executor` 按 `--train.agent_func_path`（`openrlhf/cli/train_ppo_ray.py:563`）动态 import 用户文件并断言继承 AgentExecutorBase；运行入口 `generate_responses`（`openrlhf/trainer/ray/vllm_engine.py:183`）。
- **奖励通道对接**：HTTP 线对上 `openrlhf/cli/serve_rm.py:128` 的 POST /get_reward（三键返回与 `examples/python/reward_func.py:27` 同构）；`.py` 线对上任意模块级 reward_func。
- **多模态依赖**：VLM 分支 import vlm_utils 的 process_prompt_with_images/accumulate_mm_inputs（`openrlhf/utils/agent.py:51`/`:131`）。
- **gem 外部依赖**：gem 库（`examples/python/agent_func_gem_multiturn.py:7`）不在本仓 requirements，跑前自装。
- **OpenAI 服务器版两端**：服务端闭包在 executor 上（`examples/python/agent_func_openai_server_executor.py:81`），客户端是任意 chat completions 框架（run_agent 覆写点 `:222`）。

## 4 数据流

多轮一条 episode：rollout 层把 (prompt, label) 交给 execute（`openrlhf/utils/agent.py:37`）→ reset → tokenize → 循环「token 进 vLLM（`:101`）→ 出 action_tokens＋logprobs → 环境 step 返回奖励/反馈/新图 → 反馈 tokenize **追加**观测尾（`:153-154`）」→ done 后 final_response（`:172`）回 `_process_response_into_experience`（`openrlhf/trainer/ppo_utils/samples_generator.py:243`）→ Experience 进 NaiveReplayBuffer → 共用 PPO 训练线（explain-06 §4 的步 4-8：四路 forward→优势→回放→训练→广播）；action_mask 从区间表反解。**奖励双注入点**：多轮版留在环境 step（`:122` 累加），单轮版生成后才补（`:286-292`）。OpenAI 服务器版反向：动作 token 经 HTTP 边界（`:101`）被 trace 记账，期末 `_stitch_session`（`:241`）一次性缝合——边走边攒变服务端记账、期末对账。

## 5 设计决策

- **环境即三钩子契约而非 SDK**（`openrlhf/utils/agent.py:19-29`）：无 obs/action 空间抽象，72 行（`examples/python/agent_func.py`）即一个可跑环境；代价是六键返回靠 docstring 约定，键名写错只能运行时发现。
- **每 prompt 一个环境实例**（`openrlhf/utils/agent.py:39`）：内部状态天然会话隔离，用户代码零并发心智。
- **token 双轨＋区间表**（`:109-111`/`:153-154`）：文本轨供下一轮与日志，token 轨保证样本与 vLLM 生成逐 token 对齐；区间表免训练侧重切 prompt/response。
- **环境反馈 token 的 logprob 填 0.0**（`:161-162`）：这些 token 不是策略采的、不进损失，但 rollout_log_probs 数组必须与序列全长对齐，占位是最低成本的语义标记。
- **两键 score 语义**：rewards 进优势、scores 专供动态过滤（DAPO）——`examples/python/math_reward_func.py:47-48` 同值双键是最小示范，自定义 RM 保持两键即可（`openrlhf/utils/agent.py:295-297` 的回落逻辑兜底）。
- **VLM 超长拒截断**（`:64-70`）：宁可 ValueError 让用户改 --max_len，不静默产出 image token 错位的坏样本——token 对齐的严肃性高于图片内容（对照 `openrlhf/utils/vlm_utils.py:33` 坏图只 warn 跳过）。
- **HTTP 重试内嵌框架层**（`:347-362`）：5 次重试＋180s 超时＋端点轮转都在框架做完，用户 reward_func 保持纯函数。
- **delta-tokenization 前缀稳定假设写成合同**（`examples/python/agent_func_openai_server_executor.py:8-9`）：多轮重 tokenize 可能因 BPE 边界合并改变前缀；逐次增量记录规避，但用户改对话模板即破坏假设，训练 silently 变形。

## 6 新人提示

- **gem 示例两个原样保留的坑，别抄**：①`examples/python/agent_func_gem_multiturn.py:37-42` 的 TEMPLATE_FACTORY 整块被注释——引用的 `apply_code_template`（`:41`）从未定义，取消注释立即 NameError；三个模板函数（`:17`）是活代码但被硬编码调用路径绕开。②`:49` 写了 `async def __init__`——Python 构造器不能是协程，而 `openrlhf/utils/agent.py:39` 是**同步调用** `self.agent_instance_cls()`，只会拿到未 await 的协程对象，后续 `.reset()` 必炸；正确写法见 `examples/python/agent_func.py:11`；import 位置也乱（`:44` 模块中段、`:63` 方法内），抄模板从 agent_func.py 起步。
- 写自己的环境：三钩子＋六键返回（`examples/python/agent_func.py:60` 带注释模板）；多模态只需在 step 结果加 environment_images 键（`examples/python/vlm_multiturn_agent.py:163`），框架自动走多模态分支（`openrlhf/utils/agent.py:130`）。
- 远程奖励选型：本地判分传 `.py` 路径（`openrlhf/utils/agent.py:198`），serve_rm 服务传 HTTP 地址（`:327`），可混在一个 list 轮转。
- 奖励不对先查 clamp 与模板：gem 版 `:98-99` 夹到 [−1, …]；`:120` 观测模板与基座 chat template 不符时续写崩塌且无报错。
- truncated 语义：`finish_reason=="length"`（`openrlhf/utils/agent.py:106`）只标记**最后一次生成**被截，早期步截断不传递；全程标记在环境侧 extra_logs 自己记。
- OpenAI 服务器版 session 泄漏排查：`_token_traces` 只在 stitch（`:241`）与 execute 的 finally（`:296-298`）清理——run_agent 抛异常靠 finally 兜底，kill 进程则内存残留（进程级生命周期）。
