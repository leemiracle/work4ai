# 05 · DataStore proto 偏好——map 模拟 Set 的演化化石层

## 一、角色定位

偏好与同步游标的家在 `core/datastore`（读写逻辑）+ `core/datastore-proto`（schema 定义）两个模块：`user_preferences.proto` 定义唯一的 `UserPreferences` 消息（`user_preferences.proto:25`），`NiaPreferencesDataSource` 把 proto 暴露成 `Flow<UserData>`（领域模型），`OfflineFirstUserDataRepository`（第 03 篇）再包一层埋点。整个用户态——关注的话题/作者、书签、已读、主题品牌、深色模式、动态色、onboarding 完成度——全部塞在这**一个 proto 消息、一个 .pb 文件**里，没有分库。

这份 proto 同时是本仓最生动的**演化地层学样本**：字段 1 到 20 的编号间隙、六个 `deprecated_*` 字段、两个迁移标志位、一处 `reserved`，共同记录了两代格式迁移（int→string id、list→map 集合）的完整轨迹。读懂它就读懂了"proto 持久化如何做不破坏性演化"。

## 二、内部结构

### proto：三层年代地层

`UserPreferences` 消息（`user_preferences.proto:25-53`）按字段号可分三层：

**第一层·int id 时代（1-8）**：`deprecated_int_followed_topic_ids = 1`（L27）是元祖字段——id 曾是 int32；字段 2 被 `reserved 2`（L26）封墓，编号永不复用（proto 兼容性的铁律：删字段必须 reserved 防止后来者误占同号读到脏数据）；`has_done_int_to_string_id_migration = 8`（L32）是第一代迁移的完成标志。`topicChangeListVersion = 3`、`authorChangeListVersion = 4`、`newsResourceChangeListVersion = 6`（L28-30）是同步游标——`authorChangeListVersion` 至今仍在编号里占座，呼应 Room v12 删 authors 表之前的时代（第 04 篇）。

**第二层·string list 时代（9-12）**：`deprecated_followed_topic_ids = 9` 等 four 个 `repeated string`（L33-35）承接 int→string 迁移的产物；`has_done_list_to_map_migration = 12`（L36）是第二代迁移标志。

**第三层·map 现役（13-20）**：四个 `map<string, bool>`（L40-43，字段 13/14/15/20）+ 主题品牌 16 + 深色配置 17 + `should_hide_onboarding = 18` + `use_dynamic_color = 19`。map 模拟 Set 的理由官方注释写得很直白——"The bool has no meaning, but proto3 doesn't have a Set type so this is the closest we can get to a Set"（L38-39）。文件尾行 `// NEXT AVAILABLE ID: 21`（L52）是多人协作续字段的锚点。

两个枚举拆在独立文件 `dark_theme_config.proto`/`theme_brand.proto`（同目录，`user_preferences.proto:19-20` import），`option java_multiple_files = true`（L23）让每个消息生成独立的 Java 类。

### Serializer：三行有效代码的契约

`UserPreferencesSerializer`（`UserPreferencesSerializer.kt:29`）是 DataStore 与 proto 的桥：`defaultValue = UserPreferences.getDefaultInstance()`（L30，首启空消息）、`readFrom` 就是 `parseFrom` 但把 `InvalidProtocolBufferException` 转成 `CorruptionException`（L36-37，让 DataStore 走损坏处理流程而非崩溃）、`writeTo` 直写（L40-43）。两处注释强调 DataStore 已保证 IO 在后台线程（L34/L41）——序列化器不需要自己切线程。

### 两代 DataMigration：一次性演进器

`IntToStringIdsMigration`（`IntToStringIdsMigration.kt:22`）示范 DataStore 的 `DataMigration<UserPreferences>` 三件套：`shouldMigrate` 看标志位（L51-52 的 `!hasDoneIntToStringIdMigration`）、`migrate` 用 proto 的 `copy {}` DSL 把 int 列表 `map(Int::toString)`（L34）搬进 string 列表后清空旧字段并落标志（L51-53）、`cleanUp` 为空。`ListToMapMigration`（`ListToMapMigration.kt:24`）同构，把三个 `repeated string` 经 `associateWith { true }`（L33 等）转成 map 键集。

**关键甄别（源码 grep 实证）**：`DataStoreModule` 的 `migrations = listOf(IntToStringIdsMigration)`（`DataStoreModule.kt:49-51`）——**ListToMapMigration 目前不在生产 DI 里**，全仓除自身定义与 `ListToMapMigrationTest` 外零消费者。它作为教学样本与测试资产留存，字段 12 的标志位则永久躺在 proto 里。同理字段 8 的标志由 Int 迁移消费。读代码时别假设"两个迁移都会跑"。

### NiaPreferencesDataSource：同步游标读写

