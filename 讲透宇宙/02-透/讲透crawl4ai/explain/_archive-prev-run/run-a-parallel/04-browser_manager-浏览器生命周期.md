# 04 · browser_manager.py —— 浏览器生命周期与三件套分工

> 源码：`crawl4ai/browser_manager.py`（2147 行），姊妹篇 `browser_profiler.py`（1402 行）与 `browser_adapter.py`（413 行）· 图谱节点 `file:crawl4ai/browser_manager.py` 及 ManagedBrowser/BrowserManager/_CDPConnectionCache 三 class 节点 · 14 层图谱中位于 **L04 浏览器引擎与网络策略**（与第 03 篇同层，是其"怎么生怎么死"的下半场）

**篇首勘误（源码核实）**：任务线索所称"函数体延迟 import 三处（L499/522/545/791）"列了四个行号——实际是 **四处**：L499/L522/L545 是 ManagedBrowser 三个 profile staticmethod（create/list/delete）内各自 `from .browser_profiler import BrowserProfiler`（纯委托转发），L791 是 BrowserManager.__init__ 内 `from .browser_adapter import StealthAdapter`（条件导入）。此外 `_start_impl` 里 patchright/playwright 的二选一导入（L849-852）也是函数体内延迟——一并计入则本家族共五处，动机统一：规避循环依赖（profiler/adapter 都反过来引用配置与工具模块）+按需加载可选依赖。

## 1. 角色定位

一句话：**把"浏览器进程/连接的生老病死"封装成可并发的资源管理器——ManagedBrowser 管外部浏览器进程，BrowserManager 管 Playwright 侧的上下文/页面对象池，_CDPConnectionCache 管 CDP 连接复用**；与 browser_profiler（身份档案）、browser_adapter（交互协议）构成三件套。

在 14 层图谱 L04 层内，它是 `async_crawler_strategy` 持有的下一跳（第 03 篇 L115 的 `BrowserManager(...)` 与 L568 的 `get_page`）。三件套的分工轴线：**manager 管"什么时候有浏览器"，profiler 管"浏览器是谁"（登录态/Cookie/指纹档案），adapter 管"怎么跟 page 说话"（evaluate/console 的多引擎差异）。

## 2. 内部结构

### 2.1 ManagedBrowser（L58-602）：外部浏览器进程的接生婆

面向 builtin/docker/custom 三种 managed 模式：自己 `subprocess` 拉起浏览器进程暴露 CDP 端口（或连外部 cdp_url）。

- **`build_browser_flags`**（L84-139）：十九面启动旗。要点：基础旗反自动化检测（`--disable-blink-features=AutomationControlled` L93）；**stealth 模式反而保留 GPU/WebGL**（L109-114 注释：反爬传感器把无 WebGL 视为 headless 特征）；memory_saving_mode 加 V8 堆上限旗（L115-119）；text_mode 五连禁（L122-130）；**代理旗只传 server 不带凭据**（L131-137 注释：Chromium `--proxy-server` 静默忽略内联 `user:pass@`，凭据在 Playwright context 层处理）；L101-102 注释记着"别禁 OptimizationHints，macOS arm64 headless=new 下 SEGV"（issue #2239）。
- **start**（L188-293）：拉进程、`_initial_startup_check`（L294）轮询 CDP 就绪；`_monitor_browser_process`（L322-368）后台盯进程崩溃。
- **cleanup**（L428）：终止进程+清临时目录。
- **三个 profile 转发 staticmethod**（L481-529）：各三行——延迟 import BrowserProfiler、实例化、委托。留在 ManagedBrowser 上是**向后兼容门面**（docstring 明言 "Please use BrowserProfiler.create_profile() instead"）。

### 2.2 _CDPConnectionCache（L604-695）：CDP 连接的全局池

`cache_cdp_connection=True` + `cdp_url` 时启用（消费点在 `_start_impl` L841-846）：`acquire(cdp_url)`（L627）按 URL 复用已建的 playwright/browser 对，引用计数管理，`close_all`（L681）收尾。解决"每个 BrowserManager 都自己连一遍 CDP、连完就撕"的浪费——云端浏览器租用场景握手成本高，连接必须跨 start/close 存活（这也是第 03 篇 close 里 `_using_cached_cdp` 豁免重置的对应面）。

### 2.3 BrowserManager（L697-2147）：主类，四个子系统

**类级单例设施**：`_playwright_instance = None`（L712，类属性）+ `_get_global_lock`（L720-725）——NOTES-DIGEST 点名的"多协程并发 start 时浏览器只启动一次"的保证：锁是类级的，跨实例共享。

