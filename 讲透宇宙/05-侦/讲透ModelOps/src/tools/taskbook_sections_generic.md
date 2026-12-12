## 3. 特例与契约（`{SPECIAL}`）

### 3.1 节点 id 与前缀
- 符号：`class:<path>:<ClassName>`、`function:<path>:<name>`、方法 `function:<path>:<Class>.<method>`、嵌套函数 `function:<path>:<外层.内层>`（函数 id＝`function:<路径>:<全路径>`，以 `--expect` 打印的名为准）；文件级 `file:<path>`（源码／脚本／无扩展名文件）、`document:<path>`（`.md`）、`config:<path>`（配置类文件：yaml／json／toml／txt 等）、`service:<path>`（以服务／常驻进程形态存在的入口文件，按 file-analyzer 规范判定）。id 里的路径一律是 `batches.json` 的相对路径，**不要猜路径，从这里取**。
- `file` 节点没有 `lineRange`；`config` / `document` 节点的 `lineRange` 是 `[1, sizeLines]`。
- 同名符号（同名类、同名函数）靠路径区分，id 必须带全路径；摘要里点明是哪一个。

### 3.2 imports（importMap 为底稿，1:1 对账）
- **做法**：① 以 `import-map.json` 中源在本批的条目为底稿；② 用 miniforge 对本批每个 .py 做 `ast` 重扫（`ast.walk`，含函数体内的 `Import` / `ImportFrom`），按下列规则解析目标；③ 两边逐条对比：importMap 有、你没有的 → 回源看是扫描器假阳性（自环、注释里的、字符串里的）还是你漏了；你有、importMap 没有的 → 必建（延迟导入 / 动态导入是扫描器的固定盲区）。回执写两边的差异计数。**importMap 只是底稿非真值**。
- **解析规则**：相对导入按包根锚定（`pkg/a/b.py` 里的 `..models.rome` → `pkg/models/rome/__init__.py`；`from . import x` / `from .mod import y` 按所在目录解析）；`from pkg import name`：`name` 是子模块文件（磁盘上有 `pkg/name.py` 或 `pkg/name/__init__.py`）→ 指向该文件，否则指向 `pkg/__init__.py`（re-export 语义）；`import a.b.c` → `a/b/c.py` 或 `a/b/c/__init__.py`；`from x import *` → `x/__init__.py`（或 `x.py`）。**深层 re-export 不追**——imports 边表达「这条语句加载了哪个模块」，落 `__init__` 即正确；真正的定义关系写进 summary。
- **两型已知假阳**（importMap 里可能出现的错边，逐条回源判死）：① **同词干误配**——目标文件名与导入名同词干但并不是这条语句的加载对象（如 `from x import log` 被映到 `x/logger.py`）；② **包式仓子包**——仓是「一个顶层包多个子包」的形态时，`from pkg.sub import y` 被映到别的子包的同名文件。判定的唯一依据＝回源看这条 import 语句真实加载哪个模块。
- **动态导入**：`importlib.import_module("…")` / `__import__` 的目标若在图内（`batches.json` 文件集里）同样建边；不在图内不建。
- `try/except` 包裹的可选导入照常建边（语句真实存在）。
- 自环不建；目标不在 `batches.json` 文件集里的边不建（外部库、已裁剪文件）。
- 每个 `(src, dst)` 只建一条 `imports` 边（weight 0.7，direction forward），summary 里可写行号与语句。

### 3.3 inherits（仓内基类 1:1，外部基类不建）
- 从 AST 的 `class` 节点取基类表达式（`ast.unparse` 点分名），解析到仓内文件：`class:<src>:<ClassName>` inherits（0.9）`class:<dst文件>:<基类表达式>`；基类在同一文件时 dst 文件就是 src。
- 外部基类（torch / transformers / accelerate / 标准库 / `object` / `Enum` 等）不建边。
- **跨批时目标节点由对方工人建，你只建边**，id 按规则拼。

