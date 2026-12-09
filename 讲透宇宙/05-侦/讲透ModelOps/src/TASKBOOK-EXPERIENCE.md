# TASKBOOK-EXPERIENCE · 真实项目经验卡＋digest（两组；2026-12-09）

> 配套：digest 规格 `/usr-data/data2/aiplus/agentic-books/KB-PACKAGE-SPEC.md` §4（硬条款）；派发提示只指明「读本文件＋你的组名」。语料根＝`/usr-data/data2/aiplus/model-ops/`（下称 `$R`）。
> 冲刺合同：范围＝每条线一份**经验卡**（`$R/experience/exp-<id>.md`）＋一份 **digest**（`$R/_kb/digest/exp-<id>.md`）；排除＝不改任何线的台账与代码、不运行线内脚本、不联网、不读 `.env`／`*token*`／`settings.json`／含凭据的配置。完成判定以主会话逐锚回源为准。

## 为什么要做

「模型操作」的七张深研卡讲的是公开仓的方法与选型；本机十几条模型相关实战线（部署／集合通信／算子优化／语音选型／端云路由／论文战役）的关键决策、实测数字和坑都散在各自的台账里。经验卡把它们收成同一模板，让 agent 回答「这件事以前怎么做成的、踩过什么」时能一步定位，再按线内锚回台账原文核对。

## 每条线的产物

**① 经验卡 `$R/experience/exp-<id>.md`（3–8KB）**——固定骨架：

```
---
line: <线目录名>
line_root: <该线根目录的绝对路径>
status: 已收官 | 进行中
updated: 2026-12-09
sources: [PROGRESS.md, DECISIONS.md, …]
---
# 经验卡 · <一句话标题>（<线名>，<状态>）

> 读法：每条结论后挂「线内锚」〔文件:L行〕（路径相对 line_root，行号是 `grep -n`／Read 的真实行号）；数字与结论只取台账原文。本卡由 glm-5.3 工人从该线台账提炼，主会话逐锚回源抽验。

## 1. 目标与约束
## 2. 模型与引擎（用了什么、为什么）
## 3. 关键决策（每条：决定／理由／被否方案）
## 4. 结果与证据（数字带锚）
## 5. 坑与教训
## 6. 可复用资产（脚本／文档／配置的路径＋一句话）
## 7. 未决与边界
```

**② digest `$R/_kb/digest/exp-<id>.md`（1.5–4KB，上限 6000B）**——照规格 §4 模板；`source: experience/exp-<id>.md`（digest 的行锚只指**经验卡自己**的行）；front-matter 另有 `unit`／`title`／`type: card`／`level: 工程`／`topics`（≥5）／`related`（只可写这些 id：`exp-offline-vllm-deploy`、`exp-kccl`、`exp-mx-perf`、`exp-speech-asr`、`exp-realtime-asr`、`exp-hetero-inference`、`exp-impersonator`、`exp-papers-campaign`、`card-06-deploy-acquire`、`card-04-safety-compliance`、`doc-00-overview`）。「关键结论」6–10 条，每条带卡内行锚；「去哪查」按卡的七节列全（起点＝标题行）；「局限与勘误」转述卡 §7。

## 硬约束

- **只读**各线目录；只写 `$R/experience/exp-<id>.md`、`$R/_kb/digest/exp-<id>.md`、`$R/_kb/_progress/<组名>.txt`。
- **线内锚**只指真实存在的文件与真实行号；每个分句各挂各的锚；一个〔〕里可以用逗号并列多个锚（后面的项可省略路径、沿用前一项的路径，如 `〔PROGRESS.md:L18-19, L39〕`）；**锚里的路径必须写全**（相对 `line_root` 的完整相对路径，或仓外文件的绝对路径），**不许用「W3」「VS README」这类别名或缩写**——机器闸 `tools/xref_anchor_check.py <卡.md>` 逐项解析，别名会被判 `NO_FILE`；**数字必须出现在它所引的行里**（某行没有这个数字就再挂上有的那一行）；数字、引语照台账原文；台账没有的不写，拿不准写「台账未说明」，不编。台账内自相矛盾时以日期最新的一条为准，并在 §7 注明。
- **写每条结论前把它要引的那一行整行打印出来过目**（`sed -n 'Np' <文件>`；台账行很长，别用 `cut -c` 截断，关键句常在行尾）。数字用命令现数（`grep -c`／`wc -l`），不凭印象。
- **脱敏（卡会进公开镜像）**：内网 IP／主机名／账号／口令／token 一律不写，写「内网地址见源件 L<行号>」；镜像名里的 registry 命名空间（形如 `某账号/镜像:标签` 的「某账号」部分）与内网验证节点名也不写，只写镜像基名与标签；节点别名（如节点 13／节点 16）、仓名、模型名照写。**部署线那张卡（`exp-offline-vllm-deploy`）的客户名一律写「某能源客户」**，部署目录的绝对路径不写（写「部署套件目录见源件 L<行号>」）。
- 大台账（speech-asr `PROGRESS.md` 626KB）别通读：先 `grep -n` 定位章节再按行段读。
- 禁「待补」「TODO」「FIXME」字样。写文件用 Write 工具；需要脚本用 `/home/lwz/miniforge3/bin/python`。
- 每写完一张卡**立即落盘**，再写它的 digest 并落盘；然后向 `$R/_kb/_progress/<组名>.txt` 追加一行 `时间｜exp-<id>｜卡字节｜digest 字节｜卡内锚数`（时间用 `date '+%F %H:%M'` 现取，别写字面的「时间」二字）。**卡定稿之后再写 digest，写完 digest 就不要再改卡**；若回头改了卡，必须把 digest 的行锚全部重验。落盘后自跑两道机器闸：`cd /usr-data/data2/aiplus && python3 -B model-ops/tools/xref_anchor_check.py model-ops/experience/exp-<id>.md`（卡内锚，末行须 `PASS … fail=0`）与 `python3 -B tools/kb_tool.py check --root model-ops --units model-ops/_kb/units.tsv | grep 'exp-<id>'`（digest 对卡，须无 FAIL／WARN 行）。
- 遇 429／1302 限流：等 45–60 秒后原样重试当前这一步；连续三次仍被限流再停下回报。超过 30 分钟还没落第一张卡 → SendMessage 向主会话报一句进度。
- **13:45 是硬停线**（14:00–18:00 禁跑窗）：到点停手，回报「已落盘清单＋未做的 id」。

