# 04 · 浏览器线：browser_manager / browser_profiler / browser_adapter

> 源码：`crawl4ai/browser_manager.py`（2147 行）、`browser_profiler.py`（1402 行）、`browser_adapter.py`（413 行）。锚基于 commit cae74b2 源码核实。

## 一、角色定位

图谱 **L04「浏览器引擎与网络策略」** 三支柱，tour step-04「浏览器双引擎」主战场。分工：**browser_manager** 管浏览器怎么起、连接怎么共享、页面发给谁；**browser_profiler** 管身份怎么造——交互式登录收割 user_data_dir、profile 增删查与瘦身，外加 builtin 浏览器启动器（install.py:99/cli.py:718 复用）；**browser_adapter** 管脚本注入——把 Playwright/stealth/patchright 三通道统一成 evaluate 接口供 async_crawler_strategy 消费。图谱边看点：profiler 持 manager 起浏览器，manager 又 import profiler 委托 profile CRUD（browser_manager.py:481-529）——双向引用；adapter 出边为零。

## 二、内部结构

### browser_manager.py——三件套

**ManagedBrowser（58-602）**：子进程奶妈。`build_browser_flags`（84-147）拼 Chromium 命令行：18 个基础 flag 含 `--disable-blink-features=AutomationControlled`；**stealth 模式刻意保留 GPU/WebGL**——注释点明 anti-bot 传感器把无 WebGL 视为 headless 特征（115-119）；text_mode 连 JS 图片一起禁（131-139）；代理只传 `--proxy-server=` 不带凭据（143-147）。`start`（188-293）：给了 cdp_url 直接返回；起进程前清端口占用——Windows 用 psutil 双条件杀（216-228），macOS/Linux 用 `lsof`（229-240）；随后验活+崩溃监控（322）。

**_CDPConnectionCache（604-696）**：类级缓存把归一化 cdp_url 映射到 `(playwright, browser, ref_count)`（613）。`acquire`（627-659）锁内查缓存：命中且 `is_connected()` 计数 +1 复用；死连接清残留重建——按 `use_undetected` 分流 patchright/playwright（645-648），连接失败**停掉刚起的 driver 再抛**（651-656 防泄漏）。`release`（661-680）归零才真关；锁懒建绑定事件循环（619-625）。开关 `cache_cdp_connection=True`：多 manager 共享一条 Playwright 子进程+WebSocket。

**BrowserManager（697-2147）**：Playwright 上下文统一入口。`start`（806-835）是事务壳：`_start_impl` 抛任何异常都回滚半启动状态（失败的 `__aenter__` 不触发 `__aexit__`）。`_start_impl`（836-995）三分支：缓存 CDP / patchright / playwright。连接键 `_compute_browser_endpoint_key`（996-1020）：CDP 用归一化 URL、managed 用 `cdp:http://host:port`、独立实例用 `instance:{id(self)}`——**同一浏览器被多个 manager 连接时共享同一份页占用账本**。`_normalize_cdp_url`（1022-1040）把 ws://…/devtools/browser/xxx、http://…?browser_id=xxx 折叠成 `cdp:http://host:port`。页账本三方法（1042-1059）操作类级 `_global_pages_in_use`。`_verify_cdp_ready`（1061-1103）对 HTTP 端点拼 `/json/version` 探活，5 次指数退避，ws:// 放行。

**会话与上下文复用**。`get_page`（1593-1769）三档：①session_id 已在 `self.sessions`——复用 (context, page) 刷新时间戳（1606-1610），即**粘性会话**；②managed + create_isolated_context——按 `_make_config_signature`（1443-1487）签名缓存上下文：只哈希影响 context 的字段（proxy/locale/timezone/geolocation/override_navigator/simulate_user/magic + _browser_version——白名单法），超限 LRU 淘汰**零引用**上下文、close 出锁（1490-1521）；每爬总新 page（1648 防导航冲突）；③兜底共享 default_context。`_max_contexts = 20`（769）；`kill_session`（1770）按 ID 关页面；_browser_version 一 bump 强制换新实例（1837）。

### browser_profiler.py——身份工厂

