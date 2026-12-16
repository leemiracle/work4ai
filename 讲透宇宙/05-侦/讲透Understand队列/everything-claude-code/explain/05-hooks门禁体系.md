# 05 · hooks 门禁体系：31 条注册表与三层执行包装

> 锚点基线 commit `1b3ccb85`。hooks/ 是 ECC 从"配置包"升格为"运行时治理系统"的关键：Claude Code 在工具调用前后、会话起止插入检查点，ECC 每个检查点都挂了脚本。本篇以 hooks.json 的 31 条注册表为纲，拆解 profile 门控、惰性 require 与治理捕获。

## 一、角色定位

hooks 体系四类职责：**质量门禁**（提交质量、格式化、类型检查、console.log 警告）、**行为引导**（tmux/push 提醒、压缩建议）、**遥测捕获**（命令日志、成本追踪、governance 事件）、**生命周期管理**（会话引导、结束标记、连续学习观察）。与其他子系统的分界：skills 是"模型可能遵循的指导"，hooks 是"环境必然执行的强制"——skill-comply 测出的低遵守率步骤，官方建议正是"升格为 hook"（skills/skill-comply/SKILL.md:56-58）。

## 二、内部结构

### 2.1 hooks.json：31 条目的唯一注册总表

结构是 Claude Code settings 兼容格式（hooks.json:2 `$schema` 指向 schemastore）。实测逐条统计：

- **七类事件 31 条目**：PreToolUse 11 / PostToolUse 10 / Stop 6 / PreCompact 1 / SessionStart 1 / PostToolUseFailure 1 / SessionEnd 1。每条目有 matcher（工具名或 `*`）+ hooks 数组 + id（如 `pre:bash:block-no-verify`）。
- **30 本地 + 1 npx**：唯一外部命令 `npx block-no-verify@1.1.2`（PreToolUse/Bash，拦 `--no-verify` 绕过 git 钩子）；其余 30 条指向 `${CLAUDE_PLUGIN_ROOT}/scripts/hooks/`——该目录实测 33 文件（31 被引用 + 辅件）。
- **26 条经 run-with-flags.js 包装**，2 条 observe 走 bash 版，2 条直连，7 条 inline `node -e`（下述）。Bash 是重点看守（Pre 5 + Post 4 条）。

### 2.2 run-with-flags.js：门控与惰性 require

scripts/hooks/run-with-flags.js（182 行）三段逻辑：

1. **stdin 透传契约**：读原始 hook 输入（上限 1MB，run-with-flags.js:16/:18-37，超限记 truncated）。核心原则**失败即透传**——门控未启用（:97-100）、路径被拒（:107-111）、脚本缺失（:113-117）、run() 抛错（:142-145）都把 raw 原样写回 stdout 并 exit 0。
2. **profile 门控**：调 `isHookEnabled`（:14），不启用即透传跳过。
3. **惰性 require 优化**（:119-147）：读脚本源码，若同时含 `module.exports` 与 `run` 字样（正则探测 :127），直接 `require(scriptPath)` 进程内调其 `run(raw, {truncated, maxStdin})`——注释 :120 明言省一次 Node 启动（~50-100ms/hook）。安全注记 :122-124：**legacy hook 在模块作用域执行副作用**，贸然 require 会干扰父进程或双重执行。无 run 导出走 legacy 路径：spawnSync 子进程带 30s 超时（:150-160）。实测 33 个 .js 仅 12 个有 module.exports——多数仍走 legacy spawn。

### 2.3 hook-flags.js：三档 profile 与禁用清单

scripts/lib/hook-flags.js（75 行）双旋钮（注释 :4-8）：`ECC_HOOK_PROFILE=minimal|standard|strict`（默认 standard，:18-21）与 `ECC_DISABLED_HOOKS=逗号分隔 id`（:23-33）。`isHookEnabled`（:53-65）判定：禁用清单优先，再看当前 profile 是否在声明列表。`parseProfiles` 默认值值得注意：**未声明 profiles 的 hook 默认在 standard+strict 启用**（:35）——minimal 档会关掉未声明的 hook。bash 版 run-with-flags-shell.sh 复用同一判定：调 check-hook-enabled.js（:18-21），失败**默认放行**（`|| echo yes`）。

### 2.4 SessionStart 的 bootstrap 壳与 inline 残留

session-start-bootstrap.js 头注释（:9-17）记录真实事故：早期把逻辑以 inline `node -e "..."` 嵌在 hooks.json，JavaScript 的 `!`（如 `!org.isDirectory()`）在部分环境触发 **bash history expansion**，导致 CLI 头部报 "SessionStart:startup hook error"。修复=抽成独立文件。插件根解析（:32-40）：`CLAUDE_PLUGIN_ROOT` 优先，缺省回退六个已知路径——同认新旧 slug（:29-30）。

