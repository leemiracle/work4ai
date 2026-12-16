# catalog: writing — 弹药目录

> 消费方：`../../writing/`（小说与剧本，内容宇宙源头工厂）。全量候选池=`writing/manifest-writing.tsv`（81 仓，4 分类，star>100 门槛+license 列）；本文件按需求条目精选+评级。
> 评级口径同 gameai.md（三真指标·初判·Phase 2 升格）。本线特有关注：**中文产出质量、世界观一致性机制、百万字连载工程化**——这是 BRIEF 工作流设计（圣经/大纲/章纲/伏笔账本）的直接对标维度。
> 执行环境：文本生成走智谱 glm-5.3（订阅内含，无额外资费）；封面 T2I 三路径（国产卡/钱包另扣 API/外包），文本主线不受 GPU 约束——**四线中执行环境最宽松**。

## W1 传统写作/剧本工具（wcat1——地基，多数非 AI 但定义了格式标准）

| 项目 | ★ | 三真(微/接/协) | 结论 | 接入建议 |
|---|---:|---|---|---|
| **Fountain 格式系**（mattdaly/Fountain.js 271·nyousefi/Fountain 689停·piersdeseilligny/betterfountain 455·rnkn/fountain-mode 444·ifrost/afterwriting 280·setpixel/storyboard-fountain 205） | — | 弱·强·**强** | ★(格式层) | **Fountain=剧本写作事实标准格式**（纯文本 screenplay 协议化 20 年）——AI 产剧本直接用 Fountain，下游工具链全通 |
| klembot/twinejs | 2.9k | 强·中·**强** | ★ | Twine=互动叙事事实标准（HTML 产出+Twee 格式）——**与 gameai 的 VN/文字冒险线直接桥接**：AI 产 Twee→Twine 渲染 |
| Narcooo/inkos | 11.1k | 弱·中·中 | ● | InkOS：状态文件+连续性审计 agent——**「防设定漂移」工程化样本**，对 BRIEF 圣经机制有直接参考 |
| saga-soft/novelWriter | 3.2k | 中·中·弱 | ● | Python 长篇写作 IDE（章节/备注/一致性），无 AI 但结构管理范式成熟 |
| Zettlr/Zettlr | 13.9k | 中·中·中 | ● | 学术 markdown 写作；通用编辑层备选 |
| andreafeccomandi/bibisco | 775 | 弱·中·弱 | ○ | 人物/时间线/关系管理——**人物卡机制**参考 |
| olivierkes/manuskript / KDE/ghostwriter / trelby / teriflix/scrite / lmparppei/Beat / brsloan/warewoolf / EthanYoQ/Pagekin / aardappel/treesheets / lazerwalker/twine-app-builder | 205-5k | — | ○ | 长尾备选（Pagekin RAG+本地优先值得一看） |

## W2 AI 长篇小说 Agent（wcat2——本线主战场，60+ 仓）

**层画像**：60+ 仓几乎全部 2025-2026 新生、三真普遍弱（无被微调生态）——与 dcat1 同一判定：**拆管线机制，不选「平台」**。机制维度比对（世界观/记忆/多 agent/工程化）：

