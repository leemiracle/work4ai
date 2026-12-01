# GitHub 生态索引（awesome 全集 + topic 骨架 + 对接讲透宇宙）· 设计

> 日期：2026-12-01 · 分支：`feature/github-eco-index`（自 `feature/math-universe` @ edcc35b91 切出）
> 状态：已实施 2026-12-01（分支 feature/github-eco-index，提交 e1d17d85e…终审修复提交——即含本状态行的那个提交，`git log -1 --format=%h -- "docs/superpowers/specs/2026-12-01-GitHub生态索引-design.md"` 可查）；合并 origin/main 待用户执行（main 已重组讲透宇宙/，见 R27/R28）
> 设计四节已逐节获批（第 1-2 节用户明确确认；第 3-4 节依"自动继续"纪律按合理默认推进，假设已标注）；实施与设计的差异见 §11 勘误

---

## 1. 背景与动机

用户诉求（2026-12-01）："融入 github.com 的所有 topics 以及所有 awesome 类所有的内容等等，作为索引。以及提高自己个人能力。"

仓库现状：
- `透视GitHub-{AI,LLM,Harness}高星仓库全景.md` 三份是**高星仓库**的生态观测锚点（topic:ai ≥11K★ 279 仓 / topic:llm 240 仓 / topic:harness 37 仓），按赛道归类并对接讲透系列。
- `前沿与媒体/` 112 份专题 + `00-角色 × 专题推荐矩阵`（角色 → 必读 ⭐ → 进阶 → 选读）是现有的"按角色分流学习"机制；`102-HuggingFace生态全景`（467 库分类 × 对接各系列 × 覆盖热力图 × 缺口清单）是"生态全景对接仓库"的直接先例。
- 全仓 203 处 "awesome" 散落在 68 个深读卡里，**没有**任何专门的 awesome 索引或 topic 索引。

实测约束（2026-12-01，未认证 API，curl）：

| 对象 | 实测 | 含义 |
|---|---:|---|
| github.com/topics 浏览页 | **16 个**策展 topic，无分页/无 Load more | 页面上的"所有 topics"只有 16 个，不能作数据源 |
| `search/topics` 索引 | q=a 仅 1,091；`repositories:`/`featured:` 限定符 422 | 搜索 API 不能枚举 topic 全集 |
| `github/explore` 仓库 `topics/` | ≥1,000 个目录（contents API 封顶 1,000；仓库 73.7MB） | **策展 topic 的真值源**，需稀疏克隆拿全 |
| 清单型种子（topic → 仓数） | awesome-list 20,355 · awesome 13,189 · list 5,639 · resources 3,947 · apis 2,163 · collections 2,401 · lists 1,839 · topics 427（Σ 49,960，未去重） | "awesome 类所有内容"的真实边界 |
| 主题型种子 | agent 24,398 · dataset 22,576 · agents 22,481 · genai 6,390 · public 2,052 | 仓本体不是清单（agent ∩ awesome = 95） |
| 与 awesome 的重叠 | list 716 · collections 55 · topics 5 | 去重后清单型估计 3.5–4 万仓 |
| 搜索 API 翻页天花板 | 单查询最多 1,000 条（第 10 页后拒绝） | 13K+ 仓必须递归切片 |
| 未认证限额 | search 10 次/分钟 · core 60 次/小时；本机无 gh CLI、无 token | 全量抓取约 450–500 次调用 ≈ 50 分钟（有 token ≈ 17 分钟） |

三个具体矛盾：
1. "所有 topics"在 GitHub 上**没有枚举接口**——浏览页只剩 16 条，搜索索引只有千级。可行路径只有两条：`github/explore` 稀疏克隆拿策展骨架；从仓库搜索结果自带的 `topics[]` 数组反推长尾 topic（零额外配额）。
2. "awesome 类"跨 8 个近义标签且总量 5 万——必须配置化种子集 + 按 `id` 去重 + 三重校验，否则数字不可信。
3. 主题型 topic（agent/genai/dataset…）若也全量抓，产物就变成与 `透视GitHub` 系列重叠的"GitHub 主题全景"，噪声巨大；但它们恰是对接讲透宇宙最丰富的层——应改为每主题取 Top-K 做"topic 名片"。

