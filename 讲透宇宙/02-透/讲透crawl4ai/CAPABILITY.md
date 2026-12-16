# crawl4ai 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（490n/1108e/14 层/16 步@cae74b2）+ 9 批回执勘误 + NOTES-DIGEST 85 条。写手💎增量待回执后并入。

## a) 工程模式

### a1. 策略 ABC 四族同构（scraping/filter/chunking/extraction）
- **本质**：四个内容处理平面全部走「ABC 基类+可插拔实现+配置对象注入」同构范式——换实现零改调用方，一族策略一个挂点。
- **锚证**：content_scraping_strategy.py WebScrapingStrategy 族；content_filter_strategy.py Pruning/LLM/BM25；chunking_strategy.py 七分块器；extraction_strategy.py ExtractionStrategy→9 子类。
- **可迁移**：任何管线型系统（数据处理/编译 pass/中间件链）。**去向**：武器库。

### a2. vendored 子包+定制层（html2text）
- **本质**：上游库整体 vendored 进包内（锁定 2024.2.26），定制不 fork 原文件而在外面包一层 CustomHTML2Text（pruned_tags 原文透传）——升级只换内核不动定制。
- **锚证**：crawl4ai/html2text/ 完整子包+CustomHTML2Text（批 4 回执）。
- **可迁移**：依赖行为不可控时的版本锁定策略。**去向**：武器库。

### a3. PEP 562 `__getattr__` 懒加载破 import 环
- **本质**：模块级 `__getattr__` 内懒加载重符号（PruningContentFilterLXML），把循环依赖从 import 期推迟到首次访问期——环被语义性拆除。
- **锚证**：content_filter_strategy.py:1136。
- **可迁移**：一切 bs4/lxml 双后端、可选重依赖的模块出口设计。**去向**：武器库。

### a4. TYPE_CHECKING 块类型层依赖
- **本质**：17 个 import 全部放 `if TYPE_CHECKING:` 块（types.py:88，注释自证"避免循环导入"）——类型签名要引用、运行时不要执行，运行图与类型图分离。
- **锚证**：crawl4ai/types.py:88+批 3 回执（发 depends_on 0.6 表类型层依赖）。
- **可迁移**：大型 Python 包的分层依赖治理。**去向**：武器库。

### a5. 组合代管生命周期（_owns_crawler）
- **本质**：AdaptiveCrawler 内嵌 AsyncWebCrawler 用组合非继承，_owns_crawler 标记区分「我创建的我自己关/外部传入的我不碰」——所有权语义显式化。
- **锚证**：adaptive_crawler.py（批 7 回执）。
- **可迁移**：一切包装类/资源管理器（RAII 的 Python 组合版）。**去向**：武器库。

### a6. `@_with_defaults` 三级配置解析
- **本质**：显式参数>用户默认文件>硬编码兜底三级瀑布，装饰器统一套在两大配置类上——配置优先级一处实现处处生效。
- **锚证**：async_configs.py CrawlerRunConfig/BrowserConfig 双类装饰（批 2 回执）。
- **可迁移**：配置系统设计（12-factor 应用/CLI 工具）。**去向**：武器库。

### a7. 反序列化信任边界（Docker server 防线）
- **本质**：来自 server 请求体的配置反序列化走 ALLOWED_DESERIALIZE_TYPES 白名单+_filter_untrusted_fields/_clamp_untrusted 双过滤+UntrustedConfigError——网络输入永不信。
- **锚证**：async_configs.py（批 2 回执深挖）。
- **可迁移**：一切接受远端配置/模板的 agent 服务面。**去向**：武器库（与 security-auditor 互引）。

### a8. 动态注入安全钩子（PDF SSRF 防线）
- **本质**：库自身零出口策略，set_url_validator（逐跳含重定向 Location）+set_peer_ip_validator（防 DNS rebinding）双钩子由部署方注入——库给机制、服务给策略。
- **锚证**：pdf/__init__.py+deploy/docker/server.py（批 5 回执）。
- **可迁移**：库/服务分权的安全设计（机制与策略分离经典原则的落地样本）。**去向**：武器库。

## b) 领域心智模型

### b1. 爬取系统三平面（编排×策略×对抗）
- **本质**：async_webcrawler 编排平面（一次 arun 的状态机）/四族策略平面（内容变换）/反爬对抗平面（UA+antibot+js_snippet+Stealth）——三平面正交，改一处不动另两处。
- **锚证**：L6 编排/L7-10 策略/L5 对抗（14 层结构）。
- **可迁移**：读任何爬虫/自动化测试框架（Playwright 生态同构）。**去向**：纯认知。

