# 05 · protocol v2：61 端点契约与 HttpApi 装配

> 主角：packages/protocol/（24 ts 文件；上游无此包）+ server 中间件实现 + opencode 的 HttpApi 总装。行号锚均经 grep -n/cat -n 现场核实。

## 一、角色定位：契约与实现分家的 V2 服务面

上游 HTTP 端点定义与处理器混在 opencode 包里；fork 拆三层：**protocol 定义形状（本篇）→ server 提供中间件实现 → opencode/httpapi 组装路由树**。protocol 包的 api.ts:25 注释是全套设计的题眼："Protocol owns middleware placement, while Server injects concrete keys so Core service identities stay downstream"——**中间件挂在哪由协议定，是什么由 server 定**。

量化面：groups/ 目录 **18 个组文件**（ls 现场计数；onboarding 旧口径"17 组"漏数），`HttpApiEndpoint.(get|post|put|delete|patch)` 全包 **61 处**（grep 分方法：5 delete + 33 get + 1 patch + 21 post + 1 put）。session 组独占 17 端点（grep 计数），integration/permission/pty 各 7。一句话定位：**protocol 是 V2 服务面的"宪法"——端点、错误、中间件位置一次写死，server/SDK/TUI 共享同一份真相。**

## 二、内部结构：组、端点与双中间件壳

**组文件模板**（以 permission.ts 为例）：`HttpApiGroup.make("server.permission")` 后链式 `.add(HttpApiEndpoint.get(...))`，每端点带 query/payload/success/error schema 与 OpenAPI 注解（permission.ts:23-34 identifier "v2.permission.request.list"）。**61 端点全有 OpenAPI 元数据**——篇 6 SDK 生成器的原料。

**两个中间件壳是六行哲学的极致**。middleware/authorization.ts 全文 6 行：`class Authorization extends HttpApiMiddleware.Service()("@opencode/HttpApiAuthorization", { error: UnauthorizedError })`（:4-6）——没有实现体，只是带错误类型的标识。schema-error.ts 同型 7 行（:4-7）。**协议层只声明"这里有个中间件位、失败时报这种错"**，实现归 server 包（下节）。

**组级 middleware 的顺序语义**是最易踩的暗礁，permission.ts:60-61 注释钉版："Effect applies group middleware only to endpoints already added; session endpoints use session placement below"——`.middleware(locationMiddleware)`（:61）**只作用于此前已 add 的端点**（:23-58 三个 location 端点）；session 维度四端点改端点级挂载（:79/:94/:109/:128）。add 与 middleware 先后改变行为，重排代码等于改语义。

**session.ts 是 17 端点的全生命周期组**：makeSessionGroup（:106）参数化 sessionLocationMiddleware。代表端点：session.list（:109）带游标分页 query（:100-104 SessionsQueryCursor——篇 3 的 descending SessionID 让 id 序即时间序，分页无需时间列）；session.prompt（:205-224）payload 含可选 id/prompt/delivery/resume（:207-212），success 是 SessionInput.Admitted（:213），OpenAPI 描述（:221）"Durably admit one session input and schedule agent-loop execution"——**发消息=durable 事件准入**，与篇 3 事件内核直接对话。revert 三步（stage/clear/commit，:256-286）、compact/wait/events SSE 全在组内。

## 三、外部连接：三个装配层

- **api.ts 装配**（86 行）：makeApiFromGroup（:26-76）把 18 组 `.add` 进 `HttpApi.make("server")`，每组 `.middleware(locationMiddleware)`（:39-55）；**全局**再挂双壳 Authorization（:63）/SchemaErrorMiddleware（:64）。makeApi（:66-76）接收事件 definitions；makeDefaultApi（:78-86）用静态 EventGroup。
- **server 侧实现**：server/src/middleware/authorization.ts:4-5 re-export 壳并给出 authorizationLayer（:38-58）——:41 取 ServerAuth.Config，:42 未启用认证时 identity 直通；:43-55 包裹每请求：先 pty 豁免（:48），再 credentialFromRequest（:29-36：query `auth_token` 或 Basic header，:31/:33），authorized（:50，server/src/auth.ts:44-49 比对）不过则 401 附 www-authenticate（:51-53）。schema-error 实现（server/src/middleware/schema-error.ts:14-19）：layerSchemaErrorTransform 把 Schema 校验错误转 InvalidRequestError，reason 截断 1024 字符（:7-11）。
- **opencode 总装**（server/routes/instance/httpapi/api.ts，97 行）：三层树——RootHttpApi（:54-59，Control/ControlPlane/Global 三组，挂双中间件）→ InstanceHttpApi（:61-77，15 组，**只挂 SchemaError 不挂 Authorization**：本地实例面不走凭证）→ OpenCodeHttpApi（:79-94）收编五子 API。:48-52 ServerApi 由 makeApi+EventManifest.Latest 构建；:35-46 EventSchema 从 manifest 动态生成 SSE 事件 Union——**篇 3 清单变成线上形状**。server/src/api.ts:5-8 是最小消费样例。

