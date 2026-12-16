# 01 · ClusterPolicy 主控链：从 26 段 CRD 到 state 组件的调和骨架

## 角色定位

ClusterPolicy 是 GPU Operator 的"总开关"自定义资源：一个 CR 声明整个 GPU 栈（驱动、toolkit、device-plugin、DCGM、MIG 管理器……）的全部期望状态。围绕它形成的主控链是仓库里最老、最粗的一条动脉——`api/nvidia/v1/clusterpolicy_types.go:43` 的 `ClusterPolicySpec` 依次展开 26 个组件段（operator L48、daemonsets L50、driver L52、toolkit L54、devicePlugin L56、dcgmExporter L58、dcgm L60、nodeStatusExporter L62、gfd L64、mig L66、migManager L68、psp L71、psa L73、validator L75、gds L77、gdrcopy L79、sandboxWorkloads L81、vfioManager L83、sandboxDevicePlugin L85、vgpuManager L87、vgpuDeviceManager L89、cdi L91、kataManager L94、ccManager L96、hostPaths L98、kataSandboxDevicePlugin L100），每段自带 enabled/repository/image/version 等 kubebuilder marker，CRD schema 即由这些 marker 生成（`config/crd/bases/nvidia.com_clusterpolicies.yaml` 是产物，手改会被 `make manifests` 覆盖）。

值得先钉一个结构性事实：本仓是**双引擎并存**。老线（ClusterPolicy）用 `controllers/` 里的类型化变换 + `assets/` 清单（镜像内路径 `/opt/gpu-operator/state-*`）；新线（GPUCluster/NVIDIADriver，见第 2 篇）用 `internal/state/` 的文本模板渲染 + `manifests/` 清单。两条线在 `internal/state/manager.go:118` 的 `newStates` 工厂处分叉——老线的 state 注册根本不经过这个工厂。

## 内部结构

调和入口 `controllers/clusterpolicy_controller.go:99` 的 `Reconcile` 做四件事：①单例裁决——以最早 creationTimestamp（名字作 tie-breaker）为唯一生效 CR，其余直接置 `Ignored` 状态返回（L121-133），保证 operator 重启后选择稳定；②互斥门——列出 GPUCluster，只要存在任何一个就报"ClusterPolicy and GPUCluster cannot co-exist"并置 NotReady（L135-149）；③`clusterPolicyCtrl.init` 初始化；④for 循环逐步执行 `step()` 直到 `last()`（L175-203）。

`init`（`controllers/state_manager.go:766`）在 controls 为空时注册 21 个 state 目录（L798-819 的 `addState` 链：pre-requisites → operator-metrics → driver → container-toolkit → operator-validation → device-plugin → mps-control-daemon → dcgm → dcgm-exporter → gpu-feature-discovery → mig-manager → node-status-exporter，再加 8 个沙箱线 state）。每个 `addState`（L230-237）把目录名、资源、控制函数三元组追加进平行切片，state 顺序即部署顺序。

`step()`（L955-994）有一个关键的分支：当 `Driver.UseNvidiaDriverCRDType()` 为真时，`state-driver` 与 `state-vgpu-manager` 两步被跳过，且以 `DeletePropagationOrphan` 孤儿化清理本控制器拥有的驱动 DaemonSet（L965-976）——正在跑的驱动 pod 不杀，等 NVIDIADriver 控制器滚动替代。是否启用由 `isStateEnabled`（L1000-1050）按 CR 各段裁决，其中 `state-kata-manager` 硬编码返回 false（L1028-1031 注释明言 deprecated 不再响应 CR 变更）。前置校验 `validateClusterPolicySpec`（L1052-1062）钉住两条不变量：NRI 插件不能在 CDI 关闭时启用、不能在 toolkit 关闭时启用。

新线的骨架是 `internal/state/state_skel.go:44` 的 `stateSkel`：`renderObjects`（L90-99）把模板数据交给 renderer，`syncObjects`（L104-120）给每个对象打 controller owner reference 后创建/更新并聚合就绪态。`createOrUpdateObjs`（L301-363）对 DaemonSet 计算对象哈希存进注解（L317-325），下次调和对比哈希相同则跳过更新（L343-351），避免无谓滚动。`configurable_state.go:34` 的 `configurableState` 在骨架上嵌三个函数字段——`isEnabled`、`imageOverride`、`buildRenderData`——构成 Go 组合版模板方法模式，GPUCluster 四个 operand 只注入差异。最"重"的 driver 状态 `internal/state/driver.go:134` 的 `Sync` 则在通用流程外多了 `cleanupStaleDriverDaemonsets`（L186）处理 OS 版本变更遗留的旧 DaemonSet。