## 分组表（线根＝`line_root`；字节与行数为 2026-12-09 盘上实测）

### EXP-1——部署与基础设施四线

| id | 线根 | 主源（先读） | 次源 |
|---|---|---|---|
| `exp-offline-vllm-deploy` | `/usr-data/data2/aiplus/offline-vllm-deploy-doc` | `PROGRESS.md`（54.6KB／192 行） | `一键部署脚本/`（`deploy.sh`、检查脚本）、`draft/`（部署文档 md）、`review/` |
| `exp-kccl` | `/usr-data/data2/kylin/kccl` | `README.md`（93KB／1661 行）的头部与设计节、`FEATURES.md`（20KB／49 行） | `PROGRESS.md`（82KB／744 行）、`SOURCE-GUIDE.md`（50KB／430 行）、`infra-analysis/`、`docs/` |
| `exp-hetero-inference` | `/usr-data/data2/aiplus/research-direction/hetero-inference` | `REPORT.md`（14.9KB／119 行）、`README.md` | `FLAGCX-VS-UCCL.md`、`HARVEST-UCCL.md`、`HARVEST-KCCL-NCCL.md`、`FRONTIER-2026.md`、`PRACTICE-RECORD.md` |
| `exp-papers-campaign` | `/usr-data/data2/papers/_campaign` | `RUNBOOK.md`（14.6KB／110 行）、`DECISIONS.md`（25KB／124 行） | `PLAN.md`、`SPEC.md`、`PRACTICE-RECORD-20261123/1124/1204.md` |

### EXP-2——语音与端侧四线

| id | 线根 | 主源（先读） | 次源 |
|---|---|---|---|
| `exp-mx-perf` | `/usr-data/data2/aiplus/mx-perf` | `PROGRESS.md`（31KB／130 行）、`DECISIONS.md`（16.7KB／47 行） | `FEATURES.md`、`README.md`、`docs/`、`_judge/` |
| `exp-speech-asr` | `/usr-data/data2/aiplus/speech-asr` | `bench/W3-SELECTION-REPORT.md`（§0 选型结论）＋汇总 `~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md`（用绝对路径写锚） | `PRACTICE-RECORD.md`；`PROGRESS.md`（626KB，只 grep 定位） |
| `exp-realtime-asr` | `/usr-data/data2/aiplus/realtime-asr-agent` | `README.md`、`DECISIONS.md`（20.7KB／43 行）、`FEATURES.md` | `PROGRESS.md`（36KB／93 行）、`PRACTICE-RECORD.md` |
| `exp-impersonator` | `/usr-data/data2/aiplus/impersonator` | `PROGRESS.md`（12KB／104 行）、`README.md` | `docs/` |

提示：§2「模型与引擎」写清这条线实际用了哪个模型／哪个引擎／哪版（型号与版本号都要有锚）——这是「模型相关」经验卡区别于普通项目总结的地方；§4 的数字只写台账里有一手出处的。

## 回执（只报事实，数字用命令现数）

1. 每张卡的路径、字节数、线内锚数（`grep -c '〔'`）；每份 digest 的字节数与行锚数。
2. 每张卡你最有把握的 2 条结论＋线内锚（主会话抽验用）。
3. 台账里自相矛盾或过期的说法（各一句，写明你采信哪一条）。
4. 你认为任务书里说不通的地方（没有写「无」）。
