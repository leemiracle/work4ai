# verify_L1.py 三轮实测日志（L1V 任务书验收）

- 脚本：`drafts/verify_L1.py`（Python3 标准库，无第三方依赖）
- 用法：`python3 verify_L1.py <卡路径> [--families books,code,wiki]`
- 日期：2026-11-27 · 工人 glm-5.3（一次 1302 中断后按 45-60s 重试口径恢复，续跑零重做）

## 第 1 轮：p5 合并卡 wiki 家族（对照回执 15/15）

```
$ python3 verify_L1.py ../projects/p5-cross-topic-synthesis.md --families wiki
== verify_L1: p5-cross-topic-synthesis.md families=wiki
TOT=15 OK=15 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=1 UNIQ=15
```

- 逐锚 15 条与 `/tmp/p5-merge-check/anchors.txt` 基线**逐行一致**（adk-python/3.5:96 … learn-claude-code/1-overview.md:22，repo/页文件/ranges/nlines 四元组全同）。
- **初跑 16 vs 15 对账**：多出的第 16 条是 `[card L94] 1-overview.md:31 -> executive-ai-assistant/1-overview.md`——L94 落在文末「## 回执」节，卡回执自述「`executive 1-overview.md:31` 初版因斜杠阻断正则漏扫，改后入扫」把修好的锚**又引用了一次**。基线 scan.py 按 `(repo,file,ranges)` 去重所以只计 15；本器初版逐次计票多 1。
- **处置（属解析器问题，已改脚本）**：主扫描新增回执节识别（`^#{1,3}\s*回执` 起始行），其后锚标 `（回执自引，不计入）` 单列 `RECEIPT=` 计数、不进 TOT；同时补 `UNIQ=` 口径与 p5a/p5b 回执可比。复跑即 15/15。
- 结论：**wiki 家族与 p5 家族扫描器行为对齐（15/15 OK、0 越界 0 歧义 0 漏）**。

## 第 2 轮：书页锚家族（两张已验收书卡全量）

```
$ python3 verify_L1.py ../books/agentic-coding-claude-code.md --families books
TOT=207 OK=207 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=179
$ python3 verify_L1.py ../books/mastering-langchain-langgraph.md --families books
TOT=416 OK=416 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=358
```

- 任务书只要求各抽 8-10 个；实际**全卡全量**跑过（207/207、416/416 全 OK），零失配，无需修解析器。
- 归因机制实证：两卡锚均为 `（p.N）`/`(p.N)` 裸页形 → 走「卡缺省书」（卡文件名==manifest id，兜底卡头 `**书名**：X`）；页码校验对 `text/<id>.md` 的 `<!-- p.N -->` 集合（claude-code 总页 377、langgraph 总页 744，抽样 `<!-- p.377 -->`/`<!-- p.5xx -->` 实存）。
- **显式书名形补测**（L1 主文档将用的 `书名 p.N` 形态，import Books().resolve() 直测）：
  - 卡头全名（en-dash `–`＋撇号 `'` 与 manifest src 文件名的 `-`＋无撇号写法不一致）→ 归一化后精确命中 `agentic-coding-claude-code` / `mastering-langchain-langgraph`；
  - 「书名（短名）」括注剥离：`Agentic Mesh（mesh）`→`agentic-mesh`；短名表：`mesh/theories/retail/security`→全中；未知名→None（SKIP 路径）。
- 结论：**书侧家族两类形态（裸页形＋显式书名形）全绿**。

## 第 3 轮：代码行号锚家族（audits/codex-AUDIT.md，全卡全量）

```
$ python3 verify_L1.py ../audits/codex-AUDIT.md --families code
TOT=394 OK=388 OOB=0 MISSING=0 AMBIG=0 SKIP=6 RECEIPT=0 UNIQ=303
$ python3 verify_L1.py ../audits/codex-AUDIT.md          # 组合模式（L1 主文档真实用法）
TOT=410 OK=410 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=317
```

- 任务书要求抽 10 个全 OK；实际**全卡全量** 388 锚 OK。10 锚样例（含三种续引形态）：
  `cr/core/src/lib.rs:1`→codex/codex-rs/core/src/lib.rs · `spec_plan.rs:1269`→（短名续引）codex-rs/core/src/tools/spec_plan.rs · `README.md:1` · `cr/tui/Cargo.toml:32,34,42`（逗号带空格多段）· `cr/app-server/Cargo.toml:46,88,94` · `cr/cli/src/main.rs:143` · `` `:169-170` ``→main.rs（反引号裸行号续引）· `` `:235-236` `` · `cr/exec/src/lib.rs:18-24` · `codex-rs/sandboxing/src/landlock.rs:22-25`。
