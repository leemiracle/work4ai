# workspace 全景 v2 刷新 · 设计

> 日期：2026-12-01 · 分支：`feature/math-universe`（P3 全景重写须等并行实例 csdiy P0「合 main@b77bb377a」落地后执行；见 D5）
> 状态：自动模式产出（用户指令「自动继续所有」），待用户事后审阅

---

## 1. 背景与动机

用户指令链（2026-12-01）：「综合 ../workspace 里所有的内容」→ 产物「都做」→「自动继续所有」。三种产物（全景综述 / 收编入库 / 知识蒸馏）各自为大工程，拆为三阶段顺序子项目，**每个独立 spec → plan → 实施循环**；本 spec 只覆盖 **①全景综述**——②③的「三档定级」与「选域蒸馏」都依赖①的规模 / 价值 / 重复判定。

三层现状，各缺一半：

| 层 | 位置 | 有什么 | 缺什么 |
|---|---|---|---|
| 全景索引 | `本地仓库全景-Cworkspace迭代索引.md`（2026-08-15 建 / 09-09 增补 §6） | 20 仓结构化用例卡总表 + 横断结论 + Top10 合并清单 + 六仓收编备案 | 覆盖 20/68；其中 13 活 / 6 已收编 / 5 去向不明；Top10 仅执行第 3 条；**RL 研究域（rl / rl-v2 / model / model-v2，用户当前主战场）、sci / 政治 / 社科 / 自然科学 四知识域、harness-meta、k8s/hpc/gpu 基建层全部缺席** |
| 流水线数据 | `.research/workspace-repos/{outline.yaml, fields.yaml, results/*.json × 20}` | 七大字段组 / A-B-C 三层 / 批 4 仓 × 每 agent 2 仓 的完整定义与 20 张卡 | `validate_json.py` 已清理（退出五检产物）；字段无 `status` / `depth_tier` / `fate`；outline 停在 20 items |
| 根目录旧档 | `C:\workspace\project-doc.md` + `AGENTS.md` Overview（2026-06-06） | 6 域 49 项目 + Cross-Domain Connections 雏形 | 49→68；`linux/ llvm/ rust-work/ leemiracle/ trending-repos/ SatellinkALG/ 彭于斌/` 等 10+ 已不在顶层；`rl-v2/ sci/ harness-meta/ essence/ agent-guide/ AIxx研究 ×3` 等 20+ 从未记录；AGENTS.md 引「META-RULES 52 条」而实际 meta-rules 已是 R1-R64 |

真缺口 = 把「21 仓快照」升级为「68 条目账本」：**活的刷新、死的立碑、缺的补齐、非资产归档列名**，并保留 v1 的 JSON 可验证性。

规模修正：探索中曾向用户报「65+ / ~70」，`ls -1A` 精确为 **68 个顶层条目**（含 `.mcp-data/ .pytest_cache/` 两个点目录与 6 个散文件；`work4ai/` 自身是观察者与 hub，不作条目）。

## 2. 决策记录（自动模式按推荐默认，用户可事后否决）

| # | 决策 | 选择 | 备选与理由 |
|---|------|------|-----------|
| D1 | 范围口径 | **全覆盖 + 分层深度**：68 条目全登记，按 `depth_tier` 三档投入（完整卡 / 墓碑 / 仅附录列名） | 「仅知识/代码资产」被否——账本不完整则下次仍要问"cache 算不算"；「68 等深」被否——在空壳上烧 agent 额度（R10 费用） |
| D2 | 产物落点 | **原地扩展**：`outline.yaml` / `fields.yaml` 升 v2，`results/` 覆盖刷新，全景 MD 原地重写 | 「新建 `workspace-repos-v2/`」被否——违反 R6 单一真值源；v1 全部在 git 历史可回溯 |
| D3 | 根目录旧档 | **本 spec 不改** `C:\workspace\project-doc.md` / `AGENTS.md`；全景新增「根目录旧档处置」节，建议降级为一行指针 | 「顺手重写」被否——仓库外无 git 保护；`AGENTS.md` 被 opencode 每会话自动加载，改错影响面大于收益；留作独立后续 |
| D4 | 方法 | **沿用 v1 流水线**：outline → fields → 分批 explore agent → results JSON → 验证器；fields v2 新增 `status` / `fate` / `depth_tier` | 「轻量直写 MD」被否——失去 JSON 结构门与 v1 可比性 |
| D5 | 并行协调 | **P0–P2 可与 csdiy 实例并行（不碰同一文件），P3 全景重写必须等**其 P0 合 main 落地（`merge-tree` 预览该文件为自动合并项） | 「现在就改全景」被否——两实例同改一文件必冲突（R14 主账本单线程合并） |

