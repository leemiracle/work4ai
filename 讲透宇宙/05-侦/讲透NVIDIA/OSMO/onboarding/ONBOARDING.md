# OSMO 新人入门指南（ONBOARDING）

> 基于代码图谱（3168 节点 / 7142 边 / 16 层 / 14 步导览，commit `13b2d981`）与源码逐条核实撰写。所有 `路径:行号` 锚点均从源码验证。

## ① 这个仓库是什么

OSMO（README.md:22 自我定位 "Workflow Orchestration Purpose-built for Physical AI"）是 NVIDIA 开源的 **Kubernetes 原生工作流编排系统，专为 Physical AI 定制**——管机器人大规模训练/仿真/数据管线：Isaac 仿真、策略训练（RL）、评估发布、硬件在环（HIL）、合成数据工厂。用户用一个 YAML 声明整条管线（任务 DAG、`platform: gb200` 异构算力声明、任务间数据传递），OSMO 把它调度到从笔记本 KIND 到云上 EKS/AKS/GKE、从 RTX PRO 6000 到 GB200 再到 Jetson AGX Thor 的任意算力后端——"Write once, run anywhere"。

技术上它是个多语言全家桶：Python 服务群（API/队列/存储）+ Go 二进制（作业 Pod sidecar、operator、Envoy 授权 sidecar）+ Next.js 看板 + Bazel 构建，另带 MCP 工具服务（把工作流能力开放给 AI Agent）与 LLM 自主测试生成流水线 testbot。规模感：Python 单文件可上 3000 行（task.py 3043 行），UI 的 API 客户端生成物 12977 行。

## ② 仓库布局

图谱 16 层映射到目录，可归并为六大块：

| 目录 | 内容 | 图谱层 |
|---|---|---|
| `src/lib` | Python 共享库：**存储数据面**（storage 多后端）+ utils（common/logging/login/client） | L01 |
| `src/utils` | Python 领域模型：job（Task/Workflow/Job）、connectors（pg/redis/cluster）、metrics、auth | L02 |
| `src/service` | 服务群：core（API：auth/config/workflow）、worker（队列）、router（WS 婚介）、agent、logger、mcp + Go 的 authz_sidecar | L03-L04 |
| `src/operator` | 集群侧：backend_listener（watch K8s 回算状态）、backend_worker（执行后端作业）、backend_test_runner（节点验证） | L05 |
| `src/runtime` | **Go**：作业 Pod 内 sidecar（cmd/ctrl、cmd/user、bootstrap_step）+ pkg 库；另有 `src/utils/roles`、`src/utils/postgres` 两 Go 包 | L06 |
| `src/cli` | osmo CLI（PyInstaller 打包）：workflow/task/pool/data/credential/login/app 子命令 | L07 |

UI 侧独占五层（L08-L12）：`src/ui/src` 下 app 路由 → lib（api adapter/generated 客户端）→ hooks → components（shadcn 基件+log-viewer/data-table/dag 观测组件）→ features（workflows 94 件最大功能域+pools/resources/occupancy/profile）。工程面 L13=`src/ui` 根配置+`src/scripts` 生成器；L14=`run/`+`bzl/`+`deployments/`；L15=`.github` CI+`src/scripts/testbot`；L16=根文档+`projects/`+`.claude/agents`。`cookbook/` 教程集，`docs/` 用户指南源。

## ③ 怎么构建运行

**构建**：全仓 Bazel 封闭构建，`MODULE.bazel` 是单一依赖真源（Python 版本由 `.python-version` 钉住；Go 工具链、debian 包清单、mypy/pylint 门禁都在 `bzl/`）。镜像构建与 amd64/arm64 多架构细节看 BUILD_AND_TEST.md。

**本地运行（bazel 快速迭代模式）**，三步（DEV.md）：

```sh
export HOST_IP=$(...)  # 本机 10.x 出口地址
bazel run @osmo_workspace//run:start_service -- --mode bazel   # 起 pg/redis/localstack 容器+core 服务+router+UI
bazel run @osmo_workspace//run:start_backend -- --mode bazel   # 确保 KIND 集群，起 operator
bazel run @osmo_workspace//run:update_configs -- --mode bazel  # 写本地开发配置
```

