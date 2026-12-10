# langchain-ai/langchain（仓一页）

> ★ 149429 · 深度 B · 图谱 4015 节点／11498 边 · 知识层 48 页 · 克隆 symlink
> **一句话定位**：LangChain agent 工程框架的核心开发仓——uv 管理的 Python monorepo，把基础抽象（langchain-core）、现代 agent 实现（langchain v1）、遗留管线（langchain-classic）、供应商集成（libs/partners/*）与共享工具包分层装在一个仓里演进（deepwiki/1-overview.md L32、L36-63）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **LCEL 一切皆 Runnable 的统一抽象**：Runnable 基类把 prompt/模型/输出解析器/工具/自定义逻辑标准化为同一工作单元——invoke/batch/stream/astream_log 同构，组合后继承全部执行能力（deepwiki/2.1-runnables-and-lcel.md L41、L51-64）
- **monorepo 的四层分层样本**：Core Layer（langchain-core）→ Implementation Layer（langchain v1 现代架构+langchain-classic 遗留兼容）→ Support（text-splitters/standard-tests）→ Integration Layer（partners/*）——低层接口与高层实现、厂商集成干净分离（deepwiki/1-overview.md L34、L66-68）
- **生态事实上的「通用语」出身地**：Messages 层级、tool calling、structured output、retrieval 原语（Documents/Vector Stores/Indexing）都在 langchain-core 定义（deepwiki/INDEX.md L10-19）
- **v1 与 classic 双轨并存的迁移现场**：langchain（libs/langchain_v1）是积极维护的现代 agent 架构，langchain-classic（libs/langchain）保留传统 chains 与 agent executors 供向后兼容——大型框架世代交替的活样本（deepwiki/1-overview.md L67-68）

## 2 · 关键机制
- **LCEL 声明式组合**：`|` 算子创建 RunnableSequence 顺序串联；字典字面量创建 RunnableParallel 并发同输入返回键值输出；组合体继承流式与批处理（deepwiki/2.1-runnables-and-lcel.md L60-64）
- **Runnable 接口四类方法**：invoke/ainvoke（单输入同步/异步）、batch/abatch（并发批处理）、stream/astream（增量输出）、astream_log（输出+中间 trace 事件）（deepwiki/2.1-runnables-and-lcel.md L53-56）
- **包级独立版本管理**：libs/ 下各包独立 pyproject.toml+uv.lock，开发期用 [tool.uv.sources] 本地路径链接 editable 安装（deepwiki/1-overview.md L76）
- **v1 中间件框架**：agent 工厂+structured output、middleware 框架、tool node 与模型/嵌入初始化三件套（deepwiki/INDEX.md L20-23）
- **partners 集成层**：OpenAI/Anthropic/Mistral/本地开源模型/向量存储检索伙伴/typesafe partner 包各成专页（deepwiki/INDEX.md L28-35）
- **CI 按差异选测**：CI pipelines 与 diff-based test selection、release process、issue/PR 自动化三线（deepwiki/INDEX.md L40-43）

## 3 · 已知问题与边界
- **两个 langchain 包并存易混**：`langchain` 指向 libs/langchain_v1（现代实现），`langchain-classic` 在 libs/langchain——目录名与包名错位，找 classic 代码要去 libs/langchain（deepwiki/1-overview.md L67-68）
- **开发按包目录操作**：uv 工具链按包上下文执行——uv sync 与 per-package uv.lock（deepwiki/1-overview.md L88）
- **本页知识层为 DeepWiki 快照**：本仓无 explain/onboarding 深读产物，页面仅基于 DeepWiki 概览页与图谱元信息（seed/repo-pages-list.tsv 备注列）
- **知识层页数两口径**：REPOS.tsv 记 48 页，DeepWiki INDEX 记结构 39 页+结构外 8 页（deepwiki/INDEX.md L4、L46-54）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 仓布局与包依赖全景 | deepwiki/1-overview.md |
| Runnable/LCEL 核心抽象 | deepwiki/2.1-runnables-and-lcel.md |
| v1 agent 与中间件 | deepwiki/3-langchain-v1-agents-and-middleware.md |
| classic 遗留链与记忆 | deepwiki/4-langchain-classic-legacy-package.md |
| 供应商集成 | deepwiki/5-provider-integrations-libs-partners.md |
| 全部 47 页章节树 | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`deepwiki/1-overview.md`；`deepwiki/2.1-runnables-and-lcel.md`；`deepwiki/INDEX.md`；图谱元信息（REPOS.tsv kg_path 列指向本地图谱，4015 节点/11498 边）。本仓深资产目录无 onboarding/explain——按清单备注走 README＋DeepWiki＋图谱元信息路线。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`；DeepWiki 页内锚转写为 L 行号）。转述声明：未重跑任何基准。
