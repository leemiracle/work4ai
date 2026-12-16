# 06 · network 双源集——demo/prod 同 FQN 的编译期交换术

## 一、角色定位

`core/network` 用 **Gradle product flavor 双源集**实现"一个接口、两副实现、零运行时判断"：`src/demo` 与 `src/prod` 各有一份**全限定名完全相同**的 `FlavoredNetworkModule`（demo 版 L28-31 绑 `DemoNiaNetworkDataSource`，prod 版 L28-31 绑 `RetrofitNiaNetwork`，文件路径分别为 `core/network/src/demo/kotlin/.../di/FlavoredNetworkModule.kt` 与 `core/network/src/prod/kotlin/.../di/FlavoredNetworkModule.kt`）。同包同名类在 Java 世界是灾难，在 flavor 世界是特性：**两个变体互斥编译，最终 APK 里永远只有一份**。上游数据契约 `NiaNetworkDataSource`（main 源集）四方法签名完全一致（topics/newsresources 两个 changelist 端点），上层 OfflineFirst 仓库（第 03 篇）对此一无所知。

同一模式在仓内多处复制：`sync/work` 的 demo/prod `SyncModule`×2、`core/analytics`、`core/notifications` 同名 Module 对——双源集是本仓处理"可替换基础设施"的统一答案。demo 变体让任何人**不需要后端**就能跑起完整 App（配合第 03 篇 data-test 甚至不需要网络），这是参考应用可传播性的工程基座。

## 二、内部结构

### flavor 骨架：build-logic 统一注入

flavor 不写在模块 build.gradle 里，而是 `NiaFlavor.kt` 集中定义：枚举 `demo(FlavorDimension.contentType, applicationIdSuffix = ".demo")` 与 `prod`（`NiaFlavor.kt:35-36`），`configureFlavors`（L39-62）遍历注册 productFlavors——application 模块才吃 `.demo` 后缀（L53-56，可与正式版共存的包名）。`AndroidLibraryConventionPlugin` 对所有 library 模块统一调用（`AndroidLibraryConventionPlugin.kt:44`），所以 core/network 的 build.gradle.kts 里看不到 flavor 字样。

### demo 源集：读 JSON 的"假后端"

`DemoNiaNetworkDataSource`（main 源集，`DemoNiaNetworkDataSource.kt:39-43`）注入 IO 调度器、`networkJson: Json`、以及 `DemoAssetManager`（默认值 `JvmUnitTestDemoAssetManager`，L42）。它把四个网络方法映射到 assets 读取：`getTopics/getNewsResources` 走 `getDataFromJsonFile`（L45-49），changelist 则由 `mapToChangeList`（L88-96）**就地伪造**——把全量列表的 `mapIndexed` 下标当 changeListVersion（L93），`isDelete` 恒 false（L94）。**demo 数据源每次都返回"全量即增量"的 change list，第 03 篇的同步引擎照常消费**，这正是契约同一性的妙处。

`getDataFromJsonFile`（L60-76）有个精致细节：API 23 及以下 kotlinx.serialization 的 `decodeFromStream` 有已知异常，用 bufferedReader 字符串路径绕行（L64-71，注释附 issue 链接）；其余版本直接流式反序列化（L73）。两个资产常量 `news.json`/`topics.json`（L79-80）——注意资产本体在 **main** 源集 `core/network/src/main/assets/`（news.json 实测 4580 行、topics.json 153 行），两个变体共享，prod 只是没人去读它。

`JvmUnitTestDemoAssetManager`（`core/network/src/main/kotlin/JvmUnitTestDemoAssetManager.kt`，**文件在包目录根部**）解决"JVM 单元测试里没有 Android AssetManager"的问题：读 gradle 生成的 `com/android/tools/test_config.properties`（L31-40，缺失时报错提示开 `isIncludeAndroidResources`）定位 merged assets 目录后直接 `File(...).inputStream()`（L42）。它的**无 package 声明**是故意的——注释写明 "must remain on the root package for an easier Class.getResource with relative paths"（L26-28），所以 `DemoNiaNetworkDataSource.kt:19` 有一行裸名 `import JvmUnitTestDemoAssetManager`——全仓唯一一个默认包类，读代码别当成坏味道修掉。

### prod 源集：Retrofit 真后端

`RetrofitNiaNetwork`（main 源集，`RetrofitNiaNetwork.kt:74-78`）持私有的 `RetrofitNiaNetworkApi`（L39-59）——四个注解端点 `topics`/`newsresources`/`changelists/topics`/`changelists/newsresources`（L40/45/50/55），前两个响应包一层 `NetworkResponse<T>`（L66-69，`@Serializable` 私有包装类解包服务端 `{data: [...]}` 信封）。Builder 细节有三：`baseUrl(NIA_BASE_URL)`（L82）来自 `private const val NIA_BASE_URL = BuildConfig.BACKEND_URL`（L61）；`callFactory { okhttpCallFactory.get().newCall(it) }`（L85）用 lambda 包 `dagger.Lazy<Call.Factory>`，注释明说"prevent initializing OkHttp on the main thread"（L83-84）；转换器是 kotlinx.serialization 的 `asConverterFactory`（L86-88）。构造整体包在 `trace("RetrofitNiaNetwork")`（L80）里——Retrofit 反射建代理的成本进了系统 trace。

### BACKEND_URL：配置即代码生成