### b2. 内容处理管线四段（scrape→filter→chunk→extract）
- **本质**：网页到 LLM 可用的数据要过四段：抓取净化→语义过滤（Pruning 砍噪声）→分块（七种粒度）→抽取（规则 CSS 或 LLM）——每段独立可选可跳。
- **锚证**：L7→L9→L10 层序+CrawlerRunConfig 四段开关字段。
- **可迁移**：RAG 前处理管线设计（与 agent-development/rag skill 互引）。**去向**：纯认知+skill 交叉。

## c) 工具配方

### c1. CrawlerHub 动态发现+定义期校验
- **本质**：importlib.import_module 按目录约定发现插件 crawler，BaseCrawler.__init_subclass__ 在类定义瞬间校验接口——装了就合规，不合规装不上。
- **锚证**：hub.py:47/61+批 1 回执。
- **可迁移**：插件系统双保险配方（动态发现+定义期契约）。**去向**：武器库。

### c2. 内嵌 DSL 编译器（c4ai_script）
- **本质**：Lark EBNF 文法内嵌+ASTBuilder Transformer+五遍编译流水线（include 递归→proc 收集→调用内联→$var 替换→JS 生成）——让 LLM 写安全脚本（受控 DSL）而非裸 JS。
- **锚证**：script/c4ai_script.py（批 6 回执；prompts.py 1174 行 GENERATE_SCRIPT_PROMPT 配套）。
- **可迁移**：LLM 生成代码的沙箱化路径（DSL 收窄生成空间=安全+可验证）。**去向**：**skill 候选**（agent 工具设计线）。

## d) 方法论

### d1. 冷启动延迟 import（重依赖函数体内下放）
- **本质**：torch/sklearn/scipy 全部函数体内延迟 import——库 import 秒开，用到嵌入策略才付重依赖代价；调用点缓存防重复开销。
- **锚证**：extraction_strategy.py CosineStrategy 族（批 6 回执）+adaptive_crawler 四处（批 7 回执）。
- **可迁移**：可选重依赖库的导入面设计。**去向**：武器库。

### d2. 内存压力自适应调度
- **本质**：MemoryAdaptiveDispatcher 读真实内存占用（/proc/meminfo 回退）动态调并发+优先级重排+流式让出——资源信号进调度决策而非静态配置。
- **锚证**：async_dispatcher.py:178→utils.get_true_memory_usage_percent:3708。
- **可迁移**：批处理/爬虫/任何内存敏感并发系统。**去向**：纯认知。

## e) 反模式坑

### e1. legacy 断链死代码（重构迁入未改导入路径）
- **本质**：重构把文件迁进 legacy/ 子目录但相对导入没改——五条 import 目标全不存在，import 即 ModuleNotFoundError；三批工人（1/5/9）从不同文件三次独立撞见。仅 database.py（纯 stdlib）可独立导入。
- **锚证**：legacy/docs_manager.py:5、web_crawler.py:6-15、llmtxt.py:15、version_manager.py:4。
- **可迁移**：**目录重构必须全量重扫相对导入**（mv 不是 refactor）。**去向**：武器库。

### e2. except 分支用未 import 的名字
- **本质**：amazon crawler 的 except 用 json.dumps 但顶部没 import json——错误路径必 NameError；测试只测 happy path 永不触发。
- **锚证**：crawlers/amazon_product/crawler.py（批 1 回执）。
- **可迁移**：错误处理分支的 import 审计（lint 规则候选）。**去向**：纯认知。

### e3. stdlib 同名碰撞假阳（types）
- **本质**：`from types import MappingProxyType` 是 stdlib types，scanner 记成包内 types.py 依赖——相对/绝对导入同形，解析必须查 sys.path 语义不是字符串匹配。
- **锚证**：async_crawler_strategy.py:33（批 2 回执剔除）。
- **可迁移**：一切静态分析工具的模块解析。**去向**：纯认知（understand 流水线甄别条款素材）。

### e4. 自 import 语句怪味
- **本质**：`from .model_loader import *` 出现在 model_loader.py 自己顶部——运行无害（re-import 已加载模块）但语义混乱，疑似生成/合并残留。
- **锚证**：model_loader.py:5（批 2 回执，按禁止自环跳过）。
- **可迁移**：代码异味清单。**去向**：纯认知。

