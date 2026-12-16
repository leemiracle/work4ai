# 03 · offline-first 数据层——Repository 家族与 changeListSync 同步引擎

## 一、角色定位

`core/data` 是全仓的领域数据层：向上给 feature 暴露 `Flow`（状态式读取）与 `suspend`（一次性写入），向下把 Room（`core/database`）、DataStore（`core/datastore`）、网络（`core/network`）三个源粘成整体。它的核心信条写在类注释里——"Reads are exclusively from local storage to support offline access"（`OfflineFirstTopicsRepository.kt:34-36`）：**读永远走本地库，网络只参与后台同步**。UI 永远不直连网络，飞行模式下应用照常可读，这是"OfflineFirst"命名的全部含义。

家族结构是"三接口三实现一引擎"：`TopicsRepository`/`NewsRepository`/`UserDataRepository` 三个接口 + `OfflineFirstTopicsRepository`/`OfflineFirstNewsRepository`/`OfflineFirstUserDataRepository` 三个实现（Hilt 绑定集中在 `DataModule.kt:42-54` 的三条 `@Binds`）+ `SyncUtilities.kt` 的 `changeListSync` 扩展函数引擎。注意第 02 篇的甄别在此延续：`UserNewsResourceRepository` 的实现是 Composite（`UserNewsResourceRepositoryModule.kt:29-32`），**不在 DataModule 的 OfflineFirst 三绑定之列**。

## 二、内部结构

### OfflineFirstTopicsRepository：最小样板

Topics 仓库（`OfflineFirstTopicsRepository.kt:37-40`）是理解整个模式的最小样本，全类 30 行：构造注入 `TopicDao` + `NiaNetworkDataSource`；`getTopics()` = `topicDao.getTopicEntities().map { it.map(TopicEntity::asExternalModel) }`（L42-44）——DAO 的 Flow 直通，实体到领域模型的映射在最后一步；同步 `syncWith`（L49-65）把五个回调交给 `changeListSync`：版本读 `ChangeListVersions::topicVersion`、变更列表拉取 `network.getTopicChangeList(after)`、版本写回、删除器 `topicDao::deleteTopics`、更新器批量拉详情后 `upsertTopics`。**类名里的 "internal"（L37）保证实现不外泄，feature 只认接口。**

### OfflineFirstNewsRepository：全功能形态

News 仓库（`OfflineFirstNewsRepository.kt:48-54`）展示了完整形态，注入五依赖（偏好源/两个 DAO/网络/通知器）。三处细节值得精读：

1. **查询桥接**（L56-64）：`NewsResourceQuery(filterTopicIds, filterNewsIds)` 是可空集合，而 Room 查询需要布尔开关——`useFilterTopicIds = query.filterTopicIds != null` 把"null=不过滤"翻译成 SQL 参数，这一层协议转换固定在仓库层做；
2. **首同步降级**（L71 `isFirstSync = currentVersion <= 0`；L96-100）：首次拉全量新闻时把所有 id 一键 `setNewsResourcesViewed(changedIds, true)`——官方注释明说"否则历史新闻会淹没用户"，冷启动体验的隐藏规则藏在数据层；
3. **批量与外键顺序**（L40-42 `SYNC_BATCH_SIZE = 40` 序列化成本启发式；L103-125）：变更 id 按 40 一批拉详情，写库顺序被注释钉死——"Order of invocation matters to satisfy id and foreign key constraints!"（L106）：先 `topicDao.insertOrIgnoreTopics` 插 topic 壳（L108-113），再 upsert 新闻本体（L114-118），最后插新闻-话题交叉引用（L119-124）。顺序一错就是外键违约崩溃。

同步尾部（L127-142）是通知联动：已完成 onboarding 的用户，对比同步前查出的"已存在的受影响 id"（L83-94）与新入库集合的差集，只对**新增**的已关注主题新闻发通知（L137-141 `notifier.postNewsNotifications`）。

### OfflineFirstUserDataRepository：写路径与埋点

UserData 仓库（`OfflineFirstUserDataRepository.kt:33-34`）最薄：`userData` 流直通 `niaPreferencesDataSource.userData`，九个 set 方法全部"写偏好 + 打埋点"二连（如 L40-43 `setTopicIdFollowed` 里 `logTopicFollowToggled`）。唯一例外是 `setFollowedTopicIds`（L36-38）标了 `@VisibleForTesting`——批量版本只给 onboarding 测试用，不打点。

### changeListSync：五参数同步引擎

`SyncUtilities.kt` 是数据层的灵魂。`Synchronizer`（L28-37）持有全局 `ChangeListVersions`（各模型的最后同步版本号）并提供语法糖 `Syncable.sync()`（L36）；`Syncable`（L43-49）是仓库实现的第二个接口，契约注释要求**同步不得并发，由 Synchronizer 实现方保证**（L40-42，实际实现是 sync/work 的 WorkManager 串行链）。

`changeListSync`（L79-104）把同步固化为五步流水：读当前版本（L87）→ 拉 change list（L88，注释类比 git fetch）→ `partition(NetworkChangeList::isDelete)` 分出删除/更新（L91）→ 先删后更（L94/L97，类比 git pull）→ 用 change list 最后一条的版本推进游标（L100-103，类比更新 HEAD）。整个函数包在 `suspendRunCatching`（L55-66）里，且**显式透传 `CancellationException`**（L57-58）——结构化并发下把取消当失败吞掉是经典 bug，这里正面防了。任何一步抛错返回 false，版本游标不动，下次重拉——**幂等是靠"版本推进放最后"这一行次序保证的**。

