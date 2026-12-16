# _ACCEPT · awesome-universe `_kb` 与 skill 验收账（2026-12-07；主会话独立验收，生成者不自评）

口径：
- **机器闸**：`/home/lwz/miniforge3/bin/python /usr-data/data2/aiplus/tools/kb_tool.py check --root <语料根> --units <语料根>/_kb/units.tsv`，末行须 `CHECK result=PASS FAIL=0`（WARN 也要求清零）。
- **人工闸**：主会话对每份 digest 的「关键结论」节**逐锚整行回源**——脚本把结论原文与所引源件整行一并打印（不截断），逐条对读；任一条结论在所引行里找不到支撑即退回工人。
- **skill 盲测**（先红后绿，题在 `BLINDTEST.md` 与下文需求式 4 题）：基线＝不带 skill；GREEN＝只给 skill 路径。

## 一、digest 逐份验收（34/34）

| 组 | 工人 | 份数 | 字节区间 | 机器闸 | 人工闸（主会话逐锚回源） | 事后改动 |
|---|---|---|---|---|---|---|
| AU-A | general（会话模型），10:14–10:38 | 11（doc 7＋card-rating＋record 2＋ledger） | 5215–5994 | 组内 0 FAIL／0 WARN（初稿 8 份超 6000 B，工人自修） | 11/11 通过 | 源件回填后主会话改写 `doc-readme`、两次改写 `ledger-progress`（终稿见下） |
| AU-B | 同上，10:42–10:55 | 13（verify 10＋card 3） | 3103–5959 | 0／0 | 13/13 通过（其中 verify-01／02／05 工人事后只改了「去哪查」行区间，结论节复核未变） | 无 |
| AU-C | 同上，10:59–11:15 | 10（verify 9＋card-shortdrama） | 3290–5986 | 0／0 | 10/10 通过 | 无 |

- 退回记录：无（三组均一次通过；AU-A 的 `card-rating` 曾 6898 B 超 WARN 线，工人自检压回 5989 B）。
- 终态机器闸（语料根）：`CHECK result=PASS FAIL=0 WARN=0`（见文末「终验」）。
- 主会话改写的两份：`doc-readme` 5334 B——随语料 `README.md` 六处状态回填同步改写，所引行（L3、L4、L13-17、L30-32、L36）逐行对读；`ledger-progress` ≤6000 B——随台账回填（L17、L18）与文末追加（L86-94）同步改写，所引行逐行对读。

## 二、skill 盲测

| 轮 | 条件 | 结果 | 判读 |
|---|---|---|---|
| 基线 0 | cwd＝aiplus，无 skill，关键词式 12 题 | 起步即被 1302 杀 | 条件中断，重派 |
| 基线 1 | 同上（重派） | 12/12 找到本机依据，约 35 次调用、10–15 分钟 | **不构成失败**：问题自带可 grep 的关键词（akshare、GPT-SoVITS…），语料在 aiplus 下可被 grep 到 |
| 基线 2 | cwd＝/tmp（空目录），无 skill，同 12 题，限 20 次 | 12/12，8 次调用 | 同上 |
| 基线 3（RED） | cwd＝/usr-data/data2/kylin，无 skill，**需求式 4 题**，限 15 次 | 15 次调用约 20 分钟；Q1 取了另一条线（finance/RESEARCH.md）的接口、没找到已验证的新浪源记录；**Q2 答 8192**（实测须 ≥16000）；**Q3 称本机没有 Wav2Lip 代码与模型**（verify/8 已跑通）；Q4 只找到 question-methodology 的三真定义与 agentic-books 的审计 | **失败成立**：需求式提问没有可 grep 的关键词，agent 不会想到去查弹药库，于是回落到先验，且先验与实测相反 |
| 基线 4（首派） | 无任何查找提示 | 两次派出都被账户限流拦下 | 未做成；出窗后补做（下一行） |
| 基线 4（RED，18:0x 补做） | 无任何查找提示、只凭现有知识；**此时 skill 已注册、描述出现在工人技能清单里但未加载**——所以不是纯「无 skill」对照 | 两次派出：Q2 都答错档位（「8192，可到 16384」「8000 起步」；实测须 ≥16000），对「推理计入 max_tokens」只自评「较不确定」；Q1 把新浪源与东财源并列、不知东财限流坑；Q3 只有通识（Wav2Lip 可上 CPU、「未在本机测过」）；Q3、Q4 两次都主动指向技能清单里的 `ammo-library`（「本机有已验证记录，应以它为准」「本轮按要求没打开」） | **数字层面失败成立**；同时显示发现机制成立——光看描述工人就知道「本机有已验证答案」并让位，而基线 3（skill 尚不存在时）没有这个指针、15 次调用后给出错误断言 |
| GREEN | 同基线 3 的 cwd 与 4 题，只给 `~/.claude/skills/ammo-library/SKILL.md` 路径 | **4/4 答对且全部带本机行锚**（Q1 新浪源＋三件套坑；Q2 ≥16000／30000 档；Q3 Wav2Lip 本机 CPU 已验证＋三补丁；Q4 三真＋选型十问＋RATING 案例），15 次调用、约 4 分钟、无限流 | 通过 |

GREEN 工人报出的 skill 缺口与处置：
1. 「按需求直达」表里的 `verify-06-backtest-suite`／`verify-08-wav2lip`／`verify-07-novel-to-game`／`card-finance` 在 INDEX.tsv 的 digest 列为空——归因＝机算件过期（INDEX 是 10:44 生成的，后 23 份 digest 当时还没落盘）→ 重跑 `sections`／`index`，34 行 digest 指针全有。
2. 手册不在 INDEX 里、skill 只写「手册 §3」不给定位法 → skill「口径」节加一行：先 `grep -n '^## \|^### '` 取手册节地图。
3. 「22 项验证」在 RATING 进度表里找不到对应行 → skill 加口径注（22 是台账累计口径，进度表 13 行是评级队列口径）。

盲测顺带核出的源件小出入（已记入手册 §8，源件原件未改）：共识层（被引 ≥2）按 `indexed-universe.tsv` 现算 12,185（报告写 12,186）；verify/7 的「13.7KB」是字符数口径（盘上 18,752 字节）；verify/9 的 H1 写 verify/10；RATING 里回测三件套与 akshare 同挂 #5。

## 三、终验（2026-12-07 11:46，命令现跑）

- 语料根：`kb_tool.py check` → `CHECK result=PASS FAIL=0 WARN=0`；`sections`／`index` 重跑 md5 不变（幂等）。
- work4ai 镜像：`rsync` 三条命令跑完后，`check --root <镜像>/src --units <镜像>/_kb/units.tsv` → 同上；镜像 159 文件 8.46MB、digest 34 份、手册与源逐字节一致；`grep -rIl '10\.44\.'` 命中 3 处且都是示例占位写法 `10.44.x.x`（派发任务书、本验收账、台账终验行各一处），无真实内网地址。
- 18:12 复验（补做基线 4、台账加到第 97 行之后重跑机算件并重新同步）：语料根与镜像仍是 `PASS FAIL=0 WARN=0`，镜像 159 文件 8,463,554 B。
- 索引登记：五层「目录都有表行」复扫 0 缺（01-学 53／02-透 104／03-查 134／04-研 20／05-侦 59＝370）；`README.md`（194 链接）／`知识地图`（289）／`检索表`（168）／`讲透宇宙/README.md`／`05-侦/README.md`／单元 README 相对链接全通、`awesome-universe` 命中均 >0。
