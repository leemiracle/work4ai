# 04 · transformer 栈：24 步文档加工流水线

## 角色定位

`apps/api/src/scraper/scrapeURL/transformers/index.ts`（680 行）是引擎产出与 API 响应之间的**加工车间**。引擎（第 02/03 篇）交上来的是"生肉"——`rawHtml`、引擎自产的 markdown、screenshot、actions 产物；transformer 栈按固定顺序把它加工成成品 Document：清洗后的 html、标准 markdown、链接/图片列表、元数据、LLM 抽取的 JSON、摘要、diff、音视频等。入口 `executeTransformers`（`index.ts:649`）由 scrapeURL Loop 在胜出引擎确定后调用（`scrapeURL/index.ts:1292`），遍历 `transformerStack` 数组逐个执行。`Transformer` 类型签名极简（`index.ts:36-39`）：`(meta, document) => document`——一个纯文档变换函数，输入输出同型，这让顺序编排成为可能。

## 内部结构

**栈定义即真源**（`index.ts:622-648`）：`transformerStack` 数组按序 24 个条目（22 常驻 + 2 条件展开）。顺序本身就是语义：派生在前、投递居中、LLM 在后、收尾兜底。`index.ts:621` 留着 `// TODO: allow some of these to run in parallel`——目前纯串行，这是理解抓取延迟的关键线索。

按职责分七组（行号为定义处）：

**HTML 派生组**：`deriveHTMLFromRawHTML`（`index.ts:57`，rawHtml 经 `htmlTransform` 清洗成 html——不清洗的元素在这里剔除）；`deriveMarkdownFromHTML`（`index.ts:87`，html 转 markdown，是栈里逻辑最重的一个：先判定是否需要 markdown——markdown/changeTracking/json/summary/question/highlights/query/redactPII/checkPromptInjection/onlyCleanContent 任一为真才做，`:100-131`；引擎已产 markdown 则跳过，`:134-140`；Content-Type 特例——application/json 直接裹 fence（`:139-142`），text/plain 原样透传防转义破坏 URL 下划线，`:146-151`；onlyMainContent 挖空时回退全页重转，`:166-189`）；`deriveMetadataFromRawHTML`（`index.ts:40`）；`deriveLinksFromHTML`（`index.ts:199`）；`deriveImagesFromHTML`（`index.ts:281`）。前两个有"out of order"防御：`rawHtml/html` 未定义直接抛错（`:60-64`、`:91-95`）——顺序错了立刻炸而不是静默产出空文档。

**安全与清理组**：`performCleanContent`（llmExtract.ts:1212，LLM 辅助的内容清理）、`performRedactPII`（`redactPII.ts:6`，PII 脱敏——注意它排在 markdown 派生之后，因为脱敏 span 是 markdown 字符偏移）、`performPromptInjectionGuard`（`promptInjectionGuard.ts:7`，提示注入检测）、`removeBase64Images`（`removeBase64Images.ts:6`，收尾前剥离内联 base64 图防响应膨胀——注意它在 LLM 组**之后**，先让抽取看见完整内容再瘦身）。

**品牌组**：`deriveBrandingFromActions`（`index.ts:305`）从 actions 截图推导 logo 等 brand 资产。

**数据补充组**：`fetchProduct`（`product.ts:7`）、`fetchMenu`（`menu.ts:7`）、`fetchAudio`（`audio.ts:43`）、`fetchVideo`（`video.ts:201`）——按请求选项触发的外部增强。

**索引投递组（两个条件槽）**：`useIndex` 为真时插入 `sendDocumentToIndex`（`index.ts:634`，实现在 `engines/index/index.ts:56`，把文档写进 URL 索引供下次 cache 命中）；`useSearchIndex` 为真时插 `sendDocumentToSearchIndex`（`index.ts:635`，`sendToSearchIndex.ts:90`，供实时搜索）。两个开关来自 `services/index.ts:169/172`。**位置讲究**：投递排在 LLM 组之前——索引收录的是原始 markdown，不含 LLM 派生字段（那些不该被缓存复用）。

**LLM 与结构化组**：`performLLMExtract`（`llmExtract.ts:1000`，json format 的 LLM 抽取，配套 `isTruncatedJson`@172、`trimToTokenLimit`@210、`calculateCost`@331）；`performDeterministicJson`（`deterministicJson.ts:163`，deterministicJson format——不问 LLM，而是让模型生成代码送远程沙箱执行 `CODE_SANDBOX_URL`（`deterministicJson.ts:12/199`），同样产出 document.json 但确定可复现）；`performSummary`（`llmExtract.ts:1367`）；`performQuery`（`query.ts:380`，对页面内容做 RAG 式问答）；`performAttributes`（`performAttributes.ts:9`）；`performAgent`（`agent.ts:9`，agent format 的页面级代理执行）。

