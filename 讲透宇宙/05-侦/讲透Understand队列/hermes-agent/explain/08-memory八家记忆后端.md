# 08 · memory 八家记忆后端：一个 ABC、一条独木桥、八种记忆观

## 一、角色定位

`plugins/memory/` 是 hermes-agent 插件体系里约束最严的类目：**同一时刻只允许一家外部记忆供应商存活**。模块 docstring 开宗明义（`plugins/memory/__init__.py:12-13`）："Only ONE provider can be active at a time, selected via memory.provider in config.yaml"。与 web 八家"多注册、按能力路由"不同，memory 是 exclusive kind（见第 07 篇），八家全部直接继承 `agent/memory_provider.py:42` 的 `MemoryProvider` ABC，无中间基类——八家是**同一契约下的平行实现**，差异全在钩子取舍上。契约文档用"docstring 明说布局"的背书写法：`agent/memory_provider.py:11-13` 写明"Plugins ship in plugins/memory/<name>/ and are activated via the memory.provider config key"。

八家名录（__init__.py 行数实测）：byterover 383、hindsight 1776（最大）、holographic 408、honcho 1327、mem0 373、openviking 978、retaindb 766、supermemory 791。

## 二、内部结构

### 2.1 MemoryProvider 契约：三个抽象方法 + 全家桶钩子

ABC 只强制三样：`name` 属性（`agent/memory_provider.py:45-48`）、`is_available()`（L52-58，注释强调"Should not make network calls"）、`initialize(session_id, **kwargs)`（L60-82）、`get_tool_schemas()`（L133-141，OpenAI function calling 格式）。docstring L15-22 列出核心生命周期：initialize → system_prompt_block → prefetch → sync_turn → get_tool_schemas → handle_tool_call → shutdown。

关键语义在默认实现的注释里：`prefetch`（L93-105）要求快——"use background threads for the actual recall and return cached results"，配套 `queue_prefetch`（L107-113）在每轮结束后为**下一轮**预热；`sync_turn`（L115-131）要求非阻塞；`handle_tool_call`（L143-149）默认抛 NotImplementedError。

可选钩子六个（L24-30 注释列举）：`on_turn_start`（L156）、`on_session_end`（L165，只在真实会话边界触发而非每轮）、`on_session_switch`（L175-212，覆盖 /resume /branch /reset /new 与上下文压缩五条路径，`reset` 参数区分"全新对话要清缓冲"与"延续对话换 id"）、`on_pre_compress`（L214，返回文本并入压缩摘要 prompt）、`on_delegation`（L226，**父侧**观察子代理 task+result 对，子代理自身 skip_memory=True）、`on_memory_write`（L274，镜像内置 memory 工具写入）。另有 `get_config_schema`（L239）+ `save_config`（L257）支撑 `hermes memory setup` 向导。

`initialize` 的 kwargs 契约（L67-81）：hermes_home（profile 作用域）、platform、agent_context（"primary"/"subagent"/"cron"/"flush"，注释要求非 primary 上下文跳过写入——"cron system prompts would corrupt user representations"）、agent_identity、user_id。

### 2.2 加载通道：文本探测 + 双形态提取

`plugins/memory/__init__.py` 自己就是发现器。bundled 扫 `plugins/memory/<name>/`，用户插件扫 `$HERMES_HOME/plugins/`，判据是 `_is_memory_provider_dir`（L51-64）——读 __init__.py 前 8192 字节找 `register_memory_provider` 或 `MemoryProvider` 字样，"Cheap text scan — no import needed"。冲突时 **bundled 优先**（L70-71 注释 + L92-93 的 seen 集合），与 model-provider 通道"用户覆盖内置"相反。`_load_provider_from_dir`（L198 起）模块名按来源分命名空间（bundled 走 `plugins.memory.<name>`，用户走 `_hermes_user_memory.<name>`），预注册子模块让相对导入可用（L237-257，注释点名 holographic）。提取实例双形态（L262-266）：先试 `register(ctx)`（`_ProviderCollector` 假 ctx，L268-284），失败回退扫子类实例化。`discover_plugin_cli_commands`（L330 起）体现独木桥：只为 `memory.provider` 当前那一家注册 CLI 命令。

### 2.3 MemoryManager：builtin 恒在 + 外部唯一

`agent/memory_manager.py:244` 的 MemoryManager 编排两层：内置 provider 永远第一位，外部至多一家——`add_provider`（L258）对第二个外部供应商直接拒收并 warning（L272-277）。工具名索引 `_tool_to_provider`（L283-291）名字冲突时后来者被忽略。理由写在 docstring（L246-248）："prevent tool schema bloat and conflicting memory backends"。Manager 把钩子聚合成 `*_all` 家族：prefetch_all（L339）、sync_all（L383）、handle_tool_call（L441）、initialize_all（L623）、shutdown_all（L612）。

### 2.4 agent_init 接线

