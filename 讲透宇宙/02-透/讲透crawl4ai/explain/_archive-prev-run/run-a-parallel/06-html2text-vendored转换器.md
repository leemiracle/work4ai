# 06 · html2text/ —— vendored 转换器与定制层

> 源码：`crawl4ai/html2text/` 子包七文件（`__init__.py` 1215 行 / `cli.py` 330 / `config.py` 172 / `utils.py` 304 / `elements.py` 18 / `_typing.py` 3 / `__main__.py` 3）· 图谱节点 `file:crawl4ai/html2text/__init__.py` 及 HTML2Text/CustomHTML2Text class 节点 · 14 层图谱中位于 **L08 内置 html2text 转换器**（导览 step-07 的下半场：cleaned_html 到 raw_markdown 的最后一跳）

**篇首勘误（源码核实）**：任务线索所称 "pruned_tags 原文透传" 的 **`pruned_tags` 在全仓不存在**（grep 零命中）——实际机制名是 **`preserve_tags`**：`CustomHTML2Text.update_params` 接受 `preserve_tags` 集合（L1099-1100），`handle_tag` 在 preserve_depth 计数器保护下把标签连同属性、内容**原样透传**（L1117-1149）。同名概念在 `content_filter_strategy.py` 的 PruningContentFilter 也有（L571/L605/L707——过滤层"无论评分必保"的标签白名单），两处语义同源但代码无关，引用时勿混。

## 1. 角色定位

一句话：**把 html2text 2024.2.26 整体 vendored 进仓（`__version__ = (2024, 2, 26)`，`__init__.py` L38），并在包内追加 `CustomHTML2Text` 定制层**——基于标准库 `html.parser` 事件流把 HTML 转成 Markdown 文本，是 markdown 生成的唯一文本化引擎。

在 14 层图谱 L08 层，它是独立的自足子包：唯一的外部依赖是 Python 标准库（html.entities/html.parser/re/string/urllib/textwrap，L3-8）——**零项目内 import、零第三方依赖**，可以被任何项目原样拎走。向上被 `markdown_generation_strategy.py`（L4 导入、L180 实例化）与 `utils.py`（L13 导入、L1160/L1519 两处）消费；NOTES-DIGEST 记的"`.html2text` 为项目内嵌 fork（非 PyPI 版）"即指此。

## 2. 内部结构

### 2.1 HTML2Text：事件驱动的转换引擎（L41-1067）

`class HTML2Text(html.parser.HTMLParser)`（L41）。构造器（L43-80）把 `config.py` 的二十余个行为开关逐个拷成实例属性——**配置快照模式**：实例化时定格默认值，后续改 config 模块不影响已建实例（与第 02 篇 `_with_defaults` 的 deepcopy 注入同一哲学）。

引擎的心脏是两个事件回调：
- **`handle_tag(tag, attrs, start)`**（L310-911）：**六百行量级的巨型标签分派器**——每个 HTML 标签一个 if 分支，vendored 上游的原生形态。`feed()` 逐事件驱动（L149），markdown 文本经 `o()`/`outtextf`（L163）流出。表格状态机（split_next_td/td_count/table_start，L51-53）在此处理 cell 分隔。
- **`handle_data(data, entity_char)`**（L913 起）：文本节点处理，含 `UNIFIABLE` 实体映射（config.py L115 起：rsquo→`'`、mdash→`--`、nbsp→空格…）。

模块级函数 `html2text(html, baseurl)`（L1067 附近）是"一行调用"门面：建实例、handle、返回。

### 2.2 config.py：源码常量模块（L1-172）

虽名 config，**不是构建/打包配置，是 Python 源码常量模块**——两类内容：
1. **行为开关布尔/数值**（L4-61）：UNICODE_SNOB（用真 Unicode 字符还是 ASCII 伪替代）、BODY_WIDTH=78（折行宽度，0=不折）、SKIP_INTERNAL_LINKS、INLINE_LINKS、BYPASS_TABLES/IGNORE_TABLES、MARK_CODE、PAD_TABLES……每个带一句注释说明语义，`__init__.py` 构造器逐项消费（"# covered in cli" 的注释标记哪些能被命令行覆盖）。
2. **预编译正则族 `RE_MD_*`**（L68-113）：RE_MD_CHARS_MATCHER（四个 markdown 元字符 `[\\](...)`）、RE_MD_CHARS_MATCHER_ALL、RE_MD_DOT/PLUS/DASH/BACKSLASH_MATCHER——**escape_md 家族的弹药库**，决定哪些字符在输出里被反斜杠转义。消费方是同包 `utils.py` 的 `escape_md`/`escape_md_section`（L199/L207-232）：按 escape_snob/escape_dot 等开关选正则做 `\\\1` 替换。改动任何一个正则都会连锁影响全部输出转义行为——这是 vendored 的核心动机：上游改转义策略 = 爬取产物的 markdown 变形。

