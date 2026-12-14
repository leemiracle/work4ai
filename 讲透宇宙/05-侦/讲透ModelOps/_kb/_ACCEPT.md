# _ACCEPT · model-ops 知识库验收账（2026-12-09）

> 口径：机器闸（`kb_tool.py check`／`support`）＋主会话（glm-5.4）逐锚整行回源抽验；工人自报的计数不作数，字节与锚数以盘上现算为准。抽验工具＝`tools/kb_digest_dump.py`（把每条结论引用的源件行整行打出来过目；产品化前用主会话内联打印器）。

## 1. 首轮 25 单元（digest 由 5.3 工人分五组写；2026-12-09 10:36–11:43）

机器闸：`python3 -B tools/kb_tool.py check --root model-ops --units model-ops/_kb/units.tsv` → **`CHECK result=PASS FAIL=0 WARN=0`**（11:45；源件追加〔图谱补核〕与 §9 后重跑 `sections`，459 行）。字节全部在 800–6000 内（最小 4937、最大 5999）。
`support` 词面支撑筛：656 段里 checked 585、uncheckable 71、flagged 53——**53 条逐条回看，全部是「分句锚继承」造成的假阳**（被标记的分句在 digest 里本有自己的锚，筛子把无锚分句配给了条目末尾的锚）；顺手补 1 处真缺口（总纲 digest「188 克隆」只挂 L278，补 L287）。

| 单元 | 组 | 字节 | 行锚 | 主会话抽验 |
|---|---|---|---|---|
| `doc-00-overview` | KB-D | 5974 | 67 | 5 条整行回源，事实错 0；补 1 锚 |
| `card-01a-peft-align-edit-unlearn` | KB-A | 5975 | 50 | 10 条全部整行回源，事实错 0；去哪查补〔图谱补核〕行 |
| `card-01b-compress-merge-context` | KB-A | 5957 | 47 | 10 条全部整行回源，事实错 0；去哪查补〔图谱补核〕行 |
| `card-02-mapping-family` | KB-A | 5940 | 47 | 10 条整行回源，事实错 0；去哪查补〔图谱补核〕行 |
| `card-03-understanding` | KB-A | 5983 | 52 | 10 条整行回源，事实错 0；去哪查首行 L3→L1（标题行） |
| `card-04-safety-compliance` | KB-B | 5968 | 78 | 10 条整行回源，事实错 0；去哪查补〔图谱补核〕行 |
| `card-05-automation-management` | KB-B | 5999 | 84 | 8 条整行回源，事实错 0 |
| `card-06-deploy-acquire` | KB-B | 5994 | 85 | 10 条整行回源，事实错 0（已含〔图谱补核〕节） |
| `audit-license` | KB-B | 5219 | 55 | digest 全文对读 `LICENSE-AUDIT.md` L10-12、L18、L54、L97-101，事实错 0 |
| `ledger-errata-formal` | KB-E | 5976 | 67 | 4 条整行回源，事实错 0（首版 7212B 超限，工人压到 5976） |
| `unit-vec2vec` | KB-C | 5335 | 45 | 10 条整行回源，事实错 0 |
| `unit-git-re-basin` | KB-C | 5982 | 39 | 9 条整行回源，事实错 0 |
| `unit-sn-net` | KB-C | 5794 | 48 | 10 条整行回源，事实错 0 |
| `unit-openrlhf` | KB-C | 5984 | 54 | 4 条整行回源，事实错 0 |
| `unit-mergekit` | KB-C | 5995 | 41 | 4 条整行回源，事实错 0 |
| `unit-bitsandbytes` | KB-C | 5948 | 46 | 4 条整行回源＋坑清单 4 条对源，事实错 0 |
| `unit-guardrails` | KB-D | 5958 | 40 | 4 条整行回源，事实错 0；主会话改 1 处（摘要转述了源码里的待修标记原词，触发禁词闸，改成「留着待修标记并自述…」） |
| `unit-open-unlearning` | KB-D | 5947 | 42 | 4 条整行回源，事实错 0 |
| `unit-interpret` | KB-D | 5969 | 39 | 3 条整行回源，事实错 0 |
| `unit-huggingface-hub` | KB-D | 5980 | 44 | 3 条整行回源，事实错 0 |
| `unit-art` | KB-D | 5992 | 36 | 3 条整行回源，事实错 0 |
| `doc-proposal-d-queue` | KB-E | 5172 | 34 | 4 条整行回源，事实错 0 |
| `doc-taskbook-gate-addendum` | KB-E | 5682 | 39 | 4 条整行回源，事实错 0 |
| `doc-notes-art-merge` | KB-E | 5077 | 34 | 5 条整行回源，事实错 0；主会话改 1 处（把「源码文件第 400／419 行」写成了 `L400／L419`，被行锚闸判越界，改成文字写法） |
| `doc-notes-hf-merge` | KB-E | 4937 | 28 | 5 条整行回源，事实错 0 |

