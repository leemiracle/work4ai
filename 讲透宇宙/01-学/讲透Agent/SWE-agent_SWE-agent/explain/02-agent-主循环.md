# 02 · agent 层：DefaultAgent 主循环与 RetryAgent 编排

## 一、角色定位

`sweagent/agent/agents.py` 是知识图谱里度数最高的模块之一（29 条边），因为它是全仓真正的"心脏"——run 层只是调度外壳，模型层只是 API 客户端，而 `DefaultAgent`（`agents.py:443`）定义了"一个软件工程 agent 到底怎么思考、行动、纠错、提交"。它实现的是 ReAct 式的 action/observation 循环，但工程密度远超教科书版本：requery 纠错、autosubmission 兜底、成本/上下文/超时五类熔断、trajectory 与 history 双账本。`RetryAgent`（`agents.py:257`）则是套在 DefaultAgent 外面的 best-of-N 编排器，把"一次解题"升级为"多次尝试+评审选优"。图谱把 agents.py 标为高复杂度枢纽，本质原因是：模型层、工具层、环境层、hook 层全部在这里汇合。

## 二、内部结构

**配置三态**。`AgentConfig`（`agents.py:196`）是 `DefaultAgentConfig | RetryAgentConfig | ShellAgentConfig` 的 left-to-right 联合类型，`get_agent_from_config`（`agents.py:242-254`）按 `type` 字段分发——`default`/`retry`/`shell`（shell 延迟导入避免循环依赖，`agents.py:248-249`）。`DefaultAgentConfig`（`agents.py:149`）四大件：`templates`（Jinja2 消息模板）、`tools`（工具束）、`history_processors`（`agents.py:155`，默认 `DefaultHistoryProcessor`）、`model`；外加 `max_requeries=3`（`agents.py:158-161`）。

**内部控制流异常五连**（`agents.py:199-216`）：`_BlockedActionError`/`_RetryWithOutput`/`_RetryWithoutOutput`/`_ExitForfeit`/`_TotalExecutionTimeExceeded` 全是"仅用于流程跳转"的私有异常，配套三个哨兵 token（`agents.py:219-221`，如 `###SWE-AGENT-RETRY-WITH-OUTPUT###`）——工具脚本在 stdout 里打印 token，agent 在观察结果里检索到就抛对应异常，这是工具层反向控制 agent 循环的隐藏信道。

**模板体系 TemplateConfig**（`agents.py:60`）管所有发给模型的文本：`system_template`/`instance_template`/`next_step_template`（`agents.py:66-67`）；观察超长的裁剪模板（`agents.py:69-74`）配合 `max_observation_length=100_000`（`agents.py:79`）；bash 语法错误回查模板（`agents.py:102-107`）；命令超时取消模板（`agents.py:112-117`）。`model_post_init`（`agents.py:122-125`）做演示路径转绝对路径、空输出模板回退；`validate_template_jinja_syntax`（`agents.py:127-133`）对所有 `*_template` 字段跑可疑语法预警。

**调用栈分层**（自外向内）：`run()`（`agents.py:1265-1294`）→ `step()`（`agents.py:1235-1263`）→ `forward_with_handling()`（`agents.py:1062-1218`）→ `forward()`（`agents.py:1006-1060`）→ `handle_action()`（`agents.py:936-1004`）→ `handle_submission()`（`agents.py:870-905`）。每层只管一件事：run 管"循环到 done"，step 管"记账"，handling 管"错误分类"，forward 管"模型查询+解析"，handle_action 管"环境执行"。

**RetryAgent 结构**：`setup()`（`agents.py:290-301`）挂 `retry_loop`（来自 `reviewer.py` 的 `ScoreRetryLoop`/`ChooserRetryLoop`）；`_setup_agent()`（`agents.py:303-319`）按尝试轮次取 `agent_configs[i % len]` 并把剩余预算 clamp 进子 agent 的单例成本上限（`agents.py:307-310`）；`_next_attempt()`（`agents.py:321-326`）调 `env.hard_reset()` 彻底重启环境再换下一个子 agent；主循环（`agents.py:413-431`）在子 agent 提交后调 `self._rloop.on_submit(...)` 送评审，`retry()` 返回真就 `step_output.done = False` 强行续命。最终 `save_trajectory(choose=True)`（`agents.py:432`）由 `get_best()` 选出最优尝试，返回"全局"而非"最后一次"的提交（`agents.py:435-440`）。

