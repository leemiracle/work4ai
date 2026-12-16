# 02 · 渲染 pass 族：ImagePipeline 三段式与 ImageSource/PickableSource 双继承

## 角色定位

`src/vsr/rendering/pipeline/` 回答一个问题：**一张图从"设备渲染出来的像素"到"屏幕显示/存盘/推流"要经过哪些加工**。答案是三段式流水线——一个 Image Source 生产像素、若干 Image Pass 逐个加工（色调映射、描边、AOV 可视化……）、若干 Image Sink 交出成品（SDL 纹理、网络流）。中枢 `ImagePipeline`（src/vsr/rendering/pipeline/ImagePipeline.h:36）自己不渲染，只管排序、计时、按需分配像素缓冲，行为全在 stage 子类里。它的意义是把"后处理"从设备语义里剥出来：ANARI 设备只管出原图+AOV 通道，色调映射和描边在 Vela 侧用统一算法（CPU/CUDA 双后端，见算法篇）完成——换设备不换观感。

## 内部结构

四块积木在 `ImagePass.h` 里。最底层 `ImageStage`（src/vsr/rendering/pipeline/passes/ImagePass.h:80）：命名的、可独立启停的阶段单元，持尺寸与 enabled 标志，`role()` 纯虚。三个角色子类固定形态——`ImageSource`（ImagePass.h:118）必须写满 color 缓冲并申报 `supportedChannels()`；`ImagePass`（:150）申报 `requiredChannels()`，render 钩子多收跨阶段标量袋 `FrameState`（:60，如 AutoExposurePass 写入的曝光值）；`ImageSink`（:173）只读 const 缓冲、永不改图。

通道经济是核心。`ImageChannels`（ImagePass.h:19-29）是 7 个辅助通道的位掩码：DEPTH/OBJECT_ID/PRIMITIVE_ID/INSTANCE_ID/ALBEDO/NORMAL/HDR_COLOR——color 永远在，其余按需。缓冲结构 `ImageBuffers`（:44-58）里除 color 外所有指针默认 null，注释明确"channel buffers 初始为背景值：无限深度、~0u ID、其余为零"。

具体 pass 按 role 分三堆：**Source 三件**——`AnariSceneRenderPass`（passes/AnariSceneRenderPass.h:29，驱动单个 ANARI Frame 的主力）、`MultiDeviceSceneRenderPass`（passes/MultiDeviceSceneRenderPass.h:24，多设备拼图）、`ExternalFrameSource`（passes/ExternalFrameSource.h:23，吃外部帧）；**Pass 八件**——ToneMap/AutoExposure/OutputTransform/VisualizeAOV/Outline/PrimitiveOutline/BoxOutline/AnariAxes（头文件皆 `struct X : public ImagePass`）；**Sink 两件**——`CopyToSDLTexturePass`（passes/CopyToSDLTexturePass.h:17，受 `ENABLE_SDL` 条件编译，ImagePipeline.h:11-13）与 `CopyFromColorBufferPass`（passes/CopyFromColorBufferPass.hpp:21）。旁支 `WorldBoundsOverlay`（src/vsr/rendering/overlay/WorldBoundsOverlay.h:33）不是 pass，而是构造时往 pipeline 里**塞** pass 的包装器。

`AnariSceneRenderPass` 的双重继承是本篇题眼：`struct AnariSceneRenderPass : public ImageSource, public PickableSource`（AnariSceneRenderPass.h:26）。`PickableSource`（src/vsr/rendering/pick/PickRequest.h:28-39）是个纯接口两方法——`pickImageSize()` + `renderPickSample(pixel)`——只承诺"能对某像素做一次同步拾取渲染"。拆成独立接口是因为拾取能力与像素生产能力正交：`pick()` 自由函数（PickRequest.h:69）只依赖接口，任何未来的 source 实现它即可被拾取，无需继承 AnariSceneRenderPass。

## 外部连接

上游三条输入线：相机/渲染器/世界来自 RenderIndex 的 ANARI 对象镜像（setCamera/setRenderer/setWorld，AnariSceneRenderPass.h:36-38）；`supportedChannels()`（AnariSceneRenderPass.cpp:177）按设备扩展探测申报（谓词 `deviceSupportsExtension()`，AnariSceneRenderPass.h:19）；CUDA 帧通道（"channel.colorCUDA"等，:433-446）决定后续算法跑哪个后端。下游最大消费者是 imgui 窗口族：`Viewport::imagePipeline_populate()`（src/vsr/ui/imgui/windows/Viewport.cpp:392）是标准装配线——setSource AnariSceneRenderPass → addPass AutoExposure/ToneMap/OutputTransform/VisualizeAOV/PrimitiveOutline/Outline → addSink CopyToSDLTexture（:397-425）。窗口族是 `Window` 基类（src/vsr/ui/imgui/windows/Window.h:23，纯虚 buildUI + settings 持久化钩子 :42-51）挂出的 12 个直接子类：DatabaseEditor/Log/Isosurface/LayerTree/CameraPoses/Animations/Timeline/Terminal/MultiDeviceViewport/ObjectEditor/BaseViewport/TransferFunctionEditor，外加 `Viewport : BaseViewport`（Viewport.h:37）——pass 族与窗口族的接合部。拾取终点 `pick()`（src/vsr/rendering/pick/PickRequest.cpp）：钳制像素→取样本→`decodeObjectId` 解码身份→有限深度时用主射线反推世界坐标。