合计 25 份／144,737 字节／1,241 个行锚（字节与锚数为主会话现算）。**抽验覆盖＝25 份全部经主会话整行回源**（族卡每份 8–10 条、图谱单元与流程件每份 3–10 条，未逐条全量）；`support` 筛全量过、53 条标记逐条回看。

### 工人反馈里记下的规格问题（下次打包前处理）

1. 规格「目标 1.5–4KB、上限 6KB」与图谱单元「去哪查八节全列＋多分句各挂锚」不相容——图谱单元 11 份全部落在 5.3–6.0KB。建议：图谱单元单列目标带 4–6KB。
2. 规格 §5 的分组表是 agent 线的 8 组（KB-A…KB-H＝书与卡），别的线复用时组名会撞——任务书须写明「分组以本线 DISPATCH 为准」。
3. 源件文首（标题行与第一个 H2 之间）没有可读节名，「去哪查」首行按「文首」命名、起点须用 H1 行号。
4. 摘要里转述源码里的待修标记（FIXME 字样）会触发禁词闸——规矩改成「源码里的待办标记写作『待修标记』」。

## 2. 经验卡与 digest（EXP-1／EXP-2；2026-12-09 11:46 起）

机器闸：`python3 -B tools/xref_anchor_check.py experience/<卡>.md`（卡内线内锚：文件存在＋行界）与 `kb_tool.py check`（digest 对卡的行锚）。

### 2.1 EXP-1（部署与基础设施四线；工人 5.3，11:46–12:26 含一次返工）

| 单元 | 卡字节 | 线内锚（逐项过闸） | digest 字节 | 主会话抽验与更正 |
|---|---|---|---|---|
| `exp-offline-vllm-deploy` | 8177 | 81／0 坏 | 4671 | 回该线 `PROGRESS.md` 整行回源 11 处全中；主会话改 2 处：去掉一个 registry 命名空间、单元 id 由含客户名的旧名改为中性名（卡／digest／相关引用共 17 处同步） |
| `exp-kccl` | 8367 | 64／0 坏 | 4030 | 回该线 `README.md`／`FEATURES.md`／`PROGRESS.md` 整行回源 11 处全中；主会话追加 1 条跨线勘误（vLLM 接管增益经异构推理线终判为不可作结构性引用）并同步进 digest |
| `exp-hetero-inference` | 7991 | 70／0 坏 | 4324 | 整行回源 7 处，抓出 1 处真错：吞吐两个数字的归属写反（源件是 native 44.1 vs 真接管 46.4），卡与 digest 同改 |
| `exp-papers-campaign` | 8332 | 72／0 坏 | 4098 | 整行回源 7 处全中；发现该线 `PROGRESS.md` 是活台账（数字已变）——卡末追加一行「活台账提醒」 |

返工记录：三份 digest 首版相对最终卡整体错位（卡在 digest 落盘后又被工人压缩，行号前移；当时经验卡单元尚未登记进 `units.tsv`，工人无从跑机器闸）——**根因＝验证反馈层缺位，不是模型层**；处置＝先把八个经验卡单元登记进 `units.tsv`，再让原工人带 dump 工具逐条重锚（改 3＋1＋2 处），四个 id 的 check 归零。另：两张卡里〔〕内的「；」分隔符统一为逗号（各 11 处），工人自报的时间行有字面「时间」二字（EXP-2 任务书已改）。

### 2.2 EXP-2（语音与端侧四线；工人 5.3，12:17–12:45）

