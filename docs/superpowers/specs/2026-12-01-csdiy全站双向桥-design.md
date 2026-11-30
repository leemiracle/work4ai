# csdiy 全站双向桥 · 设计

> 日期：2026-12-01 · 分支：`feature/math-universe`（先合入 `main`@b77bb377a 带入 `code领域/`，再于 `code领域/01-学习路线/csdiy/bridge/` 续建）
> 状态：待用户审阅

---

## 1. 背景与动机

用户指令（2026-12-01）：**「https://csdiy.wiki/ 网站内所有内容作为索引，开始融入内容」**。

探索发现三层现状，各缺一半：

| 层 | 位置 | 有什么 | 缺什么 |
|---|---|---|---|
| 站点源码 | `code领域/01-学习路线/csdiy/cs-self-learning/`（仅 worktree 磁盘，`.gitignore` 排除，2026-07-04 快照） | PKUFlyingPig 上游 mkdocs 源，25 板块 + 5 根页，**112 门中文课程页**（+115 英文镜像） | 未入库（既有决定：可重新获取）；快照已 5 个月 |
| main 侧智能化层 | `code领域/01-学习路线/csdiy/`（main 已有，当前分支没有） | 6 篇 complete 逐 session 解析 3691 行、11 速查表、4 lab、~100 tiny 项目、57 篇源码精读 | **`讲透` 出现 0 次**——与讲透宇宙零连接，是孤岛 |
| 当前分支对照层 | `top-cs-projects/CS学习规划-课程地图.md` | csdiy **1 页**（CS学习规划）× 讲透家族 + 九校库的 23 领域对照，自述「不生产新知识」 | 只覆盖 1/117 页 |

真缺口 = 把 main 侧的「全站解析」与当前分支的「讲透映射」接起来：**全站 112 门课 × 讲透家族**的双向桥。

规模修正：探索过程中曾向用户报「268 页 / 27 板块」，精确核实为 **232 个 md = 112 中文课程页 + 115 英文镜像 + 5 根页；25 板块**（`ls */*.md` 一级计数；268 为递归计数）。设计不变，课程数按 112 计。

## 2. 决策记录（均已用户确认）

| # | 决策 | 选择 | 备选与理由 |
|---|------|------|-----------|
| D1 | 建在哪 | **合 main 进 `feature/math-universe` 后续建**，落点 `code领域/01-学习路线/csdiy/bridge/` | 备选「从 main 开新分支」被否——用户要工作集中在当前分支；备选「当前分支 top-cs-projects/ 下新建」被否——与 main 的 csdiy 层并存、合并时需去重 |
| D2 | 融入形态 | **双向桥接**：正向 25 板块索引 × 讲透映射 + 反向讲透家族指回 | 备选「只做索引层」被否——宇宙侧读者看不到 csdiy；备选「课程卡片层」被否——与 main 已有 6 篇 complete 解析重叠 |
| D3 | 反向桥粒度 | **家族级**：被映射的讲透家族 README「教材锚」各加一行 + 三个宇宙 README「接口」节升级 | 备选「仅宇宙级」被否——改动面小但读者要多点一层 |

## 3. P0：合并 main + 根 README 冲突

`git merge-tree --write-tree` 预览（2026-12-01）：`.gitignore`、`本地仓库全景-Cworkspace迭代索引.md` 自动合并；**唯一冲突 `README.md`**——双方在同一张项目表各加一块，取并集：

- math-universe 侧保留：「code 自研项目区 | 6 项目」表行 + `### 17. code 自研项目区`（六收编→`code-projects/`）
- main 侧保留：「讲透DeepSeek-Harness / DeepSeek全家桶 / 讲透AI产品经理 / §12-15」四行 + `### 16a. code领域总宇宙（16 源收编）`
- 节号 16a 与 17 共存，不重排

完成证据：`python .research/linkcheck.py README.md` 0 死链；`git status` 无冲突标记。

## 4. P1：数据源刷新 + `build_bridge.py` + manifest

**刷新**：磁盘快照 2026-07-04（README 记上游最新提交 2026-02-24）。用 GitHub 代理重拉 PKUFlyingPig/cs-self-learning 最新（`network-mirrors-first`），与快照 diff；有新增/改动页以最新为准，diff 结果与上游 commit hash 写进 bridge/README「版本说明」。快照目录仍不入库（遵守 `.gitignore` 既有决定）。

