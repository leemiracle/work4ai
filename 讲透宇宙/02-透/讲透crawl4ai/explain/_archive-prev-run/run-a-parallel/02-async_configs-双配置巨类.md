# 02 · async_configs.py —— 双配置巨类与反序列化信任边界

> 源码：`crawl4ai/async_configs.py`（2803 行）· 图谱节点 `file:crawl4ai/async_configs.py` 及其下 9 个 class/function 节点 · 14 层图谱中位于 **L02 包入口与公共契约**（与 `__init__.py`、`models.py` 同层，是全库参数的宪法层）

**篇首勘误（源码核实）**：
1. `BrowserConfig.browser_mode` 的四模式实为 **builtin / docker / custom / dedicated**（分派在 L1172/L1176/L1180/L1183）——"custom" 模式须配 `cdp_url` 才升 managed（L1180-1182），不存在名为 `cdp` 的模式值；常被记成 "cdp" 是因为 custom 的语义就是"连外部 CDP 端点"。
2. CrawlerRunConfig 的 `__init__` 参数经 AST 精确计数为 **整 100 个**（不含 self），类体 span L1592-L2490（898 行）——"百余字段"的说法四舍五入成立，精确值是 100。
3. `_UNWANTED_PROPS` 的弃用治理比"读写双钩子抛错"更激进：**构造期传旧参数非默认值同样直接 raise**（L2013-2016 的 `self.bypass_cache = bypass_cache` 赋值即触发 `__setattr__` 钩子）。已用最小复现实测确认 `CrawlerRunConfig(bypass_cache=True)` 抛 `AttributeError`——这四个旧缓存布尔事实上已死，签名保留只为 `from_kwargs` 过滤兼容。

## 1. 角色定位

一句话：**定义全库所有配置对象（BrowserConfig/CrawlerRunConfig/ProxyConfig/LLMConfig 等十余个）及其序列化协议与不可信输入信任边界的契约模块**——每个 `arun` 调用的行为都由这里的对象描述。

在 14 层图谱中它属于 L02 公共契约层：上游被 `__init__.py` re-export 给所有用户，下游 imports 边指向 `extraction_strategy`/`chunking_strategy`/`markdown_generation_strategy`/`content_scraping_strategy`/`deep_crawling`/`table_extraction`/`proxy_strategy`（L22-31）——**为了给策略字段定类型而反向依赖了策略模块**，这是配置层"什么都要认识一点"的必然。另注意 L7 顶层 `import requests`：光 import 这个配置模块就要拉起 requests，冷启动成本从这里就开始积累。

## 2. 内部结构

### 2.1 `@_with_defaults` 装饰器（L41-115）：三级默认解析

被它装饰的类（BrowserConfig L928、CrawlerRunConfig L1591）获得 `set_defaults/get_defaults/reset_defaults` 三个类方法，参数解析优先级为 **显式实参 > 类级用户默认 > 硬编码默认**。实现要点：`wrapped_init`（L59-71）用 `inspect.signature` 拿参数名表，区分位置/关键字实参（L63-66），只为未显式传入的参数注入用户默认且 **deepcopy**（L70）——防可变默认值跨实例共享的经典坑。`set_defaults` 校验非法参数名立即 ValueError（L86-90）。

### 2.2 序列化协议与信任边界（L124-629）：模块的前 500 行全是安全工程

这是本文件最超越"配置类"预期的部分，六层防线：

- **`ALLOWED_DESERIALIZE_TYPES`**（L126-157）：37 个可反序列化类型白名单。`to_serializable_dict`（L551-629）只序列化白名单内类型（L593-594）、只序列化非默认值（L609-611）。
- **`Provenance` 枚举**（L167-174）+ `UntrustedConfigError`（L177-179）：来源标记，Docker server 把 UNTRUSTED 错误映射为 HTTP 400。
- **`UNTRUSTED_ALLOWED_TYPES`**（L188-200）：网络请求体可构造的严格子集，排除一切"能跑代码、读秘密、路由流量、递归爬取"的类型（LLMConfig/ProxyConfig/DeepCrawl/Filter/Scorer/Dispatcher 等）。
- **`UNTRUSTED_FORBIDDEN_FIELDS`**（L212-248）+ **`UNTRUSTED_GLOBAL_FORBIDDEN_FIELDS`**（L271-278）：按类型+全局兜底黑名单，**presence => 400 响亮拒绝而非静默丢弃**（L210-211）。条条对应真实攻击面：`PDFContentScrapingStrategy.image_save_dir` 任意路径写盘（L231-233）、`CosineStrategy.model_name` 让服务端下载并 unpickle 任意 HF 权重（L239-242）、`RegexExtractionStrategy.custom` 是 ReDoS——`re` 匹配持有 GIL，灾难性回溯冻结整个服务器（L243-246）。
- **`UNTRUSTED_FIELD_ALLOWLIST`**（L283-331）：每类标量白名单，未列出字段静默丢弃（前向兼容，L280-282）。
- **数值钳制**（L334-543）：`_clamp_untrusted` 给 timeout/viewport/scroll/PDF 规模/link_preview 并发戴上限；`CRAWL4AI_MAX_TIMEOUT_MS` 可调但非法值**响亮拒绝保默认**（L372-378）；`wait_for` 强制 `css:` 前缀（L501-509）堵住"js_code 禁令换马甲"。