**差异与收尾**：`deriveDiff`（`diff.ts:76`，changeTracking format——与上次抓取比对，读 Bigtable change-tracking store，见第 06 篇）；`coerceFieldsToFormats`（`index.ts:345`，最后统一裁剪：请求没要的字段删掉、changeTracking 未指定 json 模式时移除其 json 字段（`:590-599`）、actions 四类产物全空则整体删除（`:601-618`））。

**执行器两个早退捷径**（`index.ts:654-662`）：sitemap 团队只做索引投递+收尾（不给 sitemap 爬虫跑 LLM）；`rawBase64` 格式直接跳过整条栈——调用方要的就是原始字节，任何加工都是浪费。

## 外部连接

上游：`scrapeURL/index.ts:1292` 唯一调用方。下游消费系统：URL 索引（`engines/index/index.ts:56`）、搜索索引（`sendToSearchIndex.ts:90`）、Bigtable change-tracking（`diff.ts:76` 内部）、远程代码沙箱（`deterministicJson.ts:199`）、LLM 网关（llmExtract 的 generateCompletions）。横向依赖 `lib/html-to-markdown` 的 `parseMarkdown`（可路由到 Go 微服务）、`lib/removeUnwantedElements` 的 `htmlTransform`、branding 库（`lib/branding/transformer.ts` 导入自 `index.ts:33`）。`indexerQueue`（`index.ts:34`）异步化索引写入避免阻塞栈。

## 数据流

Document 在栈里单向流动、逐步增肥再瘦身：进栈时只有引擎产出（rawHtml/markdown/screenshot）；前段派生补 html/标准 markdown/links/images/metadata；中段安全处理改写内容（PII 脱敏直接修改 markdown 文本）；投递段把快照送给两个索引；LLM 段按请求的 formats 按需补 json/summary/query 答案；收尾 `coerceFieldsToFormats` 按 formats 白名单裁掉一切没请求的字段。每步的执行时长被记进 `executions` 数组（`index.ts:666-674`），debug 日志一行可看全程耗时分布——排查"为什么这个请求慢"的第一入口。meta 对象只读贯穿：transformer 拿到的 `_meta` 是带子 logger 的浅拷贝（`index.ts:663-668`），改 options 不影响上层。

## 设计决策

**顺序数组即编排语言**：不用 DAG 不用配置，24 个条目的物理顺序就是执行语义，新人一眼能改（插一个 transformer = 数组加一行），代价是并行化欠账（TODO 自认）。**派生先于投递、投递先于 LLM**：索引必须收录确定性产物（markdown），LLM 结果每次重算不进缓存——这让 cache 命中语义稳定。**脱敏在 markdown 坐标系**：redactPII 的 span 偏移基于 markdown 字符，所以它必须排在 markdown 派生后、且之后任何改写 markdown 长度的步骤都会破坏它——改栈顺序时这里是隐性约束。**removeBase64Images 压轴前**：先让 LLM/索引看见完整内容（抽取出的事实可能引用图），交付前才剥掉几 MB 的内联图。**deterministicJson 是对 LLM 抽取的工程化反叛**：生成代码+沙箱执行换确定性，同输入同输出，适合可复现场景。**防御式顺序检查**：派生组对前置字段缺失抛 "out of order" 错，把编排 bug 变成显式崩溃。

## 新人提示

加新 transformer 的清单：写 `(meta, document) => document` 签名的函数、插进 `transformerStack` 合适位置、想清楚它与 redactPII（markdown 偏移依赖）和 removeBase64Images（收尾瘦身）的相对顺序。三个坑：①顺序敏感不是理论风险——`deriveHTMLFromRawHTML` 必须在 `deriveMarkdownFromHTML` 前（html 是后者的输入），任何插队都会触发 out-of-order 抛错；②`useIndex`/`useSearchIndex` 是**模块加载时**求值的常量（`services/index.ts:169-172`），改环境变量要重启进程，且两个条件槽让不同部署的栈长度不同（22-24）——数栈长度别硬编码；③coerceFieldsToFormats 会删除未请求字段，调试时"字段怎么没了"先查这里再怀疑引擎。性能视角：串行栈的总时长=各 transformer 之和，`executions` 日志（`index.ts:675`）能立刻指认最慢一步，通常是 performLLMExtract 或 deriveMarkdownFromHTML。
