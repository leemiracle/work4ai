# 04 · lib/app-server.mjs：JSON-RPC 客户端与跨平台进程管理

## 角色定位

`lib/app-server.mjs`（354 行）是插件对 Codex app-server 协议的客户端封装：管连接、_capabilities 协商、请求/通知的多路复用，以及最棘手的——跨平台拉起与**可靠杀死** Codex 进程。`app-server-protocol.d.ts` 是它的类型影子（prebuild 从 `.generated/` 生成、不入库，import 指向不存在路径属预期，仅服务 checkJs）。

## 内部结构

连接即 spawn 全局 `codex` 二进制的 app-server 模式。协议协商的关键常量 `DEFAULT_CAPABILITIES`（L34-43）：`experimentalApi:false`、`requestAttestation:false`，以及 **`optOutNotificationMethods` 关闭四类流式 delta 通知**（L36-41）：`item/agentMessage/delta`、`item/reasoning/summaryTextDelta`、`item/reasoning/summaryPartAdded`、`item/reasoning/textDelta`——逐字 delta 对本插件毫无消费方，全量转发只会拖慢 Node 事件循环，降噪是刻意的容量决策。

错误协议化：`buildJsonRpcError`（L45-47）把 data 序列化进 JSON-RPC error；`createProtocolError`（L49-56）把后端 rpcCode 挂到 Error 对象，让上游（broker 的 L184-189）能原样转译错误码。

传输层是 `class AppServerClientBase`（L57 起）：构造时初始化 `pending = new Map()`、`nextId = 1`、`lineBuffer`、`stderr`、`exitPromise` 等成员（L60-75）；`request(method, params)`（L86-99）把自增 id 连同 `{resolve, reject, method}` 存进 pending 表再 sendMessage——**promise 多路复用让并发请求互不阻塞**，响应按 id 回查表 resolve；`notify(method, params)`（L100-105）无 id 单发。`setNotificationHandler`（L76-78）注册通知回调。`handleChunk`（L107 起）做行缓冲拼包——JSON-RPC 消息按换行分帧，chunk 边界任意切。

## 外部连接

向上服务两层：codex.mjs 的 turn 捕获（消费通知流）与 app-server-broker（转发请求）。向下依赖 `lib/process.mjs`（L17 import terminateProcessTree）与 broker-endpoint（连接端点编解码）。Windows 细节：`windowsHide:true`（L195）防弹窗。

## 数据流

客户端建立 → initialize 握手带 capabilities（L225 与 L305 两处调用点，optOut 列表在此生效，后端从此不再推送四类 delta）→ `notify("initialized")` 完成握手（L229/L309）→ request(method,params) 走 pending 表多路复用 → 通知流经 setNotificationHandler（L76-78）回调分发（codex.mjs 的事件处理器注册在此）→ close 时进程终止：非 Windows 直接 kill pid；**Windows 因 spawn 需 `shell:true`，直接子进程是 cmd.exe 壳（L248-249 注释明示），必须 `terminateProcessTree(this.proc.pid)`（L253）递归杀整棵树**，否则留下孤儿 codex 进程。

## 设计决策

**optOut 而非事后过滤**：在 capabilities 握手时声明，后端根本不生成 delta 流量，比客户端收到再丢弃省一个数量级的开销——读此文件最值得抄的一手。**terminateProcessTree 返回值不抛错**（lib/process.mjs）：`attempted/delivered/method` 结构化结果，ESRCH（进程已不存在）视为已退出——杀进程的竞态是常态不是异常。**shell:true 的代价显式标注**：Windows 兼容的每个坑都留了行内注释钉版（L248-249），六个月后读代码的人不用重新踩。**类型与运行时分离**：协议类型走生成的 .d.ts，运行时零依赖 TS，CI 里只 checkJs 不编译。

## 新人提示

调连接问题先确认全局 `codex` 二进制存在且已登录（`/codex:setup` 干的就是这事）。新增通知消费时检查它是否在 optOut 名单里——被关掉的通知永远不会来，这是"为什么收不到 delta"的头号答案。改 spawn 参数务必同时想 close 路径：spawn 的每一分自由度都是 kill 的十分麻烦。fake-codex-fixture 伪造的就是这个协议面对话框，改协议先改 fixture。
