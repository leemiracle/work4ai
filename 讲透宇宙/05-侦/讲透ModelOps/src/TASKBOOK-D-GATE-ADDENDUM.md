# model-ops · D 阶段批分析任务书附录：摘要质量闸（2026-11-29 起，所有批分析／复核工人都适用）

> 起因：结构闸（`verify_batches.py`／`py_symbol_coverage.py`／`imports_truth.py`）全绿的批产物里，主会话逐锚回源发现摘要大面积与源码不符——ART b1 part-2 的 40 个节点里 19 条摘要写错（XGBoost 的底层类型、`get_trees` 的实现、`save` 的写法全是凭别的版本的印象写的），HF 的 b1/b4 也有行号差 2–50、异常类名写错、API 名写反、摘要断尾。**结构闸查不到摘要真假**，所以加这道机械闸。

## 1. 写摘要的硬规矩

1. **先打源码再写**：每个节点的摘要写之前，把它的 `lineRange` 连同真实行号打出来看着写（`summary_gate.py --dump <part.json> <id子串>`，或 `awk 'NR>=a && NR<=b {printf "%d: %s\n", NR, $0}' <file>`）。行锚、函数名、异常类名、属性名、参数名一律照打印出来的抄，不凭印象。
2. **只写这段源码里能证实的事**：别的仓／别的版本怎么实现不算；仓外的专有名词（数据集名、论文名、领域缩写）可以出现，但要在 allow 表里登记理由（见 §3）。
3. **不断尾**：摘要写完整的话，不许在标识符中间截断（反例：`headers=self._bui`）。写不下就少写，不要硬截。
4. **不覆盖别人改过的文件**：重放 builder（`_*_build_*.py`）之前先看目标 JSON 的 mtime 和 `_progress.txt`／台账里有没有别人改过的记录；别人就地改过的分片，只能同样就地改，不能重放覆盖。
5. **不写指路空话**：「字段见源码 L96-102」「方法行号见子节点」「first stmt: …」「通用工具函数」这类只指路不给内容的摘要一律重写。类节点是 dataclass／参数类／配置类的，列出字段名（≤6 个全列，更多则列最重要的 6 个加「等 N 个」）；file 节点说清对外提供什么、被仓内谁用；函数节点说清参数、返回、抛什么。反例与改法见 `TASKBOOK-D-REVERIFY.md` §1 的表。

## 2. 锚点表（每片必交）

每写完一个分片 `<part>.json`，同目录下建锚点表 `.understand-anything/intermediate/_anchors/<part>.json`：

```json
{
  "function:art/estimators/classification/xgboost.py:XGBoostClassifier.predict": [[145, "import xgboost"], [151, "xgboost.DMatrix"], [156, "predict_proba"]],
  "class:art/estimators/classification/xgboost.py:XGBoostClassifier": [[49, "class XGBoostClassifier"]],
  "file:art/estimators/classification/xgboost.py": [[54, "estimator_params"]]
}
```

- 每个带 summary 的 file／class／function 节点都要有；class／function 节点至少 2 条，file 节点至少 1 条。
- **例外——0 字节文件（闸 v1.1.1 起）**：源文件在盘上存在且字节数为 0 的文件级节点**不建锚点条目**（空文件没有行，不可能有合法行号；闸对它们免检）。这类节点的摘要仍须非空（`verify_batches.py` N2 要求），写清「空文件（0 字节）＋它在包里是什么（包标记／类型标记如 `py.typed`）＋同目录的实现与使用方」，**摘要里不要引行号**（空文件里任何行号都会被判越界）。规模：ART 33 个（22 个在 batch 22）、HF 4 个（b16）、LlamaFactory 31 个。
- 每条 `[行号, "该行必须出现的字面子串"]`，区分大小写，行号必须落在该节点的 `lineRange` 内（file 节点任意行）。
- 锚点就是「你确实看过这几行」的凭证：挑你摘要里引用到的那些行（抛异常的那行、关键调用的那行），不要随便凑。

## 3. 机械闸（每片落盘前必跑，必须 PASS）