UI 与 API 在 `http://$HOST_IP:8080` / `:8000`。登录与首个工作流：

```sh
bazel run @osmo_workspace//src/cli -- login http://$HOST_IP:8000 --method=dev --username=testuser
bazel run @osmo_workspace//src/cli -- workflow submit cookbook/tutorials/hello_world.yaml
```

**部署三形态**：`run/start_service.py:40` 的 `--mode {kind,bazel}` 是总闸——kind 模式把服务打成容器镜像装进 KIND 集群（近生产），bazel 模式本地裸进程（迭代快）。生产形态是 Helm：`deployments/charts/` 下 `osmo`（主 chart，service/router/worker/logger/agent 全家桶+envoy gateway+可选 authz sidecar，清单见 `run/minimal/osmo_values.yaml:24`）、`service`、`backend-operator` 三 chart。KIND 集群会自动装 **KAI 调度器**（run/kind_utils.py:35 钉 0.15.3，:174 helm 安装）——OSMO 的拓扑/池调度建立在它之上。

## ④ 核心概念地图（按 16 层归组）

**Job 三层继承 + 双侧 18 个具体作业类（L02）**。服务内一切异步动作都是"作业"：`src/utils/job/jobs_base.py:66` `Job(pydantic.BaseModel)` 是序列化入队基座；`src/utils/job/jobs.py:95` `FrontendJob(Job)` → :143 `WorkflowJob` 为服务侧主干，:164 另起 `BackendJob(Job)` 支线标记需集群执行。服务侧 12 个具体类（SubmitWorkflow:175、UploadWorkflowFiles:358、CreateGroup:453、RescheduleTask:1302、CheckQueueTimeout:1826、UploadApp:1947 等）；集群侧 `src/utils/job/backend_jobs.py:70` `BackendJob`（与 jobs.py:164 同名不同物）→ :97 `BackendWorkflowJob` 下挂 6 个（BackendCreateGroup:113、LabelNode:417、BackendSynchronizeQueues:481 等）。跨侧字段一致性靠 `backend_job_defs.py` Mixin 多继承（两侧共用同一 Mixin）。任务状态机 `src/utils/job/task.py:160` `TaskGroupStatus`（11 状态谓词），Task :925。

**消息中枢四级流水（L03）**。提交后作业的生命周期：kombu `Worker`（src/service/worker/worker.py:76）消费服务/后端双作业队列 → 需要集群执行的 BackendJob 经 websocket 下发 → `src/operator/backend_worker.py:53` `JobContext` 集群侧接管（:232 main）→ `src/operator/backend_listener.py`（1917 行）watch K8s pod/node/event 三路流回算 pod 状态机。`src/service/router/router.py:71` `RouterConnection` 是 backend↔client 的 WebSocket 婚介所；agent_service 是 backend 网关七条 WS 通道入口。API 入口 `src/service/core/workflow/workflow_service.py:341` `submit_workflow`（池配额+校验）。

**存储后端基类族（L01）**。数据面统一走 `src/lib/data/storage/client.py`（1435 行，37 方法）；`backends/common.py:99` `StorageBackend` 抽象基类（8 个 abstractmethod）+ StorageBackendType:40 枚举；`backends/backends.py:96` `Boto3Backend` 派生 Swift:227/S3:392/GS:631/TOS:756 四云后端，:873 `AzureBlobStorageBackend` 独立实现，:1030 `construct_storage_backend` 按 URI scheme 工厂化——**加新对象存储后端 = 继承 StorageBackend + 工厂注册**。

**MCP 工具层双基类（L04）**。`src/service/mcp/server.py:98` `create_mcp_server` 装配 FastMCP；`tool_registry.py:76` `TOOL_SPECS` 注册 26 个 `osmo_*` 工具（每个 ToolSpec 带只读/写/破坏性注解）；对外 schema 由 `tool_models.py:34` `ClosedToolModel`（`extra='forbid'`，对 Agent 严格闭集）与 :40 `ExtensibleUpstreamModel`（`extra='ignore'`，容忍上游加字段）双基类守住——**方向相反的两种宽容度是这层的核心设计**。提交路径纯函数核心在 `workflow_submission.py`。

