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