## 2. 决策记录

| # | 决策 | 选择 | 备选与理由 |
|---|------|------|-----------|
| D1 | 收录边界 | **清单型 8 种子全量**（含 0★ 长尾） | 用户在"质量全量 >100★（2,990）/核心集 >1000★（1,013）/标签全集"中选全集；"全量"是字面承诺 |
| D2 | "提高个人能力"的含义 | **两层都要**：学习路径化（对接仓库 + 角色矩阵）+ Agent 能力化（机器可查数据层 + 查询 CLI） | 用户选"两者都要"；纯文档或纯数据均不满足 |
| D3 | 落点 | **根级新目录 `GitHub生态索引/`**（文档 + data/ + scripts/ 同处） | 备选"拆两处（前沿与媒体 + code-projects）"与"全放 code-projects"被否——前者把一个子系统拆两棵树，后者让知识内容远离讲透/前沿系列；根级目录符合"知识靠近代码"硬约束 |
| D4 | 方案 | **A 数据驱动分层**（确定性管线，五层产物） | B LLM 分类违反【费用】硬约束、不可复现、短描述分类不优于规则；C 最小快照不满足 D2 |
| D5 | 主题型 topic 处理 | **两类种子**：list_seeds 全量 + subject_seeds 每主题 Top-150（2 次调用） | 备选"全部全量"（~800 次调用、80 分钟、与透视GitHub 职能重叠）与"只做对接目标"（02 无头部仓数据）被否 |
| D6 | topic 描述骨架 | **`github/explore` 稀疏克隆**（镜像优先→直连兜底） | 备选 HTML 抓取只剩 16 条；contents API 封顶 1,000 |
| D7 | Agent 工具形态 | **CLI `query.py`**（只读 data/，零网络，`--json`） | MCP 需注册与常驻进程，YAGNI；可作后续升级 |
| D8 | 原始数据入库形态 | **`repos.jsonl.gz`**（≈3MB）+ 脚本透明解压 | 未压缩 15–18MB 拖慢 clone；人类可读内容全部进 MD |
| D9 | 种子集形态 | **`seeds.yaml` 配置化**，两类种子可增删后重跑 | 用户在会话中连续追加 11 个 topic——写死在脚本里不可维护 |
| D10 | 赛道分类 | **`tracks.yaml` 规则**（overrides → topics 精确 → 关键词 → other），~35 赛道，AI 侧细、非 AI 侧粗 | 见 D4；赛道与讲透宇宙对齐是为 L3 对接服务 |
| D11 | 对接真值源 | **`universe_map.yaml`**，覆盖状态由脚本**实测**（✅/🟡/❌）而非手填 | "引用规模数字必须实测"宪法 |
| D12 | 刷新方式 | **可刷新脚本 + 带日期快照**（manifest 记日期与校验） | 沿用透视GitHub"数据快照 + 三重校验"惯例与 tech-insight 管线惯例 |
| D13 | 推进纪律 | 第 3-4 节与 spec 审阅依**"自动继续"**纪律按合理默认推进，假设标注 | 用户 2026-12-01 CLAUDE.md 新增会话纪律第 4 条 |

**标注假设**：① `subject_top_k = 150`；② 0★ 长尾照抓；③ "awesome 是个宝藏"理解为对方向的肯定——若指还要抓头部列表 README 内部链接，列为**阶段二可选扩展**（另立 spec），不进首轮；④ 种子默认含用户追加的全部 13 个 topic（8 清单 + 5 主题）。

## 3. 架构与目录结构

