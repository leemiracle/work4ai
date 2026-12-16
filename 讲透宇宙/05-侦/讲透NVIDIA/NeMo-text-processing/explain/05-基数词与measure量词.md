# 05 · cardinal 与 measure——数字读法引擎及单位/量词的形态学处理

> 源文件：`nemo_text_processing/text_normalization/en/taggers/cardinal.py`（151 行）+ `en/taggers/measure.py`（332 行）+ `zh/taggers/cardinal.py`（192 行）+ `zh/taggers/money.py`（块/角/毛）+ `zh/taggers/measure.py`。图谱 T05/T07 双 cardinal 节点、L09 TSV 词典群消费端。

## ① 角色定位：这个子系统解决什么问题

所有 semiotic 类别里，基数词是唯一被其余类别**当构件引用**的类——date/time/money/measure/decimal 的构造函数都收 cardinal 实例（`tokenize_and_classify.py:96/:101/:106/:111/:121`）。因此 cardinal 决定的是全图「数字怎么读」的底层语义：带逗号分组怎么读、超过几位改逐位读、负号怎么读、英式还是美式。measure 则是 cardinal 最大的消费方，解决「数字+单位」的成组问题：单复数选择（1 kilometer / 2 kilometers）、复合单位（km/h → kilometers per hour）、以及 zh 侧的量词与「块/元/角/毛」货币口语单位。两门语言对照能看清「同一范式、两种形态学」的全部差异面。

## ② 内部结构：en cardinal 的四层读法（行号锚）

en 的地基是**预编译 FAR**：`pynini.Far(get_abs_path("data/number/cardinal_number_name.far"))`（`cardinal.py:47`）——一个覆盖常规数词（千分位分组）的二进制数词表，澳式变体另有一份 `_au.far`（:48）。第二层是逐位读：`graph_digit`/`graph_zero` 两个 TSV（:53-54）反转（`pynini.invert` :56）后串成 `single_digits_graph`（:57）。第三层是策略路由：确定性模式下 `long_numbers = compose(NEMO_DIGIT ** (5, ...), single_digits_graph)`（:93）——**≥5 位数一律逐位读**，再用 `plurals._priority_union(long_numbers, graph_with_and, NEMO_SIGMA)`（:94）让「FAR 整读优先、长数逐位兜底」；前导零走 `cardinal_with_leading_zeros`（:95-98）。测试用例是铁证：`13,000~thirteen thousand` 而 `13000~one three zero zero zero`（tests/.../test_cases_cardinal.txt:6-7）——逗号是整读的入场券，无逗号 5 位数逐位读。第四层是**可选 and**：`add_optional_and`（:129-151）把 `hundred ` 补成 `hundred and `（:139，负权重 -0.0001 使其优先），但用 `difference` 排除千/百万级（:135-137 的 no_thousand_million）与已含 hundred 的串（:142）；`optional_hundred`（:147-148）允许 `700` 读 `seven hundred` 或省略。负号统一为 `negative: "true"` 字段（:82），读法留给 verbalizer。非确定性分支（:59-122）额外给 "0"→"oh"、四位数年份读法（`get_four_digit_year_graph` :109，来自 date.py:61）、`one hundred`→`a hundred`（:114-119）、四位数千分位逗号删除（:121-122）。

**zh cardinal 完全另起炉灶**（`zh/taggers/cardinal.py`）：六个 TSV 全量驱动（digit/digit_alt/ties/teen/teen_alt/zero，:31-36）；核心是**四位分组**而非三位——个十百千逐级 `@` 上词典（graph_all :38-47），到万级（:67-74）、十万/百万/千万（:76-96，都以 `万` 为根单位）逐级包装，每级内部处理 `0` 的两种命运：`pynutil.delete('0')` 静默吞掉（如 3005 的前零）或 `insert('零')` 显式读零（:50-53/:60-64）。两个变体的注释是中文读法的精髓：`graph_all` 用于大数内部（316 → 三百**一**十六，:41），`graph_all_alt` 用于大数头部（13万 → **十三**万而非一十三万，:46）。

## ③ 内部结构：measure 的单位形态学与 zh 量词

