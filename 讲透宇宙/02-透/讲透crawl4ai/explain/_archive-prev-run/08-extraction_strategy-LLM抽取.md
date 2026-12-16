# 08 · extraction_strategy —— 十策略两级继承树与 LLM 抽取

> 勘误注记：①任务书"torch/sklearn 函数体延迟 import"口径核实——**numpy/bs4/lxml 是顶层 import**（extraction_strategy.py:44-47），延迟的只是重依赖 torch（L351）/sklearn（L300）/scipy（L401-402），NOTES-DIGEST 表述准确、任务书转述有放大；②CosineStrategy `__init__` 内 torch import 是**注释掉的死代码**（L231-232），真 torch 调用在 get_embeddings（L351）；③`__setattr__` 的拦截语义是"非默认值才报错"——`__init__` 尾部 L624-627 仍会把四个废弃参数存进实例（值=默认时放行）。

## 1. 角色定位

一句话：把"已抓到的页面内容"变成结构化 JSON 的策略族——从零成本正则到 LLM 指令抽取全覆盖，是 crawl4ai"AI 友好"定位的核心兑现层。

14 层图谱中位于**内容处理层的下游**：markdown/filter 决定"读什么"，extraction 决定"抽出什么"。消费入口在 `async_webcrawler.py:909-950`——aprun 流程末段按 `input_format` 选内容形态（L916）、html 族强制 IdentityChunking（L929-931）、优先 `arun` 异步路径（L939-940）。

## 2. 内部结构

2827 行，10 个类两级继承树：

**ExtractionStrategy（ABC，L86-146）**：契约三件——`extract`（@abstractmethod，L105-114）+ `run`（默认 ThreadPoolExecutor 并行 sections，L116-132）+ `arun`（默认 to_thread 包装，L134-146，子类可覆写真异步）。`input_format` 三值 markdown/html/fit_markdown 是全族公共旋钮。

**五个直接子类：**

- **NoExtractionStrategy（L149）**：空实现哨兵。async_webcrawler L912 isinstance 检查它来短路抽取段。
- **CosineStrategy（L172-531）**：语义聚类。`__init__`（L193-277）全族最重：get_device+calculate_batch_size（L230-234，经 model_loader 间接拉 torch）、load_HF_embedding_model("all-MiniLM-L6-v2")（L245-247）、load_text_multilabel_classifier（L269）。**冷启动关键在 model_loader**：torch/transformers 全在 model_loader 函数体内延迟，import 本模块不拉 ML 栈，实例化才拉。sklearn（L300）、torch.no_grad（L351-368）、scipy linkage/fcluster（L401-402）全是局部 import。流水线：filter_documents_embeddings（L279）→ get_embeddings（L335）→ hierarchical_clustering（L390）→ extract（L440）。
- **LLMExtractionStrategy（L533-1041）**：旗舰。`_UNWANTED_PROPS` 四键弃用表（L550-555）+ `__setattr__`（L630-639）：每次赋值 `inspect.signature(self.__init__)` 自省，非默认值即抛 AttributeError 引导迁移 LLMConfig——运行期动态自省，加新废弃参数只改字典。无 llm_config 时 fallback 环境变量默认 provider（L602-606）。extract（L641-773）按 extraction_type 分 block/schema 两路；run（L786-1019）分块→并发→合并；show_usage（L1020）打 token 账单。
- **JsonElementExtractionStrategy（L1043-1988）**：schema 驱动模板方法。extract（L1088-1130）骨架：`_parse_html` → `_get_base_elements(schema["baseSelector"])` → 逐字段 `_extract_item`。七个抽象方法（L1134-1177 区）构成后端适配器接口。**generate_schema 三路桥（L1691-1761）**：同步 staticmethod 探测事件循环——无环直接 `asyncio.run`（L1755-1756）；有环则 `ThreadPoolExecutor(max_workers=1)` 新线程 `asyncio.run`（L1757-1761）。真身 agenerate_schema（L1764 起）：可多 URL 抓取（L1828 延迟 import AsyncWebCrawler）、validate=True 进校验-反馈-精修循环（`_validate_schema` L1366 + `_build_feedback_message` L1498；baseSelector 零命中时 `_get_top_level_structure` L58 把前 3 层标签轮廓喂回 LLM）。
- **RegexExtractionStrategy（L2558-末尾）**：零依赖族。内嵌 IntFlag `_B` 21 模式位（L2573-2600）+ ALL 位或 + NOTHING（L2625）；别名表转驼峰（L2602-2623）；DEFAULT_PATTERNS 22 条正则（L2629-2658）；extract 输出 `{url,label,value,span}`（L2713-2730）。generate_pattern（L2744）是唯一碰 LLM 的入口——抽取纯 Python。

