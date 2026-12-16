# prompts.chat 新手入门（ONBOARDING）

> 图谱基线：commit `ba34d090`，2176 节点 / 5025 边 / 16 层 / 16 步 tour（`.understand-anything/onboard-input.json` stats）。
> 所有行号锚均经 `grep -n` / `cat -n` 现场核实（2026-11-21）。

## 1. 一页总览

prompts.chat 自称 "The world's largest open-source prompt library for AI"（README.md:14），前身是明星数据集 Awesome ChatGPT Prompts（README.md:18 "formerly known as..."）。它已经从一份 Markdown 清单演化为**提示词社交平台**：浏览、创作、运行、版本治理、Bot 团队编排、MCP 分发一条龙。

**技术栈**：Next.js 16 App Router + React 19.2（AGENTS.md:11）+ PostgreSQL/Prisma 6.19（AGENTS.md:13）+ Tailwind 4 + shadcn/ui + next-intl 17 语言。根 package.json:2-3 声明 `prompts.chat-v2` v0.1.0，实际是 npm workspaces monorepo（`packages/`、`plugins/` 与主站并存）。

**三大数据资产**：
- `PROMPTS.md`：236,563 行、2960 个 `<details>` 折叠块的原始数据集；
- `prompts.csv`：200,647 行、2925 条记录（五列 `act,prompt,for_devs,type,contributor`）——与 PROMPTS.md 差 35 条，见第 8 节；
- `prisma/schema.prisma`：33 model + 12 enum，平台侧唯一真相源。

**平台配置面**：`prompts.config.ts` 用 `defineConfig` 声明白标品牌、认证 providers（:38）、17 语言（:45）与功能开关（aiSearch :60 / mcp :64），被 9 个页面经 `@/../prompts.config` 根别名消费。

**图谱裁剪说明**：本轮 40 批预算裁掉 `src/content/`（865 个 book/kids 课程 mdx，数据层非代码，`.understandignore` 注明"留待增补轮"）、`/public/book-pdf/`、`/.github/` 与 tests/。平台主干不受影响，但书与儿童课程的**内容细节不在图谱**，只有渲染组件层。

## 2. 架构分层（16 层）

图谱把 673 个文件节点组织为 16 层，从部署到生态读一遍就是全仓地图：

| 层 | 主题 | 文件数 | 代表锚 |
|---|---|---|---|
| L01 | 根配置与容器部署 | 32 | `docker/Dockerfile:12/23/36/47` 四阶段 base→deps→builder→runner；`compose.yml` app+db 双服务 |
| L02 | 文档脚本与静态资产 | 35 | `src/data/api-docs.ts`（3337 行自动生成）、`PROMPTS.md` 数据集本体 |
| L03 | Prisma 数据模型与迁移 | 80 | `schema.prisma` 33 model；40 个迁移目录；seed×4 |
| L04 | 核心基础库 | 23 | `src/lib/utils.ts`（fanIn 136）、`src/lib/db.ts:24` 单例、`src/lib/auth/index.ts` 认证中枢 |
| L05 | AI 检索与生成 | 14 | `src/lib/ai/embeddings.ts` 语义搜索底座 |
| L06 | Prompt 内容管线 | 10 | `src/lib/prompt-write.ts`（723 行写入核心） |
| L07 | 分类器领域 | 23 | `src/lib/classifiers/` schema+store+快照 |
| L08 | MCP 服务层 | 15 | `src/lib/mcp/http.ts:11` 1MB 上限的 JSON-RPC 入口 |
| L09 | 插件系统 | 30 | `src/lib/plugins/registry.ts:4-7` auth/storage 双 Map 注册表 |
| L10 | API 路由层 | 77 | `src/app/api/` 下 75 个 route.ts（find 实测） |
| L11 | 页面与国际化 | 122 | `messages/` 17 语言 + `src/i18n/request.ts` 三级回退 |
| L12 | 基础 UI 组件 | 58 | shadcn 33 件套，`ui/button.tsx` fanIn 139 全仓之最 |
| L13 | Prompt 业务组件 | 107 | `prompt-form.tsx`（1351 行）、`prompt-connections.tsx`（1781 行） |
| L14 | Bot 团队领域与组件 | 70 | `src/lib/bots/teams.ts`（899 行）+ d3 图渲染 |
| L15 | Book/Kids 内容产品线 | 74 | 交互书 44 元件 + 儿童课程进度引擎 |
| L16 | 扩展生态与客户端 | 51 | ink CLI + Raycast 扩展 + Claude Code 插件 |

