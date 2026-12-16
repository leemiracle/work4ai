<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 2 Core Engine Architecture · fetched 2026-11-12 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/assets/Stride.Core.Assets.Quantum/Templates/QuantumGraphTemplateGenerator.cs
- sources/assets/Stride.Core.Assets.Quantum/Templates/QuantumTemplateRegistration.cs
- sources/assets/Stride.Core.Assets/PackageSaveParameters.cs
- sources/assets/Stride.Core.Assets/Templates/SessionTemplateGenerator.cs
- sources/buildengine/Stride.Core.BuildEngine.Common/Stride.Core.BuildEngine.Common.csproj
- sources/core/Stride.Core.Design/Properties/AssemblyInfo.cs
- sources/core/Stride.Core.Mathematics/Stride.Core.Mathematics.csproj
- sources/core/Stride.Core.Reflection/Stride.Core.Reflection.csproj
- sources/core/Stride.Core.Translation/Stride.Core.Translation.csproj
- sources/core/Stride.Core.Yaml/Stride.Core.Yaml.csproj
- sources/core/Stride.Core/IService.cs
- sources/core/Stride.Core/IServiceRegistry.cs
- sources/core/Stride.Core/ServiceRegistry.cs
- sources/core/Stride.Core/Stride.Core.csproj
- sources/engine/Stride.Assets/Templates/AddPluginGenerator.cs
- sources/engine/Stride.Debugger/Stride.Debugger.csproj
- sources/engine/Stride.Engine.NoAssets.Tests/StaleTypesTests.cs
- sources/engine/Stride.Engine.Tests/TestEntityManager.cs
- sources/engine/Stride.Engine/Engine/EntityManager.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IComponent.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IDrawProcessor.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IProcessorBase.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/IUpdateProcessor.cs
- sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs
- sources/engine/Stride.Engine/Engine/Game.cs
- sources/engine/Stride.Engine/Properties/AssemblyInfo.cs
- sources/presentation/Stride.Core.Quantum/Stride.Core.Quantum.csproj
- sources/tools/Stride.EffectCompilerServer/Stride.EffectCompilerServer.csproj
- sources/tools/Stride.TestRunner/Stride.TestRunner.csproj
- sources/tools/Stride.VisualStudio.Commands/Stride.VisualStudio.Commands.csproj
- tests/enduser/Stride.Packaging.Tests/PluginTemplateTests.cs

</details>



## Purpose and Scope

This document describes the foundational architecture of the Stride engine runtime, including its module layering, Entity-Component System (ECS), scene management, graphics, shaders, and core runtime services. As a parent page, it provides a high-level overview of Stride's core systems and delegates detailed technical explanations to its designated child pages.

