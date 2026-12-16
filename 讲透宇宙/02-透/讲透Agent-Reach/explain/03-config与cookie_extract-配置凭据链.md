# 03 · config.py + cookie_extract.py — 配置与凭据链

## 角色定位

这对模块构成 Agent-Reach 的"钥匙串"：config.py（109 行）管理所有渠道凭据与开关的唯一存储；cookie_extract.py（267 行）负责把凭据从本地浏览器自动化搬运进存储。用户的登录态能不能被 17 个平台用起来，完全取决于这条链。

## 内部结构

config.py 的 `Config` 类（config.py:15）：存储定格在 `~/.agent-reach/config.yaml`（`CONFIG_DIR`/`CONFIG_FILE`，config.py:17-19）。核心是三张表——`FEATURE_REQUIREMENTS`（config.py:22-27）声明"功能→必需键"：exa_search→exa_api_key、twitter_xreach→twitter_auth_token+twitter_ct0（legacy 键名，实际供 bird CLI）、groq_whisper→groq_api_key；读写方法 `load()`（config.py:40）/`save()`（config.py:48）/`get`（:68）/`set`（:79）；`get_configured_features()`（config.py:94）对照需求表算出各功能就绪度。

cookie_extract.py 顶部 `PLATFORM_SPECS`（cookie_extract.py:16-41）声明四平台采集规格：Twitter（.x.com，白名单 auth_token+ct0）、小红书（全量 cookie header）、B站（SESSDATA+bili_jct）、雪球（全量，因需 xq_a_token+session）。四大函数：`extract_all`（:44）、`_sync_xfetch_session`（:151）、`_sync_bird_env`（:177）、`configure_from_browser`（:202）。

## 外部连接

cli.py 是主要消费方（延迟 import 于 cli.py:259、1026）。cookie_extract 的提取引擎是第三方库 rookiepy（Rust，优先）与 browser_cookie3（回落），都在函数体内 try-import（cookie_extract.py:57-68），缺失时报安装指引而非崩溃。雪球渠道反向消费配置键 `xueqiu_cookie`（xueqiu.py:59-66）；Twitter 凭据还 best-effort 外溢到 `~/.config/xfetch/session.json`（:151）与 `~/.config/bird/credentials.env`（:177）。

## 数据流

`agent-reach configure --from-browser chrome` → cli.py:1026 → `configure_from_browser(browser, config)` → `extract_all(browser)`：rookiepy 按浏览器枚举 cookie → 内联 `_Cookie` 适配类（cookie_extract.py:89-94）统一 name/value/domain 接口 → 按 PLATFORM_SPECS 域名匹配分拣 → 白名单平台取键、全量平台拼 `"; "` 分隔 header → 回到 configure_from_browser 逐平台 `config.set()`（twitter_auth_token/xhs_cookie/bilibili_sessdata/xueqiu_cookie）→ `save()` 落盘。

## 设计决策

三个亮点：① **save 的 0o600 竞态防御**（config.py:52-60）——用 `os.open` 带 `S_IRUSR|S_IWUSR` 原子创建，注释明言避免"凭据短暂 world-readable"窗口，比"先建后 chmod"严谨；② **声明式采集规格**——加平台只改 PLATFORM_SPECS 一张表，白名单/全量两种策略统一表达；③ **质量闸门**——雪球 cookie 必须含 `xq_a_token` 才保存（cookie_extract.py:258），匿名 cookie 直接判失败并提示登录，防止"看似配置成功实则不可用"；外部同步（xfetch/bird）全部 try-except 静默，因为"agent-reach config 才是 source of truth"（:173 注释）。

## 新人提示

排查"配了却不能用"先看两处：config.py:94 的 `get_configured_features()` 是否认定就绪（对照 :22-27 需求表查缺键）；doctor 输出里对应渠道的 message。服务器无浏览器场景走 docs/cookie-export.md 的 Cookie-Editor 手工导出路线。改 PLATFORM_SPECS 记得同步 cookie_extract.py:44 的 docstring 示例与 doctor 检查项。
