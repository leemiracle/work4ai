# 08 · Original AutoGPT：2023 活化石与 prompt 策略博物馆

## 一、角色定位：让"自主 agent"出圈的那段代码

Original AutoGPT（图谱 L16，93 节点 / 70 个 file 节点，`classic/original_autogpt/autogpt/`）就是 2023 年 4 月爆红、把 "AI 自主设定目标-思考-执行" 带入大众视野的那份终端产品，如今以活化石形态完整保留。它是 forge SDK 最大的（也是几乎唯一的）消费方：`class Agent(BaseAgent[AnyActionProposal], Configurable[AgentSettings])`（`autogpt/agents/agent.py:128`）把 forge 的留白模板（07 篇）补成真 LLM 循环。目录四支柱：`agents/`（agent.py 648 行 + agent_manager + prompt_strategies 8 文件 5686 行）、`agent_factory/`（configurators/default_factory/generators/profile_generator）、`app/`（cli.py 265 / main.py 926 / config.py 250 + settings UI + telemetry）、以及 `plugins/`、`hooks/`、`scripts/`。

## 二、内部结构：7 个 prompt 策略工厂

**策略注册表**：`PromptStrategyType` 枚举恰好 7 个成员（`prompt_strategies/base.py:43-52`）——one_shot / rewoo / plan_execute / reflexion / tree_of_thoughts / lats / multi_agent_debate；工厂函数 `get_strategy_class` 用惰性 import 防循环依赖（`base.py:668-711`，除 one_shot 走 dict 外逐个 if 分支 return）。配置侧 `PromptStrategyName` 是同一集合的 Literal（`autogpt/app/config.py:20-28`），`AppConfig.prompt_strategy` 默认 `"one_shot"`、环境变量 `PROMPT_STRATEGY` 可换（`config.py:91-94`）。多步策略共承 `BaseMultiStepPromptStrategy`（`base.py:275`），反思记忆/计划步等共享模型 `Reflection/ReflexionMemory/PlannedStep/WorkerExecution`（`base.py:55-184`）。

七策略形态学（文件行数 wc 实测）：**one_shot** 328 行——经典单步 JSON 思考，schema 从 `OneShotAgentActionProposal.model_json_schema()` 生成（`one_shot.py:117-119`），`DEFAULT_CHOOSE_ACTION_INSTRUCTION` 里的 "Determine exactly one command..." 正是 forge `base.py:49-53` DEFAULT_TRIGGERING_PROMPT 的同源文本，且 body 内嵌并行执行指南（`one_shot.py:81-90`）；**rewoo** 928 行——ReWOO 三阶段 PLANNING/EXECUTING（`rewoo.py:53-57`），EXECUTING 期用预计划动作**跳过 LLM 调用**，靠自定义 `UseCachedActionException` 携带提案上抛（`rewoo.py:61-66`）；**plan_execute** 856 行；**reflexion** 881 行——失败后生成反思存入记忆下轮复用；**tree_of_thoughts** 888 行；**lats** 522 行——Language Agent Tree Search，`max_depth=5`（`lats.py:119`）、`enable_sub_agents=True`/`max_sub_agents=10`/超时 120s/子代理 10 cycles（`lats.py:129-132`）；**multi_agent_debate** 572 行——`num_debaters=3`、`num_rounds=2`（proposal→critique→revision，`multi_agent_debate.py:109-113`）。lats 与 debate 是子代理消费方，依赖 forge 的 `ExecutionContext/AgentFactory` 基础设施（07 篇 execution_context）。

**Agent 的 19 组件装配**（`agent.py:167-228`）：history 声明 `.run_after(WatchdogComponent).run_after(SystemComponent)` 偏序（`:177-178`）；非交互才挂 user_interaction（`:180-181`）；file_manager 按 CLI/server 模式定根（`:184-189`）；code_executor 的 docker 容器名 `{agent_id}_sandbox`（`:190-195`）；todo **注入 llm_provider+smart_llm**（`:204-207`，对照 forge 的裸构造）；watchdog `run_after(ContextComponent)`（`:214-216`）；platform_blocks 需 `PLATFORM_API_KEY`（`:218`）；skills 扫 `workspace/.autogpt/skills` 与 `~/.autogpt/skills` 两目录（`:221-228`）；其余 git/image/web_search/web_browser(Playwright)/archive/clipboard/data_processor/http/math/text 逐一直挂。

## 三、外部连接：入口三件套与凭据探测

**.env 四位置探测**（`autogpt/app/__init__.py:6-29`）：按序 cwd/.env（`:17`）→ `~/.autogpt/.env`（`:18`）→ `~/.config/autogpt/.env`（`:19`）→ 包安装目录（`:20`），首个命中即 `load_dotenv(..., override=True)` 并 break（`:23-26`）；探测完立即 `del _load_env_from_locations, load_dotenv, Path`（`:31`）——**del 是命名空间卫生术**：防止 `from autogpt.app import *` 泄出 dotenv 符号，也固化"加载只发生一次"的语义。