`from_serializable_dict`（L647-742）是执行点：typed-shape 判定（`{"type":..., "params"...}`）只进白名单类型；**dict 包装洗涤攻击**有专门防御——不可信请求不得把 `{"type":"LLMConfig",...}` 藏进 `{"type":"dict","value":...}` 外壳（L683-687）；类经 `importlib.import_module("crawl4ai")` 从包根解析（L709-717）。

### 2.3 `ProxyConfig`（L801-926）：四格字符串解析器

`DIRECT = "direct"` 哨兵（L802）用在 proxy 列表里表示"这一跳直连"。`from_string`（L840-873）吃五种格式（URL 带凭据/不带/`ip:port:user:pass` 四段/两段），凭据走 `unquote` 解码（L859-860）。`from_env("PROXIES")`（L886-904）从逗号分隔环境变量批量造。`_extract_ip_from_server`（L826-837）是纯字符串切分不是 DNS 解析——`ip` 字段只用于展示/校验对账。

**同名异类**：本类与 `proxy_strategy.py` 的 ProxyConfig 是两个独立维护的类，L122 `# from .proxy_strategy import ProxyConfig` 注释是分家现场。CrawlerRunConfig 的 proxy 归一化用本文件的版本（`_normalize_proxy_config` L2183-2203：str/dict/list/`"direct"` 哨兵全归一，"direct" 字符串归 None）。

### 2.4 `BrowserConfig`（L929-1370）：浏览器形态翻译器

`__init__`（L1041-1196）核心逻辑是把高层 `browser_mode` 翻译成底层开关：

| browser_mode | 翻译结果 | 场景 |
|---|---|---|
| `builtin`（L1172-1175） | `use_managed_browser=True`，cdp_url 留给 browser_manager 后填 | 库自管的常驻浏览器 |
| `docker`（L1176-1179） | 同上，cdp_url 由 docker 策略填 | 容器内浏览器 |
| `custom` + cdp_url（L1180-1182） | `use_managed_browser=True` | 连外部 CDP 端点（云端租用） |
| `dedicated`（默认，L1183-1185） | 不动开关，每次新实例 | 常规 Playwright |

配套：`use_persistent_context` 隐式升级 managed（L1188-1189）；`enable_stealth` 与 builtin 组合直接 ValueError（L1192-1196）；`cdp_close_delay`/`cdp_cleanup_on_close`（L1050-1051）面向云端浏览器租用场景。杂项：`proxy` 字符串参数已弃用并自动转 ProxyConfig（L1112-1127）；`viewport` dict 覆盖 width/height（L1132-1134）；firefox/webkit 清空 chrome channel（L1109-1111）；`user_agent_mode="random"` 用 ValidUAGenerator 现造 UA（L1160-1164，局部变量名拼写 `fa_user_agenr_generator` 是源码小瑕疵）；UA 定后生成 `sec-ch-ua` hint 塞默认 headers（L1168-1169）。另有 `set_nstproxy`（L1293）。

### 2.5 `CrawlerRunConfig`（L1592-2490）：单次爬取的 100 个旋钮

`__init__`（L1850-1971）100 参数按注释分 19 组（内容处理/三策略对象/代理粘性会话/缓存+Smart Cache/导航计时/页面交互/媒体/链接过滤/深度爬取/link_preview/virtual_scroll/URL 匹配/反爬重试）。值得单独记的成员方法：

- **`cache_mode` 字符串归一**（L2011）：`CacheMode(cache_mode.lower())`——CLI `-c` 和 YAML/JSON 传 `"bypass"` 直接可用。
- **`_UNWANTED_PROPS`**（L1843-1848）+ 读写双钩（L2315-2330）：四个旧缓存布尔 → 对应 CacheMode 四态。`__setattr__` 每次**重新 inspect 自己的 `__init__` 签名**（L2322-2324）——性能粗糙但正确。
- **`_compile_c4a_script`**（L2221-2267）：C4A DSL 编译为 js_code，`from .script import compile` 延迟导入（L2226），错误带行列号/建议（L2246-2252）。
- **`is_match`**（L2269-2312）：url_matcher 支持 str（fnmatch）/Callable/混合列表，按 MatchMode.OR/AND 聚合——`arun_many(config=[...])` 的 URL 分流判据。
- **`from_kwargs`**（L2333-2347）：`{"type":..., "params":...}` 形状的 dict 值自动反序列化（L2337-2343）再按签名过滤——JSON API 直达配置的入口。

### 2.6 小配置族（L753-1589，L2492-2610）

GeolocationConfig（L753）、VirtualScrollConfig（L1372）、LinkPreviewConfig（L1417）、HTTPCrawlerConfig（L1512，httpx 引擎的轻量配置）、LLMConfig（L2492，provider/api_token→外部化的 LLM 端点三元组）——全部带 `clone(**kwargs)`（copy-on-write 风格，to_dict→update→重建）。

