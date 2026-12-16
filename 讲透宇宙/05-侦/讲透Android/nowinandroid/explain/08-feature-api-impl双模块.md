# 08 · feature api/impl 双模块模式：依赖面收窄的模块化手术

## 角色定位

NIA 六个 feature（`feature/` 下 bookmarks/foryou/interests/search/settings/topic）各拆 **api+impl 两个 Gradle 模块**：api 只放导航注册与公共模型（如 `feature/foryou/api/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/api/navigation/ForYouNavKey.kt`），impl 放 ViewModel/屏幕实现。消费方（app 壳、其他 feature）只依赖 api——impl 的传递依赖被 Gradle 依赖边界物理隔离，feature 间耦合被压到接口面。

## 内部结构

**api 模块的导航件**是 Navigation 3 的接入点：`ForYouNavKey.kt:19` `import androidx.navigation3.runtime.NavKey`（Nav3 包名实锤，AGENTS.md 写 Nav2 系文档滞后）、`ForYouNavKey.kt:23` `data class ForYouNavKey(`、`ForYouNavKey.kt:25` `: NavKey` 接口实现——每个 feature 一个 Key 类型+配套 `xxxEntry` 扩展注册进 NavDisplay。**构建纪律**集中在 build-logic：`build-logic/convention/src/main/kotlin/AndroidFeatureApiConventionPlugin.kt:22` 与 `AndroidFeatureImplConventionPlugin.kt:26` 两个 convention plugin 分别预配 api/impl 的公共依赖（api 不给 Compute 重依赖；impl 自动接 api+Hilt+core 基座）。批 26 实证 **interests impl 依赖最宽**（7 模块，含 data-test+topic impl——唯一直连兄弟 feature impl 的模块，属「聚合页」例外）。

## 外部连接

`feature/foryou/impl/build.gradle.kts:30` `implementation(projects.core.domain)`、`:31` `projects.core.notifications`、`:32` `projects.feature.foryou.api`、`:33` `projects.feature.topic.api`——feature 间只见 api；测试依赖 `:38` `testImplementation(projects.core.testing)` 与 `:39` `testDemoImplementation(projects.core.screenshotTesting)`（demo 变体限定，双源集见 06 篇）。plugin 注册面在 `build-logic/convention/build.gradle.kts:83`（`nowinandroid.android.feature.impl`）与 `:87`（`nowinandroid.android.feature.api`）。

**聚合页例外的源码实证**：`feature/interests/impl/build.gradle.kts:28` `implementation(projects.core.domain)`、`:29` `projects.feature.topic.api`、`:30` `projects.feature.interests.api` 之外，`:38` `testImplementation(projects.core.dataTest)`、`:43` `testImplementation(projects.uiTestHiltManifest)`、**`:44` `testImplementation(projects.feature.topic.impl)`**——测试线直连兄弟 impl 的孤例。对照 foryou（`:30-33` 全 api 面），interests 的宽依赖（批 26：7 模块含 data-test+topic impl）一目了然。**组合根的证据**：app 壳同时挂 api+impl 成对——`app/build.gradle.kts:69` `projects.feature.interests.api`+`:70` `projects.feature.interests.impl`、`:71/:72` foryou 对、`:73` bookmarks api 起——app 全图 29 处 `projects.` 引用是 typesafe 访问器（10 篇）的最大消费现场。

## 数据流

导航流：app 壳聚合全部 entry（api 提供）→NavDisplay 按 `ForYouNavKey` 这类 Key 取回 entry→impl 屏幕渲染。数据流：Screen←ViewModel（impl）←Repository（core.data 接口）——api 模块保证「导航图不需要知道实现」。

## 设计决策

- **接口与实现物理分层**（非 Kotlin expect/actual、非纯包约定）——编译期就挡住「顺手 import 兄弟 feature 内部类」。
- **convention plugin 集中依赖面**：api/impl 各自的「合法依赖清单」写死在两个 ConventionPlugin 里（09 篇），模块 build.gradle.kts 只剩特有依赖几行。
- **聚合页例外明示**：interests 直连 topic impl 是刻意权衡（聚合展示需要兄弟实现细节），图谱 summary 与 README 双记录，防被当成模式破口效仿。

## 新人提示

新 feature 从复制一对 api/impl 骨架开始（build.gradle.kts 只需 `id("nowinandroid.android.feature.impl")` 一行 convention）；Key 类学 `ForYouNavKey.kt:23` 的 data class+`NavKey` 空接口形态；跨 feature 取数据先问「该数据是否该沉到 core/data 或 domain」——沉下去就解开了对兄弟 impl 的依赖。
