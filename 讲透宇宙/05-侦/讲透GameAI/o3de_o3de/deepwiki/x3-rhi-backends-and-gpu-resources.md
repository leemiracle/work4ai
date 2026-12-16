<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · extra page RHI Backends and GPU Resources · fetched 2026-11-12 -->

# RHI Backend and GPU Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/3rdParty/vulkan-memory-allocator/CMakeLists.txt
- Code/3rdParty/vulkan-memory-allocator/LICENSE.txt
- Code/3rdParty/vulkan-memory-allocator/PackageInfo.json
- Code/3rdParty/vulkan-memory-allocator/files.cmake
- Code/Framework/AzCore/Tests/AZStd/Atomics.cpp
- Code/Framework/AzFramework/Platform/Linux/AzFramework/API/ApplicationAPI_Linux.h
- Code/Framework/AzFramework/Platform/Mac/AzFramework/Input/Devices/Keyboard/InputDeviceKeyboard_Mac.mm
- Code/LauncherUnified/Platform/Mac/launcher_project_mac.cmake
- Code/LauncherUnified/Platform/iOS/launcher_project_ios.cmake
- Code/LauncherUnified/launcher_generator.cmake
- Gems/Atom/Feature/Common/Assets/Passes/ReflectionCopyFrameBuffer.pass
- Gems/Atom/Feature/Common/Assets/Shaders/ImGui/ImGui.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/MorphTargets/MorphTargetCS.shader
- Gems/Atom/Feature/Common/Assets/Shaders/MorphTargets/MorphTargetSRG.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/PostProcessing/LuminanceHeatmap.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/PostProcessing/LuminanceHistogramGenerator.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/PostProcessing/LuminanceHistogramGenerator.shader
- Gems/Atom/Feature/Common/Assets/Shaders/SkinnedMesh/LinearSkinningPassSRG.azsli
- Gems/Atom/Feature/Common/Code/Source/ImGui/ImGuiPass.cpp
- Gems/Atom/Feature/Common/Code/Source/ImGui/ImGuiPass.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/Base.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/DeviceFeatures.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/Limits.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/RenderStates.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/BufferFrameAttachment.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/CommandList.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/CommandQueue.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/Device.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/DeviceSwapChain.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/FrameAttachment.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/FrameGraphAttachmentDatabase.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/FrameGraphAttachmentInterface.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/FrameGraphCompiler.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/FrameGraphExecuter.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/FrameScheduler.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ImageFrameAttachment.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/MemorySubAllocator.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ObjectCollector.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/RHIMemoryStatisticsInterface.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/RHISystem.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/RHISystemInterface.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ScopeProducer.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ScopeProducerEmpty.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/SwapChain.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/TransientAttachmentPool.h
- Gems/Atom/RHI/Code/Source/RHI/AsyncWorkQueue.cpp
- Gems/Atom/RHI/Code/Source/RHI/BufferFrameAttachment.cpp
- Gems/Atom/RHI/Code/Source/RHI/CommandQueue.cpp
- Gems/Atom/RHI/Code/Source/RHI/Device.cpp
- Gems/Atom/RHI/Code/Source/RHI/DeviceSwapChain.cpp
- Gems/Atom/RHI/Code/Source/RHI/FrameGraphAttachmentDatabase.cpp
- Gems/Atom/RHI/Code/Source/RHI/FrameGraphCompiler.cpp
- Gems/Atom/RHI/Code/Source/RHI/FrameScheduler.cpp
- Gems/Atom/RHI/Code/Source/RHI/RHISystem.cpp
- Gems/Atom/RHI/Code/Source/RHI/ScopeProducer.cpp
- Gems/Atom/RHI/Code/Source/RHI/SwapChain.cpp
- Gems/Atom/RHI/Code/Source/RHI/TransientAttachmentPool.cpp
- Gems/Atom/RHI/Code/Tests/Device.cpp
- Gems/Atom/RHI/Code/Tests/Device.h
- Gems/Atom/RHI/Code/Tests/FrameGraphTests.cpp
- Gems/Atom/RHI/Code/Tests/FrameSchedulerTests.cpp
- Gems/Atom/RHI/Code/Tests/RHITestFixture.h
- Gems/Atom/RHI/DX12/3rdParty/FindD3D12MemoryAllocator.cmake
- Gems/Atom/RHI/DX12/3rdParty/Installer/FindD3D12MemoryAllocator.cmake
- Gems/Atom/RHI/DX12/Code/CMakeLists.txt
- Gems/Atom/RHI/DX12/Code/Source/Platform/Windows/RHI/Device_Windows.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/CommandList.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/DX12/Code/Source/RHI/CommandQueueContext.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/Conversions.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/Conversions.h
- Gems/Atom/RHI/DX12/Code/Source/RHI/Device.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/Device.h
- Gems/Atom/RHI/DX12/Code/Source/RHI/FrameGraphExecuter.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/FrameGraphExecuter.h
- Gems/Atom/RHI/DX12/Code/Source/RHI/MemoryView.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ArgumentBuffer.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ArgumentBuffer.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/AsyncUploadQueue.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/BufferPoolResolver.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/BufferPoolResolver.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandList.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandQueue.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandQueueContext.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/Conversions.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/Device.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/Device.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuteGroup.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuteGroupHandler.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuteGroupHandler.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuter.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuter.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/MemoryPageAllocator.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/Metal.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/PipelineLayout.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/RenderPassBuilder.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ShaderResourceGroup.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ShaderResourceGroup.h
- Gems/Atom/RHI/Null/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/Null/Code/Source/RHI/Device.cpp
- Gems/Atom/RHI/Null/Code/Source/RHI/Device.h
- Gems/Atom/RHI/Vulkan/Code/CMakeLists.txt
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandQueue.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Conversion.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Conversion.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuteGroup.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuteGroup.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuteGroupHandler.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuter.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuter.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Instance.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Instance.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/PhysicalDevice.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/PhysicalDevice.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Queue.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Vulkan.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Vulkan.h
- Gems/Atom/RHI/Vulkan/Code/atom_rhi_vulkan_reflect_common_files.cmake
- Gems/Atom/RPI/Code/Tests/Common/RHI/Factory.cpp
- Gems/Atom/RPI/Code/Tests/Common/RHI/Stubs.h
- Gems/Atom/Utils/Code/Include/Atom/Utils/ImGuiTransientAttachmentProfiler.h
- Gems/Atom/Utils/Code/Include/Atom/Utils/ImGuiTransientAttachmentProfiler.inl
- Gems/LmbrCentral/Code/Platform/Linux/lrelease_linux.cmake
- Gems/LmbrCentral/Code/Platform/Mac/lrelease_mac.cmake
- Gems/LmbrCentral/Code/Platform/Windows/lrelease_windows.cmake
- cmake/Platform/Android/PAL_android.cmake
- cmake/Platform/Linux/PAL_linux.cmake
- cmake/Platform/Mac/Configurations_mac.cmake
- cmake/Platform/Mac/PAL_mac.cmake
- cmake/Platform/Windows/PAL_windows.cmake
- cmake/Platform/iOS/PAL_ios.cmake
- cmake/Platform/iOS/Toolchain_ios.cmake

