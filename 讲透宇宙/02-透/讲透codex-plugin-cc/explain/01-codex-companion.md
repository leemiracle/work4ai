# 01 · codex-companion.mjs：八条命令的统一指挥台

## 角色定位

`plugins/codex/scripts/codex-companion.mjs`（1073 行）是整个插件的执行中枢。八条 `/codex:*` 斜杠命令的 markdown 只是教 Claude 怎么拼 Bash 调用的"说明书"，真正干活的是这一个 Node 脚本——它把 setup、review、rescue（task）、transfer、status、result、cancel 及内部的 task-worker 全部收进单一入口。全仓 19 个 lib 模块里它唯一 import 几乎全部，动它的影响面最大。

## 内部结构

入口是文件尾部的 `main()`（L1024-1070）：`process.argv.slice(2)` 取子命令，switch 分发 setup/review/adversarial-review/task/transfer/task-worker/status/result/task-resume-candidate/cancel 十路，未知子命令直接 throw（L1064-1065）。参数解析委托 `lib/args.mjs` 的 `parseCommandInput`——`handleReviewCommand`（L712-750）用它声明 valueOptions（base/scope/model/cwd）与 booleanOptions（json/background/wait），剩余 positionals 拼成 focusText（L721-722）。

review 与 adversarial-review 是一对刻意分叉的复用：两者都走 `handleReviewCommand`（L712），配置对象差异只在 `validateRequest` 钩子（L729 调用）——`handleReview`（L752-756）传入 `validateNativeReviewRequest`，拒绝 focus text 与 staged scope；adversarial-review 不传，放行自由转向文本。review 目标解析委托 `lib/git.mjs` 的 `resolveReviewTarget`，job 元数据由 `buildReviewJobMetadata` 生成（L731），`createCompanionJob` 建任务记录（L732-738），最终 `runForegroundCommand` 执行（L741-750）。

## 外部连接

向上：被 `commands/*.md` 与 `agents/codex-rescue.md` 以 Bash 调用方式驱动（`allowed-tools: Bash(node:*)`）。向下：spawn 两类子进程——后台任务在 `enqueueBackgroundTask`（L684）里 `spawn(process.execPath, [scriptPath, "task-worker", ...])`（L673）拉起 detached 的自身副本消费任务；与 Codex 的连接则经 broker 或直接走 `lib/app-server.mjs`。状态读写经 `lib/state.mjs`/`lib/tracked-jobs.mjs`。

## 数据流

一次 `/codex:review --background` 的路径：parseCommandInput 解析 flags → resolveReviewTarget 决定看 working-tree 还是 branch diff → createCompanionJob 落 job 记录（带 SESSION_ID_ENV 会话归属）→ enqueueBackgroundTask spawn task-worker 并立即返回 job id → task-worker 子进程里 executeReviewRun 走完整 review，进度写日志文件 → `/codex:status` 读 enrichJob 渲染，`/codex:result` 取终态，`/codex:cancel` 终止。job-id 是贯穿三件套的句柄（task-worker 强制要求 `--job-id`，缺则报错 L844）。

## 设计决策

**单可执行入口**而非每命令一脚本：CLI 边界集中，runtime.test.mjs 可以统一 spawn `node codex-companion.mjs <sub>` 做黑盒测试（tests/runtime.test.mjs 主导此模式）。**validateRequest 钩子**用配置注入替代 if/else 分叉，两命令共享 95% 逻辑只留校验差异点。**后台任务=spawn 自身**而非线程/队列服务：detached 子进程天然与 Claude 会话解耦，SessionEnd 清理时仍可存活（只要不属当前会话）。错误出口统一在 main().catch（L1070-1074）写 stderr 并置 exitCode=1。

## 新人提示

读此文件先看尾部 main() 再按子命令跳转；改动子命令时记得同步 commands/*.md 的措辞——commands.test.mjs 盯着文档措辞，改坏即红。task-worker/task-resume-candidate 是内部子命令，README 不宣传，但 rescue 的 --resume 链路依赖它们。
