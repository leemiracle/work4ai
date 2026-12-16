# 07 · web_browser 工具束：给 SWE-agent 装一双看得见的眼睛

> 源码锚全部来自 `/usr-data/data2/repos/agent-repos/agent-projects/SWE-agent/tools/web_browser/`，行号经 Read 逐一核实（2026-11-22）。

## 一、角色定位：工具束里的"异类"

SWE-agent 的 `tools/` 目录里绝大多数工具束（windowed、search、submit……）都是纯 shell 命令包装，唯一一个带常驻服务进程的就是 `web_browser`。它把一个完整的 Playwright 浏览器塞进 docker 沙箱，再以"Flask 后端 + 17 个瘦客户端命令"的客户端-服务器架构暴露给 agent——agent 每敲一条 `click_mouse 100 200`，实际是向本机 19321 端口的常驻 server 发一条 HTTP POST。

为什么这么做？Playwright 的 `sync_api` 不能并发调用、浏览器生命周期远长于单条命令，"命令即进程"的工具模型与"浏览器即会话"的现实冲突了。web_browser 的答案：浏览器隔离在长寿进程里，每条命令做成无状态 HTTP 调用。这是全仓唯一一处"工具束内嵌 C/S 架构"，也是 SWE-agent 从纯 SWE 走向 CTF benchmark（本系列 10 篇 CSAW web 题）的基础设施。一句话：**其余工具束是"命令包装器"，web_browser 是"微型浏览器云服务"**。

## 二、内部结构：三层堆叠

```
bin/（17 个客户端脚本，每脚本=一个 agent 可调命令）
  └─ lib/web_browser_utils.py（send_request HTTP 通道 + 响应/截图打印）
       └─ HTTP → localhost:19321
bin/run_web_browser_server（Flask 18 端点，常驻）
  └─ lib/browser_manager.py（BrowserManager 19 方法，Playwright 生命周期）
       └─ lib/web_browser_config.py（ClientConfig/ServerConfig 双 dataclass）
```

**服务端核心 `lib/browser_manager.py`（326 行）**：`BrowserManager` 类起于 browser_manager.py:141，共 19 个方法。`__init__`（browser_manager.py:144）读全局 `config = ServerConfig()`（browser_manager.py:14）并立即调 `_init_browser()`；`_validate_browser_type`（browser_manager.py:160）只放行 `SUPPORTED_BROWSERS = {"chromium", "firefox"}`（browser_manager.py:16）；`_init_browser`（browser_manager.py:171）`sync_playwright().start()` 后按 `browser_type` 反射取 launcher，配了 `chromium_executable_path` 且文件存在则显式传入（browser_manager.py:175-181），否则打警告回落默认（browser_manager.py:182-185）。页面惰性创建：`_ensure_browser`（browser_manager.py:199）首次调用才建 viewport 与 page 并把鼠标移到 (0,0)。

**Flask 服务端 `bin/run_web_browser_server`（394 行）**：18 个端点（`@app.route` 全数核实）。GET 三个：`/info`（run_web_browser_server:97）、`/screenshot`（run_web_browser_server:137）、`/console`（run_web_browser_server:370）；其余 15 个全 POST：`/close`（:109）、`/set_window_size`（:117）、`/click`（:144）、`/double_click`（:168）、`/move`（:191）、`/drag`（:214）、`/type`（:250）、`/scroll`（:263）、`/execute_script`（:276）、`/back`（:289）、`/forward`（:301）、`/reload`（:313）、`/wait`（:325）、`/keypress`（:337）、`/goto`（:358）。`main()` 里 `app.run(host="0.0.0.0", port=config.port, threaded=False, ...)`（run_web_browser_server:386）——`threaded=False` 把并发在服务端自己关死。

**双 dataclass 配置 `lib/web_browser_config.py`（31 行）**：`ClientConfig`（web_browser_config.py:9）管 port 默认 8009（web_browser_config.py:12）、autoscreenshot 默认开（web_browser_config.py:13）、screenshot_mode（web_browser_config.py:14）三件事；`ServerConfig`（web_browser_config.py:19）承载窗口宽高 1024×768（web_browser_config.py:23-24）、headless（:25）、截图延迟 0.2s（:26）、浏览器类型（:27）、重连超时 15s（:28）、双浏览器可执行路径（:29-30）、准星 DOM id（:31）。同一文件喂两端，靠环境变量区分实例。

