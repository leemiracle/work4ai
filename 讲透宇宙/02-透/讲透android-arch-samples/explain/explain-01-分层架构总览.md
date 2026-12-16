# explain-01 · todoapp 分层架构总览：UI → ViewModel → Repository → DataSource

> 锚均经本地仓 `ee66e15` 源码 Read/grep 核实。

## 一、角色定位

todoapp 把整个应用切成四层单向依赖链：**UI（Compose Screen）→ ViewModel → Repository → DataSource（Room/假网络）**。这是 Google 官方"Guide to app architecture"的落地样板：UI 层只负责把状态画出来、把事件传上去；ViewModel 持有 UI 状态并调用仓库；Repository 是"单一可信数据源"的编排中枢，向 UI 屏蔽本地与远程的存在；DataSource 各管一种存储。单 Activity（`TodoActivity.kt:29`）里 `setContent { TodoTheme { TodoNavGraph() } }`（`TodoActivity.kt:34-37`），四屏全在导航图内切换，层结构不受导航影响。

## 二、内部结构

**UI 层**：四个 Screen composable 无状态渲染。`TasksScreen.kt:68` 定义主屏，内部以默认参数 `viewModel: TasksViewModel = hiltViewModel()`（`:75`）拿到状态持有者，`viewModel.uiState.collectAsStateWithLifecycle()`（`:97`）订阅。Screen 不写字段逻辑，勾选/点击一律回调 VM 方法。

**ViewModel 层**：`TasksViewModel.kt:57` 挂 `@HiltViewModel`，两条构造依赖——`TaskRepository` 接口与 `SavedStateHandle`（`:58-61`）。它把四条流（过滤 UI 信息、loading、一次性消息、任务列表 Async）combine 成单一 `TasksUiState`（`TasksViewModel.kt:76-95`），再 `stateIn(viewModelScope, WhileUiSubscribed, initialValue)`（`:96-100`）暴露为 `StateFlow`。

**Repository 层**：契约是 `TaskRepository.kt:24` 的 13 方法接口（观察流 getTasksStream/getTaskStream、单读、增删改、complete/activate 切换、清空、refresh）；实现 `DefaultTaskRepository.kt:44` 是 `@Singleton`，编排 Room TaskDao 与 NetworkDataSource 双源。

**DataSource 层**：本地 `TaskDao.kt:28` 的 11 方法 DAO（观察型返回 Flow、操作型 suspend）；远程 `TaskNetworkDataSource.kt:24` 内存假实现，读写均 delay 2000ms 模拟网络（`:52`）。

## 三、外部连接

- **Hilt 装配**：`DataModules.kt:37-41` 用 `@Binds` 把 DefaultTaskRepository 绑到 TaskRepository 接口，`:55-68` 提供 ToDoDatabase 与 TaskDao；调度器与 scope 经 `CoroutinesModule.kt:44-59` 三个 @Qualifier 注入。
- **测试替身**：接口是可替换性的支点——shared-test 的 `FakeTaskRepository` 实现 13 方法，`RepositoryTestModule.kt:28-31` 以 `@TestInstallIn(replaces = RepositoryModule::class)` 顶替生产绑定，VM 测试无库无网。
- **模型边界**：对外 `Task` 全 `val`（`Task.kt:30`）；`LocalTask`（`LocalTask.kt:32`）与 `NetworkTask` 只活在 data 层，靠 `ModelMappingExt.kt` 12 个扩展函数互转。

## 四、数据流

**单向数据流**是全仓主旋律：**状态向下、事件向上**。

读：`TaskDao.observeAll()`（`TaskDao.kt:36`）→ `getTasksStream()` map 外部模型（`DefaultTaskRepository.kt:86-92`）→ 与过滤流 combine（`TasksViewModel.kt:70`）→ stateIn 成 uiState → Screen 订阅重组。写：Screen 回调 → VM 方法（如 `TasksViewModel.kt:114` completeTask）→ 仓库写 Room 后尽力推网络（`DefaultTaskRepository.kt:62-63`，推送失败静默 `:181-184`）→ Room Flow 自动发射新值 → UI 重组。**UI 永不直接改数据，只通过 VM 发命令；数据变更经流回环自然反映到 UI**——这是理解本仓的钥匙。

异常与装载经 `Async<T>`（`Async.kt:22-28`）三态统一：Loading/Error(资源码)/Success，数据流失败被 catch 翻译（`TasksViewModel.kt:74`），Screen 按 `uiState.isLoading` 与列表有无渲染对应分支。

## 五、设计决策

1. **接口隔离**：Repository 之上必有接口，让生产/测试两个实现可互换（`DataModules.kt:41` vs `RepositoryTestModule.kt:36-38`）——这是"每个 VM 都能纯 JVM 单测"的前提。
2. **单一 StateFlow 暴露**：VM 把多源状态 fold 进一个 `TasksUiState`，UI 只订阅一处，避免多流订阅的组合爆炸；`WhileUiSubscribed`（`CoroutinesUtils.kt:32`，5 秒超时）让上游在旋转等短停后保活、长停则释放。
3. **写路径先库后网**：本地是可信源，网络是尽力备份（`DefaultTaskRepository.kt:157-163` 的 refresh 反向全量覆盖也只是教学简化）。
4. **职责边界的硬约束**：UI 不 import 数据源类型；Repo/Dao 不感知 Compose；展示逻辑抽纯函数（`StatisticsUtils.kt:24` 的 getActiveAndCompletedStats 无副作用直测）。

## 六、新人提示

- 看层间契约先读三个文件：`TaskRepository.kt`（接口）、`Async.kt`（装载器）、`TasksViewModel.kt:96-100`（stateIn 暴露模式）——全仓其余 ViewModel 都是同构复制。
- 改数据层时记得三模型同步：改 `Task` 字段要跟 `LocalTask`/`NetworkTask` 与 `ModelMappingExt.kt` 映射，漏一处编译期即暴露（这是刻意的防呆设计）。
- 不要在 Screen 里持状态或直接调仓库；新页面照抄"Screen 默认参数 hiltViewModel + 单一 UiState + 事件方法"三件套。
- 假远端 delay 2s 是特性不是 bug：它让 loading/异步时序在教学与仪器测试中可见。
