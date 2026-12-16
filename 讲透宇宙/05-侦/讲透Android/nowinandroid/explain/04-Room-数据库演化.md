# 04 · Room 数据库演化——14 版 schema 与全自动迁移体系

## 一、角色定位

`core/database` 是 offline-first 架构的持久层：Room 库 + 六张表 + 五个 DAO，向上只被 `core/data` 的 OfflineFirst 仓库消费（第 03 篇），feature 层永远接触不到 SQL。本模块最特别的一点是它是**一部活的 schema 演化史**：`NiaDatabase` 当前 version = 14（`NiaDatabase.kt:45`），`core/database/schemas/com.google.samples.apps.nowinandroid.core.database.NiaDatabase/` 下整齐躺着 1.json 到 14.json 十四份**编译期自动导出的 schema 快照**——这个目录本身就是仓库历史（episodes 时代的遗留、FTS 搜索的引入、recentSearchQueries 的登场）的物质证据。

数据库不做手写 `Migration` 对象：十三条迁移全部走 `AutoMigration`（`NiaDatabase.kt:46-60`），只有三处需要 spec 纠偏（`DatabaseMigrations.kt`），是"能自动绝不手写"路线的官方示范。

## 二、内部结构

### NiaDatabase：一张表看清全部家当

`@Database` 声明（`NiaDatabase.kt:36-44`）登记六实体：`NewsResourceEntity`、`NewsResourceTopicCrossRef`（新闻-话题多对多关联表）、`NewsResourceFtsEntity`、`TopicEntity`、`TopicFtsEntity`、`RecentSearchQueryEntity`。`@TypeConverters(InstantConverter::class)`（L63-65）统一处理 `kotlinx.datetime.Instant` 的持久化。五个 DAO 出厂（L67-71：topicDao/newsResourceDao/topicFtsDao/newsResourceFtsDao/recentSearchQueryDao），类本身 `internal abstract`（L66）——实例化权在 Hilt 的 `DatabaseModule`，外界拿到的只是接口级 DAO。

### 十三条 AutoMigration：三代演化分期

用 schemas 目录的实体清单直接分期（每份 JSON 的 `database.entities` 字段实读）：

- **v1-v10 遗留期**：v10 还有七张表——`authors`、`episodes_authors`、`episodes`、`news_resources_authors`、`news_resources`、`news_resources_topics`、`topics`——Now in Android 的前身是 "Now in Android Podcast"，episode 三表是播客时代遗产；
- **v11 删 episodes**（10→11，spec = `Schema10to11`）：`@DeleteColumn(tableName = "news_resources", columnName = "episode_id")`（`DatabaseMigrations.kt:40-43`）+ `@DeleteTable.Entries` 删 `episodes_authors`/`episodes` 两表（L44-51）。表数 7→5；
- **v12 删关联表**（11→12，spec = `Schema11to12`）：再删 `news_resources_authors`/`authors`（L54-62）。表数 5→3，作者维度整体退役，只剩 新闻×话题 两个领域；
- **v13 加 FTS**（12→13，无 spec）：新增 `topicsFts`/`newsResourcesFts` 两张 FTS4 全文检索表。`TopicFtsEntity` 的声明是范本：`@Entity(tableName = "topicsFts")` + `@Fts4`（`TopicFtsEntity.kt:26-27`），字段是 topicId/name/shortDescription/longDescription 的平铺拷贝，配套 `TopicEntity.asFtsEntity()`（L43）做实体→FTS 行的显式转换——**FTS 表不是自动同步的，写入主表时必须由 DAO/仓库显式插 FTS 行**（`OfflineFirstNewsRepository` 的同步路径负责）；
- **v14 加 recentSearchQueries**（13→14，无 spec）：`RecentSearchQueryEntity`（`RecentSearchQueryEntity.kt:27-34`）极简两列——`query` 字符串直接当 `@PrimaryKey`，`queriedDate` 存 Instant。

三个 spec 为什么必须存在：Room 编译器对比相邻两版 schema 生成迁移 SQL 时，遇到**列改名/删表删列**无法区分"改名还是删了再加"——`Schema2to3` 的 `@RenameColumn(tableName = "topics", fromColumnName = "description", toColumnName = "shortDescription")`（`DatabaseMigrations.kt:33-38`）就是告诉编译器"这是改名，保数据"；同理 `@DeleteColumn`/`@DeleteTable` 显式确认删除意图。命名约定 `SchemaXtoY` 写在文件头注释（L26-29）。**除这三处，其余十条迁移（含加 FTS、加表）编译器全自动**。

### exportSchema 基线体系

`exportSchema = true`（`NiaDatabase.kt:61`）+ 构建约定 `schemaDirectory("$projectDir/schemas")`（`AndroidRoomConventionPlugin.kt:37-42`，注释明说 "This is required to enable Room auto migrations"）构成闭环：每次改实体编译时，Room KSP 处理器把当前 schema 导出为 `{version}.json` 并入仓。这些 JSON 的直接消费者是**编译器自己**——生成 10→11 的 AutoMigration 代码需要同时读 10.json 与 11.json 做结构 diff；同时它们也是行业标准做法中 `MigrationTestHelper` 的校验基线（按 JSON 建旧库、跑迁移、断言新结构一致）。需要如实指出：本仓 androidTest 目前只有 in-memory DAO 测试（`DatabaseTest.kt:36-38` 的 `Room.inMemoryDatabaseBuilder`），**没有专门的 MigrationTest 文件**——但十四份快照全在版本控制里，任何人任何时候补写迁移测试，历史每一步的结构基线都现成可用。

