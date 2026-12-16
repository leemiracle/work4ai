# 09 worker-environments：远程工作区编排与传输协议

## 角色定位

`src/gateway/worker-environments/`（图谱第 16 层，131 文件）管理远程执行环境：SSH worker 节点的引导、存储、放置（placement）与工作区同步。本篇四条线：**placement-sandbox**（放置→沙箱桥接）、**store**（环境 SQLite 存储，1327 行）、**connection-identity**（15 行哈希身份类型）、**bootstrap + workspace-sync 传输协议**（字节伸缩超时、标记化输出 V1、退出码 42-45、String.raw 内联远端脚本）。

## 内部结构

**store.ts（1327 行）**：环境持久化核心。文件主体是 `normalize*` 家族 20+ 个私有函数（图谱 NOTES），关键锚点：`normalizeOpenSshHostKey`（:161，去注释/空白/格式校验）、`nextOwnerEpoch`（:462-465，单调 +1，越界抛 "owner epoch is exhausted"）、attach 权威性比较（:760-761，epoch 大者胜）、`reconcileAttachedSessionOwners`（:772，调和会话归属冲突）。总装工厂 `createWorkerEnvironmentStore`（:807，工厂本体约 518 行——注意 1327 是整文件行数、518 是单函数行数，两个口径）。行级编解码委托 placement-row-codec。

**placement-sandbox.ts（112 行）**：`createRemoteExecPlacementSandbox`（:31）把 SSH worker 端点桥接成预置 SSH sandbox backend。入口即严校验（:42-55）：环境必须 attached、`ownerEpoch` 与 placement 的 `activeOwnerEpoch` 相等、`attachedSessionIds` 恰好一个且等于本会话、有 leaseId 与 sshEndpoint。`requireRemoteWorkspaceDir`（:18-28）强制远程目录是 posix 绝对路径、非根、已 normalize、无尾斜杠。`runtimeId` 是四元组拼接 `"remote-exec:{environmentId}:{ownerEpoch}:{generation}"`（:60-65）——世代进沙箱身份，旧世代沙箱不可能冒充新世代。配置层强制 browser 关闭（:80）、prune 清零（:81）。

**connection-identity.ts（15 行）**：`WorkerConnectionIdentity` 类型（:4-15）只含 environmentId、credentialHash、bundleHash、sessionId、runId、turnClaim、ownerEpoch、rpcSetVersion、protocolFeatures、credentialExpiresAtMs。图谱 NOTES 钉版："全域最小公倍类型：admission/credential-broker/inference/live-events 等都以它作连接锚点；**不携带任何明文密钥**"。消费方如 worker-environments/admission.ts:166 的 `validateWorkerConnectionIdentity`。

**bootstrap.ts（远端引导）**：四个语义化退出码（:39-42）——42 node 缺失 / 43 npm 缺失 / 44 锁超时 / 45 node 版本不支持，配套 stderr marker（:44-46，如 `OPENCLAW_WORKER_NODE_MISSING`）。输出协议是标记化的：`BOOTSTRAP_OUTPUT_TAG = "OPENCLAW_WORKER_BOOTSTRAP_V1"`（:47）作为 stdout 行前缀（:270、:284、:342），网关侧按前缀切出 JSON 回执（:660）。**字节伸缩超时**：`bundleTransferTimeoutMs`（:57-67）按 `tarballBytes / 125_000 B/s` 伸缩，floor 10 分钟（:33）、cap 60 分钟（:35）——:55-56 注释钉版理由："~243 MB at <4 Mbps exceeds 10 minutes"，base 是地板、帽值保 fail-closed。整体生命周期上限 `workerBootstrapOperationTimeoutMs`（:71）= 三倍基础超时 + 传输超时 + 5 分钟余量。外层入口 `bootstrapWorker`（:718）串 preflight→上传→安装→握手→回执。

**String.raw 内联远端脚本族**：检查与安装逻辑不是独立文件而是内联常量——`NODE_RUNTIME_CHECK_JS`（:80）、`PREFLIGHT_SCRIPT`（:216）、`INSTALL_SCRIPT`（:287）等十余个。workspace 侧同理：workspace-accepted-remote-script.ts（531 行）整文件只有两个常量 `REMOTE_WORKSPACE_ACCEPTED_RSYNC_RECEIVER_JS`（:5）与 `REMOTE_WORKSPACE_ACCEPTED_TRANSACTION_JS`（:30），图谱 NOTES 钉版"fn=0，不拆函数节点"。事务脚本的 phase.json 校验 `version !== 1 || nonce !== …` 即拒（:20），nonce 必须 32 位 hex（:46），落盘 `{version:1, nonce, phase}`（:182）、收尾输出 `{version:1, outcome}`（:384）。

