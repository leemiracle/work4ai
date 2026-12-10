# Claude Code（v2.1.261）Harness 机制清单卡

## 0. 来源说明

- **对象**：Claude Code v2.1.261 `claude.exe`（215MB Bun 单文件可执行，ARM64 ELF）。
- **产物形态**：Bun 解包（`.bun` section 偏移考古）→ 1,818 模块/57MB 明文 JS+103 个 zstd 内嵌文档 → REA v6.5.0 应用图谱（38,619 节点/46,027 边）→ 14 册精编报告。全程静态分析。
- **证据等级**：结论带 `[file+偏移]` 锚源码直读 [S]/内嵌文档 [D]/推断 [I]；锚格式 `[NN 册 §X]`（14 册在 `work4ai/讲透宇宙/01-学/讲透ClaudeCode-REA/`），关键论断已逐册核实。
- **一句话定位**：核心极小（agent loop 概念 ~60 行，mini 版 551 行复刻），外围极大（215MB 的 99% 是运行时/安全网/UI/生态）；一切机制服务两件事——**上下文窗口内信噪比**与**防注入纵深防御**。

> 按机制域组织。每条=描述+关键数字+册号锚+设计启示（→）。

## 一、Agent Loop

**M-01 主循环=while 状态回卷**：OSS `query()` 递归改写为 `while(!0)` turn 循环（`Vtr`[chunk-1kyfp16b offset=4214827]）：吸收事件→autocompact 判定→组装 systemPrompt+流式执行器→内层重试闸→回卷组装下轮。→ 生产循环选迭代不选递归：栈可控、状态可打点。[02 册 §2]

**M-02 消息三分账**：turn 内分 `mr`（起始上下文）/`_i`(assistant 消息)/`Cl`（tool_result+附件），持有者 `Di`；refusal 回撤时 reset。→ 回滚粒度按桶设计，恢复才有边界。[02 册 §2]

**M-03 流中即起工具**：`DJn`=Promise.race(模型流 next(), 工具完成通知)——模型还在吐字，已完成工具结果即外发；`Ept` 队列状态机 queued→executing→completed→yielded。→ 工具执行延迟是 agent 体感性能第一杠杆。[02 册 §3]

**M-04 终止 reason 全集 11 种**：completed/max_turns/hook_stopped/aborted_streaming/rapid_refill_breaker/model_error/cancelled…——终止是枚举不是布尔。→ 显式枚举终止原因，遥测/重试/熔断才有抓手。[02 册 §2]

**M-05 中断合成 tool_result**：abort 按原因生成合成 tool_result（ESC→interrupted/转后台→cancelled/其余→user-rejected），messages 永远闭合无悬空 tool_use。→ 上下文完整性是 API 协议层硬约束，中断路径最易踩。[02 册 §3/§5]

**M-06 恢复型 transition 内聚**：内层重试闸处理截断恢复/malformed_tool_use 重试/thinking-only nudge/stop-hook 阻断，不打外层循环。→ 错误恢复是循环内部一等状态机。[02 册 §2]

**M-07 attachment 附件系统**：queued_command/poll_events/hook_additional_context/edited_text_file 等类型，注入时机三档（turn 启动/turn 中/工具轮间）；**0 条产出留队列不丢弃**。→ 会话外信息进上下文走统一附件协议。[02 册 §5]

**M-08 transcript 重放内容替换**：重放旧 transcript 按 readFileState 快照还原当时文件内容。→ 历史与当前盘上状态解耦，回放才可信（checkpoint 基础）。[02 册 §5]

**M-09 重试引擎 `UIe`**：默认 10 次（`CLAUDE_CODE_MAX_RETRIES` 钳 15；watchdog 模式持久重试 6h）；退避 500ms·2ⁿ 封顶 32s+25% jitter；429 优先 retry-after 头（≤6h）。→ 重试是独立引擎而非 SDK 参数。[02 册 §6 / 04 册 §6]

**M-10 分错误韧性表**：529 限 3 次后换模型；400 beta→剥 beta 重试（会话级 latch）；坏媒体块定点摘除；thinking 签名被拒→全量剥块；流空闲 5min 看门狗+字节级 watchdog；认证按通道自愈（OAuth/CCR/AWS/GCP/WIF）。→ "认证自愈不换模型"与"过载换模不换凭据"正交分离。[02 册 §6 / 04 册 §8]

## 二、工具体系

**M-11 工具六类字段+保守默认**：`Tt` 构建工具对象：标识（name/aliases/searchHint）/schema（Zod）/校验权限/行为/属性（**isConcurrencySafe/isReadOnly 默认 false**）/渲染存储（stripForStorage/maxResultSizeChars）。→ 安全是 opt-in：并发/只读属性须显式申请。[03 册 §1]

