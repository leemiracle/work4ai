# 06 · AutomotiveMusicService.kt——车机版：登录门禁叠加的服务子类

## 角色定位
`automotive/src/main/java/com/example/android/uamp/automotive/AutomotiveMusicService.kt`（182 行）是 UAMP 对 Android Automotive OS 的定制：直接继承 `MusicService`（L55），把登录态做成媒体会话的**前置门禁**——未登录时会话被置为"认证过期"错误并附带拉起登录页的解析动作，演示车机账号体系如何嫁接到标准媒体服务上。父类注释（L53 附近）明说：不想要登录演示，注释掉 requireLogin 调用即可。

## 内部结构
- 命令常量（文件头）：`LOGIN`（L35）/`LOGOUT`（L38）action 字符串、`LOGIN_EMAIL`（L40）/`LOGIN_PASSWORD`（L41）参数键、`USER_TOKEN`（L183，SharedPreferences 键）；`typealias CommandHandler = (parameters: Bundle, callback: ResultReceiver?) -> Boolean`（L43）。
- `onCreate`（L58）：super 后只做两件事——`registerCustomCommandReceiver(AutomotiveCommandReceiver())`（L60-61）注册命令接收器；`if (!isAuthenticated()) requireLogin()`（L65-66）按需上锁。
- 登录态三函数：`onLogin(email, password)`（L70）把 `"$email:${password.hashCode()}"` 写入 prefs 的 USER_TOKEN（L73，**假登录**，恒返回 true）；`onLogout()`（L78）删 token；`isAuthenticated()`（L91）= prefs contains USER_TOKEN（L92-93 注释建议真系统改用 AccountManager）。
- `requireLogin()`（L101）：构造指向 `SignInActivity` 的 PendingIntent，extras 塞 `ERROR_RESOLUTION_ACTION_LABEL`/`ERROR_RESOLUTION_ACTION_INTENT` 两键（常量 L178/L180），最后 `mediaSessionConnector.setCustomErrorMessage(error_require_login, PlaybackStateCompat.ERROR_CODE_AUTHENTICATION_EXPIRED, extras)`——**把整个会话置为认证过期错误态**。
- `private inner class AutomotiveCommandReceiver : MediaSessionConnector.CommandReceiver`（L132）：`onCommand`（L138）when 分发 `LOGIN -> loginCommand`（L141）/`LOGOUT -> logoutCommand`（L142）/其余返回 false。
- 两个 CommandHandler lambda：`loginCommand`（L147）取参（L148-149）→ onLogin 成功则 `setCustomErrorMessage(null)` 清错（L153）+ `invalidateMediaSessionPlaybackState()`（L154）+ RESULT_OK；失败则 requireLogin + RESULT_CANCELED（L158-160）。`logoutCommand`（L166）→ onLogout + requireLogin + RESULT_OK。

## 外部连接
上游：父类 MusicService（mediaSession/mediaSessionConnector 已提升为 protected，MusicService.kt:106-107，子类可直接触达会话连接器）。下游：`SignInActivity`/`SignInLandingPageFragment`（登录流宿主，`SignInLandingPageFragment.kt:59`，四个 ENABLE_* 编译期开关 L50-53 组合 Google/PIN/QR/账号密码）、`SignInActivityViewModel`（LOGIN 命令经 `MusicServiceConnection.sendCommand` 发出）。清单 `automotive/src/main/AndroidManifest.xml` 声明 uses-feature 汽车硬件 + `automotive_app_desc.xml` 声明 media 类型。

## 数据流
未登录冷启动：onCreate → isAuthenticated 为假 → requireLogin → 会话进入 ERROR_CODE_AUTHENTICATION_EXPIRED + 登录按钮 PendingIntent → 车机系统媒体界面渲染"需要登录"错误卡 → 点击经 PendingIntent 拉起 SignInActivity → 落地页按 ENABLE_* 开关呈现四种登录方式 → 用户名密码路径：SignInActivityViewModel 打包 LOGIN+email/password → sendCommand → AutomotiveCommandReceiver.onCommand 分发 → loginCommand → onLogin 写 USER_TOKEN → 清错误态 + invalidateMediaSessionPlaybackState → 会话恢复可浏览可播；callback RESULT_OK 回传登录页 finish。登出：SettingsFragment logout 偏好 → LOGOUT 命令 → logoutCommand 删 token → requireLogin 重新上锁。

## 设计决策
1. **继承而非复制**：服务六件套（session/connector/通知/鉴权）全复用父类，子类只叠登录一层——父类 `open class` 与 protected 提升的存在意义。
2. **登录态编码为标准错误码**：用 `ERROR_CODE_AUTHENTICATION_EXPIRED` + ERROR_RESOLUTION_ACTION PendingIntent 表达"先登录"，车机系统 UI 无需任何定制就能渲染登录入口——**用既有媒体协议语义承载业务状态**，这是本文件最值得学的一手（比自造"登录节点"更标准）。
3. **命令走 MediaSessionConnector.CommandReceiver 责任链**（而非覆写服务级 onCustomCommand）：返回 true 截停、false 放行，与 ExoPlayer 扩展生态原生兼容；CommandHandler typealias 让 login/logout 都是纯 lambda。
4. **假登录刻意的**：token 只是 `email:password.hashCode()`，无校验无过期，样本聚焦接线不聚焦安全；源码注释自荐 AccountManager。
5. **解锁靠 invalidateMediaSessionPlaybackState**：清错后必须显式失效缓存的状态快照，客户端才会重新拉取——漏调就是"登录成功但界面还锁着"。

## 新人提示
- 想跑通登录流必须真机车机或 Automotive 模拟器，且 Google 登录分支要求 Play Services（`SignInLandingPageFragment.kt:186` checkPlayServices 失败静默隐藏按钮）。
- QR 码是写死的 `chart.apis.google.com` 生成链（QrCodeSignInFragment 经 Glide 加载），非真登录协议。
- `AutomotiveCommandReceiver` 是 MediaSessionConnector 的命令接收器，**不是**系统广播接收器；PIN/QR 手机侧完成后如何回写车机在样本里同样只是写 prefs 演示。
- USER_TOKEN 无过期无刷新，`"$email:${password.hashCode()}"` 会被反编译直接读出，别在任何真实产品里这么存凭据。