## 3. 分层规则与深度档

沿用 A/B/C 语义，新增 D（基建/工具）、E（非资产）；**`depth_tier` 决定 agent 投入**：

| depth_tier | 适用（预判，以 P0 盘点定案为准） | 产出 |
|---|---|---|
| `full` | **A** 自有 AI/研究项目：rl / rl-v2 / model / model-v2 / ai-os / ai / agent-guide / AI基础设施研究 / AI编译器研究 / AI学习路线_深度版 / Paper2Agent / codegen / agi-venture / ai-atlas / ai-os-dd / ai-lab-landscape。**B** 自有知识库：essence / growth-hub / gongwen-mastery / master-equivalent / sci / sci-os / 政治 / 社科 / 自然科学 / math / exam / harness-meta / collaboration / analytics。**C** 外部参考：CNTK / Foundations-of-LLMs / cracking-the-data-science-interview / earthly / mips-sim / aima-experiments / gluon-api / tvm-test / kylinos / phytium / jetbra / qiubaiying.github.io / script-tools / 图形学。**D** 基建/工具/工作目录：tools / k8s / hpc / gpu / network / compute-network / cache / android-os / android-battery / android-logs / android-performance / android-screenshots / aiplugin-starkylin / 诚泰--工程部 / custom-templates | 完整七大字段组 JSON；D 层允许「代码维度」「核心资产」标 `[不适用]` |
| `tombstone` | v1 已登记但顶层已消失：6 已收编（world-ai4sci-math / social-laws / political-studies / 体系结构 / tech-insight / trending-repos → `code-projects/`）+ 5 去向不明（neo-os / math-expert-pro / economy / Machine-Learning-Interviews / csdiy） | 只填 `基本信息` + `fate`（去向路径或 `[不确定]`）的 JSON |
| `appendix` | **E** 非资产：`.mcp-data/ .pytest_cache/ ProgramData/` 与散文件 `conda.html / storyshi.ab / opencode-upgrade-2026-07-25.md / project-doc.md / AGENTS.md` | 不出 JSON；全景附录一张表列名 + 一行说明 |

- **13 个存活已登记项**（ai-atlas / ai-os-dd / essence / growth-hub / gongwen-mastery / master-equivalent / agi-venture / ai-lab-landscape / Foundations-of-LLMs / cracking-the-data-science-interview / CNTK / earthly / mips-sim）：`depth_tier=full` 但 agent 拿到 v1 JSON，**只更新变化字段**（diff 刷新，省额度）
- 条目→层的最终指派由 **P0 盘点产物 `inventory.tsv` 定案**。规则：有自产研究/知识内容→A/B；第三方代码→C；服务其他项目的工具/环境/设备数据→D；缓存/系统目录/散文件→E。本文档的列举是预判
- `ai-os/` 含 11 子项目（project-doc.md 口径）作**单一条目**，子项目进「顶层组织」字段的表格；`aiplugin-starkylin/` 同时出现在顶层与 ai-os 子项目列表，P0 核实是副本、符号链接还是迁出

## 4. P0：盘点 → `inventory.tsv`

