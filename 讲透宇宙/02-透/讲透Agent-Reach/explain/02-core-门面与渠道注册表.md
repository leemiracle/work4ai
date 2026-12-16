# 02 · core.py + channels/__init__.py — 门面与渠道注册表

## 角色定位

core.py 只有 42 行，却是"库形态"的公共门面：`AgentReach` 类（core.py:23）是外部把 Agent-Reach 当 Python 库用时握住的句柄。channels/__init__.py 则是渠道注册表——16 个渠道实例的唯一装配点。两者合起来回答一个问题："这个项目作为库暴露了什么？"答案出人意料地少，而这正是理解全仓的钥匙。

## 内部结构

core.py:23 的 `AgentReach` docstring 开宗明义："Give your AI Agent eyes to see the entire internet... For reading/searching, use the upstream tools directly (see SKILL.md for commands)"。类成员只有：`__init__(config)`（core.py:30，可选注入 Config，缺省自建）、`doctor()`（core.py:32，延迟引 `check_all` 返回状态字典）、`doctor_report()`（core.py:36，返回格式化字符串）。

channels/__init__.py:28-45 是 `ALL_CHANNELS` 列表——16 个渠道实例化（GitHub/Twitter/YouTube/Reddit/Bilibili/XiaoHongShu/Douyin/LinkedIn/WeChat/Weibo/Xiaoyuzhou/V2EX/Xueqiu/RSS/ExaSearch/Web），配 `get_channel(name)`（:48）与 `get_all_channels()`。公共契约在 base.py:18 的 `Channel` ABC：四个类级元数据字段（name/description/backends/tier，base.py:21-24）+ 两个行为方法。**tier 语义有讲究**（base.py:24 注释）：0=零配置即用、1=需免费 key/登录、2=需额外安装设置——doctor 报告的分级依据。`can_handle(url)`（base.py:27）是抽象方法必须实现；`check(config)`（base.py:31）则给了**默认实现**——直接返回 `"ok"` 加 backends 拼接文案（base.py:35-36），零配置渠道（如 web/rss）不覆写即自动通过体检，只有依赖外部工具的渠道才需要写探测逻辑。返回值契约是 `(status, message)` 四态：ok/warn/off/error（base.py:34 docstring）。

## 外部连接

core.py 消费 config.py（Config 注入）与 doctor.py（延迟 import）；doctor.py:12 的 `check_all` 反向消费本包的 `get_all_channels()`。契约防线在 tests/test_channel_contracts.py：注册表测试（:8）断言渠道名唯一、元数据类型齐全、tier∈{0,1,2}（:11-15）；运行时契约测试（:21）用 `monkeypatch.setattr("shutil.which", lambda: None)` 模拟"依赖全缺"的确定性环境（:24），断言每个渠道 check 都返回合法四态与非空文案（:27-29）；:32-75 还有 youtube 渠道三档专项（仅 node/deno 装好/Windows 修复提示）。血统上，channels 族移植自 `runesleo/x-reader` 的 `x_reader/fetchers`（scripts/sync-upstream.sh:12-15），import 路径整体 sed 重写而来。

## 数据流

库用户视角：`AgentReach().doctor_report()` → `check_all(self.config)` → 遍历 `ALL_CHANNELS` 逐个 `ch.check(config)` → 16 项 `{status, name, message, tier, backends}` 字典 → `format_report` 渲染。没有任何"读取数据"的库 API——数据读取全部发生在 SKILL.md 路由表指挥的外部 CLI（xhs/bird/yt-dlp/gh/rdt/mcporter）上。

## 设计决策

**"门面极小化"是刻意取舍**：与其把 16 个平台的抓取都包成 Python 方法（每家的反爬/登录/限流各自演化），不如只固化"体检"这一稳定能力，把易变的读写操作交给上游专用工具，Python 侧专注编排与凭据。代价是"库能力"与"文宣 17 平台"之间存在落差——`ALL_CHANNELS` 实注册 16 个（channels/__init__.py:28-45），17 是把网页/搜索分列计数的口径。这个决策让渠道接入成本极低（继承 Channel 实现两个方法即可），也解释了为什么 doctor 是核心循环的枢纽。

## 新人提示

别在 core.py 里找 read/search——那是 llms.txt:13 历史 API 的残影。想加新渠道：写 `channels/xxx.py` 继承 base.py:18 的 Channel，再在 ALL_CHANNELS 加一行；契约测试 tests/test_channel_contracts.py 会自动校验同构。想理解"为什么这么薄"，对照读 SKILL.md:41-46 的路由表——那里才是读写操作的真实分发处。
