# 12 · claw.js 与工具散件：零依赖 REPL、抽卡薄壳与两个漂移标本

> 锚点基线 commit `1b3ccb85`。本篇收拢三组游离于主流水线之外的散件：scripts/claw.js 468 行（NanoClaw v2 REPL）、skills/openclaw-persona-forge 的 gacha.sh/gacha.py（龙虾灵魂抽卡机）、skills/strategic-compact 的 suggest-compact.sh（54 行）。后两者各带一个"文档与实现错位"的活标本。

## 一、角色定位

claw.js 自我定位写在头注："NanoClaw v2 — Barebones Agent REPL for Everything Claude Code / Zero external dependencies. Session-aware REPL around `claude -p`"（claw.js:3-6）——最小化会话式 agent 壳：不用 SDK、不驻进程，每轮把系统上下文+历史+新消息拼成大 prompt 丢给 `claude -p`。gacha 二件是 openclaw-persona-forge 的随机引擎：SKILL.md:54 声明核心输出是"文本方案（SOUL.md + IDENTITY.md + 头像提示词）"——**SOUL/IDENTITY 是 OpenClaw 平台的目标产物**，ECC 只锻造内容不管运行时（SKILL.md:290 "OpenClaw Agent：通过 SOUL.md 注入"）。suggest-compact.sh 是 strategic-compact 的手动压缩建议器，哲学在头注：自动压缩在任意点打断任务，策略性压缩要落在阶段边界（suggest-compact.sh:5-8）。

## 二、内部结构

### 2.1 claw.js：21 个导出符号的单文件 REPL

468 行全文件，`module.exports` 列 **21 个符号**（claw.js:442-463）。常量：会话名正则 `SESSION_NAME_RE`（:16）、默认模型 `CLAW_MODEL || 'sonnet'`（:17）、压缩保留 `DEFAULT_COMPACT_KEEP_TURNS = 20`（:18）。核心函数群（约 14 个显著件）：

- **会话存储**：`getClawDir()` 返回 `~/.claude/claw`（:24-26），会话即该目录下的 .md 文件；`appendTurn`（:48-54）以 `### [ts] role\ncontent\n---` 追加，`parseTurns`（:112-120）用同构正则回读——**Markdown 即数据库**，双档格式即序列化协议。
- **技能注入**：`loadECCContext`（:61-76）按 `CLAW_SKILLS` 环境变量（逗号分隔）从 `process.cwd()/skills/<name>/SKILL.md` 读取并拼接，缺失技能静默跳过（:71-73 注释 "Skip missing skills silently"）；`skillExists`（:229-232）同路径探测。
- **模型调用**：`askClaude`（:86-109）`spawnSync('claude', ['-p', fullPrompt])`，timeout 300000ms，**`env: { ...process.env, CLAUDECODE: '' }`**（:100）——清掉嵌套标记防 Claude Code 内跑 claw 时孙进程误判；错误返回 `[Error: ...]` 字符串而非抛异常（:103-108）。`buildPrompt`（:78-84）三段式拼 SYSTEM CONTEXT/CONVERSATION HISTORY/USER MESSAGE。
- **会话工程**：`estimateTokenCount` 纯 chars/4（:122-124）；`getSessionMetrics`（:126-141）分角色计 turn；`searchSessions`（:143-164）全库 grep 取命中前后 40 字符 snippet；`compactSession`（:166-178）保尾 20 turns 写回；`exportSession`（:180-214）md/json/txt 三格式；`branchSession`（:216-227）复制当前会话开分支。
- **REPL 主循环**：`main`（:278-441）readline 驱动，13 个斜杠命令（/help /clear /history /sessions /model /load /branch /search /compact /export /metrics exit，handleHelp :262-276）。

### 2.2 gacha 薄壳与真引擎

gacha.sh 全 5 行：定位脚本目录后 `exec python3 "${SCRIPT_DIR}/gacha.py" "$@"`（gacha.sh:5）——**纯薄壳**，让技能文档只写稳定入口名；头注自述 "实际逻辑在 gacha.py 中（Python secrets 模块保证真随机）"（:3）。gacha.py 224 行：五维素材池 FORMER_LIVES 40（10 类虾生 ×4，:16-67）、REASONS 20、VIBES 20、SPEECH_STYLES 20、PROPS 25；`pick()` 用 `secrets.randbelow`（:176-178）；抽卡数 clamp 1-5（:184-186）；组合总数=五维乘积 **8,000,000 整**（:188）——SKILL.md:42 宣称"800 万种组合"**精确无误**（盘上重算验证）。输出五要素+一句话概括（:201-209），尾部提示推导链"身份张力 → 底线规则 → 名字 → 头像"（:217-219）。references/ 六件（avatar-style/boundary-rules/error-handling/identity-tension/naming-system/output-template）支撑三模式路由（SKILL.md:89）。

### 2.3 suggest-compact.sh：零函数与 .js 命名漂移

