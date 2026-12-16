# 12 · testing 体系：调度器图形切换与全层测试床

## 角色定位

NIA 测试体系四层：**core/testing**（假 Repository 家族+DI 测试件，22 文件）、**core/screenshot-testing**（Robolectric 多主题截图，4 件）、**ui-test-hilt-manifest**（Hilt 测试宿主 Activity）、各模块单测（testDemo 变体）。核心魔法=把生产调度器图整体替换成测试件——不 mock 线程。

## 内部结构

**调度器切换件**：`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/di/TestDispatchersModule.kt:31` `@TestInstallIn(` 批 25 钉版「replaces 生产模块」——`:36` 与 `:40` 两个 `@Provides` 交出测试调度器，生产 `Dispatchers` 图被整体换血（协程测试可 `runTest` 虚拟时间推进）；同目录 `core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/di/TestDispatcherModule.kt`（单数版）供更细粒度装配。**假数据族**在 `core/testing/.../repository/`：`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/repository/TestTopicsRepository.kt:27` `class TestTopicsRepository : TopicsRepository`、`:34` `override fun getTopics(): Flow<List<Topic>> = topicsFlow`、`:36` `override fun getTopic(id: String): Flow<Topic>`——预置确定性数据+同族 `core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/repository/TestRecentSearchRepository.kt`/`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/repository/TestSearchContentsRepository.kt`/`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/repository/TestUserDataRepository.kt`，供 ViewModel 单测无网络跑。**运行器与规则**：`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/NiaTestRunner.kt:21` `import androidx.test.runner.AndroidJUnitRunner`、`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/NiaTestRunner.kt:27` `class NiaTestRunner : AndroidJUnitRunner()`；`core/rules/GrantPostNotificationsPermissionRule.kt`（UI 测试通知授权）。**存储测试件独立模块**：`core/datastore-test/` 下 `InMemoryDataStore.kt`+`TestDataStoreModule.kt`——假 DataStore 供偏好层单测（批 22 的两次迁移 tested_by 配对消费方）。

## 外部连接

消费方三型：ViewModel 单测（`feature/foryou/impl/build.gradle.kts:38` `testImplementation(projects.core.testing)`）；截图测试（`:39` `testDemoImplementation(projects.core.screenshotTesting)`——demo 变体限定）；Room/DataStore 迁移测试（MigrationTestHelper+exportSchema 基线 JSON 与 Schema2to3/10to11/11to12 逐版配对，04 篇+批 22）。**边角三件**：`core/network/src/main/kotlin/JvmUnitTestDemoAssetManager.kt`（**无 package 声明的默认包文件**，批 1-14 worker 甄别：裸名 import、借 JVM 单测环境读 demo 资产）；`ui-test-hilt-manifest/.../HiltComponentActivity.kt`（空壳 Activity 只为 instrumentation 提供 Hilt 宿主）；批 23 钉版 designsystem 5 组件截图测试+ThemeTest 矩阵、批 24 `ScreenshotHelper.captureMultiTheme` 截图对拍入口。

## 数据流

单测一轮：runTest 虚拟时钟→TestDispatchersModule 注入测试调度器→ViewModel 调 `core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/repository/TestTopicsRepository.kt:34` 的确定性 Flow→断言 StateFlow 发射序列。截图一轮：Robolectric 渲染组件→captureMultiTheme 三主题截图→与资产基线像素对拍→漂移即 fail。instrumented 一轮：NiaTestRunner 起 Hilt 测试图→HiltComponentActivity 宿主渲染→授权规则垫路。

## 设计决策

- **图形替换优于逐点 mock**（`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/di/TestDispatchersModule.kt:31` @TestInstallIn replaces）：生产与测试的 DI 图各是完整整体，测试不用逐个 @Mock 调度器——协程时序 bug 无处藏。
- **确定性假数据**优于内联 mock 链：`core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/repository/TestTopicsRepository.kt:27` 这族是可复用资产，跨 feature 单测口径一致。
- **Hilt 宿主独立模块**（ui-test-hilt-manifest）：不污染生产 manifest 一行。

## 新人提示

写 ViewModel 测试先引 core/testing 再无脑用假 Repository 族；遇到 `Unresolved default-package import` 想起 `JvmUnitTestDemoAssetManager.kt` 是默认包特例；截图基线更新跑对应 `-updateRoborazzi` task（先确认漂移是设计系统变更而非回归）；调度器断言不稳时检查是否漏挂 `core/testing/src/main/kotlin/com/google/samples/apps/nowinandroid/core/testing/di/TestDispatchersModule.kt:36` 的注入。
