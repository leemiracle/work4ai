# 讲透 learn-claude-code（shareAI-lab/learn-claude-code）

> Claude Code 逆向学习仓：12 个渐进式 Python 会话（每课独立可跑）+ 三语讲义 + Next.js 16 可视化教学站。
> 仓：`/usr-data/data2/repos/agent-repos/agent-projects/learn-claude-code` @ e57ced7d · star 79,527（A 层）

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| deepwiki | DONE（inventory 记录 DW_DONE；产物不在本目录，见 agent-repos 台账） | — |
| understand 图谱 | ✅ 2026-11-16 | 仓内 `.understand-anything/knowledge-graph.json`（**328n/612e/13 层/16 步 tour**，validator 0 issues 0 warnings，fingerprints 155 文件基线@e57ced7d） |
| onboarding | ✅ | `onboarding/ONBOARDING.md`（8 节，不计空格 4514 字符，26 锚全源码核实） |
| explain | ✅ | `explain/` 6 篇（六节结构，**245 锚终验 0 坏**；不计空格字符 2813/3092/3499/2892/3310/3474，全部在 2000-3500 界内——03 篇由组 A 死于 1308 前剪至 3534、主会话补刀至 3499，剪后 52 锚复验 0 坏） |

## explain 索引

| 篇 | 主文件 | 要点 |
|---|---|---|
| 01-agent-loop | agents/s01_agent_loop.py | 106 行最小 agent；三处 while 身份辨析；错误走 tool_result 惯例 |
| 02-tool-dispatch | agents/s02_tool_use.py | dispatch map 不变量；safe_path 防逃逸；对照 s_full TOOL_HANDLERS |
| 03-worktree-isolation | agents/s12_worktree_task_isolation.py | 控制面/执行面分离；EventBus/TaskManager/WorktreeManager 三大件 |
| 04-subagent | agents/s04_subagent.py | fresh messages=[] 隔离；**勘误：非递归（:101 明写 no recursive spawning）、非进程级** |
| 05-context-compact | agents/s06_context_compact.py | **勘误：源码只有 micro/auto 两层压缩函数，"三层"是讲义叙事**；compact 工具 focus 参数 schema 有描述无消费 |
| 06-web-content-pipeline | extract-content.ts 等 4 文件 | 构建期提取+运行期懒加载双盲区；sNN 隐式契约四处散落漏改静默 null |

## 本轮钉版勘误（源码实证）

1. **s06 压缩两层非三层**：讲义/annotation/constants.ts:22（coreAddition "micro-compact + auto-compact + archival"）一路写进站点元数据，但源码只有 `micro_compact`(s06:67) 与 `auto_compact`(s06:97)；"archival"由 auto_compact 首步 save transcript（s06:98-104 落盘 .transcripts/）承担。
2. **s04 非递归、非进程级**：s04:101 注释明写 "no recursive spawning"，CHILD_TOOLS(:102-111) 不含 task；run_subagent 是同进程函数调用，"process isolation"(:22) 是借 Claude Code 真实实现的措辞。
3. **test.yml 占位**：:24 `python tests/test_unit.py` 与 :47 `python tests/test_${{ matrix.session }}.py` 引用的 tests/ 目录不存在——CI 两 job 必败，仅 web-build 有效。
4. **scanner 双盲区**：visualizations/index.tsx:10-21 十二条 React.lazy + agent-loop-simulator.tsx:11-24 十二条动态 JSON import，静态扫描全盲，图谱相关 24 条边为工人补扫产物（已核实在图谱中）。
5. **.env.zhipu 个人残留**：指向 open.bigmodel.cn/api/paas/v4/ + clash 7890 代理硬编码，key 全为占位符——个人实验配置非通用模板。

## merge 钉版（2026-11-16）

本仓 41 条 merge 悬空边单一根因：JSON 数据节点 `config:` 前缀 vs 工人写边 `file:` 前缀（batch-1/3/4），源头改写端点重跑 merge 即满血 612e，与预期 328n/612e 完全一致，零手工补边。

## 相关产物

- 图谱：仓内 `.understand-anything/knowledge-graph.json` + `PROGRESS.md`（全链台账）
- explain/onboarding：本目录
- deepwiki 状态：`agent-repos/deepwiki-batch/INVENTORY-REPORT.md:56`
