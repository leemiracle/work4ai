# voice-stack skill 盲测记录（RED → GREEN → REFACTOR）

> 依据 writing-skills 的 Iron Law：先看「没有 skill 的 agent」怎么失败，再写 skill，再复测。题目与答案钥匙见 `TEST-CARD.md`。被测 agent 均为单次派发的 general-purpose 子代理（会话模型），只读、≤30 次工具调用。

## RED · 基线（无 skill，2026-12-09 10:0x–10:1x）

- **正确率**：6 / 6 与答案钥匙一致（Q5 给出大名单口径 37 / 66，并自行列出 58 / 66、63 / 68 / 156 各表口径）。
- **代价**：**25 / 30** 次工具调用（Bash 21、Read 4），约 11 分钟。
- **失败模式（skill 要针对的）**：

| # | 失败模式 | 证据（摘自基线报告） |
|---|---|---|
| F1 | 入口发现慢 | 前 7 步在 `aiplus/` 目录清单与 `speech-asr/PROGRESS.md` 末尾兜圈；到第 22 步才经旧位置 stub 找到本单元 |
| F2 | 整读大文件 | W3 L1–156、`XNLP-REPORT.md` 全文、`L0-RTF-REPORT.md` 全文——答案只需要其中几行 |
| F3 | 口径对账耗时 | Q5 为对账 37 / 58 / 63 / 68 / 78 五个数花了约 6 次调用；「判级 78」只见于并行会话 README 的转述，一手出处找不到（那是本表 09:33 订正前的旧数） |
| F4 | 暴露本单元 4 处口径缺口 | ①包体 347 MB 与引擎 122 MB「成分没有核对」②L0 清单 71 行的构成是它自己拆的 ③X-NLP-2「是句级候选重排，不是解码 lattice / N-best 重打分，不能据此直接外推」④「仅克隆 66」里有 4 仓在详版里是清单核验档 |
| F5 | 逼近上限 | 25 / 30；再多一题即触顶；两次 python 脚本末尾报 KeyError（所需数据已输出） |

- **基线挑出后已回源核实并订正的内容**（全部落进 `README.md` / `PLAYBOOKS.md` / `REPOS.tsv`；核对记录见 `PROGRESS.md` #27–#30）：
  1. bilingual-mobile 发布包 347 MB 含 fp32 encoder 253 MB + int8 encoder 105 MB，引擎只部署 int8 三件 = 122.4 MB（`realtime-asr-agent/docs/MODELS.md`）→ README §3.2 新增「包体口径」、§6 第 29 条。
  2. L0 清单 71 行 = ASR 50 + 配套件 17 + 测试音频 4（`l0_manifest.tsv` 按 `family` 列现数）→ README §1 第 4 层、§6 第 30 条。
  3. X-NLP-2 的范围是句级候选重排；解码级 n-best / lattice 重打分未测（X-NLP-5 候选待裁决）→ README §0.6、§3.3、§6 第 31 条。
  4. MOSS-TTS / asteroid / GLM-4-Voice / Step-Audio 在 `research/awesome/ai-voice_judgment.tsv` 有清单判级（B / C）→ `REPOS.tsv` 并入详版深度档列（`vas_depth`）与清单判级列（`awesome_tier`），README §4.1 加「三套口径对照」、§6 第 32 条。
- **对 skill 形态的结论**：失败不在正确率，在**代价与口径**。skill 应是**路由型 reference**：任务 → 最小足够去处（省调用）、查询配方（一行拿到仓信息）、口径陷阱清单（防以偏概全）；不放结论正文（避免与 README 双写漂移）。

## GREEN · 带 skill 复测（2026-12-09 10:3x–10:5x；先读 `SKILL.md` 再答同 6 题）

- **正确率**：6 / 6 与钥匙一致，且四个口径陷阱全部按 skill 事先点到（包体 122.4 MB、L0 71 行的构成、X-NLP-2 的句级范围、三套「研究过没有」的口径）。
- **代价**：**15 / 30** 次工具调用（基线 25，−40%）；约 13 分钟（含 1 次被分类器限流后重做）。W3、R5-EVIDENCE、XNLP-REPORT、L0 两份报告都只 grep + 读表头与命中行，没有整读；整读的是 README（359 行）、PLAYBOOKS（153 行）与 SKILL.md。
- **skill 自评（被测 agent 原话要点）**：
  - 帮到了：「语料在哪」表 + 三步配方直接指到 §3.2 / §3.6 / §3.7 与 `REPOS.tsv`；「先验常错」表把六题里的四个陷阱事先点到；查询配方与列号说明（Q3 直接可用）；「要引用数字才回源，并问哪台机器、什么口径、哪张表」；PB-0 五步与 PB-5 的 Rule G（Q2 分档、Q4「不替用户裁决 X-NLP-5」）。
  - 没帮到 / 不清楚：「skill 自称有路由应在 10 次以内，我用了 15 次」；「没有 voice-landscape 的判级 / 仅克隆现成数，也没有按落地线过滤的 awk 示例」；「`deepwiki_pages` 的口径说明与 fish-speech 盘上实数对不上（26 对 25）」；LEARNING-PATH / `01-knowledge.md` / 「不要做」「维护」两节本次没用上（与题无关，属预期）。
