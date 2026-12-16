# google/skills 新人导览（ONBOARDING）

> 图谱：141 节点 / 194 边 / 13 层 / 16 步 tour · 121 文件 · fingerprints 基线 @e8bad80c
> 定位：Google 官方 Agent Skills 集——把 Google Cloud 与 Gemini 平台知识格式化为 agent 可加载的 SKILL.md 包。

## 1. 一句话定位

这是 Google 官方的 agent skills 仓库：每个 `skills/cloud/<name>/` 目录是一个自包含技能包，由 `SKILL.md` 主文档（agent 的"系统提示词片段"+路由表）+ `references/` 深度文档（按需加载）+ `scripts/` 可执行工具（可选）三件套构成，用 `npx skills add google/skills` 安装（`README.md:13`）。它不是代码库而是**知识工程库**：121 个文件里 108 个是 markdown，仅 8 个脚本+5 个 YAML 模板可执行。

## 2. 仓库形态与治理

- **单一主题目录**：本 clone 只有 `skills/cloud/` 一个大类 24 个技能目录（根目录 `README.md`+`CONTRIBUTING.md`+`LICENSE`）。上游 README 列出的 Firebase 等更多技能实际分家在独立仓（`firebase-basics/references/additional-skills.md` 索引了上游 `firebase/agent-skills` 生态十余个技能）。
- **封闭治理**：`CONTRIBUTING.md:7` 明确 "we are not accepting external pull requests"——所有 skill 须经 Google 内部验证审批流程；外部只能报 issue 或 fork 改造。这与 README:50 "We welcome contributions" 的温和措辞形成口径差，以 CONTRIBUTING 为准。
- **体积分布极不均**：gke-basics 一个技能 27 节点（21 篇 references+5 个 assets YAML），而 gemini-agents-api/gemini-interactions-api 等 6 个技能只有单篇 SKILL.md。

## 3. skill 包解剖：三件套契约

以 `agent-platform-deploy` 为例：

