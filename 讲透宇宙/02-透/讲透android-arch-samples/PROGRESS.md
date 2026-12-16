# android/architecture-samples understand 全链台账

仓库：/usr-data/data2/repos/android-repo/architecture-samples（git ee66e15，Android 官方架构示例 todoapp：Compose UI+MVVM+Hilt+Room+Navigation Compose）

## 阶段进度

| 阶段 | 状态 | 结果 |
|---|---|---|
| 批分析 12/12 | ✅（前会话完成） | 198n/379e 落盘 |
| merge | ✅ 2026-11-12 | 198n/379e 进出一致零悬空；tested_by linker 12 节点标 tested |
| phase4 prep | ✅ 2026-11-12 | file 级 104 节点/207 边精简输入 |
| layers.json | ✅ 2026-11-12 | 14 层，198 节点全集断言通过（不重不漏，脚本内置断言） |
| tour.json | ✅ 2026-11-12 | 16 步，引用全验通过 |
| finalize | ✅ 2026-11-12 | 一次过：0 issues 0 warnings；fingerprints 104 文件@ee66e152；intermediate 已清（留 scan-result.json） |
| 独立双跑 validate | ✅ 2026-11-12 | 0 issues 0 warnings（KCCL 钉版流程） |
| ONBOARDING.md | ✅ 工人 A 交付+终验 | 5000 字符不计空格/8 节/47 锚 |
| explain 01-04 | ✅ 工人 A/B 交付+终验 | 01:3050 字符 27 锚 / 02:3515 字符 19 锚 / 03:3506 字符 15 锚 / 04:3547 字符 14 锚 |
| explain 05-06 | ✅ 工人 C/D 交付+终验 | 05:3495 字符 28 锚 / 06:3500 字符 21 锚 |
| 锚终验（01-04+ONBOARDING） | ✅ 2026-11-12 | 128 锚 0 真坏（7 个 `.../` 缩写路径经 basename 唯一消歧全界内；验证器自身 `.github` 误含 '.git' 子串排除坑已识破） |
| 锚终验（05/06） | ✅ 2026-11-12 | 49 锚全 OK 零坏；全 7 件合计 177 锚 0 真坏 |
| README.md 归档 | ✅ 2026-11-12 | 状态表+11 条勘误清单+产物索引 |
| knowledge-graph.json 归档 | ✅ 已拷贝（含 5 轮手术后版本） | 244KB |

## 图谱手术后勘误（主会话 4 轮手术，每轮复验 0 issues 并同步归档）

1. TasksScreenTest 11→12 用例（3 处）
2. TaskDao 11→10 方法 / strings 42→45 条 / toml 59→55 条（9 处）
3. **@IoDispatcher 备而不用**：全仓零使用（仅 CoroutinesModule.kt:32 定义+:47 @Provides），DefaultTaskRepository 实际注入 @DefaultDispatcher（DefaultTaskRepository.kt:47）——工人 B 发现，已补进 CoroutinesModule node 与 Hilt 层 summary
4. **无内存缓存层**：当前 ee66e15 的 getTasksStream 直接 observeAll().map（:86-92），emitIfSourceNotEmpty 不存在；DefaultTaskRepositoryTest 用例名 repositoryCachesAfterFirstApiCall/getTasks_WithDirtyCache* 系旧缓存架构化石（"caches"实指 Room/FakeTaskDao 兜底）——L10/T13/L14/Test node 共 7 处改写
5. **drawable 口径再修正**：目录 17 文件（15 xml+logo_no_fill.png+trash_icon.png，两 png 未入图谱）；零引用死资源 11 个（10 xml+trash_icon.png）；活引用 6 个（5 xml+logo_no_fill.png 6 处）——工人 A 发现，L04/T04 已改写

## 层级结构（14 层）

治理文档(5) / Gradle 构建(16) / 清单与入口壳(9) / 主题资源(24) / 导航(9) / Compose 屏幕(14) / 共享 UI 组件(15) / ViewModel(19) / util(5) / 数据仓库(14) / 数据源 Room+Network(13) / Hilt DI(9) / shared-test 基建(14) / 测试+CI(32)

## 已核实勘误素材（锚已由主会话预核实）

- applicationId "...blueprints.main"（app/build.gradle.kts:30）与 namespace "...todoapp"（:26）分叉
- TaskDetailScreen.kt 三 @Preview（148/168/187），187 附近 CompletedPreview 复制粘贴 bug（工人核实细节）
- SimpleCountingIdlingResource 全仓零引用（死代码化石）
- mockito-extensions MockMaker 死配置（全仓零 Mockito 依赖）
- 15 drawable 中 10 个 View 时代死资源；仍被引用 5 个：ic_check_circle_96dp/ic_verified_user_96dp/ic_filter_list/ic_list/ic_statistics
- Kotlin tree-sitter 全盲区，FQCN→路径 106 条已由批工人手扫补齐（imports 90 边）

## 主会话独立复核钉版（批 summary 数字纠错，已手术回图谱 9 处并复验 0 issues）

- **TasksScreenTest = 12 用例**（批 summary 写 11，grep @Test 实数 12：display/active/completed/mark×2/show×3/clear/noTasks×3）
- **TaskDao = 10 方法**（批 summary 写 11；TaskDao.kt:36-109 实数 observeAll/observeById/getAll/getById/upsert/upsertAll/updateCompleted/deleteById/deleteAll/deleteCompleted）
- **strings.xml = 45 条**（批 summary 写 42；grep "<string name" 实数 45，零 translatable）
- **libs.versions.toml [versions] = 55 条**（批 summary 写 59；awk 节内计数 55）
- SERVICE_LATENCY_IN_MILLIS = 2000L（TaskNetworkDataSource.kt:52）✓ 与批 summary 一致
- TaskRepository 13 方法 ✓ / ModelMappingExt 12 扩展 ✓ / TasksViewModelTest 10 ✓ / DefaultTaskRepositoryTest 16 ✓ / TaskDaoTest 8 / AppNavigationTest 5 / TasksTest 8 / AddEditTaskViewModelTest 6 / TaskDetailViewModelTest 7 / StatisticsViewModelTest 3 / StatisticsUtilsTest 4

> "任务书引用批回执计数前先问全量口径"第 3 次实证——批 summary 的用例/方法/条目计数四错三，终验一律 grep 重数。

## 产出归档位

~/ai/work4ai/讲透宇宙/02-透/讲透android-arch-samples/{onboarding,explain}/ + knowledge-graph.json + README.md