**解析**：课程页无 YAML frontmatter（232 文件仅 3 个含 `---`），元数据在 `## Descriptions` bullet：`Offered by` / `Prerequisites` / `Programming Languages` / `Difficulty`（星级）/ `Class Hour`；之后为散文评价；`## Course Resources` 为资源链接。只取中文页（排除 `.en.md`）。

**产出**：
- `tools/build_bridge.py`（沿用 `tools/build_*.py` 模式）：读 mkdocs.yml nav 得板块顺序 → 逐页解析 → 写 `manifest/bridge.json`（每课：section / file / title / offered_by / prerequisites / difficulty / class_hour / 评价首段 / url）→ 由 manifest + 映射表生成 25 个板块 md；`--reverse` 跑反向桥
- `manifest/bridge-map.json`：**人维护**的「课 → 本仓落点」映射（讲透家族 / 九校 topic / main 侧 csdiy 层三类），build_bridge.py 读它填「本仓落点」列与反向桥行；未映射课显示 ⚠️ 待映射。映射与生成分离，映射可逐板块增量填

## 5. P2：正向桥 `bridge/`

- `bridge/README.md`：枢纽——csdiy 是什么 / 版本说明（快照日期 + 上游 hash + diff 结果）/ 25 板块导航表（板块 | 课数 | 覆盖判定 ✅/⚠️ | 链）/ 与课程地图 · 工具箱 · main 侧 INDEX.md 的分工 / 5 个根页处置（前言·使用指南·后记→一句话+外链；CS学习规划→课程地图；好书推荐→main 侧 books书单索引）
- 25 个板块文件 `bridge/<板块>.md`（按 nav 顺序，文件名 = nav 板块名），每板块一表：

| 课程 | 开课 | 前置 | 难度 | csdiy 定位 | 本仓落点 |
|---|---|---|---|---|---|
| [MIT 6.S081](url) | MIT | 6.100L | 🌟🌟🌟 | 「……」（引原页评价首段，≤60 字截断） | [讲透操作系统](path) · [mit topic7-os](path) · [labs/xv6](path) |

  - 「本仓落点」三类固定顺序：讲透家族 · 九校 topic · main 侧 csdiy 层（`../notes/` `../labs/` `../source-reading/`）；无则 ⚠️
  - 相对路径：bridge/ 距仓库根 4 级（`../../../../`），build_bridge.py 按目标绝对路径计算，不手写
- 填映射顺序：先厚覆盖区（数学基础/进阶 · 算法 · OS · DB · 网络 · DL · MLSys），6 个真缺口（电路 / 信号系统工程版 / Web / CTF / 密码学 / CS246）如实 ⚠️ 并沿用课程地图 §四的外部正典

## 6. P3：反向桥

**家族级**（被映射的讲透家族，预计 50-70 / 94：计算机科学技术 39 + 数学 33 + 模型 22）：README「教材锚」节末追加一行

`- csdiy 对应课程：6.S081 · CS162 · NJU 蒋炎岩 → [bridge/操作系统](../../../code领域/01-学习路线/csdiy/bridge/操作系统.md)`

由 `build_bridge.py --reverse` 机器追加，**幂等**：按标记注释 `<!-- csdiy-bridge -->` 定位，重跑替换不重复；94 家族中 39 个已有「教材锚」，其余在「上下游」节前插入该节再追加。相对路径深度随宇宙变化（计算机科学技术家族 3 级 `../../../`，数学/模型家族 2 级 `../../`），脚本用 `os.path.relpath` 从目标绝对路径算，不手写。

**宇宙级**（三个 README 的挂点节名各异，按既有节挂）：`讲透计算机科学技术/README.md`「二、与其他宇宙的接口」现有「课程学习层」一条升级为 bridge + 课程地图双挂；`讲透数学/README.md`「四、与其他宇宙的接口」加一条；`讲透模型/README.md` 无接口节，挂在其既有的「与其他系列的关系」节。

## 7. 提交序列

