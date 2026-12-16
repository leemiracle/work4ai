# 07 · content_filter —— 剪枝过滤双引擎与 PEP 562 懒加载环

> 勘误注记（源码核实）：①`__getattr__` 在 content_filter_strategy.py:1127-1138（re-export 恰在 L1136），环的成因是 lxml 模块**反向 import 本模块**（content_filter_strategy_lxml.py:58），只能懒加载单向破环；②`extract_page_query` 注释写 "50 characters" 但代码判 `>150`（L154-156）；③`LLMContentFilter.filter_content` 的 `ignore_cache` 形参在 L954 被无条件覆盖为 `self.ignore_cache`，传参无效；④bs4 版解析器本来就是 lxml（L672）——提速来自甩掉 bs4 的 Python 树层，不是换解析器。

## 1. 角色定位

图谱 14 层中，本模块占据 **L09「内容过滤与智能分块」**（该层仅 3 节点：content_filter_strategy.py、content_filter_strategy_lxml.py、chunking_strategy.py，本篇占其二）。它是"fit markdown"生产线的核心：`markdown_generation_strategy.py` 生成 `fit_markdown` 时把原始 HTML 交给过滤器（markdown_generation_strategy.py:232-235），拿回一组"只含正文"的 HTML 块再转 markdown。三个实现各有分工——`BM25ContentFilter`（L382）按页面自查询做相关性检索、`PruningContentFilter`（L542）做无 LLM 密度剪枝、`LLMContentFilter`（L822）让大模型重写。四类同承 `RelevantContentFilter` ABC（L34），对外契约只有一个：`filter_content(html) -> List[str]`。

## 2. 内部结构

**公共基座（L34-379）**：构造器装三张表——`included_tags` 43 个白名单（L51-101）、`excluded_tags` 9 个黑名单（L102-112）、`negative_patterns` 正则（L114-116）。公共方法四件：`extract_page_query`（L126-160，回退链 user_query→title→h1→meta→首个超 150 字的 `<p>`）、`extract_text_chunks`（L162-272，deque 显式栈迭代 DFS，INLINE_TAGS 33 个内联标签不打断文本流 L176-209，返回 `(chunk_index, text, tag_type, element)` 四元组——L167 docstring 仍写"(text, tag_name)"是陈旧口径）、`is_excluded`（L321-328）、`clean_element`（L330-379，手工重渲染剥 7 种 unwanted 属性）。

**BM25ContentFilter（L382-539）**：`priority_tags` 给 h1=5.0、title=4.0 等 11 种标签设乘子（L426-438）；流程 chunk 化→snowballstemmer 词干化（L486-493）→`clean_tokens` 去噪→`BM25Okapi.get_scores`（L508-509）→乘标签权重（L513-516）→阈值过滤（L519-523）→按文档序回排（L529）→去重（L532-537）→`clean_element` 输出（L539）。

**PruningContentFilter（L542-819）**：bs4 引擎密度剪枝。五指标加权（L629-635）：text_density 0.4、link_density 0.2、tag_weight 0.2、class_id_weight 0.1、text_length 0.1；`tag_weights` 表 L637-652。核心 `_prune_tree`（L715-769）自顶向下递归：复合分 `_compute_composite_score`（L771-806，min_word_threshold 不达标返回 -1.0 保证删除 L777-778），低于阈值整棵 `decompose()`（L764-765），否则递归子节点。阈值两型（L747-762）：fixed 比 0.48；dynamic 按标签重要度（>1 打八折）、文本占比（>0.4 打九折）、链接占比（>0.6 上浮 1.2 倍）调节。

**PruningContentFilterLXML（lxml 文件 L122-391）**：同构造器同语义的 O(N) 重写。docstring（L1-48）写明动机——bs4 版对每节点重复调 `get_text`/`encode_contents`，复杂度 O(N×平均子树大小)，6000 卡片页纯过滤 2.1 秒。解法：`_compute_metrics`（L217-292）自底向上单遍把四项度量缓存进 `__slots__` 的 `_NodeMetrics`（L88-119），评分剪枝再自顶向下单遍（迭代栈 L192-202 防深页爆栈）。保真细节：`VOID_ELEMENTS` 逐字取自 BeautifulSoup 的 LXMLTreeBuilder（L63-69）；`huge_tree=True` 解析器（L73）解除 libxml2 256 层深度上限。

