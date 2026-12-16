# 讲透 google/skills（Google 官方 Agent Skills 集）

> 上游：github.com/google/skills · 本地：/usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/google_skills @e8bad80c
> 形态：知识工程库——121 文件（108 md + 8 脚本 + 5 YAML 模板），24 个技能目录全部在 skills/cloud/ 下

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-13 | 仓内 `.understand-anything/knowledge-graph.json`：**141 节点 / 194 边 / 13 层 / 16 步 tour**，validator 0 issues 0 warnings，fingerprints 121 文件基线 @e8bad80c |
| ONBOARDING | ✅ | 本目录 `ONBOARDING.md`（8 节，15+ 锚全源码核实） |
| explain | ✅ | `explain/` 6 篇（不计空格 3756-4111 字符/篇，L 锚抽验 10/10 PASS） |

## 仓库一句话

Google 官方 agent skills 集：每个 `skills/cloud/<name>/` 是自包含技能包（SKILL.md 主文档+references 深度文档+scripts 工具三件套），`npx skills add google/skills` 安装。封闭治理（CONTRIBUTING.md:7 不接受外部 PR，须 Google 内部审批）。

## 图谱分层（13 层）

L01 根治理(2) · L02 Gemini API 能力(10) · L03 平台 API 双面(2) · L04 Agent Platform 管理文档面(12) · L05 调优工作流文档(6) · L06 可执行脚本层(29=8file+20fn+1req) · L07 GKE 全景(27 全仓最大) · L08 Cloud Run(7) · L09 数据库三兄弟同构(21) · L10 Firebase meta-skill(8) · L11 网络可观测(8) · L12 入门 recipe(3) · L13 WAF 六支柱(6)

## explain 索引

1. agent-platform-tuning/SKILL.md——全仓最长工作流文档（八步决策树+venv 前缀+GCS 预检）
2. skill_registry_ops.py——全仓最重可执行资产（十命令 CLI+技能自举）
3. gke-basics/SKILL.md——全仓最大技能的路由表架构（53 行调度 27 节点）
4. gemini-interactions-api/SKILL.md——平台数据面会话铁律（turn-scoped 参数）
5. gemini-api/SKILL.md——能力百科入口与 SDK 防漂移纪律
6. google-cloud-networking-observability/SKILL.md——反循环 agent 行为宪法（Results First）

## 源码级勘误（钉版）

1. **README.md:22 链接笔误**：Gemini Interactions API 行错链 `./skills/cloud/gemini-api`，正确目录 `gemini-interactions-api/`
2. **目录单数不一致**：google-cloud-recipe-onboarding 用 `reference/`（全仓其余皆 `references/`）
3. **1P 内部文档外溢**：agent-platform-deploy/references/copy_deploy_guide.md:3 自述 1P 专用、以 Google 内部 Eng 为主语（prod/staging+P4SA 内部流程）
4. **仓外技能引用**：SKILL frontmatter 引用 vertex-deploy/agent-platform-eval/agent-platform-endpoint-management 等本仓不存在的内部技能池成员
5. **零 imports 边是事实非盲区**：8 脚本全部只依赖外部包（stdlib+google-auth+requests 等），技能包刻意零代码耦合
6. **README:50 与 CONTRIBUTING.md:7 口径差**：welcome contributions vs 不接受 PR，严格口径以 CONTRIBUTING 为准

## 本仓三大 agent 行为设计模式（跨技能总结）

- **Tier R/M/D 安全分级**（deploy:25 等）：只读免确认/变更需确认/删除打字确认——治"干太多"
- **turn-scoped 参数**（interactions:18）：每轮重传 tools/system_instruction——治"记不住"
- **Results First 反循环**（networking:9）：2 次探索预算+禁二次验证+禁自造脚本——治"查不停"
