# 02 · WebWeaver —— 两阶段报告生成流水线

## 一、角色定位WebWeaver 是 WebAgent 家族的"长报告生成"成员：输入开放主题，输出带引用的深度 markdown 报告。任务硬切两阶段——先检索后写作：`react_agent_search_id.py:29` 的 `MultiTurnReactAgentSearch` 做多跳搜索沉淀大纲，`react_agent_outline_write.py:27` 的 `MultiTurnReactAgentWrite` 拿大纲与证据写成文。两 Agent 都继承 pip 版 qwen_agent 的 `FnCallAgent` 且真实调了 `super().__init__()`（`react_agent_search_id.py:38`），与 inference/ 主线不同。

## 二、内部结构

- 检索阶段：`run_search_outline.py` 批量入口 → 搜索 Agent；`prompt/search_sys_prompt_2.py:1` 定义"Web Information-Seeking & Outline-Building Master"角色；`prompt/search_user_prompt_id_3.py:3` 的 `SEARCH_USER_PROMPT` 是 11 条硬规则（大纲四级层次 1.1.1.1、小节挂 `<citation><id_N>`、至少重写三次）。
- 写作阶段：`run_write_outline.py` → 写作 Agent；`prompt/write_prompt_multi_hop_2.py:5` 定义 `SYSTEM_PROMPT_multi_turn_write_markdown_v1`（Qwen-writer，分节多轮）；`prompt/user_prompt.py:3` 的 `USER_PROMPT_INST` 与 `:36` 的 `USER_PROMPT_EXAMPLE` 包夹 query。
- 工具层：`tool/tool_search_and_visit.py:24` 的 `SearchAndVisit`（搜索→选 URL→访问三合一）；`tool_select_url.py:31` 的 `SelectURL` 用 6002 摘要模型筛 URL；`tool_retrieve.py:66` 注册 `retrieve` 备写作回查。
- LLM 通道：`dashscope_api.py:9` 的 `call_dashscope`（云端）与 `local_api.py:76` 的 `call_local_server_chat`（本地）；`topsdk/` 为淘宝 TOP SDK 拷贝。

## 三、外部连接

依赖：pip 版 qwen_agent、litellm、tiktoken、transformers、topsdk（仓内 vendored）。外部服务：dashscope compatible-mode（`DASHSCOPE_API_BASE`，`dashscope_api.py:27`）、本地 vLLM 6001 主模型 + 6002 摘要（`run_vllm_search.sh` TP8）、serper.dev、r.jina.ai、阿里 aignite（经 topsdk，`tool_retrieve.py:12`）。阶段耦合：检索输出 jsonl 的 `page_info`/`url2id`/`outline` 即写作输入契约（`react_agent_outline_write.py:193-198`）。

## 四、数据流

**检索阶段**：query + `SEARCH_USER_PROMPT` 组用户消息（`react_agent_search_id.py:152-155`），`llm_generate_cfg["if_infer"]` 为真走 dashscope、否则本地端点（`react_agent_search_id.py:164-173`）。模型输出 `<write_outline>` 大纲与 `<tool_call>`：工具参数被强塞 `page_info`（`react_agent_search_id.py:202`）用于去重；`SearchAndVisit.call` 串起 Search→SelectURL→Visit 并过滤已访问 URL（`tool_search_and_visit.py:82-91`），page_info 经 `save_url2id` 编号（`react_agent_search_id.py:128`），摘要包进 `<material><id_N>` 回填（`react_agent_search_id.py:221`）。大纲跨轮拼接（开闭标签分轮出现时手工缝合，`react_agent_search_id.py:179-187`），每轮追加"更全面、补引用"提示（`react_agent_search_id.py:193`）。预算：40 次调用+84000 token（`react_agent_search_id.py:235`）。
**写作阶段**：`process_page_info` 重建三张映射表，`get_user_prompt` 把证据塞进 `<material>`、大纲 URL 原位换成 `<id_N>`（`react_agent_outline_write.py:171`）；模型按节产出 `<write>` 累积进 `writer_prediction`（`react_agent_outline_write.py:241-243`），回查证据调 `retrieve`（`run_write_outline.py:141`）；上轮 tool_response 被掩码省上下文（`react_agent_outline_write.py:234-239`）；收尾 `add_reference` 展开 References（`react_agent_outline_write.py:141-145`）。

## 五、设计决策

- **两阶段解耦**：大纲是中间产物兼质检闸门——检索断点以 `len(outline)>100` 为成功判据（`run_search_outline.py:97`），写作入口再过滤 `outline<100` 样本（`run_write_outline.py:97-99`），坏大纲不进写作。
- **URL→id 符号化**：全流程用 `<id_N>` 引用证据，末尾统一展开成参考文献，模型不必复制长 URL；`if_infer` 一键切双后端。
- 批判地看：`dashscope_api.py` body 模板硬编码 `"model": "o4-mini-2025-04-16"`（`dashscope_api.py:23`，被 `:38` 覆盖，残留）；Authorization 头放裸 key 无 `Bearer`（`dashscope_api.py:30`），依赖网关宽容；`run_write_outline.py:145` 报错文案说可选 `single_turn`，但该分支未实现、选了必 raise——文档与实现不符。

## 六、新人提示

1. 启动顺序：`run_vllm_search.sh` 先起 6002 摘要服务（SelectURL 依赖），`run_search.sh` 导密钥跑检索，`run_write.sh` 写作；`SUMMARY_MODEL_PATH` 两处要一致。
2. `local_api.py` 前 75 行全是注释旧实现，有效代码从 `:76` 起；模型名读 `INFER_MODEL_PATH`（`local_api.py:93`，由 `run_search_outline.py:46` 写入）。
3. 写作断点判据是 `writer_prediction>2000` 字符（`run_write_outline.py:85`），短报告会被反复重跑。
4. `topsdk/` 有 3 个文件语法残缺（如 `ability304/request/taobao_appip_get_request.py:14` 缺缩进块，AST 不可解析）——不影响 aignite 主链路，但别全量 import 该目录。
5. `SearchAndVisit` 去重依赖检索 Agent 回传的 `page_info`，工具调用格式损坏走 except（`react_agent_search_id.py:212-213`）时证据静默丢失。
6. 大纲缝合只认"首部 >100 字符"的前半段（`react_agent_search_id.py:183`），过短残段丢弃。
