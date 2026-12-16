# Agent-Reach ONBOARDING（新人上手指南）

> 仓库：/usr-data/data2/repos/ai-trending/Agent-Reach（Panniantong/Agent-Reach v1.4.0，pyproject.toml:3）
> 图谱：仓内 `.understand-anything/knowledge-graph.json`（192 节点/419 边/13 层/16 步 tour）
> 本文全部行号锚点已在 2026-11-12 对源码逐一核实。

## 1. 项目定位与一句话总结

Agent-Reach 自我定位是"给 AI Agent 装上互联网之眼"（README.md）：一个 **17 平台信息渠道的工具集 + 路由器**，让 Claude 等 agent 通过 CLI、MCP、curl 与 Python 脚本读取 Twitter、Reddit、YouTube、GitHub、B站、小红书、抖音、微博、公众号、小宇宙、LinkedIn、V2EX、雪球、RSS、Exa 搜索与任意网页。

关键认知（新人第一课）：**它不是"抓取库"，而是"编排器+体检器+凭据管家"**。真正干活的大多是外部工具（xhs-cli、bird、yt-dlp、gh、rdt、mcporter）；Python 侧负责渠道注册表、可用性体检、凭据提取与配置管理。core.py:23 的 `AgentReach` 类 docstring 明说："For reading/searching, use the upstream tools directly"——库门面只提供 doctor，读写直接调上游工具。

## 2. 总体架构：五层结构

```
门面文档   README / llms.txt / docs/（三语+安装+排障）
配置层     pyproject.toml / constraints.txt / mcporter.json / 流水线工件
核心层     cli.py → config.py → core.py → doctor.py + utils/
渠道层     base.py 契约 + 16 渠道（国际/中文/通用三分族）
周边层     cookie_extract / integrations(mcp) / guides / skill 双语 / tests+CI
```

依赖主干：`cli.py` 是唯一入口（console script `agent-reach`），延迟 import `config.py`（cli.py:158/1020/1420）、`doctor.py`（cli.py:159/1421）与 `cookie_extract.py`（cli.py:259/1026）。渠道族经 `channels/__init__.py:28-45` 的 `ALL_CHANNELS` 注册表（16 个实例）被 `doctor.py:12` 的 `check_all()` 遍历体检。

## 3. CLI 入口与命令面

`agent-reach` 采用 **argparse 子命令**（cli.py:50 构造 `ArgumentParser`，非 typer/click），注册 10 个子命令（cli.py:59-117）：

| 子命令 | 行号 | 职责 |
|---|---|---|
| `setup` | cli.py:59 | 交互式配置向导 |
| `install` | cli.py:62 | 一键安装器（渠道依赖分发到 `_install_xxx_deps` 系列，cli.py:611-793） |
| `configure` | cli.py:77 | 设置配置值或 `--from-browser` 自动提取 |
| `doctor` | cli.py:89 | 平台可用性体检 |
| `uninstall` | cli.py:92 | 清除全部配置/skill |
| `skill` | cli.py:99 | Agent Skill 安装管理 |
| `format` | cli.py:107 | 清洗格式化平台 API 输出（cli.py:468 调 `format_xhs_result`） |
| `check-update` / `watch` / `version` | cli.py:111/114/117 | 更新检查/定时巡检/版本 |

冷启动优化值得学习：**命令处理函数体内延迟 import**——cli.py:158 才引 Config、cli.py:259/1026 才引 cookie_extract，`--help` 与轻命令不加载重依赖。

**勘误（历史 API 遗留）**：llms.txt:13 仍写着 `agent-reach read <url>`、`search-twitter` 等子命令，但子命令表中已无 read/search-*；test.sh:58-62 的冒烟脚本同样调用已删除的 `agent-reach read`——两文件是上一 API 时代的遗物，跑 test.sh 会失败，命令面以 cli.py:59-117 为准。版本口径差：CLAUDE.md:6 写 1.3.0，落后 pyproject.toml:3 的 1.4.0。

## 4. 配置与凭据体系

**配置内核**（config.py）：单文件 `~/.agent-reach/config.yaml`（config.py:17-19）。`FEATURE_REQUIREMENTS` 映射表（config.py:22-27）声明功能所需凭据键：`exa_search→exa_api_key`、`twitter_xreach→twitter_auth_token+twitter_ct0`（legacy 键名，实际被 bird CLI 消费）、`groq_whisper→groq_api_key`。安全细节值得抄：`save()` 用 `os.open` 带 0o600 权限直接创建文件（config.py:52-60），注释明言避免"凭据短暂 world-readable"的竞态窗口。

**凭据自动提取**（cookie_extract.py）：`PLATFORM_SPECS` 声明表（cookie_extract.py:16-41）定义四平台的域名模式与采集策略——Twitter/B站走白名单键（auth_token+ct0 / SESSDATA+bili_jct），小红书/雪球走全量 cookie header 字符串。`extract_all()`（cookie_extract.py:44）双引擎：优先 rookiepy，ImportError 回落 browser_cookie3（cookie_extract.py:57-68）。`configure_from_browser()`（cookie_extract.py:202）把结果写回 config，雪球有质量闸门——含 `xq_a_token` 才保存（cookie_extract.py:258）。Twitter 凭据另 best-effort 同步到 `~/.config/xfetch/session.json`（cookie_extract.py:151）与 `~/.config/bird/credentials.env`（cookie_extract.py:177），失败静默。

