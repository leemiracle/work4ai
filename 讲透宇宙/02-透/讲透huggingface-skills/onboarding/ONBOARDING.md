# huggingface/skills 仓库导览（ONBOARDING）

> 仓库：github.com/huggingface/skills（本地 `/usr-data/data2/repos/agent-repos/huggingface/skills`，HEAD 80f9fa5 "Sync HF CLI skill from huggingface_hub@v2.0.0 (#261)"）
> 图谱：376 节点 / 439 边 / 14 层 / 16 步 tour（validator 0 issues，fingerprints 200 文件基线）
> 定位一句话：Hugging Face 官方的 Agent Skills 技能库——25 个技能把 Hub 操作、云上训练部署、Spaces 构建四大场景教给 coding agent，配套"生成物总装线 + 多客户端分发 + HF bucket 同步"的完整工程化流水线。

## 1. 这个仓库解决什么问题

HF 把 Agent Skills 标准（SKILL.md + 渐进披露）当作让 LLM agent 学会操作 Hugging Face 生态的载体。仓库三层价值：

1. **技能本体**：`skills/` 下 25 个技能，每个是一份教 agent "何时用、怎么用"的说明书（YAML frontmatter 的 description 是激活开关，正文 + references/ 是渐进知识层）。
2. **分发工程**：同一份技能内容要出现在 Claude Code 插件市场、Cursor 插件、Codex 的 `.agents/skills`、Gemini CLI 扩展、`hf skills add` CLI、MCP server 六个通道——全部由 `scripts/` 的生成物流水线从单一事实源（SKILL.md frontmatter）派生。
3. **周边应用**：`apps/` 两个 Gradio leaderboard Space 与 Humanity's Last Hackathon 活动 quests。

README.md:23 明言 "Hugging Face skills are compatible with Claude Code, Codex, Gemini CLI, and Cursor"——多客户端兼容不是附带特性，而是仓库组织原则。

## 2. 目录地图（对照图谱 14 层）

| 目录 | 图谱层 | 内容 |
|---|---|---|
| `.claude-plugin/` `.cursor-plugin/` `gemini-extension.json` `.mcp.json` | L01 | 插件清单与 MCP 注册（10 节点） |
| `.github/workflows/` | L02 | 8 条 CI 流水线（9 节点） |
| `scripts/` | L03 | 生成物构建与发布（11 节点） |
| `skills/hf-cli` + `hf-mcp/` | L04 | 两个入口技能（2 节点） |
| `skills/hf-cloud-*`（7 个） | L05 | SageMaker 部署线（22 节点） |
| `skills/huggingface-llm-trainer` + `trl-training` | L06 | LLM 训练线（20 节点） |
| `skills/huggingface-vision-trainer` | L07 | 视觉训练线（12 节点） |
| `skills/train-sentence-transformers` | L08 | 嵌入训练线（31 节点，最重单技能） |
| `community-evals/best/papers` | L09 | 评测与选型（8 节点） |
| `huggingface-spaces` + `huggingface-zerogpu` | L10 | Spaces 部署线（20 节点） |
| `huggingface-gradio` + `lora-space-builder` | L11 | Gradio 构建线（10 节点） |
| `paper-publisher` + `trackio` | L12 | 论文与实验跟踪（12 节点） |
| datasets/tool-builder/local-models/hf-mem/transformers-js | L13 | 数据·工具·本地·JS 杂技群（22 节点） |
| `apps/` | L14 | 榜单与 quests 活动（11 节点） |

注意 `hf-mcp/` 是**独立技能树**（仅 `hf-mcp/skills/hf-mcp/SKILL.md` 一个文件），不隶属主 `skills/` 目录，也不进 marketplace 清单——它教 agent 经 MCP 工具（`.mcp.json:3-6` 注册的 `https://huggingface.co/mcp?login` HTTP server）操作 Hub。

## 3. 分发机制：单一事实源 → 六通道

核心设计：**所有清单都是生成物，SKILL.md frontmatter 是唯一手工维护源**。

- `.claude-plugin/marketplace-internal.json`（L10 `plugins` 数组）登记全量 25 技能，全部 source 指向 `./skills/<name>`——供 `hf skills add`、MCP 与发现协议消费；
- 对外 `.claude-plugin/marketplace.json` 只精选 hf-cli 一个入口（Claude 插件市场策略），`plugin.json:4` 版本 v1.0.31；
- `.cursor-plugin/` 两文件由 `generate_cursor_plugin.py` 生成；`gemini-extension.json` 的 `contextFileName` 指向 `agentsmd/AGENTS.md`；
- `agentsmd/AGENTS.md`（65 行）是 generate_agents.py 渲染的兜底指令集，README.md:51 明确它服务"Codex 设置仍依赖 AGENTS.md"的场景。

内外清单有别是刻意的：内部全量（机器发现用），外部精选（人类浏览用）。

## 4. 构建发布流水线（仓库的心脏）

`scripts/generate_agents.py`（384 行）是总装器：L21 读 `AGENTS_TEMPLATE.md`（Mustache 风格 `{{#skills}}` 循环），L41 自写极简 frontmatter 解析器（零依赖），main()（L354 起）依次写 AGENTS.md、重写内部 marketplace（L361 `write_internal_marketplace`）、校验内外清单一致性、更新 README 技能表（L380）——一次运行让四处产物与源同步。

