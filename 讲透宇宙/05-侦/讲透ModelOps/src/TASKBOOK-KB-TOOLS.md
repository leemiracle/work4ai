# TASKBOOK-KB-TOOLS · 知识库工具六件（fixer＝glm-5.3；2026-12-09）

> 目标：T1–T3、T6 四支 Python 小工具＋T5 一个 bash 同步脚本＋T4 升级既有生成器，**纯标准库**，Python 3.8（系统 `python3`）与 3.12（`/home/lwz/miniforge3/bin/python`）都能跑。语料根＝`/usr-data/data2/aiplus/model-ops/`（下称 `$R`）；work4ai 根＝`~/ai/work4ai`（下称 `$W`）；组目录＝`$W/讲透宇宙/05-侦/讲透ModelOps`（下称 `$G`）。
> 冲刺合同：范围＝下面 T1–T6＋各自的 unittest；排除＝除 T4 点名的 `tools/w4_readme.py` 外不改 `tools/` 下既有脚本、不改 `_kb/` 下任何 tsv 与 digest、不改 `$W` 下任何文件（T5 只做 `--dry-run` 演示，正式执行由主会话决定）、不联网。完成判定以「§验收 在真实数据上跑通」为准，工人自报不算。

## 通用约束

- 文件都落 `$R/tools/`：`kb_build_xref.py`、`kb_digest_dump.py`、`xref_anchor_check.py`、`w4_link_check.py`、`mirror_to_work4ai.sh`；测试落 `$R/tools/tests/test_kb_build_xref.py`、`test_kb_digest_dump.py`、`test_xref_anchor_check.py`（unittest＋`tempfile` 夹具，不依赖真实数据）。
- 3.8 兼容：不用 `str.removeprefix/removesuffix`、`dict | dict`、运行期求值的 `list[str]` 注解、`match`。
- 输出一律 UTF-8、制表符分隔、带表头、末尾有换行；字段里的 tab／换行替换成空格；**同输入必同输出**（幂等）。
- 行数口径与 `aiplus/tools/kb_tool.py` 一致：按 `\n` 切分，末行无换行也算一行。可以 `import` 它的 `split_lines`／`count_lines`（`sys.path` 加 `/usr-data/data2/aiplus/tools`），也可以照抄这两个函数——二选一，别改它。
- 写文件用 Write 工具；代码里别出现 `'''`（Bash 工具会吞）。**每写完一支工具立即落盘并跑通它自己的测试，再写下一支。**

## T1 `kb_build_xref.py` —— 跨线指针索引（XREF.tsv＋REPO-INDEX.tsv）

用法：`python3 -B kb_build_xref.py [--root $R] [--work4ai $W]`

**输入**
1. `$R/_kb/xref-rules.tsv`（人工维护，72 行；表头 `xid	kind	family	name	path	note`；kind ∈ skill／line／group／doc；path 多为绝对路径）。
2. `$R/_kb/xref-family-rules.tsv`（人工维护；表头 `order	scope	regex	family`；scope ∈ text／domain）。
3. `$W/讲透总索引-deepwiki检索表.md` 的「## 主表」节（到下一个 `## ` 为止）：形如 `| 领域 | [单元名](讲透宇宙/…/INDEX.md)… | owner/repo | 页数 | 认知区 |`，链接后可能带后缀（如 `✅已蒸馏`）。**只收第 3 列含 `](讲透宇宙/` 的行**（现 167 行）。
4. `$R/catalog.tsv`（有表头，19 列，**按表头名取列**，不要按位置）。
5. `$W/讲透宇宙/05-侦/讲透ModelOps/UNDERSTAND.md` 的表格行（现 12 行，含 LlamaFactory 仅图谱那行）。

**XREF.tsv**（表头 `xid	kind	domain	family	name	slug	path	exists	entry	size	note`）
- 检索表行：`xid=dw-<单元名去掉前缀「讲透」>`（重名则加 `-2`、`-3`）；kind＝`deepwiki-unit`；domain＝领域；path＝检索表里的相对路径（相对 `$W`）；exists＝`os.path.exists($W/path)` → 1／0；entry＝path；size＝页数；note＝链接后缀（没有则空）。
- family 判定：先把 scope=text 的规则按 order 升序，对「单元名＋空格＋slug」的小写做 `re.search`，**首个命中为准**；都没命中再按 scope=domain 的规则（order 升序）对领域做 `fullmatch`。
- 人工规则行：xid／kind／family／name／note 照抄；domain、slug 留空；path 照抄；exists 同上；entry＝path 是目录时取 `README.md`／`INDEX.md`／`README` 里第一个存在的（相对 path），都没有则空；size＝目录取一级子目录个数、文件取字节数。
- 排序：检索表行按原顺序在前，人工规则行按文件顺序在后。
- 末行打印 `XREF rows=<n> missing=<m>`。**missing>0（任一 exists=0）或检索表解析出的行数 <160 → 退出码 1**。

**REPO-INDEX.tsv**（表头 `slug	family	subfamily	name	kind	stars	license	pushed_at	archived	local_status	dw_status	dw_unit	graph	understand	unit_dir	docs`）
- catalog 每个数据行一行，保持原顺序；`dw_unit` 以 `~/ai/work4ai/` 开头时去掉该前缀，否则照抄；`graph` 列非空→`Y`，否则空。
- understand／unit_dir／docs 来自 UNDERSTAND.md 表格：第 2 列形如 `owner/repo` 的行才算；第 3 列开头匹配 `(\d+) / (\d+) / (\d+) / (\d+)` → `understand=<n>n/<e>e`；第 4 列含「未做」→ `docs=graph-only`，否则取该列里所有 `(\d+) 篇` 的最大值 k → `docs=onboarding+explain<k>`；第 6 列里第一个反引号 token（去反引号与尾部 `/`）→ `unit_dir`，含「待建」或没有反引号 → 空。按 slug 关联，关联不上的三列留空。
- 末行打印 `REPO-INDEX rows=<n> understand=<k>`；行数≠catalog 数据行数 → 退出码 1。