- SKIP=6 全为 `3.11-hooks-system.md:74-75` 这类 **openai_codex DeepWiki 页锚**（非源码）：单跑 code 家族时按 resolve-first 判 SKIP 并留给 wiki 家族（不占位）；组合模式下 6/6 全被 wiki 家族接走（`-> openai_codex/<页> nlines 全实`），最终 410/410。
- **初跑→终跑修复链（均系解析器问题，已改脚本；卡零改动）**：
  1. 短文件名续引（卡规约「首次全路径后短名续引同一文件」跨段生效）→ 卡级 basename→abs 运行映射＋仓内唯一名兜底（`turn.rs:716-723`→L93 已引入的 session/turn.rs）；
  2. 中截路径 → 仓内后缀唯一匹配（`config/permissions.rs`→core/src/config/permissions.rs、`exec/src/cli.rs`→codex-rs/exec/src/cli.rs）；多候选判 AMBIG；
  3. `cr/` 前缀省略 → PREFIX_FIX 映射 `codex-rs/`；
  4. 逗号后带空格的行号段 `:65, 71, 77` 初版正则截断（静默丢 71/77）→ spec 允许 `[、,]\s*`；
  5. `_structure.txt:65` 多仓候选 → 按卡文本出现的 deepwiki 仓路径过滤到唯一；
  6. wiki 家族 positional 别名被散文词抢 ctx（codex 卡内 "owl" 一词压过 openai_codex）→ 增设「卡文本显式提及的 `<repo路径>/deepwiki`」缺省仓，positional 解析失败时兜底；
  7. books 括号段书名改「已知书名/短名最长子串匹配」（治 `（提示注入防御…，对照 theories p.407）` 前置定语形）＋ A/B 两节括号段占位去重（21→16 双计消除）。
- 卡的问题：**零**（28 条初跑 MISSING 全部归因解析器并修复，无一条是锚写错）。

## 回执（glm-5.3，2026-11-27）

- **脚本**：`drafts/verify_L1.py`，**669 行**，Python3 标准库（re/os/json/argparse/difflib），`python3 verify_L1.py <卡> [--families books,code,wiki]`，写 `<卡>.anchors.txt`。
- **三家族正则要点**：
  - **books**：无括号显式形 `书名\s*[（(]?\s*p\.N(-M)?`（resolve-first 防散文误报，书名须命中 manifest）＋括号段形 `[（(]…p\.N…[）)]`（段内多 `p.N` 全收，书名＝已知书名/短名最长子串，缺省＝卡头 `**书名**：` 或卡名==manifest id）；校验＝`text/<id>.md` 内 `<!-- p.N -->` 存在且 ≤ 总页。
  - **code**：`(?P<pre>仓/)?(?P<path>路径.扩展名白名单):(?P<spec>行号段[,，\s 可混])`＋反引号裸行号 `` `:N` `` 续引；解析链＝显式仓名前缀 > basename 续引映射 > 缺省仓（卡含唯一 root 路径/卡名）> 多仓唯一命中；文件定位＝精确 join > PREFIX_FIX(`cr/`→`codex-rs/`) > 仓内后缀唯一匹配；校验＝行号界内＋打印首尾行源码。
  - **wiki**：照搬 scan2 五正则（RE_FULL/RE_FILEMD/RE_NOMD/RE_SHORT/RE_BARE）＋链式锚 trim_spec＋positional 别名 ctx；新增＝卡提及 deepwiki 路径的缺省仓兜底、REPOS/ALIAS 并库 57 仓（p5a 29＋p5b 26＋审计 2：openai_codex、jingyaogong__minimind）。
- **三轮实测数字**：①p5 合并卡 wiki 15/15（回执口径对齐，回执自引单列 RECEIPT=1）；②书侧 agentic-coding 207/207、langgraph 416/416（全卡全量）＋显式书名形/短名表/括注剥离 resolve 直测 8 例全中；③codex 审计卡 code 388/388（6 SKIP 为 wiki 家族页锚，组合模式 410/410 全绿）。
- **已知局限**：短名歧义（SHORTMAP 未收录或同长并列 → SKIP/AMBIG，不猜）；wiki positional 别名仍可能被散文词污染（缺省仓兜底仅救「卡内显式提及 deepwiki 路径」的卡）；`.md` 锚的 code/wiki 归属靠 resolve-first，单跑 code 家族时 DeepWiki 页锚记 SKIP（组合跑归位）；书名匹配依赖 manifest src 推导的书名（无独立书名字段），来源文件名异常时会退化为模糊匹配；OOB 判定用「≤ 总页＋页锚存在」双条件（空页仍带页锚，实测 claude-code 377/377 连续）。
- **静态检查处置**：L443/444 `ls` None 下标 → 加 `if ls:` 守卫消除；L7 `sys` 未用 → 已删；死行 `bad = [... and False]` → 已删；`alias_pos` 推导式中 `e` 解包未用属标准惯用（保留）。

