# 09 · build-logic：convention 插件 16 家族

## 角色定位

`build-logic/` 是 included build（`settings.gradle.kts:18` `includeBuild("build-logic")`）：16 个 ConventionPlugin 把「Android 应用/库/Compose/Hilt/Room/Feature×2/Jacoco×2/Lint/Firebase/Flavors/Test/Jvm/Root」的 Gradle 配置模板化——业务模块的 build.gradle.kts 因此缩到几行 `id("nowinandroid.android.feature.impl")` 式声明。这是官方对「构建逻辑也该复用」的示范件。

## 内部结构

两族文件。**插件类 16 个**：`AndroidApplicationConventionPlugin.kt`、`AndroidApplicationComposeConventionPlugin.kt:24`、`AndroidLibraryConventionPlugin.kt:32`（abstract class）、`AndroidLibraryComposeConventionPlugin.kt:24`、`AndroidRoomConventionPlugin.kt:26`、`HiltConventionPlugin.kt`、`AndroidLintConventionPlugin.kt:25`、`AndroidApplicationFirebaseConventionPlugin.kt:27`、`AndroidApplicationFlavorsConventionPlugin.kt:23`、`AndroidTestConventionPlugin.kt:25`、两个 Jacoco、`JvmLibraryConventionPlugin.kt`、`RootPlugin.kt`+08 篇的 Feature 双插件。**helper 8 个**（`com/google/samples/apps/nowinandroid/` 包）：`KotlinAndroid.kt`（`KotlinAndroid.kt:38` `compileSdk = 37`、`:41` `minSdk = 24` 全仓唯一定义点）、`NiaFlavor.kt`（`:30-32` 注释解释 demo 本地静态数据 vs prod 后端、`:34` `enum class NiaFlavor(val dimension: FlavorDimension, val applicationIdSuffix...)`）、`NiaBuildType.kt`、`PrintTestApks.kt`、`GradleManagedDevices.kt`、`Spotless.kt`、`ProjectExtensions.kt`、`Graph.kt`。插件 ID 经 `build-logic/convention/build.gradle.kts` 的 gradlePlugin{} 块注册（`:83` impl/`:87` api 实证）。

## 外部连接

`Graph.kt` 是隐藏彩蛋：**README 模块图生成器**——`Graph.kt:43` 起作者自注「This is not an optimal implementation and could be improved」（`:44` 自曝递归搜索依赖项目、每项目重算、配置期执行；单项目 <1ms 所以刻意不修）——生成 docs 里的模块依赖图。Flavor 域由 `NiaApplicationFlavorsConventionPlugin` 接 `NiaFlavor.kt:34` 的枚举落地（批 21 钉版 `configureFlavors` 的 endLine 因默认参 lambda 被解析工具误判、手工校正 39-60——lambda 尾参是 Kotlin DSL 常见的工具盲区）。

## 数据流

settings include（35 模块）→模块 build.gradle.kts 声明 plugin ID→对应 ConventionPlugin.apply() 注入公共配置→helper 函数做细节（SDK 版本在 `KotlinAndroid.kt:38/:41`；flavor 维度在 `NiaFlavor.kt:34`；build type 在 NiaBuildType.kt；spotless 格式化在 Spotless.kt）。

## 设计决策

- **included build 而非 buildSrc**：可独立编译缓存、不拖累主构建配置期——官方从 buildSrc 迁 included build 的范本。
- **配置即代码审查点**：改全仓 minSdk 只动 `KotlinAndroid.kt:41` 一处；模块无权私改（其 build.gradle.kts 里根本没有那些字段）。
- **作者自注债务**（`Graph.kt:43-44`）是「可维护性 vs 配置期成本」的教学样本：明知非最优、量化后 (<1ms) 刻意不优化——技术债明示优于隐性。

## 新人提示

加新构建惯例=新插件类+`build-logic/convention/build.gradle.kts` 注册+模块挂 ID 三步，勿在业务模块 build.gradle.kts 里写长配置（review 会被打回「该进 convention」）；查「这个配置从哪来」直接 grep `build-logic/convention/src/main/kotlin/` 插件名；SDK 升级只碰 `KotlinAndroid.kt:38`。