### 2.3 CustomHTML2Text：包内定制层（L1070-1195）

**定制类直接写进 vendored 包**（而非仓里另建子类文件）——这是与上游 fork 工作流的折衷：diff 集中在一个文件里，升级上游时冲突一目了然。五组定制：

1. **preserve_tags 原文透传**（L1117-1149）：`preserve_depth` 深度计数器处理同名嵌套；进入保留区后开标签（含属性序列化 L1123-1126）、闭标签、`handle_data` 的文本（L1181-1183）全部进 `preserved_content` 缓冲，深度归零时整体 `\n<tag ...>...</tag>\n` 原样吐出（L1131-1135）。用途：让 `<div class="chart">` 之类富组件在 markdown 里保真存活。
2. **`<base>` 标签处理**（L1109-1114）：进保留逻辑**之前**先把 href 写进 `self.baseurl`（相对链接解析的锚点更新），再委托父类——注释强调"must be handled before preserved tags since `<base>` is in `<head>`"。与第 01 篇 aprocess_html 的 base_url 提取（L881-883）构成双保险：那边在清洗前从原始 HTML 抽，这边在转换时兜底。
3. **pre/code 重写**（L1152-1175）：`<pre>` 开闭映射为 ```` ``` ```` 围栏，且支持 `data-language` 属性填语言标注（L1154-1155）；`<code>` 映射反引号——但**链接内不加反引号**（`inside_link` 检查 L1165/L1169，否则 `[``code``](url)` 破坏链接语法），链接内则委托父类（L1174-1175）。`handle_code_in_pre` 开关控制 pre 内嵌 code 是否忽略（L1161-1163）。
4. **handle_data 定制**（L1179-1195）：preserve 区收集、pre 区原样直出（保换行，L1185-1188）、code 区换行压空格（L1189-1192）。
5. **构造器重置配置**（L1083-1094）：`skip_internal_links=False`（父类默认 True——爬虫要内链锚点）、`body_width=0`（不折行）、`ignore_mailto_links=True`、全 escape 关。**注意这些硬编码会覆盖 config.py 默认**——Custom 的"Custom"一半在这套反默认。

`update_params(**kwargs)`（L1096-1104）是运行时配置口：`preserve_tags`/`handle_code_in_pre` 特判，其余 `setattr` 直通——duck-typing 式配置，省了二十个具名参数。

文件尾 L1197-1215 是整段注释掉的旧实验代码（死注释，迁移痕迹），读源码时跳过即可。

### 2.4 外围三件

- **elements.py**（18 行）：`AnchorElement`/`ListElement` 两个纯数据类——链接/列表的中间表示。
- **_typing.py**（3 行）：`OutCallback` 用普通 class+`...` 体模拟 Protocol（vendored 上游为兼容旧 Python 的写法，NOTES-DIGEST batch-4）。
- **cli.py**（330 行）+ `__main__.py`：上游自带的命令行（`python -m crawl4ai.html2text` 可独立跑），本仓基本不用但完整保留——vendored 的"完整性纪律"。

## 3. 外部连接（图谱边对照）

图谱中 html2text 的连接面极窄，是全库最孤立的子系统：**出边为零项目内依赖**（只用标准库）；入边三条——`markdown_generation_strategy.py`（imports，L4）、`utils.py`（imports，L13）、`__init__.py`（包入口 re-export）。消费点的配置面（`markdown_generation_strategy.py` L180-201）：实例化 `CustomHTML2Text(baseurl=base_url)` 后 `update_params` 八项默认（body_width=0/single_line_break=True/mark_code=True…）再叠用户 `html2text_options`——**三层配置叠加**（Custom 构造器硬编码 → generator 默认八项 → 用户 options）。`utils.py` 的 L1160/L1519 两处是预览/过滤管线的临时转换。图谱上没有到 L09（过滤）/L10（抽取）的边——markdown 产物经 MarkdownGenerationResult 向上回流，不横向串层。

## 4. 数据流：一段 HTML 到 markdown 的经过

```
markdown_generator.generate_markdown(input_html, base_url)   （第 01 篇 L885）
 └─ h = CustomHTML2Text(baseurl=base_url)                     mg L180
 └─ h.update_params(**{八默认 ∪ 用户 html2text_options})       mg L193-201
 └─ raw_markdown = h.handle(input_html)                       mg L209
      │  （handle 内部：HTMLParser.feed 事件流）
      ├─ <base href> → self.baseurl 更新（保留区之前）          L1109-1114
      ├─ <div class="chart"> ∈ preserve_tags
      │    ├─ 开标签+属性 → preserved_content                 L1123-1126
      │    ├─ 嵌套同名 → preserve_depth++                     L1127
      │    └─ 深度归零 → 原文整体吐出                           L1131-1135
      ├─ <pre data-language="py"> → ```py 围栏                L1152-1155
      ├─ <code> → `（链接内跳过）                              L1160-1171
      ├─ handle_data: pre 区原样/code 区压换行/其余走父类       L1179-1195
      └─ 其余 590+ 行标签分派 → 父类 handle_tag                L310-911
           （文本经 escape_md* 转义 → UNIFIABLE 实体映射）
 └─ raw_markdown.replace("    ```", "```")                    mg L214（缩进围栏修正）
