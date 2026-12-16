# 06 · customer_service_streaming——src/swarm 双引擎沙盒与 mock 测试床

> 锚约定：`src/`、`configs/` 相对 `examples/customer_service_streaming/`；`swarm/`、`tests/` 相对仓根。

## 角色定位

`examples/customer_service_streaming/` 是全仓最大示例（25 文件），但它**不是**框架 swarm 包的消费者，而是平行宇宙：自带一整套 `src/swarm/`（Swarm 门面 + Local/Assistants 双引擎 + Assistant/Tool 模型），把"配置即 agent"（JSON 声明工具与助手、importlib 动态加载 handler、LLM 规划器产计划）做成半成品重构沙盒，与框架核心只共享 openai SDK 与业务语义。仓根 `tests/mock_client.py` 则是框架侧假客户端测试床。

## 内部结构

**门面**：`src/swarm/swarm.py:11` 的 `Swarm` 按 `engine_name` 二选一委托——'assistants' 建 `AssistantsEngine`（`src/swarm/swarm.py:26-27`），'local' 建 `LocalEngine`（`src/swarm/swarm.py:31-32`），另管任务加载（`src/swarm/swarm.py:34-43`）。**Engine 基类是 4 行死代码**（`src/swarm/engines/engine.py:2-4`）：构造器 `(tasks, engine)` 只存 `self.engine` 把 tasks 丢了；仓内零 import 零继承——两具体引擎各自独立成类（`src/swarm/engines/local_engine.py:14`、`src/swarm/engines/assistants_engine.py:13`），swarm.py 直接 import 具体类（`src/swarm/swarm.py:4-5`）。**LocalEngine** 是主力：扫 `configs/tools/*/tool.json` 与 `configs/assistants/*/assistant.json` 装配（`src/swarm/engines/local_engine.py:24-66`），triage 用 LLM 选子助手（`src/swarm/engines/local_engine.py:130-141`），执行靠规划器——`Run.generate_plan` 把 LOCAL_PLANNER_PROMPT 输出从首个 `[` 截到 `rfind(']')` 再 `json.loads`（`src/runs/run.py:27-33`），得到 `[{tool, args}]` 计划逐步执行，handler 以 `importlib.util.spec_from_file_location` 动态加载（`src/swarm/engines/local_engine.py:213-216`）；`human_input` 工具走 `input()` 人在环（`src/swarm/engines/local_engine.py:184-191`），失败按 ITERATE_PROMPT 再规划（`src/swarm/engines/local_engine.py:196-199`，上限 5 次，`configs/general.py:20`）。**AssistantsEngine** 走 openai beta threads：建 thread（`src/swarm/engines/assistants_engine.py:23`）、轮询 run 状态（`src/swarm/engines/assistants_engine.py:154-172`）、requires_action 提交工具输出（`src/swarm/engines/assistants_engine.py:214-223`），handler 要求 `<tool>_assistants` 后缀（`src/swarm/engines/assistants_engine.py:199`）。



## 外部连接

与框架核心的关系是**撞名而非依赖**：`src/swarm/swarm.py:11` 的 Swarm 是任务编排门面，`swarm/core.py:26` 的 Swarm 是 agent 对话循环，同名不同物；目录层面 `src/swarm/` 与顶层 `swarm/` 包也同名。配置层大量 JSON（tool.json/assistant.json/swarm_tasks.json）被 `.understandignore` 的 `examples/**/*.json` 裁出图谱——schema 在盘不在图。工具配对校验在 `src/validator.py:34-42`；`validate_tool` 里 "Uncomment if you have a schema" 注释已过时——代码本来就生效（`src/validator.py:9`）。测试床侧：`tests/mock_client.py:8-41` 用 openai 真类型（经 `swarm/types.py:1-5` re-export）构造假 ChatCompletion；MagicMock 支持单响应与序列响应两模式（`tests/mock_client.py:49-61`）；fixture 每测重建隔离污染（`tests/test_core.py:10-16`）。

## 数据流

local 引擎任务流：main 解析参数 → validator 预检 → Swarm(engine_name) → deploy 建 client（`src/swarm/swarm.py:22`）→ 装配 assistants → 逐 task：triage 选助手 → `Run.generate_plan` 产计划列表（非列表即纯文本回答，`src/swarm/engines/local_engine.py:158-166`）→ 逐步动态加载 handler 执行 → 可选 iterate 再规划、可选 evaluate 判分 → 存 `global_context`（`src/swarm/engines/local_engine.py:398-402`）。mock 侧更简单：`set_sequential_responses` 把假响应排进 side_effect 队列（`tests/mock_client.py:56-61`），`Swarm.run()` 每轮 `create()` 弹下一个——两轮响应即可驱动 handoff 断言（`tests/test_core.py:126-136`）。

## 设计决策

1. **--engine 是死参数**：`src/arg_parser.py:5` 定义了 `--engine`，但 main.py 全文不读 `args.engine`——引擎选择来自 `configs/general.py:18` 硬编码 `engine_name='local'`；test 模式更直接重建 `Swarm(engine_name='local')`（`examples/customer_service_streaming/main.py:27`）。命令行换引擎是幻觉。
2. **AssistantsEngine 的"更新"分支名不副实**：`if loaded_assistant:` 无 else，无论是否已存在都无条件 `assistants.create`（`src/swarm/engines/assistants_engine.py:66-74`）——说好的 create or update，实际只 create，云端同名助手越积越多。
3. **教 JSON 的范例自己不是合法 JSON**：LOCAL_PLANNER_PROMPT 两个 few-shot 输出示例均缺闭合括号（`configs/prompts.py:170-173`）；而 `src/runs/run.py:27-33` 的截取容错解析恰好兜住模型学坏的自由格式——对"模型输出不可靠"的双重妥协。
4. **mock 的模块级副作用与 role 标注不符**：import `tests/mock_client` 即在模块层真调两次 `create()` 并 print（`tests/mock_client.py:87-96`）——pytest 收集期 stdout 噪声、side_effect 队列被消耗；注释写 `Outputs: role='agent'`（`tests/mock_client.py:90`），实际传入 `"assistant"`（`tests/mock_client.py:74`）——旧注释没跟上代码。

## 新人提示

跑 local 引擎三前提：装好 openai/qdrant/pandas、先跑 `prep_data.py` 灌库（须在示例目录执行，configs/ 与 data/ 全是 `os.getcwd()` 相对路径，`src/swarm/engines/local_engine.py:25` 起如此）、默认模型 `gpt-4-0125-preview`（`src/utils.py:3`）。别指望 `--engine assistants` 切引擎（死参数）；也别给 Engine 基类补继承。读 mock 测试记住它验证的是**框架控制流**而非模型行为：假响应钉死"模型会调什么工具"，断言全落在"框架是否正确执行与切换"。加工具照 `configs/tools/query_docs/` 三件套复制，validator 替你查配对。