## 四、数据流：一次带凭证的 API 请求 + 一次 PTY 豁免

```
请求 → HttpApi 路由树（opencode 层）
  → Authorization 中间件（server/authorization.ts:43）
      ├─ hasPtyConnectTicketURL(url)?           :48
      │    是 → 跳过凭证直通（connect handler 自己
      │         消费校验 ticket，handlers/pty.ts:151）
      ├─ credentialFromRequest                  :49
      │    （query auth_token ? Basic header）  :31/:33
      └─ ServerAuth.authorized?                 :50
           否 → UnauthorizedError + www-authenticate  :51-54
  → 组级/端点级 location 中间件（解析 workspace）
  → handler → core 服务（LayerNode 拓扑，篇 02）
```

**pty 豁免谓词**的完整链条：protocol/groups/pty.ts 定义三个常量——query 名 `ticket`（:9）、header 名 `x-opencode-ticket`（:10）、header 值 `1`（:11）——与路径正则 `/^\/api\/pty\/[^/]+\/connect$/`（:13）；hasPtyConnectTicketURL（:17-19）= 路径匹配 **且** query 带 ticket。豁免理由两处注释：protocol 侧 pty.ts:15-16（middleware 跳过、connect handler 负责消费校验 ticket），server 侧 authorization.ts:46-47"Browsers cannot set headers on WebSocket upgrades"——**浏览器 WebSocket 升级请求加不了 Authorization header**，所以一次性 ticket 走 URL query、凭证检查让位给 handler 内消费（handlers/pty.ts:122 校验 header 标记、:151 取 ticket）。pty 组 7 端点（:23-119：list/create/get/update/remove/connectToken/connect），pty.update（:68）是全包唯一 put。

## 五、设计决策

1. **壳与实现分离换多宿主**。Authorization/SchemaError 六行壳、server 注入实现——测试宿主可换假实现、桌面端可进程内直通，契约不破。
2. **顺序敏感的组级 middleware 是借力 Effect 的选择**：HttpApiGroup 语义就是"middleware 只及已 add 端点"，fork 用端点级挂载补 session 维度（permission.ts:79 起）——不造新机制，但顺序即语义。
3. **Authorization 只挂 Root 不挂 Instance**（httpapi/api.ts:59 vs :77）：root 面对外，instance 面常走本地 socket——**认证边界画在树的第一层**，不在每端点重复。
4. **61 端点全带 OpenAPI 注解**为生成管线铺路（篇 6 build.ts 吃 openapi.json）——契约即文档即 SDK 源，三合一。
5. **durable admit 作为发消息语义**（session.ts:221）把 HTTP 面与事件溯源内核焊在一起：请求成功=事件已持久化，进程崩溃不丢消息。

## 六、新人提示

- **读码顺序**：middleware 两壳（6+7 行）→ api.ts:26-76（装配）→ permission.ts（顺序语义标本）→ pty.ts（豁免全链）。
- **加端点三步**：组文件 add 端点（带 OpenAPI 注解）→ 想清楚 location 还是 session 维度（决定组级/端点级挂载）→ server/handlers 配实现。**在 .middleware() 之后 add 的端点不吃组级中间件**——最常见静默 bug。
- **401 排查**：先看是否 pty connect（豁免路径）；再确认凭证来源（query auth_token 或 Basic）；server/src/auth.ts:30-33 的 Effect Config 通道每监听器重装，:53 env 直读是启动快照——改环境变量后两者可能不同步（篇 1 标本 5）。
- **schema 校验失败 reason 被截**：schema-error.ts:7-11 的 1024 截断，原始错误在日志 warning 里。
- **引用端点数**：61（5+33+1+21+1 分方法）、18 组、session 17——口径别混（onboarding"17 组"是旧数）。
- 下一篇（06-SDK）看 61 端点如何变成 13622 行生成类型与双代客户端。
