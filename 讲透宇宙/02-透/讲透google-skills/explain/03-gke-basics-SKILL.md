# 03 · gke-basics/SKILL.md——全仓最大技能的路由表架构

## 角色定位

`skills/cloud/gke-basics/SKILL.md`（53 行正文）是全仓最大技能 gke-basics 的调度中枢。这个技能共 27 个图谱节点：1 篇 SKILL.md + 21 篇 references + 5 个 assets YAML 模板，覆盖从建集群到备份容灾的 GKE 全生命周期。53 行的主文档本身几乎不含 GKE 知识——它是一张精确的路由表加一组 Quick Start 命令，把海量知识按触发关键词分派到 21 篇深度文档，是"渐进披露"设计最极端的样本：SKILL.md 常驻上下文，references 按需加载。

## 内部结构

frontmatter 是全仓唯一带 license/metadata 的（L3 `license: Apache-2.0`、L4-6 metadata 含 author/version "1.0.0"），description 用一大段 WHEN 子句枚举全部触发场景（create cluster/provision GKE environment/design GKE networking/...）。正文三块：定位声明（默认 golden path Autopilot 配置，指向 gke-golden-path.md）；Quick Start 四命令（启 API→create-auto 建集群→get-credentials→部署 hello-server）；Reference Directory 路由表（L29 起）——每行"Scenario | Trigger Keywords | Reference"，规则是 "Prefer the most specific match; if ambiguous, ask the user to clarify"，覆盖 core-concepts/golden-path/cluster-creation/networking/security/scaling/observability/reliability/storage/upgrades/backup-dr/batch-hpc/inference/cost/multitenancy/compute-classes/app-onboarding/iac/client-library/cli-reference/mcp-usage 二十一行。兜底指令在 L53：references 找不到的产品信息用 Developer Knowledge MCP 的 `search_documents` 工具。

## 外部连接

向下：21 篇 references 与 5 个 assets 模板（golden-path-autopilot.yaml 集群基线、hpa/vpa-example.yaml、workload-identity-pod.yaml、default-deny-netpol.yaml），文档与模板双向引用（gke-cluster-creation.md 的生产模板与 assets/golden-path-autopilot.yaml 完全对齐）。向上：README 技能清单收录。横向：与 cloud-run-basics 构成"容器运行时"知识双仓；cli-reference.md 确立 MCP>gcloud>kubectl 三级工具优先序并回指 mcp-usage.md 的 23 个 MCP 工具目录（READ/MUTATE/DESTRUCTIVE 三档标注）。

## 数据流

用户提问 → SKILL.md 常驻 → 关键词命中路由表某行（如 "private cluster, VPC" → networking；"Workload Identity, RBAC" → security）→ 加载对应 reference 深读 → 引用 assets 模板落地（如 gke-scaling.md 指向 hpa-example.yaml/vpa-example.yaml，gke-security.md 指向 default-deny-netpol.yaml）→ 需要真实操作时按 cli-reference.md 的工具优先序选 MCP 工具或 gcloud/kubectl 命令。歧义关键词（同时命中多行）触发向用户澄清而非自行猜测。

## 设计决策

三个决策：其一，**路由表而非长文**——把 27 节点知识压进 53 行主文档，上下文成本与知识量解耦，这是 agent skills 生态对抗上下文爆炸的核心手法；其二，**最具体匹配优先+歧义必问**，路由错误的代价（加载错文档答错题）被显式规则兜住；其三，**MCP 兜底**——静态 references 覆盖不到的动态产品信息交给 Developer Knowledge MCP 的 search_documents（L53），静态知识与动态检索的边界清晰。frontmatter 加 license/metadata 也预示 SKILL.md 规范正在向包管理元数据演进。

## 新人提示

把这份 SKILL 当目录页用，别当知识文档读。找 GKE 答案的正确路径：先拿关键词查 L29 路由表 → 进 reference 深读 → 要模板去 assets/。黄金路径（gke-golden-path.md 的 Always-Apply Defaults 表 L26 起）是理解本技能价值观的钥匙——生产默认值先行，偏离须显式警示。注意全技能只有 SKILL.md 带 frontmatter license 字段，其余 references 皆裸 markdown。要做 GKE 推理（GPU/TPU）直接进 gke-inference.md 的 GIQ 三步流，路由表里 "GKE inference" 行直达。
