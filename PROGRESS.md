# PROGRESS · work4ai 进度账本（智能体优先 · 每会话上班先读）

> 更新：2026-12-13 · **本日新增：`network/` 仓完整收编并清除**（见「已完成战役（2026-12 批）」）；收编时 origin/main 尖端 = a28b8a6da（基于它建隔离的部分克隆工作区，不碰共享检出）。
> 上一行实况（2026-12-01）：origin/main=ea127b87f（讲透宇宙物理重组 b423b4e86）；感知层工作已 cherry-pick 到独立 worktree `.claude/worktrees/agent-map-repoint`（分支 `worktree-agent-map-repoint`）重做 L2 后快进推送；旧结构分支 `feature/github-eco-index`（本地，97 提交）待评估冲突后合。
> 读法：先看「活跃战役」→ 找自己的战役行 → 点 spec → 看「下一步」。**完成 = 验证命令 exit 0**，本账本只记有证据的状态。
> 决策见 [DECISIONS.md](DECISIONS.md) · 冷热与入口见 [AGENTS.md](AGENTS.md) · L0 全 workspace 地图见 `C:\workspace\AGENTS.md`。

## 活跃战役（2026-12-01 四线并行，共用工作树，逐任务 scoped 提交）

| 战役 | spec | 状态 | 下一步 | 完成证据 |
|---|---|---|---|---|
| **智能体感知层 ② + 收编 ③** | [感知层](docs/superpowers/specs/2026-12-01-智能体感知层-design.md) · [收编](docs/superpowers/specs/2026-12-01-物理收编-design.md) | ✅ 全部落地并**移植到讲透宇宙新结构**：L0 根 AGENTS.md（55 条目）· L1 本仓 AGENTS.md（按 origin/main 布局改写）· L2 **449 个讲透 README** 智能体清单（1,042 骨架跳过）· PROGRESS/DECISIONS · `ai/` 查明 · ③ Tier S（67→55） | 跑一会话周期后按智能体实际索取调冷热；③ Tier V 待裁定（账本）；旧结构分支 97 提交的其余部分（gh-eco/v2/csdiy 旧版）由各会话自行评估 | `verify_l0.py` 55=55 · `l2_manifest.py --check` 1491/0 stale · 块内死链 0 · 收编账本 md5 四对 |
| **历史清理（filter-repo）** | [2026-12-01-历史清理](docs/superpowers/specs/2026-12-01-历史清理-design.md) | 🟡 测量完成 + 脚本就绪 + **bundle 回滚点已建**（812 MB，md5 见账本）；**未执行**——重写 + force-push 不可逆，等用户选 H0/H1/H3 并在协调窗口确认 | 用户勾选 §5 清单 → `history_cleanup.py --preflight` PASS → 逐条执行 H0/H1(/H3) → force-push → 各会话重克隆 | preflight exit 0 · bundle verify 通过 · 重写后内容门 `git diff <pre> HEAD` 为空 |
| workspace 全景 v2 ① | 2026-12-01-workspace全景v2刷新（spec 在 feature/github-eco-index 分支，未合 main） | P0 ✅（`build_inventory.py` + `inventory-meta.yaml` + `ghosts-2026-12.tsv`）；P1 outline/fields v2、P2 分批深读（results 仍 20 张 v1 卡）、P3 全景重写 **未动** | P1 升 v2 + 重建验证器 → P2 12-13 批 → P3 全景重写（csdiy 已合 main，阻塞解除） | `validate_cards.py` exit 0；inventory 78 行 = 67 磁盘 + 11 墓碑 |
| csdiy 全站双向桥 | [2026-12-01-csdiy全站双向桥](docs/superpowers/specs/2026-12-01-csdiy全站双向桥-design.md) | ✅ 完成（128/131 课有落点，59 家族反向行，独立评估者四门过） | 改映射只编辑 `bridge-map.json` 重跑 `build_bridge.py` | 见 spec 验证门 |
| GitHub 生态索引 | 2026-12-01-GitHub生态索引（spec 在 feature/github-eco-index 分支，未合 main） | 🟡 骨架 + 种子 + 部分数据落地（`GitHub生态索引/{README,data,scripts,seeds.yaml}`）；抓取受未认证限额（~500 次调用） | 五层产物 L1-L5 → 挂网四处 → 链检 | 三重校验（切片行数 == total_count == 唯一数） |

