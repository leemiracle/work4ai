# 讲透 openclaw（队列 driver #1 · 2026-11-19）

> openclaw/openclaw @f6126752（2026-08-19）· 393384★ · 消息基础设施化 agent 平台
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 白名单法 27478→967 文件（40 批硬预算压线） | `.understandignore`（gitignore 否定语法） |
| prepare | ✅ 40 批/967 文件，importMap 全空（1 边）实证 | intermediate/batches.json |
| 批分析 | ✅ 13 组 worker 零事故（1 次会话重启中断零损失） | 40 批产物（~4646n 前身） |
| merge | ✅ 4646n/8293e（1 条 tested_by orphan drop，零悬空） | assembled-graph.json 4.3MB |
| layers/tour | ✅ 16 层全覆盖零重复/15 步导览 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 967@f6126752 | knowledge-graph.json |
| onboarding | ✅ 8 节 10651 不计空格字符/102 锚（抽验 3/3） | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 59,693 字符/807 锚（显式锚抽验 0 坏） | explain/01-12 |

## 裁剪决策（40 批硬预算）

聚焦 **Gateway+Channels 双层主线**（SYNTHESIS 钉版口径：openclaw=消息基础设施化）：
- **保**：src/gateway 子目录全量（server-methods 278+worker-environments 135+server 52+agent-turn 23+terminal 19+desktop 13）+根 server-\*.ts 130；src/channels 全量 263；src 根 ~20；extensions/anthropic 42（扩展生态样本）
- **裁**：**src/agents 全部**（Runtime 层 1711 非测试——量大留待增补轮）；src 其余子目录（infra/commands/plugins/auto-reply/config/cli/plugin-sdk/cron 等 ~4700）；extensions 其余 155 个同构渠道扩展（生态形态可由 deepwiki 层覆盖）；packages/ui/test/scripts/apps

## 勘误清单（源码级，含写作链口径修正）

1. **agent-turn-service.ts 实 712 行**（非早先口径 618）；六阶段实际顺序 preflight→routing→content→会话准备+persist(:429)→delivery(:492)→admission→execution——persist 在 delivery 前
2. **core-descriptors.ts 实 764 行、361 个方法行**（365 是表行数近似值非文件行数）
3. 巨型 handler 行数双口径：全文件 server-chat 1809/server-channels 1437/server-cron 1482/server-node-events 1321（旧口径 1368/1150/1129/728 是单函数体量）
4. **message-action-names 闭集词表实测 56 个动作非 57**（awk 清点）
5. **GatewayRestartTransaction 实 18 方法**（10 公有+8 私有）非 17
6. `*.test-utils.ts` 名不副实=vitest 套件（头注自证"维持单一 Vitest 模块图"）；`*.test-helpers.ts`/`*.test-mocks.ts` 通常真工具库——判据=是否直接依赖 vitest（vi/expect）
7. scanner batchImportData 本仓全空（967 文件 1 边）——TS monorepo import 提取不可依赖 scanner；**TS Compiler API AST 解析+NodeNext `.js→.ts` 后缀映射**是决定性方法（不映射则 238 条全假 unresolved）
8. 巨型 `export const xxxHandlers` 分派表（fn=0 数百行）不拆函数、方法键 grep 锚定记 languageNotes；6 个 String.raw 内联远端脚本常量同口径
9. `loadSessionStore/saveSessionStore` 带 @deprecated（2026-10-12 后移除，改 SQLite 会话 API）；`openclaw-state-db.generated.ts` 构建产物未签入
10. Sonnet 5 促销价→标准价切换硬编码 `Date.UTC(2026,8,1)`（JS 月份 0 基=九月一日）
11. 2 行转发垫片 `authenticated-request-dispatch.server-methods.runtime.ts` =循环依赖边界 re-export 非死代码

## 深读发现精选

- **chat.send 主链**：request→session→pre-admission→admission→ACK→detached dispatch→finalization 分层
- **热重载体系**：reload generation 代际排辈+5 语义化错误类+GatewayRestartTransaction 事务状态机+密钥 revision 快照 IfCurrent 双门防 ABA
- **worker-environments**：退出码 42-45 语义化；字节伸缩超时（~243MB@<4Mbps）；定长数组 JSON 字段序即协议版本
- **Anthropic 扩展**：fd3 凭据传输（描述符编号+HMAC 指纹+零填充销毁）；能力树三轴对账 fail-closed 合同闸
- **渠道安全**：message-action-dispatch 三层安全模型，isExactCurrentConversation 五键归一防别名欺骗；"The sole host chokepoint" 单一收口
