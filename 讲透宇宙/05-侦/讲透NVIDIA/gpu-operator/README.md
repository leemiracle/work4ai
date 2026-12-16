# NVIDIA/gpu-operator 讲透总索引

> NVIDIA GPU Operator：Kubernetes 上自动化 NVIDIA GPU 全工具链部署的 operator（Go+kubebuilder）。驱动/容器工具链/DCGM/DCGM exporter/设备插件/GPU 特性发现/MIG 管理/DRA 驱动，全部以 state-* 清单组由 ClusterPolicy controller 驱动DaemonSet 化部署。
> 本地仓：/usr-data/data2/repos/agent-repos/NVIDIA/gpu-operator @ 3e1873a（2026-11 快照）。

## 全链状态

| 步 | 状态 | 产物 |
|---|---|---|
| deepwiki | ✅ 40 页 | deepwiki/（INDEX+_coverage-check） |
| understand 图谱 | ✅ 1623n/3304e/16 层/16 步 tour·validator 0/0·fingerprints 472@3e1873a2（2026-11-13，vendor 裁后 472 文件 43 批） | 仓内 .understand-anything/knowledge-graph.json |
| onboarding | ⏳ 写作中 | onboarding/ONBOARDING.md |
| explain | ✅ 7 篇收官（01-07，3 方写手合力：主力 01-02+resume 遗产 03-04-06+本会话 05 采纳增强 07 新写） | explain/ |
| 勘误清单 | ✅ 18 条（下节） | 本文件 |

## 源码级实证勘误（DeepWiki 快照不含；2026-11-13 批分析甄别）

1. **config/ 全目录=残留脚手架**：cert-manager 段全注释未启用、config/webhook/ 目录不存在（kubebuilder webhook 脚手架未生成）——**实际部署走 deployments/gpu-operator Helm chart**（kustomization 仅收编 9/13，editor+viewer 四角色缺席）
2. **manager-config ConfigMap 生成但未挂载**（挂载 patch 在 config/default/kustomization.yaml:35 注释态）=生成无消费
3. **GPUCluster 是 DRA 软件使能栈非全功能 CRD**：仅 5 组件段（daemonsets/dcgm/dcgmExporter/draDriver/hostPaths）vs ClusterPolicy 26 段；源码注释明证不管理驱动/device-plugin
4. **NFD 不在 ClusterPolicy spec 26 组件键中**——此版本 NFD 由 Helm 子 chart 部署（父 chart dependencies 声明 OCI 远程 nfd 0.19.0 与仓内 vendored 副本并存同版本）
5. **state-operator-validator 目录不存在**：manifests/ 仅 5 个 state-*（driver/dcgm/dcgm-exporter/dra-driver/dra-validation），validator daemonset 由 Helm values 定义
6. **dra-validation 的验证语义是结构性的**：validator 镜像 DaemonSet 入口被 sh -c 覆盖不跑 validator 二进制——靠 adminAccess 调度门+CDI 注入+nvidia-smi -L
7. **PROJECT path 元数据未同步重构**：声明 api/v1 实际 api/nvidia/v1
8. **NewNodeLabelNoValFilterBuilderr 双 r 笔误已成公开 API**（filter.go:124，filter_test.go 同拼写调用）
9. **VerifyGPUAccess 弱断言**：以日志含 NVIDIA/GPU 字样判定 GPU 可访问（TODO 自认应 exec nvidia-smi）
10. **operator 装卸走 exec helm CLI 非 SDK**；主入口 cmd/gpu-operator/main.go 非 kubebuilder 默认 cmd/main.go
11. **gpuop-cfg 编译但不进镜像**：构建期校验工具（validate-csv/validate-helm-values 消费），镜像只分发 4 二进制（gpu-operator/manage-crds/cleanup-gpuclusters/nvidia-validator）
12. **镜像内打包 manifests 整目录**（46 state-* yaml→/opt/gpu-operator/manifests）；R580=最低支持驱动分支、CUDA 12.9=最后支持 Maxwell
13. **KataManagerSpec 在 ClusterPolicy 层已标 Deprecated**
14. **NVIDIADriver CEL 钉死 default 驱动禁用 nodeSelector+driverType/usePrecompiled 不可变**=default/非 default 双轨多版本驱动共存
15. **DRA RBAC 是 operand 并集下放**（clusterrole.yaml L167-170 注释实证）：防 operator 升级时 operand RBAC 缺口，须与 state-dra-driver/dcgm/dcgm-exporter 锁步
16. **CEL 准入锁节点写权限**：0700 ValidatingAdmissionPolicy 把 kubeletplugin SA 的 resourceslices 写权限锁死其所在节点（node-name extra 校验）
17. **两代 e2e 基建并存**：terraform 旧线 vs holodeck 新线；nfd-worker-daemonset.yaml 全仓零引用孤儿清单；test_custom_toolkit_dir 定义存在全仓零调用（死测试）
18. **renovate.json extends 数组 8 组 config:recommended 重复**（疑似自动合并残留）；README 徽章 Version 0.2.1 与 Chart.yaml 0.19.0 漂移

## 仓库速览（预扫描口径，图谱完成后以 onboard 为准）

- **形态**：Go operator（kubebuilder），171 个仓内 go 文件（internal 74 / api 31 / cmd 26 / controllers 22 / tests 17）+ vendor 5957（已裁）+ manifests/state-* 组件清单群 + deployments/gpu-operator Helm chart（含 node-feature-discovery 子 chart）+ validator/（CUDA 容器镜像验证程序，被 operator 部署）+ bundle（OLM 生成物，已裁）
- **核心链路**：cmd/ 入口 → controllers/clusterpolicy（reconcile 主循环）→ internal/state-*（每组件一个 state 实现，渲染 manifests/state-* 清单）→ DaemonSet 上集群
- **CRD 面**：api/（ClusterPolicy 等，zz_generated.deepcopy + kubebuilder marker）
