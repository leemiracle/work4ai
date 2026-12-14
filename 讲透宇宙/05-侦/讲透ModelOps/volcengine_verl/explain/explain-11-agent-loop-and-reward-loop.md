# explain-11 · 实验线：agent 与奖励循环（图谱层 14，34 文件）

## 1. 角色定位

`verl/experimental/` 下的三个子包构成「agentic RL」实验线：`agent_loop/` 实现多轮工具调用循环（与 rollout 引擎解耦的通用 worker 池），`reward_loop/` 以注册表聚齐五类 reward manager 与按数据源路由的数学打分器，`teacher_loop/` 管理教师模型池。层内互引 48 条；向上被图谱层 8 训练线 6 条 import 接线（`verl/trainer/ppo/v1/agent_loop_tq.py:28` 一口气导入 AgentLoopManager/AgentLoopOutput/AgentLoopWorker/get_trajectory_info 四符号）；向下取图谱层 5 分布式基建 14 条、图谱层 2 协议与单控制器 11 条、图谱层 12 rollout 客户端 8 条。这一层的命题：**把「与环境多轮交互」和「奖励计算」做成可插拔循环**——训练循环只管调度，轮内逻辑全部下沉到这里。

## 2. 内部结构

**循环骨架**：`AgentLoopBase`（`verl/experimental/agent_loop/agent_loop.py:240`）是 ABC，`register(agent_name)`（`verl/experimental/agent_loop/agent_loop.py:539`）按名字注册循环实现；`AgentLoopWorker`（`verl/experimental/agent_loop/agent_loop.py:567`）是承载循环的推理 worker，`AgentLoopManager`（`verl/experimental/agent_loop/agent_loop.py:1294`）在 trainer 侧协调 worker 池；输出统一为 `AgentLoopOutput`（`verl/experimental/agent_loop/agent_loop.py:88`）与 `AgentLoopMetrics`（`verl/experimental/agent_loop/agent_loop.py:79`）；`get_trajectory_info`（`verl/experimental/agent_loop/agent_loop.py:1272`）给训练侧抽轨迹摘要。

**四态状态机**：`ToolAgentLoop`（`verl/experimental/agent_loop/tool_agent_loop.py:107`）用 `AgentState` 枚举（`verl/experimental/agent_loop/tool_agent_loop.py:53`）驱动——PENDING→GENERATING→PROCESSING_TOOLS→TERMINATED 的 while 分发从 `verl/experimental/agent_loop/tool_agent_loop.py:177` 起（非法态记 error 后直接终止）。`AgentData`（`verl/experimental/agent_loop/tool_agent_loop.py:60`）封装全部会话状态并开放 `extra_fields` 给工具存私有数据。另有单轮变体 single_turn_agent_loop（115 行）。

**九方言工具解析器**：`ToolParser`（`verl/experimental/agent_loop/tool_parser.py:48`）抽象「从生成文本里抠出工具调用」这件事，`get_tool_parser`（`verl/experimental/agent_loop/tool_parser.py:82`）按名取、`register`（`verl/experimental/agent_loop/tool_parser.py:88`）注册子类；九个方言——Hermes（`verl/experimental/agent_loop/tool_parser.py:97`）、GptOss（`verl/experimental/agent_loop/tool_parser.py:133`）、Qwen3XML（`verl/experimental/agent_loop/tool_parser.py:190`）、GLM（`verl/experimental/agent_loop/tool_parser.py:378`）、Seed（`verl/experimental/agent_loop/tool_parser.py:453`）、MiniMax（`verl/experimental/agent_loop/tool_parser.py:511`）、Kimi（`verl/experimental/agent_loop/tool_parser.py:564`）、DeepSeekV4（`verl/experimental/agent_loop/tool_parser.py:652`）、Gemma4（`verl/experimental/agent_loop/tool_parser.py:743`）。同一 816 行文件里每家模型的函数调用文本格式一个类。

**工具侧**：`BaseTool`（`verl/experimental/agent_loop/tools/base_tool.py:24`）定接口；`FunctionTool`（`verl/experimental/agent_loop/tools/function_tool.py:45`）把 Python 函数自动包装成工具；注册表 `ToolType` 枚举（`verl/experimental/agent_loop/tools/tool_registry.py:36`）、`get_tool_class`（`verl/experimental/agent_loop/tools/tool_registry.py:41`）、`initialize_tools_from_config`（`verl/experimental/agent_loop/tools/tool_registry.py:55`）、`load_all_tools`（`verl/experimental/agent_loop/tools/tool_registry.py:83`）；OpenAI 风格 schema 六件从 `OpenAIFunctionPropertySchema`（`verl/experimental/agent_loop/tools/schemas.py:21`）起。

