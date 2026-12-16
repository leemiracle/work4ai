# 02 · DRA 新路线：GPUCluster 使能栈与 NVIDIADriver 分治

## 角色定位

GPUCluster 是 GPU Operator 面向 Kubernetes Dynamic Resource Allocation（DRA）世代的新入口，v1alpha1 早期 API（`api/nvidia/v1alpha1/gpucluster_types.go:35` 的 `GPUClusterSpec` 只有 draDriver/dcgm/dcgmExporter/hostPaths/daemonsets 五段，与 ClusterPolicy 的 26 段形成鲜明代差）。类型注释（L31-34）钉死职责边界：**GPUCluster 不管驱动安装**——驱动由宿主自装或 NVIDIADriver CR 负责，GPUCluster 等驱动就绪后才继续部署 DRA 软件栈。单例约束不用 webhook，直接 CEL 校验钉在 CRD 上：`metadata.name == 'gpu-cluster'`（L184）。

NVIDIADriver CR（同包 `nvidiadriver_types.go:46`）把驱动从 ClusterPolicy 里拆出来独立调和，支持多版本共存：`default: true` 的 CR 是全集群兜底，非 default CR 用 nodeSelector 分片接管特定节点。这两条 CEL 校验写在 Go 源码上（`nvidia.com_nvidiadrivers.yaml` 由此生成）：default 驱动禁用 nodeSelector（L45 XValidation），driverType 与 usePrecompiled 不可变（L57、L64 `self == oldSelf`）——改值必须重建 CR。

## 内部结构

GPUCluster 控制器（`controllers/gpucluster_controller.go:60`）比 ClusterPolicy 控制器简洁得多：finalizer `gpucluster.nvidia.com/dra-resourceclaim`（L53）→ 前置校验 → 打 admin-access 命名空间标签 → `stateManager.SyncState`（L125）。前置校验 `validatePrerequisites`（L176-186）与 ClusterPolicy 侧的互斥检查互为镜像——两边都不能容忍对方存在（TODO 注释明言待放宽共存）。`ensureAdminAccessLabel`（L192-206）给 operator 命名空间打 `resource.kubernetes.io/admin-access: "true"`，因为 operand 渲染的 ResourceClaimTemplate 带 `adminAccess: true`，kube-scheduler 只认带此标签的命名空间；注释明确"故意永不移除"。

state 工厂侧（`internal/state/manager.go:140-161`）注册四个 operand：DRA driver、DCGM、DCGM Exporter、DRA validator。DRA driver 的 spec（`gpucluster_types.go:60-86`）有两个能力面：`gpus`（永远部署，无开关）与 `computeDomains`（`IsComputeDomainsEnabled` L88-91 判定，控制 ComputeDomain/ComputeDomainClique 这两个**外部 CRD** 的使能）。

外部 CRD 是本篇最重要的甄别点：`deployments/gpu-operator/crds/resource.nvidia.com_computedomaincliques.yaml` 与 `computedomains.yaml` 在仓内**没有对应 Go types**，且由 controller-gen v0.17.1 生成（nvidia.com 系是 v0.22.0）——它们属于外部 DRA/IMEX 栈，gpu-operator 只负责部署消费它们的 IMEX daemon 并在 clusterrole 授 RBAC。ComputeDomain 的 spec 整体 CEL 不可变（`self == oldSelf`）。

## 外部连接

两代 DRA API 的兼容是这个栈的骨架问题，解法分两层。**探测层**：`controllers/clusterinfo/clusterinfo.go:175` 的 `getDRAResourceGVR` 用 discovery client 扫全集群 API，找到 DeviceClass 后按 v1 > v1beta2 > v1beta1 优先级返回（L210-214 的硬编码版本序数组）；错误处理特意容忍部分发现失败（L185-193），避免一个抖动的 API group 掩盖 resource.k8s.io。`internal/state/gpucluster.go:55` 的 `draResourceAPIVersion` 把结果变成渲染数据，DRA 不可用时给出可操作的报错文案（L67-68 提示检查 API server 与 kubelet）。**模板层**：每个 state 的 ResourceClaimTemplate 按 apiVersion 分叉——`manifests/state-dcgm/0400_resourceclaimtemplate.yaml:11-20` 是标准写法：非 v1beta1 把请求包进 `exactly:` 块，v1beta1 用平铺字段（deviceClassName/allocationMode/adminAccess 直接顶层），同一份语义应对两代 schema。

