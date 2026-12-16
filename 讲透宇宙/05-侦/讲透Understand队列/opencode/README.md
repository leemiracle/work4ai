# 讲透 opencode（队列 driver #5 · 2026-11-20~21）

> sst/opencode @031f82a（2026-05-29）· 227786★ · SST 开源 AI coding agent（TS bun monorepo，Effect 4.0-beta 生态）
> understand 全链：图谱在仓内 `.understand-anything/knowledge-graph.json`

## 状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| 裁剪 | ✅ 两轮：1711→1119 文件（裁 ui/console/app/desktop/storybook/web/enterprise/stats 等界面外围+specs/sdks/.github/.opencode） | `.understandignore` |
| prepare | ✅ 58 批/1119 文件（核心包 1050 不可再裁，README 记录） | batches.json |
| 批分析 | ✅ 19 组 worker 零事故 | 58 批产物 |
| merge | ✅ 2473n/6501e **零 drop** | assembled-graph.json |
| layers/tour | ✅ 15 层/15 步/1139 全覆盖 | layers.json/tour.json |
| finalize | ✅ 双 validator 0/0+fingerprints 1119@031f82ad | knowledge-graph.json |
| onboarding | ✅ 8 节 11547 字符/105 锚（口径修正五处） | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 56546 字符/501 锚 | explain/01-12 |
| **能力卡** | ✅ CAPABILITY 22 条（a6/b5/c3/d3/e5）+9/10 直列 5 | CAPABILITY.md+CAPABILITY-SKILL-CANDIDATES.md |

## 勘误清单（源码级精选）

1. **workspace exports 映射 scanner 全盲**：@opencode-ai/core/* 桶导出（exports "./*"→src/*.ts）+sdk 实体在 packages/sdk/js/（无 package.json）——AST 重扫补齐 400+ 条
2. **死资产三枚**：copilot-gpt-5.txt（零 import，provider() 命中通用分支永不选中）/plan-enter.txt（零消费者+plan_enter 权限名四处残留 agent.ts:114/:138+run.ts:379+session/index.tsx:302）/plan-reminder-anthropic.txt L10 硬编码 /Users/aidencline/.claude/plans/（拷贝模板未清理）
3. **两处硬编码开发者路径**：/Users/aidencline+drizzle.config /home/thdxr
4. **口径漂移族**：工具 15→满配 18（13 无条件+5 门控）/Replacer 十级→9 级/主题 34→33/route 64→63/RunFooter 661→895 行/cassette 7-23→45 枚（活跃 10/遗留 30/缺失 9 静态推导）/AppLayer 52→54 层/「pnpm catalog」实为 bun workspaces catalog
5. **录像两代命名断代**：golden 传 id: 优先于标题（recorded-golden.ts:73-76）；cassetteExists 判负跳过；DeepSeek 磁带指纹 fp_058df29938_prod0820_fp8_kvcache（请求 deepseek-chat 响应 deepseek-v4-flash）
6. nix 双勘误：文件名连字符不匹配（node-modules.nix vs node_modules.nix）+.bin 作用域名；交叉编译哈希非 byte-identical
7. facades.md 三处陈旧引用（npm 目录已删/lsp 六文件重组/makeRuntime 7 处非 5）；specs 群陈旧引用（project.md 嵌套路由未落地/v2/session.md 要删的 init 仍在 113 路径）
8. session_entry 表存活 14 天即整表改名 session_message（20260413→20260427 DROP 链）；SDK 只再生成 v2（v1 冻结存量 24 class）
9. specs/v2/api.ts=@ts-nocheck 设计示例稿（core 无 index barrel 导入不可解析）；prompt/cwd.ts 0 字节空文件

## 深读发现精选

- **OpenAIChat.protocol 四轴组合**（Protocol/Endpoint/Auth/Framing——「不符合就写专用构造器」宪章 client.ts:304-316）：9 家 profile 免 fork
- **cache-policy 三断点经济学**：5m 写 1.25x 读 0.1x 单次复用回本
- **doom-loop 阈值 3**：同名工具+JSON.stringify 相等输入判定（processor.ts:425-448）
- **edit.ts 九级 Replacer 渐进链**（Simple→LineTrimmed→…→ContextAware edit.ts:681-691）
- **executor 单一词源三通道脱敏**+指数抖动重试；Usage 双口径「消费方永不减法」
- Effect 54 层组合学（Context.Service 98 处）；cat-file --batch 五类截断回退（唯一宽容项 " missing" 尾缀）