## 三、外部连接：谁在用它

- **install.sh 装配链**（tools/web_browser/install.sh）：给 `/root/python3.11` 专用解释器装 `flask requests playwright`（install.sh:3）与 chromium 依赖（install.sh:4）；系统已有 `/usr/bin/google-chrome`/`chromium`/`google-chrome-stable` 时直接设 `WEB_BROWSER_CHROMIUM_EXECUTABLE_PATH` 复用（install.sh:6-11），否则 `playwright install chromium` 下载（install.sh:13）。随后导出 `WEB_BROWSER_SCREENSHOT_MODE=print`（install.sh:16）与 `WEB_BROWSER_PORT=19321`（install.sh:18），后台拉起 server、日志进 `/root/.web_browser_logs/`（install.sh:20-22）。**端口 19321 是 install.sh 的运行时覆盖，dataclass 的 8009 只是兜底默认**——新人最常踩的口径差。
- **config.yaml 工具声明**（tools/web_browser/config.yaml）：17 个工具一一对应 17 个 bin 客户端脚本，从 `open_site`（config.yaml:2）到 `get_console_output`（config.yaml:152），每条带 signature/docstring/arguments 三元组，`click_mouse` 还有 `enum: ["left", "right"]` 按钮枚举（config.yaml:37）——这份 YAML 就是 agent 看到的"说明书"。
- **测试页 `test_console.html`**：单行页面加载即打 log/error/warn 三条消息，专供 `get_console_output` 端到端验证。
- 上游：主框架在工具装载阶段按 config.yaml 注册命令表（本系列 06 篇）；CTF benchmark（10 篇）靠它解 web 题。

## 四、数据流：一次点击的完整旅程

以 `click_mouse 100 200 right` 为例：

1. **客户端** `bin/click_mouse`：argparse 三参数，`button` 默认 `left` 且 `choices=["left","right"]`（click_mouse:39），`click()` 组装请求体发往 `/click`（click_mouse:21-32）。
2. **HTTP 通道** `send_request`（web_browser_utils.py:78-95）：非 200 打 `INTERNAL ERROR`（web_browser_utils.py:85），业务错误打 `ACTION ERROR` 连同 metadata（web_browser_utils.py:88-94）——**错误永远走 stderr 规范化格式，绝不抛栈给 agent**。
3. **服务端** `/click` 视图（run_web_browser_server:144-165）：三个装饰器叠罗汉——`@validate_request` 校验必填键（本体 web_browser_utils.py:31-52）、`@catch_error` 兜异常（web_browser_utils.py:55-63）、`@require_website_open` 保证先开过页面（run_web_browser_server:49-58）。坐标过 `validate_coordinates`（browser_manager.py:269-272）后持 `_browser_lock`（browser_manager.py:193-197，RLock 上下文）执行 `page.mouse.click`（run_web_browser_server:162）并更新鼠标位置（run_web_browser_server:163）。
4. **响应组装** `create_response`（run_web_browser_server:86-94）：`return_screenshot=True` 时叠加 `take_screenshot()` 结果，再无条件合并 `_get_response_metadata()`（run_web_browser_server:61-83）——Browser 类型、鼠标位置、viewport、当前 URL、页面标题、滚动位置、页面全尺寸、可视尺寸八项，全部回传模型。
5. **截图管线** `take_screenshot`（browser_manager.py:250-267）：先注入十字准星 JS（`CROSSHAIR_JS` 在 browser_manager.py:18-62，两条红线 DOM、`zIndex 2147483647` 顶格），带"页面没加载完就重试"的 hack 循环（browser_manager.py:253-259，注释自认是 hack），`time.sleep(screenshot_delay)` 后 `page.screenshot(type="png")`（browser_manager.py:261），删准星（browser_manager.py:243-248），base64 编码返回并自增 `screenshot_index`（browser_manager.py:263-267）。
6. **客户端落盘** `_autosave_screenshot_from_response`（web_browser_utils.py:120-123）按 `ScreenshotMode` 分流（枚举 web_browser_utils.py:13-16）：SAVE 写 `latest_screenshot.png` 并打 markdown 引用（web_browser_utils.py:110-113），PRINT 直接嵌 `data:image/png;base64` URI（web_browser_utils.py:114-115）。install.sh 设的是 print 模式——截图以 base64 直接进 agent 上下文，多模态模型当场"看见"画面。

