# 12 · 技能生态：SKILL.md 范式 + 多源 skills_hub

## 角色定位

skills 是 Hermes 的知识封装层：一段可复用的工作方法（论文写作、ComfyUI 出图、Gmail 操作、红队演练）连同脚本/模板/参考文档打成目录，`SKILL.md` 是入口合同。生态分三块：**内置技能库**（`skills/` 19 分类 75 个 SKILL.md，随包分发）、**多源获取引擎**（`tools/skills_hub.py` 3830 行 + `hermes_cli/skills_hub.py` 1834 行 CLI，从 GitHub/Claude 市场/LobeHub/ClawHub/skills.sh 六个源搜索安装）、**缓存层**（`skills/index-cache/`）。它使 Hermes 走的路线与 Anthropic 的 Agent Skills 同构——事实上 powerpoint 技能直接沿用 Anthropic 专有许可资产，Hermes 是这个范式的兼容超集。

## 内部结构

### SKILL.md 结构范式

每个技能一个目录，frontmatter 是全生态统一合同（以 `hermes-agent-skill-authoring` 自述技能为准）：`name`/`description`/`version`/`author`/`license`/`platforms`（linux/macos/windows）/`metadata.hermes.tags`/`related_skills`。正文按"When to use → Quick Reference → 具体指南"组织，重资产下沉到 `references/`、`scripts/`、`templates/`、`workflows/` 子目录，甚至 `tests/`。两处安装位语义不同：用户级 `~/.hermes/skills/`（`skill_manage(action='create')` 创建）与仓内 `skills/<category>/<name>/`（write_file + git 提交，`skill_manage` 只能 patch 不能 create）——authoring 技能明确警告这个区别。

### 多源 skills_hub（tools/skills_hub.py，3830 行）

抽象基类 `SkillSource`（skills_hub.py:361）之下六个源适配器，全部实现 search/fetch/inspect + `trust_level_for` 信任分级：

- **GitHubSource**（skills_hub.py:393）：任意 GitHub 仓库路径；缓存键 `cache_key = f"{repo}_{path}".replace("/", "_")`（skills_hub.py:548）——仓库与子路径拼一个扁平文件名。
- **WellKnownSkillSource**（skills_hub.py:971）：知名技能索引（MD5 稳定缓存键 L1148）。
- **UrlSource**（skills_hub.py:1198）：裸 URL 直取。
- **SkillsShSource**（skills_hub.py:1364）：skills.sh 搜索站，四类缓存（搜索/sitemap/featured/detail，L1413/1480/1564/1640）。
- **ClawHubSource**（skills_hub.py:1940）：ClawHub ZIP 下载，安全约束硬编码在解包循环（成员路径校验、单文件 500KB 上限、非 UTF-8 跳过）。
- **ClaudeMarketplaceSource**（skills_hub.py:2439）：读 `.claude-plugin/marketplace.json`，已知市场两个——`anthropics/skills` 与 `aiskillstore/marketplace`（L2445-2448）；fetch 委托给常驻 GitHubSource（注释说明这样限速状态能跨调用存活），缓存键 `claude_marketplace_{repo}`（L2517）。
- **LobeHubSource**（skills_hub.py:2543）：LobeHub agent 市场的**语义转换器**——LobeHub agent 是系统提示词模板，fetch 时 `_convert_to_skill_md` 把 agent 数据现场转写成 SKILL.md（`files={"SKILL.md": skill_md}`，L2588 附近），索引取 `chat-agents.lobehub.com/index.json`。类注释宣称市场有 14,500+ agents，而本地 `skills/index-cache/lobehub_index.json` 快照实收 **505 个 agents**（schemaVersion 1 + agents 数组）——宣称口径与索引实收口径差一个量级，引用时须注明。

`hermes_cli/skills_hub.py`（1834 行）是消费侧 CLI：搜索/安装/索引健康报告（`format_ast_report`、L1010），另有 `scripts/build_skills_index.py` 与 website 提取器（website/scripts/extract-skills.py）消费同一引擎。

### 三个旗舰技能样本

- **research-paper-writing**（`skills/research/`）：SKILL.md 单文件 **2377 行**——本身就是一篇完整的论文工程手册，配 `references/paper-types.md` 与 `templates/` 六代会议模板并存（aaai2026/acl/colm2025/iclr2026/icml2026/neurips2025）。bst 命名逐代跟随各会议官方发布：`iclr2026_conference.bst`、`colm2025_conference.bst`、`aaai2026.bst`、`icml2026.bst`（neurips 用 `neurips.sty` 走 natbib 内置），模板 README 111 行注明每代的官方上游（如 ICLR Master-Template）。目录即"会议年代地层"，逐年添新代、保留旧代供 camera-ready 复现。
- **comfyui**（`skills/creative/`，v5.1.0，三作者 MIT）：生成媒体工作流引擎——`workflows/` 八个参数化 ComfyUI 图（flux_dev_txt2img/sdxl_img2img/sdxl_inpaint/wan_video_t2v/animatediff_video/upscale_4x…），`scripts/hardware_check.py` 先判定本地 vs Comfy Cloud 再走 `comfyui_setup.sh`，生命周期用 comfy-cli、执行走 REST/WebSocket 直连，且带 `tests/`。
- **google-workspace**（`skills/productivity/`，v1.1.0）：Gmail/Calendar/Drive/Docs/Sheets 的**双后端**设计——装了 `gws` CLI 就用它当执行层，没装回落到自带 Python 客户端实现；`required_credential_files` 声明两个 OAuth 文件（google_token.json/google_client_secret.json）的获取路径。
- **powerpoint**（`skills/productivity/`）：license 字段即答案——`license: Proprietary. LICENSE.txt has complete terms`（SKILL.md:4）。LICENSE.txt 首行 `© 2025 Anthropic, PBC. All rights reserved.`，使用受与 Anthropic 的服务协议约束（Consumer/Commercial Terms）。这是从 `anthropics/skills` 上游搬运的**专有许可资产**：代码可复用但法律地位与其余 MIT 技能完全不同。