**M-12 注册表三级**：核心 8 件套恒在（Read/Write/Edit/Glob/Grep/Bash/PowerShell/NotebookEdit）；**80 个工具对象**懒加载+feature gate 装配；SIMPLE 模式裁到 [Read,Edit,Write]。→ 核心恒定+外围懒加载：工具集大小是上下文经济问题。[03 册 §2]

**M-13 执行管线 10 步**：解析（查不到→**合成 `<tool_use_error>` 不中断循环**）→Zod→MCP schema→validateInput→PreToolUse→权限决策→call→mapToolResult→PostToolUse（updatedToolOutput 再过 safeParse；改文件补 stale 提示）→持久化。→ 工具错误是数据不是异常，循环永不打断。[03 册 §3]

**M-14 权限 decision 协议**：`{behavior: allow|ask|deny|passthrough, updatedInput, decisionReason:{type:hook|sandboxOverride|…}}`。→ 权限裁决是一等数据结构，可审计可改写。[03 册 §3]

**M-15 Bash 工业级**：超时 120s 默认/600s 上限（钳制+note）；输出 30K 字符默认/150K 硬顶，溢写文件+路径提示；前台 2s 未完→arm 后台槽；后台轮询 1s/4096B/8MB 后转文件。→ 长任务与长输出都有"降级表示+可取回"路径。[03 册 §4]

**M-16 sleep/sed 拦截**：`sleep ≥25s` 直接 block（errorCode 10）；sed 编辑→按 Edit 权限通道走。→ 拦的不是命令，是**模型绕过专用工具守卫的捷径**。[03 册 §4]

**M-17 Bash 命令分类器**：find/grep=搜索、cat=读、mv/cp/rm=写——供 isReadOnly/遥测。→ 通用 shell 权限粒度靠语义分类逼近专用工具。[03 册 §4]

