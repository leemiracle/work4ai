# 07 · designsystem 组件库：单一事实来源的设计系统

## 角色定位

`core/designsystem` 是全应用 UI 的宪法层：所有 feature 模块只准从这里取颜色/排版/组件，禁止直引 Material 主题——这条纪律由自定义 lint 规则强制（见 11 篇 `DesignSystemDetector`）。组件目录按一组件一文件组织，`component/` 下十一件套各有单一 `@Composable` 入口：`core/designsystem/src/main/kotlin/com/google/samples/apps/nowinandroid/core/designsystem/component/Background.kt:50`、`Button.kt:50`、`Chip.kt:44`、`Tag.kt:30`、`LoadingWheel.kt:53`、`DynamicAsyncImage.kt:48`、`IconButton.kt:42`、`TopAppBar.kt:40`、`Tabs.kt:47`、`ViewToggle.kt:49`、`Navigation.kt:60`（导航栏）——外加 `scrollbar/` 子目录五件套。

## 内部结构

**主题枢纽** `theme/Theme.kt:193` 的 `fun NiaTheme(...)` 是度数 43 的全图第一枢纽（批 23 实证，全图 1238 边统计）——所有截图测试与界面都经它进入；`Theme.kt:197` 的 `content: @Composable () -> Unit` 尾参是标准包装形态（dark/dynamic 色参上渗）。**最复杂组件**是滚动条五件套之首 `component/scrollbar/Scrollbar.kt`（419 行，批 23 钉版「主体 196-419 单函数 complex」）：`Scrollbar.kt:76` 的 `ScrollbarState` 持有滚动状态机、`Scrollbar.kt:79` 的 `onScroll(stateValue)` 内部消费手势、`Scrollbar.kt:111` 的 `ScrollbarTrack.thumbPosition(...)` 私有扩展算拇指坐标、`Scrollbar.kt:126` 的 `ScrollbarStateValue` value class 封装状态值、`Scrollbar.kt:135` 的 `ScrollbarTrack` 私有 value class——拖动条物理（轨道测量/阻尼/拇指定位）全在这一族。`AppScrollbars.kt`/`ScrollbarExt.kt`/`LazyScrollbarUtilities.kt` 提供对 Lazy 列表的即用包装。

## 外部连接

依赖面极窄（仅 androidx.compose 材料层+coil），被所有 feature impl 与 `core/ui` 依赖——`feature/foryou/impl/build.gradle.kts:30` 起的 `projects.core.*` 链最终落到这里（见 10 篇）。配套 `core/screenshot-testing`（4 件）以 `ScreenshotHelper.captureMultiTheme` 对每组件做多主题截图对拍（批 24 实证）；组件目录自带 5 个截图测试+ThemeTest 矩阵（批 23）。

## 数据流

无状态 composable 为主：状态上抛调用方，组件只消费 lambda 与值——`ScrollbarState.onScroll`（`Scrollbar.kt:79`）由手势层驱动、组件层不持有；`DynamicAsyncImage.kt:48` 的入口走 coil 异步加载（URL→占位→成品三态）。主题变化（dark/dynamic color）经 `NiaTheme` 参数下渗，组件零感知——这正是 lint 强制的边界价值。

## 设计决策

- **lint 强制单一来源**：`lint/src/main/kotlin/com/google/samples/apps/nowinandroid/lint/designsystem/DesignSystemDetector.kt:35` 的 Detector 在 `DesignSystemDetector.kt:78` 直接给出 `"MaterialTheme" → "NiaTheme"` 替换映射——设计系统不是建议而是编译期拦截，错误信息教你怎么改。
- **value class 压 allocations**：滚动条内部两个 value class（`Scrollbar.kt:126` 与 `Scrollbar.kt:135`）把高频小对象编译期摊平，拖动零 GC 压力。
- **目录即文档**：一组件一文件+独立 scrollbar 子目录，新人数完 `component/` 目录即读完全部能力面。

## 新人提示

加新组件三步：`component/` 新文件（学 `LoadingWheel.kt:53` 的最小形态）→catalog 挂示例（`app-nia-catalog`）→screenshot-testing 补多主题对拍。勿在 feature 内复制 designsystem 组件再改——lint 与 review 双杀；改主题只动 `Theme.kt` 与 color/排版定义；查组件契约先读其 `@Composable` 签名行（本篇锚列即全部入口行号）。
