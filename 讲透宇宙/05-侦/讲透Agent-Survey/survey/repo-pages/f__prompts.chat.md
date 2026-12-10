# f/prompts.chat（仓一页）

> ★ 176611 · 深度 A · 图谱 2176 节点／5025 边 · 知识层 76 页 · 克隆 full
> **一句话定位**：世界最大开源提示词库（前身 Awesome ChatGPT Prompts）长成的提示词社交平台——浏览/创作/运行/版本治理/Bot 团队/MCP 分发一条龙，是「内容平台 SDK 化」的完整样本。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **数据重力×运行时分发×MCP 分发三位一体的平台组成学**：PROMPTS.md/csv 双形态数据集+Prisma 33 model 治理、Run 按钮把提示词送进目标平台、无状态 JSON-RPC 服务把 prompts/skills/bots/teams 四组工具暴露给 9 个 agent 客户端——三轴缺一就只是清单不是平台（CAPABILITY.md L50-52）
- **从数据集到平台的地层样本**：`PROMPTS.md` 236,563 行、2960 个 `<details>` 折叠块的原始数据集与 Next.js 16 平台并存，「README 即数据库」明星仓演化的活档案（onboarding/ONBOARDING.md L8、L13-14）
- **扩展生态四形态**：Claude Code 插件（commands+agents+skills+mcpServers 四资产）/npm SDK+ink 终端 CLI/Raycast 扩展/MCP 九客户端矩阵——同一 API 面四种包装（onboarding/ONBOARDING.md L72-78；explain/06-MCP与扩展生态.md L19-25）
- **版本治理三线**：change request 工作流+快照回放+列表字段 LCS diff，共存条目绝不显示为「删除又新增」（CAPABILITY.md L56-59）

## 2 · 关键机制
- **stateless MCP+listChanged 关闭**：入口 `api/mcp/route.ts` 仅 10 行五动词全委托，传输用 SDK 的 `WebStandardStreamableHTTPServerTransport`（每请求独立无 session）；`registerCapabilities` 显式 `listChanged: false`——stateless server 发不了通知，不声明客户端会空等（explain/06-MCP与扩展生态.md L9、L11、L47）
- **1MB 双保险+预检限流**：`MAX_BODY_BYTES = 1MB` content-length 预检+流式读体超限即 cancel；批量 body 先抽出 `tools/call` 做预检限流，四 limiter 管 AI/通用/工具调用/写工具——限流提前到最贵的工具执行前（explain/06-MCP与扩展生态.md L9、L49；CAPABILITY.md L51）
- **插件三层可选依赖**：双 Map 注册表（7 认证插件+3 存储插件）→ `ENABLED_STORAGE` env 门控只 import 被选中后端 → 最内层 `webpackIgnore` 动态 import 把 AWS SDK 变成运行时可选与打包排除件——「是否注册、是否加载、是否打包」三层独立决策（CAPABILITY.md L12-15）
- **时间量化缓存键**：trending 的 `trendingCutoff` 把当前时间向下取整到分钟，「最近 N 天」查询共享每分钟一个缓存条目而非每请求一个；参数化缓存把 where/orderBy/perPage 整个 `JSON.stringify` 成稳定键（CAPABILITY.md L18-19）
- **LLM 幻觉清洗管线**：对 LLM 生成代码不重试不重新提示，用编译期已知事实做确定性后处理——从 TYPE_DEFINITIONS 抠出合法方法名集合，不在白名单的方法调用用括号计数数到配平即整段跳过（CAPABILITY.md L30-31）
- **provider 进度模型分界**：同一 `MediaGeneratorPlugin` 接口下，fal 的 `getWebSocketUrl` 返回空串即声明轮询模式（token 字段挪用打包 statusUrl|responseUrl 双 URL），wiro 返回 `wss://socket.wiro.ai/v1` 走真 WebSocket——能力差异藏在返回值语义里（onboarding/ONBOARDING.md L68；CAPABILITY.md L42-43）
- **一方连接器白名单**：平台自己消费 MCP——`CONNECTOR_REGISTRY` 八条（Spacefast/GitHub/Notion/Linear/Sentry/Stripe/Neon/Vercel），只收 publisher 自己登记的 server，未命中降级纯文本（explain/06-MCP与扩展生态.md L15、L50）

## 3 · 已知问题与边界
- **yml model 字段是摆设**：improve-prompt.prompt.yml 声明 gpt-5.1-codex-max，实际用 IMPROVE_MODEL env（默认 gpt-4o）——temperature 读 yml/model 读 env 一半一半，六 yml `.model` 消费 grep 零命中（README.md L22）
- **generate-examples 必炸 ENOENT**：openai-chat.ts 已于 2025-12-29 删除（5810cebf），示例清单与目录脱节；DO NOT EDIT 三文件（api-docs.ts 3337 行等）声称的 `npm run docs:generate` 在根 package.json 无此 script（script 在子包 `packages/prompts.chat/package.json:81`），实为冻结手维护资产（onboarding/ONBOARDING.md L126、L132；README.md L23-24）
- **数据集双口径 2960 vs 2925**：PROMPTS.md 2960 折叠块 vs csv 2925 条记录（TEXT 2526/STRUCTURED 378/IMAGE 21），差 35 条无机制解释；csv 物理行 200,647（prompt 列内嵌换行），naive `wc -l` 得不出记录数（onboarding/ONBOARDING.md L124；CAPABILITY.md L62-63、L83）
- **版本漂移两处**：根 package.json 依赖 `"prompts.chat": "^0.0.7"` 但本地包已 0.1.1（caret 对 0.0.x 只锁 patch）——主站实际装 npm 旧版，改 SDK 必须 publish；主站 React 19.2 vs SDK 锁 ^18.3.1 双代际刻意并存（onboarding/ONBOARDING.md L86-88；README.md L29）
- **文档口径滞后族**：AGENTS.md 写 11 locales 实际 17；taste.md 的 `src/pages/api/mcp.ts` 是 App Router 时代的 v1 幽灵路径（真路径 `src/app/api/mcp/route.ts`）；「61 API routes」实测 75 个 route.ts（onboarding/ONBOARDING.md L122、L128）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（16 层分层表+浏览到发布链路） | onboarding/ONBOARDING.md |
| 表单写入与版本治理深水区 | explain/04-表单深水区.md |
| 认证与插件体系（双 Map 注册表） | explain/05-认证与插件体系.md |
| MCP 服务层与九客户端矩阵 | explain/06-MCP与扩展生态.md |
| 版本治理深水区（CR+快照+LCS） | explain/09-版本治理深水区.md |
| 可复用工程模式（25 条能力卡） | CAPABILITY.md |
| 状态表与勘误精选 | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；`explain/06-MCP与扩展生态.md`；`CAPABILITY.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/prompt/prompts.chat/.understand-anything/meta.json`（781 文件@ba34d090）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