**状态清单**（`__init__` L736-804）：sessions 表 + TTL 1800 秒（L758-759）；**上下文签名缓存** `contexts_by_config`（L762，每个唯一 config 签名复用一个 context）；**LRU 三表**（L766-769：refcounts/last_used/page_to_sig，`_max_contexts=20`）；`_page_lock`（L774，注释引 GH-1198：共享持久 context 上并发 `new_page()` 竞速）；**版本化回收状态**（L780-786：pending 上限 3 + slot Event）；StealthAdapter 条件延迟导入（L788-792）；ManagedBrowser 条件创建（L794-804）。

**start 的失败回滚**（L806-834）：`_start_impl` 抛异常就手动 `close()` + `playwright.stop()`（L820-833）——失败的 `__aenter__` 不触发 `__aexit__`，半启动的 driver 会泄漏。

**`_start_impl`**（L836-995）：CDP 缓存优先（L841-846）；否则 **patchright/playwright 二选一函数体内导入**（L849-852，undetected 走 patchright）；managed 模式起 ManagedBrowser 再 `playwright.chromium.connect_over_cdp`；dedicated 模式按 config 直接 launch。

**`setup_context`**（L1196-1303）：新 context 的十六步武装（docstring 列 16 条且有重复项，L1206-1221 原文如此）。有意思的三步：`cookiesEnabled` 探测 cookie（L1268-1277，raw:/file: 不是合法 cookie 目标故跳过）；`navigator_overrider` 注入并**在 context 上打标**防重复（L1286-1287）；`flatten_shadow_dom` 时**猴补 `Element.prototype.attachShadow` 强制 open**（L1290-1295）。downloads_path 走 `context._impl_obj._options` 私有 API 直改（L1243-1246）——公开 API 的缺口用私有通道补。

**`get_page`**（L1593-1768）：并发取页决策树，五条路径——
1. session 命中直返并刷新时间戳（L1606-1610）；
2. managed + isolated：签名缓存 context + 锁内加 refcount + LRU 驱逐锁外关（L1618-1656，"increment INSIDE lock / close OUTSIDE lock" 注释是并发正确性的脊梁）；
3. storage_state：临时 context 做克隆源拷进 default context、`_page_lock` 下 new_page（L1657-1671）；
4. external CDP（cdp_url 且非 managed）：**总是新页**（L1691-1695，多条 Playwright 连接各见各的 page 对象，跨连接复用不可靠）；
5. managed 单进程：全局锁下从 `context.pages` 找空闲页复用（L1700-1715）。
   末尾 `_pages_served += 1` 触发 `_maybe_bump_browser_version`（L1762-1766）。

**版本化排水回收**（`_should_recycle` L1830-1835 + `_maybe_bump_browser_version` L1837-1960）：本文件最精巧的并发设计。`max_pages_before_recycle` 到点后不立刻杀浏览器而是**bump 版本号**——签名含版本（L781），新请求自然路由到新 context/新浏览器；旧浏览器进 `_pending_cleanup`，等 refcount 归零（release 时触发 `_maybe_cleanup_old_browser` L1828）自然排干。安全帽：pending 上限 3，满了等 slot（30 秒超时后**强清 refcount=0 的卡死条目**，L1908-1941）。"排水而非断闸"让回收对在途爬取零中断。

**会话与关闭**：`kill_session`（L1770）、`_cleanup_expired_sessions`（L2008，TTL 30 分钟）、`release_page/release_page_with_context`（L1801/L1808，后者负责 refcount 递减+旧浏览器善后）、`close`（L2019）。

### 2.4 三件套的另两件

- **browser_profiler.py**：交互式建档案（起浏览器让用户登录，存到 `user_data_dir` 供后续 `use_persistent_context` 复用）；`_listen_windows/_listen_unix/_listen_fallback` 三路信号监听应对平台差异；`shrink_profile` 是**模块级函数独立于类**——CLI 与云上传共用（NOTES-DIGEST batch-2-part-1）。
- **browser_adapter.py**：`BrowserAdapter` ABC 定义六方法契约（evaluate/setup_console_capture/setup_error_capture/retrieve_console_messages/cleanup_console_capture/get_imports，L24-56）；`PlaywrightAdapter`（L58）标准实现；`StealthAdapter`（L151）`_check_stealth_availability` **延迟探测** playwright_stealth 可用性（L159-166）+ `apply_stealth` 挂页面（L168）；`UndetectedAdapter` 对应 patchright（文件头 L14/L19 try/except 双导入保证未装 patchright 时回退）。文件头 L19 `from patchright.async_api import Page as UndetectedPage` 在 try 块内——可选依赖的导入纪律贯穿全家。

## 3. 外部连接（图谱边对照）

图谱中 browser_manager 出边：→ `async_configs.py`（L16）/`js_snippet/`（L14 load_js_script，setup_context 的 navigator_overrider 消费）/`config.py`（L15）/`utils.py`（L17 get_chromium_path）；**函数体内延迟导入**的 `browser_profiler.py`（三处）与 `browser_adapter.py`（StealthAdapter 一处）在图谱上表现为 depends_on 弱边而非 imports 硬边——这正是"延迟导入规避循环依赖"在图谱拓扑上的可观测签名。入边主力是 `async_crawler_strategy.py`（L25 imports）；`install.py` 亦延迟导入本模块（NOTES-DIGEST batch-1-part-3）。L8 顶层 `import psutil`（进程监控用）是本文件独有的重依赖。