| 单元 | 卡字节 | 线内锚（逐项过闸） | digest 字节 | 主会话抽验与更正 |
|---|---|---|---|---|
| `exp-mx-perf` | 8073 | 66／0 坏 | 4649 | 回该线 `PROGRESS.md`／`DECISIONS.md`／`FEATURES.md` 整行回源 8 处全中；**digest 抓出 4 条错位锚**（D11／D16／D17／D19–D22 四条各差 1–2 行，所引行是别的内容）——机器闸只查越界、查不出这种错，已逐条改正 |
| `exp-speech-asr` | 9580 | 65／0 坏 | 4800 | 回 W3 报告与 Voice-Survey 汇总整行回源 7 处全中；主会话把卡内别名锚（`W3:`×22、`VS README:`×13）改写成完整路径（机器闸才认），去哪查一行同步 |
| `exp-realtime-asr` | 8280 | 77／0 坏 | 3899 | 整行回源 6 处全中；**digest 抓出 1 处数字抄错**（mbs 对照臂 11.11，源件与卡都是 11.10）已改；卡内 `VS README:`×2 改写为绝对路径 |
| `exp-impersonator` | 8159 | 69／0 坏 | 3881 | 整行回源 7 处全中；digest 改 3 处（一个锚指到了讲别的坑的行、一处把「执行特化」的归属写成了方法名、一条结论只挂了半边的锚） |

八张卡合计 66,959 字节、564 个线内锚全部过闸（文件存在＋行界）；两组合计 `exp-*` digest 8 份 34,352 字节。**教训两条**：①机器闸（越界／标题行／字节）对「锚指到了别的行」与「数字抄错」是盲的——这一轮 8 份 exp digest 里 2 份共 5 条是靶子，全靠「把所引行整行打出来对读」抓出；②经验卡单元必须在派工前就登记进 `units.tsv`，否则工人无从自跑机器闸（EXP-1 三份因此返工）。

## 3. 路由 skill 与 agent 卡

- `~/.claude/skills/model-research-kb/SKILL.md`（约 13.4KB，只放导航）与 `~/.claude/agents/model-ops.md`（四模式：研究／应用／教学／知识维护）：文内 3 个绝对路径全部存在，引用的 28 个单元 id 全部在 `units.tsv`。
- 盲测（只带 skill 的 5.3 工人，题库 `_kb/BLINDTEST.md`，答卷 `_kb/_blindtest-answers.md`）：**10/10 通过**——每题答案对且行锚可回源（题 8 的答案来自 `exp-offline-vllm-deploy` 卡；题 10 来自 `learning-path.md` §3／§5）；研究调用 29 次＋落盘 10 次。工人反馈已采纳两条：先验常错表的 bitsandbytes 条补「Lion」关键词、护栏行补「校验器轨」术语。
- **基线（20:34–20:45 补做；不带 skill、不告诉知识库位置、禁读 `model-ops/` 与该 skill／agent 卡的 5.3 工人；答卷 `_kb/_blindtest-baseline.md`）：3.5/10**，研究调用 14 次＋落盘 10 次（比带 skill 的少，因为大半题目它找不到可查的仓、只能凭记忆）。逐题（带 skill 全为「通过」）：

| 题 | 基线得分 | 基线错在哪 |
|---|---|---|
| 1 | 0 | 换成了另一个库（一个机器遗忘竞赛的评分码），没答到配置层的坑 |
| 2 | 0.5 | 工具与「以注册表为准」对；「README 漏了什么」凭记忆答错 |
| 3 | 0 | 「跑不了」对，原因编错（说成缺 ImageNet 权重、jax 双实现）；真实原因是缺一个源码文件＋四处悬空导入 |
| 4 | 0 | 说能做 Permutation Importance（实为死功能）；「没有 Fast 开关」答对 |
| 5 | 0.5 | 两条轨对；脚手架的坑凭记忆说了另一条 |
| 6 | 0.5 | 把 Katib 当作 K8s 场景的推荐（官方已自述 DEPRECATED） |
| 7 | 0.5 | 第一问与仓大致对；Lion 的坑没答到（只给了用法提示） |
| 8 | 1 | 自己在部署线的台账里找到了（该线目录不在禁读区） |
| 9 | 0.5 | lakeFS 说成 Apache-2.0（实为 BSL 1.1 源码可得） |
| 10 | 0 | 顺序凭记忆且不同；自评阈值如实答「不确定」，没编数字 |