**Related Child Pages:**
- For graphics hardware abstraction, devices, and command lists, see [Graphics System](#2.1).
- For render systems, render features, and materials, see [Rendering Pipeline](#2.2).
- For entities, components, entity processors, and the game loop, see [Entity Component System](#2.3).
- For the Stride Shader Language and effect compilation, see [Shader System (SDSL)](#2.4).
- For platform windowing, SDL/WinForms backends, and input management, see [Platform, Windowing and Input](#2.5).
- For mathematics, dispatcher threading, and serialization, see [Core Runtime Services](#2.6).
- For UI element trees, audio/video backends, and VR integration, see [UI, Audio, Video and VR Subsystems](#2.7).

---

## Core Module Layering

The Stride engine is organized into a layered assembly structure where foundational libraries provide low-level primitives, mathematics, and serialization capabilities to higher-level engine frameworks and application layers.

Diagram: Core Module Dependencies
```mermaid
graph TB
    StrideCore["Stride.Core<br/>sources/core/Stride.Core/Stride.Core.csproj"]
    StrideMath["Stride.Core.Mathematics<br/>sources/core/Stride.Core.Mathematics/Stride.Core.Mathematics.csproj"]
    StrideGraphics["Stride.Graphics<br/>sources/engine/Stride.Graphics/Stride.Graphics.csproj"]
    StrideGames["Stride.Games<br/>sources/engine/Stride.Games/Stride.Games.csproj"]
    StrideEngine["Stride.Engine<br/>sources/engine/Stride.Engine/Stride.Engine.csproj"]

    StrideCore --> StrideMath
    StrideMath --> StrideGraphics
    StrideGraphics --> StrideGames
    StrideGames --> StrideEngine
```

Sources: `Stride.Core` [sources/core/Stride.Core/Stride.Core.csproj:1-87](), `Stride.Graphics` [sources/engine/Stride.Graphics/Stride.Graphics.csproj:1-51](), `Stride.Engine` [sources/engine/Stride.Engine/Stride.Engine.csproj:1-37]().

---

## Game Loop and Lifecycle

The `GameBase` and `Game` classes serve as the core entry point and orchestrator for the engine's execution loop, managing timing, platform updates, and frame rendering. Services are coordinated via `ServiceRegistry` [sources/core/Stride.Core/ServiceRegistry.cs:32-165]().

### The Game Loop Sequence

The game loop is driven by the `Tick()` method, which updates game time, executes component and script updates, and triggers the rendering pipeline.

Diagram: Game Loop Sequence
```mermaid
sequenceDiagram
    participant GamePlatform as "GamePlatform"
    participant GameBase as "GameBase"
    participant SceneSystem as "SceneSystem"
    participant RenderSystem as "RenderSystem"

    GamePlatform->>GameBase: "Tick()"
    GameBase->>GameBase: "UpdateTime.Update()"
    GameBase->>GameBase: "Update(gameTime)"
    GameBase->>SceneSystem: "Update(gameTime)"
    SceneSystem->>SceneSystem: "SceneInstance.Update()"
    GameBase->>GameBase: "BeginDraw()"
    GameBase->>GameBase: "Draw(gameTime)"
    GameBase->>SceneSystem: "Draw() via RenderSystem"
    GameBase->>GameBase: "EndDraw()"
    GameBase->>GameBase: "Present()"
```

Sources: `GameBase.Tick` [sources/engine/Stride.Games/GameBase.cs:185](), `GamePlatform.OnRunCallback` [sources/engine/Stride.Games/GamePlatform.cs:135-157](), `SceneSystem.Update` [sources/engine/Stride.Engine/Engine/SceneSystem.cs:157-162]().

---

## Entity-Component System (ECS)

Stride implements a robust Entity-Component System (ECS) where entities act as containers for components, and `EntityManager` [sources/engine/Stride.Engine/Engine/EntityManager.cs:26-736]() and `ProcessorManager` [sources/engine/Stride.Engine/Engine/FlexibleProcessing/ProcessorManager.cs:17-226]() coordinate processors to execute logic over matching component sets.

For detailed information on the scene graph, component lifecycles, transform hierarchies, and update engines, see [Entity Component System](#2.3).

Sources: `Entity` [sources/engine/Stride.Engine/Engine/Entity.cs:31-66](), `SceneSystem` [sources/engine/Stride.Engine/Engine/SceneSystem.cs:20-41]().

---

## Graphics System

The graphics subsystem provides a low-overhead, multi-API abstraction layer supporting Vulkan, Direct3D 11, and Direct3D 12. It manages device creation, command recording via `CommandList`, swap chains, and hardware resource barriers.

For detailed information on graphics devices, command lists, swap chains, and multi-API presentation, see [Graphics System](#2.1). For rendering features, materials, and post-processing, see [Rendering Pipeline](#2.2).

Sources: `Stride.Graphics.csproj` [sources/engine/Stride.Graphics/Stride.Graphics.csproj:1-51](), `GraphicsDeviceManager` [sources/engine/Stride.Games/GraphicsDeviceManager.cs:40-62]().

---

## Shader System (SDSL)

Stride utilizes the Stride Shader Language (SDSL), which introduces object-oriented shader programming through shader classes, inheritance, mixing, and automatic composition. The shader compiler translates SDSL into intermediate representations (such as SPIR-V) before targeting specific graphics APIs.

For detailed information on the SDSL parser, AST generation, shader mixing (`ShaderMixer`), and effect compilation pipelines, see [Shader System (SDSL)](#2.4).

Sources: `Stride.EffectCompilerServer` [sources/tools/Stride.EffectCompilerServer/Stride.EffectCompilerServer.csproj:1-27]().

---

## Platform, Windowing and Input

Platform integration handles OS-specific initialization, window management, and message loops through `GamePlatform` and `GameWindow` abstractions (supporting SDL, WinForms, Android, and iOS). The `InputManager` coordinates input data gathered from raw input, XInput, and DirectInput sources.

For detailed information on windowing backends, raw input, and device management, see [Platform, Windowing and Input](#2.5).

Sources: `Game` [sources/engine/Stride.Engine/Engine/Game.cs:36-121](), `InputSourceWindowsDirectInput` [sources/engine/Stride.Input/Windows/InputSourceWindowsDirectInput.cs:19-35]().

---

## Core Runtime Services

The foundational layer (`Stride.Core`) provides core runtime utilities including vector/matrix mathematics (`Stride.Core.Mathematics`), service registries (`ServiceRegistry`), cooperative multitasking via micro-threading, binary serialization, and assembly registry mechanisms.

For detailed information on foundational core runtime services, see [Core Runtime Services](#2.6).

Sources: `Stride.Core.csproj` [sources/core/Stride.Core/Stride.Core.csproj:1-87](), `ServiceRegistry` [sources/core/Stride.Core/ServiceRegistry.cs:32-165]().

---

## UI, Audio, Video and VR Subsystems

Stride provides specialized high-level subsystems for user interfaces (`Stride.UI`), spatial audio and video playback, and VirtualReality integration supporting OpenXR and OpenVR backends.

For detailed information on the UI element tree, sprite fonts, audio/video backends, and VR integration, see [UI, Audio, Video and VR Subsystems](#2.7).

Sources: `Game` [sources/engine/Stride.Engine/Engine/Game.cs:36-121]().

---

