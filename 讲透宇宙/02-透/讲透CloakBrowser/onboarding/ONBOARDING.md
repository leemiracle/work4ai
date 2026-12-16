# CloakBrowser 新人上手指南（ONBOARDING）

> CloakHQ/CloakBrowser —— 反检测浏览器自动化：**打补丁隐身 Chromium（C++ 源码级指纹）+ Python/JS 双语言 wrapper**。
> 本地仓：/usr-data/data2/repos/ai-trending/CloakBrowser（HEAD b06499b，wrapper v0.3.31 / Chromium 146.0.7680.177.5）
> 图谱：仓内 `.understand-anything/knowledge-graph.json`（350 节点/701 边/14 层/14 步 tour，validator 0 issues，fingerprints 116 文件）

## 1. 项目一句话与定位

CloakBrowser 卖的不是"另一个 stealth 插件"，而是**换掉浏览器本身**：上游发布按 C++ 源码打补丁的 Chromium 编译产物（指纹在二进制层就是真的），本仓全部代码是围绕它的 wrapper——管理二进制下载、组装启动参数、在 Playwright/Puppeteer API 之上叠加拟人行为层。README.md:282 的注释是全项目哲学的浓缩：时区/locale "sets binary flags — no detectable CDP emulation"——**凡能进二进制/启动参数的绝不走 CDP 运行时仿真**，因为仿真本身可被检测。运行时只兜三件事：拟人输入行为、CDP 隔离世界求值、代理身份联动（geoip/WebRTC IP）。合规边界写在 BINARY-LICENSE.md：wrapper 源码 MIT，编译产物归 CloakHQ 所有、免费使用但限分发。

## 2. 技术栈与双语言形态

- **Python 侧**：`cloakbrowser/` 包（pyproject.toml，hatchling 构建，版本动态取自 _version.py），依赖 playwright，四组 extra——geoip（pyproject.toml:58 附近）/patchright/serve/dev；`python -m cloakbrowser` 提供 install/info/update/clear-cache 四命令（__main__.py）。
- **JS 侧**：`js/` 目录独立 npm 包（js/package.json:cloakbrowser@0.3.31，三导出入口 `. / ./puppeteer / ./human`），peer 依赖 playwright-core/puppeteer-core，TypeScript strict + ES2022（js/tsconfig.json）。
- **两侧刻意镜像**：config.py↔config.ts、download.py↔download.ts、browser.py↔playwright.ts、human/↔human/——读通一侧即可平移另一侧；CI 也是双轨（.github/workflows/ci.yml:16 python 3.12 + :28 Node 20）。
- 版本一致性由发布流水线硬校验：publish.yml:49 的 validate-version job 断言 git tag ↔ cloakbrowser/_version.py ↔ js/package.json 三方一致（:52-55 提取比对）。

## 3. 目录导览（对照图谱 14 层）

- `cloakbrowser/` —— Python 核心（L03-L05 层）：config.py 238 行配置中心、download.py 578 行二进制管理、browser.py 1196 行启动核心、human/ 10 文件拟人层（同步/异步双轨镜像）。
- `js/src/` —— JS 核心（L06-L09 层）：顶层 11 文件（args/cli/config/download/geoip/index/playwright/proxy/puppeteer/types/widevine）+ human/ 7 文件 Playwright 版拟人 + human-puppeteer/ 3 文件 Puppeteer 版拟人。
- `bin/` —— 服务化（L10 层）：cloakserve 883 行无扩展名 Python（CDP 多路复用服务器）、cloaktest 三行隐身巡检、docker-entrypoint.sh。
- `examples/` + `js/examples/` —— 集成生态（L12 层）：browser-use/crawl4ai/crawlee/langchain/scrapling/selenium/undetected-chromedriver/Stagehand/Lambda 十余种接线模式。
- `tests/`（21 py + 2 mjs）与 `js/tests/`（12 ts）—— 双语言测试网（L13/L14 层）。
- 容器与 CI（L11 层）：Dockerfile、examples/integrations/aws_lambda/Dockerfile、三 workflow。