## T2 `kb_digest_dump.py` —— digest 验收打印（把每条结论引用的源件行整行打出来给主会话过目）

用法：`python3 -B kb_digest_dump.py [--root $R] [--units $R/_kb/units.tsv] (--id UID [--id UID2 …] | --all) [--width 600] [--max-range 12] [--map]`

- 对每个 id：读 `$R/_kb/digest/<id>.md` 与 units.tsv 里对应的源件；首行打印 `== <uid> src=<path> src_lines=<n> digest_bytes=<b>`。
- 取「## 关键结论」节里以 `- ` 开头的每个条目：打印 `### <条目全文>`；再按出现顺序取条目里的行锚（正则与 kb_tool 的 `ANCHOR_RE` 相同）：`L<a>` 或 `L<a>-<b>`。
  - 区间行数 > `--max-range` 时只打印 `[L<a>-<b> 宽区间 k 行，只印首尾]` 与首、尾两行；否则逐行打印。
  - 每行格式： `   L<n>(<字节数>B): <整行文本截到 --width 字符>`，被截断的行尾加 `…[截]`；越界打印 `   L<n> OUT_OF_RANGE`。
- `--map`：另把「## 去哪查」里 `- L<a>…` 开头的行逐条打印，并标注起点行是否为源件标题行（`grep -n '^#'` 口径，H1–H3）：`MAP OK`／`MAP NOT_HEADING`。
- 退出码恒 0。

## T3 `xref_anchor_check.py` —— 经验卡的跨文件行锚检查

用法：`python3 -B xref_anchor_check.py [--width 600] [--show] <卡.md> [<卡.md> …]`

- 卡的 front-matter 里有一行 `line_root: /绝对目录`；正文里的锚写成 `〔<相对路径>:L<n>〕` 或 `〔<相对路径>:L<a>-<b>〕`（全角方括号〔〕、ASCII 冒号；相对路径以 `/` 开头时按绝对路径处理）。**一个〔〕内可以有逗号分隔的多个锚**（ASCII 逗号 `, ` 或中文逗号 `，`），后面的项可以省略路径（沿用本括号内前一项的路径），也可以各自带路径——真实例子：`〔PROGRESS.md:L18-19, L39〕`、`〔一键部署脚本/README.md:L4, PROGRESS.md:L29〕`、`〔PROGRESS.md:L112-114〕`。**逐项解析、逐项检查、逐项各输出一行**；括号里出现解析不了的项（既不是 `路径:L<n>` 也不是 `L<n>`）时输出 `WARN	UNPARSED	<原文>`。
- 解析顺序＝`normpath(join(line_root, 相对路径))`。逐锚检查：文件存在；`a ≥ 1`；`n ≤ 文件行数`；`a ≤ b`。
- 每锚一行：`OK|FAIL	<卡文件名>	<相对路径>:L…	<被引首行字节数>`；FAIL 行末尾带原因（`NO_FILE`／`OUT_OF_RANGE(max=<行数>)`／`BAD_RANGE`）。`--show` 时 OK 行下面缩进打印被引行（截到 --width，越界加 `…[截]`）。
- 卡没有 `line_root` 或一个锚都没有 → 各记一条 `WARN`。
- 末行 `ANCHOR result=PASS|FAIL total=<n> fail=<m> cards=<k>`；有 FAIL → 退出码 1。

## 测试（每支工具一份 unittest）

- T1：检索表两种行形（带／不带后缀）解析；family 规则优先级（text 命中优先于 domain；order 小者优先）；UNDERSTAND 行的三种形态（正常／`待建`／含「未做」）；字段含 tab 被替换；输出带表头与末尾换行。
- T2：锚解析（单行／区间／越界）、宽区间压缩、`--map` 的 NOT_HEADING 判定。
- T3：OK／文件不存在／越界／a>b／绝对路径五种；一个括号内多锚（省略路径的继承、各自带路径、中文逗号）；括号内解析不了的 WARN；缺 `line_root` 的 WARN；末行汇总格式。

## T4 `tools/w4_readme.py` 升级 —— 组 README 改成四层入口（仍幂等）

现状：100 行，生成 `~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/README.md`（标题＋范围说明＋统计行＋知识单元表＋跨组引用节＋尾注；写 `.tmp` 再 `os.replace`）。**保留它现有的统计与两段表的生成逻辑**，只改输出结构。目标结构（按序）：

1. `# 讲透ModelOps · 模型操作知识库（DeepWiki／repo-docs／understand 图谱／智能体导航）`
2. 引言 blockquote（3 行）：建组 2026-11-28、最近更新日期（`date` 现取）；范围句（保留原文的意思：314 条清单→262 唯一 slug；本线新抓 85＋92，另 85 复用既有单元）；一句话定位（六族模型操作知识：`src/research/` 七张深研卡＋`src/模型操作手册.md` 人读＋`_kb/` 智能体导航）。
3. `## 怎么用（两种读者，两条路）`：两行表——人：`src/模型操作手册.md`（8 节）→ 学习路径 `_kb/learning-path.md`；智能体：`_kb/INDEX.tsv`（或本机路由 skill `model-research-kb`）→ `_kb/digest/<id>.md` → 源件行区间。
4. `## 状态表`：产物｜状态｜规模。行：人类手册（`src/模型操作手册.md` 字节数，文件不存在写「未生成」）；深研卡（`src/research/*.md` 个数与合计字节）；知识库 `_kb/`（digest 个数＝数 `_kb/digest/*.md`；`INDEX.tsv` 行数）；跨线指针（`XREF.tsv` 数据行数）；仓索引（`REPO-INDEX.tsv` 数据行数）；understand 图谱（全链仓数＝单元目录下 `onboarding/ONBOARDING.md` 存在的个数，节点／边合计读 `UNDERSTAND.md` 表格现加）；DeepWiki／repo-docs（沿现有统计）。**全部现算**，文件不存在就写「未生成」，不写死数字。
5. `## 目录`（代码块，静态）：`README.md`、`UNDERSTAND.md`、`_kb/`（units／SECTIONS／INDEX／XREF／REPO-INDEX／digest／learning-path）、`src/`（research／experience／模型操作手册／catalog.tsv／ERRATA-FORMAL／台账）、`<org>_<name>/`（deepwiki／repo-docs／onboarding／explain）。
6. `## 1. 知识单元清单（DeepWiki／repo-docs）`＋现有的 180 行表。**改两处**：对存在 `<单元>/onboarding/ONBOARDING.md` 的单元，产物列末尾追加 ` / 图谱精讲`，状态列 `docs`→`docs＋understand`、`✅100%`→`✅100%＋understand`。
7. `## 2. understand 图谱与精讲`：一句说明（图谱 JSON 在各仓 `.understand-anything/`，本目录只放文档）＋链接 `UNDERSTAND.md`＋全链单元的链接列表（现算，形如 `- [hiyouga…](单元目录/)`）。
8. `## 3. 既有单元跨组引用`（现有那一节，标题改编号）。
9. 尾注：生成时间现取＋生成命令；「镜像同步：`bash src/tools/mirror_to_work4ai.sh`」（脚本见 T5）；研究卡与勘误的指引保留。
10. **写盘前对全文应用 `$R/tools/mirror-redact.tsv`**（读法同 T5 第 5 步：制表符分隔「原文<TAB>替换」、`#` 注释、按文件顺序字面替换）——公开仓红线：输出里不得出现 `~`（现为 `~`）。