**实现差集（甄别发现）**：修复只落实在 SessionStart。实测 Stop 6 条 + SessionEnd 1 条（共 7 条）**仍是 inline `node -e`**——每条约 2KB 压缩 JS，内含同样的九路径回退逻辑，且源码里就有 `if(!org.isDirectory())continue;` 的 `!` 字符（hooks.json Stop 条目 command）。未爆雷是因 hook 以非交互 shell 执行（history expansion 默认关），但风险对这 7 条同样成立——**同一个坑修了一处、留了七处**。

### 2.5 代表性 hook 脚本

- **check-console-log.js**（Stop）：扫 git 修改过的 JS/TS 找 console.log，排除 test/spec/config/`scripts/`/`__tests__`/`__mocks__` 六类（:19-26）。
- **pre-bash-commit-quality.js**（PreToolUse/Bash）：`getStagedFiles` 用 `git diff --cached --name-only --diff-filter=ACMR`（:29-34），经 `git show :file` 取 staged 版本（:36-46）。退出码契约：0 放行 / 2 阻断（:15-18）。
- **governance-capture.js**（Pre+Post 双挂）：五类事件（secret_detected/policy_violation/security_finding/approval_requested/hook_input_truncated，:5-13）。检测器群：五类 secret 正则（AKIA/ASIA、generic secret、PEM 头、JWT、ghp_ 系，:24-30）；APPROVAL_COMMANDS 危险命令表（force push/reset --hard/rm -rf/DROP TABLE，:40-46）；敏感路径（.env/credentials/.pem/.key/id_rsa，:48-55）。**默认关闭**：需 `ECC_GOVERNANCE_CAPTURE=1`（:15）。
- **continuous-learning-v2 的 observe.sh**：Pre/Post 双挂——v2 "hooks 观测 100% 可靠"宣称的落点。

### 2.6 门控矩阵

按第三参统计：minimal 档仅 session-end-marker 等极少数全开；standard（默认）开大多数；strict 全开并追加 tmux-reminder 等提醒类。提醒类（低价值高噪声）收 strict，质量类收 standard+strict。

## 三、外部连接

上游是 Claude Code hook 运行时（stdin JSON 含 transcript_path/tool_input，`${CLAUDE_PLUGIN_ROOT}` 指向插件根）。下游：governance-capture 写 SQLite governance_events；cost-tracker/command-log 写观测数据；evaluate-session 读 transcript（第 2 篇勘误：零提取）。hooks.json 被 scripts/ci/validate-hooks.js 校验，也在 hooks-runtime 模块分发范围。

## 四、数据流

```
Claude Code 工具调用/会话事件
  → hooks.json 匹配（事件 × matcher）
  → 三种执行形态：
     ① node run-with-flags.js <id> <script> <profiles>（26 条）
        → isHookEnabled？否→stdin 透传 exit 0
        → 是→源码探测 run 导出：有→进程内 require().run(raw)
              无→spawnSync 子进程（30s 超时+截断环境变量）
     ② bash run-with-flags-shell.sh（2 条 observe）→ check-hook-enabled.js
     ③ inline node -e 自解析插件根（7 条）+ npx 1 条 + 直连 2 条
  → exit 0 放行/透传；exit 2 阻断；副作用落 governance_events/观测 JSONL
```

## 五、设计决策

1. **失败即透传**：所有包装层异常路径都放行原始 stdin 并 exit 0（run-with-flags.js:97-117/:142-145）。门禁挂了不能搞挂用户会话——可用性 > 严格性。
2. **profile 声明式分级**：每条 hook 自带 profiles 参数，档位决定开关面；ECC_DISABLED_HOOKS 提供精确到 id 的逃生舱。缺省 standard+strict（hook-flags.js:35）。
3. **惰性 require 的保守探测**：正则嗅探 `module.exports`+`run` 而非无脑 require（run-with-flags.js:127），明示 legacy 副作用风险（:122-124）。
4. **npx 依赖钉版本**：唯一外部依赖 block-no-verify@1.1.2 钉死（hooks.json:10）；其余 30 条本地化把网络依赖降为零。
5. **同一坑修一半**：bootstrap 事故的文件化修复只覆盖 SessionStart，7 条 inline 残留（含同样的 `!` 字符）是待还的债。

## 六、新人提示

- 看全量 31 条 id：`python3 -c "import json; [print(e['id']) for v in json.load(open('hooks/hooks.json'))['hooks'].values() for e in v]"`，命名规约 `事件:对象:动作`。
- 调试单条：`echo '{}' | node scripts/hooks/run-with-flags.js <id> <script> <profiles>`；用 `ECC_HOOK_PROFILE`/`ECC_DISABLED_HOOKS` 控门控。
- 写新 hook 请导出 `run(rawInput, {truncated, maxStdin})`——自动享受进程内 require 优化（run-with-flags.js:119-141），别在模块作用域放副作用。
- 临时静音用 `ECC_DISABLED_HOOKS=...` 比改 hooks.json 安全；改表需过 validate-hooks.js。
- 治理捕获默认关：`ECC_GOVERNANCE_CAPTURE=1` 才写库，审计前先确认开关。