## 外部连接

- **对 agent**：技能经 toolset 装载进系统提示词（SKILL.md 注入），重资产按需 Read；`skill_manage` 工具承担创建/修补。
- **对上游市场**：六源各自的 API 面（GitHub Contents、marketplace.json、LobeHub index.json、ClawHub ZIP、skills.sh）；`skills/index-cache/` 落盘四类快照（anthropics_skills、claude_marketplace、lobehub、openai_skills——最后一类说明还有 OpenAI 技能源）。
- **对网站**：website/scripts/extract-skills.py 从技能库提取公开站内容；`scripts/build_skills_index.py` 建检索索引。
- **对可选生态**：仓根 `optional-skills/` 与 `optional-mcps/` 是发行版裁剪边界。

## 数据流

一次技能安装：用户 `hermes skills install <query>` → hermes_cli/skills_hub 并发查各源 search() →（缓存命中直接回放：GitHubSource 按仓库缓存、LobeHub 按 index.json、市场按 marketplace.json）→ 结果带 trust_level（TRUSTED_REPOS 白名单 vs community）→ 选定后 fetch() 拉取文件集（ClawHub 过安全滤网、LobeHub 现场转写 SKILL.md）→ 落 `~/.hermes/skills/` → 下次会话 frontmatter description 进入模型视野 → 模型按需读正文与子资产。运行期：模型判断任务匹配 → 读 SKILL.md 正文 → 调 scripts/（如 comfyui 的 setup 脚本、rpw 的模板目录）→ 产物（PDF/图片/幻灯片）回流对话。

## 设计决策

1. **SKILL.md 作为跨生态通货**：frontmatter 合同刻意与 Anthropic Agent Skills 兼容（powerpoint 直接可搬），同时 `metadata.hermes.*` 留私有扩展位——Hermes 既吃上游生态又保持自我演进空间。
2. **六源统一 SkillSource 抽象但信任分级**：`trust_level_for` 让 anthropics/skills 出 trusted、LobeHub 全 community——来源即风险模型，安装前用户可见。
3. **LobeHub 的转写式接入**：不 fork 不镜像，fetch 时把 prompt 模板实时转成 SKILL.md——最廉价的异构资产收割；代价是这类"技能"无脚本无模板，纯提示词。
4. **缓存键策略分化**：GitHub 源按 repo_path 扁平键（人类可读）、远端搜索源按查询 MD5（防路径注入）——同一缓存层两套键制，各有道理（前者便排障、后者便任意查询）。
5. **专有资产明示**：powerpoint 的 Proprietary license 写进 frontmatter 第一屏，LICENSE.txt 全文随目录走——法律边界在资产内部自持，不依赖外部文档。
6. **rpw 的"模板地层学"**：六代会议模板并存而非滚动替换，因为论文项目跨年——2025 年投的 camera-ready 到 2026 年还可能要改；2377 行单文件 SKILL.md 则是把"何时用哪代"的全部判断逻辑集中在模型一次可读的地方。

## 新人提示

- 写技能先读 `skills/software-development/hermes-agent-skill-authoring/SKILL.md`——它是范式自述，frontmatter 缺字段会在校验器被拦。
- 区分两个 skills_hub：`tools/skills_hub.py` 是引擎（源适配器都在这），`hermes_cli/skills_hub.py` 是 CLI 皮；改源逻辑去前者。
- 引用 LobeHub 规模时写"索引快照 505 agents（本地 index-cache 实收）"，别照抄注释的 14,500+ 宣称口径。
- powerpoint 技能别复制进自己项目再开源——专有许可，只有经 Anthropic 服务协议的使用是干净的。
- rpw 加新会议代别删旧代：目录名即年代（icml2026 与 icml2025 并存是特性不是垃圾），README 表格同步登记官方上游链接。
- comfyui 技能的硬件判定脚本（hardware_check.py）必须先跑——本地 GPU 不够时走 Comfy Cloud 是设计内路径而非降级。
- 缓存排查看 `skills/index-cache/*.json` 的文件名即缓存键（GitHub 源的 `_` 换位来自 skills_hub.py:548 的 replace），删对应文件即强制刷新。
