# 06 · Helm 双轨部署体系：config/ 残留脚手架与 deployments/ 真 chart

## 角色定位

仓库里有两条"部署面"，只有一条是真的。`config/` 是 kubebuilder 生成的 kustomize 脚手架：webhook/cert-manager 段全被注释（config/default/kustomization.yaml:26-33 的 [WEBHOOK]/[CERTMANAGER] 注释块），`config/webhook/` 目录根本不存在，manager-config ConfigMap 虽由 config/manager/kustomization.yaml:7-10 生成（disableNameSuffixHash）但挂载 patch 在 config/default/kustomization.yaml:35 处于注释态——**生成无消费**（README 勘误 1/2）。真实部署面是 `deployments/gpu-operator/` Helm chart：Chart.yaml 声明 v2 chart，values.yaml 32 个顶层键（platform:5 到 node-feature-discovery:654）覆盖 26 组件段+双 CR 段+NFD 段。改 config/ 不影响任何生产安装。

chart 的三块骨头：`crds/` 五个 CRD 文件（3 个 nvidia.com 自有 + 2 个 resource.nvidia.com 外部 ComputeDomain 系）、`templates/` 21 个模板（含三个生命周期钩子）、`charts/node-feature-discovery/` vendored 子 chart。镜像是 chart 的沉默伙伴——docker/Dockerfile:131-132 把 assets/ 与 manifests/（46 个 state-* yaml，勘误 12）原样拷进 /opt/gpu-operator，:136-139 又把 chart crds/ 里的 CRD 逐个打进镜像（注释明言 "for helm upgrades"）；模板进镜像、运行时渲染，chart 与二进制同版本发布（03 篇）。

## 内部结构

**config/ 残留的完整证据链**：除上述注释态外，config/rbac/ 盘上 13 个 yaml 只被 kustomization 收编 9 个（config/rbac/kustomization.yaml:1-13）——clusterpolicy/nvidiadriver 的 editor+viewer 四角色文件不进任何部署；config/crd/kustomization.yaml:5-7 只收 3 个 nvidia.com CRD，resource.nvidia.com 两外部 CRD 不进 kustomize；config/manager/kustomization.yaml:14-17 的镜像 tag 还钉在 v1.11.0——脚手架停止维护的漂移实证。

**chart 主体**：Chart.yaml:20-24 声明依赖 `node-feature-discovery 0.19.0, repository: oci://registry.k8s.io/nfd/charts, condition: nfd.enabled`，Chart.lock 用 digest 钉住（:6）；但仓内 charts/node-feature-discovery/ 展开副本同版本并存（其 Chart.yaml:17 version 0.19.0）——Helm 构建时本地 charts/ 目录优先于 OCI 拉取，两份同版本源并存是勘误 4 的实体（NFD 不在 ClusterPolicy spec，整体由子 chart 部署、operator 只消费标签）。templates/ 里的防御性渲染集中在 validations.yaml：纯 `{{ fail }}` 列表——clusterPolicy.deployCR 与 gpuCluster.deployCR 互斥（:1-2）、GPUCluster 必须开 NVIDIADriver CRD（:4-5）、gpuCluster.deployCR 要求集群服务三代 DRA DeviceClass API 之一（:27-29，还贴心给出 `helm template --api-versions` 离线渲染提示）。operator.yaml:73-82 注入 DRIVER_MANAGER_IMAGE/VALIDATOR_IMAGE 两个 env（05 篇 VALIDATOR_IMAGE 的消费端、CR 未填镜像时的兜底源头）。

**三个生命周期钩子**是 chart 最精密的部分。upgrade_crd.yaml：pre-upgrade Job（:11-14 hook 注解、hook-weight 0/1 两级）跑镜像内 /usr/bin/manage-crds apply，--filepath 指向 /opt/gpu-operator/ 下三个 CRD（:96-103），nfd.enabled 时追加 nfd-api-crds.yaml——因为 **Helm 对 crds/ 目录只在 install 生效、永不 upgrade**（防删 CR 的官方防御），CRD 升级只能靠钩子，由 operator.upgradeCRD 开关（values.yaml:100-102，默认 true，注释警告需 --disable-openapi-validation）。cleanup_gpucluster.yaml：pre-delete Job 跑 /usr/bin/cleanup-gpuclusters（:74-77）删 resource-policy: keep 的 GPUCluster CR——:5-11 注释点明本质：删 CR 要排空 ResourceClaim 消费者（02 篇 finalizer），operator 必须活到 CR 消失之后。cleanup_crd.yaml 则按 operator.cleanupCRD（默认 false，values.yaml:97-98）可选删 CRD。

