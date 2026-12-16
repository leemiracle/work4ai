# 08 authz sidecar：Envoy 外部授权与 RBAC action_registry

## 角色定位

authz sidecar 是 OSMO 的 API 网关授权大脑：一个独立 Go 进程，实现 Envoy 的 ext_authz gRPC 外部授权协议，对每个进入网关的请求做路径级 RBAC 裁决。代码分两块：`src/service/authz_sidecar/`（main.go + server/ 两个文件 + 集成与性能测试）和它消费的规则库 `src/utils/roles/`（action_registry.go 46KB 为核心）。它不走业务库的鉴权中间件路线，而是把授权从应用里整个搬到网关层——业务服务（FastAPI core、router 等）不再各自判断权限，Envoy 在请求到达上游前就完成裁决并注入身份头。这意味着一次裁决点覆盖所有服务，也意味着这个 sidecar 是全系统的单点安全组件。

## 内部结构

进程入口 `main.go` 极简：必选参数 `--roles-file` 指向 ConfigMap 挂载的角色/资源池 YAML（`main.go:51-52`，缺失直接退出）；默认监听 gRPC 50052 端口、消息上限 4MB（`main.go:43-44`）；同时注册标准 gRPC health 服务供 K8s 探活（`main.go:74-76`）。初始化走 `initFileBackedServer`（`main.go:99-117`）：先 `NewFileRoleStore` 加载不可变 ConfigMap 快照，再建 PostgreSQL 客户端——注释点明分工：**ConfigMap 管"角色长什么样"（静态权威），Postgres 只管"谁被分到了角色"与 workflow 放置这类运行时状态**（`main.go:110-118` 的日志与构造顺序）。

核心 `AuthzServer` 内嵌 go-control-plane 的 `envoy_service_auth_v3.UnimplementedAuthorizationServer`（`authz_server.go:51-56`），导入即用 Envoy 官方 protobuf 契约（`authz_server.go:27-29` 的三个 go-control-plane 包）。唯一的 RPC `Check`（`authz_server.go:79`）按五步走：解析 Envoy 传来的 path/method/headers → 从 `x-osmo-user`/`x-osmo-roles`/`x-osmo-token-name`/`x-osmo-workflow-id` 四个头提取身份（`authz_server.go:40-44`，头名常量集中定义）→ 角色解析 → 路径匹配裁决 → 构造允许/拒绝响应。每个阶段都埋了分段计时日志（`authz_server.go:172-176`），性能测试 `performance_comparison_test.go` 对应这套观测。

规则侧 `action_registry.go` 是全仓最重的单文件之一：`ActionRegistry` 把 13 类资源（workflow/pool/credentials/app/user/config/auth/system/internal 等，`action_registry.go:36-60`）的 `资源:动作` 语义 action 映射到 HTTP 端点模式表（`action_registry.go:164` 起，共 59 条 `Path:` 条目）。为性能做了三层索引：`initPatternIndex`（`action_registry.go:311`）预编译出精确匹配表 + 按方法分组 + 按路径前缀分桶；`ResolvePathToAction`（`action_registry.go:432`）先 O(1) 精确命中，未中再走前缀过滤后的候选集；候选内按 `sortBySpecificity`（`action_registry.go:409`）排序保证最具体的模式优先。

## 外部连接

上游是 Envoy 网关：Helm 模板 `_gateway-envoy-config.tpl` 把 `envoy.filters.http.ext_authz` 配成 `grpc_service.envoy_grpc.cluster_name: authz`、超时 1 秒（`_gateway-envoy-config.tpl:828-831`），并带 `with_request_body max_request_bytes: 8192`（`_gateway-envoy-config.tpl:813-814`）。三处安全语义值得注意：`failure_mode_allow: false`（`_gateway-envoy-config.tpl:816`）= sidecar 挂了就拒绝所有请求（fail-closed，授权可用性优先于可用性）；`filter_enabled_metadata` 反转匹配让认证跳过路径（登录/登出/oauth2 回调）逐路由禁用授权（`_gateway-envoy-config.tpl:817-825` 与 `:282-286` 的 per-route `ExtAuthzPerRoute disabled: true`）；部署为独立 Deployment `gateway-authz`（`gateway.yaml:536-540`），滚动更新策略注释明说"角色变更要等滚动完成才到达所有副本"（`values.yaml:1598-1599`）。身份头由谁注入是理解全局的关键：人类请求的头来自外部 IDP claims（经 oauth2-proxy/JWT 认证层），机器请求（token 名或 workflow ID 非空）的头是服务自己解析后已映射好的内部角色——因此 `Check` 只对人类请求做角色同步（`authz_server.go:121-130` 的三条件判断）。

