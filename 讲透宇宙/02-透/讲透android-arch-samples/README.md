# 讲透 android-arch-samples（todoapp Compose 分支）

android/architecture-samples @ee66e15 —— Google 官方 Android 架构示范仓的 todoapp 主线（Compose UI+MVVM+Hilt+Room+Navigation Compose）。本目录是 understand 全链知识基座（图谱+onboarding+explain）。

## 全链状态表

| 阶段 | 状态 | 结果 |
|---|---|---|
| deepwiki | —（本仓走 understand 图谱线） | |
| 批分析 12/12 | ✅ | Kotlin tree-sitter 全盲区，FQCN→路径 106 条手扫补齐 |
| merge→finalize | ✅ 2026-11-12 | **198 节点/379 边/14 层/16 步 tour，validate 0 issues 0 warnings**，fingerprints 104 文件@ee66e152 |
| ONBOARDING.md | ✅ | 5000 字符不计空格，8 节，47 锚 |
| explain 6 篇 | ✅ | 合计 ~20.6k 字符不计空格，154 个路径:行号 锚，全量终验 **0 真坏** |
| 图谱手术后勘误 | ✅ 4 轮 | 每轮复验 0 issues 并同步本目录 knowledge-graph.json |

## 产物索引

- `knowledge-graph.json`（244KB）——14 层：治理文档(5)/Gradle 构建(16)/清单与入口壳(9)/主题资源(24)/导航(9)/Compose 屏幕(14)/共享 UI 组件(15)/ViewModel(19)/util(5)/数据仓库(14)/数据源 Room+Network(13)/Hilt DI(9)/shared-test 基建(14)/测试+CI(32)；16 步 tour 从 README 走到测试 CI
- `onboarding/ONBOARDING.md`——8 节新人指南
- `explain/explain-01-分层架构总览.md`——UI→VM→Repo→Source 四层与单向数据流（3050 字符/27 锚）
- `explain/explain-02-Compose屏幕与状态.md`——四屏幕+状态管理+Preview 家族（3515/19）
- `explain/explain-03-Hilt依赖注入链.md`——三级注入+模块装配+测试顶替（3506/15）
- `explain/explain-04-Room数据源与FakeRepository双源.md`——Room/假远端/三替身双源体系（3547/14）
- `explain/explain-05-导航NavGraph与destinations.md`——常量表三段式+结果码通道（3495/28）
- `explain/explain-06-测试体系与死资源勘误.md`——测试金字塔+八条勘误专篇（3500/21）
- `PROGRESS.md`——全链台账

## 源码级勘误清单（11 条，全部锚实证）

1. **applicationId/namespace 分叉**：applicationId `...blueprints.main`（app/build.gradle.kts:30）≠ namespace `...todoapp`（:26）——装机 id 与包结构不同名
2. **DefaultTaskRepository 无内存缓存层**：getTasksStream 直接 observeAll().map（:86-92）；emitIfSourceNotEmpty 不存在（已删旧实现）
3. **测试用例名是旧缓存架构化石**：DefaultTaskRepositoryTest 的 repositoryCachesAfterFirstApiCall/getTasks_WithDirtyCache*（:82/:117/:136/:178/:193）——"caches"实指 Room/FakeTaskDao 兜底
4. **@IoDispatcher 备而不用**：仅定义（CoroutinesModule.kt:32）与 @Provides（:47），全仓零使用；DefaultTaskRepository 实注入 @DefaultDispatcher（:47）
5. **结果回传走 query 参数非 savedStateHandle**：三结果码 ADD_EDIT/DELETE/EDIT_RESULT_OK（TodoNavGraph.kt:117-119）作 userMessage 参数随路由回传（:96-99→TasksScreen.kt:124→TasksViewModel.kt:124-129→:74 置 0 防复读）
6. **EditTaskContentTaskCompletedPreview 复制粘贴 bug**：TaskDetailScreen.kt:168-185 与 :148 首 Preview 除函数名外逐行相同，isCompleted=false（:178）——"已完成预览"名不副实
7. **StatisticsScreen EmptyPreview 反模式**（:129 调 :47 带 hiltViewModel() 的真屏幕，Preview 不可渲染）
8. **drawable 17 文件 11 个零引用**（10 个 View 时代 xml+trash_icon.png）；活引用 6 个（5 xml+logo_no_fill.png 6 处）——批产物"15 中 10 死"口径漏 2 png
9. **SimpleCountingIdlingResource 死代码**（View 时代 Espresso 化石，全仓零引用）
10. **mockito-extensions MockMaker 死配置**（全仓零 Mockito 依赖，三处核实）
11. **计数口径四纠**：TasksScreenTest 12 用例（非 11）/TaskDao 10 方法（非 11）/strings.xml 45 条（非 42）/libs.versions.toml [versions] 55 条（非 59）——批 summary 数字一律 grep 重数

## 使用建议

新人按 ONBOARDING 8 节走 → tour 16 步（图谱内）跟读 → explain 01 建立分层观 → 04/05 深数据与导航 → 06 收勘误。字数口径：不计空格字符（SB3 轮钉版验收口径）。
