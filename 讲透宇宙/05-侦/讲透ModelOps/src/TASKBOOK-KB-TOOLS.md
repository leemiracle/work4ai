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
