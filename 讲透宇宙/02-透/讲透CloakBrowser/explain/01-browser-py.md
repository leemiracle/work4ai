# 精讲 cloakbrowser/browser.py —— 启动核心：六入口与代理归一

## 角色定位

browser.py 是 cloakbrowser 的门面与启动核心：把 `playwright.chromium.launch` 包一层薄壳，`executable_path` 换成打补丁的隐身 Chromium 二进制，其余返回原生 Playwright 对象（drop-in）。六个入口按"同步/异步 × 三形态"展开——`launch` browser.py:56、`launch_async` browser.py:154、`launch_persistent_context` browser.py:246、`launch_persistent_context_async` browser.py:374、`launch_context` browser.py:504、`launch_context_async` browser.py:605。

## 内部结构

六入口结构高度对称；其后是后端解析 `_resolve_backend` browser.py:736（参数>`CLOAKBROWSER_BACKEND` env>默认 playwright，browser.py:744 起按后端导入）与工具群：

- `_VIEWPORT_UNSET` 哨兵 browser.py:31：`object()` 区分"没传"与"显式 None"，前者注入 `DEFAULT_VIEWPORT`（config.py:69=1920×947），后者 `no_viewport=True`。
- `ProxySettings` TypedDict browser.py:48：兼容 Playwright 代理字典协议。
- close() 补丁 browser.py:134-142：finally 里补 `pw.stop()` 防 driver 泄漏；context 入口同理 browser.py:585-593，关闭链 context→browser→pw 三级。
- `build_args` browser.py:972：合并 stealth 默认参数、用户 args、timezone/locale flag、扩展路径。
- `_resolve_proxy_config` browser.py:1152：代理三形态归一（见设计决策）。
- `maybe_resolve_geoip` browser.py:898 / `_resolve_webrtc_args` browser.py:931：前者从代理出口 IP 反查时区/locale，后者把 `--fingerprint-webrtc-ip=auto` 换成真实出口 IP。

## 外部连接

import 侧：`config.py` browser.py:22、`download.ensure_binary` browser.py:23、`human.config` browser.py:24、`widevine.seed_widevine_hint` browser.py:25；humanize/geoip 为函数内延迟导入（browser.py:146、912），不装可选依赖也能启动。被 import：包入口 `__init__.py:14` re-export 六入口+`ProxySettings`+`build_args`+`maybe_resolve_geoip`。测试守护六件套：tests/test_launch（入口冒烟）、test_proxy（直测 `_parse_proxy_url`/`_resolve_proxy_config`）、test_build_args（tz/locale 注入）、test_launch_context、test_persistent_context、test_backend（patchright 切换）。

## 数据流

`launch()` 纵向流水线：`_resolve_backend` → `ensure_binary()`（首用触发下载）→ `maybe_resolve_geoip`（tz/locale/exit_ip 三元组）→ `_resolve_proxy_config`（proxy_kwargs + extra_args）→ `_resolve_webrtc_args` → 出口 IP 兜底注入 `--fingerprint-webrtc-ip` browser.py:115-117 → `build_args` 去重合并 → `pw.chromium.launch(..., ignore_default_args=IGNORE_DEFAULT_ARGS)` browser.py:124-131 → close() 补丁 → humanize 时 `patch_browser` browser.py:149。persistent 入口多一步 `seed_widevine_hint` browser.py:340（向 profile 播 Widevine 提示防 DRM 检测）。

## 设计决策

1. **时区/locale 走二进制 flags 而非 CDP 仿真**——最核心的反检测决策，注释钉版 browser.py:325-326 与 559-561：Playwright 的 context kwargs（timezoneId/locale）走 CDP Emulation 域，是反检测脚本的可识别信号；`--fingerprint-timezone`/`--lang` 是源码级 flag，renderer 直读 CommandLine，进程级生效覆盖全部 context。
2. **代理三形态归一** browser.py:1152：SOCKS5 一律转 `--proxy-server` 直传 browser.py:1167-1178，绕开 Playwright 的 CDP 认证拦截器，Chrome 原生解析 URL 内凭据；HTTP(S) 带凭据且平台/版本双达标时同样内联直传 browser.py:1184-1191，抢发 Proxy-Authorization 免 407 往返（#182）；无凭据才回落 Playwright proxy dict。凭据特殊字符由 `_normalize_socks_string_url` browser.py:830 重编码（#157 截断 bug）。
3. **能力门控**：`_HTTP_PROXY_INLINE_AUTH_MIN_VERSION = "146.0.7680.177.5"` browser.py:1128 + 平台白名单 `{"linux-x64","windows-x64"}` browser.py:1129——内联认证是二进制补丁能力，旧版/其他平台没有 preemptive auth 补丁绝不能走此路径（版本比较 browser.py:1141）。
4. `IGNORE_DEFAULT_ARGS`（config.py:34 = `--enable-automation`、`--enable-unsafe-swiftshader`）剥掉 Playwright 默认注入的自动化暴露 flag。
5. `launch_context_async` 捕获 `BaseException` browser.py:701-708：`asyncio.CancelledError` 继承自它，漏捕会在任务取消时泄漏进程。
6. `build_args` 去重优先级"stealth 默认 < 用户 args < 专属参数"browser.py:983-984；有头或 Windows 自动补 `--ignore-gpu-blocklist` browser.py:998-999（Docker/Xvfb 的 WebGL #56 与 Windows WebGPU）。

## 新人提示

- 一步到位用 `launch_context`；跨会话 cookies/localStorage 或过 BrowserScan incognito 扣分（browser.py:268-269）才用 persistent 系。
- `timezone` 与 `timezone_id` 双参数等价（`_resolve_timezone` browser.py:34 静默吞并）。
- patchright 后端压 CDP 信号（助 reCAPTCHA v3 Enterprise）但**破坏代理认证与 add_init_script**（browser.py:90-91 docstring），带凭据代理别切。
- 任务书行号逐一核实全命中，无勘误；易错点：代理凭据并非总走 Playwright，调 SOCKS5 别拿 CDP 认证弹窗的假设。

<!-- chars: 3495 -->
