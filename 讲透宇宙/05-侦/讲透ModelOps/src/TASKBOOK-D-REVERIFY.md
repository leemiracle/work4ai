# model-ops · D 阶段批产物复核工人任务书（RV，2026-11-29 起）

> **一句话**：已经落盘的 understand 批产物，摘要里有相当比例是工人凭印象写的、和源码对不上（结构闸查不出来）。你来做独立复核：**逐节点对着带行号的源码把摘要核一遍——错的就地改对，对的补锚点凭证**，最后过机械闸和结构闸。
> 必读附录：`/usr-data/data2/aiplus/model-ops/TASKBOOK-D-GATE-ADDENDUM.md`（写摘要的四条硬规矩、锚点表格式、机械闸 flag 表）。

## 0. 派发时主会话给的输入

| 变量 | 含义 |
|---|---|
| `REPO` | 仓根（绝对路径；软链仓给 realpath） |
| `VOCAB` | 词汇口径，统一填 `.`（整仓文本源都算词汇：.py/.md/.toml/…；子目录口径只收 .py，会把注释、文档里才有的词误报成 FAIL） |
| `PARTS` | 要复核的分片清单（`batch-N.json` 或 `batch-N-part-K.json`） |
| `PB` | `~/ai/pipeline-bin/understand`（**只读，禁改**） |
| `G` | `/usr-data/data2/aiplus/model-ops/tools/summary_gate.py` |
| `I` | `$REPO/.understand-anything/intermediate` |
| 审计笔记 | 主会话已经逐行回源核过的结论（如有），在你的分片里出现就照改，但**仍要自己 `--dump` 一遍** |

## 1. 每片的流程

### 步骤 0 · 开工

```bash
date '+%F %T'
mkdir -p $I/_RV_snap $I/_anchors
[ -f $I/_RV_snap/snap-<part>.json ] || cp $I/<part>.json $I/_RV_snap/snap-<part>.json    # 改前快照，只建一次
python3 - <<'PYEOF'
import json
d = json.load(open("<I>/<part>.json"))
ns = d["nodes"]; es = d.get("edges", [])
print("nodes", len(ns), "edges", len(es), "with_summary", sum(1 for n in ns if n.get("summary")))
PYEOF
```

记下改前的节点数／边数——**复核不得改变这两个数**。

### 步骤 1 · 逐节点对源码（主体工作）

按文件分组做：一个文件的源码只打一遍，把该文件的所有节点（file / class / function）一起核。

```bash
python3 $G --repo $REPO --vocab $VOCAB --dump $I/<part>.json <id子串>
```

（`<id子串>` 可以给文件名，如 `classification/xgboost.py`，把该文件的节点一起打出来。）它打印每个节点的 id、现在的摘要、带真实行号的源码区间。**看着源码**逐句核对摘要里的每个事实：

> 开工后先对整片跑一次闸当线索（不带 `--anchors`，免得 `ANCHOR_MISSING` 刷屏）：被 flag 的节点优先看。但闸的召回有限——没被 flag 的节点照样有一半左右是错的，**每个节点都要过**。

- 点名的函数／类／参数／属性／异常名，是否真在这段源码里、拼写是否一致；
- 行锚（`L55`、`L61-63`）是否指对了行；
- 行为描述是否与源码一致（哪个分支抛什么、返回什么、调了谁、条件是什么）；
- 有没有断尾（在标识符中间截断）、有没有讲别的版本／别的仓的实现。

判定三分，记进变更日志：

| 判定 | 含义 | 动作 |
|---|---|---|
| `OK` | 摘要每句都能在这段源码里找到依据 | 不改 |
| `FIX` | 有事实错误、行锚错、断尾、或含糊到无法证实（「递归处理各分支」） | 就地改写 |
| `UNSURE` | 源码里看不出来的事（运行时才定的值、依赖外部服务的值） | 摘要里删掉或改写成「源码未体现」，日志里留一行 |

改写标准：**只写这段源码里能证实的事**。类／函数节点至少让人知道：它做什么、关键调用、抛什么／返回什么；行锚只在有助于定位时给，且必须对。名字照打印出来的抄。写得短没关系，写错不行。

**指路空话也算 `FIX`**（主会话在 HF b5 抽样：事实没错的节点，摘要大多是模板话）。反例与改法：

