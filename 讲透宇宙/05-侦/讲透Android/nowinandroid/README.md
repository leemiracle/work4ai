# 讲透 nowinandroid

> Google 官方现代 Android 参考应用 Now in Android 知识库。A 层清库队列产物（2026-11-20，kylin-fusion-search 会话认领，a-tier-queue DOING→DONE）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ 896 节点 / 2056 边 / 14 层 / 16 步 tour，双 validator 0 issues 0 warnings，fingerprints 489 文件基线@2982e63c（图谱在仓内 `.understand-anything/knowledge-graph.json`；28 批/706→489 裁剪文件） |
| ONBOARDING | ✅ 6330 不计空格字符 8 节 60 锚（writer 死于终压轮、全文已落盘采纳；主会话抽验 0 坏）`onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇合计 **~49000 字符 / 221 唯一锚**（组 1 六篇 worker 产 5289-6327 字符/11-29 锚；组 2 六篇 1308 墙后主会话亲笔 2096-3437 字符/7-21 锚；全量终验 bad=0）`explain/` |

## 仓库一句话

Google 官方现代 Android 最佳实践百科全书：**35 模块 Gradle 多模块架构**（app 壳+9 core+6 feature×api/impl+sync+build-logic+质量基建）——Kotlin+Compose+Hilt，offline-first 数据流，Navigation 3 导航，convention plugin 16 家族构建治理，自定义 lint 规则守护设计系统，Macrobenchmark+Baseline Profile 性能闭环。

## 勘误与甄别清单（源码级实证）

1. **AGENTS.md 写 "Jetpack Navigation 2"，源码已全面迁移 Navigation 3**（`androidx.navigation3.runtime` NavKey/NavDisplay/EntryProviderScope，每 feature 以 xxxEntry 扩展注册）——文档滞后实锤（b11+批 1-14 worker）。
2. **AGENT.md 与 AGENTS.md 逐字节相同**（diff 实证）——重复文件。
3. **UserNewsResourceRepository 的 Hilt 绑定实现=Composite 非 OfflineFirst**（批 1 初稿错、复核改）。
4. **scanner 对 Kotlin 全盲**：batchImportData 对全部 .kt 为空——手补 103 imports 边；**typesafe project accessors**（`projects.core.ui` 而非 `project(":core:ui")`，`settings.gradle.kts:47` featurePreview 开启）从 35 include 反建驼峰映射补 136 depends_on 边。
5. **demo/prod 双源集同 FQN**：SyncModule/FlavoredNetworkModule/Analytics/Notifications 同名 Hilt Module×2——变体互斥非依赖，imports 双目标互指 depends_on 已排除。
6. **interests impl 依赖最宽**（7 模块含 data-test+topic impl）：唯一直连兄弟 feature impl 的「聚合页」例外。
7. **JvmUnitTestDemoAssetManager.kt 无 package 声明**（默认包裸名 import 特例）。
8. **MainActivity 与 build-logic convention 同包**纯属巧合——同包 depends_on 加同模块约束。
9. **Room 14 版 schema 演化史**：v11 删 episodes 系/v12 删关联表/v13 加 FTS/v14 加 recentSearchQueries，与 DatabaseMigrations Schema2to3/10to11/11to12 逐版对应；exportSchema 基线 JSON 供 MigrationTestHelper。
10. **proto3 无 Set 类型**用 `map<string,bool>` 模拟（字段 13-15/20）；reserved 2 与 deprecated_int_followed_topic_ids 演化痕迹。
11. **Graph.kt=README 模块图生成器**：作者自注非最优（递归/每项目重算/配置期执行）单项目 <1ms 刻意不修（`Graph.kt:43-44`）。
12. **configureFlavors endLine 因默认参 lambda 被解析工具误判**手工校正 39-60——lambda 尾参是 Kotlin DSL 工具盲区。
13. **DesignSystemDetector 自定义 lint 强制设计系统**：`"MaterialTheme"→"NiaTheme"` 映射替换（`:78`）；ServiceLoader 注册独立 jar。
14. **Utils.kt/StartupBenchmark.kt 批界修正**（初分批 19→移批 20 避免跨批重复节点）。
15. **TestDispatchersModule @TestInstallIn replaces 生产调度器图**——图形整体替换优于逐点 mock。

## 语言盲区钉版（Kotlin/Gradle KTS 首次全量实证）

- **scanner 对 .kt/.kts 双全盲**（imports/depends_on 全靠手扫）：Kotlin 包前缀 `com.google.samples.apps.nowinandroid.*` 从仓根解析；文件名≠声明名（Catalog.kt 内 NiaCatalog、NiaFlavor.kt 双枚举）按 (package, declName) 索引归位
- **typesafe project accessors**=Gradle KTS 特有语法 scanner 零捕获——settings include 清单反建驼峰映射是唯一可靠路径
- **demo/prod 双源集同 FQN**：变体互斥语义，勿互发 depends_on
- **同包巧合**（跨模块同包名）：同包 depends_on 必须加同模块约束防假边

## 工程坑钉版（本仓三条）

- **1308 墙杀组 1 双 writer 于终压轮**（10:35/10:37）：onboard 6754→落盘 6330 字符全篇采纳+explain 六篇全落——「每完成一篇/节立即落盘」纪律第三次零损失实证（aerial 组 2 第 N+1 例）
- **组 2 六篇主会话亲笔**：批 worker 1308 后无子代理额度，主会话 Read 源码攒锚手写+全量终验——writer 墙杀后的兜底路径
- **Background.kt 双文件撞名**（component/ vs theme/）：锚终验 basename 消歧的又一实证，全路径锚才是可 grep 的锚
