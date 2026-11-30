# work4ai 项目直觉（AGENTS.md）

> **L0 地图**：`C:\workspace\AGENTS.md`（2026-12-01 重写：PEAS + 67 条目冷热表）。本文件 = L1（仓库清单）。
> work4ai = AI 学习知识库（实测 2026-12-01：56,721 个 git 跟踪文件，其中 md 18,106；"讲透"系列 64 宇宙）。治理框架原文已迁 [前沿与媒体/55-AI复杂系统与涌现专题.md](前沿与媒体/55-AI复杂系统与涌现专题.md)（复杂系统四视角：还原论/动力学/热力学/复杂系统；原《复杂系统迭代work4ai.md》已删除）。
> 全局直觉见 `~/.claude/CLAUDE.md`（ai-mentor 人设）；本文件是项目专属增量。

## 冷热表（智能体默认只读 🔥；🌤 任务相关才进；❄️ 默认不存在）

| 冷热 | 内容 | 进入方式 |
|---|---|---|
| 🔥 | [PROGRESS.md](PROGRESS.md)（战役状态/下一步）· [DECISIONS.md](DECISIONS.md)（裁定日志，改结构前先扫）· 根 `README.md` 一~四节（目录/规模/学习路径）· 本文件 · `.agent/MEMORY.md` · `.agent/audit/`（审计脚本）· `.research/linkcheck.py` · `docs/superpowers/specs/`（设计决策）· `code-projects/*/README.md`（项目清单） | 先读 |
| 🌤 | 讲透各宇宙 README + 00 章 · `用例库/` 深读卡 · `前沿与媒体/` 专题清单 · `讲透Agent/*案例` · `top-*-courses/` 课程地图 · `code-projects/` 正文 | 任务命中该宇宙时进 |
| ❄️ | `视角库/` 237 张哲学视角卡（仅 `00-问题索引.md` 引用的 ~60 张有问题指向）· 五幕的「直觉」节 · `*/experiments/dashboard.html` 等看板 · `.agent/audit/problems/` 过程报告 · `top-*-courses/` 英文镜像 · `已看完/` `output/` `log/` | 显式要求才读 |

## 项目是什么

- 核心资产：`讲透X/` 系列（五幕：直觉→数学→代码→不足→应用）+ `用例库/`（279 仓深读卡）+ `前沿与媒体/`（100+ 专题清单）+ `Agent框架案例/`（仓库深读笔记）+ 元理论（故事迭代/熵论/复杂系统三支柱）+ `code-projects/`（2026-09 收编的六外部项目）
- 姊妹库索引：`本地仓库全景-Cworkspace迭代索引.md`（C:\workspace 68 条目账本，v2 升级中；L0 快照见根 `AGENTS.md`）
- 深潜方法论：`透视GitHub-AI高星仓库全景.md`（生态观测锚点）

## 写入规范（知识卡宪法）

1. **新卡必须挂网**：写入任何单元先读该单元 README，产出后必须更新其索引/映射表——**孤儿文件 = 死亡内容**（孤儿率 <10% 健康线）
2. **证据锚点**：仓库分析一律 `文件:行号` 级证据（用例库标准）；引用规模数字必须实测（gongwen-mastery 虚标教训）
3. **卡片 frontmatter**：card_id / title / universe / burke（场景/主体/能动/行动/目的/张力/弧线）/ status / refs / updated
4. **合并优先级**：补桥互链 > 搬内容；改动讲透系列须保持五幕结构（普适类，见 [55-AI复杂系统与涌现专题](前沿与媒体/55-AI复杂系统与涌现专题.md)）
5. 中文为主；仓库名/产品名/代码保留原文

## 会话启动附加动作

- 读 `.agent/MEMORY.md` + `.agent/USER.md`（自成长记忆，见全局协议）
- 长任务先查 `.research/`（research 流水线工作区，断点续传）
- **涉及远程计算（13 节点）**：一律走 `remote/` 脚本（见 `remote/README.md`），禁现场拼 ssh 长命令；环境事实以 `remote/README.md` 为准（原 `.agent/remote13.env` 2026-12-01 核查已不存在）

## 远程操作铁律（13 节点 / 沐曦 MACA，2026-08-26 起）

- 计算环境已从 18 节点（DCU）迁至 **13 节点**：vllm-metax 镜像 + 2×C500；资产库 `/mnt/200/lwz/aiz-work`（**只读**，含 Prover 模型/lean）
- 宿主机写删仅限 `/root/luowz`；不改裸机配置（systemctl/包管理/网络）；docker 只碰 `luowz-*` 容器（共享机！）
- 护栏在 `remote/guard.sh` 自动执行；越权须 `GUARD_FORCE=1` 并留痕理由；长输出走 200 行截断省 token

## 项目红线

- `用例库/` 分册结构（A/B/C/D/E01-E24）不可重排——它是 279 仓的稳定坐标系
- 讲透单元的 README 篇目表 = 该宇宙的目录宪法，增删须给理由
- `.workbuddy-ai/memory/` 是历史日志（08-13~15），只读不迁；新日志写 `.agent/journal/`

## 公开仓脱敏规范（2026-08-20 治理，主仓 public @leemiracle/work4ai）

- **绝不入库**（.gitignore 已列）：`.agent/`（个人档案/记忆）、`xkernel-llm-constraints/`、`.research/xk-issues/`、`dual-chat/`（内部工作与私人内容）
- **内容替换规则**（写入任何文件前自查）：`/data/usershare/ai`→写 `~/ai`；`/home/lwz`→写 `~`；内网 IP/硬件型号→写"内网GPU服务器"等占位；不写公司邮箱/真名（git 作者统一 leemiracle noreply，mailmap 已配）
- 历史已 filter-repo 清洗（121 commit 重写，敏感旧史随 backup 分支删除）；新提交前如需再清历史：先提交全部工作区再跑 filter-repo，且必须删除远端 backup 分支