| 项目 | ★ | 机制特色 | 三真初判 | 结论 | 接入建议 |
|---|---:|---|---|---|---|
| steven-tey/novel | 16.5k | Notion 式 AI 补全（轻交互） | 弱·中·无 | ● | 产品形态参考；Apache-2.0 |
| zenstory-ai/oh-story-claudecode | 8.5k | 同族 oh-story-dsh 在短剧线——**跨线产品族** | 弱·中·弱 | ● | skill 形态，改造成本低；MIT |
| lingfengQAQ/webnovel-writer | 7.9k | **中文网文**垂直 | 弱·中·弱 | ● | GPL-3.0；中文网文工作流样本 |
| YILING0013/AI_NovelGenerator | 6.4k | 章节+一致性检查老牌 | 弱·中·弱 | ● | AGPL；教程流传广 |
| PenglongHuang/chinese-novelist-skill | 4.8k | 中文网文 **skill** 形态 | 弱·中·弱 | ● | MIT；直接可改造进智谱 agent |
| BlinkDL/AI-Writer | 3.9k | RWKV 网文**模型**（非 agent） | 中·弱·弱 | ○ | 模型线与 agent 线分叉点；本地推理不可行（无 CUDA） |
| ExplosiveCoderflome/AI-Novel-Writing-Assistant | 3.4k | **Agent+世界观+RAG** 三件套 | 弱·中·弱 | ● | 世界观机制对标样本 |
| xiamuceer-j/MuMuAINovel / iniwap/AIWriteX / voocel/ainovel-cli | 2.2-3.3k | 中文系工具 | 弱·弱·无 | ○ | 样本池 |
| NousResearch/autonovel | 1.7k | Hermes Agent **自主长篇实验** | 弱·弱·无 | ○ | 「AI 自主写完一本书」实验记录，方法论参考 |
| hughhowey/neo | 1.7k | **小说家本人**（休豪伊）开发 | 弱·弱·无 | ○ | 作者视角的 AI 写作——业界信号仓 |
| t59688/arboris-novel / tianming-novel-ai-writer(15维快照+6道门禁) / jingtai123/Novel-Control-Station-Skill(图式回忆) / leenbj/novel-creator-skill(百万字文件级记忆) / LAY-lgtm/novel-writing-framework(**500+章实战工程化**) / RhythmicWave/NovelForge(JSON Schema 结构化) | 269-1.6k | **记忆与一致性机制最密集带** | 弱·弱·无 | ●(机制) | 这批小仓是「世界观一致性/长程记忆」机制的金矿——按机制抽 demolish，不整仓采用 |
| MaoXiaoYuZ/Long-Novel-GPT | 1.3k | 早期长文流式生成 | 弱·中·弱 | ○ | 停更 2025-11；历史地位参考 |
| mind-protocol/terminal-velocity / yuanbw2025/storyforge / alfredxw/denova / Deng-m1/MaliangAINovalWriter / modoojunko/awesome-novel-agent(索引) / 其余 30+ 长尾 | 155-1.1k | — | 弱·弱·无 | ○ | 长尾池，按需抽 |

**层判定**：无 ★——**这层没有「被微调/被协议化」的基座仓**，全部是应用层实验。writing 项目的正确姿势=以自家管线（圣经/大纲/章纲/伏笔账本）为主干，从此层**抽取一致性机制**（tianming 快照+门禁、arboris、novel-creator-skill 记忆、500+章工程化经验）。

## W3 编剧 Skill（wcat3——skill 形态=agent 生态原生）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| jtydhr88/screenwriting-skills | 2.0k | 弱·中·弱 | ★(skill) | **职业编剧 skill 包**（MIT）——短剧/影视剧本规则库，直接并入 writing 管线 |
| eternityspring/shuohao-skills | 6.5k | 弱·中·弱 | ● | 短剧线已有（dup）；skill 合集规模最大 |
| looplj/reveric | 816 | 弱·弱·无 | ● | Agent Native 创作工作台；AGPL |
| zhaihao118/Micro-Drama-Skills | 333 | 弱·弱·无 | ● | **微短剧专用** skill——节奏公式（前 3 秒钩子）对标 |
| Vi7QY/screenwriter-skill | 104 | 弱·弱·无 | ○ | 37 条判据评审——**「AI 剧本质检」机制样本** |
| 0xsline/short-drama(×停更) / Shanyin-ai/shanyin-screenwriting-master | — | — | ○ | 短剧线 dup，主战场在 drama catalog |

## W4 跨媒介改编（wcat4——内容宇宙闭环的关键层）

| 项目 | ★ | 三真 | 结论 | 接入 |
|---|---:|---|---|---|
| zenstory-ai/novel-to-game | 1.0k | 弱·弱·无 | ★(桥) | **小说→可玩游戏 skill**——writing↔gameai 双线官方桥；MIT；Phase 2 验证「改编链是否真通」 |
| hulutech-web/novel-video-workflow | 345 | 弱·弱·无 | ● | 全本地小说转视频——CPU 管线可行性样本 |
| tyxben/AI_novel | 267 | 弱·弱·无 | ● | 小说一键转**短视频推文**——writing↔shortdrama 桥（小说推文是网文变现成熟形态） |

## 本线缺口汇总

1. **平台规则/稿酬数据**（起点/番茄/七猫分成、AI 申报政策）——非仓库类，Phase 1 RESEARCH 用 curl 抓官方页面
2. **爆款语料**（拆解 3-5 部用的文本）——版权敏感，用平台公开免费章节
3. 中文长文**评测基准**（判断 AI 章节质量的标尺）——可选外求（如 CEval 系无关，实际靠人工抽检+平台数据）

## 三线内容桥（本库视角的结构发现）

```
novel(网文) ──novel-to-game skill──> gameai(游戏剧情)
   │                                  ↑
   ├─tyxben/AI_novel──> 推文短视频    │
   └─hulutech/novel-video-workflow    │
        ↓                             │
   shortdrama(剧本改编) ──同一内容宇宙──┘
```
writing 是源头、gameai/drama 是出口——**W4 三仓是闭环的物理连接点**，优先级高于其在各线内的 star 排位。
