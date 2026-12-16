# 讲透 android-uamp——Universal Android Music Player 知识库

> 源仓：/usr-data/data2/repos/android-repo/uamp（github.com/android/uamp，commit `9498d991`）。
> Google 官方音频媒体应用样本：一份代码服务手机/平板/Auto/Wear/TV/Cast/Assistant 七形态，MediaBrowserServiceCompat + ExoPlayer 2.11.7 世代（已弃用，学习接线思想用）。
> 字数口径：不计空格总字符（Gymnasium 轮钉版验收口径）。

## 全链状态表

| 步骤 | 状态 | 产物 |
|---|---|---|
| understand 批分析 | ✅ 16/16 批 | 仓内 `.understand-anything/intermediate/batch-*.json`（本轮前置已落盘） |
| merge | ✅ | 242 节点 / 349 边（2 条悬空边按预期 drop） |
| layers | ✅ 13 层 | L01 工程根与构建 CI → L02 文档 → L03 app 入口 → L04 app 浏览/正在播放 UI → L05 app ViewModel/DI → L06 app 视觉资源 → L07 common 骨架 → L08 桥梁与扩展库 → L09 播放服务核心 → L10 媒体库数据源 → L11 Automotive 服务与设置 → L12 Automotive 登录流 → L13 Automotive 主题资源与模板测试（242/242 节点全覆盖断言通过） |
| tour | ✅ 15 步 | 定位→构建→入口→浏览链路→正在播放→DI 桥梁→服务核心→浏览树→数据源→封面代理→通知/持久化→鉴权→Cast→Automotive→CI |
| finalize | ✅ 0 issues / 0 warnings | `knowledge-graph.json` + `meta.json` + `fingerprints.json`（127 文件基线@9498d991） |
| ONBOARDING | ✅ 8 节 4998 字符 35 锚 | `onboarding/ONBOARDING.md`（锚全量终验 0 坏） |
| explain | ✅ 6 篇 2000-3500 字符 | `explain/`：01-MusicService / 02-MusicServiceConnection / 03-BrowseTree / 04-PackageValidator / 05-NowPlayingFragmentViewModel / 06-AutomotiveMusicService（六节结构，35 锚终验 0 坏） |
| deepwiki | ➖ 不适用 | android org 轮未收录（1212 未收录清单内），understand 图谱为唯一知识源 |

## 图谱指纹

- 节点 242 = file 50 + config 75 + function 58 + class 52 + document 5 + pipeline 2；边 349。
- 图谱在源仓 `.understand-anything/knowledge-graph.json`，本目录同步副本；`fingerprints.json` 支持 127 文件增量更新。

## 源码级勘误与关键发现（写作期核实）

1. **NowPlayingFragmentViewModel 轮询是 100ms**（`POSITION_UPDATE_INTERVAL_MILLIS = 100L`，L203），非直觉的每秒；observeForever 挂在**构造期属性初始化器**（L125-131）而非 LiveData.onActive——源码注释明说 Transformations 不适用的取舍。
2. **AutomotiveMusicService.requireLogin 不是浏览树替换**：实现是 `setCustomErrorMessage(ERROR_CODE_AUTHENTICATION_EXPIRED, extras)` + 登录 PendingIntent（L101），走 Automotive OS 标准认证错误协议；命令接收器是 `MediaSessionConnector.CommandReceiver` 内部类（L132）而非服务级 onCustomCommand、更非广播接收器。
3. **假登录**：`onLogin` 把 `"$email:${password.hashCode()}"` 直接写 SharedPreferences（L70-73），无校验无过期；源码注释自荐 AccountManager。
4. **换歌单锚**：变量名是 `remoteJsonSource`（MusicService.kt:124-125），FAQs 里的说法与代码一致但常被误写为 remoteJsonSourceUrl。
5. **模板测试遗留**：automotive ExampleInstrumentedTest 期望包名 `com.example.automotive` 与实际 applicationId 不符；全仓唯一真测试是 MusicSourceTest（162 行 6 用例）。
6. `onPlayerError`（L639）只弹 Toast，不清理会话状态——排查播放错误时别找错地方。