### 3.4 calls 与 documents／configures 口径
- `calls`（0.8）只建**真实调用**且只建**裸名调用**：按「def 上 4 行到函数末」找名字；`self.xxx(...)`、`super().xxx(...)`、实例方法调用（`obj.method(...)`）不建；装饰器用法（`@name`）不算；字典／注册表取值后再调用的**动态调用不建**；别名调用要回源核。
- `documents`（0.5）：`.md` 里出现的图内文件路径（带路径的提及）→ 从 `document:` 节点指向该文件节点，行号＝在该 md 里**首次出现**的行；裸名词（不带路径）不建边，摘要里可提。
  - **（2026-12-13 增补，trl 合并后查出 20 条漏边）无扩展名文件的提及同样建边**——`Makefile`／`VERSION`／`docker/*/Dockerfile` 这类图内文件在 md 里出现（含 DeepWiki 页尾源文件清单的 `- [Makefile](Makefile)`），此前工人只枚举带扩展名的路径，整类漏建；仓根无扩展名文件按整词匹配、带目录的按全路径匹配。
  - 目标节点在你写盘时还不存在（别的批负责、尚未落盘）的提及：先不建（端点必须已在图内），在回执里列成「待 merge 后补」清单；主会话 merge 之后会用 `tools/documents_backfill_audit.py <仓根>` 全图对账补边。
- `configures`（0.6）：配置文件（yaml／json 等）按其内容里的算法／类型键指向对应的超参类或功能类节点，**仅当目标节点在图内**；目标不在图内（孤儿配置、外部路径）不建，摘要写明。
- 配置／脚本／md 节点的 summary 写法：读文件后用一两句写「这是什么、关键键值、被谁引用」——**数字现读，不凭记忆**。

### 3.5 跨批契约（你只建自己批的节点；边的另一端由对方建）
- 跨批 imports / inherits / depends_on / configures 的目标 id 按上面的路径规则拼；**边端点文件必须在 `batches.json` 文件集里**（磁盘上存在），不存在的别建。
- **必建**：`--expect N` 打印清单里的全部符号；类的方法和嵌套函数都在表里。**赋值型不建**：模块级常量与注册表（字典字面量、`__all__`）不是函数，不建符号节点——在所属 `file:` 节点的 summary 里提。可选符号（<10 行）建不建由你判断，建了就要在回执里单列。

### 3.6 两条已踩过的坑（批产／复核工人都适用；详见 `/usr-data/data2/aiplus/model-ops/TASKBOOK-D-GATE-ADDENDUM.md`）
- **同全路径的同名定义只建一个节点（附录 §7）**：同一文件里**全路径相同**且 ≥10 行的定义有 2 个及以上时（重复定义、注册型 `def _`、同名闭包、类内同名方法），只建一个节点（行段取首个 ≥10 行的；带 `@overload` 桩的取真实现），**摘要末尾用一句话写明「同名共 N 个」与其余各自行段**；回执单列一行「同名定义组」。
- **file／class 节点摘要里的「未建」清单要对账（附录 §8）**：写「未建的小符号」清单前，按路径筛出该文件在本仓批产物里（**所有分片**）已建的全部 `class:`／`function:` 节点取名字集合，清单里的名字不得出现在这个集合里；摘要里的「未建」只写**真没建节点**的符号并写清为什么没建；拿不准就不写「未建」二字。

