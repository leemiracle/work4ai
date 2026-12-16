# 讲透工具体系三文件 —— tools.py / default_tools.py / tool_validation.py

smolagents v1.27.0.dev0（commit 227ef5e4），锚实测。

## 一、角色定位

三文件一个系统：**tools.py**（1422 行）回答"什么是工具"——Tool 基类、@tool 装饰器、ToolCollection、PipelineTool 与 Hub 往返；**default_tools.py**（698 行）是成品工具库，并交付全框架最重要的 FinalAnswerTool（循环终止哨兵）；**tool_validation.py**（263 行）是 AST 门禁，保证工具类可安全序列化重放。哲学：name/description/inputs/output_type 四类属性是唯一事实源，驱动一切下游消费。

## 二、内部结构

**tools.py**：`validate_after_init`（tools.py:70）经 `__init_subclass__`（tools.py:140）挂进每个子类，实例化即自动校验。BaseTool（tools.py:98）是 ABC，Tool（tools.py:106）要求四类属性；validate_arguments（tools.py:144）强校验 inputs，forward 形参须与 inputs 键一致（包装器可豁免，tools.py:1217）。`__call__`（tools.py:231）做懒 setup 与 sanitize_inputs_outputs 模态转换。to_code_prompt（tools.py:258）/to_tool_calling_prompt（tools.py:289）把同一 schema 分别投影成 Python 函数声明（给 CodeAgent）与平文本（给 ToolCallingAgent）。Hub 往返一族：save（tools.py:390）、from_hub（tools.py:517）等。launch_gradio_demo（tools.py:794）按类型映射生成 UI；load_tool（tools.py:840）设 trust_remote_code 门槛。ToolCollection（tools.py:895）含 from_mcp（tools.py:951，MCPAdapt）。`@tool`（tools.py:1061）从 type hints+docstring 抽 schema 动态造 SimpleTool 并重建类源码（tools.py:1114-1164）——代码动作范式的翻译官。PipelineTool（tools.py:1171）把 HF pipeline 封装成 encode/forward/decode 三段。get_tools_definition_code（tools.py:1335）把工具字典编译成可执行源码；validate_tool_arguments（tools.py:1361）是运行时类型闸。

**default_tools.py**：PythonInterpreterTool（default_tools.py:39）让 ToolCallingAgent 也能执行代码。FinalAnswerTool（default_tools.py:83）name="final_answer"、output_type="any"、forward 原样返回——是信号不是变换。UserInputTool（default_tools.py:93）人类在环。搜索族：DuckDuckGo（default_tools.py:104）/Google（:162）/ApiWebSearch（:249）/WebSearch（:342）/VisitWebpage（:491）/Wikipedia（:547）。SpeechToTextTool（default_tools.py:646）是 PipelineTool。TOOL_MAPPING（default_tools.py:678）只收 3 件；PreTool（default_tools.py:30）是 legacy 数据壳。

**tool_validation.py**：MethodChecker（tool_validation.py:11）是 ast.NodeVisitor，收集未定义名与本地 import；validate_tool_attributes（tool_validation.py:157）要求 __init__ 参数带默认值（注释原话 "Args chosen at init are not traceable"）、类属性只能是字面量、name 是合法标识符常量。

## 三、外部连接

agents.py:48 拿 TOOL_MAPPING/FinalAnswerTool，:81 拿 BaseTool/Tool/validate_tool_arguments；execute_tool_call（agents.py:1453）先验证（agents.py:1476）再执行工具。Tool.save（tools.py:353）调 validate_tool_attributes 做序列化门禁；get_tools_definition_code 的消费方是远程执行器（remote_executors.py:110），本地执行器直接收活对象（local_python_executor.py:1763）。

## 四、数据流

**装配线**：构造时无条件注入 FinalAnswerTool（agents.py:402）→ run 时 send_tools（agents.py:492）→ 本地执行器把工具合入 static_tools；远程执行器走 get_tools_definition_code（tools.py:1335）：validate → instance_to_source 还原源码 → 拼桩 Tool 类与实例化行 → 整段源码进沙箱。**调用线**：模型吐 tool call → execute_tool_call（agents.py:1453）→ validate_tool_arguments（tools.py:1361）预检 → Tool.__call__（tools.py:231）：首次触发 setup → handle_agent_input_types → forward → handle_agent_output_types。

## 五、设计决策

1. **schema 单源**：inputs 字典同时喂校验（tools.py:144）、双范式提示词（tools.py:258/289）、Gradio 映射（tools.py:807）、运行时检查（tools.py:1361）。
2. **源码即序列化格式**：远程执行只能传源码，工具必须可从源码重建——tool_validation 全部规则（init 默认值、字面量类属性、禁本地 import）皆源于此；MethodChecker 拦截未定义属性，防 prompt injection 借工具持久化。
3. **双范式投影**：同一 Tool 既是 JSON schema 又是 Python 函数，CodeAgent 把工具当可组合函数连调编排，这是押注 code actions 的物质基础。
4. **终止哨兵**：FinalAnswerTool 的 forward 是恒等映射，价值全在名字；CodeAgent 侧另有 fix_final_answer_code 防模型把它当变量赋值。
5. **懒 setup**（tools.py:251）：重模型加载推迟到首次调用。
6. **docstring 即契约**：@tool 的描述来自 docstring 解析，零样板但换格式即碎。

## 六、新人提示

上手：Tool 四属性 → @tool → 任读一个搜索工具 → 对照 tool_validation 报错。易错点：① @tool 函数必须全 type hints 且 docstring 含 "Args:" 段，缺 return hint 直接抛异常；② 工具 name 是合法 Python 标识符（CodeAgent 里会变成变量名），且别叫 final_answer；③ inputs 的 type 用 "integer" 不是 "int"（AUTHORIZED_TYPES 白名单，tools.py:82）；④ forward 形参必须与 inputs 键严格一致，否则实例化即报错；⑤ 方法内别 import 本地模块，本地能跑、远程必炸；⑥ 搜索能力要显式加工具，TOOL_MAPPING 只有 3 个基础件。
