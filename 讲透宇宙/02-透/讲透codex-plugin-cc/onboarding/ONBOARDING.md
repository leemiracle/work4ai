# codex-plugin-cc ONBOARDING（新人导览）

## 1. 这个仓库是什么

openai/codex-plugin-cc 是 **OpenAI 官方出品的 Claude Code 插件**：让 Claude Code 用户在既有工作流里直接使用 Codex——`/codex:review` 代码评审、`/codex:rescue` 委派任务、`/codex:transfer` 把 Claude 会话迁去 Codex 续跑。它不是 Codex 本体，而是一座**单向桥**：Claude Code 是宿主，Codex app-server 是被包裹的后端（README「Codex Integration」节明示）。整仓 58 个分析文件、约 9300 行纯 ESM Node 脚本（`package.json` 钉 `node>=18.18.0`）。定位一句话：**用 Claude Code 插件机制（commands/agents/hooks/skills）把 Codex 作为可委派的第二引擎接进来**。

## 2. 插件如何挂进 Claude Code（清单层）

三个 JSON 决定插件"能力面"：`marketplace.json` 声明市场（source 指向 `./plugins/codex`）；`plugin.json` 声明本体（v1.0.6）；`hooks.json` 绑三个生命周期事件——SessionStart/SessionEnd 走 `session-lifecycle-hook.mjs`（timeout 5s），**Stop 走 `stop-review-gate-hook.mjs`（timeout 900s，评审门耗时预算）**。资源四类：8 个 `commands/*.md`、1 个 `agents/codex-rescue.md`、3 个 `skills/`、2 个 `prompts/*.md`。

权限设计值得注意：六条命令 `disable-model-invocation: true`（review/adversarial-review/transfer/status/result/cancel，只许用户显式触发），**例外是 rescue 和 setup**；而 `codex-rescue.md` 反向鼓励主动——description 写 "Proactively use when Claude Code is stuck"，model 钉 sonnet、tools 只给 Bash、skills 挂 codex-cli-runtime 与 gpt-5-4-prompting，自称 "thin forwarding wrapper"。**产品刻意只开 rescue 一个模型自主委托口子**。

## 3. 运行时主线（一次 review 的完整旅程）

命令文档教 Claude 怎么拼 Bash 调用，真正的执行体是 `plugins/codex/scripts/codex-companion.mjs`（1073 行）：`main()`（L1024）按子命令分发 setup/review/adversarial-review/task/transfer/task-worker/status/result/task-resume-candidate/cancel 十路。review 与 adversarial-review **共用 `handleReviewCommand`（L712），差异只在 `validateRequest` 钩子（L729）**——原生 review 拒绝 focus text 与 staged scope，adversarial 放行。带 `--background` 的任务经 `enqueueBackgroundTask`（L684）spawn detached task-worker 子进程（L673）立刻返回 job id——`/codex:status` `/codex:result` `/codex:cancel` 管理的就是它。

review 目标由 `lib/git.mjs` 决定：无 `--base` 时默认评审工作区未提交变更；带 `--base` 走 `buildBranchComparison`（L69）用 `merge-base HEAD <base>` 求共同祖先（L70）；自动探测默认分支失败时报错并提示显式传参（L115）。**所有 git 调用强制 `shell:false`（L13/L17），仓库派生参数绝不过 shell——防注入是本仓的示范级实现**。

## 4. 连接层：Broker 与 app-server 客户端

多个 Claude 会话同时要用 Codex 时不能各起一个 app-server——`app-server-broker.mjs` 是单 owner 守护进程：`net.createServer` 接多个客户端 socket，内部维护 `activeRequestSocket`/`activeStreamSocket` 双槽位（L69-70）；忙时新请求排队，**唯一跨 socket 插队白名单是 `turn/interrupt`（L37、L171）**，`turn/completed` 清空槽位（L90）。会话目录由 `broker-lifecycle.mjs` 用 `mkdtempSync(os.tmpdir(), "cxc-")`（L15-16）创建，pid 文件 `broker.pid`（L134）配合启停判定。

`lib/app-server.mjs` 是 JSON-RPC 客户端封装：默认 capabilities 的 `optOutNotificationMethods` 关掉四类流式 delta 通知（L36-41：agentMessage/delta 与 reasoning 三类）——降噪是刻意的。Windows 特殊处理：spawn 需 `shell:true`，直接杀 pid 只会杀到 cmd.exe（L248-249 注释明示），必须 `terminateProcessTree`（L253）杀整棵进程树；`lib/process.mjs` 的同名函数返回 `attempted/delivered/method` 结构化结果而非抛错，ESRCH 视为已退出。`app-server-protocol.d.ts` 是 prebuild 生成物（`.generated/` 不入库），仅服务 checkJs。

