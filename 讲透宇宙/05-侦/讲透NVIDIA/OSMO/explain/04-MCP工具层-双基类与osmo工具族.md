# 04 MCP 工具层：ClosedToolModel/ExtensibleUpstreamModel 双基类与 osmo_* 工具族

## 角色定位

`src/service/mcp/`（约 7000 行）把 OSMO 的 API 面重新包装成 MCP（Model Context Protocol）工具，供 LLM agent 直接操作工作流、资源池、App 与凭据。它不是"又一个 REST 客户端"，而是一套**面向不可信调用方的安全投影层**：每个工具函数收窄输入、经一个加固的网关客户端转发到 OSMO Gateway、再把响应裁剪成封闭 schema 返回。注册表 `tool_registry.py` 是唯一事实源——26 个 `osmo_*` 工具全部在 `TOOL_SPECS` 元组里声明（`tool_registry.py:76`），`register_tools()`（349）把它们挂上 FastMCP server（`server.py:98` 的 `create_mcp_server`，`mask_error_details=True`）。整个 MCP 进程不持有任何长期凭据：每次工具调用使用"当前 MCP 请求"携带的调用方凭据（`request_context.py:46` 的 `RequestCredentials`，经 contextvars 绑定，57-60 行）——多租户 agent 共用一个 MCP server 互不可见。

## 内部结构

**双基类是全层的类型学基石**（`tool_models.py`）：

- `ClosedToolModel`（34）：`extra='forbid'`——对外广播的 schema 是封闭的，LLM 编造字段直接被 pydantic 拒绝，工具契约永不静默放宽；
- `ExtensibleUpstreamModel`（40）：`extra='ignore'`——解析上游（Gateway）响应时容忍新增字段，Gateway API 演进不会打爆 MCP。

两者的协作靠"上游影子类"模式：`workflow_models.py` 里每个对外类型都有 `_Upstream*` 孪生（`_UpstreamWorkflowDetail` 在 354，`_UpstreamWorkflowPage` 在 360），它们继承对外类但把 `model_config` 覆写为 `extra='ignore'`（336-358）。流水线：上游 JSON → `_Upstream*` 宽容解析 → `model_dump()` → 对外类 `model_validate(strict=True)` 严格重建（`workflows.py:229-231`）——进得来的是超集，出得去的是闭集。

**注册表**：`ToolSpec` frozen dataclass（`tool_registry.py:63`）持函数/名称/标题/描述/注解；注解二分——`_read_only_annotations()`（40）标 readOnly+幂等，`_write_annotations(destructive=...)`（49）标注破坏性。26 个工具按域分组：健康检查 `osmo_health`（78）、profile 读写（87/96）、资源池搜索 `osmo_search_pools`（109）、资源列举/详情（118/127）、工作流七件套 list/tasks/get/logs/events/spec（136-183）、动作四件 submit/validate/restart/cancel（190-221，均 destructive 语义标注）、App 列举/详情/spec（231-249）、App 动作 create/delete/rename/submit（259-292）、凭据 list/delete（311-327，描述明言"永不返回 payload"）。`select_tool_specs()`（322）支持按名子集注册且拒绝未知名。

**网关客户端 `GatewayClient`**（`gateway.py:81`）是安全设计的浓缩体，两个入口：`request()`（93）要求 2xx 响应整体读入且不超限（`_read_strict_body`，532），`request_text_prefix()`（114）允许流式截断读前缀（logs/events 用，`workflows.py` 的 `_MAX_TEXT_RESPONSE_BYTES = 32*1024`）。防线清单：方法白名单 GET/POST/PATCH/DELETE（39）；固定 origin 校验 `validate_gateway_origin`（330，禁 userinfo/path/query/fragment，HTTP 仅限 loopback 或集群内 Service）；API 路径必须 `/api/` 前缀且经**双重 URL 解码循环**防编码绕过（`_validate_api_path`，390-420）；查询键名正则、总长 16KB（43）；JSON body 上限 1MB（44）；拒绝重定向（200）与非 identity 压缩（203）；**每次请求剥离 Cookie**（183）并在 finally 里清空进程级 cookie 罐（275-277）——httpx 的进程级 cookie 状态绝不允许变成下一个调用方的凭据；**凭据反射检测** `_contains_relayed_credentials`（569）扫描响应体是否回显了本请求的 Authorization/bearer 串，截断边界上还检查 16 字节前缀防"截断泄露半个密钥"（587-599）。

