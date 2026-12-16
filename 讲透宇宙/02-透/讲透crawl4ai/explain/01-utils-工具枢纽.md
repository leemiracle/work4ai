# 01 · utils.py：被全库引用的公共工具枢纽

> 源码：`crawl4ai/utils.py`（3786 行）。行号锚基于 commit cae74b2 源码核实。

## 一、角色定位

图谱 L02「包入口与公共契约」成员。全库被 import 最多的模块——**22 个文件直接依赖它**：编排线（async_webcrawler）、深爬四模块（bfs/dfs/bff/filters）、内容线（content_filter/extraction/content_scraping）、基础设施（async_database/async_logger/cache_validator）、浏览器线（browser_manager/browser_profiler）直到 docker_client。自己只向 config.py/prompts.py/egress_policy.py/html2text/__version__ 六个方向输出 import（utils.py:1-40），却把整个仓库拉在身边，典型的「引力井」。内容六族：文本分块与清洗、HTML 处理与元数据抽取、URL 规范化族、LLM 调用底座、系统资源探测、爬虫周边服务（RobotsParser/HeadPeekr/链接评分）。读懂它等于拿到全库词汇表。

## 二、内部结构

**内容哈希与缓存指纹**。`generate_content_hash`（utils.py:2884）一行核心 `xxhash.xxh64(...)`——非密码学哈希里速度最优，被 async_database 用作落库去重键（2885 行还留着注释掉的 sha256，选型演进活化石）。`compute_head_fingerprint`（utils.py:2890）只对 `<head>` 的 8 类信号做指纹：`<title>` + 7 组 meta（utils.py:2913-2921），两组属性顺序的正则模板（2934-2937）兼容 meta 标签两种写法，`'|'.join` 后再过 xxh64——cache_validator 判「页面变了没有」就靠它，不 hash 全页省带宽省 CPU。

**LLM 调用底座**。`perform_completion_with_backoff`（utils.py:1785）：`base_delay=2, max_attempts=3, exponential_factor=2` 指数退避；关键设计是 **litellm 延迟 import**（utils.py:1812-1815 函数体内）+ `litellm.drop_params = True` 自动丢弃目标模型不支持的参数（注释点名 O-series/GPT-5 的 temperature）。异步版 `aperform_completion_with_backoff`（utils.py:1877）同构。默认 provider `openai/gpt-4o`（config.py:7）。

**URL 规范化族**。`normalize_url`（utils.py:2259）：urljoin 解析相对路径 → 剥跟踪参数（内置 `utm_*/gclid/fbclid/ref/ref_src` 集合，utils.py:2331-2333，可经 extra_drop_params 追加）→ query 排序输出确定性 URL。深爬另有 `normalize_url_for_deep_crawl`（2360）与快速版（2419）供 BFS 去重。

**系统资源探测**。`calculate_semaphore_count`（utils.py:577）：CPU 核数减半做 base、「每信号量 2GB 内存」算上限、取 min——arun_many 默认并发数来源。`get_true_available_memory_gb`（3670 附近）走 psutil 并对 macOS 特判，是 MemoryAdaptiveDispatcher 内存压力判定的输入。

**RobotsParser**（utils.py:282）：SQLite 缓存 `~/.crawl4ai/robots/robots_cache.db`（288-289），WAL 建表（295-304），`CACHE_TTL = 7 天`（284）；`_cache_rules`（323）md5 对比，内容没变不刷新 fetch_time。文件顶部有圈定版本域的 monkey patch：`sys.version_info < (3, 14)` 才给 `urllib.robotparser.RuleLine.applies_to` 打通配符补丁（64-67）——注释讲透 3.14 的 RFC 9309 语义：原生支持通配符后打补丁反而搞坏 Allow 覆盖权。配套 `_preserve_bare_query`（260）只对老版本把 `Disallow: /*?` 补成 `/*?*`。

**HeadPeekr**（utils.py:3070）：静态方法类，`fetch_head_section` 用 httpx 流式读响应，字节流里出现 `b"</head>"` 立即 break（3087-3090）——**只下头部就掐断连接**，默认 `timeout=0.3`。url_seeder 判死链、link_preview 抽 head 都复用这条轻量通道。