**四个 Json 后端（三级层）：**

- **JsonCssExtractionStrategy（L1989）**：bs4+lxml 解析（L2017），`_resolve_source` 支持 `+tag.class` 兄弟语法（L2036-2049）。
- **JsonLxmlExtractionStrategy（L2051）**：性能旗舰。三缓存 selector/xpath/result（L2055-2057）；`_create_selector_function`（L2109）CSS 编译 XPath 返回闭包缓存；`_optimize_selector`（L2086）长选择器只留最特异段（L2099-2102）；`_clear_caches`（L2332）。
- **JsonLxmlExtractionStrategy_naive（L2337）**：无结果缓存的朴素版。
- **JsonXPathExtractionStrategy（L2449）**：原生 XPath 后端；`_basic_css_to_xpath`（L2488）是简化手写转换（`>` 拼 `/`、空格拼 `//`）——复杂 CSS 失真。

## 3. 外部连接（图谱边对照）

- imports 出边 6 条：config/models/prompts/types/utils/model_loader（后三条是 `import *` 平铺——L18/L29/L33，兼容旧 API）。
- depends_on 出边 2 条：async_webcrawler（L1828）、async_configs——函数体延迟导入的弱依赖，与顶层 imports 形成"强/弱"两档。
- 调用边 16 条：utils 七件+create_llm_config+TokenUsage+model_loader 四件。
- 反向消费：async_webcrawler.py:25-26 `import *`+具名 NoExtractionStrategy；L916 读 input_format、L939-940 调 arun。prompts 五常量消费于 L9。

## 4. 数据流（一次典型调用）

以"抽商品列表"（JsonCss）为例：

1. `CrawlerRunConfig(extraction_strategy=JsonCssExtractionStrategy(schema))`；
2. arun 完成 → L909 条件门 → input_format="html"（构造强制，L2012-2013）→ IdentityChunking 不切分；
3. `arun(url, [html])` → extract：解析 → baseSelector 圈卡片 → `_extract_single_field` → `_apply_transform` → `_compute_field`；
4. 结果进 `CrawlResult.extracted_content`。

schema 没人写？`generate_schema(url=..., query=...)`：LLM 产 schema → validate 回环 → 直喂 JsonCss。

## 5. 设计决策

- **run 默认并发、arun 默认 to_thread**：子类实现纯 extract 即自动获得两种并发；LLM 类覆写 arun 真异步，Json 类留默认（CPU 密集线程池更合适）。
- **`__setattr__` 用 inspect 而非 property**：一个钩子管全表，"默认值放行"让 `__init__` 的 `self.provider = provider`（L624）不必特判；代价是每次 setattr 重算 signature 的微小开销。
- **generate_schema 三路桥**：环内再 asyncio.run 会 RuntimeError；新线程独立环是唯一不阻塞原环的解，max_workers=1 防资源放大。
- **JsonLxml 三层缓存**：CSS→XPath 编译贵而同 schema 反复执行是常态；result_cache 按 element id+selector 复用，`_clear_caches` 给出口。
- **vs instructor 等 LLM 结构化库**：差异化是 schema 可 LLM 生成后**脱离 LLM 复用**（Json 后端零 token），LLM 只在造 schema 时付费。

## 6. 新人提示

- **选型阶梯**：正则→Regex（零成本）；结构稳定→JsonCss/JsonLxml（schema 复用）；结构多变→LLM；语义聚类→Cosine（构造即加载 MiniLM+分类器，冷启动数十秒）。
- JsonXPath 的 CSS 转换是简化版（L2488-2496），复杂选择器直接写 XPath；JsonLxml 砍前缀优化（L2099-2102）在同名 class 陷阱时关掉。
- `generate_schema(url=...)` 会真起 AsyncWebCrawler（L1828），内存敏感环境传 html=。
- schema 参数传入强制 extraction_type="schema"（L610-611）。
- 废弃参数传非默认值立刻 AttributeError（L636-637），文案 "LlMConfig" 拼写是源码原文（L552）。
- `from .utils import *`（L18）让命名空间混入 utils 全部符号，见陌生函数先查 utils.py。
