# 06 · extraction_strategy.py：十策略抽取族与 LLM 通道

> 源码：`crawl4ai/extraction_strategy.py`（2827 行）。锚基于 commit cae74b2 源码核实。

## 一、角色定位

图谱 **L10「LLM 抽取与提示词」** 主文件（同层 prompts.py/model_loader.py），tour step-10「LLM 抽取策略族与提示词弹药」。流水线末端接棒：aprocess_html 按它的 `input_format` 选内容切块后调 run/arun。出边 6 条，入边 3 条（__init__/async_configs/async_webcrawler）——async_configs 引它是为了反序列化白名单，**新增策略类必须同步登记进 ALLOWED_DESERIALIZE_TYPES 否则 Docker 路径静默不可用**。十类全景：ExtractionStrategy（ABC）→ NoExtractionStrategy（直通）/ CosineStrategy（BERT 聚类）/ LLMExtractionStrategy / JsonElementExtractionStrategy（模板方法基类）→ JsonCss/JsonLxml/JsonLxml_naive/JsonXPath 四后端 / RegexExtractionStrategy。

## 二、内部结构

**基类（86-148）**：`__init__` 记 input_format（默认 markdown）、DEL 分隔符 `<|DEL|>`。`run`（116-133）默认 ThreadPoolExecutor 并发跑各 section——**继承即得并行**；`arun`（134-148）默认 `to_thread(run)`，子类可覆写成真异步（LLM 策略就这么干）。

**LLMExtractionStrategy（533-1042）**——最重的类。构造（556-576）：llm_config/instruction/schema/extraction_type/chunk_token_threshold/overlap_rate + 四个**保留签名但已废弃**的 provider/api_token/base_url/api_base；llm_config 缺省用环境变量造默认 gpt-4o 配置（598-603）；给 schema 自动切 schema 模式；`apply_chunking=False` 把阈值抬到 1e9——**用不可能的阈值关掉切块**。`__setattr__` 拦截器（630-639）是任务书点名的机制：`_UNWANTED_PROPS` 表（550-555）列四个废弃属性→迁移指引，每次赋值 `inspect.signature(self.__init__)` 取参签名，**值不等于签名默认值才抛** AttributeError（636-637）——构造照抄默认值放行、运行期改值立刻拦截。`extract`（641-772）：变量表 {URL, HTML(escape+sanitize)} → 按 instruction/schema 选四个 PROMPT_EXTRACT_* 模板（657-667）→ replace 展开 → `perform_completion_with_backoff`（677-685）→ TokenUsage 记账。`run`（786-842）先 `_merge` 合块带 overlap，再按 provider 分流：`groq/` 串行+每块 sleep 0.5s（801-808），其余 4 线程并行。异步 aextract/arun（843-1019）走 aperform 版，**无 groq 特判**。`show_usage`（1020）打 token 账单。

**CosineStrategy（172-532）**：语义过滤。构造（193-278）就加载两模型——`load_HF_embedding_model`（默认 all-MiniLM-L6-v2）与 reuters 多标签分类器（250-252）。**torch 是函数体级延迟 import**（get_embeddings 内 351 行，与 231 行被注释的顶层 import 对照）——**torch 冷启动推迟到第一次算嵌入**。嵌入计算（335-389）：批量 tokenize → 上 device → `no_grad()` 前向 → 平均池化（367-371）。`hierarchical_clustering`（390-414）用 scipy 按 max_dist=0.2（ward）切语义簇，按词数过滤取 top_k。构造函数留着大片注释掉的历史路径——选型化石层。

**JsonElementExtractionStrategy（1043-1988）**：模板方法。schema 结构 `{baseSelector, baseFields[], fields[]}`，字段可带 selector/type/transform/computed。`extract` 模板（1088-1132）：`_parse_html` → `_get_base_elements` → 逐基元素抽字段。**五个抽象原语**留给子类。`run`（1310-1331）先 `DEL.join(sections)` 再整体 extract——**HTML 系策略无视切块**。schema 校验（1366-1497）产反馈消息配合 `_get_top_level_structure`（58-84，DOM 骨架）喂 LLM 修 schema；`generate_schema/agenerate_schema`（1692/1764）无 schema 时用 LLM 从「骨架+查询」反推。