## 第 4 轮：L1V4 四类解析缺口（主文档全量重扫＋四基线复测）

- 脚本：`tools/verify_L1.py`，674 行 → **906 行**（前任 18:34 修改核实**已生效**：主文档基线实为 `TOT=115 OK=70 OOB=2 MISSING=0 AMBIG=11 SKIP=32`，与任务书 `OK=69 SKIP=33` 差 1＝前任已修一锚；本轮以此实况为「前」）。第 3 轮 TEST.md 已记，任务书「补记第 3 轮」不再需要。
- **改动点（函数级）**：
  1. `cell_spans()`（新）：表格行按 `|` 切单元格、非表格行整行一 cell——续引上下文边界。
  2. `Books.sections()/check_section()`（新）：`<!-- s.N name=… -->` 节锚表＋`s.N 第 X(-Y) 行` 节界+行界双校验。
  3. `scan_books()` 重写四节：C) DataArch s.N 专用 pass 先行占段；A) 无括号显式形改大小写不敏感（标题+短名同位最长优先）＋`p.N, p.M` 链式吸收；B) 括号段**逐记号**归属（记号前最近书名＝显式；逗号紧邻＝链式同书；并列书名→AMBIG）；D) 段内无书名/段外裸 `p.N`→卡缺省书→**同单元格上一个显式书名＝CONT（续引推定，界内才算，不计入 OK）**→SKIP。
  4. `scan_code()`：新增 `CODE_ALIAS{'dsh'→deepseek-harness}`、裸仓名前缀回看（含 `dsh token-meter README.md` 两词形）、`paren_hint()` 括号内 `仓名§` 短引旁证、`cell_repo` 单元格显式归属续引、单元格仓名词标签最弱缺省（判定链最底，why/tgt 留痕「单元格仓名词缺省」）、`rescue()` **全部仓 basename 索引按「该锚全部行号区间界内」消歧**（唯一→OK`（行界消歧）`；多界内→AMBIG 列全附各自 L 首行内容；全界外→OOB 列全）、无仓可归分支 `.md` 置 `free` 让位 wiki 家族（缺口 4 根因修复）。
  5. `main()` 计数加 `CONT`。wiki 家族零改动；`Books.check()/Code.check()` 界内判据零改动（未放宽）。
- **主文档前后**：前 `TOT=115 OK=70 OOB=2 MISSING=0 AMBIG=11 SKIP=32` → 后 **`TOT=244 OK=238 CONT=4 OOB=0 MISSING=0 AMBIG=2 SKIP=0`**。TOT 115→244＝括号段逐记号拆分＋链式吸收＋大小写不敏感短名显式形＋裸续引（CONT）＋DataArch s.N 等新解析面（非缩范围）。
- **四缺口消除量**：①括号段书名 28 SKIP→0（含 4 CONT：`p.271←Codex`、`p.111←Building`、`p.64-72←Mesh`、`p.113-114←Codex`，各经同单元格上文核实）；DataArch `s.N 第 X 行` 4 锚全 OK（节界+行界双验）。②裸仓名前缀/同单元格续引：AMBIG 8→0（design/testing/AGENTS.md×6/architecture 等）、SKIP 后半截（agent.ts 行界消歧→dsh 745 行真身 OK）、`（README.md:90，pi-mono§D8）` 旁证归 pi-mono、`（docs/testing.md:35）`（无 §短引）经单元格仓名词标签 `dsh「…」` 归 dsh（与 L220/L404 同锚显式前缀互证）。③basename 行界消歧：compaction.ts 2 处 OOB→**AMBIG 列全**（见下）；agent.ts AMBIG→OK。④learn-claude-code/1-overview.md:22 ×2 SKIP→wiki OK（84 行页文件，L22 实证即 "the model is the agent…harness" 出处——该页 L22 原文直引 README.md:7-11，**确为出处**）。
- **四基线前后（非 OK 全部 0，未增加）**：

