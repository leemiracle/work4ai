# 讲透 sunflower（android/sunflower）

> Google 官方 Jetpack 架构示范园：园艺 App 演示 Compose + Room + WorkManager + Retrofit/Paging 3 + Hilt + macrobenchmark 全家桶协作。

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-13 | 仓内 `.understand-anything/knowledge-graph.json`：**233 节点 / 381 边 / 14 层 / 16 步 tour**，validator 0 issues 0 warnings，fingerprints 125 文件 @2a357a31 |
| ONBOARDING | ✅ | [onboarding/ONBOARDING.md](onboarding/ONBOARDING.md) 8 节，30+ 锚全源码核实 |
| explain | ✅ | [explain/](explain/) 6 篇（导航/主页/详情折叠/数据种子/网络分页/性能工程），52 锚终验 0 坏 |

## 图谱速览

- **14 层**：根配置与构建 / 入口导航 / 主页与花园 / 植物列表与画廊 / 植物详情 / Room 数据层 / 网络层 Retrofit+Paging / WorkManager 种库 / Compose 主题 / i18n 14 语言 / 图标资源 / macrobenchmark / CI 与文档 / 测试资产。
- **16 步 tour**：README→构建→启动→导航→主页→花园列表→详情→折叠工具栏→Room→种子魔法→网络分页→设计系统→i18n→性能→CI→测试。

## 本轮勘误（源码实证）

1. **Unsplash API key 不在 Constants.kt**：Constants 只有 DATABASE_NAME/PLANT_DATA_FILENAME 两个常量；真实链路是 `app/build.gradle.kts:38` buildConfigField ← `:165` getUnsplashAccess()（读 gradle property `unsplash_access_key`）→ `UnsplashService.kt:39` 默认参 `BuildConfig.UNSPLASH_ACCESS_KEY`，缺省字面量 `"null"` 由 `PlantDetailViewModel.kt:69` 判空。
2. **MainApplication 不只标 @HiltAndroidApp**（`:23`）：还实现 `Configuration.Provider`（`:24-28`）给 WorkManager 按需初始化。
3. **SeedDatabaseWorkerTest.kt 类名实为 RefreshMainDataWorkTest**（文件名≠类名，grep 按文件名会扑空）。
4. **androidTest 与 main 的 plants.json 逐字节相同**（instrumentation 独立灌数副本）。
5. **merge 期 7 条悬空边已回补**：工人把资源文件建成 `config:` 前缀节点而引用边用 `file:` 前缀（drawable×4+layout+plants.json+ASSETS_LICENSE），按前缀改写救回，374→381 边。
6. **CI 的 macOS 模拟器 instrumentation 任务整段被注释**——性能/测试任务均只在本地跑。

## 工人素材留档

- Kotlin tree-sitter 全盲已手扫：42 函数 + 55 类。
- 同包 depends_on 49 条结构补齐。
- baseline-prof.txt 9133 行 HPL 规则，头部全为 androidx 依赖热路径。