</details>



The Render Hardware Interface (RHI) abstraction layer provides a unified, backend-agnostic API for interacting with various modern graphics APIs (Vulkan, DirectX 12, Metal) and hardware platforms. It manages physical and logical devices, swap chains, command lists, frame graph execution, and GPU memory resource allocations for the Atom Rendering System.

---

## RHI Architecture Overview

The RHI is structured into a common interface layer (`AZ::RHI`) and specific backend implementations (`Vulkan`, `DX12`, `Metal`). It manages device lifecycle, memory allocation, command submission, and synchronization.

### System Hierarchy and Code Entities
The following diagram illustrates the relationship between the abstract RHI interfaces and their concrete backend implementations using precise code identifiers.

**Diagram: RHI Abstraction to Backend Mapping**
```mermaid
graph TD
    subgraph "RHI Common Interface"
        A["RHI::Factory"]
        B["RHI::Device"]
        C["RHI::CommandList"]
        D["RHI::SwapChain"]
        E["RHI::PhysicalDevice"]
    end

    subgraph "Vulkan Backend"
        VA["Vulkan::Instance"]
        VB["Vulkan::Device"]
        VC["Vulkan::CommandList"]
        VD["Vulkan::SwapChain"]
        VE["Vulkan::PhysicalDevice"]
    end

    subgraph "DX12 Backend"
        DB["DX12::Device"]
        DC["DX12::CommandList"]
        DD["DX12::SwapChain"]
        DE["DX12::PhysicalDevice"]
    end

    subgraph "Metal Backend"
        MB["Metal::Device"]
        MC["Metal::CommandList"]
        MD["Metal::SwapChain"]
    end

    A -- "Creates" --> B
    B -- "Inherits" --> VB
    B -- "Inherits" --> DB
    B -- "Inherits" --> MB
    C -- "Inherits" --> VC
    C -- "Inherits" --> DC
    C -- "Inherits" --> MC
```
Sources: `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.cpp:51-54]()`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/PhysicalDevice.h:79-80]()`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp:43-46]()`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp:50-53]()`.

---

## Device Management

Device management begins with the enumeration of physical hardware via `RHI::PhysicalDevice` and culminates in the initialization of a logical device (`RHI::Device`).

### Physical Device Enumeration
Backends implement `RHI::PhysicalDevice::Enumerate()` to discover available GPUs. 
- In **Vulkan**, `Vulkan::PhysicalDevice::Enumerate()` calls `instance.GetContext().EnumeratePhysicalDevices()` to populate a list of `VkPhysicalDevice` handles `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/PhysicalDevice.cpp:26-47]()`.
- Hardware capabilities (e.g., `samplerAnisotropy`, `textureCompressionBC`, `rayTracingPipeline`) are queried and stored in `m_enabledDeviceFeatures` `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.cpp:100-142]()`.
- The `Vulkan::PhysicalDevice` class maintains internal structures for `VkPhysicalDeviceMemoryProperties` and `VkPhysicalDeviceLimits` `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/PhysicalDevice.cpp:76-85]()`.

### Logical Device Initialization
The logical device (`RHI::Device`) is the primary interface for resource creation and state management.
- **Vulkan:** `Vulkan::Device::InitInternal()` builds queue info, loads required layers/extensions like `VK_KHR_SWAPCHAIN_EXTENSION_NAME`, and configures `LoaderContext` `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.cpp:62-96]`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.cpp:81-85]()`.
- **DX12:** Platform-specific memory stats and heap parameters are compiled via `Platform::DeviceCompileMemoryStatisticsInternal()` `[Gems/Atom/RHI/DX12/Code/Source/Platform/Windows/RHI/Device_Windows.cpp:32-53]()`.