读法：基线的失分集中在「凭记忆的自信错」（题 3／4／6／9 正是 skill「先验常错」表里的条目）；代价是带 skill 的研究调用多一倍（29 对 14）。口径限制：两个工人各只跑了一次、不是同一批提示（基线的题干直接贴在提示里，带 skill 的工人自己读题库），调用数不可当严格的成本比。

## 4. 工具（`tools/`，fixer＝5.3；主会话验收）

| 工具 | 验收结果 |
|---|---|
| `kb_build_xref.py` | 连跑两次 `XREF rows=240 missing=0`／`REPO-INDEX rows=307 understand=12`，两份 tsv 的 md5 不变 |
| `kb_digest_dump.py` | `--id card-01a-* --map` 全部 `MAP OK`；本账的全部「整行回源」都是用它做的 |
| `xref_anchor_check.py` | 8 张经验卡 564 锚 `PASS fail=0`（括号内多锚语法按 12:0x 补充规格实现） |
| `mirror_to_work4ai.sh` | `bash -n` 通过；正式执行三次均 `MIRROR … check=PASS`（镜像内 `kb_tool.py check` → `PASS FAIL=0 WARN=0`） |
| `w4_link_check.py` | `LINKS total=189 broken=0` |
| `w4_readme.py`（升级） | 连跑两次除生成时间行外逐字节一致；输出里 `~` 0 处 |

单测 51 个，系统 `python3`（3.12）与 `/usr/bin/python3.8` 各跑一遍均 OK。

## 5. work4ai 镜像与提交

- 镜像：`讲透宇宙/05-侦/讲透ModelOps/`＝组 `README.md`（四层入口，现算状态表）＋`UNDERSTAND.md`＋`_kb/`（33 digest、INDEX 33 行、XREF 240 行、REPO-INDEX 307 行）＋`src/`（64 文件：research 10／experience 8／tools 20＋手册与台账等）＋180 个仓单元目录。
- 脱敏（`tools/mirror-redact.tsv`，5 条字面替换）：镜像内 `src/`、`_kb/` 与组内一方文档（README／UNDERSTAND／onboarding／explain）`~` 残留 0 处；客户名相关词残留 0 处；内网 IP 与凭据样式扫描 0 命中。第三方 DeepWiki／repo-docs 内容未改写（其中的示例 IP 属上游原文）。
- 已知口径：`.gitignore` 的 `*token*`／`.claude/` 等规则会挡掉组内 24 个文件（多为文件名含 token 的 DeepWiki 页与上游仓自带的 `.claude/` 技能），按仓库既有规则不强行加入；镜像内 `src/tools/` 是脱敏后的参考副本，脚本里的本地路径已改写、不可直接运行。
- 提交范围（用户裁决「整组＋索引文件」）：`讲透宇宙/05-侦/讲透ModelOps/`＋顶层 `README.md`＋`讲透宇宙/05-侦/README.md`＋`讲透总索引-知识地图.md`＋`讲透总索引-deepwiki检索表.md`；工作区其余改动不动。
- **提交与推送（2026-12-09 19:35）**：远端 `main`＝`c67601065`（`ad4ff7016..c67601065`，push rc=0），6316 文件／+2,013,828 行，其中 ModelOps 6312 个文件（`src/`＋`_kb/` 139 个）。做法说明：work4ai 本地 `main` 落后远端 61 个提交（12-01 有 60 个提交从别的克隆推送、本地工作区另有 294 项未提交改动），直接 push 会被拒——**没有动工作区与本地分支**，用临时索引（`GIT_INDEX_FILE`＋`read-tree origin/main`＋`read-tree --prefix`＋`update-index --cacheinfo`＋`commit-tree`）把同一提交重放到远端最新之上；顶层 `README.md` 两边都改过，三方合并干净（我的 28 行与远端的 15 行各保留、零丢失），其余三个索引文件远端未动。本地 `main` 上的 `cf9b95327` 与远端 `c67601065` 内容等价、哈希不同（README 多了远端 15 行），**本地分叉的收口待用户在场处理**。