54 行全文件**没有一个函数定义**——纯线性 bash：`SESSION_ID="${CLAUDE_SESSION_ID:-${PPID:-default}}"`（:32，头注 :31 明确解释不用 `$$` 的原因：每次调用都变）；计数器 `/tmp/claude-tool-count-<SESSION_ID>` 自增（:36-44）；`THRESHOLD=${COMPACT_THRESHOLD:-50}`（:34），恰达阈值 echo 一条建议（:47-49），此后每 25 次再提醒（:52-53）。**漂移标本**：SKILL.md 三处写的是 `suggest-compact.js` 且命令带 `node` 前缀（skills/strategic-compact/SKILL.md:33 "The `suggest-compact.js` script runs on PreToolUse"、:49/:53 `"command": "node ~/.claude/skills/strategic-compact/suggest-compact.js"`），但盘上只有 .sh——照文档配 hook 会直接 file not found。这是 .sh 重写 .js 后文档未跟的化石（与 10 篇镜像漂移同性质：**改名/换实现后文档失同步**）。另注：canonical 的 SKILL.md:99-126 "Token Optimization Patterns" 节与脚本本体在镜像侧双双缺席（10 篇 2.1），此技能是全仓漂移最重的单件。

## 三、外部连接

claw.js 依赖唯一外部件 `claude` CLI（:88）；技能注入假设 cwd 是 ECC 仓根（`process.cwd()/skills/...`，:66）——离开仓跑 /load 即失效。`~/.claude/claw` 与 ck 的 `~/.claude/ck`（08 篇）同层互不相认，又一套独立会话存储。gacha 被 openclaw-persona-forge SKILL.md:41-43 引用为"内置工具"；产物 SOUL.md/IDENTITY.md 消费端在 OpenClaw 平台（仓外）。suggest-compact 设计挂 PreToolUse matcher `Edit|Write`（:14-16），与 05 篇 hooks 门禁同事件位但从未进 hooks/hooks.json——技能自带可选件。

## 四、数据流

```
claw REPL：readline → /命令？→ 本地处理（13 个）
           └─普通消息→ appendTurn(User) → askClaude(系统技能上下文+全量历史+消息)
                       → 打印响应 → appendTurn(Assistant)
  会话资产：~/.claude/claw/<name>.md（追加式）→ compact 保尾 20 → export 三格式 / branch 复制
gacha：gacha.sh --exec--> gacha.py（五维池 secrets 抽取）→ 五要素组合
       → SKILL.md 引导模型推导 → SOUL.md + IDENTITY.md + 头像提示词（OpenClaw 落地）
suggest-compact：PreToolUse(Edit|Write) → 计数器++ → 阈值/25 取模 → stderr 建议人工 /compact
```

## 五、设计决策

1. **Markdown 即数据库**：claw 会话文件人类可直接读改、git 可 diff、无 schema 迁移——代价是每次轮询全量重读全量重拼（无增量上下文管理），500 轮后 prompt 线性膨胀，只能靠 /compact 砍。这是"零依赖"的诚实代价。
2. **CLAUDECODE='' 的嵌套防御**（:100）与 09 篇 observer 的 ECC_SKIP_OBSERVE=1 同一问题域——在 Claude Code 里再起 claude 时必须显式摘掉宿主标记，两家实现各自发明了同款开关。
3. **薄壳分层**：gacha.sh 5 行 exec 转发让技能文档只出现稳定入口名，Python 引擎可自由重构；对比 suggest-compact 的 .js→.sh 改名没人同步文档——**入口稳定是薄壳的价值，改名不改文档是薄壳的坑**，一对正反面。
4. **随机性用 secrets 不用 random**：抽卡的卖点是"真随机"（:3 注释），`secrets.randbelow` 走 os.urandom 是密码学级——对娱乐功能是过度设计，但它同时杜绝了"模型脑补抽卡结果"的嫌疑：脚本产出组合，模型只做推导。
5. **宣称差集**：①strategic-compact SKILL.md 的 .js 引用三处失同步（2.3 节）；②gacha "800 万组合"精确成立（重算验证）——同仓两个散件一个是最松的文档一个是最准的文档，对照鲜明；③claw.js 头注自称 "v2"（:3）但仓内无 v1 遗迹、CHANGELOG 无记载，版本叙事只存在于文件名空间。

## 六、新人提示

- 试 claw：`node scripts/claw.js` 进 REPL，先 `/load <技能名>`（须在仓根跑）再 `/metrics`，接近 100k 估算就 `/compact`。
- claw 会话在 `~/.claude/claw/*.md`，排查直接 cat；分支实验用 `/branch`，别手工复制文件（时间戳会乱）。
- 抽卡跑 `bash skills/openclaw-persona-forge/gacha.sh 3`；组合只是起点，后续按 SKILL.md Step 3-5 走 references/ 六件。
- 配 strategic-compact hook 时把文档里的 `.js` 改成 `.sh` 并去掉 `node` 前缀，否则 hook 永不触发（2.3 节标本）。
- 三件都是"单文件可搬"资产：claw.js 拷走即可用（只依赖 claude CLI），gacha.py/suggest-compact.sh 零依赖——二次利用注意 claw 的 cwd 假设。
