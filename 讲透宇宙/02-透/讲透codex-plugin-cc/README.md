# 讲透 codex-plugin-cc（openai/codex-plugin-cc）

OpenAI Codex 的 Claude Code 插件桥——在 Claude Code 里用 `/codex:review` `/codex:rescue` `/codex:transfer` 等八条命令驱动 Codex（评审/委派/会话迁移）。本目录是该仓的 understand 全链知识库。

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| 批分析（旧轮 9/9） | ✅ 已完成 | `.understand-anything/intermediate/batch-1..9.json`（211n，finalize 后已清理） |
| merge | ✅ 2026-11-12 | 213n/373e（补 2 个漏建函数节点回血 4 条悬空边） |
| layers/tour | ✅ 手写 16 层/16 步 | 全集断言 PASS（59 file 节点恰好划分、零重复零遗漏） |
| finalize + validator | ✅ 0 issues/0 warnings | 仓内 `.understand-anything/knowledge-graph.json`（213n/373e/16 层/16 步 tour，fingerprints 59 文件 @db52e28f） |
| ONBOARDING | ✅ 4993 字（不计空格）8 节 20+ 锚 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇（2029-2391 字符/篇，六节结构，行号锚全源码核实） | `explain/01-06` |
| 勘误精选 | ✅ 见下 | — |

## 产物索引

- `knowledge-graph.json` — 图谱副本（正本在仓内 `.understand-anything/`）
- `onboarding/ONBOARDING.md` — 新人导览（定位/清单层/运行时主线/broker/完成推断/状态/生命周期/测试）
- `explain/01-codex-companion.md` — 八条命令的统一指挥台（main 分发/validateRequest 钩子/后台 spawn）
- `explain/02-codex-turn-capture.md` — codex.mjs turn 完成推断状态机（250ms 推断兜底/双 Set 结清）
- `explain/03-app-server-broker.md` — 单 owner 守护进程（双槽位/interrupt 白名单/pid 复用）
- `explain/04-app-server-client.md` — JSON-RPC 客户端（optOut 降噪/pending 多路复用/进程树击杀）
- `explain/05-lifecycle-hooks.md` — SessionStart/Stop hooks 与 transfer（环境导出/定向清理/评审门双通道）
- `explain/06-jobs-and-state.md` — 后台任务三模块（磁盘事实源/进度去重/legacy 相位回填）

## 源码级勘误与甄别精选

1. **disable-model-invocation 例外是 setup+rescue 两个**，NOTES-DIGEST 批笔记"仅 rescue 例外"漏了 setup（六命令 flag=true 实证：review/adversarial-review/transfer/status/result/cancel）。
2. **merge 悬空边归因=批产物漏节点**：batch-1 给 broker-endpoint.mjs 建了 contains/exports 边但漏建 createBrokerEndpoint/parseBrokerEndpoint 两个函数节点（源码 L10/L19 真实存在），补节点后 4 边回血——非前缀错位型。
3. **rescue 子代理是"薄转发包装"**：agents/codex-rescue.md 自述 "thin forwarding wrapper"，model 钉 sonnet、tools 仅 Bash，description 鼓励主动触发（"Proactively use when Claude Code is stuck"）——模型自主委托的唯一入口。
4. **app-server-protocol.d.ts 的 import 指向不存在的 `.generated/`** 属预期（prebuild 生成、.gitignore 排除），scanner importCount=2 指向空路径不影响运行时。
5. **codex.mjs 完成推断的真实行号**：scheduleInferredCompletion=L373、250ms 定时器=L382-390、inferred completeTurn=L388、unref=L390（ONBOARDING/explain 已按源码校准）。
6. **job-control 与 codex.mjs 的 verifying 相位识别是两套重复启发**（job-control.mjs L139-145 文本正则 vs codex.mjs 事件驱动），改动需两处评估。
7. NOTICE 两份被 scanner 归为 code/unknown 实为纯文本法律声明，按 file 节点收录仅作完整性。

## 一句话结论

58 文件/约 9300 行实现一个完整插件工程：清单层（3 JSON）→ 命令/代理/提示词/技能四类模型侧资产 → companion CLI 单入口 → broker 单 owner 复用 → codex.mjs 完成推断状态机 → 磁盘为事实源的后台任务体系 → 不依赖真二进制的假 CLI 测试。设计上最值得抄的三手：capabilities 期 optOut 降噪、git 强制 shell:false 防注入、Stop hook 决策 stdout/提示 stderr 双通道分离。