| 卡 | 前 | 后 | 增量机制 |
|---|---|---|---|
| p5 合并卡 wiki | 15/15 | **15/15** | 无变化 |
| agentic-coding-claude-code books | 207/207 | **208/208** | +1＝1 个多记号段逐记号拆分（207 段→208 记号，盘上对账） |
| mastering-langchain-langgraph books | 416/416 | **432/432** | +16＝11 记号拆分（416 段→427 记号）＋5 段外裸 `p.N` 走卡缺省书 |
| codex 审计卡 code | 394=388OK+6SKIP | **同** | 完全一致 |
| codex 审计卡组合 | 410/410 | **423=419OK+4CONT** | books 面 +13＝9 记号拆分/显式形＋4 CONT（`p.22/p.48`、`p.594/p.740`、`p.797（…）/ p.801（…）`、`p.754-755 / p.753-754` 斜杠/括注接续续引，各抽验正确）；6 SKIP 仍由 wiki 接走 |

- **剩余非 OK 清单（全部如实，未凑数）**：
  1. `AMBIG compaction.ts:294-298`（L323、L369 两处）：pi-mono 双胞胎 `packages/coding-agent/src/core/compaction/compaction.ts`（1104 行）与 `packages/durable/src/harness/compaction.ts`（522 行）**按任务书行界判据均界内无法区分**（dsh 65 行界外已列）；真身经内容核验为前者（L294-298 chars/4 heuristic 注释，AMBIG 明细里两候选各附 L294 内容可直接比对），但按内容挑一超出任务书判据，故如实报 AMBIG 列全。
  2. `CONT` ×4：任务书口径「续引推定不计入 OK」故列于非 OK，均有归宿且界内。
- **冒烟**：dsh/pi-mono/qda 三张非基线审计卡跑通无崩溃，新规则（单元格仓名词缺省/行界消歧）零触发——其各自非 OK 属各卡既有锚规约，非本轮回归。
- **纪律执行**：只读输入卡（p5/两书卡/codex 卡零改动）；每轮立即落盘；5 次 1302/1305 中断均 45-60s 退避重试续跑，transcript 断点零重做。

## 第 5 轮：仓根登记（2026-11-28，L3B4 任务书；906 → 1052 行，新 md5 `3bde450c820e4d5dd06e7b4cea8831a2`）

**做法**：内置仓根表拆出 `builtin_code_roots()`；新增登记文件 `tools/code_roots.tsv`（每行「别名<TAB>绝对路径」，`#` 开头与空行跳过，格式不对的行 stderr 一行并跳过；同名别名以登记文件为准，改指内置别名时 stderr「别名 X 由 … 改指 …」，目录不存在的行跳过且不影响内置表）。命令行新增：`--add-repo 别名=/绝对路径`（可重复；校验＝绝对路径＋已存在目录＋别名 `[A-Za-z0-9_.-]+`＋非 `CODE_ALIAS` 键（如 `dsh` 拒绝并提示正式名）＋与已有别名仅大小写不同也拒绝；同路径→提示「已登记」不动文件；换路径→退出码 2 文件一字不改，`--force` 才改写该行；文件不存在新建时先写三行注释头；写入＝同目录临时文件＋`os.replace`）、`--list-repos`（每行 `别名<TAB>路径<TAB>目录存在｜目录不存在<TAB>内置表｜code_roots.tsv`，只打印不建文件）、`--roots-tsv 路径`；`card` 位置参数改可选（与 `--add-repo` 同给时先登记再扫，都不给报用法错）。**扫描逻辑零改动**：登记别名在卡里的用法与内置仓完全相同（「别名 路径」前缀、`别名/路径`、缺省仓、跨仓 basename 消歧自然生效）；只用标准库，`python3 -B` 可跑。

**回归（改前＝/tmp/l3b4/backup 原脚本、改后＝新版；五张 /tmp 副本 stdout 汇总行＋`.anchors.txt` 全部逐字一致，ALL-IDENTICAL）**：

```
main.md               TOT=331 OK=327 CONT=4 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=229
codex-AUDIT.md        TOT=423 OK=419 CONT=4 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=329
deepseek-harness…md   TOT=455 OK=425 CONT=3 OOB=15 MISSING=4 AMBIG=0 SKIP=8 RECEIPT=0 UNIQ=326
pi-mono-AUDIT.md      TOT=284 OK=276 CONT=0 OOB=5 MISSING=0 AMBIG=2 SKIP=1 RECEIPT=0 UNIQ=240
qda-AUDIT.md          TOT=522 OK=468 CONT=3 OOB=5 MISSING=17 AMBIG=0 SKIP=29 RECEIPT=0 UNIQ=340
```
登记文件不存在与仅注释头两种状态都复验过（后者 `WITH-TSV-STILL-IDENTICAL`，且 `--list-repos` stderr 零输出）。