1. **SKILL.md**：YAML frontmatter（name+description，description 即 agent 的触发条件与负向边界）+ 正文工作流。deploy 的 frontmatter 写明 "Don't use for public Vertex AI deployments (use the `vertex-deploy` skill)"（`agent-platform-deploy/SKILL.md:11`）——注意 `vertex-deploy`、`agent-platform-eval`、`agent-platform-endpoint-management` 等被引用的兄弟技能**不在本仓**，说明 Google 内部技能池远大于此仓公开部分。
2. **references/**：SKILL.md 用路由表按需分派，防上下文爆炸。gke-basics 是范本：21 行触发关键词→reference 映射表，"Prefer the most specific match; if ambiguous, ask the user"（`gke-basics/SKILL.md:29` 起）。
3. **scripts/**：可执行工具，SKILL.md 规定调用契约。skill-registry 技能强制"先跑 `validate_env.py` 校验 `GCP_PROJECT_ID`/`GCP_LOCATION`"（`validate_env.py:9-13`，缺失即 `sys.exit(1)`）。

## 4. 核心子系统（对应图谱 13 层）

- **Gemini API 能力层（L02）**：`gemini-api` 九篇 references 按能力分派——结构化输出/函数调用/grounding、嵌入（文本图像视频同空间）、Live API 实时流、Veo/Imagen 媒体生成、安全阈值。SKILL.md 统一强制 `google-genai` SDK 并禁用三大 legacy SDK。
- **平台 API 双面（L03）**：`gemini-agents-api`（控制面：agent 资源 CRUD、挂载技能到 `/.agent/skills`）与 `gemini-interactions-api`（数据面：有状态会话）。后者的铁律是 "Parameters are turn-scoped. They MUST be passed with each interaction request"（`gemini-interactions-api/SKILL.md:18`），续状态用 `previous_interaction_id`（:121）。
- **Agent Platform 管理面（L04-L05）**：deploy/prompt-management/rag-engine-management/tuning-management/skill-registry 五技能+调优八步工作流文档。调优 SKILL 是全仓最长文档之一：决策树从"模型类别确认"起步（`agent-platform-tuning/SKILL.md:20`），提交前强制 `gcloud storage ls $DATASET_URI` 验证数据集存在（:286）。
- **可执行工具层（L06）**：全仓仅有的代码。核心是 `skill_registry_ops.py`（372 行，十命令 CLI 直连 v1beta1 REST：`skill_registry_ops.py:34`；upload 把目录现场 zip+base64 进 `zippedFilesystem` 字段：:61）与调优五脚本（`calculate_cost.py` 内置 14 模型价目表：:12-25；`tune_open_model.py` 提交作业并打 `mg-source` 溯源 label）。
- **GKE 全景（L07）**：最大技能，灵魂是"黄金路径"——`gke-golden-path.md:26` 的 Always-Apply Defaults 表定义二十余项生产默认值（私有节点+Secret Manager 120s 轮换+双关 insecure RBAC），配套 `assets/golden-path-autopilot.yaml` 可直接落地的集群基线与 hpa/vpa/netpol 模板。
- **产品 basics 矩阵（L08-L10）**：AlloyDB/BigQuery/Cloud SQL 严格同构——每产品六篇 references（cli/client-library/core-concepts/iac/iam-security/mcp），"产品×访问面"矩阵；Cloud Run 同构加 job/worker pool；Firebase 是 meta-skill（第一条前置=先装技能集本身）。
- **可观测与引导层（L11-L12）**：网络可观测技能的 "🛑 Core Directive: Results First"（`google-cloud-networking-observability/SKILL.md:9`）限定 agent 最多 2 次探索查询即出结果、禁二次验证循环——agent 行为约束设计的教科书；recipe 双技能用五问/四问澄清做问答式引导。
- **WAF 六支柱（L13）**：Google Cloud Well-Architected Framework 六维（成本/运营/性能/可靠性/安全/可持续）各一个 SKILL，统一"原则+产品矩阵+十问评估+验证清单"结构。

## 5. 数据流与调用关系

图谱 194 条边的构成：`documents` 113 条（SKILL.md→references 收录，skill 包内的知识分派主干）+ `related` 35 条（跨文档主题关联，如 gke-security→default-deny-netpol.yaml）+ `exports/contains` 40 条（脚本→函数）+ `configures` 6 条（assets YAML→其配置的 GKE 组件）。**零 `imports` 边是事实非盲区**：8 个脚本全部只 import stdlib+`google-auth`+`requests`/`google-cloud-aiplatform` 等外部包（`skill_registry_ops.py:3-13` 实证），技能包之间刻意零代码耦合——每个 skill 是自包含的，可单独安装卸载，这是 skills 生态的包独立性设计约束。典型数据流两条：① 调优线 prepare_dataset.py（本地数据→GCS JSONL）→ tune_open_model.py（提交）→ monitor_tuning_job.py（轮询四终态）→ deploy 技能（部署）；② registry 线 validate_env.py（预检）→ skill_registry_ops.py upload/search/monitor（REST+LRO 轮询）。

## 6. 设计哲学

1. **渐进披露**：SKILL.md 只放决策树与路由表，重知识全部下沉 references——上下文预算友好，agent 按需读。
2. **安全分级前置**：Tier R（只读免确认）/Tier M（变更需确认）/Tier D（删除需打字确认）三级护栏在 deploy/prompt-management/tuning-management 统一出现（`agent-platform-deploy/SKILL.md:25` 起 "Safety & Confirmation Tiers (CRITICAL)"）；prompt-management 还规定确认弹窗必须纯文本+立即停止执行，防模拟 harness 自动回复死循环（`references/create.md`）。
3. **默认值工程**：GKE 黄金路径把"生产级配置"固化为 Always-Apply 默认值+少量 customer-configurable 项，agent 不从零决策而是从基线偏移。
4. **官方 MCP 优先**：多个技能给出 MCP>gcloud>kubectl 式工具优先序（`gke-basics/references/cli-reference.md`），远程 MCP server 工具按 READ/MUTATE/DESTRUCTIVE 标注——工具选择本身也被文档化。

## 7. 新人上手路径（对应 tour 16 步）

1. 读 `README.md`+`CONTRIBUTING.md` 认识形态与治理（tour S01）；
2. 用 agent-platform-deploy 拆一个 skill 包三件套（S02）+ 读 Tier 分级（S03）；
3. 走调优线：tuning SKILL 八步树→五脚本→skill-registry 自举（S04-S07）；
4. 走知识线：gemini-api 九篇→平台 API 双面（S08-S09）；
5. 走最大技能 gke-basics 的路由表与黄金路径（S10-S11）；
6. 收尾看产品矩阵同构性、Firebase meta-skill、可观测反循环与 WAF（S12-S16）。

## 8. 已知坑与勘误（源码实证）

1. **README Interactions 链接笔误**：`README.md:22` "Gemini Interactions API" 链接指向 `./skills/cloud/gemini-api`，正确目录是 `skills/cloud/gemini-interactions-api/`（L23 的 Managed Agents 链接才是对的）。
2. **目录名单数不一致**：recipe-onboarding 用单数 `reference/`（其余全仓皆 `references/`），ls 实证仅含 google-cloud-setup.md——写路由或工具时按实际目录名。
3. **1P 内部向文档混入公开仓**：`agent-platform-deploy/references/copy_deploy_guide.md:3-4` 自述 "specifically designed for 1P (First-Party) Tuned Models"，正文以 "Eng need to..."（Google 内部工程师）为主语，走 prod/staging 双形态与 P4SA 跨项目绑定——外部用户基本用不上，属内部流程外溢。
4. **仓外技能引用**：多个 SKILL frontmatter 引用 `vertex-deploy`/`agent-platform-eval`/`agent-platform-endpoint-management` 等本仓不存在的技能，负向路由指向未公开的内部技能池。
5. **零 imports 是设计不是缺失**：技能包间无代码依赖，所有脚本只依赖外部包；图谱 related/documents 边承载全部知识关联。
6. **README 与 CONTRIBUTING 口径差**：README:50 "We welcome contributions" vs CONTRIBUTING.md:7 "not accepting external pull requests"——严格口径以后者为准。

（完 · 2026-11 图谱全链 · anchors 已逐一源码核实）
