<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · extra page Graphics Hardware Abstraction · fetched 2026-11-12 -->

# Graphics Hardware Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.AssetCompiler/LogListenerRedirectToAction.cs
- sources/core/Stride.Core/Diagnostics/ConsoleLogListener.cs
- sources/core/Stride.Core/Diagnostics/DebugLogListener.cs
- sources/core/Stride.Core/Diagnostics/LogListener.cs
- sources/core/Stride.Core/ThreadThrottler.cs
- sources/engine/Stride.Assets.Tests/TestMaterialGenerator.cs
- sources/engine/Stride.Assets/Materials/MaterialAssetCompiler.cs
- sources/engine/Stride.Foundation/Effects/ParameterCollectionExtensions.cs
- sources/engine/Stride.Games/GameBase.cs
- sources/engine/Stride.Games/GameGraphicsParameters.cs
- sources/engine/Stride.Games/GameSystemBase.cs
- sources/engine/Stride.Games/GameWindowRenderer.cs
- sources/engine/Stride.Games/GraphicsDeviceManager.cs
- sources/engine/Stride.Games/IDrawable.cs
- sources/engine/Stride.Games/IGameSystemBase.cs
- sources/engine/Stride.Graphics/CommandList.DebugScope.cs
- sources/engine/Stride.Graphics/DebugScopeFrame.cs
- sources/engine/Stride.Graphics/Direct3D/ComPtrEqualityComparer.cs
- sources/engine/Stride.Graphics/Direct3D/ComPtrHelpers.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/DisplayMode.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/DxgiConstants.cs
- sources/engine/Stride.Graphics/Direct3D/GraphicsAdapter.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsDevice.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsOutput.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsResource.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/GraphicsResourceBase.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/QueryPool.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/SamplerState.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D11/Texture.Direct3D11.cs
- sources/engine/Stride.Graphics/Direct3D12/GraphicsOutput.Direct3D12.cs
- sources/engine/Stride.Graphics/DisplayMode.cs
- sources/engine/Stride.Graphics/GraphicsAdapter.cs
- sources/engine/Stride.Graphics/GraphicsAdapterFactory.cs
- sources/engine/Stride.Graphics/GraphicsDevice.DebugScope.cs
- sources/engine/Stride.Graphics/GraphicsDeviceException.cs
- sources/engine/Stride.Graphics/GraphicsOutput.cs
- sources/engine/Stride.Graphics/GraphicsPresenter.cs
- sources/engine/Stride.Graphics/PresentInterval.cs
- sources/engine/Stride.Graphics/PresentationParameters.cs
- sources/engine/Stride.Graphics/Rational.cs
- sources/engine/Stride.Graphics/RenderTargetGraphicsPresenter.cs
- sources/engine/Stride.Graphics/Vulkan/DisplayMode.Vulkan.cs
- sources/engine/Stride.Graphics/WindowHandle.cs
- sources/engine/Stride.Rendering/Rendering/EffectSystem.cs
- sources/engine/Stride.Rendering/Rendering/Lights/LightShaderGroupDynamic.cs
- sources/engine/Stride.Rendering/Rendering/Material.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialBlendLayer.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialClearCoatFeature.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialGeneratorContext.cs
- sources/engine/Stride.Rendering/Rendering/Materials/MaterialSpecularThinGlassModelFeature.cs
- sources/engine/Stride.Rendering/Rendering/QueryManager.cs

</details>



## Purpose and Scope

This document describes Stride's hardware abstraction layer for graphics adapters (GPUs), their attached outputs (monitors/displays), and display mode management. It covers adapter enumeration, output discovery, display mode querying, debug helpers, swap chain presentation, and how these components integrate with the graphics presentation system and windowing platforms.

For information about graphics device initialization and command recording, see Graphics Device and Command Lists. For information about the overall graphics system architecture, see Graphics System.

---

## Architecture Overview

Stride's graphics hardware abstraction is organized into three primary layers that represent the physical hardware hierarchy, integrated with `GameBase` and `GraphicsDeviceManager` for lifecycle management.

```mermaid
graph TB
    subgraph "Hardware Discovery Layer"
        Factory["GraphicsAdapterFactory<br/>(Static Factory)"]
    end
    
    subgraph "Adapter Layer"
        Adapter1["GraphicsAdapter<br/>(GPU/Display Subsystem)"]
        Adapter2["GraphicsAdapter<br/>(Integrated GPU)"]
    end
    
    subgraph "Output Layer"
        Output1["GraphicsOutput<br/>(Primary Monitor)"]
        Output2["GraphicsOutput<br/>(Secondary Monitor)"]
    end
    
    subgraph "Presentation Layer"
        GDM["GraphicsDeviceManager"]
        Presenter["SwapChainGraphicsPresenter"]
        Window["GameWindow<br/>(SDL/WinForms)"]
    end
    
    Factory -->|"Enumerate"| Adapter1
    Factory -->|"Enumerate"| Adapter2
    
    Adapter1 -->|"Attached to"| Output1
    Adapter1 -->|"Attached to"| Output2
    
    GDM -->|"Manages"| Presenter
    Presenter -->|"Presents to"| Window
    GDM -->|"Uses"| Adapter1
```