约束：Python 3.8；不改 `finalize_catalog.py`；重跑两次输出逐字节相同（除尾注生成时间——把它放到单独一行并在幂等测试里跳过该行）。

## T5 `tools/mirror_to_work4ai.sh` —— 语料根 → work4ai 镜像同步（幂等）

`bash` 脚本，`set -euo pipefail`，所有路径写成脚本顶部的变量；`--dry-run` 只打印将做什么。步骤：

1. （可选 `--regen-readme`）先跑 `python3 "$R/tools/w4_readme.py"`。
2. **`src/`**：白名单逐项 `rsync -a`（项不存在就打印 WARN 跳过）：目录 `research/`、`experience/`、`tools/` 用 `--delete`（并排除 `__pycache__/`、`*.pyc`）；单文件：`模型操作手册.md`、`README.md`、`PROGRESS.md`、`PLAN-*.md`（glob）、`catalog.tsv`、`ERRATA-FORMAL.md`、`PROPOSAL-D-understand-queue.md`、`NOTES-D-*-merge-*.md`、`TASKBOOK-D-GATE-ADDENDUM.md`、`TASKBOOK-D-REVERIFY.md`、`TASKBOOK-EXPERIENCE.md`、`TASKBOOK-KB-TOOLS.md`。**不要**把 `repos/`、`_raw/`、`logs/`、`status/`、`dw-batch/`、其余 `TASKBOOK-*`、`*_MAIN-ACCEPT.md`、`hints.tsv`、`local-index.tsv`、`link-report.tsv`、`resolved*.tsv` 带进去。
3. **`_kb/`**：`rsync -a --delete --exclude '_progress/' "$R/_kb/" "$G/_kb/"`。
4. **路径前缀改写**（只动镜像副本）：`$G/_kb/units.tsv` 与 `$G/_kb/digest/*.md` 里把 `../../../..~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/` 换成 `../`（图谱单元的源件在镜像里位于 `src/` 的上一级）。
5. **脱敏**（只动镜像副本，第 4 步之后做）：按 `$R/tools/mirror-redact.tsv`（制表符分隔「原文<TAB>替换」，`#` 开头为注释，按文件顺序逐条应用）对 `$G/src/` 与 `$G/_kb/` 下所有 `.md`／`.tsv` 文本文件做原地替换；现表两条：`~`→`~`、`offline-vllm-deploy-doc`→`offline-vllm-deploy-doc`（`/usr-data/data2/...` 其余路径保留不动）。用 `grep -Il ''` 限定文本文件；替换用的正则元字符按字面处理。
5b. **组内一方文档脱敏**（同一替换表、同一读法）：`$G/README.md`、`$G/UNDERSTAND.md`、`$G/*/README.md`、`$G/*/onboarding/*.md`、`$G/*/explain/*.md`——**绝不碰** `deepwiki/` 与 `repo-docs/` 子树；开关 `--no-group-docs` 跳过；`--dry-run` 只打印将处理的文件数。
6. **镜像内复算与校验**：`python3 /usr-data/data2/aiplus/tools/kb_tool.py index --root "$G/src" --units "$G/_kb/units.tsv" --out "$G/_kb/INDEX.tsv"`，再跑 `check`（同参数）——末行必须是 `CHECK result=PASS FAIL=0`，否则退出码 1 并原样打印 check 输出。
7. 末行汇总：`MIRROR src_files=<n> src_bytes=<b> digests=<d> check=PASS`。

## T6 `tools/w4_link_check.py` —— 组 README 相对链接检查

用法：`python3 -B w4_link_check.py <README.md>`。抽正文里所有 `](相对路径)` 形式的链接（去掉 `#锚点`、忽略 `http(s)://`），逐个检查文件／目录是否存在（相对 README 所在目录）；锚文本形如 `[x](a/b/README.md)` 也算。输出每条坏链一行，末行 `LINKS total=<n> broken=<m>`；`broken>0` 退出码 1。

## T7 `tools/gen_taskbook_understand.py` —— understand 批分析任务书生成器（L 档 8 仓用；2026-12-09 22:05 追加）

背景：D 阶段给每个仓写的批分析任务书（范本 `/usr-data/data2/aiplus/model-ops/TASKBOOK-D-EasyEdit.md`，72KB）里，批次表、分工表、应建符号数都是可机算的，只有「仓库事实」与「特例」是手写的。L 档还有 8 个仓（peft 32 批／trl 26／dspy 11／optuna 13／shap 14／lm-evaluation-harness 9／verl 待 prepare／EasyEdit 已有），需要一个生成器。

