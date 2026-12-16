# 02 · 17 门语言的复制帝国——en 母本、graph_utils 三形态与跨语言引用

> 源文件：`nemo_text_processing/text_normalization/en/graph_utils.py`（337 行，全仓 WFST 基元唯一定义处）+ zh/ja/ko 全量分叉本 + sv/es/de/ru 薄再导出本 + 各语言 `__init__.py`。图谱 L04-L08（TN 五层语言群）、L11-L13（ITN 三层）、T07/T08「tagger 双群」。

## ① 角色定位：这个子系统解决什么问题

本仓 TN 侧支持 15-16 门语言（`normalize.py:748` CLI 列 15 语 + 仅 API 可用的 ru），ITN 侧 18 语（`inverse_normalize.py:195-214`，含 es_en/hi_en 两种代码切换混合语与 TN 侧没有的 mr/he）。约 2500 个文件里 90% 是「taggers/ + verbalizers/ + data/ 三件套」的语言副本。所有副本共享同一份范式：**en 是黄金母本**——`tokenize_and_classify → tagger → verbalizer` 三级结构、`tokens { ... }` 中间语言、`GraphFst` 基类全部诞生于 en，其余语言照抄骨架、替换形态学规则与 TSV 词典。多语言体系的核心工程问题只有一个：**公共 WFST 基元放哪、怎么共享**——答案是 graph_utils，而它的落地形态比图谱「REEXPORT 门面」的概括更分裂。

## ② 内部结构：graph_utils 的三种形态（行号锚）

**形态一：en 定义本**（唯一真身）。`en/graph_utils.py` 定义全仓所有字符级 FST 常量：`NEMO_CHAR = utf8.VALID_UTF8_CHAR`（:30，覆盖任意 UTF-8 字符，这是非拉丁语言能直接复用的关键）、`NEMO_DIGIT/NEMO_LOWER/NEMO_ALPHA`（:32-35）、`NEMO_WHITE_SPACE`（:40，含 ` ` 不换行空格）、`NEMO_SIGMA`（:47）。操作基元：`delete_space`（:76）、`delete_extra_space`（:79）、`delete_preserve_order`（:80-83，删除 `preserve_order: true` 与 `field_order: "..."` 两种标记）。英语形态学：`suppletive = pynini.string_file(...suppletive.tsv)`（:103）+ `_ies/_es/_s` 规则（:128-130）经 `plurals._priority_union` 叠成 `SINGULAR_TO_PLURAL`（:132-138）——不规则复数（person→people）查表优先、规则兜底。`capitalized_input_graph`（:149-171）让 ITN 吃首字母大写输入。基类 `GraphFst`（:271）持有 name/kind/deterministic 三属性与 `add_tokens`/`delete_tokens`（:306-337）——后者是中间语言的「包装/脱壳」对称操作，tagger 用前者包 `tokens { class { ... } }`，verbalizer 用后者剥掉。

**形态二：薄再导出本**。sv（`sv/graph_utils.py:19` 仅 `from ...en.graph_utils import delete_space, insert_space`）、es（`es/graph_utils.py:18` 同款两常量）、de/ru 干脆没有 graph_utils 文件，tagger 直接 import（`de/taggers/tokenize_and_classify.py:32`、`ru/taggers/tokenize_and_classify.py:20`）。**ITN 全部 18 语同此形态**：`inverse_text_normalization/en/taggers/tokenize_and_classify.py:33-39` 直接从 `text_normalization.en.graph_utils` 拿 GraphFst——ITN 侧没有任何语言自建基元层。

**形态三：全量分叉本**。zh/ja/ko 各自维护一份完整拷贝：`zh/graph_utils.py` 从 `NEMO_CHAR`（:30）到 `class GraphFst`（:73）再到 `convert_space` 全部本地重写，还私增 `NEMO_NOT_ALPHA`（:45）与 `NEMO_SPACE_CHAR`（:46），但**删掉了** en 本的复数机制（graph_plural/get_plurals/TO_LOWER 全无）。分叉理由写在注释里：`zh/graph_utils.py:27-28`「graph_utils 放在这是因为从 en 目录 import 会因数据文件必须与 en 同名而报错」（zh/utils.py:15 有同义注释，且带 "fatc" 拼写笔误）。真实动机：`GraphFst.__init__` 用 `os.path.dirname(__file__)` 定位 grammars 目录（:288），en 版类指向 en/、zh 版类须指向 zh/。

