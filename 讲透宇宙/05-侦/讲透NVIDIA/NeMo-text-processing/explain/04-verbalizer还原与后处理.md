# 04 · verbalizer 三级还原——verbalize/verbalize_final/post_processing 与排列试错协议

> 源文件：`nemo_text_processing/text_normalization/en/verbalizers/`（verbalize.py 82 行 + verbalize_final.py 75 行 + cardinal.py 48 行 + money.py ~150 行 + word.py 36 行 + post_processing.py 182 行）+ ITN 侧 `inverse_text_normalization/en/verbalizers/verbalize_final.py`。图谱 L04 verbalizer 18 件、T09「verbalizer 双群」。

## ① 角色定位：这个子系统解决什么问题

tagger 交付的中间语言里，数字已被读出（`integer: "twenty three"`）但字段壳、类别壳、空格规约、语序都还没定。verbalizer 负责把 `tokens { class { field: "value" ... } }` 还原成干净的目标文本：TN 侧输出可朗读的口语串，ITN 侧反向输出书面符号串（`tokens { time { hours: "12" minutes: "30" } }` → `12:30`，ITN 版 docstring `verbalize_final.py:27`）。它与 tagger 共享同一个 `GraphFst` 基类但方向相反：tagger 用 `add_tokens` 包壳（graph_utils.py:306-316），verbalizer 用 `delete_tokens` 脱壳（:318-337）——脱壳末尾还挂一个 ` `→空格 的 cdrewrite（:337），把 tagger 侧 `convert_space` 塞进 token 值的不换行空格还原回来。还原侧分三级：**单类 verbalizer**（每类一个文件）→ **VerbalizeFst 并集** → **VerbalizeFinalFst 脱 tokens 壳 + 拼句**，外加一个不属于 GraphFst 体系的 **PostProcessingFst** 收尾。

## ② 内部结构：三级类层级与关键实现（行号锚）

**单类样本 cardinal**（`verbalizers/cardinal.py`）：`optional_sign = cross('negative: "true"', 'minus ')`（:34），非确定性时再并 `negative`/`dash` 两读（:35-37）；`integer` 用 `closure(NEMO_NOT_QUOTE)` 吃引号内任意内容并删掉 `integer:` 前缀与引号（:41-44）；`self.numbers = optional_sign + integer`（:46）；最后 `delete_tokens`（:47-48）。注意 verbalizer **不重算任何数字**——tagger 已把 "23" 变成 "twenty three"，这里只删语法糖。

**money 是字段处理的集大成者**（`verbalizers/money.py`）：`keep_space = accep(" ")`（:43）；`maj/min` 分别删 `currency_maj: "`/`currency_min: "` 壳（:44-45）；fractional_part（:47-49）；四种子图并集：纯整数+主币（:54）、整数+主币+小数+辅币（:62，尾挂 `delete_preserve_order`）、decimal 的 `point` 读法（:65）、纯辅币（:68）；:70 合并。:75-82 处理 `morphosyntactic_features: "..."` 字段——这是 es 等**有性数变化语言**的接口：en 这里只是把 per_units 词投影回输出（`pynini.project(per_units, "output")` :75）然后删除壳；es/fr 的 ordinal verbalizer 才真正用该字段选择阴阳性词尾。`delete_preserve_order`（graph_utils.py:80-83）在 money 里频繁出现（:62/:68/:73）——tagger 对 `$12.05` 打了 `preserve_order: true`（taggers/money.py:110），verbalizer 删字段的同时锁住「整数-币-小数-辅币」的原序不被排列机制打乱。

**VerbalizeFst 并集**（`verbalize.py:31`）：15 个单类 verbalizer 纯 `|` 并集（:61-76），无权重——因为中间语言的类别名互斥，并集只是查表；非确定性时补 abbreviation（:78-80）。**VerbalizeFinalFst**（`verbalize_final.py:31`）：far 缓存名 `en_tn_{deterministic}_deterministic_verbalizer.far`（:49）；`types = verbalize | word`（:56）；确定性分支逐字段删 `tokens`/`{`/`}`（:58-67），非确定性只删空格（:69）；句子级闭包拼接 `closure(graph + delete_extra_space) + graph`（:71）；optimize 后 `generator_main` 落盘（:73-75）。