用法：`/home/lwz/miniforge3/bin/python -B tools/gen_taskbook_understand.py --repo <仓真身绝对路径> --slug <owner/name> --tier L --facts <可选：仓库事实 md> --out <输出路径>`
（`--head` 不传就自己 `git -C <repo> rev-parse --short HEAD` 现取。）

**输入**：`<repo>/.understand-anything/intermediate/batches.json`（`batches[].batchIndex` 从 1 起、`batches[].files[].path` 相对仓根）与 `import-map.json`（`importMap`：源文件 → 目标列表；`stats`）。应建符号数用现成量具：`/home/lwz/miniforge3/bin/python -W ignore ~/ai/pipeline-bin/understand/py_symbol_coverage.py <repo> --expect N`（输出形如 `batch N: 应建符号 <k>（class a + function/method b…）`，取 k；用 subprocess 调、解析那一行；量具脚本只读不改）。

**输出结构**（与范本同节号，方便工人按老习惯读）：
- 文首：标题 `TASKBOOK-D-<name>：<owner/name> understand 批分析任务书（model-ops D 阶段 L 档）` ＋ 质量闸追加提示（指向 `/usr-data/data2/aiplus/model-ops/TASKBOOK-D-GATE-ADDENDUM.md`，一句说明「每片落盘前必跑 summary_gate」）。
- §0 必读与输入：规范 `/home/lwz/.understand-anything-plugin/agents/file-analyzer.md`；派发模板 `~/ai/pipeline-bin/understand/DISPATCH-TEMPLATE.md` 与占位符（`{REPO}`＝仓真身路径；若仓是软链要写明「别用软链路径跑工具」，由 `--via-symlink <软链路径>` 可选参数给出）；`batches.json` 现算事实（批数、文件数）；`import-map.json` 现算事实（importMap 对数／源文件数，注明「为底稿非真值」）；产物命名规则（`batch-N.json` 或 `batch-N-part-K.json`，禁止 slug）；临时文件前缀 `_UG-<代号>_` 放 `intermediate/`，不用 /tmp。
- §1 仓库事实：有 `--facts` 就原样嵌入（标题「主会话已核的仓库事实；与源码冲突以源码为准并写进回执」），没有就写一句「本仓未附事实节，写摘要前先读源码」。
- §2 批次表（机算）：每批一行「批号｜文件数｜importMap 对数（源文件在本批的去重对）｜`--expect`｜代表文件（批内路径最短的 1–2 个，若含 `__init__.py` 标出）」。
- §3 特例与契约：从范本 `TASKBOOK-D-EasyEdit.md` 的 §3 逐条改写成通用版，存成模板文件 `tools/taskbook_sections_generic.md`（由你一次写好；生成器读它）：节点 id 与前缀（`file:`／`config:`／`document:`／`service:`／`function:`／`class:`；函数 id＝`function:<路径>:<全路径>`）、imports（importMap 为底稿、AST 重扫 1:1 对账、外部库不建、同词干误配与包式仓子包两型假阳）、inherits（仓内基类 1:1、外部基类不建）、calls（只建裸名调用；`self.`／`super()`／实例方法不建）与 documents／configures 口径、跨批契约（只建自己批的节点；边的另一端由对方建；端点必须在 `batches.json` 文件集里）。EasyEdit 专属的事实（具体文件名、行号）一律不带进通用版。
- §4 硬条款、§5 纪律：同范本（去 EasyEdit 专属内容）；自检命令清单写全（verify_batches／py_symbol_coverage／imports_truth＋扁平包根假阳提醒／calls_check／summary_gate）。
- §6 分工（机算）：工人代号 `<前缀>-A, -B, …`（前缀取仓名首字母大写组合，如 PEFT／TRL／DSPY），批数÷8 向上取整定工人数（上限 6）；按 importMap 对数降序把批轮转分给各工人（枢纽批先分），每个工人的批序＝对数降序；给出派发顺序（工人按其最大批对数降序）与「主会话每次只放 2 个上机」。断言：每个批号恰好出现在一个工人的批序里。
- §7 回执：同范本的每批一行格式 ＋ 任务书／事实节与源码不符之处 ＋ `date` 现取的收工时间。

**约束**：只读 `pipeline-bin` 与范本；不改任何既有任务书；Python 3.8 语法兼容、仅标准库；输出 UTF-8；同输入同输出（除生成时间行，放到文末单独一行）；**生成后自检**：`grep -c '^| ' <out>` 的批表行数＝批数、所有批号 1..N 各出现一次（打印一行 `TASKBOOK ok batches=N workers=K`）。

**测试**：`tools/tests/test_gen_taskbook_understand.py`——用临时目录造一个两批的小仓（`batches.json`＋`import-map.json` 夹具；应建数通过可注入的 `expect_fn` 桩提供，不依赖真实量具）：断言批表行数、分工覆盖且不重复、必需标题齐全、幂等（两次输出除时间行外一致）。

**验收（主会话在真实数据上跑）**：对 `/usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/dspy`（11 批）生成一份到 `/tmp/gen-taskbook-dspy.md`，打印末行 `TASKBOOK ok …`；批表与 `py_symbol_coverage.py --expect` 抽 2 批人工对；两套解释器单测全绿。

## 验收（主会话在真实数据上跑；全部满足才算完成）

```
cd /usr-data/data2/aiplus/model-ops
python3 -B -m unittest discover -s tools/tests -p 'test_*.py'        # 系统 python3.8 全过
/home/lwz/miniforge3/bin/python -B -m unittest discover -s tools/tests -p 'test_*.py'   # 3.12 全过
python3 -B tools/kb_build_xref.py && python3 -B tools/kb_build_xref.py   # 两次输出一致、两份 tsv 的 md5 不变；XREF missing=0
python3 -B tools/kb_digest_dump.py --id card-01a-peft-align-edit-unlearn --width 300 --map
python3 -B tools/xref_anchor_check.py <主会话给的经验卡>
python3 -B tools/w4_readme.py && python3 -B tools/w4_readme.py          # 两次输出一致；README 头部是四层入口
python3 -B tools/w4_link_check.py ~/ai/work4ai/讲透宇宙/05-侦/讲透ModelOps/README.md   # broken=0
bash tools/mirror_to_work4ai.sh --dry-run                                  # 只打印计划；正式跑由主会话决定
```

