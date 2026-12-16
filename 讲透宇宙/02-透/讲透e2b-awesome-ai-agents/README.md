# 讲透 e2b-awesome-ai-agents

> e2b-dev/awesome-ai-agents —— e2b 维护的 🔮 AI Agent 精选清单（awesome-list 内容仓）：一个 5591 行 README 即全部实质内容，开/闭源双分区 + 215 条目四段式编目 + e2b 沙箱集成专区。
> 本地仓：/usr-data/data2/repos/agent-repos/agent-projects/awesome-ai-agents（HEAD 6af02e92）

## 状态（2026-11-12 全链完成 ✅）

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 中文图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（**5 节点/2 边/4 层/13 步 tour**，validator 0 issues，fingerprints 5 文件@6af02e92；"层少步多"小仓范式：4 语义层管归类，13 步 tour 从 13 个侧面讲透单文件） |
| onboarding | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md)（2005 汉字/59 行号锚/6 节） |
| explain 系列 | ✅ | [explain/](explain) 6 篇（每篇 1586-1891 字符，锚全源码核实） |
| DeepWiki | — | 未收录（agent-repos 轮 NOT_INDEXED，非本任务范围） |

字数口径（SB3 轮钉版双轨）：汉字数=正则计数；explain 字符=wc -m。

## explain 6 篇索引

| # | 篇 | 主角 |
|---|---|---|
| 01 | [README 宏观组织与双层分区](explain/01-README-宏观组织与双层分区.md) | 头部双层结构/双 H1 分区/字母序决策 |
| 02 | [条目四段式模板与 Category 词汇表](explain/02-条目四段式模板与Category词汇表.md) | H2+定位+details+三段式/受控词汇/utm 追踪 |
| 03 | [TBD 注释块与收录 pipeline](explain/03-TBD注释块与收录pipeline.md) | 双候选池/搁置区证据/收录链 |
| 04 | [e2b 集成专区与商业动线](explain/04-e2b集成专区与商业动线.md) | 导流四站点/✴️ 案例展示/中立性评估 |
| 05 | [CODEOWNERS 治理与 CC 许可](explain/05-CODEOWNERS治理与CC许可.md) | 单人守门/BY-NC-SA 条款锚/取舍 |
| 06 | [破损模板勘误与噪声清单](explain/06-破损模板勘误与噪声清单.md) | React Agent 孤例/223 vs 215 口径/注释层陷阱 |

## 实证勘误（6 条钉版）

1. **"223 个条目"是口径误差**：`grep -c "^## "`=223 含 8 个功能性 H2（README.md:55/61/65/2384/2404/5516/5547/5556），真实项目条目=215（`^## [Name](url)` 格式）+3 个 ✴️ H3 子条目；
2. **破损模板孤例 React Agent**（README.md:2376-2407）：details 块内误用 H2 级 `## Description`/`## Links`（2384/2404）且 Category 段缺失，另有错别字 "Gnerate"（2387）——215 条中唯一；
3. **✴️ 标记勘误**：实为 `:eight_pointed_black_star:` emoji 短代码（README.md:5516），非字符 ✦；
4. **"Who's behind this?" 被注释**（README.md:60-63）：渲染不可见，清单出处只在 CODEOWNERS 与 git log；
5. **TBD 注释块边界**：README.md:1-23（非整段头部），尾部另有第二候选池 README.md:5572 起（Autopilot/WinGPT）——双池滞留是清单低维护态的证据；
6. **.DS_Store 双残留**：仓根与 assets/ 各一个 macOS junk，无知识价值。

## 一句话

单文件内容仓的"层少步多"图谱范式样本：治理（CODEOWNERS 单人守门）、法律（CC BY-NC-SA 非商业限制）、商业（✴️ 专区+Web UI 导流）、工程瑕疵（React Agent 模板破损）在 5 节点里各得其所。