## ③ 外部连接：跨语言引用的真实拓扑

语言之间不是孤岛，存在大量**隐性跨语言依赖**：es 的 `tokenize_and_classify.py:27` 直接复用 **en** 的 `PunctuationFst`；zh 的 `taggers/punctuation.py:24` 从 **en.utils** 导入 `get_abs_path`，于是 :49 的 `load_labels(get_abs_path("data/whitelist/symbol.tsv"))` 实际解析到 `en/data/whitelist/symbol.tsv`——**这不是图谱标注的"死引用"**：路径经 en.utils 锚定后目标真实存在（zh/data 下只有顶格 whitelist.tsv，没有 whitelist/ 子目录），真正的问题是中文标点表在用英文符号白名单排雷。es 有运行时本地化开关：`es/__init__.py:15` `LOCALIZATION = "eu"`（注释注明可切 "am" 做美洲格式），词表选择走这个常量。混合语 es_en/hi_en 是独立目录（非参数化），tagger 内并置两套数字表达词表。ITN 独有语言 he 的性别双轨词典直接内联在代码：`inverse_text_normalization/he/utils.py:20-44` `units_feminine_dict`（"1"→"אחת"）与 `units_masculine_dict`（"1"→"אחד"）两张 dict，未走 TSV。

## ④ 数据流：新增一门语言要动哪些文件

以 TN 侧为例：`text_normalization/<lang>/` 建 taggers/verbalizers/data 三目录 → 各 tagger 继承 GraphFst（来源按需选三形态之一）→ data/ 放 TSV 词典（loader 是各语言自己的 utils.py `load_labels`，csv.reader 按 tab 切列）→ `normalize.py` 的 if-elif 链加一个分支（import + 两行装配）→ `parse_args` 的 choices 加语言码（历史上 ru 就漏了这步）→ tests/nemo_text_processing/<lang>/ 放 `test_*.py` 与 `data_text_normalization/test_cases_*.txt`。ITN 侧镜像再来一遍（inverse_normalize.py 链 + itn run_evaluate choices）。

## ⑤ 设计决策：为什么这么设计

**en 作共享基座而非抽公共包**：NEMO_CHAR 等常量与 GraphFst 语义稳定，en 是最早最全的实现，其余语言「就地复制、按需分叉」比维护一个 nemo_text_processing/wfst_common 包更符合开源社区的贡献模式——每个语言组只动自己的目录。**分叉的代价已经在付**：en 本 :132-141 的复数机制是 measure/money 单复数选择的地基，zh 分叉本没有这套，所以 zh 的 measure verbalizer（`zh/verbalizers/measure.py:32-35`）只能按 cardinal/decimal/fraction 三分支直拼、无单复数变形——形态学贫乏恰好多省了一套机制。**ITN 零分叉**：因为 ITN 输入是 ASR 转写、已小写已无标点（`inverse_normalize.py:29` 文档约定），基元需求被压到最小。

## ⑥ 新人提示：坑/入口/阅读顺序

- **入口**：先读 en/graph_utils.py 全文（337 行是全仓公约），再对照 zh/graph_utils.py 找 diff（约 1/3 内容被裁）。
- **坑一：basename 碰撞**。`digit.tsv` 全仓 47 处同名，追词典必须看 import 的是哪个语言的 utils——zh/punctuation 的教训（:24 en.utils + :49 相对路径）说明**同一文件里两个 utils 可能混用**。
- **坑二：三形态判别法**。看语言目录有没有 graph_utils.py；有的话再看 import 行是否指向 en——「有文件≠有定义」。
- **坑三：es LOCALIZATION 改了不等于换语言**，它只切西语内部欧/美格式（日期、数字习惯）。
- **坑四：he 的 `# Japanese` 注释**（inverse_normalize.py:139）与 he 实际内容无关，纯笔误。
- **阅读顺序**：en 全套 → zh 全套（分叉对照组）→ es（再导出+本地化对照组）→ es_en（混合语样本）。