T4–T6 的测试：`test_w4_readme.py`（用临时目录造最小 catalog 与单元目录，断言四层标题齐全、understand 状态列追加、幂等）；`test_w4_link_check.py`（好链／坏链／带锚点／外链忽略）；T5 是 shell，用 `bash -n` 做语法检查并在 `--dry-run` 下跑通即可（不写单测）。

工具落盘顺序建议：T1 → T2 → T3 → T5 → T6 → T4（T4 依赖对现有生成器的阅读，放最后）。

## T8 `tools/docs_anchor_check.py` —— 文档行锚回源打印＋支撑度体检（2026-12-10 追加；fixer＝glm-5.3）

背景：ONBOARDING／explain 文档的行锚，`anchor_verify.py` 只查「行号在不在文件界内」，查不到「锚指到了别的文件」与「锚旁边点名的标识符不在那一行」。主会话验收靠一支临时脚本（`/tmp/mo-docs-anchor-dump3.py`，/tmp 会清空）把每个锚所指的源码行整行打出来对读；L 档还有 7 个仓的文档要验，把它固化成工具。

用法：`python3 -B tools/docs_anchor_check.py --repo <仓根> <md> [<md> …] [--width 170] [--from <行>] [--to <行>] [--support-len 60]`

- **锚的写法（与已验收文档一致）**：全锚 `` `src/…/x.py:21` ``／`` `src/…/x.py:757-763` ``（路径相对仓根）；短锚 `` `:43` ``／`` `:30-32` `` 归属＝**同一文档行里它左边最近的路径提及**（路径提及可以不带行号，如 `` `src/llamafactory/v1/trainers/sft_trainer.py`（79 行）…`compute_loss`（`:43`）``）；同一行左边没有路径 ⇒ 沿用上一文档行的路径并标 `CARRIED`；上下文都没有 ⇒ `ORPHAN`。路径正则要覆盖 `.py .md .yaml .yml .json .txt .sh .toml .in .cjs .cu .ru` 与无扩展名文件（`Makefile`、`Dockerfile*`、`LICENSE`、`CLAUDE.md`、`.env.local`、`.pre-commit-config.yaml`、`MANIFEST.in`、`pyproject.toml`、`readme`），允许以 `.github/`、`.ai/` 这类点目录开头。`xx.py:21` 这种紧贴路径的全锚不要再当短锚重复解析。
- **每锚输出一行**：`<判定>\t<文档名>:L<文档行>\t<路径>:<a>[-<b>]\t<锚左边 40 字符的上下文（反引号去掉）>`，下面缩进打印被引源码行（`行号: 整行`，截到 `--width`，尾部加 `…[截]`；空行不打印；区间超过 12 行只印首尾两行＋`… (N lines)`）。
- **判定五档**：`OK`；`NOFILE`（路径在仓里找不到）；`OOB`（a<1 或 b>文件行数 或 a>b，写出文件行数）；`CARRIED`（沿用上一行的路径——只是提示，仍打印源码行）；`ORPHAN`（找不到归属路径）。行数口径＝`wc -l`（末行无换行不算一行）。
- **支撑度体检（启发式，只标记不判死）**：取锚左边 `--support-len` 字符的上下文，抽其中的反引号标识符（`` `name` ``、`` `Class.method` ``、`` `x.y` ``，长度 ≥3）；**有标识符而它们的最末段（按 `.` 切）一个都不出现在被引行里**（单行锚看该行 ±1 行，区间锚看全区间）⇒ 在判定后追加 `UNSUPPORTED`，并把上下文里抽到的标识符列出来。没有标识符就不判。
- `--from`／`--to` 只处理文档的该行号区间（按文档行号）。多份 md 依次处理，各自小结。
- **末行汇总**：`DOCS-ANCHOR result=PASS|FAIL files=<f> total=<n> nofile=<a> oob=<b> orphan=<c> carried=<d> unsupported=<e>`；`nofile+oob+orphan>0` ⇒ `FAIL` 且退出码 1（`UNSUPPORTED`、`CARRIED` 不计入 FAIL，由主会话人工判读）。
- 约束：只读；Python 3.8 语法兼容、仅标准库；同输入同输出。

**测试**：`tools/tests/test_docs_anchor_check.py`（临时目录造 2 个源文件＋1 份 md）：全锚 OK；路径提及＋短锚 OK；跨行沿用 ⇒ CARRIED；无路径 ⇒ ORPHAN；越界 ⇒ OOB 且末行 FAIL、退出码 1；标识符不在被引行 ⇒ UNSUPPORTED；区间 >12 行的压缩打印。

**验收（主会话在真实数据上跑）**：`python3 -B tools/docs_anchor_check.py --repo /usr-data/data2/aiplus/model-ops/repos/hiyouga/LlamaFactory "<explain 目录>"/*.md`，把各档计数与主会话已知数对（explain-08 现为 total=44 oob=0；explain-10 total=38）；再对一份故意写坏锚的副本确认能报 OOB／UNSUPPORTED。

## T9 派发记录

- 2026-12-10 01:0x：T7＋T8 一并派 fixer（glm-5.3），任务书＝本文件 T7、T8 两节＋「通用约束」；T7 的 `--facts` 先不附（L 档仓的事实节由主会话后补）。
- 2026-12-10 18:1x：T11c＋T12＋T13 一并派 fixer（glm-5.3），18:26 收工，**三支均已验收**（主会话独立复核：两套解释器各 94 测试 OK；T11c＝lm-eval 终图 `param_bad` 4→0；T12＝13 个终图全 `plus1=0`；T13＝EasyEdit `待补 0／FALSE 0／REV 0`。回溯普查抓出的漏网错与处置见 `PROGRESS.md` 的 12-10 18:50 断点行）。遗留两条不影响运行的提示：`test_imports_truth.py` 里 `ModuleSpec | None` 未收窄、`sys` 导入未用（Pyright）。