`agent/agent_init.py:1086-1150`：读 `mem_config.get("provider")`，非空则 `load_memory_provider(name)` → `is_available()` 通过才 add_provider → `initialize_all` 注入完整 kwargs（session_title 供 honcho 派生 chat 级 key L1115-1120；user_id/gateway_session_key 等身份 L1123-1136；agent_identity 取 profile 名 L1141-1144）。

### 2.5 八家横向对比

| 家 | 类声明 | 记忆观 |
|---|---|---|
| hindsight | `plugins/memory/hindsight/__init__.py:518` | 知识图谱+实体消解，cloud/local 双模 |
| holographic | `plugins/memory/holographic/__init__.py:115` | HRR 组合检索+信任评分，本地 SQLite |
| honcho | `plugins/memory/honcho/__init__.py:191` | dialectic Q&A+peer cards+持久结论 |
| mem0 | `plugins/memory/mem0/__init__.py:119` | Mem0 Platform API，服务端抽取+自动去重 |
| openviking | `plugins/memory/openviking/__init__.py:412` | 字节 Volcengine，viking:// URI 文件系统层级 |
| retaindb | `plugins/memory/retaindb/__init__.py:452` | 云 API+SQLite write-behind+SOUL.md 自我模型 |
| supermemory | `plugins/memory/supermemory/__init__.py:420` | 语义记忆+profile recall+可选 containers |
| byterover | `plugins/memory/byterover/__init__.py:171` | 外部 `brv` CLI，层级上下文树+分级检索 |

工具面差异（get_tool_schemas 现场口径）：hindsight 三件 [RETAIN/RECALL/REFLECT]（L1512-1515，context 模式返回空）；mem0 三件（L297-298）；openviking 五件（L665-666）；retaindb 七件起（L643-646）；supermemory 四件起（L666-669）；byterover 三件 [QUERY/CURATE/STATUS]（L314-315）；holographic 两件（L227-228）；honcho 随 recall_mode 变化——B1 context-only 模式隐藏全部工具（L1196-1198 注释）。

## 三、外部连接

上游消费 MemoryManager 的是 `run_agent.py`：shutdown_memory_provider（L2247）在会话边界调用 on_session_end+shutdown_all；L2335-2346 每轮结束 mirror 到 sync_all+queue_prefetch_all。诊断线：`hermes_cli/doctor.py:1967-1968` 调 `load_memory_provider` 体检；`hermes_cli/memory_setup.py:155` 供 setup 向导逐家实例化。`plugins/memory/honcho/plugin.yaml` 示范 pip_dependencies+hooks 声明（honcho-ai 依赖 + on_session_end 钩子）。第 07 篇 `_parse_manifest` 的纠偏启发式与本模块文本探测互为镜像。

## 四、数据流

一轮对话的记忆流：用户消息进来 → `prefetch_all` 把召回文本注入上下文 → agent 思考并可能调 `handle_tool_call`（经 `_tool_to_provider` 路由到唯一外部家）→ 回合结束 `sync_all` 落盘 + `queue_prefetch_all` 预热下一轮。会话压缩前 `on_pre_compress` 抢救将丢信息；/resume 时 `on_session_switch(new_id, parent=old, reset=False)` 让缓存续命；子代理完成时父侧 `on_delegation` 记一笔观察。内置 MEMORY.md/USER.md 与外部家并行，互不阻塞（"Failures in one provider never block the other"，`agent/memory_manager.py:247-248`）。

## 五、设计决策

1. **单外部家限制是产品判断**：多家并存带来工具名冲突、schema 膨胀、召回文本互相覆盖三重乱象；Manager 用拒收+警告而非异常，配置错误不炸 agent。
2. **bundled 优先与 model-provider 的用户优先相反**：记忆存数据，换实现有迁移成本，内置家稳定优先；供应商 profile 无状态，用户覆盖无害。
3. **同步钩子全异步化**：prefetch 快返回+后台预热、sync_turn 队列化，把记忆延迟摘出对话关键路径——hindsight/retaindb 的 write-behind 队列是契约的极致实现。
4. **agent_context 门控防污染**：cron/subagent 上下文写入会污染用户画像（`agent/memory_provider.py:73-75` 注释），契约层要求供应商自查。

## 六、新人提示

- 新写一家最小实现只需 name/is_available/initialize/get_tool_schemas 四件，其余钩子有安全默认值；但 `save_config` 或纯 env_var 二选一是硬要求（`agent/memory_provider.py:268-272` 注释）。
- 调试"记忆没写入"三段查：`memory.provider` 是否非空 → `is_available()` 是否 True（doctor 可查）→ sync_turn 是否被 agent_context 门控拦下。
- 缓存文件换 profile 时注意 hermes_home 作用域——从 initialize kwargs 拿，别硬编码 `~/.hermes`。
- 关键细节：`on_session_switch` 在上下文压缩时也触发，缓存 session 状态的实现必须覆写它，否则压缩后写入落错会话。
