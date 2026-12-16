# 03 · driver 清单组机制：state-* 模板工厂与 DaemonSet 化部署

## 角色定位

`manifests/state-*` 是新线（NVIDIADriver/GPUCluster）的弹药库：五个目录共 46 个 yaml 模板——state-dra-driver 16 个、state-dcgm-exporter 10 个、state-driver 9 个、state-dcgm 7 个、state-dra-validation 4 个。先钉一条勘误（README 勘误 5）：manifests/ 下**没有** state-operator-validator——validator DaemonSet 由 Helm values 定义；老线的 state-operator-validation 在 assets/ 目录（见 01 篇）。整个 manifests/ 在构建期原样打进镜像（docker/Dockerfile:132 `COPY manifests /opt/gpu-operator/manifests`），operator 启动后按目录构造 state：internal/state/manager.go:131 用写死的绝对路径 `/opt/gpu-operator/manifests/state-driver` 调 NewStateDriver，GPUCluster 四 operand 的路径表在 manager.go:146-149。"模板进镜像、运行时渲染"让清单与 operator 二进制同版本发布，杜绝 chart 与代码的版本漂移。

文件名四位数字前缀（0100/0200/…/0700）是目录内的排序约定：GetFilesWithSuffix 递归枚举（internal/utils/utils.go:39），后缀白名单 yaml/yml/json（internal/render/render.go:49），渲染顺序即文件系统 walk 顺序。前缀保证 ServiceAccount→Role→Binding→ConfigMap/DeviceClass/ResourceClaimTemplate→DaemonSet 的社会结构一眼可读；0410/0420/0450 是 OpenShift 专用件（SCC/proxycfg），07x0 是外围（Service/ServiceMonitor/VAP）。

## 内部结构

state-driver 是五组里最重的。NewStateDriver（internal/state/driver.go:109-132）把目录内全部清单交给 textTemplateRenderer；Sync（:134）四步：渲染→清陈旧→落地→验收。

**节点池分片是渲染的核心变量**。getNodePools（internal/state/nodepool.go:59）把 CR nodeSelector ∪ `nvidia.com/gpu.present=true` ∪ `nvidia.com/nvidia-driver-owner=<crName>` 命中的节点按三种粒度分池：precompiled 按 osTag-kernel 对（:119-128）、OpenShift 非 precompiled 按 rhcosVersion（:130-139）、其余按 osVersion。getOSTag（:155-165）对 rhel/rocky/ol 只取 major——池越粗镜像 tag 兼容面越宽。**每池渲染一整套清单、一个 DaemonSet**（driver.go:296-297 注释 "We deploy one DaemonSet per node pool"）：DaemonSet 名 `nvidia-<driverType>-driver-<crName>-<osVersion>`（getDriverName :479-497，253 字符上限），pod label 的 app 名掺 CR UID+kernel/rhcos 哈希（getDriverAppName :504-533，63 字符 DNS label 上限）。

**陈旧清理**（cleanupStaleDriverDaemonsets :186-249）两路删：不在期望集合里的（nodeSelector 改池后失配，:205-215），以及 desired=0 且 misscheduled=0 且 nodeSelector 命中 0 节点的僵尸（:229-244）——第三判据来自 issue #1368：DaemonSet 不容忍节点 taint 时曾陷入建删死循环（:225-228 注释）。TODO（:245-246）承认 usePrecompiled/driverType 翻转时的旧池还没清。

**默认镜像升级闸**（handleDefaultImagesInObjects :373-453）藏得最深：CR 未填 manager.image 而用 env 默认值时，operator 升级带来的新 driver-manager 镜像**不自动跟进**——先拿现役 DaemonSet 的旧镜像重渲染算哈希（:421-449），只有驱动 spec 真变了才连镜像一起升（对照注解 nvidia.com/last-applied-hash，internal/consts/consts.go:50）。

## 外部连接