## T10 `tools/sig_check.py` —— 批产物函数摘要的「签名／常量」对账（2026-12-10 01:1x 追加；fixer＝glm-5.3，排在 T7、T8 之后）

背景：EasyEdit 批 1 四片结构闸（`verify_batches`／`py_symbol_coverage`）与摘要闸（`summary_gate`）全绿，主会话抽验却发现 `kl_loc_loss` 的摘要写「(pre, post, q_mask, labels, correction=1.0)」，真实签名是 `def kl_loc_loss(pre, post, mask=None)`——参数表是凭别的版本的印象写的。用 AST 对账一遍：124 个以参数表开头的 function 摘要里 **55 个参数表含该函数里根本不存在的名字**（44%）。既有闸抓不到：这些名字在仓的别处都存在（`IDENT_NOT_IN_REPO` 不触发），锚点表也齐。已收官的 12 个仓的终图没有这个失败形态（它们的函数摘要不以参数表开头：LlamaFactory／interpret 各 0 个、huggingface_hub 1 个且对），但后续 190 批必须有这道闸。

用法：`/home/lwz/miniforge3/bin/python -W ignore -B tools/sig_check.py --repo <仓根> <part.json> [<part.json> …]`（也接受终图 `knowledge-graph.json`：取其 `nodes`）

- **定位定义**：节点 id `function:<路径>:<全路径>`（方法 `Class.method`、嵌套函数 `outer.inner`、闭包按点号全路径）；用 `ast` 解析源文件，建「全路径 → (形参名列表, 函数体内出现的 Name／Attribute 名集合, lineno, end_lineno)」。装饰器不算进行段。同一个全路径有多个同名定义时取**全部**定义的并集再判（与 `py_symbol_coverage` 的「只建首个」口径一致）；解析失败（非 Python 语法）的文件跳过并计数。
- **检查一（FAIL 级）——参数表**：摘要若以 `(` 开头，取到第一个 `)` 的部分当参数表，抽出标识符（去掉 `True`／`False`／`None`／数字／字符串）；其中**不在该定义的「形参 ∪ 体内名字」里**的，逐个报 `PARAM_NOT_IN_DEF`。嵌套函数／方法的摘要参数表里出现外层作用域的名字且函数体确实用到，算对（体内名字集合已含）。
- **检查二（WARN 级）——常量**：摘要正文里的数字常量（含小数与科学计数，如 `5e-2`、`0.0625`、`2048`）与引号串（单/双/反引号包裹、长度 ≥2 的串）若在该节点行段（AST 的 lineno–end_lineno，class 节点取整个 class 体）的源码文本里找不到原样出现，报 `CONST_NOT_IN_RANGE`。豁免：4 位年份（19xx／20xx）、形如 `x.y.z` 的版本号、arXiv 式 `dddd.ddddd`、带 `%` 的百分数、仓外专名（可由 `--allow <json>` 追加，理由一句）。
- **输出**：每个问题一行 `FAIL|WARN\t<节点 id>\t<标志>\t<不在的名字或常量>\t<真实形参>`；末行 `SIG result=PASS|FAIL files=<f> nodes=<n> checked=<c> param_bad=<a> const_warn=<b> unresolved=<u>`；`param_bad>0` 或 `unresolved>0` ⇒ FAIL 且退出码 1（`unresolved`＝按 id 找不到定义的节点数——它本身说明 id 或路径错了）。
- 约束：只读；仅标准库；因为要解析仓内源码，**本工具只保证 miniforge 3.12 能跑**（3.8 解析不了新语法，调用时一律用 miniforge）；同输入同输出。

**测试**：`tools/tests/test_sig_check.py`——临时目录造一个 .py（含模块级函数、方法、嵌套闭包、装饰器、同名重复定义）与一份批产物夹具：参数表全对 ⇒ PASS；参数表含不存在的名字 ⇒ PARAM_NOT_IN_DEF 且退出码 1；摘要里的 `5e-2` 不在行段 ⇒ CONST_NOT_IN_RANGE（WARN，不致 FAIL）；年份豁免；id 指向不存在的定义 ⇒ unresolved。

**验收（主会话在真实数据上跑）**：对 EasyEdit 批 1 四片跑一遍，应得 `param_bad=55`（主会话 01:1x 用临时脚本实测的数，节点清单见 `_EE-B_progress.txt` 同时刻的回执）；对 LlamaFactory 终图跑一遍应 `checked=0 param_bad=0`。

## 派发记录（续）
- 2026-12-10 01:1x：T10 追加给同一 fixer，排在 T7、T8 之后；批分析工人侧的配套口径写进 `TASKBOOK-D-GATE-ADDENDUM.md` §9。

## T11 两处量具修补（2026-12-10 05:2x 追加；fixer＝glm-5.3；排在 L 档批工人之后，有空槽就派）

**背景**：EasyEdit 批分析实测出两个量具假阳，都会让后续每个批工人多花时间甄别。

### T11a `tools/sig_check.py`——科学计数法被当成标识符
- 现象：摘要参数表里写 `eps=1e-8`，工具把其中的 `e` 当标识符，报 `PARAM_NOT_IN_DEF e`（EasyEdit 批 2 五片唯一一条 FAIL 就是它：`easyeditor/models/eamet/compute_z.py:keep_cs_structure`，def 行 `eps: float = 1e-8`）。
- 修法：抽标识符前先把科学计数法整体抹掉——正则 `(?<![A-Za-z_])[0-9]*\.?[0-9]+[eE][+-]?[0-9]+` 命中的子串替换成空格；再抽 `[A-Za-z_]\w*`。`1.5e-3`、`1E+8`、`.5e-8` 都要认。
- 单测：补 2 条（参数表含 `eps=1e-8` ⇒ 不报；摘要正文里 `tau=0.07, eps=1e-8` 的常量检查仍把 `0.07` 与 `1e-8` 当数字去行段里找）。
- 验收：对 EasyEdit 批 2 五片（`/usr-data/data2/repos/ai-labs/EasyEdit/.understand-anything/intermediate/batch-2-part-{1..5}.json`）重跑，`param_bad` 必须为 0；批 1 四片与 LlamaFactory 终图的末行不变（`param_bad=0`）。

