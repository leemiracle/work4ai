# 06 SciVis Studio 本体——共享弹窗 Action 族、ProjectOpDispatcher 五类请求与单车道任务运行器

## 角色定位

SciVis Studio 是 Vela 的旗舰交互应用线：`scivisStudio` 单机工作站（monolith，自持 Project，src/apps/interactive/scivisStudio/，约 1.43 万行）与 `scivisStudioRemote` 客户端-服务器对。本文讲三块横跨两形态的机制：①两 Studio 共用的弹窗族及其 Action 缝；②服务器侧把 43 种请求归类派发的 ProjectOpDispatcher；③承载长任务的单车道 ServerTaskRunner。共享部分拆成两个 OBJECT 库——`vsr_scivis_studio_model`（Project/Dataset/Shot/Rig 纯模型，scivisStudio/CMakeLists.txt:4-35）与 `vsr_scivis_studio_modals`（弹窗 UI，:43-60），monolith 与远程 client 各补"自己的一半"（CMakeLists.txt:39-44 注释明说弹窗"one implementation each, parameterised on BrowseProvider and ModalAction"）。

## 内部结构

**弹窗 Action 族（三缝契约）**：共享弹窗三个——`AddStaticDatasetDialog`、`AddFileAnimationDatasetDialog`、`ProjectLocationDialog`。每个开两条缝：路径来源 `BrowseProvider`，提交去向 `ModalAction`。`ModalAction` 是三段式生命周期契约（modals/ModalAction.h:33-45）：`busy()`（有请求未答，弹窗置灰显示 busyMessage）、`canSubmit()`（宿主能否接请求）、`reset()`（弹窗取消/清空，未决请求作废）。提交结果经 `ActionResult` 函数恰好回一次——提交帧就答（monolith）或落地帧才答（client 等回复）（ModalAction.h:13-18）。底部 UI 统一为 `modalFooter()`，返回三值 `ModalChoice{None, Cancelled, Submitted}`（ModalAction.h:44-48,66-70）。两个宿主各实现一半：monolith 的 `LocalStaticDatasetAction` 等三 Action 一律就地作答、本地文件系统校验（modals/LocalProjectActions.h:23-84）；client 的 `RemoteAction<Action>` 模板混入基类重写四个钩子，请求发出后弹窗置灰保持打开直到回复落地（client/modals/RemoteProjectActions.h:38-56）。

**ProjectOpDispatcher（服务器）**：`ProjectRequest` 是 43 个变体的 `std::variant`（server/ProjectOpDispatcher.h:35-78），每个变体一个 `handle()` 重载（:205-255）。核心抽象是五类 `RequestKind`（:96-112）：`SyncMutating`（同步改 Project）、`SyncReadOnly`（同步只读）、`Task`（排队给任务运行器）、`RenderShot`（带同步前奏的任务）、`Independent`（不碰 Project/Scene，如 Remote Browse 与 CancelTask）。类型→kind 的映射是一张 `VSR_REQUEST_KIND` 宏表（ProjectOpDispatcher.cpp:107-154 起）。三个谓词全部从 kind 读出：`waitsForQueuedTasks`（排队等前面的任务跑完）、`independentOfQueuedTasks`（可从等待中的同步操作后面插队服务——否则排在任务后的同步操作会永远堵死 CancelTask）、`mutatesProject`（渲染期间被拒）（ProjectOpDispatcher.h:118-132）。

**ServerTaskRunner（单车道）**：一个 `std::deque<QueuedTask>` 队列加至多一个运行位（ServerTaskRunner.h:236-239），`runOne()` 每次跑完最老的一个任务并返回"未发送的结局"（:194-198），由 `StudioServer` 的循环在发送前先丢弃渲染期间锁存的（latched）的过期输入（StudioServer.cpp:471-485）。取消是协作式的：IO 线程只置 `std::atomic<uint64_t> m_cancelRequested` 旗标（:244-246），任务体经 `TaskControl::cancelRequested()` 在自然边界（渲染的每帧）轮询自停（:66-89）；`stopAll()` 置 `m_stopAll` 供关停（:190-192）。队列中的任务被取消则直接出队、伪造 `TaskFailed{"cancelled"}`（:131-141）。已结束任务保留 `HISTORY_CAP = 32` 条供断线重连的 bootstrap 重放（:171,209-212）。

## 外部连接

