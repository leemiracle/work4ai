# 讲透 CloakBrowser

> CloakHQ/CloakBrowser —— 反检测浏览器自动化：**打补丁隐身 Chromium（C++ 源码级指纹）+ Python/JS 双语言 wrapper**。哲学一句话：凡能进二进制/启动参数的绝不走 CDP 运行时仿真（README.md:282 "sets binary flags — no detectable CDP emulation"）。
> 本地仓：/usr-data/data2/repos/ai-trending/CloakBrowser（HEAD b06499b，wrapper v0.3.31 / Chromium 146.0.7680.177.5）

## 状态（2026-11-13 understand 全链完成 ✅）

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 中文图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`（**350 节点/701 边/14 层/14 步 tour**，validator 0 issues 0 warnings，fingerprints 116 文件@b06499b0；副本 `knowledge-graph.json`） |
| merge | ✅ | 12 批产物（含 batch-11 双分片）merge 350n/701e 零悬空零丢弃；**merge 前剔除 6 个 `.understand-anything/config.json` 自污染 config 节点**并清理仓内 6 个嵌套污染目录 |
| layers/tour | ✅ | 14 层（file 级 126 节点全集断言 126/126 零重复）+14 步导览（含函数/类级深节点） |
| onboarding | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md)（6066 不计空格字符/8 节/48 行号锚全源码核实） |
| explain 系列 | ✅ | [explain/](explain) 6 篇（每篇六节，3412-3723 不计空格字符；**309 行号锚独立终验 0 坏**——307 自动界内+2 人工归位） |
| DeepWiki | — | 非本任务范围 |

## explain 6 篇索引

| # | 篇 | 主角 |
|---|---|---|
| 01 | [browser.py：启动核心](explain/01-browser-py.md) | 六入口三形态/代理三形态归一/SOCKS 直传绕 Playwright/内联凭据双门槛/close 补丁防泄漏 |
| 02 | [human/__init__.py：CDP 隔离世界](explain/02-human-init-py.md) | _Sync/_AsyncIsolatedWorld/Locator 类级补丁/#110 三泄露向量修复 |
| 03 | [download.py：二进制生命周期](explain/03-download-py.md) | 五级决策 ensure_binary/路径穿越防护/双通道自更新/时间戳先写后干 |
| 04 | [cloakserve：CDP 多路复用](explain/04-cloakserve.md) | ChromePool 按指纹隔离/URL 改写自路由/Origin 守卫/first-launch-wins |
| 05 | [js/src/human/index.ts：JS 拟人层](explain/05-js-human-index-ts.md) | StealthEval 的 TS 对偶/patchPage 链/与 elementhandle.ts 协作 |
| 06 | [human-puppeteer/index.ts：Puppeteer 版对偶](explain/06-js-human-puppeteer-index-ts.md) | 999 行双胞胎差异/sendCharacter→insertText/无 actionability 模块 |

## 实证勘误与发现（钉版）

1. **tests/test_cloakserve.py 同名类遮蔽（最重要）**：`TestHandlerURLRewriting` 双定义（:223/:396），Python 类重定义后者遮蔽前者——第一处真调 handler 的两个强测试（:270 `test_json_version_uses_forwarded_host_and_proto`、:287 list 版）**从未运行**；实际执行的第二处用 `_rewrite_version/_rewrite_list_entry`（:399/:408）复刻 handler 逻辑自证，handler 改坏这些测试也不会发现。
2. **js/ 子树 scanner 全空是图谱基线**：批产物阶段人工补扫 124 条 TS imports 边；增量更新图谱时须保留此基线（相对导入 `./xxx.js` 与目录 barrel 是盲区主体）。
3. **无扩展名 Python 可执行文件**：bin/cloakserve 883 行（ChromeProcess :160/ChromePool :174 两类+19 个模块级函数），测试经 `importlib SourceFileLoader` 加载（test_cloakserve.py:18）——别找 cloakserve.py。
4. **"无指纹"连接其实也有指纹**：cloakserve 无 seed 走 `__default__` 保留键（:67），真实指纹取随机五位数（:307 randint(10000,99999)）。
5. **merge 前自污染清理范式**：scan 会在每个被分析的子目录吐 `.understand-anything/config.json`（{"outputLanguage":"zh"}），批产物会吸收成 config 节点——本仓 6 个，merge 前剔除+rm 嵌套目录，否则图谱带幽灵节点。
6. **CI 版本矩阵细节**：ci.yml Node 20（:28）但 publish.yml 测试 job Node 22（:37）、npm 发布 job Node 24（:86，注释明言 Node 22.22.2 的 npm 已损坏）——读 CI 别想当然"统一版本"。
7. **grantUniveralAccess 少个 s 不是本仓笔误**：human/__init__.py:87/155 与 js/src/human/index.ts:81、human-puppeteer/index.ts:90 均拼写 `grantUniveralAccess`——CDP 协议 `Page.createIsolatedWorld` 参数本身就是这个拼法，改"对"反而断功能。
8. **光标状态语义分叉**：patch_context 对已存在页共享一个 _CursorState（human/__init__.py:1707-1708），后开新页各自新建（:1710）——同 context 内先后打开的页面光标轨迹不连续，是已知设计取舍。

## 一句话

反检测工程的层级教科书：二进制层真指纹（打补丁 Chromium）→ 参数层身份（seed/时区/locale/WebRTC IP 全走 flags）→ 行为层拟人（贝塞尔+隔离世界+isTrusted 输入），外加 cloakserve 把"每身份一进程"服务化的完整样本。