| 空话（反例） | 改法 |
|---|---|
| 「请求输入类型 dataclass（无 docstring，字段见源码 L96-102；继承 BaseInferenceType）」 | 写出字段：「流式请求选项（继承 BaseInferenceType）：`include_usage: bool \| None`——置位后在 `data: [DONE]` 前多流一个带 `usage` 的块（L98-101）」 |
| 「…适配器：继承 X，覆写 _prepare_payload_as_dict（L85-95，方法行号见子节点）」 | 写出覆写后的行为：「继承 X，`_prepare_payload_as_dict`（L89-95）把 `inputs`／`parameters` 组成 `{'prompt': …, **filter_none(parameters)}`」 |
| 「override base 响应解析出口(L27, first stmt: …)」 | 用中文说清返回什么、循环到什么条件为止，首语句只是依据不是摘要 |
| 「通用工具函数」「处理相关逻辑」 | 写出输入→输出 |

要求：类节点是 dataclass／参数类／配置类的，列出字段名（≤6 个全列，更多则列最重要的 6 个再加「等 N 个」）；file 节点说清这个文件对外提供什么、被谁用（仓内能证实的）；函数节点说清参数、返回、抛什么。私有的小属性／两行的 getter 可以短，但必须是具体的。

### 步骤 1b · 行锚与数字逐条过目（必做；2026-11-29 验收补条）

主会话验收 ART batch-11（复核片）时抽看 12 个节点，4 个仍有小错，全是下面两类——闸查不到：

1. **纯行锚**：行号前紧挨着的是中文而不是标识符（如「…经 _get_layers 推断（L131）」）。闸的 LREF 检查只看紧挨行号的标识符，这类它不查——实际那一行在 L134。
2. **数字**：「六参」「十四参」是凭印象数的，顺着继承链数是十参、十五个。

所以每片摘要改完之后、跑闸之前，把摘要里引用到的**每一行**打出来过一遍目：

```bash
python3 - <<'PYEOF'
import json, re
R = "<REPO 根>"; P = "<I>/<part>.json"
d = json.load(open(P, encoding="utf-8"))
for n in d["nodes"]:
    f = n.get("filePath"); s = n.get("summary") or ""
    if not f: continue
    try: L = open(f"{R}/{f}", encoding="utf-8", errors="replace").read().split("\n")
    except OSError: continue
    for m in re.finditer(r"L(\d+)(?:-(\d+))?", s):
        a = int(m.group(1)); b = int(m.group(2)) if m.group(2) else a
        ctx = s[max(0, m.start() - 34):m.end()]
        first = L[a - 1].strip()[:90] if a <= len(L) else "OOB"
        last = L[b - 1].strip()[:60] if b != a and b <= len(L) else ""
        print(f"{n['id'].split(':')[-1][:38]} | {ctx} | L{a}: {first}" + (f"  …  L{b}: {last}" if last else ""))
PYEOF
```

逐行问：这一行（或区间的首尾行）是不是摘要所说的那件事？不是就改行号或改说法。区间里并列点名多个东西的（「A/B/C/D 全部（L132-145）」），确认每一项都落在区间内，不在的单列出来写自己的行号。

**数字规矩**：摘要里的「N 参／N 个方法／N 处／N 行」必须是用命令数出来的（`grep -c`、`awk`、python `len`），数不出来就不写数字。继承来的参数列表要顺着继承链数到底（例：`KerasClassifier.estimator_params`＝`KerasEstimator.estimator_params`＋`ClassifierMixin.estimator_params`＋三项，其中 `KerasEstimator` 又是 `BaseEstimator` 五项＋`NeuralNetworkMixin` 一项，合计十参）。

**编造的接口**（11-29 第二轮补条）：说某个类「有 A 与 B 两个抽象方法」之前，`grep -n 'def '` 这个类区间数一遍——ART `GeneratorMixin` 被写成「encoding_length 与 predict 双接口」，实际只有 `encoding_length` 一个。同类还有「区间终点写短了」（函数到 L128 写成 L86-118）：区间锚的终点要对到 `return` 那一行。

**别写「待补」二字**：`verify_batches.py` 的 N2 把「待补」当占位标记判 FAIL。要表达「源码注释说以后再加」就照抄注释原文或换个说法。

### 步骤 2 · 就地改（只动 summary）

写一个小补丁脚本 `$I/_RV-<part>_patch.py`，形如：

```python
import json
FIX = {"<node id>": "<新摘要>", ...}
p = "<I>/<part>.json"
d = json.load(open(p, encoding="utf-8"))
before = [(n["id"], n.get("lineRange")) for n in d["nodes"]]
hit = 0
for n in d["nodes"]:
    if n["id"] in FIX:
        n["summary"] = FIX.pop(n["id"]); hit += 1
assert not FIX, FIX.keys()
assert before == [(n["id"], n.get("lineRange")) for n in d["nodes"]]
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("patched", hit)
```

- 写回前先看原文件的缩进与 `ensure_ascii` 风格，保持一致（现有分片是 `indent=1`、中文不转义）。
- **禁止**重放任何 builder（`_*_build_*.py`）、禁止改 `id` / `type` / `name` / `tags` / `filePath` / `edges`。
- `lineRange` 确实错了的（`def`／`class` 行号与区间对不上）不要自己改，记进变更日志的「lineRange 存疑」表，主会话裁。