服务器场景无本地浏览器，走 docs/cookie-export.md 的 Cookie-Editor 手工导出。mcporter 的 MCP 注册表 config/mcporter.json 则定义 exa（云端）与 xiaohongshu（本地 18060，对应 cli.py:1248 引导的 Docker 容器）两个服务端点。

## 5. 渠道体系：16 个渠道与两种后端模式

全部渠道继承 `base.py:18` 的 `Channel` ABC，注册进 `ALL_CHANNELS`（channels/__init__.py:28-45）共 **16 个实例**（文宣称 17 平台，系把"任意网页+搜索"分列计数的口径差）。每个渠道实现 `can_handle(url)` 与 `check(config)`。

两种典型后端模式：
- **CLI 编排型**（多数）：如 `XiaoHongShuChannel`（xiaohongshu.py:118）的 check 用 `shutil.which("xhs")` 探测 xhs-cli，再跑 `xhs status` 检查 `"ok: true"`（xiaohongshu.py:129-160）；twitter→bird、youtube/bilibili→yt-dlp、github→gh。
- **直连 API 型**（少数）：如 `XueqiuChannel` 自带 cookie-aware HTTP 层——模块级 `_cookie_jar`（xueqiu.py:24）+ `_inject_cookie_string()` 解析配置 `xueqiu_cookie`（xueqiu.py:31、59-66）。

注意小红书**两条通路并存**：channel 体检走 xhs-cli，cli.py 配置引导走 mcporter 容器（cli.py:1248）——别混为一谈。小宇宙渠道（xiaoyuzhou.py:31）运行时调用装到 `~/.agent-reach/tools/xiaoyuzhou/` 的转录脚本（ffmpeg 转码→按 Groq 25MB 切片→whisper-large-v3 转录→429 自动重试）。

**血统来源**：scripts/sync-upstream.sh:12-15 揭示渠道族移植自 `runesleo/x-reader` 的 `x_reader/fetchers`，同步脚本用 sed 做路径重写后 diff（sync-upstream.sh:51）。

## 6. Agent Skill 体系（双语文档路由器）

Agent-Reach 把自己打包成可安装的 Claude Agent Skill：中文主档 `SKILL.md` 是**路由器**——frontmatter 声明六类触发词（search/social/career/dev/web/video+finance），正文只有路由表（SKILL.md:41-46）+ 零配置快速命令（SKILL.md:48-74）；重内容下沉 `references/` 六档按需加载，控制 agent 上下文占用。英文详版 `SKILL_en.md` 是全量使用指南（20 节，含 :181 转录脚本用法）。

安装逻辑在 cli.py:323 `_install_skill()`：按 `AGENT_REACH_LANG`/`LC_ALL`/`LC_MESSAGES`/`LANG` 探测 locale，英文环境装 SKILL_en.md、否则 SKILL.md（cli.py:328-341）。tests/test_skill_command.py:12 直接 import 这两个内部函数做安装/卸载与双语言资源测试（:22-27）。

## 7. 质量防线：测试与 CI

测试矩阵十个模块：契约测试 `test_channel_contracts.py` 保证 16 渠道同构（名称/check 签名/tier/backends 元数据），其余按单元覆盖 cli/config/core/doctor/skill/twitter/小红书格式/小宇宙安装。CI 在 `.github/workflows/pytest.yml` 以 Python 3.10-3.13 四版本矩阵跑 pytest。版本锁定走 uv：constraints.txt + uv.lock，策略见 docs/dependency-locking.md。

## 8. 上手路径与勘误清单

**建议阅读序**：README → cli.py:47-117（main 与子命令注册）→ config.py → core.py → doctor.py → base.py → 两个对照渠道（xiaohongshu.py 编排型 vs xueqiu.py 直连型）→ cookie_extract.py → SKILL.md 路由表 → tests/test_channel_contracts.py。

**勘误清单（源码实证）**：
1. llms.txt:13 与 test.sh:58-62 引用的 `read`/`search-*` 子命令已不存在——历史 API 遗留，命令面以 cli.py:59-117 为准。
2. CLAUDE.md:6 版本 1.3.0 落后 pyproject.toml:3 的 1.4.0。
3. core.py 门面只提供 doctor（core.py:32-37）——读写全走上游工具。
4. "17 平台"是营销口径，`ALL_CHANNELS` 实注册 16 个渠道（channels/__init__.py:28-45）。
5. 小红书双通路并存：xhs-cli（channel check）与 xiaohongshu-mcp 容器（cli.py:1248）。
6. SKILL.md:83 的 `mcporter_list_servers()` 是给 agent 看的示意伪代码，非本仓 Python API。
7. 仓内 5 个 `*/.understand-anything/config.json` 是知识库流水线自产工件，与产品无关。

**新人三问自测**：① doctor 结果从哪来？（doctor.py:12 遍历 ALL_CHANNELS 调各渠道 check）② configure --from-browser 后凭据落在哪？（~/.agent-reach/config.yaml，0o600 创建，config.py:52-60）③ 为什么 SKILL.md 只有 106 行？（路由式设计，细节下沉 references/）