## 外部连接

主控链的感知面全在 `SetupWithManager`（`clusterpolicy_controller.go:454`）：watch ClusterPolicy 本体（GenerationChanged 谓词过滤纯 status 翻转）、Node 标签变化（`addWatchNewGPUNode` L360 的谓词精确捕捉 gpu.present 新增、workload config 切换、OSTree 变化、驱动升级三标签变化七类事件）、owned DaemonSet、以及 GPUCluster（L498-510，注释明言"其存在性门控 operand 的 resource-allocation nodeSelector"）。L523-535 给 DaemonSet 建 owner-name 字段索引，兜住"只操作自己拥有的对象"这一 RBAC 升级前提。注意 `MaxConcurrentReconciles: 1`（L456）——整个 CR 是单线程调和的，state 顺序语义才有意义。

老线的 RBAC 真源是 controller 文件里的 `//+kubebuilder:rbac:` marker（L73-88 覆盖 16 组资源），`config/rbac/role.yaml` 是生成物——审计权限应对照 marker 而非手改生成文件。

## 数据流

一次调和的数据流：CR spec → `init` 探测集群（OpenShift 版本、K8s 版本、容器运行时、GPU 节点 OS tag——`getGPUNodeOSInfo` 在 state_manager.go:579 对 rhel/rocky/ol 只取 major 版本放宽镜像 tag 兼容面）→ 21 步顺序 `step()`，每步计时进 `StateDurationSeconds` 指标（clusterpolicy_controller.go:179-181）→ 失败即返回并把 CR 置 NotReady；有 operand 未就绪则 `RequeueAfter: 5s`（L237-239）；全就绪但集群无 NFD 标签则 45s 轮询等新节点（L243-259）。当走 NVIDIADriver CRD 路线时，Reconcile 尾部还会扫带 `NVIDIADriverOwnerLabel` 的节点标签，驱动升级未完成则整体压住 NotReady（L205-222）——这条只有标签 watch 触发、无轮询，注释（L224-226）专门解释了差异。

下游渲染数据由 `gpuStateLabels`（state_manager.go:98-126）按 workload config（container/vm-passthrough/vm-vgpu）算出节点 deploy 标签集，operand DaemonSet 靠这些 `nvidia.com/gpu.deploy.*` 标签决定落在哪些节点。

## 设计决策

三个决策值得咀嚼。**单例+互斥的朴素实现**：不用 finalizer 或 admission webhook，而是"调和时列全量 CR 取最老者+存在 GPUCluster 即报错"，把一致性检查放进了调和循环本身（`config/default/kustomization.yaml` 里 cert-manager 注入段全被注释也旁证了这个仓不走 webhook 路线）。**零节点也算就绪**：`state_skel.go:531-540` 规定 ObservedGeneration 追平且 desired=0 的 DaemonSet 是合法稳态——因为每个 operand 都被 resource-allocation 标签门控，"0 个目标节点"常是两栈分治的正常现象；用 ObservedGeneration 区分"真 0"与"控制器还没跑"是精确的。**孤儿化而非删除**：切换到 NVIDIADriver CRD 时对旧驱动 DaemonSet 用 Orphan 传播，把"何时替换"的决策权交给新控制器，避免 GPU 服务中断。

## 新人提示

- 读这条链的入口顺序：types → `Reconcile` → `init`/`step` → 任选一个 `assets/state-*/0500_daemonset.yaml` 对照 `object_controls.go` 的类型化填参（占位符是字面量 `"FILLED BY THE OPERATOR"`，如 `assets/state-operator-validation/0500_daemonset.yaml:4`）。
- `addState` 的目录名即 state 名，`isStateEnabled` 的 switch 分支也按这个名字匹配——新增 state 必须三处同步（addState、isStateEnabled、assets 目录）。
- 调和失败先看 CR 的 conditions（`updateCRState` 会先 Get 最新版避免 resourceVersion 冲突，clusterpolicy_controller.go:319-334），再按 statesNotReady 列表定位是哪一步。
- 双引擎别混淆：改 ClusterPolicy 的 operand 行为去 `assets/`；改 GPUCluster/NVIDIADriver 的去 `manifests/` + `internal/state/`。`docker/Dockerfile:131-132` 把两个目录分别拷进 `/opt/gpu-operator/` 与 `/opt/gpu-operator/manifests`。