## 已完成战役（2026-12 批）

| 战役 | 完成日 | 证据 |
|---|---|---|
| **`network/` 仓完整收编 + 源仓清除**：知识本体全量进 `network-systems/`（五层体系 + 36 个协议实验 + 语料地图）；叶单元[讲透计算机网络](讲透宇宙/01-学/讲透计算机科学技术/讲透计算机系统结构/讲透计算机网络/README.md)由单 README 骨架补厚为**五问五章**；新卡 [前沿 109 · AI × 网络](前沿与媒体/109-AI与网络前沿专题.md)、[知识库审计手册](工程化手册库/知识库审计手册/README.md)；桥接 4 处（`06-通信优化`、`讲透操作系统`、手册库总入口、前沿 77 索引）+ 根 README 挂网 | 2026-12-13 | [spec](docs/superpowers/specs/2026-12-13-network完整收编-design.md)。①对账：源仓 898 跟踪文件 = 707 blob 相同 + 33 处声明编辑 + 158 既定排除，缺失 0 / 意外改动 0（`RECONCILE OK`）②知识库链检：661 文件 / 1498 链接 / 真死链 0；综合层与桥接 18 文件 / 791 链接 / **本次新增 0 死链**（这些文件里的 32 条预存死链登记在「已知债」）③复现源仓基线：`cd network-systems && python labs/py/run_all.py` → 36/36 exit 0 · `python tools/rfc/verify_analysis.py` → 258/258 exit 0 · pytest 9 passed · `NET_DATA_ROOT=<语料库> python tools/venues/verify.py` → ALL-CHECKS-PASSED ④综合层：五章 + 两卡各经**独立上下文逐条复核**（陈述数 / 有据 / 失准 / 无据——01：222 / 189 / 2 / 1，02：201 / 187 / 0 / 0，03：165 / 150 / 2 / 0，04：169 / 144 / 3 / 0，前沿卡 109：189 / 185 / 0 / 0，审计手册：172 / 158 / 0 / 0，00：201 / 189 / 1 / 0——00 的复核报告在首次推送后返回，修复随修复提交入库），复核意见逐条回源核实后全部修复，失准均为限定词级；其中 00 章的复核抓到本库 L2「T 域地图八个域名与一手源不符」的真缺陷，已按 SELECTION.md 真实分组重写导航；实录见该文件 ⑤脱敏：对全部新增行扫描（邮箱 / 内网 IP / 密钥形态 / 真名 / 个人路径），仅 1 处个人路径需改写 ⑥L2 清单块按 git 树重算（叶单元 6/6、讲透计算机系统结构 16/17、讲透计算机科学技术 82/90） ⑦源仓全史 bundle `git bundle verify` 通过；不可公开部分留本地 `network-private/`（未发表研究项目 / bundle；7 GB 语料库收编时曾留本地，**2026-12-14 按用户裁决删除**，可按 `network-systems/corpus/README.md` 重新采集——③中的 venues verify 为删除前实测） |

## 已完成战役（2026-09 批，均有 spec 在 `docs/superpowers/specs/`）

