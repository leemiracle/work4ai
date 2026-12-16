# 03 · PDF 五级瀑布：从 Rust 毫秒级抽取到 OCR 兜底

## 角色定位

`apps/api/src/scraper/scrapeURL/engines/pdf/index.ts`（1128 行，入口 `scrapePDF` 在 `:121`）是 pdf 引擎的全部路由逻辑——它不直接解析 PDF，而是把文件按"大小、类型、模式、预算"路由到五级管线：①Rust 原生快速抽取（毫秒级，text-based 直出）；②fire-pdf by-reference 异步（大文件走 GCS 引用）；③fire-pdf inline（同步或异步 base64）；④RunPod MU OCR（扫描件）；⑤pdf-parse 磁盘直读（兜底）。配套文件群各管一段：`firePDF.ts`（inline 同步）、`fire-pdf/async.ts`（异步作业）、`fire-pdf/by-reference.ts`（引用流）、`runpodMU.ts`（OCR）、`pdfParse.ts`（兜底）。上游是引擎瀑布（第 02 篇）——fire-engine 在场时文件由浏览器预取交接（`pdfPrefetch`），pdf 引擎只做纯解析。

## 内部结构

**入场卫兵**（`index.ts:122-146`）：`useFireEngine` 且无 forceEngine 且 `pdfPrefetch == null` 时直接抛 `PDFAntibotError`——要么浏览器交接为空（null 哨兵，请上层再跑一次浏览器），要么文件该由浏览器去取。跨类型交接（.pdf URL 实际给了 docx）落 `documentPrefetch`，本引擎退场抛 `EngineUnsuccessfulError`。

**取文件**：优先消费 `pdfPrefetch`（先过 `completeTruncatedHandoff` 修复截断，`:297-299`），否则自己 `downloadFile` 直连下载（受 `fetchPdfFileGuardingProxyFailure` 包装，`:96-119`，代理隧道失败转 `PDFFetchProxyError` 让上层换浏览器路由）。下载上限双轨：by-reference 可达时用团队大文件限额 `largePdfLimitBytes`，否则 50MB（`types.ts:89`）。文件头 1024 字节魔数校验（`PDF_SNIFF_WINDOW`，`pdfUtils.ts:1`；校验点 `:317-342`）。

**第①级 Rust 快速抽取**（`index.ts:419-502`）：调 napi 导出的 `processPdf`（`:433-434`，受 `withPdfExtractionPermit` 信号量限流）。资格闸 `getIneligibleReason`（`:78-85`）四条：`pdfType !== "TextBased"`、`confidence < 0.95`（`:82`）、`isComplex`（表格/多栏）、markdown 为空——全过则 markdown 直出。fast 模式遇 Scanned/ImageBased 抛 `PDFOCRRequiredError`（`:494-499`）。OCR/legacy 路径只跑 `detectPdf`（`:388-389`）拿元数据。**为什么 Rust 调用要扔进 tokio blocking pool**：`native/src/pdf.rs:47-49` doc comment 给出论证——抽取是 CPU 密集、大 PDF 可能耗时数十秒，直接跑会冻结 Node.js 事件循环（连同该进程所有在飞请求），所以 `process_pdf`（`pdf.rs:56`）与 `detect_pdf`（`pdf.rs:109`）都包在 `tokio::task::spawn_blocking` 里。解析实现在 crates.io 依赖 `pdf-inspector 1.21.0`（`native/Cargo.toml:16`，pdf.js 的 Rust 港）。

**时间预算闸**（`:528-537`）：需要 MU/兜底时，`effectivePageCount × 150ms`（`types.ts:90`）超过 scrape 超时即抛 `PDFInsufficientTimeError`——等不完就提前拒绝。

**第②级 by-reference**（`:560-636`）：文件 ≥30MB（`FIRE_PDF_MAX_FILE_SIZE`，`types.ts:76`）且 ≤ 团队限额时走 `runFirePdfByReferenceAttempt`（`:612`）。设计要点见 `fire-pdf/by-reference.ts:48` 注释——字节**从不经过本进程**：要么 GCS 服务端 rewrite（`rewritePdfInputForFirePdf`，`by-reference.ts:56`，sha256 钉死防对象被换），要么从临时文件流式上传（`uploadPdfInputForFirePdf`，`:289`，边读边算 sha256、只读一次从不缓冲，`:259` 注释）。ZDR 团队被排除（GCS 输入对象会持久存在）；且有独立开关而非骑在 FIRE_PDF_PERCENT 上——这个尺寸没有备选引擎，采样出局只会退化成 text-only（`:560-566` 注释）。

**第③级 fire-pdf inline**（`:652-888`）：`firePdfInlineUsable`（`:652`）判定 <30MB（或强制时 ≤70MB 硬顶，`types.ts:81`）；base64 只在真有引擎能吃时才物化（`:655-667` 注释：几百 MB 的缓冲+编码只会烧 worker 内存）。inline 再分 sync/async：`decideFirePdfAsyncRoute`（`:732-747`）按服务端百分比、请求 opt-in、剩余时间决定；async 失败且非 pages/blocks 需求回落同步（`:765-795`），瞬时错误再同步重试一次（`:808-830`），彻底失败且未强制则降级 MinerU（`:832-857`）。

