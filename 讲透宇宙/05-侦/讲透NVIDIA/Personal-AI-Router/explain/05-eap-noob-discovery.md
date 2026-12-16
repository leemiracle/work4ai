# 05 · eap-noob 密码学协商与节点发现观测群

## 角色定位

本篇覆盖"集群怎么成形、怎么被看见"的两条线：`services/eap-noob/` 是 RFC 9140 EAP-NOOB 设备入网协议的 Go 实现（新设备加入集群的信任引导密码学底座）；观测四件套（scanner/node-info/manual-nodes/node-settings）+ 两中继（workload-manager/errors）织出集群的实时画像。图谱层 L07/L09 两层。

## 内部结构

**eap-noob**（传输无关库，无 main）：`eapnoob.go`（145 行总纲）定义 `services/eap-noob/eapnoob.go:25`（State）（配对状态机）、`services/eap-noob/eapnoob.go:53`（Outcome）、`services/eap-noob/eapnoob.go:71`（OOBMessage）（PeerId/Noob/Hoob 带外三件）与 `services/eap-noob/eapnoob.go:99`（deriveCompletionKeys）；`crypto.go`——`services/eap-noob/crypto.go:28`（cryptosuite）、`services/eap-noob/crypto.go:52`（supportedCryptosuites） 返回 `[2,1]`（套件 2 优先）、`services/eap-noob/crypto.go:60`（generateKeypair）（ECDHE）、`services/eap-noob/crypto.go:72`（encodeJWK）/`services/eap-noob/crypto.go:89`（decodeJWK）（PKs/PKp 消息字段）、`services/eap-noob/crypto.go:115`（computeZ）（共享秘密）、`services/eap-noob/crypto.go:135`（hmac）（HMAC-SHA256）；`association.go`——`services/eap-noob/association.go:11`（Association）（PeerId/NAI/套件/Kz）+ `services/eap-noob/association.go:20`（Store） 接口 + 线程安全 `services/eap-noob/association.go:27`（MemoryStore）；`errors.go:46` 行对齐 RFC 9140 §5.3 Table 10 的 1001-2004。

**scanner**：`scanner.go:64` `Scanner`（`services/nvpair-node-scanner/scanner.go:83`（Run）/`readLoop:97`/`services/nvpair-node-scanner/scanner.go:111`（handleMessage））、`registry.go:24` 本机记录注册表（`services/nvpair-node-scanner/registry.go:58`（register）/`services/nvpair-node-scanner/registry.go:72`（unregister）/`services/nvpair-node-scanner/registry.go:114`（record）→TXT）、`directory.go` 远端目录、`enrich_hosts.go` 节点增富、`tls.go` mTLS 面。**node-info**：:14318 明文 HTTP 出 `/v1/node-info` 硬件清单（darwin 特化采集）。**manual-nodes**：手工地址 10s 定频探测，先按输入地址键控、对端报 UUID 后重键控。**workload-manager**：`manager.go:78`，`services/nvpair-workload-manager/manager.go:389`（broadcastFrame）/`services/nvpair-workload-manager/manager.go:413`（broadcastLoop）/`services/nvpair-workload-manager/manager.go:496`（resyncLoop）/`services/nvpair-workload-manager/manager.go:511`（broadcastSnapshot）。**errors**：`manager.go` 登记库 + `peersync.go` 跨节点同步。

## 外部连接

发现线格式由 `services/shared/noderec/noderec.go` 契约化：单条 `_nvpair-node._tcp` TXT 带 `v=1;uuid=...;cluster-uuid=...;ip=...;ni=14318;ol=11434;lm=1234;er=14319;wl=14320;cl=14321;em=14322`（`:13` 样例、`:88` 紧凑键、`:81` RFC 6763 的 255 字节/串限）；**模型清单绝不在 TXT**，走 engine-manager HTTP。信任判定全员踩 `services/shared/clustertrust/clustertrust.go`（`Trust:75`/`MatchDER:174`/`VerifyClientPin:222`）。mDNS 应答器自研并共享 UDP 5353：Darwin 加 `SO_REUSEPORT`，**Linux 刻意不加**（会把单播应答均衡进短命 socket 偷走应答，`docs/architecture.mdx:596-607`）。eap-noob 的消费方是 cluster-manager 配对流程（`pairing.go`，六位 PIN 就是 OOB 通道）。

## 数据流

配对流：UI 发起 → cluster-manager `pairing.go` 起服务器侧 → eap-noob 消费/产出消息字节，调用方中继双方出站与带外 PIN → ECDHE 出 Z → 派生 Kz 与完成密钥 → 双方证书互 PIN → 后续流量 mTLS。发现流：scanner 每 5s 扫描、3 连失才考虑驱逐；驱逐前四道活性检查（近 1min 推理活动/新遥测/直探 node-info/探 engine-manager 端口，**刻意避开 proxy 端口**——服务路径不做活性探针）；记录替换须先确认身份（未鉴权公告的同地址只标嫌疑）。负载流：proxy 事件 → broker 盖 ID → workload-manager 广播 → 对端 `services/nvpair-workload-manager/manager.go:333`（applyDiscovery） 入目录、`resyncLoop` 周期对账。增富保留 last-good：单次拉取失败不清空节点卡片。

## 设计决策

- **传输无关的 RFC 实现**：eap-noob 只碰协议字节，中继与 OOB 传递归调用方——库可以单测到底（`eapnoob_test.go` 260 行：全套件配对/MAC 篡改/坏 OOB 指纹/KDF 确定性；`example_test.go` 80 行 Server/Peer 对话可执行文档）。
- **遥测明文是权衡非疏漏**：node-info 定位最低敏感面、消费方含非集群成员，保持明文（`docs/architecture.mdx:158-164` 直说后果：同子网可读硬件信息）。
- **单记录聚合**：一条 TXT 装全部端口键 + 身份，体积小到装得下、一条记录一次替换； bulky 事实走 HTTP 增富。
- **UUID 而非主机名**：mDNS 实例名默认主机名，同名机静默合并——全系统以持久 UUID 键控，主机名只做显示。

## 新人提示

读 eap-noob 先跑 `go test ./services/eap-noob -run Example` 看 Server/Peer 对话输出，状态机比 RFC 正文好懂；改套件记得 `supportedCryptosuites` 的降序偏好语义。scanner 的行为边界看 `activity_test.go`（新鲜活跃保节点/负龄钳制/自己丢弃）与 `ghost_node_test.go`（幽灵节点）。排查"节点看得见连不上"先查 14318-14323 固定端口表与 clustertrust PIN 状态；"节点消失又回来"多半是 3 连失驱逐 + 活性检查救回的正常抖动。配对失败对照 `errors.go` 的 RFC 错误码表定位是哪一步崩的。
