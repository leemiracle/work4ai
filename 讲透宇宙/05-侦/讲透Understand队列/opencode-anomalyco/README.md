# 讲透 opencode-anomalyco（队列 driver #6 · 2026-11-21）

> anomalyco/opencode @1ec6bdc8（2026-08-07）· 223089★ · sst/opencode 产品化 fork（十周分化窗，V2 代际）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 两轮：2629→1286 文件（裁 app/console/desktop/tui/session-ui/cli 等 14 外围包+specs/sdks/.github） | `.understandignore` |
| prepare | ✅ 70 批/1286 文件（核心 13 包 ~1150 不可再裁） | batches.json |
| 批分析 | ✅ 23 组 worker 零事故 | 70 批产物 |
| merge | ✅ 3688n/8395e **零 drop** | assembled-graph.json |
| layers/tour | ✅ 16 层/16 步/1308 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 1286@1ec6bdc8（**队列第二大图谱**） | knowledge-graph.json |
| onboarding | ✅ 8 节+差异速查附录 12721 字符/51 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 62392 字符/579 锚（212 锚全量脚本核验 0 坏） | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 22 条（a6/b4/c3/d4/e5）+9/10 直列 6 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## fork 差异实证（与上游 sst/opencode@031f82a 真 diff）

- **十周分化窗**：+1139 ts（2109→3248 全量口径）/11 新包（schema/protocol/server/cli/client/codemode/effect-sqlite-node/httpapi-codegen/sdk-next/session-ui/tui 515 ts）/session SQL 表移入 core/acp-next 收敛为 acp/
- **V2 代际产品化**：`export * as X from "./self"` 自命名空间重导出（core 166 处）——零破坏渐进迁移术；control-plane 双目录；v1/config 17 命名空间迁移层
- **身份锚点群**：brew tap/AUR/Homebrew/Scoop/Releases/install 脚本全指 anomalyco

## 勘误清单（精选）

1. **scanner @opencode-ai/* 全盲双实证**：importMap 691/1286 非空但 @opencode-ai 目标=0；b61-66 组 2/159——AST 重扫是唯一可靠来源
2. **死资产四枚全被 fork 继承**（跨仓血缘）：copilot-gpt-5.txt 零引用/plan-reminder-anthropic.txt aidencline 硬编码路径渡十周海/plan-enter.txt 死但 plan_enter 权限名活于 agent.ts:127/:149+run.ts:439/**dfdf=worktree 落盘事故备注**（~/.local/share/opencode/worktree/012780）
3. **口径漂移八处**（上游真 diff 修正）：12→11 新包/+795→+1139/29→28 域/17→18 组/cache_control 6→8/sdk/js 实有 manifest/12 acp 文件/importMap"全空"不实
4. #db 死配置（映射目标不存在+零引用）；specs 双树分裂（v1 引用 bash.ts 已更名 shell.ts）；ls|head 截断制造 specs 假缺失（新坑）
5. **beta.ts 自举管线**：opencode 用 opencode/gpt-5.3-codex 修自己的合并冲突；build.ts 三道生成后补丁（未命中即 throw 防漂移）
6. process.ts 刻意复制防 SDK-opencode 依赖环（注释钉版）；cors-vary.ts=effect-smol 上游 Vary 头 bug 本地补丁（缓存污染级带 upstream TODO）

## 深读发现精选

- **LayerNode 类型级 DAG**（effect/layer-node.ts 333 行，上游无）：编译期 Missing dependencies 报错对象+两级作用域拓扑+36 服务位置装配
- **llm 自研协议层**替代 Vercel AI SDK：native 优先+ai-sdk 兜底+六协议+GLM-5.2 三拼写 reasoning_effort 变体
- **schema 事件内核**（29→28 域清单枢纽）：define/inventory/latest/durable 四 API+SessionID descending 字典序=时间序
- **protocol v2** 61 端点+组级 middleware 顺序语义+pty ticket URL 豁免谓词
- **迁移树可重写**：PRAGMA 护栏+旧日记一次性播种+三分支引擎（空库基线/增量/非空 die）