Dispatcher 的 `Host` 结构注入全部环境：`ProjectContext*`、`DataRoots*`（路径沙箱）、`ServerTaskRunner*`、`send` 与 `flushSceneSnapshot` 回调（ProjectOpDispatcher.h:175-183）。任务结局的 `results` 子树携带 RenderShotResult 帧数（protocol/TaskMessages.h:37-56），衔接 07 篇协议族。弹窗族向下依赖 `vsr_io`/`vsr_ui_imgui`（scivisStudio/CMakeLists.txt:57-60）。StudioServer 主循环每迭代固定序列：`applyControlState → bootstrap → flushSceneSnapshot → runOneTask → refreshDatasetAvailability → followProjectRevisions → playback.tick → servicePendingPick → renderAndSendFrame`（StudioServer.cpp:423-460）——任务与帧共用一条线程，"One Server Task per iteration; frames wait while it runs"（:430-431）。

## 数据流

一个"导入数据集"请求的旅程：弹窗点 Import → `modalFooter` 返 Submitted → Action.submit() 发 `ImportStaticDataset`（client）或直调 ProjectContext（monolith）→ IO 线程解码 variant 入队 → 循环线程按到达序 `dispatch`：kind=Task 立即回 TaskStartedResult 并把 body 排进 ServerTaskRunner，运行中经 TaskControl 报进度、结束回 TaskCompleted/TaskFailed。期间任何 `mutatesProject` 请求被 `refuses()` 以 "render in progress" 拒——循环排队前先问，拒绝从不等待（ProjectOpDispatcher.h:188-194）。顺序语义的关键：dispatch 时只做不依赖 Project 的检查（路径在 Data Roots 内），dataset id、工程目录推迟到任务运行时读取——"a task queued ahead of it (an OpenProject, say) may still change the Project"（:156-160）。

## 设计决策

1. **variant+宏表代替 OO 分派**：43 种请求是一个 variant 加每变体一个 handle 重载；`isProjectRequestType`/`decodeProjectRequest` 都从变体派生，"加请求只改 variant 一处"（ProjectOpDispatcher.h:80-89）。kind 表与 handler 表分离，顺序语义（waits/refuse）可独立演进。
2. **单车道而非线程池**：任务与渲染共线程、逐迭代跑一个，直接消灭 Project 并发读写问题——互斥只剩 IO→loop 的原子旗标；代价是长任务期间帧暂停，这对渲染型任务本就是期望行为。
3. **快照靠 revision 而非操作自报**：Dispatcher 不决定是否发快照，"every mutation the context makes moves its revision()"，循环按 revision 变化发 ProjectSnapshot——连失败的导入留下 ImportFailed 记录也算变化（ProjectOpDispatcher.h:137-147），漏发快照在结构上不可能。
4. **协作取消三态应答**：CancelTask 的回答取决于任务体是否尊重旗标——body 报 Cancelled 则答 ok，Completed 则答 "task already finished"（ServerTaskRunner.h:135-141），把"取消是请求不是保证"显式建模进协议。
5. **弹窗共享的收益账**：README 记录反面教训——两个手写客户端曾让"每个协议改两遍，milestone 7 付了三次代价"（test_client/README.md:19-22），共享弹窗族是同一哲学在 UI 侧的延伸。

## 新人提示

- 头文件注释就是设计文档：ProjectOpDispatcher.h:134-172 与 ServerTaskRunner.h:118-165 两段大注释把顺序/取消/重放语义写得比文档还细，改行为前必读。
- 勘误一处：ProjectOpDispatcher.h:31-34 注释说 ProjectRequest 覆盖 "types 20..61, 63"，实际 `RequestArrayData`（wire 值 64）也在 variant 内且 kind 为 SyncReadOnly（ProjectOpDispatcher.cpp:154）；Pick（62）才是唯一不走的例外（由循环的 servicePendingPick 处理，StudioServer.cpp:448）。读注释时以 variant 定义为准。
- 加新 Project Op 检查单：X 宏表加行（07 篇）→ variant 加变体 → VSR_REQUEST_KIND 定 kind → 写 handle 重载 → 自问三个谓词语义是否成立。
- 排查"任务卡死"先看三处：body 是否在长循环里漏了 `task.cancelRequested()` 轮询；exclusive 任务的过期输入是否被 discardStaleInputs 清掉（StudioServer.cpp:477-481）；客户端是否在等一个已被 dropQueued 静默丢弃的会话任务（ServerTaskRunner.h:203-207）。
- 单机 Studio 与远程 client 的行为差异几乎全收敛在两个 Action 实现里；修弹窗 bug 先判断在哪一半——"就地作答"还是"等回复"。