键盘路径：`/keypress`（run_web_browser_server:337-355）把键序列解析成"前面全 key_down、末键 key_press、再逆序 key_up"的组合键协议（run_web_browser_server:349-353），键名查 `KEY_MAP`（browser_manager.py:75-138，约百条别名→Playwright 码，`ctrl_or_meta` 在 browser_manager.py:105）。控制台路径：`_setup_console_listener`（browser_manager.py:310-319）在 page 挂 `console` 事件攒缓冲，`/console` 拉取后**清空缓冲**（browser_manager.py:321-326 的 copy-then-clear）。

## 五、设计决策：六个值得咀嚼的取舍

1. **threaded=False + RLock 双保险**：Flask 单线程（run_web_browser_server:386）本已串行化请求，BrowserManager 仍持 `threading.RLock`（browser_manager.py:151）——锁的正确性不依赖 server 配置。
2. **准星是"画上去再擦掉"的**：无头模式不渲染光标，方案是截图前注入两条红线 DOM、截完即删（browser_manager.py:235-248）——不污染页面状态，代价是那段重试 hack（browser_manager.py:253-259）。
3. **metadata 无条件回传**：哪怕 `return_screenshot=False`，八项页面元数据也随每个响应返回（run_web_browser_server:91-93）——用少量 token 换空间感知，是纯坐标操作的补偿器。
4. **URL 归一化做了两遍**：服务端 `normalize_url`（web_browser_utils.py:18-28），客户端 `open_site` 又判一次本地文件（open_site:23-24）。冗余但无害——客户端让 file:// 场景在发请求前确定，服务端兜住其余客户端。
5. **键组合的 down/press/up 协议**：不做任意修饰键状态机，把列表语义限定为"同时按住"（run_web_browser_server:349-353），简单且覆盖全部日常组合。
6. **cleanup 三重保险**：`atexit` + SIGINT + SIGTERM 都挂 `cleanup_on_exit`（run_web_browser_server:41-43），`cleanup()`（browser_manager.py:216-233）逐个关 page/browser 并 `playwright.stop()`，异常全吞（browser_manager.py:231）——守护进程死了也不留僵尸浏览器。

**勘误一则**：知识图谱 config.yaml 节点摘要称"16 个浏览器操作工具"，实测为 **17** 个工具声明（多出 `get_console_output`，config.yaml:152）——图谱计数漏一，以源码为准。

## 六、新人提示

- **先看 install.sh 再读代码**：端口 19321、print 截图模式、系统 chrome 复用三件事只在 install.sh 发生，dataclass 默认值与运行时真相有偏差。
- **所有 bin 脚本共享同一模板**：`sys.path.insert(0, ../lib)`（click_mouse:8-9）+ `ClientConfig()` + `send_request` + 打印三件套，读懂 click_mouse 就读懂全部 17 个客户端。
- **调试顺序**：先 `curl localhost:19321/info` 验 server 活着，再查日志（install.sh:22 落点），最后才是客户端脚本。
- **改 KEY_MAP 注意大小写**：`get_key`（browser_manager.py:288-293）统一 `key.lower()` 查表，browser_manager.py:134-137 的大写别名是冗余防御——新键只需加小写形式。
- **别在 /goto 之外的地方开页面**：`/goto`（run_web_browser_server:358-367）是唯一不带 `@require_website_open` 的导航端点，`/close` 之后其它端点都会被 run_web_browser_server:54-55 挡住。
- **console 缓冲读即清**：想留日志要在拿到 `/console` 响应后自己存，server 端不持久化（browser_manager.py:324-325）。