**错误语义的关键分叉**：`_transport_error()`（499）对 GET 返回普通 `GatewayClientError`（可安全重试），对写方法返回 `GatewayUncertainWriteError`（63）——写请求超时后结果未知，调用方（LLM）必须知道"重试可能重复提交"，工具描述里"not automatically retried"的措辞与此呼应（如 288-291）。

## 外部连接

- **MCP runtime**：`server.py:98` 建 `OSMOFastMCP`（`protocol.py` 定制）+ `register_tools`；`create_application`（128）套 CORS/allowed_origins；健康探针 `/health`、`/health/ready`（readiness 依赖 auth runtime 就绪，119-124）。
- **OSMO Gateway**：唯一上游。`create_app_context`（295）在进程生命周期里开一个 httpx 连接池（max 100 连接，46），`AppContext`（288）注入各工具。
- **鉴权**：`auth.py`（404 行）+ `request_context.py`——每个 MCP 请求经 OAuth/OIDC 变成 `RequestCredentials`（46），`bind_credentials`（91）挂 contextvars，工具函数内部 `get_request_credentials()` 取用；request_id 走 `x-request-id` 头（29，上限 128 字节，37）且禁止与 bearer 串重叠（`gateway.py:151`）。
- **业务语义复用**：标签选择器等规则与 CLI 共享 `src/lib/utils/workflow_labels`（`workflows.py:21`）——MCP 与 CLI 是同一套语义的两个投影。
- **文档**：`TOOLS.md`/`docs/` 由注册表派生维护（图谱钉版其为唯一事实源）。

## 数据流

以 `osmo_list_workflows`（`workflows.py:115`）为例：参数先过 annotated 类型（`PageLimit` 上限 200 收窄为工作流域的 50，128-132）→ 状态/名称/标签逐项校验（含字节数与个数上限，139-183）→ **访问范围裁剪**：从请求凭据解析出的 scope 里取可访问 pools，请求的 pool 不在范围内直接公共错误（195-199），无 pool 则返回空结果而非报错（202-209）→ 查询串尺寸校验（212-216）→ `request_json_object` 发 GET（219-224，响应上限 1MB）→ `_UpstreamWorkflowPage` 宽容解析 + 封闭重投影（227-231）→ `ListWorkflowsResult`（含 more_entries/分页回显）。logs/events 走 `request_text_prefix`：响应按 32KB 截断，`truncated` + `truncation_reason`（`response_size_limit` 或 `response_timeout`，`gateway.py:77-78`）如实告知 LLM 数据不完整。

## 设计决策

1. **封闭广播 + 宽容解析的"漏斗"**：对 LLM 的 schema 永远紧（`ClosedToolModel`），对上游的解析永远松（`_Upstream*` 覆写）——这是把"API 版本漂移"与"提示注入面"同时钉死的少数派做法。
2. **进程无凭据**：一切凭据 contextvars 化（`request_context.py:57-60`），连接池共享但凭据逐请求隔离——MCP server 可以放心多租户部署。
3. **写不确定性显式建模**：`GatewayUncertainWriteError`（63）把分布式系统里最容易被 LLM 忽略的"超时≠失败"变成类型，工具描述同步声明不自动重试。
4. **防御纵深到字节级**：从 origin 固定、路径双解码、cookie 剥离到截断前缀密钥检测（587-599），每一层都假设上一层已被绕过。
5. **注册表即文档**：26 个工具的名称/描述/注解单点维护（`tool_registry.py:76`），描述文案直接写给 LLM 看（含"Specify exactly one of..."式的用法约束）。

## 新人提示

- 加新工具五步：models 里建 `ClosedToolModel` + `_Upstream*` 孪生 → 业务文件写 async 函数（参数全部 annotated）→ `TOOL_SPECS` 加 `ToolSpec`（选对 destructive 注解）→ 在 `docs/TOOLS.md` 同步 → 测试走 `tests/` 里现成的网关桩。
- 调试"工具返回 truncated"先看 `truncation_reason`：size 限制是工具侧参数（`max_response_bytes`），timeout 截断只发生在 text_prefix 路径（`gateway.py:242-253`）。
- 别在工具函数里直接摸 httpx——一律经 `tool_requests.py` 的封装（suppress_upstream_details 控制错误细节是否外泄，65/92/119）。
- `_Upstream*` 类名带下划线是私有约定，它们只出现在解析点，永远不要出现在返回签名里。
- 写工具描述时记住读者是 LLM：把"不可重试""恰好选一"这类约束写进 description，模型行为会比写进代码注释可靠得多。
