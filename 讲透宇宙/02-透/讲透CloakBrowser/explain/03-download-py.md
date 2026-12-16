# 精讲 cloakbrowser/download.py —— 二进制生命周期：下载、校验、自更新

## 角色定位

download.py 管理打补丁 Chromium 二进制的完整生命周期：首用下载、SHA-256 校验、解压落位、缓存复用与双通道自更新。`ensure_binary` download.py:73 是对外主入口——browser.py:23 六个启动入口全部先调它拿 `executable_path`，首用即自动下载（docstring download.py:4 自比 Playwright）。另有 CLI 面：`check_for_update` download.py:422、`clear_cache` download.py:392、`binary_info` download.py:403，经 `__main__.py` 与包入口 `__init__.py:16` 暴露。

## 内部结构

- `ensure_binary` download.py:73 五级决策：①`CLOAKBROWSER_BINARY_PATH` 覆盖直用 download.py:81-89 ②`check_platform_available` 快速失败 download.py:92 ③`get_effective_version`（config.py:159，优先 auto-update 标记）查缓存 download.py:98 ④回落平台硬编码版本 download.py:104-111 ⑤仍无则 `_download_and_extract` download.py:119，再验路径存在 download.py:121-127。
- `_download_and_extract` download.py:133：主源 cloakbrowser.dev 失败转 GitHub Releases download.py:154-163（自定义 `CLOAKBROWSER_DOWNLOAD_URL` 时不许回落 download.py:157）；临时文件保证原子性 download.py:149；`CLOAKBROWSER_SKIP_CHECKSUM=true` 可跳校验 download.py:166。
- 校验链：`_verify_download_checksum` download.py:176（拿不到 SHA256SUMS 仅告警，哈希不匹配才失败）→ `_fetch_checksums` download.py:193（主备双 URL）→ `_verify_checksum` download.py:228（8KB 分块 sha256，mismatch 抛 RuntimeError download.py:236）。
- 解压链：`_extract_archive` download.py:277（清半成品目录 download.py:284、`_flatten_single_subdir` download.py:345 扁平化、chmod、macOS 清隔离）+ `_extract_tar` download.py:313 与 `_extract_zip` download.py:333 均带路径穿越防护。
- 平台卫生：`_remove_quarantine` download.py:379 起 `xattr -cr` 清隔离属性防 Gatekeeper；`_make_executable` download.py:371 在 Windows 跳过（AV 锁风险）。
- 自更新双通道：`_get_latest_chromium_version` download.py:466 打 GitHub Releases API（per_page=10、`chromium-v*` 非 draft、**校验含本平台资产** download.py:482，Linux-only 版不推给 macOS）；`_check_wrapper_update` download.py:504 查 PyPI JSON API download.py:516 比对 `_version_newer` 提示 pip 升级；节流闸 `_should_check_for_update` download.py:446（`CLOAKBROWSER_AUTO_UPDATE=false`/本地覆盖/自定义 URL 三禁用 + `.last_update_check` 一小时窗口 download.py:455，`UPDATE_CHECK_INTERVAL=3600` download.py:51）。

## 外部连接

上游：`config.py` 大件进口 download.py:25-43（`CHROMIUM_VERSION`/`DOWNLOAD_BASE_URL`/`GITHUB_API_URL`/`_version_newer`/路径与归档名计算）、`_version.__version__` download.py:24（wrapper 版本）。HTTP 栈 `httpx`（超时四元组 download.py:48）。下游：browser.py 全入口+`__main__.py` 四命令。测试守护：tests/test_update.py（五段式版本号比较、build 后缀判定）、tests/test_extract.py（**路径穿越拦截、可疑 symlink 跳过、扁平化、权限**全单测）、tests/test_config.py。

## 数据流

首用流：ensure_binary miss → 临时文件流式下载（每 10% 打进度 download.py:265）→ SHA256SUMS 比对 → 防穿越解压 → 单层子目录扁平化（`.app` 例外 download.py:356-359）→ chmod → Darwin 清隔离 → 下次启动命中缓存。后台更新流：`_maybe_trigger_update_check` download.py:567 在缓存命中时触发，daemon 线程 fire-and-forget——wrapper 检查每进程一次不限流，binary 检查一小时一次；`_check_and_download_update` download.py:532 **先写时间戳再干活**（失败也耗配额），新版后台下载后 `_write_version_marker` download.py:490（tmp+rename 原子写），日志明言 "Will use on next launch"，当前进程用旧版绝不热替换。

## 设计决策

1. **校验失败 vs 缺失分级**：哈希不匹配=可能被篡改，硬失败；SUMS 拿不到=发布方问题，告警放行。可用性优先但安全底线不破。
2. **路径穿越防护在解压器内做**：成员路径 resolve 后不落在 dest_dir 内直接抛（download.py:325-327）；symlink 特判——macOS .app 的 Framework 布局需要符号链接，故放行相对链接、只拦绝对路径与 `..` 目标（download.py:319-323）。
3. **更新分双通道**：二进制（GitHub，指纹补丁迭代快）与 wrapper（PyPI，API 面）节奏不同，比较共享 `_version_newer` 但触发分离；二进制后台下载只写标记不热替换，避免运行中换 ELF 崩溃。
4. **平台资产校验先行**：确认 release 含本平台 tarball 才算数，防"有新版没你平台"的无效升级。
5. **临时文件+rename 原子性**贯穿下载（缓存里永远没有半个 tarball）与版本标记写入。
6. 有趣呼应：`CHROMIUM_VERSION`（config.py:18）与 browser.py:1128 的内联代理认证门槛同为 "146.0.7680.177.5"。

## 新人提示

- 排查下载问题先看三个环境变量：`CLOAKBROWSER_CACHE_DIR`（改缓存位，config.py:109）、`CLOAKBROWSER_DOWNLOAD_URL`（企业镜像，禁 GitHub 回落）、`CLOAKBROWSER_SKIP_CHECKSUM`（仅测试用）。
- `check_for_update` 是阻塞公开 API，同步等完 download.py:425-427；CI 里别误调。
- flat 化只处理"恰好一层"目录；`.app` 例外是 macOS 必需，别当 bug 修。
- 任务书行号核实全命中，无勘误；补充任务书没提的细节：更新时间戳先写后干（download.py:536-538），网络抖动失败后也要等满 1 小时才重试——离线排查别误判成"卡死"。

<!-- chars: 3500 -->
