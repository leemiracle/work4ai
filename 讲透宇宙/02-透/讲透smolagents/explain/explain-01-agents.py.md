# 讲透 src/smolagents/agents.py —— agent 循环的心脏

smolagents v1.27.0.dev0（commit 227ef5e4），1813 行，锚按该版实测。

## 一、角色定位

agents.py 回答一个问题：**一个 LLM 如何一步步把任务做完**。全框架只有两个可用实现，共享抽象循环 MultiStepAgent（agents.py:268），其余模块都是围绕这个循环的卫星件。两大范式在此分叉：**ToolCallingAgent**（agents.py:1215）走传统 JSON tool-calling；**CodeAgent**（agents.py:1505）让模型直接写 Python 代码作为动作，是官方主推的 code actions 范式。

## 二、内部结构

`populate_template`（agents.py:102）用 jinja2 `StrictUndefined` 渲染提示词，变量缺失立即报错。`RunResult`（agents.py:196）承载 output、state（success 或 max_steps_error）、steps 与 token 用量。

**MultiStepAgent**（agents.py:268）是 ReAct 骨架：
- `_setup_tools`（agents.py:389）把工具装成 `{name: tool}` 字典；python_interpreter 只给 ToolCallingAgent（agents.py:399），但无条件注入 FinalAnswerTool（agents.py:402）——终止哨兵永远在。
- `run`（agents.py:436）：stream=True 返回生成器，否则物化取末尾 FinalAnswerStep 的 output（agents.py:502）。
- `_run_stream`（agents.py:540）：**主循环**。按 planning_interval 插规划步（agents.py:550-567）；逐 step 消费 `_step_stream`，`is_final_answer=True` 即收束（agents.py:582-592）；超步数则强制模型给最终答案（agents.py:606-607）。
- `step`（agents.py:782）=`list(self._step_stream(...))[-1]`——非流式是流式的物化。
- `save`（agents.py:892）/`from_hub`（agents.py:1065）把 agent 序列化成目录，可推 HF Space。

**ToolCallingAgent._step_stream**（agents.py:1276）调 `model.generate(..., tools_to_call_from=...)`（agents.py:1309），tool_calls 交给 `process_tool_calls`（agents.py:1361）：多调用走 ThreadPoolExecutor 并发（agents.py:1426-1430），图片/音频结果存入 state（agents.py:1392-1399）。`execute_tool_call`（agents.py:1453）先做 state 变量替换（agents.py:1444），再 `validate_tool_arguments` 预检，最后 `tool(**arguments, sanitize_inputs_outputs=True)`（agents.py:1486）。

**CodeAgent._step_stream**（agents.py:1638）：解析代码块（agents.py:1708-1709），包成名为 "python_interpreter" 的伪 ToolCall（agents.py:1715-1721），交 `python_executor(code_action)` 执行（agents.py:1726）；执行器五选一 local/e2b/docker/modal/blaxel（agents.py:1598-1618）。

## 三、外部连接

上游 import：default_tools 的 TOOL_MAPPING/FinalAnswerTool（agents.py:48）、tools 的 BaseTool/Tool/validate_tool_arguments（agents.py:81）、memory 的步骤类型、models 的 ChatMessage 族、local/remote executor、monitoring。下游：`__init__.py:20` 注释「Above noqa avoids a circular dependency due to cli.py」钉版导入序，agents 必须先于 cli 进场，gradio_ui/cli.py 消费这里的类。run 里 send_variables/send_tools（agents.py:490-492）注入 state 与工具：本地执行器收活对象（local_python_executor.py:1763），远程收源码（见 tools 篇）。

## 四、数据流

一次 CodeAgent.run 的完整穿越：run（agents.py:436）写 system_prompt、追加 TaskStep（agents.py:488）→ send_tools 注入执行器（agents.py:492）→ 主循环（agents.py:545）→ _step_stream（agents.py:1638）：取历史消息 → model.generate（stop_sequences 含闭合标签，agents.py:1651-1654）→ 缺闭合标签则补上"示范"（agents.py:1690-1695）→ 解析 code_action → 执行（agents.py:1726）→ observation=执行日志+末段输出（agents.py:1733）→ yield ActionOutput（agents.py:1764）。模型代码调 final_answer(x) 时，执行器把 FinalAnswerTool 包装成抛 FinalAnswerException（local_python_executor.py:1630-1636），异常转成 is_final_answer=True，循环据此收束（agents.py:582-592），落 FinalAnswerStep（agents.py:609）。

## 五、设计决策

1. **流式优先**：step 是 _step_stream 的物化（agents.py:782），一份实现避免双份维护。
2. **终止即工具**：final_answer 同一机制在两范式落地——CodeAgent 走异常信号，ToolCallingAgent 走名字判定（agents.py:1406），循环逻辑不感知范式差异。
3. **错误两级分流**：AgentGenerationError 是实现 bug 直接 raise（agents.py:594-596）；其他 AgentError 归因模型，记入步骤记忆继续迭代（agents.py:597-599）。
4. **state 变量名传递**：跨步传大对象靠 `self.state["image.png"]`，参数里写字符串名即被换成真值（agents.py:1444-1451）。
5. **远程执行器禁 managed agents**（agents.py:1608-1609）：子 agent 是活对象，无法序列化进沙箱。
6. **AGENT_REGISTRY 白名单**（agents.py:1810）：from_dict 只认两个类名，堵住动态加载攻击面。

## 六、新人提示

阅读顺序：MultiStepAgent.run → _run_stream → 两个子类的 _step_stream → process_tool_calls。易错点：① `system_prompt` 是只读 property（agents.py:358-362），改提示词去动 prompt_templates；② stream=True 返回生成器，不迭代就什么都不执行；③ 两类 agent 对同一工具用不同提示词渲染（平文本 vs 函数签名），换类型时效果会变；④ max_steps 打满不是报错而是强制总结，看 RunResult.state；⑤ 远程 executor 配 managed agents 直接抛异常。