分层规律：**L01-L03 地基（配置/数据/容器）→ L04-L09 领域服务 → L10-L15 Web 表现层 → L16 客户端溢出**。`utils.ts`/`db.ts`/`button.tsx` 三个 fanIn 大户（136/119/139）是全仓公共底座。

## 3. 核心链路：从浏览到发布

**① 浏览**。列表主路由 `src/app/prompts/(list)/page.tsx` 用四个 `unstable_cache` 包住分类/置顶/标签/主查询（:25/42/60/80）；`src/components/prompts/infinite-prompt-list.tsx`（233 行）无限滚动消费分页过滤器。可见性由 `src/lib/prompt-access.ts` 的 `canViewPrompt` 私有/公开/属主三态把关。

**② 搜索**。`src/lib/ai/embeddings.ts` 是语义检索核心：非 ASCII 查询先 `translateQueryToEnglish`（:33）再嵌入；候选按 `cosineSimilarity`（:162）排序，`SIMILARITY_THRESHOLD = 0.4` 过滤（:280）；`findAndSaveRelatedPrompts`（:309）把相似推荐以 `related` 标签 PromptConnection 持久化。查重是免 AI 的另一路：`src/lib/similarity.ts` 用 jaccard（:32）+ trigram（:49）双指标供 `prompt-write.ts:266` 写入时拦截。

**③ 表单写入**。`src/components/prompts/prompt-form.tsx`（1351 行）是创建/编辑巨型表单，react-hook-form（import :6，`useForm` :429）。业务规则在 `src/lib/prompt-write.ts`（723 行）：`promptCreateSchema`（:41）/`promptUpdateSchema`（:89）zod 校验，`createPrompt`（:144）统一处理 slug 生成（非英文先翻译）、相似度查重（:266）、webhook 触发（:370 非阻塞）；`updatePrompt` 在 :434。变量语法归一在 `src/lib/variable-detection.ts`——七种风格 `double_bracket/double_curly/single_bracket/single_curly/angle_bracket/percent/dollar_curly`（:16-22）统一转 `${name:default}`；多文件技能用 `\x1F`/`\x1E` ASCII 控制符做注入安全的分隔序列化（`src/lib/skill-files.ts:23-26`）。

**④ 版本治理**。协作编辑走 change request 工作流：`ChangeRequest` 模型在 schema.prisma:191，审批界面 `change-request-detail.tsx`（229 行），版本回放 `src/components/changes/snapshot-version-history.tsx`（161 行）。所有列表型字段（平台/标签/技能/routine）的 diff 复用 `src/lib/list-diff.ts` 的 `diffItemLists`（:22）——标准 LCS 动态规划（:25-30），按键匹配保证共存项绝不显示为"删除又新增"，只报 changed/added/removed。

**⑤ 发布与运营**。trending 是运营位：`src/lib/trending.ts` 定义默认 3 天/上限 365 天（:3-4）、days/until 二选一校验（:29-37）。冷启动数据从 `prisma/seed.ts:8` 的远程 `prompts.json?full_content=true` 拉全量回灌（fetch 在 :74）；批量运营走 `src/app/api/admin/import-prompts/route.ts`（306 行）手写 `parseCSV`（:24）+ 事务写入 + 按 batchId 回滚。

## 4. 关键子系统

**trending 参数化 unstable_cache**：trending 过滤要进缓存键，但时间每秒都变会让缓存全 miss。解法是 `trending.ts:21-23` 的 `trendingCutoff`——当前时间**向下取整到分钟**，配合 `trendingWhere`（:25-27）让列表查询共享"每分钟一个缓存条目"而非每请求一个（注释 :17-20 钉版此意图）。

**flow 批式 BFS**：提示词依赖图 `src/app/api/prompts/[id]/flow/route.ts` 用 `unstable_cache`（:33）缓存整个连通分量，内部是**按层批式 BFS**（:35）：`queue.splice(0, queue.length)` 取整层（:43），`Promise.all` 并发拉出入+出边两批 `findMany`（:50-77），比逐节点查询快一个量级；`label: { not: "related" }`（:54/:67）把 AI 推荐边排除在依赖图外。

