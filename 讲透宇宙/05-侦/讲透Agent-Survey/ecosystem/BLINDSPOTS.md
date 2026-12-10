# 覆盖盲区与未收录清单分析

> 数据：放弃清单-ars2.txt（1214 仓终态）× repos-scored.tsv 交叉。清单文件：`deepwiki-batch/放弃清单-ars2.txt`（按 org 分组全名单）。

## 1. 缺口总量与分布

**1214 未收录 = 全判定仓的 47.9%**。三层结构：

| 维度 | 分布 | 含义 |
|---|---|---|
| star 分层 | A 层 0 · B 层 6 · C 层 ~1208 | **缺口几乎纯是 C 层长尾**；DeepWiki 收录与 star 严格单调 |
| org 归属 | NVIDIA 362 · allenai 296 · google-deepmind 214 · huggingface 161 · microsoft 53 · openai 25 · anthropics 23 · awesome 集群 ~71 · 散 org ~9 | 缺口主体是**大 org 的长尾仓**而非个人散仓（org≤2 仓的个人户仅 72 个=6%） |
| 主题 | other 325 · gpu-systems 178 · training-data 120 · awesome-learn 98 · eval 89 · multimodal 79 · **research-artifact 77** | 与收录偏好镜像：越"社区中心"主题缺口越小 |
| 活跃度 | **2026 年仍活跃 552 (45%)** · 2025:150 · ≤2024:496 · 坏仓 8 | 活跃≠被收录——收录看的是社区可见度（star/引用/讨论），不是 git 活性 |
| 规模 | <10 文件 194 · 10-49 521 · 50-199 310 · 200+ 189 | 59% 是 <50 文件的小仓（论文配套/脚本/示例），但也有 189 个 200+ 文件的中型仓被漏 |

## 2. B 层缺口 15 仓 + A 层 3 仓 —— repo-docs 兜底已完成（2026-11-10 00:29）

| 仓 | star | 说明 |
|---|---|---|
| HKUDS/AgentPilot | 7970 | 实验室主力线之一，本轮唯一 A/B 级未收录的 HKUDS 仓 |
| bojieli/ai-infra-book | 7151 | AI 基建书（38k 文件巨仓） |
| HKUDS/AutoSwarm | 2425 | 多智能体 swarm |
| mcollina/skills | 1961 | skills 生态（matteo collina=Node.js TSC） |
| microsoft/Biodiversity | 1088 | AI×生物多样性 |
| NVIDIA/raft | 1049 | RAFT GPU 实现 |

## 3. research-artifact：结构性盲区（覆盖率 7%）

83 个"论文配套代码"仓只有 6 个被收录。这类仓特征：README 短（"code for the paper"）、无文档站、star 低但科学价值高——DeepWiki 的自动索引天然不覆盖。**处置**：A 层 3（e2b/privateGPT/swe-agent）+B 层 15 中 16 仓已 repo-docs 兜底收割（讲透AgentEco/讲透HKUDS 等组内 <repo>/repo-docs/，≤300md/仓，全带 README；csunny/DB-GPT 跳过=新家 eosphoros-ai/DB-GPT 已有 deepwiki）；**坑钉版：兜底产物存在性判据必须 `_filelist.txt` 非空**（-f 判据被 mkdir+touch 残留的空壳骗过 17/17）。research-artifact 77 仓已随全量兜底收割（1211 未收录仓 repo-docs 全量落地 2026-11-10：非空 1198+无文档 13）。allenai（28%）与 google-deepmind（34%）是这个盲区的重灾区。

## 4. 收录转化的时间规律（跨四轮钉版汇总）

| 窗口 | 队列 | 转化率 |
|---|---|---|
| 3 天（10-26→10-29） | 1212 | 0% |
| 2 天（11-02→11-04） | 5 | 0% |
| 1 天（10-31 browser-use） | 33 | 0% |
| 3h+（android 轮） | 99 | 0%（匿名触发不执行） |
| **11 天（10-29→11-09 本轮）** | **1212** | **0.41%（5 仓）** |

**结论**：收录决定权在 DeepWiki 后台，速率 ~0.04%/天，短窗重探零收益，2-4 周一轮是合理节奏。匿名触发索引（jina GET）经 android/AgentEco/oj 三轮证伪，不必再试。

## 5. 其他盲区与数据缺口

1. **坏仓 16 全部定性（2026-11-09 修复轮）**：7 仓重 clone 成功（nvidia-code-mgmt、TextWorld、debug-gym、BotFramework-WebChat、onnxruntime-inference-examples、agent-academy——巨仓用 depth 1、prompty 走 gh-proxy）；**8 仓终态=GitHub 侧空仓库**（ADLR、SKA×2、starling、.github、codemender、hugs-gcp-marketplace、homebrew-claude——三通道均"克隆成功但空仓库"，组织配置仓/新建未推仓）；agent-lightning-v020 为 worktree 预期内。坑钉版：`clone exit 0 + "您似乎克隆了一个空仓库" = 远端空仓信号，勿当通道故障重试`。
2. **star 数据缺口两层**：①缺数据 210→（补齐中：search API 5-org 打包+repos API 兜底，star_fill_all.py 幂等循环）——10-30 清单后新增 microsoft 115+openJiuwen-ai 26+散 org ~69；②notfound 184=10-30 轮 search 已确认上游改名/删库的仓（tier '?' 终态，非待补）。
3. **巨仓 11 个 >20k 文件**（awesome-agents 203k/Dependency-Patterns 152k/BEEP 105k…）：understand 排队前必须 .understandignore 裁剪（vLLM/DeepChat 轮钉版），否则单仓批数爆炸。
4. **跨集群重复**：inventory-dups.tsv 已记 28+；agent-projects/HKUDS 与 HKUDS/ 组目录级别的镜像重复（AutoAgent 双份 clone）属磁盘浪费，不产生知识缺口。

## 6. 替代知识路径（未收录≠无知识）

- **repo-docs 兜底**：openJiuwen 5 仓、browser-use 33 仓模式可复制到任意未收录仓（脚本 pipeline-bin 有现成 repo_docs_harvest.sh）
- **understand 图谱**：C 层长尾里值得深读的仓（活跃 552 个里挑）是 understand 队列的真实来源；A 层队列已有 a-tier-queue.tsv（另一实例推进中）
- **定期重探**：建议 2-4 周后重跑本轮 worker（ars2_worker.sh 幂等断点续跑，改状态目录即可）