**四后端**。`JsonCssExtractionStrategy`（1989-2050，最薄）：BS4+lxml parser（2017），`element.select()` 完事；`_resolve_source` 处理 `+sibling` 语法（2036-2049）。`JsonLxmlExtractionStrategy`（2051-2336）性能担当——CSS 编译成 XPath 存 `_xpath_cache`（2109+），选择四级降级（直接→上下文敏感改写→nth-child→class/id 回退），`_optimize_selector`（2086-2107）超 3 段只留最 specific 段，use_caching 再加结果缓存。`JsonLxmlExtractionStrategy_naive`（2337）：同后端无优化，**专职性能对照**。`JsonXPathExtractionStrategy`（2449-2557）：按 XPath 解释，`_css_to_xpath`（2482-2488）翻译兜底。

**RegexExtractionStrategy（2558-2827）**：零依赖快路径。内置模式以 **IntFlag `_B`**（2578-2607）暴露 21 个位标志（EMAIL/URL/IPV4/IPV6/UUID/CURRENCY/DATE_ISO/IBAN/CREDIT_CARD/…），`All` 全 OR，类属性别名（2610-2631）让调用方组合 `Email | IBAN`；DEFAULT_PATTERNS（2636+）是 label→编译正则目录，extract 输出 `{url,label,value,span}` 带**位置**；`generate_pattern()` 用 LLM 从自然语言造正则；`_sanitize_schema` 清洗 LLM 生成 schema 里的正则。

## 三、外部连接（图谱边）

出边 6：prompts.py（PROMPT_EXTRACT_* 模板弹药）、model_loader.py（load_HF_embedding_model/load_text_multilabel_classifier/get_device——**torch/transformers 的唯一合法入口**，本文件不顶层 import）、utils.py（sanitize/退避补全/分块族）、models.py（TokenUsage）、types.py、config.py。入边 3：__init__/async_configs/async_webcrawler。

## 四、数据流

aprocess_html 抽取段：按 input_format 五键选内容 → IdentityChunking（HTML 系）或 chunking_strategy（文本系）切块 → arun 或 to_thread(run)。LLM 路径：_merge 合块+overlap →（groq 串行 / 其余 4 线程）→ 模板展开 → litellm 退避补全 → 解析 XML 标签或多 JSON → TokenUsage 累计 → JSON dumps 返回。Json 系：DEL join → _parse_html → baseSelector 定位 → 字段抽取 → list[dict]。Cosine：分句 → 批量嵌入（延迟 torch）→ 层次聚类 → 簇过滤。

## 五、设计决策

1. **模板方法切「流程」与「后端」**：JsonElement 固化流程，四后端只写五个原语——新增解析器成本 61 行级别。
2. **并行下沉基类、特化留给子类**：默认线程池、LLM 覆写（groq 限速感知）、Json 覆写为合并单次——三种并发模型对应三种负载本质。
3. **废弃参数 __setattr__ 运行期拦截而非构造期拒绝**：老代码还能跑，改值才报错并给迁移指引——兼容与纠正兼得。
4. **torch 延迟 import + model_loader 收口**：纯 CSS/正则用户永不付 torch 冷启动（首次 Cosine 构造仍要付）。
5. **naive 实现保留在生产代码**（2337）：性能对照组常驻，基准可复现。
6. **Regex 用 IntFlag 位标志**：组合零成本，且 UNTRUSTED 白名单天然可校验（custom 正则禁、内置 21 模式全放行，async_configs.py:241-243）。

## 六、新人提示

- **坑：`__setattr__` 的 `value is not default` 恒等判断**（636）——内容相同但对象不同的值会因字符串驻留偶发放行/拦截不一致；给废弃参数传非默认值必炸 AttributeError，报错文案即迁移指引。
- **Json 系构造强制 `input_format="html"`**（2013）：你配的 markdown 被覆写，链路自动改用 IdentityChunking——手工调 chunking_strategy 无效。
- **CosineStrategy 构造以十秒计**（HF 模型+分类器双加载）：放进 arun_many 每 URL config 会灾难性重复加载，应模块级单例；torch 在 get_embeddings 里 import（351），首次 extract 有抖动。
- **groq 特判只覆盖同步 run**（799-808）：异步 arun 无 0.5s 限速，groq 用户走 async 仍撞限流——文档没写的坑。
- **`+sibling` 语法只在 JsonCss 后端实现**（2036-2049）：JsonLxml/XPath 遇 `+` 前缀 source 静默返回 None——跨后端迁移 schema 先查此特性。
- **span 是字符偏移**：基于 extract 输入文本（可能是 markdown）而非原始 HTML，高亮对齐注意。
- **TokenUsage 只有 LLM 策略记账**：show_usage 对 JsonCss 无意义，混合 pipeline 成本核算别混比。