准入侧是全仓最"新"的 K8s 原语：`manifests/state-dra-driver/0700_resourceslices-policy.yaml:1` 部署 ValidatingAdmissionPolicy（CEL 准入，需 K8s 1.30+），`matchConditions`（L13-16）先精确匹配受限 SA `system:serviceaccount:{ns}:nvidia-dra-driver-kubeletplugin`，validations（L31-35）强制"节点上的 kubelet 插件只能改自己节点的 ResourceSlice"。它依赖 `ServiceAccountTokenPodNodeInfo` 特性从 token extra 里取节点名（L20）——两个 K8s 特性门控叠加，是 GPU Operator 把安全边界从 RBAC 下沉到 CEL 的代表作。配套的 RBAC 并集注释在 `deployments/gpu-operator/templates/clusterrole.yaml:167-170`：授权者必须持有其授予的每个动词（RBAC 升级预防规则），该文件须与 state-dra-driver/state-dcgm/state-dcgm-exporter 三处锁步维护。

## 数据流

部署流：Helm 渲染 GPUCluster CR（`templates/gpucluster.yaml:1`，deployCR 控制）→ 控制器 SyncState → 四个 operand 渲染（Image 路径由 `configurable_state.go:97` 的 `image.ImagePath` 解析，CR 未填回退 `DCGM_IMAGE` 等环境变量）→ DaemonSet 落到带 `nvidia.com/gpu.deploy.dra-*` 标签的节点。

驱动分治流（NVIDIADriver 线）：镜像 tag 拼接规则钉在 `nvidiadriver_types.go:592-612`——常规驱动 `<repo>/<image>:<ver>-<os>`，spec 里是 sha256 digest 则直接用不拼后缀；precompiled 驱动（L672-693）拼 `<ver>-<kernel>-<os>` 三段且**显式拒绝 digest**。owner 收敛由 `internal/nvidiadriver/nvidiadriver.go` 的 AssignOwners 在调和侧完成，与 `internal/validator` 的写入侧冲突校验互补。

卸载流是最精巧的部分：`reconcileDelete`（gpucluster_controller.go:208-248）先列本命名空间全部 DaemonSet，凡"被本 CR 拥有且 spec 带 ResourceClaims"的一律以 `DeletePropagationForeground` 删除并每 5s 重排（L237-240）——因为垃圾回收若先删 DRA kubelet 插件，仍在 Terminating 的 pod 就永远等不到 unprepare。事件 `DrainingClaimConsumers`（L238）把等待名单广播出来。全部排空后才移除 finalizer。就绪后的稳态是每分钟强制 resync（L152-155），兜住 DaemonSet watch 之外的变化（被人手删的 DeviceClass/VAP、新建的 ClusterPolicy）。

## 设计决策

三个取舍。**DRA 探测放渲染期而非 CRD 版本**：与其为每个 K8s 版本发不同 operator，不如运行时 discovery + 模板双分支——代价是每个 state 都要带 `{{ if ne .ResourceClaimAPIVersion "resource.k8s.io/v1beta1" }}` 分叉，四处复制同一模式。**CEL 代替 webhook**：NVIDIADriver 的不可变约束与 GPUCluster 单例都用 CRD 内嵌校验实现，集群不需要额外的准入组件（与老线 config/default 里注释掉的 cert-manager 段一脉相承）；代价是报错发生在 API 写入时而非调和期，用户看到的错误上下文较薄。**外部 CRD 只部署不拥有**：resource.nvidia.com 两 CRD 由 chart 携带但无 Go types，能力开关收敛在 `draDriver.computeDomains` 一处——升级外部栈只动 chart，不动 operator 代码。

## 新人提示

- 调 GPUCluster 问题先跑 `kubectl get --raw /apis` 确认 resource.k8s.io 服务版本，再对照 clusterinfo 的优先序数组；v1beta1 与 v1 的模板分叉意味着"改了模板只测 v1 集群"会留暗病。
- GPUCluster 与 ClusterPolicy 互斥是双向硬门（两边 Reconcile 都会拒绝），测试环境里 `helm uninstall` 没跑干净残留 CR 是最常见的"莫名 NotReady"。
- 删除 GPUCluster 卡在 finalizer 时，先看 `DrainingClaimConsumers` 事件里的 DaemonSet 名单，再查那些 pod 为何不退场（通常是 claim 未 unprepare）。
- NVIDIADriver 镜像 tag 规则坑：os tag 取自 NFD 标签且 rhel/rocky/ol 只取 major（state_manager.go:604-607），私有 registry 的 tag 命名必须遵守同规则否则 ImagePullBackOff。
- 读 `manifests/state-dra-driver/0500_daemonset.yaml:152-165` 可见 MASK_NVIDIA_DRIVER_PARAMS 的特殊用法：把宿主 `/proc/driver/nvidia/params` 的 ModifyDeviceFiles 改 0 后 bind mount 回去，防止容器内驱动栈重建设备节点（nvkind 场景）。
