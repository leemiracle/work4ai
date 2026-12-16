# 03 · vl_search_r1 —— 内嵌 qwen_agent 框架剖析

## 一、角色定位WebWatcher 是视觉语言深度研究 agent（BrowseComp-VL 基准提出者），`infer/vl_search_r1/` 下完整 vendor 了一份 qwen_agent 快照（目录 `qwen-agent-o1_search`，`__init__.py:1` 标 v0.0.15）。它是评测链的"轮子层"：`scripts_eval/agent_eval.py:18` import 的 `Qwen_agent`（定义在 `scripts_eval/mmrag_r1/llm_agent/qwen_tool_call.py:18`，继承 `qwen_agent.Agent`）踩这套内嵌框架跑七个评测集（hle/gaia/livevqa/mmsearch/simplevqa/bc_vl_v1/v2，`agent_eval.py:467-479`）。

## 二、内部结构

- `agent.py`：`Agent(ABC)` 抽象基类（`agent.py:16`）——持 `function_map`（`agent.py:47`）、`run` 做消息归一与 system 注入（`agent.py:96-99`）后驱动抽象 `_run`（`agent.py:114`）；`_call_llm`（`agent.py:189`）与 `_call_tool`（`agent.py:217`）供子类复用；`run_batch` 走 `parallel_exec` 并发（`agent.py:185`）；`BasicAgent`（`agent.py:310`）直通 LLM。
- `llm/`：12 个单元。`schema.py` 是 pydantic 消息契约（`schema.py:5` 起角色常量与 Message 模型）；`function_calling.py:9` 的 `BaseFnCallModel` 是函数调用模拟基类；后端八家——`oai.py:22` 的 `TextChatAtOAI`、`qwen_dashscope.py` 的 `QwenChatAtDS`、`qwenvl_dashscope.py:17` 的 `QwenVLChatAtDS`（本地图片经 `_format_local_files` 转 file:// URI，`qwenvl_dashscope.py:93`）、`qwenvl_oai.py`、`qwenaudio_dashscope.py`（继承 VL 注册）、`qwenomni_dashscope.py` 全模态、`azure.py`、`openvino.py`。
- `memory/memory.py:18`：`Memory(Agent)` 文件管理型记忆 Agent，默认挂 `retrieval`（`memory.py:50`）做 RAG 存取，`_run` 存文件+按末轮 query 检索（`memory.py:64`）。
- `settings.py`：旋钮——`DEFAULT_MAX_INPUT_TOKENS` 30000（`settings.py:6`）、`MAX_LLM_CALL_PER_RUN` 8（`settings.py:9`）。
- `utils/qwen.tiktoken`：151643 行 BPE 词表，配 tokenization_qwen.py。
- `tools/`：除上游标准件，`vl_search_text.py:55` 注册 `VLSearchText`、`vl_search_image.py:58` 注册 `VLSearchImage`。

## 三、外部连接

上游血统：QwenLM/qwen-agent v0.0.15 快照，为 VL 搜索线定点魔改（见第五节）。对内：`Qwen_agent` 装配 `['web_search','VLSearchImage','visit','code_interpreter']` 四工具（`qwen_tool_call.py:52`）；`get_chat_model`（`llm/__init__.py:15`）是唯一实例化入口——`model_type` 显式分发，oai/qwenvl_oai 遇 dashscope 自动改写为 compatible-mode 端点（`llm/__init__.py:46-50`），未指定按模型名推断：含 `-vl` 走视觉（`llm/__init__.py:67`）、`-audio` 走语音、含 `qwen` 走 DashScope 文本（`llm/__init__.py:75`）。inference/ 与 WebWeaver 用 pip 版 qwen_agent，本目录是仓内第二份拷贝，互不引用。

## 四、数据流

评测 jsonl（question+图片 base64）→ `agent_eval.py` 并发调 `Qwen_agent` → `Agent.run` 深拷贝消息、dict 归一为 Message、注入 system_message → 子类 `_run` 多轮循环：`_call_llm` 把 functions 与消息交后端（`BaseFnCallModel` 把 OpenAI 风格 function calling 适配到原生补全模型），流式吐增量；`_detect_tool`（`agent.py:286`）从 Message.function_call 拆出工具名与参数 → `_call_tool` 查 `function_map` 执行，字符串直接回传、多模态 ContentItem 透传、其余 json 序列化（`agent.py:259-264`）→ 循环直到无工具调用。Memory 线独立：文件落知识库再按 query 检索（`memory.py:117`）。`MAX_LLM_CALL_PER_RUN=8` 为短链 VQA 调校，远低于 inference 主线的 100。

## 五、设计决策

- **vendor 而非依赖**：锁死框架行为、可自由魔改，代价是与上游分叉。
- **魔改点实证**：①`__init__.py:3` 注释掉 `MultiAgentHub` import 但 `__all__` 仍列它——`from qwen_agent import MultiAgentHub` 直接 ImportError；②`settings.py:27` 新增 `DEFAULT_ENABLE_SWITCH_VL`，全库无消费者，死配置；③`agent.py:232` 的 `except (CIServiceError, DocParserError)` 两类分别定义在 `tools/code_interpreter_http.py:13` 与 `tools/simple_doc_parser.py:79`，但 agent.py 未 import——工具一旦抛异常，except 求值先触发 `NameError`，"错误处理"本身是错的；④`VLSearchText`/`VLSearchImage` 与 `simple_doc_parser.py` 是视觉搜索线定点扩展。
- 批判地看：`run` 的 `_return_message_type` 推断（全 dict 才返回 dict）易让上层拿到意外类型；`agent.py:49` 裸 `print` 是调试残留。

## 六、新人提示

1. 这是 v0.0.15 历史快照，别按上游最新文档理解 API（如 `run_batch` 的 system 注入被注释禁用，`agent.py:146-156`）。
2. 触发 `agent.py:232` 那条 except 前先补 import，否则工具异常以 NameError 炸出，更具误导性。
3. `qwen.tiktoken`（151643 行）须与 `tokenization_qwen.py` 同目录，挪目录致初始化失败。
4. 评测入口是 `scripts_eval/agent_eval.py` 而非 vl_search_r1；eval_data 的 jsonl 需配 `download_image.py` 先落图。
5. `Qwen_agent` 的 `web_search` 依赖 dashscope 侧注册，`VLSearchImage/VLSearchText` 走自建检索——两套后端都要配通。
6. 兄弟目录 `WebAgent/` 根下的 gitignore 实为 `.gitigore`（缺 n 拼写错误，实测磁盘名），该目录忽略规则从未被 git 生效；仓内多处 vendor 拷贝（本篇 qwen_agent、WebWeaver 的 topsdk）均不升级，读代码先确认在哪份拷贝里。