## 3. 外部连接（图谱边对照）

图谱中本文件出边密集指向策略模块（L22-28 的 import 直接后果）：`extraction_strategy.py`、`chunking_strategy.py`、`markdown_generation_strategy.py`、`content_scraping_strategy.py`、`deep_crawling/`、`table_extraction.py`、`proxy_strategy.py`、`user_agent_generator.py`、`config.py`（L8-19 九个常量——NOTES-DIGEST 记 config.py 被"五处消费"是全仓最底层配置基座，此处是最大消费方）。入边几乎覆盖全库：`__init__.py`、`async_webcrawler.py`（L39 五类）、`async_crawler_strategy.py`、`browser_manager.py`、`domain_mapper.py`（L222/L431 函数体内延迟导入规避循环依赖）、`types.py` 的 `create_llm_config`。**循环依赖风险点是 async_configs ↔ async_webcrawler**：webcrawler 顶层导入 configs，configs 不导入 webcrawler——方向单向，安全。

## 4. 数据流：一次配置的旅程

```
用户代码
 ├─ BrowserConfig.set_defaults(headless=False)      L77  类级默认（可选）
 ├─ cfg = BrowserConfig(browser_mode="custom", ...)  L1041
 │    ├─ wrapped_init 注入用户默认（未显式者）        L59-71
 │    └─ 模式翻译 use_managed_browser=True           L1180
 ├─ run = CrawlerRunConfig(cache_mode="bypass")      L1850
 │    ├─ 字符串归一 CacheMode("bypass")              L2011
 │    ├─ proxy_config property setter 归一化         L2209-2211
 │    └─ (若传旧布尔) __setattr__ 直接 raise          L2327
 ├─ arun(url, config=run) → async_webcrawler 消费
 │
 │  [Docker server 场景分岔]
 ├─ POST /crawl body={"type":"CrawlerRunConfig","params":{...}}
 │    └─ from_serializable_dict(data, UNTRUSTED)     L647
 │         ├─ 类型白名单 UNTRUSTED_ALLOWED_TYPES      L699-706
 │         ├─ _filter_untrusted_fields 黑名单响亮拒   L398-459
 │         └─ _clamp_untrusted 数值钳制+wait_for 强制 css:  L462-543
 └─ to_serializable_dict(cfg) → {"type","params"}    L551（回程只带非默认值）
```

## 5. 设计决策

1. **手写大类而非 dataclass/pydantic**：100 参数里有大量条件逻辑（proxy 归一/UA 生成/模式翻译/stealth 校验），dataclass 表达不了；pydantic 与"零强制重依赖"冲突。代价是每个字段写三遍。
2. **弃用治理选择"响亮失败"**：`_UNWANTED_PROPS` 抛错而非 warning+映射，因为旧布尔与 CacheMode 语义有组合歧义（同时传谁赢？），静默合并必产出不可预期行为。
3. **信任边界放在配置层而非 server 层**：Docker server 只管调 `from_serializable_dict(..., UNTRUSTED)`，攻击面知识（哪个字段是写盘、哪个是 ReDoS）留在唯一懂配置的模块——安全策略与领域知识同址。
4. **fail-closed 双轨**：未知类型静默 None（前向兼容旧客户端垃圾字段，L690-692）vs 禁止字段响亮 400（L210-211）。分界 = "无攻击语义的过时数据" vs "有攻击语义的越权尝试"。
5. **clone 而非 mutable copy**：`clone(**kwargs)` 走 to_dict→重建，原对象不可变式共享（arun_many 多 URL 各自 clone 是官方用法）。

## 6. 新人提示

- **别再传 bypass_cache=True**：会当场 AttributeError（篇首勘误 3）。正确姿势 `cache_mode=CacheMode.BYPASS`。字符串 `"bypass"` 也行（L2011）。
- `browser_mode` 默认是 **dedicated**（每次新浏览器实例）；想要库自管常驻浏览器用 `builtin`，连外部 CDP 用 `custom` + `cdp_url`（不存在 `cdp` 模式值，篇首勘误 1）。
- `enable_stealth=True` 与 `browser_mode="builtin"` 互斥（L1192）；要 stealth 就 dedicated。
- 可变默认值是共享陷阱的免疫已由 `_with_defaults` 的 deepcopy（L70）处理，但 `__init__` 直接传进去的 list/dict（如 `excluded_tags=[...]`）不做防御性拷贝（L1984 `or []` 只防空）——别跨线程改同一个配置对象。
- `set_defaults` 是**类级全局**：测试里设了忘了 reset 会污染同进程其他用例（`reset_defaults()` 救命，L100-110）。
- 改 CrawlerRunConfig 签名时记得三处同步：参数行、赋值体、（若进白名单场景）`UNTRUSTED_FIELD_ALLOWLIST`——漏第三处的新字段在 Docker 模式下会被静默丢弃，本地却正常，是最难排查的一类"本地好使服务端失灵"。
- 排查配置问题先 `to_dict()`（L2365）：只输出非默认值，一眼看清"实际生效了什么"。