## 数据流

每帧节拍由 `ImagePipeline::render()`（src/vsr/rendering/pipeline/ImagePipeline.cpp:79-116）敲定：无 source 或尺寸为零直接返回（保留上一帧）→ `updateChannels()`（ImagePipeline.cpp:143-163）**收集需求**——遍历启用中的 pass 求通道并集，与 source 支持集求交交给 `source->setChannels()`，再恰好为这些通道背书缓冲——然后 source 渲染、按插入顺序跑 pass、最后跑 sink，每 stage 用 steady_clock 计时进 `m_passTimings`。

Source 内部的帧调度在 `AnariSceneRenderPass::render()`（AnariSceneRenderPass.cpp:380-431）：先处理 `m_pendingRestart`——通道切换推迟到下一次 render 统一重启帧，"至多一次"而非每次切换一次（:381-386 注释）。默认异步模式（`setRunAsync`，:323）合成**上一次调用启动的帧**、随后立刻起下一帧——画面滞后场景一拍，换取 GPU 始终有活在飞；第一帧没东西可显示时用 `vsr::algorithms::cuda::fill`/`cpu::fill` 清零 color（:424-430），算法篇 fill 的消费现场。帧数据经 `anari::map` 拉回（copyFrameData，:433 起，七通道按 CUDA 支持选 `channel.X`/`channel.XCUDA` 名）。拾取完全绕开显示帧：`renderPickSample()`（:227-280）每次新建临时 Frame，共享显示帧的 camera/renderer/world，accumulation=false、只开 DEPTH+三 ID 通道，渲染→等待→只 map 一个像素的四个通道值。注释（:235-240）还记录一个生态观察：按 ANARI 规范这不影响显示帧累积，但 VisRTX/OSPRay/Barney/Visionaray（截至 2026-09）存在无关帧 commit 扰动其他帧的设备 bug。

## 设计决策

- **需求驱动的通道分配**：pass 不预占缓冲，每帧申报 `requiredChannels()`，pipeline 取"需求∩供给"再分配。停用 VisualizeAOVPass，深度/ID 缓冲立刻不背书——内存随功能启停实时伸缩。
- **pick 独立成帧而非读显示帧**：显示帧可能没有 ID 通道、在飞行中、accumulation 被打断会闪屏。临时帧方案让点选查询对交互零干扰；"拾取罕见、全尺寸帧太贵不值得常驻"（:235-237）的取舍写进了注释。
- **接口双继承替代能力标志**：拾取能力用独立纯虚接口而非 dynamic_cast，编译期即可约束，`pick()` 依赖面缩到两个头文件。
- **Sink 只读**：`ImageSink::render(const ImageBuffers&)`（ImagePass.h:173）签名即 const——显示与推流不允许反写流水线，把终端消费者在类型层面钉死。
- **PassTiming 常驻**：逐 stage 计时是默认行为而非调试开关，性能面板是第一公民。

## 新人提示

入手顺序：ImagePass.h 一个文件读到底（三角色+通道语义全在里面），再看 ImagePipeline.cpp 的 116 行实现，对照 Viewport.cpp:392 装配实例。四条红线：①新写 pass 的 `requiredChannels()` 必须随配置动态返回——管线按它决定缓冲生死，写死会让禁用中的功能仍占显存；②`setSource` 返回的指针归 pipeline 所有，第二次 `setSource` 会让旧指针立刻悬空（ImagePipeline.h:41-43 注释）；③调试"画面滞后一帧"先查 `setRunAsync`——异步滞后是设计而非 bug，要"所见即所点"就关它（头文件 :50-56 注释给了 pick 对齐用例）；④通道位掩码比较一律用 `hasChannels()`（ImagePass.h:245-248），直接 `==` 会在多通道组合时静默出错。`CopyToSDLTexturePass` 只在 `ENABLE_SDL` 下编译，无头环境装配时记得换 sink；`getPassTimings()` 的三元组可直接进 UI。