```bash
python3 /usr-data/data1/aiplus/model-ops/tools/summary_gate.py \
  --repo <仓根> --vocab . \
  --anchors <仓根>/.understand-anything/intermediate/_anchors \
  --allow <仓根>/.understand-anything/intermediate/_GATE_ALLOW.json \
  <仓根>/.understand-anything/intermediate/<part>.json
```

最后一行固定 `GATE result=PASS|FAIL FAIL=<n> WARN=<n> nodes=<n> flagged=<n>`，FAIL>0 时退出码 1。

| flag | 级别 | 含义 | 处置 |
|---|---|---|---|
| `IDENT_NOT_IN_REPO` | FAIL | 摘要里的代码样式标识符在整个仓的源码里都不存在 | 回源核实：写错了就改；确属仓外专名 → 登记 allow 表 |
| `LREF_MISS`／`LREF_OOB` | FAIL | 行锚旁边点名的标识符不在那一行 ±6 行内／行号超出文件 | 重新 `grep -n` 定位后改行号或改标识符 |
| `RANGE_OOB`／`RANGE_INV` | FAIL | 区间锚越界／颠倒 | 同上 |
| `ANCHOR_MISSING`／`ANCHOR_BAD` | FAIL | 节点没有锚点／锚点行里没有那个子串 | 补锚点；锚点错了说明你看的行不对，顺手复核摘要 |
| `IDENT_NOT_IN_FILE` | WARN | 标识符在仓里有、但不在本节点文件里 | 确认确实是跨文件引用（写清 `xxx.py Lnn`）；不是就改 |
| `ACRONYM_NOT_IN_REPO` | WARN | 全大写缩写（无下划线）不在仓词汇表 | 多是领域缩写（`CTC`／`EOT`），也可能是把仓里没有的东西写成了仓内事实（`TPU`／`TF2`）——回源：是前者登记 allow，是后者改摘要 |
| `NO_RANGE_EVIDENCE` | WARN | 摘要里的代码样式标识符全不在本节点行区间内 | 通常说明摘要在讲别的东西，按区间重写 |
| `NO_LINE_ANCHOR` | WARN | class／function 节点的摘要一个行锚都没有 | 补一个准确的行锚（`def`／`class` 行或关键行），让人能回源 |
| `PREFIX_SHORTHAND`／`SUFFIX_SHORTHAND` | WARN | 前缀缩写（`_prepare_` 指 `_prepare_route` 一族）／后缀缩写（`_gradient` 指 `_apply_preprocessing_gradient`） | 能写全名就写全名（`_prepare_*` 这类通配写法可保留，日志里记一句） |
| `LREF_NEAR` | WARN | 行锚偏 3–6 行 | 多半是行号记错，改成准确行 |
| `XFILE` | WARN | 行锚左侧点名的 .py 在仓里找不到 | 路径写错就改；确是仓外文件就写明「仓外」 |

**allow 表**（`_GATE_ALLOW.json`，`{"<token>": "<理由>"}`）只登记仓外专名，一条一个理由；不许把「我写错的 API 名」登记进去蒙混，也不许登记「仓里根本没有、却被摘要说成仓内实现」的词（ART 实例：`TPU`／`TF2`／`LGBMClassifier`／`XGBRegressor`——那类一律改摘要）——主会话会逐条抽验 allow 表。该文件整仓共用：写入前重读、合并后写临时文件再改名。

**机械闸的盲区要心里有数**：它抓得住「名字不在仓里」「行锚对不上」，抓不住「用常见词把行为写错」（例如把 `predict_proba` 写成 `predict`、把「无条件抛 NotImplementedError」写成「仅某类型才抛」）。所以第 1 条规矩（看着源码写）才是根本，闸只是兜底。

## 4. 回执里必须有的内容

每片的：节点数／边数（盘上现算）、结构闸三件套结果、**机械闸最后一行原样**、锚点表路径、allow 表新增条目及理由、`--dump` 看过但没改的节点数（估算即可）、§5 的 calls 边处理结果。

## 5. calls 边自检（每批落盘前必跑；2026-11-29 11:5x 增补）

