# 04 · 数据种子链：AppDatabase.kt + SeedDatabaseWorker.kt

## 角色定位
这一对文件回答"App 首次启动时 12 株植物的初始数据从哪来"：`data/AppDatabase.kt`（71 行）是 Room 数据库单例，在 onCreate 回调里把灌数任务委托给 WorkManager；`workers/SeedDatabaseWorker.kt`（64 行）是 CoroutineWorker，流式解析 assets/plants.json 后幂等入库。它们合起来是 Google 官方"Room + WorkManager 协作预热数据"的教学范本，被无数 App 抄过。

## 内部结构
AppDatabase：`:36` `@Database(entities = [GardenPlanting::class, Plant::class], version = 1, exportSchema = false)` 声明双实体单版本；`:37` `@TypeConverters(Converters::class)`（Calendar↔Long）；`:39-40` 两个抽象 DAO accessor；`:45-51` `getInstance` 双检锁单例（`@Volatile instance` + `synchronized`）；`:55-69` `buildDatabase` 用 `Room.databaseBuilder` + `addCallback`：`onCreate(db)` 里 `:61-63` `OneTimeWorkRequestBuilder<SeedDatabaseWorker>().setInputData(workDataOf(KEY_FILENAME to PLANT_DATA_FILENAME)).build()`。Worker：`:35` `doWork` 包 `withContext(Dispatchers.IO)`；`:37` 读 `inputData.getString(KEY_FILENAME)`；`:39-49` `assets.open(filename)` 双层 use 开流，`:40-42` Gson `JsonReader` + `TypeToken<List<Plant>>` 流式反序列化；`:44-45` `AppDatabase.getInstance().plantDao().upsertAll(plantList)`；异常兜底 `:54-57` Log.e + `Result.failure()`。常量 `:62` `KEY_FILENAME = "PLANT_DATA_FILENAME"`。

## 外部连接
AppDatabase 的 `onCreate` 回调是链路起点，但触发源是首次 `getInstance` 调用（来自 Repository 层的首次 DAO 访问）。Worker 反向依赖 AppDatabase 拿 DAO——循环依赖刻意为之：库建好才有 Worker，Worker 只在库已存在时跑。常量链：`utilities/Constants.kt:22-23` `DATABASE_NAME = "sunflower-db"` / `PLANT_DATA_FILENAME = "plants.json"` 把库名与文件名钉在一处。数据文件 `assets/plants.json`（12 株植物，ASSETS_LICENSE 声明内容来源）；`androidTest/assets/plants.json` 有逐字节相同副本供 instrumentation 测试独立灌数。测试侧 `SeedDatabaseWorkerTest.kt`（注意：内部类名实为 RefreshMainDataWorkTest，与文件名不一致）验证注入结果。

## 数据流
首启序列：Repository 首次访问 → `getInstance` → buildDatabase（此时只是配置，未建库）→ 首个查询触发 SQLite 建库 → `onCreate` 回调在 SQLite 线程触发 → `WorkManager.enqueue`（立即返回，不阻塞）→ WorkManager 调度 Worker → `Dispatchers.IO` 读 assets → Gson 流式解析（JsonReader 逐 token 读，不整串载入内存）→ `upsertAll`（PlantDao.kt:39，@Upsert 语义：存在则更新）→ Flow 查询自动推新数据到 UI。重装/清数据场景同链路重跑；版本升级不走此链（version 仍为 1，无 Migration）。

## 设计决策
1. **为什么不直接在回调里插数据？** Room 回调运行在建库事务的 SQLite 线程，回调里直接 `getInstance().plantDao()` 写库会死锁/重入；官方解法是回调里只 enqueue WorkManager，把真正的写挪到受管后台线程——"建库"与"灌数"解耦。
2. **为什么用 Gson 而不是 Moshi？** 仓内网络层已用 Moshi，这里却用 Gson——历史层积：Worker 是 2018 年代码（版权头），网络层是 2020 后引入 Moshi；教学仓不为一致性重写稳定代码。
3. **流式 JsonReader**：12 株植物本可一把梭 `readText()`，选流式是给大数据集示范可扩展姿势。
4. **upsertAll 而非 insert**：幂等——Worker 理论上可能重跑（WorkManager 重试语义），upsert 保证不撞唯一约束。

## 新人提示
改初始数据只需编辑 assets/plants.json（字段对齐 `Plant` 实体：plantId/name/description/growZoneNumber/wateringInterval/imageUrl），已装设备不会自动重灌（onCreate 只在建库时触发）——测试要卸载重装或清 App 数据。想加第二个 Worker 记得复用 `workDataOf(KEY_FILENAME to ...)` 输入协议。exportSchema=false 意味着没有 schema JSON 快照，升级 Room 版本做 Migration 时建议先打开它。日志过滤 TAG `SeedDatabaseWorker` 可观察失败原因（最常见：json 字段与实体不匹配抛 JsonSyntaxException）。
