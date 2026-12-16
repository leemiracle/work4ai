# everything-claude-code（ECC）能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓 file:line 行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**1524n/2126e/16 层/15 步 tour@1b3ccb85**）+ ONBOARDING 38 锚 + explain 12 篇 349 锚。
> 本轮新锚（explain 未覆盖或口径修正者）已于 2026-11-20 逐条回源码重核：session-manager.js:44-47/:56-59（Date round-trip）、install-targets/cursor-project.js vs codebuddy-project.js（diff 实测仅四行差异）、hooks/hooks.json:296-373（七条 inline 自举壳；python 重计 31=17 直连包装+7 自举+2 bash+4 裸+1 npx——修正 explain 05 的 26 条口径）、run-with-flags.js:16-159、plugin.json:4/:65、agent.yaml:11-145（134 项）、GEMINI.md:7（142 口径，非 :9）、state-store/index.js:6/:12/:27-34、sync-ecc-to-codex.sh:63-110/:177-241、.codebuddy/install.sh:43/:60/:76、classifier.py:17-84、runner.py:44-75、scenario_generator.md:14-45、spec_generator.py:33-66、main.rs:52/:68/:81 vs manager.rs:812-815、strategic-compact 三处 .js 引用 vs suggest-compact.sh:1、fal-ai-media 正典/镜像同行异名 :55-56/:70-71、validate-install-manifests.js:90/:122-128、镜像 md5 抽验（tdd-workflow/claude-api DRIFT、bun-runtime SAME）。
> 终版 **25 条**（a6/b5/c4/d5/e5）。

## a) 工程模式

### a1. 适配器工厂+复制粘贴双胞胎（七目标适配器两类体量）
- **本质**：多目标分发先用工厂吃掉共性——createInstallTargetAdapter 吃 10 行声明式配置产冻结适配器；剩余差异小到 diff 只有四行（id/target/rootSegments/nativeRootRelativePath）时，复制粘贴双胞胎是可容忍债，但连 50 行 planOperations 展平逻辑都逐行相同，已在借债边缘。
- **锚证**：`scripts/lib/install-targets/helpers.js:225`（工厂入口）`:320`（Object.freeze 冻结产物）`:184`（createFlatRuleOperations：Cursor/CodeBuddy 不认子目录规则，把 `rules/<ns>/<file>` 展平成 `rules/<ns>-<file>`）；`cursor-project.js:9-16` vs `codebuddy-project.js:9-16`（本轮 diff 实测仅 :10/:11/:13/:15 四行差异）；`registry.js:66`（module.exports 注册七适配器）；`scripts/lib/install-manifests.js:7`（SUPPORTED_INSTALL_TARGETS 七值：claude/cursor/antigravity/codex/gemini/opencode/codebuddy）。
- **可迁移**：任何"同接口多落点"系统（多编辑器/多平台 CLI/多云 SDK）——先抽工厂压扁共性，差异残余四行级才允许复制对；新增目标照 codebuddy 模板 10 分钟接入。
- **去向**：**武器库**。

### a2. run-with-flags 失败即透传门禁包装层
- **本质**：全部 hook 经统一包装三段——stdin 透传契约（1MB 上限+truncated 标记）、profile 声明式门控、惰性 require 快路径；铁律=包装层任何异常路径（门控未启用/脚本缺失/run 抛错）都把 raw 原样写回 stdout 并 exit 0——**门禁挂了不能搞挂用户会话**。
- **锚证**：`scripts/hooks/run-with-flags.js:16`（MAX_STDIN=1MB）`:21-31`（truncated 判定）`:93-116`（四路透传 exit 0 群）`:131`（读源码正则探测 module.exports+run 才进程内 require——注释明示 legacy hook 模块作用域副作用风险）`:140`（hookModule.run(raw,{truncated,maxStdin})）`:150-159`（legacy spawnSync 带 30s 超时）；`hooks/hooks.json` 31 条中 17 条直连本包装+7 条 inline 自举壳（解析插件根后仍委托本包装，见 e5）+2 条 bash 版。
- **可迁移**：一切"旁路检查点"（git hook/CI 本地钩子/editor 拦截器/agent 工具守门）——可用性优先于严格性；退出码契约 0 放行/2 阻断；保守快路径探测（源码嗅探再加载）是性能优化的安全模板。
- **去向**：**skill 候选**。