## 4. 核心链路：一次 launch() 发生了什么

1. `import cloakbrowser` → barrel（__init__.py）重导出 launch 家族与 stealth args。
2. `launch()`（browser.py:56）→ `_resolve_backend`（browser.py:736）选 playwright（默认）或 patchright 后端。
3. 代理归一：`_resolve_proxy_config`（browser.py:1152）吃字符串/ProxySettings 字典/环境变量三形态；SOCKS 走 URL 重构（browser.py:830），HTTP 内联凭据有版本+平台双门槛——`_HTTP_PROXY_INLINE_AUTH_MIN_VERSION = "146.0.7680.177.5"`（browser.py:1128）且仅 linux-x64/windows-x64（browser.py:1129）。
4. 身份联动：传 proxy 且未显式给时区 → `maybe_resolve_geoip`（browser.py:898）→ geoip.py:54 `resolve_proxy_geo` 经代理出口 IP（ipify/checkip 双源）查 GeoLite2-City.mmdb 自动对齐时区/locale，私网 IP 直落默认；WebRTC 防泄漏由 `_resolve_webrtc_args`（browser.py:931）注入 `--fingerprint-webrtc-ip`。
5. `build_args`（browser.py:972）汇点：config.py:40 `get_default_stealth_args` 按 seed+platform 生成的隐身参数 + 时区/locale 二进制 flags + 用户 extra args 合并去重。
6. 首用触发 `ensure_binary`（download.py:73）：下载打补丁 Chromium → SHA256SUMS 校验（download.py:176）→ tar/zip 解包+单层扁平化（download.py:345）+清 macOS 隔离属性（download.py:379）。
7. `humanize=True` 时注入拟人层（见第 5 节）；Widevine DRM 由 widevine.py:64 `seed_widevine_hint` 播种 hint（用户需自备 CDM 目录，幂等+kill switch）。

## 5. 拟人层：本仓最深的工程

human/__init__.py 2658 行（Python 侧最大文件）做三件事：

- **CDP 隔离世界**：`_SyncIsolatedWorld`（human/__init__.py:60）/_AsyncIsolatedWorld（:130）用 `Page.createIsolatedWorld` 求值 `isInputElement`（:215）/`isSelectorFocused`（:284）等判定——普通 evaluate 会在页面世界留下可被反检测脚本抓到的猴子补丁痕迹与调用栈，隔离世界对主世界不可见。这是 issue #110 三泄露向量（isInputElement/isSelectorFocused/typeShiftSymbol）的修复核心，tests/test_stealth_reproduction_110.py 精确复现回归。
- **isTrusted 输入**：shift 符号改走 CDP `Input.dispatchKeyEvent`（keyboard.py 文档串自述"isTrusted=true, no evaluate stack trace"），拟人打字的字符间随机延迟+附近键模拟由此保真。
- **全交互面替换**：patch_page/patch_context/patch_browser + Locator 类级补丁（_patch_locator_class_sync :349）；mouse.py 的 `RawMouse`（mouse.py:12，Protocol）直连 CDP 画三阶贝塞尔+ease-in-out 曲线；`_CursorState`（:202）维持光标轨迹连续性。actionability.py 复刻 Playwright 六项检查+[100,250,500,1000]ms 退避。

JS 侧是对偶三胞胎：js/src/human/index.ts（931 行，StealthEval :58）为 Playwright 版，js/src/human-puppeteer/index.ts（999 行，StealthEval :67 + CursorState）为 Puppeteer 版，elementhandle.ts:84 `patchSingleElementHandle` 是最大单补丁（page.$/$$/waitForSelector 返回拟人句柄）。

## 6. 服务化：cloakserve 与容器

