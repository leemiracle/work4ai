# 01 · inference/ —— 顶层通用 ReAct 主线
## 一、角色定位

`inference/` 是 Tongyi-DeepResearch-30B 的主推理入口。README 明确推理期兼容两种范式：ReAct 用于"严格评测模型核心内生能力"，IterResearch 冲上限——本目录就是 ReAct 线。核心是 `react_agent.py:47` 的 `MultiTurnReactAgent`：类声明继承 pip 版 qwen_agent 的 `FnCallAgent`（`react_agent.py:10`），但把多轮循环在 `_run` 里全部重写为文本协议驱动，父类只贡献类型外壳。

## 二、内部结构

- `react_agent.py`（248 行）：Agent 本体。模块级 `TOOL_CLASS` 实例化五工具建 `TOOL_MAP`（`react_agent.py:31-38`）；`call_server` 直连本地 vLLM；`_run` 是主循环（`react_agent.py:120`）；`custom_call_tool` 做分派（`react_agent.py:228`）。
- `prompt.py`（51 行）：`SYSTEM_PROMPT` 内嵌五工具 JSON 签名与 `<tool_call>` 输出约定，尾部留 `Current date: ` 运行时拼日期（`prompt.py:35`，对应 `react_agent.py:134`）；`EXTRACTOR_PROMPT`（`prompt.py:37`）是 visit 的网页摘要提示词，输出 rational/evidence/summary 三字段 JSON。
- `run_multi_react.py`（229 行）：批量入口，`ThreadPoolExecutor(max_workers=20)` 并发（`run_multi_react.py:174`）。
- `run_react_infer.sh`：8 卡各起一个 vLLM 占 6001-6008 再放行。
- 五工具：`tool_search.py`（Serper 网页搜索，中文 query 自动切 China/cn 参数，`tool_search.py:42-48`）、`tool_visit.py`（r.jina.ai 抓正文+LLM 摘要）、`tool_scholar.py`（Serper `/scholar`，`tool_scholar.py:41`）、`tool_python.py`（sandbox_fusion 远端执行，`tool_python.py:6`）、`tool_file.py`（文件解析门面）。
- `file_tools/`：`file_parser.py` 的 `SingleFileParser`（`file_parser.py:464`）持 15 种格式分派表（`file_parser.py:481-498`）；`idp.py` 封装阿里 docmind（`idp.py:21`）；`video_agent.py`+`video_analysis.py` 管音视频。

## 三、外部连接

依赖侧：pip 版 qwen_agent（只用 schema、BaseTool/register_tool、settings 等基础设施，不用其 Agent 循环）、openai SDK、json5、tiktoken、transformers、sandbox_fusion、docmind SDK。服务侧：google.serper.dev（search/scholar 共用 `SERPER_KEY_ID`）、r.jina.ai（`JINA_API_KEYS`）、sandbox 集群（`SANDBOX_FUSION_ENDPOINT` 多端点，`tool_python.py:24-25`）、摘要 LLM（`API_KEY`/`API_BASE`/`SUMMARY_MODEL_NAME`，`tool_visit.py:100-102`）。无内部消费者。

## 四、数据流

输入 jsonl 每行一个 question → `run_multi_react.py` 按 `total_splits/worker_split` 分片（`run_multi_react.py:75-80`），按 question 做粘性轮询端口分配（`run_multi_react.py:136-140`）→ 并发调 `test_agent._run` → 主循环：messages 初始为 system+user，每轮 `call_server` 用 OpenAI client 打 `http://127.0.0.1:{port}/v1`，stop 序列拦 `<tool_response>` 防模型自演观察（`react_agent.py:77`），失败指数退避重试 10 次（`react_agent.py:102`）→ 含 `<tool_call>` 则 json5 解析出 name/arguments 调工具，结果包成 `<tool_response>` 以 user role 回填（`react_agent.py:177-179`）→ 出现 `<answer>` 即终止。三重预算：150 分钟墙钟（`react_agent.py:140`）、`MAX_LLM_CALL_PER_RUN` 默认 100 次（`react_agent.py:29`）、上下文 110*1024 token（`react_agent.py:186`）——超限时注入"停止调工具、立即给答案"指令强制收尾（`react_agent.py:193`）。

## 五、设计决策

- **绕过 FnCallAgent 标准流**：`_run` 直接返回结果 dict 而非迭代器，LLM 调用不走父类 `self.llm` 而是自建 OpenAI client。评测需要完全掌控终止条件、预算与格式，qwen_agent 流式管道与裸 vLLM 端点+文本协议不匹配——继承只为复用工具基类。
- **主/摘要模型分离**：visit 压缩用独立 `SUMMARY_MODEL_NAME`（`tool_visit.py:102`），摘坏不伤主模型。
- 批判地看：`__init__` 只摘 llm dict 两键、不调 `super().__init__()`（`react_agent.py:53-54`），`run_multi_react.py:169` 传入的 `function_list` 被静默丢弃，真正工具集是模块级 `TOOL_CLASS`——签名与行为不符。`_run` 注解 `data: str` 实收 dict（`react_agent.py:120`）。`tool_python.py:80` 重试文案写 "/5"，实际 `range(8)` 但 `attempt == 4` 就返回（`tool_python.py:98`），后 3 次重试是死代码。上下文预算两套口径：`_run` 内 110*1024 vs `llm_cfg` 的 320000（`run_multi_react.py:158`），互不感知。

## 六、新人提示

1. 环境变量是运行前提：`SERPER_KEY_ID`、`JINA_API_KEYS`、`API_KEY`/`API_BASE`/`SUMMARY_MODEL_NAME`、`SANDBOX_FUSION_ENDPOINT`、`USE_IDP`（默认 True，`file_parser.py:34`——内网不可达 docmind 时 PDF 先经 10 轮×10s 轮询失败才回退本地，`file_parser.py:63-67`，建议设 False）。
2. 换卡数同步改两处：`run_react_infer.sh` 的 vLLM 列表与 `run_multi_react.py:113` 的 `planning_ports`。
3. 断点续跑以 question 字符串为去重键（`run_multi_react.py:103`），重复 question 被静默跳过。
4. `MAX_LLM_CALL_PER_RUN` 在 `react_agent.py:29` 被 import 后立即用环境变量覆盖，改 qwen_agent 设置无效。
5. visit 截断链三级：95000 token → 乘 0.7 递减 → 兜底 25000 字符（`tool_visit.py:197-214`）；多 URL 访问有 900 秒总时限（`tool_visit.py:84`）。
6. `parse_file` 根路径硬编码 `./eval_data/file_corpus`（`react_agent.py:236`），须从仓根起跑，否则解析全 404。