**奖励侧**：注册表 `register`（`verl/experimental/reward_loop/reward_manager/registry.py:24`）**有查重**——同名重复注册直接 raise（`verl/experimental/reward_loop/reward_manager/registry.py:34`），与 checkpoint_engine 的静默覆盖形成对照。五类 manager 都继承 `RewardManagerBase`（`verl/experimental/reward_loop/reward_manager/base.py:34`）：naive（`verl/experimental/reward_loop/reward_manager/naive.py:23`）、dapo（`verl/experimental/reward_loop/reward_manager/dapo.py:23`）、gdpo（`verl/experimental/reward_loop/reward_manager/gdpo.py:23`）、remote（`verl/experimental/reward_loop/reward_manager/remote.py:40`，配 `RewardComputeWorker` 在 `verl/experimental/reward_loop/reward_manager/remote.py:27`）、限流版 `RateLimitedRewardManager`（`verl/experimental/reward_loop/reward_manager/limited.py:172`，令牌桶 `AsyncTokenBucket` 在 `verl/experimental/reward_loop/reward_manager/limited.py:31`）。数学打分器按 data_source 路由：`_builtin_preset_for_data_source`（`verl/experimental/reward_loop/reward_score/__init__.py:46`）把 openai/gsm8k、lighteval/MATH 系三个数据集名、math_dapo/math/math_dapo_reasoning 及 aime 前缀、hiyouga/geometry3k 各映射到内置 preset，`resolve_reward_preset`（`verl/experimental/reward_loop/reward_score/__init__.py:61`）与 `default_compute_score`（`verl/experimental/reward_loop/reward_score/__init__.py:105`）完成解析；gsm8k 的 `compute_score`（`verl/experimental/reward_loop/reward_score/gsm8k.py:52`）与 math_dapo 的 `verify`（`verl/experimental/reward_loop/reward_score/math_dapo.py:223`，配套 `last_boxed_only_string`（`verl/experimental/reward_loop/reward_score/math_dapo.py:20`）、`remove_boxed`（`verl/experimental/reward_loop/reward_score/math_dapo.py:50`）、`normalize_final_answer`（`verl/experimental/reward_loop/reward_score/math_dapo.py:124`）、`is_correct_minerva`（`verl/experimental/reward_loop/reward_score/math_dapo.py:165`）与 `is_correct_strict_box`（`verl/experimental/reward_loop/reward_score/math_dapo.py:196`））是两套判分主干。循环编排在 `RewardLoopWorker`（`verl/experimental/reward_loop/reward_loop.py:93`）与 `RewardLoopManager`（`verl/experimental/reward_loop/reward_loop.py:273`），旧配置迁移 `migrate_legacy_reward_impl`（`verl/experimental/reward_loop/reward_loop.py:39`）；奖励模型池 `RewardModelManager`（`verl/experimental/reward_loop/reward_model.py:27`）；remote 模式的路由进程 `launch_router_process`（`verl/experimental/reward_loop/router/naive_router.py:52`）。

**教师线**：`TeacherModelManager`（`verl/experimental/teacher_loop/teacher_model.py:39`）与多教师版 `MultiTeacherModelManager`（`verl/experimental/teacher_loop/teacher_model.py:178`）；推理服务侧 `AsyncTeacherLLMServerManager`（`verl/experimental/teacher_loop/teacher_manager.py:80`）。

## 3. 外部连接

- 训练线（图谱层 8）经 `agent_loop_tq.py` 接线——transfer_queue 时代 agent 循环是队列两端之外的第三类 actor。
- rollout 客户端（图谱层 12）8 条依赖：`AsyncTeacherLLMServerManager` 与 agent worker 都复用 rollout 包的 server 客户端设施。
- 协议层（图谱层 2）11 条：`AgentLoopOutput`/`AgentData` 都要进 DataProto 流。
- Role 枚举的 teacher 项（`verl/trainer/ppo/utils.py:27` 的 `Role.TeacherModel`）是教师线在训练侧的挂点——但注意枚举互转不对称：`_get_role_string`（`verl/trainer/ppo/utils.py:45`）的映射含 teacher（8 项），`from_string`（`verl/trainer/ppo/utils.py:59`）只 7 项不含 "teacher" 也不含 "env"——字符串方向进不来。
- `migrate_legacy_reward_impl` 对接 Hydra 配置线（图谱层 7）的 legacy_reward_impl.yaml——旧 reward 配置在运行期被改写成新 manager 注册表口径。

## 4. 数据流

