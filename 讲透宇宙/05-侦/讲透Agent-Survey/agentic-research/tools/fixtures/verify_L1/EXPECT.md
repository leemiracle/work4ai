# 夹具预期（L3B5：verify_L1 两处小补丁）——验收方预注册

> **本文件与同目录的测试卡、假仓、登记文件归验收方（主会话）所有，实现者只读、不得修改。**
> 「预期先写后跑」：实现跑出来与本文件不符＝实现的问题，不许反过来改预期。
> 所有运行都在 `/tmp` 的**拷贝**上做（验证器会在卡旁边写 `.anchors.txt`，别让它落进本目录）。
> 记：`V=/usr-data/data2/aiplus/agentic-books/tools/fixtures/verify_L1`，
> `T=/usr-data/data2/aiplus/agentic-books/tools/verify_L1.py`，`W`＝临时目录（`mktemp -d`）。
> `$V/fakerepo` 是个真目录（`mod.py`、`README.md`、`pkg/mod.py` 各 5 行）。

## F　同名重复登记行：`--force` 要改到「生效的那一行」

登记文件里同一个别名出现多次时，加载是「后者为准」（`merged_roots` 顺序读、后一行覆盖前一行）。现版 `--add-repo --force` 却只改写**第一次**出现的那一行（`alias_line.setdefault`），于是改完生效的仍是末尾那行旧路径。

夹具 `roots-dup.tsv`（md5 `a84db63e0a8b9f355ffd582ddef9ab37`）四行：`# h`、`fakerepo → $V/fakerepo`、`other → $V/nope`（目录不存在）、`fakerepo → $V/fakerepo2-not-exist`（目录不存在）。

| 步 | 命令 | 预期 |
|---|---|---|
| F1 | `cp $V/roots-dup.tsv $W/dup.tsv`；`python3 -B $T --add-repo fakerepo=$V/fakerepo --force --roots-tsv $W/dup.tsv` | 退出码 0；stdout 恰一行 `已改写 fakerepo -> $V/fakerepo（--force；另有 1 行同名旧行已并入）` |
| F2 | `cat -A $W/dup.tsv` | 恰三行：`# h$`、`other<TAB>$V/nope$`、`fakerepo<TAB>$V/fakerepo$`（表头注释与别的别名原样保留） |
| F3 | `python3 -B $T --list-repos --roots-tsv $W/dup.tsv` 里以 `fakerepo` 开头的那行 | `fakerepo<TAB>$V/fakerepo<TAB>目录存在<TAB>code_roots.tsv`；stderr 里没有 `fakerepo` 的任何一行（现版这行是 `…fakerepo2-not-exist<TAB>目录不存在`，stderr 有「行 4：目录不存在，跳过 fakerepo」） |
| F4 | 再跑一遍 F1 的命令 | `已登记 fakerepo -> $V/fakerepo（路径相同，文件未改动）`，`dup.tsv` 的 md5 不变 |
| F5 | 另拷 `dup2.tsv`，不加 `--force` 跑同一条登记 | 退出码 2；stderr `ERROR: 别名 fakerepo 已登记为 $V/fakerepo2-not-exist，要改指 $V/fakerepo 须加 --force（文件未改动）`；`dup2.tsv` md5 仍为 `a84db63e0a8b9f355ffd582ddef9ab37`（现版行为，保持） |
| F6 | `md5sum /usr-data/data2/aiplus/agentic-books/tools/code_roots.tsv` | 仍为 `648e94c13e5bf3ff8e14bdfd91f00b45`（只有注释头，一个仓也没登记） |
| F7 | `python3 -B $T --list-repos --roots-tsv $V/roots-dup.tsv`（原件，不动） | stderr 有 `code_roots.tsv 行 4：目录不存在，跳过 fakerepo -> $V/fakerepo2-not-exist`；列表里 `fakerepo` 那行是 `…fakerepo2-not-exist<TAB>目录不存在<TAB>code_roots.tsv`（现版行为，保持；加载口径不改） |

F4 的 md5「不变」以 F1 之后的值为准。没有重名行的普通文件（`$V/roots.tsv`）上，`--force` 改写仍是现版那一行 `已改写 … -> …（--force）`。

## G　锚前词提示：OK 但锚前那个词不是已登记仓

测试卡 `card2.md`（md5 `5af2833dd4b8bbd21aabd0ee400423b7`，8 条代码锚，第 7–14 行各一条）：

