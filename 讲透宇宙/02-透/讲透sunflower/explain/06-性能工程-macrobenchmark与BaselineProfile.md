# 06 · 性能工程：macrobenchmark 模块与 Baseline Profile

## 角色定位
`:macrobenchmark` 独立模块是 App 的性能实验室：`StartupBenchmarks.kt` 测冷启动耗时、`PlantListBenchmarks.kt`/`PlantDetailBenchmarks.kt` 测列表与详情的帧时长、`BaselineProfileGenerator.kt` 从真机采集 Baseline Profile 规则，产物 `app/src/main/baseline-prof.txt`（9133 行）随 APK 分发让 ART 预编译热路径。三件套（macrobenchmark / Baseline Profile / CI 集成点）是 2022 后 Android 官方性能工程的标准姿势，此仓是参考实现。

## 内部结构
StartupBenchmarks：`:49-56` 三个 @Test 分别以 `CompilationMode.None()/Partial()/Partial(BaselineProfileMode.Disable, 2)` 调私有 `startup()`；`:58-72` 核心是 `benchmarkRule.measureRepeated(packageName, metrics=listOf(StartupTimingMetric()), iterations=5, compilationMode, startupMode=StartupMode.COLD, setupBlock={pressHome()})`，measure 块内 `startActivityAndWait()` 后 `device.wait(Until.hasObject(By.res(packageName, "garden_list")), 5_000)` 等到 `reportFullyDrawn` 内容可见。PlantListBenchmarks：`:37-43` 同样 None/Partial/Full 三档编译模式参数化 `openPlantList()`；`:45-53` `MacrobenchmarkRule.measureRepeated` + StartupMode.COLD 进列表；`:53/69-72` `pressHome()`、`device.wait(Until.hasObject(recyclerHasChild), 5_000)`、`waitForIdle()` 编排用户路径。BaselineProfileGenerator：`:31` `BaselineProfileRule()`；`:34` `rule.collect(PACKAGE_NAME)` 内走真实路径——`:37` pressHome → startActivityAndWait → `:40-41` `findObject(By.descContains("Plant list")).click()` 切页签 → `Thread.sleep(500)` 等动画 → `:46-48` 点列表首项进详情。Utils.kt 提供 selector 与等待复用函数。

## 外部连接
模块声明在 `settings.gradle.kts`（include `:macrobenchmark`），构建配置 `macrobenchmark/build.gradle.kts` 用 com.android.test 插件 + benchmark 源集；目标 App 包名经 `PACKAGE_NAME` 常量锁定（Utils.kt）。产物流：BaselineProfileGenerator 在真机跑完 → 生成 HPL 格式规则（形如 `HPLandroidx/constraintlayout/...;-><init>...`）→ 拷入 `app/src/main/baseline-profile.txt` → app 的 AGP baselineProfile 插件打包进 APK → 安装时 ART 按规则预 AOT 编译。app 模块的 `proguard-rules-benchmark.pro` 专供 benchmark 变体保住反射入口。CI 侧 `.github/workflows/android.yml` 只跑 assembleDebug——性能任务本地跑，未进 CI。

## 数据流
测量流：benchmark 进程经 Instrumentation 附着目标 App → UiAutomator 脚本驱动用户路径 → MacrobenchmarkRule 每迭代强制 compilationMode（None=全 JIT、Partial=部分 AOT、Full=全 AOT）→ StartupTimingMetric 抓 reportFullyDrawn 前耗时 / FrameTimingMetric 抓帧 → 输出 Studio 控制台与 JSON 报告。Profile 流：collect 走一遍路径 → 底层用 `profcollect` 抓系统 trace → 去重编译成方法级 HPL 规则 → `includeInStartupProfile` 的规则进 startup profile 子集（更激进预编译）。对比闭环：`startupCompilationNone` vs `startupCompilationPartial`（带 profile）的差值就是 Baseline Profile 带来的启动收益——三档参数化就是为这张对比表设计的。

## 设计决策
1. **独立模块而非 app 内测试**：benchmark 需要未混淆/受控的 release 变体目标，com.android.test 模块天然隔离，App 代码零侵入。
2. **三档 CompilationMode 参数化**：单一 benchmark 无法回答"收益来自哪"——None/Partial/Full 三点连线才能归因（profile 贡献 vs 全量 AOT 贡献）。
3. **BaselineProfileRule 而非手写 Profmeasure**：声明式 collect 自动处理 trace 抓取/去重/格式化，规则文件可 diff 可入库——性能资产版本化。
4. **9133 行规则全库生效**：baseline-prof.txt 覆盖 androidx 依赖（cardview/constraintlayout 等出现在头部）而非仅自身代码——启动路径大半在框架层，profile 必须覆盖依赖热路径才有意义。
5. **iterations=5**：宏基准统计下限，官方模板值；再低区分不了噪声。

## 新人提示
跑基准要真机或高配模拟器（`./gradlew :macrobenchmark:connectedBenchmarkAndroidTest`），低配设备数据抖动大；首次跑 BaselineProfileGenerator 后把生成的 `.txt` 覆盖 `app/src/main/baseline-prof.txt` 再跑 StartupBenchmarks 对比。改了用户路径（如加屏）记得重新生成 profile，旧规则不覆盖新代码等于白带。`Thread.sleep(500)` 这类硬等待是基准编排的务实妥协（等动画稳定），业务代码里别抄。CI 想加性能门禁可参考 androidx 库的 profileinstaller 校验任务；本仓 android.yml 未做，是留给你练手的空位。