### e5. 实验代码入主包（crazy.py）
- **本质**：作者自述"I just got crazy... I probably won't use this"的自包含重写版（重名类 BloomFilter/PriorityQueue 玩具件+numpy 依赖），零消费方但仍在包内——死代码也有考古价值，图谱如实钉版。
- **锚证**：crazy.py 头注（批 3 回执）。
- **可迁移**：图谱/文档对死代码的诚实标注。**去向**：纯认知。

### e6. 占位策略类（PDFCrawlerStrategy）
- **本质**：名字叫 Crawler 策略实际只返回 placeholder_html——真身在 PDFContentScrapingStrategy；命名与职责错位误导读者。
- **锚证**：pdf/__init__.py（批 5 回执）。
- **可迁移**：读名猜义要核实（命名债识别）。**去向**：纯认知。

### e7. 同名异类双 ProxyConfig
- **本质**：proxy_strategy.ProxyConfig 是 async_configs.ProxyConfig 迁移后的兼容 shim（头部注释自证），同名两个类并存——旧 import 路径仍可用但读者易混。
- **锚证**：proxy_strategy.py 头注+async_configs.py L122 旧 import 已注释（批 1/2 回执互证）。
- **可迁移**：API 演进的 shim 模式与其代价。**去向**：纯认知。

### e8. 配置字段弃用治理（_UNWANTED_PROPS+__setattr__ 自省）
- **本质**：898 行配置类的废弃字段治理走 _UNWANTED_PROPS 黑名单+__getattr__/__setattr__ 拦截——大配置类的字段生命周期管理范式。
- **锚证**：async_configs.py CrawlerRunConfig[1592-2490]+LLM 策略 inspect.signature 自省拦截（extraction_strategy）。
- **可迁移**：长寿命 API 的字段退役流程。**去向**：武器库。

## 💎 写手增量（onboard+explain 双组，2026-11-20 09:2x 并入）

### a9. 声明支持面≠可导入面（Union 未导入，01 篇）
- **本质**：`from typing import Optional, List`（async_webcrawler.py:7）但 `Union[` 运行时求值出现 4 处（L990/L1144/L1147/L1238）——Python ≤3.13 import 即 NameError，而 pyproject 声明 `requires-python >= 3.10`；作者开发机（3.14 lazy annotation 生效）掩盖了声明支持面全线不可导入。主会话独立坐实。
- **可迁移**：多版本支持声明必须过最低版本 CI（声明面≠测试面≠可用面三重落差）。**去向**：武器库（e 系测试矩阵补强）。

### e9. 文档模式枚举漂移（browser_mode "cdp" 幽灵，02 篇+onboard）
- **本质**：docstring L945 教用户传 `"cdp"`，代码分支 L1180 比较 `"custom"`——传 "cdp" 静默落 dedicated 不报错；四模式实为 builtin/docker/custom/dedicated。主会话独立坐实。
- **可迁移**：枚举参数的 docstring 与分支比较必须同源生成（手写必漂移）。**去向**：纯认知（e11 注释漂移家族新形态：文档教的是不存在的值）。

### e10. drop-in 变体静默丢语义（LXML 过滤器缺参，07 篇）
- **本质**：PruningContentFilterLXML 自称 drop-in 替代，构造器却缺 preserve_classes/preserve_tags 两参——迁移者按原签名传参不报错但语义静默丢失；同类：LLMContentFilter.filter_content 的 ignore_cache 形参被 L954 无条件覆盖（传参无效）。
- **可迁移**：API 兼容层审查清单——参数集差异+参数被忽略是静默失败两大源头。**去向**：武器库。

### e11. 拼写级地雷三枚（写手实测）
- **本质**：①chunking_strategy.py:122 `nl.toknize`（一调即炸 AttributeError）；②c4a_compile.py:347 `<<goael>>` 开闭哨兵不匹配（编译产物错位）；③map_query_semantic_space 的 prompt 要 "JSON array" 但解析按 dict['queries'] 取（严格遵指令的模型必 TypeError）。
- **可迁移**：LLM 工具链三类高发 bug——typo/哨兵/指令-解析口径。**去向**：纯认知。

### d3. 双派发器参数序相反（10 篇）
- **本质**：MemoryAdaptive/Semaphore 两 dispatcher 的 run_urls 签名参数序互为镜像（L374 vs L762），全靠上层 arun_many 关键字调用调和——位置调用必错换。
- **可迁移**：多实现 ABC 的签名纪律：位置参数语义必须跨实现一致，否则关键字调用强制。**去向**：武器库。

