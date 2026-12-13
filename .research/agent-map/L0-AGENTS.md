# Workspace AGENTS.md（智能体内建知识 · L0 地图）

> 2026-12-01 重写。**真值源**：`work4ai/.research/agent-map/inventory-2026-12.tsv`（本表由其派生，数字不手写；编辑源 `work4ai/.research/agent-map/L0-AGENTS.md`，根文件为部署副本）。
> 完整账本（墓碑 / JSON 卡 / 合并清单）：`work4ai/本地仓库全景-Cworkspace迭代索引.md`（v2 升级中）。
> 旧档 `project-doc.md`（2026-06，49 项目口径）已过期，仅作考古。

## PEAS（这个 workspace 对智能体意味着什么）

- **P 性能度量**：用户目标达成 = 验证命令 exit 0（构建 / 测试 / 链检），不采信 agent 自述；知识须能在「本地图 + 一次检索」内定位。
- **E 环境**：`C:\workspace` 55 条目（A 自有 AI/研究 16 · B 自有知识库 15 · C 外部参考 14 · D 基建 3 · E 非资产 7；2026-12-01 物理收编 ③ 后，原 67）+ **hub `work4ai/`** + 远端 13 节点（沐曦 MACA，资产库只读）+ 用户本人（多会话并行）。
- **A 执行器**：文件读写 · git · shell（Git Bash；PS5.1 无 `&&`）· `work4ai/remote/` 脚本 · MCP（免费：context7 / arxiv / semantic-scholar / deepwiki / hf；zhipu-tools 兜底）。
- **S 传感器**：文件读取 · AGENTS.md / CLAUDE.md 自动加载（本文件 = L0）· `<repo>/PROGRESS.md` → `DECISIONS.md` · `work4ai/.agent/MEMORY.md` · `git log` · 验证脚本输出。

## 冷热标记（智能体默认只读 🔥；🌤 任务相关才进；❄️ 默认不存在）

🔥 索引 / 决策 / PROGRESS / 可运行代码 / 验证脚本 · 🌤 知识正文仓，按任务进入 · ❄️ 考古 / 镜像 / 设备数据 / 环境 / 空目录。

## 硬约束（红线，2026-10 起）

1. 【模型预算】2027-01-15 前所有配置不得添加或使用「智谱 coding plan max」之外的大模型调用；优先本地 / 免费 MCP 链路，付费调用前必须停下询问用户。
2. 【完成判定】完成 = 可执行验证证据（命令 / 测试通过），不采信 agent 自述；生成者与评估者分离。
3. 【WIP=1】任何时刻一个任务进行中；禁止「顺便」式修改；端到端验证通过才开下一个。
4. 【状态落盘】跨会话状态必须写 PROGRESS.md / DECISIONS.md；验证不通过不 commit。
5. 【会话退出五检】构建通过 / 测试通过 / 进度已记录 / 临时工件已清理 / 启动路径可用。
6. 【备份】`model-v2/` 必须保持 git 仓库（每次收官 commit）；大产出落盘即 `git add`（2026-09-24 rl-v2 整目录清空事故教训）。
7. 全部 agent 工作规则见唯一权威来源：`harness-meta/META-RULES.md`（**R1-R64**，按需展开）。

## 会话纪律

- 上班：读目标项目 PROGRESS.md → DECISIONS.md → 跑验证 → 继续。
- 下班：更新 PROGRESS/DECISIONS → 清理临时工件 → 提交。
- 失败先归因 harness 五层（任务规范 / 上下文 / 环境 / 验证 / 状态），最后才考虑换模型。

## hub

| 条目 | 一句话 | 冷热 | 入口 |
|---|---|---|---|
| `work4ai/` | AI 学习知识库：64 讲透宇宙（五幕）+ 用例库 279 仓 + 前沿与媒体 + 视角库；方法论 hub，全 workspace 唯一在 git 公开仓 | 🔥 | `work4ai/AGENTS.md`（L1）→ `work4ai/README.md`（857 行目录，按节进） |

## 55 条目表（2026-12-01 盘点 · 文件数为 git 跟踪+未跟踪或封顶抽样 · 状态按末次提交 ≤30 天活跃）

### A · 自有 AI / 研究项目（16）

