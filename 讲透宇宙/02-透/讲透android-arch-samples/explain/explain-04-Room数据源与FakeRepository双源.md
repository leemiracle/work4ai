# explain-04 · Room 数据源与 FakeRepository 双源体系

## 一、角色定位

`data/source/` 是仓里的"数据双城"：本地城是 Room（`LocalTask`/`TaskDao`/`ToDoDatabase`），远端城是假想网络（`TaskNetworkDataSource`），`DefaultTaskRepository` 编排两城——UI 永远只看本地，远端数据必须先落库再上屏。`shared-test` 另有三替身（FakeTaskRepository/FakeTaskDao/FakeNetworkDataSource），让测试不碰磁盘与"网络"。生产/测试绑定只隔一个 `@TestInstallIn`（见 explain-03），业务代码零感知。

## 二、内部结构

**Room 侧**。`LocalTask` 是 data 层私有模型：`@Entity(tableName = "task")` + 主键共 4 字段（`data/source/local/LocalTask.kt:29-37`）；`ToDoDatabase` 单实体、`version = 1`、`exportSchema = false`（`data/source/local/ToDoDatabase.kt:27`，注释自曝生产应开 schema 导出）。`TaskDao` 共 **10 个方法**（实测清点，勘误见第五节）：观察族 `observeAll`/`observeById` 返回 `Flow`（`TaskDao.kt:35-36`）；一次性族 `getAll`/`getById`；写族两个 `@Upsert`（`TaskDao.kt:69-78`，存在即替换）；`updateCompleted` 单列 UPDATE（L86-87）；删除族 `deleteById`/`deleteAll`/`deleteCompleted` 三条 @Query（L94-109）。

**假远端**。`TaskNetworkDataSource` 用内存 List 模拟 REST：`Mutex` 保读写线程安全（`data/source/network/TaskNetworkDataSource.kt:27`），种子恰 2 条——比萨斜塔（id="PISA"）与塔科马大桥（id="TACOMA"）两个工程翻车梗（L28-39）；`loadTasks`/`saveTasks` 各 `delay(SERVICE_LATENCY_IN_MILLIS)`（L41-49），常量 2000L（L52），`saveTasks` 整表替换非合并。

**测试三替身**。`FakeTaskRepository`：单 `MutableStateFlow<LinkedHashMap<String, Task>>`（`shared-test/.../data/FakeTaskRepository.kt:36-37`）当存储，LinkedHashMap 保插入序；`shouldThrowError` 开关（L34）让 `getTask`/`getTasks` 抛"Test exception"（L76-77），专测错误分支；`refresh()` 是空函数。`FakeTaskDao`：8 个方法真实现（MutableMap），但 `observeAll`/`observeById` 直接 `TODO("Not implemented")`（`shared-test/.../FakeTaskDao.kt:72-78`）。`FakeNetworkDataSource`：`tasks` 可空，null 即"远端不可用"，`loadTasks` 抛异常（`shared-test/.../FakeNetworkDataSource.kt:22`）。

## 三、外部连接

`ModelMappingExt.kt` 是三模型翻译官：外部 `Task` ↔ `LocalTask` 字段一一对应；`NetworkTask` 自有形状——`shortDescription` 代 description、`status: TaskStatus` 枚举代 Boolean、带可选 `priority`（`data/source/network/NetworkTask.kt:26-31`）；映射 `status == TaskStatus.COMPLETE` ↔ `isCompleted`（`data/ModelMappingExt.kt:62-67`）。向上，`DefaultTaskRepository` 被 `RepositoryModule` 绑定为 `TaskRepository` 唯一实现，四个 ViewModel 全消费。测试侧 `DefaultTaskRepositoryTest` 手动组装 `DefaultTaskRepository(FakeNetworkDataSource, FakeTaskDao, dispatcher, scope)`（`app/src/test/.../DefaultTaskRepositoryTest.kt:61-64`）。

## 四、数据流

**写路径（先库后网，网失败静默）**：`createTask` 先 `localDataSource.upsert(task.toLocal())` 落库（`data/DefaultTaskRepository.kt:62`），紧跟 `saveTasksToNetwork()`（L63）——后者非 suspend，`scope.launch` 发完即返（L174），把全量本地数据推给远端，`catch (e: Exception)` 静默吞错（L181）。UI 写完立即可见，同步远端是后台尽力而为。

**读路径（缓存优先/SSoT）**：`getTasksStream()` 只订阅 `localDataSource.observeAll()`（`data/DefaultTaskRepository.kt:87`）——网络数据想上屏，必须先进 Room。

**刷新路径（网络全量覆盖）**：`refresh()` 三步：`loadTasks()` 拉远端 → `deleteAll()` 清库 → `upsertAll(remoteTasks.toLocal())` 灌入（`data/DefaultTaskRepository.kt:158-161`）。注释自评"one-way sync everything"粗糙。全删全灌意味着：远端 2 秒延迟期间新写的本地任务会被覆盖丢失——demo 取舍，生产勿学。

## 五、设计决策

- **SSoT（本地库唯一真源）**：读全走 Room，远端只是另一个写入者——"断网可用、秒开、响应式刷新"免费。
- **假远端故意带 2s 延迟与种子**：让每个新装 App 拉刷新都能肉眼看到 loading 态——教学设计而非偷懒。
- **Fake 分层对等**：Repository/Dao/NetworkDataSource 三层各有替身，按测试金字塔选粒度——VM 单测用 FakeTaskRepository，数据层单测用 FakeDao+FakeNet，Dao 集成测用真 Room in-memory（TaskDaoTest.kt:43 自建）。
- **FakeTaskDao 的 observe* 用 TODO()**：Kotlin `TODO()` 抛 NotImplementedError，语义即"该粒度不该被用到"，用错立刻炸——替身也要表达契约。

**勘误（与任务书冲突，以源码为准）**：任务书称"TaskDao 11 方法"，逐条清点实为 **10 个**——observeAll/observeById/getAll/getById/upsert/upsertAll/updateCompleted/deleteById/deleteAll/deleteCompleted，以 10 为准。

## 六、新人提示

1. 先看懂 `DefaultTaskRepository` 三路径（写/读/刷新）再读其他——它是全仓唯一真正"编排"的类，其余都是数据形状。
2. `@Upsert` 是 insert-or-replace 现代写法，老代码的 `@Insert(onConflict = REPLACE)` 可平迁。
3. 三替身放 `shared-test` 供 unit/androidTest 共用，新写 Fake 照此归位。
4. 给 FakeTaskDao 补 observe 可用 `MutableStateFlow` 映射，但先确认真需要在单测里测流。
5. `refresh()` 全删全灌在多设备并发下互相覆盖，真实项目应换按 id upsert 或 WorkManager 同步——仓内注释已自我提醒。