**M-18 Read 真实约束**：运行时=256KB/25K token 双约束+自动按行二分分页（提示 offset=N+1）。→ 文档口径与运行时约束分离。[03 册 §5，勘误 #1]

**M-19 file-state 跟踪**：成功 Read 记 `{content, mtimeMs, offset, limit, isPartialView}`；Edit/Write 前置校验"读过且未变更"——**errorCode 6**(not read)/**7**(stale)/**9**(须 replace_all)；同参且 mtime 未变→`file_unchanged` 复用。→ content+mtime 快照一个机制做免重读+stale+去重三件事，mini 版 30 行。[03 册 §5 / 10 册 §5]

**M-20 Write 拦截子代理报告文件**：子代理写 REPORT*.md 被拦（ec=5 "return findings as text"）。→ 工具层强制结论走消息通道。[03 册 §5]

**M-21 ToolQueue 双重屏障**：安全工具全并行；**首个不安全工具=启动屏障+结果按序回流屏障**（不阻塞 UI 但阻塞后续不安全工具）；并发上限 `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY` 默认 **10**。→ 并发安全是工具属性，调度按属性分组。[03 册 §6]

## 三、权限与沙箱

**M-22 三态规则+硬序**：allow/deny/ask，求值器 `rho`[offset=2271929]，硬序 **deny>ask>allow>兜底 ask**。→ 20 行可复刻的骨架。[06 册 §1]

**M-23 Bash 匹配三分类**：`git diff:*`=prefix 语义；`git diff *`=wildcard；其余 exact；默认大小写敏感。→ 前缀与通配是两种语义，须显式区分（用户配置最大歧义源）。[06 册 §1]

**M-24 路径规则=gitignore 语义+realpath 全覆盖**：allow 要求**每个候选路径（含 realpath）都被覆盖**。→ symlink 逃逸用"全候选放行才放行"根治。[06 册 §1]

**M-25 规则来源 10 槽全序**：user→project→local→flag→policy→cliArg→command→session→toolsNarrowing→mcpServerPolicy→hostCredential，先匹配先赢。→ 多层配置合并必须全序可预测。[06 册 §1]

**M-26 危险规则过滤+拼写体检**：`Bash(*)`/`Bash(curl*)`/`iex` 类宽放行展平时直接跳过（遥测 tengu_ant_overly_broad_bash_detected）；startup 有 "check for typos" 体检。→ **用户写的 allow 规则本身就是攻击面**。[06 册 §1]

**M-27 六种权限模式**：default/acceptEdits/plan/bypassPermissions/**dontAsk**（ask 一律改判 deny，headless 不弹窗）/**auto**（分类器审批）；Shift+Tab 循环 plan→default→acceptEdits→auto→bypass，dontAsk 不进循环。→ headless 与交互各有专属模式。[06 册 §2，勘误 #4]

**M-28 auto 四级快路径**：acceptEdits 模拟→安全 allowlist→分类器两阶段→ask 硬顶回落。→ **LLM 审批是最后一档不是第一档**。[06 册 §2]

**M-29 ask 三出口+选项即规则预览**：SDK canUseTool 回调/CLI 弹窗（一次性、"always allow"、会话级宽限、switch to mode）/远程 relay（ask/deny 都按 deny 回传）；always-allow 写回 settings.local.json（六型纯函数 reducer）。→ 审批 UI 每个选项都预览将写入的规则。[06 册 §3]

**M-30 三沙箱实现**：macOS=seatbelt（SBPL deny-default）；Linux=bubblewrap（--unshare-net/pid/user+cap-drop ALL+ro-bind 基线+写白名单+seccomp 封 Unix socket+socat 网络桥）；Windows=srt-win.exe+沙箱用户+WFP 网络过滤。**grep landlock 全产物零命中**。→ 每平台选原生最强原语。[06 册 §4，勘误 #5]

**M-31 沙箱 profile 五节双向合并**：network（allowedDomains+CEL）/filesystem（与 Edit/Read 规则**双向合并**）/credentials（envVars deny/mask，文件 mask=哨兵替换+jwt decode）/excludedCommands/强度。→ 沙箱配置与权限规则是同一模型两面。[06 册 §4]

**M-32 autoAllowBashIfSandboxed（默认 true）**：**沙箱内 Bash 自动放行**。→ 沙箱是权限加速器不是枷锁——安全与流畅不对立，全篇最反直觉的决策。[06 册 §4]

**M-33 Bash 静态文件写守卫**：命令内静态提路径入闸（写白名单外→走 Edit 通道）；`dangerouslyDisableSandbox` 无豁免→改判 ask；deny 规则与硬 safetyCheck **永不被豁免**。→ 兜底防线不可豁免是底线。[06 册 §5]

## 四、Hooks

**M-34 33 个事件**（权威清单=插件 hook 注册表 `uG()`[offset=4006050]，六族）：工具族（PreToolUse/PostToolUse/PostToolUseFailure/PostToolBatch）、权限族（PermissionDenied/Request）、用户与会话族（UserPromptSubmit/Expansion、SessionStart/End、Notification、MessageDisplay）、停止与压缩族（Stop/StopFailure/Pre·PostCompact）、子代理与任务族（SubagentStart/Stop、TaskCreated/Completed、TeammateIdle）、环境族（Pre·PostModelSwitch、ConfigChange、Worktree Create/Remove、InstructionsLoaded、Cwd/File/Directory Changed、Elicitation±Result、Setup）；每事件有 matchQuery+专有输出字段。→ hook 面=生命周期全景（全名表见 07 册）。[07 册 §1，勘误 #6]

**M-35 async hooks**：12 个事件支持——stdout 首行 `{"async":true,"asyncTimeout":ms}` 转后台，超时后经 rewake 通道回来。→ 慢 hook 不阻塞主循环。[07 册 §1]

**M-36 超时矩阵**：默认 10min；UserPromptSubmit/prompt 型 30s；agent 型 60s；SessionEnd 夹 [1.5s,60s]。→ 事件间超时预算差两个数量级。[07 册 §2]

**M-37 五种 hook 形态**：shell/http/mcp_tool/**prompt**（直接调 LLM，Stop 事件只答 `{"ok":…,"impossible":…}` JSON 三态）/**agent**（起带工具子 agent 验证 "completed the given plan"）。→ LLM-as-judge 的工程化：约束 JSON、证据不足=不满足、impossible 单列。[07 册 §2]

**M-38 聚合序 deny>defer>ask>allow>passthrough**（allow 仅在无其他决定时生效）；同构 hook 跨层级去重；`if` 条件**复用权限规则**（如 `Bash(rm:*)`）。→ 多 hook 组合可预测；条件语法复用=零新概念。[07 册 §2]

**M-39 function hooks 运行时**：插件 JS 导出 `register(on,options)`；**hooks-worker=Bun Worker 进程**（per-plugin MessageChannel，IPC 14 种消息）；宿主 API `$` 40+（model/tool/store/fs/ui）——**受控能力面而非裸 Node**；JSX UI；限额 1MB/文件、512 文件、8MB 总。→ 插件底座=进程隔离+能力 API+资源限额。[07 册 §3]

**M-40 权限汇合 `sho()`（最关键发现）**：hook deny 一票否决>deny 规则（hook allow 压不过）>ask 规则（hook allow 被重浮为 ask）>hook allow（canUseTool/分类器仍拦）>正常管线；updatedInput 不过 schema→直接 deny；**confined session 一律忽略 hook allow**（grant 只来自命令行）。→ **扩展不能给自己提权**——插件系统安全基石。[07 册 §5]

**M-41 policy 压制**：disableAllHooks 分层压制，但 SDK callback hooks 仍跑。→ 企业策略压制不可控扩展，不压宿主内建。[07 册 §4]

## 五、MCP

**M-42 九种传输**：stdio（NDJSON）/sse（GET+POST 双通道）/http（streamable+mcp-session-id）/ws/sse-ide/ws-ide/**claudeai-proxy**（跳过 initialize，capabilities 走 base64 头 ≤6144B）/**sdk**（进程内注册）。协议 LATEST=**2025-11-25**，向后 5 版本。→ 传输矩阵覆盖本地×HTTP×IDE×云×进程内。[08 册 §1，勘误 #12]

**M-43 发现缓存+惰性连接**：命中缓存不拨号直接产 `type:"cached"` 客户端——**工具列表先上、首次调用才真连接**；stale 后台静默重拨（swr）；失败缓存 TTL 15min（插件 4h）——死服务器不拖慢启动。→ MCP 启动性能根治方案：发现与连接拆成两个时刻。[08 册 §2]

**M-44 连接编排**：本地 stdio 批 3、远程批 20；连接+list 30s、握手 5s、空闲 stdio 30min/远程 5min。→ 本地慢启动与远程快启动用不同批次与回收。[08 册 §2]

**M-45 env 白名单继承**：stdio 子进程仅继承 HOME/PATH/SHELL 等 **6 个**变量；stderr 缓冲 64MB。→ 子进程默认干净环境，防凭据泄漏。[08 册 §1]

**M-46 stdio 关闭序列**：stdin.end→2s→SIGTERM→2s→SIGKILL。→ 优雅退出三段式+超时兜底。[08 册 §1]

**M-47 http 消息级恢复**：断流带 last-event-id+**replayMessageId** 消息级恢复；403→升权重试。→ 断点粒度到单条消息。[08 册 §1]

**M-48 per-tool permission_policy**：服务器配置里 `tools:[{name, permission_policy: always_allow|ask|deny}]`。→ 第三方工具权限从整服务器信任进化到逐工具三态。[08 册 §3]

**M-49 命名协议**：`mcp__<server>__<tool>`；MCP prompts→slash command。→ 外部工具有防碰撞命名空间。[08 册 §4]

**M-50 ToolSearch 延迟加载**：MCP 工具 schema 不进系统提示词，检索按需取回（token 预算 10%、放大 ×2.5；ENABLE_TOOL_SEARCH=0 全延迟/100 全加载）；永不延迟名单=memory 三件套/Agent/SendUserMessage 等核心工具。→ 工具泛滥解法=检索代替堆 schema，核心常驻。[08 册 §4 / 05 册 §4]

**M-51 SSRF/协议防护**：SSE 同源强制；stdout 溢出断连（防服务器拿 stdout 当日志管道）；OAuth 全流程（metadata→PKCE→刷新）；认证三源互斥（headersHelper>headers>oauth）；**MCP URL 无通用内网拦截**（产品决策：内网 MCP 合法）。→ 协议正确性防护先于网络封禁。[08 册 §5]

**M-52 `.mcp.json` 上限 2MB、作用域 8 个**；`role:"comms"` 服务器成为唯一用户通道（见 M-60）。→ 配置有物理上限；特殊角色服务器是一等概念。[08 册 §3]

## 六、Subagents

**M-53 Agent/Task 工具输入面**：description/prompt/subagent_type/model（枚举四族）/name（≤64 字符）/**run_in_background 默认 true**/isolation（worktree/remote）。→ 派发参数即编排协议。[09 册 §1]

**M-54 spawn 前置 12 道有序闸**：深度帽→teammate 扁平化→类型权限（`Agent(type)` 可 deny）→预算→**并发槽默认 20**→fork 前置→requiredMcp 30s 等待→**agent.spawn hook（可改写/拒绝）**…。→ 防御纵深教科书排序：**最便宜的检查最先做**。[09 册 §1]

**M-55 注册表五源+19 字段 frontmatter**：policy>flag>project(`.claude/agents/*.md`)>user>plugin>builtin，同名后写覆盖+inode 去重+`pu()` 热失效；frontmatter 19 字段（tools/model/effort/permissionMode/maxTurns/memory/hooks/mcpServers…）。→ 子代理是声明式资产，热失效让迭代零重启。[09 册 §2]

**M-56 插件版 agent 不能自带提权**：permissionMode/hooks/mcpServers **被忽略并告警**。→ M-40 铁律第三落点。[09 册 §2]

**M-57 隔离=AsyncLocalStorage+intent forwarding**：子代理独立 agentContext（transcript/pendingMessages/看门狗/TaskRegistry）；**关键实证：普通子代理经 `dDn` 只继承"近期用户意图种子"而非全量历史；只有 fork 才全量继承+共享 prompt cache**。→ "子代理看不到父会话"是机制不是提示词约定。[09 册 §3]

**M-58 权限 bubble+worktree isolation**：子代理权限在父沙泡内；文件隔离用 git worktree（EnterWorktree/ExitWorktree）。→ 文件系统隔离用现成原语。[09 册 §3]

**M-59 final report 提取规则**：`_ut` 提取**末条 assistant 文本块**（10 万字符帽）；生命周期 spawn→queued→running→（keepalive 停靠）→completed/failed/killed/blocked。→ 子代理结论提取必须显式设计（末条文本+截断帽）。[09 册 §4]

**M-60 通知即消息**：`<task-notification>` 五段 XML（task-id/status/summary/result/usage）以 **user 消息**回传 owner；SendMessage 可从 transcript 断点复活死代理。→ 父会话零特殊 API 看见子代理；resume 建立在 transcript 持久化上。[09 册 §4]

**M-61 SendMessage 13 种 kind**：main/agent-live（pendingMessages 排水）/agent-stopped（→resume）/agent-evicted（→mailbox）/uds/bridge/desktop_host…。→ 跨会话通信是路由表不是点对点。[09 册 §5]

**M-62 notify_when_idle+身份 pin**：一次性空闲订阅（仅主会话、9 种失败原因）；`i2n`=[name+ref] 防名漂移（重名 latest wins，ref 消歧）。→ 廉价完成通知；命名寻址必须带代际消歧。[09 册 §5]

**M-63 模型四级解析链**：tool 参数>frontmatter>env（CLAUDE_CODE_SUBAGENT_MODEL）>inherit 父模型；FORCE=1 时丢弃 Task 的 model 参数。→ 子代理模型四级兜底+强制继承开关（防成本失控）。[09 册 §1 / 04 册 §4]

**M-64 协调者第三形态**：env `CLAUDE_CODE_COORDINATOR_MODE`+`claude --bg`+workers/peers 体系；文档未提的加固=keepalive 停靠/watchdog/identity pin。→ 多 worker 编排是独立产品形态而非子代理放大。[01 册 §2 / 09 册 §6]

## 七、Skills 与插件

**M-65 命令即技能**：Skill 与 slash command 是同一 `type:"prompt"` 结构两态，共用 processPromptSlashCommand 管线。→ 不要做两套系统。[11 册 §1]

**M-66 SKILL.md frontmatter 17 字段**（Zod 实证）：name/description/model/allowed-tools/disable-model-invocation/user-invocable/when_to_use/paths/hooks/context fork/agent/background/created_by/mcpServers…。→ 技能是结构化资产不是裸文本。[11 册 §1]

**M-67 渐进披露三层**：L1 常驻=skill_listing（desc ≤1536 字符截断；**总预算=上下文×4%**；超限降 name-only，bundled 永不降；**只对新出现技能发**）；L2 调用=**整份正文注入**；L3=附属文件模型自己 Read。→ 常驻封顶+调用全量+附属按需——上下文经济学范本。[11 册 §2]

**M-68 插件合法结构**：`.claude-plugin/plugin.json`+skills/+commands/+agents/+hooks/+`.mcp.json`（`mcp__plugin_<p>_<s>__<tool>`）+.lsp.json+output-styles…——全过 **path-traversal 检查**；组件显式指认（逃逸即错）。→ 白名单目录结构，安全检查先于加载。[11 册 §3]

**M-69 plugin.json 治理字段**：userConfig（不合 schema 降级默认加载不失败）/dependencies（semver 相交）/installationPreference（org 下发 available/required/auto_install/not_available）。→ 配置错误降级不失败；企业分发在一等字段。[11 册 §3]

**M-70 marketplace 11 种源**：github/url/git/**npm（未实现）**/file/directory/hostPattern/pathPattern/skills-dir/**settings（org 管理员内嵌市场）**/claudeai；可自动更新=github/git/url/settings；git-subdir 走 sparse-checkout；安装态五源 enabledPlugins 合并。→ settings 型源=无需外部仓库的组织级推送。[11 册 §3]

**M-71 plugin eval 质量门禁**：`claude plugin eval`：evals/ 目录、**六型 graders**、MCP mock 回放、隔离沙箱、v1 JSON 契约。→ 生态质量靠 eval 不靠 review。[11 册 §5]

**M-72 propose_skills 真身**：=claude.ai **账号技能提案卡片**（render-only+read-before-improve）；与 save_skill/SendUserFile 构成三条技能交付通道；agent 动态性来自插件安装/settings JSON/热失效三机制。→ "动态注册"传闻的机制级澄清。[09 册 §6 / 11 册 §4，勘误 #7]

## 八、上下文管理

**M-73 autocompact 阈值分级**：compact 阈值 `win−13000`；分级 blocked(win−3000)/compact/warn(win−20000)/ok；有效窗口 `window−min(模型上限,20000)`，auto 默认 1M（sonnet-5 特例 500k）。→ 阈值是窗口函数+四档分级，不是单条百分比线。[02 册 §4]

**M-74 compact 双熔断**：连续 3 次失败→本会话停自动 compact；compact 后 3 turn 内又触发×3→`rapid_refill_breaker`（提示小批读取或 /clear）。→ 自动化失败要有熔断+诊断出口。[02 册 §4]

**M-75 8 段式摘要模板**：独立摘要调用（querySource="compact"，**禁 prompt caching**）；8 段=Primary Request/Key Technical Concepts/Files and Code Sections/Errors and fixes/Problem Solving/**All user messages（编号近逐字）**/Pending Tasks（含精确下一步）/Current Work and Next Step。→ 摘要结构化到段级；"用户消息近逐字保留"是防意图丢失关键段。[02 册 §4 + mini_claude.py 实证]

**M-76 预计算 compact**：turn 中 arm（Git 闸门），后台预跑分组摘要，下 turn `precomputed_compact_swap` 换入。→ 压缩成本移出关键路径=预取。[02 册 §4]

**M-77 microcompact**：收集大工具 tool_use id，保留最近 5 个，**仅当可省 ≥20k token** 才把旧 tool_result 替换为 cleared 标记或 persisted-output（提示 Read 取回）；同步删 readFileState——**状态与内容共存亡**。→ 细粒度压缩只动工具输出不动对话；有最低收益门槛。[02 册 §4 / 10 册 §5]

**M-78 context_hint 灰度**：compact 决策交服务端（beta+target_tokens_saved 75000），422/424 回退本地。→ 压缩决策也在服务端化实验。[02 册 §4]

**M-79 transcript=消息树**：`~/.claude/projects/<slug>/<sessionId>.jsonl`；record **40 种**、fold 四类、写策略三类；每行 **parentUuid 链**+gitBranch+slug。→ 对话是显式消息树：rewind/分支/fork 全靠它。[10 册 §1]

**M-80 写入工程学+两遍扫描 resume**：100ms 批量 flush/32KB 元数据重写/**20MB→160MB 自适应压实**（rename 原子替换+并发写三重检测）；resume >5MB 两遍字节级扫描（pass1 只抓 uuid 建图，pass2 只 parse 链上行）+断链时间戳兜底。→ 追加日志+周期压实+两遍扫描=大 JSONL 标准工程学。[10 册 §1]

**M-81 checkpoint=纯文件备份（与 git 无关）**：`~/.claude/file-history/<sid>/<hash16>@v<N>` **硬链接去重**快照链（COW 零拷贝，上限 100）；每 user turn 前 preCheckpoint+Edit/Write 前单文件 track；/rewind→dry-run→code/conversation/both/summarize 五选项；**全仓无自动 commit**。→ 版本控制与状态管理解耦：checkpoint 用硬链接不用 git。[10 册 §2，勘误 #8]

**M-82 tool result 三级落盘**：①单条阈值 `min(工具 max,50KB)`→落盘 tool-results/<id>.txt（拒 nlink>1/项目外）+`<persisted-output>`+2KB 预览；②turn 聚合 >200K 字符时**从大到小**挑落盘项；③microcompact 清老——三级共用替换状态，替换记录写 transcript（**重放可重建**）；图片永不替换。→ 超限答案="降级表示+可恢复"而非截断。[10 册 §3]

**M-83 CLAUDE.md 五层+msg0**：Managed→User→Project→Additional→AutoMem，单文件预算 `max(40KB,5%×窗口)`；**上下文进 msg0（isMeta user 消息）而非 system prompt**；gitStatus 走 system 末段；易变节走 attachment 重播不重发全量；注入有版本管理（章节清单 13 项/区块上限 12|16）。→ 动态内容进消息不进 system——保护前缀缓存。[10 册 §4 / 05 册 §3]

**M-84 配置八层+凭据分级**：命令行>会话内命令>项目 local>项目共享>托管策略>用户全局>env>CLAUDE.md；凭据 env 明文<settings<apiKeyHelper 脚本<**fd 传递**（`*_FILE_DESCRIPTOR` 防_ps 泄露）；`--bare` 跳过 hooks/插件/CLAUDE.md。→ 配置是全序层级；凭据通道专门防泄露。[12 册 §1-§3]

## 九、API 客户端与模型路由（附加域：harness 地基）

**M-85 端点·认证·多云适配**：`/v1/messages` 族+7 个 x-claude-* 会话头（agent-id/parent-agent-id 溯源 subagent 链路）；认证三形态（x-api-key/OAuth/OIDC），**OAuth 过期由重试引擎自愈刷新**；**Bedrock 原生流=AWS eventstream 非 SSE、无 countTokens**（兜底 max_tokens:1 读 usage）；Vertex region 解析 14+ 逐模型 env。→ 云差异收在客户端：上层协议统一、底层打补丁。[04 册 §1，勘误 #14]

**M-86 SSE 累积器+服务端换模**：事件归并成 message；**流内 `type:"fallback"` block 携带 to.model，累积器直接改写 message.model**（换模零协商）；stop_reason 全集 8 种（含 pause_turn/compaction/refusal）；首字节看门狗 30s；指纹表识别 **19 种中间盒**。→ 累积器=60 行状态机，fallback block 一行接入换模。[04 册 §2]

**M-87 模型目录 19+1 烘焙+四层 fallback**：fable-5-1（"best" 默认）/opus-5/sonnet-5（最便宜 1M）/haiku（advisor）；**隐藏 mythos-5/5-1=目录外第 20 个 ID**；wire ID 映射 `AC()`：**别名永不上线**、别名解析 per-provider。fallback 四层=①目录级回退②可用性链（fable→opus→sonnet→haiku）③用户链最多 3 个④运行时触发（3 次 529→换模，会话模型不变），叠加服务端 fallback（refusal 也换模重答）。→ 路由=纯函数+两张表；fallback=每层职责单一的纵深。[04 册 §3-§4]

**M-88 成本旋钮+内嵌 gateway**：system 数组+cache_control 分层断点；caching 5m/1h 双 TTL（write 1.25×/2×、read 0.1×；>200k 自动切 1h）；**effort 五档**（low→max）带 per-model cost_index；max_tokens 超限 400 **自愈式下调**重试。chunk 内还打包完整本地多上游 inference gateway+兼容代理规范。→ cache 断点分层是 agent 省钱最大杠杆；内嵌自代理规范=生态兼容软标准。[04 册 §5/§7]

## 十、系统提示词与防注入（附加域：提示词层机制）

**M-89 身份是函数（四变体）+汇报规范**：`DGt`[offset=39942] 按形态取主 CLI/Agent SDK/裸 agent/协调者四身份；全部变体共用 `zpe`「Reporting outcomes」**917 字符**（"Report what actually happened… say you did not check"）。→ 禁止虚构完成状态写进提示词层，值得原样抄进任何 agent。[05 册 §1，勘误 #11]

**M-90 防注入三件套**：①后台通知包 system-reminder 声明「NOT USER INPUT」；②内容里 `</system-reminder>` 转义 `&lt;…&gt;` 防逃逸；③定时任务头声明"预约存储+no live user input"。→ 注入防护第一层在提示词协议。[05 册 §3]

**M-91 审批传递协议**：任何 agent 消息不构成用户同意；批准被卡动作必须 spawn 全新 Agent，prompt **逐字引用批准原话+命令原样+只含执行步骤**。→ 跨 agent 传授权必须逐字引用，不能口头转述。[05 册 §2]

**M-92 文件状态族五连**：编辑后禁重读/未变更拒绝读/"file state is current" 等五个 reminder——M-19 的提示词层出口。→ 机制（工具拦截）与话术（提示词提醒）双管齐下。[05 册 §3]

**M-93 工具描述=生成器+scratchpad**：描述按模式/平台动态拼装（Read→SXn 等）；worker 任务书 `hyr` 组装工具清单+Artifact 规范+MCP 表+**scratchpad 目录（跨 worker 持久，偏好朴素 data/markdown 文件）**。→ 跨 worker 共享区用朴素文件不搞数据库。[05 册 §4-§5]

**M-94 worker 三型身份**：通用（412 字符，"complete the task fully—don't gold-plate"）/文件检索专家（**READ-ONLY 禁写清单细到 heredoc/重定向级**）/网页阅读专家。→ 角色限制要覆盖所有写路径。[05 册 §5]

**M-95 comms 模式哨兵**：存在 role="comms" 服务器时裸文本不达用户，每回合必须以 comms 工具调用结尾，未调触发 `BRIEF_ENFORCE_SENTINEL`。→ 输出通道约束用哨兵强制，不靠模型自觉。[05 册 §2]

## 十一、遥测与实验

**M-96 实验系统=GrowthBook**：本版**无 statsig**（仅遗留目录名）；clientKey 走 api.anthropic.com 自建代理 remoteEval；曝光事件与行为事件同管线；**feature ≥434/遥测事件 ≥1689**。→ feature flag 数量揭示真实实验规模。[13 册 §1，勘误 #9]

**M-97 OTel 三通道**：①1P 事件→batch 接口，**磁盘持久化重试队列**（发不出先落盘）；②Datadog 通道（197 事件白名单、userBucket 匿名分桶）；③beta tracing（完整 prompt 导出，env 受项目级 settings 防投毒）。→ 观察性按生产级建。[13 册 §2]

**M-98 反馈四路+构造期匿名化**：/bug、SendFeedback 工具（模型起草）、六型 survey（按键 0-4）、doctor 诊断包；匿名化=**构造期白名单**（不在白名单的字段根本不进事件）。→ 构造期收口比运行时清洗可靠一个数量级。[13 册 §3]

**M-99 四级关联键**：session_id+user_message_uuid+request_id/queryChainId+depth+tool_use_id。→ 多粒度 credit assignment 的数据结构：**先定键再定事件**。[13 册 §4]

**M-100 事件粒度=离线 RL 轨迹采集层**：十组三元组：工具执行（exit_code）/回合终局（tengu_sdk_result{is_error,num_turns,saw_retry,saw_compact}=episode 信号）/权限分类器（用户否决=reward）/**Edit 采纳（tengu_ext_diff_accepted——官方点名 RLHF 信号，法务明言可训练）**/**file_read_dedup（拦截的无效动作=负 reward 候选）**/压缩策略（precomputed_compact_arm_gated——**arm=多臂实验**）/自愈熔断/平台 bandit（outcome 按 variation_id 分组=off-policy eval）。→ **Claude Code 本体=百万终端 trajectory collector**；reward 不用发明，mini agent 第一天就该埋三元组。[13 册 §4]

## 十二、与公开文档不符的勘误清单（全部一手 [S] 实证）

1. **"Read 2000 行上限"是 prompt 话术**：运行时=256KB/25K token 双约束+自动分页。[03 册 §7]
2. **KillShell/BashOutput 非独立工具**：已降级为 TaskStop/TaskOutput 的 aliases。[03 册 §7]
3. **TodoWrite 与 Task* 家族互斥**：Task 启用时 TodoWrite 隐藏。[03 册 §7]
4. **权限六模式非四模式**：另有 dontAsk（headless）与 auto（分类器审批）。[06 册 §2]
5. **无 landlock**：grep 全产物零命中；Linux 沙箱=bubblewrap。[06 册 §4]
6. **Hooks 33 事件非 12 个**：插件 hook 注册表为权威清单（公开文档只列 shell hooks ~12 个）。[07 册 §1]
7. **propose_skills 非 agent 动态注册**：真身=claude.ai 账号技能提案卡片；动态性来自插件安装/settings JSON/热失效。[09 册 §6 / 11 册 §4]
8. **"git 集成"chunk 实为 dir-sync 引擎**（远程工作区双向同步）；**全仓无自动 commit**，checkpoint 与 git 无关。[10 册 §2]
9. **实验系统=GrowthBook 非 statsig**。[13 册 §1]
10. **工具 80 个非 49 个**：49 是 npm sdk-tools.d.ts 的 SDK 面口径；二进制全量 80 个工具对象。[01 册 §4 / 03 册 §2]
11. **系统提示词身份四条非三条**：第四条=协调者（env 触发，15,627 字符专属提示词）。[05 册 §1]
12. **MCP 传输九种非三种**：另有 ws/两种 IDE 变体/claudeai-proxy/sdk 进程内。[08 册 §1]
13. **`tengu_rl_*` 命名陷阱**：是 rate-limit checkpoint 与 RL 无关；真 RL 信号在 diff_accepted/file_read_dedup 等事件。[13 册 §4]
14. **Bedrock 协议差异**：原生流=AWS eventstream 非 SSE；无 countTokens API（max_tokens:1 兜底）。[04 册 §1]

## 十三、可直接复用的设计决策

1. **file-state 快照**（content+mtime）：一个机制=免重读+stale+去重。[03 册 §5]
2. **工具错误→tool_result 永不异常打断循环**。[03 册 §3]
3. **并发安全是工具属性**，默认 false 显式申请；首个不安全工具双重屏障。[03 册 §1/§6]
4. **三态权限+硬序**+gitignore 语义+realpath 全覆盖。[06 册 §1]
5. **auto 审批四级快路径**：LLM 判定放最后一档。[06 册 §2]
6. **沙箱=权限加速器**（sandboxed→auto-allow）。[06 册 §4]
7. **扩展不能给自己提权**：hook allow<deny 规则、插件 agent 忽略提权字段、confined session 忽略 hook allow 三处落点。[07 册 §5 / 09 册 §2]
8. **intent forwarding**：子代理拿意图种子，fork 才全量——两种工具两种成本。[09 册 §3]
9. **通知即消息**：task-notification 五段 XML 以 user 消息回传。[09 册 §4]
10. **渐进披露三级预算**（listing 4% 封顶+调用全文+附属按需）。[11 册 §2]
11. **超限="降级表示+可恢复"**：三级落盘+persisted-output+可重放替换记录。[10 册 §3]
12. **对话即消息树（parentUuid）+checkpoint 用硬链接不用 git**。[10 册 §1-§2]
13. **compact 三件套**：阈值分级+双熔断+8 段模板（用户消息近逐字）。[02 册 §4]
14. **凭据分级通道**：env<settings<脚本<fd 传递。[12 册 §5]
15. **先定关联键再定事件**：四级键+臂标签进事件=免费 off-policy 评估。[13 册 §5]

## 附：口径与局限

- 所有数字（80 工具/33 事件/19+1 模型/40 record/9 传输）为 **v2.1.261 单版本快照**，随版本演进可能过期。
- 证据全量版深报告在 `/usr-data/data2/aios/rea-claude/reports/`（含协调者提示词 15,627 字符全文）；手搓复刻=`rl-and-agents/mini_claude.py`（551 行全实测）。
