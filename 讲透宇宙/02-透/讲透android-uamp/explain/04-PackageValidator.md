# 04 · PackageValidator.kt——MediaBrowser 调用方证书鉴权器

## 角色定位
`common/src/main/java/com/example/android/uamp/media/PackageValidator.kt`（357 行）是媒体服务对外暴露的**第一道闸**：在 `MusicService.onGetRoot`（MusicService.kt:267-277）里校验每个连接方的包名+签名是否在白名单上，拦截未授权的 MediaBrowser 客户端。媒体服务天生是全系统可见的（exported），没有它任何 app 都能连上来白嫖曲库与播放控制权。

## 内部结构
- 构造（L51 `internal class PackageValidator(context, @XmlRes xmlResId)`）：`buildCertificateAllowList(parser)`（L65 调用，L227 实现）解析 `allowed_media_browser_callers.xml`，产出 `Map<String, KnownCallerInfo>`——包名到"允许签名集合"的映射。
- 双格式白名单解析：`parseV1Tag`（L265，`signatures` 逗号串）与 `parseV2Tag`（L279，`certificates` 子标签数组，每项 name/digest 多元素）——v1 是历史格式，v2 是官方推荐；116 行的白名单文件两种混用，收录 Android Auto(Gearhead)/Wear/Assistant 的包名与签名 SHA-256。
- 校验入口 `isKnownCaller(callingPackage, callingUid)`（L77）：`buildCallerInfo`（L173）取调用方 `PackageInfo` 与签名 → `getSignature`（L217）→ `getSignatureSha256`（L307/L314 两个重载）算摘要 → 平台签名（`getSystemSignature` L299）直接放行，否则查白名单比对包名+摘要。
- 三个私有数据类收尾：`KnownCallerInfo`（L331，包名+签名集）、`KnownSignature`（L337，name+sha256）、`CallerPackageInfo`（L346，被查方现场信息）。
- 调试友好的 `logUnknownCaller`（L155）：陌生调用方被拒时打 INFO 日志，**直接打印可粘贴进白名单的 v2 XML 标签**——把"被拦截"变成"自查素材"。

## 外部连接
输入：`common/src/main/res/xml/allowed_media_browser_callers.xml`（经 `MusicService.onCreate` L224 传入 `R.xml.allowed_media_browser_callers`）；输出：boolean 给 onGetRoot 决定返回可浏览根还是 `null`（null = 拒绝连接）。与 BrowseTree 的 `searchableByUnknownCaller`（BrowseTree.kt:65）配合：未知调用方被拒浏览但 `onSearch` 仍可用（MusicService.kt:281）。

## 数据流
客户端 bindService → 框架回调 onGetRoot(clientPackageName, clientUid, rootHints) → isKnownCaller → PackageManager 拉 GET_SIGNATURES 的 PackageInfo → 签名字节流 X.509 → SHA-256 hex → 与白名单 KnownCallerInfo 的 KnownSignature 集合比对 → true 返回根 ID / false 返回 null，同时 logUnknownCaller 输出对方的 v2 标签。全流程同步执行，包信息有 `PackageManager` 缓存，onGetRoot 每次连接只跑一次。

## 设计决策
1. **签名而不只是包名**：包名可被抢注仿冒，签名 SHA-256 才是身份；平台签名（系统应用）免检是媒体生态惯例——Auto/Wear 系统组件签名随版本变。
2. **v1/v2 双格式兼容**：官方样本历史包袱的处理示范，v2 的 name/digest 结构化格式可读性强，新调用方一律用 v2。
3. **拒绝不抛异常而返回 null root**：MediaBrowserServiceCompat 协议约定，返回 null 即拒绝连接，客户端 `onConnectionFailed` 收场——协议内拒绝比杀连接更干净。
4. **白名单放 XML 资源而非代码**：接入新形态（如新车机厂商助手）只改资源文件，鉴权逻辑零改动。
5. **搜索单独放行**：Assistant 类调用方往往只需要搜歌放歌，给"只搜索不浏览"留门（searchableByUnknownCaller）。

## 新人提示
- 想看自家 app 被拒的真实签名：logcat 过滤 `logUnknownCaller` 输出的标签直接粘进 allowed_media_browser_callers.xml 即可，不用手动算摘要。
- `getPackageInfo` 在新版 Android 已拆 `GET_SIGNING_CERTIFICATES` 通道，本文件用的是旧 `GET_SIGNATURES`——又是弃用世代证据。
- 白名单里 digest 是十六进制小写带冒号与否要与 `getSignatureSha256` 输出格式严格一致，否则永远 mismatch（本实现已对齐，改动时小心）。
- 生产上若曲库含版权内容，鉴权只是访问控制第一层，还需配合服务端 token；本样本无此威胁模型。