| 卡行 | 写法 | 锚 | 现版结论 | 归属来源 | 预期提示 |
|---|---|---|---|---|---|
| L7 | A1 | `newrepo pkg/mod.py:3` | OK → `fakerepo/pkg/mod.py` | 多仓唯一命中 | 有（锚前词 newrepo） |
| L8 | A2 | `newrepo/pkg/mod.py:3` | SKIP 无仓可归 | — | 无（不是 OK） |
| L9 | A3 | `newrepo mod.py:4` | OK → `fakerepo/pkg/mod.py（短名续引）` | 短名续引 | 有（锚前词 newrepo） |
| L10 | A4 | `newrepo/mod.py:4` | SKIP 无仓可归 | — | 无 |
| L11 | A5 | `newrepo README.md:3` | AMBIG | — | 无 |
| L12 | B1 | `fakerepo mod.py:4` | OK | 显式（仓名词已登记） | 无 |
| L13 | B2 | `fakerepo/pkg/mod.py:3` | OK | 显式（斜杠前缀已登记） | 无 |
| L14 | C1 | `fakerepo pkg mod.py:3` | OK | 按文件名续引（仓名词 fakerepo 已登记，只是中间夹了个目录词） | 无 |

| 步 | 命令 | 预期 |
|---|---|---|
| G1 | `cp $V/card2.md $W/card2.md`；`python3 -B $T $W/card2.md --roots-tsv $V/roots.tsv` | 退出码 0 |
| G2 | G1 的 stdout | 第 1–3 行照旧：`== verify_L1: card2.md families=books,code,wiki`／`TOT=8 OK=5 CONT=0 OOB=0 MISSING=0 AMBIG=1 SKIP=2 RECEIPT=0 UNIQ=7`／`anchors -> $W/card2.md.anchors.txt`；第 4 行：`  ? 锚前词提示 2 处（OK 但锚前词不是已登记仓：疑似未登记仓，见 .anchors.txt 的 # 行）`；其后三行 `  ! …` 与现版逐字相同 |
| G3 | G1 的 `.anchors.txt` | 与现版逐字相同，只多两行：L7 块（`nlines=5; L3| l3` 之后）`         # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自多仓唯一命中（疑似未登记仓，需人工核）`；L9 块 `         # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自短名续引（疑似未登记仓，需人工核）` |
| G4 | 同一文件 | L12、L13、L14 三块里没有 `锚前词` 字样；全文 `锚前词` 恰出现 2 次 |
| G5 | 五张真卡（主文档＋codex／deepseek-harness／pi-mono／qda 四张审计卡的 /tmp 副本；验收方自己跑） | 提示 0 处：stdout 没有那行 `?`，`.anchors.txt` 与现版逐字节一致 |

提示只加不改：各锚的状态、落点、`ranges`、行文上下文一行都不变；汇总行不变。

## 两处共同的底线

- `python3 -B $T --help` 正常；`python3 -W error::SyntaxWarning -B -c "import ast;ast.parse(open('$T').read())"` 零输出；只用标准库。
- `tools/` 下无新文件（除两个 `-TEST.md` 末尾追加的一节）、无 `__pycache__`；`tools/verify_L1-TEST.md` 只在末尾追加一节「## 第 6 轮：…」（现版末节是「第 5 轮：仓根登记」，顺延编号），旧内容一字不改。

## H　锚在反引号里：反引号外面的仓名词也要认（L3B6，2026-11-28 18:5x 追加）

真审计卡的代码锚几乎全写成「仓名词或中文在外，`路径:行` 在反引号里」（四张审计卡按工具的锚正则数：codex 302、deepseek-harness 316、pi-mono 205、qda 470，裸写合计 9 条）。上一轮的 G 节和更早的「裸仓名前缀＝显式归属」都只对裸写成立：两处取「锚前词」用的是锚**匹配起点**之前 64 个字符，锚在反引号里时这段尾巴以开反引号结尾，取词正则（词＋空白结尾）对不上。后果两条：

- 该认的仓名不认——`fakerepo` 隔着反引号的 `mod.py:4` 不算显式归属，落到「短名续引」，报 OK 但落点是另一个同名文件，**没有提示**；
- 该出的提示不出——锚前词是未登记仓时提示 0 处（上一轮 G5 的「真卡提示 0 处」因此是空转，不是验证）。

**规则**：锚的匹配起点前一个字符是反引号时，取锚前词之前先去掉这一个字符。只去这一个字符，别处不动（不加「的」字连接、不加停用词、不改取词正则、不改判定）。契约＝**加一层反引号，不改变每条锚的结论、落点、提示**。

测试卡 `card3.md`（md5 `846be342509031127114ae12b3da87b3`，17 行，10 条代码锚在第 9–17 行，第 17 行两处），与 `card2.md` 第 7–14 行逐行对应：