**taste 工作流**：`.commandcode/taste/taste.md` 是 CommandCode（赞助商 AI 工具）**持续学习的项目偏好卡**，按域组织、每条带置信度（如 "Use Next.js App Router with RSC by default. Confidence: 0.95"）。它是学习快照而非规则源，含过时信息（见第 8 节）。运行时侧另有 taste 型 prompt 列表页 `src/app/taste/page.tsx`（`getCachedTastes` 自 :17 起）与 `src/app/workflows/page.tsx`。

**AuthPlugin×7 + StoragePlugin×3 双 Map 注册表**：`src/lib/plugins/registry.ts:4-7` 用模块级单例 `registry = { auth: new Map(), storage: new Map() }` 做全局注册表。7 个认证插件（credentials/google/azure/github/apple/oidc/oauth）在 `src/lib/plugins/auth/index.ts:11-19` 静态注册；3 个存储插件（url/s3/do-spaces）在 `src/lib/plugins/storage/`；`initializePlugins`（`src/lib/plugins/index.ts:14-21`）以 `initialized` 标志幂等执行。认证中枢 `src/lib/auth/index.ts` 的 `CustomPrismaAdapter.createUser`（:37-60）先认领 `@unclaimed.prompts.chat` 占位账号（:47-52）——GitHub 导入贡献者与真人登录的对账机制；`buildAuthConfig`（:124）按 providers 数组从插件池装配，顶层 `await`（:219）导出 handlers。

**media-generators：fal 轮询 vs wiro WebSocket**：两家插件实现同一 `MediaGeneratorPlugin` 接口但进度模型不同。fal 走队列 API + **轮询**：`getWebSocketUrl` 返回空串明示 polling 模式（fal.ts:286-288），`socketAccessToken` 打包 `statusUrl|responseUrl` 双 URL（:281-284），`checkStatus`（:293）解析后轮询。wiro 走**真 WebSocket**：`getWebSocketUrl` 返回 `wss://socket.wiro.ai/v1`（wiro.ts:220-222），`webSocketHandler`（:224）消费推送。另有 SSRF 防线 `assertFalOrigin`（fal.ts:38-48）白名单校验回调 origin。

## 5. 扩展生态：平台能力溢出到客户端

**Claude Code 插件**（`plugins/claude/prompts.chat/`）：`.claude-plugin/plugin.json` 声明 2 个 command（prompts/skills）、2 个 agent（prompt-manager/skill-manager）、skills 目录与 `.mcp.json` MCP 服务器配置——在 Claude Code 里直接搜索/保存平台提示词。

**SDK + ink CLI**（`packages/prompts.chat/`）：v0.1.1（package.json:3），`bin` 注册 `prompts-chat` 与 `prompts.chat` 双命令名。四个子包：`builder/`（PromptBuilder 流式 DSL；`builder/media.ts` 自称 "The D3.js of Prompt Building"，30+ 摄影类型链式方法，输出 text/json/yaml/markdown 四格式）；`parser/`；`variables/`（七模式检测转 `${name:default}`）；`quality/`+`similarity/`。终端 CLI 是 ink React TUI（`src/cli/index.tsx:2`，173 行）。

**Raycast 扩展**（`packages/raycast-extension/`）：platforms 锁 macOS（package.json:13-15），5 个命令 search/browse/random/download/browse-categories（package.json:18-45）。`src/api.ts` 的 baseUrl 可被用户偏好覆盖（自建部署可复用）；`src/cache.ts` 用 Raycast LocalStorage 全量缓存 prompts（`cached_prompts` 键）支持离线七字段模糊搜索。

**MCP 远端与客户端矩阵**：`src/app/api/mcp/route.ts` 仅 10 行，GET/POST/DELETE 全部委托 `handleMcpRequest`（:6-8）；协议处理在 `src/lib/mcp/http.ts`——`MAX_BODY_BYTES = 1MB`（:11）、流式读体超限即弃（:23-42）、批量 body 过滤 `tools/call` 预检限流（:49-60）。`src/lib/mcp/server.ts:44-49` 依次注册 prompts/skills/bots/teams 四组工具+资源。`src/lib/mcp/client-config.ts` 为 **9 个客户端**（claude-code/claude-desktop/codex/grok-bot/openclaw/devin/cursor/gemini/vscode，:2-11）× remote/local 双模式生成安装命令。网页侧运行按钮支持 29 个目标平台（`src/lib/run-platforms.ts` 实测计数），含 mitte-image/mitte-video 媒体平台（:16/:32）与 deep link 类（vscode://、cursor://）。

