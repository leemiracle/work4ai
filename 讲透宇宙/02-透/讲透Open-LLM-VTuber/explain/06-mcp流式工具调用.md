# MCP 工具桥——流式输出中的 JSON 检测与工具执行

## 角色定位

主播的"嘴"由 LLM 流式驱动，但查时间、搜网页需要真实动作——mcpp 包就是伸向外部世界的"手"。三件套分工：`tool_manager` 预存双格式工具清单，`json_detector` 在流式文本里截获调用意图，`tool_executor` 把调用派发到 stdio 进程并把结果翻译回各家 API 方言。注册表 `mcp_servers.json` 默认只有 time 与 ddg-search 两个 uvx server（mcp_servers.json:3-9）。桥上有三条车道：Claude 原生 tool_use、OpenAI function calling、Prompt 模式兜底；仅最后一条用得上 StreamJSONDetector，前两条的工具调用来自 API 结构化事件，不经过文本检测。

## 内部结构

StreamJSONDetector（json_detector.py:6）是零依赖状态机，心脏是四个缓冲区（json_detector.py:10-13）：`buffer` 存未完成文本、`potential_jsons` 存候选 `{` 位置、`completed_jsons` 存已解析对象、`processed_ranges` 存已处理区间。process_chunk 增量喂入每个流式片段（:15-34）：拼接 buffer → 从旧长度处向后扫新的 `{`（_find_potential_starts，:36-44，落在已处理区间的跳过）→ _try_parse_jsons 收割（:60-88）。先按位置排序（:70）外层优先，内层嵌套 `{` 因落入 processed_ranges 被跳过（:74）。_extract_json 用花括号计数栈找候选终点（:100-108），栈归零后 json.loads 才是最终裁判（:114）；解析失败仅告警并返回 None（:117-121），候选保留待下个 chunk 重试。

ToolExecutor（tool_executor.py:18）持 mcp_client 与 tool_manager（:19-25），核心 execute_tools 是 async generator（:155-301）：先经 parse_tool_call 归一两种入参（:27-76）——ToolCallObject 走 OpenAI 式，arguments 是 JSON 字符串需 json.loads（:44）；dict 走 Claude 式，input 已是对象（:57）。执行前 yield running（:207-215），执行后 yield completed/error（:268-289），最后以 `{"type":"final_tool_results"}` 收尾（:301）。ToolManager（tool_manager.py:7）最薄：缓存双格式列表（:21-26）按模式取用（:42-50）。

## 外部连接

上游是 BasicMemoryAgent：构造时一次取齐双格式工具表（basic_memory_agent.py:73-79）并自建 detector（:69）；chat 工厂按 LLM 类型分派——ClaudeAsyncLLM 走 Claude 模式、OpenAICompatibleAsyncLLM 走 OpenAI 模式（:606-615）。下游：run_single_tool 先 get_tool 查 related_server（tool_executor.py:312-331），再由 MCPClient.call_tool（mcp_client.py:101）派发，返回 metadata 与 content_items。装配在 service_context.py:142-146：ToolAdapter 产出双格式工具表后构造 ToolManager。tool_call_status 事件由 conversations/single_conversation.py:95 转发前端。

## 数据流

Claude 路径（basic_memory_agent.py:290-401）：text_delta 直接透传，tool_use_complete 累积进 pending_tool_calls（:320-333）；:344 判定有挂起调用后，过滤空文本块、把含 tool_use block 的 assistant 消息入列（:345-357），再调 execute_tools(caller_mode="Claude")（:376-379）；anext 循环撞 final_tool_results 即停，其余 yield 给前端（:380-387）；tool_result block 包装成 user 消息回填（:393-394），continue 进入下一轮 LLM 调用。

OpenAI 路径双态。原生态收 ToolCallObject 列表（:464-483），结果以 role:"tool" 消息 extend 回 messages（:572-573）。若端点不支持工具，流里出现 `__API_NOT_SUPPORT_TOOLS__` 哨兵（:484），当场切 prompt 模式、disable 工具表、reset detector（:488-493）。Prompt 态不传 tools 参数（:423），改为把 mcp_prompt_string 注入 system prompt（:416-419），模型在正文里写 JSON 表达调用意图；每个文本 chunk 同步喂 detector（:442），一旦检出完整 JSON 立即 break——break 在 yield 之前（:451 先于 :459），含 JSON 的 chunk 被吞掉、不会念成台词，这正是"流式 JSON 检测"的意义。检出后 process_tool_from_prompt_json 校验三键 mcp_server/tool/arguments（tool_executor.py:130-133），结果拼成 user 消息回填（:531-539）。

## 设计决策

其一，三模式归一：execute_tools 用 caller_mode 吃下三种调用方，format_tool_result 分叉三种回填格式（tool_executor.py:102-121），两条 agent 循环结构对称，新增后端只需扩 Literal。其二，优雅降级链：原生 tool_use → function calling → Prompt 模式，让任意 OpenAI 兼容端点（含本地小模型）也能调工具，代价是放弃结构化保证。其三，粗筛快、解析严：花括号栈 O(n) 扫描但不感知字符串字面量——JSON 值里含裸 `{` 会误计数——json.loads 兜底判生死，失败的候选留到下个 chunk 重试。其四，诚实的不对称：工具返回图片时 Claude 收 base64 block（:239-263），OpenAI/Prompt 只得一句 "[Tool returned N image(s)]" 注记（:264-265），不做越权转码。其五，解析失败不破坏协议：parse_error 分支仍格式化错误结果回填 LLM（:193-203），避免下一轮请求因缺 tool_result 直接 400。

## 新人提示

先跑 json_detector.py 自带演示（:140-158）建立直觉。三个坑：buffer 只增不减、整轮驻留内存，跨轮必须 reset（:131-136）；外层 JSON 尚未闭合时，已闭合的内层对象会被提前当独立 JSON 检出（_extract_json 从内层 `{` 起栈即可归零）；detector 仅在 Prompt 模式生效，Claude 循环里没有它的调用。调试认准日志前缀：MCPC（mcp_client）、TM（tool_manager.py:37-39 的 get_tool 警告）。加新 server 只需在 mcp_servers.json 增一段 command/args。stagehand_navigate 的 liveViewData 特判（tool_executor.py:281-287）是范例：富展示走 status_update 附加字段，不动协议本身。
