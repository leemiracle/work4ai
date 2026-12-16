# 08 Bot 团队与分类器：幂等 upsert、五级择优与 seed 契约

## 一、角色定位

bots/ 与 classifiers/ 两个 lib 目录（约 4,850 行）是平台两类结构化内容的领域层：Bot 是"可安装的 agent 定义"（7 平台，schema.ts :3），BotTeam 是多 bot 协作编队（上限 12 员，team-schema.ts :3），Classifier 是"决策器"提示词（Prompt 表 CLASSIFIER 型 + 独立 ClassifierChain 表）。本篇四条主线：`upsertOwnTeam` 幂等 diff 写入（teams.ts）、`findBotBySlug` 五级择优（index.ts）、classifier 写路径链完整性 409 防护（write.ts）、curated 目录 SQL seed 链（seed-sql.ts）。

## 二、内部结构

**diffTeam 与幂等 upsert**（teams.ts，899 行）。写入侧的核心约定是"字段比较走归一化投影"：`comparable()`（:833-842）把 team 压成 title/description/category/排序去重 tags/members 三元组/links 三元组，`diffTeam`（:845-859）对每个 key 做 `JSON.stringify` 严格比较，返回差异字段名数组。`upsertOwnTeam`（:865-899）据此三分支：找不到且带 id → 404（:870）；`changedFields.length === 0` → **action "unchanged"，零写入**（:890）——同一 payload 重复提交是真幂等；有差异 → `updateTeam` 返回 "updated"，新建则走 `createTeam` 返回 "created"。输入语义刻意三态：`OwnTeamInput`（:815-829）里 description/categoryId/tagIds/links 的 `undefined` 表示"保留库存值"、`null/""` 才是清空（合并逻辑 :874-886），成员的 per-member description 同样处理（:879-882）。`findOwnTeam`（:793-813）三级定位：id 精确 → slug → 大小写不敏感 title（取最老 :808）。`createTeam`（:712-748）有 slug 竞态重试：`uniqueTeamSlug`（:606-617，`base-2` 递增编号）算完到落库之间可能撞车，靠捕获 P2002 + meta 含 "slug"（`isSlugConflict` :708-710）最多重试 2 次（:744）。读侧 `toTeamView`（:176-203）按 viewer 过滤成员并连带过滤 links（:184/:201）——**私有 bot 不会以"半残链接"形式泄漏**。

**findBotBySlug 五级择优**（index.ts :302-320）。slug 非唯一（与 Prompt 共表），同名时排序链决定谁代表 slug：`isPrivate asc → isUnlisted asc → votes._count desc → createdAt desc → id asc`（:310-315）——公开压私有、列表内压隐藏、票高者胜、新者胜、id 兜底保证确定性。配套 `extractBotId`（:323-326）切 `abc123_some-slug` 的 id 前缀，`botSlugFromParam`（:290-295）用 `RESERVED_BOT_SEGMENTS`（:283）挡静态段。渲染出口三件套：`botToMarkdown`（:491-504）、`botToSkill`（:507-516，`hermes skills install` 可装）、`setupCommands`（:402-428）给 OPENCLAW/HERMES 生成 CLI 等价命令。

**classifier 链 409 防护**（classifiers/write.ts，120 行）。`checkClassifierWrite`（:35-94）是 create/update/change request/approve 四处共享的守门员：先验 title 长度（:42-44）与 `validateClassifierDefinition`（:47）；再查**引用该 classifier 的链**（:53-61）——若想转私有而链在用，直接 409 `classifier_in_chain` "Classifiers used by a chain must stay public"（:63-69）；若改的是 outcomes/slugs，则**把新定义代入重建整条链再跑 `validateChain`**（:79-85），任何一步断裂都 409。这个 409 在 prompt-write.ts :485 统一映射：`problem.error === "classifier_in_chain" ? 409 : 400`。slug 分配 `allocateClassifierSlug`（:97-109）：slugify 截 60 字符，20 次尝试里前 5 次用 `base-2..base-5` 递增、之后改用随机 5 字符尾巴（:100），且同时避开 prompt 与 chain 两张表的占用（:102-105）和 `RESERVED_SLUGS`。缓存失效 `revalidateClassifiers`（:112-120）逐 tag try/catch——**已提交的写不能被 revalidate 失败连坐**（注释 :111）。