**第④级 RunPod MU**（`:933-999`）：`runpodMuUsable`（`:660`）要求 <19MB（`types.ts:72`）且配了 RUNPOD key/pod。Rust 不合格但产出可观的文档跑 shadow 对比（`comparePdfOutputs`，`:936-965`，纯日志观测）。

**第⑤级 pdf-parse**（`:1025-1073`）：`scrapePDFWithParsePDF`（`pdfParse.ts:11`）从磁盘读文件，无 GPU 也可跑。这里藏着本仓最精彩的**bad XRef 零拷贝修法**（`pdfParse.ts:23-35` 注释）：pdf-parse 内置的 pdf.js 1.10 会用 `new value.constructor(value)` 克隆输入；对 Node Buffer 这就是 `new Buffer(...)`，而 4KB 以下数据 Node 从共享 8KB 池里切给它——克隆出来是带非零 byteOffset 的池切片，pdf.js 再按绝对偏移读 `bytes.buffer`，于是**每个 ~4KB 以下的小 PDF 都报 "bad XRef entry"**。修法一行（`pdfParse.ts:35`）：`new Uint8Array(file.buffer, file.byteOffset, file.byteLength)`——同一内存上开 Uint8Array 视图，零拷贝，但让 pdf.js 的克隆变成 `new Uint8Array(...)`，自带独立 ArrayBuffer。另配 `PDF_PARSE_MAX_PAGES = 1000`（`pdfParse.ts:7`）防"小文件声明几十亿页"的恶意走页。

## 外部连接

向上：引擎瀑布经 `scrapeURLWithEngine` 进来；`pdfMaxReasonableTime` 恒 120000ms（`:1126-1128`）。向下：Rust napi crate、fire-pdf 远程服务（base64/引用两种传输）、RunPod serverless GPU、GCS（暂存与 rewrite）。横向：`fire-pdf/cache.ts`（raw-sha 缓存层）、`fire-pdf/routing.ts`（路由观测）、`semaphore.ts`（并发许可）、`shadowComparison.ts`。错误协议：`PDFAntibotError`/`PDFFetchProxyError` 触发上层浏览器重取，`PDFOCRRequiredError` 是 fast 模式的诚实失败，`PDFInsufficientTimeError` 是预算拒绝。

## 数据流

文件获取流：pdfPrefetch（浏览器交接，可能经截断修复）→ 或直连下载（限额分流）→ 魔数校验 → 临时文件。解析决策流是**成本递增的瀑布**：Rust processPdf（本地毫秒级）→ 不合格 → [30MB+] by-reference 异步 / [inline] fire-pdf sync|async（远程 GPU）→ 失败 → RunPod MU OCR → 失败 → pdf-parse（本地 JS）。每级失败留给下一级机会，唯二不落：fast 模式的 OCR 需求（直接报错）与 forceFirePDF（`:1025` 的 `!forceFirePDF` 门）。产出流：`PDFProcessorResult` → 页数对账（`reconcilePageCountWithFirePdf` 等）→ `pdfMetadata` 进 Document → 临时文件 finally 清理（`:1108-1117`）。

## 设计决策

**成本阶梯**：五级按"本地→远程→serverless→JS 兜底"排成本与延迟，Rust 挡住绝大多数 text-based 文档（毫秒级、零网络），OCR 只留给真扫描件。**字节不过进程**：by-reference 的 GCS rewrite/流式上传把大文件内存压力转给存储层，256MB 上限（`types.ts:86`）只是配额语义不是内存语义。**路由决定共享谓词**：`byReferenceReachableForRequest` 同时约束下载准入与路由决定（`:568-575` 注释强调 BY CONSTRUCTION 一致——MinerU 灰度 `mineruDiverted` 用 scrape id 确定性哈希，同一请求在 fire-engine 授予交接时和这里算出同一 verdict）。**零拷贝修 bug 优于换依赖**：XRef 修复不动 pdf-parse 版本，一层视图解决池切片语义——升级 pdf.js 反而是大手术。**US-only/保留容量钉死服务**：processingRestricted 团队只允许 PDF 服务解析（`:258-268`），扫描件无 OCR 时诚实抛 `UsOnlyUnavailableError`（`:1050-1065`）而非降级出空文档。

## 新人提示

读 `scrapePDF` 时把五个 `if (!result ...)` 当章节标记——每级都是"result 还空就试下一级"，`skipOCR`（`:550`，fast 模式跳过整条 OCR 链）是唯一全局旁路。三个坑：①大小常量五个且语义各异（19MB MU/30MB fire-pdf/70MB inline 硬顶/50MB 直连/256MB by-reference，全在 `types.ts:72-89`），改限额先分清路径；②`pdfPrefetch` 的 undefined/null/对象三分在第 01 篇讲过，这里同样致命——`== null` 同时覆盖两者（`:126`），故意的；③异步 fire-pdf 作业在 scrape 超时后**继续跑**（by design），上层用 `meta.largePdfProcessing` 把超时错误升级为"处理中、稍后重试可续接"（第 01 篇 `index.ts:1866-1880`），调试超时别急着杀作业。shadowComparison 只观测不参与路由。
