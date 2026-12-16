# 10 · 模块依赖图与 typesafe project accessors

## 角色定位

`settings.gradle.kts`（91 行）是 35 模块宇宙的出生证明：include 清单+依赖解析替换+`settings.gradle.kts:47` `enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` 开启 **typesafe 访问器**——依赖声明从字符串 `project(":core:ui")` 变成编译期校验的 `projects.core.ui`。批 15-28 worker 实证 **scanner 对这族访问器全盲**（Gradle Kotlin DSL 特有语法），从 settings include 清单反建驼峰映射后手补 **136 条 depends_on 边**（`app` 一处就挂 26 个模块依赖，批 18）。

## 内部结构

访问器生成规则=模块路径驼峰化：`:feature:foryou:api` → `projects.feature.foryou.api`。消费实证四连（`feature/foryou/impl/build.gradle.kts:30` `implementation(projects.core.domain)`、`:31` `projects.core.notifications`、`:32` `projects.feature.foryou.api`、`:33` `projects.feature.topic.api`）——每条都是编译期存在的访问器对象引用，重命名模块=全消费方编译错误清单，错误左移到 IDE。**最大消费现场=app 组合根**：`app/build.gradle.kts` 全文件 29 处 `projects.` 引用，其中 `app/build.gradle.kts:69` `implementation(projects.feature.interests.api)`+`:70` `projects.feature.interests.impl`、`:71` foryou api、`:72` foryou impl、`:73` bookmarks api——api/impl 成对挂载是组合根的签名（feature 间消费则只见 api，08 篇 interests 对照）。依赖解析配置在 `settings.gradle.kts:22-24`（includeGroupByRegex 三段：`com.android.*`/`com.google.*`/`androidx.*` 走本地缓存）。

## 外部连接

依赖图三铁律在源码可验：①所有依赖单向向 core 汇（core 间仅 data←datastore/database/network、ui←designsystem 等白名单边）；②feature 间只走 api（08 篇）；③`build-logic` 是 included build 不进主图（`settings.gradle.kts:18`）。图谱度数 top5（1238 边统计）：Theme.kt 43°/settings.gradle.kts 40°/Topic 38°/NiaApp 22°/MainActivity 17°——依赖图的「物理心脏」与 UI 层的「渲染心脏」分层清晰。

## 数据流

配置期：settings 逐 include→Gradle 生成 TypeSafeAccessors 类→各模块 build.gradle.kts 消费（foryou impl 四连实证）。运行期依赖图与配置期声明一一对应；demo/prod 双源集变体另有 `testDemoImplementation`（`feature/foryou/impl/build.gradle.kts:39`，见 06/08 篇）。文档自举：`Graph.kt:43` 的生成器读同一张图产 README 模块图——图不撒谎（09 篇）。

## 设计决策

- **typesafe 优于字符串**：重构改模块名=编译错误而非运行期 `Project with path ':x' could not be found`——官方对大仓模块化的关键一招。
- **featurePreview 阶梯**：TYPESAFE_PROJECT_ACCESSORS 仍是 preview flag（`settings.gradle.kts:47`）——官方示范「接受 preview 换编译期安全」的取舍。
- **依赖方向审计自动化**：lint 自定义规则+convention 插件双闸（11 篇），拓扑违例在 CI 挡。

## 新人提示

查「谁依赖 X」用 `grep -rn "projects.core.data" --include="*.kts"`（比 IDE Diagrams 快）；新模块必须先进 settings include 才有访问器，否则 build.gradle.kts 引用报 UnresolvedReference；改模块路径要同步改所有消费方访问器——编译器会全列出，放心重构；`build-logic`（`settings.gradle.kts:18`）是唯一不在 35 模块清单里的构建件。