```
GitHub生态索引/
├── README.md               导航入口：一句话总纲 · 五层产物表 · 快照日期 · 三重校验声明 · 刷新方法 · agent 用法
├── 01-awesome赛道全景.md    ~35 赛道 × Top15 列表 + 每赛道计数/星数分布/活跃度(近 1 年 push 占比)
├── 02-topic全景与共现.md    策展 topic 骨架统计 + 长尾 topic Top200 表 + 共现簇 + 13 种子交叉表 + mermaid
├── 03-对接矩阵.md           赛道/topic → 讲透宇宙/前沿专题 的 ✅🟡❌ 热力图 + 缺口 Top30 + 64 宇宙反向表
├── 04-角色学习路径.md       角色 → 赛道 → 列表 + 仓库篇目 + 能力检查点
├── seeds.yaml              两类种子（D9）
├── tracks.yaml             赛道规则（D10）
├── universe_map.yaml       对接真值源：tracks/topics → 仓库路径；roles 段（D11）
├── data/
│   ├── repos.jsonl.gz      L0：一仓一行
│   ├── topics.json         L1：topic → 仓数/总星/Top5/策展描述
│   ├── topic_cooccur.csv   L1：共现 Top-3000 对（count + Jaccard）
│   ├── explore_topics.json 策展骨架：github/explore topics/*/index.md 的 name/display_name/description/aliases
│   ├── raw/shards/         切片原始落盘（续传真值源，.gitignore 不入库）
│   └── fetch_manifest.json 快照元数据 + 三重校验
└── scripts/
    ├── fetch_explore.py    稀疏克隆 github/explore 只拉 topics/（不耗 API）
    ├── fetch_awesome.py    种子抓取：递归切片 · 断点续传 · 限速感知 · 三重校验
    ├── build_index.py      由 data/ 确定性生成 01–04 全部 MD 与 L1 JSON
    ├── query.py            agent CLI：topic / track / find / map / stats
    └── test_index.py       合成夹具单元测试
```

**repos.jsonl 行 schema**：
```json
{"id": 123, "full_name": "owner/repo", "stars": 545341, "forks": 1234, "description": "…",
 "topics": ["awesome", "awesome-list"], "language": null, "license": "CC0-1.0", "archived": false,
 "created_at": "2014-07-11T…", "pushed_at": "2026-09-02T…", "html_url": "https://github.com/owner/repo",
 "source_topics": ["awesome", "awesome-list"], "seed_kind": ["list"], "subject_ranks": {}}
```
`seed_kind` ∈ {list, subject}（跨类命中两者都记）；`subject_ranks` 仅主题种子有值（`{"agent": 12}` = 该主题按星第 12）。

**挂网（四处，宪法"新卡必须挂网"）**：① 根 README §三 新增 `### 18.`；② `前沿与媒体/00-角色 × 专题推荐矩阵.md` 新增 GitHub 生态索引行；③ `透视GitHub-AI高星仓库全景.md` 头部姊妹篇 IV 回链；④ `本地仓库全景-Cworkspace迭代索引.md` 增补一行。
**清理（一处）**：探索期临时工件 `.research/gh-probe/` 在管线落地后删除；`data/raw/shards/` 加入 `.gitignore`（续传承载但不入库）。

**验收门**：`build_index.py` exit 0 → manifest 三重校验相等 → `linkcheck.py` 新目录内链 + 四处回链 0 死链。

## 4. 抓取层

### 4.1 `fetch_explore.py`（D6）
- `git clone --depth 1 --filter=blob:none --sparse <url>/github/explore` → `git sparse-checkout set topics`。URL 走镜像优先列表（`seeds.yaml` 的 `mirrors:` 可配置）→ `github.com` 直连兜底。
- 解析每个 `topics/*/index.md` frontmatter（name / display_name / description / aliases / released）→ `explore_topics.json`（含条数与克隆来源）。
- 降级：稀疏克隆全失败 → contents API 分页（封顶 1,000）→ manifest 标 `explore_incomplete: true`。

