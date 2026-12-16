# claude-code 技能候选（自评 9/10 直列）

> 用户令 2026-11-19：单仓完成即写技能候选节，自评 9/10 的模式直接列完整配方。本仓 7 条直列+6 条观察留档；CAPABILITY.md 是完整五类 25 条底账。

## 9/10 直列

### 1. Stop 钩子会话内 while-true（源自 a5）
- **完整配方**：slash 命令写状态文件（frontmatter 五字段 active/iteration/max_iterations/completion_promise/prompt，setup-ralph-loop.sh:140）→ Stop 钩子读 stdin 找 transcript 最后一条助手消息（jq+grep）→ 未输出 `<promise>合同短语</promise>` 则计数+1（sed+mv 原子写）并 jq 输出 `{"decision":"block","reason":<原始 prompt>}`（stop-hook.sh:171）→ 宿主喂回同会话继续。三道保险：completion promise 显式合同（ralph-loop.md:18 "Do not output false promises to escape the loop"）+ max_iterations 上限 + fail-open 全套防御（transcript 缺失/格式异变/数值损坏一律删状态放行——故障语义是"停下"不是"卡死"）。
- **为什么 9/10**：把无人值守长任务从进程级 SIGSTOP/SIGCONT（用户 429-watchdog/freeze-window 现行方案）升级到协议级的会话内自续；产品化细节全齐（promise 防撒谎、原子计数、状态文件同时是监控面板 `grep '^iteration:'`）；一眼可抄。
- **落点**：harness-engineering skill 新增"agent 自续循环"节，或并入 ai-mentor 的 Agent 工程体系（与 deepseek-agent-design 的 Router-Worker 互引）。

### 2. 读代理写主线白名单隔离（源自 b3）
- **完整配方**：并行代理 frontmatter `tools:` 收窄到只读+任务管理（十工具 Glob/Grep/LS/Read/NotebookRead/WebFetch/TodoWrite/WebSearch/KillShell/BashOutput，**无 Edit/Write**——code-explorer.md:4）；写盘动作只发生在主线获用户批准后（feature-dev.md:89 "DO NOT START WITHOUT USER APPROVAL"）；波次编排=探索 2-3 并行→主线亲读关键文件→设计 2-3 并行各带不同价值观→用户拍板→主线实现→审查 3 并行分工固定。
- **为什么 9/10**：一句话可执行（白名单去掉写工具）、违反即失控（探索阶段顺手改代码）、适用一切多代理 fleet；官方三代理同列表+两次人工闸门的完整样本。
- **落点**：agent-development skill 或 fleet 派发模板硬条款（用户 fleet 的 dispatch prompt 直接加"tools 白名单禁写"条）。

### 3. 生成残留三连甄别（源自 d2）
- **完整配方**：收编 AI 生成文件前三查——①`grep -n '^```' <file>` 计数非偶数=悬空围栏（本仓三文件各恰 1 行：agent-creator.md:174/plugin-validator.md:182/skill-reviewer.md:182）；②尾行扫描"对话腔"（"Excellent work!... Would you like me to..."式告别语=生成会话泄漏，plugin-validator.md:184）；③残留文本里的计数与现状对账（"6 skills" 现 7=历史层互证）。
- **为什么 9/10**：用户流水线每天派发子代理写文件再收编——两秒 grep+一眼尾行的终审成本，防的是污染下游（读者把"对话腔"当指令）；本仓官方仓自己都没做这道终审（反面向证）。
- **落点**：harness-engineering skill 收编终审条款；understand 流水线 DISPATCH-TEMPLATE 派发回执验收节补条目。

### 4. NodeNext 双盲区 grep 一行复现（源自 c1）
- **完整配方**：`grep -rhoE "from '\.[^']*\.js'" <dir> --include="*.ts" | wc -l` 量化 .js 后缀盲区（本仓 882）+ `grep -rhoE "from '\.'" ... | wc -l` 量化目录自引用盲区（本仓 425）；非零即宣告"字面路径解析器在此仓失灵"，改用源码语义补录（AST/子代理）。
- **为什么 9/10**：understand 流水线每个 TS 仓必过关卡（本仓 1307 盲区输入→301 手工补录的量化实证）；与 CAPABILITY-INDEX "TS workspace 包名 scanner 全盲"（openclaw/sst opencode/anomalyco 3 仓升格）同族异型——`.js` 后缀变体使 TS 盲区家族覆盖面再扩一档。
- **落点**：TS 仓静态解析盲区清单 skill 候选（CAPABILITY-INDEX 跨仓条目升格时合并收录）。