**链接内在评分**。`calculate_link_intrinsic_score`（utils.py:3390）纯函数无 DOM 访问：title>3 字 +1.0，class 含 nav/menu +1.5，含 ad/sponsor/track 减 1.0（3422-3430），输出 0-10 分供深爬 BFF 排链接预算。

**错误上下文**。`get_error_context`（utils.py:2991）：取异常最后一帧，linecache 拿前后各 5 行，错误行加 `→` 指针（3020-3023），返回 filename/line_no/function/code_context——注释明说比 inspect.getsourcelines 可靠，async_database 重试日志消费。

**optimize_html**（utils.py:3052）：lxml 遍历全部元素，属性值/文本/tail 超 `threshold=200` 一律截断——为 LLM schema 生成瘦身。

## 三、外部连接（图谱边）

imports 出边 6 条（config/prompts/egress_policy/html2text/__version__/content_scraping_strategy）。最后这条是**函数体级延迟 import**：`preprocess_html_for_schema` 里 `from .content_scraping_strategy import unwrap_orphaned_noscript`（utils.py:3141），注释写明对方也 import 本模块——互相需要，靠函数体内 import 打破环。imports 入边 22 条，最重消费者：async_webcrawler（缓存 hash/错误上下文）、extraction_strategy（分块/退避/embeddings）、content_scraping_strategy（链接评分/URL 规范化）、async_dispatcher 与深爬四模块（信号量/内存/URL）、cache_validator（head 指纹）。

## 四、数据流

一次 `arun` 里 utils 函数的串联顺序：①深爬/arun_many 启动时 `calculate_semaphore_count` 定并发；②抓取前 `RobotsParser.can_fetch`（命中 SQLite 则零网络）；③缓存路径 `compute_head_fingerprint` 判新鲜、写库路径 `generate_content_hash` 做去重键；④内容管线 `normalize_url` 清洗链接 → `extract_metadata_using_lxml`（1540）抽元数据 → `replace_inline_tags`（868）拍平内联标签；⑤配了抽取策略则 `merge_chunks_based_on_token_threshold`（2083）合块 → `perform_completion_with_backoff` 出结果 → `extract_xml_data`（1752）解析标签输出；⑥失败时 `get_error_context` 附源码上下文。旁路：url_seeder 播种走 HeadPeekr 0.3 秒判活。

## 五、设计决策

1. **速度优先选 xxhash 而非 sha256**——缓存指纹要「变了没有」不要抗碰撞。
2. **重依赖一律函数体延迟 import**（litellm/content_scraping_strategy）——utils 是最底层，顶层 import litellm 会让非 LLM 用户付安装+启动代价。
3. **monkey patch 圈定版本域**（<3.14 才打）——补丁自带失效条件的好范式。
4. **HeadPeekr 用字节级 `</head>` 探测掐断下载**——不解析 HTML，0.3 秒超时宁可漏不可慢。
5. **同步/异步成对提供**（perform/aperform、embeddings 双版，3554/3640）——同步版给策略基类的 ThreadPoolExecutor 并发模型用。

## 六、新人提示

- **clean_tokens（utils.py:2608）是 226 行启发式大杂烩**：noise 集合混着 `"ccp"`、箭头 `"↑"` 与英文停用词（2626-2639）——给 CosineStrategy/BM25 洗 token 够用，别指望语言学完备性。
- **`get_content_of_website`（932）/optimized 版（1186）是旧路径**：requests+BS4 传统整站抓取，主流程已不走，别往里加功能。
- **normalize_url 默认丢 fragment、剥 ref**：业务依赖 `#section` 锚点须显式 `keep_fragment=True`，否则深爬去重静默折叠不同锚点。
- **RobotsParser 缓存 7 天**：改了 robots.txt 要 `clear_cache()`（410）立即生效。
- **cosine_similarity（3651）函数体内重复 import numpy**——顶层已 import（35），无害冗余，别误以为 numpy 可选。
- **`preprocess_html_for_schema` 整段删 head/script/svg 等 12 类标签**（3150-3154）且截断一切长文本——只为 LLM 看 DOM 骨架生成 schema，不是通用清洗器。
