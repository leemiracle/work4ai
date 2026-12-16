# 讲透Awesome-Universe · 开源宇宙弹药库（人类手册＋智能体导航）

> 建组 2026-12-07。本单元是 `/usr-data/data2/aiplus/awesome-universe/`（开源宇宙弹药库战役，2026-11-12 建库、11-18 收官、11-19 深度分析／周扫／AI×10k 统计）的**知识镜像**，数据截止 2026-12-07。
> **一句话**：先把 74,093 个被索引的开源项目测绘成一张「社区共识度」地图，再为 finance／gameai／shortdrama／writing 四条产线做「需求 → 项目 → 三真评级 → 最小验证 → 接入」——60 项 ★ 评级、22 项验证全绿、四线管线全部实证闭环；之后把踩过的坑和可迁移的方法整理成人读的手册和智能体可查的导航。

## 怎么用（两种读者，两条路）

| 读者 | 入口 | 走法 |
|---|---|---|
| **人（提升个人能力）** | [src/开源弹药库手册.md](src/开源弹药库手册.md)（约 2.9 万字节，8 节） | §0 十分钟上手 → §2–3 方法（测绘法／三真指标／最小验证／选型十问）→ §4 四线实战配方与坑 → §6 坑钉版总表 → §7 七项可迁移能力＋学习路径＋三个练习 |
| **智能体** | `_kb/INDEX.tsv`（或路由 skill `~/.claude/skills/ammo-library/`） | ① `grep -i <关键词> _kb/INDEX.tsv` 命中 topics 列 ② 读 `_kb/digest/<id>.md`（每份 ≤6KB，关键结论带源件行锚）③ 按「去哪查」的行区间读 `src/` 下的源件 |

## 状态表

| 产物 | 状态 | 规模（2026-12-07 盘上实测） |
|---|---|---|
| 人类手册 | ✅ | `src/开源弹药库手册.md`：8 节，选型十问、四线配方、坑表、学习路径 |
| 智能体导航 `_kb/` | ✅ | 34 个知识单元各一份 digest（doc 7／card 5／record 21／ledger 1）；`SECTIONS.tsv` 252 个标题行区间；`INDEX.tsv` 34 行；`kb_tool.py check` → `PASS FAIL=0`；digest 主会话逐锚回源验收 34/34（账 `_kb/_ACCEPT.md`） |
| 源件镜像 `src/` | ✅ | 117 文件 / 8.2MB：四线弹药目录与评级（`catalog/`）、19 份验证记录（`verify/`，仅文本与 HTML 报告）、29 个可复用脚本（`tools/`）、数据表（`indexed-universe.tsv` 74,093 行、`ai-10k/` 1,008 仓清单、`trend-snap/` W47–W50）、深度分析与实践记录、台账 |
| 路由 skill | ✅ | `~/.claude/skills/ammo-library/SKILL.md`（本地 skill，不入公开仓）；盲测记录见 `_kb/_ACCEPT.md` |
| understand 图谱 | — | 不适用（语料是文档与数据表，非代码仓） |

## 目录

```
讲透Awesome-Universe/
  README.md                 本文件（组索引）
  _kb/                      智能体导航：units.tsv · SECTIONS.tsv · INDEX.tsv · digest/<id>.md
                            DISPATCH-digest.md（新增单元时的派发任务书）· BLINDTEST.md（盲测题库）· _ACCEPT.md（验收账）
  src/                      语料镜像（与源目录同相对布局）
    开源弹药库手册.md         人类易读版
    BRIEF.md QUESTIONS.md INVENTORY.md REPORT.md DEEP-ANALYSIS-20261119.md
    PRACTICE-RECORD.md PRACTICE-RECORD-20261119-deep-analysis.md README.md PROGRESS.md
    catalog/                finance.md gameai.md shortdrama.md writing.md RATING.md
    verify/                 1–19 号验证记录＋资产清单（成片 mp4／wav／png 不入镜像）＋ potie/foreshadow.md ＋ weekly/
    tools/                  29 个脚本（10 py＋19 sh）
    ai-10k/                 A-10k-ONLY.tsv（1,008 仓）· ai-10k-FINAL.tsv（8,051）· REPORT.md · 抓取脚本
    trend-snap/             trend-2026-W47..W50.tsv · new-*.tsv
    topics-universe.tsv indexed-universe.tsv agg-stats.json AMMO-LOCAL-XREF.tsv
```