agent 循环流：训练队列发来 prompt → `AgentLoopManager` 派给某 `AgentLoopWorker` → 循环实现（默认 ToolAgentLoop）进四态状态机——PENDING 初始化 `AgentData` → GENERATING 调 rollout 引擎生成 → 工具解析器从文本抠工具调用 → PROCESSING_TOOLS 执行工具（`FunctionTool` 或注册表里的类）把结果拼回消息流 → 回 GENERATING 直到无调用或超限 → TERMINATED 产出 `AgentLoopOutput` → `get_trajectory_info` 抽摘要交训练线。奖励流：rollout 完成的响应与 ground_truth 进 reward manager——naive 直接打分、dapo/gdpo 做各自的折扣与偏好处理、remote 打包发给远端 `RewardComputeWorker`（经 naive_router 转发）、limited 先过信号量/令牌桶再调底层 manager；打分器由 data_source 自动路由到 gsm8k/math/math_dapo/geo3k preset；超时的响应按 0 分处理并打 timeout 标。教师流：需要教师信号的任务由 `TeacherModelManager` 从模型池选教师生成，多教师版聚合。

## 5. 设计决策

- **两个注册表、两种冲突语义**：reward manager 的注册表查重即报错（`verl/experimental/reward_loop/reward_manager/registry.py:34`），checkpoint_engine 的注册表静默覆盖——同仓两套约定并存。写插件前先看目标注册表的语义，不能类推。
- **限流器是类级全局且先建锁定**：`RateLimitedRewardManager` 的并发信号量/RPM/TPM 全挂在类上，首个实例化（常以默认「不限流」）之后，后续实例带来的真限流配置只告警被忽略——源码注释自认 dangerous（`verl/experimental/reward_loop/reward_manager/limited.py:265` 起注释块）。这是「全局资源换跨实例共享」的代价，配置顺序错了不炸但限流失效。
- **方言解析器一个文件九个类**：每家模型的工具调用文本格式（XML/JSON/特殊 token）差异小而杂，收在单文件便于对照增补——新方言照抄最近的类改正则即可。
- **打分器按数据源字符串路由而非显式配置**：`_builtin_preset_for_data_source` 让「换数据集」零配置生效；代价是 data_source 命名必须精确匹配路由表——自定义数据集要显式给 preset 或落 fallback。
- **Role 枚举不对称是兼容包袱**：正向（枚举→字符串）8 项含 teacher，反向（字符串→枚举）7 项不含——教师角色只能由代码构造，不能从配置字符串解析进来；改 from_string 加一项就能修，但没人改，说明 teacher 挂点目前只在代码侧使用。
- **teacher_loop 独立成包而非塞进 agent_loop**：教师模型池与 agent 循环的生命周期完全不同（常驻 vs 每轨迹），复用的只有 rollout 客户端——按生命周期分包，不按功能相似度。

## 6. 新人提示

1. 加新 agent 循环：继承 `AgentLoopBase`（`verl/experimental/agent_loop/agent_loop.py:240`）＋`register("your_name")`，配置里 agent_loop.type 指过去即可；四态状态机不是必须的——单轮变体（single_turn_agent_loop）就没走状态机。
2. 加新模型方言：在 `verl/experimental/agent_loop/tool_parser.py:48` 的 ToolParser 下加子类，参照与目标模型格式最接近的现有类（九个先例按行号排：Hermes 最短、36 行，Qwen3XML 最长、188 行）。
3. 限流不生效先查实例化顺序：`limited.py` 的全局限流器被第一个实例锁死（`verl/experimental/reward_loop/reward_manager/limited.py:172`）——日志里出现「will be ignored」警告就是踩中了，把带 max_rpm/max_tpm 的配置提到首个实例化点。
4. 奖励恒 0 排查两处：走限流版 manager 时看是否超时（`verl/experimental/reward_loop/reward_manager/limited.py:449` 的 `asyncio.TimeoutError` 分支把奖励记 0，并把 `timeout` 与 `acc` 两个标记写进 extra_info）；本地模式看 data_source 是否命中路由表——没命中又没显式 preset 会落到 fallback 打分器。
5. teacher 字符串进不了 Role：`from_string`（`verl/trainer/ppo/utils.py:59`）不含 "teacher"——配置文件里写 teacher 角色不会生效，只能在代码里用 `Role.TeacherModel` 构造。
6. 自定义工具三选一：Python 函数走 `FunctionTool`（`verl/experimental/agent_loop/tools/function_tool.py:45`，自动生成 schema）；复杂状态走 `BaseTool` 子类；纯配置走 `initialize_tools_from_config`（`verl/experimental/agent_loop/tools/tool_registry.py:55`）读 YAML。
7. 改奖励逻辑别动打分器本体：manager 层（折扣/偏好/限流/远端）与 scorer 层（数学判分）是正交的——多数定制只需要新写一个 manager 注册进去，scorer 复用现成的。
