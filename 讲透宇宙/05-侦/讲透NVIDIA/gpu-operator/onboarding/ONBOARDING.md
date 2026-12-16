# NVIDIA/gpu-operator 新人导览（ONBOARDING.md）

> 图谱基线：1623 节点 / 3304 边 / 16 层 / 16 步 tour / validator 0 issues / fingerprints 472 文件 @ 3e1873a2。全部行号锚经源码核实。

## 1. 这个仓库是什么，解决什么问题

GPU Operator 把"GPU 节点跑 CUDA 所需的全部 NVIDIA 软件"容器化：内核驱动、device plugin、容器运行时 toolkit、节点打标、DCGM 监控（README.md:10）——GPU 节点用标准 OS 镜像即插即用。module github.com/NVIDIA/gpu-operator（go.mod:1），版本 v26.7.1（versions.mk:20），controller-runtime v0.25.1（go.mod:35）。入口注册 6 类 scheme（cmd/gpu-operator/main.go:66）。operator 容器自身不挂 GPU（docker/Dockerfile:91），manifests 全目录打进镜像（docker/Dockerfile:132）。甄别钉版：PROJECT 的 api path 写 api/v1（PROJECT:16），磁盘实际在 api/nvidia/v1 与 api/nvidia/v1alpha1——照 PROJECT 找路径会走错。

## 2. 总体架构：16 层串读

- **L01 类型层**：三套 CRD 的 Go 真源。v1 ClusterPolicySpec（api/nvidia/v1/clusterpolicy_types.go:43）覆盖 14 组件期望态，62 个类型经 kubebuilder marker 生成 schema（:568）；v1alpha1 的 GPUCluster/NVIDIADriver 走 DRA 路线。
- **L02 clientset 层**：api/versioned/ 全为 client-gen 生成物（api/versioned/clientset.go:39）。
- **L03 控制器层**：ClusterPolicy Reconcile（controllers/clusterpolicy_controller.go:99）+ GPUCluster/NVIDIADriver/NodeLabeling/Upgrade 四辅助。
- **L04 state 层**：Manager 按 CRD kind 组装 state 列表（internal/state/manager.go:46）。
- **L05 渲染层**：Renderer 接口（internal/render/render.go:52），text/template+sprig。
- **L06 支撑层**：consts/utils/conditions/clusterinfo。
- **L07/L08 清单层**：state-driver（manifests/state-driver/0500_daemonset.yaml:38）与 state-dra-*、state-dcgm* 模板素材。
- **L09 Helm 主 chart**：values.yaml 32 顶层段（deployments/gpu-operator/values.yaml:80 起），**这是真部署面**。
- **L10 NFD 子 chart**：node-feature-discovery 0.19 vendored。
- **L11-L16**：cmd/ 六入口；nvidia-validator（cmd/nvidia-validator/main.go:450）；config/ 残留（见第 7 节）；tests+CI（.github/workflows/ci.yaml:35）；Makefile:143 wildcard 枚举 cmd/。

记忆主线：**类型→控制器→state→渲染→清单→集群**；Helm 把 operator 送进集群。

## 3. 核心链路走读：ClusterPolicy CR → Reconciler → state-* → 渲染 → DaemonSet

①单例仲裁：按"最老 creationTimestamp、同名按字典序"选全集群唯一生效 CR（controllers/clusterpolicy_controller.go:128、controllers/active_config.go:38）。②意图解析：spec 翻译成 30+ 个 `nvidia.com/gpu.deploy.*` 部署标签（controllers/state_manager.go:77）。③资产装载：getAssetsFrom 递归枚举 manifests/state-* 按 kind 注册控制函数（controllers/resource_manager.go:83）。④state 同步：State.Sync 返回五态 ready/notReady/ignore/reset/error（internal/state/state.go:27-37），stateSkel 供渲染与 create-or-update 骨架（internal/state/state_skel.go:44）。⑤渲染：renderFile 先模板替换再解析 YAML（internal/render/render.go:94），`missingkey=error` 使错字段名直接报错（render.go:102）。⑥落地：stateDriver.Sync（internal/state/driver.go:134）含陈旧 DaemonSet 清理（:186）。

DRA 新路线：NVIDIADriver CR 独立管驱动（controllers/nvidiadriver_controller.go:85），ClusterPolicy 可经 useNvidiaDriverCRD 委托（:124）；GPUCluster **不管驱动安装、等驱动 ready 才继续**（api/nvidia/v1alpha1/gpucluster_types.go:34），Reconcile 管 finalizer、互斥校验、admin-access 标签（controllers/gpucluster_controller.go:79、:57）。组件数甄别：newGPUClusterStates 源码仅 **4 个 state**（internal/state/manager.go:146-149），spec 组件段 3 个——见"5 组件"说法先回源码对口径。

