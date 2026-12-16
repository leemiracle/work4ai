# INVENTORY — 本地开源资产清单（Phase 0b，2026-11-13）

> 弹药库的第一层：知道家里有什么。所有条目以**盘上实证**为准（ls/wc 实测，2026-11-13）。
> 原则：不重复盘点已有索引——本文件是「索引的索引」，指向各权威清单。

## 0. 执行环境（接入建议的硬约束，2026-11-13 09:02 修订）

| 层 | 实证 | 含义 |
|---|---|---|
| 本机 GPU | 景嘉微 JM9100（lspci，无 nvidia-smi） | 无 CUDA：本机只做 CPU 轻量任务与编排 |
| **集群 GPU 主力** | **节点 13 `ssh root@<内网地址已脱敏>`：沐曦 MetaX C500×4（64G×4 全闲）+1TB 内存**；节点 18 海光 K100_AI（已有业务，二级） | 情报全量=`/usr-data/data2/aiplus/tools/gpu-nodes.md`。**硬件就位、torch 前端缺位**（torch-maca 需沐曦官方渠道；DTK 无 wheel）——短期 CPU 先行（1TB 内存跑 TTS 足够），GPU 适配列调研队列。**原「本地生成不可行」结论作废** |
| 智谱媒体 API | cogview-4/cogvideox-3/cogvideox-flash 在 coding 端点**可用但钱包另扣**（2026-11-13 实证 ~¥23 耗尽；flash 免费档 1305 拥堵零窗口） | 生成类 API=**按量付费陷阱**，非订阅内含——这正是国产卡路径的经济学动机 |
| OS | Linux 5.4 x86_64 | 常规工具链可用 |
| 数据盘 | /usr-data/data1、data2（noexec 挂载） | xargs 派发一律 `bash worker.sh` 解释器执行 |
| LLM | 智谱 coding plan（glm-5.3） | 唯一大模型文本通道（媒体生成见上行） |

## 1. 资产群总表

| # | 资产群 | 路径 | 规模 | 主题分布 | 权威索引 |
|---|---|---|---|---|---|
| 1 | **aiplus 四线项目仓** | `/usr-data/data2/aiplus/{gameai,shortdrama,writing,finance}/repos/` | 113+96+81+141 = **431 仓**（全克隆✓） | gameai 14 类（引擎/渲染/物理/ECS/游戏AI/服务端/美术/音频/数字人/本体/模拟器/逆向/新赛道）；drama 6 类；writing 4 类；finance 10 类 | 各线 `manifest-*.tsv`（slug/cat/star/license/depth/note 全字段）+ 总台账 `../PROGRESS.md` |
| 2 | **四线知识库**（DeepWiki 全量） | `~/ai/work4ai/讲透宇宙/05-侦/讲透{GameAI,ShortDrama,Writing,Finance}/` | 112+87+78+140 = **417 目录** | 每仓 deepwiki/ 全页（TRUE_100 终判毕 2026-11-12） | 各组 README.md 状态表 |
| 3 | **agent-repos 全量集群** | `/usr-data/data2/repos/agent-repos/` | **2,549 唯一 GitHub slug**（3,063 .git 含嵌套） | agent 生态全景：framework/mcp-tools(373)/skills(97% 收录)/gpu-systems(376)/research-artifact… | **`agent-repos/deepwiki-batch/inventory-master.tsv`**（3,025 行：slug/stars/tier/deepwiki/graph/product 列）+ `SYNTHESIS/REPORT.md`（主题版图 18 类） |
| 4 | **开源宇宙索引层**（本目录） | `awesome-universe/` | 482 索引仓 + **74,093 被索引项目**（44MB README 语料） | awesome 生态全景测绘；被引次数=社区共识度评分 | `topics-universe.tsv` / `indexed-universe.tsv` / `REPORT.md` |
| 5 | **data2/repos 其余仓群** | `/usr-data/data2/repos/`（78 顶层） | ~500 仓 | RL 生态（tianshou/skrl/AgileRL/torchrl 等 30+）、deepseek-ai 34、verl 家族 18、android-repo 148、aaif-projects 7、browser-use 60、ai-trending 28、transformers/triton/torchtitan | 无统一索引（各群有自己的 deepwiki-batch/ 或 README） |
| 6 | **data1 仓群** | `/usr-data/data1/{agent,app,browser,doc,model,openharmony,reverse,WeKnora,workspace}/` | 9 群 | 数字镜像（photo/ocr/mem0）、逆向（rea/claude）、WeKnora、模型 | 各群内文档 |
| 7 | **usershare/ai 主体** | `~/ai/` | 数百仓 | RL 教材库（Book-* 10+）、ai-infra-tools、cs-ai-agent、books、AutoGPT 等早期资产 | 无索引（历史累积） |
| 8 | **work4ai 知识库全域** | `~/ai/work4ai/`（讲透宇宙 5 分区 01-学/02-透/03-查/04-研/05-侦） | 40+ 组 | DeepSeek 全家桶/vLLM/SGLang/NCCL/KCCL/Android 148/AAIF 7/HKUDS 21/AgentEco 114… | 讲透宇宙各分区 README |
| 9 | **工具库** | `~/ai/pipeline-bin/` | 3 子目录 | deepwiki 抓取（dw_fetch_mcp.py 等 8 工具）/git 镜像（三级容错）/understand 流水线 | `pipeline-bin/README.md` |
| 10 | **trending 快照** | `~/ai/trend/github-trending-monthly/` | 19 个月度仓 | 2025-2026 月度 trending | 组内 README |

## 2. 关键索引速查（问题 → 查哪个文件）

| 要回答的问题 | 查 |
|---|---|
| 某仓有没有被 agent 集群收录/有无 DeepWiki/图谱 | `inventory-master.tsv`（grep slug） |
| 某项目在社区索引里被引多少次（共识度） | `indexed-universe.tsv`（第 2 列） |
| 四线某需求有哪些候选仓 | 各线 `manifest-*.tsv`（按 cat 列过滤） |
| 某仓的 DeepWiki 深度情报 | 讲透宇宙/05-侦/讲透{线}/{org}_{name}/deepwiki/ |
| 哪些仓值得 understand 图谱 | 各线 README「understand 队列」+ inventory-master 的 graph 列 |
| 索引层生态结构/双宇宙发现 | 本目录 `REPORT.md` |

## 3. 数据口径注记

- star 数据：finance/writing/drama manifest 内嵌 star 列（2026-11-12 search API 实测）；gameai 无 star 列（用 `gameai/stars-game.tsv`）。
- 被引次数：来自 482 awesome 索引仓的 README 链接聚合（`indexed-universe.tsv`），agent 生态仓普遍不被经典索引收录（双宇宙分野，REPORT.md 第五节）——共识度低≠价值低，需按线分别解读。
- 克隆深度：manifest depth 列（depth1=浅克隆/full=全量）；1GB 级仓用 blobless 配方（见总 PROGRESS 钉版）。