**商业化也走插件面**：`src/lib/plugins/widgets/index.ts:18-24` 静态注册 5 个赞助方卡片（coderabbit/book/textream/commandcode/spacefast），按 placement 注入 prompts/bots/teams 三个列表面，支持 once/repeat 定位（repeat 每 N 项+maxCount 上限）。

## 6. 数据与契约

**Prisma 谱系**：`schema.prisma` 33 model（User:11 → BotTeamLink:641）+ 12 enum（NotificationType:659 → DelistReason:739）。`prisma/migrations/` 下 40 个时间戳迁移目录，从 20251208165032 首建 users/prompts 表族到 20261106200000_add_classifiers；图谱把 **74 个 table 子节点**收在 **39 个迁移**下——table 节点是看建表史的最小颗粒。种子四件套：seed.ts（全量远程拉取）、seed-bots.ts（3 示例 bot+配对）、seed-classifiers.ts、reset-admin.ts（bcrypt 固定密码 upsert admin）。

**双 React 代际**：主站 React 19.2（package.json:81）vs SDK 包 ^18.3.1（`packages/prompts.chat/package.json:88`）。两代并存是刻意的——SDK 面向更广消费者环境，构建走 tsup 独立产物，不随主站升级。

**版本契约漂移**：根 package.json:80 依赖 `"prompts.chat": "^0.0.7"`，本地 `packages/prompts.chat` 已是 0.1.1（package.json:3）。^0.0.7 区间解析不到 0.1.1（0.0.x 的 caret 只锁 patch）——主站依赖的是 **npm 旧发布版**而非 workspace 本地包，改 SDK 后必须重新发布。

**数据资产口径**：`prompts.csv` 200,647 物理行只有 2925 条记录（prompt 列内嵌换行，csv.field_size_limit 需调大才能解析）；`PROMPTS.md` 236,563 行 2960 折叠块。大字段防御在 `src/lib/db.ts:14-16`——Prisma `omit: { prompt: { embedding: true } }` 默认排除向量列，AI 检索显式 select 才取。

**i18n 契约**：`messages/` 17 语言 json 与 prompts.config.ts:45 一一对应，`en.json` 为基准（53 顶层命名空间）；RTL 三语 ar/he/fa 在 `src/lib/i18n/config.ts:9` 硬编码。自动生成三件套 `src/data/api-docs.ts`（3337 行）/`type-definitions.ts`（948 行）/`method-options.ts`（120 行）标注 DO NOT EDIT——IDE 侧栏与 LLM 上下文注入的数据源。

## 7. 新人路线（按 16 步 tour 三档）

**第一档·建立地图（tour 1-6，半天）**
1. 读 README.md + CLAUDE.md（快查卡）+ AGENTS.md（宪法：目录结构、协作规范、i18n 纪律）；
2. 通读 `prisma/schema.prisma` 33 模型，重点 Prompt/PromptVersion/ChangeRequest 三件套与 BotTeam 族；对照 `prisma/seed.ts:8` 理解数据从哪来；
3. 过 `src/lib/config/index.ts`（配置中心+环境变量覆盖）→ `utils.ts` → `src/lib/i18n/config.ts`；
4. 认证：`src/lib/auth/index.ts` 的 CustomPrismaAdapter 认领逻辑 + `plugins/registry.ts` 双 Map；
5. 写入管线：`prompt-write.ts` 全文精读（723 行，平台的"心脏手术"区）+ `variable-detection.ts` + `skill-files.ts`；
6. AI 面：`embeddings.ts` → `improve-prompt.ts`（findSimilarPrompts 默认 limit=3 取灵感，improve-prompt.ts:67-70）→ `similarity.ts`。

**第二档·走通业务（tour 7-12，一到两天）**
7. 浏览链路：layout → 首页 → `(list)/page.tsx` 四个 unstable_cache → infinite-prompt-list；
8. 深水区：详情页（934 行）+ prompt-form（1351 行）+ prompt-connections（1781 行 d3 渲染）；
9. 版本治理：change-request-detail + snapshot-version-history + `list-diff.ts` LCS；
10. Bot 团队：`bots/teams.ts`（899 行）+ `team-graph.ts`（纯几何）+ `bot-teams-graph.tsx`（d3-force，:162）；
11. 分类器：`classifiers/index.ts`（System One JEV/KEV 请求构建）+ write.ts + chain-flow.tsx；
12. MCP：`api/mcp/route.ts` → `http.ts`（1MB/鉴权/限流）→ `server.ts:44-49` 注册 → `tools/prompts.ts` 四工具（:46/:131/:214/:291）。