**CHANGE/seed 链**（prisma/classifiers/）。curated 目录规模：**71 个 classifier**（核心 12 + 9 个域文件 59 个：agents 4/billing 6/commerce 9/documents 5/education 5/engineering 11/it-operations 10/logistics 5/research 4）、**16 条 chain**（核心 4 + 域 12）、16 个 source、13 个 category（categories.ts :4-18）。seed 双通道同源：`buildClassifierSeedStatements`（seed-sql.ts :124-306）既被本地 `db:seed:classifiers` 执行，也被 `generate-classifier-sql.ts` 写成生产工件包（00-preflight/01-migration/02-record-migration/03-seed/04-verify + SHA256SUMS + manifest，:3-17）。SQL 结构：五张 `ON COMMIT DROP` 临时表（:131-142）→ `$classifier_seed$` DO 块**前置五查**（作者存在 :148-150；fixture slug 被 prompt 占 :152-156；curated id 类型/slug 不符 :158-163；chain slug 冲突/互串 :165-181，任一 RAISE 即全事务回滚）→ 五类行全部 `INSERT ... ON CONFLICT DO NOTHING`（insert-only，:185-267），pairings/steps **只给本次新建行插**（:230 的 new_prompts 子查询，管理员删过的关联不被重跑复活）→ 后置四验（:269-303，含 `generate_series` 步数对账 :296-301）。curated id 固定前缀 `classifier-<slug>`/`chain-<slug>`（schema.ts :22-30），`toClassifierRecord` 据此打 curated 标（store.ts :63）。

## 三、外部连接

- teams.ts 的写路径被四路复用：REST API（`/api/bots/teams`）、MCP 工具（lib/mcp/tools/teams.ts）、团队表单、以及下一篇的 change request 审批（`updateTeam` 的 `afterWrite` 钩子 :758-762 专为审批同事务标记设计）。
- `checkTeamInput`（:632-649）串起 team-schema 的 `teamLinkIssues`、`findInvalidTeamBots`（:582-603，非 ADMIN 只能加公开/自己的/已在队的 bot）与 category/tag 存在性。
- classifier 读侧 store.ts：目录整体 `unstable_cache` 双 tag `["classifiers","prompts"]` + revalidate 300（:153-157），链上任何 step 的 classifier 私有/删除即整链判 null（:83-90）——读侧与写侧 409 防护同构。
- `recordTeamVersion`（:693-706）每次写后快照入 BotTeamVersion，喂给下一篇的版本回放。

## 四、数据流

**团队 upsert 流**（MCP/表单同构）：BotTeamInput → `findOwnTeam` 定位 → 缺省字段回填 → `diffTeam` → unchanged（终止）/ updateTeam（事务内 deleteMany+createMany 重建 :777-780 + recordTeamVersion）/ createTeam（slug 竞态重试）。**classifier 写流**：字段 → `checkClassifierWrite` → 落库（content 由 `formatClassifierDefinition` 派生，write.ts :27-29）→ `revalidateClassifiers`。**seed 流**：fixtures → `prepareClassifierCatalog` 全量校验（:75-112，含 config round-trip :89-93）→ 语句序列 → 单事务（五查 → insert-only → 四验）。

## 五、设计决策

- **幂等靠 diff 而非自然键**：upsertOwnTeam 不依赖 slug 唯一性，靠内容投影判 unchanged——agent/MCP 重复调用的 UX 前提。
- **undefined/null 双态合并**：精确表达"没提=保留"，代价是每字段两层回填（:874-886），新人最易踩。
- **409 防护放领域层**：四处入口共享同一守门员，审批侧在 prompts/[id]/changes/[changeId]/route.ts :152 再调一次——双保险。
- **seed 的 insert-only + 前后置双查**："重跑安全"做进 SQL 契约（:5-17 六条 Guarantees）而非运维纪律；ON CONFLICT DO NOTHING 保证用户编辑过的 curated 行不被覆盖。
- **五级择优是产品语义**：公开/未隐藏优先保证 slug URL 永指向"最适合展示的那个"。

## 六、新人提示

1. 给团队加字段：team-schema（zod）→ `comparable`（:833）→ `teamSnapshotTexts/Items`（team-snapshot.ts）→ seed 无关但 CHANGE diff 要跟上，四处漏一即出现"改了但 diff 说不变"。
2. 调试"为什么我的 classifier 改不了"：先查 `classifier_in_chain`——409 details 里直接给了断链 slug 列表（write.ts :67）。
3. `npm run db:seed:classifiers` 重复跑是安全的（insert-only），但**不会更新**已存在的 curated 行——改 fixture 后要看到效果得先删行或换 slug。
4. findBotBySlug 的 orderBy 改动会改变同名 slug 的归主，属于产品行为变更，需过全量测试（tests 里有 slug 归主用例）。
5. 数字口径：说"平台有 N 个分类器"要区分 fixture（71）与库里实际数（seed 只插不改，删过就少于 71）。