## 单元 id 速查（`_kb/units.tsv`）

| 类型 | id | 内容 |
|---|---|---|
| doc ×7 | doc-readme · doc-brief · doc-questions · doc-inventory · doc-report-universe · doc-deep-analysis · doc-ai10k-report | 入口页／总任务书／问题空间／本地资产清单／测绘报告／深度分析／AI×10k 报告 |
| card ×5 | card-rating · card-finance · card-gameai · card-shortdrama · card-writing | 评级汇总（★60／验证进度／放弃名单／消费状态）＋四线弹药目录 |
| record ×21 | verify-01 … verify-19（19 份）· record-practice · record-practice-deep-analysis | 逐项验证记录＋两份实践记录 |
| ledger ×1 | ledger-progress | 台账（状态总表／工作日志／周扫记录） |

## 同步（幂等；源目录更新后重跑这三条）

```bash
S=/usr-data/data2/aiplus/awesome-universe; U=~/ai/work4ai/讲透宇宙/05-侦/讲透Awesome-Universe
rsync -a --delete --prune-empty-dirs \
  --exclude='/readmes/' --exclude='/raw/' --exclude='/logs/' --exclude='/face_detection/' --exclude='/.claude/' --exclude='/_kb/' --exclude='/verify/potie/chapters/' \
  --exclude='/ai-10k/deepwiki-batch/logs/' --exclude='/ai-10k/deepwiki-batch/status/' --exclude='.fpdb.json' \
  --exclude='*.mp4' --exclude='*.wav' --exclude='*.png' --exclude='*.avi' --exclude='*.jpg' \
  --include='*/' --include='*.md' --include='*.tsv' --include='*.txt' --include='*.json' --include='*.py' --include='*.sh' --include='*.html' --exclude='*' \
  "$S/" "$U/src/"
rsync -a --delete --exclude='_progress/' "$S/_kb/" "$U/_kb/"
sed -i 's/10\.44\.[0-9]*\.[0-9]*/<内网地址已脱敏>/g' "$U/src/INVENTORY.md"   # 公开仓红线：内网地址不入镜像
```

同步后在本单元复跑验收：`/home/lwz/miniforge3/bin/python /usr-data/data2/aiplus/tools/kb_tool.py check --root "$U/src" --units "$U/_kb/units.tsv"`，末行应为 `CHECK result=PASS FAIL=0`。

## 不入镜像与脱敏

- 不入：474 份第三方 README 语料（`readmes/`，44MB 原料）、`raw/` 搜索分页 JSON、`logs/`、成片与音频图片等二进制、《破铁》小说正文（`verify/potie/chapters/`，原创内容；镜像只留伏笔账）。
- 脱敏：`src/INVENTORY.md` 第 11 行的内网地址已替换为占位符（源目录原件未动）。

## 关联

- 候选池与知识层：[讲透AI-10K](../讲透AI-10K/README.md)（AI×star≥10k 的 1,008 仓 DeepWiki）· [讲透GameAI](../讲透GameAI)／[讲透ShortDrama](../讲透ShortDrama)／[讲透Writing](../讲透Writing)／[讲透Finance](../讲透Finance)（四线候选池全量 DeepWiki）· [讲透ai-trending](../讲透ai-trending/README.md)（周扫新晋仓的知识层）
- 已全链的已验证弹药：`02-透/讲透TradingAgents`（图谱）· `05-侦/讲透HKUDS`（ViMax）· `02-透/讲透last30days-skill`
- 四条产线自己的台账：`/usr-data/data2/aiplus/{finance,gameai,shortdrama,writing}/PROGRESS.md`

## 已知口径（引用前先看）

- 评级目录里的 ★ 是初判，不等于已验证；「已验证」看 `src/catalog/RATING.md` 的验证进度表与消费状态表。
- star 是单日快照（2026-11-12 评级、2026-12-07 周扫）。
- 两个 cron（周报、周扫）自 2026-11-23 起没有再自动产出（依赖常驻会话），周扫 W50 是手动补的。
- 源件里的小出入（共识层 12,185 对 12,186、novel-to-game 产物 13.7KB 是字符数等）记在手册 §8「口径与勘误」。