## 6. 增量单元（D 阶段每仓收官回流；2026-12-10～11）

机器闸每次重跑后均 `CHECK result=PASS FAIL=0 WARN=0`（12-11 06:10：36 digest、SECTIONS 571 行、INDEX 36 单元、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=14）。抽验口径不变：`tools/kb_digest_dump.py --id <id> --width 3000 --map` 把每条结论所引源行整行打出来对读。

| 单元 | 字节 | 行锚 | 主会话抽验 |
|---|---|---|---|
| `unit-llamafactory`（12-10 01:1x） | 5971 | — | 逐条对读，事实错 0 |
| `unit-lm-evaluation-harness`（12-10 12:4x） | 5960 | 54 | 逐条对读后改 2 处（「32 文件」补挂 L35；「静态核实未运行」源件无此语→改「各条未运行（见单元 README）」） |
| `unit-easyedit`（12-11 03:20） | 5467 | 27 | 9 条关键结论逐条整行对读（L7／L11-12／L14／L18-24／L23／L59／L47／L49／L51／L57／L71-72／L73／L79／L67），事实错 0；八节去哪查与 `SECTIONS.tsv` 行区间一致 |
| `doc-00-overview`（12-11 06:08 就地改准，源件文末追加 §9.7） | 5961→5996 | — | 新增与改动结论对读 L311／L313／L341／L362／L364／L368／L369／L374／L375／L377，事实错 0；§9 子节区间按 `SECTIONS.tsv` 对齐 |
| `card-01a-peft-align-edit-unlearn`（12-11 06:08 就地改准，源件 §10 追加 EasyEdit 条） | 5990→5975 | — | 新增结论对读 L382，事实错 0；§10 区间改 L373-383 |
| `unit-dspy`（12-12 02:18 新写；dspy 单元回流） | 5792 | 26 | 13 条结论逐条整行对读（L7／L9／L15-21／L18／L23／L52／L42／L85／L82-94／L68-73／L27／L99），事实错 0；八节去哪查与 `SECTIONS.tsv` 行区间（L1-100）一致 |
| `doc-00-overview`（12-12 02:18 就地改准，源件文末追加 §9.8）＋`card-05-automation-management`（同次，源件文末追加 §13〔图谱补核〕） | 5996→5973／5999→5955 | 32／33 | 总纲改后的收官链对读 L311／L362／L368／L374／L381（15 仓 15,798／27,740、L 档剩 5 仓），事实错 0；族卡 05 新增结论对读 L467／L469／L470（工人自查出 §13 行锚整体差一位并改准）；`kb_tool` 三子命令后 `CHECK result=PASS FAIL=0 WARN=0`（37 digest、SECTIONS 582 行、INDEX 37 单元、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=15） |
| `unit-shap`（12-12 12:3x 新写；shap 单元回流） | 5998 | 20 | 8 组核心结论逐条整行对读（L21／L23／L43／L45／L47／L49／L51／L55／L71-74／L80／L81），事实错 0；八节去哪查与 `SECTIONS.tsv`（L1-89）逐条 `MAP OK`；次源 README 的 CUDA transform 死码等未挂 ONBOARDING 行锚 |
| `doc-00-overview`（12-12 12:3x 就地改准，源件文末追加 §9.9）＋`card-03-understanding`（同次，源件 §11 追加 shap 条） | 5973→5982／5945→5961 | — | 总纲改后对读 L305-391／L388／L390／L391（16 仓 16,526／29,003、L 档余 4 仓、多语言仓 `docs_anchor_check` 盲区），事实错 0；族卡 03 对读 L399-407／L406-407（shap 源码实证与 GPU 限 raw 警告），事实错 0；`kb_tool` 三连后 `CHECK result=PASS FAIL=0 WARN=0`（38 digest、INDEX 38 单元、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=16） |
| `unit-optuna`（12-12 13:5x 新写；optuna 单元回流） | 5998 | 44 | 9 组核心结论逐条整行对读（L15／L17／L35／L37／L39／L41／L43／L45／L59／L62／L70／L71／L72），事实错 0；八节去哪查与 `SECTIONS.tsv`（L1-78）逐条 `MAP OK`；次源 README 结论未挂 ONBOARDING 行锚 |
| `doc-00-overview`（12-12 13:5x 就地改准，源件文末追加 §9.10）＋`card-05-automation-management`（同次，源件 §13 追加 Optuna 条） | 5982→5996／5961→6000 | — | 总纲改后对读 L395／L396／L397／L398（17 仓 17,802／31,362、L 档余 3 仓、merge 回补边逐条验真教训），事实错 0；族卡 05 对读 L465-473／L472（optuna 源码实证与「做超参优化仍以它为默认」警告），事实错 0；`kb_tool` 三连后 `CHECK result=PASS FAIL=0 WARN=0`（39 digest、INDEX 39 单元、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=17） |
| `unit-trl`（12-13 05:3x 新写；trl 单元回流） | 5924 | 23 | 7 组关键结论逐条整行对读（L18／L21／L24／L78／L79／L80／L81／L82／L83）＋头部与局限所引 L3／L7／L9／L10／L14／L62／L90 打印对读，事实错 0；八节去哪查与 `SECTIONS.tsv`（L1-90）逐条 `MAP OK`；次源 README 结论（九处不符分三类、订正 52＋96、824 锚）未挂 ONBOARDING 行锚 |
| `doc-00-overview`（12-13 05:3x 就地改准，源件文末追加 §9.11）＋`card-01a-peft-align-edit-unlearn`（同次，源件 §10 追加 trl 条） | 5996→5998／5975→5793 | — | 总纲改后对读 L402／L404／L405（18 仓 19,089／33,730、L 档余 2 仓、笔记三次成错源），事实错 0；族卡 01a 对读 L384（trl 源码实证与选型结论），事实错 0；两份为压回 6000 B 删的是次要分句，差异逐条看过、未动无关事实；`kb_tool` 三连后 `CHECK result=PASS FAIL=0 WARN=0`（40 digest、INDEX 40 单元、SECTIONS 612 行、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=18）；工人顺带记下前轮小笔误：旧 digest 写「5 仓逐仓增量」，源件 §9.5-9.10 实为 6 个小节，已改成不带数词的写法 |
| `unit-peft`（12-13 19:4x 新写；peft 单元回流） | 5962 | 44 | 10 组关键结论逐条整行对读（L9／L15／L17／L19／L39／L41／L64／L66／L67／L72／L73／L74／L75）＋头部/局限 L3／L7／L13／L59 对读，主会话微修 L19 去掉源行 L17 未显式出现的 `auto_mapping.parent_library` 并保字节 ≤6000 B，事实错 0；八节去哪查与 `SECTIONS.tsv`（L1-81）逐条 `MAP OK`；次源 README 口径未挂 ONBOARDING 行锚 |
| `doc-00-overview`（12-13 19:4x 就地改准，源件文末追加 §9.12）＋`card-01a-peft-align-edit-unlearn`（同次，源件 §10 追加 peft 条） | 5998→5994／5793→5956 | 82／56 | 总纲改后对读 L407-412（L409 19 仓 21,063／37,576、L 档余 1 仓 verl；L410 继承三分与量化两代；L411 坑清单；L412 merge 回补边四连证伪律与 LT 方向教训），事实错 0；族卡 01a 对读 L386（peft 源码实证与选型结论），事实错 0；`kb_tool` 三连后 `CHECK result=PASS FAIL=0 WARN=0`（41 digest、INDEX 41 单元、SECTIONS 621 行、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=19） |
| `unit-verl`（12-14 22:1x 新写；verl 单元回流，D 阶段最后一仓） | 5957→5990 | 48 | 10 组关键结论逐条整行对读（L3／L7／L9／L11-13／L15／L17／L21／L23／L25／L27／L51／L55／L73／L77／L79／L81）＋头部与局限所引行打印对读，事实错 0；主会话改 1 处措辞（「注释与实现打架六处」实为源件六处里择五，改成写明择五）并补 `related` 的 `unit-verl` 到总纲 digest；八节去哪查与 `SECTIONS.tsv`（L1-88）逐条 `MAP OK`；次源 README 的验收口径与 `train_time` 坑未挂 ONBOARDING 行锚 |
| `doc-00-overview`（12-14 22:1x 就地改准，源件文末追加 §9.13）＋`card-01a-peft-align-edit-unlearn`（同次，源件 §10 追加 verl 条） | 5994→5996／5956→5996 | 87／59 | 总纲改后对读 L414-419（L416 20 仓全链 24,169／43,525、L 档清零；L417 三张注册表；L418 撞键 bug 与其余真 bug；L419 方法层五条），事实错 0；族卡 01a 对读 L388-389（verl 源码实证与选型结论），事实错 0；两份为压回 6000 B 删的是次要分句（工人回执列了清单，主会话抽看差异未动事实）；`kb_tool` 三连＋`kb_build_xref` 后 `CHECK result=PASS FAIL=0 WARN=0`（42 digest、INDEX 42 单元、SECTIONS 632 行、XREF 240 行 missing=0、REPO-INDEX 307 行 understand=20） |

