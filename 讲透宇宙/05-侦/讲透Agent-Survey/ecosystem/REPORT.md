# agent-repos 全仓群解析与综合报告

> 生成：2026-11-09 · 范围：/usr-data/data2/repos/agent-repos 全部 2549 个 git 仓 · 数据：repos-scored.tsv（2549 行全维度）
> 前序轮：10-26 首轮（2427 仓）→ 10-29 ar 轮（2492 仓，53 新抓/1212 未收录）→ **本轮 ars2 增量重探（1245 仓）+ 本报告**
> 方法：collect_parse.py（本地 git+文件树 16 线程采集）× classify_join.py（18 主题关键词分类，README 为主 + DeepWiki INDEX 减权增强）× manifest-inventory.jsonl（star/tier）

## 0. 一页速览

| 维度 | 数字 |
|---|---|
| git 仓总数 | **2549**（GitHub slug 2543 · NO_REMOTE/非 GitHub 6） |
| 语言主导 | **Python 1302 (51%)** · Markdown 395 · TypeScript 160 · C++ 88 · Go 73 · Rust 55 · CUDA 18 |
| 活跃度 | **2026 年内有提交 1544 (61%)** · 2025:307 · ≤2023:464（历史档案） |
| star 分层 | A(>10k) **243** · B(>1k) 391 · C 1909 · 未知 3（GONE）——210 未知全量补齐；改名仓新家 5 仓 clone+收录后 +5 A 层 |
| DeepWiki 覆盖 | **1305+ 唯一 slug TRUE_100**（path 口径 1325，改名新家 5 仓加入后）；未收录 1211 |
| 本轮增量 | 1245 重探 → **31 新收录全 TRUE_100**（原 1212 中 5 仓零星转化 + 新仓 26） |
| 关键盲区 | **A 层 243 真未收录 3**（e2b 14.8k/privateGPT 57.6k/swe-agent 20.7k★——收录非纯 star 函数）+7 旧 slug 镜像行（新家已收录）；B 层 15+2；缺口 ~99% 在 C 层长尾；research-artifact 覆盖率仅 7% |

## 1. 集群结构：谁在这个仓群里

16 个集群目录，规模两极分化：

| 集群 | 仓数 | 主体 | DeepWiki 覆盖率 |
|---|---|---|---|
| NVIDIA | 644 | GPU 全栈（CUDA/驱动/网络/机器人/生信/DL 参考实现） | 44% |
| allenai | 413 | NLP 论文 artifact 海 + OLMo/Beaker 基础设施 | **28%（最低）** |
| google-deepmind | 324 | 研究 artifact + AlphaFold/数学/RL 旗舰 | 34% |
| huggingface | 296 | transformers 生态 + 课程 + hub 工具 | 46% |
| microsoft | 229 | AutoGen/BitNet/AI 教程 + 基础设施 | 77% |
| openai | 135 | codex/whisper/baselines + cookbook | 82% |
| agent-projects | 63 | 跨 org 精选 agent 项目（A 层富集） | 100%（收录者） |
| anthropics | 72 | skills/SDK/cookbook | 68% |
| openJiuwen-ai | 26 | 九文 swarm agent 全家桶（国产） | 80% |
| HKUDS | 24 | 港大 Data Intelligence 实验室（RAG 线富集） | 92% |
| prompt | 5 | 系统提示词泄露/集合（全部 super-star） | 4/4 |
| repo/agents-from-scratch 等散组 | ~50 | awesome-agents/awesome-agent-skills 镜像 + 单仓 | 高 |

三个"集群人格"清晰：**厂商全栈仓**（NVIDIA/microsoft：基础设施+参考实现）、**学术 artifact 海**（allenai/google-deepmind：一仓一论文）、**社区精选**（agent-projects/prompt：star 极高密度）。

## 2. 生态主题版图（18 主题 × 2549 仓）

分类方法：仓库名 ×3 权重 + README 正文 ×1 + DeepWiki INDEX 减半权重，关键词规则打分（方法局限：关键词分类对 cross-cutting 仓有 ±10% 噪声，如 mcp-tools 类吸入了部分 MCP 兼容的框架仓）。

