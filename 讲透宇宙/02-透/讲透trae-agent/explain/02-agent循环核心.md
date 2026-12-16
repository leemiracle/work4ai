# 02 Agent 循环核心：BaseAgent 与 TraeAgent

## 角色定位

这一层是 Trae Agent 的"心脏起搏器"：`base_agent.py` 定义抽象循环骨架，`trae_agent.py` 用 SWE-bench 式补丁语义具体化它，`agent_basics.py` 提供状态机数据类，`trae_agent/agent/agent.py:14` 的 `Agent` 工厂接到 CLI。先纠错：CLI 调的 `agent.run()` 在工厂类（`agent/agent.py:59`），真正的主循环是 `BaseAgent.execute_task`（`base_agent.py:147`）——base_agent.py 里没有 `run` 方法。

## 内部结构

`BaseAgent`（`base_agent.py:24`，ABC）构造即装配弹药：`LLMClient`（:37）、从 `tools_registry` 实例化的工具列表（:42-45，注入 `model_provider` 供工具差异化）、可选 Docker 挂载（:47 声明 `None`，:56 起四选一建 `DockerManager`，:65-71 把 `bash/str_replace_based_edit_tool/json_edit_tool` 三件套包进 `DockerToolExecutor` 做容器内代理执行）。:81 顺手 `clear_older_ckg()` 清 CKG 数据库。状态机在 agent_basics.py：`AgentStepState`（:19-26，THINKING/CALLING_TOOL/REFLECTING/COMPLETED/ERROR）是步内五态，`AgentState`（:29-35）是任务级四态，`AgentStep`（:38）承载单步痕迹，`AgentExecution`（:66）聚合步列表、token 与成败。`TraeAgent`（`trae_agent.py:30`）持有五件套工具名（:21-27）与 MCP 配置，`initialise_mcp`（:65-70）在工具表上追加发现的 MCP 工具。

## 外部连接

工厂 `Agent.run`（`agent/agent.py:59-100`）串完整生命周期：`new_task`（:65）→ MCP 初始化（:67-70）→ 控制台打印任务详情（:72-84）→ `execute_task`（:91）→ finally 强制 MCP 清理（:94-95）。`TraeAgent.new_task`（`trae_agent.py:103`，base 抽象在 `base_agent.py:138`）注入项目上下文：系统消息（:123，来自 `prompt/agent_prompt.py:4` 的 `TRAE_AGENT_SYSTEM_PROMPT`）+ 用户消息（:144）。用户消息组装很"SWE-bench"：`[Project root path]`（:131-135，Docker 模式硬编码 `\workspace`）+ `[Problem statement]: We're currently solving the following issue within our repository...`（:137-138），`base_commit/must_patch/patch_path` 经 setattr 落实例（:139-142）。系统提示词是一套七步工程方法论（`agent_prompt.py:14-41`：理解问题→探索定位→**复现 bug（标 Crucial Step）**→调试诊断→实现修复→严格验证→总结），末尾附 sequential_thinking 指南（:45-50）与 `task_done` 收尾（:52）。

## 数据流

主循环 `execute_task`（`base_agent.py:147`）：`while step_number <= self._max_steps`（:163）每轮走 `_run_llm_step`（:166 → :209）——置 THINKING 态、调 `self._llm_client.chat(messages, model_config, tools)`（:216，注意是同步调用未 await）、判完成：完成则 COMPLETED 落 final_result 并 break（:227-230）；LLM 称完成但校验不过则只返回一条"任务未完"user 消息（:233）；否则进 `_tool_call_handler`（:314-352）：无工具调用时怼一句 "It seems that you have not completed the task."（:318-325），有则按 `parallel_tool_calls` 配置走并行或串行执行（:331-334），结果以 `role="user"` + `tool_result` 槽回填（:339）。**关键设计**：每步返回的只是"新消息"，完整对话历史由 LLM client 内部的 `message_history` 累积（`chat` 默认 `reuse_history=True`，`llm_client.py:77`），所以系统提示词不会在第二步丢失。完成判定被 TraeAgent 双重重载：`llm_indicates_task_completed` 改为检查 `task_done` 工具调用（`trae_agent.py:228-233`，覆盖基类按 "done"/"task completed" 等字符串匹配的默认实现 :259-270）；`_is_task_completed` 在 `must_patch=="true"` 时强制 `get_git_diff` + `remove_patches_to_tests` 非空（:235-244），空补丁会收到 :249 的 "ERROR! Your Patch is empty"。超步数即 ERROR（:179-181），finally 中非 keep 模式停容器（:186-188），末尾统一释放工具资源与 MCP 客户端（:191/:196-197）。`TraeAgent.execute_task` 覆写只做收尾：落轨迹 + 把 git diff 写进 `patch_path`（`trae_agent.py:166-168`）。

## 设计决策

- **历史内聚于 client**：把对话状态放进 LLM client 而非 agent，是刻意的解耦——但代价是轨迹记录（`_record_handler` :301-312）依赖步返回值重建视图。
- **钩子式模板方法**：`reflect_on_result`/`llm_indicates_task_completed`/`_is_task_completed`/`task_incomplete_message` 四个钩子默认实现 + TraeAgent 全覆写；且 TraeAgent 把反思直接关掉（:176-178 返回 None），基类的 REFLECTING 态实际从未在 Trae 主线出现。
- **补丁可信度**：`remove_patches_to_tests`（:205-226）借自 aider-swe-bench（:199-203 Apache-2.0 出处），剔除 `/tests/`、`test_`、`tox.ini` 的 diff，防 agent 改测试作弊。
- **`get_git_diff` 用 `os.chdir` 切换再切回**（:180-197）而非 `git -C`，靠 finally 兜底。

## 新人提示

1. `max_steps` 默认值有两处口径：yaml 示例给 200，`cli.py:425` interactive 命令 default=20，别混。
2. 步异常处理（:173-178）会吞掉所有 Exception 转成单步 ERROR 后 break——循环体内抛的任何 bug 都表现为"任务失败"而非崩溃，排障要去看轨迹里的 `step.error`。
3. `new_task` 在无工具且未指定 tool_names 时才注入五件套（:112-119）；配置文件 tools 列表为空时 agent 将裸奔（无 task_done，永远无法正常完成）。
4. MCP 发现失败是静默 continue（`trae_agent.py:89-98`），工具少了先查 `allow_mcp_servers` 白名单。
5. `AgentStep.thought`（`agent_basics.py:49`）从未被赋值——思考内容实际在 `llm_response.content` 里。