| 条目 | 一句话 | 冷热 | 状态 | 入口 |
|---|---|---|---|---|
| `ai/` | **数学专业文库全量分析**（`ai/math-lib/`：3,556 本数字化书，74 本 L2 完工 176 万字，10 线并行 agent，2026-11-28 用户暂停）+ agentic-rl-platform + aima；47.6 万文件 = 书页级 OCR/校验产物（❄️ **勿遍历**，只按书进）+ 两 venv | 🔥 | 活跃 11-29 | `math-lib/PROGRESS.md`（在飞断点 / 派发队列 3,471）→ `ai/PROGRESS.md` |
| `rl/` | RL 研究域 v1：DRL 导航复现 / awesome-RLHF·RLVR 深读 / agent-tools-research；已被 rl-v2 接棒 | 🌤 | 冻结 09-27 | `RESOURCE_INDEX.md`（有 AGENTS.md） |
| `rl-v2/` | RL 研究域 v2（当前主战场）：cuda-lab / 论文深读 / paper-v3-plan；含 09-24 清空事故档案 | 🔥 | 冻结(未提交) 10-17 | `INDEX.md` → `PROGRESS.md` |
| `model/` | 模型项目总览（2026-09-28 v2 线合流后） | 🌤 | 冻结 09-29 | `README.md` |
| `model-v2/` | 模型项目 v2 线（红线 6：必须保持 git） | 🔥 | 冻结 09-29 | `README.md` |
| `ai-os/` | AI 平台 11 子项目总壳（agent / face / firecrawl / inference-engine / jiuyuan / llama.cpp / ocr / sglang / vllm / phytium-perf-kit） | 🌤 | 冻结 07-29 | `ai-os/AGENTS.md`（L1） |
| `aiplugin-starkylin/` | Android AI 插件系统（Kotlin/AIDL）；4.1 GB 含构建产物；顶层与 ai-os 内双份待核 | 🌤 | 冻结 07-27 | `README.md` |
| `agent-guide/` | AI Agent 开发者指南（3,496 文件） | 🌤 | 冻结 07-26 | `README.md` |
| `AI基础设施研究/` | AI 基础设施研究（38 文件） | 🌤 | 冻结 10-29 | `README.md` |
| `AI编译器研究/` | AI 编译器研究（3,702 文件） | 🌤 | 冻结 10-29 | `README.md` |
| `AI学习路线_深度版/` | AI 学习路线·深度版（15 文件） | 🌤 | 冻结 10-29 | `README.md` |
| `Paper2Agent/` | 论文→AI Agent 转化框架（外部克隆，76 文件） | ❄️ | 冻结 09-17 | `README.md` |
| `agi-venture/` | AGI 技能→财富路线图骨架 | 🌤 | 冻结 07-29 | `README.md` |
| `ai-atlas/` | AI 学习与应用全景图（447 md，统计口径混乱） | 🌤 | 冻结(未提交) 07-14 | `README.md` |
| `ai-os-dd/` | AI×OS 尽调：78 创新点矩阵 + M1–M102 深潜篇 | 🌤 | 冻结(未提交) 07-22 | `00-executive-summary.md` |
| `ai-lab-landscape/` | 全球 AI 实验室全景（155 篇档案 + CSRankings CSV） | 🌤 | 冻结 07-27 | `README.md` |

### B · 自有知识库（15）

| 条目 | 一句话 | 冷热 | 状态 | 入口 |
|---|---|---|---|---|
| `math/` | math 域：Lean4 / Mathlib4 / 路线图（活跃） | 🔥 | 活跃 11-24 | `README.md` |
| `harness-meta/` | Agent 工作元规则唯一权威源 | 🔥 | 冻结 09-22 | `META-RULES.md` |
| `essence/` | 全机学习内容直觉化流水线（essence 技能方法论真值源） | 🌤 | 活跃 11-17 | `METHOD.md` |
| `growth-hub/` | 个人成长知识库（L1–L4 可验证架构；曾吞并 csdiy） | 🌤 | 冻结(未提交) 07-16 | `README.md` |
| `gongwen-mastery/` | 公文·申论·遴选知识库（实测 121 万字 < 宣称） | ❄️ | 冻结(未提交) 07-26 | `README.md` |
| `master-equivalent/` | 同等学力申硕备考（闪卡 / 模拟卷流水线） | 🌤 | 活跃 11-15 | `README.md`（`exam/` 内同名子目录待核是否副本） |
| `exam/` | 考试波次评估报告 + `master-equivalent/` | 🌤 | 冻结 10-29 | `exam-wave-22-eval-report.md` |
| `sci/` | 科研技能学习库 | 🌤 | 冻结 10-29 | `README.md` |
| `sci-os/` | sci-os（128 文件） | 🌤 | 冻结 10-28 | `README.md` |
| `政治/` | 73 本 PDF 书库（版权，不入库） | ❄️ | 冻结 07-27 | — |
| `社科/` | 社科·认知与自我实现 | 🌤 | 冻结 09-08 | `README.md` |
| `自然科学/` | 自然科学·理解世界与科学认知 | 🌤 | 冻结 07-27 | `README.md` |
| `k8s/` | CNCF Landscape 知识库（本地镜像，2.5 万文件） | 🌤 | 冻结(未提交) 09-29 | `README.md` → `PROGRESS.md` |
| `network-private/` | network 仓 2026-12-13 清除后的本地留存（知识本体已入 `work4ai/network-systems/`）：语料库 7 GB（RFC 全量 + 顶会 PDF，版权不入库）· 未发表研究项目（`network-private/sys1-decision-plane/`，独立 git）· 源仓全史 bundle | ❄️ | 冻结 12-13 | `README.md` |
| `hpc/` | Hyperscan 原理详解 + 知识图谱 | 🌤 | 冻结 10-29 | `Hyperscan-原理详解.md` |

