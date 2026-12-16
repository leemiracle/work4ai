---
unit: card-writing
title: 弹药目录：writing 线
type: card
source: catalog/writing.md
level: 工程
topics: [弹药目录, writing 线, 三真指标, Fountain 格式, Twine, AI 长篇小说 Agent, 世界观一致性, 编剧 skill, 跨媒介改编, novel-to-game, 三线内容桥]
related: [card-gameai, card-shortdrama, card-rating, verify-07-novel-to-game, verify-09-screenwriting-skills, verify-11-h4-writing-zhipu, verify-14-serialization, doc-brief]
---
# writing 线弹药目录：81 仓候选池里按需求精选评级，三个 ★ 分别落在格式层、编剧 skill 与 novel-to-game 桥（76 行）
writing 线（小说与剧本，内容宇宙源头工厂）的弹药目录（L3）：候选池是 `writing/manifest-writing.tsv` 81 仓、4 分类、star>100 门槛，本文件按需求条目精选＋评级（L3）。对 agent 的用处：问「写小说/剧本该拿哪个开源件」时先看四层各自的结论与接入建议，再按验证记录去核。

## 根本价值
解决「writing 线哪些仓值得接、以什么姿势接」。独特之处是给出了本线的关注维度——中文产出质量、世界观一致性机制、百万字连载工程化（L4），以及一个结构性判断：W2 这一层没有基座仓，正确姿势是抽机制而不是选平台（L39）。

## 关键结论
- 评级口径同 gameai.md（三真指标·初判·Phase 2 升格）（L4）；表头三真列记作「三真(微/接/协)」（L9、L23）。
- 执行环境：文本生成走智谱 glm-5.3（订阅内含，无额外资费）；封面 T2I 三路径（国产卡/钱包另扣 API/外包）；文本主线不受 GPU 约束，是四线中执行环境最宽松的（L5）。
- W1 结论：Fountain＝剧本写作事实标准格式（纯文本 screenplay 协议化 20 年），AI 产剧本直接用 Fountain、下游工具链全通，评 ★(格式层)、三真 弱·强·强（L11）；Twine＝互动叙事事实标准（HTML 产出＋Twee 格式），与 gameai 的 VN/文字冒险线直接桥接，评 ★（L12）。
- W1 的机制样本：Narcooo/inkos（11.1k）是状态文件＋连续性审计 agent，「防设定漂移」工程化样本（L13）；bibisco 的人物卡机制可参考（L16）。
- W2 层画像：60+ 仓几乎全部 2025-2026 新生、三真普遍弱（无被微调生态）——判定是「拆管线机制，不选平台」（L21）。
- W2 层判定：无 ★，这层没有「被微调/被协议化」的基座仓，全部是应用层实验；正确姿势＝以自家管线（圣经/大纲/章纲/伏笔账本）为主干，从此层抽取一致性机制（tianming 快照＋门禁、arboris、novel-creator-skill 记忆、500+章工程化经验）（L39）。
- W2 里「记忆与一致性机制最密集带」是一批 269-1.6k 的小仓，结论 ●(机制)，按机制抽、不整仓采用（L35）。
- W3：jtydhr88/screenwriting-skills（2.0k，MIT）是职业编剧 skill 包，评 ★(skill)，直接并入 writing 管线（L45）；Vi7QY/screenwriter-skill 的 37 条判据评审是「AI 剧本质检」机制样本（L49）。
- W4：zenstory-ai/novel-to-game（1.0k，MIT）是小说→可玩游戏 skill，评 ★(桥)，目录对该行的说明是「Phase 2 验证『改编链是否真通』」（L56）；tyxben/AI_novel 是小说一键转短视频推文，writing↔shortdrama 桥（L58）。
- 结构发现：writing 是源头、gameai/drama 是出口，W4 三仓是闭环的物理连接点，优先级高于其在各线内的 star 排位（L69-76）。
- 本线三个缺口：平台规则/稿酬数据（非仓库类，Phase 1 RESEARCH 用 curl 抓官方页面）（L62）；爆款语料（版权敏感，用平台公开免费章节）（L63）；中文长文评测基准（可选外求，实际靠人工抽检＋平台数据）（L64）。

## 去哪查
- L1-5 文首：消费方、候选池规模、评级口径、本线关注维度、执行环境
- L7-18 W1 传统写作/剧本工具（wcat1）：格式层两家 ★＋长尾一行
- L19-40 W2 AI 长篇小说 Agent（wcat2，本线主战场，60+ 仓）：L21 层画像／L23-37 机制比对表／L39 层判定
- L41-51 W3 编剧 Skill（wcat3）：★(skill) 一行＋四个 ●/○
- L52-59 W4 跨媒介改编（wcat4）：★(桥) novel-to-game＋两个桥
- L60-65 本线缺口汇总：三条
- L66-76 三线内容桥：ASCII 图＋优先级判断（L76）

## 何时来查
- 问「AI 写剧本该用什么格式、编剧 skill 用哪个」→ 先读本 digest，再读 L11、L41-51
- 问「想写长篇小说，有没有现成开源 agent 平台可直接用」→ 读 L21、L39（答案是无 ★，抽机制）
- 问「小说怎么接到游戏或短剧」→ 读 L52-59、L66-76，再读 verify-07-novel-to-game
- 问「★／●／○ 与三真(微/接/协)怎么读」→ 本件不含图例，读 card-rating 与 card-gameai 文首

## 局限与勘误
- 本件是 Phase 2 验证之前的快照：novel-to-game 一行写的是「Phase 2 验证『改编链是否真通』」（L56）；验证结果不在本件，见 verify-07-novel-to-game。
- 星数与三真均为初判口径（L4），本件未附逐仓证据；图例（★/●/○ 含义）本件未写，指向 gameai.md（L4）。
- 缺口三条源件自己标为非仓库类或可选外求（L62-64）；其中评测基准「实际靠人工抽检＋平台数据」（L64）。
- 源件未见验收 caveat。