> 起因：huggingface_hub 入图前体检，`calls_check.py` 报 63 条未证实的 calls 边，逐条回源后 7 条是假边——被调的名字确实在源文件里出现过，但调用它的是**同仓里别的函数**，不是边上的源节点（例如 `sweep_shared_blob → unreferenced_shared_blobs`，实际调用方是 `cli/cache.py:prune` L737；`check_inference_types → DeprecatedRemover`，实际调用方是 `_clean_deprecated_fields` L283）。已收官的 9 个仓的终图里也有 12 条同类假边（集中在 interpret／bitsandbytes）。结构闸与摘要闸都查不到边，所以加这一步。

```bash
cd <仓根> && /home/lwz/miniforge3/bin/python -W ignore -B \
  ~/ai/pipeline-bin/understand/calls_check.py --repo <仓根> <批号>
```

- 末行 `ALL {...}` 是各判定档的计数；**以 4 个空格缩进的行是未证实的边** `(源节点, 目标节点)`（不带 `function:`／`class:` 前缀）。三段的 `(…, …, 'NO-SYM')` 是目标是文件级节点的边，不用管。
- 未证实的边**逐条回源**（把源节点的行段打出来，再 `grep -n` 被调名字看它到底在哪一行被调）：
  - 被调名字不在源节点行段里、实际调用方是别的函数 → **假边，删**；真实调用方有节点而这条边缺着 → 补上（同一条回执里写明）。
  - 属于下面几种的 → **真边，保留**，回执里写一句理由：装饰器（`@name` 贴在 `def` 上一行，节点行段从 `def` 行起算，所以名字不在行段里）；实例化（`cls(...)`／`类名(...)` → `__init__`）；别名导入（`from x import get_mask as sign_consensus_mask`，行段里出现的是别名）；子类名调父类方法（`子类.parse_obj_as_list(...)`，边指向父类里的定义）；**实例方法调用**（`self.api.create_commit(...)`、`api.upload_folder(...)`——`api` 是本函数里 `api = HfApi()` 建的实例，或是 `__init__` 里存进 `self.api` 的实例 → `HfApi.<方法>`；`HfApi().model_info(...)` 这种实例化后直接调用的同理）。
  - **量具的「未证实」不等于「存疑」**（2026-11-29 15:4x 钉版）：huggingface_hub 批 4 的 48 条未证实边逐条回源全是真边（42 条子类名调父类方法＋5 条实例方法＋1 条实例化后调用，表在 `NOTES-D-hf-calls-b4.md`），批 16 的 2 条也是真边。别因为「未证实」就删；拿不准的边**留着并写进回执**，由主会话定。写判读小脚本时正则别用「名字前面不能是点」（`(?<![\w.])name\s*\(`）——子类名调父类方法恰恰是带点的形态，会被全报成 0 命中；用 `(?<!\w)name\s*\(`，并且先在一条已知真边上试跑再读结论。
- 回执加一行：`calls_check`：批 N `ALL` 原样 + 本批未证实 n 条 → 删 x／补 y／留 z（理由）。同文件里被调名字**只出现在 import 行**的，也是假边（导入了没在本函数里用）。

## 6. 结构闸之外的只读体检（主会话验收时跑，工人不必）

`$PB` 里 2026-11-24 新通用化的几件只读工具（都用 miniforge：`/home/lwz/miniforge3/bin/python -W ignore -B $PB/<工具> --repo <仓根>`）：`linerange_check.py`（节点行段 vs AST）、`overload_stub_check.py`（建到 `@overload` 桩上的节点）、`file_prefix_audit.py`（文件级节点前缀离群／重复／漏建）、`symbol_gap_pool.py`（该建未建的符号）。`calls_check.py` 见 §5。HF 首跑结果：行段 1999 个全对、桩 0、前缀离群 0、该建未建 0。

**参数形式两套，别混（2026-11-29 12:1x 钉版）**：上面这五件加 `imports_truth.py`／`calls_check.py` 用 `--repo <仓根>`；**结构闸两件是位置参数**——`python3 $PB/verify_batches.py <仓根> --batches N --allow-wip`、`/home/lwz/miniforge3/bin/python -W ignore -B $PB/py_symbol_coverage.py <仓根> --batch N`。给这两件带 `--repo` 不会报「未知参数」，而是**退出码 2、只打印用法**（输出里没有 `TOTAL` 行）——判读前先看退出码、再找 `TOTAL` 行（verify：`TOTAL 批 N | nodes … edges … | FAIL 0 WARN …`；coverage：`TOTAL 应建 N / 缺 0`，退出码 1＝缺 0 但有命名／行段偏差，偏差明细在 `TOTAL` 行下一行）。