**新登记生效**（夹具仓 `/tmp/l3b4/fixrepo/l3b4only/zz_l3b4.py` 13 行；卡两条锚：前缀形＋不带仓名短径形）：

```
$ python3 -B tools/verify_L1.py /tmp/l3b4/card.md --roots-tsv /tmp/l3b4/roots.tsv   # 登记前
TOT=2 OK=0 CONT=0 OOB=0 MISSING=0 AMBIG=0 SKIP=2 …  ! SKIP … 无仓可归（两条都是）
$ python3 -B tools/verify_L1.py --add-repo fixrepo=/tmp/l3b4/fixrepo --roots-tsv /tmp/l3b4/roots.tsv
已登记 fixrepo -> /tmp/l3b4/fixrepo          # 文件新建＝三行注释头＋fixrepo 行
$ python3 -B tools/verify_L1.py /tmp/l3b4/card.md --roots-tsv /tmp/l3b4/roots.tsv
TOT=2 OK=2 CONT=0 OOB=0 MISSING=0 AMBIG=0 SKIP=0 …
[card L3] OK [code] l3b4only/zz_l3b4.py:3 -> fixrepo/l3b4only/zz_l3b4.py   L3| L3 = "line three marker"…
[card L4] OK [code] l3b4only/zz_l3b4.py:5 -> fixrepo/l3b4only/zz_l3b4.py   L5| L5 = "line five marker"…
```
（前缀形经「裸仓名前缀」归属、短径形经「多仓唯一命中」归属，第 3/5 行原文都进 `.anchors.txt`。）

**拒绝路径（退出码均 2；登记文件 md5 前后一致）**：相对路径 `ERROR: 路径须为绝对路径：'l3b4/fixrepo'`；不存在目录 `ERROR: 目录不存在：'/tmp/l3b4/nosuchdir'`；带斜杠别名 `ERROR: 别名 'a/b' 不合法（只许 [A-Za-z0-9_.-]+）`；`dsh` → `ERROR: 别名 'dsh' 是 CODE_ALIAS 惯用缩写（→ deepseek-harness），请用正式名登记`；同路径重复 → `已登记 …（路径相同，文件未改动）` EXIT=0 文件未动；同别名换路径无 `--force` → `ERROR: …须加 --force（文件未改动）` EXIT=2 md5 不变；加 `--force` → `已改写 fixrepo -> …（--force）`，`--list-repos` 显示新路径。另：无参调用报用法错 EXIT=2；`--add-repo` 与 card 同给＝先登记再扫（新 tsv 一次过，卡 2 锚全 OK）。

**坏登记不拖累**（`--roots-tsv /tmp/l3b4/roots-bad.tsv`，含坏格式行＋不存在目录行）：

```
$ python3 -B tools/verify_L1.py /tmp/l3b4/main.md --roots-tsv /tmp/l3b4/roots-bad.tsv
stderr: code_roots.tsv 行 4 格式不对，跳过：bad line without tab
        code_roots.tsv 行 3：目录不存在，跳过 badrepo -> /tmp/l3b4/no-such-dir
stdout: TOT=331 OK=327 CONT=4 … UNIQ=229（与基线逐字一致，STDOUT/ANCHORS-IDENTICAL）
$ --list-repos → badrepo  /tmp/l3b4/no-such-dir  目录不存在  code_roots.tsv
```
内置别名改指：追加 `qda<TAB>/tmp/l3b4/fixrepo` → stderr `别名 qda 由 /usr-data/data2/repos/agent-repos/humanfia/qda 改指 /tmp/l3b4/fixrepo`，`--list-repos` 来源列显示 `code_roots.tsv`（测完已删该行）。

**卫生**：`--help` 正常；`python3 -W error::SyntaxWarning -B -c "import ast;ast.parse(open('tools/verify_L1.py').read())"` 零输出；`tools/` 下除新建 `code_roots.tsv`（只留三行注释头，不登记任何仓）外无新文件、无 `__pycache__`。测试产物全部在 `/tmp/l3b4/`。

## 第 6 轮：重名登记行与锚前词提示（2026-11-28，L3B5 任务书；1052 → 1105 行，新 md5 `bd3bdaf2570a14145c6de1b514f3f8a3`）