## 三、外部连接

- **core/database**：三个 DAO（`TopicDao`/`NewsResourceDao`）与实体映射扩展（`asEntity`/`asExternalModel`/`topicEntityShells`/`topicCrossReferences`，见 `OfflineFirstNewsRepository.kt:21-28` 的 import 面）——网络模型→实体→领域模型的两级映射都在 core/data 的 `model/` 转换层；
- **core/datastore**：`NiaPreferencesDataSource`（用户偏好读写）+ `ChangeListVersions`（同步游标本身也存 DataStore）；
- **core/network**：`NiaNetworkDataSource` 接口——demo/prod 双源集在第 06 篇展开，数据层只认这个抽象；
- **sync/work**：`Synchronizer` 的真实实现与八个子同步的编排（`Syncable.sync()` 的调用方），`SyncEngine`/Work 侧见仓内 sync 模块；
- **core/analytics + core/notifications**：写埋点与新闻通知；
- **core/data-test**：`TestDataModule` 用 `@TestInstallIn(replaces = [DataModule::class])`（`TestDataModule.kt:38-41`）**整模块替换**生产绑定——这是 Hilt 测试替换的标准姿势，七个 `@Binds` 全指向 Fake 实现（L43-74）。

## 四、数据流

以一次后台新闻同步为例：WorkManager 触发 → `Synchronizer.sync()` 进入 `OfflineFirstNewsRepository.syncWith`（`OfflineFirstNewsRepository.kt:66`）→ `changeListSync` 读 DataStore 里的 `newsResourceVersion` → 网络 `getNewsResourceChangeList(after)` 返回增量 → 删除分片直删库 → 更新分片按 40 一批：拉详情、按外键顺序三连写（L108-124）→ 首同步标记已读、增量通知 → 版本游标推进落 DataStore。与此同时**读路径零参与**：Room 的 `InvalidationTracker` 检测到表变更，`getNewsResources` 的 Flow 自动重发 → `CompositeUserNewsResourceRepository`（第 02 篇）combine 重算 → 各 feature 的 `feedState` 更新。**同步写库与 UI 刷新之间没有任何显式调用，全靠 Flow 的响应式传播**——这是本仓"数据流即架构"的根基。

## 五、设计决策

1. **SSOT 单一事实源**：Room 是新闻/话题的 SSOT，DataStore 是偏好与同步游标的 SSOT，网络只是临时输入。所有仓库都"读本地、写本地、同步拉网络"，没有旁路。
2. **change list 而非全量拉取**：服务端为每个模型维护 change list（id+版本+isDelete），客户端只拉 `after=version` 的增量——注释里的 git fetch/pull/HEAD 三段类比（`SyncUtilities.kt:86/96/99`）就是设计意图的自白。删除也是数据（L91），避免墓碑表。
3. **引擎与策略分离**：`changeListSync` 管流程控制与错误语义，仓库只提供五个纯回调——Topics 30 行、News 100 行都嵌进同一引擎，新增可同步模型零引擎改动。
4. **测试假实现的模块级替换**：`core/data-test` 不是单测目录而是**独立 Gradle 模块**（main 源集），`FakeNewsRepository`（`FakeNewsRepository.kt:39-42`）从 demo JSON 资产读数据、内存过滤（L49-65 那段 `listOfNotNull(true, ...).all(true::equals)` 的纯 Kotlin 过滤逻辑）、`syncWith` 直接返回 true（L68）——供 app 的 demo/instrumented 变体整机替换数据层，与 `core/testing` 模块的 `TestNewsRepository`（给单测、内联数据）分工不同。**两套假实现族并存是刻意设计：data-test=换引擎跑真 UI，testing=喂已知数据测逻辑**。
5. **SYNC_BATCH_SIZE=40 的注释纪律**（L40-42）：连"40"这个魔法数都留了启发式理由（客户端/服务端序列化成本）——本仓常量的可追溯性标准。

## 六、新人提示

- **读序推荐**：`SyncUtilities.kt`（引擎）→ `OfflineFirstTopicsRepository`（最小实现）→ `OfflineFirstNewsRepository`（全功能）→ `DataModule`（绑定面）→ `TestDataModule`（替换机制）。两个仓库测试（`OfflineFirstTopicsRepositoryTest`/`OfflineFirstNewsRepositoryTest`）演示了用 in-memory Room + fake 网络测同步的标准打法。
- 加一个可同步模型 checklist：接口加 `Syncable`、实现给 `syncWith` 五回调、DataStore 的 `ChangeListVersions` 加版本字段（proto，第 05 篇）、`DataModule` 加 `@Binds`、sync/work 编排链挂上。
- 改写库顺序前先看 `OfflineFirstNewsRepository.kt:106` 的注释——topic 壳→新闻→交叉引用的次序是外键约束的硬要求。
- 排查"通知没发/发重"先看 L83-94 的差集逻辑：未完成 onboarding 一律不发（L92-93 注释点明），已存在 id 会被从新增集合减掉（L132）。
- 图谱 `tested_by` 边显示本层测试密度最高的四个文件正是三个 OfflineFirst 仓库 + SyncUtilities 的消费方；而 `imports` 边显示 `OfflineFirstNewsRepository` 是 core/data 内依赖面最宽的节点（横跨 database/datastore/network/notifications/analytics 五包）——改它影响面最大，改前跑全模块测试。