**第三档·扩展与上线（tour 13-16，一天）**
13. 插件机制：media-generators 双实现对照（fal 轮询 vs wiro WebSocket）+ widgets 注入；
14. 内容产品线：`book/chapters.ts` 目录 + `kids/levels.ts` 六大世界 + `kids/progress.ts`（localStorage 单键进度引擎）；
15. 扩展生态：ink CLI 入口 → builder DSL → raycast 五命令 → claude 插件四资产；
16. 部署：`compose.yml` 双服务 → `docker/Dockerfile` 四阶段 → `api/health/route.ts:9` 的 `SELECT 1` 探针收口。

**上手命令**（AGENTS.md Quick Commands 节）：`npm run dev` 起本地；`npm run db:setup` 一键 generate+migrate+seed；`npm test` vitest；`npm run db:resetadmin` 重置管理员。

## 8. 坑与勘误（8 条，全部实测钉版）

1. **AGENTS.md 语言数过时**：AGENTS.md:17 写 "next-intl with 11 supported locales"，实际 prompts.config.ts:45 声明 **17** 个（messages/ 目录 17 个 json 实证）。仓库宪法也会滞后，语言数以 config 为准。

2. **数据集双口径 2960 vs 2925**：PROMPTS.md 有 2960 个 `<details>` 块，prompts.csv 解析出 2925 条记录——**Markdown 比 CSV 多 35 条**，引用总数必须注明口径；另 csv 物理行 20 万+（多行单元格），naive `wc -l` 得不出记录数。

3. **generate-examples 必炸 ENOENT**：scripts/generate-examples.ts:12 期望读 `src/components/ide/examples/openai-chat.ts`，但该目录（ls 实测）只有 audio/chat/default/generated/image/index/video 七个文件——`npm run generate:examples`（package.json:23）一跑就在 readFileSync（:23）抛 ENOENT，示例清单与目录已脱节。

4. **taste.md 的 v1 残留路径**：.commandcode/taste/taste.md:28 写 "the MCP server at `src/pages/api/mcp.ts`"——本仓是 App Router，`src/pages` 目录不存在（ls 实证），真路径 `src/app/api/mcp/route.ts`；同行 "61 API routes" 实测为 75 个 route.ts。学习快照类文档不可当路径权威。

5. **forwardRef 解析盲区**：shadcn 组件全部以 `React.forwardRef` 包装导出（src/components/ui/alert-dialog.tsx:15/30/76/88/101 五连）。静态分析（含本图谱 tree-sitter）对这种"赋值即导出"易漏建节点——图谱的 function/class 计数在 ui/ 目录是下界。

6. **api-docs 的生成脚本不在根**：src/data/api-docs.ts:2-4 头部指示 "run `npm run docs:generate`"，但根 package.json 无此 script——它在 `packages/prompts.chat/package.json:81`。仓库根跑会报 missing script，须进 SDK 包再跑。

7. **satori 的两条铁律**：OG 图用 next/og（satori 内核）。其一，satori 只认宿主元素——`src/components/bots/bot-og-image.tsx:1` 顶部注释钉版 "satori renders plain `<img>`, next/image does not apply"；其二，app 路由禁 react-dom/server，lucide forwardRef 图标不能直接渲染，须 `expandIcon`（:45-55）用 `cloneElement` 递归展开成纯 svg 树。

8. **heredoc 漂移坑**：scripts/generate-contributors.sh:38-325 是 `python3 << 'PYTHON_SCRIPT'` 内嵌约 287 行 Python（rebuild-history.sh 同款）。shell 层几乎无函数可分析，逻辑全在 heredoc 体里；且 heredoc 内容更新时**外部行号锚整体漂移**——给这两个脚本写锚必须连定界符一起核对，跨版本复用旧锚必坏。

**附：图谱层数据的两处计数漂移**（引用层描述前先核实）：L03 描述称 "35 模型 + 75 迁移"，实测 schema.prisma 为 33 model + 12 enum、migrations 目录 40 个——LLM 生成的层 summary 数字会漂，本档所有计数均以 grep/ls 现场重跑为准。

> 维护提示：本文锚基于 commit ba34d090；prompt-write.ts / teams.ts / prompt-form.tsx 三个千行级文件最易漂锚，引用前先 `grep -n` 复核。