- **verl 回流（12-14；图谱、文档、`UNDERSTAND.md` 插行与 research 的 `U:L` 移位由上一执行者 09:25 前完成，digest 与镜像由新执行者接手）**：`UNDERSTAND.md` 59→62 行（表格行 L27、「图谱文件位置」条 L40、坑条 L62），research 文件的 `U:L` 引用 74 处同步移位。新执行者（TUI pts/6，cwd 已是 `/usr-data/data1/aiplus`）做的四件：①`doc-notes-hf-merge` digest 的锚改回 L38——上一执行者把它当 `U:L` 引用移成 L39，实为源件 `NOTES-D-hf-merge-20261130.md`（38 行）自己的末行，`kb_tool check` 报越界；②**verl 的仓名**：GitHub API 实测（12-14，不走代理直连）现名 `verl-project/verl`（200）、旧名 `volcengine/verl`（301），与 catalog 的 A 阶段裁定 `renamed_from=volcengine/verl` 一致，但 `UNDERSTAND.md` 表格首列写了旧名，`kb_build_xref` 按 slug 对配不上，`REPO-INDEX` 的 verl 行 understand 三列为空（计数 19）——表格首列与「图谱文件位置」条改现名（单元目录名 `volcengine_verl/` 与 ONBOARDING／explain 标题不改，单元 README 顶部加仓身份说明），重跑后 understand=20。**规矩：`UNDERSTAND.md` 表格首列必须写 catalog.tsv 的现名 slug**（已写进 skill 的知识维护节）；同次把该行「13 篇不同锚」改成「13 份文档的不同锚」——`kb_build_xref` 取「数字 篇」的最大值当 explain 篇数，会被这类说法带偏。③**`aiplus` 树迁移的连带修复**（整树 12-14 从 `/usr-data/data2/aiplus` 迁到 `/usr-data/data1/aiplus`，旧路径不存在）：`model-ops/repos/` 11 条断链重指 data1；`tools/` 硬编码路径 24 处／18 文件由 fixer 改指 data1（改前快照 `_raw/path-migration-20261214/pre/`，单测 86 failed→95 passed）；活语料与组目录文档里的 `/usr-data/data2/aiplus` 等长字面替换 120 处／38 文件（改前快照 `_raw/path-migration-20261214/pre-corpus/`；行数与字节数逐文件不变、`SECTIONS.tsv` 重跑零差异；经验卡 front-matter 的 `line_root` 在内——替换前 `xref_anchor_check` 564 锚坏 412，替换后 `PASS total=564 fail=0`；`_kb/_blindtest-*.md` 是 12-09 的历史记录按既定口径不改）；skill／agent 卡／`DISPATCH-digest.md`／`xref-rules.tsv` 的路径指针同步。④《模型操作手册》补齐到 20 个图谱单元：§3 原只讲前 11 仓，新增 §3.12–§3.20（LlamaFactory／lm-evaluation-harness／EasyEdit／DSPy／SHAP／Optuna／TRL／PEFT／verl，素材取自 `UNDERSTAND.md` 末节与总纲 §9.5–§9.13）；§1 的「本机深读」、§2 决策表第四列的 10 行、§7 能力地图的「本机动手」列同步；`learning-path.md` 的 A／B／D 三族动手仓与路径表三行同步。**未重跑盲测。**