| 主题 | 仓数 | A 层 | B 层 | DeepWiki 覆盖 | 解读 |
|---|---|---|---|---|---|
| gpu-systems-llm | 376 | 16 | 49 | 53% | 最大类：NVIDIA 全栈 + 推理引擎 + CUDA/通信/编译 |
| mcp-tools（含 skills 生态） | 373 | 65 | 106 | **97%** | awesome-agent-skills 集群主力；DeepWiki 对此生态收录偏好极强 |
| training-data | 253 | 14 | 30 | 53% | 训练/微调/数据集/合成数据 |
| awesome-learn | 204 | 18 | 33 | 52% | 教程/清单/cookbook（generative-ai-for-beginners 122k★ 领衔） |
| eval-safety | 194 | 7 | 24 | 54% | benchmark/安全/对齐/红队 |
| infra-platform | 172 | 26 | 21 | 59% | 云原生/存储/网关/DevOps |
| multimodal | 153 | 12 | 24 | 48% | 视觉/语音/视频/世界模型 |
| research-artifact | 83 | 0 | 0 | **7%** | 论文配套代码——DeepWiki 盲区主体 |
| agent-framework | 81 | 16 | 30 | 82% | langchain/langgraph/AutoGen/agent-runtime 等骨架仓 |
| coding-agent | 69 | 14 | 7 | 54% | aider/codex/claude-code/skills 类 CLI |
| research-agent | 50 | 3 | 4 | 30% | deep research/科研自动化 |
| robotics-sim | 49 | 3 | 11 | 52% | Isaac/MuJoCo/ROS/驾驶 |
| apps-chat | 42 | 7 | 9 | 69% | 垂直应用（openclaw 393k★ 领衔） |
| rag-memory | 43 | 4 | 8 | 55% | RAG/记忆/向量检索（HKUDS 富集） |
| science-bio | 38 | 3 | 3 | 55% | 蛋白/分子/生信 |
| prompt-skills | 24 | 6 | 0 | 46% | 系统提示词集合/泄露（本轮新抓 4/4 全收录） |
| browser-computer-use | 12 | 1 | 4 | 75% | 浏览器/GUI 自动化（browser-use 集群在别处） |
| other | 327 | 0 | 4 | 0% | NVIDIA 硬件杂项（驱动脚本/固件工具）+ 无 README 空仓 |

**结构性观察：**
1. **"agent" 名义下的仓群实际是 AI 全谱系**：真正的 agent 框架/应用（framework+coding+research+browser+rag+apps）约 300 仓占 12%，其余是 LLM 系统栈（GPU/推理/训练 629）、多模态、评测、学习材料、学术 artifact——仓库收集口径是"AI×agent 大生态"而非纯 agent。
2. **A 层 238 仓的分布佐证 2026 生态热点**：coding-agent + skills/mcp 类（claude-code/codex/superpowers/skills 生态）是 star 绝对头部（前 20 名中 11 个），超过经典框架（langchain 148k/dify 160k）——**"个人 coding agent + 技能生态"是当前社区价值共识中心**。
3. **MCP/skills 生态收录率 97% 是异常值**：DeepWiki 后台对此类仓几乎来者不拒，与 research-artifact 7% 形成两个极端——收录决定权近似"社区热度加权"。

## 3. DeepWiki 覆盖版图与收录规律

### 3.1 覆盖现状（本轮 ars2 后）

- **1304/2525 唯一 slug = 51.8% 收录且产物 TRUE_100**（path 口径 1320；镜像重复行 HKUDS/AutoAgent、HKUDS/nanobot 等已并；历史各轮抓取+本轮 31 增量，全部经 dw_reconcile 全层级对账）
- 未收录 1211 = 重探终态（放弃清单-ars2.txt；star 补齐后重建 scored 表微调 3）；7 个为新增仓（HKUDS 2 + openJiuwen 5 三探零转化）
- org 级：langchain-ai 100% · HKUDS 92% · openai 82% · microsoft 77% · anthropics 68% · huggingface 46% · NVIDIA 44% · google-deepmind 34% · **allenai 28%**

### 3.2 收录决定权的定量实证（本轮修正）

| 窗口 | 队列 | 转化 |
|---|---|---|
| 10-26→10-29（3 天） | 1212 | **0** |
| 11-02→11-04（2 天） | openJiuwen 5 | 0 |
| 10-29→11-09（**11 天**） | 1212 | **5（0.41%）** |

**钉版修正**：后台收录不是绝对冻结，是持续缓慢零星转化（~0.04%/天量级）。周期性重探有真实但微小的收益率；转化者多为近期有活动/有 star 增长的仓（When2Call/halos 是 NVIDIA 近月新仓）。短窗（<1 周）重探不划算，2-4 周一轮合理。

### 3.3 收录偏好画像（哪些仓更容易被收录）

- **star 分层近单调但有例外**：A 层 243 仓真未收录仅 3（e2b 14.8k/privateGPT 57.6k/swe-agent 20.7k★，swe-agent 13 天重探仍 NOT_INDEXED——**收录不是纯 star 函数**，社区热度×生态中心度才是近似量）· B 层 391 仓缺口 15+2 改名 · C 层收录 ~40%。改名仓 5 新家（crewAI/llama_index/letta/agno/DB-GPT）已 clone+全 TRUE_100（79/64/10/100/62 页），旧 slug 7 行为镜像残留
- **主题偏好**：mcp/skills 97% ≫ agent-framework 82% > apps 69% > gpu/训练/评测 ~53% > research-artifact 7%
- **结论**：DeepWiki 索引策略 ≈ 社区热度 + 生态中心度加权。个人小仓与论文 artifact 是系统性不被服务的群体——**understand 图谱是他们的唯一知识源**（10-26 轮钉版再证）。

