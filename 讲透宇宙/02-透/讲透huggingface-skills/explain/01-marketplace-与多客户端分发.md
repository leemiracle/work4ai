# 01 · marketplace 清单群与多客户端分发机制

## 角色定位
`.claude-plugin/marketplace-internal.json` 是整个技能库的"户籍簿"：25 个技能逐一登记 name/source/description（L10 起 `plugins` 数组），供 `hf skills add`、MCP 集成与发现协议消费。它周围的 `plugin.json`、`marketplace.json`、`.cursor-plugin/*`、`gemini-extension.json`、`.mcp.json` 共同构成 L01 门面层——仓库对外的一切入口都在这 10 个文件里。

## 内部结构
内外双轨是理解这组文件的钥匙：`marketplace-internal.json` 全量 25 条（内部机器发现用，由 generate_agents.py 的 `write_internal_marketplace` 从 frontmatter 重写）；对外 `.claude-plugin/marketplace.json` 只精选 hf-cli 一个插件入口（source 指向 `./skills/hf-cli`）。`plugin.json:4` 锁版本 v1.0.31，与 marketplace.json 同步；`.cursor-plugin/` 两文件是 `generate_cursor_plugin.py` 的生成物（从 gemini-extension.json 抽 MCP 配置）；`.mcp.json:3-6` 注册唯一的 HTTP 型 MCP server `https://huggingface.co/mcp?login`。

## 外部连接
四个客户端各取所需：Claude Code 走插件市场（marketplace.json）；Codex 按 README.md:45-51 把 `skills/` 目录拷进 `.agents/skills`，或退化用 `agentsmd/AGENTS.md` 兜底；Gemini CLI 经 `gemini-extension.json` 的 contextFileName 指向同一份 AGENTS.md；Cursor 用生成的 cursor-plugin。图谱里这组节点收到 144 条 documents 边中的大头——几乎所有 SKILL.md 都被清单"登记"。

## 数据流
单一事实源流向：SKILL.md frontmatter（手工）→ generate_agents.py 解析 → 内部 marketplace 重写 + 外部清单校验 + README 技能表更新（generate_agents.py:354 main 起四步）→ sync-skills-to-bucket.yml 把清单与索引制品同步到 HF bucket → 终端用户 `hf skills add <name>` 拉取。方向永远单向：清单从不反向手编。

## 设计决策
三个决策值得抄：①内外清单分离——外部市场要精选（人类浏览体验），内部发现要全量（机器召回），一份文件伺候不了两个主人；②hf-cli 独占对外入口——它是唯一"自动生成、随 huggingface_hub 版本走"的技能（hf-cli/SKILL.md:12 "Generated with huggingface_hub v2.0.0"），用它当门面避免人工同步滞后；③`.mcp.json` 只注册一个 server 而非每技能一个——技能是文档不是服务，MCP 通道统一由 HF 官方端点承载。还有一个易被忽略的边界事实：25 个 plugin 条目里没有 hf-mcp——独立树的技能不经 marketplace 分发，它的分发通道就是仓库本身（Codex 拷目录式安装），这是"全量清单"之外的一个主动例外。

## 关键锚速查
- `.claude-plugin/marketplace-internal.json:10` plugins 数组起点，25 条目全量、source 均 `./skills/*`
- `.claude-plugin/plugin.json:4` `"version": "1.0.31"`（三清单版本由 plugin_versions.py 统一裁决）
- `.mcp.json:3-6` 唯一 mcpServers 条目：type=http, url 带 `?login`
- `README.md:23` 四客户端兼容声明原文；`README.md:51` AGENTS.md 兜底用途说明
- `skills/hf-cli/SKILL.md:6` 安装一行命令 `curl -LsSf https://hf.co/cli/install.sh | bash -s`

## 新人提示
想加新技能：写 SKILL.md → 跑 `uv run scripts/generate_agents.py` 看清单/README 是否自动更新 → 别手改 marketplace-internal.json（下次生成即被覆盖）。排查"为什么我的技能没被市场收录"时先查两件事：frontmatter description 是否合规、外部清单本来就只收 hf-cli（这是策略不是 bug）。