**NFD 是硬依赖**：节点缺 os_release/kernel-version.full 标签直接跳过并告警 "Is NFD installed?"（nodepool.go:85、:93、:122）——勘误 4 的另一面：NFD 不是 operator 部署的组件（Helm 子 chart 管），却是 driver 渲染的数据源。**发行版订阅挂载**：driver_volumes.go:69 的 SubscriptionPathMap 给 rhel/rhcos 挂 /etc/pki/entitlement、redhat.repo、/etc/rhsm（:70-108），sles/sl-micro 挂 SUSEConnect（:111-137）；air-gapped 下用户给了 repoConfig 就跳过 RHSM 挂载（:192-200，minimal 节点上这些路径可能缺失）。repo/cert 的 OS 路径映射在 :34、:50。**OpenShift Driver Toolkit**：clusterinfo.GetOpenshiftDriverToolkitImages（driver.go:293）按 rhcosVersion 找 DTK 镜像，DaemonSet 加 openshift-driver-toolkit-ctr 边车（0500_daemonset.yaml:579-636）经 emptyDir shared-nvidia-driver-toolkit 共享内核头文件（:741-744）。**GPUDirect RDMA**：peermem 边车常驻 reload_nvidia_peermem（:378-441），MOFED 重装后自动回载。**GDS/GDRCopy 边车**：bash 循环等 /run/nvidia/driver/usr/src 再 install（:454、:522），模板注释明言都不支持与 precompiled 共存（:442-444）。

## 数据流

NFD 标签 → 节点池 → driverRenderData（driver.go:91-101 九字段）→ 模板（render.go:85 renderFile，:94 `missingkey=error`——写错字段名渲染直接失败而非静默空值）→ unstructured 对象 → createOrUpdateObjs（state_skel.go:301）给 DaemonSet 算哈希存注解（:316-323），哈希相同跳过更新（:344-347）→ DaemonSet 控制器拉 pod。

DaemonSet 模板的关键钉子：updateStrategy **OnDelete**（0500:38）——内核模块不能双实例，重装必须先删 pod；init 容器 k8s-driver-manager 跑 `driver-manager uninstall_driver`（:135-140），ENABLE_GPU_POD_EVICTION=true / ENABLE_AUTO_DRAIN=false（:149-152）：驱逐 GPU pod 但不 drain 节点。podAntiAffinity 按 hostname 排斥 nvidia-driver/nvidia-vgpu-manager（:93-103）——一节点只容一个驱动栈；hostPID（:106）+ privileged + system-node-critical（:104）；`NVIDIA_VISIBLE_DEVICES=void`（:147-148、:229-230）强制驱动容器走 runc 绕过 NVIDIA Container Runtime。就绪信号走 /run/nvidia/validations：startup-probe.sh 查 /sys/module/nvidia/refcnt（0400_configmap.yaml:24）、daemons 状态文件（:29-35）、nvidia-smi（:37），全过后 tmp 文件 mv 原子写 .driver-ctr-ready（:46-54）；preStop 删 ready 文件（0500:373-377）。DRIVER_CONFIG_DIGEST（0500:165、:239）由 ConfigDigest()（driver.go:105-107）对 buildDriverInstallConfig 归纳的全部安装相关字段取哈希（:739-837，env 先排序保证确定性 ：830-834），容器侧据此决定是否重装。

## 设计决策

三个取舍。**一池一 DaemonSet 而非单 DaemonSet 多 selector**：nodeSelector 是 AND 语义，异构 OS/内核只能分片；代价是 N 个池复制 N 套 RBAC/ConfigMap（每池渲染全部 9 个清单）。**OnDelete 而非 RollingUpdate**：rolling 会让新旧驱动同节点打架；删除时机交给上层，探针兜底就绪。**镜像升级与 spec 变更解耦**（:387-390 注释）：默认 driver-manager 镜像只在驱动 spec 真变时才升——operator 自身升级永不触发集群驱动重装，生产事故防御的教科书案例。

## 新人提示

- 改模板先对渲染数据：0500 里每个 `.Driver.XXX` 都对应 driverRenderData/driverSpec 字段；missingkey=error 下忘改 Go 侧会直接 NotReady。
- 排查驱动三件套：`/run/nvidia/validations/` 的 ready/daemons 文件、startup-probe.sh 的逐行 echo、DaemonSet 注解 last-applied-hash 是否等于期望哈希。
- 镜像 tag 规则：os tag 由 NFD os_release 拼（rhel 系只取 major）；precompiled 再掺 kernel，sanitized 版本剥 x86_64/aarch64 与 _64k 后缀（driver.go:678-683）。
- manifests/ 与 assets/ 别混：老线 21 个 state 目录平铺在 /opt/gpu-operator/state-*（controllers/state_manager.go:798-819），新线在 /opt/gpu-operator/manifests/state-*（manager.go:131、:146-149）——state-dcgm 两边都有但内容不同代。