- **GREEN 带来的新发现**：它顺手读了 fish-speech 克隆内的 `LICENSE`——是 **Fish Audio Community License v1.0（2026-10-13）**，不是 `research/08` 转引的「清单称 Apache-2.0」。主会话回源核实（读 `LICENSE` 前 40 行：研究 / 非商用免费，商用限年收入 <US$50 万，托管服务另签）后落三处：`REPOS.tsv` 该行判级与备注、README §3.7 / §4.3 / §6 第 34 条、skill「先验常错」。
- **据反馈做的 REFACTOR**：①改掉「应在 10 次以内」的未兑现承诺，如实写 25 → 15；②加「按落地线过滤」的 awk 与 122 仓口径现成数（判级 37 / 仅克隆 66；按族标签 130 / 39；全表 58 / 67）；③加「`deepwiki_pages` 一仓多镜像取最大」的口径；④三步配方第 1 步补两类表里没有行的题的去处（统计 / 口径对账 → §4.1 对照 + 现算；一手事实核实 → 进仓读 `LICENSE`、`git remote -v`）。

## REFACTOR · 缺口测试（2026-12-09 10:5x–11:1x；GREEN 反馈修订后的 skill，7 道新题）

- **题目**：G1 真机 RTF 第一步与红线 · G2 新包许可判旗步骤 · G3 新仓 DeepWiki 入库与 exit 1 解读 · G4 接手引擎线的读序 / 门控命令 / 谁写状态 · G5 「从零学到看懂选型报告」第一步 · G6 livekit `e2e_latency` 与 B1 `e2e_final_ms` 相减是否成立 · G7 表里 26 页 vs 盘上 25 页。
- **结果**：**7 / 7 答对**；**18 / 30** 次工具调用；全程只读（该写命令的只写不跑）；没有读 `_selftest`。它还自己核出了题目预设的错误（G3 那个仓其实已有 17 页 DeepWiki、真一百分，重抓要 `--refresh`）。
- **它挑出的文档缺陷（逐条回源核实后全部修订）**：

| # | 发现 | 落点 |
|---|---|---|
| 1 | 引擎线「接手时第四个读什么」三处说法不一（该线记忆卡 = `docs/DEVICE.md`；`AGENTS.md` = 最新 `docs/sdd/*/README.md`；`PROGRESS.md` 文首只列三个） | PLAYBOOKS PB-7 并列写明、按任务选；README §6 第 35 条（源线文档债） |
| 2 | 「状态只由 verify.py 写」不精确（主会话可写 `active` / `not_started`） | SKILL / README 路由表 / PLAYBOOKS PB-7 改精确 |
| 3 | PB-2 的 sweep 行漏 `--wavs` / `--runs` / `--streaming`；`run --wavs` 缺省四条音频都跑 | PLAYBOOKS PB-2 |
| 4 | PB-0 的列注释只列 16 列（表已 22 列） | PLAYBOOKS PB-0 |
| 5 | PB-5 没写 `check-licenses` 只查引擎 registry 里登记的模型 | PLAYBOOKS PB-5；SKILL「先验常错」；README §6 第 36 条 |
| 6 | 学习路径只按答对数路由，缺「按目标选线」 | LEARNING-PATH §0 |
| 7 | B1 `e2e_final_ms` 的起算点易被读成「停嘴」 | PLAYBOOKS PB-4；SKILL；README §6 第 37 条 |
| 8 | 两线设备地址变量名不同（`L1_SERIAL` vs `ASR_SERIAL`）；新包须先 `l0_extract.sh` 解压并留 `.extracted` | PLAYBOOKS PB-1 / PB-2 |
| 9 | `AGENTS.md` 的决策号写到 D-033（实际 D-039） | PLAYBOOKS PB-7；README §6 第 35 条（源线文档债） |

- **它对 skill 的评价**：帮到了 = 「语料在哪」+ 三步配方把 7 题直接分到路由表 / PB / LEARNING-PATH；「先验常错」命中 G1 / G2 / G6 / G7；「不凭记忆写命令」让它回源核了 8 个脚本的 argparse，全部对得上。没用上 = PB-0 / PB-3 / PB-8、`02-selection.md`、R5-EVIDENCE（与题无关）。另提「没给逐题最短路径」「『表 vs 盘上差异』在路由表里没有行」——后者已补进三步配方第 1 步。
- **收口判断**：三轮共 13 题，13 / 13 答对；调用数 25 → 15 → 18（后两轮是带 skill 的不同题组）。两轮带 skill 的测试共挑出 14 处文档缺陷（5 处口径 + 9 处本轮），全部修订。**skill 定稿；再改须再测。**
