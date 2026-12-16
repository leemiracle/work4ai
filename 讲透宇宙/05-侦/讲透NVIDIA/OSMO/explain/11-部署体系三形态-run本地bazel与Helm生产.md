# 11 部署体系三形态：run/ 本地 kind、bazel 进程态与 Helm 生产家族

## 角色定位

OSMO 的部署代码分两个顶层目录：`run/` 面向开发者与 CI 的"把整套系统在本机拉起来"，`deployments/` 面向生产的 Helm 图谱。三形态各答一个问题——**kind 冒烟形态**（run/*_kind.py）：全部组件以容器镜像跑进 KIND 集群，最快得到一个"真集群里的完整 OSMO"；**bazel 进程态**（run/*_bazel.py）：业务进程用 `bazel run` 直接跑在宿主机上，只有依赖（Postgres/Redis/LocalStack）用容器，改代码秒级重启不需重打镜像；**Helm 生产形态**（deployments/charts/osmo 统一伞图）：53 个模板 + profiles 拓扑族 + schema 校验的正式安装。三种形态共用同一套镜像与配置语义，只是进程边界不同。

## 内部结构

`run/` 是一个 Python 工具箱：`start_backend.py`/`start_service.py` 是统一入口，`--mode` 二选一（choices=['kind','bazel']，默认 kind，`start_backend.py:40-46`），分发到各自的 `start_*_kind.py`/`start_*_bazel.py`。支撑件：`kind_utils.py`（建集群/装 KAI scheduler/探测平台架构）、`kind-osmo-cluster-config.yaml`（两节点 kind 拓扑：control-plane + worker）、`localstack.py`（本地 S3 替身）、`host_ip.py`/`check_tools.py`/`update_configs.py`/`print_next_steps.py`（体验闭环：脚本结尾打印下一步操作）、`push_multiarch_manifests.py`（多架构镜像发布）。

**kind 路径**两个脚本干三件事：建/复用集群 → Helm 装 service 图 → Helm 装 backend-operator 图。service 侧装的是 `deployments/charts/service/Chart.yaml` 配 `run/minimal/osmo_values.yaml`（`start_service_kind.py:97-99`）；backend 侧先检查 `osmo/agent-token` Secret 存在（依赖 service 先装好，`start_backend_kind.py:27-44`），再 `helm dependency build` + `upgrade --install osmo-backend-operator` 配 `run/minimal/backend_operator_values.yaml`（`start_backend_kind.py:87`、`:99-105`，还注入镜像位置/tag/节点架构 nodeSelector）。`run/minimal/` 三份 values 就是冒烟语义的载体：osmo_values.yaml 内嵌 postgres（密码硬编 osmo，`:37-38`）、redis、localstack S3（bucket 列表+hostPath 持久化）、全部组件单副本、S3 环境变量指向 localstack（`run/minimal/osmo_values.yaml:20-80`）；ui_values.yaml 则 `skipAuth: true` 关掉网关认证（`run/minimal/ui_values.yaml:25`）。

**bazel 路径**把进程拉回宿主机：backend 侧 `start_backend_bazel.py:160` 起 kind 集群后直接 `bazel run @osmo_workspace//src/operator:backend_{listener,worker}_binary`（`:124-131`），带 `--method=dev --host=http://{host_ip}:8000` 连本地 service；service 侧 `start_service_bazel.py` 用 docker 起 redis（`:168`）、postgres（`:192`）、localstack+建桶（`:231`、`:262`）三个依赖，再逐个 bazel run 起 core service（`:305`）、service worker（`:329`）、UI（`:354`）、delayed job monitor（`:401`）——文件头的函数表就是完整组件清单。

**Helm 生产形态**在 `deployments/charts/osmo/`：统一伞图 Chart.yaml 拉三个外部依赖——dex 0.24.1（OIDC）、valkey 0.11.0（Redis 兼容）、CloudNativePG cluster 0.8.0（Postgres operator）（`Chart.yaml:20-32`）；templates/ 53 个文件覆盖 gateway（含 08 篇的 authz sidecar）、backend-worker/listener、数据库迁移、bootstrap 全家桶（TLS/对象存储/MEK/身份/服务认证五个 `_bootstrap-*.tpl`）；`values.schema.json` 做值校验、`embedded-rustfs-ha-values.yaml` 提供内嵌对象存储 HA 变体。

## 外部连接

`deployments/values/README.md` 是理解演化的钥匙：**旧的 minimal values 与生成式存储片段已随两图安装器退役**，统一引导用户去伞图的 values+profiles，且"统一安装器对 legacy values 键直接报错而非静默忽略"（`deployments/values/README.md:6-12`）——注意这与 run/minimal/ 并存不矛盾：deployments/values/ 是退役的旧位置，run/minimal/ 是 kind 冒烟专用的活跃副本，服务的是 charts/service+backend-operator 这对"两图"而非伞图。profiles 家族五个文件对应四类拓扑：默认 values（开发集群，需自装 KAI/CloudNativePG/StorageClass）、`self-contained.yaml`（带生产输入的全内嵌）、`single-plane.yaml`（控制计算同面、外接 PG/Valkey/对象存储）、`split-plane-control.yaml`+`split-plane-compute.yaml`（控制面/计算面分离部署，各自补齐外部端点与认证 Secret）（`profiles/README.md` 对照表）。CI 侧三个 workflow 消费部署体系：`helm-chart-lint.yaml` 图质量门、`deployment-test.yaml` 在 Azure 真集群上验证 head chart 合约（`deployment-test.yaml:208` 的 check-head-chart-contract）、`oetf-kind.yaml` 用 OETF 框架在 kind 上跑 e2e（`oetf-kind.yaml:29`）。安装入口 `deployments/scripts/deploy-osmo.sh` 接 `--helm-values FILE` 传站点覆盖。

## 数据流

以 kind 冒烟为例的装配流：`start_service.py --mode kind` → kind_utils 建 osmo 集群（两节点）装 KAI scheduler → Helm 装 service 图（minimal values：单副本全家桶 + 内嵌 PG/Redis/LocalStack，backendApiTokens 自动签发 managedSecret）→ `start_backend.py --mode kind` → 检查 agent-token Secret 已由 service 生成 → Helm 装 backend-operator → `print_next_steps` 打印访问方式。bazel 形态的装配流平行但进程边界不同：依赖进 docker、业务进宿主机进程、K8s 集群只承载 backend operator 需要的 CRD/权限。生产形态则是 deploy-osmo.sh → 伞图渲染（schema 校验 + bootstrap 生成 TLS/存储/身份）→ 滚动上线，profile 决定哪些组件外置。

## 设计决策

**三形态共享一套 values 语义**：minimal values 用的键名与伞图一致，冒烟环境的配置即生产配置的子集，减少"本地能跑线上不一样"的漂移面。**run/ 脚本走 bazel runfiles 定位**（`RUNFILES.Rlocation`，`start_service_kind.py:105-106`）而非相对路径——同一脚本在 bazel 沙箱内/外都能找到 chart 与 values。**依赖形态按形态选择**：kind/生产用 chart 内嵌 operator 管理的 PG/Redis，bazel 用裸 docker 容器——bazel 迭代时依赖不进 K8s 就不会被 namespace 清理误伤。**统一安装器拒绝 legacy 键**是防御性演化：静默忽略会让配置看起来生效实际没生效，显式报错把迁移债暴露在安装时。**profile 分层叠加**而非 fork values：single/split 系列是"基础 overlay"，站点差异永远在 `--helm-values` 传入的独立文件里，图本身不为具体站点留特例。

## 新人提示

第一次跑通选 kind 形态（`run/README.md` 指向 DEV.md 开发指南）；顺序必须是 service 先、backend 后（后者依赖前者签发的 agent-token，脚本会显式报错）。bazel 形态适合频繁改 Python/Go 代码的迭代，注意它仍需要 kind 集群与 docker。改配置先分清目标是哪份 values：冒烟改 `run/minimal/`，生产改站点覆盖文件而非伞图 values.yaml 本身；动伞图必须过 `values.schema.json` 与 helm lint CI。查生产拓扑先读 `profiles/README.md` 的对照表，"default/self-contained/single-plane/split"四个词是团队黑话。`deployments/scripts/README.md` 有存量两图部署向统一图迁移的说明（release 所有权与 Secret/数据迁移），升级生产前必读。最后注意 `run/` 下有自己的 tests/，start_* 脚本本身是被测代码——改脚本记得跑 `run/tests/`。