## 7. 同全路径的同名定义（2026-11-29 12:5x 增补，批产工人都适用）

> 起因：收官后主会话用 AST 复核九个终图，发现覆盖闸有个盲区——`py_symbol_coverage.py` 按 id 找节点，**同一条全路径下有多个同名定义时，只要有一个节点就算「已建」**。bitsandbytes 的 7 个后端文件里 66 个 `def _` 注册实现只有 7 个节点；interpret `_clean_x.py` 的 `unify_columns_schematized` 里 50 个同名闭包 `internal` 只建了首个（49 个未建，42 个 ≥10 行共 2038 行）。ART b1 的工人做法是对的，照此执行：`BrendelBethgeAttack.__init__.logits_difference` 建了首个 [2037,2058]，摘要写明「同名闭包另有 torch 版 L2090-2118，由 `__init__` 的 isinstance 分支二选一」。

- **落盘前扫一遍**：同文件里**全路径相同**（嵌套闭包按点号全路径、类内同名方法、模块顶层 `def _` 这类注册函数、重复定义）且 ≥10 行的定义有 2 个及以上时，只建一个节点（行段取首个 ≥10 行的；带 `@overload` 桩的取真实现），**摘要末尾用一句话写明「同名共 N 个」与其余各自行段**。`@overload` 桩不建节点、不用写。
- **回执单列一行「同名定义组」**：`文件:全路径 ×N（各自行段）→ 建 L..`。主会话据此入册覆盖缺口，不另派复核。
- **已知实例（主会话 2026-11-29 预扫，供核对）**：EasyEdit `edit.py` 顶层 `test_MEMIT_GPTJ` ×2（L906-961／L1021-1076，各 56 行）、`test_KE` ×2（L17-30／L407-429），`easyeditor/trainer/blip2_models/common/utils.py` 顶层 `makedir` ×2（L68-79／L390-401）——顶层重名按 Python 语义后者覆盖前者，摘要里点一句；ART 另有两处在 `tests/utils.py:get_image_classifier_pt` 的条件定义 `Model` 类（`tests/` 不在你的批次里就不涉及）；huggingface_hub、LlamaFactory 预扫为 0。

## 8. file／class 节点摘要里的「未建」清单要对账（2026-11-30 01:3x 增补，批产／复核工人都适用）

> 起因：HF-RV-9 复核 b4 part-3 时，`inference/_common.py` 文件节点的摘要末尾列了 9 个「未建的小符号」，其中 8 个在同一片里各有 `function:` 节点（行段都对）；复核工人逐节点核了每个节点，却没回头核文件节点里的这份清单。主会话把全仓 35 个批文件的 12 处「未建」段逐段读了一遍，只此 1 处不一致。

- 写「未建的小符号」清单前，按路径筛出该文件在本仓批产物里（**所有分片**）已建的全部 `class:`／`function:` 节点，取 id 冒号后最后一段（类方法取最后一段方法名、嵌套函数取最后一段）做名字集合；清单里的名字不得出现在这个集合里。一段命令（在 `<仓根>/.understand-anything/intermediate/` 下跑，已实测）：

  `python3 -c "import json,glob; p='<文件相对路径>'; print(sorted({n['id'].split(':')[-1].split('.')[-1] for f in glob.glob('batch-*.json') for n in json.load(open(f,encoding='utf-8'))['nodes'] if n['id'].split(':')[:2]==['function',p] or n['id'].split(':')[:2]==['class',p]}))"`

- 摘要里的「未建」只写**真没建节点**的符号，并写清为什么没建（可选符号、不足门槛、`@overload` 桩等）；拿不准就不写「未建」二字。
- 主会话验收时对每个带「未建」段的 file／class 节点做同一步对账。

## 9. 函数摘要的参数表必须来自 `def` 行（2026-12-10 01:1x 增补，批产工人都适用）