两处小补丁，均按任务书「三」节与 `tools/fixtures/verify_L1/EXPECT.md`（F1–F7、G1–G4）验收，全部在 /tmp 拷贝上跑（`/tmp/l3b5/work/`），改前基线用 `/tmp/l3b5/backup/verify_L1.py` 原版。

**补丁 F（--force 改到生效的那一行）**：`cmd_add_repo` 的 `alias_line.setdefault`（记第一次出现）改为 `alias_last_index(lines)`（直接覆盖→记最后一次出现，与 `merged_roots` 的「后者为准」加载口径对齐）；`--force` 改写时改写 `keep` 行并把前面同名旧行删掉（注释/空行/别的别名原样保留、顺序不变），每个别名处理后都按当前 `lines` 重找行号（防前一别名删行后下标陈旧）。删行数 >0 时打印 `已改写 <别名> -> <路径>（--force；另有 <n> 行同名旧行已并入）`，否则仍是 `已改写 …（--force）`。不加 `--force` 的拒绝路径、路径相同提示、原子写法、加载口径全不动。

F1–F7 实测（`V=…/fixtures/verify_L1`，`W=/tmp/l3b5/work/fw`）：

```
F1  python3 -B v1.py --add-repo fakerepo=$V/fakerepo --force --roots-tsv $W/dup.tsv
    → rc=0；stdout 恰一行：已改写 fakerepo -> $V/fakerepo（--force；另有 1 行同名旧行已并入）
F2  cat -A $W/dup.tsv → 恰三行：# h / other<TAB>$V/nope / fakerepo<TAB>$V/fakerepo（顺序＝注释、别的别名、生效行）
F3  --list-repos → fakerepo<TAB>$V/fakerepo<TAB>目录存在<TAB>code_roots.tsv；stderr 无 fakerepo（0 处）
F4  再跑 F1 → 已登记 fakerepo -> $V/fakerepo（路径相同，文件未改动）；dup.tsv md5 前后均 9bbaa64b33330561ef8095fb2ddad6dc
F5  另拷 dup2.tsv 不加 --force → rc=2；ERROR: 别名 fakerepo 已登记为 $V/fakerepo2-not-exist，要改指 $V/fakerepo 须加 --force（文件未改动）；md5 仍 a84db63e0a8b9f355ffd582ddef9ab37
F6  md5sum tools/code_roots.tsv → 仍 648e94c13e5bf3ff8e14bdfd91f00b45（未动真登记文件）
F7  --list-repos $V/roots-dup.tsv（原件）→ stderr 有「行 4：目录不存在，跳过 fakerepo -> $V/fakerepo2-not-exist」；列表行 fakerepo2-not-exist/目录不存在（加载口径未改）
```

**补丁 G（锚前词提示）**：`scan_code` 内新增 `anchor_hint(s, src)`＋`hint_n` 计数：只在四处「结论 OK 且归属非显式」的 put 前调用——短名续引（cand 分支）、`repo is not None` 的非 expl 路径（单元格续引／缺省仓／正文仓名词，`repo_src` 在解析块内记录）、行界消歧 OK（提示语接在原 `tag` 后加 `；`）、多仓唯一命中。判定：`w1` 经 `repo_of_word` 命中不提示；`w2` 命中不提示（三词式）；`w1` 含 `.` 或 `/`、纯数字、单字符、停用词（24 个，小写比较）不提示。提示语 `锚前词「<词>」不是已登记仓/惯用缩写；归属取自<来源>（疑似未登记仓，需人工核）` 走现成 `# <why>` 行；`scan_code` 返回提示数，stdout 在 `anchors -> …` 之后、`  ! …` 之前加 `  ? 锚前词提示 <n> 处（…）`（0 处不加）。

G1–G4 实测（`card2.md` 拷贝于 `/tmp/l3b5/work/g/`，`--roots-tsv $V/roots.tsv`）：

```
G1  rc=0
G2  stdout 前 3 行与改前逐字相同（TOT=8 OK=5 CONT=0 OOB=0 MISSING=0 AMBIG=1 SKIP=2 RECEIPT=0 UNIQ=7）；
    第 4 行＝  ? 锚前词提示 2 处（OK 但锚前词不是已登记仓：疑似未登记仓，见 .anchors.txt 的 # 行）；
    其后三行 ! SKIP/! SKIP/! AMBIG 与改前逐字相同（diff 仅 3a4 一行）
G3  .anchors.txt 与改前逐字相同只多两行（diff 2a3、6a8）：
      L7 块 nlines=5; L3| l3 之后 → # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自多仓唯一命中（疑似未登记仓，需人工核）
      L9 块 nlines=5; L4| l14 之后 → # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自短名续引（疑似未登记仓，需人工核）
    改前基线 .anchors.txt md5 df5334293da1a9611f39de605d27e0f7（原版脚本重跑复现一致）
G4  L12/L13/L14 三块（显式仓名词／斜杠前缀／三词式）无「锚前词」字样；全文恰出现 2 次
```