- **路由 skill 与 agent 卡的行号指针改成稳定写法（12-11）**：`~/.claude/skills/model-research-kb/SKILL.md` 与 `~/.claude/agents/model-ops.md` 原先写 `UNDERSTAND.md L33-44／L37…L44`，`UNDERSTAND.md` 增行后已整体漂一行（12-10 插 lm-eval 行时漏改）；现改成「末节『源码级勘误与坑』的 **<仓名>** 条」并补 EasyEdit 一行与路由（`unit-easyedit`），8 个仓名指针逐一 `grep` 命中。改动前的两件备份在 `~/.claude/backups/20261211-model-research-kb/`。盲测材料（`_kb/BLINDTEST.md`／`_blindtest-key.md`／`_blindtest-answers.md`）保留 2026-12-09 的行号口径不改；**这次改动后未重跑盲测**。
- **dspy 回流（12-12）**：`UNDERSTAND.md` 49→51 行（表格行 L22、「图谱文件位置」并进 L34、坑条 L51），七个 research 源件里 ≥ 插入行的 `U:L` 整体 +1（29 处；改前备份在 `model-ops/_raw/accept-scripts-20261130/research-pre-dspy-shift-20261212/`）；skill 与 agent 卡的仓名计数 14→15、路由行（提示优化一支加 `unit-dspy`）、description 加 DSPy／提示优化、新增「拿 DSPy 的 Avatar／GRPO 当现成功能」先验常错行，备份 `~/.claude/backups/20261212-model-research-kb/`（同样未重跑盲测）；《模型操作手册》L25 与 `learning-path.md` L74/L75 改 15 仓口径，L75 的 `UNDERSTAND.md` 行号指针改成「末节按仓名找」的稳定写法。
- **shap 回流（12-12）**：`UNDERSTAND.md` 51→53 行（表格行 L23、「图谱文件位置」并进 L35、坑条 L53），八个 research 源件里 ≥ 插入行的 `U:L` 整体 +1（30 处；改前备份在 `model-ops/_raw/accept-scripts-20261130/research-pre-shap-shift-20261212/`）；skill 与 agent 卡的仓名计数 15→16、可解释路由行加 `unit-shap`、description 加 SHAP、新增「在 SHAP 上用 GPU 非 raw 输出…」先验常错行，备份 `~/.claude/backups/20261212-model-research-kb-shap/`（未重跑盲测）；《模型操作手册》L25 与 `learning-path.md` L56/L74 改 16 仓（16,526 节点／29,003 边）口径。
- **trl 回流（12-13）**：`UNDERSTAND.md` 55→57 行（表格行 L25、「图谱文件位置」并进 L37、坑条 L57），九个 research 源件里 ≥ 插入行的 `U:L` 整体 +1（38 处；改前备份在 `model-ops/_raw/trl-close-20261213/pre/`，移位日志 `shift-log.txt`），移位后 48 个 `U:L` 引用逐个回看所指行全部对上；skill 与 agent 卡的仓名计数 17→18、skill description 加 TRL、图谱单元清单加 trl、对齐路由加 `unit-trl`、新增「拿 TRL 实验区的 trainer 当现成功能、或把教师放 server 做蒸馏」先验常错行，备份 `~/.claude/backups/20261213-trl-close/`（未重跑盲测）；《模型操作手册》L25 与 `learning-path.md` L10／L74 改 18 仓（19,089 节点／33,730 边）口径。
- **peft 回流（12-13）**：`UNDERSTAND.md` 57→59 行（表格行 L26、「图谱文件位置」并进 L38、坑条 L59），八个 research 源件里 `U:L>=26` 整体 +1（42 处；改前备份在 `model-ops/_raw/peft-close-20261213/pre/`）；skill 与 agent 卡的仓名计数 18→19、skill description 加 PEFT、图谱单元清单加 peft、微调路由加 `unit-peft`、新增「拿 PEFT 长尾方法、提示学习多适配器或量化卸载当默认安全」先验常错行，备份 `~/.claude/backups/20261213-peft-close/`（未重跑盲测）；《模型操作手册》L25 与 `learning-path.md` L10／L48／L74 改 19 仓（21,063 节点／37,576 边、L 档余 1 仓 verl）口径。
