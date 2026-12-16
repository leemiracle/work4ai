# 07 · state 渲染引擎与组件装配线：internal/state 的模板工厂全景

## 角色定位

controllers 是新线的调度大脑（01/02 篇），internal/state + internal/render 是装配车间：把 GPUCluster/NVIDIADriver CR 翻译成集群对象。三个接口撑起全线：State（internal/state/state.go:34-39）是组件契约；Manager（internal/state/manager.go:32-35）聚合顺序执行；工厂 newStates（:118-128）按 crdKind 分叉——NVIDIADriver 只装 state-driver（:130-137），GPUCluster 装 4 operand（:140-161 的 name/manifestDir/newState 表：DRA driver → DCGM → DCGM Exporter → DRA validator）。渲染对象是镜像内 /opt/gpu-operator/manifests/ 的 46 份文本模板（03 篇），引擎不认识组件类型——只做"模板+数据→unstructured 对象"，差异全压进 types.go 的 wrapper 家族（driverSpec/draDriverSpec/dcgmRenderData）。与老线 object_controls.go 的类型化逐字段填参相对，这是**文本模板路线**：模板即清单真相，Go 侧只构造数据。

## 内部结构

**渲染器**（internal/render/render.go）：Renderer 接口 :52-55、textTemplateRenderer :75-77、renderFile :94-156 走完"读文件→建模板→执行→解码"。四个钉子：①text/template + sprig 且 `missingkey=error`（:102）——模板写了数据结构没有的字段直接失败而非静默空值，契约漂移第一调和就炸出来；②自定义函数 yaml/deref/getObjectHash/convertStringMapToCommaSeparatedString（:104-117）；③整文件渲染为空白即跳过（:135-137），`{{- if }}` 包住全文件是合法的条件性组件写法；④多文档 YAMLOrJSONDecoder 解码、Kind 空跳过（:139-153）。函数②件套的最后一个有真实消费者：state-dra-driver 0600 Deployment 的 FEATURE_GATES env（manifests/state-dra-driver/0600_controller-deployment.yaml:126-127）。

**骨架与两种 State 形态**。stateSkel（state_skel.go:44-52）由 newStateSkel（:66-87）用 GetFilesWithSuffix（internal/utils/utils.go:38-39 递归）装配。其上两支：**configurableState**（configurable_state.go:34-52）以函数字段注入 isEnabled/imageOverride/imageEnvName/buildRenderData——注释 :29-33 直言"每个 operand 文件只声明真正不同的部分"；六步装配序 getManifestObjects（:78-108）是脊椎：isEnabled 不满足返回空（:79-81）→ draResourceAPIVersion（:83-86）→ clusterOpenshiftVersion（:88-91）→ imageOverride 抄 CR（:93-96）→ image.ImagePath 拼 env 兜底（:97-100）→ buildRenderData（:102-105）→ renderObjects（:107）。**stateDRADriver**（dra_driver.go:59-63）是刻意例外：无 isEnabled——gpus capability 恒部署（02 篇），空渲染当 bug 上浮（:90-94）而非静默 ready。它解析双镜像：DRA_DRIVER_IMAGE 主镜像 + VALIDATOR_IMAGE 驱动验证 init 镜像（:33-39、:141-165），init 容器资源取两 kubelet-plugin 容器需求之 max（:167-192）。

**operand 差异样本**：state-dcgm 的 dcgmEnabled（internal/state/gpucluster.go:35-37）故意三段判空——注释 :32-34 点破：DRA 栈默认关闭，不能复用 v1 DCGMSpec.IsEnabled 的"nil 即启用"语义，同一开关新旧两线语义相反。state-dcgm-exporter 藏 standalone 双变体：standalone 引擎启用时 exporter 指向远端 `nvidia-dcgm-dra:5555`（dcgm_exporter.go:38-40），否则留空跑内嵌引擎（:76-80）——同一份清单渲染出远端/内嵌两种 hostengine 拓扑。

**state-dra-driver 的 16 份清单**是装配线最完整样本，前缀即社会结构：0100 kubeletplugin SA → 0110-0150 五份 RBAC（controller/compute-domain-daemon/kubeletplugin 的 computedomain、mps、driver-validation）→ 0200 ClusterRole → 0300 Binding → 0400-0430 四份 DeviceClass（gpu/mig/compute-domains/vfio-gpu）→ 0450 OpenShift SCC → 0500 DaemonSet → 0600 controller Deployment → 0700 CEL 准入策略。

## 外部连接

**InfoCatalog 依赖注入**（info_source.go:36-41）：state 不自探集群，InfoTypeClusterInfo/InfoTypeHostRoot 两槽位（:21-24）由 controller 填充；draResourceAPIVersion（internal/state/gpucluster.go:55-71）与 clusterOpenshiftVersion（:75-81）经此取 clusterinfo，02 篇的 DRA 探测即由 DeviceClassAPIVersion 进渲染数据（dra_driver.go:127）。