Sources: `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/PhysicalDevice.cpp:26-69]()`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/Device.cpp:79-150]()`, `[Gems/Atom/RHI/DX12/Code/Source/Platform/Windows/RHI/Device_Windows.cpp:32-53]()`.

---

## Swap Chains and Presentation

The Swap Chain manages the rotation of back buffers for display, abstracting native presentation mechanisms such as `VkSwapchainKHR`.

### Initialization and Recreation
`RHI::SwapChain` is initialized using a `RHI::SwapChainDescriptor`.
- **Vulkan Implementation:** `Vulkan::SwapChain::InitInternal()` creates the `VkSwapchainKHR` and hooks into presentation command queues `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp:108-147]()`.
- **Recreation:** When window resizing or vsync changes occur, `SwapChain::ProcessRecreation()` invalidates old swapchain handles and re-initializes internal images `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp:76-91]()`.

### XR Support
When `m_isXrSwapChain` is enabled, the swap chain bypasses internal image allocation and instead queries native images from the runtime via `GetXRSystem()->GetSwapChainImage()` `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp:175-185]()`.

Sources: `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp:43-147]()`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/SwapChain.cpp:166-185]()`.

---

## Command List Execution

Command lists (`RHI::CommandList`) record GPU operations including rendering passes, compute dispatches, and copy transfers.

### Command Recording Workflow
The recording process involves setting states and dispatching copy or draw operations through specific API calls.

| Function / Class | Role / Description |
| :--- | :--- |
| `CommandList::Init` | Initializes the native command buffer and checks feature support like predication `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp:55-68]()`. |
| `CommandList::SetViewports` | Sets active viewports on the command state `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp:82-85]()`. |
| `CommandList::Submit` | Handles transfer operations such as buffer copies and buffer-to-image updates `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp:102-128]()`. |

**Diagram: Command List Execution Flow**
```mermaid
sequenceDiagram
    participant RPI as "RPI::Pass"
    participant RHI as "RHI::CommandList"
    participant VK as "Vulkan::CommandList"
    participant GPU as "GladVulkanContext"

    RPI->>RHI: "SetViewports(rhiViewports, count)"
    RHI->>VK: "SetViewports()"
    VK->>GPU: "CmdSetViewport()"

    RPI->>RHI: "Submit(copyItem, submitIndex)"
    RHI->>VK: "Submit()"
    VK->>GPU: "CmdCopyBuffer() or CmdCopyBufferToImage()"
    
    RPI->>RHI: "Reset()"
    RHI->>VK: "Reset()"
```
Sources: `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp:55-128]()`.

---

## GPU Resource Management

Resources (Buffers, Images, and Views) are managed via pools, frame schedulers, and memory allocators.

### Frame Scheduler and Execution
The `RHI::FrameScheduler` coordinates frame graph compilation and execution `[Gems/Atom/RHI/Code/Source/RHI/FrameScheduler.cpp:40-114]()`. 
- `RHI::RHISystem::Init()` sets up bindless SRG layouts, pipeline state caches, and transient attachment pool parameters `[Gems/Atom/RHI/Code/Source/RHI/RHISystem.cpp:48-117]()`.
- `Vulkan::FrameGraphExecuter` partitions scopes and manages command lists based on cost heuristics and item counts `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuter.cpp:61-133]()`.

Sources: `[Gems/Atom/RHI/Code/Source/RHI/RHISystem.cpp:48-117]()`, `[Gems/Atom/RHI/Code/Source/RHI/FrameScheduler.cpp:40-114]()`, `[Gems/Atom/RHI/Vulkan/Code/Source/RHI/FrameGraphExecuter.cpp:61-133]()`.

---