`NiaPreferencesDataSource`（`NiaPreferencesDataSource.kt:29`）是唯一被仓库层触碰的门面：`val userData = userPreferences.data`（L32）是冷流入口。同步游标两方法直接服务第 03 篇的 `changeListSync`：`getChangeListVersions()` 从 proto 三字段拼出 `ChangeListVersions`（L157-164，缺省回 `ChangeListVersions()`）；`updateChangeListVersion` 在 `dataStore.edit {}` 里先重建当前值、应用 update lambda、再写回字段（L169-180）——**读改写三步在 edit 的事务里完成**，DataStore 的单线程写模型保证无竞态。

## 三、外部连接

- **core/data**：`OfflineFirstUserDataRepository.userData` 直通 L32 的流；九个 set 方法经 DataSource 的 `setShouldHideOnboarding` 等落到 proto 字段；`Synchronizer` 的版本读写（`SyncUtilities.kt:29-31`）实现在 DataSource L157/L169；
- **core/datastore-proto ← wire 编译**：`core/datastore/build.gradle.kts` 引 proto 模块产物，生成代码的包名由 proto 的 `java_package`（L22）指定——**proto 模块零 Kotlin 源码，纯 schema**；
- **core/model**：`UserPreferences → UserData` 的领域映射（`SerializableStringSets` 转换）在 DataSource 内完成，`UserDataRepository` 接口只认领域类型；
- **测试面**：`UserPreferencesSerializerTest`（损坏流→CorruptionException）、`IntToStringIdsMigrationTest`、`ListToMapMigrationTest`（`core/datastore/src/test/`）——迁移逻辑有独立测试，即便 ListToMap 已退役其测试仍守护着这段历史代码的正确性。

## 四、数据流

读取：`NiaPreferencesDataSource.userData`（L32）订阅 DataStore 文件 → DataStore 启动时先跑 migrations 链（当前仅 Int 迁移）→ `readFrom` 反序列化 → 每次 `edit` 后新值沿 Flow 重发 → `CompositeUserNewsResourceRepository`（第 02 篇）combine 出 `UserNewsResource`。写入（以关注话题为例）：UI 事件 → `setTopicIdFollowed` → DataSource 的 `dataStore.edit { it.setFollowedTopicIdsPreference(...) }`——map 里 put/remove 键 → DataStore 单线程串行落盘 → 读流扇出。同步游标：`changeListSync` 完成一批（第 03 篇 `SyncUtilities.kt:100-103`）→ `updateChangeListVersion` 事务内推进 `topicChangeListVersion` 等字段 → 下次 `getChangeListVersions` 从新值续拉。

## 五、设计决策

1. **map<string,bool> 而非 repeated string**：map 键天然去重、查询 O(1)、增删是键级操作；repeated 要整列表读改写。代价是 proto3 没有 Set 的类型表达——注释（L38-39）承认这是语言限制下的近似；
2. **不删字段、只 deprecate + reserved**：六代字段全保留（编号 1-11），读旧数据不丢；`reserved 2`（L26）防编号复用——与 Room 侧"schema 快照冻结历史"（第 04 篇）殊途同归，但 proto 用字段编号纪律而非版本化文件；
3. **迁移用标志位而非版本号**：`has_done_*` 两个 bool（L32/L36）各自守一代迁移，`shouldMigrate` O(1) 判断——比全局 schema version 轻量，适合"一次性、单向、幂等"的格式演进；
4. **单文件单消息**：所有用户态挤在一个 UserPreferences 里，虽"上帝消息"但换来**事务一致性**——`edit {}` 里可以原子地同时改关注集与游标；拆多消息就要跨文件协调；
5. **Serializer 无状态可注入**：`@Inject constructor()` 空构造（`UserPreferencesSerializer.kt:29`）使其可直接进 DataStoreModule 的工厂（`DataStoreModule.kt:45`），测试中也能 new 出来喂损坏流。

## 六、新人提示

- **加偏好字段三步**：proto 尾部按 `NEXT AVAILABLE ID`（L52）取号（现在是 21）→ 加字段后**同步把注释改成 22** → DataSource 加 set 方法与 UserData 领域字段。永远不复用编号、不删旧字段。
- 想加"集合型"偏好直接抄字段 13-15 的 `map<string, bool>` 模式；读侧 `mapKeys { it.key }` 即得 Set。
- **别给 ListToMapMigration 加回 DI**：它退役是既成事实（上游某版本移除），除非有明确需求重跑格式迁移；同理 `deprecated_*` 字段（L27/L31-35）是只读化石，新代码禁写。
- 排查"偏好丢失"先看两处：proto 是否被新字段写入挤压（不该发生，编号制保证）与 `CorruptionException` 路径（`UserPreferencesSerializer.kt:37`——DataStore 默认损坏即抛，本仓未配 `corruptionHandler`，损坏文件会导致读取失败，这是有意的保守选择）；
- 学习顺序：`user_preferences.proto`（5 分钟读完 53 行，字段号即历史）→ `UserPreferencesSerializer` → `IntToStringIdsMigration`（现役范本）→ `NiaPreferencesDataSource`（L157-180 的游标事务）→ 对照第 04 篇看两种持久化的演化纪律差异。