## 三、外部连接

- **模型层**：`agents.py:1042` 的 `self.model.query(history)` 是唯一调用点；`agents.py:467-470` 在构造时按模型类型覆写解析器——`HumanThoughtModel` 强制 `ThoughtActionParser`，`HumanModel` 强制 `ActionOnlyParser`（人类不需要格式约束）。stat 统计经 `self.model.stats` 汇入（`agents.py:356`、`agents.py:1258`）。
- **工具层**：`tools.parse_actions`（`agents.py:1045`）把模型输出切成 thought/action；`tools.get_state`（`agents.py:993`）取环境状态注入观察模板；`tools.should_block_action`（`agents.py:946`）执行 blocklist；`tools.install`（`agents.py:593`）在 setup 时把命令束装进容器（详见第 4 篇）。
- **环境层**：`env.communicate`（`agents.py:963-967`）执行动作，超时上限 `tools.config.execution_timeout`；`env.interrupt_session`（`agents.py:977`）打断卡死命令；`env.read_file("/root/model.patch")`（`agents.py:887`）读提交。
- **hook 层**：`CombinedAgentHook` 聚合 14 个回调点（`hooks/abstract.py:10-53`），从 `on_model_query`（`agents.py:1029`）到 `on_actions_generated`（`agents.py:1051`）、`on_step_done`（`agents.py:1262`）——GUI 后端、进度条全靠这些缝隙注入。
- **log 体系**：`get_logger("swea-agent", emoji="🤠")`（`agents.py:473`）。

## 四、数据流

一次 `step()` 的完整数据流：

1. **组装查询**：`self.messages` property（`agents.py:539-551`）先按 `entry["agent"] == self.name` 过滤历史（RetryAgent 场景下多 agent 共账本不串台），再串行过所有 history_processors 链。
2. **模型查询**（forward）：有 `action_sampler` 走采样器（`agents.py:1031-1040`），否则 `model.query`；输出拆成 `step.thought/step.action`（`agents.py:1045`），thinking_blocks 与 tool_calls 一并挂上（`agents.py:1046-1049`）。任何异常都把 step 对象附着到异常上再抛（`agents.py:1053-1060`）——下游 handler 因此能拿到出错时的完整现场。
3. **执行**（handle_action）：blocklist 检查 → `exit` 命令直接终局（`agents.py:949-956`）→ `guard_multiline_input` 防护后 `env.communicate`（`agents.py:961-967`）→ 命中 `CommandTimeoutError` 则计数、打断会话、渲染超时模板（`agents.py:968-987`），连续超时计数器在成功后清零（`agents.py:988-989`）→ 检查三个哨兵 token（`agents.py:995-1002`）→ `handle_submission` 看 observation 里有没有 `submit` 命令，有就读 `/root/model.patch` 填 `step.submission` 并 `done=True`（`agents.py:883-903`）。
4. **纠错环**（forward_with_handling）：`n_format_fails < max_requeries` 循环里，`FormatError`/`_BlockedActionError`/`BashIncorrectSyntaxError` 三类触发 requery（`agents.py:1120-1141`）——`get_model_requery_history`（`agents.py:789-821`）把错误模板作为**临时** user 消息拼在正式历史之后，纠错成功则错误记录不进 history（但进 trajectory，`agents.py:1092`）；`ContentPolicyViolationError` 直接重采样（`agents.py:1130-1134`）；`ContextWindowExceededError`/`CostLimitExceededError`/`RetryError`/`SwerexException` 等九类直接走 `handle_error_with_autosubmission`（`agents.py:1076-1086`）——先探测 deployment 是否还活着（`agents.py:831`），死了就从最后一步 trajectory 的 `state["diff"]` 里捞补丁（`agents.py:836-845`），活着就手动跑 `git add -A && git diff --cached > /root/model.patch`（`agents.py:856-859`）再强制提交。唯一要透传的是 `TotalCostLimitExceededError`（`agents.py:1180-1181`），批处理靠它停全批。
5. **双账本落盘**：`step()` 尾部把 submission/exit_status/edited_files30·50·70（`agents.py:907-934` 生成三种上下文长度的改动文件视图）写进 `self.info`（`agents.py:1255-1258`），`add_step_to_trajectory`（`agents.py:1220-1233`）追加轨迹；`run()` 每步都 `save_trajectory`（`agents.py:1286`）——崩溃也保有到最后一步的 .traj。