**Sources:** [sources/engine/Stride.Graphics/GraphicsAdapterFactory.cs:9-97](), [sources/engine/Stride.Graphics/GraphicsAdapter.cs:8-39](), [sources/engine/Stride.Graphics/GraphicsOutput.cs:9-66](), [sources/engine/Stride.Games/GraphicsDeviceManager.cs:40-113]()

---

## Graphics Adapter Factory

### Factory Initialization

The `GraphicsAdapterFactory` class provides static access to all graphics adapters. On Direct3D, it initializes a native `IDXGIFactory1` and uses it to enumerate hardware.

```mermaid
graph LR
    subgraph "GraphicsAdapterFactory.Direct3D.cs"
        Initialize["InitializeInternal()"]
        CreateFactory["CreateDxgiFactory()"]
        Enum["EnumerateAdapters()"]
    end

    subgraph "Native DXGI"
        DXGI_API["DXGI.GetApi()"]
        IDXGIFactory["IDXGIFactory1/2/6"]
    end

    Initialize --> CreateFactory
    CreateFactory --> DXGI_API
    DXGI_API -->|"Returns"| IDXGIFactory
    Initialize --> Enum
    Enum -->|"Calls"| IDXGIFactory
```

**Key Logic:**
- **Software Rendering:** If the environment variable `STRIDE_GRAPHICS_SOFTWARE_RENDERING` is "1", it attempts to enumerate WARP adapters [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:61-64]().
- **GPU Preference:** On systems supporting DXGI 1.6+, it uses `GpuPreference.HighPerformance` to sort adapters [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:65-66]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:53-102](), [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapterFactory.Direct3D.cs:153-181]()

---

## Graphics Adapter and Output Management

### Adapter Properties and Memory
Each `GraphicsAdapter` exposes detailed memory statistics retrieved from `AdapterDesc1` [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapter.Direct3D.cs:133-145]():
- `DedicatedVideoMemory`: Physical VRAM.
- `DedicatedSystemMemory`: System RAM reserved for the GPU.
- `SharedSystemMemory`: Dynamic system RAM shared between CPU/GPU.

### Output and HDR Support
A `GraphicsOutput` (representing a monitor) tracks HDR capabilities via `IDXGIOutput6` [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:117-154]().
- **HDR Detection:** `SupportsHDR` is true if `ColorSpace` is `Rgb_Full_G2084_None_P2020` [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:123-123]().
- **Luminance:** Exposes `MinLuminance`, `MaxLuminance`, and `MaxFullFrameLuminance` in nits [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:136-154]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/GraphicsAdapter.Direct3D.cs:81-111](), [sources/engine/Stride.Graphics/Direct3D/GraphicsOutput.Direct3D.cs:103-123]()

---

## Swap Chain and Presentation

The `SwapChainGraphicsPresenter` is the concrete implementation of `GraphicsPresenter` for windowed or fullscreen display.

### Implementation Flow

```mermaid
graph TD
    subgraph "SwapChainGraphicsPresenter.Direct3D.cs"
        Constructor["Constructor"]
        CreateSC["CreateSwapChain()"]
        Present["Present()"]
    end

    subgraph "DXGI SwapChain"
        IDXGISC["IDXGISwapChain1"]
        SC_Desc["SwapChainDesc1"]
    end

    Constructor --> CreateSC
    CreateSC -->|"Fills"| SC_Desc
    CreateSC -->|"Calls Factory"| IDXGISC
    Present -->|"Calls"| IDXGISC
```

**Key Features:**
- **Flip Model Support:** The presenter checks for `flipModelSupport` and `tearingSupport` to enable modern DXGI features [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:131-131]().
- **Back Buffer Management:** It initializes a `Texture` object from the native swap chain's back buffer using `InitializeFromImpl` [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:139-147]().
- **Vertical Sync:** Managed via `PresentInterval` and the `Present` call to DXGI [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:129-129]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/SwapChainGraphicsPresenter.Direct3D.cs:53-157](), [sources/engine/Stride.Graphics/GraphicsPresenter.cs:46-112]()

---

## Debug Helpers