### a3. 导出面双策略：整目录挂载 vs 逐项点名
- **本质**：插件/包市场导出面是显式取舍——plugin.json 的 skills 数组仅一项 `"./skills/"` 整目录挂载（181 技能零维护成本，代价是 description 里的计数退化为必腐文案）；agent.yaml 逐项点名 134 个（精确声明，代价是每增技能要改、覆盖 74% 只能渐进）。
- **锚证**：`.claude-plugin/plugin.json:65`（`"skills": ["./skills/"]`）vs `:4`（description "38 agents, 156 skills, 72 legacy command shims"——156 已过期成勘误源头）；`agent.yaml:11-145`（skills 节 134 项）`:4`（自述 "manifest coverage expands" 诚实标注覆盖不全）`:146`（commands 节 79 项全量）。
- **可迁移**：任何插件市场/生态导出面设计——选整目录就把数字从文案里删掉，选点名就要进 CI 对账；两策略同仓并存+各自代价明示是最好教材。
- **去向**：**武器库**。

### a4. 状态存储按消费频率分家（JSON 指纹+SQLite 遥测+sql.js wrap）
- **本质**：低频人读状态用 JSON 文件（安装指纹：人可读/git 可 diff/Ajv 校验/零依赖，doctor/repair 按 operations 记录反查漂移）；高频机器遥测用 SQLite（六实体）；SQLite 驱动选 sql.js 纯 WASM 免 node-gyp——npm install 永不因原生编译失败，wrap 出 better-sqlite3 兼容 API。
- **锚证**：`scripts/lib/state-store/index.js:6`（require sql.js）`:12`（`~/.claude/ecc/state.db`）`:27-31`（注释钉版"sql.js db.export() implicitly ends any active transaction"——磁盘写必须推迟到 COMMIT 后）`:34`（wrapSqlJsDatabase）；`scripts/lib/state-store/schema.js:9-15`（六实体 session/skillRun/skillVersion/decision/installState/governanceEvent）；install-state 走 JSON：Ajv 优先编译 schema、依赖缺失降级手写 fallback（install-state.js）。
- **可迁移**：CLI 工具状态设计标准答案——按"谁消费、多久写一次"选载体；WASM 驱动换原生编译零失败是 npm 分发件选型条目。
- **去向**：**武器库**。

### a5. 三态标记段托管注入（BEGIN/END 用户内容隔离）
- **本质**：往用户已有文件注入托管内容用标记对三态机——目标不存在→新建追加；恰好一对 `<!-- BEGIN ECC -->/<!-- END ECC -->` 且序正→awk 只换标记段内内容；标记存在但不成对→剥全部标记行重 append——**被管理段随意重写、用户段落永远隔离**，且全程 gsub(/\r$/) 兼容 CRLF。
- **锚证**：`scripts/sync-ecc-to-codex.sh:177-178`（ECC_BEGIN/END_MARKER）`:193-210`（replace_ecc_section）`:212-252`（三态判定：bc==1 && ec==1 && fb<fe 才走换段）`:241`（无标记 append）；CRLF 兼容 `:202/:216/:224/:234`。
- **可迁移**：一切"生成内容注入用户配置"（dotfiles 管理器/gitconfig include 段/README badge/生成代码块）——比整文件覆盖或尾巴 append 都正确；同族对照：.codebuddy/install.sh:60/:76 的 copy_managed_file（目标存在即 return 1 仅补 manifest——"不覆盖优先于最新"的另一种实现）。
- **去向**：**武器库**。