```

## 5. 设计决策

1. **vendored 而非依赖**：html2text 是 markdown 产出的格式基石，上游任何转义/折行/表格行为变化都会让全部爬取产物静默变形。锁定 2024.2.26 = 格式可复现性优先于跟新；代价是上游修复不自动到达。
2. **定制层放包内而非旁路子类**：CustomHTML2Text 写在 vendored `__init__.py` 尾部，升级 diff 集中单文件——比仓级子类文件的两处分离同步成本低。
3. **事件流而非 DOM**：标准库 HTMLParser 纯流式、零依赖、内存常数，对大页面比 DOM 树稳；代价是无上下文标签处理艰难（preserve_depth 手工模拟栈是为此付的税）。
4. **配置三层叠加**：config.py 常量（上游默认）→ Custom 构造器硬编码（爬虫取向反默认）→ update_params（调用方终调），每层职责=上游语义/项目语义/用户语义。
5. **cli.py/_typing.py 等无用文件照样保留**：vendored 完整性纪律——删"用不到的"会让下次上游 diff 无法对齐。

## 6. 新人提示

- **改 markdown 输出格式的正确入口**是 `markdown_generation_strategy` 的 `html2text_options`（update_params 直通 setattr，L1104）——几乎所有 HTML2Text 实例属性都能改。改 `config.py` 常量只影响"未来构造的实例"，已在跑的对象不变（配置快照模式）。
- 想让某类标签在 markdown 里保真：`update_params(preserve_tags={"div"})`——但注意清洗层（第 05 篇 remove_unwanted_attributes_fast）可能已经把属性删了，透传的是"清洗后"的标签；要保属性得两边一起放行（keep_attrs）。
- `single_line_break=True` 是 Custom 层关键反默认（L1084）：上游默认段落内换行当软换行合并，爬虫取向是保留原文换行结构——你看到的 markdown 段落形态由此决定。
- 排查"这个字符为什么被转义了"：从 `utils.py` 的 `escape_md_section`（L207-232）入手，按 escape_snob/escape_dot/escape_plus/escape_dash 四开关找到对应 `RE_MD_*` 正则（config.py L68-113），不要去改巨型 handle_tag。
- 表格输出形态由 BYPASS_TABLES/IGNORE_TABLES/PAD_TABLES 三开关决定（config.py L46-60），Custom 未覆盖它们——要 HTML 式表格得走 `images_as_html` 类似思路另行定制。
- 包可以独立测试：`python -m crawl4ai.html2text --help`（cli.py 330 行完整上游 CLI）。给转换行为写回归用例时直接喂 HTML 字符串比走完整爬取管线快三个数量级。
- 升级 vendored 版本的检查单：diff 上游 → 只保留 Custom 段与项目补丁 → 跑全量 markdown 金样比对（输出变形是最容易漏检的回归）。