URL 注入链在 `core/network/build.gradle.kts:50-65`：`providers.fileContents(local.properties).asText` 解析出 `BACKEND_URL` 键 → `orElse("http://example.com")` 兜底 → `androidComponents.onVariants` 把它写进 `BuildConfigField(type = "String", ...)`。**编译期注入**意味着换后端 = 改 local.properties + 重编，URL 进了 BuildConfig 常量（默认值 example.com 使无配置的 CI 也能编译通过）。Json 实例由 main 源集 `NetworkModule` 提供：`Json { ignoreUnknownKeys = true }`（`NetworkModule.kt:43-44`）——服务端加字段不崩客户端，参考应用与后端解耦演化的关键一档。

## 三、外部连接

- **core/data**：唯一消费方是三个 OfflineFirst 仓库的 `network: NiaNetworkDataSource`（第 03 篇）与 data-test 的 `FakeNewsRepository`（直接注 `DemoNiaNetworkDataSource`，`FakeNewsRepository.kt:43`——测试模块绕过接口直用 demo 类读 JSON）；
- **core/common**：`@Dispatcher(IO)` 调度器注入（`DemoNiaNetworkDataSource.kt:40`），调度器图形由 NiaDispatchers/DispatcherModule 提供，测试侧被 `TestDispatchersModule @TestInstallIn` 整体替换；
- **build-logic**：`NiaFlavor.kt` + 两个 convention plugin 注入 flavor；`core/datastore`/`core/database` 等模块同样被注入 demo/prod 维度（虽然多数库模块两源集空置）；
- **sync/work 双 SyncModule**：demo 版同步即成功（无后端可同步）、prod 版挂 WorkManager 真跑 changeListSync——同一双源集哲学在"编排层"的翻版；
- **测试面**：`DemoNiaNetworkDataSourceTest`（JVM 单测，靠 JvmUnitTestDemoAssetManager 读真资产验证反序列化）。

## 四、数据流

prod 变体一次新闻同步的调用链：`changeListSync`（第 03 篇）→ `RetrofitNiaNetwork.getNewsResourceChangeList(after)`（`RetrofitNiaNetwork.kt:102-103`）→ Retrofit 拼 `GET {BACKEND_URL}/changelists/newsresources?after=N` → kotlinx.serialization 解出 `List<NetworkChangeList>` → 引擎按 40 一批回调 `getNewsResources(ids)`（L96-97）→ `GET /newsresources?id=...` → `NetworkResponse.data` 解包出 `NetworkNewsResource` → 仓库 asEntity 写 Room。demo 变体同一条链，只是每个 HTTP 调用被换成 assets JSON 读取（IO 线程，`DemoNiaNetworkDataSource.kt:62`）与内存 mapIndexed 伪造 change list——**仓库层、引擎层、UI 层代码零分叉**。

## 五、设计决策

1. **同 FQN 双 Module 而非运行时 if**：交换发生在编译期，APK 里无死代码、无调试开关残留；代价是 IDE 同一时刻只见一个变体、新人容易"为什么有两份同名文件"——本文存在的意义之一；
2. **demo 资产放 main 源集**：news.json/topics.json（main/assets）被 demo APK 与 JVM 单测共用（后者靠 merged assets 路径），拆到 demo/assets 反而断单测——**资产按消费者可达性放，不按语义归属放**；
3. **changelist 就地伪造而非写死 JSON**：`mapToChangeList`（L88-96）让 demo 数据源无需维护第二份 changelist 资产，且天然全量重发——首装 demo 与真后端冷启动路径同构；
4. **BuildConfig 注入而非 BuildConfig 硬编码**：local.properties 不进版本控制，每个开发者/CI 可指自己的后端；`orElse` 兜底保证零配置可编译（L57）；
5. **接口最小面**：`NiaNetworkDataSource` 只有四个方法、没有通用请求抽象——YAGNI 的示范；`RetrofitNiaNetworkApi` 与 `NetworkResponse` 全 private（L39/L67），Retrofit 细节不外泄。

## 六、新人提示

- **跑 demo 变体**：`installDemoDebug`（applicationId 带 `.demo` 后缀可与 prod 共存）；想连真后端：`local.properties` 加 `BACKEND_URL=https://your-host` 后装 `installProdDebug`。没有后端也能体验全功能——demo 数据源覆盖全部四端点。
- **加网络端点**：`NiaNetworkDataSource` 加方法 → RetrofitNiaNetwork 的 Api 加 `@GET` + 实现 → DemoNiaNetworkDataSource 用现有资产或新 JSON 实现——**三处必须同步，漏了 demo 侧 demo 变体编译失败**（这是好事，接口强制两实现等价）。
- 搜代码时注意：对 `FlavoredNetworkModule` 的引用（如跳转定义）结果取决于当前选中的变体；git grep 会同时命中两份——先看路径里的 `src/demo`/`src/prod`。
- `JvmUnitTestDemoAssetManager` 的根包位置与裸名 import（`DemoNiaNetworkDataSource.kt:19`）受官方注释保护（L26-28），重构移动它会破坏 JVM 单测的资产加载，且报错信息晦涩（getResource 返回 null）；
- 改 news.json 结构后跑 `DemoNiaNetworkDataSourceTest` 验证反序列化；`ignoreUnknownKeys = true`（`NetworkModule.kt:44`）意味着**字段改名不会报错只会静默丢值**——对照 `NetworkNewsResource` 的 @Serializable 字段名核对接收数据。