**其余各层一句话**：节点验证三 validator（URL/LFS/资源）在 `src/operator/utils/node_validation_test/`（L05）；Go sidecar 四件——ctrl（控制面代理 ctrl.go:1211）、user、bootstrap_step、pkg/messages 消息协议（L06）；CLI 主力 `src/cli/workflow.py` 1654 行（L07）；UI 数据流=orval 契约管线（`export_openapi.py` 导 FastAPI 规范 → `openapi.json` → `lib/api/generated.ts` 12977 行客户端），观测三巨头 data-table/log-viewer/dag，workflows 详情页自带 DAG 渲染与 URL 同步可调面板（L08-L12）；Go 授权链 authz_sidecar（main.go:59 起 Envoy ext_authz gRPC）+ `src/utils/roles/action_registry.go` 把 REST 路径编译为语义动作。

## ⑤ 关键文件 TOP10

| # | 文件 | 一句话 |
|---|---|---|
| 1 | `src/utils/job/task.py` | 3043 行作业域核心：TaskGroupStatus 状态机(:160)+Task/TaskSpec 全模型 |
| 2 | `src/utils/job/jobs.py` | Job 三层继承体系与服务侧 12 个作业类的宿主 |
| 3 | `src/service/core/workflow/workflow_service.py` | API 心脏：submit_workflow(:341)/restart/cancel 与池配额 |
| 4 | `src/operator/backend_listener.py` | 1917 行集群状态回算：watch 三路流算 pod 状态机 |
| 5 | `src/lib/data/storage/client.py` | 1435 行统一存储客户端，全部数据进出通道 |
| 6 | `src/service/mcp/tool_registry.py` | 26 个 osmo_* 工具注册表(:76)，TOOL_REFERENCE.md 唯一事实源 |
| 7 | `src/cli/workflow.py` | 1654 行用户主入口：YAML 模板→submit→logs 全生命周期 |
| 8 | `src/runtime/cmd/ctrl/ctrl.go` | 作业 Pod 控制面代理（main:1211）：JWT 刷新/日志管道/会话 |
| 9 | `src/ui/src/lib/api/generated.ts` | orval 生成的 12977 行 API 客户端——UI 一切取数的源头 |
| 10 | `run/start_service.py` | bazel/kind 双模式总闸(:40)，本地起服第一入口 |

## ⑥ 新人最易踩的坑

1. **UI 认证/模拟层 dev-prod 双实现，Turbopack alias 静默切换**。`src/ui/next.config.ts:167` `turbopack.resolveAlias` 在 `NODE_ENV=production` 时把 7 个模块替换成生产桩——最关键 :202 `@/lib/auth/server` → `server.production`，另含 :185 `@/mocks/handlers`、:199 API 代理路由等。后果：只改 `server.ts` 认证逻辑，生产构建**不生效**，必须两份同改。:165 注释明确 webpack() 配置被 Turbopack 忽略；alias 匹配 import 说明符，源码必须用 `@/` 别名。
2. **Go module 根在 src/ 不在仓根**。`src/go.mod:1` `module go.corp.nvidia.com/osmo`，仓根没有 go.mod；import 路径 `go.corp.nvidia.com/osmo/...` 对应 `src/` 下物理目录。在仓根跑 `go build` 必失败，Go 工作立足 `src/`。
3. **Python 顶层是 namespace package**。src/cli、src/service、src/utils、src/lib、src/operator、src/scripts、src/ui 七个顶层目录都没有 `__init__.py`，import 一律 `from src.xxx import ...`（仓根为 pythonpath 根）——别因没有 `__init__.py` 就当死代码。
4. **BackendJob 同名双定义**。`jobs.py:164`（服务侧标记）与 `backend_jobs.py:70`（集群侧执行基类）同名不同物；跨侧字段对齐靠 `backend_job_defs.py` Mixin 多继承——加字段改 Mixin，改单边会序列化丢字段。
5. **Bazel 测试接线陷阱**：BUILD 只有 `go_library` 时相邻 `_test.go` 被静默丢弃（bazel coverage 报零增益），必须补 `go_test`；Python 同理要 `py_test()`（testbot 提示词里专门写死的教学点）。
6. **本地登录**：`--method=dev` 开发认证免 OAuth，别往生产路径硬套。
7. **调度依赖 KAI**：拓扑/NVL72 约束依赖 KIND 里 helm 装的 KAI scheduler（kind_utils.py:174），集群异常先查它。

