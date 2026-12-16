# 02 · async_configs.py：双配置巨头与反序列化信任边界

> 源码：`crawl4ai/async_configs.py`（2803 行）。行号锚基于 commit cae74b2 源码核实。

## 一、角色定位

图谱 L02「包入口与公共契约」，与 utils.py 并列本层双巨头。**配置中枢**：`BrowserConfig`（浏览器怎么起）与 `CrawlerRunConfig`（单次爬取怎么跑）占掉大半篇幅，外加 Geolocation/Proxy/VirtualScroll/LinkPreview/HTTPCrawler/LLM/Seeding/DomainMapper 等十余配套类。imports 入边 13 条（浏览器线/编排线/C4A 编译器全 import 它），出边 11 条反向 import 全部策略模块拿类型——**全库类型汇流点**，改策略签名常牵动这里。第二重身份：**Docker server 的信任边界**——HTTP API 请求体 JSON 由 `from_serializable_dict` 重建为配置对象，一切攻击面在此收口。

## 二、内部结构

**@_with_defaults 装饰器（41-116）**。BrowserConfig 与 CrawlerRunConfig 都被装饰（928/1591）。包装 `__init__`：先解析调用方**显式传入**的参数集合，对未显式传的注入 `cls._user_defaults`，最后落硬编码默认——docstring 写明的三级解析「explicit arg > class-level user defaults > hardcoded default」（48-50）。注入 set_defaults（非法参数名 ValueError）/get_defaults/reset_defaults 三个类方法；`BrowserConfig.set_defaults(headless=False)` 后全项目默认非无头，单次仍可显式覆盖。

**BrowserConfig（928-1370）**：browser_type/headless/viewport/proxy/cookies、CDP 复用三件套（cdp_url/browser_context_id/target_id）。构造尾按 browser_mode 设管理标志（1171-1185）：`builtin`→managed（连内置 CDP）；`docker`→managed（连容器）；`custom` 且给 cdp_url→managed；`dedicated`→不动（默认）。两条强制规则：use_persistent_context 无条件升级 managed（1188-1189）；`enable_stealth + builtin` 直接 ValueError（1192-1196）。

**CrawlerRunConfig（1592-2490，约 898 行）**：区间内 `self.` 出现 238 次，名副其实百余字段。六族：深爬（deep_crawl_strategy）；内容（word_count_threshold/extraction_strategy/chunking_strategy/markdown_generator/css_selector 与 target_elements——后者只裁抽取与 markdown 输入不动原始 HTML/excluded_tags）；交互（js_code/wait_for/page_timeout）；会话代理（session_id 粘性会话）；缓存（cache_mode/check_cache）；日志流式（stream/verbose）。

**LLMConfig（2492-2614）**：provider/api_token 等 14 参 + backoff 三件套（对齐 utils.perform_completion_with_backoff 默认 2/3/2）。防御段（2508-2517）值得读：即便类型门禁失守，UNTRUSTED 也**永不解析环境变量**——`api_token.startswith("env:")` 抛错，注释点名「that is the credential-exfil gadget」。

**信任边界四张表**。`ALLOWED_DESERIALIZE_TYPES`（126-186）反序列化可构造的全部类型（约 60 个）；`UNTRUSTED_ALLOWED_TYPES`（188-211）网络请求体可构造的**严格子集**，注释明说刻意排除一切能执行代码/读秘密/控流量/递归爬取的类型（LLMConfig、全部 LLM 策略、ProxyConfig、全部深爬策略与 Filter/Scorer/Dispatcher）；`UNTRUSTED_FORBIDDEN_FIELDS`（212-249）按类型列 power 字段——BrowserConfig 禁 proxy/cdp_url/cookies 等 13 项，CrawlerRunConfig 禁 js_code/c4a_script/session_id/magic 等 18 项（js_code 是任意 JS 注入、session_id 可劫持他人粘性会话），RegexExtractionStrategy 禁自定义正则（注释：re 持 GIL，灾难性回溯一条正则冻死整个 server）；`UNTRUSTED_FIELD_ALLOWLIST`（283-342）白名单字段。