en `MeasureFst`（`measure.py:40`）：单位表 `unit.tsv`（:65，°C→degree Celsius 等）非确定性再加 `unit_alternatives.tsv`（:67）；:69-72 用 `compose(closure(TO_LOWER,1) + ALPHA..., graph_unit)` 让大写单位（KG）也能命中。**单复数是组合出来的**：`graph_unit_plural = convert_space(graph_unit @ SINGULAR_TO_PLURAL)`（:74）——SINGULAR_TO_PLURAL 是 graph_utils 的 suppletive 优先复数机（graph_utils.py:132-138）；数值侧 `(NEMO_SIGMA - "1") @ cardinal_graph` 走复数（:121），特设 `cross("1", "one")` 分支配单数单位（:128-137）——**2 kilograms / 1 kilogram 的分歧在 tagger 层就消解**。`/` 转 per 且插入不换行空格（:79-87 graph_unit2）；无数字的 `/kg` 允许（:139-145，标 preserve_order）；`1-2kg` 式区间走 `self.get_range`（:230 定义）；还有数学式（`math_operation.tsv` :185，`=`→equals :195）、地址（`get_address_graph` :248，:178-183 包装成 units:"address"）、AM/FM 电台频段（:106-115）三个旁支。

zh 侧没有复数问题但有**单位语言混合**：`units_en = string_file("data/measure/units_en.tsv")`（`zh/taggers/measure.py:33`）与硬编码中文单位表 `units`（:39，cross("ms","毫秒")/("mbps","兆比特每秒") 等）并集进 unit_component（:63）。:38 的注释坦承这批硬编码是 Sparrowhawk 部署测试倒逼的——"ms" 在远端被拆成 "m"+"s" 漏出 tagger，中文侧只能预防性收编。zh money 则处理口语货币量词：繁简后缀大表 `suffix = union("万","十万",...,"仟亿")`（`zh/taggers/money.py:22-50`，繁体塊錢/億 cross 成简体）；主币单位 `块/元/塊→块/块钱`（:79-87）、辅币 `角|毛`、分币 `分`（:86-87）；`graph_unit_only` 把 数字+单位+可选人民币（currency_mandarin_component，:88-99）组成闭包 1-3 段（:101）——「三块五毛」这类多段口语串由此成型。

## ④ 外部连接与数据流

cardinal 实例被 tokenize_and_classify 注入给 ordinal/decimal/fraction/measure/date/time/electronic/money/serial（03 篇装配序）；measure 的 `cardinal.graph_with_and`（measure.py:63）直接复用 cardinal 的 and 版图。`1kg` 全程：cardinal 把 1 读作「一」（zh）或走 cross("1","one") 单数通道（en），measure 包成 `measure { cardinal { integer: "one" } units: "kilogram" }`，verbalizer（zh/verbalizers/measure.py:37-39 或 en 版）删壳直拼输出。词典方向注意：en `digit.tsv` 是 **spoken→digit**（one→1，tagger 用 invert 反转，cardinal.py:56），zh `digit.tsv` 是 **digit→汉字**（1→一）——方向约定随语言，看 tagger 有无 invert。

## ⑤ 设计决策：为什么这么设计

**FAR 预编译数词表**：常规基数组合空间巨大（千分位无限长），TSV 写不下；预编译成 FAR 让运行时组合是纯 FST 运算。但长数字策略（≥5 逐位）暴露了 Kestrel 传统——电话号码/ID 类长串逐位读更符合口语习惯，逗号则被当作「作者已分组、请整读」的信号。**zh 四位分组硬编码到万**：illion 系每 10³ 一级而中文每 10⁴ 一级，zh cardinal 的 :38-96 就是把 10⁴ 进制直接写进图拓扑，百万（10⁶）也要经过 `万`（:87-96 million_position @ graph_hundred_component 再插万）。**单复数在 tagger 消解而非 verbalizer**：单位与数值的搭配要在同一张图里看全局（`SIGMA - "1"`），verbalizer 只剩查壳，保持了「tagger 装配语义、verbalizer 删语法糖」的分工纪律。

## ⑥ 新人提示：坑/入口/阅读顺序

- **入口**：en `cardinal.py:84-127`（主图）→ 测试文件 `tests/nemo_text_processing/en/data_text_normalization/test_cases_cardinal.txt` 全读（100+ 对样例是最快语义说明书）→ `measure.py:63-137`。
- **坑一：改长数阈值**。逐位读的 `NEMO_DIGIT ** (5, ...)`（cardinal.py:93）是硬编码，无参数可调；要改只能动图重编译。
- **坑二：and 插入是负权重微调**（:139 的 -0.0001），任何同级 add_weight 改动都可能翻盘读法。
- **坑三：zh 的 graph_all/alt 双轨**忘了区分会出现「一十三万」这种生硬读法；新增数字相关 tagger 时先确认自己是「头部」还是「内部」语境。
- **坑四：en/zh 词典方向相反**（见④），复制 en 模板到 zh 时 invert 语义要反转。
- **坑五：`13000`（无逗号）逐位读是**有意行为**不是 bug——大量 GitHub issue 源于此；要整读请输入带逗号形式或改 :93 的策略。