### C · 外部参考（14）

| 条目 | 一句话 | 冷热 | 状态 | 入口 |
|---|---|---|---|---|
| `Foundations-of-LLMs/` | 浙大《大模型基础》教材快照 + 论文列表 | 🌤 | 冻结 10-31 | `README.md` |
| `mips-sim/` | 63 章自著 CPU 教材 + 100 视角库（C 层 A 级遗珠，有未提交） | 🌤 | 冻结(未提交) 07-04 | `README.md` |
| `aima-experiments/` | AIMA 算法实验（活跃，2026-11） | 🌤 | 活跃 11-29 | `README.md` |
| `图形学/` | gltut + stb 外部代码 | 🌤 | 冻结 09-02 | `gltut/` |
| `compute-network/` | bpf-developer-tutorial + wireshark 外部教程 | 🌤 | 冻结 10-11 | `bpf-developer-tutorial/` |
| `CNTK/` | 微软第一代 DL 框架「败者标本」（1.5 GB，2022 止） | ❄️ | 冻结 2022 | `README` |
| `cracking-the-data-science-interview/` | DS 面试题卡（2019–20） | ❄️ | 活跃 11-03 | `README.md` |
| `earthly/` | 构建工具克隆（2024 止） | ❄️ | 冻结 2024 | `README` |
| `gluon-api/` | Gluon API 规范（2018 止） | ❄️ | 冻结 2018 | — |
| `tvm-test/` | TVM 实验（2 文件，NumPy 2.0 不兼容） | ❄️ | 冻结 2025-02 | — |
| `kylinos/` | 麒麟 OS 114+ 项目源（2 万+ 文件） | ❄️ | 冻结 2025-04 | — |
| `phytium/` | 飞腾 ARM 平台 SDK（1.4 GB） | ❄️ | 冻结 2025-09 | — |
| `jetbra/` | 第三方工具（31 文件，2024 止） | ❄️ | 冻结 2024 | — |
| `qiubaiying.github.io/` | 博客主题克隆（Jekyll，2022） | ❄️ | 冻结(未提交) 2022 | — |

### D · 基建 / 工具 / 环境（3）

| 条目 | 一句话 | 冷热 | 状态 | 入口 |
|---|---|---|---|---|
| `tools/` | Lean 4.33.1 Windows 独立工具链（仓库外；单文件编译无 Mathlib） | 🔥 | 冻结 09-06 | `lean-4.33.1-windows/` |
| `android-os/` | AOSP NNAPI/ML 源（环境，2 万+ 文件） | ❄️ | 冻结 2025-09 | — |
| `gpu/` | 空目录 | ❄️ | 冻结 01-26 | — |

### E · 非资产（7 · 默认不存在）

| 条目 | 说明 |
|---|---|
| `_archive-2026-12/` | 隔离区（2026-12-01 物理收编 ③ Tier S2）：内含 conda.html 66 MB · storyshi.ab · opencode-upgrade-2026-07-25.md · project-doc.md（过期旧档，另有 git 备份）+ README（含 md5 与恢复命令）；用户确认后 `rm -rf` |
| 缓存 / 系统 ×3 | `.mcp-data/` `.pytest_cache/` `ProgramData/` |
| `AGENTS.md` | 本文件（L0） |
| `诚泰--工程部/` | 工作业务数据（物资清单 xlsx 等，**不入库**） |
| `script-tools/` | 3 散文件（2 篇数学文章 + 1 脚本） |

> 已清理（2026-12-01，账本 `work4ai/.research/agent-map/consolidation-ledger.md`）：9 个空目录 `analytics/ collaboration/ codegen/ cache/ custom-templates/ android-battery/ android-logs/ android-performance/ android-screenshots/`（2026-06-06 脚手架残骸，`rmdir`，恢复 = `mkdir`）。

## 已不存在（旧档幽灵清单 · 旧档本身已入隔离区 `_archive-2026-12/project-doc.md`）

`linux/` `llvm/` `rust-work/` `leemiracle/` `trending-repos/` `learning/` `Machine-Learning-Interviews/` `SatellinkALG/` `fastisslow/` 等 2026-06 旧档条目已不在顶层；已知 `trending-repos → work4ai/code-projects/GitHub热门仓分析/`，其余去向见 `work4ai/本地仓库全景` 附录（v2 待补，**查无实据标 [不确定]**）。

`network/`（2026-09-23～12-13，网络 / Unix 系统知识体系）已于 2026-12-13 **完整收编后删除**：知识本体 → `work4ai/network-systems/` + `讲透宇宙/01-学/…/讲透计算机网络/`；语料 / 未发表研究 / 全史 bundle → `network-private/`（账本 `work4ai/PROGRESS.md` 2026-12 批）。

## L1 清单状态

已有 `AGENTS.md`：`work4ai/`（2026-12-01 修正）· `ai-os/` · `rl/`。其余 A/B 层仓待铺（≤100 行：目的 / 何时进入 / 入口 / 冷热 / 状态）。
