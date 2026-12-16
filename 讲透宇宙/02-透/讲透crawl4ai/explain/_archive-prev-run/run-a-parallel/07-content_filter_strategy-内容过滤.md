# 07 · content_filter_strategy —— 内容过滤三族与 lxml 懒加载环

> 勘误注记：任务书称 PEP 562 `__getattr__` 位于 L1136；源码核实函数体在 L1127-1138，其中 re-export 语句恰在 L1136（`content_filter_strategy.py:1127-1138`）。另发现两处源码级坑：①`extract_page_query` 注释写"50 characters"但代码判 `> 150`（L154-156）；②`LLMContentFilter.filter_content` 的 `ignore_cache` 形参在 L954 被无条件覆盖为 `self.ignore_cache`，传参无效。

## 1. 角色定位

一句话：把整页 HTML 剪成"只含正文的块列表"的策略族，产物喂给 DefaultMarkdownGenerator 生成 fit_markdown。

14 层图谱中位于**内容处理层**（scraping → markdown 生成之间）：`content_scraping_strategy` 产出 cleaned_html 后，`markdown_generation_strategy.py:232-235` 调 `content_filter.filter_content(input_html)` 得 filtered_html，再转 markdown。它不抓页面、不做抽取，只做"减法"。

## 2. 内部结构

单文件 1138 行 + lxml 变体 391 行，三级继承树：

- **RelevantContentFilter（ABC，L34）**：全族地基。`__init__`（L37-119）装共享资产——included_tags 41 白名单（L51-101）、excluded_tags 10 黑名单（L102-112）、`negative_patterns` 正则（L114-116，匹配 class/id 的 nav|ads|promo 标记）。唯一抽象方法 `filter_content`（L121-124）。
- **extract_page_query（L126-160）**：查询兜底链 title+h1 → meta → 首个超 150 字 `<p>`（L155-158），BM25 族的查询来源。
- **extract_text_chunks（L162-272）**：迭代式 DFS（deque 栈 L225-259），内嵌 `should_break_chunk`（L218-222）判块级断点；比 `_deprecated_extract_text_chunks`（L274-319）新一代。
- **is_excluded（L321-328）/ clean_element（L330-379）**：黑名单+负向正则排除 / 递归 render_tag（L349）剥属性重建 HTML。

三族实现：

- **BM25ContentFilter（L382-539）**：检索式。snowballstemmer 词干化（L439）、clean_tokens 停用词清洗（L505-506）、`BM25Okapi.get_scores` 打分（L508-509）、priority_tags 加权（L426-438，h1×5.0）、过阈值后**按文档序重排**（L529）再去重（L531-537）。
- **PruningContentFilter（L542-819）**：剪树。`_prune_tree`（L715-769）算五指标复合分（text_density 0.4/link_density 0.2/tag_weight 0.2/class_id 0.1/text_length 0.1，L629-635），低于阈值 decompose；threshold_type fixed/dynamic（L747-762）。**已废弃**：直接实例化触发 DeprecationWarning（L591-600，官方称 lxml 版 ~10x faster）。
- **LLMContentFilter（L822-1124）**：指令式改写。`_UNWANTED_PROPS`（L842-847）+ `__setattr__` 用 `inspect.signature(self.__init__)` 拦截废弃参数（L908-917）；filter_content（L935-1105）先查 `~/.crawl4ai/llm_cache/content_filter/` MD5 缓存（L948-951），ThreadPoolExecutor 4 并发（L987）调 LLM，prompt 用 PROMPT_FILTER_CONTENT 模板填 `{HTML}/{REQUEST}`（L1003-1005），`extract_xml_data(["content"])` 解包（L1068-1070）。

**PEP 562 懒加载（L1127-1138）**：模块级 `__getattr__` 只在访问 `PruningContentFilterLXML` 时才 import lxml 变体（L1136）。破的是 import 环：lxml 变体要继承本模块的 PruningContentFilter（`content_filter_strategy_lxml.py:58`），顶层反向 import 即死循环；lazy 属性让 `from crawl4ai.content_filter_strategy import PruningContentFilterLXML` 合法。