**RBAC 三层锁步**：0200_kubeletplugin-clusterrole.yaml 给 SA 授 resourceclaims get/list/watch（:17）、resourceslices 连 create/update/delete（:25-32）、computedomains 只读（:9）；0700 VAP 再用 CEL 把写权限锁回本节点 slice（02 篇）——**RBAC 授广域、CEL 收窄到节点**；operator 自身 deployments/gpu-operator/templates/clusterrole.yaml:167-170 并集注释要求与三处 state 锁步（勘误 15）。

**驱逐重载链**在 manifests/state-driver/0210_clusterrole.yaml（assets/ 副本同构）：pods/eviction create（:34-36）+ resourceclaims get/list（:39-45），注释 :37-38 钉死——k8s-driver-manager 重装驱动前先解析 ResourceClaim 找出 DRA 分配的 GPU pod 再驱逐（03 篇 ENABLE_GPU_POD_EVICTION 的权限底座）。

**deploy 标签排水语义**：state-dcgm 0500:41-44——driver-manager 重载时摘 `gpu.deploy.dcgm-dra` 排干 DCGM；state-dra-driver 0500:53-59——mode 翻转要等 claim-holding pod 全退才摘标签，kubelet-plugin 活得比它 unprepare 的 pod 久、被留到最后：**排水序 dcgm 先、插件最后**。state-dcgm 的 Role 只授 resourceclaims get/list/watch（manifests/state-dcgm/0200_role.yaml:6-14）。**CRD 缺席探测**：dcgm_exporter.go:102-110 要 ServiceMonitor 时先 RESTMapping 探 monitoring.coreos.com（:148-152），缺席跳过不失败。

## 数据流

一次 SyncState（manager.go:80-116）：逐 state 执行、计时进 StateDurationSeconds（:94）、任一 NotReady 压住整体（:98-104），Result/Results（results.go:20-32）回传 controller。state 内三段：renderObjects（state_skel.go:90-99）→ syncObjects（:104-120，逐对象打 owner reference——注释明言含 cluster-scoped，RBAC 也随 CR 回收）→ getSyncState（:473-508）：DaemonSet 零节点合法稳态（:531-547，ObservedGeneration 区分"真 0"与未处理），Deployment 判 Updated/Available==desired（:550-579）。落地 createOrUpdateObjs（:301-363）：打 StateLabel（:365-372）、DaemonSet 哈希存注解（:316-325）、哈希同跳过（:343-351）、ServiceAccount 合并保留 secrets（:449-470）。

**删除流**：operand 禁用→空对象集（configurable_state.go:67-69）→ handleStateObjectsDeletion（state_skel.go:374-387）→ deleteStateRelatedObjects（:389-432）按 StateLabel 列删。清理能力收敛在 getSupportedGVKs 的 23 个 GVK 条目（:122-243，20 种 Kind，ResourceClaimTemplate 独占三版本）；白名单外 Kind 创建即告警（checkDeleteSupported :274-285）——漏登记后果是"清不掉"而非"误删"。namespaced kind 只列 operator 命名空间（:408-409），Forbidden 视为无物（:411-417），不服务的 RCT 版本 IsNoMatchError 跳过（:224-241）。

末端产物：0400_deviceclass-gpu.yaml 用 CEL 选择器圈 `device.driver == 'gpu.nvidia.com'`（:8）；0420 在 computeDomains 门控内一文件双 DeviceClass。0600_controller-deployment.yaml 整文件被 IsComputeDomainsEnabled 包裹（:1）：单副本（:22）、LEADER_ELECTION_ENABLED=false（:113）——单实例前提省掉选主。

## 设计决策

四个取舍。**text/template 而非 Helm SDK**：装配在每次调和而非一次性 install，幂等收敛天然获得，missingkey=error 把契约检查前移到渲染期。**全 unstructured+删除白名单**：不为 26 种对象维护 typed client，删除能力显式枚举——失效方向朝安全侧（漏登记=不清除）。**函数字段注入而非继承**：每个 operand 文件只剩十几行差异声明，替代老线 2300 行类型化变换；stateDRADriver 的不可配置是另一半——两种失败语义（禁用→删除流；恒部署→空渲染即 bug）都显式。**RBAC 广授+CEL 收窄**：节点边界无法用 RBAC 表达，只能下沉 CEL（K8s 1.30+）——安全模型跟着 K8s 能力代际走。

## 新人提示

- 新增 operand 四步：manifests/state-X/ 目录（前缀定装配序）→ manager.go:141-150 operand 表登记 → 选 configurableState 或裸 stateSkel → 对照 getSupportedGVKs 白名单确认每个 Kind 可清理。
- 模板排错三件套：渲染失败看 "error rendering file"（render.go:86）；字段拼错由 missingkey=error 直接报；组件不出现在集群先查是否被 `{{- if }}` 整文件跳过（:135-137 合法路径）。
- 改 DRA RBAC 三处锁步：0200、operator clusterrole.yaml、0700 VAP——只改一处要么权限缺口要么 CEL 全拒。
- DaemonSet 不更新先比对注解 nvidia.com/last-applied-hash（state_skel.go:343-351 跳过路径最常被误报）；排"驱动重载谁先死"顺 deploy 标签摘除序走：dcgm 先、插件最后（0500:53-57）。
- 0600 Deployment 只在 computeDomains 开启时渲染——找不到 nvidia-dra-driver-controller 先查 IsComputeDomainsEnabled。