## ⑦ 常见任务切入点

- **加一个作业类型**：`backend_job_defs.py` 定 Mixin 载荷 → `jobs.py` 加 `WorkflowJob`/`FrontendJob` 子类（服务侧入队）→ 需集群执行则在 `backend_jobs.py` 加对应 Backend 类（消费端）→ 补 BUILD。
- **加一个 MCP 工具**：`src/service/mcp/` 对应域模块写 `osmo_*` 函数（出参继承 `ClosedToolModel`，入参用 `tool_validation.py` 校验器）→ `tool_registry.py` 的 `TOOL_SPECS` 注册并选只读/写注解 → 更新 `docs/TOOL_REFERENCE.md`（唯一事实源，`docs/test_tool_reference.py` 对账）。
- **改 UI 看板**：页面在 `src/ui/src/app/(dashboard)/<域>/`，列表页改 `features/<域>/lib/*-columns.ts` 列配置 + `stores/*-table-store.ts`；取数走 `lib/api/adapter/hooks.ts`；**新端点先跑 `export_openapi.py` 再 orval 再生 generated.ts**，别手写 fetch。
- **改调度/资源逻辑**：`src/utils/job/topology.py`（拓扑约束）+ `kb_objects.py`（K8s 对象工厂）+ `src/service/core/config/helpers.py` 的 `update_backend_queues`（同步 KAI 调度器对象）。
- **加存储后端**：继承 `backends/common.py` 的 StorageBackend 补 8 个抽象方法 → `backends.py` 注册 scheme → `construct_storage_backend`:1030 工厂加分支。
- **跑端到端验证**：`run/e2e/` 脚本 + `cookbook/tutorials/`（hello_world 起步）；CI 冒烟看 `.github/workflows/oetf-kind.yaml`。

## ⑧ 进一步阅读

- **`projects/` 设计文档档案**——回答"系统为何长这样"：PROJ-147 operator 重构（Python+WebSocket vs Go+gRPC 的 k8s benchmark，operator 线 Go 化的决策依据）；PROJ-148 认证五篇（authz sidecar/资源-动作权限/用户管理三表）；PROJ-206 NVLink 拓扑感知调度（866 行）；PROJ-220 动态子池。模板 `_project-design-template.md`。
- **testbot = 完整的 LLM 自主测试生成流水线**（`src/scripts/testbot/`，值得专门一读——"用 AI agent 给大型仓持续补测试"的工程范本）：`pipeline.py` 编排**生成→独立评审→验证**三阶段循环；生成 agent 是 claude-code CLI 无头会话（pipeline.py:15 钉 `GENERATOR_CLI_VERSION='2.1.116'`，:73 npx 启动），评审与 PR 应答走 codex CLI、默认模型 `azure/openai/gpt-6-astra`（agent_runner.py:194，NVIDIA inference-api 端点 :205）；workflow 入参默认 `aws/anthropic/bedrock-claude-opus-5`（.github/workflows/testbot.yaml:39）——**生成与评审是两家不同引擎**。选标两级：criticality_scorer 静态打分 → select_targets_agent 子代理实读源码选标。`TESTBOT_PROMPT.md` 是五步流程契约；`guardrails.py` 以文件名模式硬约束"只准提交测试文件"；`verification.py` 独立跑 bazel/vitest + lcov 覆盖率映射回原始行。
- **治理文档**：AGENTS.md（28 节仓级协作宪法——Python/Go 编码标准与命名规则，**提交前必读**，对人和 AI agent 双重生效）；BUILD_AND_TEST.md（22 节容器化构建）；CONTRIBUTING.md（前置工具）；docs/ 用户指南。
- **图谱导览**：本仓 `.understand-anything/knowledge-graph.json`（16 层+14 步 tour）——按 tour t04→t06 走一遍"提交→队列→集群执行"是理解主干最快的路径。