| # | 提交 | 内容 | 完成证据 |
|---|------|------|---|
| 1 | docs | 本 spec | — |
| 2 | merge | P0 合并 main + README 并集解冲突 | 根 README linkcheck 0 死链 |
| 3 | feat | P1 刷新 diff + build_bridge.py + manifest | 脚本跑通，manifest 112 课 |
| 4-6 | feat | P2 25 板块文件三批（A 厚覆盖 10 板块 48 课：数学基础·数学进阶·算法·OS·DB·网络·体系结构·并行分布·DL·MLSys / B 中等 13 板块 57 课：必学工具·编程入门·软工·编译·PL·图形·系统基础·安全·AI·ML·ML进阶·生成模型·数据科学 / C 缺口区 2 板块 7 课：电子基础·Web） | bridge/ linkcheck 0 死链 |
| 7 | feat | P3 反向桥（家族 + 宇宙） | 全仓 linkcheck 0 新增死链 |

## 8. 验证

1. **链接门**：改前全库相对链接基线 B₀（`.research/linkcheck.py`）；每期提交后 B ≤ B₀；bridge/ 与被改家族 README 0 死链
2. **数量门**：manifest 课数 = 112（中文页，排除 .en.md）；bridge/ 25 文件 + README；反向桥行数 = bridge-map.json 中有讲透落点的课的去重家族数
3. **幂等门**：`build_bridge.py` 连跑两次，第二次 git diff 为空
4. **诚实门**：⚠️ 待映射课数在 bridge/README 总表如实显示；不得为凑覆盖率虚构落点

## 9. 非目标

- 不把 cs-self-learning 源码入库（遵守 `.gitignore`「可重新获取」决定）
- 不复制课程页正文；不重做 main 侧 6 篇 complete 解析、速查表、lab、tiny 项目
- 不建 6 个真缺口的仓库内容（Web/CTF/密码学/CS246/电路/信号系统）——只如实 ⚠️ + 外部正典；建仓与否归仓库治理
- 不改讲透家族正文（反向桥只加「教材锚」一行）；不动九校库
- 不做英文镜像索引（.en.md 不入 manifest）
- 预存断链不修（B₀ 基线外不扩范围）

## 10. 风险与对策

| 风险 | 对策 |
|------|------|
| 合并 main 带入 ~46,000 文件，当前分支膨胀 | D1 既定代价；`.gitignore` 自动合并已预览；main 已做 filter-repo 体积红线，无冲突 |
| 上游 2026-07 后结构变化（板块改名/页面迁移） | P1 刷新后 diff；nav 以最新 mkdocs.yml 为准，板块文件名随之；manifest 记上游 commit hash |
| 课程页格式不统一（少数页无 Descriptions 节） | build_bridge.py 对缺字段 tolerant（留空不崩）；缺字段页数写进 README 版本说明 |
| 映射表 112 条人工填错/漏填 | 分三批提交；⚠️ 显式留空而非猜；linkcheck 兜底路径存在性 |
| 反向桥重跑重复追加 | `<!-- csdiy-bridge -->` 标记定位替换；幂等门验证 |
| 与并行会话冲突（code-universe worktree 仍在） | 本任务只写 `code领域/01-学习路线/csdiy/bridge/`、`manifest/bridge*.json`、`tools/build_bridge.py`、讲透家族 README 教材锚行、三个宇宙 README 接口节；开工前 fetch；公告栏认领 |
| Windows 中文路径（bash `cd` 变量编码已踩坑） | 脚本内用 `pathlib` + 绝对路径；bash 命令路径加引号或先 `cd` 成功后复用工作目录 |

## 11. 勘误与实施记录（2026-12-01，收官时补）

实施中与上文有出入之处，如实记录，以本节为准：