### T11b `~/ai/pipeline-bin/understand/imports_truth.py`——扁平包仓整段假阳
- 现象：EasyEdit 是 `easyeditor/` 与 `steer/` 两个顶层包平铺、仓内脚本靠仓根 `sys.path[0]` 解析的形态，`imports_truth.py` 对它报 `FALSE=275/288`；主会话抽 8 条回源全是相对导入真边（如 `steer/trainer/SFTModelTrainer.py:8` 的 `from .utils.model_utils import get_lr`）。
- 根因（已定位）：第 96 行 `for q in (r + '/' + rel + '.py', r + '/' + rel + '/__init__.py')`——包根 `r` 为空串（模块相对仓根解析）时拼出 `/rel.py`（前导斜杠），永远匹配不上。
- 修法（一行，照抄已在别处验证过的本地副本 `/usr-data/data2/repos/ai-labs/EasyEdit/.understand-anything/intermediate/_EE-B_imports_truth_fixed.py` 第 96–97 行）：先 `base = (r + '/') if r else ''`，再用 `base + rel + '.py'` 与 `base + rel + '/__init__.py'`。
- 纪律：这是 pipeline-bin 里**唯一**允许改的文件，只动这一处；改前 `cp -p` 备份到 `~/ai/pipeline-bin/understand/imports_truth.py.bak-20261210`；改后 `diff` 给主会话看。
- 回归（必须全过）：① EasyEdit 全仓重跑，`FALSE` 应从 275 降到个位数（主会话 02:3x 的口径：批 1–5 落盘态下真边 275 条全部应转 TRUE；若仍有残余 FALSE，逐条列出来不要自己删边）；② 已收官终图不能变差——对 LlamaFactory（`/usr-data/data2/aiplus/model-ops/repos/hiyouga/LlamaFactory`）、huggingface_hub（`/usr-data/data2/repos/agent-repos/huggingface/huggingface_hub`）、interpret（`/usr-data/data2/aiplus/model-ops/repos/interpretml/interpret`）三个仓各跑一次（`python3 -B imports_truth.py --repo <仓根>`），`FALSE/REV/MISSING` 各段计数与改前逐项一致（改前先各跑一遍留底）。

### T11c `tools/sig_check.py`——关键字误报（2026-12-10 06:34 追加，下次派 fixer 时一并做）
- 现象：参数表逐字抄自 def 行时，`lambda` 关键字被当成标识符，报 `PARAM_NOT_IN_DEF lambda`（lm-evaluation-harness 批 2：`lm_eval/models/utils.py:Collator.__init__`，def 行默认值就是 `lambda x: x`）。
- 修法：抽出的标识符先过 `keyword.iskeyword()`，是关键字就不算；同理豁免 `self`／`cls`（嵌套闭包的参数表里写外层 `self` 属正常）。补 2 条单测。验收＝对 lm-evaluation-harness **终图**跑：`/home/lwz/miniforge3/bin/python -W ignore -B tools/sig_check.py --repo /usr-data/data2/aiplus/harness/repos/EleutherAI/lm-evaluation-harness /usr-data/data2/aiplus/harness/repos/EleutherAI/lm-evaluation-harness/.understand-anything/knowledge-graph.json`——**修前末行 `param_bad=4`（2026-12-10 13:1x 实测：`Collator.__init__` 的 `lambda`＋三处 raw-string 前缀 `r`，批产物的片文件已归档清盘，所以用终图当夹具），修后必须 `param_bad=0`**；EasyEdit 批 1／2（`/usr-data/data2/repos/ai-labs/EasyEdit/.understand-anything/intermediate/batch-1-part-*.json`）与 LlamaFactory 终图的末行数字不变。
- **T11c 补充（2026-12-10 07:1x）**：同类误报再加一条——参数表里照抄 def 行的 **raw-string 前缀**（`regex_pattern: str = r"…"` 的 `r`）也会被当成标识符（lm-evaluation-harness 批 6 三处）。修法并入 T11c：抽标识符前先把「引号前缀字母＋引号」即 `[rRbBuUfF]{0,2}["']` 整体抹掉（现有的引号串剥离要先认前缀）。（原「lm-eval 批 6 的 `batch-6.json`」一片已并入上面的终图验收。）

### T12 `tools/linecount_check.py`——文件级节点摘要的「N 行」对账（2026-12-10 12:2x 追加；下次派 fixer 时与 T11c 一并做）

