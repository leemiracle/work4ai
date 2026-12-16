<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · page 3 Runtime Systems · fetched 2026-11-12 -->

# Runtime Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/Platform/Android/profile_telemetry_platform_android.cmake
- Code/Framework/AzCore/Platform/Mac/profile_telemetry_platform_mac.cmake
- Code/Framework/AzCore/Platform/Windows/profile_telemetry_platform_windows.cmake
- Code/Framework/AzCore/Platform/iOS/profile_telemetry_platform_ios.cmake
- Code/Framework/AzFramework/AzFramework/Application/Application.cpp
- Code/Framework/AzFramework/AzFramework/Application/Application.h
- Code/Framework/AzFramework/AzFramework/Entity/PrefabEntityOwnershipService.h
- Code/Framework/AzFramework/AzFramework/Network/IRemoteTools.h
- Code/Framework/AzFramework/AzFramework/Network/IRemoteTools.inl
- Code/Framework/AzFramework/AzFramework/Script/ScriptDebugMsgReflection.cpp
- Code/Framework/AzFramework/AzFramework/Script/ScriptRemoteDebuggingConstants.h
- Code/Framework/AzFramework/AzFramework/azframework_files.cmake
- Code/Tools/LuaIDE/Source/LUA/LUADebuggerComponent.cpp
- Code/Tools/LuaIDE/Source/LUA/LUADebuggerComponent.h
- Code/Tools/LuaIDE/Source/LUA/LUAEditorContextMessages.h
- Code/Tools/LuaIDE/Source/StandaloneToolsApplication.cpp
- Gems/Atom/Bootstrap/Code/Include/Atom/Bootstrap/BootstrapRequestBus.h
- Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp
- Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.h
- Gems/Atom/Feature/Common/Assets/Passes/MultiViewForward.pass
- Gems/Atom/Feature/Common/Code/Source/ReflectionScreenSpace/ReflectionScreenSpaceBlurPass.cpp
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/MemoryStatistics.h
- Gems/Atom/RHI/Vulkan/Code/Include/Atom/RHI.Reflect/Vulkan/XRVkDescriptors.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/BufferPool.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/ImagePool.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassFactory.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassLibrary.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystemBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystemInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/XR/XRRenderingInterface.h
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassFactory.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassLibrary.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp
- Gems/Atom/RPI/Code/atom_rpi_public_files.cmake
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/CMakeLists.txt
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/CMakeLists.txt
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Include/AtomLyIntegration/AtomViewportDisplayInfo/AtomViewportInfoDisplayBus.h
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Source/AtomViewportDisplayInfoSystemComponent.cpp
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Source/AtomViewportDisplayInfoSystemComponent.h
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Source/Module.cpp
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Source/Tests/test_Main.cpp
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/atomviewportdisplayinfo_files.cmake
- Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/atomviewportdisplayinfo_test_files.cmake
- Gems/MultiplayerCompression/Code/CMakeLists.txt
- Gems/RemoteTools/Code/CMakeLists.txt
- Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp
- Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.h
- Gems/RemoteTools/Code/Source/Utilities/RemoteToolsJoinThread.cpp
- Gems/RemoteTools/Code/Source/Utilities/RemoteToolsJoinThread.h
- Gems/RemoteTools/Code/Tests/RemoteToolsTest.cpp
- Gems/RemoteTools/Code/remotetools_files.cmake
- cmake/3rdParty/FindWwise.cmake

</details>



This page documents the core runtime systems in O3DE, focusing on the systems that execute during game runtime: networking, rendering, animation, scripting, physics, and UI. These systems are responsible for real-time game state management, entity replication, and high-performance execution, operating distinctly from the editor authoring environment.

For editor-specific systems, see page [2]. For the foundation framework, see page [7].

---

## Overview

O3DE's runtime systems execute during gameplay and are optimized for performance, deterministic execution, and resource management. The engine uses a modular application model where `AzFramework::Application` serves as the concrete application foundation [Code/Framework/AzFramework/AzFramework/Application/Application.cpp:101-122](). Runtime applications initialize subsystems through settings registries, component application lifecycles, and event buses.

### Editor vs Runtime Mode
The engine determines whether it is running in authoring/editor mode or standalone runtime mode via environment flags and application configuration. In standalone runtime mode, systems manage world loading and entity spawning through `AzFramework::Spawnable` assets and `AzFramework::SpawnableEntitiesManager` rather than full editor level editing hierarchies [Code/Framework/AzFramework/AzFramework/Application/Application.cpp:66]().