`scripts/publish.sh` 编排全链：L25-26 跑两个生成器，L42 `plugin_versions.py bump-if-needed`（基线 origin/main）自动决定版本号，L75-76 `--check` 模式供 CI 用。配套 `build_skills_index.py`（465 行）把 SKILL.md 切 chunk 建可检索索引（检索质量由 `scripts/skills_index_queries.json` 评测集守护），`build_skill_distribution.py`（348 行）装配 SEP-2640 分发制品。

CI 侧 `.github/workflows/generate-agents.yml` 对全部生成物做五重校验；`sync-skills-to-bucket.yml:8-14` 在 skills/、两份 marketplace、两个构建脚本任一变更时重建索引与制品并同步 HF bucket。

## 5. 技能群全景：四条功能线

**云部署线（L05，接力式编排）**：`hf-cloud-sagemaker-deployment-planner/SKILL.md:14-17` 明文规定技能接力顺序——aws-context-discovery → python-env-setup →（IAM 预检）→（镜像选型）→ production-defaults 部署。production-defaults 是重头：419 行 SKILL.md 覆盖实时/异步/缩零三种端点；`_common.py:1-7` 定义共享层（标签/命名/建模型/等端点），L27 `CREATED_BY_TAG_VALUE = "agentic-deploy-skills"` 让所有产物资源可被 tag 反查。注意 `_common.py` docstring 只提 deploy.py/deploy_async.py，但 deploy_ic.py 同样 import 它（imports 边实证）——文档滞后于代码。

**训练线（L06/L07/L08）**：llm-trainer（SKILL.md 738 行，全仓第一大）覆盖 TRL/Unsloth × HF Jobs 的 SFT/DPO/GRPO，10 篇 references 含可靠性八原则、GGUF 转换、Hub 保存纪律（训练环境一次性、产物必须 push 回 Hub）；vision-trainer（593 行）三线训练；train-sentence-transformers 是文档密度之最——16 篇 references 把四族编码器（bi/cross/sparse/multi-vector）×损失×评估器做成了百科，配 14 个可跑模板。

**部署线（L10/L11）**：spaces（15 节点，含调试阶梯与按真实报错子串组织的 known-errors 速查）、zerogpu（并发安全专文）、gradio（613 行示例集）、lora-space-builder（从任务类别推理 demo UI）。

**杂项线（L13）**：datasets（Viewer API）、tool-builder（三语基线+NDJSON 管道）、local-models（llama.cpp+GGUF）、hf-mem（显存估算）、transformers-js（692 行，第二大 SKILL.md）。

## 6. apps 应用层与活动

`apps/evals-leaderboard/collect_evals.py`（480 行）扫 trending text-generation 模型，从 model-index 元数据或开放 PR 提取基准分数（L1-14 docstring）；`apps/hackers-leaderboard/collect_points.py`（535 行）按 XP 规则累计 hackathon 参与者在讨论区/PR/外部仓库的活动。两者都是"采集器 + Gradio app.py + requirements"三件套，变更时各自 workflow 以 sha256 锁定的安装脚本装 hf CLI 后上传到对应 Space。

`apps/quests/` 四篇是 Humanity's Last Hackathon (of 2025)（README.md:10）的任务书：Week 1 补评测 / Week 2 发数据集 / Week 3 微调发布。

## 7. 勘误与边界（源码实证，引用前必读）

1. **push-quests.yml 永不自动触发**：`on.push.paths` 配的是 `quests/**`（L8），但任务书实际在 `apps/quests/`——路径过滤器永不命中，只能 workflow_dispatch 手动跑；且 L31 上传命令 `hf upload hf-skills/README quests .` 用的也是根相对 `quests`，本地该目录不存在。
2. **03_publish-hub-dataset.md 死链三处**：L11/L20/L37/L40 引用 `hf-datasets/scripts/dataset_manager.py`，L68-70 相对链 `../../hf-datasets/`——实际技能是 `skills/huggingface-datasets/` 且无 scripts/ 子目录。
3. **fast-agent-log.jsonl 是游离日志**：fast_agent 库 2026-06-19 的 session metadata WARNING 残留，非仓库功能件。
4. **hf-cli/SKILL.md:12 是自动生成物**："Generated with huggingface_hub v2.0.0. Run `hf skills add --force` to regenerate"——手改会被下次同步冲掉。
5. _common.py docstring 未列 deploy_ic.py（见第 5 节）。

## 8. 新人上手路径（沿 tour 16 步）

1. 读 README.md 安装节（四客户端各一节）→ T01
2. 看 marketplace-internal.json 的 25 个 name+description，建立技能地图 → T02
3. 跑 `uv run scripts/generate_agents.py` 观察四处生成物同步 → T04（uv 规范见 scripts/UV_RULES.md 六条）
4. 按需深入：做部署走 T06-T07，做训练走 T08-T10，做 Space 走 T12-T13
5. 改技能后：本地 `publish.sh --check` 自检 → PR 由 generate-agents.yml 五重校验 → 合并后 sync-skills-to-bucket 自动同步
6. 引用 quests 内容前先读第 7 节勘误

—— 图谱与产物：`work4ai/讲透宇宙/02-透/讲透huggingface-skills/`（本导览 + explain 6 篇 + README）；源图 `.understand-anything/knowledge-graph.json`。