| 卡行 | 写法 | 锚 | card2 对应行 | 预期结论 | 归属来源 | 预期提示 | 现版（修前） |
|---|---|---|---|---|---|---|---|
| L9 | D1 | newrepo `pkg/mod.py:3` | L7（A1） | OK → `fakerepo/pkg/mod.py`，ranges=[(3, 3)] | 多仓唯一命中 | 有（锚前词 newrepo） | 结论同，无提示 |
| L10 | D2 | `newrepo/pkg/mod.py:3` | L8（A2） | SKIP 无仓可归 | — | 无 | 同 |
| L11 | D3 | newrepo `mod.py:4` | L9（A3） | OK → `fakerepo/pkg/mod.py（短名续引）`，ranges=[(4, 4)] | 短名续引 | 有（锚前词 newrepo） | 结论同，无提示 |
| L12 | D4 | `newrepo/mod.py:4` | L10（A4） | SKIP 无仓可归 | — | 无 | 同 |
| L13 | D5 | newrepo `README.md:3` | L11（A5） | AMBIG | — | 无 | 同 |
| L14 | E1 | fakerepo `mod.py:4` | L12（B1） | OK → `fakerepo/mod.py`，ranges=[(4, 4)] | 显式（锚前词 fakerepo 已登记，隔着反引号） | 无 | **OK 但落点是 `fakerepo/pkg/mod.py（短名续引）`**，无提示 |
| L15 | E2 | `fakerepo/pkg/mod.py:3` | L13（B2） | OK → `fakerepo/pkg/mod.py`，ranges=[(3, 3)] | 显式（斜杠前缀已登记） | 无 | 同 |
| L16 | E3 | fakerepo pkg `mod.py:3` | L14（C1） | OK → `fakerepo/pkg/mod.py（短名续引）`，ranges=[(3, 3)] | 按文件名续引（fakerepo 已登记，只是中间夹了个目录词） | 无 | 同 |
| L17 | E4 | 见newrepo `pkg/mod.py:3`的结论（同一行两处） | 无 | 两处都 OK → `fakerepo/pkg/mod.py`，ranges=[(3, 3)] | 多仓唯一命中 | 两处都有（锚前词 newrepo） | 结论同，无提示 |

| 步 | 命令 | 预期 |
|---|---|---|
| H1 | `cp $V/card3.md $W/card3.md`；`python3 -B $T $W/card3.md --roots-tsv $V/roots.tsv` | 退出码 0 |
| H2 | H1 的 stdout | 第 1–3 行：`== verify_L1: card3.md families=books,code,wiki`／`TOT=10 OK=7 CONT=0 OOB=0 MISSING=0 AMBIG=1 SKIP=2 RECEIPT=0 UNIQ=7`／`anchors -> $W/card3.md.anchors.txt`；第 4 行 `  ? 锚前词提示 4 处（OK 但锚前词不是已登记仓：疑似未登记仓，见 .anchors.txt 的 # 行）`；其后恰三行 `  ! …`（SKIP `newrepo/pkg/mod.py:3`、SKIP `newrepo/mod.py:4`、AMBIG `README.md:3`），与修前这三行逐字相同 |
| H3 | H1 的 `.anchors.txt`，对「修前」（现版工具在同一拷贝上的输出） | **只有三处差别**：①L14 块由 `OK [code] mod.py:4  ->  fakerepo/pkg/mod.py（短名续引）  ranges=[(4, 4)]`＋`nlines=5; L4| l4` 变成 `OK [code] mod.py:4  ->  fakerepo/mod.py  ranges=[(4, 4)]`＋`nlines=5; L4| m4`（块里没有提示行）；②L9、L17 两处共三个块各多一行 `         # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自多仓唯一命中（疑似未登记仓，需人工核）`；③L11 块多一行 `         # 锚前词「newrepo」不是已登记仓/惯用缩写；归属取自短名续引（疑似未登记仓，需人工核）`。其余每个块逐字相同 |
| H4 | 同一文件 | `锚前词` 恰出现 4 次，都是「newrepo」；`（短名续引）` 恰出现 2 次（L11、L16）；L14 块没有 `#` 行 |
| H5 | 汇总行的 `UNIQ` | 修前 6 → 修后 7（`UNIQ` 数的是「家族、落点、行区间」三元组去重；修前 L14 与 L11 落点相同）。`TOT` 与各状态数不变 |
| H6 | `card2.md`（裸写）按 G1–G4 重跑 | 输出不变——F、G 两节全过 |
| H7 | 五张真卡（主文档＋四张审计卡的 /tmp 拷贝） | stdout 与 `.anchors.txt` 与修前逐字节一致（只差第 3 行的路径）。**动手改之前先各跑一遍留底**，改完再跑一遍比对 |

H 的底线：`tools/verify_L1.py` 只动两处各加两行（`anchor_hint` 里与主循环「L1V4 缺口 2」注释下方那句 `tail = txt[max(0, s - 64):s]` 之后：锚前是反引号就去掉这一个字符），其余不改；`--list-repos` 输出不变；F1–F7 照过；`tools/verify_L1-TEST.md` 只在末尾追加一节「## 第 7 轮：…」（现版末节是「第 6 轮」），旧内容一字不改。
