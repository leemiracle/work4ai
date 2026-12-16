# 开源宇宙测绘报告 — 以社区索引层（awesome 生态）为镜

> 生成: 2026-11-12。方法: GitHub topics {awesome, awesome-list, resources, lists} → search API 按星枚举 → **482 个综合/索引仓**（desc 全量）→ **474 份 README 全文语料（44MB）** → 链接聚合出 **74,093 个被索引项目**。
> 用户令：利用综合类仓库对所有开源项目做个总结；描述与 README 是语料本体。

## 一、语料与资产（可复用）

| 资产 | 位置 | 规模 |
|---|---|---|
| 索引仓清单（slug/star/desc/活性） | `topics-universe.tsv` | 482 行 |
| README 全文语料 | `readmes/*.md` | 474 份 / 44MB（8 MISS=改名仓） |
| 被索引项目宇宙（slug × 被引次数 × 引用源） | `indexed-universe.tsv` | 74,093 行 |
| 聚合统计 | `agg-stats.json` | 共识层/单仓密度 |
| 原始 JSON | `raw/` | 7 个 search 分页 |

## 二、索引层本体画像（"组织知识"的生态位）

1. **组织知识的星数 > 任何被组织的知识**：索引仓星数合计 **1005 万**。头部：build-your-own-x 56.2万 / sindresorhus/awesome 53.6万 / public-apis 49.8万 / awesome-selfhosted 33.6万 / awesome-python 33.4万。"给开源宇宙编目"本身就是开源宇宙里最吸星的品类——价值捕获定律在索引层的极端体现。
2. **索引层在代谢，权力在换血**：482 仓中 2026 年仍活跃 317（66%），2025 前停更 146，archived 19。经典手册型（the-book-of-secret-knowledge 2024-11 停、awesome-interview-questions 已归档）退场；2026 新贵全是 AI 系：awesome-claude-code 5.78万★、awesome-openclaw-skills 5.37万★（5,400+ skills 条目）。
3. **根索引的结构**：sindresorhus/awesome 的顶层分类 ≈ 社区对全宇宙的官方世界观：Platforms / Programming Languages / Front-End / Back-End / CS / Big Data / Theory / Books / Editors / Gaming / Security / CMS / Decentralized Systems / Misc——**AI 不在其中**（它是 2015 年确立的分类学，AI 浪潮外溢成了自己的独立索引宇宙）。
4. **索引仓本体分类**（482 仓按主题）：AI/LLM 52（最大命名类别）> 前端/设计 37 > 学习/教育 18 > 安全 15 > 数据 8；语言生态系普遍存在（Go/Rust/React/Android/Swift 各 2-4 个竞争索引）；136 个长尾领域专题（钓鱼/量化自我/Emacs/Solidity…）——**长尾专题是索引层的主体形态**。

## 三、被索引宇宙（74,093 项目）的结构

- **语言生态是骨架**：单索引链接密度 top：awesome-dsh-plugin 10,210（插件目录）/ awesome-go 2,941 / awesome-zsh-plugins 2,785 / awesome-rust 1,801 / awesome-cpp 1,058。Go/Rust 索引走"收录一切"路线，awesome-python 高度精选（仅 530 条）——**索引策略即社区文化**。
- **自托管是最大的应用品类**（1,071 项，来自单一索引）：开源应用的主体形态 = "替代商业服务的基础设施"（vaultwarden→1Password、mattermost→Slack、Ghost→Substack、joplin→Evernote）。
- **共识层极薄**：被 ≥2 索引引用的仅 **12,186 / 74,093 = 16.4%**；≥3 引用的更少。开源宇宙高度长尾、碎片化——每个领域索引各编各的目录，跨域共识项目是极少数。

## 四、共识层名单（社区公选的"全宇宙代表作"）

按被引次数（剔除索引本身后的真实工具/项目）：

| 项目 | 被引 | 身份 |
|---|---:|---|
| junegunn/fzf | 18× | 模糊查找器——**真实工具共识第一** |
| ajeetdsouza/zoxide | 14× | 智能 cd |
| laurent22/joplin | 14× | 笔记（自托管代表） |
| ollama/ollama | 13× | 本地 LLM 运行时（AI 系唯一进头部） |
| tensorflow/tensorflow | 13× | 训练框架 |
| comet-ml/opik | 13× | LLM 评测（2026 新进） |
| mem0ai/mem0 | 12× | Agent 记忆层（2026 新进） |
| sharkdp/fd | 12× | find 替代 |
| danielmiessler/SecLists | 11× | 安全字典 |

**解读**：终端工具（fzf/zoxide/fd）是跨域共识最强的品类——所有开发者无论什么栈都要用；AI 系已挤进共识层（ollama/tensorflow/opik/mem0）但占比还小，与其生态规模不匹配——**AI 宇宙的索引自循环，未汇入经典索引体系**。

## 五、双宇宙分野（本测绘最重要的发现）

74,093 被索引项目 与 我们 agent-repos 全量清单（2,549 仓）**重叠仅 517**（占索引宇宙 0.7%，占 agent 集群 20%）：

- **经典开源宇宙**：由 awesome 体系编目，重心=语言生态/自托管/终端工具/安全，AI 只是 52/482 个索引的专题；
- **AI/agent 宇宙**：自建索引（awesome-chatgpt-prompts 系/awesome-llm 系/skills 生态），自循环、高速代谢，MCP 373 仓、skills 收录率 97%（agent-repos 实数）；
- 两宇宙在 ollama/tensorflow/mem0 等少数枢纽点交汇。**这不是遗漏而是结构：两个编目体系各自为政，开源世界已事实上分裂为"经典基础设施宇宙"与"AI 原生宇宙"。**

## 六、总结（对所有开源项目的五条规律）

1. **编目即权力**：索引层自身是千万星级生态位，且 2026 正被 AI 系新索引接管话语权——谁编目，谁定义"什么值得看"。
2. **宇宙长尾化**：74,093 项目中共识层仅 16%——开源的主体是无数小众领域专题，不是明星项目；任何"全量总结"都必须以长尾为前提而非头部。
3. **自托管=开源应用的主战场**：开源应用层的存在方式是"免费替代 SaaS"，1,071 项自托管目录是最完整的商业软件替代清单。
4. **终端工具是最大公约数**：跨域共识最强的不是框架不是模型，是 fzf/zoxide/fd 这类"每个开发者每天都用"的终端增强——最底层的开发体验共享层。
5. **双宇宙并行**：经典宇宙慢速代谢（66% 活跃、大量 2024 停更），AI 宇宙高速代谢（39 个 AI 索引几乎全部 2026 活跃）；交汇点（ollama/mem0/opik）是观察两宇宙融合的最佳窗口。

## 七、使用建议

- 本语料（44MB README + 74k 宇宙表）可直接喂给 understand/知识库流水线做"开源宇宙知识层"；`indexed-universe.tsv` 的被引次数列天然是**社区共识度评分**，可作为选仓排序特征；
- 共识层 12,186 是"社区公选代表作清单"，适合作为任何跨领域选型的候选池；
- 后续可扩 topic:curated / topic:guide / topic:cheatsheet 把索引宇宙补到 ~1,000 仓级别。

## 复现

```bash
python3 fetch_topics.py      # 482 索引仓（search API 匀速 6.8s）
bash fetch_readmes.sh        # README 经 gh-proxy 镜像多探测抓取
python3 aggregate.py         # 74,093 slug 聚合 + 共识层
python3 classify.py          # 域分类（top-30 版本）
```