### Main Loop and Subsystem Execution Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        Launcher["LauncherUnified: RunMainLoop"]
        App["AzFramework::Application"]
        SysTick["AZ::SystemTickBus"]
        TickBus["AZ::TickBus"]
        RPISys["AZ::RPI::RPISystem"]
    end
    Launcher -->|"Boots"| App
    App -->|"Dispatches"| SysTick
    SysTick -->|"Simulation Tick"| RPISys
    App -->|"Dispatches"| TickBus
```
Sources: [Code/Framework/AzFramework/AzFramework/Application/Application.cpp:101-122](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:50-59]()

---

## Major Runtime Subsystems

### 3.1. Multiplayer System
The multiplayer system provides a scalable client-server architecture for networked gameplay. It handles entity replication, packet serialization, network prefab instantiation, and reliable message transport utilizing `AzNetworking`.

For details, see [Multiplayer System](#3.1).

### 3.2. Atom Rendering System
Atom is O3DE's high-end, physically based rendering (PBR) engine, structured around a modular Render Pipeline Interface (`AZ::RPI::RPISystem`) [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:50-59]() and a hardware abstraction layer (`AZ::RHI::RHISystem`) [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:119](). Runtime rendering relies on bootstrap components and feature processors that convert scene data into GPU draw packets.

For details, see [Atom Rendering System](#3.2).

### 3.3. Animation System (EMotionFX)
EMotionFX manages character animation, skeletal hierarchies, blending, and state machines. At runtime, it integrates with the Atom renderer to drive skinned mesh deformation and character updates.

For details, see [Animation System (EMotionFX)](#3.3).

### 3.4. ScriptCanvas Visual Scripting
ScriptCanvas provides a node-based visual scripting environment. Graphs are compiled into an abstract code model, translated for execution, and integrated with the engine's component framework and Lua runtime bindings.

For details, see [ScriptCanvas Visual Scripting](#3.4).

### 3.5. Terrain and Environment Systems
The terrain system handles large-scale landscape rendering, heightfield collision generation, vegetation placement, and gradient-driven environment modification via interfaces such as `AzFramework::TerrainDataRequestBus` [Code/Framework/AzFramework/AzFramework/Application/Application.cpp:71]().

For details, see [Terrain and Environment Systems](#3.5).

### 3.6. Atom Tools Framework
The Atom Tools Framework provides shared infrastructure for rendering-centric authoring and debugging tools, including the Material Editor, Material Canvas, and Shader Management Console.

For details, see [Atom Tools Framework](#3.6).

### 3.7. UI System (LyShine) and Other Runtime Gems
This category covers the LyShine UI canvas system, DCC Scripting Interfaces for external tool integration, navigation mesh generation via `RecastNavigation`, physics integration through `AzFramework::PhysicsMaterialSystemComponent` [Code/Framework/AzFramework/AzFramework/Application/Application.cpp:58](), audio systems, and remote debugging tools like `RemoteTools::RemoteToolsSystemComponent` [Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp:24-52]().

For details, see [UI System (LyShine) and Other Runtime Gems](#3.7).

---

## Runtime Initialization and Subsystem Architecture

```mermaid
graph TD
    subgraph "Initialization & Subsystems"
        Bootstrap["AZ::Render::Bootstrap::BootstrapSystemComponent"]
        RPI["AZ::RPI::RPISystem"]
        RHI["AZ::RHI::RHISystem"]
        RemoteTools["RemoteTools::RemoteToolsSystemComponent"]
    end
    Bootstrap -->|"Initializes RPI"| RPI
    RPI -->|"Initializes Devices"| RHI
    RemoteTools -->|"Manages Endpoints via"| Net["AzNetworking::INetworking"]
```
Sources: [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.h:39-48](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:119-120](), [Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp:98-116]()

---

## Runtime Configuration and Debugging

The engine uses the `AZ::SettingsRegistry` to resolve runtime configuration parameters. Additionally, remote tools and debugging components provide telemetry and network monitoring interfaces during runtime execution [Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp:118-134]().

| Class / Component | Role |
|-------------------|------|
| `AZ::Render::Bootstrap::BootstrapSystemComponent` | Manages window contexts, viewport contexts, and default render pipelines during engine startup [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.h:39-48](). |
| `AZ::RPI::RPISystem` | Coordinates rendering subsystems, shader systems, passes, and scene management [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:50-59](). |
| `RemoteTools::RemoteToolsSystemComponent` | Provides background threading and network endpoint registration for remote diagnostic tooling [Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp:98-116](). |

Sources: [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.h:39-48](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:50-59](), [Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp:98-134]()

---