### 步骤 3 · 锚点表 `$I/_anchors/<part>.json`

每个带 summary 的节点都要有（class／function ≥2 条，file ≥1 条），格式见附录 §2：

```json
{"<node id>": [[行号, "该行必须出现的字面子串"], ...]}
```

行号必须落在该节点 `lineRange` 内（file 节点任意行）。挑你摘要里引用到的那些行（抛异常那行、关键调用那行）。

**0 字节文件的节点不建条目**（闸 v1.1.1 起对「文件存在且 0 字节」的文件级节点免检）：它们的摘要仍须非空且不含行号——写成「空文件（0 字节）：某某包的 `__init__.py` 包标记…同目录的实现…被谁用」。若发现某片的空文件节点摘要被清空（上一轮复核为过闸留下的），照这个样子补回来。

### 步骤 4 · allow 表 `$I/_GATE_ALLOW.json`

`{"<token>": "<理由>"}`，只登记**仓外专名**（数据集名、论文名、领域缩写、外部服务的参数名）。该文件是整仓共用的：写入前重新读一遍、合并后写临时文件再改名（原子写），别覆盖已有条目。**不许把「我写错的 API 名」登记进去**；摘要把某个仓里不存在的东西说成仓内事实（例如 ART 摘要写「支持 TPU」「TF2 分支」，而仓里根本没有）＝改摘要，不是 allow。

### 步骤 5 · 机械闸（每片必跑，FAIL 必须 0）

```bash
python3 $G --repo $REPO --vocab $VOCAB \
  --anchors $I/_anchors --allow $I/_GATE_ALLOW.json $I/<part>.json
```

- `FAIL>0`：回到步骤 1 修到 0。
- 每条 `WARN`（`IDENT_NOT_IN_FILE` / `NO_RANGE_EVIDENCE` / `LREF_NEAR` / `ACRONYM_NOT_IN_REPO` / `NO_LINE_ANCHOR` / `XFILE` / `PREFIX_SHORTHAND` / `SUFFIX_SHORTHAND`）都要处置并在变更日志里写明：改了／确属跨文件引用（摘要里写清 `xxx.py Lnn`）／登记 allow 及理由／通配缩写保留。
- 闸工具可能正被补丁（主会话安排的另一名工人在改）：报 `SyntaxError` / `ImportError` 时等 30 秒重跑，别自己改工具。

### 步骤 6 · 结构闸（整批复核完后跑一次，结果须与复核前一致）

```bash
python3 $PB/verify_batches.py $REPO --batches <N> --allow-wip
/home/lwz/miniforge3/bin/python -W ignore $PB/py_symbol_coverage.py $REPO --batch <N>
(cd $REPO && python3 -B $PB/imports_truth.py --repo $REPO 2>&1 | grep -E 'FALSE=|MISSING|^===== |batch-')
```

派发说明里会写该仓的已知例外（例如 E3 pending 的 WARN、平铺仓根包要用仓内本地补丁副本）。任何新增的 FAIL／缺／FALSE 都说明你改坏了什么，修回去。

### 步骤 7 · 变更日志 `$I/_RV-<part>.md`

```markdown
# RV · <part>
起止：<date 现取> → <date 现取>    带 summary 节点：N    OK：a    FIX：b    UNSURE：c    --dump 看过：N
## FIX
| 节点 id | 原摘要（截 60 字） | 新摘要 | 依据行 |
## UNSURE
## lineRange 存疑
## WARN 处置
## allow 新增
## 闸
GATE result=…（原样）
verify：…  coverage：…  imports：…
```

## 2. 纪律

1. **每处理完一个文件（或每 20 个节点）就落盘一次**（跑补丁 + 增量写锚点表），别攒到最后——被限流杀掉也不丢；每片完成往 `$I/_RV_progress.txt` 追加一行（时间用 `date` 现取、片名、OK/FIX/UNSURE、GATE 末行）。
2. 遇到 API 报错（限流 / 过载）直接停手，不要连发重试。
3. 不克隆仓、不联网、不 `pkill -f` / `pgrep -f`、不改 `$PB` 下任何脚本、不碰清单外的分片、不动别人的 builder 与进度文件。
4. 时间一律 `date '+%F %T'` 现取，计数一律盘上现算，不凭记忆报。

## 3. 最终回执

每片：节点数／边数（盘上现算）、`GATE result=…` 原样、变更日志路径、OK/FIX/UNSURE 三数；最典型的 3 类错误各举一例；结构闸三件套结果；`date` 现取的收工时间。
