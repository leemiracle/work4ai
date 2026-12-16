# 02 · nvpair-proxy：推理流量的数据通路

## 角色定位

`nvpair-proxy` 是推理请求的网关与路由器：**一进程承载每启用引擎一个兼容门面**（Ollama 原生方言 + OpenAI 兼容方言），让未改造的本地客户端把整个集群当一台推理机用（`services/readme.md:35-40`）。它不在控制面路径上——渲染层到 broker 的 JSON-RPC 与推理 HTTP 完全分离，proxy 是后者的唯一入口。`proxy.go` 2845 行 + `facade.go` 807 行构成主体。

## 内部结构

- `Proxy` 结构（`services/nvpair-proxy/proxy.go:340`）持有门面集与传输池：`services/nvpair-proxy/proxy.go:420`（facadeFor）、`services/nvpair-proxy/proxy.go:428`（enabledFacades）、`services/nvpair-proxy/proxy.go:442`（requireFacade）；`Run:485` 主循环、`services/nvpair-proxy/proxy.go:784`（shutdown） 关停。
- `facade`（`facade.go`）是每引擎一个的 HTTP 门面，`handleHTTP`（`proxy.go:1149`，至 L1939 `resolveCandidates` 前约 790 行）是单一入口函数。
- 传输层按目标分池：`services/nvpair-proxy/proxy.go:826`（newProxyTransport） 通用、`services/nvpair-proxy/proxy.go:843`（plainHTTPTransport） 本地引擎、`services/nvpair-proxy/proxy.go:852`（peerHTTPTransport） 按对端 UUID 键控的 mTLS 池、`services/nvpair-proxy/proxy.go:879`（dropUnpinnedPeerTransports） 信任变更时清理未 PIN 对端。
- `Workload` 结构（`proxy.go:181`）+ `services/nvpair-proxy/proxy.go:797`（emitWorkload）：每次请求的生命周期对外可观测。

## 外部连接

三个方向：本地客户端 → 门面（明文 HTTP，仅回环，`facade.go:598` 拒绝非回环主机）；门面 → 本地引擎（回环明文）；门面 → 对端节点 proxy（mTLS）。broker 与 scheduler 只经控制面对 proxy 施加影响（facade/enable、优先序推送），从不碰请求本身。`OLLAMA_HOST` 继承别名是特殊的第四连接：broker 给 proxy 一个规范化回环别名并预留进全部端口计划（`facade.go:648,667`）。

## 数据流

`handleHTTP` 的九步骨架（行号均在 `proxy.go`）：① 预分配请求 ID（L1158）——拒绝路径不发 Started 但完成事件仍计数；② `services/nvpair-proxy/proxy.go:222`（bufferBodyAndModel） 缓冲请求体并解析模型名；③ `services/nvpair-proxy/proxy.go:167`（isInferenceRequest） 判定是否推理路由（控制端点即使 JSON 带模型也不走资格过滤）；④ `services/nvpair-proxy/proxy.go:1940`（resolveCandidates） 产出有序 failover 列表（手动 pin > scheduler 序 > 节点 ID 兜底），模型非空时 `services/nvpair-proxy/proxy.go:2227`（nodeAdvertisesModel） 硬过滤；⑤ 推理请求 `services/nvpair-proxy/proxy.go:2103`（reserveCandidate） 本地占座（`services/nvpair-proxy/proxy.go:2078`（reservation） + `services/nvpair-proxy/proxy.go:639`（attemptClaim） 的 commit/abandon 防双计，defer 恰好释放一次）；⑥ 模型清单路由（`/v1/models`、`/api/tags`）走 `services/nvpair-proxy/proxy.go:936`（serveModelList） 并发扇出合并——清单是集群视图不是单节点视图；⑦ 无候选时返回可操作的本地 502（L1228 附近），绝不扩大候选或同步刷新库存；⑧ 失败切换窄语义：仅 404 可重试换下一家（owner 清单过期），400/422 不重试；首字节预算由 `services/nvpair-proxy/proxy.go:699`（awaitFirstBody） 与 `services/nvpair-proxy/proxy.go:611`（errFirstBodyTimeout） 把守，目标中途消失记 `services/nvpair-proxy/proxy.go:616`（errTargetGone）；重试预算 5 次（`services/nvpair-proxy/proxy.go:535`（maxDispatchAttempts））、退避 1/2/4/8s（`services/nvpair-proxy/proxy.go:553`（defaultRetryBackoff））、作业截止 10min（`services/nvpair-proxy/proxy.go:539`（jobDeadline））；⑨ CORS 预检对候选并发探测后透传（L1174-1185），**proxy 不加任何宽松 CORS 默认**。

## 设计决策

- **端口反转**：proxy 占 Ollama 11434 / LM Studio 1234 惯用端口，引擎退到 11435+/1235+ 回环（`docs/architecture.mdx:473-485`）——存量客户端零改造；standalone Ollama proxy 默认反而是 11435，broker 下端口空闲才用 11434（`services/readme.md:24-26`）。
- **两班倒监听**：TLS 首字节必 `0x16`，按首字节分流明文回环/mTLS 集群两人格（`facade.go:466`、`docs/architecture.mdx:168-190`）；对端请求被服务不转发——禁止链式穿越第三节点。
- **占座补丁**：调度反馈有滞后窗，本地 reservation 让并发突发不等 workload 报告就散开（`docs/architecture.mdx:312-318`）。
- **让位不硬抢**：端口被未知进程占用时 proxy 让到空闲端口并告警（broker 侧 `ollamaFallbackPort`，`services/nvpair-ui-broker/broker.go:842`；`proxyportbump_test.go` 580 行全矩阵验证）。

## 新人提示

读代码从 `handleHTTP` 注释开始——它把"为什么请求 ID 先分配""为什么 defer 恰好释放一次"的设计理由写在行内（L1150-1218）。测试地图：`failover_test.go` 786 行（换家矩阵）、`zombie_test.go` 629 行（请求中途目标消失）、`cors_test.go` 595 行、`retry_test.go` 586 行、`twofacade_test.go` 479 行（双门面共存）。易踩的坑：把模型清单当路由处理（必须扇出）；对 4xx 一律重试（会重复失败）；忘了 mTLS 入口直进本节点引擎、不能再进候选选择。图谱层 L06"数据通路"层就是本服务 + broker 的转发层。
