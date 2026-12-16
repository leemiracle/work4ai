# cloakserve — 单端口 CDP 多路复用服务器

## 角色定位

`bin/cloakserve` 是 883 行无扩展名 Python 可执行文件，CloakBrowser 的服务化形态：把多个打补丁隐身 Chromium 进程聚合在单一端口后的 CDP 多路复用器。库形态每次 launch() 起进程；cloakserve 常驻，客户端用 `pw.chromium.connect_over_cdp("http://host:9222?fingerprint=12345")`（cloakserve:12）远程接入。核心价值是**按 fingerprint seed 隔离浏览器身份**——每个 seed 独占一个 Chrome 进程与 user-data-dir，不同身份指纹互不串味；同时把 Chrome 实际监听的私有端口段（起点 BASE_CDP_PORT=5100，cloakserve:64）藏在公网单端口后。

## 内部结构

五段。**Origin 守卫**：`_origin_is_allowed`（cloakserve:105）+`_reject_untrusted_origin`（cloakserve:144）+可信来源表 TRUSTED_WS_ORIGINS（cloakserve:68，devtools 两种 scheme）。**进程管理**：数据类 ChromeProcess（cloakserve:160，seed/Popen/cdp_port/user_data_dir）与池 ChromePool（cloakserve:174），池内维护 per-seed asyncio 锁（cloakserve:202）、连接计数（cloakserve:199）与空闲回收任务表（cloakserve:200）；惰性启动 get_or_launch（cloakserve:286）串起 seed 校验（SAFE_SEED_RE cloakserve:66）、geoip（cloakserve:338）、参数组装（build_args cloakserve:354）与就绪轮询 _wait_for_cdp（cloakserve:443）。**参数解析**：parse_connection_params（cloakserve:476）把查询串映射为 seed/timezone/locale/proxy/geoip，未列名参数泛化成 `--fingerprint-{key}={val}`（cloakserve:503）。**处理器**：handle_json_version（cloakserve:554）/handle_json_list（cloakserve:596）按种子改写 webSocketDebuggerUrl；proxy_cdp_websocket（cloakserve:642）做双向 WebSocket 代理。**CLI 与 main**（cloakserve:827）注册路由，种子路由（cloakserve:863）必须先于默认路由（cloakserve:865）注册才能先匹配。

## 外部连接

上游两条：cloakbrowser.browser 的 build_args/maybe_resolve_geoip/_resolve_webrtc_args 等（cloakserve:41）——与库形态共享启动参数逻辑，补丁面与 launch() 一致；cloakbrowser.download.ensure_binary（cloakserve:42）保证二进制就位。Web 栈 aiohttp（服务端）+websockets 库（连本机 Chrome）。下游是任意 CDP 客户端与容器反代——识别 X-Forwarded-Host/X-Forwarded-Proto（_external_host cloakserve:519、_ws_scheme cloakserve:512）。测试侧因目标无 .py 扩展名，用 importlib SourceFileLoader 加载（test_cloakserve.py:18）。

## 数据流

典型连接：GET /json/version?fingerprint=X → parse_connection_params → get_or_launch 发现 seed 未运行，组装参数（--fingerprint=X cloakserve:342、--proxy-server cloakserve:346、WebRTC IP cloakserve:349）、起进程（cloakserve:380）、轮询就绪 → 取本机 Chrome 原始 JSON → 改写 webSocketDebuggerUrl 为 `ws(s)://公网host/fingerprint/X/devtools/browser/<guid>`（cloakserve:592，guid 从原 URL 尾段提取 cloakserve:589）→ 客户端拿改写后 URL 发 WebSocket → handle_ws_seed（cloakserve:712）先过 Origin 守卫，pool.connect 计数+1（cloakserve:727），进入 proxy_cdp_websocket：client_to_cdp（cloakserve:654）与 cdp_to_client（cloakserve:666）两协程对拷消息，任一结束即取消另一个（cloakserve:678）→ 断开 finally pool.disconnect（cloakserve:732），计数归零则 _schedule_idle_cleanup（cloakserve:257）在 idle_timeout 后杀进程删目录。

## 设计决策

**为何按 seed 独立进程**：指纹是进程级状态（canvas 噪声等由 --fingerprint 补丁注入进程），一个进程无法同时扮演两个身份；独立 user-data-dir（cloakserve:364）还隔离 cookie/storage 防身份关联。**为何单端口+URL 改写**：Chrome 只绑 127.0.0.1（cloakserve:374），多进程多端口对客户端不友好；seed 编进 URL 路径后 WebSocket 自路由，服务器无需会话表。**Origin 守卫防什么**：恶意网页 JS 可发 new WebSocket 连本地端口，浏览器自动带 Origin——守卫放行无 Origin 的非浏览器 CDP 客户端（cloakserve:111）、devtools 可信来源（cloakserve:119）与 Origin 恰等于 loopback Host 的情形（cloakserve:139），挡的是浏览器 CSRF 劫持本地 CDP。**first-launch-wins**（cloakserve:325）：seed 已运行即忽略新参数——身份中途换 timezone 会指纹自相矛盾。**_safe_rmtree 拒删 data_dir 外路径**（cloakserve:207）：正则之外的最后防线。**容器判定**（cloakserve:877）：容器绑 0.0.0.0、裸机默认 127.0.0.1 最小暴露。

## 新人提示

最重要勘误在测试文件：test_cloakserve.py 存在**两个同名 TestHandlerURLRewriting 类**（test_cloakserve.py:223/396）。Python 类重定义后者遮蔽前者——pytest 只收集第二个，第一个类里真正调用 handler 的两个强测试 test_json_version_uses_forwarded_host_and_proto（test_cloakserve.py:270）与 test_json_list_uses_forwarded_host_and_proto（test_cloakserve.py:287）**从未运行（死测试）**；实际执行的是第二个类，其 _rewrite_version/_rewrite_list_entry（test_cloakserve.py:399/408）把 handler 改写逻辑复刻成纯函数自证——handler 本身改坏这些测试不会发现。另注意：无 seed 连接走 __default__ 保留键（cloakserve:67），真实指纹取随机五位数（cloakserve:307）——"无指纹"其实也有指纹；进程清理 _cleanup_process（cloakserve:412）会连 user-data-dir 一起删，持久化别依赖默认 data_dir。

<!-- chars: 3440 -->