### 5. Unicode 不可见字符三属性防护正则（源自 c2）
- **完整配方**：`.replace(/[\p{Cc}\p{Cf}\p{Default_Ignorable_Code_Point}]/gu, '')` 一行删光控制/格式/默认可忽略三类不可见字符（sanitize-line.ts:17）；宽度测量配 FIRST_WIDE_POINT=0x0300 快路径+区间表（ASCII 零查表、CJK/emoji 两格、组合附标零格）。
- **为什么 9/10**：一句话正则、违反即排版攻击（bidi 覆盖重排/零宽填充）、适用一切终端渲染与文本对齐面；Unicode 属性类写法（\p{Cc}\p{Cf}\p{Default_Ignorable_Code_Point}）比枚举码点稳定。
- **落点**：武器库卡（终端/面板类项目直接引用）。

### 6. 两说必有一错真值仲裁·写读消三方对账（源自 d1）
- **完整配方**：同一事实多处声明互斥时，按"写方（谁写这个值）+读方（谁消费这个值）+消费方（谁的行为依赖它）"找三方一致的执行链定真值——本仓 setup:140 写+stop-hook.sh:13 读+cancel-ralph.md:3/:11/:16/:17 消费三方同名=.claude/ralph-loop.local.md 真值，help.md:49/:69 两处错说出局；文档不在对账集内（它不执行）。
- **为什么 9/10**：文档宣称 vs 实现差集审计家族的第 3 仓实证（CAPABILITY-INDEX 已记 ecc+openclaw 2 仓待升格）——"写读消三方"给了该家族可操作的裁决算法，不再停留在"以代码为准"的口号。
- **落点**：随家族升格蒸馏 skill（"宣称-实现差集审计"候选，本条作裁决步骤并入）。

### 7. LLM agent 工作流注入防护四手法（源自 c4）
- **完整配方**：①攻击者可控文本经 env 注入（`${{ github.event.* }}` → env: 块 → shell 内 `$VAR`，log-issue-events.yml:18/:23）；②进 JSON 前过 sed 双引号转义（:34）；③agent 可调 CLI 包一层白名单包装器（gh.sh:23 ALLOWED_FLAGS+:29-36 case 四子命令+强制 GH_REPO）；④写操作设调用上限+PR 哨卡。四层独立失效不全线失守。
- **为什么 9/10**：用户 fleet 的 agent 大量持 bash 跑 gh/curl——白名单包装器+env 隔离是"模型被文本诱导也调不出额外能力"的唯一硬防线；<140 行迷你范本全部可抄。
- **落点**：独立小 skill（agent-shell-safety）或并入 harness-engineering 安全节；与 security-auditor agent 的工作清单互引。

## 8/10 观察（未达直列，留档）

- **极粒度纯函数层×barrel 三件套**（a1）：对 LLM 代码导航极友好（grep 命中即完整语义单元），但仅 766 文件级大仓才值得——agents-md 小 mod 平铺单文件的对照样本说明它是规模实践；待第二个大 TS mod 出现再评估。
- **千行闭包状态机**（a3）：反巨型文件规则的有意例外——判据"状态是否天然跨事件"清晰，但例外最易被滥用（"我的状态也跨事件"），留档作豁免判据样本不作推荐。
- **手写 YAML 子集解析器**（c3）：零依赖场景 9/10、有 PyYAML 可用时 6/10——条件性价值，等真正遇到零依赖钩子场景再升级。
- **五色语义系统**（b4）：轻约定抄走零成本，但增益止于可视化区分；并入 agent 编排配方作附注即可。
- **LEGACY 迁移保守读**（d4）：教科书级三方正确性（新键显式赢/旧键保义/未知值保守），但配置迁移场景低频；并入 d1 家族 skill 时作一节。
- **并行波次编排三派谱系**（b5）：用户 fleet 实践中已大量使用同构物（explorer/reviewer 分派），本仓样本的增量主要是"竞争性方案生成"（2-3 architect 各带价值观）与人工闸门位置——留档互证，不单独成卡。

## 汇报线

七条 9/10 候选的落点已列（harness-engineering×2、agent/fleet 派发模板×2、跨仓家族升格×2、武器库×1）；CAPABILITY.md 是完整五类 25 条底账（a6/b5/c4/d4/e6）。