**LLMContentFilter（L822-1124）**：`_merge_chunks` 委托 utils 的 `merge_chunks` 按 `chunk_token_threshold`（默认 1e9 即不分块，L853）切片（L924-933）；`ThreadPoolExecutor(max_workers=4)` 并行四路 LLM（L987）；prompt 为 `PROMPT_FILTER_CONTENT`（prompts.py:202 起）经 `{HTML}`/`{REQUEST}` 替换注入（L997-1005）；结果用 `extract_xml_data` 从 `<content>` 标签抠出（L1068-1070）。`__setattr__`（L908-917）拦截四个废弃参数（`_UNWANTED_PROPS` L842-847），"非默认值才报错"。

## 3. 外部连接（图谱边）

- **上游**：`markdown_generation_strategy.py` 以 `RelevantContentFilter` 类型持有过滤器（L6 import、L31/L36 构造注入、L232-235 消费）；DefaultMarkdownGenerator 把它带进 `CrawlerRunConfig`。
- **下游**：utils 工具族 `merge_chunks`/`sanitize_html`/`escape_json_string`/`perform_completion_with_backoff`/`extract_xml_data`（L11-19）；`prompts.PROMPT_FILTER_CONTENT`（L26）；`models.TokenUsage` 记账（L25）；`AsyncLogger` 带 LLM/CHUNK/CACHE 自定义图标（L889-901）。
- **横向**：lxml 变体 import 基类（content_filter_strategy_lxml.py:58）；基模块再用 PEP 562 `__getattr__`（L1127-1138）懒暴露 `PruningContentFilterLXML` 避免 import 期成环；`__init__.py` 两处直接导入（L39-45）。
- **磁盘**：结果缓存落 `~/.crawl4ai/llm_cache/content_filter/{md5}.json`（L948-951，键=html+instruction 的 md5，L919-922）。

## 4. 数据流

以 fit_markdown 生成为例：`aprocess_html` 拿到 cleaned_html → `content_filter.filter_content(input_html)`（markdown_generation_strategy.py:235）→ 以 Pruning 为例：lxml 解析 → 剥注释/黑名单（L677-678）→ body 起剪 → 幸存 direct children 序列化为 HTML 块列表（L685-692）→ 交回生成器转 fit_markdown。LLM 路径：HTML 切片 → 4 线程并行出 LLM → `<content>` 抽块 → 按片序拼 `ordered_results` → 写缓存（L1099-1101）。TokenUsage 累计在 `self.total_usage`（L1063-1066），`show_usage()`（L1107-1124）打印明细。

## 5. 设计决策

1. **双引擎同构不同速**：LXML 版继承 bs4 版（L122），共享全部超参，只换遍历引擎——"契约不变、性能换血"；连原版怪癖都 1:1 复刻（docstring L32-34 明言"always-zero class_id contribution、separator-less word count"）。怪癖本身：`class_id_weight` 指标恒 ≤0，`max(0, ·)` 后贡献恒 0，却仍占分母权重稀释得分（L797-800 与 lxml 版 L371-375 注释自认）。
2. **废弃迁移用运行时元编程**：`type(self) is PruningContentFilter` 守卫（L591）确保子类走 super 不触发 DeprecationWarning；警告文案（L592-599）预告未来 PruningContentFilter 将变成 lxml 版别名。
3. **LLM 过滤器自带缓存层**：与 extraction_strategy 缓存互不共享，键含 instruction 使不同指令各存一份；写缓存无条件执行（L1100），读缓存才看 `ignore_cache`。
4. **两遍式而非流式**：Pruning 先整体剥除再收集 direct children，输出块间无嵌套重叠。

## 6. 新人提示

- `filter_content(html, ignore_cache=True)` 的形参是死的——L954 覆盖一切传参，改缓存行为只能构造器给 `ignore_cache=False`。
- BM25 版"查询"默认取页面自身元数据，无元数据时靠首个 >150 字 `<p>`（L156）——注释"50 characters"是残留。
- `extract_text_chunks` docstring 说返回二元组、实际四元组（L238）；`_deprecated_extract_text_chunks`（L274）是旧递归版尸体。
- `from crawl4ai.content_filter_strategy import PruningContentFilterLXML` 能成功是 PEP 562 的功劳（L1127-1138），删掉即 import 环。
- dynamic 阈值三条规则（L754-760）乘法叠加，最深可到 0.48×0.8×0.9≈0.35，调参先算链式下限。
- lxml 版 `_esc_len`（L82-85）算"转义后序列化长度"（加 &amp; 增量）而非"剔除实体后长度"（图谱摘要此处反了，以源码为准）。
