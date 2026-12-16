# 讲透 nanobrowser（Chrome AI 浏览器 agent 扩展 · understand 全链）

> 收官日期：2026-11-18。基准 commit 322384f（v0.1.13，238 文件）。
> 仓库本地路径：/usr-data/data2/repos/agent-repos/agent-projects/nanobrowser

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| 批分析（25 批） | ✅ | 436 节点 / 731 输入边（batch-1 双分片+batch-2~25） |
| merge | ✅ | assembled-graph 436n/667e + 6 条 i18n 前缀错位悬空边手工回补 → 673e |
| layers | ✅ | 14 层，file 级节点 225/225 全覆盖断言通过 |
| tour | ✅ | 15 步，全部 nodeIds 引用验证 |
| finalize | ✅ | validator 0 issues 0 warnings；fingerprints 225 文件基线 @322384f8 |
| ONBOARDING | ✅ | onboarding/ONBOARDING.md（8 节，59 锚，不计空格 7642 字符） |
| explain | ✅ | explain/01~06 共 6 篇（六节结构；不计空格 3483-3659/篇，锚 134 个） |
| 锚终验 | ✅ | 全档 215 处锚引用界内感知消歧终验 0 真坏；内容级抽验 30+（修 1 处 off-by-one：05 篇 navigator.ts:91→:90；修 1 处行号漂移：ONBOARDING executor.ts:180-182→:170-172） |

图谱文件：仓内 `.understand-anything/knowledge-graph.json`（436n/673e/14 层/15 步 tour）。

## 仓是什么

nanobrowser（nanobrowser/nanobrowser）：开源 Chrome MV3 扩展，把 AI 操控浏览器做进侧边栏——Planner/Navigator 双 agent 读取 buildDomTree DOM 树、规划、执行动作循环，用户自配 LLM provider key（OpenAI/Anthropic/Azure/DeepSeek/Gemini/Ollama…）。动作协议直系继承 Python 生态 browser-use v0.1.41，浏览器驱动走 chrome.debugger + puppeteer-core 浏览器版构建。pnpm+turbo monorepo（storage/i18n/schema-utils/shared/ui/dev-utils/zipper/hmr 七包 + side-panel/options/content 三页面 + chrome-extension 主体）。

## 14 层地图

L01 根配置与 monorepo 基建(24) · L02 项目文档与社区协作(14) · L03 扩展清单与构建适配(8) · L04 background service worker 主入口(4) · L05 agent 编排核心(8) · L06 agent I/O 协议层(7) · L07 agent 提示词工程(6) · L08 browser 自动化与 DOM 树(11) · L09 background 周边服务(7) · L10 storage 持久化包(23) · L11 i18n 与 schema-utils(26) · L12 共享前端基建包(52) · L13 options 设置页与 content 注入(19) · L14 side-panel 聊天主界面(16)

## 勘误精选（源码实证，读文档前必看）

1. **Validator agent 是幽灵（三重证据）**：无 validator.ts + Actors 枚举（event/types.ts:1）仅四值 + index.ts:276 `cleanupLegacyValidatorSettings()` 清理遗留配置；其"验收"职责真身是 `templates/planner.ts:39-50` 的 TASK COMPLETION VALIDATION 提示词段。残迹：side-panel types/message.ts 的 ACTOR_PROFILES 共 **7 档案**——manager/evaluator 纯死档，validator 档靠 SidePanel.tsx:245 legacy 分支半死。
2. **Synthesizer 全仓 grep 零命中**（连注释遗迹都没有）：旧三角色现为双角色，完成信号由 planner 周期运行验证（executor.ts:170-172 注释自证）。
3. **task/manager.ts 是 0 字节空壳**：任务状态全在 Executor 内存态。
4. **json_schema.ts 快照运行时零消费**：`jsonNavigatorOutputSchema` 全仓引用仅 schema-utils 包内两个 example；真协议是 schemas.ts 的 Zod 经 agents/navigator.ts:90 `convertZodToJsonSchema`（background/utils.ts:107）现场转换，utils.ts:116 注释自证补 title "especially for Haiku"。头部注释裁改实为**七条**（2 改 5 删）。快照与活协议动作清单已漂移：快照 17 动作（scroll_down/up）vs 活协议 20（scroll_to_percent 家族），builder.ts 21 个 actions.push 中 :363 是注释掉的 extractContent。
5. **dom/service.ts:38-39 死通道**：声明并调用 `turn2Markdown`/`parserReadability`，但全仓零定义零注入，调用方仅剩 builder.ts:340 注释——browser-use 血统的遗骸，一调必抛错。
6. **i18n 双重拼写错误**：文件名 `genenrate-i18n.mjs`（generate 多一个 n）+ packages/i18n/package.json:17 script 名 `"genenrate-i8n"`（i18n 又少个 1）；源语言 3 种（en/pt_BR/zh_TW）非传闻的 12 种。
7. **storage 泄漏**：chat/history.ts:160 deleteSession 只 set([])，`chat_messages_<uuid>` key 永久残留 chrome.storage.local；双匿名身份并存（user.ts:49 UUID vs analytics anon_ ID 互不相认）。
8. 杂项：browser/views.ts:70 JSDoc 写 default google 实值 :91 about:blank；clickable/service.ts:110 `_hashString` 恒等函数名不副实；buildDomTree.js 1505 行不经构建链直出 public/；page.ts（1622 行）attachPuppeteer（:97）走 puppeteer-core over CDP。

## 目录

- onboarding/ONBOARDING.md —— 8 节上手导览（含 8 条坑清单）
- explain/01-background入口与服务工人.md
- explain/02-agent编排与双角色.md
- explain/03-提示词工程.md
- explain/04-DOM感知与浏览器驱动.md
- explain/05-动作协议与browser-use血统.md
- explain/06-storage与sidepanel-UI.md