**五张真卡回归**（/tmp 副本，改前用 backup 原版、改后用新脚本各跑一次，副本不带旧 `.anchors.txt`）：stdout 逐字一致（`diff` 空）、`.anchors.txt` md5 前后逐一相同、提示数 0（stdout 无 `?` 行）——

| 卡 | 汇总行（前后同） | .anchors.txt md5（前后同） |
|---|---|---|
| AGENT-METHODOLOGY.md | TOT=331 OK=327 CONT=4 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=229 | 32853d0edfebe98d1744eb9d8438b86e |
| codex-AUDIT.md | TOT=423 OK=419 CONT=4 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=329 | 62ad24a23d12778de3991ed963664328 |
| deepseek-harness-AUDIT.md | TOT=455 OK=425 CONT=3 OOB=15 MISSING=4 AMBIG=0 SKIP=8 RECEIPT=0 UNIQ=326 | 1b02c7be2d3cc038468aed077d3d68ec |
| pi-mono-AUDIT.md | TOT=284 OK=276 CONT=0 OOB=5 MISSING=0 AMBIG=2 SKIP=1 RECEIPT=0 UNIQ=240 | 15889d253122b570f8d9579f8295a1f3 |
| qda-AUDIT.md | TOT=522 OK=468 CONT=3 OOB=5 MISSING=17 AMBIG=0 SKIP=29 RECEIPT=0 UNIQ=340 | a6fbd9b85a4b3564a4c57e67bd89f332 |

**卫生**：`--help` 正常（rc=0）；`python3 -W error::SyntaxWarning -B -c "import ast;ast.parse(open('tools/verify_L1.py').read())"` 零输出；唯一 import 行仍 `import re, os, sys, json, argparse, difflib, bisect, tempfile`（只用标准库，未新增）；`tools/` 下无新文件、无 `__pycache__`/`*.pyc`；`tools/code_roots.tsv` md5 仍 `648e94c13e5bf3ff8e14bdfd91f00b45`。测试产物全部在 `/tmp/l3b5/`。

## 第 7 轮：反引号里的锚也认外面的仓名词（2026-11-28，L3B6 任务书；1105 → 1109 行，新 md5 `8042ee7d4dbb2a3ce9b32517c6cd94ce`）

**根因**：真审计卡的代码锚几乎全写成「仓名词或中文在外，`路径:行` 在反引号里」（codex 302、deepseek-harness 316、pi-mono 205、qda 470，裸写合计 9 条）。上一轮的两处功能——「裸仓名前缀＝显式归属」（主循环）与「锚前词提示」（`anchor_hint`）——取锚前词用的都是锚**匹配起点** `s` 之前 64 个字符（`tail = txt[max(0, s - 64):s]`），取词正则要求「词＋空白结尾」。锚在反引号里时 `txt[s - 1]` 是开反引号，尾巴以反引号结尾，`w1` 取不出来：主循环里显式前缀不成立，`anchor_hint` 里 `if not w1: return ''` 直接返回。后果两条：该认的仓名不认（`fakerepo` 隔着反引号的 `mod.py:4` 落到「短名续引」，报 OK 但落点是另一个同名文件，无提示）；该出的提示不出（锚前词是未登记仓时提示 0 处）。

**改法**（只此两处，各加两行，别的都不动）：两处 `tail = txt[max(0, s - 64):s]`（`anchor_hint` 内与主循环「L1V4 缺口 2」注释下方，grep 恰两处）之后各加——

```python
        if txt[s - 1:s] == '`':          # L3B6：锚写在反引号里时，锚前词在开反引号之前，取词前先去掉这一个字符
            tail = tail[:-1]