### a6. 日历有效性 round-trip 校验（Date 0 基月份/日期滚动双坑的正样本）
- **本质**：解析 YYYY-MM-DD 不信正则格式——先范围检查再 `new Date(year, month-1, day)` 构造后回读 getMonth()/getDate() 比对，不一致即拒；因为 Date 构造器会把 Feb 31 滚成 Mar 3、月份又是 0 基，**round-trip 回读是唯一可靠判据**；配套注释钉版 UTC 午夜时区坑。
- **锚证**：`scripts/lib/session-manager.js:44-45`（注释明言 "Date constructor rolls over invalid days (e.g., Feb 31 → Mar 3), so check month roundtrips"）`:46-47`（`if (d.getMonth() !== month - 1 || d.getDate() !== day) return null;`）`:56-59`（"new Date(dateStr) interprets YYYY-MM-DD as UTC midnight which shows as the previous day in negative UTC offset timezones"→改用 local 构造）。
- **可迁移**：一切日期字符串解析入口；与 openclaw CAPABILITY e2（Date.UTC(2026,8,1) 九月陷阱）互证成 fleet 级 Date 家族——那边踩坑、这边防御，对照着记。
- **去向**：**武器库**。

## b) 领域心智模型

### b1. Claude Code 配置仓组成学（五件套+双形态+镜像生态）
- **本质**：成熟的 Claude Code 配置仓=commands/skills/hooks/agents/rules 资产五件套+安装管线+治理遥测+多编辑器适配面；正典纪律一句话——skills/ 是 canonical workflow surface、新贡献先进 skills/、commands/ 仅作 legacy slash 兼容壳；仓内并存 v1 Node 工具链与 ecc2 Rust 重写双形态（WORKING-CONTEXT 明示 2.0 still alpha）。
- **锚证**：`AGENTS.md:121-123`（canonical/legacy 钉版三行：skills canonical→commands legacy shim only）；`WORKING-CONTEXT.md:9-16`（Current Truth 五条：main 分支/v1.10.0/47-79-181/ecc slug/2.0 alpha）；图谱 L15-L16（.claude 定制面 13 文件+多 harness 适配面 69 文件——分发终点）。
- **可迁移**：搭建或评估任何 harness 配置仓的组成清单；理解 skills vs commands 的代际关系（slash 命令→技能化演进）与"配置仓比应用代码更需要工具链"（04 篇）的判断。
- **去向**：**纯认知**。