## 三、外部连接

- **core/data**：唯一上游。仓库层的 `asEntity`/`asExternalModel`/`topicEntityShells`/`topicCrossReferences` 转换全家消费本模块实体；同步写库顺序（第 03 篇 `OfflineFirstNewsRepository.kt:106` 注释）由本模块外键约束（`news_resources_topics` 引用两主表）决定；
- **搜索链**：`TopicFtsDao`/`NewsResourceFtsDao` + FTS 表服务 `SearchContentsRepository`（core/data 的 `DefaultSearchContentsRepository`，搜索建议的 LIKE→FTS 升级即 v13 的动因）；`RecentSearchQueryDao` 服务 `RecentSearchRepository`；
- **build-logic**：`AndroidRoomConventionPlugin`（`AndroidRoomConventionPlugin.kt:26`）统一 apply `androidx.room` + KSP，`room.generateKotlin = true`（L34）让生成代码用 Kotlin 而非 Java；core/database 的 `build.gradle.kts:20` 只有一行 `alias(libs.plugins.nowinandroid.android.room)`——**模块级零样板**；
- **InstantConverter**（`core/database/.../util/InstantConverter.kt`）：Instant↔Long 的双向转换器，被 `@TypeConverters` 挂在库级别，所有实体的 Instant 字段（publishDate/queriedDate）共用。

## 四、数据流

写路径（同步场景）：网络模型 `NetworkNewsResource` → `asEntity()` 变 `NewsResourceEntity` + `topicEntityShells()` 变 topic 壳 + `topicCrossReferences()` 变关联行 → 仓库按"壳→主→关联"三连写（外键安全）→ FTS 行由搜索索引链路另行维护。读路径：DAO 返回 `Flow<List<PopulatedNewsResource>>`（`@Transaction` @Relation 关联查询）→ `asExternalModel()` 出领域模型 → 仓库直通 UI。迁移路径（用户升级 App）：Room 打开旧版本库 → 按当前版本与 14 的差距依次执行 AutoMigration 链（例：v9 用户走 9→10→…→14 共五跳）→ 三处 spec 注入改名/删除指令 → 迁移完成才放行 DAO 访问。

## 五、设计决策

1. **AutoMigration 优先**：十三条全自动 + 三个 spec，零手写 SQL Migration——代价是 schemas 目录必须永远入仓且不可篡改（编译器依赖历史快照生成迁移，删掉 10.json 则 10→11 无法生成）；
2. **大刀阔斧的减法史**：v11/v12 两连删共砍四表一列，episodes 与 authors 两个完整领域在两个版本里退役——官方示范"参考应用也敢删遗产"，且全靠 `@DeleteTable.Entries` 声明式完成；
3. **FTS 用显式镜像而非触发器**：Room 的 FTS 表不自动跟随主表，`asFtsEntity()` 转换 + 仓库同步时写——多写一行代码换取写入路径的可预测（无隐藏触发器）；
4. **recentSearchQueries 以查询串为主键**（`RecentSearchQueryEntity.kt:31`）：同查询重搜 = 主键 upsert 覆盖 `queriedDate`，"最近搜索去重+置顶"两个需求一个主键全解决，无需自增 id；
5. **schema 演化与 proto 演化对照**（第 05 篇）：Room 侧靠版本化 JSON 快照，DataStore proto 侧靠 reserved 字段——两种持久化两套演化纪律，本仓都做成了教科书。

## 六、新人提示

- **加表/加列流程**：新实体进 `@Database` entities → version +1 → 追加 `AutoMigration(from = 14, to = 15)` → 编译一次让 schemas/15.json 生成 → `git add schemas`。**忘记提交 schema JSON 是新手最常见事故**（别人机器上编译直接失败）；
- **改列名/删列删表**：version +1 之外必须在 `DatabaseMigrations` 加 spec 类，并回 `NiaDatabase.kt` 的 AutoMigration 挂 `spec =` 参数——三处要同步改，漏一处编译器会报 ambiguous migration；
- **不要手改 schemas 目录的 JSON**：它们是编译器产物，修数据结构只能通过改实体类重新生成；
- 排查"迁移后数据丢失"先看 spec 类型：`@RenameColumn` 保数据、`@DeleteColumn/@DeleteTable` 真删——v10→v12 老用户 episodes 数据是有意清空的，不是 bug；
- 相关测试入口：DAO 行为测 `core/database/src/androidTest/.../TopicDaoTest.kt`、`NewsResourceDaoTest.kt`、`DatabaseTest.kt`（in-memory 基类）；想补迁移测试时以 schemas JSON 为基线用 `MigrationTestHelper` 起步，十四份历史快照就是现成的测试矩阵。