## 4. 关键子系统深潜

### 4.1 驱动多平台适配

OS 差异内嵌包级 map：RepoConfigPathMap/CertConfigPathMap/SubscriptionPathMap（internal/state/driver_volumes.go:34、:50、:69），RHEL 挂 entitlement、SLES 挂 SUSEConnect（:117）；getOSTag 对 rhel/rocky/ol 只取 major（internal/state/nodepool.go:155）。DaemonSet 用 OnDelete（manifests/state-driver/0500_daemonset.yaml:38，重载先驱逐 GPU pod），precompiled 按 kernel-version.full 节点标签对齐内核（:84），DRIVER_CONFIG_DIGEST 摘要驱动重建（:165）；启动探针校验 /sys/module/nvidia/refcnt（manifests/state-driver/0400_configmap.yaml:24）并 mv 原子写 ready 文件（:54）。

### 4.2 DRA 全链与 CEL 准入

kubelet-plugin 的 init 容器先跑 validator（manifests/state-dra-driver/0500_daemonset.yaml:86）；MASK_NVIDIA_DRIVER_PARAMS=true 时把 /proc/driver/nvidia/params 的 ModifyDeviceFiles 改 0 后 bind mount 回去（:152），防 nvkind 场景重建设备节点。ResourceSlice 保护用 K8s 1.30+ ValidatingAdmissionPolicy：matchConditions 匹配受限 SA 用户名（manifests/state-dra-driver/0700_resourceslices-policy.yaml:13），依赖 ServiceAccountTokenPodNodeInfo 特性（:33）；ComputeDomains 由 IsComputeDomainsEnabled gate（api/nvidia/v1alpha1/gpucluster_types.go:89）。**甄别亮点**：dra-validation 的 validator 镜像入口被 sh -c 覆盖——init 容器跑 `nvidia-smi -L`（manifests/state-dra-validation/0500_daemonset.yaml:98，nvidia-smi 由 CDI 注入非镜像自带），主容器是 "echo all validations are successful; ..."（:108）：验证是结构性的（调度门+CDI 注入+枚举），不跑传统验证链。

### 4.3 Helm 部署面与 NFD 子 chart

NFD 依赖走 oci://（deployments/gpu-operator/Chart.yaml:23）但仓内 charts/ 展开目录优先；operator.yaml 把 driver-manager/validator 镜像经 env 注入（deployments/gpu-operator/templates/operator.yaml:79-82）。validations.yaml 纯 `{{ fail }}`：两 CR 互斥（deployments/gpu-operator/templates/validations.yaml:2）、DRA 探测覆盖三代 DeviceClass API（:28）；卸载靠 pre-delete 钩子删 resource-policy: keep 的 CR（deployments/gpu-operator/templates/cleanup_gpucluster.yaml:13）。**NFD 甄别钉版**：NFD 不在 ClusterPolicy spec 组件键——crds/nvidia.com_clusterpolicies.yaml 全文 3169 行 grep 零命中，NFD 整体由子 chart 部署、operator 只消费标签（worker 用 checksum/config 滚动重启，charts/node-feature-discovery/templates/worker.yaml:34）；父 chart 的 NodeFeatureRule CR（deployments/gpu-operator/templates/nodefeaturerules.yaml:3）由子 chart 的 nfd-master 消费。

### 4.4 验证器

isValidComponent 源码 **13 个组件**（cmd/nvidia-validator/main.go:450-474）——tour 的"14 类"是把 Component 接口计入的口径。每类 validate+createStatusFile 写状态文件供 operator 判健康；CUDA 验证 Pod 带 CDI 注解（validator/manifests/cuda-workload-validation.yaml:5）跑 vectorAdd（:22）。

## 5. 外部连接

- **K8s API**：权限真源是 RBAC marker（controllers/clusterpolicy_controller.go:73-76：nvidia.com 全资源、OpenShift clusterversions 只读、privileged SCC use），config/rbac/role.yaml 是生成物；集群探测集中 clusterinfo（Interface 5 方法 controllers/clusterinfo/clusterinfo.go:43，DRA GVR 探测 :161）。
- **镜像生态**：基础镜像全 digest 锁定（docker/Dockerfile:20 至 :89 nvcr.io distroless）；operand 镜像默认 nvcr.io，values 可覆盖。
- **依赖 CRD/chart**：NFD 0.19（Chart.yaml:23）自带 nfd.k8s-sigs.io 三 CRD；外部 DRA 栈 resource.nvidia.com 的 ComputeDomain(Clique) 仓内无 Go types 源，operator 只部署消费方。
- **跨对象写**：DRA 版 dcgm-exporter 用 gpu.deploy.dcgm-exporter-dra 标签门控（manifests/state-dcgm-exporter/0700_daemonset.yaml:48）；KUBERNETES_ENABLE_DRA=true 时用 ResourceSlice informer 解析回 GPU UUID（:105）。

