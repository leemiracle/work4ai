# 06 · skill/ — Agent Skill 双语路由体系

## 角色定位

agent_reach/skill/ 目录（SKILL.md 106 行 + SKILL_en.md 312 行 + references/ 六档）是 Agent-Reach 的"agent 界面"：把 17 平台能力包装成 Claude 等 agent 可加载的 Skill。它与 CLI 界面（cli.py）平行存在——CLI 服务人类用户，skill 服务 agent 用户，两套入口共享同一批底层工具与凭据。

## 内部结构

中文主档 SKILL.md 走**路由器模式**：YAML frontmatter（SKILL.md:1-31）声明 name/description 与六类触发词（search/social/career/dev/web/video+finance，:13-27）；正文极薄——路由表 6 行（:41-46，用户意图→分类→详档链接）、零配置快速命令块（:48-74，mcporter/curl/gh/yt-dlp/rdt 直用）、doctor 检查（:76-84）、工作区规则（:86-88："不要在 agent workspace 创建文件"）、配置渠道指引（:101-107）。英文版 SKILL_en.md 是全量使用指南：20 个 H2 节覆盖 17 平台逐一的命令、登录要求与注意事项（如 :181 的转录脚本安装用法、:307 的渠道配置流程）。

references/ 六档（search/social/career/dev/web/video.md）承接路由表下沉的细节，每档聚焦一个分类的"稳定可用命令"——如 social.md 开篇即列小红书/抖音/Twitter/微博/B站/V2EX/Reddit 七平台，小红书节以 `xhs search "query"` 为推荐入口。

## 外部连接

安装/卸载由 cli.py:323 `_install_skill()` 与 :421 `_uninstall_skill()` 完成：按 `AGENT_REACH_LANG`/`LC_ALL`/`LC_MESSAGES`/`LANG` 四级探测 locale（cli.py:328-341，任一以 en/english 开头即选英文档），英文环境选 SKILL_en.md、否则 SKILL.md，再经 `_read_skill_markdown` 用 `importlib.resources` 从包内 `skill/` 目录读资源写到目标位置（OpenClaw / Claude Code / .agents 三种形态自动识别）。tests/test_skill_command.py:12 直接 import 这对内部函数，:22-27 校验双语言资源都随包分发且非空。SKILL.md:104 引用 docs/install.md 的安装指南 URL；快速命令依赖 config/mcporter.json 注册的 exa/xiaohongshu 服务端点。

## 数据流

agent 视角的一次调用：用户消息命中 frontmatter 触发词（如"搜下小红书"）→ agent 加载 SKILL.md → 路由表指向 references/social.md → 详档给出具体 mcporter/CLI 命令 → agent 执行命令（底层走 xiaohongshu-mcp 容器或 xhs-cli）→ 输出可再经 `agent-reach format`（cli.py:107 子命令）清洗规整。中文用户与英文用户由 locale 探测分流到不同主档，但 references 六档内容共享一套。

## 设计决策

**双层文档=上下文经济学**：触发词+路由表常驻（SKILL.md 全文仅 106 行），重内容按需加载——控制 agent 上下文占用，这是 agent skill 工程的成熟范式（对照 Anthropic Skills 的 progressive disclosure）。**双语不是全文翻译而是分工**：中文版做路由器、英文版做全量手册，避免双份维护成本；frontmatter 的 metadata.openclaw.homepage（SKILL.md:29-30）则给 OpenClaw 生态留了溯源入口。**勘误**：SKILL.md:83 的 `mcporter_list_servers()` 是给 agent 看的示意伪代码，不是本仓 Python API；渠道计数口径（17 平台）与 ALL_CHANNELS 的 16 个注册实例（channels/__init__.py:28-45）差 1，系文宣把网页/搜索分列。

## 新人提示

改触发词或路由只动 SKILL.md frontmatter 与 :41-46 表；平台用法细节改 references 对应档，别把 SKILL.md 撑大。发布前跑 tests/test_skill_command.py——它同时校验双档非空与安装卸载回路。想看 agent 实际拿到什么，读 `_install_skill` 写出的目标文件而非仓内源文件。
