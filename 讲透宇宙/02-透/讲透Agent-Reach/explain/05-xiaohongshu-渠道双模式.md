# 05 · channels/xiaohongshu.py — 渠道双模式样本

## 角色定位

xiaohongshu.py（162 行）是 16 个渠道中最典型的"CLI 编排型"实现，也是观察 Agent-Reach 渠道设计惯例的最佳样本：类本体只做注册元数据+URL 认领+可用性探测，外加一组把外部工具输出清洗成规整结构的数据整理函数。小红书在项目里地位特殊——它是少数拥有**两条并行通路**的渠道。

## 内部结构

数据整理层三个函数：`format_xhs_result(data)`（xiaohongshu.py:9）总入口，`_clean_note(note)`（:31）洗笔记字段，`_clean_comment(comment)`（:102）洗评论。渠道类 `XiaoHongShuChannel(Channel)`（:118）携带元数据：`name="xiaohongshu"`、`description="小红书笔记"`、`backends=["xhs-cli (xiaohongshu-cli)"]`、`tier=1`；实现两个契约方法——`can_handle(url)`（:124，认领 xiaohongshu.com/xhslink.com 域名）与 `check(config)`（:129）。

check 是全仓范本：`shutil.which("xhs")` 探测安装（缺失→off，附 `pipx install xiaohongshu-cli` 指引）→ 跑 `xhs status` 探针（:140-142）→ 按输出三分支：`"ok: true"`→ok（能力清单文案）、`not_authenticated/expired`→warn（`xhs login` 指引）、其余→warn（`xhs -v status` 排查指引）。

## 外部连接

依赖外部 `xhs-cli`（xiaohongshu-cli）承担实际抓取，登录态由它自管（支持从浏览器自动提 Cookie 或扫码，见 guides/setup-xiaohongshu.md:17 的登录步骤）。上层：`ALL_CHANNELS` 注册（channels/__init__.py:28-45）、doctor 聚合（doctor.py:12）、cli.py:468 的 format 子命令调 `format_xhs_result`、tests/test_xhs_format.py 锁整理函数。**第二条通路**：config/mcporter.json 注册 `http://localhost:18060/mcp` 的 xiaohongshu 服务（对应 cli.py:1248 引导的 `xpzouying/xiaohongshu-mcp` Docker 容器），SKILL.md 的零配置命令族走 mcporter 而非 xhs-cli。安装指南 guides/setup-xiaohongshu.md 结构值得注意——它按"agent 能自动做的"（:10-30，装 xhs-cli/登录/验证三步）与"需要用户手动做的"（:31 起）分节，正是 agent 协作式安装文档的范型；使用示例与 FAQ 在 :44/:61。skill 侧 references/social.md 则以 `xhs search "query"` 为推荐入口（:9 附近"稳定可用的命令"节）。

## 数据流

读取流（skill 路由）：agent 依 SKILL.md/social 详档选 mcporter 命令 → xiaohongshu-mcp 容器（18060）返回原始 JSON → `format_xhs_result` → `_clean_note`/`_clean_comment` 剥离冗余字段、规整嵌套 → 规整 dict 交给 agent 消费。体检流（doctor）：check 走 xhs-cli 探针。两条流各用各的后端，互不感知——这正是"双通路"的由来：演进过程中先有 xhs-cli 集成，后有 MCP 容器化，两者并存未收敛。

## 设计决策

**"整理"与"抓取"分离**是本文件的核心模式：抓取交给专用工具（反爬军备竞赛让 Python 自抓极脆弱），Python 只做稳定的字段清洗——`_clean_note` 这类纯函数极易单测（test_xhs_format.py 不需要网络）。`can_handle` 的存在让渠道天然支持"给个 URL 自动选路"的调度形态。tier=1 表示需登录的重配置档。双通路是历史包袱也是灵活性：MCP 容器适合服务器常驻，xhs-cli 适合本机即装即用。

## 新人提示

写新渠道直接抄本文件骨架：元数据四件套 + can_handle + check 三段式。调试小红书先跑 `agent-reach doctor` 看 xhs-cli 三态，再确认容器通路 `docker ps | grep xiaohongshu-mcp`。字段清洗函数改动必须同步 test_xhs_format.py——那里锁的是对外输出契约。
