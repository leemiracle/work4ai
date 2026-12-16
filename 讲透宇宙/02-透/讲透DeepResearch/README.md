# 讲透 DeepResearch（Alibaba-NLP/DeepResearch）

阿里通义 Deep Research agent 聚合仓全链知识库。仓库根：`/usr-data/data2/repos/agent-repos/agent-projects/DeepResearch`（commit `f72f75d`）。

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱（20 批） | ✅ 完成 | 仓内 `.understand-anything/knowledge-graph.json`：**500 节点 / 856 边 / 16 层 / 16 步 tour**，validator 0 issues 0 warnings，fingerprints 245 文件基线 @f72f75d8 |
| merge 修复 | ✅ 完成 | 2 条前缀错位悬空边手工回补（`document:` 节点被写成 `file:` 端点：eval_data/file_corpus/hello.txt 与 WebWatcher docker_env/requirements.txt） |
| layers/tour | ✅ 完成 | 手写 16 层（246 file 级节点全集断言零重复）+ 16 步导游（86 节点引用全验证） |
| ONBOARDING | ⏳ 进行中 | `onboarding/ONBOARDING.md`（8 节 3000-5000 字 锚 15+） |
| explain 6 篇 | ✅ 组1 完成 / ⏳ 组2 进行中 | 组1（01-03：主线 agent 3499 字 / WebWeaver 报告管线 3493 / vl_search_r1 qwen_agent 框架 3481，119 锚终验 0 坏）；组2（04 搜索工具链 / 05 WebSailor 系与占位项目群 / 06 topsdk 与资产勘误） |

## 仓库一句话

顶层 `inference/` 通用 ReAct 主线（react_agent + 五工具）+ `WebAgent/` 下十余子项目演进谱系（WebDancer→WebSailor→WebWalker→WebShaper→NestBrowse→AgentFold/ParallelMuse→WebResummer→WebWeaver 报告生成→WebWatcher 多模态）+ `evaluation/` 官方评测。

## 图谱 16 层

| 层 | 名 | 节点数 |
|---|---|---|
| L01 | 仓库门面与根配置 | 10 |
| L02 | 顶层推理主线 inference/ | 17 |
| L03 | 官方评测器 evaluation/ | 4 |
| L04 | WebDancer：第一代端到端 demos 全栈 | 23 |
| L05 | WebSailor 家族 | 13 |
| L06 | WebWalker 与 WebShaper | 11 |
| L07 | NestBrowse：嵌套浏览异步 agent | 10 |
| L08 | AgentFold 与 ParallelMuse | 10 |
| L09 | WebResummer：断点续跑 agent | 12 |
| L10 | WebWeaver 报告生成主线 | 21 |
| L11 | WebWeaver 搜索工具链 tool/ | 7 |
| L12 | WebWeaver topsdk：淘宝 TOP SDK | 26 |
| L13 | WebWatcher 容器与 VL 数据集 | 6 |
| L14 | vl_search_r1：qwen_agent 框架核心 | 19 |
| L15 | qwen_agent 工具生态与私有搜索链 | 31 |
| L16 | 分词资产·评测数据与 WebWatcher 评测线 | 26 |

## 工人已实证勘误（批分析阶段钉版）

1. `WebAgent/.gitigfore` 文件名拼错（gitigfore ≠ gitignore），git 不生效
2. `WebAgent/WebSailor-V2/README.md` 标题仍是 WebSailor 未更新；该子项目代码未开源（仅 README）
3. `WebAgent/WebWeaver/topsdk/` 3 个文件语法残缺——淘宝 TOP 网关 SDK 的裁剪副本，非完整可运行库
4. `WebAgent/WebWatcher/infer/vl_search_r1/qwen-agent-o1_search/qwen_agent/utils/qwen.tiktoken` 是 151k 行 BPE 词表数据文件
5. WebLeaper / WebResearcher 仅有 README 无代码（论文占位项目）

## 字数口径

explain 系列字数 = 不计空格总字符数（SB3/Gymnasium 轮钉版口径）；ONBOARDING 同口径。