## 外部连接

**NFD 跨 chart 协作**：父 chart 的 NodeFeatureRule CR（templates/nodefeaturerules.yaml:1-8，规则名 nvidia-kernel-modules/gdrdrv）由子 chart 的 nfd-master 消费；nfd-worker 靠 checksum/config 注解（charts/node-feature-discovery/templates/worker.yaml:34、:36）实现配置变更滚动重启。**装卸走 exec helm CLI 非 SDK**（勘误 10）：e2e 的 OperatorClient.Install/Uninstall 直接 exec.CommandContext("helm", ...)（tests/e2e/helpers/operator.go:67、:82），与用户工具链同版本；shell 安装器同样裸调 helm，多 -f 时后者覆盖前者（tests/scripts/install-operator.sh:108-112，:111 是 -f "${VALUES_FILE}"）。**构建期校验闭环**：Makefile:251-254 的 validate-helm-values 把 `helm template --show-only templates/clusterpolicy.yaml` 的渲染结果管道喂给 ./gpuop-cfg validate clusterpolicy --input="-"（校验入口 clusterpolicy.go:86-88 validateImages）——gpuop-cfg 编译但不进镜像（勘误 11：Dockerfile 只分发四个二进制，:123-126），它纯粹是构建期守门员。

## 数据流

install 流：helm install → validations.yaml 渲染期 fail-fast → crds/ 五 CRD 落集群（仅此次）→ operator Deployment 起来（env 携带镜像兜底）→ chart 按 deployCR 渲染 ClusterPolicy（templates/clusterpolicy.yaml:1）或 GPUCluster（templates/gpucluster.yaml:1）→ 01/02 篇的调和循环接管（operand 从镜像内清单渲染）。upgrade 流：pre-upgrade 钩子先 apply 镜像内 CRD → operator 滚动 → CR spec 变化传导到 operand 哈希对比（03 篇 last-applied-hash）→ 按需滚动 DaemonSet。uninstall 流：pre-delete 先跑 cleanup-gpuclusters 等 GPUCluster 消失（期间 operator 仍在排水 ResourceClaim）→ 可选 cleanup-crd → release 资源删除。生命周期资产全在钩子里、业务资产在镜像里——chart 只负责送进与送走。

## 设计决策

四个取舍。**kustomize 脚手架保留但不启用**：kubebuilder 工作流（make manifests 的产物目录）与真实 Helm chart 双轨并行，CRD 真源在 api/ 的 marker，config/crd/bases 与 chart crds/ 都是生成物拷贝；代价是双轨必然漂移（config/manager 的 v1.11.0 vs Chart.yaml 的 v1.0.0-devel 即实证），读仓时把 config/ 当"脚手架博物馆"而非部署真相。**CRD 升级交给钩子 Job**：接受 Helm crds/ 不升级的设计，用 pre-upgrade 钩子+镜像内 CRD 文件补齐，CRD 演进与 operator 版本锁死同发布。**GPUCluster CR 与 release 解耦**（resource-policy: keep + pre-delete 钩子）：CR 故意比 release 活得久，卸载正确性依赖钩子顺序而非 Helm 语义——复杂但保住了"误卸载 chart 不炸 GPU 集群"。**exec helm CLI 而非 SDK**：e2e 与真实用户走完全相同的二进制路径，测试即生产预演；代价是测试内无法进程内断言 Helm 状态，只能看集群侧结果。

## 新人提示

- 改部署行为永远去 deployments/gpu-operator/values.yaml；config/ 里唯一还有生命的是 config/crd/bases（make manifests 的落点），其余当作只读脚手架。
- 本地验证 values 改动：`make validate-helm-values`（helm template + gpuop-cfg 校验镜像存在性）比直接 install 快一个数量级。
- NFD 版本三处锁步：Chart.yaml:22、Chart.lock digest、charts/node-feature-discovery/Chart.yaml:17——只改一处会出现 vendored 副本与 OCI 声明漂移。
- helm upgrade 报 CRD openapi 校验错是预期路径：values.yaml:100-102 注释要求同时传 --disable-openapi-validation。
- 卸载卡住先看 pre-delete Job：cleanup-gpuclusters 在等 GPUCluster finalizer 排空，`kubectl get events` 里的 DrainingClaimConsumers（02 篇）给出等待名单；跳过钩子强删会把 CR 留成孤儿。