**PruningContentFilterLXML（`content_filter_strategy_lxml.py:122`）**：双引擎同构教科书。docstring（L1-48）写透动机：bs4 版每节点 `get_text`+`encode_contents` 遍历整棵子树，O(N×平均子树)，6000 卡片页 2.1s；lxml 版 `_compute_metrics`（L217-292）单趟自底向上缓存进 slotted `_NodeMetrics`（L88-119），O(N)。保真细节：per-fragment stripping 复刻 decompose 语义（L167-178）；`huge_tree=True` 解除 libxml2 256 层深度上限（L73）；连"class_id 恒零贡献"怪癖都 1:1 复刻（L371-375）。

## 3. 外部连接（图谱边对照）

图谱中本模块出边 6 条 imports（async_logger/config/models/prompts/types/utils），lxml 变体被一对边夹住：`content_filter_strategy_lxml.py -> content_filter_strategy.py | imports`（继承正向）+ `content_filter_strategy.py -> content_filter_strategy_lxml.py | depends_on`（懒加载反向，即 PEP 562 那条）。唯一运行时消费方是 `markdown_generation_strategy.py -> content_filter_strategy.py | imports` 与 `DefaultMarkdownGenerator -> RelevantContentFilter | calls`。另有三条 inherits 边 + 六条 LLM 族→utils 调用边（get_home_folder/merge_chunks/escape_json_string/sanitize_html/perform_completion_with_backoff/extract_xml_data）。包出口 `__init__.py:39-45` 双路导出——bs4 三类直接 import，lxml 类单独从变体模块 import（`__init__.py:45`）。

## 4. 数据流（一次典型调用）

以"抓新闻页只要正文"为例：

1. `arun(url)` → scraper 产出 cleaned_html；
2. `CrawlerRunConfig.content_filter = PruningContentFilterLXML(threshold=0.48)` 进 run config（async_configs.py:137 类型名清单）；
3. `DefaultMarkdownGenerator.generate_markdown`（markdown_generation_strategy.py:232-235）调 `filter_content`；
4. LXML 版：document_fromstring → `_compute_metrics` 缓存 → strip 注释/黑名单 → `_should_remove` 自上而下 drop_tree → 存活块 tostring 输出；
5. filtered_html → html2text → `result.markdown.fit_markdown`。

LLM 族第 4 步换成：查缓存 → 分块 → 4 线程 LLM 改写 → 解包 → 回写缓存。

## 5. 设计决策

- **PEP 562 vs 顶层 import**：拆公共基类到第三模块要动 API 面；`__getattr__` 零成本保两个 import 路径合法，代价是静态分析看不见导出。
- **五指标复合分**：单一 text_density 会被长导航栏骗过；link/tag 补特征、log(text_len) 抑制超长块霸权。class_id 恒零是历史 bug 的保真复刻——lxml 版宁可抄 bug 也要输出一致（迁移友好优先于修 bug）。
- **BM25 先按分过滤再按文档序重排（L529）**：分数只管过阈值，阅读序还原页面结构——检索与阅读组件解耦。
- **LLM 族默认 ignore_cache=True（L860/L954）**：陈旧缓存掩盖 instruction 变化；但方法形参被覆盖属半成品接口（见勘误）。
- **vs readability/trafilatura**：自研价值在 query-aware（BM25/LLM 都吃 user_query）与 LLM 指令可控。

## 6. 新人提示

- **选型**：默认 PruningContentFilterLXML；按 query 挑段用 BM25；指令式改写用 LLM。bs4 版 Pruning 别再直接用。
- **保真缺口**：bs4 版支持 preserve_classes/preserve_tags 白名单（L570-571、L705-713），LXML 版构造器没有这两参（content_filter_strategy_lxml.py:131-146）——自称 drop-in（L123-125）但迁移会静默丢 preserve 语义。
- 阈值：fixed 默认 0.48 偏保守；噪音重的站试 dynamic（L749-762）。
- LLMContentFilter 必传 llm_config，否则首个 logger.info 就 AttributeError（L943）。
- `from crawl4ai.content_filter_strategy import PruningContentFilterLXML` 能工作靠 L1127 的 `__getattr__`，别以为是顶层 import——静态分析工具同样看不见它。