```

不加「的」字连接、不加停用词、不改取词正则、不改判定、不改提示语。契约＝加一层反引号，不改变每条锚的结论、落点、提示（`card3.md` 就是 `card2.md` 第 7–14 行的「加反引号」版，逐行对应）。

**实测**（`V=…/fixtures/verify_L1`，`T=tools/verify_L1.py`，修前脚本备份于 `/tmp/l3b6/backup/`；card3 拷贝于 `/tmp/l3b6/work/{b,a}-card3/`，命令 `python3 -B $T card3.md --roots-tsv $V/roots.tsv`）：

```
H1  rc=0（修前同 rc=0）
H2  stdout 第 1–4 行：
      == verify_L1: card3.md families=books,code,wiki
      TOT=10 OK=7 CONT=0 OOB=0 MISSING=0 AMBIG=1 SKIP=2 RECEIPT=0 UNIQ=7
      anchors -> card3.md.anchors.txt
        ? 锚前词提示 4 处（OK 但锚前词不是已登记仓：疑似未登记仓，见 .anchors.txt 的 # 行）
    其后恰三行  ! SKIP newrepo/pkg/mod.py:3 ／ ! SKIP newrepo/mod.py:4 ／ ! AMBIG README.md:3，与修前逐字相同
    （修前汇总行 UNIQ=6、无 ? 行；diff before/after stdout 仅 2c2 UNIQ 6→7 与 3a4 一行 ? 行）
H3  .anchors.txt 对修前只有三处差别（diff 2a3／6a8／679,680c681,682／686a689／688a692）：
      ①L14 块：OK mod.py:4 -> fakerepo/pkg/mod.py（短名续引）＋L4| l4 变 OK mod.py:4 -> fakerepo/mod.py＋L4| m4（块内无 # 行）
      ②L9 块与 L17 两处共三块各多一行 # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自多仓唯一命中（疑似未登记仓，需人工核）
      ③L11 块多一行 # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自短名续引（疑似未登记仓，需人工核）
    修前 .anchors.txt md5 5cdb76db0592a0d129219017eb4d63bc；修后 54b0ebd5df159ad38ddc687a09ad20ec
H4  「锚前词」恰 4 次（全是 newrepo）；「（短名续引）」恰 2 次（L11、L16）；L14 块无 # 行
H5  UNIQ 修前 6 → 修后 7（L14 落点变了，三元组多一种）；TOT 与各状态数不变
H6  card2.md 裸写重跑：stdout 与 .anchors.txt 与修前逐字节相同（G2＝TOT=8 … UNIQ=7＋? 锚前词提示 2 处；G4 锚前词恰 2 次）；F1–F7 全过（F4 前后 md5 均 9bbaa64b33330561ef8095fb2ddad6dc；F6 code_roots.tsv 仍 648e94c13e5bf3ff8e14bdfd91f00b45）
```

**五张真卡回归**（/tmp 副本两份互不覆盖，修前 backup 原版／修后新脚本，命令 `ionice -c3 python3 -B <T> <卡>.md`）：stdout 与 `.anchors.txt` 前后**逐字节一致**（diff 全空），退出码均 0，提示数 0（stdout 无 `?` 行）——

| 卡 | 汇总行（前后同） | .anchors.txt md5（前后同） |
|---|---|---|
| AGENT-METHODOLOGY.md | TOT=331 OK=327 CONT=4 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=229 | 32853d0edfebe98d1744eb9d8438b86e |
| codex-AUDIT.md | TOT=423 OK=419 CONT=4 OOB=0 MISSING=0 AMBIG=0 SKIP=0 RECEIPT=0 UNIQ=329 | 62ad24a23d12778de3991ed963664328 |
| deepseek-harness-AUDIT.md | TOT=455 OK=425 CONT=3 OOB=15 MISSING=4 AMBIG=0 SKIP=8 RECEIPT=0 UNIQ=326 | 1b02c7be2d3cc038468aed077d3d68ec |
| pi-mono-AUDIT.md | TOT=284 OK=276 CONT=0 OOB=5 MISSING=0 AMBIG=2 SKIP=1 RECEIPT=0 UNIQ=240 | 15889d253122b570f8d9579f8295a1f3 |
| qda-AUDIT.md | TOT=522 OK=468 CONT=3 OOB=5 MISSING=17 AMBIG=0 SKIP=29 RECEIPT=0 UNIQ=340 | a6fbd9b85a4b3564a4c57e67bd89f332 |

**卫生**：`--list-repos` 输出与 stderr 前后逐字相同；`--help` 正常（rc=0）；`python3 -W error::SyntaxWarning -B -c "import ast;ast.parse(open('tools/verify_L1.py').read())"` 零输出；import 行未动（只用标准库）；`tools/` 下无新文件、无 `__pycache__`；`tools/code_roots.tsv` md5 仍 `648e94c13e5bf3ff8e14bdfd91f00b45`。测试产物全部在 `/tmp/l3b6/`。