**CLI 入口**：`autogpt/__main__.py` 全文 6 行，委托 `autogpt.app.cli.cli()`（`__main__.py:3-6`）；`cli.py` 是 click 三命令组——`run`（`:24-176`，约 20 个 option：-c 连续模式/--speak/--skip-news/--override-directives/-w workspace 等）、`serve`（`:179-238`，起 Agent Protocol 服务器）、`config`（`:241-261`，交互式 SettingsUI）。**Windows 侧 autogpt.bat**（27 行）：`:FindPythonCommand` 循环探测 python3→python（`autogpt.bat:4-11`），check_requirements 失败则 `poetry install --without dev`（`:18-25`），终以 `poetry run autogpt %*` 转发（`:26`）。

**模型配置化石**：`GPT_4_MODEL = OpenAIModelName.GPT4_O`、`GPT_3_MODEL = OpenAIModelName.GPT4_O_MINI`（`config.py:34-37`）——**名叫 GPT_3_MODEL 的常量实际指向 gpt-4o-mini**，注释言明是"配置模型不可用时的兜底"；`fast_llm` 默认仍是 GPT3、`smart_llm` 默认 GPT4_TURBO（`config.py:65-72`），`continuous_mode` 默认已改 True（`:87`）。thinking 面暴露 `THINKING_BUDGET_TOKENS`（Anthropic，≥1024）与 `REASONING_EFFORT`（OpenAI o 系/GPT-5）两个透传参数（`config.py:77-84`）。

## 四、数据流：主循环的一生

`run_auto_gpt`（`autogpt/app/main.py:68`）装配期：`clone_with_subroot(".autogpt")` 建 agent 存储区（`:252`）、AgentManager 列存量供选（`:253-276`）、`while True` 问 "Resume? [Y/n]"（`:287-293`）、装权限管理器（`:299-308`）。运行期 `run_interaction_loop`（`:607`）：算 cycle 预算（`:633-635`）→ SIGINT 优雅中断（两次 Ctrl+C 才强退，`:642-670`）→ **主循环 `while cycles_remaining > 0`**（`:679`）：propose_action（连续 3 次 `InvalidAgentResponseError` 判死，`:691-703`）→ UI 展示 → execute（`:738`）→ `AgentFinished` 时交互模式弹"继续新任务"并可清空 episode 重启预算（`:739-768`）→ 未被打断则预算减一（`:770-771`）。propose_action 两个工程细节值得抄：ReWOO EXECUTING 期跳过消息压缩（`agent.py:290-295`）；用**字符串比对** `type(e).__name__ == "UseCachedActionException"` 规避循环 import（`:320-333`）。LLM 本体在 `complete_and_parse`（`:341-371`）。

## 五、设计决策与批判

**策略可插拔是本层最大遗产**：同一 Agent 骨架换 7 种"思考组织法"，从单步 JSON 到树搜索到多代理辩论——这是 2023-2024 prompt 工程思潮的完整采样，也是今天 test-time compute 路线（o1 式推理）的前史；对比之下平台代把"智能"挪进了结构层（图编排+Block），prompt 层只剩 Copilot 一处（05 篇）。**子代理资源预算**（forge `execution_context.py:50-56` 的 depth 5/25 agents/50 cycles）与 `DefaultAgentFactory` 强制子代理 noninteractive+continuous（`agent_factory/default_factory.py:104-106`）是防失控的务实设计。批判：one_shot 指令模板硬编码英文不可本地化；`GPT_3_MODEL` 命名漂移无人修；策略间配置面不齐（有的 UserConfigurable 有的硬编码）；`.env` 探测 first-found-wins + `override=True`——cwd 里一个游离 .env 会静默压过用户主目录配置并盖掉已有进程环境变量，顺序即权力。

## 六、新人提示

- 跑起来之前先确认 forge 可用：本层 191 条 import 来自 forge 包根，`poetry install` 必须在 `classic/` 下执行（单一工程双发行单元）。
- 选策略走环境变量 `PROMPT_STRATEGY=rewoo` 等 7 选 1（`config.py:91-94`）；策略类映射逻辑在 `base.py:668-711`，加新策略要同时改枚举、Literal、工厂三处。
- 读主循环从 `main.py:679` 的 while 进，配合 `agent.py:266` 的 propose_action，两端各半。
- 引用模型默认值时用现场值：fast=GPT3/smart=GPT4_TURBO（`config.py:65-72`），别信常量名（GPT_3_MODEL 已是 4o-mini）。
- `autogpt.bat` 只在 Windows 有用且假定 poetry 已装；Linux/macOS 直接 `poetry run autogpt`。