### b2. 技能知识组织两形态（规则库 vs 手册）+概念资产先行
- **本质**：技能=SKILL.md+scripts+提示词模板三件式，知识组织两形态对应两类消费节奏——规则库（remotion 把领域知识切成 28 个独立小文件按需 Read，上下文按需加载）vs 手册（videodb 374 行主文档+10 个 vendored 参考文档，SDK 知识离线化防文档漂移）；manim 示范"概念资产先行于规则"：52 行场景文件是规则的具象原型，比抽象规则进入门槛低。
- **锚证**：`skills/remotion-video-creation/SKILL.md:16-43`（目录清单逐条链接 28 规则，与 rules/*.md 实数一一对应）；`skills/videodb/SKILL.md:373`（vendored references 声明）；`skills/manim-video/assets/network_graph_scene.py:4-48`（六节点五箭头三拍动画）与 `SKILL.md:53-59`（Network Graph 规则组正是该场景的文字化）`:67`（直接指路为起手模板）。
- **可迁移**：写任何 agent skill 的知识架构选型——改得勤/查得密的领域用规则库，SDK 类用手册；给规则组配一个可运行的具象原型资产。
- **去向**：**纯认知**（skill 写作方法论素材）。

### b3. skills/hooks 可靠性二分（概率性指导 vs 确定性强制）
- **本质**：skills 是"模型可能遵循的指导"（probabilistic，~50-80% 触发），hooks 是"环境必然执行的强制"（100%）；低遵守率技能的正解是升格为 hook——整仓治理哲学的一句根，也是 v1→v2 演进的动机原文。
- **锚证**：`skills/continuous-learning/SKILL.md:112-113`（Homunculus 洞察原文："v1 relied on skills to observe. Skills are probabilistic—they fire ~50-80% of the time. v2 uses hooks for observation (100% reliable)"）；`skills/skill-comply/SKILL.md:56-58`（reports include hook promotion recommendations for steps with low compliance）。
- **可迁移**：一切 agent harness 的行为治理设计——"这条约束该写 prompt 还是写 hook"的判据+指导升格强制的通道设计；与 deepseek-agent-design 的 surface/log-only 二分互证。
- **去向**：**纯认知**。

### b4. agent 编排控制平面形态（ecc2：三进程一库+重用优先）
- **本质**：多 agent 并行编排=CLI 子命令+daemon+TUI 三种进程形态共享单 SQLite 真相源（ecc2.db）；分配策略优先重用而非生成（ReusedIdle>ReusedActive>Spawned>DeferredSaturated 防并行爆炸）；daemon 带短期记忆（DaemonActivity 记近期 pass 效果决定下轮先 rebalance 还是先 dispatch、cooloff 防对饱和系统连续派发）——不是 dumb cron。
- **锚证**：`ecc2/src/main.rs:15`（"ECC 2.0 — Agentic IDE control plane"）`:43`（Commands 枚举：Dashboard/Delegate/Assign/DrainInbox/AutoDispatch/CoordinateBacklog…）`:329-331`（无参数默认进 Dashboard）；`ecc2/src/session/manager.rs:812`（agent_program）；store.rs DaemonActivity（prefers_rebalance_first/dispatch_cooloff_active，explain 03）；单体大文件风格：dashboard.rs 4359/manager.rs 3249/main.rs 2749 行。
- **可迁移**：设计多 agent worktree 编排器的参考架构（用户 fleet 的多 worker understand 流水线同构）；"重用优先于生成"与"饱和即延迟"两条策略可直接搬。
- **去向**：**纯认知**。

### b5. Markdown 即协调协议（多 agent 三件套）
- **本质**：多 agent 协调不走消息队列走 Markdown 文件——每 worker 一目录必含 status.md/task.md/handoff.md 三件，agent 可读、人类可审计、git 可 diff；代价是解析器自己写（299 行编排会话收集器近一半在解析 Markdown）。
- **锚证**：`scripts/lib/orchestration-session.js:58`（parseWorkerStatus 正则抽 `- State:` 字段）`:124`（三件套约定数组）`:134-136`（status/task/handoff 路径拼装）；package.json（orchestrate:status/orchestrate:worker/orchestrate:tmux 三入口）。
- **可迁移**：多 agent/多会话协作的零基建协调层——文件即协议；与 claw.js 的"Markdown 即数据库"（会话 .md 追加 `### [ts] role`+同构正则回读，claw.js:48-54/:112-120）同一家族，两处实证。
- **去向**：**纯认知**。

## c) 工具配方

### c1. `claude -p` LLM 判卷四步配方（85 行最小骨架）
- **本质**：把语义匹配外包给小模型的四步——①提示词模板字符串替换（{steps_description}/{tool_calls} 占位符，模板放 prompts/ 目录用 `Path(__file__).parent.parent` 锚定与 cwd 无关）；②subprocess 调 `claude -p <prompt> --model haiku --output-format text`（timeout=60）；③剥 markdown 围栏；④json.loads+逐值 int()+仅留 list，异常一律降级告警+空 dict——**阅卷失败=本次无证据≠系统故障**；输入截断硬预算 input[:500]/output[:200] 控 prompt 体积。
- **锚证**：`skills/skill-comply/scripts/classifier.py:17`（classify_events）`:35`（截断）`:47`（["claude","-p",prompt,"--model",model,"--output-format","text"]）`:50`（timeout=60）`:62-85`（_parse_classification：:64 strip/:74 json.loads/:76 non-dict 告警/:84 失败降级）；模板侧 prompts/classifier.md:18（"Match based on the MEANING of the tool call, not just keywords"）。
- **可迁移**：一切"LLM 当阅卷员"场景（评测/合规/轨迹分类/守门）——85 行全部可搬；测试无需 API key（patch 掉 classify_events 即可，tests/test_grader.py 三态 mock 范本）。
- **去向**：**skill 候选**。

### c2. stream-json 双流配对解析（Claude Code 轨迹标准件）
- **本质**：解析 `claude -p --output-format stream-json` 的标准姿势=双流配对——assistant 消息的 tool_use 事件挂 pending 表，user 消息的 tool_result 按 tool_use_id 配对 pop；**未配对的 pending 也补空 output 事件**（中断的调用同样算证据）；配套 re.sub 清洗 scenario id+resolve().relative_to() 防路径穿越。
- **锚证**：`skills/skill-comply/scripts/runner.py:44-47`（--max-turns/--add-dir sandbox/--output-format stream-json）`:70-75`（_safe_sandbox_dir：re.sub 清洗+relative_to 校验）`:93-161`（_parse_stream_json：:113-125 tool_use 挂 pending/:128-149 按 tool_use_id 配对 pop/:148-156 未配对补空）。
- **可迁移**：解析 Claude Code 会话流的一切工具（遥测/评测/复盘/审计）——用户侧 mini_claude.py 遥测三元组与 Claude Code 逆向线（13 册）的直接配件。
- **去向**：**skill 候选**。

### c3. 镜像树 md5 全量对比法（34=33+1 自指）
- **本质**：审计复制粘贴镜像树三步——①逐目录 md5/diff 对比 SKILL.md；②结构差异维度分离（openai.yaml 单侧存在是良性结构差，必须从内容漂移里滤掉，否则告警噪声淹没真漂移）；③漂移方向判定（正典新、镜像旧是常态方向）；注意镜像树里可能藏自指目录（.agents/skills/everything-claude-code 是镜像独有非正典投影）。
- **锚证**：本轮实测 `.agents/skills/` 34 目录=33 有正典同名+1 自指 everything-claude-code（ls 实证）；md5 抽验 tdd-workflow/claude-api DRIFT、bun-runtime SAME（与 explain 10 的 23 一致/10 漂移清单吻合）；`.agents/skills/strategic-compact/` 缺 suggest-compact.sh（ls 实测仅 agents/+SKILL.md）。
- **可迁移**：任何复制粘贴式多树同步审计（多编辑器分发/多仓镜像/monorepo 复制件）；前提结论=没有 CI diff 门禁就没有同步（c3 是发现债的方法，门禁才是根治）。
- **去向**：**skill 候选**。

### c4. 嵌套 claude 防自环双开关
- **本质**：在 Claude Code 里再起 claude 子进程必须显式摘宿主标记，否则递归观察/嵌套误判——本仓两家实现各发明一个开关：claw.js spawnSync 时 `env:{...process.env, CLAUDECODE:''}` 清嵌套标记防孙进程误判；continuous-learning-v2 observer 跑分析时 `ECC_SKIP_OBSERVE=1 ECC_HOOK_PROFILE=minimal` 双变量闭环防"ECC 观察 ECC"递归。
- **锚证**：`scripts/claw.js:94-97`（spawnSync('claude', args) + `env: { ...process.env, CLAUDECODE: '' }`）；`skills/continuous-learning-v2/agents/observer-loop.sh:206`（ECC_SKIP_OBSERVE=1 ECC_HOOK_PROFILE=minimal claude --model haiku --print）`:4-6`（"Fix for #521: Added re-entrancy guard, cooldown throttle…" 头注）。
- **可迁移**：一切"agent 工具再起同款 agent"场景（orchestrator/observer/评测器/子代理工具）——两开关语义不同：CLAUDECODE 是宿主身份标记（清空即匿名），ECC_SKIP_OBSERVE 是观察者逃逸标记（设一即豁免）。
- **去向**：**武器库**。

## d) 方法论

### d1. 唯一活口径文件（WORKING-CONTEXT Current Truth 模式）
- **本质**：多文档仓的计数/状态口径必腐——解法是设一个 Current Truth 节明示唯一活口径（47 agents/181 skills/79 commands），其余文档里的数字全部定性为过期快照（156/142 不是谎言是历史）；引用计数只认这一处。
- **锚证**：`WORKING-CONTEXT.md:9-16`（"## Current Truth" 五条：main/v1.10.0/`47`-`79`-`181`/ecc slug/2.0 alpha）；过期对偶两侧：`.claude-plugin/plugin.json:4`（"38 agents, 156 skills, 72 legacy command shims"）与 `.gemini/GEMINI.md:7`（"36 specialized agents, 142 skills, and 68 commands"）；活口径同伙 `AGENTS.md:3`（47/181/79）。
- **可迁移**：任何 README×N 的仓库口径治理；understand 流水线"任务书引用数字先问全量口径"纪律（HKUDS 轮两次实证）的仓内侧对应物——写数字的那一行必须只有一处。
- **去向**：**武器库**。

### d2. 宣称 vs 实现差集审计法（三源清单）
- **本质**：对文档宣称逐条 grep 实现，三个高发源——①帮助文本/参数枚举（codex/custom 十余处宣称 vs 实现只认 claude 即 bail）；②SKILL.md 步骤流（宣称三步 Session Evaluation→Pattern Detection→Skill Extraction，脚本实测只有第一步的正则计数+两行 log 就 exit 0）；③config 键（八键只消费两键，纯摆设配置）；附极端形态：架构图核心卖点默认关闭（observer.enabled:false——默认安装只落观测数据无人分析）。
- **锚证**：`ecc2/src/main.rs:52/:68/:81`（帮助文本 "Agent type (claude, codex, custom)"）vs `ecc2/src/session/manager.rs:812-815`（agent_program 只认 "claude"，other => bail!("Unsupported agent type")）；`skills/continuous-learning/SKILL.md:26-31` vs `scripts/hooks/evaluate-session.js:87-99`（countInFile 正则计数+exit 0，零提取）；config.json（patterns_to_detect 5+ignore_patterns 3+auto_approve+extraction_threshold=8 键值）vs `evaluate-session.js:60/:68`（只读 min_session_length/learned_skills_path）；`skills/continuous-learning-v2/config.json:3-4`（"observer": {"enabled": false}）；`skills/remotion-video-creation/SKILL.md:3`（"29 domain-specific rules"）vs rules/*.md 实数 28。
- **可迁移**：读任何 agent 工具仓/选型评估的标配审计（本仓 8+ 处实证）；understand 流水线 explain 阶段的标准动作——与"行号锚从源码核实"条款并列的文档面姊妹条款。
- **去向**：**skill 候选**。

### d3. LLM 判卷责任分界+容错分级（模糊层外包/确定层留码/必需品重试/证据品容错）
- **本质**：模糊层（哪次工具调用算哪个行为步骤——语义匹配）外包 LLM 且模板明令 "Do NOT use regex patterns"；确定层（before/after 时序）用时间戳代码判定；容错按产物地位分级——spec 是流程必需品用重试救 YAML（max_retries 循环），分类结果是增量证据异常即降级空 dict。
- **锚证**：`skills/skill-comply/prompts/spec_generator.md:5`（"Do NOT use regex patterns" 配正反例）；`scripts/grader.py:28-59`（_check_temporal_order 确定性时序：after_step 查已 resolved 步骤最新时间戳/before_step 前瞻最早时间戳）；`skills/skill-comply/scripts/spec_generator.py:33/:35/:66`（for attempt in range(max_retries+1) 重试）vs `classifier.py:84`（Failed to parse → warning 降级）。
- **可迁移**：一切"LLM 判卷"类系统（评测/审核/分类管线）的责任分配骨架——与 c1 配方一体两面：c1 是工具，d3 是为什么这样分。
- **去向**：**纯认知**。

### d4. 提示独立性三档测量（supportive/neutral/competing）
- **本质**：测"指导是否真改变行为"的对照实验设计——同一任务自动生成三档递减严格度场景：supportive（提示词点名支持技能）/neutral（不提技能）/competing（指令与技能对着干），跑真实 claude -p 抓工具轨迹对比遵守率——技能在用户没提它时是否仍生效（independence）与顶不顶得住对抗指令（robustness）一次测出。
- **锚证**：`skills/skill-comply/prompts/scenario_generator.md:14/:24/:33`（level_name: supportive/neutral/competing）`:41-45`（三档定义：explicitly instructs / no mention / instructions that conflict）；`skills/skill-comply/SKILL.md:44-46`（提示独立性测量意图）。
- **可迁移**：评测任何 agent 指导件（skill/rules/系统提示词段/persoan 卡）的实效——比"跑一遍看输出"高一个方法论档次；用户 fleet 的人格/分支卡评测可直接套用。
- **去向**：**skill 候选**。

### d5. 契约治理：七真三虚分级+CI 五重不变量
- **本质**：schema 生态按消费者分级——grep 引用找出真契约（七件被 CI/runtime Ajv 消费构成"文档即测试"闭环）与纯声明（三件零 enforcement 的规范先行，不是失败而是阶段：契约先立、enforcement 后补）；清单系统配 CI 校验当宪法：路径独占（一个目录只属一个模块）+full profile 必须全覆盖+组件 id 前缀与 family 绑定——数据完整性不变量排在功能测试之前短路失败，坏了安装管线会静默错装。
- **锚证**：schemas/ 十份七真三虚（真：ecc-install-config→lib/install/config.js、hooks→ci/validate-hooks.js、三清单→ci/validate-install-manifests.js:16-18、install-state→lib/install-state.js、state-store→state-store/schema.js；虚：package-manager/plugin/provenance 全仓零 .js 引用）；`scripts/ci/validate-install-manifests.js:90`（claimedPaths = new Map()）`:122-128`（"is claimed by both … ERROR" 路径独占）`:164-172`（full 全覆盖）/`:182-188`（前缀绑定）。
- **可迁移**："配置即数据"仓的治理骨架；UCCL a7"lint 即架构"的清单系统版——规则不留文档留可执行检查。
- **去向**：**武器库**。

## e) 反模式坑

### e1. 入口名即 API：.js/.sh 命名漂移
- **本质**：strategic-compact SKILL.md 三处写 suggest-compact.js 且命令带 node 前缀，盘上真身是 bash 脚本 suggest-compact.sh——照文档配 hook 直接 file not found 永不触发；.sh 重写 .js 后文档零同步，且 .agents 镜像侧该文件整个缺席。
- **锚证**：`skills/strategic-compact/SKILL.md:33`（"The `suggest-compact.js` script runs on PreToolUse"）`:49/:53`（`"command": "node ~/.claude/skills/strategic-compact/suggest-compact.js"`）vs `skills/strategic-compact/suggest-compact.sh:1`（#!/bin/bash）；`.agents/skills/strategic-compact/`（本轮 ls 实测仅 agents/+SKILL.md，脚本缺席）。
- **可迁移**：改实现语言/扩展名=breaking change，入口名是 API；仓内 validate-* 九件没有一件校验文档里的可执行引用——文档可执行引用进 lint 是缺口。
- **去向**：**纯认知**。

### e2. 帮助文本超前宣称（参数枚举未实现）
- **本质**：CLI 帮助文本十余处写 "Agent type (claude, codex, custom)"，agent_program 实现只认 "claude"、其他值直接 bail——参数枚举在文档层超前于实现层，用户传 codex 运行时才发现不支持。
- **锚证**：`ecc2/src/main.rs:52/:68/:81`（帮助文本枚举）vs `ecc2/src/session/manager.rs:812-815`（只认 "claude"，other => bail!("Unsupported agent type: {other}")）。
- **可迁移**：读 alpha 期工具（WORKING-CONTEXT 自认 "still alpha rather than GA"）的帮助文本要打折；写 CLI 时枚举值与实现同步，宁可帮助文本少列。
- **去向**：**纯认知**。

### e3. 复制粘贴镜像的漂移维护债（10+2 处 md5）
- **本质**：手工镜像不是字节拷贝而是第二真相源——34 镜像目录 10 个 SKILL.md 漂移（方向一致=正典新镜像旧）+2 文件缺失；最狠的是 fal 调用参数两代命名**同行并存**（正典 app_id/input_data vs 镜像 model_name/input，:55-56/:70-71 逐行对照），哪代现行仓内无仲裁——技能代码块里的 API 调用示例没有 lint，改名后旧示例静默腐烂。
- **锚证**：本轮 md5 抽验 tdd-workflow/claude-api DRIFT、bun-runtime SAME；`skills/fal-ai-media/SKILL.md:55-56/:70-71`（app_id: "fal-ai/nano-banana-2"/input_data）vs `.agents/skills/fal-ai-media/SKILL.md:55-56/:70-71`（model_name/input 同位置异名）；`.agents/skills/strategic-compact/` 缺 suggest-compact.sh。
- **可迁移**：一切多编辑器/多仓分发——没有 CI diff 门禁就没有同步（c3 是发现法，门禁是根治）；改正典技能记得三处双写（skills/+.agents/+.cursor/）。
- **去向**：**武器库**。

### e4. CJS module.exports 的 tree-sitter 盲区
- **本质**：scripts/ 全 CommonJS（module.exports 命名导出），tree-sitter 对 CJS 函数级提取系统性有限——图谱函数级节点不可靠，file 级节点与 imports 边可靠；读 scripts 代码直接读源文件勿依赖函数节点。
- **锚证**：`scripts/lib/install-targets/registry.js:66`（module.exports = {…} 命名导出风格）；`scripts/lib/utils.js:6-10`（require 风格）；ONBOARDING 勘误 8；同族现象侧证：run-with-flags.js:131 对 33 个 hook 脚本正则探测 module.exports 仅 12 个命中。
- **可迁移**：understand 流水线 JS/CJS 仓派发模板条款（与 C/C++ 七类盲区、TS scanner 全空并列的 JS 特例）；任何基于 tree-sitter 的 JS 分析。
- **去向**：**武器库**（并入流水线多语言盲区清单候选）。

### e5. 同坑修一半（inline 自举壳七条残留）
- **本质**：SessionStart 因 inline `node -e` 里 `!` 字符触发 bash history expansion 爆雷（CLI 头部报 hook error），修复=抽独立 bootstrap 文件；但 Stop×6+SessionEnd×1 共 **7 条仍是 inline node -e 自举壳**——每条 ~2KB 压缩 JS，内含九路径插件根回退与同样的 `if(!org.isDirectory())continue;`，未爆雷只因 hook 以非交互 shell 执行（history expansion 默认关）——同一个坑修了曝光的一处、留了七处同构的。
- **锚证**：`hooks/hooks.json:296/:308/:319/:332/:345/:358/:373`（七条 node -e 自举壳，本轮 python 重计 31 条=17 直连包装+7 自举壳+2 bash 版+4 裸直连+1 npx——修正 explain 05 的"26 条"口径）；`scripts/hooks/session-start-bootstrap.js:6-17`（事故注释：`!` can trigger bash history expansion + By extracting to a standalone file 修复声明）。
- **可迁移**：修复后的覆盖率审计——bug 修完先 grep 同构模式还有几处；"未爆雷≠安全"（依赖非交互 shell 默认行为的炸弹）。
- **去向**：**武器库**。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a2（hooks 门禁三原则）、c1（claude -p 判卷四步）、c2（stream-json 双流配对）、c3（镜像 md5 治理）、d2（宣称 vs 实现差集审计）、d4（提示独立性三档） |
| 武器库 | a1、a3、a4、a5、a6、c4、d1、d5、e3、e4、e5 |
| 纯认知 | b1、b2、b3、b4、b5、d3、e1、e2 |

> 终版 **25 条**（a6/b5/c4/d5/e5）。锚抽验记录：session-manager.js:46-47（round-trip 判定）、hooks/hooks.json:296-373（七条 inline 自举壳+python 重计口径）、ecc2/src/session/manager.rs:812-815（Unsupported agent type bail）均 2026-11-20 回源码编号输出命中；镜像 md5 抽验 tdd-workflow/claude-api DRIFT、bun-runtime SAME 与 explain 10 清单吻合。
> 详见姊妹篇 CAPABILITY-SKILL-CANDIDATES.md（9/10 直列 6 条+8/10 观察留档 5 条）。
