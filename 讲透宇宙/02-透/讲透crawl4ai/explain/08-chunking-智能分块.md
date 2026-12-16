# 08 · chunking_strategy —— 七族分块器与抽取管线的接缝

> 勘误注记（源码核实）：①任务书写"Regex/Semantic/NLP/主题"四族——**SemanticChunking 在本版代码中不存在**（全仓 grep 零命中），它是 0.4.x 时代住在 extraction_strategy.py 的旧类，现行 chunking_strategy.py 实有**七族**：Identity/Regex/NlpSentence/TopicSegmentation/FixedLengthWord/SlidingWindow/OverlappingWindow；②`TopicSegmentationChunking.extract_keywords` 有拼写 bug：chunking_strategy.py:122 写 `nl.toknize.word_tokenize`（toknize），一调用即 AttributeError，连带 `chunk_with_topics`（L135-142）也是死的；③`SlidingWindowChunking.chunk` 的收尾块依赖循环变量 `i`（L208）——窗口小于词数时才执行到此处，语法合法但风格脆弱。

## 1. 角色定位

图谱 L09「内容过滤与智能分块」的第三块拼图。分块器不做内容取舍（那是 content_filter 的事），只决定"文本以什么粒度进入抽取策略"：`async_webcrawler.py` 在调用 extraction_strategy 前先把选定格式的文本切成 `sections`（async_webcrawler.py:941），再把 sections 整体作为"html"参数递给抽取策略（L944-951）。文件仅 255 行、7 个策略类、零第三方顶层依赖（nltk 全部延迟导入），是仓里少见的"纯函数族"模块——每个策略都是无状态对象，`chunk(text) -> list` 幂等。

## 2. 内部结构

- **ChunkingStrategy**（L8-24）：ABC，唯一抽象方法 `chunk`。
- **IdentityChunking**（L28-34）：`f(x) = [x]`，一行实现；真实用途是 HTML 族输入的"占位分块"（见数据流）。
- **RegexChunking**（L38-61）：默认模式 `[r"\n\n"]`（L51）按空行切；多模式按声明顺序**串行再切**（L54-61）——前一个模式切出的每段再被下一个模式细分，等效于合取细化。
- **NlpSentenceChunking**（L65-88）：构造器调 `load_nltk_punkt()`（L74，model_loader.py:177-184，find 失败才 download "punkt"）；`chunk` 内部才 `from nltk.tokenize import sent_tokenize`（L83）延迟导入，L78-82 留有一段被注释的正则分句方案尸体。
- **TopicSegmentationChunking**（L92-142）：nltk `TextTilingTokenizer` 做主题边界（L110/L115）；`extract_keywords`（L118-133）本应分词去停用词后按 Counter 取 top-N，但 L122 拼写错误使其不可调用；`chunk_with_topics`（L135-142）给每段配关键词元组——依赖上一方法，同样死亡。
- **FixedLengthWordChunking**（L146-170）：`text.split()` 后按 `chunk_size`（默认 100 词，L156）等分拼接。
- **SlidingWindowChunking**（L174-211）：`window_size=100, step=50`（L184）；词数不足窗口直接整段返回（L200-201）；滑窗循环后若尾部未对齐补最后 window 个词（L208-209）。
- **OverlappingWindowChunking**（L214-255）：`window_size=1000, overlap=100`（L225），while 循环 `start = end - overlap` 回退（L245-253）——与 Sliding 的区别是"步长=窗口-重叠"的显式重叠语义，专为"跨块保上下文"设计。

## 3. 外部连接（图谱边）

- **配置侧**：`async_configs.py` 顶层只 import `ChunkingStrategy, RegexChunking`（L23）；`CrawlerRunConfig.chunking_strategy` 默认 `RegexChunking()`（L1855），`__post_init__` 做 isinstance 校验（L2117-2121）、None 回填默认（L2138-2139），序列化字典带出（L2369）。
- **消费侧**：`async_webcrawler.py` `from .chunking_strategy import *` 加显式 IdentityChunking（L22-23）；主消费点在 `aprocess_html` 尾部（L927-941）。
- **包出口**：`__init__.py` 只导出 `ChunkingStrategy, RegexChunking` 两个名字（L31）——其余五类要用必须走模块全路径，这是有意的"默认够用"裁剪。
- **间接**：CosineStrategy（extraction_strategy.py:451-456）把传入的 sections 列表当语料，先按自定义 `DEL` 连接失败再退回 `"\n\n"` 切——分块结果在抽取侧还会被二次切分。

## 4. 数据流

`aprocess_html` 抽取段（async_webcrawler.py:925-951）：content 按六种 `content_format`（markdown/html/fit_html/cleaned_html/fit_markdown/…）从字典取值（L927-933）→ **HTML 族（html/cleaned_html/fit_html）强制换 IdentityChunking**（L936-940），避免对原始 HTML 做文本切分 → 其余格式用 `config.chunking_strategy` → `sections = chunking.chunk(content)`（L941）→ 抽取策略优先 `arun`（L944-946），无则 `asyncio.to_thread` 包装同步 `run`（L949-951）→ 结果 json.dumps 挂到 `extracted_content`（L953-955）。换言之分块器的输出类型是 `List[str]`，但下游把它整体当作一个参数收——契约在边界处"整包交接"。

## 5. 设计决策

1. **HTML 免切分的防御式特判**（L936-940）：正则/NLP 分块对标签文本做句子切分会切出畸形片段，IdentityChunking 保底——用最笨的分块器换正确性。
2. **依赖全部延迟**：nltk 只在构造/调用时导入（L74/L83/L108/L120），让"只想要正则分块"的用户不必装 nltk 全家桶；`load_nltk_punkt` 的 find→download 兜底（model_loader.py:181-183）把首次运行的网络需求压到最小。
3. **七族共用一个无状态契约**：没有上下文、没有游标，重复调用同一文本结果一致——这让配置对象可以随意复用与序列化（async_configs.py:2369 直接进 dict）。
4. **默认即 RegexChunking**：空行切分对 markdown 正文最接近"段落"语义，也是开销最小的选择；用户升级到 NLP/主题族的代价只是换一个类名。

## 6. 新人提示

- 想要"语义分块"请直接用抽取策略族的 CosineStrategy/语义聚类（extraction_strategy.py 内），本模块没有 SemanticChunking——文档若提到它，说的是历史版本。
- `NlpSentenceChunking` 构造即触发 punkt 检查（L74），离线环境没缓存会在 import 后第一次实例化时尝试联网下载。
- `chunk_with_topics` 与 `extract_keywords` 是坏的（L122 toknize 拼写）——上游若调它们会 AttributeError，别把这两个方法当可用 API 写进集成代码。
- RegexChunking 多模式是"逐模式细分"不是"任一模式命中"：`["\\n\\n", "\\n"]` 会把段落再切成行；只想多选一切分请用一个带 `|` 的模式。
- OverlappingWindowChunking 的 overlap 必须小于 window_size，否则 `start` 不前进会死循环（L245-253 无防御断言）。
- 分块结果的"块序"会被下游排序打乱（Cosine 聚类按标签重组），不要指望 sections 顺序等价于文档顺序进入 LLM。
