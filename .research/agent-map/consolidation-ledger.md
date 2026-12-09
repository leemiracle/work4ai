# 物理收编账本（③ · 2026-12-01）

> 规则：**账本先入库再动手**。每行 = 条目 · 证据 · 动作 · 恢复。Tier S 执行；Tier V 只取证。spec：[2026-12-01-物理收编](../../docs/superpowers/specs/2026-12-01-物理收编-design.md)。
> 动作前根条目数（`ls -1A C:/workspace` 剥尾 `/` 排除 work4ai）= **67**；预期动作后 = **55**。

## Tier S（已执行）

| # | 条目 | 证据 | 动作 | 恢复 | 状态 |
|---|---|---|---|---|---|
| S1 | `analytics/` `collaboration/` `codegen/` `cache/` `custom-templates/` `android-battery/` `android-logs/` `android-performance/` `android-screenshots/`（9 个） | 各 `ls -1A` = 0；`fsutil reparsepoint query` 均非 reparse point；mtime 2026-06-06 | `rmdir` ×9 | `cd C:\workspace && mkdir analytics collaboration codegen cache custom-templates android-battery android-logs android-performance android-screenshots` | ✅ 2026-12-01 |
| S2a | `conda.html` 69,644,291 B md5 `87916d21765c7876768be926dd0e9116`（2025-02-20 网页存档） | E 层散文件 | `mv` → `C:\workspace\_archive-2026-12\` | `mv _archive-2026-12/conda.html .` | ✅ |
| S2b | `storyshi.ab` 47 B md5 `38b116ebe0e66f5ba54de90041f25757`（2025-12-22） | 同上 | `mv` → 隔离区 | 同上 | ✅ |
| S2c | `opencode-upgrade-2026-07-25.md` 4,622 B md5 `04c91448149e24e9d2506ab99c181cf9` | 同上 | `mv` → 隔离区 | 同上 | ✅ |
| S2d | `project-doc.md` 5,763 B md5 `d58a97344785355cd275e38b92879047`（2026-06 旧档，49 项目口径） | 已备份入库 `backup/project-doc.md.2026-12-01.bak`（47b2d1f22，md5 同） | `mv` → 隔离区 | 同上；或 `git show 47b2d1f22:.research/agent-map/backup/project-doc.md.2026-12-01.bak > project-doc.md` | ✅ |
| S2e | 隔离区 `_archive-2026-12/README.md` | — | 新建（内容清单 + 一键删除命令） | `rm -rf _archive-2026-12`（用户确认后） | ✅ |
| S3 | L0 根 AGENTS.md E 节 + `inventory-2026-12.tsv` | — | 同步重生成 | — | ✅ |

**一键清空隔离区**（不可逆，用户确认后执行）：`rm -rf /c/workspace/_archive-2026-12`

## Tier V（取证完毕 · 待用户裁定 · 未动）

| 条目 | 取证结论 | 处置建议 |
|---|---|---|
| `exam/master-equivalent/` | 过期分叉（HEAD 75cacb3 10-29，86 文件）；正本 `master-equivalent/`（978f1d4 11-15，215 文件）；工作树无独有文件，39 条 Only-in 全在 `.git/objects` | 先 `git -C master-equivalent remote add exam ../exam/master-equivalent && git -C master-equivalent fetch exam` 保历史，再 `rm -rf exam/master-equivalent`（exam/ 剩 1 个评估报告可并入 master-equivalent） |
| `ai-os/aiplugin-starkylin/` | 旧快照（5d9b607 05-20，209 跟踪，567 MB）；正本在顶层（254d634 07-27，534 跟踪，4.1 GB） | 同上先 fetch；顶层 3.6 GB 为构建产物可 `git clean -xdf`（用户定） |
| `aima-experiments/` vs `ai/aima/` | 两个独立仓，52 处差异，非副本 | 不动 |
| `ai/math-series/.venv` + `ai/physics-series/venv`（71k 文件） | 虚拟环境；math-lib 10 线暂停中可能依赖 | 待 math-lib 恢复/废弃后定 |
| C 层冷仓 6 个（CNTK 1.5 GB 等） | 外部克隆，冻结 | L0 已 ❄️；物理删除逐项定 |
| `ai-os/` 内 ≥9 同名空目录 | 同一脚手架 | 不在范围 |
| `诚泰--工程部/` 740 MB | 用户工作数据，脱敏规范不入库 | 用户自处置 |
| `script-tools/` 3 文件 | 低价值散文件组 | 可并入 S2（用户一句话） |

## Tier V 补充（work4ai 仓内 · L2 铺开时发现 · 2026-12-01 · 未动）

| 条目 | 取证结论 | 处置建议 |
|---|---|---|
| 根级 10 个无 README 的 `讲透*/`：`讲透Context`(1 md) `讲透Transformer`(3 md) `讲透DeepRL生态`(861 md) `讲透KTransformers`(65) `讲透LocalDeepResearch`(52) `讲透TVM`(46) `讲透Transformers`(55) `讲透Triton`(54) `讲透Xinference`(51) `讲透法律史学`(0，仅空子目录) | 2 个根级残片（正主在 `讲透模型/` 内）+ 7 个 `deepwiki/` 转储共 ~1,184 md + 1 空壳；均未挂网（无 README = 违反「新卡必须挂网」） | 用户裁定：deepwiki 转储降冷归 `讲透模型/` 或隔离区；残片并入正主；空壳删 |
| `讲透高性能计算/` | `.gitignore:118` 用户令（2026-09-03）排除公开仓；README 已跟踪且在盘，其余子目录**不在盘**（README 20 条死链） | 内容若在别处（远程/备份）请回填；否则 README 改为「仅骨架」声明 |