### b3. 爬取结果的双重形态（RunManyReturn，onboard 纠正）
- **本质**：arun_many 返回 Union[Container, AsyncGenerator] 类型别名（models.py:328-331）——流式/非流式由配置切换但共用一个入口，消费端必须 isinstance 分叉。
- **可迁移**：异步批处理 API 的流式兼容设计。**去向**：纯认知。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | c2（LLM 生成代码 DSL 沙箱化） |
| 武器库 | a1-a8、a9、c1、d1、d3、e1、e10 |
| 纯认知 | b1-b3、d2、e2-e9、e11 |

> 终版 29 条（主会话 23+写手💎6；2026-11-20 09:3x）。写手甄别产出另有任务书纠正 4 处（RunManyReturn/构造注入引擎/100 参数/l791 张冠李戴）入各篇勘误注记。

## 💎 B 套写手增量（2026-11-20 09:0x-09:3x，driver 会话组 1/2 十二篇出土）

### e7. docstring 宣称的配置枚举实现不认（browser_mode "cdp" 骗局）
- **本质**：BrowserConfig docstring（async_configs.py:942-947）宣称四模式含 "cdp"，实现分支（L1180）只认 "custom"——传 "cdp" 四分支全不命中**静默退化 dedicated 且零告警**（全库 grep 该字面量仅 docstring 出现）。
- **锚证**：02 篇勘误。**可迁移**：配置枚举的文档-实现对账（文档说有的选项要跑得通）。**去向**：纯认知（UCCL 注释漂移家族 e11 同族·新形态：枚举值级漂移）。

### e8. 拼写 bug 使函数族静默双死（nl.toknize）
- **本质**：chunking_strategy.py:122 `nl.toknize` 拼写错（应 tokenize）——extract_keywords/chunk_with_topics 两函数运行必 AttributeError，但因调用在可选路径，CI 零感知。
- **锚证**：08 篇勘误。**可迁移**：动态属性访问的拼写校验（getattr 默认值掩盖死代码）。**去向**：纯认知。

### e9. 死代码口径要 AST 静态核验不采信任务书（legacy 六文件）
- **本质**：legacy/ 断链死代码任务书说「三文件」，AST 全量核验实为**六文件**（web_crawler 缺 5 模块/crawler_strategy/cli/docs_manager/llmtxt/version_manager 各有断点）——仅 database.py 可导入。
- **锚证**：12 篇勘误（批量 1/5/9 三向坐实后终判）。**可迁移**：死代码审计的机器核验纪律。**去向**：武器库（understand 甄别条款素材）。

### b3. 评分器族的隐性行为偏差（deep_crawling 三件）
- **本质**：CompositeScorer「归一化」实为按数量求平均（scorers.py:141-143）；ScoringStats min/max 首值永不落账（L41-46）；FreshnessScorer 默认 current_year=2024 使 2025+ 页面全得 0.5 分——三处叠加使深爬优先级语义偏移。
- **锚证**：09 篇勘误。**可迁移**：一切打分排序系统的默认值审计。**去向**：纯认知。

### e10. 哨兵字符串拼写 bug（<<goael>>）
- **本质**：c4ai_compile.py:347 哨兵 `<<goael>>` 拼写错（应 goal）——LLM 生成脚本的占位替换协议双方若不同步即静默失配。
- **锚证**：11 篇勘误。**可迁移**：prompt-代码协议的哨兵常量化（勿裸字符串双写）。**去向**：武器库。

### e11. 参数序相反的双胞胎函数（run_urls）
- **本质**：async_dispatcher.py 两处 run_urls 签名参数序相反（L374-379 vs L762-767）——同库同名函数参数序不一致，位置调用必错其一。
- **锚证**：10 篇勘误。**可迁移**：公共 API 演进的位置参数卫生。**去向**：纯认知。

## 去向汇总（终版 34 条=并行线 28+B 套💎6）

| 去向 | 条目 |
|---|---|
| skill 候选 | a3（agent 边界安全）、a7（DSL 编译器范式） |
| 武器库 | a1、a2、a5、a6、c1、d1、d2、e4、e9、e10 |
| 纯认知 | a4、a8、b1、b2、b3、e1、e2、e3、e5、e6、e7、e8、e11 |