## 4. 硬条款
1. **覆盖**：本批 `batches.json` 列出的每个文件都有且只有一个文件级节点（`file:` / `config:` / `document:` / `service:`）；每个应建符号都有节点；节点数 ≥ 文件数。
2. **summary 不凭记忆**：每条摘要的数字、行号、类名都现读源码；任务书里的事实若与源码冲突，以源码为准并写进回执。
3. **结构**：节点键 `id, type, name, filePath, lineRange, summary, tags, complexity`；边对象只有 `source, target, type, weight, direction`（direction 一律 `"forward"`）；weights：contains 1.0 / imports 0.7 / calls 0.8 / inherits 0.9 / depends_on 0.6 / configures 0.6 / documents 0.5；tags `^[a-z0-9]+(-[a-z0-9]+)*$`；complexity simple / moderate / complex；顶层 `{"nodes": [...], "edges": [...]}`（照 file-analyzer.md）。
4. **边端点磁盘验证**：落盘前用脚本断言每条边的两个端点路径都在 `batches.json` 的文件集里（跨批端点也要在）。
5. **增量落盘**：写完一个文件 / 一片立即落盘；临时文件前缀 `_UG-<代号>_`，放 `intermediate/`，**不用 /tmp**。
6. **自检**（每批写完必跑，回执贴结果）：
   - `cd {REPO} && python3 ~/ai/pipeline-bin/understand/verify_batches.py {REPO} --batches N --allow-wip`（系统 python3）——要 FAIL 0；
   - `/home/lwz/miniforge3/bin/python -W ignore ~/ai/pipeline-bin/understand/py_symbol_coverage.py {REPO} --batch N`——要 MISSING 0（打印的缺项逐个补）；
   - `cd {REPO} && python3 -B ~/ai/pipeline-bin/understand/imports_truth.py --repo {REPO} 2>&1 | grep -E 'FALSE=|MISSING|^===== |batch-'`（AST 核每条 imports 边的方向与存在性；本批文件不得出现在 FALSE / REV / MISSING 段——verify_batches 抓不到这类错；别的工人正在写盘导致 JSONDecodeError 时等 30 秒重跑）。**扁平包说明**：量具 2026-12-10 之前对「模块直接铺在仓根、无统一顶层包」的仓会整段误报 FALSE（路径多一个前导斜杠），已修；若仍见到整段 FALSE／DYN，先回源确认再处置，别盲删边，回执写明；
   - `cd {REPO} && /home/lwz/miniforge3/bin/python -W ignore -B ~/ai/pipeline-bin/understand/calls_check.py --repo {REPO} <批号>`——未证实的边逐条回源（附录 §5：装饰器／实例化／别名导入／子类名调父类方法／实例方法调用是真边；「未证实」≠「存疑」，拿不准的留着写进回执由主会话定）；
   - `python3 /usr-data/data2/aiplus/model-ops/tools/summary_gate.py --repo {REPO} --vocab . --anchors {REPO}/.understand-anything/intermediate/_anchors --allow {REPO}/.understand-anything/intermediate/_GATE_ALLOW.json {REPO}/.understand-anything/intermediate/<part>.json`——**每片落盘前必跑**，要 `GATE result=PASS`（FAIL=0，WARN 逐条处置；锚点表按附录 §2 交）。
   - `/home/lwz/miniforge3/bin/python -W ignore -B /usr-data/data2/aiplus/model-ops/tools/sig_check.py --repo {REPO} <part.json> [<part.json> …]`——**每片落盘前必跑**，`param_bad` 必须为 0（摘要以「(参数表)：」开头的，参数表逐字抄 `def` 行，附录 §9）；`const_warn` 逐条回源（摘要里的数字与引号串要在该节点行段里原样出现）。
   - `/home/lwz/miniforge3/bin/python -W ignore -B /usr-data/data2/aiplus/model-ops/tools/param_prefix_check.py {REPO} <part.json> [<part.json> …]`——**每片落盘前必跑**，要 `PARAM-PREFIX result=PASS`（「参数表：`name(…)`。」这种前缀 `sig_check` 看不见；参数表同样逐字抄 `def` 行，不许缩写或简化注解，附录 §9）。

## 5. 纪律
- 每做完一批在 `intermediate/_UG-<代号>_progress.txt` 追加一行（时间 `date` 取、批号、节点 / 边数、imports 对账数、下一步），**写完立即落盘**；30 分钟没完成一批也要报一次进度。
- 撞 1302 / 429：`sleep 45-60` 后重试一次；撞 1305 或连续 429：停止并回报，不要硬重试。1308（五小时墙）＝直接停，主会话会按盘上产物续派。
- 不改原仓、不 `git`、不 `pkill -f`、不克隆、不改 `~/ai/pipeline-bin/` 下任何脚本。
- 回执格式（最终消息）：见 §7。

<!--GEN:SECTION6-->

## 7. 回执（最终消息的格式）
- 每批一行：「批号 ｜ 文件数 ｜ 节点数 ｜ 边数（imports / inherits / calls / contains / depends_on / configures / documents）｜ verify FAIL 数 ｜ py-symbol MISSING 数 ｜ imports_truth 本批 FALSE/MISSING」。
- 任务书／事实节与源码不符之处（哪条与源码不符、实际是什么）逐条列出。
- 每片的 `summary_gate`、`sig_check` 与 `param_prefix_check` 末行原样（各一行）。
- 收工时间：`date` 现取贴在末行。