对 68 条目产出一张 TSV（`.research/workspace-repos/inventory-2026-12.tsv`）：`name | size | files | kind(git/dir/file) | last_commit | layer(A-E) | depth_tier | status(活跃/冻结/已收编/已删/去向不明) | note`。

- 规模数据来自只读 shell 盘点（体积 / 文件数 / `.git` 存在性 / 末次提交日）；超大目录（>5 GB）抽样计数并标 `[抽样]`
- **5 个去向不明**：在 `work4ai/code-projects/`、`code领域/`（合 main 后）、`growth-hub/`（曾吞并 csdiy）内 `find` 残迹；查到→`status=已收编/已迁移` + `fate`；查不到→`status=去向不明 [不确定]`，**禁止编造去向**
- **project-doc.md 幽灵清单**：`linux/ llvm/ rust-work/ leemiracle/ Machine-Learning-Interviews/ trending-repos/ learning/ SatellinkALG/ fastisslow/ 彭于斌/` 10 项各一行去向（已知：trending-repos → `code-projects/GitHub热门仓分析/`；其余 `[不确定]`），进全景附录「历史目录去向」，了结 2026-06 旧档的悬空引用
- `status` 判定：末次提交/修改 ≤ 30 天→活跃；> 30 天且无未提交变更→冻结；有未提交变更→「冻结(有未提交)」并进风险表

完成证据：`inventory.tsv` 恰 78 行 = 67 磁盘条目（68 − work4ai）+ 11 墓碑；每行 `layer` / `depth_tier` / `status` 取值合法，无 `[待查]` 残留。

## 5. P1：流水线定义升 v2 + 重建验证器

- `outline.yaml` v2：`version: 2` / `supersedes: v1 2026-08-15` / 67 items（含 `layer` `status` `depth_tier`）/ `execution.batches` 按 **层内聚 + 体积均衡** 重排（同域同批、单批 ≤ 2 个大仓、tombstone 单独一批、appendix 不入批）
- `fields.yaml` v2：`基本信息` 加 `status`（枚举）、`fate`（去向，tombstone 必填）、`depth_tier`；`rules` 加「tombstone 只填基本信息」「diff 刷新项须保留 v1 的 `key_files` 并追加」
- **新建 `validate_cards.py`**（v1 的 `validate_json.py` 已清理）：读 outline v2 → 对每个 `full` / `tombstone` item 检查 `results/<name>.json` 存在、`fields.yaml` 要求的顶层键齐全、`status` / `layer` 枚举合法、`uncertain` 为数组；`appendix` 项不得有 JSON。exit 0/1，输出缺失清单
- 先用 v1 的 20 张卡做**回归 dry-run**（忽略新字段）证明验证器本身正确，再跑 v2

## 6. P2：分批深读（可与 csdiy 实例并行，不碰同一文件）

- 批次规模沿用 v1：**每批 4 条目 × 每 agent 2 条目**，agent 类型 `explore`，输出 `results/<name>.json`
- 预估：`full` 新条目约 45–50 → 12–13 批；`tombstone` 11 条目 → 1 批（纯 `find` 取证）；13 条 diff 刷新 → 3–4 批。**精确批次表由 P0 的 inventory 定案后写进 outline v2**
- 每批完成后立即跑 `validate_cards.py`，失败批重试一次；再失败→该条目 `status` 标 `[不确定]`，全景如实列「待补」
- 大仓取证规则不变：README + 目录结构 + 2–3 核心文件抽样，禁止全量遍历

## 7. P3：全景重写（**等 csdiy P0 合 main 落地后**）

前置检查：`git merge-base --is-ancestor b77bb377a HEAD` 为真；否则等待，不抢。

对合并后的 `本地仓库全景-Cworkspace迭代索引.md` 原地重写：