### 4.2 `fetch_awesome.py` —— 清单型全量
```
fetch_slice(seed, star_range, date_range):
  q = f"topic:{seed} stars:{A}..{B}" [+ f" created:{D1}..{D2}"]
  page1 = search(q, sort=stars, order=desc, per_page=100)      # 探针与首页合一
  n = page1.total_count
  if n ≤ 1000:  逐页抓 ceil(n/100) 页 → 校验 行数 == n → 写 shard → 登记台账
  else:        先按 star 桶切（半开区间：>=10000 / 5000..9999 / 2000..4999 / 1000..1999 / 500..999 / 200..499 / 100..199 / 50..99 / 20..49 / 10..19 / 5..9 / 1..4 / 0，边界互斥）
               桶内仍 >1000 → 按 created 日期二分 [2000-01-01, 今日]，直到每窗 ≤1000
```
- **断点续传**：切片 key = `seed|stars|created`；完成即写 `data/raw/shards/<key>.json` 并登记 `progress.json`；重启跳过已完成切片。磁盘为唯一真值源（额度熔断纪律）。
- **去重**：按 `id` 合并；`source_topics` 并集；`seed_kind` 并集。
- **三重校验**（写进 manifest；与透视GitHub 的单集合三重不同，这里是**多种子集合**，三个量含义不同，门也不一样）：
  - A 声称 = Σ 各切片首次探针 `total_count`（含跨种子重复）
  - B 抓取 = Σ 切片实际落盘行数（含跨种子重复）
  - C 唯一 = 按 `id` 去重后 `repos.jsonl.gz` 行数
  - **门 1（切片级）**：每切片 `行数 == total_count`，否则 incomplete → exit 1；运行中删仓允许 <1% 漂移并写明
  - **门 2（总量级）**：`A == B`（同样 <1% 漂移容忍）
  - **门 3（文件级）**：`C == repos.jsonl.gz 实际行数` 且 `C ≤ B`
  - C 只报告、不与 A/B 比较（跨种子重叠是预期的，重叠矩阵单独输出到 02 的种子交叉表）
- **主题型 Top-K**：`sort=stars` 取前 2 页，记 `subject_ranks`。

### 4.3 限速与错误（三要素消息：什么错 / 为什么 / 怎么修）
- token 由 `GITHUB_TOKEN` / `GH_TOKEN` 自动探测：有则 2 秒间隔，无则 6.5 秒；启动时打印模式。全程串行不并发。
- `X-RateLimit-Remaining: 0` → 睡到 `X-RateLimit-Reset`，打印"限速耗尽 · 何时重置 · 等多久"。
- 429 → 尊重 `Retry-After`。二级限速 403 → 指数退避 30/60/120s，3 次后切片标 incomplete，提示"设 token 或稍后续传"。
- 422 → 快速失败（切片生成逻辑错）。超时 / 5xx → 重试 3 次。
- 结束时如有 incomplete 切片 → exit 1 并列出 key。

## 5. 索引层 → 对接层 → 角色路径（`build_index.py`，确定性）

**L1 topic 聚合**：每 topic 仓数 / 总星 / Top5 / 按种子类型分布；左连接 `explore_topics.json`。共现：仅仓数 ≥20 的 topic 参与配对（防 N²），输出 Top 3,000 对（count + Jaccard）；渲染共现簇表 + Top40 mermaid（边 Jaccard ≥ 0.25）。`agent` 与 `agents` 保持独立 topic，靠共现揭示近义。

**L2 赛道**（`tracks.yaml`）：
```yaml
tracks:
  - {id: agent, name: AI Agent 与编排,
     topics: [agent, agents, ai-agent, agentic-ai, agent-harness, llm-agents, multi-agent],
     keywords: ["\\bagent", "agentic"], universe: [讲透Agent]}
overrides: {"sindresorhus/awesome": {track: meta}, "public-apis/public-apis": {track: api}}
priority: [meta, ai-llm, agent, ml, …]      # 多命中取先
default_track: other                         # 目标 other < 10%，否则扩规则
```
解析顺序：overrides → topics 精确（按 priority）→ 关键词正则 → other。赛道骨架（~35）：meta 元清单 / ai-llm / agent / ml / dl-framework / nlp / cv / speech-multimodal / data-dataset / api / mlops-infra / security / privacy / programming-lang（Python·JS/TS·Rust·Go·Java·C/C++·函数式 各一条）/ frontend / backend / database / devops-cloud / networking / systems-arch / pl-theory-formal / math-sci-comp / hpc-perf / robotics-embedded / game-dev / mobile / desktop / web3 / fintech / bio-med / geo-climate / edu-learning / books-docs / media-creative / productivity-tools / selfhosted-homelab / career-interview / standards-specs / other。AI 侧细粒度、非 AI 侧粗粒度。

**L3 对接矩阵**（`universe_map.yaml`）：`tracks:` 与 `topics:` 两段映射到仓库相对路径（讲透宇宙目录 / 前沿与媒体专题 / 透视GitHub 文件 / 用例库）。覆盖状态实测：✅ 专属讲透宇宙目录存在 / 🟡 仅专题或透视提及 / ❌ 无去处。产出：热力表 + 缺口 Top30（❌ 赛道按列表数×总星）+ 反向表（从根 README §一 A–D 解析 64 宇宙 → 被哪些赛道覆盖；程序化保持同步）。

