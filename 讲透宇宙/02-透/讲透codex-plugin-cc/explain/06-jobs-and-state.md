# 06 · 后台任务与状态体系：tracked-jobs + job-control + state

## 角色定位

`--background` 的全部魔法由三个模块承担：`lib/tracked-jobs.mjs`（204 行，任务记录与进度事件）、`lib/job-control.mjs`（308 行，任务查询/取消/展示增强）、`lib/state.mjs`（191 行，状态目录与持久化）。它们合起来回答 `/codex:status` `/codex:result` `/codex:cancel` 三个问题：跑了吗、产出什么、能停吗。

## 内部结构

tracked-jobs 三件套：`createJobRecord`（L59-68）在 job 基础字段上盖 `createdAt` 时间戳与 `sessionId`（读 `SESSION_ID_ENV`，L6 定义常量 `CODEX_COMPANION_SESSION_ID`，L62 取值）——会话归属是 SessionEnd 定向清理的依据；`createJobLogFile`（L50-57）建空日志文件并写 "Starting <title>." 首行；`createJobProgressUpdater`（L70 起）闭包去重——phase/threadId/turnId 三者变化才写 patch（L77-100），进度风暴不落盘。

job-control 的展示核心 `enrichJob`（L161-181）：拼 kindLabel、`progressPreview`（仅 queued/running/failed 三态才读日志，L166-168）、elapsed/duration 双时长（运行中 vs 已终结口径不同 L169-173）。**相位回填** `inferLegacyJobPhase`（L109-158）：从 progressPreview 尾部倒序找行（L123），`turn completed` 前缀→finalizing（L150-152）、`codex error:`/`failed:`→failed（L153-155）、`looksLikeVerificationCommand` 正则→verifying（L139-145）、兜底按 jobClass 给 reviewing/running（L157）。

state 的 `resolveStateDir`（L29-44）：`resolveWorkspaceRoot` 定工作区根 → **`realpathSync.native` 规范化（L33）** → basename 做 slug + sha256 哈希取 16 位（L40）→ 落在 `$CLAUDE_PLUGIN_DATA/state/<slug>-<hash>`（L41-43），无插件变量则回退 `tmpdir()/codex-companion`（L11）。`loadState`（L57-73）容错解析，坏 JSON 回默认态。`pruneJobs`（L76-80）按 updatedAt 倒序裁到 MAX_JOBS=50（L14）。

## 外部连接

上游：codex-companion 的 status/result/cancel 子命令、session-lifecycle-hook 的清理、stop-gate 的开关读取（state.mjs L18 config.stopReviewGate）全走这三个模块。job 文件三件：`resolveStateFile`（state.json，L46）、`resolveJobsDir`（jobs/，L51）、每 job 一份 logFile。会话常量与 session-lifecycle-hook.mjs L20 重复定义——两处必须同步改。

## 数据流

任务创建 → createJobRecord（盖时间戳+会话 id）→ createJobLogFile 建日志 → 执行中 progress updater 去重写 phase/threadId/turnId patch + 日志追加带 `[ 时间戳 ]` 行 → 查询时 enrichJob 读 job 文件+日志尾部拼 progressPreview，缺 phase 则 inferLegacyJobPhase 从文本回填 → cancel 走 job-control 的取消路径 → SessionEnd 按 sessionId 过滤清理。全程磁盘为准，无内存守护态——进程死了状态仍在。

## 设计决策

**磁盘为唯一事实源**：后台任务跨进程（detached worker 写、companion 读、hook 清理），任何内存态都是坑；代价是每次查询重读文件，换来崩溃可恢复。**progress updater 闭包去重**：Codex 事件流里 phase 不变的重复通知占大头，只写变化项让日志可读、IO 可控。**realpathSync.native 治符号链接**：macOS `/tmp` 是 `/private/tmp` 的链接，不做规范化同仓会算出两个状态目录——16 位哈希已够避免碰撞。**inferLegacyJobPhase 的文本启发**：旧 job 没有 phase 字段，从人类可读日志反推——诚实标注 "Legacy"，但注意 verifying 识别与 codex.mjs 的同名逻辑是两套实现，改动需两处评估。

## 新人提示

排查任务问题先 `resolveStateDir` 找到目录（或直接 `ls $CLAUDE_PLUGIN_DATA/state/`），jobs/ 下每任务一 json 一 log。status 不显示进度先看 logFile 是否在长进（progressPreview 只对三活跃态读取）。新增 job 字段记得 enrichJob 与 state.mjs 的 loadState 合并逻辑都要兼容旧记录（展开合并模式已是惯例）。MAX_JOBS=50 是软上限，prune 按 updatedAt 裁——别拿 jobs 目录当长期存储。