| 战役 | 完成日 | 证据 |
|---|---|---|
| 五学科 GB13745 扩展（法/军/413/410/科技史） | 2026-09-09 | 621 文件 5094 链 0 死链；根 README C 节 |
| 七学科 GB13745 扩展（统计/新闻/哲学/管理/教育/社会/文学） | 2026-09-09 | 93 家族七宇宙 1014 文件 7451 链 0 死链；根 README D 节 |
| code 领域 16 源收编（九区宇宙） | 2026-09-10 | 46,670 文件入库、16 原目录删、已合 main（b77bb377a） |
| 六外部仓收编 → `code-projects/` | 2026-09-09 | 579 文件 5591 链 0 死链（44e435c2） |
| 讲透模型树 454 死链清零 / 前沿与媒体 47 死链清零 | 2026-09 | c4e82ffd / edcc35b91；linkcheck 升级 CommonMark 语义 |
| 讲透模型宇宙升维 | 2026-09-06~09 | 骨架 + 断链清欠完成；**仅剩 Task C 领域篇 01-15 未启动** |

## 已知债（如实列，不硬凑）

| 债 | 规模 | 处置 |
|---|---|---|
| 根 README「64 个讲透宇宙」口径过期 | 实测顶层 `讲透*/` 103 目录 / 93 有 README（含 GB13745 五七学科扩展） | 待 v2 全景重写时一并校准；L2 铺开以 93 为准 |
| 五幕矿脉缺幕（`.agent/audit/problems/five_act_gaps.md`） | 2026-08 快照：12 宇宙缺幕 | 快照已过期，需重跑 `mine_problems.py` 才可信 |
| `讲透人工智能理论/` 等 7 支为占位种子 | README 自述「内容逐支后批」 | AIMA Part II/III（搜索/CSP/规划/决策理论）无正主——候选新宇宙，未立 spec |
| `.agent/remote13.env` 不存在；`复杂系统迭代work4ai.md` 已删 | AGENTS.md 已改指 `remote/README.md` / `前沿与媒体/55` | ✅ 2026-12-01 清零 |
| **93 讲透 README 预存死链 59 条**（L2 铺开时 linkcheck 实测，块内新增 0） | 讲透高性能计算 20（子目录不在盘）/ 形式化验证 6 / 神经符号 5 / 数据 5 / Lean4数学 4 / 视频 3 / 符号主义 3 / AI产品经理 3（指向 `.opencode/` 本地文件）… | 未动；按八规则修复器（`.agent/audit/problems/fix_links.py`）独立任务 |
| `讲透高性能计算/` 为骨架：`.gitignore:118` 用户令排除公开仓，盘上仅 README | 20 死链 | 用户定：回填内容或改「仅骨架」声明 |
| 根级 10 个无 README `讲透*/`（7 个 deepwiki 转储 ~1,184 md + 2 残片 + 1 空壳） | 未挂网 | 收编账本 Tier V 补充 |
| **`verify_l0.py` 盘有表无 4 条**（`aimacode` `mirac` `mirac-experiments` + 根 `work4ai-pre-rewrite-20261201-083401.bundle`） | 2026-12-13 实测：network 收编动手前即 FAILED（非本次造成；本次已同步 `network/` → `network-private/` 一删一增） | 未动；补 LAYER 与 L0 行后重跑 `verify_l0.py` |
| **根 README / 手册库总入口 / 前沿 77 索引 / `06-通信优化` 预存死链 32 条** | 2026-12-13 链检实测：根 README 27 条（「增量登记」等既有段落——指向已迁移的顶层讲透组、gitignore 的 `.agent/` `remote/`）、手册库 3、77 索引 1、06 章 1；**本次新增链接 0 死链** | 未动（他人单元与共享文件）；可并入八规则修复器独立任务 |

## 验证速查（智能体自检用，全部只读）

```bash
python .research/linkcheck.py <file-or-dir>            # 死链门（CommonMark 语义，剥反引号/数学式）
python .research/agent-map/verify_l0.py                 # L0 根 AGENTS.md 与磁盘双向一致 + ≤150 行
python .research/agent-map/inventory.py                 # 重盘 C:\workspace 67 条目 → inventory-2026-12.tsv（~10 min）
```
