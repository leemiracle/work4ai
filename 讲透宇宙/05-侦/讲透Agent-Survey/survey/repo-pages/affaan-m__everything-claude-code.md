# affaan-m/everything-claude-code（仓一页）

> ★ 299927 · 深度 A · 图谱 1524 节点／2126 边 · 知识层 108 页 · 克隆 full
> **一句话定位**："The performance optimization system for AI agent harnesses"——可安装的 Claude Code 插件包（npm `ecc-universal` v1.10.0），含 181 技能+hooks 门禁+Node 安装器+ecc2 Rust v2 重写；是 affaan-m/ECC 改名前的 v1 快照（onboarding/ONBOARDING.md L7、L9、L13）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **v1 侧图谱**：与改名后的 ECC（讲透宇宙/05-侦/讲透Understand队列/ECC，1836n/2770e）构成跨版本对照；本仓基线 commit 1b3ccb85、570 文件入谱（onboarding/ONBOARDING.md L3）。
- **「契约驱动安装」完整范本**：schemas 十份 Schema+manifests 三清单驱动安装管线，把 181 技能分发到 7 类 harness——心智模型一句话：「契约（schemas+manifests）驱动安装管线……让技能"会自己变好"」（onboarding/ONBOARDING.md L13）。
- **skills/hooks 可靠性二分哲学**：skills 50-80% 可靠（LLM 判卷补差）vs hooks 100%（失败即透传）——"这条约束该写 prompt 还是写 hook"的判据（README.md L41-L42；CAPABILITY.md b3 L61-L64）。
- **技能进化闭环实装**：skill-evolution 五件（tracker/versioning/health/dashboard/provenance）+skill-comply 合规度量（onboarding/ONBOARDING.md L63-L67）；能力卡 25 条（a6/b5/c4/d5/e5），`claude -p` LLM 判卷四步配方（85 行最小骨架）标 skill 候选（CAPABILITY.md L7、L173）。

## 2 · 关键机制
- **安装管线**：install.sh:39 `exec node install-apply.js`；选择粒度三档 profile（5 档：core/developer 默认/security/research/full）→modules（20 个）→component（53 个 --with/--without 微调）；install-targets registry.js:9-17 七适配器（claude-home 默认/cursor/codex/gemini/opencode 等 7 适配器）（onboarding/ONBOARDING.md L45-L52、L55、L99）。。
- **hooks.json 唯一注册总表**：实测 31 条目（PreToolUse 11/PostToolUse 10/Stop 6/其余四类各 1），30 本地+1 `npx block-no-verify@1.1.2` 拦 `--no-verify` 绕过 git 钩子；hook-flags.js isHookEnabled 做按安装档位的 profile 门控（onboarding/ONBOARDING.md L59）。
- **技能生命周期五步**：tracker.js:23 追加 `~/.claude/state/skill-runs.jsonl`（outcome 枚举 success/failure/partial）→versioning.js 维护 `.versions/`+`.evolution/`→health.js 聚合成功率→dashboard.js:11 四面板→skills-health.js CLI 出口；skill-comply 环跑 `claude -p`、LLM 而非 regex 分类（onboarding/ONBOARDING.md L63-L67）。
- **ecc2 Rust v2（alpha）**：包名 `ecc-tui` v0.1.0，ratatui 0.30+rusqlite bundled+git2；tui/dashboard.rs 4359 行四窗格 TUI、session/manager.rs 3249 行，全仓 .rs 合计 15,513 行（onboarding/ONBOARDING.md L73）。
- **SQLite 状态契约**：state-store 六实体（session/skillRun/skillVersion/decision/installState/governanceEvent）Ajv 校验（scripts/lib/state-store/schema.js:8-15）；sql.js 驱动 wrapSqlJsDatabase 包装出 better-sqlite3 兼容 API（onboarding/ONBOARDING.md L55、L103）。
- **LLM 判卷骨架**：classifier.py 85 行四步——模板替换→`claude -p` haiku→fence 剥离→容错解析，可直接搬用（README.md L42；CAPABILITY.md c1 L81）。
- **镜像树即第二真相源**：.agents/skills/ 是 OpenCode 平装镜像，改技能须双写——这正是漂移来源（onboarding/ONBOARDING.md L89）。

## 3 · 已知问题与边界
- **技能数三口径打架**：plugin.json:5 宣传 156（过期）vs 磁盘实测 181（WORKING-CONTEXT.md:13 唯一活口径"47 agents, 79 commands, 181 skills"）vs .gemini 142——以 181 为准（onboarding/ONBOARDING.md L9；README.md #1 L26）。
- **bash `!` history expansion 事故只修了一半**：SessionStart 已改独立文件，Stop 6+SessionEnd 1 条仍 2KB inline `node -e` 同坑残留（README.md #2 L27）。
- **技能宣称 vs 实现差集**：SKILL.md 三步流 vs evaluate-session.js:85-98 零提取（只数 user 消息打日志）；continuous-learning v2 observer 默认 enabled:false——架构核心卖点默认不闭环（README.md #3 L28）。
- **suggest-compact 命名漂移**：SKILL.md 三处写 .js 实为 .sh，照文档配 hook 会 file not found（README.md #4 L29）。
- **ecc2 宣称超前**：CLI 帮助十余处 "claude, codex, custom"，agent_program（manager.rs:812-817）只认 claude 其余 bail——v2 仓已还清此债（讲透宇宙/05-侦/讲透Understand队列/ECC/README.md L32；本仓 README.md #5 L30）；镜像漂移 10+2：.agents/skills 全树 md5 实测 10 个 SKILL.md 漂移+2 个镜像缺失（README.md #8 L33；onboarding/ONBOARDING.md L89）。
- **DeepWiki 页数两口径**：INDEX 头自述「结构 106 页」，REPOS.tsv dw_pages=108，引言块采后者（讲透宇宙/03-查/讲透everything-claude-code/deepwiki/INDEX.md L4）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/everything-claude-code/onboarding/ONBOARDING.md（8 节 38 锚） |
| 安装管线 | 同目录 explain/01-安装管线.md |
| 技能进化/合规 | 同目录 explain/02-技能生命周期.md、07-skill-comply合规分类器.md、09-continuous-learning双代.md |
| hooks 门禁 | 同目录 explain/05-hooks门禁体系.md |
| 可复用模式 | 同目录 CAPABILITY.md（c1 判卷四步/d2 宣称 vs 实现差集审计） |
| 章节全貌 | 讲透宇宙/03-查/讲透everything-claude-code/deepwiki/INDEX.md |
| 图谱元信息 | /usr-data/data2/repos/agent-repos/repo/everything-claude-code/.understand-anything/meta.json（commit 1b3ccb85、570 文件） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：讲透宇宙/05-侦/讲透Understand队列/everything-claude-code/{README.md、onboarding/ONBOARDING.md、CAPABILITY.md}；讲透宇宙/03-查/讲透everything-claude-code/deepwiki/INDEX.md；图谱 meta.json。共 5 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `tracker.js:23`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