## 数据流

一次人类请求的完整路径：浏览器带 session cookie 到 Envoy → oauth2-proxy 的 HTTP ext_authz 先认证并注入 `x-osmo-user`/`x-osmo-roles` → OSMO authz 的 gRPC `Check` 收到带这些头的属性 → `SyncUserRoles`（`user_role_sync.go:51`）在一个 Postgres 事务里对账 IDP 角色与内部指派——import 粘性、force 无匹配 claim 即移除、ignore 永不同步、manual 永存（`user_role_sync.go:44-47` 的注释契约）→ 追加兜底角色 `osmo-default`（`authz_server.go:131`，常量在 `:47`）→ `resolveRoles` 只从不可变 ConfigMap 快照取角色定义（`authz_server.go:216-219`）→ `CheckRolesAccess`（`action_registry.go:1367`）：先把 path+method 解析成语义 action，再逐角色查策略，**Deny 立即短路返回，否则记首个 Allow**（`action_registry.go:1373-1382`）→ 允许时若匹配的是 `profile:Read`/`resources:Read` 这类动作，额外计算可见资源池并以 `x-osmo-allowed-pools` 响应头回注给上游（`authz_server.go:189-197`，池名单同样只来自 ConfigMap `GetPoolNames`，`pool_access.go:26` 的 `GetAllowedPools` 尊重 deny 规则）→ Envoy 把响应头并入发往上游的请求。拒绝则返回 gRPC PermissionDenied 映射的 HTTP 403 纯文本（`authz_server.go:298-321`）。

## 设计决策

四个决策塑造了这个组件：**语义 action 而非裸路径匹配**。角色策略写 `workflow:Create` 而不是 `/api/v1/workflows POST`，路径到 action 的映射集中在 registry 一处，API 改路由不用改授权策略；同时 `RoleAction` 的 JSON 双格式反序列化（`roles.go:58-59`）和 `ConvertLegacyActionToSemantic`（`action_registry.go:888`）兼容存量路径式策略，`ActionTypeSemantic/ActionTypeNone`（`action_registry.go:1090-1096`）让裁决结果可审计。**静态/动态权威分离**：角色与池定义只能来自 ConfigMap（git 版本化、副本间最终一致），Postgres 只存指派关系——即使数据库被注入也不能凭空造出新角色或提权，这是纵深防御。**三头身份模型**（human/token/workflow）让同一套裁决逻辑覆盖三种主体，机器头直接信任服务层已解析的内部角色，避免 sidecar 重复解析 token。**性能即安全**：1 秒超时 + fail-closed 意味着慢即是拒；预编译索引让匹配走 O(1)/前缀桶而非线性扫 59 条模式，集成测试 `authz_server_integration_test.go` 与性能对比测试守住这条线。

## 新人提示

改授权先改 ConfigMap YAML 而不是代码——`file_loader.go` 的 `Load`（`file_loader.go:105`）带 `validateRoleFields` 校验（`file_loader.go:187`），格式错误会让 sidecar 启动失败（fail-fast 而非带病运行）。新增 API 端点必须同时在 `ActionRegistry` 登记模式并确认默认角色 `osmo-default` 的策略意图，否则上线即 403。查"为什么被拒"看 sidecar 日志的 `access denied` 行，带 user/path/method/roles 全量上下文（`authz_server.go:165-177`）；查"为什么慢"看同一条日志的分段计时。测试本地 `Check` 行为可用 `--enable-reflection` 起 gRPC reflection（`main.go:48-50`，生产禁用）。注意 `ResolvePathToAction` 里的 `extractResourceFromPath` 会查 Postgres 解析 workflow→pool 归属这类动态资源 ID（`action_registry.go:605` 起），所以纯静态单测覆盖不了全部路径，集成测试需要数据库。最后记住 `deduplicateRoles` 这类小工具虽在（`authz_server.go:285`），主流程用的是追加默认角色而非去重——重复角色名无害，因为 `CheckRolesAccess` 的 Deny 短路语义与顺序无关。