**锁协议（定长数组字段序即版本）**：workspace-mutation-lock-remote-script.ts 的锁身份是五元组位置数组——`encodeLockIdentity` 把 `[action, nonce, pid, controllerPid, token].join(".")` 编进锁文件名（:16-24）；`parseLockIdentity` 要求 `parts.length !== 5` 即 null（:27），且 :25 注释明言"unknown identity shapes fail closed"。锁目录条目按前缀+段数判型：owner 6 段、reclaim 11 段（:90-102）。**字段序就是协议：新增字段=新段数=旧读者自动拒绝**，无需版本号协商。等待用 `Int32Array(SharedArrayBuffer(4))` 自旋（:13），锁期限 9 分钟（:14），活性探测区分 EPERM/ESRCH（:54-63）。

**workspace-sync-transport.ts（56 行）**：`createWorkerWorkspaceRsyncTransport`（:15）暴露 `runRsync` 与 `runBoundedInboundRsync`（:33-53，entryLimit + totalByteLimit 双上限的入站有界 rsync），都经 `runWorkerSshCandidates` 在宣告的 SSH 候选间轮询，并把剩余超时传给每次尝试（:20-31）。

## 外部连接

- **装配**：service.ts 的 `createWorkerEnvironmentService` 工厂（图谱 NOTES 407 行）组合 store、credential-broker、inference、tunnel、placement gate 成完整服务。
- **分工**：store.ts 管"环境"，placement-store.ts 管"放置"（组合式 446 行，十个子 ops 工厂：turn-claim/journal/result/move/drain…）。
- **传输双通道**：SSH/rsync 走本篇 transport；HTTP 通道走 node-workspace-transfer-service.ts（图谱 NOTES：RequestByteReader 手写字节读取器保证上传流精确到帧，一次性令牌，按环境 KeyedAsyncQueue 串行）。
- **同族幂等存储**：inference-store（worker_inference_turns 表，请求哈希去重）、transcript-commit-store（head/commit 双表两阶段）与本 store 同一 SQLite 体系。
- **bootstrap 供给**：bundle 工件下载授权由 node-worker-bundle-transfer-service 铸造一次性令牌。

## 数据流

**worker 引导流**：`bootstrapWorker`（:718）→ 远端执行 PREFLIGHT_SCRIPT（node/npm 探测，失败退 42/43/45 + marker）→ 上传 tarball 到 `$HOME/.openclaw-worker/.incoming`（陈旧上传按 mmin +60 清理，:263）→ INSTALL_SCRIPT（锁竞争失败退 44）→ stdout 输出 `OPENCLAW_WORKER_BOOTSTRAP_V1\tinstall\t<路径>` 标记行 → 网关解析回执（build/bundle/特性位）。

**放置执行流**：placement 进入 active → `createRemoteExecPlacementSandbox` 严格校验后建 SSH 沙箱（fsBridge :110）→ workspace-sync 经 transport rsync 推送 → 远端 receiver 脚本校验 phase.json 后落盘 → 事务脚本 begin/apply/rollback/recover/commit/settle 六动作原子换入。

**身份流**：凭据入场即哈希化 → `WorkerConnectionIdentity` 成为 admission/inference/live-events 的公共连接锚点——明文只存在于凭据 broker 的传递瞬间。

## 设计决策

1. **String.raw 内联远端脚本**：worker 节点零预装依赖（有 node 即可跑），单 SSH 命令完成检查+安装；代价是脚本无类型检查、图谱 fn=0，只能靠常量名锚定。
2. **退出码 + marker 双通道**：退出码供脚本编排层分支，marker 供人读日志与网关解析兜底。
3. **字节伸缩超时 floor/cap 夹紧**：防慢速上行链路误杀（注释钉版场景）也防无限等待。
4. **位置元组锁协议**：字段序/段数即协议版本，未知形状 fail-closed（:25），比 JSON schema 更轻且无需版本字段。
5. **哈希-only 身份**：连接态全链路不落明文密钥。
6. **owner epoch 单调推进 + 世代入 runtimeId**：所有权变更可比较、旧沙箱不可冒充。

## 新人提示

- 读 store.ts 先看 :807 的工厂签名与返回对象，再按需跳 normalize*；1327 行里近半是编解码样板。
- 调 bootstrap 失败先看退出码：44 是锁超时，先查远端 `$HOME/.openclaw-worker/.locks` 与 LOCK_MAX_AGE_SECONDS（worker-environments/bootstrap.ts:43，1 小时）再怀疑网络。
- 改远端脚本常量后必须本地手跑 `node -e` 验证——它们在 worker 节点上以无类型环境执行。
- accepted 事务脚本的六动作里 recover 是崩溃恢复入口（图谱 NOTES 的函数键锚 recoverTransaction/recoverTransactions），排查"半换入"工作区先看 transaction 目录残留。
- rsync 候选轮询意味着一次同步失败可能产生多条端口尝试日志，属预期。
