# 讲透 OSMO

> NVIDIA OSMO（Physical AI 作业编排系统）知识库。NVIDIA org 638 仓 understand 队列产物（2026-11-19，kylin-fusion-search 会话认领）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ 3168 节点 / 7142 边 / 16 层 / 14 步 tour，双 validator 0 issues，fingerprints 977 文件基线@13b2d981（图谱在仓内 `.understand-anything/knowledge-graph.json`）——**会话第三大图谱** |
| ONBOARDING | ✅ 8730 不计空格字符 8 节 27 锚（主会话抽验 3/3 行级命中）`onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇双组合计 **55176 字符 435 锚**（组 1 核心链路 28418/233 抽验 8/8 + 组 2 外围特色 26758/202——worker 中断后 SendMessage 复活续写零重做；主会话抽验 07 双引擎三锚/08 envoy 两锚全中）`explain/` |

## 仓库一句话

NVIDIA Physical AI 作业编排系统：GR00T/Isaac 系（Isaac Lab/Sim/ROS/Dexterity）底座——管数千 GPU 时的训练/仿真作业编排，production-grade（官方口径 thousands of GPU-hours daily）。五域：**Python lib+CLI 主干**（存储后端基类族/workflow 引擎/18 作业类）+ **Python service**（core 认证+MCP 工具层）+ **Go sidecar 双件**（runtime InputOutput 五实现/authz=Envoy ext_authz gRPC）+ **TS UI 看板** + **testbot**（LLM 自主测试生成流水线）。

## 勘误与甄别清单（源码级实证）

1. **src/lib 与 src/cli 实为 Python 非 Go**（任务书/直觉双错——组 1 写手源码实证纠偏；Go 只在 sidecar 双件+bootstrap_step）。**⚠️ 外部简介若称「Go 系统」均为口径错误**：Go 只覆盖 sidecar，编排主干是 Python。
2. **Job 作业类=18 非 16**（服务侧 jobs.py 12 + 集群侧 backend_jobs.py 6——onboard 写手全量核实，任务书 16 被纠正）。
3. **testbot 双引擎完整口径**（onboard 轮钉版）：生成=**claude-code CLI 2.1.116**（pipeline.py:15）；评审/应答=**codex CLI** 默认 `azure/openai/gpt-6-astra`（agent_runner.py:194）；workflow 入参默认 `bedrock-claude-opus-5`（testbot.yaml:39）——「NVIDIA 用 Claude Code 做生产 CI」的完整证据链。
4. **Go module=go.corp.nvidia.com/osmo 且 module 根=src/**（import 路径无 /src 段——任务书 github.com/nvidia/osmo 前缀被源码推翻；go.mod:1 实证）。
5. **七个 Python 顶层目录无 `__init__.py`**（namespace package）——指向它们的 import 边是悬空中转（多符号展开直连后丢弃）。
6. **认证层 dev/prod 双实现**：开发版 server.ts 经 next.config.ts **7 条 Turbopack resolveAlias** 在生产构建整体替换（server.production/mock-provider 等一族）。
7. **scanner 977 清单遗漏两文件**（盘上真实被依赖）：status-metadata.generated.ts（5 边）+mock-provider.tsx（1 边）——主会话补录最小节点。
8. **PROJ-148 文档↔代码直连**：user-management 设计文档自述已实现于 auth_service.py（documents 边）。
9. **truststore 动机钉版**：Python3.14 X.509 严格校验拒 microk8s 自签 CA（requirements.txt 注释）+setuptools CVE-2026-59890 安全底线。
10. **run/minimal=CI 冒烟形态**：全家桶单副本+内嵌 postgres/redis/localstack，authz/oauth2Proxy 全关；debian 锁双口径（运行时 19 包/dev_builder 133 包）。
11. config_service 的数据库版配置历史 API 已退役（_reject_config_history 家族全 4xx）。
12. SUPPORT.md 为 0 字节空占位；`run.e2e.e2e_client` 悬空导入（全仓不存在，不建边）。

## 语言盲区钉版（供后续混合仓复用）

- **Python 多符号/裸子模块导入展开=scanner 盲区**：`from src.x import a,b,c`（四批补 223+84+50+2=359 条）——AST 全量重扫+`src.` 前缀从仓根解析
- **TS importMap 质量好**（UI 段零差异）；Go 跨模块按 go.mod module 归一化（本仓 0 修正实证 scanner Go 侧可靠）
- 外部库名与仓内文件同名（yaml.py）自环两现——甄别剔
- 生成代码（*.generated.ts/OpenAPI 客户端）仅 file 节点（generated.ts 12977 行先例）

## 工程坑钉版（本仓三新条）

- **正件+part 混排 merge 陷阱**（KCCL slug 坑近亲）：`batch-N.json` 与 `batch-N-part-2.json` 并存时 merge 忽略正件——补录必须并入正件
- **网络盘读缓存竞态**（/usr-data）：同脚本同数据两次异果（幽灵悬空）——以 merge 工具输出为权威
- validator 对补录节点要求 tags 字段（missing tags=issue）