| 节 | 处置 |
|---|---|
| frontmatter | `title` 改「68 条目账本」；`updated: 2026-12-01`；`arc` 加 墓碑/附录；`refs` 加 inventory.tsv / validate_cards.py |
| §0 总纲 | 保留「化石层」叙事，补温度曲线：07-08 爆发期已冻结 → 09-12 RL 域（rl-v2 / cuda-lab）为当前活跃期 |
| §1 总表 | 67 行分 A–E 五层；`full` 项保留「本质 / 动作」列并加 `status`；`tombstone` 行压成一行（→ 去向）；E 层折叠到附录 |
| §2 横断结论 | 三大风险逐项刷新现状（未提交 / 虚标 / 快照腐烂各给 2026-12 实例）；补「RL 域与讲透系列的入边」结论 |
| §3 合并清单 | v1 Top10 逐条标 ✅ 已执行 / ⏳ 部分 / ❌ 未动（已知 #3 ✅）；新增候选按 P2 卡的「可合并资产」汇总，**只列不执行**（执行属子项目②） |
| §4 治理呼应 | 保留，补一句 2026-12 温度诊断 |
| §5 数据与复现 | 更新为 v2 流水线（inventory.tsv → outline v2 → batches → validate_cards.py exit 0） |
| §6 六仓收编 | **原文保留**（历史备案不改） |
| 新 §7 根目录旧档处置 | 列 `project-doc.md` / `AGENTS.md` 的过期项，建议降级为指向本文件的一行指针（本 spec 不执行，D3） |
| 新 §8 刷新日志 | 2026-12-01：范围 / 批次 / 验证结果 / 待补清单 |

## 8. P4：回链核对

`python .research/linkcheck.py 本地仓库全景-Cworkspace迭代索引.md README.md` 0 死链；根 README「项目规模表 / §17」若引全景，链接保持活。不改其他文件。

## 9. 提交序列（逐任务 scoped，R14）

| # | 提交 | 内容 | 完成证据 |
|---|------|------|---|
| 1 | docs | 本 spec | — |
| 2 | feat | P0 inventory.tsv + 历史去向附录数据 | 行数 67，枚举合法 |
| 3 | feat | P1 outline/fields v2 + validate_cards.py | v1 20 卡 dry-run exit 0 |
| 4–N | feat | P2 每批一提交（results/*.json） | 每批 validate exit 0 |
| N+1 | docs | P3 全景重写 + P4 回链 | linkcheck 0 死链；父链含 b77bb377a |

## 10. 验证门

1. **覆盖门**：`inventory.tsv` 78 行 = `ls -1A /c/workspace \| grep -v '^work4ai$' \| wc -l`（67）+ 11 墓碑；每个 `full` / `tombstone` 条目有且仅有一个 JSON；`appendix` 零 JSON
2. **结构门**：`validate_cards.py` exit 0；对 v1 20 卡的回归 dry-run 亦 exit 0
3. **链接门**：全景 + 根 README linkcheck 0 死链；全仓基线 B₀ 不升
4. **诚实门**：5 个去向不明若查无实据，`status` 标 `[不确定]`；Top10 执行状态逐条如实；深度档位与 inventory 一致；不得为凑「活跃」改判冻结项
5. **顺序门**：P3 提交的父链含 `b77bb377a`
6. **幂等门**：`validate_cards.py` 连跑两次结果一致；P3 重写不动 §6 文本（`git diff` 验证）

## 11. 风险与应对

| 风险 | 应对 |
|---|---|
| 盘点在大目录上超时 | 抽样计数标 `[抽样]`；agent 深读禁止全量遍历 |
| 并行实例仍占用 `本地仓库全景` | P3 前检查 HEAD；未落地则只做 P0–P2，P3 挂起并记入 PROGRESS |
| agent 批次失败 | 重试一次→标 `[不确定]`→全景「待补」节如实列 |
| 额度熔断（R11） | 每批完成即落盘 JSON + 提交，断点可续；先写断点台账 |
| 层指派争议 | `inventory.tsv` 为唯一真值，全景与 outline 都从它生成 |