**PostProcessingFst**（`post_processing.py:32`，注意**不继承 GraphFst**）：构造时 `set_punct_dict`（:58）把撇号变体（´ʹʻʼ…:59-80 的巨型列表）归一；`get_punct_postprocess_graph`（:100）建「标点前不留空格」主图——`allow_space_before_punct` 白名单容纳引号/破折号/开括号（:110-119），其余标点前空格被 `delete_space + no_space_before_punct`（负权重 :133）压掉；`` `` `` 双引号归一成 `"`（:139-140）；开括号后删空格（:143）；引号内空格清理（:147 起）。

## ③ 外部连接：与哪些子系统互依

上游是 Normalizer 的 `find_verbalizer`（normalize.py:682，`tagged_text @ self.verbalizer.fst`）与**排列试错协议**：normalize.py:383-388 逐排列组合 verbalizer，`verbalizer_lattice.num_states() != 0` 即 break——verbalizer 图对非法字段序输出空格，空格失败触发下一排列，这是 tagger 字段序不稳定性的最终防线。下游 Normalizer.post_process（:701-717）调 `top_rewrite` 跑 PostProcessingFst。ITN 侧 verbalize_final（`inverse.../verbalize_final.py:24-45`）结构同型但**无 cache_dir 参数、无 far 落盘、无 optimize 后导出**（:44-45 直接 `self.fst = graph`）——与 01 篇的「ITN verbalizer 不吃缓存」互证。word.py（verbalizers 侧 :20-36）是 tokens 里最大量的 `name: "xxx"` 出口，:34 同样挂 ` `→空格 cdrewrite。

## ④ 数据流：`$12.05` 的还原全程

tagger 产出 `tokens { money { integer_part: "twelve" currency_maj: "dollars" fractional_part: "o five" currency_min: "cents" preserve_order: true } }` → 排列生成器因 preserve_order 锁序（normalize.py:598-600）只产一种序 → 组合 verbalize_final：word 兜底接不住、money 子图 :62 命中，删五个字段壳+preserve_order 标记，输出 `twelve dollars o five cents` → PostProcessingFst 如有尾随标点则贴附 → Moses detokenize + `post_process_punct`（data_loader_utils.py:288）按**原输入**的标点空格习惯校正输出（"12 test' example" 的撇号贴回案例见其 docstring :292-297）。

## ⑤ 设计决策：为什么这么设计

**tagger 做数值展开、verbalizer 只做语法糖删除**：把 "23"→"twenty three" 放在 tagger（分类阶段信息最全，可决定逐位/整读），verbalizer 保持无状态查表——这让 verbalize 并集可以无脑 `|`，也让 ITN/TN 两侧的 verbalizer 能保持镜像结构。**两级 verbalize/verbalize_final 分家**：单类图要能独立导出给 Sparrowhawk 的 ALL/REDUP 协议（tools/text_processing_deployment/pynini_export.py:40/:57），拼句逻辑（tokens 壳删除）是 Python 侧专属。**PostProcessingFst 独立于 GraphFst**：它不是 grammar 类，没有 name/kind 语义，只是「一个 FST 属性 + 两个构建函数」，且 far 名独立（`en_tn_post_processing.far` :47）。**排列试错而非归一化字段序**：宁可 Python 侧枚举重排，也不要求所有 tagger 输出统一字段序——保护了各语言 tagger 的实现自由。

## ⑥ 新人提示：坑/入口/阅读顺序

- **入口**：`verbalizers/cardinal.py`（48 行最小样本）→ `verbalize.py:61-76`（并集全貌）→ `verbalize_final.py` → `post_processing.py:100`。
- **坑一：字段名是硬契约**。verbalizer 用 `pynutil.delete('currency_maj: "')` 精确匹配字面量，tagger 侧改字段名/空格风格（`integer_part:` vs `integer:`）会静默产出空 lattice → normalize 返回原文（normalize.py:389-395 只 warning 不报错），排查时先开 verbose 看中间串。
- **坑二：`morphosyntactic_features` 是 en/es 混用接口**，en 只删不用（money.py:76-81），es ordinal tagger（es/taggers/ordinal.py:52/:148-157）写入阴阳性标记、es verbalizer 消费——加新语言时学 es 不是学 en。
- **坑三：post_process 仅 4 语言**（normalize.py:399 的 en/hi/ja/vi），其余语言 `post_processor=None` 也要过 :401 的 hasattr 防御。
- **坑四：`punct_post_process` 与 WFST 后处理是两回事**——前者 Moses+贴回（normalize.py:405-408），后者删空格修引号（:398-403），别混。
- **调试单类**：直接 `python -m pytest tests/nemo_text_processing/en/test_money.py`，test case 文件 `~` 分隔可写多个合法期望（tests/nemo_text_processing/utils.py:44-50）。
