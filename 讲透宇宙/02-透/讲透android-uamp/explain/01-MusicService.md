# 01 · MusicService.kt——全仓心脏：MediaBrowserServiceCompat 全枢纽

## 角色定位
`common/src/main/java/com/example/android/uamp/media/MusicService.kt`（671 行）是 UAMP 唯一的媒体服务，继承 `MediaBrowserServiceCompat`（L93）。手机 UI、Android Auto、Wear、TV、Assistant、Cast 全部形态都作为它的**客户端**经浏览协议访问同一份曲库与同一个播放会话——它是"一个服务，多个消费者"架构的中心。`open class` 修饰（L93）专为 AutomotiveMusicService 继承叠加登录门禁而设。

## 内部结构
- 生命周期：`onCreate`（L168）搭六件套——MediaSession（L178）→ `sessionToken = mediaSession.sessionToken` 挂服务（L192）→ UampNotificationManager（L200）→ MediaSessionConnector（L214）+ `setPlaybackPreparer(UampPlaybackPreparer())`（L215）/`setQueueNavigator(UampQueueNavigator(mediaSession))`（L216）→ `switchToPlayer`（L218）按投播状态选 CastPlayer/ExoPlayer → `PackageValidator(this, R.xml.allowed_media_browser_callers)`（L224）。`onDestroy`（L249）释放 session 与播放器；`onTaskRemoved`（L234）在任务被划走时借助 player 状态回调决定是否停播。
- 浏览三入口：`onGetRoot`（L267）先 `packageValidator.isKnownCaller` 鉴权（L277），再按 `EXTRA_RECENT` hint 分流 `__RECENT__`/`/` 两个根（L293-294）；`onLoadChildren`（L315）查 BrowseTree 表（L329），RECENT 分支 L323；`onSearch`（L354）应答 Assistant 语音搜索，结果就绪前先返回空 children 再在回调里 `sendResult` 二段提交。
- 四个内部类：`UampCastSessionAvailabilityListener`（L441）监听投播可用性切换播放器（L448/L455）；`UampQueueNavigator`（L459）基于 Timeline 提供队列导航元数据；`UampPlaybackPreparer`（L470）实现 onPrepareFromMediaId（L493）/onPrepareFromSearch（L529）/onPrepareFromUri 空实现（L543）；`PlayerEventListener`（L595）与 `PlayerNotificationListener`（L567）驱动通知显隐（L601/L620）与错误清理（`onPlayerError` L639）。
- 伴生常量：会话事件 `NETWORK_FAILURE`（L658）、Auto 内容样式 hint 四常量（L661-665，LIST/GRID 布局建议）、`UAMP_USER_AGENT = "uamp.next"`（L667）。

## 外部连接
上游依赖 `BrowseTree`（L118 lazy 构建，依赖 JsonSource+recentMediaId）、`UampNotificationManager`、`PackageValidator`、`PersistentStorage`（恢复最近播放）；对客户端暴露 sessionToken 与浏览树；AutomotiveMusicService 覆写它并把 `mediaSession`/`mediaSessionConnector` 提升为 `protected`（L106-107）以便子类扩展。

## 数据流
启动即 onCreate → 构建 BrowseTree（此时 JsonSource 可能未就绪，onLoadChildren 经 `musicSource.whenReady` 挂起）→ 客户端 connect → onGetRoot 鉴权 → onLoadChildren 查表返回 `childrenResult.sendResult` → 客户端点歌 → MediaController 传输控制命令 → Connector 分发到 Preparer → `preparePlaylist`（L486 附近 buildPlaylist/preparePlaylist 组合）→ ExoPlayer 播放 → PlayerEventListener 刷通知/前台服务。下载失败走 `mediaSession.sendSessionEvent(NETWORK_FAILURE, null)`（L334）直达 UI。

## 设计决策
1. **单会话多客户端**：通知、前台服务、MediaSession 全部由服务持有，UI 无任何播放状态真源，避免状态分裂。
2. **Lazy 六件套**：browseTree/exoPlayer（L118/L138）都 `by lazy`，服务冷启动成本可控。
3. **鉴权前置**：白名单检查放在 onGetRoot（连接第一跳），而非每条命令。
4. **搜索二段提交**：onSearch 先回空结果占位，数据到了再补真结果，避免阻塞 binder 线程。
5. **网络失败用会话事件而非回调链**：`sendSessionEvent` 让任何已连接客户端都能收到，无需各自轮询。

## 新人提示
- 读这个文件先抓 onCreate 的六件套再看三个浏览入口，其余都是粘合。
- `onPrepareFromUri` 返回 `Unit`（L543）是刻意的：样本声明不支持 URI 播放，别当成 TODO。
- NETWORK_FAILURE 字符串在 L658，UI 侧 `MusicServiceConnection.networkFailure` 与之配对，改一处必须改两处。
- 此实现是 MediaBrowserCompat 世代，media3 已用 `MediaLibraryService` 取代，移植时六件套顺序仍适用但 API 全换。