bin/cloakserve 把 wrapper 变成**多租户 CDP 网关**：`ChromePool`（cloakserve:174）按 fingerprint seed 惰性起独立 Chrome 进程（指纹隔离的根本保证），连接计数+空闲回收；单端口 9222 上 `handle_json_version`（:554）/`handle_json_list`（:596）把 webSocketDebuggerUrl 按种子改写指回公网端点，`proxy_cdp_websocket`（:642）内嵌 client_to_cdp/cdp_to_client 双向协程；安全边界是 `_origin_is_allowed`（:105）——拒绝不可信浏览器 Origin，防恶意网页直接连 CDP 接管浏览器。官方镜像（Dockerfile，python:3.12-slim+Xvfb+Node 20，:46 起有头模式支持）由 docker-entrypoint.sh:11 起 Xvfb :99（:2-4 注释解释了 docker restart 后陈旧锁杀 X 的 issue #283 修复）；Lambda 派生镜像叠加 awslambdaric+RIE 双模 entrypoint，lambda_handler.py 带 URL 白名单+SSRF 私网防护（tests/test_lambda_security.py 守护）。

## 7. 质量体系与测试地图

- 规模冠军：js/tests/stealth.puppeteer.test.ts 2147 行（StealthEval 生命周期+ElementHandle/Frame 补丁）、tests/test_humanize_unit.py 1948 行（拟人层十组）、js/tests/humanize.test.ts 1601 行（buildMockPage/buildMockElementHandle 桩体系）。
- 隐身回归三件套：test_stealth_unit.py（1485 行单测）、test_stealth_reproduction_110.py（泄露向量精确复现）、test_stealth.py（六检测站网络实测，CI 以 `-m 'not slow'` 排除慢测）。
- 工程线：test_proxy.py（38 方法代理全矩阵）、test_build_args.py（22 例）、test_extract.py（路径穿越防护）、test_update.py（13 组更新通道）。
- 无扩展名脚本的测试技巧：tests/test_cloakserve.py 经 `importlib SourceFileLoader` 加载 bin/cloakserve——别找 `cloakserve.py`，它不存在。

## 8. 新人提示与已知坑

1. **改隐身行为先想层级**：能在二进制/启动参数层解决的别下移到 CDP 仿真——这是项目第一原则，PR 审查的核心标准。
2. **双语言同步义务**：改 Python 侧公开行为时检查 js/ 对偶文件是否需要同步（CI 只测不比对称性，靠人肉约定）；版本号改动会被 publish.yml:49 的三方一致校验拦下。
3. **tests/test_cloakserve.py 有同名类遮蔽地雷**：`TestHandlerURLRewriting` 在 :223 与 :396 双定义——第一处（含真调 handler 的强测试 test_json_version_uses_forwarded_host_and_proto :270 等）被第二处整体遮蔽成**永不运行的死测试**；第二处用 `_rewrite_version/_rewrite_list_entry` 复刻逻辑自证，并没有调真实 handler。给该文件加测试时避免再撞名，修复方向是给第一处改名。
4. **js/ 子树图谱的 imports 边是手扫补齐的**（scanner 对 TS 相对导入多空，批产物阶段人工补扫 124 条）；增量更新图谱时注意这一基线。
5. 仓库治理小件：.gitattributes:3 为 .beads/issues.jsonl 配 beads merge 驱动（issue 台账防冲突）；flake.nix 提供 devShell 与打补丁 Chromium 的 Nix 打包（非 pip/npm 用户的第三条安装路）。
6. 想看"战果"先读 README.md:183 Test Results 与 examples/stealth_test.py（六检测站巡检 runner）、examples/recaptcha_score.py（v3 信任分：隐身预期 0.9 vs 原生 Playwright 0.1-0.3）。

（全文 30+ 行号锚均经源码逐一核实；图谱分层/导览见仓内 knowledge-graph.json 的 layers/tour。）