## 4. 数据流：两次并发 get_page 的经过

```
task A: get_page(configA{screenshot=True})            L1593
 task B: get_page(configA{screenshot=True})  （同签名并发）
 ├─ _cleanup_expired_sessions（TTL 30min）             L1603
 ├─ [session_id 命中] 直返 + 刷新时间戳                 L1606
 ├─ 签名 = _make_config_signature(config)             L1718（含 browser_version）
 ├─ _contexts_lock 内：
 │    ├─ 命中 contexts_by_config[sig] → 复用           L1722
 │    └─ 未命中 → create_browser_context + setup_context L1726-1727
 │    ├─ refcount++（锁内）                            L1732-1735
 │    └─ LRU 满 → 选驱逐目标（锁内）                    L1730
 ├─ 锁外关被驱逐 context                                L1739-1743
 ├─ context.new_page()（失败则锁内 refcount-- 回滚）     L1746-1754
 ├─ _apply_stealth_to_page                             L1755
 ├─ _pages_served++ → _maybe_bump_browser_version      L1762-1766
 │    └─ 阈值到 → 版本 v→v+1，旧 sig 进 pending 排水     L1865-1901
 └─ return (page, context)

release_page_with_context(page)                        L1808
 ├─ refcount--；归零 → _maybe_cleanup_old_browser(sig)  L1827-1828
 └─ 旧浏览器最后一根稻草撤走 → 真关闭
```

## 5. 设计决策

1. **进程/上下文/连接三层各自池化**：ManagedBrowser（进程）、contexts_by_config（上下文签名池）、_CDPConnectionCache（CDP 连接）生命周期互不同步——进程可以换而连接保留（云租用），上下文可以驱逐而进程不动（内存回收）。合并成单一"浏览器对象"会把三种粒度的复用需求锁死在一起。
2. **签名缓存而非全局单 context**：不同 config（UA/viewport/cookies 不同）必须隔离，相同 config 复用省握手——`_make_config_signature`（L1443）是复用与隔离的分界线。替代方案（每请求新 context）在批量爬取下握手成本爆炸。
3. **排水式回收（bump version + drain）**：替代方案是到阈值直接 close 旧浏览器——在途页面全部报错。版本化让新请求自然分流，旧请求自然收尾，唯一代价是短暂的"双浏览器并存"内存峰值，`_max_pending_browsers=3` 给这个峰值封顶。
4. **锁的纪律：锁内记账、锁外 IO**：refcount 增在锁内（L1632 注释自证）、context.close 在锁外（L1638）、LRU 驱逐选中在锁内执行在锁外——把持锁时间压到最小，close 这种秒级 IO 绝不进锁。
5. **三件套解耦的代价与收益**：profiler/adapter 延迟导入让 manager 不被可选依赖绑架（不装 playwright_stealth/patchright 也能 import），代价是五处函数体内 import 的散落——新人找依赖关系时 grep 不到顶层 import，要看函数体。

## 6. 新人提示

- **内存涨先查三处**：`max_pages_before_recycle`（默认 0=不回收，长跑建议 500-1000）；`_max_contexts=20` 是签名缓存的 LRU 上限，config 变体太多会频繁驱逐（每次驱逐=关 context=丢 Cookie/登录态）；session TTL 30 分钟硬编码（L759），别指望 session 永生。
- 并发报 "Target page/context closed"（GH-1198 系）：已在 `_page_lock` 修，但你自己绕过 get_page 直接 `context.new_page()` 就会重新踩中——**永远走 get_page**。
- stealth 与 undetected 互斥地走不同链路：`enable_stealth` 建 StealthAdapter（manager 内 L790），`UndetectedAdapter` 走 patchright（strategy 层 L118 传入 use_undetected）。两个都想要不会叠加，只会走 undetected 分支（L790 条件 `not self.use_undetected`）。
- 代理凭据必须走 `proxy_config`（Playwright context 层认证），`--proxy-server` 旗里带 `user:pass@` 会被 Chromium **静默**忽略（L131-137 注释）——症状是"代理仿佛没生效但也没报错"。
- attachShadow 被猴补成强制 open（L1291-1295）：只开 `flatten_shadow_dom` 才发生。如果你的页面依赖 closed shadow root 的"防读"语义做反爬，会在这里被掰开。
- 想复用登录态：`BrowserProfiler.create_profile()` 产出的目录配 `user_data_dir` + `use_persistent_context=True`。注意 persistent context 的 UA 在启动时烧死（第 03 篇 L544-547 注释），事后 `config.user_agent` 改不动它。