**L4 角色路径**（`universe_map.yaml` 的 `roles:` 段）：沿用 00-角色矩阵的角色（AI 学习者 / ML 算法工程师 / LLM 应用工程师 / AI Infra / AI 研究者…）+ 新增性能工程师 / 转行者 / 开源维护者。每角色 3–5 赛道 × Top5 列表 + 仓库篇目 + 3 条能力检查点。回写 00-角色矩阵一行。

## 6. Agent CLI 与测试

**`query.py`**（只读 `data/`，零网络）：`topic <name>`（统计 + Top 仓 + 赛道 + 对接目标）/ `track <id|名>` / `find <regex>`（名称+描述，按星 Top30）/ `map <宇宙名或路径>`（反向）/ `stats`（manifest）。`--json` 供 agent。README 写 4 条示例调用。

**`test_index.py`**（合成 20 仓夹具，pytest 或直接运行）：切片划分纯函数（给定 total_count → 期望分区）、去重合并、赛道解析优先级、三重校验门、对接路径存在性。

## 7. 提交序列

1. 建分支 + 本 spec 单独提交
2. Task A：目录骨架 + `seeds.yaml` + README 占位 → 1 commit
3. Task B：`fetch_explore.py` + `explore_topics.json` → 1 commit
4. Task C：`fetch_awesome.py` + 抓取产物（`repos.jsonl.gz` / shards 不入库 / manifest）→ 1 commit（抓取约 50 分钟，后台跑）
5. Task D：`tracks.yaml` + `universe_map.yaml` 策展（抓取期间并行）→ 1 commit
6. Task E：`build_index.py` + 01–04 生成物 + `topics.json` / `topic_cooccur.csv` → 1 commit
7. Task F：`query.py` + `test_index.py` → 1 commit
8. Task G：五处挂网 + linkcheck → 1 commit；清理 `.research/gh-probe/`
9. Task H：独立子代理审计（随机 30 仓赛道 / 路径存在性 / 数字对账）→ 失配 >0 则修规则 + fix commit

## 8. 验证（三层终止校验）

- **静态**：`python -m py_compile scripts/*.py` 全过；`test_index.py` 全绿。
- **运行时**：`fetch_explore.py` exit 0（explore 条数 ≥1,000 或标注 incomplete）；`fetch_awesome.py` exit 0 且 manifest A/B/C 与切片级校验一致。
- **端到端**：`build_index.py` exit 0 → `query.py` 五子命令均有结果 → `.research/linkcheck.py` 新目录内链 + 四处回链 0 死链 → 独立审计失配 0。
- 退出五项：构建通过 / 测试通过 / 进度已记录（本 spec 状态行 + README 快照段）/ 临时工件已清理（`.research/gh-probe/`）/ 启动路径可用（README 首屏"三分钟上手"）。

## 9. 非目标

- 不抓主题型 topic 的全量仓库（D5）；不做通用"GitHub 主题全景"（透视GitHub 系列职能）。
- 不抓 awesome 列表 README 内部链接（阶段二可选，另立 spec）。
- 不做 MCP server（D7）；不做 LLM 分类（D4）；不做 Web UI。
- 不重排 `用例库/` 分册；不改讲透系列正文（只在 00-角色矩阵与透视GitHub 头部加回链）。

## 10. 风险与对策

| 风险 | 对策 |
|---|---|
| GitHub 直连不稳（本会话已现 0 字节响应） | 镜像优先 + 重试 3 次 + 切片级续传；explore 走稀疏克隆而非 API |
| 1,000 条翻页天花板导致"假全量" | 递归切片 + 切片级行数校验 + manifest 三重校验 exit 1 |
| 运行中仓库增删造成页漂移 | 按 id 去重；允许 <1% 漂移并记录；超阈值切片重抓 |
| 二级限速（abuse detection） | 串行 + 6.5s 间隔 + 指数退避 + 台账续传 |
| `tracks.yaml` 规则覆盖不足 → other 过大 | 验收目标 other <10%；独立审计抽样暴露错分；overrides 兜底头部仓 |
| 对接矩阵路径失效（仓库目录改名） | 反向表程序化解析根 README；linkcheck 门；路径存在性单测 |
| 4 万行数据拖慢仓库 | `repos.jsonl.gz`；shards 不入库 |
| 会话上下文超限 | 状态落盘于 spec 状态行 + progress.json + manifest；抓取后台运行 |

