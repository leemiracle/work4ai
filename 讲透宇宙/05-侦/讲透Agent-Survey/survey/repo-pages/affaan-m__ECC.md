# affaan-m/ECC（仓一页）

> ★ 302119 · 深度 A · 图谱 1836 节点／2770 边 · 知识层 56 页 · 克隆 shallow
> **一句话定位**："The harness-native operator system for agentic work"——可装进 Claude Code 及相邻 agent harness 的操作员系统（agents+skills+hooks+rules+安装器+状态库配置聚合仓），是 everything-claude-code 改名+重写 v2 后的新家（onboarding/ONBOARDING.md L8、L10）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **v1→v2 演进审计的天然样本**：本仓与姊妹仓 讲透宇宙/05-侦/讲透Understand队列/everything-claude-code（v1 快照 1524n/2126e）构成两代图谱，179 个同名技能知识在姊妹仓——两图并读即跨版本架构 diff（onboarding/ONBOARDING.md L3-L4、L10）。
- **声明式安装机器是 v2 立身之本**：7 档 profile×32 模块×76 组件三层清单+11 个编辑器目标适配器，v1 时代安装还是手工拷贝（onboarding/ONBOARDING.md L45）。
- **三语言运行时并存**：scripts/ JS 工具链+src/llm Python 抽象层+ecc2/ Rust 控制面（onboarding/ONBOARDING.md L14）。
- **写作链勘误密度极高**：勘误三十七处精选 13 条，「计数口径差」「假匹配拦截」两大甄别方法的最大实证库（README.md L24-L38）。

## 2 · 关键机制
- **改名史三处钉版证据**：pyproject.toml:37-38 Homepage/Repository 仍指旧仓 `everything-claude-code`；hooks.json:10 同时枚举 `['ecc']` 与 `['everything-claude-code']` 两代插件缓存目录；package.json:325 postinstall 已用新家——git log 仅 1 commit，考据只能靠残留（onboarding/ONBOARDING.md L8、L10）。
- **install 安装管线**：install.sh:32 `exec node scripts/install-apply.js`——shell 只是薄包装；声明面 manifests 三层（install-profiles 7 档→install-modules 32→install-components 76），计划解析做依赖 DFS 闭包；防叠装是设计红线（README.md:226）（onboarding/ONBOARDING.md L43-L47）。
- **src/llm Python 抽象层**：`LLMProvider(ABC)` 只强制 generate/list_models/validate_config 三抽象方法；全类型 frozen dataclass；OpenAI 兼容网关用模板方法——子类纯声明零逻辑（新网关 8 行接入）（onboarding/ONBOARDING.md L51-L55；CAPABILITY.md a1 L12-L14）。
- **ecc2 Rust 控制面巨文件群**：main.rs 12595 行（:110 起 328 行命令树）、session/store.rs 7109 行（StateStore 的 fn 已回源码核（12-10）：impl 内共 101 个＝87 pub＋14 私有，全文件 pub 92；ONBOARDING 的 101 数全部、CAPABILITY 的 87／92 只数 pub）、tui/dashboard.rs 15162 行仪表盘（onboarding/ONBOARDING.md L63；CAPABILITY.md L7）。
- **可配置 runner+枚举 harness 兜底**：agent_program 优先读配置 harness_runner，否则按 HarnessKind 四值（claude/codex/opencode/gemini）兜底——v1 勘误在 v2 用配置层+枚举层+回归测试三件还清（CAPABILITY.md a2 L19-L21）。
- **worktree 八态机**：STATES 冻结八态（MAIN/DETACHED/DIRTY/CONFLICT/MERGE_READY/MERGED/STALE/IDLE），状态"derived deterministically from git facts"——不是存储而是从 git 事实确定性推导；同单元 README L37/L44 作「九态」（指 install lifecycle，是另一套状态口径）（onboarding/ONBOARDING.md L69；README.md L37、L44）。
- **hooks.json 调度总表**：354 行、7 类事件 28 条命令引用 27 个脚本；质量门 block-no-verify.js 拦 `--no-verify` 跳钩（onboarding/ONBOARDING.md L73）。

## 3 · 已知问题与边界
- **计数口径差家族**："83 独有"实为 82+x-api（ignore 清单 178 条漏裁 x-api）；"manager 4 倍演进"实 2.5 倍；"七命令树"实为 6 个 clap Subcommand；angular 参考链 36 处实为 35 文件——凡引用计数先现场清点（README.md L26-L28、#13 L38）。
- **假匹配拦截家族**：技能名在 commit 示例/GitHub URL/清单数据值/指引文本命中≠引用，须消费链实证；PyPI openai 假边（scanner 把外部包解析为项目内文件）已剔除（README.md #9 L34；onboarding/ONBOARDING.md #1 L102）。
- **manifest 与 ignore 口径分裂**：healthcare 四件被 .understandignore:115-118 忽略但被 manifests security 模块策展——图谱与安装器视角不一致（README.md #4 L29）。
- **文档口径失实一例**：provenance.schema.json 被 docs/SKILL-PLACEMENT-POLICY.md:65 声称由 validateProvenance 校验，实读源码该函数是手写字段检查、根本不加载 schema（onboarding/ONBOARDING.md L85）。
- **Swift 盲区**：仓内唯一 Swift 文件（ios-icon-gen 的 generate_icons.swift）tree-sitter 无支持，函数级结构未入图谱（onboarding/ONBOARDING.md #5 L106）。
- **DeepWiki 页数两口径**：INDEX 头自述「结构 55 页」，REPOS.tsv dw_pages=56，引言块采后者（讲透宇宙/05-侦/讲透AI-10K/affaan-m__ECC/deepwiki/INDEX.md L4）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透Understand队列/ECC/onboarding/ONBOARDING.md（8 节 64 锚，含 16 步 tour 三档路线） |
| 安装机器 | 同目录 explain/04-安装与清单体系.md |
| Rust 控制面 | 同目录 explain/03-ecc2-Rust巨文件群.md |
| 技能生态 | 同目录 explain/10-agents技能依赖图.md、07/08（ito 交易族/homelab 网络族） |
| 可复用模式 | 同目录 CAPABILITY.md（a 工程模式 6 条） |
| 章节全貌 | 讲透宇宙/05-侦/讲透AI-10K/affaan-m__ECC/deepwiki/INDEX.md（1 Overview/2 Core Architecture/3 Agents/4 Skills…） |
| 图谱元信息 | /usr-data/data2/repos/ai-trending/ECC/.understand-anything/meta.json（commit 8ad4151、536 文件） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：讲透宇宙/05-侦/讲透Understand队列/ECC/{README.md、onboarding/ONBOARDING.md、CAPABILITY.md}；讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md（ECC 行）；讲透宇宙/05-侦/讲透AI-10K/affaan-m__ECC/deepwiki/{INDEX.md、1-overview-everything-claude-code-ecc.md}；图谱 meta.json。共 7 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `install.sh:32`）系原写手逐条回源核实，本页照抄未重验。转述声明：未重跑任何基准。