Stride includes platform-specific debugging utilities for native graphics APIs to assist developers in tracking resource lifetimes and naming objects in graphics debuggers (such as PIX or RenderDoc).

### Direct3D Debug Naming (`DebugHelpers`)
The `DebugHelpers` class provides extension methods on `ComPtr<T>` to assign debug names using `WKPDID_D3DDebugObjectName` for DXGI objects and D3D11/D3D12 device children [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:30-96]().

```mermaid
graph TD
    subgraph "DebugHelpers.Direct3D.cs"
        SetDebugName["SetDebugName<T>()"]
        CheckVtbl["Switch on COM Vtbl"]
        DXGIObj["IDXGIObject.SetPrivateData"]
        D3D11Obj["ID3D11DeviceChild.SetPrivateData"]
        D3D12Obj["ID3D12DeviceChild.SetName"]
    end

    SetDebugName --> CheckVtbl
    CheckVtbl -->|"IDXGIObject"| DXGIObj
    CheckVtbl -->|"ID3D11DeviceChild"| D3D11Obj
    CheckVtbl -->|"ID3D12DeviceChild"| D3D12Obj
```

- **`LogDebugNames`:** A static flag (`DebugHelpers.LogDebugNames`) allowing verbose logging of debug object name assignments to the debug output window [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:26-26], [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:101-107]().

**Sources:** [sources/engine/Stride.Graphics/Direct3D/DebugHelpers.Direct3D.cs:20-109]()

---

## Platform-Specific Details

Platform backends configure adapter enumeration and presentation differently depending on the underlying OS and windowing integration.

### Vulkan Adapter and Output Details
Under Vulkan (`Stride.Graphics.API_VULKAN`), physical devices are enumerated using `vkEnumeratePhysicalDevices`, and driver details are mapped to `AdapterDriverInfo` structures [sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs:53-72](). Software rasterizers like LLVMpipe or SwiftShader are detected via `VkPhysicalDeviceType.Cpu` [sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs:141-141]().

### Mobile Lifecycle Marshalling
On mobile platforms (`GamePlatformAndroid`, `GamePlatformiOS`), application lifecycle events (such as suspension and activation) are marshalled from the UI thread to the game thread inside `GamePlatform` to ensure graphics device operations and GPU resource flushing execute safely [sources/engine/Stride.Games/GamePlatform.cs:47-55]().

**Sources:** [sources/engine/Stride.Graphics/Vulkan/GraphicsAdapter.Vulkan.cs:21-80](), [sources/engine/Stride.Games/GamePlatform.cs:35-76]()

---

## Display Mode Selection

Applications query for display modes using `FindClosestMatchingDisplayMode`. This is implemented separately for D3D11 and D3D12.

### Direct3D 12 Selection Logic
In D3D12, the system creates a temporary device with the requested `GraphicsProfile` to validate compatibility before calling `dxgiOutput->FindClosestMatchingMode` [sources/engine/Stride.Graphics/Direct3D12/GraphicsOutput.Direct3D12.cs:107-132]().

```mermaid
graph TB
    subgraph "FindClosestMatchingDisplayMode"
        ProfileLoop["Iterate GraphicsProfiles"]
        CreateDev["D3D12.CreateDevice"]
        FindMode["dxgiOutput->FindClosestMatchingMode"]
        Convert["DisplayMode.FromDescription"]
    end

    ProfileLoop --> CreateDev
    CreateDev -->|"On Success"| FindMode
    FindMode --> Convert
```

**Sources:** [sources/engine/Stride.Graphics/Direct3D12/GraphicsOutput.Direct3D12.cs:91-139](), [sources/engine/Stride.Graphics/GraphicsOutput.cs:43-66]()

---

## Graphics Device Manager Lifecycle

The `GraphicsDeviceManager` coordinates between the `GameBase` and the graphics hardware.

1. **Window Creation:** Subscribes to `game.WindowCreated` to handle resizing and orientation changes [sources/engine/Stride.Games/GraphicsDeviceManager.cs:112-152]().
2. **Device Creation:** Uses `IGraphicsDeviceFactory` (implemented by `GamePlatform`) to create the initial `GraphicsDevice` [sources/engine/Stride.Games/GraphicsDeviceManager.cs:109-110]().
3. **Resizing:** When `Window_ClientSizeChanged` is triggered, it marks `isBackBufferToResize` to update the swap chain in the next frame [sources/engine/Stride.Games/GraphicsDeviceManager.cs:84-85]().

**Sources:** [sources/engine/Stride.Games/GraphicsDeviceManager.cs:40-158](), [sources/engine/Stride.Games/GameBase.cs:98-108]()

---

