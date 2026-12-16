# 05 · NowPlayingFragmentViewModel.kt——正在播放页的状态合成器

## 角色定位
`app/src/main/java/com/example/android/uamp/viewmodels/NowPlayingFragmentViewModel.kt`（204 行）是"正在播放"页唯一的数据源：把 `MusicServiceConnection` 的两路会话 LiveData（nowPlaying 元数据 + playbackState 状态）合成为 UI 可直接渲染的 `NowPlayingMetadata` 与播放按钮资源 ID，并用 Handler 周期轮询播放位置驱动进度条。它展示的是**无状态 UI + 有状态 ViewModel** 的标准样本。

## 内部结构
- 嵌套数据类 `NowPlayingMetadata`（L59）：id/封面 URI/标题/副标题/时长字符串——`timestampToMSS` 把毫秒格式化成 `%d:%02d`（文案在 app/values/strings.xml）。
- 三个可观察输出：`mediaMetadata`（L82，NowPlayingMetadata）、`mediaPosition`（L84，初始 postValue 0L）、`mediaButtonRes`（L86，初始专辑图标 R.drawable.ic_album_black_24dp 中性态）。
- 轮询引擎：`handler = Handler(Looper.getMainLooper())`（L91）+ `checkPlaybackPosition`（L139）——`postDelayed` 自循环，间隔常量 `POSITION_UPDATE_INTERVAL_MILLIS = 100L`（L203，**100ms 不是每秒**）；`updatePosition` 每拍拿 `playbackState.value?.currentPosition` 推给 mediaPosition。
- 双观察者：`playbackStateObserver`（L96，缺状态回退 `EMPTY_PLAYBACK_STATE`/`NOTHING_PLAYING`）与 `mediaMetadataObserver`（L110）都汇入 `updateState(playbackState, metadata)`（L165）。
- 生命周期：**构造期即订阅**——`private val musicServiceConnection = musicServiceConnection.also { ... }`（L125-131）在属性初始化时 observeForever 双观察者并 `checkPlaybackPosition()` 启动轮询；`onCleared`（L158）反向 removeObserver + `handler.removeCallbacks` 收尾。
- `Factory`（L191）：`ViewModelProvider.NewInstanceFactory` 手工版，由 InjectorUtils 传入 app+connection。

## 外部连接
上游 `MusicServiceConnection.nowPlaying/playbackState`（LiveData 桥自 MediaController 回调）；下游 `NowPlayingFragment`： observes mediaMetadata 渲染封面大图/标题/时长，observes mediaButtonRes 切换播放/暂停图标，observes mediaPosition 更新 SeekBar 进度，拖动 SeekBar 时经 `sendCommand(SEEK_TO)` 回写服务（SEEK_TO 是 MediaSession 标准命令，走 MusicServiceConnection.kt:89 通道）。`InjectorUtils.provideNowPlayingFragmentViewModel`（InjectorUtils.kt:52）负责装配。

## 数据流
服务侧换歌 → onMetadataChanged → nowPlaying LiveData → mediaMetadataObserver → updateState（L165）：`duration != 0L && id != null` 门槛（L171）挡住元数据半成品（流媒体元数据常先到无时长态）→ postValue 完整 NowPlayingMetadata；同时 playbackState.isPlaying 决定按钮图标（L186-190 播放中→ic_pause，否则→ic_play）。位置流独立于事件流：100ms 一拍的轮询读 `PlaybackStateCompat.currentPosition`——位置是客户端本地外推值（上次状态+elapsed），不用等服务推送。

## 设计决策
1. **轮询而非订阅位置事件**：MediaSession 没有连续位置回调，进度条要么客户端外推要么高频查状态；样本选 100ms 轮询简单直观，代价是主线程常驻 handler——生产可用 `playbackState.currentPosition + (now - lastUpdateTime)` 纯外推免轮询。
2. **duration 门槛防闪变**（L171）：时长为 0 的元数据不发布，避免 UI 先渲染空壳再刷新。
3. **构造期 observeForever 而非 Transformations**：源码注释（L113-124）明说"与 MusicServiceConnection 的复杂共舞让 Transformations 不适用"——三路输入合成一路输出且需要持有观察者副本以便 onCleared 反注册，手工 observeForever 是清醒取舍。
4. **图标资源 ID 直接进 LiveData**：把 `isPlaying → drawable` 的映射收在 ViewModel，fragment 零逻辑；初始态用专辑图标而非播放/暂停，避免连接前按钮语义误导。

## 新人提示
- 观察者/轮询在**构造期**就启动——只要 ViewModel 被创建（哪怕界面还没渲染）就开始 100ms 打点，这是样本简化；生产可在 AndroidViewModel+onActive 模式下省掉无 UI 期的空转。
- 100ms 一拍在低端机上会与 UI 渲染抢主线程，SeekBar 平滑靠的是高频而非动画。
- `timestampToMSS` 对超一小时曲目会溢出成 `m:ss` 畸形（分钟数无上限保护），长视频场景要换实现。
- onCleared 忘 removeCallbacks 就是典型 Handler 泄漏——本文件 L158 一带是教科书写法，照抄。