## 5. 最深一层：turn 完成推断

`lib/codex.mjs`（1219 行）管理与 Codex 的一轮对话。核心难点是**何时断定这轮真的完了**：`final_answer` 不是终点——若 `pendingCollaborations` 或 `activeSubagentTurns` 两个 Set（L325-326）非空，说明还有子代理/协作线程在跑，继续等（L378、L386）；随后挂 **250ms 定时器兜底，超时则 `completeTurn(state, null, { inferred: true })`**（L382-390）推断式完成。`completeTurn`（L346）是唯一出口。事件面：`item/agentMessage` 的 `completed + final_answer` 相位触发 finalizing 转换（L430、L440）；subagent turn start/end 维护 activeSubagentTurns 增删（L509、L543）。健壮性降级：thread/name/set 在老版本 CLI 返回 unknown variant 错误时**静默降级而非崩掉**。

## 6. 状态、后台任务与会话迁移

状态根目录由 `lib/state.mjs` 的 `resolveStateDir`（L29）决定：优先 `$CLAUDE_PLUGIN_DATA/state`，无则回退 `tmpdir()/codex-companion`（L11）；目录名 = 工作区 slug + 路径哈希——**哈希用 `realpathSync.native` 规范化后的真实路径（L33、L40），专治 macOS `/tmp` 符号链接双目录**。jobs 每目录上限 50。任务归属靠 `tracked-jobs.mjs` 的 `SESSION_ID_ENV`（L6）绑定发起会话，`normalizeProgressEvent`（L12）兼容字符串/对象两形态。进度展示在 `job-control.mjs`：`progressPreview` 从日志尾部倒序找带 `[ 时间戳 ]` 的行（L123），`looksLikeVerificationCommand` 正则识别 verifying 相位（L139-145），与 codex.mjs 重复实现。

会话迁移（`/codex:transfer`）由 `claude-session-transfer.mjs` 实现：`CLAUDE_PROJECTS_DIR` 钉死 `~/.claude/projects`（L8），源文件必须在它下面（L41 强校验报错），经 Codex 外部 agent 会话导入器转成可续线程。

## 7. 生命周期 hooks 与安全边界

SessionStart：`session-lifecycle-hook.mjs` 把 `CLAUDE_PLUGIN_DATA` 与会话 id 写进 `CLAUDE_ENV_FILE`（L39，`shellEscape` L31 单引号转义）——后续 companion 子进程靠它对齐状态目录与任务归属。SessionEnd：`cleanupSessionJobs`（L104）**只杀属于当前会话且 queued/running 的任务**（L60），不误伤其他会话。

Stop 评审门（可选，`/codex:setup --enable-review-gate` 开启）：Claude 每轮结束时 `stop-review-gate-hook.mjs` 跑一次定向 Codex review，发现问题则 `decision:"block"`（L169）挡停让 Claude 先修。两个细节值得学：**block 决策 JSON 写 stdout、提示写 stderr（L30、L37），机器可解析、人可读两通道分离**；Codex 缺失时降级为提示而非阻断。`render.mjs` 的 `validateReviewResultShape`（L24）对照 `schemas/review-output.schema.json`（verdict 枚举 approve/needs-attention、required 四字段）手写校验，不引 JSON Schema 库；表格渲染做管道符与换行转义。

## 8. 测试策略与上手路径

测试主战场**不依赖真 Codex 二进制**：`tests/fake-codex-fixture.mjs` 的 `installFakeCodex`（L7）用模板字符串内嵌整份假 CLI 源码写成可执行文件，行为模式可选，状态持久化在 `fake-codex-state.json`（L8）。`runtime.test.mjs`（2259 行）多数用例直接 spawn `node codex-companion.mjs` 子进程验证 CLI 边界，`helpers.mjs` 的 waitFor 轮询支撑异步断言。特色：`commands.test.mjs` 测**命令 markdown 措辞本身**（文档改坏 CI 会红）；CI action 全部 SHA 钉版防供应链漂移。
新人路径：README 装插件跑通 `/codex:review` → `plugin.json`+`hooks.json`（能力面）→ `codex-companion.mjs` main() 分发 → `git.mjs`（目标选取）→ broker → `codex.mjs` 完成推断状态机 → hooks。**本图 213 节点/373 边/16 层/16 步 tour**，从 L01 清单层沿 tour 走到 L16 测试层即走完一遍架构。最易误读三点：①插件调用的 Codex 是全局 `codex` 二进制背后的 app-server，仓内没有 Codex 实现；②`app-server-protocol.d.ts` 的 import 指向不存在的 `.generated/` 属预期；③rescue 与 setup 是唯二不设 disable-model-invocation 的命令（批笔记"仅 rescue 例外"漏了 setup）。