## 五、设计决策

**决策一：异常即控制流 + 异常携带现场**。五类私有异常配三个 stdout token，让纯 bash 工具（不能抛 Python 异常）也能精确操纵循环语义；`e.step = step`（`agents.py:1059`）则是"异常处理需要出错时的中间产物"这一需求的极简实现，避免了层层传参。

**决策二：history 与 trajectory 分账**。history 是给模型看的（会被 requery 临时消息、processors 压缩影响），trajectory 是给人类/评测看的全量真账（`agents.py:481-482` 注释明确分工）。纠错失败不计入 history 是防"错误示范污染"，计入 trajectory 是保"完整可审计"。

**决策三：autosubmission 是最后的尊严**。任何致命错误都不直接丢弃——环境死了用缓存的 diff，环境活着就手动 git 提交（`agents.py:852-864` 注释"There's still hope for the submission"）。对按实例计费的基准评测，一个勉强提交可能已经过了测试。

**决策四：日志体系自建而非复用**。`log.py:17-18` 注册 TRACE=5 低于 DEBUG 的超细级别；`_RichHandlerWithEmoji`（`log.py:44-54`）给每个 logger 一个 emoji（agent 🤠、run 🏃、env 🪴、CLI 🔧），肉眼分流；`get_logger`（`log.py:57-90`）对非主线程自动追加线程后缀（`log.py:61-63`），配合 `register_thread_name`（`log.py:38-41`），多 worker 批跑时每个实例的日志天然分流；`add_file_handler`（`log.py:93-131`）用 `my_filter` 字符串匹配把 handler 定向挂到"已存在+未来创建"的所有 logger，全局字典 + 锁（`log.py:15-16`）保证线程安全。这套设计的代价是 log.py 自身成为 25 度枢纽——所有模块都经它取 logger。

**决策五：RetryAgent 预算下沉**。不搞事后算账，而是在每次尝试前就把 `retry_loop.cost_limit - 已花费` clamp 成子 agent 的 `per_instance_cost_limit`（`agents.py:307-310`），外加 1.1 倍系数的保险丝（`agents.py:336`）双保险。评审模型自己的开销也单独记账（`agents.py:278-280`）。

## 六、新人提示

1. 读主循环从 `run()` → `step()` → `forward_with_handling()` 顺序进，别先跳进 RetryAgent——后者是对前者的包装，语义依赖前者。
2. `messages` property 每次调用都重新跑 processors 链（`agents.py:547-549`），所以自定义 processor 必须幂等，否则查询历史会随步数漂移。
3. 想调试单步，看日志里的 `💭 THOUGHT / 🎬 ACTION`（`agents.py:1050`）与 `🤖 MODEL INPUT`（`agents.py:701`）三段；注意 `agents.py:699-700` 特意关掉 rich 语法高亮——issue #901 实测某些输入会让高亮器冻死整个线程。
4. 改模板后先跑 `--print_config` 检查：`_warn_probably_wrong_jinja_syntax`（`agents.py:132`）只防常见笔误，不挡逻辑错误；模板可用变量见 `_get_format_dict`（`agents.py:658-673`）。
5. `forward_with_handling` 的 except 顺序是语义：越靠前越"可恢复"。新增自定义异常时想清楚放哪一层——放错位置会把可 requery 的错变成 autosubmit 终局。
6. 排查"为什么没有提交"先查 `tools.check_for_submission_cmd`（`agents.py:883`）的匹配规则与 `/root/model.patch` 是否为空（`agents.py:894` 空文件等于无提交）。