> 起因：EasyEdit 批 1 四片，结构闸与摘要闸全绿，主会话抽验发现 `kl_loc_loss` 的摘要写「(pre, post, q_mask, labels, correction=1.0)」，真实签名是 `def kl_loc_loss(pre, post, mask=None)`。用 AST 对账：124 个以参数表开头的 function 摘要里 55 个（44%）参数表含该函数里不存在的名字——这些名字在仓的别处都存在，所以 `IDENT_NOT_IN_REPO` 不触发；锚点表也齐。**参数表写错的节点，正文多半也是凭印象写的**（同一个函数的别的版本），要整条重写而不是只改参数表。

- 摘要以「(参数表)：」开头时，参数表**逐字抄 `def` 行**（含默认值），不写没把握的参数；拿不准就不写参数表，改用「做什么、返回什么、抛什么」的散文。
- 落盘前跑 `tools/sig_check.py`（`/home/lwz/miniforge3/bin/python -W ignore -B /usr-data/data1/aiplus/model-ops/tools/sig_check.py --repo <仓根> <part.json>…`）：`param_bad` 必须为 0；`const_warn` 逐条回源（摘要里的数字、引号串要在该节点行段里原样出现）。
- 工具还没落盘之前的等价做法：对每个以 `(` 开头的摘要，把 `def` 行整行打出来对读。
- 回执加一行：`sig_check` 末行原样。
- **「参数表：`name(…)`。」前缀同样受管（2026-12-12 增补，T14）**：`sig_check` 只解析以 `(` 开头的摘要，看不见「参数表：…」这种前缀——huggingface/trl 批 6 的 `RewardTrainer.__init__`／`evaluate` 就这样带着被简化的注解过了闸。每片再跑 `/home/lwz/miniforge3/bin/python -W ignore -B /usr-data/data1/aiplus/model-ops/tools/param_prefix_check.py <仓根> <part.json>…`，要 `PARAM-PREFIX result=PASS`（AST 对读参数表；数值字面量已归一）。参数表**逐字抄 `def` 行**：不许缩写（把多个 constexpr 形参写成斜杠并列、把八个 stride 形参写成「八个 stride」）、不许简化注解（`DataCollator | None` 写成 `None`、`Callable[[A], B]` 写成 `Callable`）、不许丢 `dict[str, Dataset]` 的类型参数。类节点的「参数表：`Class.__init__(…)`」同样对读。
- **分句里的文内行锚必须现取（2026-12-12 增补）**：`summary_gate` 只查锚界内与紧邻标识符，「（L639）」指到别的语句它抓不到——trl 批 6 的 `SDPOConfig.__post_init__` 七个分句里三个行锚分别指到另一处抛错与错误消息行。写每个文内 `L` 锚前 `nl -ba <文件> | sed -n '<a>,<b>p'` 把那几行打出来确认就是分句所说的语句；锚区间取完整语句（含 `raise ValueError(` 到它的右括号）。

## 10. 文件级节点的「N 行」怎么数（2026-12-10 12:2x 增补，批产工人都适用）

> 起因：工人用 `len(text.split('\n'))` 数行数，文件以换行结尾时多算 1。13 个终图里 63 处「（N 行）」多计 1（LlamaFactory 30、ART 9、lm-eval 21…），结构闸与摘要闸全绿。

- 行数口径＝**`nl -ba <文件> | tail -1` 的行号**（＝`wc -l`；文件末行没有换行符时比 `wc -l` 大 1；空文件写 0 字节不写行数）。「单函数 N 行」「N 行薄壳」这类说的是**文件**长度时同口径；说类或函数的长度就写清是哪个类／函数（如「`TemplateAPI` 类体 776 行〔L105-880〕，文件共 880 行」），别让它落在文件级节点摘要开头的「（N 行）」位置上。
- 落盘前跑 `python3 -B /usr-data/data1/aiplus/model-ops/tools/linecount_check.py <仓根> <part.json>…`（**位置参数**，与 `param_prefix_check.py` 同形、不接受 `--repo`；2026-12-13 PEFT-D 批 1 回报后勘误，此前写成 `--repo` 是错的）（工具落盘前用等价办法：对每个文件级节点摘要里的第一个「N 行」与 `wc -l` 对一遍），`plus1` 必须为 0。
- 精讲／ONBOARDING 里写「某文件 N 行」同样现取；照抄节点摘要里的数字前先核——lm-eval 的文档工人就撞到过节点摘要写 988、实测 987。