**ShrinkLevel（29-34）**五档枚举；**KEEP_PATTERNS（40-56）白名单式缩减**——「留什么」而非「删什么」：aggressive 档只留 Network/Cookies/Local Storage/IndexedDB/Preferences/storage_state.json 六项；storage_state.json（Playwright 便携 cookie 格式）**所有档必保**；Cookies 兼容根目录（老 Chrome）与 Network/（Chrome 96+）。`shrink_profile`（83-133）支持 dry_run；Default/ 子目录自动切目标（120）。

**BrowserProfiler.create_profile（382-623）**：交互式造身份——headless=False 起真浏览器供手动登录，三平台监听关窗（196/252/322：Windows 消息/Unix 信号/stdin 线程）；关窗收割 user_data_dir，可选 shrink。**launch_builtin_browser（1179-1272）**：builtin 后勤——pid 判活在跑直接返回 cdp_url（1194-1197），否则起 ManagedBrowser 登记 pid/cdp_url；配套 status/kill（1355）。

### browser_adapter.py——执行通道

`BrowserAdapter` ABC（24-56）六接口：evaluate、console 三段式捕获、error 捕获、get_imports。**PlaywrightAdapter**（58-149）原生事件。**StealthAdapter**（151-268）：构造时探测 playwright_stealth（159-166）——不可用**静默降级**，可用则 `Stealth().apply_stealth_async(page)`。**UndetectedAdapter**（271-411）：patchright 通道；evaluate 关键分支（277-290）——表达式含 `__console/__captured/__error/window.__` 时**不用隔离上下文**（要读注入的捕获全局变量），其余 isolated_context=True 防指纹泄漏；控制台捕获改走 `add_init_script` JS 注入（292-331）。

## 三、外部连接（图谱边）

browser_manager 出边 6（含 js_snippet——反爬 JS 武器库经 manager 注入）入边 2。profiler 出边 4 入边 5（install/__init__/cloud.cli/browser_manager/cli）。adapter 出边 0 入边 3，无环叶子。三文件均不被 arun 直接调：链路 arun → strategy.crawl → BrowserManager.get_page →（必要时）ManagedBrowser.start / CDP 缓存。

## 四、数据流

冷启动：arun → strategy → BrowserManager.start → 选通道 → managed 时拉子进程 → connect_over_cdp。页面分配：get_page 按 session_id → 签名缓存 → default 三档。脚本执行：按 enable_stealth/use_undetected 选 adapter → evaluate(js_snippet)。身份流：CLI `profiles create` → 有头登录 → 关窗收割 → shrink 落盘 → `BrowserConfig(user_data_dir=...)` 消费。builtin：install/CLI → launch_builtin_browser → 后台常驻 → `browser_mode="builtin"` 连其 CDP。

## 五、设计决策

1. **连接键归一化是共享前提**——三种 URL 形态折叠成一键，页账本与连接缓存跨实例命中；独立浏览器用 `id(self)` 隔离。
2. **LRU 只挑零引用、close 出锁**（1490-1521）——防死锁也防拆梯子；_browser_version 是「软重启」开关。
3. **代理凭据不进命令行**（143-147）——Chromium 忽略内联凭据且命令行对同机进程可见，认证收敛 context 层。
4. **adapter 可用性探测而非硬依赖**——stealth/patchright 缺席降级；profile 缩减用白名单，新目录天然落「删」侧，登录材料永不被误删。

## 六、新人提示

- **`cache_cdp_connection=True` 与 `use_undetected=True` 组合坑**：缓存键只有 cdp_url 不含 use_undetected（627）——patchright 建的缓存连接会被后来的非 undetected 请求直接复用，同端点混用两模式拿到「错」通道且无告警。
- **ShrinkLevel.MINIMAL 丢 Session Storage/Preferences**：依赖站点 session 的登录态从 AGGRESSIVE 起步。
- **builtin 浏览器寿命长于爬虫**：其进程在爬虫 close 后仍在（pid 判活），实验间状态会串；`crawl4ai browser kill` 显式清理。
- **stealth 与 GPU flags**（115-119）：enable_stealth=True 时别在 extra_args 加 `--disable-gpu`，等于交出 WebGL 指纹。
- **UndetectedAdapter.evaluate 的隔离判定是字符串嗅探**（277-284）：自定义 JS 恰含 `window.__` 前缀会命中非隔离分支，避开保留前缀。