## 6. 数据流：spec → 模板变量 → 渲染 → 清单 → 集群

①spec 解析：每个 operand 内嵌 configurableState 三函数字段 isEnabled/imageOverride/buildRenderData（internal/state/configurable_state.go:38、:43、:51），Go 组合实现模板方法模式，Sync 先 isEnabled 短路（:79）。②镜像兜底：CR 未填则回退 env，env 由 Helm 注入（deployments/gpu-operator/templates/operator.yaml:79）。③渲染顺序不变量：先模板后解析（internal/render/render.go:94）——占位符不加引号也合法（YAML flow mapping 歧义被先替换消解）。④节点定向：对象带 gpu.deploy.* 标签（controllers/state_manager.go:77-80），NodeLabeling 控制器是节点标签写操作唯一收口（controllers/nodelabeling_controller.go:46）。⑤回读闭环：聚合全 ready 才 CR ready，GPUCluster 报 OperandNotReady 并列阻塞 operand（controllers/gpucluster_controller.go:142）。

## 7. 设计决策与取舍

- **config/ 未启用走 Helm**：kustomization 仍是 v1 旧语法（config/default/kustomization.yaml:15-47），cert-manager 段全注释=不走 admission webhook；CRD 升级缺口由 upgrade_crd 钩子补（Helm crds/ 只在 install 生效）。
- **CEL 不变量前移**：NVIDIADriver 用 XValidation 钉死"default 驱动禁 nodeSelector"（api/nvidia/v1alpha1/nvidiadriver_types.go:45）与 driverType/usePrecompiled 不可变（:57、:64）——多版本驱动共存由 API server 强制。
- **RBAC 并集下放**：chart ClusterRole 的 DRA 段注释明言"是下放给 operand 的 RBAC 与自身渲染所需权限的精确并集，须与 state-dra-driver/state-dcgm/state-dcgm-exporter 锁步维护"（deployments/gpu-operator/templates/clusterrole.yaml:167）——RBAC 升级预防要求授权者持有其授予的每个动词。
- **两代 DRA API 双分支**：ResourceClaimTemplate 按 .ResourceClaimAPIVersion 分叉，v1beta1 平铺、新版包 exactly: 块（manifests/state-dcgm-exporter/0400_resourceclaimtemplate.yaml:11）。
- **笔误固化**：internal/nodeinfo/filter.go:124 的 NewNodeLabelNoValFilterBuilderr 双 r 已成导出 API 签名——别顺手修。
- **CR 生命周期归钩子**：GPUCluster CR 带 resource-policy: keep，卸载必须走 pre-delete 钩子（deployments/gpu-operator/templates/cleanup_gpucluster.yaml:13）。

## 8. 新人上手路径

1. README+Helm 快跑（README.md:35），建立"部署了什么"的直觉。
2. 类型真源：api/nvidia/v1/clusterpolicy_types.go:43 逐段读（driver 段 :568），对照 crds/ 生成物理解 marker→schema。
3. 主链五文件：controllers/clusterpolicy_controller.go:99 → controllers/state_manager.go → internal/state/state_skel.go:44 → internal/render/render.go:94 → manifests/state-driver/0500_daemonset.yaml:38；其余 state-* 是同构复读。
4. DRA 分支：api/nvidia/v1alpha1/gpucluster_types.go:35 → controllers/gpucluster_controller.go:79 → internal/state/manager.go:146 → manifests/state-dra-driver/0500_daemonset.yaml。
5. 验证器与测试：cmd/nvidia-validator/main.go:450；e2e 入口 flag 注入（tests/e2e/e2e_test.go:60）、DeferCleanup FILO 清理（tests/e2e/framework/framework.go:115）、shell 安装器多 -f 后者覆盖前者（tests/scripts/install-operator.sh:111）。
6. 改配置前：cmd/gpuop-cfg validate clusterpolicy 离线校验，支持 stdin（cmd/gpuop-cfg/validate/clusterpolicy/clusterpolicy.go:110）。

先读清单：cmd/gpu-operator/main.go、controllers/clusterpolicy_controller.go、internal/state/{state,manager}.go、internal/render/render.go、manifests/state-driver/0500_daemonset.yaml、deployments/gpu-operator/values.yaml。两个高频陷阱：PROJECT path 与磁盘不一致（PROJECT:16）；NFD 不在 ClusterPolicy spec——去 values.yaml 的 node-feature-discovery 段找配置。