- 背景：批分析工人给文件级节点写「（N 行）」时用 `len(text.split('\n'))` 计数，文件以换行结尾时多算 1。主会话普查 13 个终图：LlamaFactory 30 处、ART 9 处、OpenRLHF／interpret／huggingface_hub 各 1 处、lm-evaluation-harness 21 处（批产物与合并图各一份）——机器闸全绿，没人发现；是给 lm-eval 写文档的工人报「实测 987、你们说 988」才暴露。
- 做法：对每个 file／config／document／service 节点，取摘要前 120 字符里第一个「（N 行」形态的数字，与该文件真实行数（`nl -ba` 末行＝`wc -l`，末行无换行符时 +1；空文件 0）比：相等 OK；`N == 真实+1` 判 **FAIL（+1 型，不可能的行数）**；其余判 WARN（多为类／函数长度或「约 N 行」，人工看）。`--write` 只改 +1 型（先备份 `<graph>.bak-linecount`）。
- 用法：`python3 -B tools/linecount_check.py [--write] <repo> <graph.json> [<graph.json>…]`；末行 `LINECOUNT result=PASS|FAIL files=<f> ok=<a> plus1=<b> warn=<c>`，`plus1>0` ⇒ FAIL、退出码 1。
- 测试：临时目录造三个文件（带尾换行／不带／空）＋图夹具：+1 型 FAIL、相等 PASS、类长度 WARN 不致 FAIL、`--write` 只改 +1 型且备份存在。
- 主会话参考实现（可照抄）：`/usr-data/data2/aiplus/model-ops/_raw/accept-scripts-20261130/mo-linecount-fix.py-20261210`、`mo-linecount-survey.py-20261210`（`/tmp` 下的原件可能已清空，用这两个带日期后缀的备份；只读，别改）。**验收夹具**＝13 个已收官终图，仓根一律取 `/usr-data/data2/aiplus/model-ops/repos/` 下的软链目录（`--repo` 用它即可），图＝该目录下 `.understand-anything/knowledge-graph.json`：`rjha18/vec2vec`（181n）、`samuela/git-re-basin`（291n）、`ziplab/SN-Net`（348n）、`OpenRLHF/OpenRLHF`（395n）、`arcee-ai/mergekit`（517n）、`bitsandbytes-foundation/bitsandbytes`（487n）、`guardrails-ai/guardrails`（859n）、`locuslab/open-unlearning`（558n）、`interpretml/interpret`（1276n）、`huggingface/huggingface_hub`（2226n）、`Trusted-AI/adversarial-robustness-toolbox`（2500n）、`hiyouga/LlamaFactory`（1560n）、`EleutherAI/lm-evaluation-harness`（893n）——现跑应全部 `plus1=0`（12-10 已就地改正过；`warn` 里会有一批「N＝真实−1」的 `wc -l` 口径条目，属已知口径歧义，不算失败）；把其中任一终图复制到临时目录、把一个文件级节点的「N 行」改大 1，应报 FAIL `plus1=1`，`--write` 后恢复且备份 `<graph>.bak-linecount` 存在。**只读这些终图，验收时不要对真实终图跑 `--write`**。
- 入闸：批工人落盘前对本批 part 跑一遍（附录 §10）；merge 后对 assembled-graph.json 再跑一遍。

### T13 `~/ai/pipeline-bin/understand/imports_truth.py`——裸包名被解析到「嵌在包里的」包根（2026-12-10 18:0x 追加；与 T11c／T12 一并派 fixer）

- 现象：`resolve(mod)` 对**全部**包根逐个试 `根/模块路径.py`、`根/模块路径/__init__.py`。EasyEdit 里 vendored 的 `easyeditor/models/melo/peft_egg/src/peft/` 自成一个包根（`src/` 往上没有 `__init__.py`），于是 `easyeditor/models/qlora/qlora_main.py:5`、`easyeditor/models/lora/lora_main.py:3` 的裸 `from peft import …`（pip 安装的外部库）被解析到 vendored 副本——先报 MISSING「待补」，工人照补就成了假边（批 6 五条＋批 10 三条，主会话 12-10 13:2x 已删；现跑「待补 9」全是这一类）。
- 根因：并不是所有包根都在 `sys.path` 上。「嵌在别的包里的包根」（根目录的任一真上级目录有 `__init__.py`，如 `…/melo/peft_egg/src`）只对它自己目录树里的文件生效；对树外的文件，绝对导入只从仓根与非嵌套的包根解析。
- 修法：`resolve(mod, src)`——先算每个包根的性质 `nested(R)`＝R 的某个真上级目录里存在 `__init__.py`；对源文件 `src` 的候选根＝`{仓根（空串）} ∪ {pkg_root(src)[0]} ∪ {R : not nested(R)}`（去重）。`from P import N` 的再导出追源（`provider` 里的 `resolve(st['base'] …)`）传同一个 `src`。不在扫描集里的绝对导入（外部库）→ 零候选 → 不进 MISSING。
- **要保住的既有真边**：`src/` 布局的仓（LlamaFactory：包根是 `src/`，仓根脚本 `cli.py` 的 `from llamafactory.chat import …` 靠「非嵌套包根」解析——`src/` 的上级没有 `__init__.py`，所以仍是候选根）；vendored 树内部的绝对导入（`peft_egg/src/peft/mapping.py` 里的 `from peft.utils import …`，源文件自身包根就是那个嵌套根）；相对导入（只按源文件自身包根）。
- 验收：①EasyEdit 现跑末段 `MISSING … 待补 0`、`FALSE=0 / REV=0`、`TRUE=802`（修前 13:2x 实测 `SKIP=6 TRUE=802 待补 9`；**18:2x 验收实测**：同盘修前是 800 条边 `TRUE=794`——802 是 13:2x 批产物态的旧快照——修后 `TRUE=793 DYN=1 待补 0`，降为 DYN 的那一条是 `easyeditor/trainer/algs/ft.py -> easyeditor/trainer/algs/higher_utils/utils.py`：裸名 `from utils import …` 靠运行时 sys.path 才成立，按 DYN 保留、不删）；②夹具三组（单测各一条）：(a) 仓根下 `a/pkg/__init__.py`＋`a/vendor/src/pkg/__init__.py`（`a/`、`a/vendor/` 带 `__init__.py`），`a/use.py` 写 `from pkg import x` → 零候选、不报 MISSING；(b) `cli.py` 在仓根、包在 `src/pkg/__init__.py`（`src/` 不带 `__init__.py`），`cli.py` 写 `from pkg import x` → TRUE；(c) `a/vendor/src/pkg/m.py` 写 `from . import x` 与 `from pkg.k import y` → 都 TRUE。③手上有批产物的仓（修的时候是哪个仓就用哪个）修前修后末行对照，TRUE 条数不减。
- 纪律：pipeline-bin 里只改这一个文件；改前 `cp -p imports_truth.py imports_truth.py.bak-20261210b`（`.bak-20261210` 是 T11b 之前的版本，别覆盖）；改后 `diff` 给主会话看。