## 11. 实施勘误（2026-12-01 终审修复波登记；设计原文保留不改，以本节为准）

| 设计原文 | 实际实施 | 为什么 |
|---|---|---|
| §4.2 主题型 Top-K 的 A 声称 | 主题种子 **A = Top-K 实际目标数**（min(total, 150)），topic 全量另存 `seeds[s].github_total` | 否则门 2 必败（topic 总数 2 万 vs 只抓 150）；A/B 口径一致才能比 |
| §5 "赛道骨架 ~35" | **47 赛道**（AI 侧细、非 AI 侧粗的原则不变；R19/R26 调优两轮后定型） | 对接宇宙需要更细的 AI 侧粒度 |
| §3/§5 "64 宇宙反向表" | **55 宇宙**（根 README §一 A–D 程序化解析；名字只按括号截断，含空格名如「讲透KV Cache」保留） | README §一 标题写 64 但表格实际 55；数字以实测为准 |
| §5 "每角色 3–5 赛道" | 8 角色；ai-learner / career-switcher 各 **6 赛道**，其余 4–5 | 两类入门角色需要更宽的入口 |
| §5 "`universe_map.yaml` 的 `tracks:` 与 `topics:` 两段" | **只有 `tracks:` 与 `roles:`，无 `topics:` 段** | topic 级对接经赛道派生（topic → 赛道 → 目标），单独维护一份会与赛道规则漂移 |
| §5 解析顺序 "overrides → topics 精确 → 关键词 → other" | **加权评分**：overrides 绝对优先 → 关键词命中仓库名 +5 / 描述 +3 → 每个被赛道拥有的 topic +2（每赛道最多计 3 个）→ 最高分（平分按 priority）→ 无任何得分才看农场签名兜底（farm_track）→ other | 精确匹配优先会被泛标签劫持（审计发现 9+8 例误判）；`other_gate` 阈值在 `tracks.yaml` 顶层可配 |
| §3 `data/topics.json` | **`data/topics.json.gz`**（R29，<10MB 红线；mtime=0 字节可复现） | 明文 16MB 拖慢 clone；读取用 `gh_common.read_json_gz` |
| §4.2 "二级限速指数退避 30/60/120s，3 次后" | max_retry=3 时实际退避序列 **30, 60**（末次不睡）；120 需 max_retry=4 | 原文把"重试 3 次"与"退避 3 次"混为一谈；docstring 已如实标注 |
| §3 "build_index.py 由 data/ 确定性生成 01–04" | `build_index.py` 只算数据（L1–L4 JSON/CSV），**渲染由 `render_docs.py` 单独完成** | 渲染纯函数可单测；只读 data/ 不网络 |
| 对接路径只认本分支布局 | **双布局解析（R28）**：原路径不存在时到 `讲透宇宙/*/<末段>` 与 `*/<末段>` 找；并核对 origin/main 树，`targets_missing_on_main` 仅提示不拦 | main 已把根级 `讲透*` 收进 `讲透宇宙/0X-*/`，合并后不得断链 |
| manifest `snapshot = now_iso()` | `snapshot` = 各分片 `fetched_at` 最早值（UTC）；另记 `built_at`；`drifted` 列出 rows≠total 的清单切片（<1% 容忍） | 重跑不应改写数据快照日期；漂移切片要可见 |
- 2026-12-01 集成到 main 布局：`讲透高性能计算`→`讲透GPU与系统级`（内容已并入）；`code-projects/体系结构实验室`/`GitHub热门仓分析` 在 main 上不存在→移除（systems-arch 保留 讲透计算机科学技术/top-cs-projects，meta 保留 实例/透视）；README §一 在 main 上为 43 宇宙（反向表随之）；`test_universe_map_targets_exist` 改经 `resolve_target` 解析（双布局）；仅 cherry-pick 本特性 34 个提交，feature/github-eco-index 上其他会话的 75 个提交未随合并。
