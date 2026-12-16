# 讲透 Agent-Reach

> Panniantong/Agent-Reach v1.4.0（pyproject.toml:3）· "给 AI Agent 装上互联网之眼"的 17 平台信息渠道工具集+路由器
> 本地仓：/usr-data/data2/repos/ai-trending/Agent-Reach（commit 17624268）· 全链完成 2026-11-12

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 批分析 | ✅ 11 批（batch-1~11，192 节点/419 边输入） | 仓内 `.understand-anything/intermediate/`（finalize 后已清，保留 scan-result.json） |
| merge 合图 | ✅ 192 节点/419 边，0 悬空边（批 10 的 cookie_extract 跨批悬挂目标由批 11 修复） | assembled → finalize |
| layers | ✅ 13 层（file 节点 81/81 全覆盖断言通过：门面文档/用户文档/构建配置/流水线工件/CLI 核心/渠道基座/国际渠道/中文渠道/搜索通用/凭据集成/安装指南/skill 双语/测试 CI） | knowledge-graph.json |
| tour | ✅ 16 步（总览→安装→CLI→配置→门面→契约→中文渠道×2→国际渠道→搜索→Cookie→工具集成→doctor→skill→详档→测试） | knowledge-graph.json |
| finalize + 校验 | ✅ ua-inline-validate 0 issues 0 warnings；fingerprints 80 文件基线@17624268 | 仓内 `.understand-anything/{knowledge-graph.json,fingerprints.json,meta.json}` |
| onboarding | ✅ 8 节 5454 字符（不计空格口径），64 锚全源码核实 | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md) |
| explain | ✅ 6 篇 1927-2304 字符/篇（六节结构：角色定位/内部结构/外部连接/数据流/设计决策/新人提示），合计 162 锚终验 0 真坏 | [explain/](explain/) |
| 图谱副本 | ✅ 160KB | [knowledge-graph.json](knowledge-graph.json) |

## explain 索引

1. [01-cli-命令入口与分发](explain/01-cli-命令入口与分发.md) — argparse 10 子命令、延迟 import 冷启动优化、历史 API 遗留勘误
2. [02-core-门面与渠道注册表](explain/02-core-门面与渠道注册表.md) — 42 行门面的"极小化"取舍、ALL_CHANNELS 16 渠道、Channel 契约（tier 四档语义/默认 check）
3. [03-config与cookie_extract-配置凭据链](explain/03-config与cookie_extract-配置凭据链.md) — config.yaml 0o600 竞态防御、PLATFORM_SPECS 声明式采集、rookiepy 双引擎
4. [04-doctor-渠道体检](explain/04-doctor-渠道体检.md) — 检查权下放/聚合权收拢、四态契约、monkeypatch which 确定性测试
5. [05-xiaohongshu-渠道双模式](explain/05-xiaohongshu-渠道双模式.md) — CLI 编排型范本、xhs-cli 与 mcporter 容器双通路并存
6. [06-skill-双语路由体系](explain/06-skill-双语路由体系.md) — 路由器式 skill 的上下文经济学、locale 分流双主档

## 源码级勘误清单（全部行号实证）

1. **历史 API 遗留**：llms.txt:13 与 test.sh:58-62 仍引用已删除的 `agent-reach read`/`search-*` 子命令——真实命令面以 cli.py:59-117 的 10 子命令为准，test.sh 冒烟脚本跑必失败。
2. **版本口径差**：CLAUDE.md:6 记 1.3.0，落后 pyproject.toml:3 的 1.4.0。
3. **门面能力落差**：core.py:23 的 `AgentReach` 类只提供 doctor（core.py:32-37），无任何读数据 API——读写全走 SKILL.md 路由的外部 CLI/MCP 工具。
4. **渠道计数**：文宣"17 平台"vs `ALL_CHANNELS` 实注册 16 个（channels/__init__.py:28-45），系网页/搜索分列计数口径。
5. **小红书双通路**：channel 体检走 xhs-cli（xiaohongshu.py:118/129），cli 配置引导走 mcporter+xiaohongshu-mcp Docker 容器（cli.py:1248、config/mcporter.json）——两条通路并存未收敛。
6. **伪代码示意**：SKILL.md:83 的 `mcporter_list_servers()` 非 Python API。
7. **status 四态**：Channel.check 返回 ok/warn/off/**error** 四态（base.py:34 docstring、tests/test_channel_contracts.py:29 断言），非三态。
8. **流水线工件**：仓内 5 个 `*/.understand-anything/config.json` 是知识库流水线自产标记，与产品无关。

## 复跑命令

```bash
# 增量分析（fingerprints 基线@17624268 支持断点续跑）
python3 ~/ai/pipeline-bin/understand/prepare_understand.sh /usr-data/data2/repos/ai-trending/Agent-Reach
# 合图→finalize
python3 /home/lwz/.agents/skills/understand/merge-batch-graphs.py /usr-data/data2/repos/ai-trending/Agent-Reach
python3 ~/ai/pipeline-bin/understand/finalize_graph.py /usr-data/data2/repos/ai-trending/Agent-Reach
```
