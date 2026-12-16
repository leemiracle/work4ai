# 05 · 生命周期 hooks 与会话迁移：插件如何嵌进 Claude Code

## 角色定位

三个入口让插件"活"在 Claude Code 的生命周期里：`session-lifecycle-hook.mjs`（133 行，SessionStart/SessionEnd）、`stop-review-gate-hook.mjs`（184 行，Stop 评审门）、`lib/claude-session-transfer.mjs`（44 行，/codex:transfer 的转换核心）。它们由 `hooks.json` 绑定——SessionStart/SessionEnd timeout 5s，**Stop timeout 900s**（评审门一次 Codex review 的耗时预算），命令均为 `node "${CLAUDE_PLUGIN_ROOT}/scripts/...mjs"`。

## 内部结构

session-lifecycle-hook 三件事：① SessionStart 把会话 id 与 `CLAUDE_PLUGIN_DATA` 写进 `CLAUDE_ENV_FILE`——`appendEnvVar`（L39 `appendFileSync`）以 `export NAME=value` 行追加，值经 `shellEscape`（L31）单引号转义防注入；此后 companion 每个子进程都继承同一状态目录与会话身份。② SessionEnd 走 `cleanupSessionJobs`（L104），**只杀属于当前会话（session_id 匹配或环境变量兜底）且状态 queued/running 的任务**（L60 stillRunning 判定）——别的 Claude 会话的后台 review 不受牵连。③ 会话目录登记。

stop-review-gate-hook（可选功能，`/codex:setup --enable-review-gate` 开启）：Stop 事件拿 Claude 本轮回复，组装定向 review 请求跑 Codex；结果有问题则输出 `decision:"block"`（L169）挡停本轮，逼 Claude 先修复。输出协议双通道：**决策 JSON 写 stdout（L30，机器读），人类提示写 stderr（L37）**；执行细节错误优先取 stderr 再 stdout（L121）。Codex 缺失/未登录时**降级为提示而非阻断**——可选功能不制造硬故障。

claude-session-transfer 极简：`CLAUDE_PROJECTS_DIR` 钉死 `~/.claude/projects`（L8），`resolveClaudeSessionPath`（L20）定位会话 jsonl，非该目录下的源直接拒绝（L41 报错 "Codex can import Claude sessions only from ..."），产出交给 Codex 外部 agent 会话导入器。

## 外部连接

hooks.json 是唯一注册面；session-lifecycle-hook 导出的 `SESSION_ID_ENV="CODEX_COMPANION_SESSION_ID"`（L20）与 tracked-jobs.mjs L6 共享同一常量（各自定义，改一个必须同步另一个）。stop-gate 消费 prompts/stop-review-gate.md 模板与 lib/git.mjs 的目标解析；state.mjs 的 config.stopReviewGate（state.mjs L18）是它的开关位。

## 数据流

SessionStart：hook 收 stdin JSON（session_id）→ export 两行进 CLAUDE_ENV_FILE → Claude 会话内后续所有 Bash 调用继承环境。Stop：hook 收本轮回复 → 查 state 开关 → 跑 Codex review → stdout 吐 {"decision":"block","reason":...} 或放行。SessionEnd：读 jobs 清单 → 按会话过滤 queued/running → 逐个取消+清理。transfer：定位 jsonl → 校验目录 → 交 Codex 导入器 → 打印 `codex resume <session-id>`。

## 设计决策

**环境变量而非数据库做会话关联**：CLAUDE_ENV_FILE 是 Claude Code 的原生机制，零额外状态，子进程自然继承。**清理的会话过滤是安全边界**：多会话共享 broker 时代，误杀别的会话任务是最恶性的 bug，L60 的双重条件（状态+归属）宁紧勿松。**评审门默认关**：README 警告它会"drain usage limits quickly"——长循环烧额度，产品选择 opt-in 且文档示警。**降级优于阻断**：评审门的一切非核心失败（Codex 缺失等）都不挡用户。

## 新人提示

调 hook 用 `--enable-review-gate` 后先看 stderr——人类可读信息全在那，stdout 只给机器。session id 断链（status 查不到任务归属）九成是 CLAUDE_ENV_FILE 没写上：查 SessionStart 是否超时（5s 很紧）。transfer 只认 `~/.claude/projects`，自定义 transcript 路径会被 L41 拒绝，这是 Codex 导入器的硬约束不是本仓随意限制。
