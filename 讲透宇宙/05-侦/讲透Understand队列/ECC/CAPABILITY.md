# ECC（affaan-m/ECC v2.0.0）能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓 file:line 行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**1836n/2770e/16 层/16 步 tour@8ad4151**）+ ONBOARDING 64 锚 + explain 12 篇 711 锚。
> 本轮新锚已于 2026-11-20 逐条回源码重核（cat -n/sed -n/grep -n/python 计数，禁止心算）。
> **本轮现场修正 explain 口径四处**（详见 e4）：parseArgs 29→**32 文件**（28 顶层+3 ci+1 lib）、runCommand 3 份→**6 处**（含公共库 utils.js:414 白名单版）、store.rs "92 pub fn"→主 impl StateStore 实测 **87**（92=全文件含 DaemonActivity 与测试）、VALID_EVENTS 18 复核成立（首项 SessionStart 在 :14，险些误数 17——现场计数条款自救实例）。
> 终版 **25 条**（a6/b5/c4/d4/e6）。

## a) 工程模式

### a1. LLM provider 抽象：ABC 三法+模板方法网关+软失败工具循环
- **本质**：provider 无关 LLM 底座四件套——interface.py 只强制 generate/list_models/validate_config 三抽象方法（supports_tools 类内默认 True 可覆写）；全类型 frozen dataclass（追加不改旧对象，循环并发安全免费）；OpenAI 兼容网关用模板方法（基类把 api_key_env/base_url_env/model_env 做类属性，子类只声明变量名——**新网关 8 行接入**）；ReAct 工具循环软失败（未注册/异常都转 is_error ToolResult 回流模型自修正，绝不 crash）。
- **锚证**：`src/llm/core/interface.py:11`（LLMProvider(ABC)）`:14/:17/:20`（三抽象方法）`:23`（supports_tools 默认 True）；`src/llm/providers/resolver.py:16-22`（_PROVIDER_MAP 五实例化链：ASTRAFLOW/ASTRAFLOW_CN/CLAUDE/OPENAI/OLLAMA）；`src/llm/providers/astraflow.py:39`（_AstraflowBaseProvider）`:41-46`（api_key_env/base_url_env/model_env/fallback_model_env/default_base_url 类属性）`:133`/:143`（AstraflowProvider 全球/AstraflowCNProvider 中国双子类，纯声明零逻辑）`:59`（OpenAI(api_key=..., _enforce_credentials=False) 允许无 key 构造）；`src/llm/tools/executor.py:44-48`（未注册返回 is_error=True）`:54-59`（异常转错误结果）；异常翻译三家共享 `astraflow.py:113-121`（捕 SDK 异常按 "401"/"429"/"context"+"length" 文本升维 AuthenticationError/RateLimitError/ContextLengthError）。
- **可迁移**：任何多网关/多后端 LLM 工具（用户 fleet 的 zhipu coding 单端点未来扩多网关时的抽象蓝本）；异常翻译"字符串匹配脆弱但换来调用方只 catch 类型"是务实取舍。
- **去向**：**武器库**（8/10 观察：模板方法网关接入与 multivendor 思想同构，见姊妹篇）。

### a2. 可配置 runner+枚举 harness 兜底（v1 勘误兑现的完成式）
- **本质**：外部二进制分派两层——优先读配置 harness_runner（可配置 program 覆盖任意自定义名），否则按 HarnessKind 枚举兜底四内置（claude/codex/opencode/gemini），未知才 bail；v1 时代"帮助文本宣传 claude/codex/custom、实现只认 claude"的勘误在 v2 用**配置层+枚举层+回归测试**三件还清。
- **锚证**：`ecc2/src/session/manager.rs:2329`（fn agent_program）`:2332-2338`（cfg.harness_runner 可配置优先，program 为空则 bail 带语义化错误）`:2341-2344`（HarnessKind::Claude/Codex/OpenCode/Gemini 四值兜底）；回归测试 `manager.rs:4544`（agent_program_uses_configured_runner_for_cursor——配置注入 cursor-agent 断言生效）`:4562`（unknown_custom_harness "acme-runner" 同法）。
- **可迁移**：修"宣称超前于实现"类债的完成式模板：配置口开在实现层（不是帮助文本层）+显式枚举+两条回归测试锁行为；与姊妹仓 CAPABILITY e2（v1 bail 实证）构成一债两代的完整案例。
- **去向**：**武器库**。

### a3. 状态推导不存储（八态/九态分类机）
- **本质**：worktree 生命周期八态与安装体检九态都不落盘——每次从 git/文件事实**确定性重算**（classifyWorktree 决策序：isMain→DETACHED→dirty→ahead==0→conflict→时限二分→兜底），杜绝"存的状态与事实漂移"；每态语义在注释里钉版成行为契约（dirty 永不自动 GC、stale 是打捞候选不是盲删目标）。
- **锚证**：`scripts/lib/worktree-lifecycle/lifecycle.js:5`（DEFAULT_STALE_MS 7 天）`:7-15`（注释逐态 git 事实定义，首行 "derived deterministically from git facts"）`:16-25`（STATES 冻结八态 MAIN/DETACHED/DIRTY/CONFLICT/MERGE_READY/MERGED/STALE/IDLE）`:27`（classifyWorktree(facts,{staleThresholdMs,nowMs})——时间与阈值全部可注入，测试不等一周）；同哲学 install 侧 `scripts/lib/install-lifecycle.js` 九态现场钉版：:499 invalid-destination/:507 drifted/:514 ok/:522 missing/:532 missing-source/:560 unverified/:722 error/:1039 planned/:1181 uninstalled。
- **可迁移**：一切 CLI/守护进程的状态设计（部署状态/会话状态/工作区状态）——"状态是推导的投影，不是第二真相源"；测试友好来自参数全注入。
- **去向**：**skill 候选**（9/10 直列，见姊妹篇）。

### a4. 声明式三级清单+合成组件层（76→32→7 的安装机器）
- **本质**：安装面四层——profile（人群 7 档）→module（功能组 32+依赖）→component（文件面 76）+**合成层**（扫 skills/ 261 目录为每个生成 `skill-<id>` 模块，synthetic:true）——策展面管套餐、合成面保单点可装；计划解析依赖 DFS 闭包防环；dry-run 输出完整可序列化计划先证明"将做什么"再动手。
- **锚证**：`manifests/install-components.json`（76 组件，python 实测）/`install-modules.json`（32）/`install-profiles.json`（7：minimal/opencode/core/developer/security/research/full）；`scripts/lib/install-manifests.js:151`（addSyntheticSkillComponents）`:161`（modules.push 合成模块）`:500`（resolveInstallPlan）`:588`（resolveModule 递归防环）；`scripts/install-apply.js:117`（main 六形态：legacy/--profile/--modules/--skills/--locale/--config）`:147-153`（--dry-run 计划输出）。
- **可迁移**：任何"套餐×组件×文件"分发系统（IDE 插件包/服务器角色/profile 管理器）；合成层是关键创新——**策展覆盖不了的存量资产自动获得最小可装面**。
- **去向**：**武器库**。

### a5. canonical 归一层（三 reader+signature 去重+版本化规范形）
- **本质**：多家 harness 的同类配置不统一也不强改——读取侧各写各的 reader，归一层翻成自有版本化规范形（`ecc.mcp.v1`/`ecc.session.v1`），signature（transport+command+args+url 组合键）做跨家去重，密钥字段脱敏——**读取归一而非写入统一**，各家原生配置零侵入。
- **锚证**：`scripts/lib/mcp-inventory/canonical-mcp.js:3`（MCP_SCHEMA_VERSION='ecc.mcp.v1'）`:148`（buildSignature：http/sse 走 url 键、stdio 走 command+args 键）`:157`（normalizeServerEntry 注释 "from any reader"）；readers/ 三家 claude-code.js/codex.js/opencode.js；session 侧同构 `canonical-session.js` 双版本 `ecc.session.v1`+`ecc.session.recording.v1`（explain 05 已核 :7-9）；审计侧 `platform-audit.js:13`（ecc.platform-audit.v1）——三处同模式。
- **可迁移**：一切"多源同义数据对账"（多云配置/多 CI 系统/多包管理器清单）——与 a4 合成层互补：分发走声明式清单、汇聚走 canonical 归一。
- **去向**：**skill 候选**（9/10 直列，见姊妹篇）。

### a6. hooks 注册与实现分离+三档强度+inline 语法门
- **本质**：调度表集中（354 行 hooks.json 唯一注册点）+实现分散（48 个脚本自由增删不碰表）；同一 hook 经 run-with-flags 尾参（minimal/standard/strict）按安装档决定执行强度；inline `node -e` 脆弱性用 CI 里 vm.Script 语法编译检查静态兜底。
- **锚证**：`hooks/hooks.json`（354 行，python 实测 7 类事件 28 条命令、去重 27 个 .js 引用：PreToolUse 8/PostToolUse 10/Stop 6/PreCompact 1/SessionStart 1/PostToolUseFailure 1/SessionEnd 1）`:10`（bootstrap 注入式 command 内嵌根探测）`:267`（Stop 自包含式约 2KB）`:21`（尾部 `run-with-flags.js pre:write:doc-file-warning scripts/hooks/doc-file-warning.js standard,strict` 三档）；`scripts/ci/validate-hooks.js:13-32`（VALID_EVENTS 18 种全集含未用事件——超集白名单挡拼写又留扩展，python 精数）`:79`（new vm.Script 把 inline JS 解转义后语法编译检查）`:34`（type 白名单 command/http/prompt/agent）。
- **可迁移**：任何事件驱动插件系统（git hooks/编辑器插件/agent harness hooks）——注册与实现分离是扩展性首则；inline 代码进配置文件时语法门是最低限度的护栏。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. 姊妹仓图谱差异化（世代分工知识库）
- **本质**：同一项目两世代快照（v1.10.0@1b3ccb85 与 v2.0.0@8ad4151）不重扫公共资产——裁掉 179 同名技能（知识已沉淀在姊妹仓图谱），火力集中 v2 独有面（安装器/Rust 巨文件/Python LLM 层）；**两图谱并集≈两仓全部代码资产的知识覆盖**，查知识按世代查表。
- **锚证**：`.understandignore:30`（注释"同名技能 179 个裁掉…ECC 独有 83 个保留"）+清单 :31 起实测 178 条（grep -c '^/skills/'）；现场对账闭环：os.listdir=262（含隐藏 .understand-anything 非技能）−178 清单=84−1 隐藏=**83 保留**（82 真独有+x-api 同名已分叉）；README.md:37（"harness-native operator system"定位）；npm 包名两代连续 ecc-universal（package.json:2，最硬外部锚）。
- **可迁移**：understand 流水线处理"改名+重写"类仓库对（本 fleet 的 agent-repos 集群多实例场景）；差异化裁剪=扫描预算与叙事经济的双重优化。
- **去向**：**武器库**（understand 流水线世代分工标准步；8/10 观察）。

### b2. harness-native 配置仓组成学（v2 形态）
- **本质**：成熟 agent harness 配置仓=资产五件套（agents/skills/hooks/rules/commands）+安装机器（声明式清单+多目标适配器）+状态库（SQLite 七实体）+事件面（hooks 调度）+治理遥测（审计三件+governance_events）——"配置仓比应用代码更需要工具链"；v2 相对 v1 的增量全在机器侧（安装器翻倍/Rust 控制面 3.4×/Python LLM 层全新）。
- **锚证**：`README.md:37`（定位行）；`AGENTS.md:9-13`（五原则 Agent-First/TDD/Security-First/Immutability/Plan Before Execute，onboarding 已核）；`scripts/lib/state-store/migrations.js:4-111`（八表=schema_migrations+七实体 sessions/skill_runs/skill_versions/decisions/install_state/governance_events/work_items，现场 grep CREATE TABLE 全钉）；`scripts/ecc.js:7`（COMMANDS 18 子命令分发器：install/plan/catalog/consult/control-pane/doctor/repair/status/审计三件…，现场逐条数）。
- **可迁移**：搭建或评估任何 harness 配置仓的组成清单；判断一个配置聚合仓的成熟度看"有没有安装机器+状态库+遥测"三层。
- **去向**：**纯认知**（与姊妹仓 b1 组成学互为两代版本）。

### b3. 巨文件演化形态（2.5×-8.8× 的 0.1.0 内膨胀）
- **本质**：单人高速演化的 Rust 控制面在两代同名同版本（ecc-tui 0.1.0）内膨胀 3.4×（15513→52141 行）——巨文件而非巨目录（main.rs 一个 1398 行 match 吃掉全部命令分发），单 commit 快照里是化石层；六文件增幅梯度 config 8.8×＞store 5.0×＞main 4.6×＞dashboard 3.5×＞worktree 3.2×＞manager 2.5×——**膨胀最猛的是配置合并与持久化层**（能力面扩张的代偿）。
- **锚证**：现场 wc：`ecc2/src/tui/dashboard.rs` 15162/`main.rs` 12595/`session/manager.rs` 8190/`session/store.rs` 7109/`worktree/mod.rs` 2672/`config/mod.rs` 1806，总 52141；姊妹仓 v1 对照（explain 01 已核表：4359/2749/3249/1416/843/205）；`main.rs:110-438`（enum Commands 32 变体，python 计数）；`config/mod.rs:492-501`（Config::load）`:531-537`（legacy ~/.claude/ecc2.toml 兼容）分层合并 default→global→project。
- **可迁移**：读任何"巨文件仓"的心理预期管理（别从 dashboard.rs 开始读）；给重写项目做代际对比时**增幅梯度比总量更有信息量**——它指出复杂度沉淀在哪里。
- **去向**：**纯认知**。

### b4. 技能知识组织形态学（三种组织法并存）
- **本质**：技能族三种组织法各有适用域——①**薄卡厚参考**（angular-developer：154 行路由器+35 篇 3845 行按需加载，渐进披露管理上下文预算）；②**薄包装共享引擎**（orch-*：120 行引擎吃相位/门/分级，五张 42-48 行操作卡只声明"尺寸下限+相位掩码+首动规则"，"ceremony scales to blast radius"）；③**prose 链**（ito 六卡：链路活在 SKILL.md 的 Useful Skill Chains 文字里，图谱零边）。
- **锚证**：`skills/angular-developer/SKILL.md`（154 行九主题路由器）+references/ 35 篇 3845 行（现场 wc）；`skills/orch-pipeline/SKILL.md:40`（"Ceremony scales to blast radius"）`:44-49`（trivial/small/standard/large 四档×三信号取最高档表）；`skills/orch-fix-defect/SKILL.md:9-10`（"Thin wrapper over the shared engine"）；ito 六卡现场 wc 60-67 行、ITO_API_KEY 全 skills/ 7 处全只读语义。
- **可迁移**：写任何 agent skill 族的架构选型——参考厚→薄卡路由、操作多→共享引擎、合规链→独立门卫卡+prose 链；主卡常驻只有三类：触发面、决策树、反模式。
- **去向**：**纯认知**（skill 写作方法论的第三块拼图，与姊妹仓 b2 两形态互补成五形态）。

### b5. $skill 调用契约与双 harness 镜像
- **本质**：跨 harness 技能分发用**七行 yaml 调用契约**（interface 三件展示元数据+default_prompt+allow_implicit_invocation）与知识本体（SKILL.md）分离——"怎么被调用"与"何时用+怎么用"解耦；33/33 全开隐式调用（信任模型判断换省用户点名成本，靠窄任务描述兜底）；代价=四个 harness 目录间无同步机器，副本漂移系统性存在。
- **锚证**：`.agents/skills/` 33 目录×openai.yaml 33 个（现场 ls+grep：default_prompt 33/33、`Use $` 前缀 33/33、第 5 行同位）；`.agents/skills/mle-workflow/agents/openai.yaml`（7 行全文样本）；漂移实证 explain 10 已核：.claude/.agents 双副本 442 行 diff 28 行、name 分叉+commands-first vs skills-first 世代差；.cursor 副本多整节 "Voice Capture Workflow"。
- **可迁移**：设计多 harness/多平台分发的技能或插件包——契约最小表面积原则；**分发副本没有 CI diff 门禁就没有同步**（姊妹仓 e3 同族）。
- **去向**：**纯认知**（8/10 观察：镜像治理配方姊妹仓已有，本仓增量是七行契约形态）。

## c) 工具配方

### c1. 第三方同名包甄别法（PyPI openai 假边三步）
- **本质**：Python 仓 imports 对账时，`from openai import OpenAI` 这类 PyPI 包 import 会被 scanner 误解析为项目内 src/llm/providers/openai.py 产生假边——甄别三步：①import 语句有无项目内相对路径变体（`from llm.providers.openai` vs `from openai`）；②被指文件是否真实消费该 import 语义；③删边后图谱语义是否仍完整。
- **锚证**：`src/llm/providers/openai.py:9` 与 `src/llm/providers/astraflow.py:9`（两处 `from openai import OpenAI`——PyPI 包，假边源头）；onboarding 勘误#1（astraflow→openai 假边已剔除）；对照正样本 `resolver.py:10-13`（`from llm.providers...` 项目内绝对导入，真边）。
- **可迁移**：understand 流水线一切 Python 仓（与 vLLM 轮"仓根 0 字节垃圾文件吸成假边"、DataFlow 轮"from pkg import submodule 加载语义"并列的 imports 对账判据族）；通用工程：任何静态依赖分析都要区分"同名的第三方"与"项目内"。
- **去向**：**skill 候选**（并入流水线 Python 仓派发模板甄别条款，8.5/10）。

### c2. 跨仓 skills 差集对账算法（os.listdir 交集/差集+ignore 生成）
- **本质**：两个世代/两个仓的技能集对账 python 五步——os.listdir 各取全集（**注意 ls 隐藏目录陷阱**：ls 不显示 .understand-anything，os.listdir 显示）→集合交/差→对 ignore 清单逐条验证存在性（listed-but-missing 应为空）→保留数=全集−清单−非技能隐藏项→差集即新 ignore 清单素材。全程现场计数，注释与清单数不一致时两边都别信。
- **锚证**：本轮实战：`os.listdir('skills')`=262 − 178（grep -c '^/skills/' .understandignore 清单）= 84 − 1（.understand-anything 非技能）= **83 保留**，listed-but-missing=∅ 闭环；对照 ls skills/|wc -l=261（差 1=隐藏目录）。
- **可迁移**：understand 流水线一切"姊妹仓/世代仓"差异化裁剪（b1 的执行侧工具）；镜像树审计（姊妹仓 c3 md5 法的集合论前置步）。
- **去向**：**skill 候选**（9/10 直列，understand 流水线直接可用，见姊妹篇）。

### c3. inline 根探测分段扫描（改名兼容层的九路径回退写法）
- **本质**：需要"任意安装形态都能定位插件根"的 inline 脚本——path.join 分段构造候选路径数组（env CLAUDE_PLUGIN_ROOT → ~/.claude 直装位 → 两代 marketplace 位 → plugins/cache 两代缓存树两层 readdirSync），逐候选 existsSync 定位锚文件（scripts/lib/utils.js）；分段构造使路径表可枚举可维护，双代并存使改名零迁移。
- **锚证**：`hooks/hooks.json:10`（现场核：`[['ecc'],['ecc@ecc'],['marketplaces','ecc'],['everything-claude-code'],['everything-claude-code@everything-claude-code'],['marketplaces','everything-claude-code']]` 六位+`['ecc','everything-claude-code']` 两代 cache 树，锚文件 `scripts/lib/utils.js`）；同构 `hooks.json:21/:32/:43/:56`（bootstrap 注入式一族）。
- **可迁移**：任何"插件/包改名后旧安装位仍要工作"的兼容层（npm bin 软链/编辑器插件缓存/多版本共存）；比写死单路径或全盘扫目录都省。
- **去向**：**武器库**。

### c4. 活查反过期（catalog --json+find 型 CLI 知识自查询）
- **本质**：目录类知识一律现查不缓存——知识卡只存"怎么查"（catalog.js --json/find/install-plan 三件活取清单），不存"查到什么"；把"知识过期"问题转化为"每次重读"纪律。
- **锚证**：`skills/ecc-guide/SKILL.md:25`（"Answer from current files, not memory"，explain 12 已核）`:30-36`（三条查询命令）；查询面本体 `scripts/ecc.js:7` COMMANDS 表 catalog/plan/list-installed 三子命令（现场数 18 项）。
- **可迁移**：任何大仓的自导览卡/agent 记忆设计（与数字镜像"cache miss 不上网、写路径失效缓存"同族思想的两端：那边管嵌入缓存，这边管知识时效）；给 agent 写"关于本仓"类技能时的第一原则。
- **去向**：**武器库**（8/10 观察）。

## d) 方法论

### d1. v1→v2 勘误兑现追踪法（版本升级审计）
- **本质**：旧世代钉过的勘误清单是新世代的**现成审计起点**——逐条 grep 新仓验证"修了没有、怎么修的、有没有测试锁"；修法分三档：真修复（配置层+枚举+回归测试）、半修复（同坑修一半）、未迁移（姊妹仓勘误原样存活）。
- **锚证**：真修复样本 a2（v1 "agent 类型宣称超前"→v2 manager.rs:2329 四 harness+harness_runner+测试 :4544/:4562）；半修复样本 explain 06（v1 "bash `!` history expansion 只修 SessionStart"→v2 Stop 三条仍 inline 自包含式，hooks.json:267 现场核）；未迁移样本 README.md:1400 技能表条目（onboarding 勘误 7 延续）。
- **可迁移**：一切跨版本/跨世代仓审计（understand 流水线增量轮的标准前置步）；升级依赖或换库时"老坑清单"就是回归测试清单。
- **去向**：**skill 候选**（9/10 直列，见姊妹篇）。

### d2. 策展层与内容厚度倒挂审计
- **本质**：知识库的策展面（manifest 模块收录）与内容面（技能实际厚度）是两个独立账本——审计=对每个资产 grep 三份 manifest 计命中：厚卡零命中（只能靠合成组件单点装）=倒挂，薄卡进套餐=正常；量化指标=「策展覆盖数×平均行数」vs「全集行数」。
- **锚证**：倒挂实锤：homelab 族五卡 1188 行，devops-infra 模块只策展 2 张规划卡（现场 python：`['skills/homelab-network-readiness','skills/homelab-network-setup']`，pihole 274/vlan 311/wireguard 305 三张最厚的零命中）；对照正常样本 angular-developer 3845 行进 framework-language 模块（explain 09 已核 51 路径）；救命层 `install-manifests.js:151-185` 合成组件保证可装性。
- **可迁移**：任何策展型知识库/包管理器的分发质量审计（pip extras/npm bundle/IDE 插件推荐位）；"能装上"不等于"会被装上"——默认套餐才是真正的分发面。
- **去向**：**skill 候选**（9/10 直列，见姊妹篇）。

### d3. 口径分裂检测（三账本对账）
- **本质**：同一资产在多个治理系统里有多个口径（manifest 说它是 security 资产/ignore 说它是 v1 遗产/文档说它是独有技能）——检测法=按资产名 grep 全部账本比对分类结论，分裂处即治理面无单一事实源的实证。
- **锚证**：healthcare 四件三账本分裂（explain 12 已核）：`manifests/install-modules.json:325` 策展进 security 模块 vs `.understandignore:115-118` 忽略（v1 共享）vs onboarding 曾计入"三领域家族 13 卡"（勘误后 9）；同族小案例：onboarding "install-targets 在 scripts/" 实在 scripts/lib/（explain 04 勘误）。
- **可迁移**：任何多系统治理的仓（CI 白名单×lint 黑名单×文档清单×安装清单）；与 d2 是同一审计的两个切面——d2 查覆盖、d3 查一致性。
- **去向**：**武器库**。

### d4. 巨文件考古法（命令树入口+测试剥离+双口径计数）
- **本质**：读 7000-15000 行单文件的路径压缩——从 enum Commands 入口数变体（python re 计数不信注释）、沿 match arm 挑简单命令追到持久层、#[cfg(test)] 段剥离后再数（store.rs 三处不带 IF NOT EXISTS 的 CREATE TABLE 是迁移测试复现旧 schema，混入即误）；函数计数必须区分"主 impl 内"与"全文件"两个口径。
- **锚证**：`main.rs:110-438`（python 数 32 变体——explain 03 口径复确认）；`store.rs:158`（impl StateStore 现场数 **87 pub fn**，全文件 92 含 impl DaemonActivity:98 与测试——**explain 03 "92 个 pub fn" 的口径修正**）；`store.rs:5139/:5190/:5701`（#[cfg(test)] 迁移测试复现旧 schema，explain 03 已核）；入口顺序建议 explain 03 六.1（先 Status :1829 别从 dashboard.rs 开始）。
- **可迁移**：understand 流水线 explain 阶段读巨文件的标准动线；任何 Rust/大型单文件仓的快速测绘。
- **去向**：**武器库**（与 vLLM 轮"巨仓 .understandignore 裁剪"互补的行内版）。

## e) 反模式坑

### e1. PyPI 同名包假边（scanner 解析陷阱）
- **本质**：scanner 把 PyPI 包 import（`from openai import OpenAI`）解析为项目内同名文件（src/llm/providers/openai.py）产生假依赖边——图谱若不剔除，"astraflow 依赖 openai 模块"这类错误结论会污染下游所有依赖分析；函数体内延迟 import（ollama.py:54-56）则是同族反向坑（该发的边没发）。
- **锚证**：`src/llm/providers/openai.py:9`/`astraflow.py:9`（`from openai import OpenAI` PyPI）；`src/llm/providers/ollama.py:54-56`（`import urllib.request`/`import json` 在 generate 函数体内——scanner 盲区）；onboarding 勘误#1（假边已剔除记录）。
- **可迁移**：c1 是本坑的甄别配方；一切"生成器+人工补齐"流水线都要把"假阳性边"与"假阴性边"分开记账。
- **去向**：**纯认知**（配方已在 c1）。

### e2. x-api 漏裁 4 行 drift（差集清单的分叉盲区）
- **本质**：跨仓差集生成 ignore 清单按"目录名相同"判定，但同名目录内容可能已分叉（ECC 版多 4 行 Drift-prone 警示）——按名裁剪会把"同名不同质"的资产一刀切掉旧版；漏裁（清单少一条）反而是良性事故：更新版知识进了图谱。
- **锚证**：`skills/x-api/SKILL.md` 234 行（现场 wc）`:9-12`（Drift-prone skill 警示块，姊妹仓 230 行无此块——explain 01 已核）；`.understandignore` 清单 178 条不含 x-api（现场 grep 确认在保留集内）。
- **可迁移**：一切按名做集合运算的流水线（git sparse-checkout/rsync exclude/裁剪清单）——**名字相等≠内容同源**，对"改过的同名资产"清单生成器应输出冲突警告而非静默裁剪。
- **去向**：**武器库**。

### e3. "注释 179 是笔误"勘误再反转（清单类机器产物两边都别信）
- **本质**：ignore 注释写"裁 179"、清单实测 178 条——第一层勘误判"注释差 1 采信 178"；全集比对（两仓 skills 目录交 179）证明**注释才是对的**：清单漏裁 x-api。结论：清单类产物的注释数与条目数不一致时，两边都别信，用全集重算做第三方裁判。
- **锚证**：`.understandignore:30`（注释 179）vs :31 起清单 178 条（grep -c '^/skills/'）；两仓交集 179（explain 01 全集实测）；最终口径 83=82 独有+x-api 已分叉（本轮对账闭环复认）。
- **可迁移**：一切"注释 vs 代码/清单"漂移的仲裁法（UCCL e11 注释-代码漂移家族的清单版）；机器生成清单时把计数写进生成器输出而非手写注释。
- **去向**：**纯认知**。

### e4. 数字口径修正清单（上游产物数字不牢，下游核锚负担）
- **本质**：本轮核锚对 explain/onboarding/任务书三方口径的现场修正十处——数字在叙事层传递最多三轮就开始漂移，只有回源码计数能终结争议；修正本身是能力（每处修正都省下后来者的一次误引）。
- **锚证**（本轮全现场）：①parseArgs 29→**32 文件**（grep -rln scripts/：28 顶层+3 ci+1 lib）；②runCommand 3 份→**6 处**（含 utils.js:414 公共库白名单版——公共版存在却未被复用，见 e6）；③store.rs "92 pub fn"→主 impl **87**（92=全文件）；④任务书"manager 4 倍"→**2.5×**（8190/3249，4.6× 是 main.rs、8.8× 是 config/mod.rs——任务书"2.5×-4.6×"漏了 store 5.0× 与 config 8.8× 两端）；⑤任务书"worktree 九态"→**八态**（九态是 install-lifecycle，两状态机易混）；⑥onboarding "install 四态 ok/missing/drifted/modified"→九态且 **modified 不存在**（explain 04 已修，本轮 :499-:1181 九态全钉）；⑦onboarding "七命令树"→六棵（explain 03 已修）；⑧onboarding "178 采信"→反转 179 对（e3）；⑨VALID_EVENTS 险数 17→复核 **18**（首项 SessionStart 在 :14 被截——**sed 区间切片丢首行**是本轮新踩的计数坑）；⑩ecc.js COMMANDS ":10-80"→**:7** 起 18 项（行号口径）。
- **可迁移**：understand 流水线"任务书引用数字先问全量口径"纪律的再实证（HKUDS 轮后第 3 次）；sed/grep 切片计数时显式核对首末行内容。
- **去向**：**纯认知**（+流水线派发模板补条款：切片计数先验边界）。

### e5. pihole 同卡自相矛盾（知识卡内部一致性）
- **本质**：同一张卡内推荐域名自相矛盾——自注承认 `.home.arpa`（RFC 8375）是标准、Best Practices 又写"Set home.lan as your local domain"、全文示例全用 `.home.lan`；家族级还有示例 IP 三套并存（192.168.3.x 扁平/192.168.1.x wireguard/192.168.10-99.x 规划版），恰用 setup 卡明令避开的前缀。
- **锚证**：`skills/homelab-pihole-dns/SKILL.md:195-198`（自注"The IETF-reserved suffix is .home.arpa (RFC 8375) — use that to follow the standard"）vs `:19/:193/:204-206`（nas.home.lan/pi.home.lan/grafana.home.lan 示例）；对照 `skills/homelab-network-setup/SKILL.md:69-74`（"Use home.arpa for local names"+nas.home.arpa/pihole.home.arpa）；wireguard <内网地址>/24 vs setup:51 明令避开（explain 08 已核，本轮复核 setup 侧锚）。
- **可迁移**：读任何社区贡献知识包（origin: community 卡 40/261——外部收编内容的一致性无守门）；写知识卡时"标准推荐"与"实践示例"必须同源。
- **去向**：**纯认知**。

### e6. 复制粘贴税与公共库失灵（parseArgs 32+runCommand 6 三族语义）
- **本质**："每脚本零依赖可独立运行"路线的直接成本——CLI 骨架（参数解析+子进程封装）在 32+6 处私有复制，语义已三族分叉（返回 null/throw/白名单对象）；**最狠的是公共库 utils.js 里有现成安全版 runCommand（白名单+元字符拒绝），顶层脚本依然各自私有**——公共件存在不等于被消费，抽取重构若不迁移调用点是负优化。
- **锚证**：`function parseArgs` 现场grep **32 文件**（scripts/ 顶层 28+ci/ 3+lib/ 1）；`function runCommand` **6 处**：`scripts/lib/utils.js:414`（白名单版：allowedPrefixes git/node/npx/which/where+剥引号后元字符检查+execSync，返回 {success,output}）vs `scripts/operator-readiness-dashboard.js:547`（spawnSync 数组版，失败**返回 null** :553-555）vs `scripts/platform-audit.js:225`（失败 **throw**）vs `scripts/ecc.js:193`（分发器版 spawnSync 子脚本）vs `scripts/lib/github-discussions.js:18`/`scripts/lib/tmux-worktree-orchestrator.js:324`；utils.js 全图 fanIn 21（图谱）却收编不了这族。
- **可迁移**：CLI 工具族的骨架抽取决策——零依赖路线可走但要把税记在账上（修一个旗标 bug 要修 32 处）；审计任何仓时"grep 同名函数定义数"是复制粘贴税的秒级量化法。
- **去向**：**武器库**（与 UCCL e6 双实现演化未迁移同族互证）。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a3（状态推导不存储）、a5（canonical 归一层）、c1（同名包甄别 8.5/10）、c2（跨仓差集对账）、d1（勘误兑现追踪）、d2（策展倒挂审计） |
| 武器库 | a1、a2、a4、a6、b1、c3、c4、d3、d4、e2、e6 |
| 纯认知 | b2、b3、b4、b5、e1、e3、e4、e5 |

> 终版 **25 条**（a6/b5/c4/d4/e6）。锚抽验记录（2026-11-20 现场编号输出）：manager.rs:2341-2344 四 HarnessKind 值、lifecycle.js:16-25 八态 STATES、install-modules.json devops-infra 仅 2 条 homelab 路径、canonical-mcp.js:148 buildSignature、hooks.json 354 行/28 条/27 脚本（python 三口径同测）均命中；skills 对账 262−178−1=83 闭环（listed-but-missing=∅）。
> 详见姊妹篇 CAPABILITY-SKILL-CANDIDATES.md（9/10 直列 5 条+8/10 观察留档 6 条）。