| 项 | spec 原文 | 实际 | 原因 |
|---|---|---|---|
| 课程数 | 112 门 / 25 板块 | **131 门** / 25 板块 | `ls */*.md` 一层计数漏了 18 页嵌套（`编程入门/{C,Functional,Java,Python,Rust,cpp}/` 14 页 + `深度生成模型/大语言模型/` 4 页）+ 上游新增 `机器学习系统/CMU15-442`；解析器改 `rglob`，课程 id 含子目录（如 `编程入门/Python/CS61A`） |
| 页面结构 | `## Descriptions` bullet | 中文页 **`## 课程简介`** + 中文标签（`所属大学/先修要求/编程语言/课程难度/预计学时`，全角冒号）；英文页才是 Descriptions；另有 `Course Introduction/Overview` | 探索时 `head` 回退到 glob 命中了 `.en.md`，只看过英文页；解析器改多候选标题 + 双语标签 |
| 上游版本 | 快照 2026-02-24 | **`2c591834`（2026-09-17）**，gh-proxy.com 一级通路直拉 | 较快照 +1 新增 / 8 改动 / 0 删除；`MIT6.S081` 标题已改 "6.1810 (原 6.S081)" |
| 缺元数据 | 未预估 | 18 页全是 `必学工具/` 工具页（CMake/Docker/Git…），无所属大学/难度 | 工具页本就不是课程，如实留空 |
| catalog | 「资源目录」 | 首版漏三处：宇宙**顶层** README（`讲透GPU与系统级/vLLM/高性能计算/分布式AI系统` 的 README 在顶层不在子目录）、九校 **topic 目录**（无 README、内含可跑 `.py`，128 个）、`top-math-courses/`；修后 43→779 条 | 子代理受「只能选 catalog 路径」硬规则约束，暴露的是 catalog 缺陷而非子代理编造——规则起作用 |
| 反向桥家族数 | 预计 50-70 | **59**（计算机科学技术 23 / 数学 18 / 模型 12 / 高性能计算·GPU与系统级·vLLM·分布式AI系统·信息科学与系统科学·Agent 各 1） | 94 家族中被映射的 |
| 「仅解析」 | 未区分 | 5 门（电子基础 EE16 + Web 开发 4 门）只有 csdiy 智能化层解析、无讲透/课程库内容，落点加「仅解析：」前缀，枢纽单列 | 防止「已映射」误导读者以为仓库有 Web/电路实现 |
| 终态覆盖 | — | **127 / 131 有落点，4 门 ⚠️**（`必学工具/tools`、`必学工具/workflow`、`必学工具/信息检索`、`机器学习进阶/roadmap` Yao Fu 路线） | 子代理与主会话一致判定为仓库确无内容 |
| 分支 | `feature/math-universe` | 提交落在 **`feature/github-eco-index`** | 并行会话在同一工作树 `checkout` 切了分支；未切回（切回同样打断对方）。提交链 `a8eef6119 → efcc1998e → 29f8d50bd → c908638f8 → f23620777 → 60d3e7905 → c69f7643e → 2fdf29bc3 → 2c1a05bde` 可 cherry-pick 搬迁 |
| 根 README 并集 | 两侧全保留 | `§12-15 理论·形式化…整合.md` 表行未保留 | 该文件在 math-universe 的 c4e82ffd9 已确认不存在并降级，3-way 合并取我方删除——正确，否则即死链 |
| **讲透宇宙重组后的重指**（2026-12-01 二次收官） | 全部讲透落点为根级 `讲透X/…` | push 时发现 origin/main 已被「讲透宇宙物理重组」(ffa016d3c) 搬走**全部**根级 `讲透*` 目录；59/59 讲透路径失效。在独立 worktree 从 origin/main 重做：cherry-pick 9 提交（P3 的 README 改动改为重生成）→ 58 条机械加前缀（57 条 `讲透宇宙/01-学/`、`讲透vLLM` 进 `02-透/`）→ 重跑 catalog/check/forward/reverse → 反向桥 **58 家族**（高性能计算不计） | ①`讲透高性能计算/README.md` 被**用户令 gitignore**（.gitignore:119 "2026-09-03 本次内容不入公开仓"），从映射移除——引用它的 AICS 已同挂 GPU与系统级；②`code-projects/体系结构实验室/` ×2 来自 math-universe 44e435c2f **尚未入 main**，从映射移除，体系结构 3 门 + AICS 仍有其他落点，待该提交合入再加回；③CATALOG_JIANGTOU 改新前缀、CATALOG_COURSES 去 code-projects 与 cs224n（后者本就在 top-cs-projects/ 下，原条目写错）；④远端改链有伪影（`../../` 深度少一级、双斜杠、文本 01-学 目标 03-查）——"93 README 预存死链 59"是基线，本任务只保证**不新增**，不越界修 |