**过滤与钳制流水线**。`_filter_untrusted_fields`（398-461）：先静默丢未知字段（前向兼容）、禁字段抛 UntrustedConfigError，再做三道专项——深爬对象数限额（_MAX_DEEP_CRAWL_LIST=100/OBJECTS=20/ITEMS=200，343-345）；URLPatternFilter 只收 `*` 开头或 `/*` 结尾的 glob（防 ReDoS，432-445）；`fetch_ssl_certificate + deep_crawl_strategy` 组合禁（SSL 拨号绕过出口代理直连每个链接，449-453）。`_clamp_untrusted`（462-545）：page_timeout 等钳到 `_max_timeout_ms()` 上限（466-470，注释：0 历史上意为无超时，钳到上限永不无界）；delay 类走独立 cap（474-487）；**wait_for 强制改写**——非 `css:` 前缀一律补上，`js:`/`function` 开头直接拒（504-513，注释称 js_code ban by another name）。

**序列化协议**。`to_serializable_dict`（551-631）递归产 `{"type": ..., "params": {...}}` 形状；`from_serializable_dict`（647-744）逆向重建，三道防线：白名单外类型**静默 None**（老客户端的 logging.Logger 不炸请求，669-672）；`_is_typed_shape`（632-646）只认带 params/value 的形状，普通业务字典（JSON-Schema 片段如 `{"type":"text"}`）落裸 dict 路径；**dict 包装洗白攻击防护**——`{"type":"dict","value":{"type":"LLMConfig",...}}` 把禁类型裹进 dict 的构造被显式检测拒绝（675-685）。

## 三、外部连接（图谱边）

出边 11 条：cache_context（CacheMode）、chunking/content_scraping/extraction/markdown/deep_crawling/proxy_strategy/table_extraction/user_agent_generator/script——配置必须 import 所有策略类型才能声明字段。入边 13 条（见角色定位）。「配置 import 全部策略」的结构决定它是合并冲突与循环依赖高发地——extraction_strategy 只反向 import models/types/utils，环被避开。

## 四、数据流

SDK 路径：用户构造两 config（或 set_defaults 预设）→ crawler 直接收对象引用，零序列化。Docker 路径：HTTP 请求体 → `from_serializable_dict(data, Provenance.UNTRUSTED)` → 类型门禁 → 字段过滤 → 数值钳制 → 削权配置对象交给本地爬虫；UntrustedConfigError 映射 HTTP 400（177-180 注释）。dump/load：`config.dump()` 落 JSON 回读标 TRUSTED——本地文件与网络请求不同权。

## 五、设计决策

1. **三级默认值用装饰器而非元类**——保持可读性，参数合法性由 inspect.signature 静态圈定。
2. **信任边界三层正交**——类型层管「能构造什么」、字段层管「能设什么」、数值层管「能设多大」；注释逐条附攻击向量（ReDoS/GIL 冻结/凭据外带/代理逃逸），安全注释范本。
3. **深爬对象限额进配置层而非运行时**——过滤器同步跑在事件循环上（422-423 注释），限额是配置期可算的静态上界。
4. **错误语义三分**：未知类型静默 None（兼容）、禁字段抛 400（明确攻击/误用）、畸形数值回落默认（不给攻击者抬上限的机会）。
5. **CacheMode 从 cache_context 借道**（30）——枚举单一出处，CLI/API/配置共享。

## 六、新人提示

- **勘误：docstring 与实现的 browser_mode 分支不一致**。docstring（942-947）宣称 builtin/dedicated/**cdp**/docker，实现分支（1180）认的是 `"custom"`——传 `browser_mode="cdp"` 四分支全不命中，`use_managed_browser` 不会被置 True，**静默退化成 dedicated 行为且无告警**（全库 grep 仅 docstring 出现 `"cdp"` 字面量）。要显式 CDP 请传 `browser_mode="custom"` 且给 `cdp_url`。
- **target_elements ≠ css_selector**（1615-1623）：前者只影响抽取与 markdown 输入，原始 HTML 保留；后者直接砍原始 HTML——下游要原始 DOM 的别用 css_selector。
- **set_defaults 是进程级全局**：共享进程（Docker server/notebook）一处设置影响所有后续实例，长任务记得 reset_defaults。
- **UNTRUSTED 下 wait_for 会被改写**：`"div.ready"` 自动补成 `"css:div.ready"`（行为兼容），但 `js:` 开头的等待条件直接 400——远程调用排查先想到这层。
- **ProxyConfig 同名两类**：async_configs.ProxyConfig（801）与 proxy_strategy.ProxyConfig 是**同名不同类**，序列化白名单只认前者——混用会静默变 None，报错都没有。
- **`from_serializable_dict` 默认 TRUSTED**（647-649）：只有显式传 `Provenance.UNTRUSTED` 才过闸门——自己包 server 忘传 provenance 等于全开门。