## 4. 本轮（ars2）战果明细

- **31 仓新收录，31/31 reconcile TRUE_100 零缺口**：
  - 原 1212 队列零星转化 5：NVIDIA/When2Call、NVIDIA/halos-outside-in-safety、allenai/asta-bench-leaderboard、allenai/panda、microsoft/dstoolkit-mlops-v2
  - HKUDS 新组 21（AgentPilot/AutoSwarm 未收录）：LightRAG 40614★、CLI-Anything 58476★、DeepTutor 57197★、nanobot 49945★、Vibe-Trading 37923★、RAG-Anything 24468★、AI-Trader 23195★、DeepCode 16827★、OpenHarness 16191★、ViMax 12878★ 等——**一次补齐一个 A 层富集实验室的全谱**
  - prompt 组 4/4：prompts.chat 176611★、system_prompts_leaks 71051★、CL4R1T4S 51843★、leaked-system-prompts 15013★
  - ghidra 98869★（61 页；manifest-ar 曾漏收的顶层散仓，补探即收录）
- 新组 README 落位：讲透HKUDS（21 仓）· 讲透prompt（4 仓）· 讲透ghidra；讲透microsoft/+1 · 讲透allenai/+2 · 讲透NVIDIA/+1 行
- 2 个上游 502（google-deepmind/neptune、openai/openai-live-console）重试后判 NOT_INDEXED 终态

## 5. 规模与工程信号

- **巨仓 11 个（>20k 文件）**：kyrolabs/awesome-agents 202871 · NVIDIA/Dependency-Patterns 151750 · allenai/BEEP 104642 · fermats-last-theorem 62651 · grace-kernel 75260 · cuda-gdb 41070 · ai-infra-book 37979 · openclaw 32618 · VoltAgent/awesome-agent-skills 33122 · PeerRead 25772 · edk2-redfish-client 23263——**understand 图谱排队前必须 .understandignore 裁剪**（vLLM/DeepChat 轮钉版），否则批数爆炸
- **坏仓 16 个全部定性（修复轮终态）**：7 仓重 clone 成功（nvidia-code-mgmt/TextWorld/debug-gym/BotFramework-WebChat/onnxruntime-inference-examples/agent-academy 巨仓 depth1 + prompty 走 gh-proxy）；**8 仓=GitHub 侧空仓库**（ADLR/SKA×2/starling/.github/codemender/hugs-gcp-marketplace/homebrew-claude，`clone exit 0 + "您似乎克隆了一个空仓库"`=远端空仓信号，勿当通道故障重试）；agent-lightning-v020=worktree 预期内
- **star 补齐终态（✅ 20:1x）**：210 未知全定性=207 数字+3 GONE。分层 A 215→238→**243**（+23 新晋 +5 改名新家）。坑钉版：`repo:` 非 repositories-search 合法限定符（422）；60/hr 按 IP 滚动、clash 出口=独立配额池；改名仓 star 跟 301。**改名仓空壳坑（新钉版）**：10-26 轮对旧 slug（已 301）探测 NOT_INDEXED 后残留 mkdir 空目录（AgentEco 组 8 个 `{org}_{name}/deepwiki` 零文件），盘点时误判"有产物"——空壳须 rmdir 清除，正确处理=clone 新家 slug 重新进线（本轮 5/5 新家全收录实证）

## 6. 与既有知识资产的衔接

- A 层 deepwiki 产物（1320 仓 TRUE_100 path 口径）已就位 → understand 图谱队列在 a-tier-queue.tsv/nv-understand-queue.tsv（另一实例在推进 NVIDIA A 层线，本报告不重排其队列）
- 报告原料可复用：repos-scored.tsv 支持任意维度切片（`awk -F'\t'` 即查）；讲透{HKUDS,prompt,ghidra} 新组 README 已含逐仓页数

## 7. 方法与局限（诚实声明）

1. 主题分类是关键词规则（非 LLM 判读），对交叉领域仓有误分：mcp-tools 类吸入 MCP 兼容框架（如 lagent）、个别明显误分（opencode→science-bio）。总量级与结构性结论稳健，单仓标签查询时建议看 README 原文。
2. star/tier 来自 10-30 manifest-inventory 快照 + 本轮 34 仓补齐 + star-fill 210 全量补齐（+23 新晋 A 层）；改名仓（301 跟随后）的 star 是新家数据，旧 slug 镜像行沿用。
3. n_files 是工作树实存文件计数（depth≤6、剪 node_modules 等），与 git tracked 口径有差。
4. DeepWiki TRUE_100 指结构全层级对账 MISSING=0；内容质量以 DeepWiki 生成质量为上限。

---
数据文件：`SYNTHESIS/DATA/repos-scored.tsv`（2549×14 列）· `repos-parsed.tsv`（原始采集）· `star-ars2.tsv` · 台账：`deepwiki-batch/PROGRESS-synth.md` · 深析：`REPRESENTATIVE.md` · 盲区：`BLINDSPOTS.md`
