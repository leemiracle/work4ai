# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Assets/Engine/Engine_Dependencies.xml
- Assets/Engine/SeedAssetList.seed
- AutomatedTesting/CMakeLists.txt
- Code/Framework/AzCore/AzCore/Asset/AssetCommon.h
- Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp
- Code/Framework/AzCore/AzCore/Component/ComponentApplication.h
- Code/Framework/AzCore/AzCore/Component/ComponentApplicationBus.h
- Code/Framework/AzCore/AzCore/Component/ComponentApplicationLifecycle.cpp
- Code/Framework/AzCore/AzCore/Component/ComponentApplicationLifecycle.h
- Code/Framework/AzCore/AzCore/IO/FileReader.cpp
- Code/Framework/AzCore/AzCore/IO/FileReader.h
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistry.cpp
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistry.h
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryImpl.cpp
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryImpl.h
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.h
- Code/Framework/AzCore/AzCore/UnitTest/Mocks/MockSettingsRegistry.h
- Code/Framework/AzCore/Platform/Common/WinAPI/AzCore/Socket/AzSocket_WinAPI.h
- Code/Framework/AzCore/Tests/IO/FileReaderTests.cpp
- Code/Framework/AzCore/Tests/Settings/SettingsRegistryTests.cpp
- Code/Framework/AzFramework/AzFramework/FileTag/FileTagComponent.cpp
- Code/Framework/AzFramework/AzFramework/FileTag/FileTagComponent.h
- Code/Framework/AzFramework/AzFramework/Input/System/InputSystemComponent.cpp
- Code/Framework/AzGameFramework/AzGameFramework/Application/GameApplication.cpp
- Code/Framework/AzGameFramework/AzGameFramework/Application/GameApplication.h
- Code/Framework/AzNetworking/Platform/Common/WinAPI/AzNetworking/Utilities/NetworkCommon_WinAPI.cpp
- Code/Framework/AzNetworking/Platform/Common/WinAPI/AzNetworking/Utilities/NetworkIncludes_WinAPI.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntityInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntitySystemComponent.h
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityFixture.h
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityTests.cpp
- Code/LauncherUnified/Launcher.cpp
- Code/LauncherUnified/Launcher.h
- Code/LauncherUnified/Platform/Android/Launcher_Traits_Android.h
- Code/LauncherUnified/Platform/Linux/Launcher_Traits_Linux.h
- Code/LauncherUnified/Platform/Mac/Launcher_Traits_Mac.h
- Code/LauncherUnified/Platform/Windows/Launcher_Traits_Windows.h
- Code/LauncherUnified/Platform/iOS/Launcher_Traits_iOS.h
- Code/Tools/AssetProcessor/native/InternalBuilders/SettingsRegistryBuilder.cpp
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/Findassimp.cmake
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/Installer/Findassimp.cmake
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/tinyusd-include.patch
- Code/Tools/SceneAPI/SDKWrapper/CMakeLists.txt
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/Clang/PAL_assimp_clang.cmake
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/GCC/PAL_assimp_gcc.cmake
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/MSVC/PAL_assimp_msvc.cmake
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/.gitignore
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/3rdParty/Python/Lib/3.x/3.10.x/.gitignore
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/3rdParty/Python/Lib/3.x/3.10.x/site-packages/stub
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/SDK/Maya/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/SDK/readme.md
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/resources/python/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/start.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/Resources/py27/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/foundation.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/python.sh
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/return_sys_version.py
- LICENSE.txt
- LICENSE_APACHE2.TXT
- LICENSE_MIT.TXT
- README.md
- Registry/application_lifecycle_events.setreg
- Templates/CMakeLists.txt
- Templates/DefaultProject/Template/CMakeLists.txt
- Templates/DefaultProject/template.json
- Templates/EngineFinder/Template/cmake/EngineFinder.cmake
- Templates/EngineFinder/template.json
- Templates/MinimalProject/Template/CMakeLists.txt
- Templates/MinimalProject/template.json
- Templates/ScriptOnlyProject/Template/.command_settings
- Templates/ScriptOnlyProject/template.json
- Tools/ClassCreationWizard/ClassWizard.py
- Tools/ClassCreationWizard/command_plugin.py
- Tools/ClassCreationWizard/wizard_logging.py
- cmake/3rdPartyPackages.cmake
- cmake/CompilerSettings.cmake
- cmake/GeneralSettings.cmake
- cmake/Projects.cmake
- cmake/Subdirectories.cmake
- cmake/Tools/apply_patch.py
- cmake/Version.cmake
- cmake/install/engine.json.in
- engine.json
- python/requirements.txt
- scripts/build/build_node/Platform/Common/requirements.txt
- scripts/build/build_node/Platform/Linux/install-ubuntu-packages.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-python3.sh
- scripts/build/build_node/Platform/Linux/requirements.txt
- scripts/build/build_node/Platform/Windows/requirements.txt
- scripts/o3de.bat

</details>



## Purpose and Scope

This document provides a high-level architectural overview of Open 3D Engine (O3DE), a modular, cross-platform 3D game engine. It describes the major subsystems, their responsibilities, and how they interact to transform source content into runtime-ready assets and enable high-fidelity simulations and games.

**Scope**: This overview covers the core architectural layers and data flow patterns. For detailed information on specific subsystems:
- For repository layout, bootstrapping, Python runtime setup, Docker builds, engine configuration, and project structure, see [Getting Started and Project Structure](#1.1).
- For documentation of the legacy CrySystem layer, `ISystem`, console variables, and startup interoperation, see [Legacy CrySystem and Engine Bootstrap](#1.2).
- For editor tools and UI frameworks, see [Editor Core Systems](#2).
- For asset processing pipeline, see [Asset Pipeline](#4).
- For build and CI/CD infrastructure, see [Development Infrastructure](#5).

Sources: [README.md:1-3](), [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-52](), [Code/LauncherUnified/Launcher.cpp:24-33]()

## System Architecture

O3DE is organized into distinct architectural layers that separate development-time functionality from runtime execution, with a robust asset pipeline bridging the two.

### Major Architectural Layers

Title: O3DE Architectural Layers
```mermaid
graph TB
    subgraph "Development Layer"
        Editor["O3DE Editor"]
        ProjectManager["Project Manager"]
        AssetBrowser["Asset Browser UI"]
        DPE["DocumentPropertyEditor"]
    end
    
    subgraph "Asset Pipeline"
        AssetProcessor["AssetProcessorManager"]
        AssetScanner["AssetScanner"]
        Builders["Asset Builders"]
        AssetDatabase["AssetDatabaseConnection"]
        AssetCatalog["Asset Catalog"]
    end
    
    subgraph "Core Framework"
        AzCore["AZ::ComponentApplication"]
        AzFramework["AzFramework"]
        SerializeContext["SerializeContext"]
    end
    
    subgraph "Entity Component System"
        PrefabSystem["PrefabPublicHandler"]
        EntityContext["EditorEntityContext"]
        ComponentRegistry["Component System"]
    end
    
    subgraph "Runtime Systems"
        MeshFeatureProcessor["MeshFeatureProcessor"]
        MultiplayerSystem["MultiplayerSystemComponent"]
        NetworkEntityManager["NetworkEntityManager"]
    end
    
    subgraph "Build Infrastructure"
        CMake["CMake Build System"]
        Jenkins["Jenkins CI/CD"]
    end
    
    Editor --> DPE
    Editor --> PrefabSystem
    Editor --> AssetBrowser
    ProjectManager --> CMake
    
    AssetBrowser --> AssetProcessor
    AssetScanner --> AssetProcessor
    AssetProcessor --> Builders
    AssetProcessor --> AssetDatabase
    AssetProcessor --> AssetCatalog
    
    Editor --> AzFramework
    AzFramework --> AzCore
    SerializeContext --> AzCore
    
    PrefabSystem --> EntityContext
    EntityContext --> ComponentRegistry
    
    AssetCatalog --> MeshFeatureProcessor
    ComponentRegistry --> NetworkEntityManager
    NetworkEntityManager --> MultiplayerSystem
    
    Jenkins --> CMake
```

Sources: [README.md:1-3](), [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-52](), [Code/LauncherUnified/Launcher.cpp:24-33]()

### Core Framework Stack

The foundation of O3DE consists of framework layers centered around `AZ::ComponentApplication` [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-16]().

| Layer | Key Components | Responsibility |
|-------|---------------|----------------|
| **AzCore** | `SettingsRegistry`, `AZ::ComponentApplication`, Memory allocators, RTTI | Low-level foundation providing memory management, type reflection, and platform abstractions [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:11-52](). |
| **AzFramework** | `Application`, Entity System, Asset System, Input | Application-level services and core Entity-Component-System implementation [Code/LauncherUnified/Launcher.cpp:24-27](). |
| **AzGameFramework** | `GameApplication` | Specialized application layer for game runtime logic [Code/LauncherUnified/Launcher.cpp:29-29](). |

The `SettingsRegistry` acts as a centralized configuration hub, merging settings from `engine.json`, `project.json`, and command-line arguments [Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:85-129]().

Sources: [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-52](), [Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:85-129](), [Code/LauncherUnified/Launcher.cpp:24-33]()

---

## 1.1 Getting Started and Project Structure

O3DE's repository layout is organized into core directories such as `Code/`, `Gems/`, `Templates/`, `Assets/`, `scripts/`, and `cmake/`. The engine configuration and version details are driven by `engine.json` [engine.json:1-135](). 

For comprehensive orientation covering the repository layout, bootstrapping, Python runtime setup, Docker builds, `engine.json` version management, and the launcher system, see [Getting Started and Project Structure](#1.1).

Sources: [engine.json:1-135](), [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-52](), [README.md:11-97]()

---

## 1.2 Legacy CrySystem and Engine Bootstrap

O3DE maintains a legacy CryCommon/CrySystem layer (`ISystem`, console variables, level system) that interoperates with modern AZ frameworks during startup. During application execution, the launcher coordinates between `AzGameFramework::GameApplication` and the legacy system update loop [Code/LauncherUnified/Launcher.cpp:83-125]().

For detailed documentation of the legacy CrySystem layer, `ISystem`, console variables, level systems, and how legacy code interoperates with modern AZ frameworks during startup, see [Legacy CrySystem and Engine Bootstrap](#1.2).

Sources: [Code/LauncherUnified/Launcher.cpp:29-32](), [Code/LauncherUnified/Launcher.cpp:83-125]()

---

## Asset Pipeline Architecture

The asset pipeline transforms source assets into optimized runtime products. Engine and gem configuration files such as `engine.json` and `gem.json` define how modules and metadata are loaded [engine.json:1-135]().

### Project and Engine Discovery

O3DE uses a scan-up mechanism to locate engine and project roots when paths are not explicitly passed via command-line switches [Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:53-73]().

Title: Engine and Project Discovery Flow
```mermaid
graph TD
    subgraph "Discovery Logic"
        Start["Process Start"]
        CmdLine["Check CommandLine"]
        ScanUp["Scan Upwards"]
        Reg["Check Registry"]
    end

    subgraph "Settings Consolidation"
        SR["AZ::SettingsRegistry"]
        MergeE["Merge engine.json"]
        MergeP["Merge project.json"]
        MergeG["Merge Gem setreg files"]
    end

    Start --> CmdLine
    CmdLine --> ScanUp
    ScanUp --> Reg
    Reg --> SR
    SR --> MergeE
    MergeE --> MergeP
    MergeP --> MergeG
```

Sources: [Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:32-129](), [cmake/SettingsRegistry.cmake:17-42]()

---

## Entity Component System

O3DE uses a prefab-based Entity-Component-System (ECS) architecture managed via `AZ::ComponentApplication` [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-16]().

### System Initialization Flow

Initialization involves establishing the `AZ::Environment` and configuring reflection registries [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:178-193]().

1. **Framework Init**: Reflection contexts are registered [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:178-181]().
2. **Module Loading**: The `ModuleManager` loads required modules according to registry configurations [cmake/SettingsRegistry.cmake:9-11]().
3. **Entity Activation**: Entities and components activate through the `AZ::ComponentApplication` lifecycle [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:16-17]().

Sources: [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:178-193](), [cmake/SettingsRegistry.cmake:9-11]()

---

## Build and Dependency Management

O3DE relies on a CMake-based build system integrated with package manifests and third-party management tools.

### Gem and Module Loading

Gems are described by `gem.json` manifests and map to CMake targets. The build system generates settings registry files defining module dependencies for target projects [cmake/SettingsRegistry.cmake:9-11]().

Title: Gem Build and Runtime Loading
```mermaid
graph LR
    subgraph "Build Time"
        CMake["CMake"]
        GemJSON["gem.json"]
        SetRegGen["SettingsRegistry.cmake"]
    end

    subgraph "Runtime Loading"
        SR["SettingsRegistry"]
        ModMan["AZ::ModuleManager"]
        DLL["Native Modules"]
    end

    CMake --> GemJSON
    GemJSON --> SetRegGen
    SetRegGen --> SR
    SR --> ModMan
    ModMan --> DLL
```

Sources: [cmake/SettingsRegistry.cmake:9-34]()

---

## Runtime Execution

The runtime entry point utilizes a `Launcher` which initializes `AzGameFramework::GameApplication` [Code/LauncherUnified/Launcher.cpp:29-29]().

### Main Loop Execution

The launcher runs an execution loop pumping system events and ticking application services alongside legacy systems [Code/LauncherUnified/Launcher.cpp:83-125]().

```cpp
// Main Loop logic from Code/LauncherUnified/Launcher.cpp
void RunMainLoop(AzGameFramework::GameApplication& gameApplication)
{
    ISystem* system = gEnv ? gEnv->pSystem : nullptr;
    while (!gameApplication.WasExitMainLoopRequested())
    {
        gameApplication.PumpSystemEventLoopUntilEmpty();
        gameApplication.TickSystem();
        if (system) { system->UpdatePreTickBus(); }
        gameApplication.Tick();
        if (system) { system->UpdatePostTickBus(); }
    }
}
```

Sources: [Code/LauncherUnified/Launcher.cpp:83-125]()

---

## Deployment and Packaging

O3DE supports multi-platform packaging via `CPack` [cmake/Packaging.cmake:152-152]().

| Platform | Packaging Method | Key Implementation Files |
|----------|------------------|--------------------------|
| **Windows** | WiX Toolset (MSI/EXE) | `Packaging_windows.cmake`, `Bootstrapper.wxs` [cmake/Platform/Windows/Packaging_windows.cmake:24-24]() |
| **Linux** | DEB / SNAP | `Packaging_linux.cmake`, `snapcraft.yaml.in` [cmake/Platform/Linux/Packaging_linux.cmake:17-31]() |

Sources: [cmake/Packaging.cmake:1-152]()

---

# Page: Getting Started and Project Structure

# Getting Started and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/CMakeLists.txt
- Code/Framework/AzAndroid/CMakeLists.txt
- Code/Framework/AzCore/Tests/AZStd/Atomics.cpp
- Code/Framework/AzFramework/Platform/Linux/platform_nativeui_linux.cmake
- Code/Framework/AzFramework/Platform/Mac/AzFramework/Input/Devices/Keyboard/InputDeviceKeyboard_Mac.mm
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntityInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntitySystemComponent.h
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityFixture.h
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityTests.cpp
- Code/Framework/CMakeLists.txt
- Code/LauncherUnified/Platform/Mac/launcher_project_mac.cmake
- Code/LauncherUnified/Platform/iOS/launcher_project_ios.cmake
- Code/LauncherUnified/launcher_generator.cmake
- Code/Tools/Android/CMakeLists.txt
- Code/Tools/CMakeLists.txt
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/Findassimp.cmake
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/Installer/Findassimp.cmake
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/tinyusd-include.patch
- Code/Tools/SceneAPI/SDKWrapper/CMakeLists.txt
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/Clang/PAL_assimp_clang.cmake
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/GCC/PAL_assimp_gcc.cmake
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/MSVC/PAL_assimp_msvc.cmake
- Docker/Dockerfile
- Docker/README.md
- Docker/entrypoint.sh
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
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/RenderStates.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/CommandList.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ObjectCollector.h
- Gems/Atom/RHI/DX12/Code/Source/RHI/CommandList.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/DX12/Code/Source/RHI/Conversions.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/Conversions.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/ArgumentBuffer.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ArgumentBuffer.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/AsyncUploadQueue.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/BufferPoolResolver.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/BufferPoolResolver.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandList.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/CommandQueue.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/Conversions.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuteGroup.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuteGroupHandler.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/FrameGraphExecuteGroupHandler.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/MemoryPageAllocator.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/Metal.h
- Gems/Atom/RHI/Metal/Code/Source/RHI/PipelineLayout.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/RenderPassBuilder.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ShaderResourceGroup.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI/ShaderResourceGroup.h
- Gems/Atom/RHI/Null/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/CommandList.h
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/Conversion.cpp
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/.gitignore
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/3rdParty/Python/Lib/3.x/3.10.x/.gitignore
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/3rdParty/Python/Lib/3.x/3.10.x/site-packages/stub
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/SDK/Maya/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/SDK/readme.md
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/resources/python/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/start.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/Resources/py27/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/foundation.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/python.sh
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/return_sys_version.py
- Gems/LmbrCentral/Code/Platform/Linux/lrelease_linux.cmake
- Gems/LmbrCentral/Code/Platform/Mac/lrelease_mac.cmake
- Gems/LmbrCentral/Code/Platform/Windows/lrelease_windows.cmake
- LICENSE.txt
- LICENSE_APACHE2.TXT
- LICENSE_MIT.TXT
- README.md
- Templates/CMakeLists.txt
- Templates/DefaultProject/Template/CMakeLists.txt
- Templates/DefaultProject/template.json
- Templates/EngineFinder/Template/cmake/EngineFinder.cmake
- Templates/EngineFinder/template.json
- Templates/MinimalProject/Template/CMakeLists.txt
- Templates/MinimalProject/template.json
- Templates/ScriptOnlyProject/Template/.command_settings
- Templates/ScriptOnlyProject/template.json
- Tools/ClassCreationWizard/ClassWizard.py
- Tools/ClassCreationWizard/command_plugin.py
- Tools/ClassCreationWizard/wizard_logging.py
- cmake/3rdPartyPackages.cmake
- cmake/CompilerSettings.cmake
- cmake/GeneralSettings.cmake
- cmake/Platform/Android/PAL_android.cmake
- cmake/Platform/Linux/PAL_linux.cmake
- cmake/Platform/Mac/Configurations_mac.cmake
- cmake/Platform/Mac/PAL_mac.cmake
- cmake/Platform/Windows/PAL_windows.cmake
- cmake/Platform/iOS/PAL_ios.cmake
- cmake/Platform/iOS/Toolchain_ios.cmake
- cmake/Subdirectories.cmake
- cmake/Tools/apply_patch.py
- cmake/Version.cmake
- cmake/install/engine.json.in
- engine.json
- python/requirements.txt
- scripts/build/build_node/Platform/Common/requirements.txt
- scripts/build/build_node/Platform/Linux/install-ubuntu-awscli.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-build-tools.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-git.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-packages.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-python3.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu.sh
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-bionic.txt
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-jammy.txt
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-noble.txt
- scripts/build/build_node/Platform/Linux/requirements.txt
- scripts/build/build_node/Platform/Mac/init-setup.sh
- scripts/build/build_node/Platform/Mac/install-jdk.sh
- scripts/build/build_node/Platform/Mac/install-python.sh
- scripts/build/build_node/Platform/Mac/install-xcode.sh
- scripts/build/build_node/Platform/Mac/jenkins-self-register-mac.sh
- scripts/build/build_node/Platform/Windows/requirements.txt

</details>



## Purpose and Scope
This page serves as an orientation guide for developers onboarding to the Open 3D Engine (O3DE) repository. It covers the repository directory layout, metadata configuration via `engine.json`, engine bootstrapping and CMake-based build flows, Python runtime requirements, third-party dependency management, and the launcher generation and asset processing pipeline.

---

## 1. Repository Layout and Key Directories

O3DE organizes its source code, build logic, modular features, and templates into a unified project-centric repository layout. The root directory contains key configuration files alongside primary system folders:

* `Code/`: Contains the core C++ source code for the engine, including foundational libraries (`AzCore`), frameworks (`AzFramework`, `AzToolsFramework`), and editor components.
* `Gems/`: Houses modular feature packages (e.g., Atom rendering, PhysX physics, ScriptCanvas, Network) that can be enabled or disabled per project. External subdirectories and gems are declared in `engine.json` [engine.json:14-97]().
* `Templates/`: Provides scaffolding definitions and file sets for creating new projects, gems, and tools (`engine.json:113-131`[engine.json:113-131](), `Templates/DefaultProject/template.json:1-19`[Templates/DefaultProject/template.json:1-19]()).
* `Assets/`: Contains default raw assets, levels, and system configurations used by the engine and sample projects.
* `scripts/`: Holds automation scripts, maintenance tools, and command-line entry points (such as `scripts/o3de.bat`) [README.md:90-93]().
* `cmake/`: Contains CMake build system modules, platform definitions, find-packages, and third-party package management logic [cmake/3rdPartyPackages.cmake:1-22]().

```mermaid
graph TD
    Root["O3DE Root Directory"] --> Code["Code/ (Core C++ Source)"]
    Root --> Gems["Gems/ (Modular Features)"]
    Root --> Templates["Templates/ (Scaffolding)"]
    Root --> Assets["Assets/ (Raw Content)"]
    Root --> Scripts["scripts/ (CLI & Automation)"]
    Root --> Cmake["cmake/ (Build Modules)"]
    Root --> EngineJson["engine.json (Engine Metadata)"]
```
*Sources: [engine.json:14-131]*, [cmake/3rdPartyPackages.cmake:1-22]*

---

## 2. Engine Metadata and Configuration (`engine.json`)

The engine root contains `engine.json`, which acts as the central manifest for engine identification, API versioning, built-in external subdirectories, gem names, available templates, and remote repository endpoints [engine.json:1-135]().

Key fields within `engine.json`:
* `engine_name` and `version`: Identifies the engine runtime version (e.g., `"version": "2.8.0"`) [engine.json:2-4]().
* `api_versions`: Defines compatibility versions for subsystems like `editor`, `framework`, `launcher`, and `tools` [engine.json:5-10]().
* `external_subdirectories`: Enumerates all official gems bundled with the repository source [engine.json:14-97]().
* `templates`: Lists available project and gem templates utilized by the O3DE CLI [engine.json:113-131]().

```mermaid
graph TD
    EngineJson["engine.json"] --> Metadata["Version & API Specifications"]
    EngineJson --> Subdirs["external_subdirectories[] (Gems/)"]
    EngineJson --> Templates["templates[] (Templates/)"]
    EngineJson --> Repos["repos[] (Remote Registry URLs)"]
```
*Sources: [engine.json:1-135]*

---

## 3. Bootstrapping and Build System

O3DE relies on Git LFS for binary storage and CMake for multi-platform build configuration [README.md:13-48](). 

### Repository Bootstrap
1. Verify and install Git LFS hooks [README.md:13-25]():
   ```shell
   git lfs install
   git clone https://github.com/o3de/o3de.git
   ```
2. Configure the engine source and third-party package path using CMake [README.md:65-68]():
   ```shell
   cmake -B <your build path> -S <your source path> -G "Visual Studio 16" -DLY_3RDPARTY_PATH=<3rdParty package path>
   ```
3. Register the engine in the local O3DE registry [README.md:90-93]():
   ```shell
   scripts\o3de.bat register --this-engine
   ```

### Third-Party Package Management
The CMake package system (`cmake/3rdPartyPackages.cmake`) automatically downloads and unpacks required third-party dependencies from configured server URLs or local S3 buckets [cmake/3rdPartyPackages.cmake:12-46](). Packages are cached locally under `LY_PACKAGE_DOWNLOAD_CACHE_LOCATION` and unpacked to `LY_PACKAGE_UNPACK_LOCATION` [cmake/3rdPartyPackages.cmake:40-54](). The function `download_file_internal` manages single-attempt downloads with retry logic and integrity checking [cmake/3rdPartyPackages.cmake:88-137]().

```mermaid
graph TD
    UserCmd["cmake -B build -S . -DLY_3RDPARTY_PATH=..."] --> CMakeInit["cmake/3rdPartyPackages.cmake"]
    CMakeInit --> CheckCache{"Package Cached?"}
    CheckCache -- No --> Download["download_file_internal() / LY_PACKAGE_SERVER_URLS"]
    Download --> Unpack["Unpack to LY_PACKAGE_UNPACK_LOCATION"]
    CheckCache -- Yes --> Verify["Verify SHA256 Hash if LY_PACKAGE_VALIDATE_CONTENTS"]
    Verify --> Targets["Generate CMake Targets"]
    Unpack --> Targets
```
*Sources: [cmake/3rdPartyPackages.cmake:1-137]*, [README.md:55-73]*

---

## 4. Python Runtime and Environment Setup

O3DE utilizes Python for scripting automation, test execution (`pytest`), and build infrastructure. Python dependencies and pinned hashes are managed through `python/requirements.txt` and platform-specific build node requirements [python/requirements.txt:1-118](), [scripts/build/build_node/Platform/Common/requirements.txt:1-114]().

Key packages managed in the runtime environment include:
* `boto3` / `botocore`: AWS S3 integration for asset distribution and remote package caching [python/requirements.txt:10-17]()
* `pytest` and plugins: Automated testing infrastructure [python/requirements.txt:1-5]()
* `GitPython`: Repository state inspection and automation [python/requirements.txt:47-49]()
* `Jinja2` / `MarkupSafe`: Code scaffolding and template generation [python/requirements.txt:60-69]()

For Linux environments, setup scripts (`scripts/build/build_node/Platform/Linux/install-ubuntu-build-tools.sh`) and package manifests (`scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt`) automate the installation of Kitware CMake repositories, Clang, Ninja, and platform-specific graphics/Wayland libraries [scripts/build/build_node/Platform/Linux/install-ubuntu-build-tools.sh:56-108](), [scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt:1-42]().

---

## 5. Launcher System and Asset Processing

The launcher system (`Code/LauncherUnified/launcher_generator.cmake`) handles generation of standalone game executables, server launchers, and headless server targets [Code/LauncherUnified/launcher_generator.cmake:9-24](). It also creates custom build targets for automated asset processing prior to deployment [Code/LauncherUnified/launcher_generator.cmake:73-90]().

When a project is configured, `launcher_generator.cmake` evaluates project paths and registers the `AZ::AssetProcessorBatch` command to cook assets for target deployment platforms [Code/LauncherUnified/launcher_generator.cmake:62-90]().

```mermaid
graph TD
    CMakeProj["Project CMake Configuration"] --> GenScript["Code/LauncherUnified/launcher_generator.cmake"]
    GenScript --> TargetCheck{"Monolithic or Script-Only?"}
    TargetCheck -- Monolithic --> StaticMods["Generate StaticModules.inl"]
    TargetCheck -- Standard --> Launchers["Generate GameLauncher & ServerLaunchers"]
    GenScript --> AssetTarget["add_custom_target(${project_name}.Assets)"]
    AssetTarget --> BatchProc["AZ::AssetProcessorBatch --zeroAnalysisMode"]
```
*Sources: [Code/LauncherUnified/launcher_generator.cmake:1-142]*

---

# Page: Legacy CrySystem and Engine Bootstrap

# Legacy CrySystem and Engine Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/GameEngine.h
- Code/Editor/LogFile.cpp
- Code/Editor/SettingsManager.cpp
- Code/Editor/TrackView/SequenceBatchRenderDialog.cpp
- Code/Framework/AzFramework/AzFramework/API/ApplicationAPI.h
- Code/Framework/AzFramework/AzFramework/Viewport/ViewportBus.h
- Code/Legacy/CryCommon/AndroidSpecific.h
- Code/Legacy/CryCommon/AppleSpecific.h
- Code/Legacy/CryCommon/ILevelSystem.h
- Code/Legacy/CryCommon/ILocalizationManager.h
- Code/Legacy/CryCommon/ISystem.h
- Code/Legacy/CryCommon/Linux64Specific.h
- Code/Legacy/CryCommon/LinuxSpecific.h
- Code/Legacy/CryCommon/Mocks/ISystemMock.h
- Code/Legacy/CryCommon/StlUtils.h
- Code/Legacy/CryCommon/Win64specific.h
- Code/Legacy/CryCommon/WinBase.cpp
- Code/Legacy/CryCommon/crycommon_files.cmake
- Code/Legacy/CryCommon/platform.h
- Code/Legacy/CryCommon/platform_impl.cpp
- Code/Legacy/CrySystem/CmdLine.cpp
- Code/Legacy/CrySystem/LevelSystem/LevelSystem.cpp
- Code/Legacy/CrySystem/LevelSystem/LevelSystem.h
- Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.cpp
- Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.h
- Code/Legacy/CrySystem/LocalizedStringManager.cpp
- Code/Legacy/CrySystem/LocalizedStringManager.h
- Code/Legacy/CrySystem/SimpleStringPool.h
- Code/Legacy/CrySystem/System.cpp
- Code/Legacy/CrySystem/System.h
- Code/Legacy/CrySystem/SystemEventDispatcher.cpp
- Code/Legacy/CrySystem/SystemEventDispatcher.h
- Code/Legacy/CrySystem/SystemInit.cpp
- Code/Legacy/CrySystem/XConsole.cpp
- Code/Legacy/CrySystem/XML/xml.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/ViewportContext.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/ViewportContextBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/ViewportContextManager.h
- Gems/Atom/RPI/Code/Source/RPI.Public/ViewportContext.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/ViewportContextManager.cpp
- Gems/AtomLyIntegration/ImguiAtom/Code/Source/ImguiAtomSystemComponent.cpp
- Gems/AtomLyIntegration/ImguiAtom/Code/Source/ImguiAtomSystemComponent.h
- Gems/ImGui/Code/Include/ImGuiBus.h
- Gems/ImGui/Code/Source/ImGuiManager.cpp
- Gems/ImGui/Code/Source/ImGuiManager.h
- Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp
- Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.h
- Gems/LyShine/Code/Source/Animation/AnimSequence.cpp
- Gems/LyShine/Code/Source/Animation/UiAnimationSystem.cpp

</details>



## Purpose and Scope
This document details the legacy `CryCommon` and `CrySystem` layer within Open 3D Engine (O3DE). It covers the core system interface (`ISystem`), the global environment pointer (`gEnv`), console variable management (`IConsole` / `CXConsole`), the level system (`ILevelSystem` / `SpawnableLevelSystem`), and how legacy subsystems interoperate with modern `AzCore` and `AzFramework` frameworks during engine startup and runtime execution.

Sources: `Code/Legacy/CryCommon/ISystem.h:1-20`, `Code/Legacy/CrySystem/System.h:1-35`

---

## Global Environment and ISystem Architecture

The legacy layer relies on a globally accessible environment structure, `gEnv` (`struct SSystemGlobalEnvironment`), defined in `Code/Legacy/CryCommon/platform_impl.cpp:32` [Code/Legacy/CryCommon/platform_impl.cpp:32-33](). `gEnv` provides quick access to core subsystem interfaces such as `ISystem`, `IConsole`, `ILog`, `IRenderer`, and `IAudioSystem`.

The central orchestrator of the legacy layer is `ISystem` (defined in `Code/Legacy/CryCommon/ISystem.h:40`) [Code/Legacy/CryCommon/ISystem.h:40-41] and implemented by `CSystem` (defined in `Code/Legacy/CrySystem/System.h` and instantiated in `Code/Legacy/CrySystem/System.cpp:171`) [Code/Legacy/CrySystem/System.cpp:171-174]. `CSystem` manages module lifetimes, event dispatching via `CSystemEventDispatcher`, window message handling, and global state transitions (`ESystemGlobalState`).

```mermaid
graph TD
    subgraph "Global Environment & System"
        A["platform_impl.cpp:ModuleInitISystem"] -->|Initializes gEnv| B["ISystem.h:ISystem"]
        B -->|Concrete implementation| C["System.cpp:CSystem"]
        C -->|Instantiates| D["SystemEventDispatcher.cpp:CSystemEventDispatcher"]
        C -->|Exposes via gEnv| E["IConsole.h:IConsole"]
        C -->|Exposes via gEnv| F["IRenderer.h:IRenderer"]
    end
```
Sources: `Code/Legacy/CryCommon/platform_impl.cpp:76-90`, `Code/Legacy/CrySystem/System.cpp:171-196`

---

## Engine Bootstrap and Initialization

Engine initialization bridges the modern O3DE `ComponentApplication` lifecycle with the legacy `CrySystem` startup routine. Entry points such as `ModuleInitISystem` in `Code/Legacy/CryCommon/platform_impl.cpp:76` populate `gEnv` when individual modules or plugins load [Code/Legacy/CryCommon/platform_impl.cpp:76-90].

During application startup (`SystemInit.cpp`), the engine performs the following tasks:
1. Resolves paths and sets up the root directory via `InitRootDir` (`Code/Legacy/CryCommon/platform_impl.cpp:200`) [Code/Legacy/CryCommon/platform_impl.cpp:200-205].
2. Connects error handling, crash reporting, and memory allocators.
3. Initializes logging sinks that map legacy `ILog` messages to modern `AZ_TRACE` windows (`Code/Legacy/CrySystem/SystemInit.cpp:38`) [Code/Legacy/CrySystem/SystemInit.cpp:38-42].
4. Configures subsystems such as the `Streamer` component, file IO (`LocalFileIO`), and Job Manager.

Sources: `Code/Legacy/CryCommon/platform_impl.cpp:76-103`, `Code/Legacy/CrySystem/SystemInit.cpp:34-92`

---

## Console Subsystem (`IConsole` and `CXConsole`)

Console variables (CVars) and console commands are managed through `IConsole` and its concrete implementation `CXConsole` (defined in `Code/Legacy/CrySystem/XConsole.h` and implemented in `Code/Legacy/CrySystem/XConsole.cpp:159`) [Code/Legacy/CrySystem/XConsole.cpp:159-165]. 

`CXConsole` interfaces with modern O3DE frameworks by connecting to `AzFramework::ConsoleRequestBus` and `AzFramework::CommandRegistrationBus` (`Code/Legacy/CrySystem/XConsole.cpp:199`) [Code/Legacy/CrySystem/XConsole.cpp:199-201]. This allows console commands and CVars registered in legacy modules to be queried and executed through modern reflection and command-line interfaces.

Key mechanisms in `CXConsole`:
- **Variable Mapping**: Maintains internal maps (`m_mapVariables`) of string keys to `ICVar` pointers (`Code/Legacy/CrySystem/XConsole.cpp:217`) [Code/Legacy/CrySystem/XConsole.cpp:217-225].
- **Default Resetting**: Provides built-in commands like `resetcvars` via `ResetCVars` (`Code/Legacy/CrySystem/XConsole.cpp:70`) to restore variables to initial defaults [Code/Legacy/CrySystem/XConsole.cpp:70-80].
- **Execution Delays**: Supports deferred script/batch execution using frame waits and second delays (`Command_SetWaitSeconds`, `Command_SetWaitFrames` at `Code/Legacy/CrySystem/XConsole.cpp:100`) [Code/Legacy/CrySystem/XConsole.cpp:100-125].

Sources: `Code/Legacy/CrySystem/XConsole.cpp:159-227`

---

## Level Management (`ILevelSystem` and `SpawnableLevelSystem`)

Level loading and lifecycle management are abstracted via `ILevelSystem` (declared in `Code/Legacy/CryCommon/ILevelSystem.h`). In modern O3DE pipelines, the legacy level system is implemented by `SpawnableLevelSystem` (located in `Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.cpp:67`) [Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.cpp:67-70].

`SpawnableLevelSystem` bridges level operations with modern `AzFramework::Spawnable` entities and the `SettingsRegistry`.

```mermaid
graph TD
    subgraph "Level Management Space"
        A["SpawnableLevelSystem.cpp:LoadLevel"] -->|Checks gEnv->IsEditor| B{Is Editor?}
        B -->|No| C["ILevelSystem.h:LoadLevel"]
        B -->|Yes| D["SettingsRegistry::Get"]
        D -->|Stores Deferred Path| E["SpawnableLevelSystem.cpp:SpawnableLevelSystem"]
        E -->|Connects Bus| F["AzFramework::RootSpawnableNotificationBus"]
    end
```
Sources: `Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.cpp:32-65`, `Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.cpp:67-106`

---

## Modern AZ Framework Interoperability

Legacy code interoperates with modern `AzCore` and `AzFramework` systems through explicit bridge layers:
- **Bus Communication**: Legacy systems use EBus handlers (such as `CrySystemRequestBus`, `AzFramework::ConsoleRequestBus`, and `AzFramework::WindowNotificationBus`) to broadcast and receive events across module boundaries.
- **Input Integration**: Input events captured by `AzFramework` (e.g., `InputDeviceKeyboard`, `InputDeviceMouse`) are translated for legacy window message handlers (`CSystem` WndProc in `Code/Legacy/CrySystem/System.cpp:61`) [Code/Legacy/CrySystem/System.cpp:61-100] and UI tools like ImGui (`Gems/ImGui/Code/Source/ImGuiManager.cpp:125`) [Gems/ImGui/Code/Source/ImGuiManager.cpp:125-133].
- **Settings Registry**: Configuration values, deferred level loads, and system traits read from or written to `AZ::SettingsRegistry` allow legacy startup flows to query modern configuration stores without direct registry coupling.

Sources: `Code/Legacy/CrySystem/System.cpp:61-100`, `Code/Legacy/CrySystem/XConsole.cpp:199-205`, `Gems/ImGui/Code/Source/ImGuiManager.cpp:125-133`

---

# Page: Editor Core Systems

# Editor Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/Core/EditorActionsHandler.cpp
- Code/Editor/Core/EditorActionsHandler.h
- Code/Editor/CryEdit.cpp
- Code/Editor/CryEdit.h
- Code/Editor/CryEditDoc.cpp
- Code/Editor/EditorPreferencesPageGeneral.cpp
- Code/Editor/EditorPreferencesPageGeneral.h
- Code/Editor/EditorPreferencesPageViewportGeneral.cpp
- Code/Editor/EditorPreferencesPageViewportGeneral.h
- Code/Editor/GameEngine.cpp
- Code/Editor/IEditor.h
- Code/Editor/IEditorImpl.cpp
- Code/Editor/IEditorImpl.h
- Code/Editor/Lib/Tests/IEditorMock.h
- Code/Editor/MainWindow.cpp
- Code/Editor/MainWindow.h
- Code/Editor/QtUtilWin.h
- Code/Editor/Settings.cpp
- Code/Editor/Settings.h
- Code/Editor/ViewPane.cpp
- Code/Editor/ViewPane.h
- Code/Editor/ViewportTitleDlg.cpp
- Code/Editor/ViewportTitleDlg.h
- Code/Editor/ViewportTitleDlg.ui
- Code/Editor/editor_lib_files.cmake
- Code/Framework/AzCore/AzCore/Script/ScriptAsset.cpp
- Code/Framework/AzCore/AzCore/Script/ScriptAsset.h
- Code/Framework/AzCore/AzCore/Script/ScriptContextDebug.h
- Code/Framework/AzCore/AzCore/Script/ScriptSystemComponent.h
- Code/Framework/AzFramework/AzFramework/Script/ScriptComponent.cpp
- Code/Framework/AzFramework/AzFramework/Script/ScriptComponent.h
- Code/Framework/AzManipulatorTestFramework/Tests/BusCallTest.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/API/ToolsApplicationAPI.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerRegistrationNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AzToolsFrameworkModule.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeActionHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeActionHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorActionUpdaterIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorContextIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorMenuIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorToolBarIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/EditorSettingsAPIBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/EditorEntitySortComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/EditorEntitySortComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/ScriptEditorComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/ScriptEditorComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportSettings.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportSettings.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportTypes.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportTypes.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/EntitySnapDragHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/EntitySnapDragHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportDragCancelBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapSourceBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapper.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapping.h
- Code/Framework/AzToolsFramework/AzToolsFramework/aztoolsframework_files.cmake
- Code/Framework/AzToolsFramework/Tests/AzToolsFrameworkTestHelpersTest.cpp

</details>



This page provides a high-level overview of the O3DE Editor's core infrastructure, focusing on the primary subsystems that enable UI frameworks, content authoring tools, viewport interaction, and asset management interfaces. The editor is built as a modular application leveraging `AzToolsFramework` and Qt, coordinated by the main application entry point `CCryEditApp` [Code/Editor/CryEdit.h:86-91]() and application lifecycle manager `ToolsApplication` [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.h:27-30]().

For details on specific major editor subsystems, see the following child pages:
- [Document Property Editor](#2.1) — Detailed documentation of the DPE UI framework, its DOM-based architecture, reflection integration, and how it enables generic property editing throughout the editor, including legacy `ReflectedPropertyEditor` and `EntityPropertyEditor` bridges.
- [Asset Browser](#2.2) — Documentation of the Asset Browser UI, including its model-view architecture, filtering system, user interactions, asset picker/editor widgets, and integration with the Asset Processor backend.
- [Prefab System](#2.3) — Comprehensive guide to the Prefab system, covering template-instance relationships, override propagation, prefab focus/outliner integration, runtime conversion to Spawnables, and editor integration.
- [Viewport and Editor Interaction](#2.4) — Documentation of the editor viewport system, camera controls, entity selection/transform manipulators, component modes, shape viewport edits, and the action/menu management framework.
- [Editor Application Shell and Legacy Tools](#2.5) — Documentation of the CryEdit application lifecycle (`CCryEditApp`), `MainWindow`, document and level management (`CCryEditDoc`), view pane manager (`QtViewPaneManager`), and legacy authoring tools such as TrackView animation editing.

## High-Level Editor System Overview

The O3DE Editor integrates various core systems responsible for window management, menus, toolbars, and asset interactions. The main window `MainWindow` [Code/Editor/MainWindow.h:243]() hosts diverse view panes and docks, while `ActionManagerSystemComponent` [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h:12-13]() registers actions, menus, and toolbars.

**Diagram: "O3DE Editor Core System Architecture"**

```mermaid
graph TD
    "CCryEditApp[CCryEditApp]" --> "ToolsApplication[ToolsApplication]"
    "CCryEditApp" --> "MainWindow[MainWindow]"
    "MainWindow" --> "AzAssetBrowserWindow[AzAssetBrowserWindow]"
    "MainWindow" --> "CLayoutViewPane[CLayoutViewPane / Viewport]"
    "MainWindow" --> "ActionManagerSystemComponent[ActionManagerSystemComponent]"
    "ToolsApplication" --> "PrefabSystemComponent[PrefabSystemComponent]"
    "ToolsApplication" --> "PropertyManagerComponent[PropertyManagerComponent]"
```

Sources:
- [Code/Editor/CryEdit.h:86-91]()
- [Code/Editor/MainWindow.h:243]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.h:27-30]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h:12-13]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-57]()

## Core Editor Subsystems Summary

The editor infrastructure is partitioned into several independent yet tightly coordinated subsystems. Below is a summary mapping high-level tool components to their core code entities:

| Subsystem | Main Code Classes / Interfaces | Role Overview |
|---|---|---|
| **Document Property Editor** | `PropertyManagerComponent`, `PropertyCtrl` [Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyManagerComponent.h](), [Code/Editor/Controls/ReflectedPropertyControl/PropertyCtrl.h]() | DOM-backed reflection UI framework providing generic property inspection and editing for components and assets. For details, see [Document Property Editor](#2.1). |
| **Asset Browser** | `AzAssetBrowserWindow`, `AzAssetBrowserRequestHandler` [Code/Editor/MainWindow.h:91](), [Code/Editor/IEditorImpl.cpp:58]() | Asset management interface communicating with the Asset Processor backend for file filtering, thumbnails, and drag-and-drop. For details, see [Asset Browser](#2.2). |
| **Prefab System** | `PrefabSystemComponent`, `PrefabIntegrationManager` [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-57](), [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.h]() | Template-instance hierarchical management, override tracking, and runtime spawnable conversion. For details, see [Prefab System](#2.3). |
| **Viewport & Interaction** | `CLayoutViewPane`, `EditorInteractionSystemComponent` [Code/Editor/ViewPane.h:67](), [Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorInteractionSystemComponent.h]() | 3D rendering viewports, camera navigation, raycasting, and manipulator tools. For details, see [Viewport and Editor Interaction](#2.4). |
| **Application Shell & Legacy Tools** | `CCryEditApp`, `MainWindow`, `QtViewPaneManager` [Code/Editor/CryEdit.h:86-91](), [Code/Editor/MainWindow.h:243](), [Code/Editor/Core/EditorActionsHandler.h]() | Application lifecycle, dock/view management, level document handling (`CCryEditDoc`), and legacy authoring tools like TrackView. For details, see [Editor Application Shell and Legacy Tools](#2.5). |

Sources:
- [Code/Editor/MainWindow.h:91]()
- [Code/Editor/ViewPane.h:67-70]()
- [Code/Editor/IEditorImpl.cpp:58-60]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-57]()
- [Code/Editor/CryEdit.h:86-91]()

## System Integration and Action Management

Editor commands, hotkeys, and menu structures are centralized under the Action Management framework (`ActionManagerInterface`, `MenuManagerInterface`, `ToolBarManagerInterface`) [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManagerInterface.h](), [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Menu/MenuManagerInterface.h](), [Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ToolBar/ToolBarManagerInterface.h](). `EditorActionsHandler` registers default bindings, toolbars, and context menus for viewports and panels [Code/Editor/Core/EditorActionsHandler.cpp:115-164]().

**Diagram: "Editor Action Management Integration"**

```mermaid
graph TD
    "EditorActionsHandler[EditorActionsHandler]" -->|"Registers actions"| "ActionManagerInterface[ActionManagerInterface]"
    "EditorActionsHandler" -->|"Registers menus"| "MenuManagerInterface[MenuManagerInterface]"
    "EditorActionsHandler" -->|"Registers toolbars"| "ToolBarManagerInterface[ToolBarManagerInterface]"
    "CLayoutViewPane[CLayoutViewPane]" -->|"Generates toolbar"| "ToolBarManagerInterface"
    "CLayoutViewPane" -->|"Shows context menu"| "MenuManagerInterface"
```

Sources:
- [Code/Editor/Core/EditorActionsHandler.cpp:115-164]()
- [Code/Editor/ViewPane.cpp:92-98]()

## Editor Data Flow and Persistence

The editor operates as an interactive authoring layer over AzCore reflection, Prefab files, and the Asset Processor pipeline. Global editor preferences and viewport options are managed via `SEditorSettings` (global instance `gSettings`) [Code/Editor/Settings.h:35-40]() and synchronized through settings registries and Qt configuration groups.

Sources:
- [Code/Editor/Settings.h:35-40]()
- [Code/Editor/MainWindow.cpp:135-225]()

---

# Page: Document Property Editor

# Document Property Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/AzCore/DOM/Backends/JSON/JsonBackend.h
- Code/Framework/AzCore/AzCore/DOM/Backends/JSON/JsonSerializationUtils.cpp
- Code/Framework/AzCore/AzCore/DOM/Backends/JSON/JsonSerializationUtils.h
- Code/Framework/AzCore/AzCore/DOM/DomBackend.cpp
- Code/Framework/AzCore/AzCore/DOM/DomBackend.h
- Code/Framework/AzCore/AzCore/DOM/DomUtils.cpp
- Code/Framework/AzCore/AzCore/DOM/DomUtils.h
- Code/Framework/AzCore/AzCore/DOM/DomValue.cpp
- Code/Framework/AzCore/AzCore/DOM/DomValue.h
- Code/Framework/AzCore/AzCore/DOM/DomValueWriter.cpp
- Code/Framework/AzCore/AzCore/DOM/DomValueWriter.h
- Code/Framework/AzCore/AzCore/DOM/DomVisitor.cpp
- Code/Framework/AzCore/AzCore/DOM/DomVisitor.h
- Code/Framework/AzCore/AzCore/Serialization/EditContextConstants.inl
- Code/Framework/AzCore/Tests/DOM/DomFixtures.h
- Code/Framework/AzCore/Tests/DOM/DomJsonBenchmarks.cpp
- Code/Framework/AzCore/Tests/DOM/DomJsonTests.cpp
- Code/Framework/AzCore/Tests/DOM/DomValueBenchmarks.cpp
- Code/Framework/AzCore/Tests/DOM/DomValueTests.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/AdapterBuilder.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/AdapterBuilder.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/CvarAdapter.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentSchema.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentSchema.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/FilterAdapter.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/FilterAdapter.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/MetaAdapter.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/MetaAdapter.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorSystem.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorSystem.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorSystemInterface.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/Reflection/LegacyReflectionBridge.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/Reflection/LegacyReflectionBridge.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/ReflectionAdapter.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/ReflectionAdapter.h
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/RoutingAdapter.cpp
- Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/RoutingAdapter.h
- Code/Framework/AzFramework/Tests/DocumentPropertyEditor/AdapterBuilderTests.cpp
- Code/Framework/AzFramework/Tests/DocumentPropertyEditor/CvarAdapterTests.cpp
- Code/Framework/AzQtComponents/AzQtComponents/DPEDebugViewStandalone/ExampleAdapter.cpp
- Code/Framework/AzQtComponents/AzQtComponents/DPEDebugViewStandalone/ExampleAdapter.h
- Code/Framework/AzQtComponents/AzQtComponents/DPEDebugViewStandalone/main.cpp
- Code/Framework/AzQtComponents/AzQtComponents/azqtcomponents_debugviewstandalone_files.cmake
- Code/Framework/AzQtComponents/CMakeLists.txt
- Code/Framework/AzToolsFramework/AzToolsFramework/API/EntityPropertyEditorNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/API/EntityPropertyEditorRequestsBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/DocumentPropertyEditor/PrefabComponentAdapter.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/DocumentPropertyEditor/PrefabOverrideLabelHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/DocumentPropertyEditor/PrefabOverrideLabelHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/DocumentPropertyEditor/PrefabPropertyEditorNodes.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DPEDebugViewer/DPEDebugModel.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DPEDebugViewer/DPEDebugModel.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DPEDebugViewer/DPEDebugTextView.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DPEDebugViewer/DPEDebugWindow.ui
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/ContainerActionButtonHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/ContainerActionButtonHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DPEComponentAdapter.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DPEComponentAdapter.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/GenericButtonHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/GenericButtonHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/IPropertyEditor.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyEditorToolsSystem.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyEditorToolsSystem.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyEditorToolsSystemInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyHandlerWidget.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyHandlerWidget.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/ComponentEditor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/ComponentEditor.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/EntityPropertyEditor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/EntityPropertyEditor.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/EntityPropertyEditor.ui
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/GenericComboBoxCtrl.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/GenericComboBoxCtrl.inl
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/InstanceDataHierarchy.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyBoolComboBoxCtrl.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyDoubleSliderCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyDoubleSpinCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyDoubleSpinCtrl.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyEditorAPI_Internals.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyRowWidget.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyRowWidget.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyStringComboBoxCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/ReflectedPropertyEditor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/ReflectedPropertyEditor.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/Resources/Icons.qrc
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/Resources/blank.png
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/Resources/collapse_all.svg
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/Resources/reset_icon.png
- Code/Framework/AzToolsFramework/Tests/Prefab/Benchmark/Spawnable/SpawnAllEntitiesBenchmarks.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/Benchmark/Spawnable/SpawnableBenchmarkFixture.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/Benchmark/Spawnable/SpawnableBenchmarkFixture.h
- Code/Framework/AzToolsFramework/Tests/Prefab/Overrides/PrefabInspectorOverrideTests.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Inspector/InspectorPropertyGroupWidget.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Inspector/InspectorPropertyGroupWidget.cpp
- Gems/GradientSignal/Code/Source/GradientSampler.cpp
- Gems/GraphCanvas/Code/StaticLib/GraphCanvas/Styling/SelectorImplementations.h
- Gems/LyShine/Code/Source/Animation/AnimNode.h
- Gems/LyShine/Code/Source/Animation/AzEntityNode.cpp
- Gems/LyShine/Code/Source/Animation/AzEntityNode.h
- Gems/LyShine/Code/Source/Animation/UiAnimationSystem.h
- Gems/LyShine/Code/Source/UiInteractableComponent.cpp
- Gems/LyShine/Code/Source/UiInteractableState.cpp
- Gems/LyShine/Code/Source/UiInteractableState.h
- Gems/LyShineExamples/Assets/UI/Canvases/LyShineExamples/Comp/Text/ImageMarkup.uicanvas
- Gems/NvCloth/Code/Source/Editor/MeshNodeHandler.cpp
- Gems/NvCloth/Code/Source/Editor/MeshNodeHandler.h
- Gems/Vegetation/Code/Include/Vegetation/Editor/EditorAreaComponentBase.h
- Gems/Vegetation/Code/Source/Components/DescriptorListComponent.cpp
- Gems/Vegetation/Code/Source/Descriptor.cpp
- Gems/Vegetation/Code/Source/PrefabInstanceSpawner.cpp
- Gems/Vegetation/Code/Source/VegetationSystemComponent.cpp
- Gems/Vegetation/Code/Tests/PrefabInstanceSpawnerTests.cpp
- Gems/Vegetation/Code/Tests/VegetationTest.h
- Gems/Vegetation/Code/vegetation_files.cmake
- Gems/Vegetation/Code/vegetation_tests_files.cmake

</details>



## Purpose and Scope

The Document Property Editor (DPE) is a generic, DOM-based UI framework that provides property editing capabilities throughout the O3DE Editor. It transforms arbitrary data sources into hierarchical property grids using a flexible adapter pattern and a standardized Document Object Model (`AZ::Dom::Value`) representation.

The DPE serves as the modern replacement for the legacy Reflected Property Editor (RPE), offering improved extensibility, cleaner separation of concerns, and support for filtering and dynamic content. It is used extensively for Entity inspection [Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/EntityPropertyEditor.cpp:131-147](), CVar editing [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:31-37](), and Prefab property overrides [Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/EntityPropertyEditor.cpp:53-55]().

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:182-194]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h:96-183]()`

---

## Architecture Overview

The DPE architecture separates data representation, transformation, and visualization into distinct layers, bridging high-level architectural concepts to concrete codebase classes and interfaces.

```mermaid
graph TB
    subgraph "Data Sources Space"
        ReflectedData["AZ::SerializeContext"]
        CVars["AZ::IConsole"]
        SettingsRegistry["AZ::SettingsRegistry"]
    end
    
    subgraph "Adapter Layer Space"
        ReflectionAdapter["AZ::DocumentPropertyEditor::ReflectionAdapter"]
        CvarAdapter["AZ::DocumentPropertyEditor::CvarAdapter"]
        SettingsAdapter["AZ::DocumentPropertyEditor::SettingsRegistryAdapter"]
        DocumentAdapter["AZ::DocumentPropertyEditor::DocumentAdapter"]
    end
    
    subgraph "DOM Representation Space"
        DomValue["AZ::Dom::Value"]
        NodeDefinition["AZ::DocumentPropertyEditor::NodeDefinition"]
    end
    
    subgraph "UI Layer Space"
        DPEWidget["AzToolsFramework::DocumentPropertyEditor"]
        RowWidget["AzToolsFramework::DPERowWidget"]
        LayoutWidget["AzToolsFramework::DPELayout"]
        HandlerWidget["AzToolsFramework::PropertyHandlerWidget"]
    end
    
    ReflectedData -->|"Adapts"| ReflectionAdapter
    CVars -->|"Adapts"| CvarAdapter
    SettingsRegistry -->|"Adapts"| SettingsAdapter
    
    ReflectionAdapter -->|"Inherits"| DocumentAdapter
    CvarAdapter -->|"Inherits"| DocumentAdapter
    SettingsAdapter -->|"Inherits"| DocumentAdapter
    
    DocumentAdapter -->|"GenerateContents()"| DomValue
    DomValue -->|"Structured via"| NodeDefinition
    
    DomValue -->|"SetAdapter()"| DPEWidget
    DPEWidget -->|"Creates"| RowWidget
    RowWidget -->|"Uses"| LayoutWidget
    RowWidget -->|"Instantiates"| HandlerWidget
```
Sources: `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h:96-183]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:182-200]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/ReflectionAdapter.h:21-30]()`

---

## Core Components

### DocumentAdapter

`DocumentAdapter` is the abstract base class defined in `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h]()` that transforms a data source into a DOM hierarchy. It provides an event-driven interface for notifying views when content changes.

**Key Responsibilities:**
- Generate DOM contents via `GenerateContents()` [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h:175]()
- Emit change events (`ResetEvent`, `ChangedEvent`) when data updates [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h:105-115]()
- Handle adapter messages for user interactions [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:199-206]()

**Core API:**

| Method | Purpose |
|--------|---------|
| `GetContents()` | Returns cached DOM value, generates if null [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:34-51]() |
| `NotifyResetDocument()` | Signals complete content refresh [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:105-153]() |
| `NotifyContentsChanged()` | Sends incremental patches [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:155-192]() |
| `SendAdapterMessage()` | Routes user interactions to handlers [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:199-206]() |

Sources: `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.h:96-212]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:26-250]()`

---

### DocumentPropertyEditor Widget

`DocumentPropertyEditor` (`[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h]`) is the Qt widget that renders a `DocumentAdapter`'s contents as an interactive property grid.

```mermaid
graph LR
    DPE["AzToolsFramework::DocumentPropertyEditor"]
    VerticalLayout["QVBoxLayout"]
    RootRow["AzToolsFramework::DPERowWidget"]
    ChildRows["AzToolsFramework::DPERowWidget[]"]
    
    DPE -->|"Contains"| VerticalLayout
    VerticalLayout -->|"Adds"| RootRow
    RootRow -->|"Creates"| ChildRows
    
    Adapter["AZ::DocumentPropertyEditor::DocumentAdapterPtr"]
    ResetHandler["ResetEvent::Handler"]
    ChangedHandler["ChangedEvent::Handler"]
    
    Adapter -->|"Connects"| ResetHandler
    Adapter -->|"Connects"| ChangedHandler
    ResetHandler -->|"Calls"| HandleReset["HandleReset()"]
    ChangedHandler -->|"Calls"| HandleDomChange["HandleDomChange()"]
```
Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:182-200]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1114-1222]()`

**Key Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `SetAdapter()` | `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1178-1222]()` | Binds adapter and subscribes to events |
| `HandleReset()` | `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1114-1152]()` | Rebuilds entire UI from scratch |
| `HandleDomChange()` | `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1154-1171]()` | Applies incremental DOM patches |

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:182-200]`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1114-1222]`

---

### DPERowWidget and DPELayout

`DPERowWidget` represents a single row in the property hierarchy [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:97-180](), while `DPELayout` handles column-based positioning and expander management [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:37-95]().

**Column Layout Algorithm:**
The layout uses a weighted distribution for columns [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:235-404]():
- If there are exactly two columns, the first column gets 2/5ths of the width and the second gets 3/5ths [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:250-252]().
- Otherwise, columns are divided equally.

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:37-180]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:65-404]()`

---

## DOM-Based Data Model

The DPE represents all UI content as a hierarchical DOM structure using `AZ::Dom::Value` (`[Code/Framework/AzCore/AzCore/DOM/DomValue.h]()`).

### Node Types

| Node Type | Purpose |
|-----------|---------|
| `Adapter` | The top-level tag for a DocumentAdapter [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:53-71]() |
| `Row` | An adapter entry that may contain child nodes or other Rows [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:74-84]() |
| `Label` | A textual label rendered as part of a Row [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:95-100]() |
| `PropertyEditor` | A property editor that edits an associated value [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:128-168]() |

### Core Attributes

Attributes control behavior and metadata for nodes:
- `Visibility`: Determines if an entry or its children are shown [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:28-34]().
- `ReadOnly`: Disables user editing [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:41]().
- `Type`: For `PropertyEditor` nodes, specifies the handler type (e.g., "SpinBox", "LineEdit") [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:132]().
- `Value`: The data being edited [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:134]().

Sources: `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.h:1-170]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/PropertyEditorNodes.cpp:1-50]()`

---

## Reflection Integration

The `ReflectionAdapter` bridges the C++ `SerializeContext` and `EditContext` to the DPE's DOM model.

```mermaid
graph TB
    subgraph "Input Space"
        CppInstance["void* Object Instance"]
        SerializeContext["AZ::SerializeContext"]
    end
    
    subgraph "Reflection Translation Space"
        ReflectionAdapter["AZ::DocumentPropertyEditor::ReflectionAdapter"]
        ReflectionImpl["AZ::DocumentPropertyEditor::ReflectionAdapterReflectionImpl"]
        LegacyBridge["AZ::Reflection::LegacyReflectionBridge"]
    end
    
    subgraph "DOM Output Space"
        AdapterBuilder["AZ::DocumentPropertyEditor::AdapterBuilder"]
        DomValueOutput["AZ::Dom::Value Tree"]
    end
    
    CppInstance --> ReflectionAdapter
    ReflectionAdapter --> ReflectionImpl
    ReflectionImpl --> LegacyBridge
    LegacyBridge -->|"Extracts Attributes"| SerializeContext
    LegacyBridge --> AdapterBuilder
    AdapterBuilder --> DomValueOutput
```
Sources: `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/ReflectionAdapter.cpp:1-200]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/Reflection/LegacyReflectionBridge.cpp:1-500]()`

**Key Logic:**
- `LegacyReflectionBridge` iterates through reflected fields and converts `EditContext` attributes into DPE node attributes [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/Reflection/LegacyReflectionBridge.cpp:476-500]().
- `StringifyInstance` provides string representations for non-editable keys (e.g., in maps) [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/Reflection/LegacyReflectionBridge.cpp:43-140]().
- `ReflectionAdapterReflectionImpl` handles container operations like adding/removing elements from `AZStd::vector` or `AZStd::map` [Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/ReflectionAdapter.cpp:56-116]().

Sources: `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/ReflectionAdapter.cpp:1-200]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/Reflection/LegacyReflectionBridge.cpp:1-500]()`

---

## Property Handler System

Property handlers are widget factories that create UI controls for specific property types.

```mermaid
graph TB
    subgraph "Registry Space"
        SystemInterface["AzToolsFramework::PropertyEditorToolsSystemInterface"]
        HandlerRegistry["m_propertyHandlers map"]
    end
    
    subgraph "Handler Types Space"
        NativeHandler["AzToolsFramework::PropertyHandlerWidgetInterface"]
        LegacyHandler["AzToolsFramework::PropertyHandlerBase"]
        Wrapper["AzToolsFramework::RpePropertyHandlerWrapper"]
    end
    
    SystemInterface -->|"Register"| HandlerRegistry
    HandlerRegistry -->|"Resolves Native"| NativeHandler
    HandlerRegistry -->|"Resolves Legacy"| Wrapper
    Wrapper -->|"Wraps"| LegacyHandler
```
Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyEditorToolsSystemInterface.h:1-89]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyEditorAPI_Internals.h:110-144]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1256-1350]()`

**Lifecycle:**
1. **Lookup**: The `DocumentPropertyEditor` looks up a handler ID from the `handlerId` attribute in the DOM [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:47-50]().
2. **Creation**: `CreateWidgetForHandler` retrieves a widget from an `InstancePool` or creates a new one [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1256-1295]().
3. **Binding**: The widget is updated with the current DOM value via `SetValueFromDom` [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyHandlerWidget.h:45-50]().

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/PropertyEditorToolsSystemInterface.h:1-89]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyEditorAPI_Internals.h:110-144]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:1256-1350]()`

---

## Data Flow and Patching

The DPE uses incremental patching to update the UI without full rebuilds.

| Operation | Action |
|-----------|--------|
| `Add` | Inserts a new child widget into the `DPERowWidget` [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:861-865](). |
| `Remove` | Destroys or recycles a child widget [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:855-858](). |
| `Replace` | Updates the value or attributes of an existing widget [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:821-848](). |
| `Move` | Reorders widgets within the layout [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:740-816](). |

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.cpp:738-926]()`, `[Code/Framework/AzFramework/AzFramework/DocumentPropertyEditor/DocumentAdapter.cpp:155-192]()`

---

# Page: Asset Browser

# Asset Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/AssetEditor/AssetEditorRequestsHandler.cpp
- Code/Editor/AssetEditor/AssetEditorRequestsHandler.h
- Code/Editor/AssetEditor/AssetEditorWindow.cpp
- Code/Editor/AssetEditor/AssetEditorWindow.h
- Code/Editor/AzAssetBrowser/AzAssetBrowserRequestHandler.cpp
- Code/Editor/AzAssetBrowser/AzAssetBrowserRequestHandler.h
- Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp
- Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.h
- Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.ui
- Code/Editor/LyViewPaneNames.h
- Code/Editor/Style/Editor.qss
- Code/Framework/AzQtComponents/AzQtComponents/Components/DockBarButton.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/DockBarButton.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/InteractiveWindowGeometryChanger.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/Style.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Style.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/AssetFolderThumbnailView.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/AssetFolderThumbnailView.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TabWidget.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TabWidget.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TabWidget.qss
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TabWidgetActionToolBar.qss
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TabWidgetConfig.ini
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TitleBar.qss
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/ToolButton.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/resources.qrc
- Code/Framework/AzToolsFramework/AzToolsFramework/API/EditorAssetSystemAPI.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Asset/AssetSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Asset/AssetSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserEntityInspectorWidget.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserEntityInspectorWidget.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserTableViewProxyModel.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserTableViewProxyModel.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserThumbnailViewProxyModel.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserThumbnailViewProxyModel.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetPicker/AssetPickerDialog.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetPicker/AssetPickerDialog.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetPicker/AssetPickerDialog.ui
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Search/Filter.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Search/Filter.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Search/SearchWidget.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Search/SearchWidget.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTableView.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTableView.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserThumbnailView.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserThumbnailView.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTreeView.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTreeView.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserViewUtils.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserViewUtils.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetEditor/AssetEditorBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetEditor/AssetEditorTab.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetEditor/AssetEditorTab.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetEditor/AssetEditorWidget.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetEditor/AssetEditorWidget.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/GrowTextEdit.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/GrowTextEdit.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyAssetCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyAssetCtrl.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/ThumbnailPropertyCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/ThumbnailPropertyCtrl.h
- Code/Framework/AzToolsFramework/Tests/AssetSystemMocks.h
- Code/Tools/SceneAPI/SceneUI/RowWidgets/HeaderHandler.cpp
- Gems/EMotionFX/Code/EMotionFX/Pipeline/RCExt/Actor/MorphTargetExporter.cpp
- Gems/GradientSignal/Code/Source/Editor/EditorStreamingImageAssetCtrl.cpp
- Gems/GradientSignal/Code/Source/Editor/EditorStreamingImageAssetCtrl.h

</details>



## Purpose and Scope

The Asset Browser is O3DE's primary file and asset management interface within the editor. It provides developers and content creators with comprehensive tools for discovering, organizing, filtering, and interacting with project assets through multiple view modes including tree, thumbnail, and table layouts. This document covers its model-view architecture, filtering system, user interactions, inspector integration, and its communication with the Asset Processor backend.

For information about the broader asset processing pipeline that converts source assets into runtime formats, see [Asset Pipeline](#4).

Sources: [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:1-40](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h:1-30]()

---

## System Architecture

The Asset Browser implements a layered Model-View architecture leveraging Qt's Model/View framework. The system decouples data storage (`AssetBrowserModel`), filtering logic (`AssetBrowserFilterModel`), and visual presentation (`AssetBrowserTreeView`, `AssetBrowserThumbnailView`, `AssetBrowserTableView`). Specialized proxy models handle format adaptation while maintaining a single source of truth backed by the Asset Processor database.

### Core Component Architecture (Code Entity Space)

Title: Core Component Architecture Mapping

```mermaid
graph TD
    subgraph "UI_Layer"
        ABW["AzAssetBrowserWindow"]
        SW["SearchWidget"]
    end
    
    subgraph "View_Layer"
        TreeView["AssetBrowserTreeView"]
        ThumbnailView["AssetBrowserThumbnailView"]
        TableView["AssetBrowserTableView"]
    end
    
    subgraph "Proxy_Model_Layer"
        FilterModel["AssetBrowserFilterModel"]
        ThumbnailProxy["AssetBrowserThumbnailViewProxyModel"]
        TableProxy["AssetBrowserTableViewProxyModel"]
    end
    
    subgraph "Data_Model_Layer"
        ABM["AssetBrowserModel"]
    end
    
    ABW --> TreeView
    ABW --> ThumbnailView
    ABW --> TableView
    TreeView --> FilterModel
    ThumbnailView --> ThumbnailProxy
    TableView --> TableProxy
    ThumbnailProxy --> FilterModel
    TableProxy --> FilterModel
    FilterModel --> ABM
```

Sources: [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:104-120](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h:40-120](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:35-56](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserThumbnailView.cpp:39-50]()

**Key Architectural Patterns:**
- **Single Data Source**: `AssetBrowserModel` maintains the authoritative asset tree structure via its root entry pointer [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h:118-118]().
- **Filter Chain**: `AssetBrowserFilterModel` intercepts queries via `filterAcceptsRow()` to apply text and type filters before data propagates to view widgets [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:140-164]().
- **View-Specific Proxies**: Thumbnail and table views utilize specialized proxy models (`AssetBrowserThumbnailViewProxyModel`, `AssetBrowserTableViewProxyModel`) for column visibility and layout adjustments [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserThumbnailView.cpp:42-43](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTableView.cpp:47-48]().

Sources: [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:104-120](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h:40-120](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:35-56]()

---

## Main Window and UI Framework

The `AzAssetBrowserWindow` class coordinates all Asset Browser features, layout switching, search input binding, and window state management [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:104-136](). 

### Window Layout and Responsive Design

The UI is instantiated from `AzAssetBrowserWindow.ui` [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.ui:1-230](). It configures a search widget (`SearchWidget`) combined with view toggle controls, a create asset menu button, and multiple docked panels.

- **Narrow Mode Adaptation**: When the window width shrinks below `s_narrowModeThreshold` (700 pixels), the layout dynamically adjusts its container elements to maintain usability in compact docking spaces [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:47-50]().
- **Event Handling**: `ListenerForShowAssetEditorEvent` listens to editor events to bring the Asset Browser to focus and select specific asset paths when requested via `SelectAsset(const QString& assetPath)` [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:72-99]().

Sources: [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.ui:1-230](), [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:47-50](), [Code/Editor/AzAssetBrowser/AzAssetBrowserWindow.cpp:72-136]()

---

## Asset Data Model and Entry System

The data layer is structured around hierarchy classes inheriting from `AssetBrowserEntry`.

### Asset Entry Hierarchy

Title: Asset Browser Entry Hierarchy

```mermaid
graph TD
    ABE["AssetBrowserEntry"]
    
    ABE --> RootEntry["RootAssetBrowserEntry"]
    ABE --> FolderEntry["FolderAssetBrowserEntry"]
    ABE --> SourceEntry["SourceAssetBrowserEntry"]
    ABE --> ProductEntry["ProductAssetBrowserEntry"]
```

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Entries/AssetBrowserEntry.h:34-40](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h:118-118]()

**Entry Type Responsibilities:**

| Entry Type | Role & Code Definition |
|------------|------------------------|
| `AssetBrowserEntry` | Base class providing common identifier, path, and metadata APIs [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserEntry.h:14](). |
| `FolderAssetBrowserEntry` | Represents directories within the project asset structure [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Entries/FolderAssetBrowserEntry.h](). |
| `SourceAssetBrowserEntry` | Represents raw source files (`.fbx`, `.png`, `.wav`) [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Entries/SourceAssetBrowserEntry.h](). |
| `ProductAssetBrowserEntry` | Represents compiled output products generated by Asset Processor (`.azmodel`, `.texture`) [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Entries/ProductAssetBrowserEntry.h](). |

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Entries/AssetBrowserEntry.h:34-40](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserModel.h:118-118](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:9-11]()

---

## View System Implementation

The Asset Browser features three primary view widgets, each supporting selection models, drag-and-drop operations, and context menus.

### Tree View (`AssetBrowserTreeView`)
`AssetBrowserTreeView` inherits from `QTreeViewWithStateSaving` to preserve expansion state across sessions [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTreeView.cpp:70-73](). It uses an `EntryDelegate` (`EntryDelegate`) for customized drawing [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTreeView.cpp:71-75]() and handles hotkeys for deletion, duplication, renaming, and path copying [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTreeView.cpp:99-146]().

### Thumbnail View (`AssetBrowserThumbnailView`)
Wraps `AzQtComponents::AssetFolderThumbnailView` via `AssetBrowserThumbnailViewProxyModel` [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserThumbnailView.cpp:39-48](). Custom item delegates (`AssetFolderThumbnailViewDelegate`) handle rendering item badges, card frames, and elided multiline labels [Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/AssetFolderThumbnailView.cpp:40-94]().

### Table View (`AssetBrowserTableView`)
Displays tabular asset metadata using `AssetBrowserTableViewProxyModel` and `AssetBrowserTreeToTableProxyModel`, allowing sorting by columns such as Name, Type, DiskSize, and Vertices [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTableView.cpp:44-80](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:45-53]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTreeView.cpp:69-149](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserThumbnailView.cpp:39-60](), [Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/AssetFolderThumbnailView.cpp:40-94](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Views/AssetBrowserTableView.cpp:44-88]()

---

## Search and Filter Framework

Filtering is handled centrally by `AssetBrowserFilterModel`, which extends `QSortFilterProxyModel` [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:35-38]().

- **Row Acceptance**: `filterAcceptsRow()` evaluates whether entries match criteria defined by `Filter` objects [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:140-164]().
- **String Highlighting**: Display names highlight matching search substrings dynamically using `GetAssetBrowserEntryNameWithHighlighting` [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:120-123]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserFilterModel.cpp:35-187](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/Search/Filter.h:8-11]()

---

## Asset Operations, Inspector, and Request Handling

### Asset Inspector Widget
`AssetBrowserEntityInspectorWidget` inspects selected assets, displaying property details or scene settings depending on user selection [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserEntityInspectorWidget.cpp:135-160](). It queries backing databases using `AssetDatabase::AssetDatabaseConnection` [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserEntityInspectorWidget.cpp:121-122]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetBrowser/AssetBrowserEntityInspectorWidget.cpp:119-160]()

### Request Handling & Primary Product Resolution (Code Entity Space)
When dropping or assigning compound source assets (such as an `.fbx` containing multiple meshes and materials), `AzAssetBrowserRequestHandlerPrivate::GetPrimaryProduct` determines the most representative product asset using sorting priorities and name-matching heuristics [Code/Editor/AzAssetBrowser/AzAssetBrowserRequestHandler.cpp:85-158]().

Title: Request Handler Primary Product Resolution

```mermaid
graph TD
    subgraph "Selection_Or_Drag_Action"
        Drop["Asset Drag and Drop or Picker Selection"]
    end
    
    subgraph "Request_Handler_Logic"
        GetPrimary["AzAssetBrowserRequestHandlerPrivate::GetPrimaryProduct"]
        FilterComp["ProductHasAssociatedComponent"]
        SortPriority["AZ::AssetTypeInfoBus::EventResult"]
    end
    
    subgraph "Result"
        SelectedProduct["ProductAssetBrowserEntry Selection"]
    end
    
    Drop --> GetPrimary
    GetPrimary --> FilterComp
    FilterComp --> SortPriority
    SortPriority --> SelectedProduct
```

Sources: [Code/Editor/AzAssetBrowser/AzAssetBrowserRequestHandler.cpp:85-160]()

---

# Page: Prefab System

# Prefab System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/editor_entity_utils.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/prefab_utils.py
- AutomatedTesting/Gem/PythonTests/Prefab/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/Prefab/LauncherTestSuite_Periodic.py
- AutomatedTesting/Gem/PythonTests/Prefab/TestSuite_DPEOverrides.py
- AutomatedTesting/Gem/PythonTests/Prefab/TestSuite_Main.py
- AutomatedTesting/Gem/PythonTests/Prefab/TestSuite_Periodic.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/__init__.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/add_entity/AddEntity_UnderAnotherEntity.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/add_entity/AddEntity_UnderChildEntityOfPrefab.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/add_entity/AddEntity_UnderContainerEntityOfPrefab.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/add_entity/AddEntity_UnderLevelPrefab.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/create_prefab/CreatePrefab_CreationFailsWithDifferentRootEntities.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/delete_prefab/DeletePrefab_ContainingNestedEntitiesAndNestedPrefabs.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/delete_prefab/DeletePrefab_DuplicatedPrefabInstance.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/duplicate_prefab/DuplicatePrefab_ContainingNestedEntitiesAndNestedPrefabs.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/launcher_utils.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/overrides/AddEntity_UnderUnfocusedInstanceAsOverride.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/overrides/EditEntity_UnderImmediateInstance.py
- AutomatedTesting/Gem/PythonTests/Prefab/tests/overrides/EditEntity_UnderNestedInstance.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/DPE_AllComponentPropertyTypesEditable.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/DPE_AllComponentsAddedRemoved.py
- AutomatedTesting/Gem/PythonTests/editor/TestSuite_DPE.py
- AutomatedTesting/Registry/editorpreferences.setreg
- AutomatedTesting/ScriptCanvas/Spawnables/QuitOnSuccessfulSpawn.scriptcanvas
- Code/Framework/AzCore/AzCore/Serialization/Json/AnySerializer.h
- Code/Framework/AzCore/AzCore/Serialization/Json/ByteStreamSerializer.h
- Code/Framework/AzCore/AzCore/Serialization/Json/JsonSystemComponent.cpp
- Code/Framework/AzCore/AzCore/Serialization/Json/RegistrationContext.cpp
- Code/Framework/AzCore/AzCore/Serialization/Json/RegistrationContext.h
- Code/Framework/AzCore/AzCore/Serialization/Json/UnsupportedTypesSerializer.cpp
- Code/Framework/AzCore/AzCore/Serialization/Json/UnsupportedTypesSerializer.h
- Code/Framework/AzCore/AzCore/Settings/ConfigurableStack.cpp
- Code/Framework/AzCore/AzCore/Settings/ConfigurableStack.h
- Code/Framework/AzCore/AzCore/Settings/ConfigurableStack.inl
- Code/Framework/AzCore/Tests/Serialization/Json/ByteStreamSerializerTests.cpp
- Code/Framework/AzCore/Tests/Serialization/Json/JsonRegistrationContextTests.cpp
- Code/Framework/AzCore/Tests/Serialization/Json/UnsupportedTypesSerializerTests.cpp
- Code/Framework/AzCore/Tests/Settings/ConfigurableStackTests.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/BreadCrumbs.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/BreadCrumbs.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/BreadCrumbs.qss
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/BreadCrumbsConfig.ini
- Code/Framework/AzQtComponents/AzQtComponents/Gallery/BreadCrumbsPage.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Images/Entity/prefab_edit_close.svg
- Code/Framework/AzQtComponents/AzQtComponents/Images/Entity/prefab_edit_open.svg
- Code/Framework/AzQtComponents/AzQtComponents/Images/Entity/prefab_edit_open_readonly.svg
- Code/Framework/AzQtComponents/AzQtComponents/Images/Entity/readonly.svg
- Code/Framework/AzToolsFramework/AzToolsFramework/ContainerEntity/ContainerEntityInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ContainerEntity/ContainerEntitySystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ContainerEntity/ContainerEntitySystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.h
- Code/Framework/AzToolsFramework/AzToolsFramework/FocusMode/FocusModeInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/FocusMode/FocusModeNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/FocusMode/FocusModeSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/FocusMode/FocusModeSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceToTemplateInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceToTemplatePropagator.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceToTemplatePropagator.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceUpdateExecutor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceUpdateExecutor.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceUpdateExecutorInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabEditorPreferences.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabEditorPreferences.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusPublicInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoaderInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicRequestHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicRequestHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponentInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabUndoHelpers.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabUndoHelpers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/ProceduralPrefabSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/ProceduralPrefabSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/ProceduralPrefabSystemComponentInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/AssetPlatformComponentRemover.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/AssetPlatformComponentRemover.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/EditorInfoRemover.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/EditorInfoRemover.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/InMemorySpawnableAssetUtils.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/InMemorySpawnableAssetUtils.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabCatchmentProcessor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabCatchmentProcessor.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabConversionPipeline.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabConversionPipeline.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabDocument.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabDocument.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabProcessorContext.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabProcessorContext.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/SpawnableUtils.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/SpawnableUtils.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoDeleteAsOverride.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoDeleteAsOverride.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoEntityOverrides.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoEntityOverrides.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/EditorEntityUi/EditorEntityUiHandlerBase.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/EditorEntityUi/EditorEntityUiHandlerBase.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutliner.qss
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerListModel.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerListModel.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerTreeView.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerTreeView.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerWidget.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerWidget.hxx
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/ActionManagerIdentifiers/PrefabActionUpdaterIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/LevelRootUiHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/LevelRootUiHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabUiHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabUiHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabViewportFocusPathHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabViewportFocusPathHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UnitTest/Mocks/MockFocusModeInterface.h
- Code/Framework/AzToolsFramework/Tests/FocusMode/ContainerEntitySelectionTests.cpp
- Code/Framework/AzToolsFramework/Tests/FocusMode/ContainerEntityTests.cpp
- Code/Framework/AzToolsFramework/Tests/FocusMode/EditorFocusModeFixture.cpp
- Code/Framework/AzToolsFramework/Tests/FocusMode/EditorFocusModeFixture.h
- Code/Framework/AzToolsFramework/Tests/FocusMode/EditorFocusModeSelectionFixture.h
- Code/Framework/AzToolsFramework/Tests/FocusMode/EditorFocusModeSelectionTests.cpp
- Code/Framework/AzToolsFramework/Tests/FocusMode/EditorFocusModeTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/Overrides/PrefabInspectorOverrideTestFixture.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/Overrides/PrefabInspectorOverrideTestFixture.h
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabAssetFixupTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabFocus/PrefabFocusTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabInstanceToTemplatePropagatorTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabProcessorRemoveComponentPerPlatformTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabUndoEditEntityTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabUpdateInstancesTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabUpdateTemplateTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabUpdateWithPatchesTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/SpawnableRemoveEditorInfoTests.cpp
- Gems/Prefab/PrefabBuilder/PrefabBuilderComponent.cpp
- Gems/Prefab/PrefabBuilder/PrefabBuilderComponent.h
- Registry/prefab.editor.setreg
- Registry/prefab.tools.setreg

</details>



## Purpose and Scope

The Prefab System provides a hierarchical asset authoring and instantiation framework for O3DE, enabling users to create reusable entity hierarchies that can be nested, instantiated, and edited with automatic propagation of changes. This document covers the core prefab architecture, template management, instance lifecycle, override propagation, runtime conversion to Spawnables (`AzFramework::Spawnable`), and editor integration.

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-85](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:33-65]()

## System Architecture Overview

The Prefab System consists of several interconnected components that manage templates, instances, and the editing workflow via structured DOM documents (`PrefabDom`) and runtime mapping classes.

### System Architecture with Key Classes

```mermaid
graph TB
    subgraph "Public API Layer"
        PrefabPublicInterface["AzToolsFramework::Prefab::PrefabPublicInterface"]
        PrefabPublicHandler["AzToolsFramework::Prefab::PrefabPublicHandler<br/>CreatePrefabInMemory()<br/>InstantiatePrefab()<br/>DetachPrefab()"]
    end
    
    subgraph "Core System Layer"
        PrefabSystemComponent["AzToolsFramework::Prefab::PrefabSystemComponent<br/>AddTemplate()<br/>PropagateTemplateChanges()<br/>GarbageCollectTemplates()"]
        PrefabLoader["AzToolsFramework::Prefab::PrefabLoader<br/>LoadTemplateFromFile()<br/>SaveTemplateToFile()"]
        InstanceUpdateExecutor["AzToolsFramework::Prefab::InstanceUpdateExecutor<br/>UpdateTemplateInstancesInQueue()"]
    end
    
    subgraph "Data Model Layer"
        Template["AzToolsFramework::Prefab::Template<br/>m_prefabDom<br/>m_filePath"]
        Instance["AzToolsFramework::Prefab::Instance<br/>m_containerEntity<br/>m_entities<br/>m_nestedInstances"]
        InstanceToTemplatePropagator["AzToolsFramework::Prefab::InstanceToTemplatePropagator<br/>GeneratePatch()<br/>PatchTemplate()"]
    end
    
    subgraph "Editor Integration Layer"
        PrefabIntegrationManager["AzToolsFramework::Prefab::PrefabIntegrationManager<br/>PrefabIntegrationManager()"]
        PrefabEditorEntityOwnershipService["AzToolsFramework::Entity::PrefabEditorEntityOwnershipService<br/>m_rootInstance<br/>AddEntity()<br/>Reset()"]
        PrefabFocusHandler["AzToolsFramework::Prefab::PrefabFocusHandler<br/>FocusOnOwningPrefab()<br/>GetFocusedPrefabInstance()"]
    end
    
    PrefabPublicInterface --> PrefabPublicHandler
    PrefabPublicHandler --> PrefabSystemComponent
    PrefabSystemComponent --> PrefabLoader
    PrefabSystemComponent --> Template
    Template --> Instance
    Instance --> InstanceUpdateExecutor
    InstanceToTemplatePropagator --> Template
    PrefabIntegrationManager --> PrefabPublicHandler
    PrefabEditorEntityOwnershipService --> Instance
```

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-85](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:33-65](), [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.cpp:72-137](), [Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp:33-66]()

## Core Components

### PrefabSystemComponent
`AzToolsFramework::Prefab::PrefabSystemComponent` serves as the central manager for all prefab operations, maintaining the authoritative registry of templates, instances, and links. It initializes core subsystems including `PrefabLoader`, `InstanceToTemplatePropagator`, `InstanceUpdateExecutor`, and `PrefabPublicHandler` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:37-50]().

- **Template Lifecycle Management**: Tracks loaded templates and manages garbage collection via `GarbageCollectTemplates()` on system ticks [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:116-134]().
- **Path Monitoring**: Handles asset path changes via `OnSourceFilePathNameChanged()` to ensure references remain synchronized [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:142-154]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.h:20-50](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:37-154]()

### PrefabPublicHandler
`AzToolsFramework::Prefab::PrefabPublicHandler` implements `PrefabPublicInterface` and provides the primary API for prefab manipulations such as creation, duplication, and detachment with full undo/redo transaction support [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:49-85]().

- `CreatePrefabInMemory()`: Orchestrates extracting selected entities into a new prefab template [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:104-140]().
- `InstantiatePrefab()`: Spawns instances from a template file path [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:53-57]().
- `DetachPrefab()`: Breaks template linkage and converts the instance back to raw entities [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:76-77]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-85](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:49-140]()

### Instance Class
`AzToolsFramework::Prefab::Instance` models an instantiated prefab template inside a scene hierarchy. It holds unique container entities, child entities (`m_entities`), and nested child instances (`m_nestedInstances`) [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/Instance.h:64-125]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/Instance.h:64-125](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/Instance.cpp:112-125]()

## Prefab Creation and Instantiation Flow

### Create Prefab Operation
When a user creates a prefab from existing entities, the system executes a sequence of validation, sorting, serialization, and undo caching steps:

1. **Validation**: `FindCommonRootOwningInstance` determines the common root entity and ensures the operation is valid within the active focus context [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:111-124]().
2. **Sorting**: Entities are ordered by hierarchy position via `EditorEntitySortRequestBus` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:129-140]().
3. **Serialization**: `PrefabDomUtils::StoreInstanceInPrefabDom` serializes instance trees into a JSON `PrefabDom` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp:57-115]().
4. **Undo Tracking**: Pre-modification state is captured using `PrefabUndoHelpers::UpdatePrefabInstance` [Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp:128-130]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:104-140](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp:57-115](), [Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp:106-130]()

### Instantiate Prefab Operation
1. **Loading**: `PrefabLoader` reads the `.prefab` file definition from disk [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp:71-115]().
2. **Deserialization**: `LoadInstanceHelper` parses the JSON DOM and reconstructs the instance tree [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp:135-147]().
3. **Asset Fixup**: Unresolved asset IDs are repaired via `FixUpInvalidAssets` using asset hint paths [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp:119-133]().
4. **Ownership Registration**: `PrefabEditorEntityOwnershipService` tracks created entities and binds them under the parent context [Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp:132-164]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp:71-115](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp:119-151](), [Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp:132-164]()

## Runtime Conversion to Spawnables

O3DE prefabs compile into `AzFramework::Spawnable` assets for runtime execution. 

### Conversion Pipeline & Network Prefabs
- **PrefabConversionPipeline**: Manages transformation steps from editor structures to runtime packages [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:70-73]().
- **AssetPlatformComponentRemover**: Strips editor-only components not needed on specific target platforms [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:72]().
- **EditorInfoRemover**: Removes developer annotations and metadata [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:73]().
- **NetworkPrefabProcessor**: Integrates multiplayer network bindings (such as `NetBindComponent`) into runtime spawnables during asset processing [Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp:25-78]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:70-73](), [Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp:25-78]()

## Override Propagation

Overrides allow template instances to carry unique local modifications. 

- **InstanceUpdateExecutor**: Periodically evaluates instances queued for updates via `UpdateTemplateInstancesInQueue()` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:138]().
- **InstanceToTemplatePropagator**: Compares instances against templates to compute structural patches [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:42]().
- **PrefabUndoCache**: Preserves entity states across override propagation and rollback actions [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:84]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:42-138](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:82-85]()

## Editor Integration

### Prefab Focus Mode
Focus mode lets users enter a nested prefab instance to edit its contents in isolation.

- **PrefabFocusHandler**: Implements `FocusOnOwningPrefab()` to shift editing context and selection [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp:123-146]().
- **PrefabEditScope**: Manages visibility scopes (e.g., `SHOW_NESTED_INSTANCES_CONTENT`) [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.h:106-107]().
- **PrefabFocusUndo**: Records focus history for undo/redo integration [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp:154-156]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp:123-156](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.h:39-107]()

### Entity Outliner Integration
- **EntityOutlinerListModel**: Queries editor interfaces via `EditorEntityInfoRequestBus` to represent prefab hierarchy nodes [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerListModel.cpp:137-141]().
- **ReadOnly Management**: Restricts editing on non-focused prefab entities using `ReadOnlyEntityPublicInterface` [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerListModel.cpp:123-127]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerListModel.cpp:120-141](), [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Outliner/EntityOutlinerWidget.cpp:163-173]()

## Data Flow: Code Entity Space

### Prefab Lifecycle and Serialization Sequence
```mermaid
sequenceDiagram
    participant UI as AzToolsFramework::Prefab::PrefabIntegrationManager
    participant PH as AzToolsFramework::Prefab::PrefabPublicHandler
    participant PS as AzToolsFramework::Prefab::PrefabSystemComponent
    participant PL as AzToolsFramework::Prefab::PrefabLoader
    participant DU as AzToolsFramework::Prefab::PrefabDomUtils

    Note over UI, PH: "User initiates prefab creation"
    UI->>PH: "CreatePrefabAndSaveToDisk(entityIds,filePath)"
    PH->>PH: "FindCommonRootOwningInstance()"
    PH->>DU: "StoreInstanceInPrefabDom(instance,prefabDom)"
    PH->>PS: "AddTemplate(template)"
    PH->>PL: "SaveTemplateToFile(template,filePath)"
    
    Note over UI, PH: "User instantiates prefab"
    UI->>PH: "InstantiatePrefab(filePath,parentId,transform)"
    PH->>PL: "LoadTemplateFromFile(filePath)"
    PL->>PS: "GetTemplateIdFromFilePath()"
    PS-->>PH: "templateId"
    PH->>DU: "LoadInstanceHelper(instance,prefabDom,flags)"
    PH->>PS: "CreateLink(source,target)"
```

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:104-140](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp:57-115](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp:71-115]()

### System-to-Code Class Mapping
```mermaid
graph TD
    subgraph "Natural Language Concept"
        NL_Sys["Prefab System Core"]
        NL_Handler["Public API Handler"]
        NL_Owning["Entity Ownership Service"]
        NL_Focus["Focus Mode Handler"]
    end

    subgraph "Code Entity Space"
        CE_Sys["AzToolsFramework::Prefab::PrefabSystemComponent"]
        CE_Handler["AzToolsFramework::Prefab::PrefabPublicHandler"]
        CE_Owning["AzToolsFramework::Entity::PrefabEditorEntityOwnershipService"]
        CE_Focus["AzToolsFramework::Prefab::PrefabFocusHandler"]
    end

    NL_Sys --> CE_Sys
    NL_Handler --> CE_Handler
    NL_Owning --> CE_Owning
    NL_Focus --> CE_Focus
```

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.h:20-50](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-85](), [Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp:33-66](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp:29-74]()

## Key Functions and Classes

| Class/Interface | Key Function | Description |
| :--- | :--- | :--- |
| `AzToolsFramework::Prefab::PrefabPublicInterface` | `CreatePrefabInMemory` | Creates a new prefab template from selected entities [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:52](). |
| `AzToolsFramework::Prefab::PrefabLoaderInterface` | `LoadTemplateFromFile` | Loads a prefab template definition from disk [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp:71](). |
| `AzToolsFramework::Prefab::PrefabFocusInterface` | `FocusOnOwningPrefab` | Shifts editor context to edit a specific prefab [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp:123](). |
| `AzToolsFramework::Prefab::PrefabSystemComponentInterface` | `PropagateTemplateChanges` | Triggers updates across instances of a template [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:153](). |
| `AzFramework::SpawnableEntitiesInterface` | `SpawnAllEntities` | Spawns entities from a compiled `Spawnable` asset [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:55](). |

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:52-58](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp:71-115](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabFocusHandler.cpp:123-145](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:142-154]()

---

# Page: Viewport and Editor Interaction

# Viewport and Editor Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/scripts/free-macos-disk-space.sh
- .github/workflows/android-build.yml
- .github/workflows/ar.yml
- .github/workflows/ios-build.yml
- .github/workflows/linux-build.yml
- .github/workflows/mac-build.yml
- .github/workflows/windows-build.yml
- Code/Editor/EditorModularViewportCameraComposer.cpp
- Code/Editor/EditorModularViewportCameraComposer.h
- Code/Editor/EditorPreferencesPageViewportCamera.cpp
- Code/Editor/EditorPreferencesPageViewportCamera.h
- Code/Editor/EditorViewportCamera.cpp
- Code/Editor/EditorViewportCamera.h
- Code/Editor/EditorViewportSettings.cpp
- Code/Editor/EditorViewportSettings.h
- Code/Editor/EditorViewportWidget.cpp
- Code/Editor/EditorViewportWidget.h
- Code/Editor/GotoPositionDlg.cpp
- Code/Editor/GotoPositionDlg.h
- Code/Editor/Lib/Tests/Camera/test_EditorCamera.cpp
- Code/Editor/Lib/Tests/test_ModularViewportCameraController.cpp
- Code/Editor/QtViewPaneManager.cpp
- Code/Editor/QtViewPaneManager.h
- Code/Editor/Viewport.cpp
- Code/Editor/Viewport.h
- Code/Framework/AzFramework/AzFramework/Input/Channels/InputChannelDigitalWithSharedModifierKeyStates.h
- Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.cpp
- Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h
- Code/Framework/AzFramework/AzFramework/Windowing/NativeWindow.cpp
- Code/Framework/AzFramework/AzFramework/Windowing/NativeWindow.h
- Code/Framework/AzFramework/AzFramework/Windowing/WindowBus.h
- Code/Framework/AzFramework/Platform/Common/Xcb/AzFramework/XcbNativeWindow.cpp
- Code/Framework/AzFramework/Platform/Common/Xcb/AzFramework/XcbNativeWindow.h
- Code/Framework/AzFramework/Platform/Mac/AzFramework/Windowing/NativeWindow_Mac.mm
- Code/Framework/AzFramework/Platform/Windows/AzFramework/Windowing/NativeWindow_Windows.cpp
- Code/Framework/AzFramework/Platform/iOS/AzFramework/Windowing/NativeWindow_ios.mm
- Code/Framework/AzFramework/Tests/CameraInputTests.cpp
- Code/Framework/AzFramework/Tests/Mocks/MockWindowRequests.h
- Code/Framework/AzManipulatorTestFramework/Include/AzManipulatorTestFramework/ActionDispatcher.h
- Code/Framework/AzManipulatorTestFramework/Include/AzManipulatorTestFramework/ImmediateModeActionDispatcher.h
- Code/Framework/AzManipulatorTestFramework/Source/ImmediateModeActionDispatcher.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/API/ComponentModeCollectionInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/API/ViewportEditorModeTrackerInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/API/ViewportEditorModeTrackerNotificationBus.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/API/ViewportEditorModeTrackerNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManagerInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/EditorAction.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/EditorAction.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManagerInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Menu/MenuManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ToolBar/ToolBarManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeCollection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeCollection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/EditorBaseComponentMode.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/EditorBaseComponentMode.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/EditorComponentModeBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/BaseShapeViewportEdit.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/BaseShapeViewportEdit.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/BoxComponentMode.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/BoxComponentMode.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/BoxViewportEdit.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/BoxViewportEdit.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/CapsuleViewportEdit.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/CapsuleViewportEdit.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/ShapeTranslationOffsetViewportEdit.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/ShapeTranslationOffsetViewportEdit.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/SphereComponentMode.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/SphereViewportEdit.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentModes/SphereViewportEdit.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Manipulators/BoxManipulatorRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Manipulators/EditorVertexSelection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Manipulators/EditorVertexSelection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Manipulators/EditorVertexSelectionBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyEntityIdCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UnitTest/AzToolsFrameworkTestHelpers.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UnitTest/AzToolsFrameworkTestHelpers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UnitTest/Mocks/MockEditorVisibleEntityDataCacheInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportMessages.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorDefaultSelection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorDefaultSelection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorHelpers.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorHelpers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorInteractionSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorInteractionSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorInteractionSystemViewportSelectionRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorPickEntitySelection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorPickEntitySelection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelectionRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorVisibleEntityDataCache.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorVisibleEntityDataCache.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/ViewportEditorModeTracker.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/ViewportEditorModeTracker.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/Button.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/Button.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ButtonGroup.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ButtonGroup.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiCluster.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiCluster.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplay.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplay.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplayLayout.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplayLayout.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiSwitcher.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiSwitcher.h
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerTests.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/HotKeyManagerTests.cpp
- Code/Framework/AzToolsFramework/Tests/ComponentModeSwitcherTests.cpp
- Code/Framework/AzToolsFramework/Tests/EditorTransformComponentSelectionTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabDeleteTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabTestFixture.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabTestFixture.h
- Code/Framework/AzToolsFramework/Tests/UI/EntityOutlinerTests.cpp
- Code/Framework/AzToolsFramework/Tests/Viewport/ViewportEditorModeTests.cpp
- Code/Framework/AzToolsFramework/Tests/Viewport/ViewportUiManagerTests.cpp
- Code/Framework/AzToolsFramework/Tests/aztoolsframeworktests_files.cmake
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Viewport/ModularViewportCameraController.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Viewport/ModularViewportCameraControllerRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Viewport/RenderViewportWidget.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Viewport/ModularViewportCameraController.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Viewport/RenderViewportWidget.cpp
- Gems/LmbrCentral/Code/Source/LmbrCentralEditor.h
- Gems/LmbrCentral/Code/Source/Shape/EditorAxisAlignedBoxShapeComponent.cpp
- Gems/LmbrCentral/Code/Source/Shape/EditorAxisAlignedBoxShapeComponent.h
- Gems/LmbrCentral/Code/Source/Shape/EditorBoxShapeComponent.cpp
- Gems/LmbrCentral/Code/Source/Shape/EditorBoxShapeComponent.h
- Gems/LmbrCentral/Code/Source/Shape/EditorSplineComponentMode.cpp
- Gems/LmbrCentral/Code/Source/Shape/EditorSplineComponentMode.h
- Gems/LmbrCentral/Code/Source/Shape/EditorTubeShapeComponentMode.cpp
- Gems/LmbrCentral/Code/Source/Shape/EditorTubeShapeComponentMode.h
- Gems/LmbrCentral/Code/Tests/EditorTubeShapeComponentTests.cpp
- Gems/LmbrCentral/Code/include/LmbrCentral/Shape/EditorTubeShapeComponentBus.h
- Gems/WhiteBox/Code/Include/WhiteBox/WhiteBoxBus.h
- Gems/WhiteBox/Code/Source/EditorWhiteBoxComponentMode.cpp
- Gems/WhiteBox/Code/Source/EditorWhiteBoxComponentMode.h
- Gems/WhiteBox/Code/Source/EditorWhiteBoxComponentModeBus.h
- Gems/WhiteBox/Code/Source/EditorWhiteBoxComponentModeTypes.h
- Gems/WhiteBox/Code/Source/EditorWhiteBoxSystemComponent.cpp
- Gems/WhiteBox/Code/Source/EditorWhiteBoxSystemComponent.h
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxDefaultMode.cpp
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxDefaultMode.h
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxDefaultModeBus.h
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxEdgeRestoreMode.cpp
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxEdgeRestoreMode.h
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxTransformMode.cpp
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxTransformMode.h
- Gems/WhiteBox/Code/Source/SubComponentModes/EditorWhiteBoxTransformModeBus.h
- Gems/WhiteBox/Code/Source/WhiteBoxSystemComponent.cpp
- Gems/WhiteBox/Code/Source/WhiteBoxSystemComponent.h
- Gems/WhiteBox/Code/whitebox_editor_supported_files.cmake

</details>



## Purpose and Scope

This document details the architecture and implementation of the O3DE editor viewport system, camera controls, entity selection, transform manipulators, component modes, and the action/menu management framework. It covers how user input is processed, routed, and translated into scene manipulations, camera movements, and tool states via Qt integration, `AzFramework`, and `AzToolsFramework`.

Sources: `[Code/Editor/EditorViewportWidget.cpp:1-50]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:1-40]()`

---

## Viewport Architecture

The editor viewport system bridges the Qt user interface layer with the Atom rendering system and the `AzFramework` input pipeline.

### EditorViewportWidget and RenderViewportWidget
`EditorViewportWidget` serves as the primary viewport container in the editor `[Code/Editor/EditorViewportWidget.cpp:92-95]()`. It embeds or coordinates with Atom's `RenderViewportWidget`, which manages the `ViewportContext` and the render pipeline view groups `[Gems/Atom/Tools/AtomToolsFramework/Code/Source/Viewport/RenderViewportWidget.cpp:30-85]()`.

Input events received by Qt are intercepted and mapped to `AzFramework` input channels through `QtEventToAzInputMapper` `[Gems/Atom/Tools/AtomToolsFramework/Code/Source/Viewport/RenderViewportWidget.cpp:98-111]`.

### Viewport Interaction Priority
Input processing follows a strict priority cascade to ensure specialized tools (like gizmos and component modes) consume input before general scene selection or camera navigation.

| Priority | Subsystem | Core Class / Bus |
| :--- | :--- | :--- |
| 1 (Highest) | Manipulators | `AzToolsFramework::ManipulatorManager` `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.cpp:36]()` |
| 2 | Component Modes | `AzToolsFramework::ComponentModeFramework::ComponentModeSwitcher` `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.cpp:27]()` |
| 3 | Selection | `AzToolsFramework::EditorTransformComponentSelection` `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:145-147]()` |
| 4 (Lowest) | Camera Controls | `AzFramework::CameraSystem` `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h:153-176]()` |

Sources: `[Code/Editor/EditorViewportWidget.cpp:200-215]()`, `[Gems/Atom/Tools/AtomToolsFramework/Code/Source/Viewport/RenderViewportWidget.cpp:98-115]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.cpp:21-40]()`

---

## Camera Controls and Systems

O3DE implements a modular camera navigation model driven by `CameraInput` specializations (such as Orbit, Fly, and Pan).

### Camera State Representation
The physical state of a viewport camera is represented by the `AzFramework::Camera` struct using spherical coordinates `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h:36-47]()`:
*   `m_pivot`: The world-space focal point around which the camera rotates `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h:44]()`.
*   `m_offset`: Camera-space translation relative to `m_pivot` `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h:45]()`.
*   `m_yaw` / `m_pitch`: Angular orientation in radians `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h:46-47]()`.

Rotation order is processed using Z-Y-X Euler angles via `AzFramework::EulerAngles` `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.cpp:89-119]()`.

### Diagram: Camera Input Pipeline
This diagram maps conceptual camera actions to concrete code entities in `AzFramework`.

Title: Camera System Event Flow and Class Mapping

```mermaid
graph TD
    QtInputEvent["Qt Input Event"] --> Mapper["AzToolsFramework::QtEventToAzInputMapper"]
    Mapper --> ControllerList["AzFramework::ViewportControllerList"]
    ControllerList --> CameraSystem["AzFramework::CameraSystem"]
    CameraSystem --> CameraInput["AzFramework::CameraInput"]
    CameraInput --> CameraState["AzFramework::Camera"]
    CameraState --> TransformCalc["AzFramework::Camera::Transform"]
    TransformCalc --> AtomView["AZ::RPI::ViewGroup"]
```

Sources: `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.cpp:153-181]()`, `[Code/Framework/AzFramework/AzFramework/Viewport/CameraInput.h:36-88]()`, `[Gems/Atom/Tools/AtomToolsFramework/Code/Source/Viewport/RenderViewportWidget.cpp:98-115]()`

---

## Entity Selection and Transform Manipulators

Entity selection and spatial transformations are managed primarily through `AzToolsFramework::EditorTransformComponentSelection` `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:145-147]()`.

### Transform Manipulators
Gizmos for translation, rotation, and scaling are wrapped inside `EntityIdManipulators` structures `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:63-68]()`. Key operational configurations include:
*   **Reference Frames**: Manipulators execute in `ReferenceFrame::Local`, `ReferenceFrame::Parent`, or `ReferenceFrame::World` space `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:104-109]()`.
*   **Influence**: Determines whether transformations apply per entity (`Influence::Individual`) or to the aggregated selection (`Influence::Group`) `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:95-101]()`.
*   **Snapping**: Grid and angular snapping constraints are governed by `SnappingCluster` `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:128-141]()`.

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.cpp:97-151]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSelection/EditorTransformComponentSelection.h:54-141]()`

---

## Component Modes

Component Modes provide customized viewport tooling for specific components (e.g., shape colliders, whiteboxing volumes).

### ComponentModeSwitcher
The `ComponentModeSwitcher` class monitors entity selection changes and queries attached components for registered `ComponentModeDelegate` instances `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp:41-93]()`. 
* When multiple entities are selected, non-common components are filtered out of the switcher UI `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp:139-154]()`.
* Clicking a component mode button on the viewport overlay invokes `ActivateComponentMode` to switch the active viewport tool context `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp:80-84]()`.

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp:41-167]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.h:20-50]()`

---

## Action and Menu Management

The Action Manager framework handles commands, hotkeys, and context menus globally and within specialized editor widgets like the viewport.

### Action Contexts and Watchers
Actions are bound to `EditorActionContext` instances `[Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.cpp:85-88]()`. Widgets identify their context using widget properties (e.g., `ActionManager::ActionContextWidgetIdentifier`) `[Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.cpp:41]()`.

### Diagram: Action Management and Shortcut Dispatch
This diagram maps application-level event filtering and shortcut routing to the underlying code entities.

Title: Action Management Event Dispatch Flow

```mermaid
graph TD
    QtAppEvent["QEvent"] --> AppWatcher["AzToolsFramework::ApplicationWatcher"]
    AppWatcher --> CheckDock["AzQtComponents::StyledDockWidget"]
    CheckDock --> WidgetWatcher["AzToolsFramework::ActionContextWidgetWatcher"]
    WidgetWatcher --> MatchActions["AzToolsFramework::ActionContextWidgetWatcher::TriggerActiveActionsWithShortcut"]
    MatchActions --> QActionTrigger["QAction::trigger"]
    QActionTrigger --> EventAccept["QEvent::accept"]
```

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.cpp:21-135]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.h:10-25]()`

---

## Viewport UI Framework

The `ViewportUi` framework renders overlay elements (clusters, buttons, and text fields) directly on top of the 3D viewport surface.

### ViewportUiDisplay and Layouts
`ViewportUiDisplay` manages UI containers such as `ViewportUiCluster` (for tool button groups) and `ViewportUiSwitcher` (for radio-style mode switches) `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplay.cpp:89-100, 143-154]()`.
* Elements are positioned using `Alignment` parameters (e.g., `Alignment::TopLeft`, `Alignment::TopRight`) translated into Qt alignments (`Qt::Alignment`) `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplay.cpp:49-69]()`.
* The `ComponentModeSwitcher` interacts with this system via `ViewportUiRequestBus` to instantiate and manage mode switch buttons `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp:50-78]()`.

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplay.cpp:20-100]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ViewportUi/ViewportUiDisplay.h:20-50]()`, `[Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeSwitcher.cpp:50-93]()`

---

# Page: Editor Application Shell and Legacy Tools

# Editor Application Shell and Legacy Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/AnimationContext.cpp
- Code/Editor/AnimationContext.h
- Code/Editor/Controls/ReflectedPropertyControl/ReflectedPropertyCtrl.cpp
- Code/Editor/Controls/SplineCtrlEx.cpp
- Code/Editor/Controls/SplineCtrlEx.h
- Code/Editor/Core/EditorActionsHandler.cpp
- Code/Editor/Core/EditorActionsHandler.h
- Code/Editor/CryEdit.cpp
- Code/Editor/CryEdit.h
- Code/Editor/CryEditDoc.cpp
- Code/Editor/EditorPreferencesPageGeneral.cpp
- Code/Editor/EditorPreferencesPageGeneral.h
- Code/Editor/EditorPreferencesPageViewportGeneral.cpp
- Code/Editor/EditorPreferencesPageViewportGeneral.h
- Code/Editor/ErrorReport.h
- Code/Editor/GameEngine.cpp
- Code/Editor/IEditor.h
- Code/Editor/IEditorImpl.cpp
- Code/Editor/IEditorImpl.h
- Code/Editor/Lib/Tests/IEditorMock.h
- Code/Editor/MainWindow.cpp
- Code/Editor/MainWindow.h
- Code/Editor/QtUtilWin.h
- Code/Editor/Resource.h
- Code/Editor/Settings.cpp
- Code/Editor/Settings.h
- Code/Editor/TrackView/TrackViewAnimNode.cpp
- Code/Editor/TrackView/TrackViewAnimNode.h
- Code/Editor/TrackView/TrackViewCurveEditor.cpp
- Code/Editor/TrackView/TrackViewCurveEditor.h
- Code/Editor/TrackView/TrackViewDialog.cpp
- Code/Editor/TrackView/TrackViewDialog.h
- Code/Editor/TrackView/TrackViewDopeSheetBase.cpp
- Code/Editor/TrackView/TrackViewDopeSheetBase.h
- Code/Editor/TrackView/TrackViewNode.h
- Code/Editor/TrackView/TrackViewNodes.cpp
- Code/Editor/TrackView/TrackViewNodes.h
- Code/Editor/TrackView/TrackViewSequence.cpp
- Code/Editor/TrackView/TrackViewSequence.h
- Code/Editor/TrackView/TrackViewSequenceManager.h
- Code/Editor/TrackView/TrackViewSplineCtrl.cpp
- Code/Editor/TrackView/TrackViewSplineCtrl.h
- Code/Editor/TrackView/TrackViewTrack.h
- Code/Editor/TrackViewNewSequenceDialog.cpp
- Code/Editor/TrackViewNewSequenceDialog.h
- Code/Editor/Util/EditorUtils.cpp
- Code/Editor/Util/EditorUtils.h
- Code/Editor/ViewPane.cpp
- Code/Editor/ViewPane.h
- Code/Editor/ViewportTitleDlg.cpp
- Code/Editor/ViewportTitleDlg.h
- Code/Editor/ViewportTitleDlg.ui
- Code/Editor/editor_lib_files.cmake
- Code/Framework/AzCore/AzCore/Math/Color.h
- Code/Framework/AzCore/AzCore/Math/Color.inl
- Code/Framework/AzManipulatorTestFramework/Tests/BusCallTest.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/ColorPicker.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/ColorPicker/ColorHexEdit.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/ColorPicker/ColorRGBAEdit.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/ColorPicker/PaletteCard.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TableView.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TableView.h
- Code/Framework/AzQtComponents/AzQtComponents/Components/Widgets/TableView.qss
- Code/Framework/AzQtComponents/AzQtComponents/Gallery/TableViewPage.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Utilities/ColorUtilities.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Utilities/ColorUtilities.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerRegistrationNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Commands/SelectionCommand.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Commands/SelectionCommand.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeActionHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ComponentMode/ComponentModeActionHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorActionUpdaterIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorContextIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorMenuIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/ActionManagerIdentifiers/EditorToolBarIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Editor/EditorSettingsAPIBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntityBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntitySystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportSettings.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportSettings.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportTypes.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Viewport/ViewportTypes.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapper.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ViewportSnapping/ViewportSnapping.h
- Code/Framework/AzToolsFramework/Tests/AzToolsFrameworkTestHelpersTest.cpp
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityFixture.cpp
- Code/Legacy/CrySystem/XML/XMLBinaryNode.h
- Code/Legacy/CrySystem/XML/xml.h
- Gems/EMotionFX/Code/Source/Editor/QtMetaTypes.h
- Gems/GraphCanvas/Code/StaticLib/GraphCanvas/Styling/Style.cpp
- Gems/LyShine/Code/Editor/Animation/AnimationContext.cpp
- Gems/LyShine/Code/Editor/Animation/Controls/UiSplineCtrlEx.cpp
- Gems/LyShine/Code/Editor/Animation/Controls/UiSplineCtrlEx.h
- Gems/LyShine/Code/Editor/Animation/UiAnimViewAnimNode.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewCurveEditor.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewDialog.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewDialog.h
- Gems/LyShine/Code/Editor/Animation/UiAnimViewDopeSheetBase.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewNodes.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewNodes.h
- Gems/LyShine/Code/Editor/Animation/UiAnimViewSequence.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewSequence.h
- Gems/LyShine/Code/Editor/Animation/UiAnimViewSplineCtrl.cpp
- Gems/LyShine/Code/Editor/Animation/Util/UiEditorUtils.cpp

</details>



## Purpose and Scope
This page documents the architecture of the O3DE editor application shell, focusing on the CryEdit application lifecycle (`CCryEditApp`), the main window framework (`MainWindow`, `CEditorImpl`), document and level management (`CCryEditDoc`), the view pane manager (`QtViewPaneManager`, `CLayoutViewPane`), and legacy authoring systems like TrackView animation editing. It maps the integration between legacy CrySystem bootstrap mechanisms and modern Qt and AZ frameworks.

---

## 1. CryEdit Application Lifecycle and Bootstrap

The O3DE Editor initializes through the `CCryEditApp` class in `Code/Editor/CryEdit.cpp` [Code/Editor/CryEdit.cpp:1-](). It coordinates command-line parsing, singleton instance locks via `QSharedMemory`, initialization of the Qt event loop, and hand-off to the game system via `CCryEditApp::InitGameSystem()` [Code/Editor/CryEdit.cpp:137]().

```
"CCryEditApp::InitInstance" --> "CCryEditApp::FirstInstance"
"CCryEditApp::FirstInstance" --> "CCryEditApp::InitGameSystem"
"CCryEditApp::InitGameSystem" --> "CGameEngine"
"CGameEngine" --> "IEditorImpl::Initialize"
"IEditorImpl::Initialize" --> "MainWindow"
```

### Key Lifecycle Phases
- **Instance Protection**: `CCryEditApp::FirstInstance()` ensures single-instance execution or manages multi-instance flags via `QSharedMemory` and `QSystemSemaphore` [Code/Editor/CryEdit.cpp:133]().
- **Game & System Initialization**: `CCryEditApp::InitGameSystem()` sets up the core engine `ISystem` interface, rendering contexts, and connects error handlers such as `SSystemUserCallback` [Code/Editor/GameEngine.cpp:49]() to route engine errors to Qt message boxes.
- **Application Idle Processing**: `CCryEditApp::IdleProcessing()` manages background ticks, UI updates, and viewport polling when the window is active or background-processing CVars permit.

Sources:
- `Code/Editor/CryEdit.cpp`
- `Code/Editor/GameEngine.cpp`

---

## 2. MainWindow and Application Shell

`MainWindow` acts as the primary frame container hosting dockable panels, toolbars, menus, and viewports. It is tightly bound to `CEditorImpl` (`IEditor`), which exposes the global editor interface to gems and tools.

```
"MainWindow" --> "QtViewPaneManager"
"MainWindow" --> "EditorActionsHandler"
"QtViewPaneManager" --> "CLayoutViewPane"
"CLayoutViewPane" --> "CViewportTitleDlg"
```

### Action and Menu Management
The modern O3DE action framework delegates command routing, hotkey mapping, and UI generation to `AzToolsFramework::ActionManagerInterface`, `MenuManagerInterface`, and `ToolBarManagerInterface`. 
- `EditorActionsHandler::Initialize()` [Code/Editor/Core/EditorActionsHandler.cpp:115]() registers editor action hooks, context states, and viewport mode updaters.
- `CLayoutViewPane` subclasses `AzQtComponents::ToolBarArea` to embed toolbars and view options directly into individual view layout panes [Code/Editor/ViewPane.cpp:68]().

Sources:
- `Code/Editor/MainWindow.cpp`
- `Code/Editor/Core/EditorActionsHandler.cpp`
- `Code/Editor/ViewPane.cpp`

---

## 3. Document and Level Management

Level editing and document persistence are managed by `CCryEditDoc` [Code/Editor/CryEditDoc.cpp:137]() and `CEditorImpl`. Levels in O3DE are stored as folders containing root Prefabs, component entities, and associated asset dependencies.

```
"CCryEditDoc" --> "PrefabEditorEntityOwnershipInterface"
"CCryEditDoc" --> "PrefabSystemComponentInterface"
"CCryEditDoc" --> "CCryEditApp::OpenDocumentFile"
```

### Level Operations
- **Creation & Loading**: `CCryEditApp::CreateLevel()` and `CCryEditApp::OpenDocumentFile()` handle scaffolding new level structures, setting up template-instance ownership via `AzToolsFramework::PrefabEditorEntityOwnershipInterface`, and loading entity data [Code/Editor/CryEditDoc.cpp:159]().
- **Backup & Recovery**: `CCryEditDoc` implements auto-backup loops (`kAutoBackupFolder`) and save-backup rotations (`kSaveBackupFolder`) via `ScopedRootTemplateRestore` to safely serialize modified prefab hierarchies without corrupting workspace references [Code/Editor/CryEditDoc.cpp:78]().

Sources:
- `Code/Editor/CryEditDoc.cpp`
- `Code/Editor/CryEdit.h`

---

## 4. View Pane Manager and Viewports

The view pane system enables flexible window docking and layout configurations inside `MainWindow`.

- **`QtViewPaneManager`**: Registers, creates, and destroys tool windows and panels (such as the Asset Browser, Entity Outliner, and Viewports) using string identifiers.
- **`CLayoutViewPane`**: Manages individual viewport instances wrapped inside dockable frames [Code/Editor/ViewPane.cpp:68](). It provides title bars (`CViewportTitleDlg`), aspect ratio settings, resolution presets, and camera configurations.

Sources:
- `Code/Editor/ViewPane.cpp`
- `Code/Editor/ViewportTitleDlg.cpp`

---

## 5. Legacy Authoring Tools: TrackView Animation Editing

TrackView provides timeline-based sequencing and animation parameter editing for entities, materials, and UI elements.

### TrackView Architecture
- **`CTrackViewSequenceManager`**: Owns and manages all animation sequences (`ITrackViewSequence`), tracks (`ITrackViewTrack`), and keyframes (`ITrackViewKey`) [Code/Editor/IEditorImpl.cpp:122]().
- **`TrackViewDialog`**: The main Qt dialog hosting the track view timeline, dope sheet (`TrackViewDopeSheetBase`), and curve editor components [Code/Editor/TrackView/TrackViewDialog.cpp]().
- **Component Bindings**: Sequences manipulate component properties through reflection and AZ event buses, allowing timelines to drive transform components, material properties, and audio triggers at runtime.

Sources:
- `Code/Editor/TrackView/TrackViewDialog.cpp`
- `Code/Editor/TrackView/TrackViewSequenceManager.h`

---

# Page: Runtime Systems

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

# Page: Multiplayer System

# Multiplayer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/AzCore/Component/EntityIdSerializer.h
- Code/Framework/AzNetworking/AzNetworking/AutoGen/AutoPacketDispatcher_Header.jinja
- Code/Framework/AzNetworking/AzNetworking/AutoGen/AutoPacketDispatcher_Inline.jinja
- Code/Framework/AzNetworking/AzNetworking/AzNetworkingModule.cpp
- Code/Framework/AzNetworking/AzNetworking/ConnectionLayer/ConnectionEnums.h
- Code/Framework/AzNetworking/AzNetworking/ConnectionLayer/IConnectionListener.h
- Code/Framework/AzNetworking/AzNetworking/DataStructures/TimeoutQueue.cpp
- Code/Framework/AzNetworking/AzNetworking/DataStructures/TimeoutQueue.h
- Code/Framework/AzNetworking/AzNetworking/Framework/ICompressor.h
- Code/Framework/AzNetworking/AzNetworking/Framework/INetworkInterface.h
- Code/Framework/AzNetworking/AzNetworking/Framework/INetworking.h
- Code/Framework/AzNetworking/AzNetworking/Framework/NetworkingSystemComponent.cpp
- Code/Framework/AzNetworking/AzNetworking/Framework/NetworkingSystemComponent.h
- Code/Framework/AzNetworking/AzNetworking/PacketLayer/IPacketHeader.h
- Code/Framework/AzNetworking/AzNetworking/TcpTransport/TcpConnection.cpp
- Code/Framework/AzNetworking/AzNetworking/TcpTransport/TcpNetworkInterface.cpp
- Code/Framework/AzNetworking/AzNetworking/TcpTransport/TcpNetworkInterface.h
- Code/Framework/AzNetworking/AzNetworking/UdpTransport/UdpConnection.cpp
- Code/Framework/AzNetworking/AzNetworking/UdpTransport/UdpConnection.h
- Code/Framework/AzNetworking/AzNetworking/UdpTransport/UdpFragmentQueue.cpp
- Code/Framework/AzNetworking/AzNetworking/UdpTransport/UdpFragmentQueue.h
- Code/Framework/AzNetworking/AzNetworking/UdpTransport/UdpNetworkInterface.cpp
- Code/Framework/AzNetworking/AzNetworking/UdpTransport/UdpNetworkInterface.h
- Code/Framework/AzQtComponents/AzQtComponents/AzQtComponentsAPI.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/EditorEntitySortComponentSerializer.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/EditorEntitySortComponentSerializer.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/Instance.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/Instance.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceEntityIdMapper.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceEntityMapper.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceSerializer.cpp
- Code/Legacy/CryCommon/IMiniLog.h
- Code/Tools/RemoteConsole/Core/RemoteConsoleCore.cpp
- Code/Tools/RemoteConsole/Core/RemoteConsoleCore.h
- Gems/Multiplayer/Code/CMakeLists.txt
- Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponentTypes_Header.jinja
- Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponentTypes_Source.jinja
- Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponent_Common.jinja
- Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponent_Header.jinja
- Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponent_Source.jinja
- Gems/Multiplayer/Code/Include/Multiplayer/Components/ISimplePlayerSpawner.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/LocalPredictionPlayerInputComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/MultiplayerComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/MultiplayerComponentRegistry.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/MultiplayerController.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetBindComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkCharacterComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkHierarchyBus.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkHierarchyChildComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkHierarchyRootComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkHitVolumesComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkRigidBodyComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/NetworkTransformComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/Components/SimplePlayerSpawnerComponent.h
- Gems/Multiplayer/Code/Include/Multiplayer/ConnectionData/IConnectionData.h
- Gems/Multiplayer/Code/Include/Multiplayer/EntityDomains/IEntityDomain.h
- Gems/Multiplayer/Code/Include/Multiplayer/IMultiplayer.h
- Gems/Multiplayer/Code/Include/Multiplayer/IMultiplayerDebug.h
- Gems/Multiplayer/Code/Include/Multiplayer/IMultiplayerSpawner.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerConstants.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerDebug.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerDebug.inl
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerEditorServerBus.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerMetrics.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerPerformanceStats.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerStatSystemInterface.h
- Gems/Multiplayer/Code/Include/Multiplayer/MultiplayerStats.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkEntity/EntityReplication/EntityReplicationManager.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkEntity/EntityReplication/EntityReplicator.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkEntity/EntityReplication/EntityReplicator.inl
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkEntity/EntityReplication/ReplicationRecord.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkEntity/INetworkEntityManager.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkEntity/NetworkEntityUpdateMessage.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkInput/IMultiplayerComponentInput.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkInput/NetworkInput.h
- Gems/Multiplayer/Code/Include/Multiplayer/NetworkInput/NetworkInputChild.h
- Gems/Multiplayer/Code/Include/Multiplayer/ReplicationWindows/IReplicationWindow.h
- Gems/Multiplayer/Code/Source/AutoGen/LocalPredictionPlayerInputComponent.AutoComponent.xml
- Gems/Multiplayer/Code/Source/AutoGen/Multiplayer.AutoPackets.xml
- Gems/Multiplayer/Code/Source/AutoGen/MultiplayerEditor.AutoPackets.xml
- Gems/Multiplayer/Code/Source/AutoGen/NetworkHierarchyRootComponent.AutoComponent.xml
- Gems/Multiplayer/Code/Source/AutoGen/NetworkHitVolumesComponent.AutoComponent.xml
- Gems/Multiplayer/Code/Source/AutoGen/NetworkRigidBodyComponent.AutoComponent.xml
- Gems/Multiplayer/Code/Source/AutoGen/NetworkTransformComponent.AutoComponent.xml
- Gems/Multiplayer/Code/Source/Components/LocalPredictionPlayerInputComponent.cpp
- Gems/Multiplayer/Code/Source/Components/MultiplayerComponent.cpp
- Gems/Multiplayer/Code/Source/Components/MultiplayerComponentRegistry.cpp
- Gems/Multiplayer/Code/Source/Components/MultiplayerController.cpp
- Gems/Multiplayer/Code/Source/Components/NetBindComponent.cpp
- Gems/Multiplayer/Code/Source/Components/NetworkCharacterComponent.cpp
- Gems/Multiplayer/Code/Source/Components/NetworkHierarchyChildComponent.cpp
- Gems/Multiplayer/Code/Source/Components/NetworkHierarchyRootComponent.cpp
- Gems/Multiplayer/Code/Source/Components/NetworkHitVolumesComponent.cpp
- Gems/Multiplayer/Code/Source/Components/NetworkRigidBodyComponent.cpp
- Gems/Multiplayer/Code/Source/Components/NetworkTransformComponent.cpp
- Gems/Multiplayer/Code/Source/Components/SimplePlayerSpawnerComponent.cpp
- Gems/Multiplayer/Code/Source/ConnectionData/ClientToServerConnectionData.cpp
- Gems/Multiplayer/Code/Source/ConnectionData/ClientToServerConnectionData.h
- Gems/Multiplayer/Code/Source/ConnectionData/ClientToServerConnectionData.inl
- Gems/Multiplayer/Code/Source/ConnectionData/ServerToClientConnectionData.cpp
- Gems/Multiplayer/Code/Source/ConnectionData/ServerToClientConnectionData.h
- Gems/Multiplayer/Code/Source/ConnectionData/ServerToClientConnectionData.inl
- Gems/Multiplayer/Code/Source/Debug/MultiplayerConnectionViewportMessageSystemComponent.cpp
- Gems/Multiplayer/Code/Source/Debug/MultiplayerConnectionViewportMessageSystemComponent.h
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugAuditTrail.cpp
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugAuditTrail.h
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugByteReporter.cpp
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugByteReporter.h
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugModule.cpp
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugPerEntityReporter.cpp
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugPerEntityReporter.h
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugSystemComponent.cpp
- Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugSystemComponent.h
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorAutomation.cpp
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorAutomation.h
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorConnection.cpp
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorConnection.h
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorGem.cpp
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorSystemComponent.cpp
- Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorSystemComponent.h
- Gems/Multiplayer/Code/Source/EntityDomains/FullOwnershipEntityDomain.cpp
- Gems/Multiplayer/Code/Source/EntityDomains/FullOwnershipEntityDomain.h
- Gems/Multiplayer/Code/Source/EntityDomains/NullEntityDomain.cpp
- Gems/Multiplayer/Code/Source/EntityDomains/NullEntityDomain.h
- Gems/Multiplayer/Code/Source/MultiplayerGem.cpp
- Gems/Multiplayer/Code/Source/MultiplayerStatSystemComponent.cpp
- Gems/Multiplayer/Code/Source/MultiplayerStatSystemComponent.h
- Gems/Multiplayer/Code/Source/MultiplayerStats.cpp
- Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.cpp
- Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h
- Gems/Multiplayer/Code/Source/MultiplayerToolsSystemComponent.cpp
- Gems/Multiplayer/Code/Source/MultiplayerToolsSystemComponent.h
- Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/EntityReplicationManager.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/EntityReplicator.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/PropertyPublisher.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/PropertyPublisher.h
- Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/PropertySubscriber.h
- Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/ReplicationRecord.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityAuthorityTracker.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityAuthorityTracker.h
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityManager.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityManager.h
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityRpcMessage.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityUpdateMessage.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkSpawnableLibrary.cpp
- Gems/Multiplayer/Code/Source/NetworkEntity/NetworkSpawnableLibrary.h
- Gems/Multiplayer/Code/Source/NetworkInput/NetworkInput.cpp
- Gems/Multiplayer/Code/Source/NetworkInput/NetworkInputArray.cpp
- Gems/Multiplayer/Code/Source/NetworkInput/NetworkInputChild.cpp
- Gems/Multiplayer/Code/Source/NetworkInput/NetworkInputMigrationVector.cpp
- Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp
- Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.h
- Gems/Multiplayer/Code/Source/ReplicationWindows/NullReplicationWindow.cpp
- Gems/Multiplayer/Code/Source/ReplicationWindows/NullReplicationWindow.h
- Gems/Multiplayer/Code/Source/ReplicationWindows/ServerToClientReplicationWindow.cpp
- Gems/Multiplayer/Code/Source/ReplicationWindows/ServerToClientReplicationWindow.h
- Gems/Multiplayer/Code/Tests/ClientHierarchyTests.cpp
- Gems/Multiplayer/Code/Tests/CommonBenchmarkSetup.h
- Gems/Multiplayer/Code/Tests/CommonHierarchySetup.h
- Gems/Multiplayer/Code/Tests/IMultiplayerSpawnerMock.h
- Gems/Multiplayer/Code/Tests/MainTools.cpp
- Gems/Multiplayer/Code/Tests/MockInterfaces.h
- Gems/Multiplayer/Code/Tests/MultiplayerSystemTests.cpp
- Gems/Multiplayer/Code/Tests/NetworkTransformTests.cpp
- Gems/Multiplayer/Code/Tests/PrefabProcessingTests.cpp
- Gems/Multiplayer/Code/Tests/ServerHierarchyTests.cpp
- Gems/Multiplayer/Code/Tests/SimplePlayerSpawnerTests.cpp
- Gems/Multiplayer/Code/Tests/TestMultiplayerComponent.cpp
- Gems/Multiplayer/Code/Tests/TestMultiplayerComponent.h
- Gems/Multiplayer/Code/multiplayer_debug_files.cmake
- Gems/Multiplayer/Code/multiplayer_editor_shared_files.cmake
- Gems/Multiplayer/Code/multiplayer_files.cmake
- Gems/Multiplayer/Code/multiplayer_tools_files.cmake
- Gems/Multiplayer/Code/multiplayerstats_api_files.cmake
- Gems/Multiplayer/Registry/prefab.tools.setreg
- Gems/MultiplayerCompression/Code/Source/MultiplayerCompressionSystemComponent.cpp
- Gems/MultiplayerCompression/Code/Source/MultiplayerCompressionSystemComponent.h
- Tools/RemoteConsole/ly_remote_console/ly_remote_console/remote_console_commands.py
- Tools/RemoteConsole/ly_remote_console/tests/unit/test_remote_console_commands.py
- cmake/AzAutoGen.py
- cmake/LyAutoGen.cmake

</details>



## Purpose and Scope

The Multiplayer System provides network synchronization capabilities for O3DE, enabling multiplayer gameplay across client-server architectures. This system handles connection management, entity replication, editor-server integration for testing, protocol version validation, and automated code generation for network packets and components. It operates as a bridge between the game logic and the `AzNetworking` transport layer.

Sources: [Gems/Multiplayer/Code/Include/Multiplayer/IMultiplayer.h:1-243](), [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:1-131]()

---

## Architecture Overview

The Multiplayer System is implemented primarily through the `MultiplayerSystemComponent`, which implements the `IMultiplayer` interface and manages the lifecycle of multiplayer sessions, interacting directly with `AzNetworking` interfaces and replication managers.

### Core System Architecture

```mermaid
graph TB
    subgraph "Multiplayer::MultiplayerSystemComponent"
        MultiplayerSystemComponent["MultiplayerSystemComponent.cpp"]
        NetworkEntityManager["NetworkEntityManager.cpp"]
        NetworkTime["NetworkTime.h"]
        ComponentRegistry["MultiplayerComponentRegistry.cpp"]
    end
    
    subgraph "AzNetworking::Framework"
        NetworkInterface["INetworkInterface"]
        EditorInterface["INetworkInterface"]
        AzNetworking["AzNetworking Framework"]
    end
    
    subgraph "Connection_Management"
        ServerToClient["ServerToClientConnectionData.h"]
        ClientToServer["ClientToServerConnectionData.h"]
        EntityReplicationMgr["EntityReplicationManager.cpp"]
    end
    
    subgraph "Editor_Integration"
        EditorSystemComponent["MultiplayerEditorSystemComponent.cpp"]
        EditorConnection["MultiplayerEditorConnection.cpp"]
    end
    
    MultiplayerSystemComponent --> NetworkEntityManager
    MultiplayerSystemComponent --> NetworkTime
    MultiplayerSystemComponent --> ComponentRegistry
    MultiplayerSystemComponent --> NetworkInterface
    
    NetworkInterface --> AzNetworking
    EditorInterface --> AzNetworking
    
    ServerToClient --> EntityReplicationMgr
    ClientToServer --> EntityReplicationMgr
    
    NetworkInterface --> ServerToClient
    NetworkInterface --> ClientToServer
    
    EditorSystemComponent --> EditorInterface
    EditorConnection --> EditorInterface
    
    MultiplayerSystemComponent -.->|"Launches"| EditorSystemComponent
```

**Core Components Table:**

| Component | File | Responsibility |
|-----------|------|---------------|
| `MultiplayerSystemComponent` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.cpp:50-135]() | Main system orchestration, agent type management, connection lifecycle |
| `NetworkEntityManager` | [Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityManager.cpp:33-113]() | Tracks all networked entities, manages entity domains and authority |
| `NetworkTime` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:15-15]() | Synchronizes time between clients and server |
| `MultiplayerComponentRegistry` | [Gems/Multiplayer/Code/Source/Components/MultiplayerComponentRegistry.cpp:13-109]() | Registers multiplayer components, computes version hashes |

Sources: [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:49-131](), [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.cpp:50-135](), [Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityManager.cpp:33-113]()

---

## Agent Types

The Multiplayer System supports four distinct agent types, controlled via the `MultiplayerAgentType` enum:

| Agent Type | Description | Use Case |
|------------|-------------|----------|
| `Uninitialized` | System not initialized for networking | Default state before hosting/connecting |
| `Client` | Pure client connected to a remote server | Players joining a dedicated server |
| `ClientServer` | Client that also acts as the authoritative server | Player hosting for peers (listen server) |
| `DedicatedServer` | Headless server without a local player | Production multiplayer servers |

The agent type is set via `InitializeMultiplayer()` and determines whether the system listens for incoming connections or attempts to connect as a client.

Sources: [Gems/Multiplayer/Code/Include/Multiplayer/IMultiplayer.h:44-51](), [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.cpp:100-131]()

---

## Network Interfaces and Connections

The system uses two distinct network interfaces managed through the `AzNetworking` framework.

### Interface Configuration

| Interface | Constant | Default Port | Protocol | Purpose |
|-----------|----------|--------------|----------|---------|
| Gameplay Network | `MpNetworkInterfaceName` | `sv_port` (33450) | UDP/TCP | Game state synchronization |
| Editor Network | `MpEditorInterfaceName` | `editorsv_port` (33453) | TCP | Editor-to-server level data sync |

### Connection Data Types

Each connection maintains state through connection data objects associated with `AzNetworking::IConnection`.

```mermaid
graph TB
    subgraph "AzNetworking::IConnection"
        IConnection["IConnection"]
    end
    
    subgraph "Multiplayer::ConnectionData"
        IConnectionData["IConnectionData"]
        ServerToClient["ServerToClientConnectionData.h"]
        ClientToServer["ClientToServerConnectionData.h"]
    end
    
    subgraph "Multiplayer::Replication"
        ServerReplicationMgr["EntityReplicationManager.cpp"]
    end
    
    IConnection -->|"GetUserData()"| IConnectionData
    IConnectionData <|-- ServerToClient
    IConnectionData <|-- ClientToServer
    
    ServerToClient --> ServerReplicationMgr
    ClientToServer --> ServerReplicationMgr
```

Sources: [Gems/Multiplayer/Code/Source/ConnectionData/ServerToClientConnectionData.h:1-60](), [Gems/Multiplayer/Code/Source/ConnectionData/ClientToServerConnectionData.h:1-45](), [Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorConnection.cpp:33-67]()

---

## Packet and Autogen Pipeline

The Multiplayer Gem features an automated code generation (autogen) pipeline driven by CMake custom rules and Jinja templates. XML definitions (`*.AutoPackets.xml` and `*.AutoComponent.xml`) are transformed into generated C++ header, inline, and source files during the build phase.

### Autogen Pipeline Architecture

```mermaid
graph LR
    subgraph "Definitions"
        PacketXML["*.AutoPackets.xml"]
        ComponentXML["*.AutoComponent.xml"]
    end
    
    subgraph "CMake_Rules"
        CMakeLists["Gems/Multiplayer/Code/CMakeLists.txt"]
        LyAutoGen["LyAutoGen.cmake / AzAutoGen.py"]
    end
    
    subgraph "Jinja_Templates"
        PacketTpl["AutoPackets_Header.jinja / AutoPackets_Source.jinja"]
        ComponentTpl["AutoComponent_Header.jinja / AutoComponent_Source.jinja"]
    end
    
    subgraph "Generated_Code"
        GenPackets["AutoPacketDispatcher.h / .cpp"]
        GenComponents["AutoComponentTypes.h / .cpp"]
    end
    
    PacketXML --> LyAutoGen
    ComponentXML --> LyAutoGen
    CMakeLists --> LyAutoGen
    PacketTpl --> LyAutoGen
    ComponentTpl --> LyAutoGen
    
    LyAutoGen --> GenPackets
    LyAutoGen --> GenComponents
```

**Key Autogen Rules and Targets:**
- Declared in `Gems/Multiplayer/Code/CMakeLists.txt` [Gems/Multiplayer/Code/CMakeLists.txt:42-48]() utilizing Jinja templates for packet dispatchers and component serialization properties [Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponent_Source.jinja:1-105]().

Sources: [Gems/Multiplayer/Code/CMakeLists.txt:25-92](), [Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponent_Source.jinja:1-115]()

---

## Network Prefab Processing

Prefab conversion in multiplayer environments is managed by `NetworkPrefabProcessor`. It processes prefabs during the asset build phase, identifying entities with `NetBindComponent` and generating network spawnable aliases and mappings.

### Prefab Processing Flow

```mermaid
graph TD
    subgraph "AzToolsFramework::Prefab"
        PrefabProcessorContext["PrefabProcessorContext.h"]
        PrefabDocument["PrefabDocument"]
    end
    
    subgraph "Multiplayer::Pipeline"
        NetworkPrefabProcessor["NetworkPrefabProcessor.cpp"]
        PostProcessSpawnable["PostProcessSpawnable()"]
    end
    
    subgraph "Multiplayer::Components"
        NetBindComponent["NetBindComponent.cpp"]
        NetworkEntityManager["NetworkEntityManager.cpp"]
    end
    
    PrefabProcessorContext -->|"ListPrefabs()"| NetworkPrefabProcessor
    NetworkPrefabProcessor -->|"ProcessPrefab()"| PrefabDocument
    NetworkPrefabProcessor -->|"AddPrefabSpawnablePostProcessEventHandler"| PostProcessSpawnable
    PostProcessSpawnable -->|"FindComponent<NetBindComponent>()"| NetBindComponent
    NetBindComponent -->|"SetPrefabEntityId()"| NetworkEntityManager
```

**Key Classes:**
- `NetworkPrefabProcessor`: Defined in `Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp` [Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp:47-50](), implementing `Process()` [Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp:52-78]() and `PostProcessSpawnable()` [Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp:25-45]().

Sources: [Gems/Multiplayer/Code/Source/Pipeline/NetworkPrefabProcessor.cpp:1-171]()

---

## Editor Integration

The Multiplayer System allows developers to test multiplayer gameplay directly from the O3DE Editor by launching a local server and synchronizing level data via TCP.

### Editor Workflow and Level Data Sync

```mermaid
sequenceDiagram
    participant Editor as "MultiplayerEditorSystemComponent.cpp"
    participant Conn as "MultiplayerEditorConnection.cpp"
    participant Server as "ServerLauncherProcess"
    
    Editor->>Server: "Launch Process editorsv_isDedicated=true"
    Conn->>Conn: "Listen on editorsv_port TCP"
    Editor->>Conn: "Send EditorServerLevelData Chunks"
    Note over Conn: "Reassemble ByteStream"
    Conn->>Conn: "CreateInMemorySpawnableAsset"
    Conn->>Conn: "LoadLevel Root.spawnable"
    Editor->>Conn: "Connect to sv_port UDP"
```

**Key CVars for Editor Mode:**
- `editorsv_enabled`: Whether editor launching a local server is supported [Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorSystemComponent.cpp:55-56]().
- `editorsv_launch`: Whether the editor should launch a server process [Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorSystemComponent.cpp:59-60]().
- `editorsv_isDedicated`: Set on the server process to expect data from an Editor [Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorConnection.cpp:30-30]().

Sources: [Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorSystemComponent.cpp:55-83](), [Gems/Multiplayer/Code/Source/Editor/MultiplayerEditorConnection.cpp:33-142]()

---

## Entity Replication

Entity replication synchronizes entities between the authoritative server and remote clients using `NetBindComponent`.

### Replication Architecture

| Component | File | Role |
|-----------|------|------|
| `NetBindComponent` | [Gems/Multiplayer/Code/Source/Components/NetBindComponent.cpp:29-53]() | Marks an entity for network replication and stores prefab identity |
| `NetworkEntityManager` | [Gems/Multiplayer/Code/Source/NetworkEntity/NetworkEntityManager.cpp:114-123]() | Manages the mapping between `AZ::EntityId` and `NetEntityId` |
| `EntityReplicationManager` | [Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/EntityReplicationManager.cpp:39-76]() | Manages state updates, replication windows, and replicator lifecycle |

### Data Flow for Property Replication
Properties are synchronized using auto-generated code that handles dirty flags and validation based on `NetEntityRole`.

```mermaid
graph LR
    Authority["AuthorityServer"]
    Property["m_property"]
    DirtyBit["DirtyBitSet"]
    Packet["EntityUpdatesPacket"]
    Client["ClientEntity"]

    Authority -->|"SetProperty"| Property
    Property -->|"MarkDirty"| DirtyBit
    DirtyBit -->|"GenerateUpdate"| Packet
    Packet -->|"ApplyUpdate"| Client
```

Sources: [Gems/Multiplayer/Code/Include/Multiplayer/AutoGen/AutoComponent_Source.jinja:7-115](), [Gems/Multiplayer/Code/Source/Components/NetBindComponent.cpp:29-53](), [Gems/Multiplayer/Code/Source/NetworkEntity/EntityReplication/EntityReplicationManager.cpp:39-76]()

---

## Packet Handling

The system uses an auto-generated dispatcher to route incoming network packets to the appropriate handlers in `MultiplayerSystemComponent`.

### Core Gameplay Packets

| Packet Type | Source | Purpose |
|-------------|--------|---------|
| `Connect` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:95-95]() | Initial handshake request from client |
| `Accept` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:96-96]() | Server acceptance of client connection |
| `EntityUpdates` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:100-100]() | Synchronization of entity state (properties) |
| `EntityRpcs` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:101-101]() | Remote procedure calls for networked entities |
| `VersionMismatch` | [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:104-104]() | Notification when client/server versions differ |

Sources: [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.h:95-105](), [Gems/Multiplayer/Code/Source/MultiplayerSystemComponent.cpp:50-135]()

---

## Prediction and Input

For player-controlled entities, the system supports local prediction and server reconciliation to hide latency.

| Component | File | Responsibility |
|-----------|------|---------------|
| `LocalPredictionPlayerInputComponent` | [Gems/Multiplayer/Code/Source/Components/LocalPredictionPlayerInputComponent.cpp:101-110]() | Manages client-side input prediction |
| `LocalPredictionPlayerInputComponentController` | [Gems/Multiplayer/Code/Source/Components/LocalPredictionPlayerInputComponent.cpp:133-136]() | Implements prediction, rewind, and replay logic |

**Prediction CVars:**
- `cl_InputRateMs`: Rate at which to sample client inputs [Gems/Multiplayer/Code/Source/Components/LocalPredictionPlayerInputComponent.cpp:21-21]().
- `cl_MaxRewindHistoryMs`: History buffer size for server corrections [Gems/Multiplayer/Code/Source/Components/LocalPredictionPlayerInputComponent.cpp:22-22]().

Sources: [Gems/Multiplayer/Code/Source/Components/LocalPredictionPlayerInputComponent.cpp:21-136]()

---

## Debugging and Metrics

The system includes integrated ImGui overlays and viewport messages for real-time network debugging.

| System | File | Purpose |
|--------|------|---------|
| `MultiplayerDebugSystemComponent` | [Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugSystemComponent.cpp:37-44]() | Manages ImGui menus for network/multiplayer stats |
| `MultiplayerConnectionViewportMessageSystemComponent` | [Gems/Multiplayer/Code/Source/Debug/MultiplayerConnectionViewportMessageSystemComponent.cpp:35-42]() | Displays connection status and level loading progress in-game |

Sources: [Gems/Multiplayer/Code/Source/Debug/MultiplayerDebugSystemComponent.cpp:37-80](), [Gems/Multiplayer/Code/Source/Debug/MultiplayerConnectionViewportMessageSystemComponent.cpp:35-70]()

---

# Page: Atom Rendering System

# Atom Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Gems/Atom/Bootstrap/Code/Include/Atom/Bootstrap/BootstrapRequestBus.h
- Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp
- Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.h
- Gems/Atom/Feature/Common/Assets/Passes/Forward.pass
- Gems/Atom/Feature/Common/Assets/Passes/LightAdaptationParent.pass
- Gems/Atom/Feature/Common/Assets/Passes/MultiViewForward.pass
- Gems/Atom/Feature/Common/Assets/Passes/OpaqueParent.pass
- Gems/Atom/Feature/Common/Assets/Passes/PassTemplates.azasset
- Gems/Atom/Feature/Common/Assets/Passes/PostProcessParent.pass
- Gems/Atom/Feature/Common/Assets/Passes/SsaoCompute.pass
- Gems/Atom/Feature/Common/Assets/Passes/SsaoParent.pass
- Gems/Atom/Feature/Common/Assets/atom_feature_common_asset_files.cmake
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/PostProcess/PostProcessSettings.inl
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/PostProcess/PostProcessSettingsInterface.h
- Gems/Atom/Feature/Common/Code/Source/CommonSystemComponent.cpp
- Gems/Atom/Feature/Common/Code/Source/PostProcess/PostProcessSettings.h
- Gems/Atom/Feature/Common/Code/Source/PostProcessing/SsaoPasses.cpp
- Gems/Atom/Feature/Common/Code/Source/PostProcessing/SsaoPasses.h
- Gems/Atom/Feature/Common/Code/Source/ReflectionScreenSpace/ReflectionScreenSpaceBlurPass.cpp
- Gems/Atom/Feature/Common/Code/atom_feature_common_files.cmake
- Gems/Atom/Feature/Common/Code/atom_feature_common_public_files.cmake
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
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/EditorCommonFeaturesSystemComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/EditorCommonFeaturesSystemComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Module.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/atomlyintegration_commonfeatures_editor_files.cmake
- Gems/AtomLyIntegration/CommonFeatures/Code/atomlyintegration_commonfeatures_files.cmake
- Gems/AtomLyIntegration/CommonFeatures/Code/atomlyintegration_commonfeatures_public_files.cmake
- Gems/SkyAtmosphere/Assets/Passes/SkyAtmospherePassRequest.azasset
- Gems/SkyAtmosphere/Assets/Passes/SkyAtmospherePassTemplates.azasset
- Gems/SkyAtmosphere/Code/Source/Clients/SkyAtmosphereSystemComponent.cpp
- Gems/SkyAtmosphere/Code/Source/Clients/SkyAtmosphereSystemComponent.h
- Gems/SkyAtmosphere/Code/Source/Render/SkyAtmosphereFeatureProcessor.cpp
- Gems/SkyAtmosphere/Code/Source/Render/SkyAtmosphereFeatureProcessor.h

</details>



## Purpose and Scope

This document provides a high-level technical overview of the Atom Rendering System in O3DE. Atom is a modular, data-driven rendering engine designed to scale across different hardware backends. This page serves as a parent guide to the core subsystems: the Render Pipeline Interface (RPI), the Render Hardware Interface (RHI), the Material system, and the Feature Processor framework.

For detailed documentation on specific subsystems, see the following child pages:
- [RPI Pass System and Scene](#3.2.1) — Documentation of the Render Pipeline Interface (RPI) pass hierarchy, scene management, culling, view management, and the render pipeline configuration system.
- [Mesh Rendering and Feature Processors](#3.2.2) — Documentation of the `MeshFeatureProcessor`, draw packet generation, hardware instancing, LOD management, lighting feature processors, ray tracing, and decals.
- [Materials and Shaders](#3.2.3) — Documentation of the material system including `MaterialAsset`, `MaterialTypeSourceData`, shader asset building, shader variants, PBR material types, and the Material Editor tool.
- [RHI Backends and GPU Resources](#3.2.4) — Documentation of the Render Hardware Interface (RHI) abstraction layer, Vulkan/DX12/Metal backend implementations, device management, swap chains, and command list execution.

---

## High-Level Architecture

The Atom architecture is divided into three primary layers: the **Feature/Integration Layer**, the **Render Pipeline Interface (RPI)**, and the **Render Hardware Interface (RHI)**. 

### Layered Architecture Diagram
The following diagram illustrates how high-level game entities interact with the rendering backend through these layers, mapping architectural concepts to their specific code entities.

```mermaid
flowchart TD
    subgraph "FeatureLayer"
        FP["MeshFeatureProcessor"]
        Components["RenderingComponents"]
    end

    subgraph "RPILayer"
        RPISys["AZ::RPI::RPISystem"]
        Scene["AZ::RPI::Scene"]
        Pipeline["AZ::RPI::RenderPipeline"]
        Passes["AZ::RPI::Pass"]
    end

    subgraph "RHILayer"
        RHISys["AZ::RHI::RHISystemInterface"]
        Device["AZ::RHI::Device"]
        Backends["VulkanDX12MetalBackends"]
    end

    Components --> FP
    FP --> Scene
    Scene --> Pipeline
    Pipeline --> Passes
    Passes --> RHISys
    RHISys --> Device
    Device --> Backends
```
Sources:
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:84-114]()
- [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPISystem.h:23-26]()
- [Gems/Atom/Feature/Common/Code/Source/CommonSystemComponent.cpp:122-160]()

---

## Core Subsystems

### Render Pipeline Interface (RPI)
The RPI is the high-level, platform-independent API for Atom. It manages "Scenes," which contain "Views" and "Feature Processors." The RPI is responsible for the high-level organization of the frame through a hierarchical Pass system.

- **Scene Management:** Handled by `AZ::RPI::Scene`, which aggregates all visible objects and lighting data [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:156-173]().
- **Pass System:** A graph-based execution model where each `AZ::RPI::Pass` represents a rendering task (e.g., Shadow Pass, Forward Pass). Templates for these are defined in `.pass` assets [Gems/Atom/Feature/Common/Assets/Passes/PassTemplates.azasset:1-50]().
- **Viewport Management:** Managed via `AZ::RPI::ViewportContextManager` to handle multiple windows, views, or VR headsets [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:118]().

For details, see [RPI Pass System and Scene](#3.2.1).

Sources:
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:118]()
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:156-173]()
- [Gems/Atom/Feature/Common/Assets/Passes/PassTemplates.azasset:1-50]()

### Feature Processors
Feature Processors are the bridge between game logic (Components) and the RPI. They transform high-level data into draw packets or compute dispatches.

- **Mesh Rendering:** The `MeshFeatureProcessor` handles static and skinned meshes, managing draw packet generation [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:145-146]().
- **Lighting:** Specialized processors like `DirectionalLightFeatureProcessor` and `PointLightFeatureProcessor` manage lighting contributions [Gems/Atom/Feature/Common/Code/Source/CommonSystemComponent.cpp:133-140]().
- **Post-Processing:** Managed through a chain of passes defined in templates like `PostProcessParent.pass`, including TAA, Bloom, and Depth of Field [Gems/Atom/Feature/Common/Assets/Passes/PostProcessParent.pass:89-181]().

For details, see [Mesh Rendering and Feature Processors](#3.2.2).

Sources:
- [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:145-146]()
- [Gems/Atom/Feature/Common/Code/Source/CommonSystemComponent.cpp:133-140]()
- [Gems/Atom/Feature/Common/Assets/Passes/PostProcessParent.pass:89-181]()

### Materials and Shaders
Atom uses a physically-based rendering (PBR) material system. Materials are defined by `.materialtype` files and instantiated as `.material` assets.

- **Shader Resource Groups (SRG):** These are the primary mechanism for binding data to shaders, categorized by frequency such as `SceneMaterialSrg`.
- **Material Functors:** Lua or C++ scripts, such as `LuaMaterialFunctor`, that dynamically modify shader constants or pipeline state based on material property changes.

For details, see [Materials and Shaders](#3.2.3).

Sources:
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:58-82]()

### Render Hardware Interface (RHI)
The RHI is the low-level abstraction layer that hides the complexity of modern graphics APIs like Vulkan and DirectX 12.

- **Resource Management:** Manages GPU memory pools for buffers and images via `AZ::RHI::RHISystemInterface` [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:87-88]().
- **Platform Abstraction:** Provides a unified interface for device features and limits through `AZ::RHI::Device` [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:139]().

For details, see [RHI Backends and GPU Resources](#3.2.4).

Sources:
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:87-88]()
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:139]()

---

## System Initialization and Bootstrap

The rendering system is initialized during the engine startup via the `BootstrapSystemComponent`. This component configures the initial window, resolution, and default render pipeline asset.

### Atom Initialization Sequence
```mermaid
sequenceDiagram
    participant App as "AZ::ComponentApplication"
    participant Boot as "AZ::Render::Bootstrap::BootstrapSystemComponent"
    participant RPISys as "AZ::RPI::RPISystem"
    participant RHISys as "AZ::RHI::RHISystemInterface"

    App->>Boot: "Activate()"
    Boot->>RHISys: "m_rhiSystem.InitDevices()"
    RHISys-->>Boot: "Devices Ready"
    Boot->>RPISys: "Initialize(RPISystemDescriptor)"
    Note over RPISys: "m_shaderSystem.Init()"
    Note over RPISys: "m_passSystem.Init()"
    Boot->>RPISys: "RegisterScene(DefaultScene)"
```
Sources:
- [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp:150-160]()
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:84-114]()

### Global Configuration
Common rendering settings are managed via CVars such as:
- `r_renderPipelinePath`: Path to the default `.azasset` for the render pipeline [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp:131]().
- `r_antiAliasing`: Sets the AA mode (MSAA, TAA, SMAA) [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp:141]().
- `r_displayInfo`: Toggles on-screen debug information using the `AtomViewportDisplayInfoSystemComponent` [Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Source/AtomViewportDisplayInfoSystemComponent.cpp:34-45]().

Sources:
- [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp:131]()
- [Gems/Atom/Bootstrap/Code/Source/BootstrapSystemComponent.cpp:141]()
- [Gems/AtomLyIntegration/AtomViewportDisplayInfo/Code/Source/AtomViewportDisplayInfoSystemComponent.cpp:34-45]()

---

## Summary of Key Classes

| Class | Location | Responsibility |
| :--- | :--- | :--- |
| `RPISystem` | `AZ::RPI` | High-level system entry point; manages sub-systems like `ShaderSystem` and `PassSystem` [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:58-82](). |
| `Scene` | `AZ::RPI` | Container for a world's worth of renderable objects and lighting [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:156-173](). |
| `RenderPipeline` | `AZ::RPI` | Owns the pass tree and manages the execution flow for a specific view [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:26](). |
| `MeshFeatureProcessor` | `AZ::Render` | Manages mesh instances and generates draw packets for the RPI [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:145-146](). |
| `MaterialSystem` | `AZ::RPI` | Manages material assets and the SceneMaterial Shader Resource Group [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:64](). |

Sources:
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:58-114]()
- [Gems/Atom/RPI/Code/Source/RPI.Public/RPISystem.cpp:156-173]()
- [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:145-146]()

---

# Page: RPI Pass System and Scene

# RPI Pass System and Scene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/TrackView/AtomOutputFrameCapture.cpp
- Code/Editor/TrackView/AtomOutputFrameCapture.h
- Code/Framework/AzFramework/AzFramework/Visibility/OcclusionBus.cpp
- Code/Framework/AzFramework/AzFramework/Visibility/OcclusionBus.h
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/DefaultObjectSrg.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Skin/SkinObjectSrg.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeBlendWeight.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeRenderInner.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeRenderObjectSrg.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeRenderOuter.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Silhouette/SilhouetteGather.shader
- Gems/Atom/Feature/Common/Code/CMakeLists.txt
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/ReflectionProbe/ReflectionProbeFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/RenderCommon.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Utils/FrameCaptureBus.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Utils/GpuBufferHandler.h
- Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp
- Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.h
- Gems/Atom/Feature/Common/Code/Source/OcclusionCullingPlane/OcclusionCullingPlane.cpp
- Gems/Atom/Feature/Common/Code/Source/PostProcessing/BlendColorGradingLutsPass.cpp
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbe.cpp
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbe.h
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbeFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbeFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Utils/GpuBufferHandler.cpp
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/UnifiedAttachmentDescriptor.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ScopeProducerFunction.h
- Gems/Atom/RHI/Code/Source/RHI.Reflect/Base.cpp
- Gems/Atom/RHI/Code/Source/RHI.Reflect/UnifiedAttachmentDescriptor.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/BufferPool.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/BufferPoolResolver.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Buffer/Buffer.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Buffer/BufferSystemInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Buffer/RingBuffer.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Culling.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/AttachmentReadback.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/CopyPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/FullscreenTrianglePass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/ParentPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassAttachment.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystem.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystemInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/RenderPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RenderPipeline.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Scene.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/SceneBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderReloadNotificationBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderVariant.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/View.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/ComputePassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/CopyPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/DownsampleMipChainPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/EnvironmentCubeMapPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/FullscreenTrianglePassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/PassAttachmentReflect.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/PassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/PassTemplate.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/RasterPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/RenderPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/RenderToTexturePassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/SlowClearPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/System/PipelineRenderSettings.h
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/Buffer.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/BufferPool.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/BufferSystem.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/RingBuffer.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/DllMain.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/CopyPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/FullscreenTrianglePass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/ParentPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassAttachment.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderVariant.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Base.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Pass/PassAttachmentReflect.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Pass/PassData.cpp
- Gems/Atom/RPI/Code/Tests/System/CullingTests.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewContent.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewRendererCaptureRequest.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewRendererInterface.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewRendererSystemRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRenderer.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRenderer.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererCaptureState.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererCaptureState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererIdleState.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererIdleState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererLoadState.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererLoadState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererState.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/EditorReflectionProbeComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/EditorReflectionProbeComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/ReflectionProbeComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/ReflectionProbeComponentController.h
- Gems/WhiteBox/Code/Source/Platform/Linux/PAL_linux.cmake
- Gems/WhiteBox/Code/Source/Rendering/Atom/WhiteBoxBuffer.h
- Registry/Platform/Android/bootstrap_overrides.setreg
- Registry/Platform/Linux/bootstrap_overrides.setreg
- Registry/Platform/Mac/bootstrap_overrides.setreg
- Registry/Platform/Windows/bootstrap_overrides.setreg
- Registry/Platform/iOS/bootstrap_overrides.setreg
- Registry/bootstrap.setreg

</details>



The Render Pipeline Interface (RPI) provides a high-level hardware-agnostic abstraction for managing how a scene is rendered. It orchestrates the flow of data through a tree of passes, manages scene-level resources via Feature Processors, handles culling and view management, configures render pipelines, and supports frame captures and attachment readbacks.

## Render Pipeline and Pass System

The RPI Pass System is a hierarchical framework where every rendering operation is encapsulated in a `Pass`. These passes are organized into a tree structure, with the `PassSystem` managing the root of the entire hierarchy [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:100-115]().

### Pass Hierarchy and Lifecycle
A `Pass` can be a leaf node (e.g., `RenderPass`, `ComputePass`, `FullscreenTrianglePass`) or a container node (`ParentPass`). The hierarchy allows for modular rendering logic where child passes inherit state and connections from their parents.

| Class | Responsibility |
| :--- | :--- |
| `AZ::RPI::Pass` | Base class for all passes; manages name, path, and enabled state [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h:100-101](). |
| `AZ::RPI::ParentPass` | A pass that contains and manages a list of child passes [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/ParentPass.h:28-30](). |
| `AZ::RPI::RenderPass` | A leaf pass specifically for rasterization, managing render targets and depth-stencil attachments [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp:33-34](). |
| `AZ::RPI::SwapChainPass` | A specialized pass that outputs to a window's swap chain [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:102-105](). |
| `AZ::RPI::FullscreenTrianglePass` | A specialized `RenderPass` that renders a single triangle covering the viewport, often used for post-processing [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/FullscreenTrianglePass.cpp:31-44](). |

### Pass Data Flow
Passes interact via **Attachments** (Images or Buffers) and **Slots**. A `PassTemplate` defines the expected inputs and outputs [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:69-73](), while a `PassRequest` or `RenderPipelineDescriptor` configures actual connections at runtime [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:84-85]().

#### Code Entity Mapping: Pass Construction
The following diagram illustrates the relationship between descriptors and the resulting pass hierarchy.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RenderingIntentJsonOrAsset"]
        B["RuntimeInstantiation"]
    end

    subgraph "CodeEntitySpace"
        A --> C["AZ::RPI::RenderPipelineDescriptor"]
        C --> D["AZ::RPI::PassTemplate"]
        D --> E["AZ::RPI::PassRequest"]
        
        E --> F["AZ::RPI::PassSystem::CreatePassFromRequest"]
        F --> G["AZ::RPI::Pass::Pass"]
        G -- "ParentChild" --> H["AZ::RPI::ParentPass"]
        H -- "Contains" --> G
    end
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:30-56](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-95](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:146-161]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-95](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h:100-165](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:100-115]()

## Scene Management

An `AZ::RPI::Scene` represents a collection of objects to be rendered and the systems required to process them. It bridges the gap between the high-level world (Entities/Components) and the low-level render pipeline.

### Key Components of a Scene
1. **Feature Processors**: Specialized modules that manage specific rendering features (e.g., `MeshFeatureProcessor`). They handle the per-frame update logic for their respective components.
2. **Culling Scene**: Manages spatial acceleration structures via `AZ::RPI::CullingScene` and `AzFramework::IVisibilitySystem` [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:40-41]().
3. **Shader Resource Groups (SRGs)**: The `Scene` maintains a Scene-level SRG for global constants like time or global lighting data [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:48-53]().

### Scene Lifecycle
The `Scene` must be activated to initialize its sub-systems. During `Activate()`, it processes queued pass changes and activates all attached Feature Processors [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:140-160]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:35-56](), [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:106-112](), [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:140-160]()

## Culling and View Management

The RPI uses a `View` to represent a camera or observer. The culling system determines which objects are visible to a `View` and prepares them for rendering.

### View Configuration
A `View` encapsulates:
* **Transform Matrices**: World-to-View, View-to-Clip, and World-to-Clip [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:185-199]().
* **Draw List Mask**: Filters which types of objects (`DrawListTags`) this view is interested in [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:84-92]().
* **View SRG**: Per-view constants (e.g., `m_worldToClipMatrix`) used by shaders [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:107-115]().

### Culling Implementation
Culling is performed by `AZ::RPI::CullingScene`. It identifies `Cullable` entries that intersect the view frustum by interacting with the `AzFramework::IVisibilitySystem` [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137]().

#### Data Flow: Culling to Submission
The process of transforming a visible object into a GPU command is as follows:

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["VisibilityCheck"]
        B["ItemCollection"]
        C["GPUSubmission"]
    end

    subgraph "CodeEntitySpace"
        A --> D["AZ::RPI::CullingScene::RegisterOrUpdateCullable"]
        D -- "Intersection" --> E["AZ::RPI::Cullable"]
        E -- "Provides" --> F["AZ::RHI::DrawPacket"]
        F -- "AddTo" --> G["AZ::RPI::View::AddDrawPacket"]
        G -- "Storage" --> H["AZ::RHI::DrawListContext"]
        H -- "ConsumedBy" --> I["AZ::RHI::FrameGraphExecuter"]
    end
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:117-121](), [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:48-71](), [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/View.h:47-94]()

## Render Pipeline Configuration

The `RenderPipeline` ties a `Scene`, a `View`, and a `Pass` hierarchy together. It is responsible for executing the frame graph logic.

### Render Pipeline Initialization
A pipeline can be created from an asset or for a specific window/image:
* **`CreateRenderPipelineForWindow`**: Initializes a `SwapChainPass` as the root [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:86-108]().
* **`CreateRenderPipelineForImage`**: Configures a pipeline to render into an offscreen texture by overriding image attachments [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:110-166]().

### Frame Execution Flow
1. **Pass Discovery**: The `RenderPipeline` traverses the `PassTree` to collect all active passes.
2. **Frame Graph Building**: Each pass implements `BuildInternal` and `PrepareInternal` to register its attachments and requirements with the `RHI::FrameGraphBuilder`.
3. **Compilation**: The `RHI::FrameScheduler` compiles the graph, resolving resource lifetimes and barriers.
4. **Execution**: The GPU commands recorded in passes are dispatched via the frame graph execution context.

### Important Classes and Functions
| Entity | Location | Description |
| :--- | :--- | :--- |
| `PassSystem::ProcessQueuedChanges` | [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:116]() | Synchronizes pass tree hierarchy changes before rendering. |
| `RenderPass::BuildRenderAttachmentConfiguration` | [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp:156]() | Maps RPI pass bindings to RHI render target layouts. |
| `View::UpdateViewToWorldMatrix` | [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:175]() | Updates camera spatial data and triggers matrix recalculations. |

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:30-108](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:146-181](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp:156-157]()

## Frame Capture and Attachment Readback

The RPI provides infrastructure for capturing rendered frames and reading back data from pass attachments (such as images and buffers) back to CPU-accessible memory.

### AttachmentReadback Class
The `AZ::RPI::AttachmentReadback` class manages asynchronous readback operations from GPU render targets or buffers [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:102-123](). 
* It binds a target `PassAttachment` using `ReadPassAttachment()` [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:102]() and sets up fences and synchronization objects (`RHI::Fence`) [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:43-46]().
* It uses scope producer functions (`RHI::ScopeProducerFunctionNoData`) to inject copy or decompose passes into the frame graph [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:86-90]().

### Frame Capture System Component
The `FrameCaptureSystemComponent` integrates readback results with various file encoders (e.g., PNG, PPM, DDS) to output screenshots and debugging images to disk [Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp:74-152](). It supports multi-threaded channel swizzle tasks (e.g., BGRA to RGBA conversion) using task graphs or job completion objects [Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp:92-149]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:35-93](), [Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp:74-152]()

---

# Page: Mesh Rendering and Feature Processors

# Mesh Rendering and Feature Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/Include/ObjectEvent.h
- Code/Framework/AzCore/AzCore/EBus/Event.h
- Code/Framework/AzCore/AzCore/EBus/Event.inl
- Code/Framework/AzCore/AzCore/Math/Frustum.cpp
- Code/Framework/AzCore/AzCore/Math/Frustum.h
- Code/Framework/AzCore/AzCore/Math/Frustum.inl
- Code/Framework/AzCore/AzCore/Math/Internal/SimdMathCommon_neonDouble.inl
- Code/Framework/AzCore/Tests/EventTests.cpp
- Code/Framework/AzFramework/AzFramework/Entity/EntityDebugDisplayBus.h
- Code/Framework/AzFramework/AzFramework/Gem/GemInfo.cpp
- Code/Framework/AzFramework/Tests/OctreePerformanceTests.cpp
- Gems/Atom/Feature/Common/Assets/Materials/Special/ShadowCatcher.azsl
- Gems/Atom/Feature/Common/Assets/Passes/EnvironmentCubeMapPipeline.pass
- Gems/Atom/Feature/Common/Assets/Passes/FullscreenShadow.pass
- Gems/Atom/Feature/Common/Assets/Passes/LowEndPipeline.pass
- Gems/Atom/Feature/Common/Assets/Passes/MainPipeline.pass
- Gems/Atom/Feature/Common/Assets/Passes/ShadowParent.pass
- Gems/Atom/Feature/Common/Assets/Passes/ToolsPipeline.pass
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Decals.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/SimplePointLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/SimpleSpotLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/RayTracing/RayTracingSceneSrg.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/RayTracing/RayTracingSceneUtils.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/BicubicPcfFilters.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/DirectionalLightShadow.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/DirectionalLightShadowCalculator.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/ReceiverPlaneDepthBias.azsli
- Gems/Atom/Feature/Common/Assets/ShaderResourceGroups/CoreLights/ViewSrg.azsli
- Gems/Atom/Feature/Common/Assets/ShaderResourceGroups/Decals/ViewSrg.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/LightCulling/LightCulling.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.shader
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/DirectionalLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/DiskLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/PointLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/PolygonLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/SimpleSpotLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Decals/DecalFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Mesh/MeshCommon.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Mesh/MeshFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/RayTracing/RayTracingFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Mocks/MockMeshFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/AuxGeomDrawQueue.cpp
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/AuxGeomDrawQueue.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/CapsuleLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DiskLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DiskLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/LightCommon.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PointLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PointLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PolygonLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PolygonLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/QuadLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimplePointLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimplePointLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimpleSpotLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimpleSpotLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshInstanceGroupList.cpp
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshInstanceGroupList.h
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshInstanceManager.h
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingAccelerationStructurePass.cpp
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingAccelerationStructurePass.h
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingPass.cpp
- Gems/Atom/Feature/Common/Code/Source/Shadows/FullscreenShadowPass.cpp
- Gems/Atom/Feature/Common/Code/Source/Shadows/FullscreenShadowPass.h
- Gems/Atom/RHI/Assets/ShaderLib/Atom/RHI/IndexFormat.azsli
- Gems/Atom/RHI/Assets/atom_rhi_asset_files.cmake
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/IndexFormat.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/Viewport.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/DeviceIndexBufferView.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/RayTracingCompactionQueryPool.h
- Gems/Atom/RHI/Code/Source/RHI.Reflect/IndexFormat.cpp
- Gems/Atom/RHI/Code/Source/RHI/DeviceIndexBufferView.cpp
- Gems/Atom/RHI/Code/Source/RHI/RayTracingCompactionQueryPool.cpp
- Gems/Atom/RHI/Code/atom_rhi_reflect_files.cmake
- Gems/Atom/RPI/Assets/ShaderLib/Atom/RPI/ShaderResourceGroups/DefaultDrawSrg.azsli
- Gems/Atom/RPI/Assets/ShaderLib/Atom/RPI/VertexBufferOperations.azsli
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/AuxGeom/AuxGeomDraw.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/MeshDrawPacket.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassUtils.h
- Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassUtils.cpp
- Gems/Atom/Utils/Code/Include/Atom/Utils/StableDynamicArray.h
- Gems/Atom/Utils/Code/Include/Atom/Utils/StableDynamicArray.inl
- Gems/Atom/Utils/Code/Tests/StableDynamicArrayTests.cpp
- Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.cpp
- Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/AreaLightBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/AreaLightComponentConfig.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/DirectionalLightBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/DirectionalLightComponentConfig.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Decals/DecalBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Decals/DecalComponentConfig.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Mesh/MeshComponentBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/AreaLightComponentConfig.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/AreaLightComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/AreaLightComponentController.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DirectionalLightComponentConfig.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DirectionalLightComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DirectionalLightComponentController.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DiskLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DiskLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/EditorAreaLightComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/EditorDirectionalLightComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/LightDelegateBase.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/LightDelegateInterface.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SimpleSpotLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SimpleSpotLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SphereLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SphereLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CubeMapCapture/EditorCubeMapCaptureComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CubeMapCapture/EditorCubeMapRenderer.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CubeMapCapture/EditorCubeMapRenderer.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/DecalComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/DecalComponentController.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/EditorDecalComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/EditorDecalComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStats.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStats.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStatsSerializer.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStatsSerializer.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorInstance.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorInstance.h
- Gems/DebugDraw/Code/Source/DebugDrawObbComponent.h
- Gems/DebugDraw/Code/Source/DebugDrawSystemComponent.cpp
- Gems/DebugDraw/Code/Source/DebugDrawSystemComponent.h
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender-nomsaa_dx12_0.azshadervariant
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender-nomsaa_null_0.azshadervariant
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender_dx12_0.azshadervariant
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender_null_0.azshadervariant
- Gems/DiffuseProbeGrid/Code/Include/DiffuseProbeGrid/DiffuseProbeGridFeatureProcessorInterface.h
- Gems/DiffuseProbeGrid/Code/Source/Components/DiffuseProbeGridComponentController.cpp
- Gems/DiffuseProbeGrid/Code/Source/Components/DiffuseProbeGridComponentController.h
- Gems/DiffuseProbeGrid/Code/Source/EditorComponents/EditorDiffuseProbeGridComponent.cpp
- Gems/DiffuseProbeGrid/Code/Source/EditorComponents/EditorDiffuseProbeGridComponent.h
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGrid.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGrid.h
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridFeatureProcessor.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridFeatureProcessor.h
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridRayTracingPass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridRenderPass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridVisualizationAccelerationStructurePass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridVisualizationPreparePass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridVisualizationRayTracingPass.cpp
- Gems/Terrain/Assets/Shaders/Terrain/Terrain_DepthPass.shader

</details>



The mesh rendering subsystem in O3DE's Atom renderer is responsible for transforming high-level model assets into optimized GPU draw commands. This process is managed primarily by the `MeshFeatureProcessor`, which handles draw packet generation, Level of Detail (LOD) selection, hardware instancing, and integration with lighting and ray tracing systems.

## MeshFeatureProcessor and Model Instances

The `MeshFeatureProcessor` is the central authority for managing visual mesh geometry within a `Render::Scene` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:25-25](). It acts as a bridge between the Component Entity system (via `MeshComponentController`) and the Render Pipeline Interface (RPI).

### Key Responsibilities
*   **Model Lifetime**: Managing `ModelDataInstance` objects which represent a specific instance of an `RPI::Model` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:60-63]().
*   **Draw Packet Management**: Generating and updating `RPI::MeshDrawPacket` objects that encapsulate all RHI-level draw information [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:36-49]().
*   **Visibility and Culling**: Providing the `RPI::Cullable` data used by the culling system to determine visibility per view [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:20-20]().
*   **Notification Integration**: The processor enables scene notifications to respond to changes in the environment [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:105-105]().

### Data Flow: Component to Draw Packet
The following diagram illustrates how a `MeshComponent` results in a rendered frame.

**Mesh Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User places Mesh Component"]
        B["Engine renders frame"]
    end

    subgraph "Code Entity Space"
        C["MeshComponentController"]
        D["MeshFeatureProcessor"]
        E["ModelDataInstance"]
        F["MeshDrawPacket"]
        G["RHI::DrawItem"]

        C -- "SetModelAsset()" --> D
        D -- "AcquireMesh()" --> E
        E -- "Generates" --> F
        F -- "Update()" --> G
    end

    A --> C
    G --> B
```
Sources: [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:101-103](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:60-63](), [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:188-191]()

## Draw Packet Generation

An `RPI::MeshDrawPacket` is a collection of `RHI::DrawItem` objects, where each item typically represents a single material pass (e.g., Depth, Forward, Shadow) for a specific mesh [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:36-57]().

### Packet Composition
*   **Shader Variants**: The packet selects specific shader variants based on global options and per-mesh flags like `o_meshInstancingIsEnabled` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:55-56]().
*   **SRG Management**: It binds the `ObjectSrg`, which contains per-instance data such as world transforms and hit-testing IDs [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:46-46]().
*   **Root Constants**: For performance, the processor can use Root Constants to pass instance offsets directly to the shader. The `MeshFeatureProcessor` caches the `m_rootConstantInstanceDataOffset` from the shader's root constant layout [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:65-82]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:36-57](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:53-56](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:65-82]()

## Hardware Instancing

Atom supports hardware instancing to reduce CPU overhead when rendering many identical meshes. This is toggled via the `r_meshInstancingEnabled` CVar [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:127-127]().

### Implementation Details
1.  **Bucket Sorting**: Instances are grouped into "buckets" based on shared materials and geometry. The batch size for the first stage of the bucket sort is controlled by `r_meshInstancingBucketSortScatterBatchSize` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:58-63]().
2.  **Instance Buffer**: The `MeshFeatureProcessor` manages a dynamic GPU buffer containing the transform and data for all instances in a group.
3.  **Draw Call Consolidation**: Instead of multiple draw calls, a single `DrawIndexedInstanced` call is issued with the instance count.
4.  **Transparency**: Instancing for transparent objects can be enabled separately via `r_meshInstancingEnabledForTransparentObjects` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:134-134]().

Sources: [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:58-63](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:127-141]()

## LOD Management

LOD management is handled through the `RPI::Cullable` structure. The engine supports multiple LOD selection modes defined in `RPI::Cullable::LodType` [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.h:57-57]():

| LOD Type | Description |
| :--- | :--- |
| `Default` | Uses the standard distance/coverage based selection. |
| `SpecificLod` | Forces the mesh to a specific LOD index [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:105-108](). |
| `ScreenCoverage` | Selects LOD based on the percentage of the screen the mesh occupies [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:100-103](). |

Sources: [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.h:57-58](), [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:100-108]()

## Ray Tracing and Acceleration Structures

Ray tracing is managed by the `RayTracingFeatureProcessor`. It coordinates the building of Bottom-Level Acceleration Structures (BLAS) for individual meshes and the Top-Level Acceleration Structure (TLAS) for the scene [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:44-47]().

### BLAS and TLAS Integration
*   **Mesh Registration**: When a mesh is added to the scene, `AddMesh` is called to create or reference a BLAS [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.h:81-81]().
*   **Skinned Meshes**: For animated characters, the `RayTracingFeatureProcessor` triggers BLAS updates every frame to reflect the current vertex positions. Skinned meshes are tracked in `m_skinnedBlasIds` [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.h:106-106]().
*   **Procedural Geometry**: Support exists for procedural geometry (e.g., spheres, AABBs) which requires an intersection shader registered via `RegisterProceduralGeometryType` [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:103-108]().
*   **Scene SRG**: The TLAS and scene-wide ray tracing resources are exposed to shaders via the `RayTracingSceneSrg` [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:79-81]().

**Ray Tracing Code Entities**
```mermaid
graph LR
    subgraph "Core Systems"
        A["RayTracingFeatureProcessor"]
        B["MeshFeatureProcessorInterface"]
    end

    subgraph "RHI Objects"
        C["RHI::RayTracingTlas"]
        D["RHI::RayTracingBlas"]
        F["RHI::RayTracingCompactionQueryPool"]
    end

    subgraph "Shaders"
        E["RayTracingSceneSrg"]
    end

    A -- "Uses" --> B
    A -- "Manages" --> C
    A -- "Builds per Mesh" --> D
    A -- "Queries Compaction" --> F
    C -- "Exposed via" --> E
```
Sources: [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:57-59](), [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:69-69](), [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:79-81](), [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:91-92]()

## Lighting Feature Processors

Lighting is handled by specialized processors like the `DirectionalLightFeatureProcessor`. This processor manages directional lights and their associated shadow maps [Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.cpp:152-155]().

*   **Shadow Cascades**: Supports cascaded shadow maps (CSM) for directional lights, typically configured via `CascadeShadowCameraConfiguration`.
*   **Shadow Filtering**: Supports multiple filtering methods (None, PCF, ESM, ESM-PCF) controlled by global constants and shader options [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:51-61]().
*   **Fullscreen Shadow Pass**: A specialized compute or pixel shader pass (`FullscreenShadow.azsl`) calculates screen-space shadows by sampling shadow maps and depth [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:155-173]().

Sources: [Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.cpp:152-155](), [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:51-61](), [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:155-173]()

## Decals

The `DecalTextureArrayFeatureProcessor` manages screen-space and mesh-projected decals. It uses a `GpuBufferHandler` to maintain a list of active decals in GPU memory [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:55-65]().

### Decal Implementation
*   **Texture Arrays**: Decals are packed into texture arrays to allow multiple different decal materials to be rendered in a single pass. The system tracks these in `m_materialToTextureArrayLookupTable` [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:134-135]().
*   **Culling**: The processor performs frustum culling on decals to populate buffers used during the lighting pass [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:102-120]().
*   **Buffer Management**: Decal data is stored in a `DecalData` structure containing transforms and texture indices, which is updated on the GPU via `m_decalBufferHandler.UpdateBuffer` [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:150-154]().

Sources: [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:55-65](), [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:134-135](), [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:150-154]()

---

# Page: Materials and Shaders

# Materials and Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AtomCore/AtomCore/Instance/InstanceId.h
- Code/Framework/AzCore/AzCore/Interface/Interface.h
- Code/Framework/AzCore/Tests/Interface.cpp
- Code/Tools/ShaderCompiler/README.md
- Code/Tools/ShaderCompiler/Source/AzslcIntermediateRepresentation.cpp
- Code/Tools/ShaderCompiler/Source/AzslcKindInfo.h
- Code/Tools/ShaderCompiler/Tests/Semantic/overload-resolution-impossible-made-possible2.azsl
- Gems/Atom/Asset/ImageProcessingAtom/Assets/Config/ImageBuilder.settings
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageObject.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageProcessingBus.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageProcessingDefines.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Include/Atom/ImageProcessing/ImageProcessingEditorBus.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/BuilderSettingManager.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/BuilderSettingManager.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/CubemapSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/MipmapSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/PlatformSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/PresetSettings.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/PresetSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/BuilderSettings/TextureSettings.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Compressors/Compressor.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Compressors/Compressor.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Compressors/ISPCTextureCompressor.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Converters/Cubemap.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Editor/EditorCommon.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageBuilderComponent.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageBuilderComponent.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageLoader/ExrLoader.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/ImageProcessingSystemComponent.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageAssetProducer.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvert.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvert.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvertJob.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageConvertJob.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageObjectImpl.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImageObjectImpl.h
- Gems/Atom/Asset/ImageProcessingAtom/Code/Source/Processing/ImagePreview.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Tests/ImageProcessing_Test.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/Tests/TestAssets/512x512_normal.tiff
- Gems/Atom/Asset/ImageProcessingAtom/Code/imageprocessing_files.cmake
- Gems/Atom/Asset/Shader/Code/CMakeLists.txt
- Gems/Atom/Asset/Shader/Code/Source/Editor/AzslCompiler.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/AzslCompiler.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/AzslShaderBuilderSystemComponent.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/HashedVariantListSourceData.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/PrecompiledShaderBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderAssetBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderBuilderUtility.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderBuilderUtility.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.h
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantListBuilder.cpp
- Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantListBuilder.h
- Gems/Atom/Asset/Shader/Code/Tests/ShaderBuilderUtilityTests.cpp
- Gems/Atom/Feature/Common/Assets/Materials/Pipelines/Common/ShadowmapPass.shader.template
- Gems/Atom/Feature/Common/Assets/Materials/Pipelines/Common/ShadowmapPass_CustomZ.shader.template
- Gems/Atom/Feature/Common/Assets/Materials/ReflectionProbe/ReflectionProbeVisualization.azsli
- Gems/Atom/Feature/Common/Assets/Materials/ReflectionProbe/ReflectionProbeVisualization.material
- Gems/Atom/Feature/Common/Assets/Materials/ReflectionProbe/ReflectionProbeVisualization.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Special/ShadowCatcher.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/BasePBR.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/EnhancedPBR.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/Skin.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/StandardMultilayerPBR.materialtype
- Gems/Atom/Feature/Common/Assets/Materials/Types/StandardMultilayerPBR_Displacement.lua
- Gems/Atom/Feature/Common/Assets/Materials/Types/StandardPBR.materialtype
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Decals/DecalStructures.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/BackLighting.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lighting/LightingData.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/CapsuleLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/DirectionalLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/DiskLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/LightTypesCommon.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/Ltc.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/PointLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/PolygonLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/QuadLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Pipeline/Deferred/DeferredPassEvaluateLighting.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Pipeline/Forward/ForwardPassDecals.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Pipeline/Forward/ForwardPassEvaluateLighting.azsli
- Gems/Atom/Feature/Common/Code/Source/Material/MaterialConverterSystemComponent.cpp
- Gems/Atom/Feature/Common/Code/Source/Material/MaterialConverterSystemComponent.h
- Gems/Atom/Feature/Common/Code/Tests/Mesh/MeshInstanceManagerTests.cpp
- Gems/Atom/RHI/Code/Include/Atom/RHI.Edit/ShaderPlatformInterface.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Edit/Utils.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/BufferDescriptor.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/Handle.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ShaderResourceGroupData.h
- Gems/Atom/RHI/Code/Source/RHI.Edit/Utils.cpp
- Gems/Atom/RHI/Code/Source/RHI/ShaderResourceGroupData.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI.Builders/ShaderPlatformInterface.cpp
- Gems/Atom/RHI/Metal/Code/Include/Atom/RHI.Reflect/Metal/ShaderStageFunction.h
- Gems/Atom/RHI/Metal/Code/Source/RHI.Builders/ShaderPlatformInterface.cpp
- Gems/Atom/RHI/Metal/Code/Source/RHI.Builders/ShaderPlatformInterface.h
- Gems/Atom/RHI/Metal/Code/Source/RHI.Reflect/ShaderStageFunction.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI.Builders/ShaderPlatformInterface.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Common/AssetUtils.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialConverterBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialPipelineSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialTypeSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialUtils.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Shader/ShaderVariantListSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/BlockCompression.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Image/StreamingImage.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Material/Material.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RPIUtils.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/Shader.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderReloadDebugTracker.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderResourceGroup.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderVariantAsyncLoader.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Asset/AssetHandler.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Buffer/BufferAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/Image.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/ImageMipChainAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/StreamingImageAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Image/StreamingImageAssetCreator.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialTypeAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialTypeAssetCreator.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialVersionUpdate.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Model/ModelLodAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/IShaderVariantFinder.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/PrecompiledShaderAssetSourceData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderAssetCreator.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderOptionGroup.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderOptionGroupLayout.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderOptionTypes.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderVariantAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderVariantTreeAsset.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/System/AnyAsset.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilderUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilderUtils.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp
- Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.h
- Gems/Atom/RPI/Code/Source/RPI.Builders/Model/MaterialAssetBuilderComponent.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Common/AssetUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialPipelineSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialTypeSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Shader/ShaderVariantAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Edit/Shader/ShaderVariantListSourceData.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Image/StreamingImage.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/RPIUtils.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/Shader.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderReloadDebugTracker.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderResourceGroup.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderResourceGroupPool.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderVariantAsyncLoader.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Image/StreamingImageAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Image/StreamingImageAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialTypeAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialTypeAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialVersionUpdate.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderAssetCreator.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderOptionGroup.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderOptionGroupLayout.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderVariantAsset.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Shader/ShaderVariantKey.cpp
- Gems/Atom/RPI/Code/Tests/Image/StreamingImageTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/LuaMaterialFunctorTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialAssetTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialFunctorTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialSourceDataTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialTypeAssetTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialTypeSourceDataTests.cpp
- Gems/Atom/RPI/Code/Tests/Shader/ShaderTests.cpp
- Gems/Atom/RPI/Code/Tests/Utils/AssetUtilsTests.cpp
- Gems/Atom/RPI/Code/atom_rpi_reflect_files.cmake
- Gems/Atom/RPI/Registry/asset_browser.setreg
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocument.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentNotificationBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/DynamicProperty/DynamicProperty.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/MaterialPropertyUtil.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocument.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/DynamicProperty/DynamicProperty.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/MaterialPropertyUtil.cpp
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/GraphData/Nodes/MaterialOutputs/BasePBR/HandleDoubleSided.lua
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/GraphData/Nodes/MaterialOutputs/StandardPBR/HandleDoubleSided.lua
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/GraphData/Nodes/MaterialOutputs/StandardPBR/MaterialGraphName.materialtype
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/TestData/test_double_sided.materialgraph
- Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasTestData.cpp
- Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp
- Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.h
- Gems/AtomContent/TestData/Assets/TestData/Materials/Types/MaterialPipelineTest_Animated.azsli
- Gems/AtomContent/TestData/Assets/TestData/Materials/Types/MaterialPipelineTest_Empty.azsli
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/EditorMaterialSystemComponentNotificationBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/EditorMaterialSystemComponentRequestBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/MaterialComponentBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentExporter.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentExporter.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentUtil.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentUtil.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialSystemComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialSystemComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialBrowserInteractions.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.h
- Gems/LyShine/Code/Source/Animation/AnimSequence.h
- cmake/3rdParty.cmake
- cmake/3rdParty/FetchRGA.cmake

</details>



This page documents the O3DE Material System, covering the transition from source authoring data to runtime assets, the shader building pipeline, and the Material Editor tool. The system is built on the Render Pipeline Interface (RPI) and supports a data-driven approach to material types, shader variants, and Physically Based Rendering (PBR).

## System Architecture

The material system distinguishes between **Material Types** (definitions of properties and shaders) and **Materials** (instances with specific property values).

### Core Data Entities

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `MaterialTypeSourceData` | Source definition (`.materialtype`) containing property layouts, shader collections, and functors. | [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialTypeSourceData.h:130-141]() |
| `MaterialSourceData` | Authoring data for a specific material (`.material`) referencing a type and providing overrides. | [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialSourceData.h:42-59]() |
| `MaterialAsset` | The processed runtime asset containing finalized property values and a reference to the type asset. | [Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialAsset.cpp:29-35]() |
| `Material` | The runtime instance class that manages Shader Resource Groups (SRGs) and property updates. | [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:43-52]() |

Sources: [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialTypeSourceData.h:130-141](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialSourceData.h:42-59](), [Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialAsset.cpp:29-35](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:43-52]()

### Material Data Flow: Source to Runtime
The following diagram illustrates the relationship between source data classes and their runtime counterparts.

Title: "Material Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MT_File["StandardPBR.materialtype"]
        M_File["Gold.material"]
    end

    subgraph "CodeEntitySpace"
        MT_Source["AZ::RPI::MaterialTypeSourceData"]
        M_Source["AZ::RPI::MaterialSourceData"]
        MT_Asset["AZ::RPI::MaterialTypeAsset"]
        M_Asset["AZ::RPI::MaterialAsset"]
        M_Instance["AZ::RPI::Material"]
        M_Creator["AZ::RPI::MaterialAssetCreator"]
    end

    MT_File --> MT_Source
    M_File --> M_Source
    MT_Source -- "MaterialTypeBuilder::ProcessJob" --> MT_Asset
    M_Source -- "MaterialBuilder::ProcessJob" --> M_Creator
    M_Creator -- "CreateMaterialAsset" --> M_Asset
    M_Asset -- "Material::Create" --> M_Instance
    M_Instance -- "References" --> MT_Asset
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:87-115](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:31-41](), [Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp:121-162]()

---

## Material Asset Building

The `MaterialBuilder` and `MaterialTypeBuilder` handle the transformation of JSON source files into binary assets.

### MaterialTypeBuilder
The `MaterialTypeBuilder` operates in two stages:
1.  **Pipeline Stage**: Processes `.materialpipeline` files and handles abstract material types via `MaterialPipelineScriptRunner` [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:124-126]().
2.  **Final Stage**: Generates the `MaterialTypeAsset` which includes the `MaterialPropertiesLayout` and the `ShaderCollection` using `MaterialTypeAssetCreator` [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:127-129]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:44-63](), [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialTypeBuilder.cpp:124-129]()

### MaterialBuilder
The `MaterialBuilder` resolves inheritance and property overrides:
-   **Dependency Resolution**: It identifies dependencies on parent materials and the base material type during `CreateJobs` [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:98-115]().
-   **Finalization**: It uses `MaterialAssetCreator` to bake raw property values into a finalized buffer aligned with the type's layout [Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp:160-168]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:29-50](), [Gems/Atom/RPI/Code/Source/RPI.Builders/Material/MaterialBuilder.cpp:98-115](), [Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialSourceData.cpp:121-168]()

---

## Shaders and Variants

Shaders in Atom are managed via `ShaderAsset` and specialized variants.

### Shader Variant Asset Builder
The `ShaderVariantAssetBuilder` manages the compilation of shader permutations:
-   **Hashed Variant Lists**: Processes `.hashedvariantlist` files to create `ShaderVariantTreeAsset` [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:89-92]().
-   **Job Dependencies**: Ensures that `ShaderAsset` (compiled from `.azsl`) is built before its variants [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:134-141]().

Sources: [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:82-102](), [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:134-141]()

### Shader Management in Materials
The `Material` runtime class maintains a `ShaderCollection`. When a material is initialized, it connects to the `ShaderReloadNotificationBus` for every shader it uses to support hot-reloading [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:133-139]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:133-139]()

Title: "Shader Building Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AZSL_Source[".azsl"]
        HVL_Source[".hashedvariantlist"]
    end

    subgraph "CodeEntitySpace"
        AZSL_Builder["AZ::ShaderBuilder::AzslShaderBuilder"]
        S_Asset["AZ::RPI::ShaderAsset"]
        SV_Builder["AZ::ShaderBuilder::ShaderVariantAssetBuilder"]
        SV_Tree["AZ::RPI::ShaderVariantTreeAsset"]
    end

    AZSL_Source --> AZSL_Builder
    AZSL_Builder --> S_Asset
    
    HVL_Source --> SV_Builder
    S_Asset --> SV_Builder
    SV_Builder --> SV_Tree
```
Sources: [Gems/Atom/Asset/Shader/Code/Source/Editor/ShaderVariantAssetBuilder.cpp:82-102](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:133-139]()

---

## Material Runtime Implementation

The `AZ::RPI::Material` class is the primary runtime object.

### Initialization and SRGs
During `Init`, the material:
1.  Registers itself with the `MaterialInstanceHandlerInterface` [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:89-94]().
2.  Retrieves the `ShaderResourceGroupLayout` (SRG) from the asset [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:101-105]().
3.  Initializes `m_materialProperties` using the layout and default values [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:109-112]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:54-115]()

### Property Updates
Properties are set via `SetPropertyValue`. This triggers a dirty flag and increments `m_currentChangeId` to signal the renderer that the SRG needs updating [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:142-146]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:142-146](), [Gems/Atom/RPI/Code/Source/RPI.Public/Material/Material.cpp:153-166]()

---

## Material Editor and Tooling

The Material Editor and Material Canvas are standalone tools built on the `AtomToolsFramework`.

### MaterialDocument
The `MaterialDocument` class manages the state of an open material file:
-   **Property Handling**: `SetPropertyValue` converts UI/Script types to runtime `MaterialPropertyValue` and triggers a recompile of the local material instance [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:81-111]().
-   **Functor Execution**: Runs `MaterialFunctors` (e.g., for UI visibility or complex property logic) whenever properties change [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:108-108]().

Sources: [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:81-129]()

### Component Integration
The `MaterialComponentController` allows entities to override material properties at runtime. It provides a comprehensive EBus interface (`MaterialComponentRequestBus`) for getting/setting overrides [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.cpp:36-81]().

| Feature | Function/Class |
| :--- | :--- |
| Editor Inspector | `MaterialPropertyInspector` [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.cpp:48-48]() |
| UI Conversion | `AtomToolsFramework::ConvertToRuntimeType` [Gems/Atom/Tools/MaterialEditor/Code/Source/Document/MaterialDocument.cpp:96-96]() |
| Slot Management | `EditorMaterialComponentSlot` [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.cpp:81-81]() |

Sources: [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialComponentController.cpp:36-81](), [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentInspector.cpp:48-69](), [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialComponentSlot.cpp:82-90]()

---

# Page: RHI Backends and GPU Resources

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

# Page: Animation System (EMotionFX)

# Animation System (EMotionFX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/AzCore/StringFunc/StringFunc.cpp
- Code/Framework/AzCore/AzCore/StringFunc/StringFunc.h
- Code/Framework/AzCore/Tests/StringFunc.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/API/EntityCompositionRequestBus.h
- Gems/AtomLyIntegration/EMotionFXAtom/Assets/Icons/Camera_category.svg
- Gems/AtomLyIntegration/EMotionFXAtom/Assets/Icons/Resources.qrc
- Gems/AtomLyIntegration/EMotionFXAtom/Code/CMakeLists.txt
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/Editor/EditorSystemComponent.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/Editor/EditorSystemComponent.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRequestBus.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportSettings.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportSettings.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportToolBar.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportToolBar.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportWidget.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportWidget.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AtomRenderPlugin.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AtomRenderPlugin.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/emotionfx_atom_editor_files.cmake
- Gems/EMotionFX/Code/EMotionFX/Source/ActorManager.cpp
- Gems/EMotionFX/Code/EMotionFX/Source/ActorManager.h
- Gems/EMotionFX/Code/EMotionFX/Source/EMotionFXManager.cpp
- Gems/EMotionFX/Code/EMotionFX/Source/EMotionFXManager.h
- Gems/EMotionFX/Code/EMotionFX/Source/JointSelectionBus.h
- Gems/EMotionFX/Code/EMotionFX/Source/PoseData.h
- Gems/EMotionFX/Code/EMotionFX/Source/PoseDataFactory.cpp
- Gems/EMotionFX/Code/EMotionFX/Source/PoseDataFactory.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/EMStudioManager.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/EMStudioManager.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/EMStudioPlugin.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/LayoutManager.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/MainWindow.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/MainWindow.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/PersistentPlugin.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/PluginManager.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/RenderPlugin/RenderOptions.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/RenderPlugin/RenderOptions.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/emstudiosdk_files.cmake
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/AnimGraph/BlendGraphViewWidget.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/AnimGraph/BlendGraphViewWidget.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/ContentHeaderWidget.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/ContentHeaderWidget.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/ContentWidget.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/ContentWidget.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/InspectorWindow.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/InspectorWindow.h
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/NoSelectionWidget.cpp
- Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/Plugins/StandardPlugins/Source/Inspector/NoSelectionWidget.h
- Gems/EMotionFX/Code/Include/Integration/ActorComponentBus.h
- Gems/EMotionFX/Code/Source/Editor/InspectorBus.h
- Gems/EMotionFX/Code/Source/Editor/PropertyWidgets/MotionSetMotionIdHandler.h
- Gems/EMotionFX/Code/Source/Integration/Assets/ActorAsset.h
- Gems/EMotionFX/Code/Source/Integration/Components/ActorComponent.cpp
- Gems/EMotionFX/Code/Source/Integration/Components/ActorComponent.h
- Gems/EMotionFX/Code/Source/Integration/Editor/Components/EditorActorComponent.cpp
- Gems/EMotionFX/Code/Source/Integration/Editor/Components/EditorActorComponent.h
- Gems/EMotionFX/Code/Source/Integration/Rendering/RenderActorInstance.h
- Gems/EMotionFX/Code/Source/Integration/Rendering/RenderActorSettings.h
- Gems/EMotionFX/Code/Source/Integration/Rendering/RenderFlag.h
- Gems/EMotionFX/Code/Source/Integration/System/CVars.h
- Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp
- Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.h
- Gems/EMotionFX/Code/Tests/Mocks/AtomRenderPlugin.h
- Gems/EMotionFX/Code/Tests/UI/CanUseViewMenu.cpp
- Gems/EMotionFX/Code/Tests/UI/PersistentPluginTests.cpp

</details>



The EMotionFX animation system provides a comprehensive framework for character animation, runtime playback, state-machine-driven animation graphs, and authoring tools within O3DE. It integrates directly with the Atom Rendering System for hardware-accelerated skinned mesh rendering and supports motion extraction, ragdoll physics, and procedural animation.

## Architecture Overview

EMotionFX is organized into three primary layers: the core library (`EMotionFX::`), the O3DE integration layer (`EMotionFX::Integration::`), and the editor tools (`EMotionFX::Tools::` / `EMStudio::`).

### Component Model
The primary interface for animated entities in O3DE is the `ActorComponent`, which manages an `ActorInstance` representing a unique character instance in the world [Gems/EMotionFX/Code/Source/Integration/Components/ActorComponent.cpp:61-74]().

- `ActorComponent`: Manages the lifecycle of actor instances, skinning methods, and level-of-detail (LOD) settings [Gems/EMotionFX/Code/Source/Integration/Components/ActorComponent.cpp:146-160]().
- `AnimGraphComponent`: Manages the animation state machine, blend trees, and evaluation parameters for an entity [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:83-84]().
- `EditorActorComponent`: The editor-side representation providing property editing and viewport interaction in the O3DE Editor. It handles ray intersection for viewport selection and configures bounding box settings [Gems/EMotionFX/Code/Source/Integration/Editor/Components/EditorActorComponent.cpp:70-106](), [Gems/EMotionFX/Code/Source/Integration/Editor/Components/EditorActorComponent.h:78-81]().

### Data Flow: Runtime Animation
The following diagram illustrates the flow from asset loading to final skinned mesh rendering, bridging natural language concepts to concrete code entities.

**Animation Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Asset Space"
        ActorAsset["ActorAsset (.actor)"] --> ActorInstance["EMotionFX::ActorInstance"]
        MotionAsset["MotionAsset (.motion)"] --> AnimGraphInstance["EMotionFX::AnimGraphInstance"]
    end

    subgraph "Logic & Pose Processing"
        AnimGraphInstance -->|"Sample Pose"| Pose["EMotionFX::Pose"]
        ActorInstance -->|"Update TransformData"| Pose
        Pose -->|"Process Deformers"| CPUInit["CPU Skinning (Optional)"]
    end

    subgraph "Atom Rendering"
        ActorInstance -->|"Register"| RenderActorInstance["AZ::Render::RenderActorInstance"]
        Pose -->|"Bone Matrices"| RenderActorInstance
        RenderActorInstance -->|"GPU Buffers"| MeshFP["AZ::Render::MeshFeatureProcessorInterface"]
        MeshFP -->|"Draw"| Viewport["AZ::RPI::ViewportContext"]
    end

    SystemComponent["EMotionFX::Integration::SystemComponent"] -->|"Tick"| ActorInstance
```
Sources: [Gems/EMotionFX/Code/Source/Integration/Components/ActorComponent.cpp:61-84](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:115-137](), [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:125-163]()

Sources: [Gems/EMotionFX/Code/Source/Integration/Components/ActorComponent.cpp:61-160](), [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:83-163](), [Gems/EMotionFX/Code/Source/Integration/Editor/Components/EditorActorComponent.cpp:70-106]()

## EMStudio Animation Editor

EMStudio is the standalone-capable animation editor integrated into O3DE. It is built using a plugin-based architecture where different authoring windows (Anim Graph, Motion Sets, Actors) are implemented as `EMStudio::DockWidgetPlugin` instances [Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/MainWindow.cpp:157-163]().

### Viewport Rendering (Atom Integration)
The animation viewport in EMStudio uses a specialized Atom-based renderer, `AnimViewportRenderer`. This renderer creates a dedicated `AZ::RPI::Scene` specifically for previewing animation assets outside of the main editor level [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.cpp:54-65](). It initializes standard feature processors like `MeshFeatureProcessorInterface`, `DirectionalLightFeatureProcessorInterface`, and `SkyBoxFeatureProcessorInterface` to provide a high-fidelity preview [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.cpp:104-126]().

Key classes for EMStudio rendering:
- `AtomRenderPlugin`: The primary plugin container for the Atom viewport, managing manipulators and command callbacks [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AtomRenderPlugin.cpp:118-130]().
- `AnimViewportWidget`: A Qt widget that hosts the Atom swapchain and manages modular camera controllers for Orbit, Look, and Follow modes [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportWidget.cpp:90-140]().
- `AnimViewportRenderer`: Manages the `AZ::RPI::Scene`, entity context, and lighting presets [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.cpp:48-101]().

**Editor Rendering Architecture**
```mermaid
classDiagram
    class AtomRenderPlugin {
        +Init()
        +ReinitRenderer()
        -m_animViewportWidget: AnimViewportWidget*
        -m_manipulatorManager: AzToolsFramework::ManipulatorManager
    }
    class AnimViewportWidget {
        +GetViewportContext()
        -m_renderer: AnimViewportRenderer
        -m_viewportUiManager: AzToolsFramework::ViewportUi::ViewportUiManager
        -SetupCameras()
    }
    class AnimViewportRenderer {
        +m_scene: AZ::RPI::ScenePtr
        +m_renderPipeline: AZ::RPI::RenderPipelinePtr
        +CreateActorEntity(actorAsset)
        +SetLightingPreset(preset)
    }
    class AnimViewportInputController {
        +HandleInput()
    }

    AtomRenderPlugin *-- AnimViewportWidget
    AnimViewportWidget *-- AnimViewportRenderer
    AnimViewportWidget ..> AnimViewportInputController : uses
```
Sources: [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AtomRenderPlugin.cpp:101-115](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportWidget.cpp:39-44](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.cpp:43-65]()

Sources: [Gems/EMotionFX/Code/EMotionFX/Tools/EMotionStudio/EMStudioSDK/Source/MainWindow.cpp:157-163](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportRenderer.cpp:43-126](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AnimViewportWidget.cpp:39-140](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Tools/EMStudio/AtomRenderPlugin.cpp:101-130]()

## Animation Graph System

The AnimGraph is a node-based state machine and blend tree system. It processes input parameters to produce a final character pose.

- **State Machines**: Control high-level logic (e.g., Idle -> Run transitions) [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:83-84]().
- **Blend Trees**: Perform low-level sampling and mixing of motions.
- **Parameters**: Values (Float, Bool, etc.) that drive graph logic, created via `ParameterFactory` [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:28]().
- **Events**: The `EMotionFXEventHandler` dispatches animation events (like footfalls) from the graph to the O3DE `ActorNotificationBus`. Events are queued and flushed on the main thread [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:104-163]().

Sources: [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:28](), [Gems/EMotionFX/Code/Source/Integration/System/SystemComponent.cpp:83-163]()

## Debugging and Visualization

EMotionFX provides extensive debug drawing capabilities through the `AZ::Render::AtomActorDebugDraw` utility. This class uses the `AZ::RPI::AuxGeomFeatureProcessorInterface` to render overlays directly into the Atom scene [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:31-36]().

### Visualization Features
| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Skeleton** | `RenderSkeleton` using line segments between joints. | [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:241-260]() |
| **AABB** | `RenderAABB` for Static, Node, or Mesh-based bounds. | [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:145-152]() |
| **Normals/Tangents** | `RenderNormals` and `RenderTangents` using pre-calculated vertex data. | [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:333-350]() |
| **Physics/Ragdoll** | `CharacterPhysicsDebugDraw` for collider and joint limit visualization. | [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:39-65]() |
| **Trajectory** | `RenderTrajectoryPath` for motion extraction visualization. | [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:455-470]() |

### Implementation Detail: Joint Transforms
To visualize joints or colliders, the system retrieves transforms from the `EMotionFX::Pose` and converts them to O3DE world space:
1. Retrieve model space transform from `instance->GetTransformData()->GetCurrentPose()->GetModelSpaceTransform(nodeIndex)` [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:60-61]().
2. Multiply by actor world transform: `instance->GetWorldSpaceTransform()` [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:62]().
3. Convert to O3DE format via `ToAZTransform()` [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:62]().

Sources: [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.cpp:39-113](), [Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorDebugDraw.h:68-114]()

---

# Page: ScriptCanvas Visual Scripting

# ScriptCanvas Visual Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/AzCore/Script/ScriptContext.cpp
- Code/Framework/AzCore/AzCore/Script/ScriptContextAttributes.h
- Code/Framework/AzManipulatorTestFramework/Include/AzManipulatorTestFramework/AzManipulatorTestFrameworkTestHelpers.h
- Code/Framework/AzManipulatorTestFramework/Include/AzManipulatorTestFramework/DirectManipulatorViewportInteraction.h
- Code/Framework/AzManipulatorTestFramework/Include/AzManipulatorTestFramework/IndirectManipulatorViewportInteraction.h
- Code/Framework/AzManipulatorTestFramework/Source/IndirectManipulatorViewportInteraction.cpp
- Code/Tools/AssetProcessor/native/FileServer/fileServer.cpp
- Gems/FastNoise/Code/CMakeLists.txt
- Gems/GradientSignal/Code/CMakeLists.txt
- Gems/GradientSignal/Code/gradientsignal_editor_tests_files.cmake
- Gems/GraphCanvas/Code/Source/Components/StylingComponent.cpp
- Gems/GraphCanvas/Code/StaticLib/GraphCanvas/Styling/PseudoElement.cpp
- Gems/GraphCanvas/Code/StaticLib/GraphCanvas/Styling/SelectorImplementations.cpp
- Gems/GraphCanvas/Code/StaticLib/GraphCanvas/Styling/StyleManager.cpp
- Gems/GraphModel/Code/Include/GraphModel/GraphModelBus.h
- Gems/GraphModel/Code/Include/GraphModel/Integration/GraphCanvasMetadata.h
- Gems/GraphModel/Code/Include/GraphModel/Integration/GraphController.h
- Gems/GraphModel/Code/Include/GraphModel/Integration/Helpers.h
- Gems/GraphModel/Code/Include/GraphModel/Integration/NodePalette/StandardNodePaletteItem.h
- Gems/GraphModel/Code/Include/GraphModel/Model/Common.h
- Gems/GraphModel/Code/Include/GraphModel/Model/DataType.h
- Gems/GraphModel/Code/Include/GraphModel/Model/Graph.h
- Gems/GraphModel/Code/Include/GraphModel/Model/GraphContext.h
- Gems/GraphModel/Code/Include/GraphModel/Model/GraphElement.h
- Gems/GraphModel/Code/Include/GraphModel/Model/Node.h
- Gems/GraphModel/Code/Include/GraphModel/Model/Slot.h
- Gems/GraphModel/Code/Source/GraphModelSystemComponent.cpp
- Gems/GraphModel/Code/Source/Integration/GraphCanvasMetadata.cpp
- Gems/GraphModel/Code/Source/Integration/GraphController.cpp
- Gems/GraphModel/Code/Source/Model/Connection.cpp
- Gems/GraphModel/Code/Source/Model/DataType.cpp
- Gems/GraphModel/Code/Source/Model/Graph.cpp
- Gems/GraphModel/Code/Source/Model/GraphContext.cpp
- Gems/GraphModel/Code/Source/Model/GraphElement.cpp
- Gems/GraphModel/Code/Source/Model/Node.cpp
- Gems/GraphModel/Code/Source/Model/Slot.cpp
- Gems/ImGui/Code/CMakeLists.txt
- Gems/LandscapeCanvas/Code/Source/Editor/Core/GraphContext.cpp
- Gems/LandscapeCanvas/Code/Source/Editor/Core/GraphContext.h
- Gems/LmbrCentral/Code/CMakeLists.txt
- Gems/LmbrCentral/Code/Tests/EditorPolygonPrismShapeComponentTests.cpp
- Gems/LmbrCentral/Code/Tests/LmbrCentralEditorTest.cpp
- Gems/LmbrCentral/Code/Tests/lmbrcentral_mocks_files.cmake
- Gems/LyShine/Code/CMakeLists.txt
- Gems/LyShine/Code/Editor/Animation/UiAnimViewUndo.cpp
- Gems/LyShine/Code/Editor/Animation/UiAnimViewUndo.h
- Gems/LyShineExamples/Code/CMakeLists.txt
- Gems/ScriptCanvas/Assets/RescanDCO.txt
- Gems/ScriptCanvas/Assets/TranslationAssets/EBus/Senders/TransformBus.names
- Gems/ScriptCanvas/Code/Asset/EditorAssetConversionBus.h
- Gems/ScriptCanvas/Code/Asset/EditorAssetSystemComponent.cpp
- Gems/ScriptCanvas/Code/Asset/EditorAssetSystemComponent.h
- Gems/ScriptCanvas/Code/Builder/ScriptCanvasBuilder.cpp
- Gems/ScriptCanvas/Code/Builder/ScriptCanvasBuilder.h
- Gems/ScriptCanvas/Code/Builder/ScriptCanvasBuilderComponent.cpp
- Gems/ScriptCanvas/Code/Builder/ScriptCanvasBuilderWorker.cpp
- Gems/ScriptCanvas/Code/Builder/ScriptCanvasBuilderWorker.h
- Gems/ScriptCanvas/Code/Builder/ScriptCanvasBuilderWorkerUtility.cpp
- Gems/ScriptCanvas/Code/CMakeLists.txt
- Gems/ScriptCanvas/Code/Editor/Assets/ScriptCanvasFileHandling.cpp
- Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp
- Gems/ScriptCanvas/Code/Editor/Components/EditorScriptCanvasComponent.cpp
- Gems/ScriptCanvas/Code/Editor/Components/EditorUtils.cpp
- Gems/ScriptCanvas/Code/Editor/Components/GraphUpgrade.cpp
- Gems/ScriptCanvas/Code/Editor/Framework/Configuration.cpp
- Gems/ScriptCanvas/Code/Editor/Framework/ScriptCanvasGraphUtilities.h
- Gems/ScriptCanvas/Code/Editor/Framework/ScriptCanvasGraphUtilities.inl
- Gems/ScriptCanvas/Code/Editor/Framework/ScriptCanvasTraceUtilities.h
- Gems/ScriptCanvas/Code/Editor/GraphCanvas/Components/NodeDescriptors/EBusHandlerEventNodeDescriptorComponent.cpp
- Gems/ScriptCanvas/Code/Editor/GraphCanvas/Components/NodeDescriptors/EBusHandlerNodeDescriptorComponent.cpp
- Gems/ScriptCanvas/Code/Editor/GraphCanvas/Components/NodeDescriptors/ScriptEventReceiverEventNodeDescriptorComponent.cpp
- Gems/ScriptCanvas/Code/Editor/GraphCanvas/Components/NodeDescriptors/ScriptEventReceiverNodeDescriptorComponent.cpp
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Assets/ScriptCanvasFileHandling.h
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Bus/EditorScriptCanvasBus.h
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Bus/RequestBus.h
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/EditorGraph.h
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/EditorScriptCanvasComponent.h
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/EditorScriptCanvasComponentSerializer.cpp
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/EditorUtils.h
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/GraphUpgrade.h
- Gems/ScriptCanvas/Code/Editor/Nodes/NodeCreateUtils.cpp
- Gems/ScriptCanvas/Code/Editor/Nodes/NodeCreateUtils.h
- Gems/ScriptCanvas/Code/Editor/Nodes/NodeDisplayUtils.cpp
- Gems/ScriptCanvas/Code/Editor/Nodes/NodeDisplayUtils.h
- Gems/ScriptCanvas/Code/Editor/ReflectComponent.cpp
- Gems/ScriptCanvas/Code/Editor/SystemComponent.cpp
- Gems/ScriptCanvas/Code/Editor/SystemComponent.h
- Gems/ScriptCanvas/Code/Editor/Translation/TranslationHelper.cpp
- Gems/ScriptCanvas/Code/Editor/Translation/TranslationHelper.h
- Gems/ScriptCanvas/Code/Editor/View/Widgets/GraphTabBar.cpp
- Gems/ScriptCanvas/Code/Editor/View/Widgets/GraphTabBar.h
- Gems/ScriptCanvas/Code/Editor/View/Widgets/LoggingPanel/LoggingDataAggregator.cpp
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/EBusNodePaletteTreeItemTypes.cpp
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/EBusNodePaletteTreeItemTypes.h
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/GeneralNodePaletteTreeItemTypes.cpp
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/GeneralNodePaletteTreeItemTypes.h
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/NodePaletteModel.cpp
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/NodePaletteModel.h
- Gems/ScriptCanvas/Code/Editor/View/Widgets/ScriptCanvasNodePaletteDockWidget.cpp
- Gems/ScriptCanvas/Code/Editor/View/Widgets/ScriptCanvasNodePaletteDockWidget.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Controller.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Controller.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/FileSaver.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/FileSaver.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Model.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Model.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/ModelTraits.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Scanner.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Scanner.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/VersionExplorerLog.cpp
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/VersionExplorerLog.h
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/View.ui
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Asset/RuntimeAsset.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Asset/RuntimeAsset.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Asset/RuntimeAssetHandler.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Asset/SubgraphInterfaceAssetHandler.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasAutoGenRegistry.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasAutoGenRegistry.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasDataRegistry_Header.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasDataRegistry_Source.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasFunctionRegistry_Header.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasGrammarRegistry_Header.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasGrammarRegistry_Source.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasNodeableRegistry_Header.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/AutoGen/ScriptCanvasNodeableRegistry_Source.jinja
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Core.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Core.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Graph.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Graph.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/GraphBus.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/GraphSerialization.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/GraphSerialization.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/MethodConfiguration.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/NamedId.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Nodeable.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/SlotConfigurationDefaults.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/ExecutionContext.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/ExecutionState.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/Interpreted/ExecutionInterpretedAPI.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/Interpreted/ExecutionStateInterpreted.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/Interpreted/ExecutionStateInterpretedPerActivation.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/RuntimeComponent.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/RuntimeComponent.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/ParsingUtilities.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/ParsingUtilities.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/PrimitivesDeclarations.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/PrimitivesDeclarations.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/PrimitivesExecution.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/PrimitivesExecution.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Core/FunctionDefinitionNode.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Core/FunctionDefinitionNode.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Core/Nodeling.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Math/MathGenerics.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Results/ErrorText.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Translation/GraphToLua.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Translation/GraphToLua.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Utils/BehaviorContextUtils.cpp
- Gems/ScriptCanvas/Code/Source/ScriptCanvasCommonGem.cpp
- Gems/ScriptCanvas/Code/Source/SystemComponent.cpp
- Gems/ScriptCanvas/Code/Tools/TranslationGeneration.cpp
- Gems/ScriptCanvas/Code/Tools/TranslationGeneration.h
- Gems/ScriptCanvas/Code/scriptcanvasgem_common_files.cmake
- Gems/ScriptCanvas/Code/scriptcanvasgem_editor_files.cmake
- Gems/ScriptCanvas/Code/scriptcanvasgem_headers.cmake
- Gems/ScriptCanvasPhysics/Code/CMakeLists.txt
- Gems/ScriptCanvasPhysics/Code/Source/ScriptCanvasPhysicsSystemComponent.cpp
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_CompactNodeChain.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_EntityIdInputForOnGraphStart.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_FixBoundMultipleResults.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_GlobalMethodsCheckedOperation.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_GlobalMultipleReturnResults.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_GlobalMultipleReturnResultsByValue.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_IsOneFunction.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_IsZeroFunction.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_MultipleOut.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_MultipleReturnResultsByValue.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_MultipleReturnSameTypeResults.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_UseBehaviorContextClassConstant.scriptcanvas
- Gems/ScriptCanvasTesting/Assets/ScriptCanvas/UnitTests/LY_SC_UnitTest_UserBranchSanityCheck.scriptcanvas
- Gems/ScriptCanvasTesting/Code/Source/Framework/ScriptCanvasTestFixture.h
- Gems/ScriptCanvasTesting/Code/Source/Framework/ScriptCanvasTestNodes.cpp
- Gems/ScriptCanvasTesting/Code/Source/Framework/ScriptCanvasTestNodes.h
- Gems/ScriptCanvasTesting/Code/Source/Nodes/BehaviorContextObjectTestNode.h
- Gems/ScriptCanvasTesting/Code/Source/ScriptCanvasTestBus.cpp
- Gems/ScriptCanvasTesting/Code/Source/ScriptCanvasTestBus.h
- Gems/ScriptCanvasTesting/Code/Source/ScriptCanvasTestingEditorModule.cpp
- Gems/ScriptCanvasTesting/Code/Source/ScriptCanvasTestingSystemComponent.cpp
- Gems/ScriptCanvasTesting/Code/Tests/ScriptCanvas_RuntimeInterpreted.cpp
- Gems/ScriptCanvasTesting/Code/Tests/ScriptCanvas_Slots.cpp
- Gems/ScriptCanvasTesting/Code/scriptcanvastestingeditor_tests_files.cmake
- Gems/StartingPointCamera/Code/CMakeLists.txt
- Gems/StartingPointInput/Code/CMakeLists.txt
- Gems/StartingPointInput/Code/Source/StartingPointInputGem.cpp
- Gems/SurfaceData/Code/CMakeLists.txt
- Gems/Vegetation/Code/CMakeLists.txt

</details>



ScriptCanvas is O3DE's visual scripting system, enabling developers and technical designers to author game logic, component interactions, and event flows using a node-based graph editor. This page covers the architectural foundations of ScriptCanvas, including its graph editor interface, abstract code model (ACM), runtime execution pathways, asset builder translation logic, and the upgrade tool framework.

## Graph Editor

The ScriptCanvas editor provides an interactive visual authoring environment built on top of the Graph Canvas framework. It manages node layout, pin wiring, property modifications, and multi-graph tabs.

The central container for the ScriptCanvas editor application is `ScriptCanvasEditor::MainWindow`, which coordinates docking widgets, toolbars, and view management [Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.h:93-93]().

### Key UI Components and Architectural Classes

*   **Graph Tab Bar**: Managed by `ScriptCanvasEditor::MainWindow` [Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.cpp:46-46](), allowing users to navigate active graphs. Each open graph corresponds to an instance of `EditorGraph` [Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp:107-107]().
*   **Node Palette**: The `ScriptCanvasNodePaletteDockWidget` exposes available nodes [Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.cpp:43-43](). Data is supplied via `NodePaletteModel` [Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/NodePaletteModel.cpp:1-1](), integrating specialized node categories such as EBus handlers, Script Events, and variables [Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp:69-73]().
*   **Property Grid & Variables**: The `PropertyGrid` [Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.cpp:44-44]() and `VariableDockWidget` [Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.cpp:53-53]() handle introspection and graph-scoped variable definition.
*   **Graph Data Model**: Editable graphs extend `ScriptCanvas::Graph` via `ScriptCanvasEditor::EditorGraph` [Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/EditorGraph.h:33-33](), storing layout metadata within `m_graphCanvasSaveData` [Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp:109-114]() and utilizing `GraphVersionConverter` for schema migrations [Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp:120-144]().

#### Graph Editor UI Structure (Natural Language to Code Entity Space)

```mermaid
graph TD
    UI["Editor Application Shell"] --> MainWindow["ScriptCanvasEditor::MainWindow"]
    MainWindow --> CentralWidget["GraphCanvas::GraphCanvasEditorCentralWidget"]
    MainWindow --> NodePalette["ScriptCanvasNodePaletteDockWidget"]
    MainWindow --> PropertyGrid["PropertyGrid"]
    MainWindow --> GraphTabs["GraphTabBar"]
    MainWindow --> VariablePanel["VariableDockWidget"]

    NodePalette --> PaletteModel["NodePaletteModel"]
    GraphTabs --> EdGraph["ScriptCanvasEditor::EditorGraph"]
    
    subgraph "Graph Canvas Framework Integration"
        CentralWidget --> SceneBus["GraphCanvas::SceneRequestBus"]
        CentralWidget --> NodeBus["GraphCanvas::NodeRequestBus"]
    end

    subgraph "ScriptCanvas Editor Model"
        EdGraph --> VarManager["GraphVariableManagerComponent"]
    end
```
Sources:
- Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.cpp:43-55
- Gems/ScriptCanvas/Code/Editor/View/Windows/MainWindow.h:93-207
- Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp:107-118
- Gems/ScriptCanvas/Code/Editor/Components/EditorGraph.cpp:32-33
- Gems/ScriptCanvas/Code/Editor/Include/ScriptCanvas/Components/EditorGraph.h:33-33
- Gems/ScriptCanvas/Code/Editor/View/Widgets/NodePalette/NodePaletteModel.cpp:1-1

## Abstract Code Model

The Abstract Code Model (ACM) bridges the visual graph representation and the executable runtime logic. It parses raw graph source configurations into a structured AST-like execution model.

The core parser resides in `ScriptCanvas::Grammar::AbstractCodeModel` [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:126-131](), which takes a `Source` description and builds execution trees, event structures, and variable bindings during its `Parse()` invocation [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:130-130]().

### Parsing Stages

1.  **Execution Tree Construction**: Populates `m_functions` with execution paths [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:144-151](), anchoring entry points via nodes like `FunctionDefinitionNode` [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:103-104]().
2.  **EBus Binding**: Resolves event handlers and listener registrations into `m_ebusHandlingByNode` [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:157-163]().
3.  **Nodeable and Variable Management**: Maps modular logic units (`m_nodeablesByNode`) [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:173-180]() and tracks variable write scopes via `m_variableWriteHandlingBySlot` [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:182-191]().

#### Abstract Code Model Construction

```mermaid
graph TD
    Source["ScriptCanvas::Source"] --> Parse["AbstractCodeModel::Parse()"]
    Parse --> ExecTree["ExecutionTree Construction"]
    Parse --> EBusHandle["EBus Handling"]
    Parse --> VarHandle["Variable Write Handling"]
    
    ExecTree --> FuncDef["Nodes::Core::FunctionDefinitionNode"]
    EBusHandle --> EBusHandler["ScriptCanvas::EBusHandler"]
    VarHandle --> VarWrite["VariableWriteHandling"]

    subgraph "AbstractCodeModel State"
        Parse -- "Populates" --> MFunctions["m_functions"]
        Parse -- "Populates" --> MEBus["m_ebusHandlingByNode"]
        Parse -- "Populates" --> MVar["m_variableWriteHandlingBySlot"]
    end
```
Sources:
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:126-193
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Grammar/AbstractCodeModel.cpp:103-106

## Runtime Execution

ScriptCanvas graphs execute within the engine using compiled runtime assets or interpreted execution paths.

*   **Editor Component**: `EditorScriptCanvasComponent` manages the graph source asset configuration within the editor entity context [Gems/ScriptCanvas/Code/Editor/Components/EditorScriptCanvasComponent.cpp:38-46]().
*   **Game Entity Build**: During game entity generation (`BuildGameEntity`), the component compiles the latest source and attaches a `ScriptCanvas::RuntimeComponent` populated with runtime data overrides [Gems/ScriptCanvas/Code/Editor/Components/EditorScriptCanvasComponent.cpp:88-105]().
*   **Interpreted Execution**: For rapid iteration and automated testing, `ExecutionInterpretedAPI` executes graphs directly from the ACM without a full binary compilation step [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/Interpreted/ExecutionInterpretedAPI.cpp:1-1](). This infrastructure powers comprehensive unit tests covering EBus event dispatching [Gems/ScriptCanvasTesting/Code/Tests/ScriptCanvas_RuntimeInterpreted.cpp:127-155]() and math node operations [Gems/ScriptCanvasTesting/Code/Tests/ScriptCanvas_RuntimeInterpreted.cpp:187-249]().

Sources:
- Gems/ScriptCanvas/Code/Editor/Components/EditorScriptCanvasComponent.cpp:88-105
- Gems/ScriptCanvasTesting/Code/Tests/ScriptCanvas_RuntimeInterpreted.cpp:127-249
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Execution/Interpreted/ExecutionInterpretedAPI.cpp:1-1

## Asset Builder

The ScriptCanvas Asset Builder transforms source `.scriptcanvas` files into optimized binary or text runtime assets.

1.  **Dependency Discovery**: `LoadEditorAssetTree` resolves subgraphs and dependent asset references recursively [Gems/ScriptCanvas/Code/Editor/Assets/ScriptCanvasFileHandling.cpp:116-124](), identifying dependencies such as `SubgraphInterfaceAsset` [Gems/ScriptCanvas/Code/Editor/Assets/ScriptCanvasFileHandling.cpp:161-167]().
2.  **Compilation**: `EditorScriptCanvasComponent` calls `m_configuration.CompileLatest()` to produce the final runtime package [Gems/ScriptCanvas/Code/Editor/Components/EditorScriptCanvasComponent.cpp:95-99]().
3.  **Serialization Debugging**: Developers can toggle runtime asset serialization as plain text using the console variable `g_saveRuntimeAssetsAsPlainTextForDebug` [Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Core.cpp:23-24]().

Sources:
- Gems/ScriptCanvas/Code/Editor/Assets/ScriptCanvasFileHandling.cpp:116-167
- Gems/ScriptCanvas/Code/Editor/Components/EditorScriptCanvasComponent.cpp:95-99
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Core/Core.cpp:23-24

## Upgrade Tool

The ScriptCanvas Upgrade Tool (Version Explorer) automates the migration of legacy or out-of-date graphs when node grammars or runtime specifications change.

*   **Scanning**: `Controller::OnButtonPressScan` inspects assets against a `ScanConfiguration` filter to identify graphs requiring updates [Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Controller.cpp:113-139]().
*   **Modification Coordination**: The `Modifier` class orchestrates dependency processing, interfacing with the Asset Processor bus (`AzFramework::AssetSystemInfoBus`) to ensure dependent assets are compiled before performing upgrades [Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.cpp:21-35](), [Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.cpp:32-33](), [Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.cpp:99-117]().
*   **Graph Migration**: Individual graph modifications are executed via `EditorGraph::UpgradeGraph` and saved through `FileSaver` [Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Controller.cpp:159-162]() [Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/FileSaver.cpp:1-20]().

#### Upgrade Tool Workflow (Natural Language to Code Entity Space)

```mermaid
graph LR
    subgraph "Natural Language Space"
        Start["Start Graph Upgrade"] --> Find["Scan Outdated Graphs"]
        Find --> WaitDeps["Wait For Asset Processor Dependencies"]
        WaitDeps --> Modify["Upgrade Graph Grammar & Nodes"]
        Modify --> Save["Save Migrated Asset File"]
    end

    subgraph "Code Entity Space"
        Start --> Controller["ScriptCanvasEditor::VersionExplorer::Controller"]
        Controller --> Scanner["ScriptCanvasEditor::VersionExplorer::Scanner"]
        Scanner --> Modifier["ScriptCanvasEditor::VersionExplorer::Modifier"]
        Modifier --> APBus["AzFramework::AssetSystemInfoBus"]
        Modifier --> EditorGraph["ScriptCanvasEditor::EditorGraph::UpgradeGraph"]
        EditorGraph --> FileSaver["ScriptCanvasEditor::VersionExplorer::FileSaver"]
    end
```
Sources:
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Controller.cpp:113-162
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.cpp:21-117
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/Modifier.cpp:32-33
- Gems/ScriptCanvas/Code/Editor/View/Windows/Tools/UpgradeTool/FileSaver.cpp:1-20

---

# Page: Terrain and Environment Systems

# Terrain and Environment Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzFramework/AzFramework/Physics/HeightfieldProviderBus.h
- Code/Framework/AzFramework/AzFramework/Terrain/TerrainDataRequestBus.h
- Code/Framework/AzFramework/Tests/AssetProcessorConnection.cpp
- Code/Framework/AzFramework/Tests/InputTests.cpp
- Code/Framework/AzFramework/Tests/Mocks/Terrain/MockTerrainDataRequestBus.h
- Code/Framework/AzTest/AzTest/Platform/Android/AzTest_Traits_Android.h
- Code/Framework/AzTest/AzTest/Platform/Linux/AzTest_Traits_Linux.h
- Code/Framework/AzTest/AzTest/Platform/Mac/AzTest_Traits_Mac.h
- Code/Framework/AzTest/AzTest/Platform/Windows/AzTest_Traits_Windows.h
- Code/Framework/AzTest/AzTest/Platform/iOS/AzTest_Traits_iOS.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Manipulators/PaintBrushManipulator.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Manipulators/PaintBrushManipulator.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabSaveLoadHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabSaveLoadHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyFilePathCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyFilePathCtrl.h
- Gems/Atom/Feature/Common/Assets/Shaders/PostProcessing/DepthOfFieldWriteFocusDepthFromGpu.shader
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/PhysicalDeviceDescriptor.h
- Gems/Atom/RHI/Code/Tests/PipelineState.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Material/MaterialPropertyDescriptor.h
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Material/MaterialPropertyDescriptor.cpp
- Gems/AtomTressFX/Assets/Shaders/HairRenderingFillPPLL.shader
- Gems/AtomTressFX/Assets/Shaders/HairShortCutGeometryDepthAlpha.shader
- Gems/AtomTressFX/Assets/Shaders/HairShortCutGeometryShading.shader
- Gems/AtomTressFX/Assets/Shaders/HairShortCutResolveColor.shader
- Gems/AtomTressFX/Assets/Shaders/HairShortCutResolveDepth.shader
- Gems/Gestures/Code/gestures_test_files.cmake
- Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h
- Gems/GradientSignal/Code/Include/GradientSignal/Ebuses/GradientRequestBus.h
- Gems/GradientSignal/Code/Include/GradientSignal/Ebuses/ImageGradientModificationBus.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientBakerComponent.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientBakerRequestBus.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientImageCreatorRequestBus.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientImageCreatorUtils.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/PaintableImageAssetHelper.h
- Gems/GradientSignal/Code/Include/GradientSignal/PerlinImprovedNoise.h
- Gems/GradientSignal/Code/Source/Components/ImageGradientComponent.cpp
- Gems/GradientSignal/Code/Source/Editor/EditorGradientBakerComponent.cpp
- Gems/GradientSignal/Code/Source/Editor/EditorImageGradientComponent.cpp
- Gems/GradientSignal/Code/Source/Editor/EditorImageGradientComponent.h
- Gems/GradientSignal/Code/Source/Editor/EditorImageGradientComponentMode.cpp
- Gems/GradientSignal/Code/Source/Editor/EditorImageGradientComponentMode.h
- Gems/GradientSignal/Code/Source/Editor/PaintableImageAssetHelper.cpp
- Gems/GradientSignal/Code/Source/GradientSignalEditorModule.cpp
- Gems/GradientSignal/Code/Source/GradientSignalEditorModule.h
- Gems/GradientSignal/Code/Source/PerlinImprovedNoise.cpp
- Gems/GradientSignal/Code/Tests/EditorGradientSignalPreviewTests.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalBenchmarks.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalGetValuesTests.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalImageTests.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalReferencesTests.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalServicesTests.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalSurfaceTests.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalTest.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalTestFixtures.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalTestFixtures.h
- Gems/GradientSignal/Code/Tests/GradientSignalTestHelpers.cpp
- Gems/GradientSignal/Code/Tests/GradientSignalTestHelpers.h
- Gems/GradientSignal/Code/Tests/GradientSignalTestMocks.h
- Gems/GradientSignal/Code/gradientsignal_editor_files.cmake
- Gems/GradientSignal/Code/gradientsignal_files.cmake
- Gems/GradientSignal/Code/gradientsignal_shared_tests_files.cmake
- Gems/GradientSignal/Code/gradientsignal_tests_files.cmake
- Gems/Terrain/Assets/Materials/Terrain/DefaultPbrTerrain.material
- Gems/Terrain/Assets/Materials/Terrain/PbrTerrain.materialtype
- Gems/Terrain/Assets/Shaders/Terrain/TerrainCommon.azsli
- Gems/Terrain/Assets/Shaders/Terrain/TerrainDetailHelpers.azsli
- Gems/Terrain/Assets/Shaders/Terrain/TerrainMacroHelpers.azsli
- Gems/Terrain/Assets/Shaders/Terrain/TerrainPBR_ForwardPass.azsl
- Gems/Terrain/Assets/Shaders/Terrain/TerrainPBR_ForwardPass.shader
- Gems/Terrain/Assets/Shaders/Terrain/TerrainSrg.azsli
- Gems/Terrain/Assets/Shaders/Terrain/Terrain_DepthPass.azsl
- Gems/Terrain/Code/CMakeLists.txt
- Gems/Terrain/Code/Include/Terrain/Ebuses/TerrainAreaSurfaceRequestBus.h
- Gems/Terrain/Code/Mocks/Terrain/MockTerrain.h
- Gems/Terrain/Code/Mocks/Terrain/MockTerrainAreaSurfaceRequestBus.h
- Gems/Terrain/Code/Source/Components/TerrainHeightGradientListComponent.cpp
- Gems/Terrain/Code/Source/Components/TerrainHeightGradientListComponent.h
- Gems/Terrain/Code/Source/Components/TerrainLayerSpawnerComponent.cpp
- Gems/Terrain/Code/Source/Components/TerrainLayerSpawnerComponent.h
- Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.cpp
- Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.h
- Gems/Terrain/Code/Source/Components/TerrainSurfaceGradientListComponent.cpp
- Gems/Terrain/Code/Source/Components/TerrainSurfaceGradientListComponent.h
- Gems/Terrain/Code/Source/Components/TerrainWorldDebuggerComponent.cpp
- Gems/Terrain/Code/Source/Components/TerrainWorldDebuggerComponent.h
- Gems/Terrain/Code/Source/Components/TerrainWorldRendererComponent.cpp
- Gems/Terrain/Code/Source/Components/TerrainWorldRendererComponent.h
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainHeightGradientListComponent.h
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainLayerSpawnerComponent.h
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainPhysicsColliderComponent.cpp
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainPhysicsColliderComponent.h
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainSurfaceGradientListComponent.cpp
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainSurfaceGradientListComponent.h
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainWorldComponent.cpp
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainWorldDebuggerComponent.cpp
- Gems/Terrain/Code/Source/EditorComponents/EditorTerrainWorldRendererComponent.cpp
- Gems/Terrain/Code/Source/EditorTerrainModule.cpp
- Gems/Terrain/Code/Source/TerrainModule.cpp
- Gems/Terrain/Code/Source/TerrainRenderer/EditorComponents/EditorTerrainSurfaceMaterialsListComponent.cpp
- Gems/Terrain/Code/Source/TerrainRenderer/EditorComponents/EditorTerrainSurfaceMaterialsListComponent.h
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainDetailMaterialManager.cpp
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainDetailMaterialManager.h
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.cpp
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.h
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainMacroMaterialManager.cpp
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainMacroMaterialManager.h
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainMeshManager.cpp
- Gems/Terrain/Code/Source/TerrainRenderer/TerrainMeshManager.h
- Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp
- Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.h
- Gems/Terrain/Code/Source/TerrainSystem/TerrainSystemBus.h
- Gems/Terrain/Code/Tests/LayerSpawnerTests.cpp
- Gems/Terrain/Code/Tests/SurfaceMaterialsListTest.cpp
- Gems/Terrain/Code/Tests/TerrainHeightGradientListTests.cpp
- Gems/Terrain/Code/Tests/TerrainMacroMaterialTests.cpp
- Gems/Terrain/Code/Tests/TerrainPhysicsColliderTests.cpp
- Gems/Terrain/Code/Tests/TerrainSurfaceGradientListTests.cpp
- Gems/Terrain/Code/Tests/TerrainSystemBenchmarks.cpp
- Gems/Terrain/Code/Tests/TerrainSystemSettingsTests.cpp
- Gems/Terrain/Code/Tests/TerrainSystemTest.cpp
- Gems/Terrain/Code/Tests/TerrainTestFixtures.cpp
- Gems/Terrain/Code/Tests/TerrainTestFixtures.h
- Gems/Terrain/Code/Tests/TerrainWorldComponentTests.cpp
- Gems/Terrain/Code/Tests/TerrainWorldRendererComponentTests.cpp
- Gems/Terrain/Code/terrain_editor_shared_files.cmake
- Gems/Terrain/Code/terrain_files.cmake
- Gems/Terrain/Code/terrain_mocks_files.cmake
- Gems/Terrain/Code/terrain_tests_files.cmake
- Templates/ScriptCanvasNode/Template/${Name}_files.cmake
- Templates/ScriptCanvasNode/Template/CMakeLists.txt
- Templates/ScriptCanvasNode/Template/Include/${Name}.h
- Templates/ScriptCanvasNode/Template/README.md
- Templates/ScriptCanvasNode/Template/Source/${Name}.ScriptCanvasNodeable.xml
- Templates/ScriptCanvasNode/Template/Source/${Name}.cpp
- Templates/ScriptCanvasNode/preview.png
- Templates/ScriptCanvasNode/template.json

</details>



The Terrain and Environment systems in O3DE provide a high-performance framework for representing, simulating, and rendering large-scale outdoor landscapes. The system is built around a provider-consumer architecture where various components (Gradients, Shapes, and Images) contribute data to a centralized `TerrainSystem` [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:40-112](), which then feeds specialized consumers like the `TerrainPhysicsColliderComponent` [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.h:64-78]() and the `TerrainFeatureProcessor` [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.h:35-45]() for rendering.

---

## 1. Core Architecture and Data Flow

The Terrain system operates on a decentralized model. Instead of a single monolithic heightmap, the terrain is composed of multiple areas registered with the `TerrainSystem`.

### Implementation Details
- **TerrainSystem**: Acts as the central hub, managing registered areas and handling queries for height, normals, and surface data via `AzFramework::Terrain::TerrainDataRequestBus` [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:40-112]().
- **Area Management**: Areas are registered via `Terrain::TerrainSpawnerRequestBus`. The system uses `TerrainLayerPriorityComparator` to determine which data takes precedence when multiple areas overlap based on layer and priority values [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:28-55]().
- **Threading**: Queries can be executed asynchronously using the global `JobManager`. The system maintains an `m_activeTerrainJobContexts` list to track and cancel jobs during deactivation [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:69-72](), [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:118-124]().
- **Z-Clamping**: The system provides utility functions to clamp coordinates to the terrain grid and manage height bounds via `ClampZBoundsToHeightBounds` [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:176-179]().

### System Interaction Diagram
This diagram maps natural language space queries to the exact code entities responsible for fulfilling them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["QueryHeightAtCoordinates"]
        TerrainSettings["ConfigureTerrainBounds"]
    end

    subgraph "CodeEntitySpace"
        RequestBus["AzFramework::Terrain::TerrainDataRequestBus"]
        TSystem["Terrain::TerrainSystem"]
        AreaMap["m_registeredAreas"]
        SpawnerBus["Terrain::TerrainSpawnerRequestBus"]
        PriorityComp["Terrain::TerrainLayerPriorityComparator"]
    end

    UserQuery --> RequestBus
    RequestBus --> TSystem
    TSystem --> AreaMap
    TerrainSettings --> TSystem
    AreaMap -.->|SortedBy| PriorityComp
    AreaMap -.->|EnumeratesHandlers| SpawnerBus
```

Sources: [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.h:34-43](), [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:28-55](), [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:82-112]()

---

## 2. Terrain Rendering (Atom Integration)

Terrain rendering is handled by the `TerrainFeatureProcessor`, which integrates with the Atom RPI (Render Pipeline Interface). It manages the complexity of LODs, materials, and clipmaps.

### Key Classes and Functions
- **TerrainFeatureProcessor**: Manages the lifecycle of terrain rendering resources and coordinates sub-managers. It listens for terrain data changes via `AzFramework::Terrain::TerrainDataNotificationBus` [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.cpp:48-74]().
- **TerrainMeshManager**: Responsible for generating and updating terrain geometry. It handles sector-based culling and LOD management, including support for ray tracing via `RayTracingFeatureProcessorInterface` if available [Gems/Terrain/Code/Source/TerrainRenderer/TerrainMeshManager.cpp:73-93]().
- **Clipmap Management**: The `TerrainClipmapManager` handles high-resolution texture streaming for macro and detail materials, controlled by `o_useClipmap` shader options [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.h:62](), [Gems/Terrain/Assets/Shaders/Terrain/TerrainPBR_ForwardPass.azsl:130-136]().

### Rendering Data Flow
1. **Initialize**: `TerrainFeatureProcessor::Initialize` loads the default PBR terrain material and sets up the `TerrainMeshManager` [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.cpp:56-74]().
2. **SRG Creation**: `PrepareMaterialData` creates the `TerrainSrg` Shader Resource Group used to pass terrain-specific data (height bounds and material indices) to the GPU [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.cpp:159-181]().
3. **Vertex Processing**: The `TerrainPBR_MainPassVS` shader function calculates world positions using `SceneSrg::m_terrainWorldData` and `ObjectSrg::m_patchData` [Gems/Terrain/Assets/Shaders/Terrain/TerrainPBR_ForwardPass.azsl:43-53]().
4. **Surface Gathering**: The pixel shader gathers surface data from clipmaps (`GatherSurfaceDataFromClipmaps`) or material managers (`GatherSurfaceDataFromMaterials`) depending on distance and configuration [Gems/Terrain/Assets/Shaders/Terrain/TerrainPBR_ForwardPass.azsl:55-108]().

Sources: [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.cpp:9-30](), [Gems/Terrain/Code/Source/TerrainRenderer/TerrainMeshManager.cpp:88-92](), [Gems/Terrain/Assets/Shaders/Terrain/TerrainPBR_ForwardPass.azsl:1-53]()

---

## 3. Terrain Physics

The `TerrainPhysicsColliderComponent` bridges the terrain system with the physics engine by providing heightfield data.

### Implementation
- **Heightfield Provider**: Implements `Physics::HeightfieldProviderRequestsBus` to provide height and material data to the physics system [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.h:66]().
- **Surface Mapping**: Maps `SurfaceData` tags to `Physics::MaterialAsset` via `TerrainPhysicsSurfaceMaterialMapping` [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.cpp:62-72]().
- **Dirty Regions**: When terrain data changes, the component calculates the affected region and notifies physics listeners via `NotifyListenersOfHeightfieldDataChange` [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.cpp:153-174]().

### Physics Integration Diagram
This diagram maps high-level physics requirements to the underlying code entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PhysicsQuery["QueryPhysicsHeightfield"]
        SurfaceMappingRequest["MapSurfaceTagToMaterial"]
    end

    subgraph "CodeEntitySpace"
        PProvider["Physics::HeightfieldProviderRequestsBus"]
        TPCC["Terrain::TerrainPhysicsColliderComponent"]
        Config["Terrain::TerrainPhysicsColliderConfig"]
        Lookup["m_surfaceTagToMaterialIndexLookup"]
        TNotify["AzFramework::Terrain::TerrainDataNotificationBus"]
    end

    PhysicsQuery --> PProvider
    SurfaceMappingRequest --> Config
    TNotify -->|OnTerrainDataChanged| TPCC
    TPCC --> PProvider
    Config --> Lookup
    TPCC -->|QueryLookup| Lookup
```

Sources: [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.h:64-78](), [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.cpp:135-151](), [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.cpp:159-170]()

---

## 4. Gradient Signal and Image Components

The `ImageGradientComponent` allows using images as a source for terrain height or vegetation placement.

### Data Handling
- **Image Sampling**: Supports `Point`, `Bilinear`, and `Bicubic` sampling methods [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h:63-69]().
- **Channel Selection**: Can extract data from Red, Green, Blue, Alpha, or a specialized "Terrarium" format (raw elevation in meters) [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h:42-53]().
- **Asset Migration**: Includes a custom JSON serializer (`JsonImageGradientConfigSerializer`) to handle legacy `.gradimage` formats and migrate them to Atom `StreamingImageAsset` [Gems/GradientSignal/Code/Source/Components/ImageGradientComponent.cpp:24-63]().
- **Baking**: The `BakeImageJob` allows baking complex gradient signals back into image files (TGA, EXR) for performance or external editing [Gems/GradientSignal/Code/Source/Editor/EditorGradientBakerComponent.cpp:23-61]().

### Key Functions
- `GetValue`: Queries the image at a specific world position, applying tiling and transformations [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h:147]().
- `OnAssetReady`: Triggered when the `StreamingImageAsset` is loaded, allowing the component to cache pixel data for CPU-side queries [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h:151]().
- `DoesFormatSupportTerrarium`: Helper to validate if an image format can support the Terrarium elevation format [Gems/GradientSignal/Code/Source/Components/ImageGradientComponent.cpp:137-146]().

### Image Gradient Component Data Flow

```mermaid
graph TD
    Config[ImageGradientConfig] -->|m_imageAsset| StreamingImageAsset[AZ::RPI::StreamingImageAsset]
    Config -->|m_tiling, m_channelToUse, m_mipIndex, m_samplingType| ImageGradientComponent[ImageGradientComponent]
    StreamingImageAsset -->|OnAssetReady| ImageGradientComponent
    ImageGradientComponent -->|GetValue| SampledValue[float]
    ImageGradientComponent -->|JsonImageGradientConfigSerializer| LegacyMigration[LegacyAssetMigration]
    LegacyMigration --> StreamingImageAsset
    ImageGradientComponent -->|BakeImageJob| OutputImageFile[TGA/EXR]
```

Sources: [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h:71-111](), [Gems/GradientSignal/Code/Source/Components/ImageGradientComponent.cpp:71-104](), [Gems/GradientSignal/Code/Source/Editor/EditorGradientBakerComponent.cpp:44-61]()

---

## 5. Summary of Component Roles

| Component | Role | Key File |
| :--- | :--- | :--- |
| `TerrainSystem` | Central coordinator for all terrain data queries and area registration. | [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.h]() |
| `TerrainFeatureProcessor` | RPI integration for terrain rendering, material management, and clipmaps. | [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.h]() |
| `TerrainPhysicsColliderComponent` | Generates heightfields for the physics engine and maps surfaces to physics materials. | [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.h]() |
| `ImageGradientComponent` | Converts image pixel data into gradient signals for height or vegetation. | [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h]() |
| `TerrainMeshManager` | Manages GPU buffers, sector culling, and LODs for terrain geometry. | [Gems/Terrain/Code/Source/TerrainRenderer/TerrainMeshManager.h]() |

Sources: [Gems/Terrain/Code/Source/TerrainSystem/TerrainSystem.cpp:57-72](), [Gems/Terrain/Code/Source/TerrainRenderer/TerrainFeatureProcessor.cpp:48-54](), [Gems/Terrain/Code/Source/Components/TerrainPhysicsColliderComponent.cpp:88-111](), [Gems/GradientSignal/Code/Include/GradientSignal/Components/ImageGradientComponent.h:1-154](), [Gems/Terrain/Code/Source/TerrainRenderer/TerrainMeshManager.h:1-184]()

---

# Page: Atom Tools Framework

# Atom Tools Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzQtComponents/AzQtComponents/Application/AzQtApplication.cpp
- Code/Framework/AzQtComponents/AzQtComponents/Application/AzQtApplication.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Logger/TraceLogger.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Logger/TraceLogger.h
- Gems/Atom/RPI/Code/CMakeLists.txt
- Gems/Atom/RPI/Code/Include/Atom/RPI.Edit/Material/MaterialPropertyId.h
- Gems/Atom/RPI/Code/Source/RPI.Edit/Material/MaterialPropertyId.cpp
- Gems/Atom/RPI/Code/Tests/Common/RPITestFixture.h
- Gems/Atom/RPI/Code/Tests/Material/MaterialPropertyIdTests.cpp
- Gems/Atom/RPI/Code/Tests/Material/MaterialVersionUpdateTests.cpp
- Gems/Atom/RPI/Code/atom_rpi_tests_files.cmake
- Gems/Atom/Tools/AtomToolsFramework/Code/CMakeLists.txt
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Application/AtomToolsApplication.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/AssetBrowser/AtomToolsAssetBrowser.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentApplication.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentInspector.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentMainWindow.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentSystem.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentSystemRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/AssetStatusReporter.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/AssetStatusReporterState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/AssetStatusReporterSystem.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/AssetStatusReporterSystemRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/GraphCompiler.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/GraphDocument.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/GraphUtil.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/SettingsDialog/SettingsDialog.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/Util.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Window/AtomToolsMainWindow.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Window/AtomToolsMainWindowRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/AssetBrowser/AtomToolsAssetBrowser.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/AssetBrowser/AtomToolsAssetBrowser.qrc
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/AssetBrowser/AtomToolsAssetBrowser.ui
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/AssetBrowser/AtomToolsAssetBrowserInteractions.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/AssetBrowser/Icons/menu.svg
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/AtomToolsFrameworkSystemComponent.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentApplication.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentInspector.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentSystem.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/AssetStatusReporter.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/AssetStatusReporterSystem.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/GraphCompiler.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/GraphDocument.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/GraphUtil.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/SettingsDialog/SettingsDialog.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/Window/AtomToolsMainWindow.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Tests/AtomToolsFrameworkTest.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/atomtoolsframework_files.cmake
- Gems/Atom/Tools/AtomToolsFramework/Code/atomtoolsframework_tests_files.cmake
- Gems/Atom/Tools/MaterialCanvas/Assets/MaterialCanvas/StyleSheet/materialcanvas_style.json
- Gems/Atom/Tools/MaterialCanvas/Code/Source/Document/MaterialGraphCompiler.cpp
- Gems/Atom/Tools/MaterialCanvas/Code/Source/Document/MaterialGraphCompiler.h
- Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp
- Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.h
- Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasMainWindow.cpp
- Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasMainWindow.h
- Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasViewportContent.cpp
- Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasViewportContent.h
- Gems/Atom/Tools/MaterialCanvas/Code/Source/main.cpp
- Gems/Atom/Tools/MaterialCanvas/Code/materialcanvas_files.cmake
- Gems/Atom/Tools/MaterialCanvas/Registry/paths.materialcanvas.setreg
- Gems/Atom/Tools/MaterialEditor/Code/Source/MaterialEditorApplication.cpp
- Gems/Atom/Tools/MaterialEditor/Code/Source/MaterialEditorApplication.h
- Gems/Atom/Tools/MaterialEditor/Code/Source/Window/MaterialEditorMainWindow.cpp
- Gems/Atom/Tools/MaterialEditor/Code/Source/Window/MaterialEditorMainWindow.h
- Gems/Atom/Tools/MaterialEditor/Code/Source/main.cpp
- Gems/Atom/Tools/MaterialEditor/Code/materialeditor_files.cmake
- Gems/Atom/Tools/MaterialEditor/Registry/paths.materialeditor.setreg
- Gems/Atom/Tools/PassCanvas/Assets/PassCanvas/StyleSheet/passcanvas_style.json
- Gems/Atom/Tools/PassCanvas/Registry/paths.passcanvas.setreg
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.h
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocumentRequestBus.h
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/ShaderManagementConsoleApplication.cpp
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/ShaderManagementConsoleApplication.h
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/ShaderManagementConsoleRequestBus.h
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Window/ShaderManagementConsoleStatisticView.cpp
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Window/ShaderManagementConsoleTableView.cpp
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Window/ShaderManagementConsoleTableView.h
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Window/ShaderManagementConsoleWindow.cpp
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Window/ShaderManagementConsoleWindow.h
- Gems/Atom/Tools/ShaderManagementConsole/Code/Source/main.cpp
- Gems/Atom/Tools/ShaderManagementConsole/Code/shadermanagementconsole_files.cmake
- Gems/Atom/Tools/ShaderManagementConsole/Registry/paths.shadermanagementconsole.setreg
- Gems/Atom/Tools/ShaderManagementConsole/Registry/scripts.shadermanagementconsole.setreg
- Gems/Atom/Tools/ShaderManagementConsole/Scripts/CreateShaderVariantListDocumentFromShader.py
- Gems/Atom/Tools/ShaderManagementConsole/Scripts/CreateShaderVariantListDocumentFromShaderInProjectFolder.py
- Gems/Atom/Tools/ShaderManagementConsole/Scripts/CreateShaderVariantListDocumentFromShaderInSameFolder.py
- Gems/Atom/Tools/ShaderManagementConsole/Scripts/ExpandOptionsFullCombinatorials.py
- Gems/Atom/Tools/ShaderManagementConsole/Scripts/GenerateShaderVariantListForAllShaders.py
- Gems/Atom/Tools/ShaderManagementConsole/Scripts/GenerateShaderVariantListUtil.py
- Gems/Atom/Utils/Code/CMakeLists.txt
- Gems/Atom/Utils/Code/Include/Atom/Utils/TestUtils/AssetSystemStub.h
- Gems/Atom/Utils/Code/Source/TestUtils/AssetSystemStub.cpp
- Gems/Atom/Utils/Code/atom_utils_editor_files.cmake
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Material/MaterialAssignment.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/EditorMaterialModelUvNameMapInspector.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Material/MaterialAssignment.cpp

</details>



The Atom Tools Framework provides a shared foundation for various Atom-related editor tools within O3DE, such as the Material Editor, Material Canvas, and Shader Management Console. This framework streamlines development by offering common functionalities for application lifecycle management, document handling, viewport rendering, and graph-based asset compilation.

Sources: [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Application/AtomToolsApplication.h]()

## Application Lifecycle

The core of any Atom tool built with this framework is the `AtomToolsApplication` class [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Application/AtomToolsApplication.h](). This class extends `AzQtApplication` [Code/Framework/AzQtComponents/AzQtComponents/Application/AzQtApplication.h]() and `AZ::ComponentApplication` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:56]() to provide a robust application environment. It handles essential setup tasks, including:
*   **Initialization**: The constructor `AtomToolsApplication::AtomToolsApplication` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:54-59]() initializes the application with a target name and command-line arguments. It sets up the `SettingsRegistry` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:63-64]() and a `StyleManager` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:71-72]() for consistent UI theming.
*   **Reflection**: The `AtomToolsApplication::Reflect` method [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:100-131]() registers various classes and Python-callable methods (`PyIdleWaitFrames`, `PyExit`, `PyCrash`, `PyTestOutput`) for automation and testing purposes.
*   **Component Registration**: `AtomToolsApplication::RegisterCoreComponents` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:133-141]() registers fundamental editor components like `AssetBrowserComponent`, `ThumbnailerComponent`, `PropertyManagerComponent`, and `PerforceComponent`.
*   **System Components**: `AtomToolsApplication::GetRequiredSystemComponents` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:143-153]() defines a list of essential system components, including `ActionManagerSystemComponent` and `AssetSystemComponent`, ensuring they are loaded at startup.
*   **Shutdown**: The destructor `AtomToolsApplication::~AtomToolsApplication` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:75-79]() handles cleanup, such as disconnecting EBus handlers and resetting the style manager.

Specific tools like Material Canvas and Shader Management Console derive from `AtomToolsApplication`. For example, `MaterialCanvasApplication` [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:56]() and `ShaderManagementConsoleApplication` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/ShaderManagementConsoleApplication.cpp:50]() override methods like `GetCurrentConfigurationName` [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:95-103]() and `StartCommon` [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:106-119]() to provide tool-specific initialization and component registration.

### Application Lifecycle Diagram (Natural Language to Code Entity Space)
```mermaid
graph TD
    classDef codeClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    A["Application Start"] --> B["AtomToolsApplication::AtomToolsApplication(const char*, int*, char***)"]:::codeClass
    B --> C["AtomToolsApplication::RegisterCoreComponents()"]:::codeClass
    C --> D["AtomToolsApplication::Reflect(AZ::ReflectContext*)"]:::codeClass
    D --> E["AtomToolsApplication::StartCommon(AZ::Entity*)"]:::codeClass
    
    E --> F["MaterialCanvasApplication::StartCommon(AZ::Entity*)"]:::codeClass
    E --> G["ShaderManagementConsoleApplication::StartCommon(AZ::Entity*)"]:::codeClass
    
    F --> H["MaterialCanvasApplication::InitDynamicNodeManager()"]:::codeClass
    G --> I["ShaderManagementConsoleApplication::Start()"]:::codeClass
    
    H --> J["MaterialCanvasApplication::Destroy()"]:::codeClass
    I --> K["ShaderManagementConsoleApplication::Destroy()"]:::codeClass
    
    J --> L["AtomToolsApplication::~AtomToolsApplication()"]:::codeClass
    K --> L
```
**Diagram: Application Lifecycle Mapping to Code Entities**
Sources: [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:54-79](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:100-131](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Application/AtomToolsApplication.cpp:133-153](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:56](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:95-103](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:106-119](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/ShaderManagementConsoleApplication.cpp:50](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/ShaderManagementConsoleApplication.cpp:104-123]()

## Document System

The Atom Tools Framework provides a comprehensive document system for managing editable assets. This system is built around the `AtomToolsDocument` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocument.h]() class and its associated buses.

### Key Components
*   **`AtomToolsDocument`**: The base class for all editable documents within the framework. It manages the document's ID, path, modification status, and provides methods for saving and loading.
*   **`AtomToolsDocumentSystem`**: A central system component (`AtomToolsDocumentSystemComponent`) that manages the lifecycle of documents, including opening, closing, saving, and tracking modified states. It communicates via `AtomToolsDocumentSystemRequestBus` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentSystemRequestBus.h]().
*   **`AtomToolsDocumentMainWindow`**: A specialized `QMainWindow` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentMainWindow.h]() that integrates with the document system, providing UI elements like document tabs, file menus (Open, Save, Save As), and drag-and-drop functionality.
*   **`AtomToolsDocumentTypeInfo`**: Defines metadata for a document type, including supported file extensions, display names, and factory callbacks for creating new documents and their views.
*   **`AtomToolsDocumentInspector`**: A widget (`AtomToolsDocumentInspector`) used to display and edit properties of the currently active document.

### Document Operations
*   **Opening Documents**: `AtomToolsDocumentSystemRequestBus::Events::OpenDocument` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:57]() is used to open a document from a given path. The `AtomToolsDocumentMainWindow` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:48-65]() registers an asset browser handler to open compatible document types.
*   **Saving Documents**: Documents can be saved using `AtomToolsDocumentSystemRequestBus::Events::SaveDocument` or `SaveDocumentAsCopy` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:105-108]() / `SaveDocumentAsChild` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:122-125](). The `AtomToolsDocumentMainWindow` provides menu actions for these operations [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:95-141]().
*   **Notifications**: `AtomToolsDocumentNotificationBus` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentNotificationBus.h]() broadcasts events when documents are opened, closed, modified, or when their object info is invalidated.

### Example: Shader Management Console Document
The `ShaderManagementConsoleDocument` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.h]() inherits from `AtomToolsDocument` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:58]() and manages `ShaderVariantListSourceData` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:77](). It provides specific functionality for manipulating shader variants, such as `AppendSparseVariantSet` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:96-132]() and `AddOneVariantRow` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:68-83](), and exposes these via `ShaderManagementConsoleDocumentRequestBus` [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocumentRequestBus.h]().

### Document System Flow
```mermaid
graph TD
    A["User Action: Open Document"] --> B["AtomToolsDocumentSystemRequestBus::OpenDocument"]
    B --> C["AtomToolsDocumentSystem"]
    C --> D["AtomToolsDocument::Load()"]
    D --> E["AtomToolsDocumentNotificationBus::OnDocumentOpened"]
    E --> F["AtomToolsDocumentMainWindow::OnDocumentOpened"]
    F --> G["AtomToolsDocumentMainWindow::AddDocumentTab"]
    G --> H["AtomToolsDocumentInspector::SetDocumentId"]
    H --> I["User Action: Save Document"]
    I --> J["AtomToolsDocumentSystemRequestBus::SaveDocument"]
    J --> D
```
**Diagram: Document System Flow and Code Mappings**
Sources: [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocument.h](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentSystemRequestBus.h](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Document/AtomToolsDocumentMainWindow.h](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:48-65](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Document/AtomToolsDocumentMainWindow.cpp:95-141](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.h](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:58](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:68-83](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocument.cpp:96-132](), [Gems/Atom/Tools/ShaderManagementConsole/Code/Source/Document/ShaderManagementConsoleDocumentRequestBus.h]()

## Viewport Content

The Atom Tools Framework provides a flexible system for rendering 3D content within tool viewports, primarily used by tools like the Material Editor and Material Canvas. This system is built upon the `EntityPreviewViewport` classes.

### Key Components
*   **`EntityPreviewViewportWidget`**: A `QWidget` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/EntityPreviewViewport/EntityPreviewViewportWidget.cpp]() that hosts the 3D viewport. It manages the RHI backend and rendering context.
*   **`EntityPreviewViewportContent`**: An abstract base class [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/EntityPreviewViewport/EntityPreviewViewportContent.h]() that defines the interface for populating the viewport with entities. Derived classes implement tool-specific content. For example, `MaterialCanvasViewportContent` [Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasViewportContent.cpp]() is responsible for creating and managing entities related to material graphs.
*   **`EntityPreviewViewportScene`**: Manages the Atom RPI scene and render pipeline for the viewport. It takes an `EntityContext` and a render pipeline asset path [Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasMainWindow.cpp:58]().
*   **`EntityPreviewViewportInputController`**: Handles user input (mouse, keyboard) for viewport interaction, such as camera movement and object manipulation.
*   **`EntityPreviewViewportSettingsSystem`**: Manages viewport-specific settings, such as camera type, lighting, and rendering modes. It uses `EntityPreviewViewportSettingsRequestBus` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/EntityPreviewViewport/EntityPreviewViewportSettingsRequestBus.h]() for communication.
*   **`EntityPreviewViewportToolBar`**: A `QToolBar` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/EntityPreviewViewport/EntityPreviewViewportToolBar.h]() that provides UI controls for viewport settings.

### Implementation in Material Canvas
In the `MaterialCanvasMainWindow` [Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasMainWindow.cpp:46-67]():
1.  An `EntityPreviewViewportWidget` (`m_materialViewport`) is created.
2.  An `AzFramework::EntityContext` is initialized to manage entities within the viewport.
3.  An `EntityPreviewViewportScene` is created, linking the viewport widget to an Atom RPI scene and a render pipeline (`passes/mainrenderpipeline.azasset`).
4.  A `MaterialCanvasViewportContent` instance is created to define the specific entities (e.g., preview meshes, lights) that will be rendered.
5.  An `EntityPreviewViewportInputController` is set up to handle user interaction with the viewport.
6.  These components are then injected into the `m_materialViewport` using `m_materialViewport->Init` [Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasMainWindow.cpp:67]().

Sources: [Gems/Atom/Tools/AtomToolsFramework/Code/Source/EntityPreviewViewport/EntityPreviewViewportWidget.cpp](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/EntityPreviewViewport/EntityPreviewViewportContent.h](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasViewportContent.cpp](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/Window/MaterialCanvasMainWindow.cpp:46-67](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/EntityPreviewViewport/EntityPreviewViewportSettingsRequestBus.h](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/EntityPreviewViewport/EntityPreviewViewportToolBar.h]()

## Graph Compilation

The Atom Tools Framework includes a generic graph compilation system, primarily used by tools like Material Canvas for processing visual graphs into runtime assets.

### Key Components
*   **`GraphDocument`**: A specialized `AtomToolsDocument` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/GraphDocument.cpp]() that represents a graph-based asset. It stores graph nodes, connections, and other graph-specific data.
*   **`GraphCompiler`**: An abstract base class [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/GraphCompiler.h]() that defines the interface for compiling a `GraphDocument` into a target asset format. Derived classes implement the actual compilation logic.
*   **`DynamicNodeManager`**: Manages the registration and creation of dynamic nodes that can be used within a graph. It registers data types and node configurations [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:152-173]().
*   **`GraphTemplateFileDataCache`**: Caches graph template data to improve performance when creating new nodes or graphs.

### Implementation in Material Canvas
The `MaterialCanvasApplication` [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:106-119]() initializes the `DynamicNodeManager` and `GraphTemplateFileDataCache`. The `MaterialGraphCompiler` [Gems/Atom/Tools/MaterialCanvas/Code/Source/Document/MaterialGraphCompiler.h]() (derived from `GraphCompiler`) is responsible for compiling `MaterialGraph` assets. This involves:
1.  **Node Registration**: The `DynamicNodeManager` [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:152-173]() registers various data types (e.g., `bool`, `int`, `float`, `Vector2`, `Vector3`, `Vector4`, `Color`, `SamplerState`) and node configurations specific to material graphs.
2.  **Compilation Process**: When a material graph document is saved or explicitly compiled, the `MaterialGraphCompiler` processes the graph structure, resolves node dependencies, and generates the final material asset. This often involves translating the visual graph into a shader or material definition that the Atom renderer can consume.

### Graph Compilation Flow
```mermaid
graph TD
    A["GraphDocument"] --> B["GraphCompiler::Compile()"]
    B --> C["DynamicNodeManager"]
    C --> D["DynamicNodeManager::RegisterDataTypes()"]
    D --> E["GraphTraversal & Semantic Analysis"]
    E --> F["MaterialGraphCompiler::CompileInternal()"]
    F --> G["MaterialAsset Generation"]
    G --> H["Save Compiled Asset"]
```
**Diagram: Graph Compilation Pipeline**
Sources: [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Graph/GraphDocument.cpp](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Graph/GraphCompiler.h](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/MaterialCanvasApplication.cpp:152-173](), [Gems/Atom/Tools/MaterialCanvas/Code/Source/Document/MaterialGraphCompiler.h]()

## Utility Functions

The `AtomToolsFramework::Util` namespace [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/Util.h]() provides a collection of general-purpose utility functions used across various Atom tools. These include:
*   **Image Loading**: `LoadImageAsync` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:55-83]() loads image files asynchronously and invokes a callback with the resulting `QImage`.
*   **UI Helpers**: `GetToolMainWindow` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:85-90]() retrieves the application's main window.
*   **String Manipulation**: Functions like `GetFirstNonEmptyString` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:93-104](), `ReplaceSymbolsInContainer` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:106-122](), `GetSymbolNameFromText` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:124-142](), and `GetDisplayNameFromText` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:144-164]() are provided for common string operations, including converting text to code-friendly symbols or user-friendly display names.
*   **File Dialogs**: `GetFileFilterFromSupportedExtensions` [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/Util.h:126-129]() helps construct file dialog filters from supported extension lists.
*   **Settings Registry**: `GetSettingsValue` and `SetSettingsObject` [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:200-203]() provide convenient access to the `AZ::SettingsRegistry`.

Sources: [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/Util.h](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:55-83](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:85-90](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:93-104](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:106-122](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:124-142](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:144-164](), [Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/Util/Util.h:126-129](), [Gems/Atom/Tools/AtomToolsFramework/Code/Source/Util/Util.cpp:200-203]()

---

# Page: UI System (LyShine) and Other Runtime Gems

# UI System (LyShine) and Other Runtime Gems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/Levels/Navigation/NavigationSample/NavigationSample.prefab
- AutomatedTesting/Levels/Navigation/NavigationSample/click_to_move_player.scriptcanvas
- Code/Framework/AzFramework/AzFramework/API/ApplicationAPI.h
- Code/Framework/AzFramework/AzFramework/Viewport/ViewportBus.h
- Code/Legacy/CryCommon/ILevelSystem.h
- Code/Legacy/CrySystem/LevelSystem/LevelSystem.cpp
- Code/Legacy/CrySystem/LevelSystem/LevelSystem.h
- Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.cpp
- Code/Legacy/CrySystem/LevelSystem/SpawnableLevelSystem.h
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/AuxGeomBase.h
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/AuxGeomFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/DynamicPrimitiveProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/DynamicPrimitiveProcessor.h
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/FixedShapeProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/FixedShapeProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CubeMapCapture/CubeMapRenderer.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/DynamicDraw/DynamicDrawContext.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/DynamicDraw/DynamicDrawInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/DynamicDraw/DynamicDrawSystem.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/ViewportContext.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/ViewportContextBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/ViewportContextManager.h
- Gems/Atom/RPI/Code/Source/RPI.Public/DynamicDraw/DynamicDrawContext.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/DynamicDraw/DynamicDrawSystem.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/ViewportContext.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/ViewportContextManager.cpp
- Gems/Atom/Tools/MaterialCanvas/Registry/gem_autoload.materialcanvas.setreg
- Gems/Atom/Tools/MaterialEditor/Registry/gem_autoload.materialeditor.setreg
- Gems/Atom/Tools/PassCanvas/Registry/gem_autoload.passcanvas.setreg
- Gems/Atom/Tools/ShaderManagementConsole/Registry/gem_autoload.shadermanagementconsole.setreg
- Gems/AtomLyIntegration/AtomBridge/Code/Source/PerViewportDynamicDrawManager.cpp
- Gems/AtomLyIntegration/ImguiAtom/Code/Source/ImguiAtomSystemComponent.cpp
- Gems/AtomLyIntegration/ImguiAtom/Code/Source/ImguiAtomSystemComponent.h
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Editor/Scripts/bootstrap.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Editor/Scripts/ui.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/config.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/constants.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/settings.local.json.example
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/start.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/config.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/constants.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/Wing/.solutions/DCCsi_8x.wpr
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/Wing/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/Wing/config.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/Wing/constants.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/Wing/discovery.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/Wing/start.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/IDE/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/config_class.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/config_utils.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/constants.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/shared/ui/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/shared/ui/puic_utils.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/shared/utils/arg_bool.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/constants.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/globals.py
- Gems/ImGui/Code/Include/ImGuiBus.h
- Gems/ImGui/Code/Source/ImGuiManager.cpp
- Gems/ImGui/Code/Source/ImGuiManager.h
- Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp
- Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.h
- Gems/LyShine/Assets/Passes/LyShineChildPass.pass
- Gems/LyShine/Assets/Passes/LyShinePassRequest.azasset
- Gems/LyShine/Assets/Passes/LyShinePassTemplates.azasset
- Gems/LyShine/Assets/Passes/RttChildPass.pass
- Gems/LyShine/Code/Include/LyShine/Bus/UiCanvasBus.h
- Gems/LyShine/Code/Include/LyShine/Bus/World/UiCanvasOnMeshBus.h
- Gems/LyShine/Code/Include/LyShine/UiSerializeHelpers.h
- Gems/LyShine/Code/Source/Draw2d.cpp
- Gems/LyShine/Code/Source/LyShineDebug.cpp
- Gems/LyShine/Code/Source/LyShineFeatureProcessor.cpp
- Gems/LyShine/Code/Source/LyShineFeatureProcessor.h
- Gems/LyShine/Code/Source/LyShinePass.cpp
- Gems/LyShine/Code/Source/LyShinePass.h
- Gems/LyShine/Code/Source/RenderGraph.cpp
- Gems/LyShine/Code/Source/RenderGraph.h
- Gems/LyShine/Code/Source/RenderToTextureBus.h
- Gems/LyShine/Code/Source/UiButtonComponent.cpp
- Gems/LyShine/Code/Source/UiCanvasComponent.cpp
- Gems/LyShine/Code/Source/UiCanvasComponent.h
- Gems/LyShine/Code/Source/UiCanvasManager.cpp
- Gems/LyShine/Code/Source/UiCheckboxComponent.cpp
- Gems/LyShine/Code/Source/UiDraggableComponent.cpp
- Gems/LyShine/Code/Source/UiDropTargetComponent.cpp
- Gems/LyShine/Code/Source/UiDropdownComponent.cpp
- Gems/LyShine/Code/Source/UiDropdownOptionComponent.cpp
- Gems/LyShine/Code/Source/UiDynamicLayoutComponent.cpp
- Gems/LyShine/Code/Source/UiFaderComponent.cpp
- Gems/LyShine/Code/Source/UiMaskComponent.cpp
- Gems/LyShine/Code/Source/UiRadioButtonComponent.cpp
- Gems/LyShine/Code/Source/UiRenderer.cpp
- Gems/LyShine/Code/Source/UiRenderer.h
- Gems/LyShine/Code/Source/UiScrollBarComponent.cpp
- Gems/LyShine/Code/Source/UiScrollBoxComponent.cpp
- Gems/LyShine/Code/Source/UiSliderComponent.cpp
- Gems/LyShine/Code/Source/UiTextInputComponent.cpp
- Gems/LyShine/Code/Source/World/UiCanvasOnMeshComponent.cpp
- Gems/LyShine/Code/Source/World/UiCanvasOnMeshComponent.h
- Gems/RecastNavigation/Code/CMakeLists.txt
- Gems/RecastNavigation/Code/Include/RecastNavigation/DetourCrowdAgentBus.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/DetourCrowdAgentParams.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/DetourCrowdNavigationBus.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/DetourNavigationBus.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/DetourObstacleAvoidanceParams.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/RecastHelpers.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/RecastNavigationMeshBus.h
- Gems/RecastNavigation/Code/Include/RecastNavigation/RecastSmartPointer.h
- Gems/RecastNavigation/Code/Source/Components/DetourCrowdNavigationComponent.cpp
- Gems/RecastNavigation/Code/Source/Components/DetourCrowdNavigationComponent.h
- Gems/RecastNavigation/Code/Source/Components/DetourNavigationComponent.cpp
- Gems/RecastNavigation/Code/Source/Components/DetourNavigationComponent.h
- Gems/RecastNavigation/Code/Source/Components/RecastNavigationMeshComponent.cpp
- Gems/RecastNavigation/Code/Source/Components/RecastNavigationMeshComponent.h
- Gems/RecastNavigation/Code/Source/Components/RecastNavigationPhysXProviderComponent.cpp
- Gems/RecastNavigation/Code/Source/Components/RecastNavigationPhysXProviderComponent.h
- Gems/RecastNavigation/Code/Source/EditorComponents/EditorDetourNavigationComponent.cpp
- Gems/RecastNavigation/Code/Source/EditorComponents/EditorRecastNavigationMeshComponent.cpp
- Gems/RecastNavigation/Code/Source/EditorComponents/EditorRecastNavigationMeshComponent.h
- Gems/RecastNavigation/Code/Source/EditorComponents/EditorRecastNavigationPhysXProviderComponent.cpp
- Gems/RecastNavigation/Code/Source/EditorComponents/EditorRecastNavigationPhysXProviderComponent.h
- Gems/RecastNavigation/Code/Source/Misc/DetourCrowdAgentParams.cpp
- Gems/RecastNavigation/Code/Source/Misc/DetourObstacleAvoidanceParams.cpp
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationDebugDraw.cpp
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationMeshComponentController.cpp
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationMeshComponentController.h
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationMeshConfig.cpp
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationPhysXProviderComponentController.cpp
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationPhysXProviderComponentController.h
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationPhysXProviderConfig.cpp
- Gems/RecastNavigation/Code/Source/Misc/RecastNavigationPhysXProviderConfig.h
- Gems/RecastNavigation/Code/Source/Misc/RecastProcessing.h
- Gems/RecastNavigation/Code/Source/RecastNavigationEditorModule.cpp
- Gems/RecastNavigation/Code/Source/RecastNavigationEditorSystemComponent.h
- Gems/RecastNavigation/Code/Source/RecastNavigationModuleInterface.h
- Gems/RecastNavigation/Code/Source/RecastNavigationSystemComponent.cpp
- Gems/RecastNavigation/Code/Tests/EditorNavigationMeshTest.cpp
- Gems/RecastNavigation/Code/Tests/MockInterfaces.h
- Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp
- Gems/RecastNavigation/Code/recastnavigation_api_files.cmake
- Gems/RecastNavigation/Code/recastnavigation_private_files.cmake
- Gems/ScriptCanvas/Assets/TranslationAssets/EBus/Senders/DetourNavigationRequestBus.names
- Gems/ScriptCanvas/Assets/TranslationAssets/EBus/Senders/RecastNavigationMeshRequestBus.names

</details>



This page provides detailed documentation for several key runtime systems within O3DE. It covers the LyShine UI canvas system, the DCC Scripting Interface for integrating with external content creation tools like Blender, Maya, and Substance, the RecastNavigation gem for pathfinding, and other important runtime gems such as PhysX for physics, the audio system, and the debug draw functionality. The goal is to explain their implementation, data flow, key classes, and how they interact within the O3DE ecosystem.

## LyShine UI System

The LyShine UI system provides a robust framework for creating and managing user interfaces within O3DE. It is built around the concept of UI canvases, which are entities containing a hierarchy of UI elements.

### UI Canvas Structure and Components

A UI canvas is represented by the `UiCanvasComponent` class [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:8](). This component manages the lifecycle and rendering of all UI elements within its canvas. Each UI element on a canvas is typically an entity with a `UiElementComponent` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:10]() and a `UiTransform2dComponent` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:11]() for its layout and positioning.

The `UiCanvasComponent` handles various aspects of UI management, including:
*   **Serialization**: UI canvases are serialized to `.uicanvas` files using `UiSerialize` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:12]() and `UiCanvasFileObject` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:13]().
*   **Input Handling**: It processes input events from various devices (gamepad, keyboard, mouse, touch) and dispatches them to interactable UI elements via `UiInteractableBus` [Gems/LyShine/Bus/UiInteractableBus.h](). Input notifications are broadcast through `UiCanvasInputNotificationBus` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:95]().
*   **Navigation**: The system supports UI navigation, often used with gamepads, managed by `UiNavigationBus` [Gems/LyShine/Bus/UiNavigationBus.h]() and helper functions in `UiNavigationHelpers` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:15]().
*   **Animation**: UI elements can be animated using the `UiAnimationSystem` [Gems/LyShine/Code/Source/Animation/UiAnimationSystem.h](), with events broadcast via `UiAnimationNotificationBus` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:145]().
*   **Rendering**: The actual rendering of UI elements is handled by the `UiRenderer` [Gems/LyShine/Code/Source/UiRenderer.h]() class, which integrates with the Atom Rendering Pipeline Interface (RPI).

#### UI Canvas EBus Handlers
The `UiCanvasComponent` registers several EBus handlers to respond to various events:
*   `UiCanvasNotificationBus::Handler`: For general canvas actions like `OnAction` and `OnEnableStateChanged` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:67-75]().
*   `UiCanvasInputNotificationBus::Handler`: For input events such as `OnCanvasPrimaryPressed`, `OnCanvasHoverStart`, etc. [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:103-141]().
*   `UiAnimationNotificationBus::Handler`: For animation events like `OnUiAnimationEvent` and `OnUiTrackEvent` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:154-162]().
*   `UiInitializationBus::Handler`: For game-specific initialization, specifically `InGamePostActivate` [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:173-178]().

#### UI Canvas Data Flow

```mermaid
graph TD
    subgraph "Input Devices"
        InputDeviceGamepad["InputDeviceGamepad"]
        InputDeviceKeyboard["InputDeviceKeyboard"]
        InputDeviceMouse["InputDeviceMouse"]
        InputDeviceTouch["InputDeviceTouch"]
    end

    InputDeviceGamepad --> InputSystem["AzFramework::InputSystem"]
    InputDeviceKeyboard --> InputSystem
    InputDeviceMouse --> InputSystem
    InputDeviceTouch --> InputSystem

    InputSystem --> UiCanvasComponent["UiCanvasComponent"]
    UiCanvasComponent --> UiCanvasInputNotificationBus["UiCanvasInputNotificationBus"]
    UiCanvasComponent --> UiCanvasNotificationBus["UiCanvasNotificationBus"]

    UiCanvasComponent --> UiElementComponent["UiElementComponent"]
    UiElementComponent --> UiTransform2dComponent["UiTransform2dComponent"]
    UiElementComponent --> UiInteractableBus["UiInteractableBus"]
    UiCanvasComponent --> UiNavigationBus["UiNavigationBus"]

    UiCanvasComponent --> UiRenderer["UiRenderer"]
    UiRenderer --> DynamicDrawContext["AZ::RPI::DynamicDrawContext"]
    DynamicDrawContext --> AtomRenderer["Atom Rendering System"]

    subgraph "UI Asset Management"
        UiCanvasFileObject["UiCanvasFileObject"]
        UiSerialize["UiSerialize"]
    end
    UiCanvasFileObject --> UiCanvasComponent
    UiSerialize --> UiCanvasComponent

    subgraph "UI Animation"
        UiAnimationSystem["UiAnimationSystem"]
    end
    UiAnimationSystem --> UiAnimationNotificationBus["UiAnimationNotificationBus"]
    UiCanvasComponent --> UiAnimationNotificationBus
```
**Diagram: LyShine UI System Data Flow**

Sources:
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:8-15]()
*   [Gems/LyShine/Bus/UiInteractableBus.h]()
*   [Gems/LyShine/Bus/UiNavigationBus.h]()
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:95]()
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:145]()
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:67-75]()
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:103-141]()
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:154-162]()
*   [Gems/LyShine/Code/Source/UiCanvasComponent.cpp:173-178]()
*   [Gems/LyShine/Code/Source/Animation/UiAnimationSystem.h]()
*   [Gems/LyShine/Code/Source/UiRenderer.h]()

### UI Rendering with Atom

The `UiRenderer` class [Gems/LyShine/Code/Source/UiRenderer.cpp:32]() is responsible for integrating LyShine with the Atom rendering system. It manages a dedicated `AZ::RPI::DynamicDrawContext` [Gems/LyShine/Code/Source/UiRenderer.cpp:138]() to draw UI elements.

Key steps in UI rendering:
1.  **Initialization**: The `UiRenderer` connects to `AZ::Render::Bootstrap::NotificationBus` [Gems/LyShine/Code/Source/UiRenderer.cpp:37]() to detect when the RPI is ready.
2.  **Scene Creation**: Upon RPI readiness (`OnBootstrapSceneReady` [Gems/LyShine/Code/Source/UiRenderer.cpp:58]()), it loads the `LyShineUI.azshader` [Gems/LyShine/Code/Source/UiRenderer.cpp:63]() and creates an Atom `Scene` [Gems/LyShine/Code/Source/UiRenderer.cpp:69]() for UI rendering.
3.  **DynamicDrawContext Setup**: A `AZ::RHI::Ptr<AZ::RPI::DynamicDrawContext>` [Gems/LyShine/Code/Source/UiRenderer.cpp:138]() is created and initialized with the UI shader and vertex format [Gems/LyShine/Code/Source/UiRenderer.cpp:143-147]().
4.  **Drawing**: The `DynamicDrawContext` provides methods like `DrawLines` [Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.cpp:62]() for rendering primitives. The `DynamicDrawContext::MultiStates` [Gems/Atom/RPI/Code/Source/RPI.Public/DynamicDraw/DynamicDrawContext.cpp:30]() structure manages various rendering states.

```mermaid
graph TD
    UiRenderer["UiRenderer"] --> LoadShader["Load LyShineUI.azshader"]
    LoadShader --> CreateDynamicDrawContext["Create DynamicDrawContext"]
    CreateDynamicDrawContext --> DynamicDrawContext["AZ::RPI::DynamicDrawContext"]
    DynamicDrawContext --> DynamicDrawContextReady["DynamicDrawContext Ready"]

    UiCanvasComponent["UiCanvasComponent"] --> UiRenderer
    UiRenderer --> DynamicDrawContextReady
    DynamicDrawContextReady --> AtomRHI["Atom RHI"]
    AtomRHI --> Screen["Display"]
```
**Diagram: LyShine UI Rendering Pipeline**

Sources:
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:32]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:138]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:37]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:58]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:63]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:69]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:143-147]()
*   [Gems/LyShine/Code/Source/UiRenderer.cpp:148-149]()
*   [Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.cpp:62]()
*   [Gems/Atom/RPI/Code/Source/RPI.Public/DynamicDraw/DynamicDrawContext.cpp:30]()
*   [Gems/Atom/RPI/Code/Source/RPI.Public/DynamicDraw/DynamicDrawContext.cpp:31-89]()

---

## DCC Scripting Interface (DCCsi)

The DCC Scripting Interface (DCCsi) gem provides a Python-based framework for integrating Open 3D Engine (O3DE) with Digital Content Creation (DCC) tools such as Blender, Maya, and Substance.

### Core Configuration and Environment

The DCCsi gem's configuration is managed primarily through `DccScriptingInterface/config.py` [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py:10-19](). 

Key aspects of DCCsi configuration:
*   **`CoreConfig` Class**: The `CoreConfig` class [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py:150]() extends `ConfigClass` [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/config_class.py]() and manages core settings.
*   **Settings Files**: Configuration is loaded from `settings.json` and `settings.local.json` [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py:115-116]().
*   **Path Discovery**: `config_utils.py` [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/config_utils.py:10-17]() provides methods to discover O3DE engine root, build paths, and project paths.
*   **Python Path Management**: The `add_site_dir` function [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/__init__.py:106]() ensures necessary packages are added to `sys.path`.

### DCC Tool Integration

The DCCsi gem provides configuration modules for DCC tools:
*   **Blender**: `DccScriptingInterface/Tools/DCC/Blender/config.py` [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/config.py:9-11]() manages Blender-specific settings via the `BlenderConfig` class [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Blender/config.py:91]().
*   **Maya & Substance**: Corresponding integration configurations reside under their respective subdirectories.

#### DCCsi Configuration and Bootstrap Process

```mermaid
graph TD
    subgraph "DCCsi Core"
        DCCSI_config_py["config.py"]
        CoreConfig_class["CoreConfig"]
        DCCSI_azpy_config_utils_py["config_utils.py"]
        DCCSI_init_py["__init__.py"]
    end

    subgraph "DCC Tool Specific"
        Blender_config_py["Blender/config.py"]
        BlenderConfig_class["BlenderConfig"]
    end

    subgraph "O3DE Editor"
        Editor_bootstrap_py["bootstrap.py"]
        azlmbr_module["azlmbr"]
    end

    DCCSI_config_py --> settings_json["settings.json"]
    DCCSI_config_py --> CoreConfig_class
    CoreConfig_class --> DCCSI_azpy_config_utils_py
    DCCSI_init_py --> Python_sys_path["Python sys.path"]

    Editor_bootstrap_py --> DCCSI_init_py
    Editor_bootstrap_py --> azlmbr_module
    Editor_bootstrap_py --> DCCSI_config_py

    Blender_config_py --> DCCSI_config_py
    Blender_config_py --> BlenderConfig_class
    BlenderConfig_class --> Python_sys_path
```
**Diagram: DCC Scripting Interface Configuration and Bootstrap**

Sources:
*   [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py:10-19]()
*   [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py:150]()
*   [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/azpy/config_class.py]()
*   [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/config.py:115-116]()
*   [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/__init__.py:106]()
*   [Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Editor/Scripts/bootstrap.py:9-12]()

---

## RecastNavigation Gem

The RecastNavigation gem provides pathfinding capabilities using Recast and Detour.

### Components and Functionality

*   **`RecastNavigationSystemComponent`**: Manages the global navigation system lifecycle.
*   **`RecastNavigationMeshComponent`**: Generates and manages navigation meshes from scene geometry using Recast.
*   **`DetourNavigationComponent`**: Executes pathfinding queries via Detour.
*   **`RecastNavigationPhysXProviderComponent`**: Interacts with PhysX to collect collision geometry.

### Navigation Mesh Generation and Querying

1.  **Geometry Collection**: `RecastNavigationPhysXProviderComponent` [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:75]() interacts with physics scenes to identify query hits [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:137-159]().
2.  **Mesh Generation**: `RecastNavigationMeshComponent` [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:74]() builds the navigation mesh data.
3.  **Pathfinding Queries**: `DetourNavigationComponent` [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:41]() exposes requests over `DetourNavigationRequestBus` [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:43]().

```mermaid
graph TD
    subgraph "RecastNavigation Gem"
        RecastNavigationSystemComponent["RecastNavigationSystemComponent"]
        RecastNavigationMeshComponent["RecastNavigationMeshComponent"]
        DetourNavigationComponent["DetourNavigationComponent"]
        RecastNavigationPhysXProviderComponent["RecastNavigationPhysXProviderComponent"]
    end

    subgraph "Physics System"
        AzPhysics_SceneQuery["AzPhysics::SceneQuery"]
        PhysicsScene["Physics Scene"]
    end

    PhysicsScene --> RecastNavigationPhysXProviderComponent
    RecastNavigationPhysXProviderComponent --> RecastNavigationMeshComponent
    RecastNavigationMeshComponent --> NavMesh["Navigation Mesh Data"]
    NavMesh --> DetourNavigationComponent
    DetourNavigationComponent --> PathResult["Path Result"]
```
**Diagram: RecastNavigation Architecture**

Sources:
*   [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:41-75]()
*   [Gems/RecastNavigation/Code/Tests/NavigationMeshTest.cpp:137-159]()

---

## Other Notable Runtime Gems

*   **PhysX Physics**: Integrates NVIDIA PhysX for rigid bodies and collision detection [Gems/RecastNavigation/Code/Source/Components/RecastNavigationPhysXProviderComponent.cpp]().
*   **Audio System**: Manages sound playback and audio events via dedicated system components.
*   **Debug Draw**: Renders debug primitives in viewports using `AtomDebugDisplayViewportInterface` [Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.h]() and `AzFramework::DebugDisplayRequestBus` [Code/Framework/AzFramework/AzFramework/Entity/EntityDebugDisplayBus.h]().

Sources:
*   [Gems/RecastNavigation/Code/Source/Components/RecastNavigationPhysXProviderComponent.cpp]()
*   [Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.h]()
*   [Code/Framework/AzFramework/AzFramework/Entity/EntityDebugDisplayBus.h]()

---

# Page: Asset Pipeline

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/Gem/AssetProcessorGemConfig.setreg
- Code/Framework/AzFramework/AzFramework/Asset/Benchmark/BenchmarkCommands.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Slice/SliceDependencyBrowserComponent.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.h
- Code/Tools/AssetProcessor/AssetBuilder/AssetBuilderApplication.cpp
- Code/Tools/AssetProcessor/assetprocessor_static_files.cmake
- Code/Tools/AssetProcessor/assetprocessor_test_files.cmake
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.h
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.h
- Code/Tools/AssetProcessor/native/AssetManager/ControlRequestHandler.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.h
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h
- Code/Tools/AssetProcessor/native/assetprocessor.h
- Code/Tools/AssetProcessor/native/connection/connection.cpp
- Code/Tools/AssetProcessor/native/connection/connection.h
- Code/Tools/AssetProcessor/native/connection/connectionManager.cpp
- Code/Tools/AssetProcessor/native/connection/connectionManager.h
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.cpp
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.h
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.h
- Code/Tools/AssetProcessor/native/tests/AssetCatalog/AssetCatalogUnitTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorMessagesTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/BaseAssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/MissingDependencyScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/PathDependencyManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.h
- Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetdatabase/AssetDatabaseTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/InitialScanSkippingTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/IntermediateAssetTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/TestEventSignal.cpp
- Code/Tools/AssetProcessor/native/tests/assetscanner/AssetScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.h
- Code/Tools/AssetProcessor/native/tests/resourcecompiler/RCJobTest.cpp
- Code/Tools/AssetProcessor/native/tests/utilities/assetUtilsTest.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessingStateDataUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.h
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.cpp
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.h
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.cpp
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.h
- Code/Tools/AssetProcessor/native/utilities/UuidManager.cpp
- Code/Tools/AssetProcessor/native/utilities/UuidManager.h
- Code/Tools/AssetProcessor/native/utilities/assetUtils.cpp
- Code/Tools/AssetProcessor/native/utilities/assetUtils.h
- Code/Tools/AssetProcessor/testdata/config_regular/AssetProcessorPlatformConfig.setreg
- Code/Tools/AssetProcessor/testdata/config_regular_platform_scanfolder/AssetProcessorPlatformConfig.setreg
- Gems/AtomContent/Sponza/Registry/AssetProcessorPlatformConfig.setreg
- Registry/AssetProcessorPlatformConfig.setreg

</details>





The Asset Pipeline in O3DE is responsible for transforming source assets (such as 3D models, textures, scripts) into runtime-ready product assets. It provides asset discovery, dependency tracking, job management, and maintains a persistent database of asset relationships to support efficient, incremental builds and hot-reloading.

For information about asset authoring tools, see page [2] (Editor Core Systems). For runtime asset loading and catalog details, see page [3.2] (Atom Rendering System).

## Core Components

### AssetProcessorManager

The `AssetProcessorManager` class is the central coordinator for asset processing. It manages file monitoring, job scheduling, dependency resolution, and database updates. It is initialized within a `ThreadController` to ensure it runs on its own dedicated thread [Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp:152-158]().

**AssetProcessorManager Internal Structure**

```mermaid
graph TD
    subgraph "Queues and State"
        "m_filesToExamine[AZStd::deque<FileEntry>]"
        "m_activeFiles[QHash<QString, FileEntry>]"
        "m_jobEntries[QMap<JobRunKey, JobToProcessEntry>]"
        "m_jobRunKeyToJobInfoMap[AZStd::unordered_map<AZ::u64, JobInfo>]"
        "m_jobFingerprintMap[AZStd::unordered_map<JobIndentifier, AZ::u32>]"
    end

    subgraph "Managers"
        "m_pathDependencyManager[PathDependencyManager]"
        "m_sourceFileRelocator[SourceFileRelocator]"
        "m_excludedFolderCache[ExcludedFolderCache]"
        "m_uuidManager[UuidManager]"
    end

    subgraph "Database"
        "m_stateData[AZStd::shared_ptr<AssetDatabaseConnection>]"
    end

    "m_filesToExamine" --> "AssetProcessorManager"
    "m_activeFiles" --> "AssetProcessorManager"
    "m_jobEntries" --> "AssetProcessorManager"
    "AssetProcessorManager" --> "m_jobFingerprintMap"
    "AssetProcessorManager" --> "m_stateData"
    "AssetProcessorManager" --> "m_jobRunKeyToJobInfoMap"
    "AssetProcessorManager" --> "m_pathDependencyManager"
    "AssetProcessorManager" --> "m_sourceFileRelocator"
    "AssetProcessorManager" --> "m_excludedFolderCache"
    "AssetProcessorManager" --> "m_uuidManager"
```
Sources: [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-101](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-87](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]()

**Key Methods:**
- `PopulateJobStateCache()` — Initializes internal maps from the database [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]().
- `OnAssetScannerStatusChange()` — Resets file tracking state when a scan starts [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:141-152]().
- `InitializeCacheRoot()` — Computes the project cache path using `AssetUtilities::ComputeProjectCacheRoot` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:130-139]().

For details on internals, see [Asset Processor Internals](#4.1).

### Asset Database Schema

The asset database, managed by `AssetDatabaseConnection`, stores the state and relationships of all assets, jobs, and dependencies using SQLite. The `AssetDatabaseConnection` class provides an interface to interact with the SQLite database [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h:19](). The database schema includes tables for `BuilderInfo`, `Files`, `Jobs`, `LegacySubIDs`, `MissingProductDependencies`, `ProductDependencies`, `Products`, `ScanFolders`, `SourceDependency`, `Sources`, `Stats`, and `dbinfo` [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:35-48]().

**Asset Database Table Relationships**

```mermaid
erDiagram
    "ScanFolders" ||--o{ "Sources" : "contains"
    "Sources" ||--o{ "Jobs" : "processes"
    "Jobs" ||--o{ "Products" : "generates"
    "Products" ||--o{ "ProductDependencies" : "depends on"
    "Products" ||--o{ "LegacySubIDs" : "maps to"
    "Sources" ||--o{ "SourceDependency" : "references"

    "ScanFolders" {
        int ScanFolderID PK
        string ScanFolder
        string DisplayName
        string PortableKey
        int IsRoot
    }
    "Sources" {
        int SourceID PK
        int ScanFolderPK FK
        string SourceName
        blob SourceGuid
        string AnalysisFingerprint
    }
    "Jobs" {
        int JobID PK
        int SourcePK FK
        string JobKey
        int Fingerprint
        string Platform
        blob BuilderGuid
        int Status
        int JobRunKey
    }
    "Products" {
        int ProductID PK
        int JobPK FK
        string ProductName
        int SubID
        blob AssetType
        int Hash
        int Flags
    }
    "LegacySubIDs" {
        int LegacySubID PK
        int ProductPK FK
        int SubID
    }
    "ProductDependencies" {
        int ProductDependencyID PK
        int ProductPK FK
        blob DependencySourceGuid
        int DependencySubID
        string Platform
        int DependencyFlags
        string UnresolvedPath
        int UnresolvedDependencyType
    }
    "SourceDependency" {
        int SourceDependencyID PK
        blob BuilderGuid
        blob SourceGuid
        string DependsOnSource
        string SubIds
        int TypeOfDependency
        int FromAssetId
    }
```
Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:35-48](), [Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp:31-183](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h:19]()

### Asset Processing Workflow

Assets move through a multi-stage pipeline from discovery to product asset generation. The `AssetProcessorManager` orchestrates this workflow, starting from file changes detected by the `AssetScanner` and `FileWatcher`. When a file is added or modified, `AssetProcessorManager::AssessFilesFromScanner` is called, which then calls `AssetProcessorManager::AssessAddedFile` and `AssetProcessorManager::AssessFileInternal` to determine if the source asset needs processing [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:141-152](). If processing is required, `AssetProcessorManager::ProcessBuilders` is invoked to query registered builders for `CreateJobs` requests. These jobs are then analyzed by `AssetProcessorManager::AnalyzeJob` and queued for processing. The `RCController` picks up these jobs and executes `RCJob::DoWork`, which in turn calls `AssetBuilderSDK::ProcessJob` to generate product assets. Finally, `AssetProcessorManager::AssetProcessed` and `AssetProcessorManager::AssetProcessed_Impl` update the database and notify the `AssetCatalog` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:150-160]().

**Asset Processing Flow with Code Entities**

```mermaid
flowchart TD
    "FileAdded[File Added/Modified]" --> "AssessFilesFromScanner[AssetProcessorManager::AssessFilesFromScanner]"
    "AssessFilesFromScanner" --> "AssessAddedFile[AssetProcessorManager::AssessAddedFile]"
    "AssessAddedFile" --> "AssessFileInternal[AssetProcessorManager::AssessFileInternal]"
    "AssessFileInternal" --> "CheckSource[AssetProcessorManager::CheckSource]"
    "CheckSource" --> "ProcessBuilders[AssetProcessorManager::ProcessBuilders]"
    "ProcessBuilders" --> "CreateJobs[AssetBuilderSDK::CreateJobs]"
    "CreateJobs" --> "AnalyzeJob[AssetProcessorManager::AnalyzeJob]"
    "AnalyzeJob" --> "ProcessFilesToExamineQueue[AssetProcessorManager::ProcessFilesToExamineQueue]"
    "ProcessFilesToExamineQueue" --> "AssetToProcess[Signal: AssetToProcess]"
    "AssetToProcess" --> "JobSubmitted[RCController::JobSubmitted]"
    "JobSubmitted" --> "RCJob_DoWork[RCJob::DoWork]"
    "RCJob_DoWork" --> "ProcessJob[AssetBuilderSDK::ProcessJob]"
    "ProcessJob" --> "AssetProcessed[AssetProcessorManager::AssetProcessed]"
    "AssetProcessed" --> "AssetProcessed_Impl[AssetProcessorManager::AssetProcessed_Impl]"
    "AssetProcessed_Impl" --> "UpdateDatabase[Database Update via m_stateData]"
    "UpdateDatabase" --> "OnAssetMessage[AssetCatalog::OnAssetMessage]"
    "OnAssetMessage" --> "SendAssetMessage[Signal: SendAssetMessage]"
```
Sources: [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:75-85](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:145-173]()

Key workflow features:
- **Fingerprinting**: Uses `m_jobFingerprintMap` and file hashes to determine if processing is needed [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:116]().
- **Dependency Resolution**: `PathDependencyManager` tracks source and product dependencies for correct build order [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:76-78]().
- **Incremental Processing**: Only processes assets when their inputs or dependencies have changed.

### UUID Management

The `UuidManager` handles the generation and lookup of canonical and legacy UUIDs for source assets. It implements the `IUuidRequests` interface [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26]().

| Function | Description |
| :--- | :--- |
| `GetUuid` | Returns the canonical UUID for a source asset, creating a `.assetinfo` metadata file if needed [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:34](). |
| `GetLegacyUuids` | Returns path-based UUIDs used in older versions of the engine [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:36](). |
| `FindFilesByUuid` | Reverse lookup to find source files matching a specific UUID [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:42](). |
| `EnableGenerationForTypes` | Configures which file extensions trigger random UUID generation vs path-based legacy UUIDs [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:62](). |

Sources: [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26-69](), [Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp:86-97]()

For more details, see [Asset Processor Internals](#4.1).

### Builder Integration

Asset builders are modules that convert source files to product assets. Builders register with the pipeline using `AssetBuilderDesc`. The `ApplicationManagerBase` initializes the `AssetProcessorManager` and connects signals for builder registration [Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp:150-160]().

**Builder Registration and Execution Flow**

```mermaid
graph TD
    "AssetBuilderBus[AssetBuilderSDK::AssetBuilderBus]" --> "AssetBuilderDesc[AssetBuilderSDK::AssetBuilderDesc]"
    "AssetBuilderDesc" --> "FilePatternMatcher[AssetBuilderSDK::FilePatternMatcher]"
    "FilePatternMatcher" --> "BuilderInfoHandler[BuilderInfoHandler]"
    "BuilderInfoHandler" --> "ProcessBuilders[AssetProcessorManager::ProcessBuilders]"

    "ProcessBuilders" --> "CreateJobsRequest[AssetBuilderSDK::CreateJobsRequest]"
    "CreateJobsRequest" --> "CreateJobsResponse[AssetBuilderSDK::CreateJobsResponse]"
    "CreateJobsResponse" --> "JobDescriptor[AssetBuilderSDK::JobDescriptor]"
    "JobDescriptor" --> "RCJob_DoWork[RCJob::DoWork]"

    "RCJob_DoWork" --> "ProcessJobRequest[AssetBuilderSDK::ProcessJobRequest]"
    "ProcessJobRequest" --> "ProcessJobResponse[AssetBuilderSDK::ProcessJobResponse]"
    "ProcessJobResponse" --> "JobProduct[AssetBuilderSDK::JobProduct]"
```
Sources: [Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp:150-160](), [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:15-27]()

Key builder concepts:
- **CreateJobs**: Invoked to determine how many sub-jobs a source file requires (e.g., different platforms or LODs).
- **ProcessJob**: The actual transformation logic.
- **Fingerprinting**: Builders provide a version UUID; if the builder version changes, all associated assets are reprocessed.

For details on builder interfaces and scene processing pipelines, see [Asset Builder SDK and Scene Processing](#4.2).

### Asset Catalog Integration

The `AssetCatalog` maintains runtime-accessible metadata and serves as the bridge between the Asset Pipeline and the runtime system.

- **Dirty State**: The catalog tracks changes via `m_catalogIsDirty` and saves to disk periodically [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:90-94]().
- **Preload Dependencies**: It validates `PreLoad` behaviors to ensure dependent assets are available before the parent asset is ready [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:108-118]().
- **Platform Filtering**: Catalogs are maintained per-platform based on enabled platforms in `m_platformConfig` [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:33-43]().

Sources: [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:27-63](), [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:74-124]()

---

# Page: Asset Processor Internals

# Asset Processor Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/Gem/AssetProcessorGemConfig.setreg
- Code/Framework/AzFramework/AzFramework/Asset/Benchmark/BenchmarkCommands.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Slice/SliceDependencyBrowserComponent.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.h
- Code/Tools/AssetProcessor/AssetBuilder/AssetBuilderApplication.cpp
- Code/Tools/AssetProcessor/assetprocessor_gui_files.cmake
- Code/Tools/AssetProcessor/assetprocessor_static_files.cmake
- Code/Tools/AssetProcessor/assetprocessor_test_files.cmake
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.h
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.h
- Code/Tools/AssetProcessor/native/AssetManager/ControlRequestHandler.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.h
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h
- Code/Tools/AssetProcessor/native/assetprocessor.h
- Code/Tools/AssetProcessor/native/connection/connection.cpp
- Code/Tools/AssetProcessor/native/connection/connection.h
- Code/Tools/AssetProcessor/native/connection/connectionManager.cpp
- Code/Tools/AssetProcessor/native/connection/connectionManager.h
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.cpp
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.h
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.h
- Code/Tools/AssetProcessor/native/tests/AssetCatalog/AssetCatalogUnitTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorMessagesTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/BaseAssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/MissingDependencyScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/PathDependencyManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.h
- Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetdatabase/AssetDatabaseTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/InitialScanSkippingTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/IntermediateAssetTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/TestEventSignal.cpp
- Code/Tools/AssetProcessor/native/tests/assetscanner/AssetScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.h
- Code/Tools/AssetProcessor/native/tests/resourcecompiler/RCJobTest.cpp
- Code/Tools/AssetProcessor/native/tests/utilities/assetUtilsTest.cpp
- Code/Tools/AssetProcessor/native/ui/AssetDetailsPanel.cpp
- Code/Tools/AssetProcessor/native/ui/AssetDetailsPanel.h
- Code/Tools/AssetProcessor/native/ui/BuilderListModel.cpp
- Code/Tools/AssetProcessor/native/ui/BuilderListModel.h
- Code/Tools/AssetProcessor/native/ui/EnabledRelocationTypesModel.cpp
- Code/Tools/AssetProcessor/native/ui/EnabledRelocationTypesModel.h
- Code/Tools/AssetProcessor/native/ui/GoToButtonDelegate.cpp
- Code/Tools/AssetProcessor/native/ui/GoToButtonDelegate.h
- Code/Tools/AssetProcessor/native/ui/JobTreeViewItemDelegate.cpp
- Code/Tools/AssetProcessor/native/ui/JobTreeViewItemDelegate.h
- Code/Tools/AssetProcessor/native/ui/MainWindow.cpp
- Code/Tools/AssetProcessor/native/ui/MainWindow.h
- Code/Tools/AssetProcessor/native/ui/MainWindow.ui
- Code/Tools/AssetProcessor/native/ui/ProductAssetDetailsPanel.cpp
- Code/Tools/AssetProcessor/native/ui/ProductAssetDetailsPanel.h
- Code/Tools/AssetProcessor/native/ui/ProductAssetDetailsPanel.ui
- Code/Tools/AssetProcessor/native/ui/ProductAssetTreeItemData.cpp
- Code/Tools/AssetProcessor/native/ui/ProductDependencyTreeDelegate.cpp
- Code/Tools/AssetProcessor/native/ui/ProductDependencyTreeDelegate.h
- Code/Tools/AssetProcessor/native/ui/ProductDependencyTreeItemData.cpp
- Code/Tools/AssetProcessor/native/ui/ProductDependencyTreeItemData.h
- Code/Tools/AssetProcessor/native/ui/SourceAssetDetailsPanel.cpp
- Code/Tools/AssetProcessor/native/ui/SourceAssetDetailsPanel.ui
- Code/Tools/AssetProcessor/native/ui/style/AssetProcessor.qrc
- Code/Tools/AssetProcessor/native/ui/style/AssetProcessor.qss
- Code/Tools/AssetProcessor/native/ui/style/AssetProcessorConfig.ini
- Code/Tools/AssetProcessor/native/ui/style/AssetsTab.qss
- Code/Tools/AssetProcessor/native/ui/style/Delete.png
- Code/Tools/AssetProcessor/native/ui/style/cached_asset_item.png
- Code/Tools/AssetProcessor/native/ui/style/o3de_assetprocessor_taskbar.svg
- Code/Tools/AssetProcessor/native/unittests/AssetProcessingStateDataUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.h
- Code/Tools/AssetProcessor/native/utilities/AssetServerHandler.cpp
- Code/Tools/AssetProcessor/native/utilities/AssetUtilEBusHelper.h
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.cpp
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.h
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.cpp
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.h
- Code/Tools/AssetProcessor/native/utilities/UuidManager.cpp
- Code/Tools/AssetProcessor/native/utilities/UuidManager.h
- Code/Tools/AssetProcessor/native/utilities/assetUtils.cpp
- Code/Tools/AssetProcessor/native/utilities/assetUtils.h
- Code/Tools/AssetProcessor/testdata/config_regular/AssetProcessorPlatformConfig.setreg
- Code/Tools/AssetProcessor/testdata/config_regular_platform_scanfolder/AssetProcessorPlatformConfig.setreg
- Gems/AtomContent/Sponza/Registry/AssetProcessorPlatformConfig.setreg
- Registry/AssetProcessorPlatformConfig.setreg

</details>



This page provides an in-depth technical overview of the core internal components of the O3DE Asset Processor system. It covers the implementation and responsibilities of `AssetProcessorManager`, `AssetDatabaseConnection`, `UuidManager`, job state caching, path dependency resolution, and the operational modes of the Asset Processor (GUI and batch modes).

These components form the backbone of O3DE's asset pipeline, orchestrating how source assets are scanned, tracked, fingerprinted, processed, and transformed into runtime-ready product assets.

---

## 1. AssetProcessorManager

### 1.1 Overview
`AssetProcessorManager` is the central orchestrator of the Asset Processor subsystem. It is responsible for managing asset jobs, deciding what needs to be processed, caching job states to minimize redundant work, handling source asset relocations, and coordinating dependencies among assets.

Defined in `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-173]()` and implemented in `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-120]`, the class derives from `QObject` for Qt event handling and implements `AssetProcessor::ProcessingJobInfoBus::Handler` as well as metadata update interfaces.

### 1.2 Key Responsibilities
- **Database Connection and Management:** Holds an instance of `AssetDatabaseConnection` (wrapped in a shared pointer) to interact with the underlying SQLite asset database `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:58-63]()`.
- **Job State Caching:** Loads all job entries from the database on startup (`PopulateJobStateCache()`) to reduce database queries and optimize job processing `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:83]`, `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]()`.
- **Path Dependency Management:** Instantiates and owns a `PathDependencyManager` instance to track source and product dependencies `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:76-78]()`.
- **Source File Relocation:** Maintains a `SourceFileRelocator` to handle dynamically moved or renamed source files `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:79]()`.
- **Excluded Folders:** Tracks folders excluded from processing via `ExcludedFolderCache` `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:81]()`.
- **Platform Configuration:** References `PlatformConfiguration` to determine enabled platforms and active build targets `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-57]()`.

Sources: `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-173]()`, `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-120]()`

---

## 2. AssetDatabaseConnection

### 2.1 Overview
`AssetDatabaseConnection` manages the SQLite database connection utilized by the Asset Processor and tools framework. It provides structured methods and pre-compiled SQL statements to query, read, and mutate records related to sources, jobs, products, dependencies, scan folders, and statistics.

Located in `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:9-137]()`, it leverages helper classes from `AzToolsFramework::SQLite` (`MakeSqlQuery`, `SqlParam`) to safely execute parameterized statements.

### 2.2 Responsibilities
- Open, initialize, and validate SQLite database files, ensuring all expected tables (`BuilderInfo`, `Files`, `Jobs`, `LegacySubIDs`, `Products`, `ScanFolders`, `Sources`, etc.) exist and are uncorrupted `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:35-48]()`.
- Provide optimized pre-compiled queries (e.g., `s_queryJobsTablePlatform`, `s_queryProductsTablePlatform`) for fast data retrieval across specific target platforms `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:80-103]()`.
- Support transactional updates and maintain table indices (such as `Jobs_JobRunKey` and `LegacySubIDs_ProductPK`) for efficient lookups.

Sources: `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:9-137]()`, `[Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp:1-134]()`

---

## 3. UuidManager

### 3.1 Overview
`UuidManager` handles the generation, retrieval, and caching of UUIDs for source assets. It implements the `IUuidRequests` interface (`[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26-69]()`) and manages the transition between legacy path-based UUIDs and newer metadata-backed random UUIDs stored in companion `.assetinfo` or metadata files.

Implemented in `[Code/Tools/AssetProcessor/native/utilities/UuidManager.cpp]`, `UuidManager` interacts with `AzToolsFramework::MetadataManager` to persist unique identifiers.

### 3.2 Key Features
- **Canonical vs. Legacy UUIDs:** `GetUuid()` retrieves the canonical UUID for a source asset (generating a random UUID if enabled for the file type), whereas `GetLegacyUuids()` fetches historical path-based alternatives `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:34-36]()`.
- **Caching & Invalidation:** Maintains internal thread-safe maps (`m_uuids` and `m_existingUuids`) linking file paths and UUIDs `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:112-118]()`. Responds to file change and removal notifications via `FileChanged()` and `FileRemoved()` `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:54-58]()`.
- **File Type Generation Rules:** Allows enabling/disabling random UUID generation per file extension (`EnableGenerationForTypes()`, `IsGenerationEnabledForFile()`) `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:59-64]`, `[Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp:50]()`.

Sources: `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26-118]`, `[Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp:23-54]()`

---

## 4. Job State Caching

Job state caching reduces redundant processing by caching job metadata in memory during initialization. As implemented in `AssetProcessorManager::PopulateJobStateCache()` (`[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]()`), the system:

1. Queries all jobs and source records from `AssetDatabaseConnection`.
2. Iterates over job entries (`AzToolsFramework::AssetDatabase::JobDatabaseEntryContainer`) `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:97-102]()`.
3. Reconstructs `JobDesc` and `JobIdentifier` structures using source references, job keys, target platforms, and builder GUIDs `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:112-113]()`.
4. Populates in-memory lookup maps (`m_jobDescToBuilderUuidMap` and `m_jobFingerprintMap`) to quickly evaluate whether a source file's fingerprint matches existing cached job states before dispatching work to builders `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:115-116]()`.

Sources: `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]()`

---

## 5. Path Dependency Resolution

Path dependencies are managed by `PathDependencyManager` (initialized in `AssetProcessorManager` via `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:76-78]()`). 

The dependency manager:
- Monitors relationships between source assets and product dependencies.
- Registers a callback function (`SetDependencyResolvedCallback`) linked to `AssetProcessorManager::EmitResolvedDependency` to react when missing or pending dependencies become available `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:77]()`.
- Automatically triggers re-evaluation or re-queuing of dependent jobs when upstream assets are modified or recompiled.

Sources: `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:76-78]()`

---

## 6. Asset Processor Modes: GUI and Batch

The Asset Processor operates in two primary execution modes managed by specialized application managers:

- **GUI Mode (`GUIApplicationManager`):** Launches a Qt-based graphical interface centered around `MainWindow` (`[Code/Tools/AssetProcessor/native/ui/MainWindow.cpp]`). It provides real-time job status monitoring, asset dependency tree visualization, log inspection, and filterable tables for source, product, and intermediate assets.
- **Batch Mode (`BatchApplicationManager`):** Runs completely headless for CI/CD pipelines, automated build servers, or command-line usage. It initializes core configuration and worker threads without instantiating GUI components, outputting structured logs or machine-readable metrics as configured in `[Registry/AssetProcessorPlatformConfig.setreg:24-36]()`.

Sources: `[Code/Tools/AssetProcessor/native/ui/MainWindow.cpp:1-135]()`, `[Registry/AssetProcessorPlatformConfig.setreg:21-36]()`

---

## 7. Data Flow Summary

```mermaid
sequenceDiagram
    participant SourceScanner as "AssetScanner"
    participant APManager as "AssetProcessorManager"
    participant UuidMgr as "UuidManager"
    participant DBConn as "AssetDatabaseConnection"
    participant PathDep as "PathDependencyManager"
    participant Builders as "AssetBuilderRegistrationBus"

    SourceScanner->>APManager: "OnAssetScannerStatusChange / Found File"
    APManager->>UuidMgr: "GetUuid(SourceAssetReference)"
    UuidMgr-->>APManager: "Canonical AZ::Uuid"
    APManager->>DBConn: "QueryJobState & Fingerprint"
    DBConn-->>APManager: "Existing JobDatabaseEntry"
    APManager->>PathDep: "Resolve path dependencies"
    PathDep-->>APManager: "Dependencies resolved callback"
    APManager->>Builders: "Enqueue job / ProcessJob"
    Builders-->>APManager: "ProcessJobResponse"
    APManager->>DBConn: "Update Database Records"
```

Sources: `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-120]`, `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:83-118]`

---

## 8. Architecture and System Interaction Diagrams

### System Component Architecture
```mermaid
graph TD
    subgraph "Core Managers"
        APManager["AssetProcessorManager"]
        UuidMgr["UuidManager"]
        PathDepMgr["PathDependencyManager"]
    end

    subgraph "Storage & Database"
        AssetDB["AssetDatabaseConnection"]
        MetaMgr["MetadataManager"]
    end

    subgraph "Presentation & Control"
        GUI["MainWindow (GUI Mode)"]
        Batch["BatchApplicationManager (Batch Mode)"]
    end

    APManager --> AssetDB
    APManager --> PathDepMgr
    APManager --> UuidMgr
    UuidMgr --> MetaMgr
    GUI --> APManager
    Batch --> APManager
```

Sources: `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-173]`, `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:83-118]`, `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:9-30]`

---

## 9. Summary Table of Important Classes and Their Roles

| Class Name | File Path | Role |
| :--- | :--- | :--- |
| `AssetProcessorManager` | `Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h` | Central job orchestrator managing state cache, relocations, and builders. |
| `AssetDatabaseConnection` | `Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h` | Encapsulates SQLite database connection, schema checks, and precompiled queries. |
| `UuidManager` | `Code/Tools/AssetProcessor/native/utilities/UuidManager.h` | Manages source asset UUID lookup, generation, and metadata file synchronization. |
| `PathDependencyManager` | `Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.h` | Analyzes and resolves path and asset dependencies. |
| `MainWindow` | `Code/Tools/AssetProcessor/native/ui/MainWindow.h` | Qt-based graphical user interface for monitoring jobs, logs, and asset trees. |

Sources: `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-173]`, `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:9-30]`, `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:83-118]`, `[Code/Tools/AssetProcessor/native/ui/MainWindow.h]`

---

# References / Sources
- `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-120]()`
- `[Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-173]()`
- `[Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:9-137]()`
- `[Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26-118]()`
- `[Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp:23-54]()`
- `[Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp:1-134]()`
- `[Registry/AssetProcessorPlatformConfig.setreg:21-36]()`

---

# Page: Asset Builder SDK and Scene Processing

# Asset Builder SDK and Scene Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/3rdParty/xxhash/CMakeLists.txt
- Code/3rdParty/xxhash/LICENSE.txt
- Code/3rdParty/xxhash/PackageInfo.json
- Code/3rdParty/xxhash/files.cmake
- Code/Editor/Platform/Mac/editor_lib_mac.cmake
- Code/Editor/Util/FileChangeMonitor.cpp
- Code/Editor/WindowObserver_mac.mm
- Code/Framework/AzCore/AzCore/Asset/AssetCommon.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetContainer.h
- Code/Framework/AzCore/AzCore/Asset/AssetInternal/WeakAsset.h
- Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetManager.h
- Code/Framework/AzCore/AzCore/Asset/AssetManager_private.h
- Code/Framework/AzCore/Tests/Asset/AssetCommon.cpp
- Code/Framework/AzCore/Tests/Asset/AssetManagerLoadingTests.cpp
- Code/Framework/AzCore/Tests/Asset/AssetManagerStreamingTests.cpp
- Code/Framework/AzCore/Tests/Asset/BaseAssetManagerTest.cpp
- Code/Framework/AzCore/Tests/Asset/BaseAssetManagerTest.h
- Code/Framework/AzCore/Tests/Asset/TestAssetTypes.h
- Code/Framework/AzCore/Tests/TestCatalog.cpp
- Code/Framework/AzCore/Tests/TestCatalog.h
- Code/Framework/AzToolsFramework/Tests/UI/PropertyAssetCtrlTests.cpp
- Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp
- Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderVariantKey.h
- Gems/EMotionFX/Code/Editor/Platform/Mac/platform_mac.cmake
- Gems/EMotionFX/Code/Tests/ProvidesUI/AnimGraph/AnimGraphModelTests.cpp
- Gems/SurfaceData/Code/Source/Editor/EditorSurfaceDataSystemComponent.cpp
- Gems/SurfaceData/Code/Source/Editor/EditorSurfaceDataSystemComponent.h
- Gems/Terrain/Code/Include/Terrain/TerrainDataConstants.h
- cmake/3rdParty/FindGoogleBenchmark.cmake
- cmake/3rdParty/FindOpenGLInterface.cmake
- cmake/3rdParty/Platform/Android/BuiltInPackages_android.cmake
- cmake/3rdParty/Platform/Emscripten/BuiltInPackages_emscripten.cmake
- cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_aarch64.cmake
- cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_x86_64.cmake
- cmake/3rdParty/Platform/Linux/cmake_linux_files.cmake
- cmake/3rdParty/Platform/Mac/BuiltInPackages_mac.cmake
- cmake/3rdParty/Platform/Mac/BuiltInPackages_mac_arm64.cmake
- cmake/3rdParty/Platform/Mac/OpenGLInterface_mac.cmake
- cmake/3rdParty/Platform/Mac/Python_mac_arm64.cmake
- cmake/3rdParty/Platform/Mac/cmake_mac_files.cmake
- cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake
- cmake/3rdParty/Platform/Windows/cmake_windows_files.cmake
- cmake/3rdParty/Platform/iOS/BuiltInPackages_ios.cmake
- cmake/3rdParty/cmake_files.cmake

</details>



This page details the Asset Builder SDK (ABSDK) interfaces, the patterns for registering builders, the SceneAPI and SceneProcessing pipeline for importing 3D models, and the mesh optimization component. It covers how source assets are processed into runtime-ready products, focusing on the transformation of 3D models.

## Asset Builder SDK Interfaces and Registration

The Asset Builder SDK provides the framework for creating custom asset builders that integrate with the Asset Processor. Builders are responsible for taking source assets (e.g., `.fbx`, `.png`) and converting them into engine-consumable product assets (e.g., `.azmodel`, `.azmaterial`, `.dds`).

### Core Concepts

*   **`AssetBuilderSDK::AssetBuilder`**: The base class for all asset builders. Derived classes implement the `ProcessJob` method to perform the actual asset conversion.
*   **`AssetBuilderSDK::ProcessJobRequest`**: Contains information about the source asset to be processed, including its path, platform, and job parameters.
*   **`AssetBuilderSDK::ProcessJobResponse`**: Returned by the builder, containing details about the generated product assets, their dependencies, and any errors or warnings.
*   **`AssetBuilderSDK::ProductPathDependency`**: Represents a dependency of a product asset on another file, which can be either a source file or another product file [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:53-85]().
*   **`AssetBuilderSDK::ComponentTags::AssetBuilder`**: A tag used in component reflection data (`AZ::Edit::Attributes::SystemComponetTags`) to automatically register components as asset builders on Asset Builder startup [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:109-112]().

### Builder Registration

Builders are typically registered as components within a Gem or the engine itself. The `ModelAssetBuilderComponent` is an example of a builder that processes 3D models [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:9-10]().

The `InitializeSerializationContext()` function in `AssetBuilderSDK` is crucial for ensuring that all Asset Builder SDK structures are properly reflected for serialization [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:143-145](). This is called by standalone builders, and automatically handled when running within the Asset Processor.

### SubIDs for Product Identification

The Asset Builder SDK uses `SubIDs` to uniquely identify specific output products generated from a single source asset. These are 32-bit unsigned integers with various bits reserved for different purposes:
*   `SUBID_MASK_ID`: Masks the primary ID, allowing up to 64k unique sub-IDs [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:44]().
*   `SUBID_MASK_LOD_LEVEL`: Masks the Level of Detail (LOD) level, supporting up to 15 LODs (starting from 1) [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:45]().
*   `SUBID_LOD_LEVEL_SHIFT`: The bit shift for the LOD level [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:46]().
*   `SUBID_FLAG_DIFF`: Indicates a 'diff' map [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:47]().
*   `SUBID_FLAG_ALPHA`: Indicates an alpha mip or channel [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:48]().

Functions like `GetSubID_ID()`, `GetSubID_LOD()`, and `ConstructSubID()` are provided to manipulate these packed SubIDs [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:51-75]().

Sources:
* [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:53-85]()
* [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:109-112]()
* [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:143-145]()
* [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:44-48]()
* [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp:51-75]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:9-10]()

## SceneAPI and SceneProcessing Pipeline for 3D Model Import

The SceneAPI and SceneProcessing pipeline is responsible for importing 3D models from various source formats (e.g., FBX) and preparing them for use in O3DE. This involves parsing the source file, extracting relevant data, applying rules, and generating intermediate data structures that can then be consumed by asset builders.

### Key Components

*   **`SceneAPI::SceneCore::Containers::Scene`**: Represents the parsed content of a source asset, containing a hierarchical graph of nodes and associated data [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:30]().
*   **`SceneAPI::SceneCore::Containers::SceneGraph`**: The core data structure within a `Scene`, representing the hierarchical relationships between elements in the imported model [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:83]().
*   **`SceneAPI::SceneCore::DataTypes::IMeshData`**: An interface for mesh data within the SceneAPI [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:87]().
*   **`SceneAPI::SceneCore::DataTypes::Rules`**: A set of interfaces for various rules that can be applied during scene processing, such as `ICoordinateSystemRule`, `ISkinRule`, `IClothRule`, `ITagRule`, and `ILodRule` [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:37-40](), [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:86]().
*   **`SceneAPI::SceneCore::Events::GenerateEventContext`**: Context for events triggered during the generation phase of scene processing [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:95]().
*   **`SceneAPI::SceneCore::Events::ProcessingResult`**: An enum indicating the outcome of a processing step (e.g., `Success`, `Failure`, `Ignored`) [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:94]().

### Model Asset Builder Component (`ModelAssetBuilderComponent`)

The `ModelAssetBuilderComponent` is a crucial part of the 3D model import pipeline. It binds to the `BuildModel` call and is responsible for converting SceneAPI data into RPI (Render Pipeline Interface) model assets [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:110-111]().

This component handles:
*   **LOD Generation**: It supports automatic LOD generation based on naming conventions (e.g., "lodN", "lod_N") [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:114-149]() and can generate new LODs using mesh optimization techniques [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:151-164]().
*   **Mesh Merging**: By default, it attempts to merge meshes to reduce the number of buffers, which is generally good for rendering performance [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:56-65]().
*   **Vertex Layout Handling**: It can be configured to treat mismatched vertex layouts as errors [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:85-93]().
*   **Mesh Optimization**: It integrates with `meshoptimizer` for index and vertex buffer compression [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:49](), [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:105]().

### Scene Processing Flow

The general flow for 3D model import involves:

1.  **Source Asset Parsing**: The Asset Processor identifies a 3D model source file (e.g., `.fbx`).
2.  **SceneAPI Import**: The SceneAPI parses the source file into a `Scene` object, which contains a `SceneGraph` representing the model's hierarchy and data.
3.  **Rule Application**: Various rules defined in `SceneAPI::SceneCore::DataTypes::Rules` are applied to the scene data. These rules can modify the scene, extract specific data, or define how the asset should be processed (e.g., LOD rules, skinning rules).
4.  **Generation Events**: `GenerateEventContext` events are triggered, allowing components like `MeshOptimizerComponent` to process the scene data.
5.  **Asset Builder Processing**: The `ModelAssetBuilderComponent` receives the processed scene data and converts it into RPI-specific model assets (`ModelAsset`, `ModelLodAsset`, `SkinMetaAsset`, `BufferAsset`) [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:23-27]().
6.  **Product Asset Output**: The builder outputs the final product assets, which are then stored in the Asset Database.

#### Scene Processing Pipeline Diagram

```mermaid
graph TD
    A["Source 3D Model"] --> B("Asset Processor")
    B --> C["SceneAPI Import"]
    C --> D["SceneAPI::SceneCore::Containers::Scene"]
    D --> E["SceneAPI::SceneCore::Containers::SceneGraph"]
    E --> F["Apply SceneAPI Rules"]
    F --> G["ICoordinateSystemRule"]
    F --> H["ISkinRule"]
    F --> I["ILodRule"]
    F --> J["IClothRule"]
    F --> K["ITagRule"]
    E --> L["GenerateEventContext"]
    L --> M["MeshOptimizerComponent"]
    M --> N["Optimized Mesh Data"]
    N --> O["ModelAssetBuilderComponent"]
    O --> P["ModelAsset"]
    O --> Q["ModelLodAsset"]
    O --> R["SkinMetaAsset"]
    O --> S["BufferAsset"]
    P --> T["Asset Database"]
    Q --> T
    R --> T
    S --> T
    T --> U["Runtime Engine"]
```

Sources:
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:23-27]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:30]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:37-40]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:49]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:56-65]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:85-93]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:105]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:110-111]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:114-149]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:151-164]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:83]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:86]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:87]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:94]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:95]()

## Mesh Optimizer Component

The `MeshOptimizerComponent` is a `SceneAPI::SceneCore::GenerationComponent` that processes mesh data within the SceneAPI pipeline to optimize it for rendering [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:96](). It leverages the `meshoptimizer` library for various optimizations.

### Optimization Techniques

The component performs several mesh optimization steps:

1.  **Vertex Welding**: It can weld nearby vertices, effectively reducing vertex count, especially when blend shapes are not present. This is controlled by a `positionTolerance` parameter [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:115-143](). The `Vector3Map` class is used to map original vertex indices to welded vertex indices [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:108-112]().
2.  **Vertex Cache Optimization**: Reorders vertices to improve vertex cache locality, which can lead to better GPU performance.
3.  **Overdraw Optimization**: Reorders triangles to reduce overdraw, improving performance by minimizing redundant pixel shading.
4.  **Index Buffer Optimization**: Compresses the index buffer to reduce memory footprint and improve transfer speeds.
5.  **Vertex Buffer Optimization**: Compresses the vertex buffer.

### Integration with `meshoptimizer`

The `ModelAssetBuilderComponent` explicitly sets up custom allocation functions for `meshoptimizer` using `azmalloc` and `azfree` to ensure memory is managed by O3DE's memory system [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:76-83]().

### Mesh Builder Classes

The `MeshOptimizerComponent` utilizes a set of `MeshBuilder` classes to construct and manipulate mesh data during optimization:
*   `MeshBuilder`: The core class for building and optimizing meshes.
*   `MeshBuilderSkinningInfo`: Handles skinning data.
*   `MeshBuilderVertexAttributeLayers`: Manages different vertex attributes (e.g., colors, UVs, tangents, bitangents, skin influences) [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:67-68]().

These `MeshBuilder` classes are templated to handle various data types for vertex attributes, such as `AZ::SceneAPI::DataTypes::Color` for vertex colors and `AZ::SceneAPI::DataTypes::ISkinWeightData::Link` for skinning influences [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:72-77]().

#### Mesh Optimization Process Diagram

```mermaid
graph TD
    A["SceneGraph"] --> B["MeshOptimizerComponent::Process"]
    B --> C["Extract IMeshData"]
    C --> D["CheckBlendShapes"]
    D --> E["Vertex Welding Vector3Map"]
    E --> F["MeshBuilderVertexAttributeLayers"]
    F --> G["meshoptimizer::optimize_vertex_cache"]
    G --> H["meshoptimizer::optimize_overdraw"]
    H --> I["meshoptimizer::optimize_index_buffer"]
    I --> J["meshoptimizer::optimize_vertex_buffer"]
    J --> K["Update SceneGraph"]
    K --> L["ProcessingResult::Success"]
```

Sources:
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:49]()
* [Gems/Atom/RPI/Code/Source/RPI.Builders/Model/ModelAssetBuilderComponent.cpp:76-83]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:67-68]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:72-77]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:96]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:108-112]()
* [Gems/SceneProcessing/Code/Source/Generation/Components/MeshOptimizer/MeshOptimizerComponent.cpp:115-143]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Assets/CMakeLists.txt
- CMakeLists.txt
- Code/Framework/AzCore/Platform/Common/Apple/AzCore/Module/DynamicModuleHandle_Apple.cpp
- Code/LauncherUnified/CMakeLists.txt
- Gems/Atom/Feature/Common/Assets/Shaders/PostProcessing/MotionBlur.shadervariantlist
- Registry/CMakeLists.txt
- Tools/LyTestTools/CMakeLists.txt
- Tools/RemoteConsole/CMakeLists.txt
- cmake/ConfigurationTypes.cmake
- cmake/Install.cmake
- cmake/LYWrappers.cmake
- cmake/Platform/Android/RuntimeDependencies_android.cmake
- cmake/Platform/Common/Install_common.cmake
- cmake/Platform/Common/RuntimeDependencies_common.cmake
- cmake/Platform/Common/runtime_dependencies_common.cmake.in
- cmake/Platform/Linux/Install_linux.cmake
- cmake/Platform/Linux/RuntimeDependencies_linux.cmake
- cmake/Platform/Linux/runtime_dependencies_linux.cmake.in
- cmake/Platform/Mac/InstallUtils_mac.cmake.in
- cmake/Platform/Mac/Install_mac.cmake
- cmake/Platform/Mac/LYWrappers_mac.cmake
- cmake/Platform/Mac/RuntimeDependencies_mac.cmake
- cmake/Platform/Mac/runtime_dependencies_mac.cmake.in
- cmake/Platform/Windows/RuntimeDependencies_windows.cmake
- cmake/Policy.cmake
- cmake/cmake_files.cmake
- cmake/install/ConfigurationType_config.cmake.in
- cmake/install/ConfigurationTypes.cmake
- cmake/install/Copyright.in
- cmake/install/InstalledTarget.in
- python/CMakeLists.txt
- scripts/CMakeLists.txt
- scripts/build/Platform/Linux/build_linux.sh
- scripts/build/Platform/Mac/build_mac.sh
- scripts/build/Platform/Windows/build_windows.cmd
- scripts/license_scanner/CMakeLists.txt
- scripts/o3de/CMakeLists.txt
- scripts/o3de/Platform/Linux/o3de_install_linux.cmake

</details>



## Purpose and Scope

This document provides a high-level overview of O3DE's development infrastructure, which coordinates multi-platform build orchestration, automated testing, third-party dependency resolution, and packaging across Windows, Linux, macOS, iOS, and Android. 

As a parent architectural overview, this page summarizes core subsystems and points to dedicated child pages for deep technical details:
- **CI/CD Pipeline**: For Jenkins-based orchestrations, multi-platform build pipelines, EBS volume management, artifact handling, GitHub Actions, and containerized Linux builds, see [CI/CD Pipeline](#5.1).
- **Third Party Dependency Management**: For package manifests, `ly_associate_package` hooks, SHA256 integrity checks, and platform configurations, see [Third Party Dependency Management](#5.2).
- **Build System**: For CMake initialization, compiler/linker settings, install layouts, settings registries, launcher creation, and Python/Android tooling, see [Build System](#5.3).
- **Testing Infrastructure**: For the `LyTestTools` Python framework, Test Impact Analysis Framework (TIAF), hydra-pattern editor tests, and pytest organization, see [Testing Infrastructure](#5.4).

---

## Build System Architecture

O3DE relies on a modular CMake architecture anchored by the root `CMakeLists.txt` script [CMakeLists.txt:1-159](). The build system incorporates the Platform Abstraction Layer (PAL), target wrappers (`ly_add_target`), and automated runtime dependency gathering to prepare executables, dynamic libraries, and assets for deployment.

### System-to-Code Mapping: Build Initialization

The following diagram bridges the high-level build configuration concepts to the precise CMake scripts responsible for initialization and target discovery.

```mermaid
graph TD
    subgraph "Natural Language"
        EngineInit["Engine Configuration"]
        PlatformAbstraction["Platform Abstraction Layer"]
        TargetDiscovery["Target & Subdirectory Discovery"]
    end

    subgraph "Code Entity Space"
        RootCMake["CMakeLists.txt"]
        PALModule["cmake/PAL.cmake"]
        GenSettings["cmake/GeneralSettings.cmake"]
        DepsModule["cmake/Dependencies.cmake"]
        GemsModule["cmake/Gems.cmake"]
        SubdirsModule["cmake/Subdirectories.cmake"]
    end

    EngineInit --> RootCMake
    RootCMake --> PALModule
    PALModule --> GenSettings
    GenSettings --> DepsModule
    DepsModule --> GemsModule
    GemsModule --> SubdirsModule
    SubdirsModule --> RootCMake
```
**Sources:** [CMakeLists.txt:80-106](), [cmake/PAL.cmake:36-40](), [cmake/Gems.cmake:59-104]()

For comprehensive details on compiler flags, platform toolchains, and CMake wrappers, see [Build System](#5.3).

---

## Packaging and Runtime Dependencies

The infrastructure handles target installation and packaging through CPack and custom CMake installation helpers. Runtime dependencies—such as imported third-party binaries, dynamic libraries, and configuration files—are recursively resolved and copied to target output directories or bundles during the build and install phases.

### System-to-Code Mapping: Installation and Packaging Pipeline

The diagram below connects the dependency resolution and installation concepts to their underlying implementation files.

```mermaid
graph TD
    subgraph "Natural Language"
        InstallWrapper["Installation Wrapper"]
        CommonInstall["Common Install Layouts"]
        RuntimeCopy["Runtime Dependency Resolution"]
    end

    subgraph "Code Entity Space"
        InstallCmd["cmake/Install.cmake"]
        InstallCommon["cmake/Platform/Common/Install_common.cmake"]
        RuntimeCommon["cmake/Platform/Common/RuntimeDependencies_common.cmake"]
        PackagingCmd["cmake/Packaging.cmake"]
    end

    InstallWrapper --> InstallCmd
    InstallCmd --> InstallCommon
    InstallCommon --> RuntimeCommon
    InstallCommon --> PackagingCmd
```
**Sources:** [cmake/Install.cmake:11-35](), [cmake/Platform/Common/Install_common.cmake:60-120](), [cmake/Platform/Common/RuntimeDependencies_common.cmake:34-53]()

---

## Dependency Management & Build Optimizations

External libraries and assets are integrated using O3DE's package management system. 

- **Package Association**: Libraries are associated via `ly_associate_package` and located using helper routines defined in `cmake/3rdParty.cmake` [cmake/3rdParty.cmake:60-74]().
- **Integrity & Compliance**: Package downloads are validated via SHA256 hashes, and compliance tooling (`LicenseScan.cmake`) aggregates notices during CPack packaging [cmake/Packaging.cmake:113-123]().
- **Compiler Launchers & Caching**: Developer iteration speed is accelerated via integrated support for `ccache` and `sccache` configured during early build initialization [CMakeLists.txt:85]().
- **Unity Builds**: Enabled via the `LY_UNITY_BUILD` option where supported by target platforms (`PAL_TRAIT_BUILD_UNITY_SUPPORTED`) [cmake/LYWrappers.cmake:9-20]().

For deeper information regarding third-party packages, see [Third Party Dependency Management](#5.2). For CI/CD build orchestration, see [CI/CD Pipeline](#5.1). For testing frameworks, see [Testing Infrastructure](#5.4).

**Sources:** [cmake/3rdParty.cmake:60-74](), [cmake/Packaging.cmake:113-123](), [CMakeLists.txt:85](), [cmake/LYWrappers.cmake:9-20]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .automatedtesting.json
- .github/scripts/free-macos-disk-space.sh
- .github/workflows/android-build.yml
- .github/workflows/ar.yml
- .github/workflows/ios-build.yml
- .github/workflows/linux-build.yml
- .github/workflows/mac-build.yml
- .github/workflows/windows-build.yml
- .gitignore
- Code/Framework/AzAndroid/CMakeLists.txt
- Code/Framework/AzCore/AzCore/Math/Geometry3DUtils.cpp
- Code/Framework/AzCore/Tests/Math/Geometry3DUtilsTests.cpp
- Code/Framework/AzFramework/Platform/Android/AzFramework/Application/Application_Android.cpp
- Code/Framework/AzFramework/Platform/Linux/platform_nativeui_linux.cmake
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManagerInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/ActionManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/EditorAction.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Action/EditorAction.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManagerInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/HotKey/HotKeyManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/Menu/MenuManagerInternalInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ToolBar/ToolBarManagerInternalInterface.h
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerTests.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/HotKeyManagerTests.cpp
- Code/Framework/CMakeLists.txt
- Code/LauncherUnified/StaticModules.in
- Code/Tools/Android/CMakeLists.txt
- Code/Tools/Android/ProjectBuilder/AndroidManifest.xml
- Code/Tools/Android/ProjectBuilder/build.gradle.in
- Code/Tools/Android/ProjectBuilder/gradle.properties.in
- Code/Tools/Android/ProjectBuilder/local.properties.in
- Code/Tools/Android/ProjectBuilder/root.build.gradle.in
- Code/Tools/Android/ProjectGenerator/config_data.py
- Code/Tools/CMakeLists.txt
- Code/Tools/CrashHandler/CMakeLists.txt
- Code/Tools/CrashHandler/Support/CMakeLists.txt
- Code/Tools/CrashHandler/Tools/CMakeLists.txt
- Code/Tools/CrashHandler/Uploader/src/CrashUploader.cpp
- Docker/Dockerfile
- Docker/README.md
- Docker/entrypoint.sh
- Gems/CrashReporting/Code/CMakeLists.txt
- cmake/OutputDirectory.cmake
- cmake/Platform/Android/LYWrappers_android.cmake
- cmake/Platform/Android/StripDebugSymbols.cmake
- cmake/Platform/Android/Toolchain_android.cmake
- cmake/Tools/Platform/Android/android_deployment.py
- cmake/Tools/Platform/Android/android_post_build.py
- cmake/Tools/Platform/Android/android_support.py
- cmake/Tools/Platform/Android/deploy_android.py
- cmake/Tools/Platform/Android/generate_android_project.py
- cmake/Tools/Platform/Android/unit_test_android_deployment.py
- cmake/Tools/Platform/Android/unit_test_android_post_build.py
- cmake/Tools/Platform/Android/unit_test_generate_android_project.py
- cmake/Tools/common.py
- cmake/Tools/layout_tool.py
- scripts/build/Jenkins/Jenkinsfile
- scripts/build/Jenkins/o3de.json
- scripts/build/Platform/Android/build_config.json
- scripts/build/Platform/Android/gradle_linux.sh
- scripts/build/Platform/Android/gradle_windows.cmd
- scripts/build/Platform/Android/pipeline.json
- scripts/build/Platform/Android/run_test_on_android_simulator.py
- scripts/build/Platform/Linux/build_config.json
- scripts/build/Platform/Linux/pipeline.json
- scripts/build/Platform/Mac/build_config.json
- scripts/build/Platform/Mac/pipeline.json
- scripts/build/Platform/Windows/build_config.json
- scripts/build/Platform/Windows/pipeline.json
- scripts/build/Platform/iOS/build_config.json
- scripts/build/Platform/iOS/pipeline.json
- scripts/build/bootstrap/incremental_build_util.py
- scripts/build/build_node/Platform/Linux/install-ubuntu-android-tools.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-awscli.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-build-tools.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-git.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu.sh
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-bionic.txt
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-jammy.txt
- scripts/build/build_node/Platform/Linux/package-list.ubuntu-noble.txt
- scripts/build/build_node/Platform/Mac/init-setup.sh
- scripts/build/build_node/Platform/Mac/install-jdk.sh
- scripts/build/build_node/Platform/Mac/install-python.sh
- scripts/build/build_node/Platform/Mac/install-xcode.sh
- scripts/build/build_node/Platform/Mac/jenkins-self-register-mac.sh
- scripts/build/build_node/Platform/Windows/init-node-setup.ps1
- scripts/build/build_node/Platform/Windows/install-windows-android.ps1
- scripts/build/build_node/Platform/Windows/install-windows-buildtools.ps1
- scripts/build/build_node/Platform/Windows/install-windows-openssh.ps1
- scripts/build/build_node/Platform/Windows/install-windows-python3.ps1
- scripts/build/build_node/Platform/Windows/install-windows-vsbuildtools.ps1
- scripts/build/build_node/Platform/Windows/install-windows.bat
- scripts/build/ci_build.py
- scripts/build/tools/delete_inactive_ebs.py
- scripts/o3de/o3de/android_support.py
- scripts/o3de/tests/test_android.py
- scripts/o3de/tests/test_android_support.py

</details>



## Purpose and Scope

This document describes O3DE's continuous integration and continuous deployment (CI/CD) infrastructure, primarily focusing on the Jenkins-based orchestration system and the GitHub Actions workflows used for automated reviews (AR). It covers multi-platform build orchestration, incremental build optimization using AWS EBS volumes, Docker-based Linux builds, testing frameworks, and artifact management.

## Architecture Overview

The CI/CD system is built around Jenkins orchestration with platform-specific build agents, JSON-based configuration files, and AWS infrastructure for incremental builds. Additionally, GitHub Actions provides validation for pull requests across Windows, Linux, and Android.

### System Components and Data Flow

```mermaid
graph TB
    subgraph "Jenkins Orchestration"
        Jenkinsfile["Jenkinsfile<br/>(scripts/build/Jenkins/Jenkinsfile)"]
        PipelineConfig["o3de.json<br/>(scripts/build/Jenkins/o3de.json)"]
        BuildConfigs["build_config.json<br/>(scripts/build/Platform/OS/build_config.json)"]
    end
    
    subgraph "GitHub Actions (AR)"
        GHA_Win["windows-build.yml"]
        GHA_Linux["linux-build.yml"]
        GHA_Android["android-build.yml"]
    end
    
    subgraph "Build Agents & Environments"
        WindowsAgent["Windows Agent<br/>(Visual Studio 2019/2022)"]
        LinuxAgent["Linux Agent<br/>(Ubuntu + Clang/GCC)"]
    end
    
    subgraph "Incremental Build Infrastructure"
        EBSScript["incremental_build_util.py"]
        EBSVolume["EBS Volumes<br/>(Mounted at /data or D:\\)"]
        CCache["ccache<br/>(Compiler Cache)"]
    end
    
    Jenkinsfile --> PipelineConfig
    Jenkinsfile --> BuildConfigs
    
    GHA_Win --> CCache
    GHA_Linux --> CCache
    
    WindowsAgent --> EBSScript
    LinuxAgent --> EBSScript
    EBSScript --> EBSVolume
    
    subgraph "Execution Steps"
        PreBuild["PreBuildCommonSteps<br/>Mount, Checkout, Register"]
        BuildStep["Build<br/>CMake + Native Build"]
        TestStep["Testing<br/>CTest, PyTest"]
        PostBuild["Post-Build<br/>Metrics, Artifacts"]
    end
    
    EBSVolume --> PreBuild
    PreBuild --> BuildStep
    BuildStep --> TestStep
    PostBuild --> S3Artifacts["S3 Artifact Storage"]
```

Sources: [scripts/build/Jenkins/Jenkinsfile:13-26](), [scripts/build/bootstrap/incremental_build_util.py:31-34](), [.github/workflows/linux-build.yml:9-53]()

## Pipeline Configuration System

The CI/CD system uses a layered configuration approach with JSON files defining pipeline behavior and build jobs.

### Configuration Hierarchy and Functions

| Component | File / Entity | Description |
|-----------|---------------|-------------|
| Root Config | [scripts/build/Jenkins/o3de.json]() | Entry point for all platform configurations. |
| Platform Config | `build_config.json` | Defines specific jobs like `profile`, `debug`, and `test_cpu_profile`. |
| Orchestrator | [scripts/build/Jenkins/Jenkinsfile]() | Groovy script managing the global lifecycle. |
| Core Function | `LoadPipelineConfig` | Loads JSON configs and platform-specific environment overrides. [scripts/build/Jenkins/Jenkinsfile:170-185]() |
| Core Function | `IsJobEnabled` | Determines if a job runs based on branch tags (e.g., `default`, `snapshot`). [scripts/build/Jenkins/Jenkinsfile:143-153]()

### Build Job Schema (Example: Windows)
Jobs are defined with commands and parameters that map directly to CMake variables. For instance, the `profile` job on Windows uses:
- **COMMAND**: `build_windows.cmd` [scripts/build/Platform/Windows/build_config.json:158-158]()
- **CMAKE_OPTIONS**: Includes `-DCMAKE_SYSTEM_VERSION=10.0` and instrumentation for Test Impact Analysis via `%TEST_IMPACT_WIN_BINARY%`. [scripts/build/Platform/Windows/build_config.json:162-162]()

Sources: [scripts/build/Platform/Windows/build_config.json:1-167](), [scripts/build/Platform/Linux/build_config.json:1-132](), [scripts/build/Jenkins/Jenkinsfile:170-185]()

## Incremental Build Optimization

O3DE utilizes two primary methods for speeding up builds: AWS EBS Volume persistence for Jenkins and `ccache` for GitHub Actions.

### EBS Volume Management
The `incremental_build_util.py` script manages AWS EBS volumes to maintain persistent `build/` and `3rdParty/` directories across Jenkins nodes.

- **Mount Points**: Windows uses `D:\` while Linux uses `/data`. [scripts/build/bootstrap/incremental_build_util.py:31-34]()
- **Snapshot Logic**: Volumes can be created from snapshots of the branch specified in the `-snapshot-hint` parameter. [scripts/build/bootstrap/incremental_build_util.py:123-123]()
- **Mount Name**: Generated using the pattern `{repo}_{project}_{pipeline}_{branch}_{platform}_{build_type}` by the `get_mount_name` function. [scripts/build/bootstrap/incremental_build_util.py:157-160]()

### Compiler Caching (ccache)
GitHub Actions workflows implement `ccache` to persist object files across PR updates.
- **Linux/Android**: Configured with a 10GB limit and stored in the workspace `.ccache` directory using `chocobo1/setup-ccache-action`. [.github/workflows/linux-build.yml:102-116](), [.github/workflows/android-build.yml:104-116]()
- **Windows**: Integrated via Chocolatey's `ccache.exe` and configured for the MSVC environment. [.github/workflows/windows-build.yml:48-51](), [.github/workflows/windows-build.yml:99-114]()

Sources: [scripts/build/bootstrap/incremental_build_util.py:23-34](), [scripts/build/bootstrap/incremental_build_util.py:157-160](), [.github/workflows/windows-build.yml:99-114](), [.github/workflows/linux-build.yml:102-116]()

## Linux Build Environment

Linux builds are standardized using specific package lists to ensure environment parity across Ubuntu distributions (Bionic, Focal, Jammy, Noble).

### Build Tool Provisioning
- **Compilers**: Clang 12 is the primary compiler for Ubuntu 18.04 and 20.04. [scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt:5-5]()
- **Dependencies**: Includes X11/XCB libraries for UI (e.g., `libxcb-xinerama0`, `libxkbcommon-dev`) and Wayland protocols. [scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt:13-20](), [scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt:39-42]()
- **Build System**: Uses `ninja-build` and `cmake` version 3.22.1. [scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt:4-7]()

### Multi-Config Linux Jobs
Linux configurations support `Ninja Multi-Config` to allow switching between `debug` and `profile`.
- **Parallelism**: Link jobs are limited via `-DLY_PARALLEL_LINK_JOBS=4` to prevent OOM (Out of Memory) errors during heavy linking. [scripts/build/Platform/Linux/build_config.json:112-112]()
- **GCC Support**: A specific `profile_gcc_nounity` job exists for GCOV coverage testing using `gcc` and `g++`. [scripts/build/Platform/Linux/build_config.json:133-147]()

Sources: [scripts/build/build_node/Platform/Linux/package-list.ubuntu-focal.txt:1-42](), [scripts/build/Platform/Linux/build_config.json:112-147]()

## Testing and Metrics Framework

The CI/CD pipeline executes both native C++ tests (via CTest) and Python-based tests (via PyTest).

### Test Execution Flow

```mermaid
graph LR
    subgraph "Native Testing"
        CTest["CTest Execution"]
        CTestXML["ctest_metrics_xml_to_csv.py"]
    end
    
    subgraph "Python Testing"
        PyTest["PyTest Execution"]
        PyTestXML["pytest_metrics_xml_to_csv.py"]
    end
    
    subgraph "Test Impact Analysis (TIAF)"
        TIAF["tiaf_driver.py"]
        TIAF_Config["tiaf.json"]
    end
    
    CTest --> CTestXML
    PyTest --> PyTestXML
    CTestXML --> Upload["upload_metrics_windows.cmd"]
    PyTestXML --> Upload
    TIAF --> CTest
```

Sources: [scripts/build/Platform/Windows/build_config.json:13-51](), [scripts/build/Platform/Windows/build_config.json:98-121]()

### Key Testing Entities
- **Test Impact Analysis (TIAF)**: Uses `tiaf_driver.py` to run only tests affected by code changes, utilizing S3-stored Mars indexes and `tiaf.json` configuration. [scripts/build/Platform/Windows/build_config.json:105-107]()
- **Metrics Collection**: Results from `Testing/csv` are processed by `ctest_metrics_xml_to_csv.py` and uploaded to internal dashboards using `upload_metrics`. [scripts/build/Platform/Windows/build_config.json:17-35]()
- **Test Suites**: Standardized suites include `SUITE_smoke` and `SUITE_main`, excluding GPU-required tests on standard runners via `-LE "REQUIRES_gpu"`. [scripts/build/Platform/Windows/build_config.json:49-49]()

Sources: [scripts/build/Platform/Windows/build_config.json:13-51](), [scripts/build/Platform/Windows/build_config.json:98-121]()

## GitHub Actions Workflows

GitHub Actions (GHA) serves as the primary Automated Review (AR) system for community contributions, defined in `ar.yml`.

### Workflow Specializations
- **Windows**: Uses `setup-dev-drive` to create a 130GB VHDX-based Dev Drive for high-performance I/O. [.github/workflows/windows-build.yml:71-79]()
- **Android**: Cross-compiles using the Android NDK (specified by `NDK_VERSION`) and Gradle (specified by `GRADLE_VERSION`). [.github/workflows/ar.yml:51-54]() The `android_support.py` script defines key Android settings like `SETTINGS_NDK_VERSION` and `SETTINGS_GRADLE_PLUGIN_VERSION`. [cmake/Tools/Platform/Android/android_support.py:40-44]()
- **Resource Management**: Workflows include a "Maximize build space" step using `easimon/maximize-build-space` to free up space for O3DE builds. [.github/workflows/linux-build.yml:74-85]()

### Artifact Management
GHA workflows use `actions/download-artifact` and `actions/upload-artifact` to pass build results. If a rerun is detected via `GITHUB_RUN_ATTEMPT`, the workflow can reuse existing artifacts. [.github/workflows/linux-build.yml:117-130](), [.github/workflows/linux-build.yml:151-160]()

Sources: [.github/workflows/windows-build.yml:71-79](), [.github/workflows/linux-build.yml:74-85](), [.github/workflows/ar.yml:49-55](), [.github/workflows/linux-build.yml:117-160](), [cmake/Tools/Platform/Android/android_support.py:40-44]()

## Platform Configuration Matrix

| Platform | Compiler / Toolset | Build Generator | Primary CI Environment |
|----------|-------------------|-----------------|------------------------|
| Windows | MSVC (`v143`) | Ninja / MSBuild | Jenkins / GHA (Windows-2022) |
| Linux | Clang 18 / GCC 13 | Ninja Multi-Config | Jenkins (Docker) / GHA (Ubuntu-22.04) |
| Android | Clang (NDK `27.3.x`) | Ninja / Gradle | GHA (Linux Host) |
| iOS | Xcode | Xcode | Jenkins (Mac Agent) |

Sources: [.github/workflows/ar.yml:49-55](), [scripts/build/Platform/Linux/build_config.json:112-115](), [.github/workflows/linux-build.yml:156-157]()

---

# Page: Third Party Dependency Management

# Third Party Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/3rdParty/xxhash/CMakeLists.txt
- Code/3rdParty/xxhash/LICENSE.txt
- Code/3rdParty/xxhash/PackageInfo.json
- Code/3rdParty/xxhash/files.cmake
- Code/Editor/Platform/Mac/editor_lib_mac.cmake
- Code/Editor/Util/FileChangeMonitor.cpp
- Code/Editor/WindowObserver_mac.mm
- Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.cpp
- Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/Findassimp.cmake
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/Installer/Findassimp.cmake
- Code/Tools/SceneAPI/SDKWrapper/3rdParty/tinyusd-include.patch
- Code/Tools/SceneAPI/SDKWrapper/CMakeLists.txt
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/Clang/PAL_assimp_clang.cmake
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/GCC/PAL_assimp_gcc.cmake
- Code/Tools/SceneAPI/SDKWrapper/Platform/Common/MSVC/PAL_assimp_msvc.cmake
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Shader/ShaderVariantKey.h
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/.gitignore
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/3rdParty/Python/Lib/3.x/3.10.x/.gitignore
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/3rdParty/Python/Lib/3.x/3.10.x/site-packages/stub
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/SDK/Maya/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/SDK/readme.md
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/resources/python/__init__.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/DCC/Substance/start.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/Tools/Resources/py27/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/foundation.py
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/python.sh
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/requirements.txt
- Gems/AtomLyIntegration/TechnicalArt/DccScriptingInterface/return_sys_version.py
- Gems/EMotionFX/Code/Editor/Platform/Mac/platform_mac.cmake
- Gems/EMotionFX/Code/Tests/ProvidesUI/AnimGraph/AnimGraphModelTests.cpp
- LICENSE.txt
- LICENSE_APACHE2.TXT
- LICENSE_MIT.TXT
- README.md
- cmake/3rdParty/FindGoogleBenchmark.cmake
- cmake/3rdParty/FindOpenGLInterface.cmake
- cmake/3rdParty/Platform/Android/BuiltInPackages_android.cmake
- cmake/3rdParty/Platform/Emscripten/BuiltInPackages_emscripten.cmake
- cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_aarch64.cmake
- cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_x86_64.cmake
- cmake/3rdParty/Platform/Linux/cmake_linux_files.cmake
- cmake/3rdParty/Platform/Mac/BuiltInPackages_mac.cmake
- cmake/3rdParty/Platform/Mac/BuiltInPackages_mac_arm64.cmake
- cmake/3rdParty/Platform/Mac/OpenGLInterface_mac.cmake
- cmake/3rdParty/Platform/Mac/Python_mac_arm64.cmake
- cmake/3rdParty/Platform/Mac/cmake_mac_files.cmake
- cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake
- cmake/3rdParty/Platform/Windows/cmake_windows_files.cmake
- cmake/3rdParty/Platform/iOS/BuiltInPackages_ios.cmake
- cmake/3rdParty/cmake_files.cmake
- cmake/3rdPartyPackages.cmake
- cmake/GeneralSettings.cmake
- cmake/Tools/apply_patch.py
- python/requirements.txt
- scripts/build/build_node/Platform/Common/requirements.txt
- scripts/build/build_node/Platform/Linux/install-ubuntu-packages.sh
- scripts/build/build_node/Platform/Linux/install-ubuntu-python3.sh
- scripts/build/build_node/Platform/Linux/requirements.txt
- scripts/build/build_node/Platform/Windows/requirements.txt

</details>



## Purpose and Scope

This document covers O3DE's third-party dependency management system, which handles the declaration, versioning, integrity verification, and platform-specific configuration of external libraries used throughout the codebase. The system centers on the `ly_associate_package` CMake function and platform-specific package manifest files.

For information about how packages are built and distributed through CI/CD infrastructure, see [CI/CD Pipeline](5.1-ci-cd-pipeline.md). For details on how the CMake build system consumes these package definitions, see [Build System](5.3-build-system.md). For project-level package management and manifest handling, see [Project Manager](6.1-project-manager.md).

Sources: [cmake/3rdPartyPackages.cmake:13-22]()

---

## Package Association System

The core mechanism for declaring third-party dependencies is the `ly_associate_package()` CMake function, which maps package names to CMake targets and verifies package integrity via SHA256 hashes.

### Package Declaration Syntax

Each package declaration follows this pattern:

```cmake
ly_associate_package(
    PACKAGE_NAME <package-version-revision-platform>
    TARGETS <CMakeTargetName>
    PACKAGE_HASH <sha256-hash>
)
```

**Parameters:**
- `PACKAGE_NAME`: Full package identifier including version, revision, and platform suffix.
- `TARGETS`: CMake target name(s) that this package provides (space-separated for multiple).
- `PACKAGE_HASH`: SHA256 hash for integrity verification of the package archive.

### Package Naming Convention

Packages follow a strict naming convention that encodes version and platform information:

| Component | Description | Example |
|-----------|-------------|---------|
| Name | Library name | `RapidJSON` |
| Version | Semantic version | `1.1.0` |
| Revision | O3DE-specific rebuild number | `rev1` |
| Platform | Target platform(s) | `windows`, `multiplatform` |

**Full Example:** `RapidJSON-1.1.0-rev1-multiplatform`

The revision number (`rev1`, `rev2`, etc.) increments when O3DE rebuilds the same upstream version with different compilation flags, patches, or fixes, without changing the underlying library version.

Sources: [cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake:12-18]()

---

## Platform-Specific Manifest Files

Package declarations are organized into platform-specific manifest files located under `cmake/3rdParty/Platform/`. The build system identifies the correct manifest based on the target platform and architecture.

### Directory Structure

```
cmake/3rdParty/Platform/
├── Windows/BuiltInPackages_windows.cmake
├── Mac/
│   ├── BuiltInPackages_mac.cmake (x86_64)
│   └── BuiltInPackages_mac_arm64.cmake
├── Linux/
│   ├── BuiltInPackages_linux_x86_64.cmake
│   └── BuiltInPackages_linux_aarch64.cmake
├── Android/BuiltInPackages_android.cmake
└── iOS/BuiltInPackages_ios.cmake
```

Sources: [cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake:9](), [cmake/3rdParty/Platform/Mac/BuiltInPackages_mac.cmake:9](), [cmake/3rdParty/Platform/Mac/BuiltInPackages_mac_arm64.cmake:9](), [cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_x86_64.cmake:9](), [cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_aarch64.cmake:9](), [cmake/3rdParty/Platform/Android/BuiltInPackages_android.cmake:9](), [cmake/3rdParty/Platform/iOS/BuiltInPackages_ios.cmake:9]()

### Multi-Platform vs Platform-Specific Packages

Packages fall into two categories:

**Multi-Platform Packages**: Header-only or platform-agnostic libraries shared across all platforms.
- Named with `-multiplatform` suffix.
- Declared once per platform manifest.
- Identical `PACKAGE_HASH` across all platforms (e.g., `RapidJSON` hash `2f5e26ec...`) [cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake:12]().

**Platform-Specific Packages**: Libraries with compiled binaries.
- Named with platform suffix (e.g., `-windows`, `-mac`, `-linux`).
- Different `PACKAGE_HASH` per platform due to different binaries.
- May have architecture-specific versions (e.g., `expat-2.4.2-rev2-linux` vs `expat-2.4.2-rev2-linux-aarch64`) [cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_x86_64.cmake:17](), [cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_aarch64.cmake:16]().

### Package Association Data Flow

This diagram illustrates how `ly_associate_package` bridges natural language requests to code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Req[""I need the RapidJSON library""]
    end

    subgraph "CodeEntitySpace"
        Func["ly_associate_package()"]
        Manifest["BuiltInPackages_windows.cmake"]
        Target["TARGETS RapidJSON"]
        Hash["PACKAGE_HASH 2f5e26ec..."]
        Path["LY_3RDPARTY_PATH"]
    end

    Req --> Manifest
    Manifest --> Func
    Func --> Target
    Func --> Hash
    Target --> Path
```

Sources: [cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake:12](), [cmake/3rdPartyPackages.cmake:66](), [cmake/3rdPartyPackages.cmake:120-126]()

---

## Package Integrity Verification

Every package declaration includes a `PACKAGE_HASH` parameter containing a SHA256 hash of the package archive. This provides cryptographic verification that the downloaded package matches the expected content.

### Hash Verification Process

```mermaid
graph LR
    subgraph "PackageDeclaration"
        Manifest["BuiltInPackages_*.cmake"]
        Hash["PACKAGE_HASH 52b9d2bc5f3e0c6e..."]
    end
    
    subgraph "PackageDownload"
        Remote["Remote Package Repository"]
        LocalCache["LY_PACKAGE_DOWNLOAD_CACHE_LOCATION"]
    end
    
    subgraph "Verification"
        Compute["Compute SHA256 of Downloaded Archive"]
        Compare["Compare with PACKAGE_HASH"]
        Result{"Match?"}
    end
    
    Manifest --> Hash
    Remote --> LocalCache
    LocalCache --> Compute
    Hash --> Compare
    Compute --> Compare
    Compare --> Result
    Result -->|Yes| Accept["Use Package"]
    Result -->|No| Reject["Error: Hash Mismatch"]
```

The `download_file_internal` function is responsible for attempting to download a file and setting a retry flag if an intermittent problem occurs [cmake/3rdPartyPackages.cmake:88-137](). It also checks for zero-byte files even if the server returns an "OK" status, treating them as failures [cmake/3rdPartyPackages.cmake:130-136](). The `LY_PACKAGE_VALIDATE_PACKAGE` CMake cache variable, if enabled, forces validation of the downloaded package file hash against the expected hash, even if it was previously downloaded and verified [cmake/3rdPartyPackages.cmake:58-60]().

Sources: [cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake:12-44](), [cmake/3rdPartyPackages.cmake:58-60](), [cmake/3rdPartyPackages.cmake:66-76](), [cmake/3rdPartyPackages.cmake:88-137]()

---

## Common Packages Across Platforms

Several third-party libraries are used consistently across all platforms with identical package identifiers:

| Package | Version | Purpose | Platforms |
|---------|---------|---------|-----------|
| `RapidJSON` | 1.1.0-rev1 | JSON parsing | All |
| `RapidXML` | 1.13-rev1 | XML parsing | All |
| `cityhash` | 1.1 | Hash functions | All |
| `zstd` | 1.35 | Compression | All |

Sources: [cmake/3rdParty/Platform/Windows/BuiltInPackages_windows.cmake:12-17](), [cmake/3rdParty/Platform/Mac/BuiltInPackages_mac.cmake:12-17](), [cmake/3rdParty/Platform/Linux/BuiltInPackages_linux_x86_64.cmake:12-15](), [cmake/3rdParty/Platform/Android/BuiltInPackages_android.cmake:12-16](), [cmake/3rdParty/Platform/iOS/BuiltInPackages_ios.cmake:12-16]()

---

## Runtime Dependency Management

O3DE handles the collection and installation of third-party runtime dependencies (DLLs, dylibs, shared objects) through target setup wrappers and platform-specific configuration routines.

### Target Installation Data Flow

This diagram maps natural language installation goals to underlying CMake execution mechanisms.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InstallReq[""Install the SDK and its dependencies""]
    end

    subgraph "CodeEntitySpace"
        Setup["ly_setup_target()"]
        Prop["INTERFACE_INCLUDE_DIRECTORIES"]
        Install["ly_install(DIRECTORY ...)"]
        Runtime["RUNTIME_OUTPUT_DIRECTORY"]
        Deps["RUNTIME_DEPENDENCIES"]
    end

    InstallReq --> Setup
    Setup --> Prop
    Prop --> Install
    Setup --> Runtime
    Runtime --> Deps
```

Sources: [cmake/3rdPartyPackages.cmake:13-22]()

---

## Python Environment Management

O3DE manages its own Python runtime as a third-party package to ensure consistency for build scripts and tools.

### Python Venv Orchestration

The system automatically creates and maintains a Python Virtual Environment (`venv`) based on the current engine source path.

1.  **Path Identification**: Generates a unique ID for the engine instance.
2.  **Venv Location**: Stored under cache paths configured via engine properties.
3.  **Integrity**: Maintains hash files to verify environment freshness.
4.  **Bootstrapping**: Installs package management tools into the isolated environment.

Sources: [python/requirements.txt:1-118]()

### Pip Requirements Management

Requirements files specify exact versions and cryptographic hashes for Python packages used across build nodes and testing tools. For instance, `boto3`, `botocore`, and `certifi` are pinned with explicit SHA256 hashes to guarantee secure, reproducible installations [python/requirements.txt:1-20](), [scripts/build/build_node/Platform/Common/requirements.txt:1-20]().

Sources: [python/requirements.txt:1-118](), [scripts/build/build_node/Platform/Common/requirements.txt:1-114]()

---

## External Target Configuration

For libraries not managed via `ly_associate_package`, O3DE provides mechanisms to define CMake interfaces for system or manually provided libraries.

-   **Caching**: The `LY_PACKAGE_DOWNLOAD_CACHE_LOCATION` and `LY_PACKAGE_UNPACK_LOCATION` CMake cache variables define where downloaded packages are stored and unpacked, respectively [cmake/3rdPartyPackages.cmake:43-54]().
-   **Server URLs**: The `LY_PACKAGE_SERVER_URLS` variable specifies remote locations (HTTP, HTTPS, FILE, or S3) from which packages are fetched [cmake/3rdPartyPackages.cmake:25-32]().
-   **Root Path**: `LY_3RDPARTY_PATH` configures the root directory for all third-party package assets [README.md:65-85]().

Sources: [README.md:65-85](), [cmake/3rdPartyPackages.cmake:25-54]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/stabilization-pr-checklist.yaml
- .github/workflows/validation.yaml
- Assets/CMakeLists.txt
- CMakeLists.txt
- Code/Framework/AzCore/AzCore/RTTI/TemplateInfo.h
- Code/Framework/AzCore/AzCore/std/containers/array_fwd.h
- Code/Framework/AzCore/AzCore/std/utility/tuple_concepts.h
- Code/Framework/AzCore/Platform/Common/Apple/AzCore/Module/DynamicModuleHandle_Apple.cpp
- Code/Framework/AzTest/3rdParty/Findgoogletest.cmake
- Code/LauncherUnified/CMakeLists.txt
- Gems/Atom/Feature/Common/Assets/Shaders/PostProcessing/MotionBlur.shadervariantlist
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Utils/IndexableList.h
- Gems/Atom/RPI/Assets/ShaderLib/Atom/RPI/Platform/iOS/AzslcPlatformHeader.azsli
- Gems/MiniAudio/3rdParty/FindOgg.cmake
- Gems/MiniAudio/3rdParty/Findminiaudio.cmake
- Gems/MiniAudio/3rdParty/Findvorbis.cmake
- Gems/RecastNavigation/3rdParty/FindRecastNavigation.cmake
- Gems/RecastNavigation/3rdParty/Installer/FindRecastNavigation.cmake
- Gems/RecastNavigation/3rdParty/recast-o3de.patch
- Gems/RecastNavigation/CMakeLists.txt
- Gems/WhiteBox/3rdParty/FindManifold.cmake
- Gems/WhiteBox/3rdParty/FindOpenMesh.cmake
- Gems/WhiteBox/3rdParty/Installer/FindOpenMesh.cmake
- Registry/CMakeLists.txt
- Templates/AssetGem/Template/CMakeLists.txt
- Templates/CppToolGem/Template/CMakeLists.txt
- Templates/CppToolGem/Template/Code/${NameLower}_api_files.cmake
- Templates/CppToolGem/Template/Code/CMakeLists.txt
- Templates/CppToolGem/Template/Code/Include/${Name}/${Name}TypeIds.h
- Templates/DefaultGem/Template/CMakeLists.txt
- Templates/DefaultGem/Template/Code/CMakeLists.txt
- Templates/DefaultProject/Template/Gem/CMakeLists.txt
- Templates/GraphicsGem/Template/Code/CMakeLists.txt
- Templates/MinimalProject/Template/Gem/CMakeLists.txt
- Templates/PrebuiltGem/Template/CMakeLists.txt
- Templates/PrebuiltGem/Template/Code/CMakeLists.txt
- Templates/PythonToolGem/Template/CMakeLists.txt
- Templates/PythonToolGem/Template/Code/CMakeLists.txt
- Templates/UnifiedMultiplayerGem/Template/CMakeLists.txt
- Templates/UnifiedMultiplayerGem/Template/Code/CMakeLists.txt
- Tools/LyTestTools/CMakeLists.txt
- Tools/RemoteConsole/CMakeLists.txt
- cmake/3rdParty/BuiltInPackages.cmake
- cmake/CompilerLauncher.cmake
- cmake/ConfigurationTypes.cmake
- cmake/Configurations.cmake
- cmake/Gems.cmake
- cmake/Install.cmake
- cmake/LYWrappers.cmake
- cmake/PAL.cmake
- cmake/Packaging.cmake
- cmake/Packaging/LicenseScan.cmake.in
- cmake/PackagingConfig.cmake
- cmake/Platform/Android/Configurations_android.cmake
- cmake/Platform/Android/PALDetection_android.cmake
- cmake/Platform/Android/RuntimeDependencies_android.cmake
- cmake/Platform/Common/Clang/Configurations_clang.cmake
- cmake/Platform/Common/Configurations_common.cmake
- cmake/Platform/Common/GCC/Configurations_gcc.cmake
- cmake/Platform/Common/Install_common.cmake
- cmake/Platform/Common/MSVC/Configurations_clang.cmake
- cmake/Platform/Common/MSVC/Configurations_msvc.cmake
- cmake/Platform/Common/RuntimeDependencies_common.cmake
- cmake/Platform/Common/runtime_dependencies_common.cmake.in
- cmake/Platform/Linux/CompilerSettings_linux.cmake
- cmake/Platform/Linux/Configurations_linux_aarch64.cmake
- cmake/Platform/Linux/Configurations_linux_x86_64.cmake
- cmake/Platform/Linux/Install_linux.cmake
- cmake/Platform/Linux/PALDetection_linux.cmake
- cmake/Platform/Linux/Packaging/snapcraft.yaml.in
- cmake/Platform/Linux/Packaging/snapcraft_core20.yaml.in
- cmake/Platform/Linux/PackagingCodeSign_linux.cmake
- cmake/Platform/Linux/PackagingPostBuild_linux.cmake
- cmake/Platform/Linux/PackagingPreBuild_linux.cmake
- cmake/Platform/Linux/Packaging_Snapcraft.cmake
- cmake/Platform/Linux/Packaging_linux.cmake
- cmake/Platform/Linux/RuntimeDependencies_linux.cmake
- cmake/Platform/Linux/platform_linux_files.cmake
- cmake/Platform/Linux/runtime_dependencies_linux.cmake.in
- cmake/Platform/Mac/InstallUtils_mac.cmake.in
- cmake/Platform/Mac/Install_mac.cmake
- cmake/Platform/Mac/LYWrappers_mac.cmake
- cmake/Platform/Mac/RuntimeDependencies_mac.cmake
- cmake/Platform/Mac/runtime_dependencies_mac.cmake.in
- cmake/Platform/Windows/Configurations_windows.cmake
- cmake/Platform/Windows/Packaging/Bootstrapper.wxs
- cmake/Platform/Windows/Packaging/BootstrapperTheme.wxl.in
- cmake/Platform/Windows/Packaging/BootstrapperTheme.xml.in
- cmake/Platform/Windows/Packaging/PostInstallSetup.wxs
- cmake/Platform/Windows/Packaging/Shortcuts.wxs
- cmake/Platform/Windows/Packaging/Template.wxs.in
- cmake/Platform/Windows/Packaging/product_icon.ico
- cmake/Platform/Windows/Packaging/product_logo.png
- cmake/Platform/Windows/Packaging/warning.png
- cmake/Platform/Windows/PackagingCodeSign_windows.cmake
- cmake/Platform/Windows/PackagingPostBuild_windows.cmake
- cmake/Platform/Windows/PackagingPreBuild_windows.cmake
- cmake/Platform/Windows/Packaging_windows.cmake
- cmake/Platform/Windows/RuntimeDependencies_windows.cmake
- cmake/Platform/Windows/platform_windows_files.cmake
- cmake/Policy.cmake
- cmake/SettingsRegistry.cmake
- cmake/cmake_files.cmake
- cmake/install/ConfigurationType_config.cmake.in
- cmake/install/ConfigurationTypes.cmake
- cmake/install/Copyright.in
- cmake/install/Findo3de.cmake.in
- cmake/install/InstalledTarget.in
- python/CMakeLists.txt
- scripts/CMakeLists.txt
- scripts/build/Platform/Linux/build_linux.sh
- scripts/build/Platform/Linux/env_linux.sh
- scripts/build/Platform/Mac/build_mac.sh
- scripts/build/Platform/Mac/env_mac.sh
- scripts/build/Platform/Windows/build_installer_windows.cmd
- scripts/build/Platform/Windows/build_windows.cmd
- scripts/build/Platform/Windows/env_windows.cmd
- scripts/build/Platform/Windows/installer_windows.cmd
- scripts/build/tools/generate_build_tag.py
- scripts/license_scanner/CMakeLists.txt
- scripts/o3de/CMakeLists.txt
- scripts/o3de/ExportScripts/IgnoreAssetProcessor.profile.setregpatch
- scripts/o3de/ExportScripts/export_source_android.py
- scripts/o3de/ExportScripts/export_source_built_project.py
- scripts/o3de/ExportScripts/export_source_ios_xcode.py
- scripts/o3de/ExportScripts/export_utility.py
- scripts/o3de/Platform/Linux/o3de_install_linux.cmake
- scripts/o3de/o3de/android.py
- scripts/o3de/o3de/command_utils.py
- scripts/o3de/o3de/export_project.py
- scripts/o3de/o3de/ui/export_project.py
- scripts/o3de/tests/CMakeLists.txt
- scripts/o3de/tests/ExportScripts/CMakeLists.txt
- scripts/o3de/tests/ExportScripts/export_test_utility.py
- scripts/o3de/tests/ExportScripts/test_export_source_android.py
- scripts/o3de/tests/ExportScripts/test_export_source_built_project.py
- scripts/o3de/tests/ExportScripts/test_export_source_ios_xcode.py
- scripts/o3de/tests/test_export_project.py
- scripts/signer/Platform/Linux/o3de-releases.gpg
- scripts/signer/Platform/Linux/signer.sh

</details>



## Purpose and Scope
This document describes the CMake-based build system used to compile O3DE across multiple platforms (Windows, Linux, macOS, Android, iOS). It covers the CMake configuration structure, platform-specific compiler/linker settings, build scripts, packaging, and integration with third-party dependencies. It also details the Python runtime bootstrapping and Android-specific build tooling.

---

## Build System Architecture

O3DE uses CMake as its meta-build system, generating platform-native build files (Visual Studio, Ninja, or Xcode). The architecture is divided into core CMake logic, platform-specific abstractions (PAL), and wrapper functions that simplify target declaration.

### Code Entity Space: Core Functions and Classes

The build system relies on a set of core CMake functions defined in `cmake/LYWrappers.cmake` to manage targets and platform abstraction.

```mermaid
graph TD
    subgraph "Core Wrappers (LYWrappers.cmake)"
        ly_add_target["ly_add_target"]
        ly_add_source_properties["ly_add_source_properties"]
        ly_create_alias["ly_create_alias"]
    end

    subgraph "Platform Abstraction (PAL)"
        o3de_pal_dir["o3de_pal_dir"]
        ly_append_configurations_options["ly_append_configurations_options"]
    end

    subgraph "Dependency Management"
        o3de_get_dependencies_for_target["o3de_get_dependencies_for_target"]
        ly_parse_third_party_dependencies["ly_parse_third_party_dependencies"]
    end

    ly_add_target --> o3de_pal_dir
    ly_add_target --> o3de_get_dependencies_for_target
    o3de_get_dependencies_for_target --> ly_parse_third_party_dependencies
```

**Sources:** [cmake/LYWrappers.cmake:91-130](), [cmake/Platform/Common/RuntimeDependencies_common.cmake:34-55](), [cmake/Platform/Common/MSVC/Configurations_msvc.cmake:84-100]()

---

## Target Management

Targets in O3DE (Gems, Tools, Runtime) are declared using `ly_add_target`. This function wraps standard CMake commands while handling O3DE-specific features like Unity builds, Gem module properties, and automatic platform file inclusion.

### Target Types and Properties

| Type | Property / Argument | Description |
| :--- | :--- | :--- |
| **Modular Gem** | `GEM_MODULE` | A `MODULE` library that can be dynamically loaded. [cmake/LYWrappers.cmake:22-30]() |
| **Monolithic** | `LY_MONOLITHIC_GAME` | Compiles code into a single executable rather than shared libraries. [cmake/Platform/Common/Install_common.cmake:43-47]() |
| **Unity Build** | `LY_UNITY_BUILD` | Combines source files to speed up compilation. [cmake/LYWrappers.cmake:9-20]() |
| **Interface/Header Only**| `HEADERONLY` | Targets that expose only headers and no binary. [cmake/LYWrappers.cmake:108-111]() |

### Runtime Dependency Tracking

The build system tracks runtime dependencies (DLLs, assets, config files) to ensure they are copied to the output directory. The function `o3de_get_dependencies_for_target` recursively visits the `LINK_LIBRARIES` and `INTERFACE_LINK_LIBRARIES` properties.

```mermaid
graph LR
    Target["ly_add_target(NAME AzCore)"]
    Prop["RUNTIME_DEPENDENCIES"]
    DepFun["o3de_get_dependencies_for_target"]
    Cache["O3DE_DEPENDENCIES_CACHED_target"]

    Target --> Prop
    Prop --> DepFun
    DepFun --> Cache
```

**Sources:** [cmake/LYWrappers.cmake:32-45](), [cmake/Platform/Common/RuntimeDependencies_common.cmake:34-82](), [Code/Framework/AzCore/CMakeLists.txt:61-88]()

---

## Platform and Compiler Configurations

O3DE enforces strict compiler settings across all platforms, typically setting warning level 4 and treating warnings as errors (`/W4 /WX` on MSVC, `-Wall -Werror` on Clang/GCC).

### MSVC (Windows)
On Windows, the build system checks for a minimum toolset (v142). It manages debug information formats (`/Zi` vs `/Z7`) to ensure compatibility with caching compiler launchers like `sccache`.
**Sources:** [cmake/Platform/Common/MSVC/Configurations_msvc.cmake:41-47](), [cmake/Platform/Common/MSVC/Configurations_msvc.cmake:73-78]()

### Clang (macOS/Linux)
Clang configurations handle visibility (defaulting to `hidden`), exception handling (defaulting to `off`), and specific workarounds for compiler bugs like the `__cpp_conditional_explicit` issue in Clang 18.
**Sources:** [cmake/Platform/Common/Clang/Configurations_clang.cmake:14-19](), [cmake/Platform/Common/Clang/Configurations_clang.cmake:41-54](), [cmake/Platform/Common/Clang/Configurations_clang.cmake:62-67]()

### GCC (Linux)
GCC configurations are similar to Clang, enforcing visibility and exception handling settings.
**Sources:** [cmake/Platform/Common/GCC/Configurations_gcc.cmake:14-19](), [cmake/Platform/Common/GCC/Configurations_gcc.cmake:21-26]()

### Android
Android builds leverage Clang for compilation and include specific flags for the Android NDK.
**Sources:** [cmake/Platform/Android/Configurations_android.cmake:10-15]()

---

## Python Runtime Bootstrapping

O3DE relies on a Python virtual environment (venv) for various build-time and tool-time tasks. The system uses a unique ID based on the engine source path to isolate environments.

### Venv Lifecycle
The function `ly_setup_python_venv` manages the creation and validation of the Python environment. It tracks the package hash in a `.hash` file; if the 3rd-party Python package changes, the venv is automatically recreated.

**Key Logic:**
1. **Identify Engine**: `CalculateEnginePathId.cmake` generates a unique ID.
2. **Locate Packages**: Uses `PYTHON_PACKAGES_ROOT_PATH` (typically in `~/.o3de/Python/packages`).
3. **Validate**: Checks `python --version` within the venv.
4. **Update**: `update_pip_requirements` runs pip only if `requirements.txt` is newer than a local `.stamp` file.

**Sources:** [cmake/LYPython.cmake:30-34](), [cmake/LYPython.cmake:55-87](), [cmake/LYPython.cmake:128-146]()

---

## Packaging and Installation

The installation process is governed by `Install_common.cmake`, which defines how targets are placed into components like `CORE`, `DEFAULT`, and `MONOLITHIC`.

### Installation Permutations
O3DE uses build permutations to handle different configurations (Debug vs Release) and linking styles (Monolithic vs Default). CPack aggregates these by taking the `CORE` component from one permutation and combining it with permutation-specific binaries.
**Sources:** [cmake/Platform/Common/Install_common.cmake:30-49]()

### CPack Integration
CPack is used to generate installers for various platforms. The `cmake/Packaging.cmake` script sets common CPack variables and includes platform-specific packaging configurations.
**Sources:** [cmake/Packaging.cmake:49-66](), [cmake/Packaging.cmake:88-90]()

#### Windows Packaging (WIX)
On Windows, CPack uses the WiX Toolset to create MSI installers. The `cmake/Platform/Windows/Packaging_windows.cmake` script configures WiX-specific settings, including product GUIDs, license files, and bootstrapper themes.
**Sources:** [cmake/Platform/Windows/Packaging_windows.cmake:24-29](), [cmake/Platform/Windows/Packaging_windows.cmake:79-84](), [cmake/Platform/Windows/Packaging/BootstrapperTheme.xml.in:22-24]()

#### Linux Packaging (Snapcraft)
For Linux, Snapcraft is used to create Snap packages. The `cmake/Platform/Linux/Packaging_linux.cmake` and `cmake/Platform/Linux/Packaging_Snapcraft.cmake` scripts configure the `snapcraft.yaml` file, defining the application structure, dependencies, and build process for the Snap.
**Sources:** [cmake/Platform/Linux/Packaging_linux.cmake:10-12](), [cmake/Platform/Linux/Packaging_Snapcraft.cmake:10-12](), [cmake/Platform/Linux/Packaging/snapcraft.yaml.in:1-3]()

### macOS Bundle Fixup
On macOS, `runtime_dependencies_mac.cmake.in` handles the complex process of creating an application bundle (`.app`). This includes:
- **Framework Resolution**: Custom logic to fix Qt framework paths. [cmake/Platform/Mac/runtime_dependencies_mac.cmake.in:10-17]()
- **Dependency Copying**: Moving `.dylib` files into `Contents/Frameworks` and plugins into `Contents/PlugIns`. [cmake/Platform/Mac/runtime_dependencies_mac.cmake.in:126-136]()
- **Install Name Tool**: Using `install_name_tool` to update load paths to use `@executable_path` or `@loader_path`. [cmake/Platform/Mac/runtime_dependencies_mac.cmake.in:68-97]()

---

## Third-Party Dependency Management

Third-party libraries are integrated via the PAL system. The build system distinguishes between `SYSTEM` libraries (which are not copied to output) and engine-distributed packages.

### Package Activation
The `ly_parse_third_party_dependencies` function ensures that 3rd-party packages are downloaded and their CMake configurations are included before target dependencies are resolved.
**Sources:** [cmake/Platform/Common/RuntimeDependencies_common.cmake:45-53](), [cmake/LYPython.cmake:23-25]()

### `o3de_register_3rdparty_root`
This function registers a directory containing third-party package configurations (e.g., `Find<Package>.cmake` or `CMakeLists.txt`). It adds these directories to `CMAKE_MODULE_PATH` and `CMAKE_PREFIX_PATH` to allow CMake's `find_package` to locate them. It also tracks ownership of these roots for proper IDE folder structuring.
**Sources:** [cmake/3rdParty.cmake:13-57]()

### `o3de_find_3rdparty_package`
This function is a wrapper around `find_package` that first searches within the registered `O3DE_3RDPARTY_ROOTS` for a `Find<package>.cmake` module. If not found, it falls back to the `ly_download_associated_package` system.
**Sources:** [cmake/3rdParty.cmake:59-75]()

### `o3de_add_3rdparty_subdirectory`
This function adds a third-party subdirectory to the build. It ensures that the directory is processed only once and sets the appropriate IDE folder for targets within that subdirectory. It also handles cases where third-party code is outside the O3DE root.
**Sources:** [cmake/3rdParty.cmake:78-112]()

---

## Build System Diagrams

### Natural Language to Code Entity Space: Build Target Flow
This diagram maps the high-level concept of "adding a new module" to the specific CMake functions and properties used in the O3DE codebase.

```mermaid
graph TD
    subgraph "User Concept"
        NewGem[""I want to add a new Gem""]
    end

    subgraph "Code Entity Space"
        AddTarget["ly_add_target in CMakeLists.txt"]
        GemModProp["Property: GEM_MODULE"]
        FilesCMake["FILES_CMAKE list"]
        BuildDep["BUILD_DEPENDENCIES"]
        RunDep["RUNTIME_DEPENDENCIES"]
    end

    NewGem --> AddTarget
    AddTarget --> GemModProp
    AddTarget --> FilesCMake
    AddTarget --> BuildDep
    AddTarget --> RunDep
```

**Sources:** [cmake/LYWrappers.cmake:91-130](), [Templates/DefaultGem/Template/Code/CMakeLists.txt:1-30]()

### Python Venv Bootstrapping Flow
This diagram shows the sequence of scripts and files involved in preparing the Python environment for the build.

```mermaid
graph TD
    subgraph "Scripts"
        GetPy["get_python.bat/sh"]
        LYPy["LYPython.cmake"]
        CalcID["CalculateEnginePathId.cmake"]
    end

    subgraph "Files/State"
        HashFile[".hash file in venv"]
        StampFile[".stamp file for pip"]
        ReqTxt["requirements.txt"]
    end

    GetPy --> LYPy
    LYPy --> CalcID
    CalcID --> HashFile
    LYPy --> ReqTxt
    ReqTxt --> StampFile
```

**Sources:** [cmake/LYPython.cmake:32-34](), [cmake/LYPython.cmake:64-67](), [cmake/LYPython.cmake:137-141]()

### Third-Party Dependency Resolution
This diagram illustrates how third-party dependencies are located and integrated into the build system.

```mermaid
graph TD
    subgraph "Dependency Request"
        FindPackage["find_package(My3rdParty)"]
    end

    subgraph "CMake Build System"
        O3DERegister["o3de_register_3rdparty_root"]
        O3DEFind["o3de_find_3rdparty_package(My3rdParty)"]
        CmakeModulePath["CMAKE_MODULE_PATH"]
        CmakePrefixPath["CMAKE_PREFIX_PATH"]
        LyDownload["ly_download_associated_package"]
        O3DEAddSubdir["o3de_add_3rdparty_subdirectory"]
    end

    subgraph "Third-Party Locations"
        Root3rdParty["<Gem>/3rdParty/"]
        FindModule["FindMy3rdParty.cmake"]
        PackageConfig["My3rdPartyConfig.cmake"]
        ExternalDir["External/<My3rdParty>/"]
    end

    FindPackage --> O3DEFind
    O3DEFind --> CmakeModulePath
    O3DEFind --> CmakePrefixPath
    CmakeModulePath --> Root3rdParty
    CmakePrefixPath --> Root3rdParty
    Root3rdParty --> FindModule
    Root3rdParty --> PackageConfig
    O3DEFind --> LyDownload
    LyDownload --> ExternalDir
    O3DEAddSubdir --> ExternalDir
```

**Sources:** [cmake/3rdParty.cmake:13-57](), [cmake/3rdParty.cmake:59-75](), [cmake/3rdParty.cmake:78-112](), [Gems/MiniAudio/3rdParty/Findminiaudio.cmake:1-3](), [Code/Framework/AzTest/3rdParty/Findgoogletest.cmake:1-3]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Assets/Editor/Prefabs/Default_Level.prefab
- AutomatedTesting/Assets/ap_test_assets/default_mat.fbx
- AutomatedTesting/Assets/ap_test_assets/script_reinsert.fbx
- AutomatedTesting/Assets/ap_test_assets/script_reinsert.fbx.assetinfo
- AutomatedTesting/Config/shader_global_build_options.json
- AutomatedTesting/Gem/Code/Source/AutoGen/NetworkTestLevelEntityComponent.AutoComponent.xml
- AutomatedTesting/Gem/Code/Source/AutoGen/NetworkTestPlayerComponent.AutoComponent.xml
- AutomatedTesting/Gem/Code/Source/AutomatedTestingSystemComponent.cpp
- AutomatedTesting/Gem/Code/Source/AutomatedTestingSystemComponent.h
- AutomatedTesting/Gem/Code/automatedtesting_files.cmake
- AutomatedTesting/Gem/PythonTests/Atom/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_GPU.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_Null_Render_Component_01.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_Null_Render_Component_02.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_Null_Render_Component_03.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_Null_Render_Level_Loads.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_Null_Render_MaterialCanvas_01.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Main_Null_Render_MaterialEditor_01.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Manual.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Periodic_Null_Render_01.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Periodic_Null_Render_MaterialEditor_01.py
- AutomatedTesting/Gem/PythonTests/Atom/TestSuite_Sandbox.py
- AutomatedTesting/Gem/PythonTests/Atom/atom_utils/atom_component_helper.py
- AutomatedTesting/Gem/PythonTests/Atom/atom_utils/atom_constants.py
- AutomatedTesting/Gem/PythonTests/Atom/atom_utils/atom_tools_utils.py
- AutomatedTesting/Gem/PythonTests/Atom/atom_utils/material_canvas_utils.py
- AutomatedTesting/Gem/PythonTests/Atom/atom_utils/material_editor_utils.py
- AutomatedTesting/Gem/PythonTests/Atom/atom_utils/screenshot_utils.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialCanvas_Atom_BasicTests.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialCanvas_Atom_LaunchMaterialCanvas.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialEditor_Atom_BasicTests.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialEditor_Atom_ExpectsCrashFailure.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialEditor_Atom_ExpectsTestFailure.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialEditor_Atom_ExpectsTestTimeout.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/MaterialEditor_Atom_PeriodicTests.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/RGAtest.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/TestAssets/ShaderAssetBuilder/RgaShader.azsl.txt
- AutomatedTesting/Gem/PythonTests/Atom/tests/TestAssets/ShaderAssetBuilder/RgaShader.shader.txt
- AutomatedTesting/Gem/PythonTests/Atom/tests/TestAssets/ShaderAssetBuilder/RgaShader.shadervariantlist.txt
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponentsLevel_DiffuseGlobalIlluminationAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponentsLevel_DisplayMapperAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_BloomAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_ChromaticAberrationAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_CubeMapCaptureAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_DecalAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_DepthOfFieldAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_DirectionalLightAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_DisplayMapperAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_ExposureControlAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_GlobalSkylightIBLAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_GridAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_HDRiSkyboxAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_HairAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_LightAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_LookModificationAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_MaterialAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_MeshAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_PhysicalSkyAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_PostFXRadiusWeightModifierAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_SkyAtmosphereAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomEditorComponents_StarsAdded.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomGPU_AreaLightScreenshotTest.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomGPU_BasicLevelSetup.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_AtomGPU_SpotLightScreenshotTest.py
- AutomatedTesting/Gem/PythonTests/Atom/tests/hydra_ShaderAssetBuilder_RecompilesShaderAsChainOfDependenciesChanges.py
- AutomatedTesting/Gem/PythonTests/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/consts/asset_editor.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/consts/general.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/consts/physics.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/consts/scripting.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyAssetEditor.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyCommon.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyO3DEEditor.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyScriptCanvasEditor.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyScriptCanvasNodeInspector.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyScriptCanvasNodePalette.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/QtPyScriptCanvasVariableManager.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/QtPy/__init__.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/__init__.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/editor_component/__init__.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/editor_component/editor_component_validation.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/editor_component/editor_script_canvas.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/editor_component/test_values/__init__.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/editor_component/test_values/phsyx_collider_test_values.py
- AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/Multiplayer/TestSuite_Main.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/TestSuite_Sandbox.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/tests/Multiplayer_AutoComponent_NetworkInput.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/tests/Multiplayer_AutoComponent_RPC.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/tests/Multiplayer_BasicConnectivity_Connects.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/tests/Multiplayer_BasicConnectivity_Connects_ClientServer.py
- AutomatedTesting/Gem/PythonTests/Multiplayer/tests/Multiplayer_SimpleNetworkLevelEntity.py
- AutomatedTesting/Gem/PythonTests/NvCloth/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/Physics/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/Physics/TestSuite_InDevelopment.py
- AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Main.py
- AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Periodic.py
- AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Sandbox.py
- AutomatedTesting/Gem/PythonTests/Physics/tests/force_region/ForceRegion_PrefabFileInstantiates.py
- AutomatedTesting/Gem/PythonTests/Physics/tests/tick/Tick_CharacterGameplayComponentMotionIsSmooth.py
- AutomatedTesting/Gem/PythonTests/Physics/tests/tick/Tick_InterpolatedRigidBodyMotionIsSmooth.py
- AutomatedTesting/Gem/PythonTests/Physics/utils/FileManagement.py
- AutomatedTesting/Gem/PythonTests/PythonAssetBuilder/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/PythonAssetBuilder/TestSuite_Periodic.py
- AutomatedTesting/Gem/PythonTests/PythonAssetBuilder/tests/MaterialProperty_ProcPrefabWorks.py
- AutomatedTesting/Gem/PythonTests/PythonAssetBuilder/tests/UserDefinedProperties_Works.py
- AutomatedTesting/Gem/PythonTests/WhiteBox/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/assetpipeline/asset_bundler_tests/assets/Levels/TestDependenciesLevel/TestDependenciesLevel.prefab
- AutomatedTesting/Gem/PythonTests/assetpipeline/asset_processor_tests/asset_processor_cache_server_tests.py
- AutomatedTesting/Gem/PythonTests/assetpipeline/asset_processor_tests/assets/test_TwoAssetsWithSameProductName_ShouldProcessAfterRename/a.fbx.assetinfo
- AutomatedTesting/Gem/PythonTests/assetpipeline/asset_processor_tests/assets/test_TwoAssetsWithSameProductName_ShouldProcessAfterRename/b.fbx.assetinfo
- AutomatedTesting/Gem/PythonTests/assetpipeline/asset_processor_tests/assets/test_TwoAssetsWithSameProductName_ShouldProcessAfterRename/rename.txt
- AutomatedTesting/Gem/PythonTests/assetpipeline/assetpipeline_utils/__init__.py
- AutomatedTesting/Gem/PythonTests/assetpipeline/assetpipeline_utils/assetpipeline_constants.py
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/MeshGroups/blender_with_common_parent.fbx
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/MeshGroups/maya_with_common_parent.fbx
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/UserDefinedProperties/Blender_With_Attributes.fbx
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/UserDefinedProperties/Max_With_Attributes.fbx
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/UserDefinedProperties/Maya_With_Attributes.fbx
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/script_basics/simple.fbx
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/assets/script_basics/simple.fbx.assetinfo
- AutomatedTesting/Gem/PythonTests/assetpipeline/fbx_tests/pythonassetbuildertests.py
- AutomatedTesting/Gem/PythonTests/editor/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/AssetBrowser_SearchFiltering.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/AssetBrowser_TreeNavigation.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/AssetPicker_UI_UX.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/BasicEditorWorkflows_LevelEntityComponentCRUD.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/ComponentCRUD_Add_Delete_Components.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/Docking_BasicDockedTools.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/EditorWorkflow_ChildEntityTransform_Persists_After_ParentEntityTransform.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/EditorWorkflow_EditorCameraInBeThisCameraReturnsToOriginalPositionWhenLeavingGameMode.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/EditorWorkflow_EditorCameraReturnsToOriginalPositionWhenLeavingFullscreenGameMode.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/EditorWorkflow_ParentEntityTransform_Affects_ChildEntityTransform.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/EntityOutliner_EntityOrdering.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/InputBindings_Add_Remove_Input_Events.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/Menus_EditMenuOptions.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/Menus_FileMenuOptions.py
- AutomatedTesting/Gem/PythonTests/editor/EditorScripts/Menus_ViewMenuOptions.py
- AutomatedTesting/Gem/PythonTests/editor/TestSuite_Main.py
- AutomatedTesting/Gem/PythonTests/editor/TestSuite_Sandbox.py
- AutomatedTesting/Gem/PythonTests/editor_test_testing/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/editor_test_testing/TestSuite_Main.py
- AutomatedTesting/Gem/PythonTests/largeworlds/dyn_veg/EditorScripts/DynVegUtils_TempPrefabCreationWorks.py
- AutomatedTesting/Gem/PythonTests/largeworlds/dyn_veg/EditorScripts/MeshSurfaceTagEmitter_SurfaceTagsAddRemoveSuccessfully.py
- AutomatedTesting/Gem/PythonTests/largeworlds/dyn_veg/TestSuite_Main.py
- AutomatedTesting/Gem/PythonTests/largeworlds/large_worlds_utils/editor_dynveg_test_helper.py
- AutomatedTesting/Gem/PythonTests/scripting/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/scripting/EditMenu_Default_UndoRedo.py
- AutomatedTesting/Gem/PythonTests/scripting/Entity_HappyPath_AddScriptCanvasComponent.py
- AutomatedTesting/Gem/PythonTests/scripting/FileMenu_Default_NewAndOpen.py
- AutomatedTesting/Gem/PythonTests/scripting/GraphClose_Default_SavePrompt.py
- AutomatedTesting/Gem/PythonTests/scripting/ImportPathHelper.py
- AutomatedTesting/Gem/PythonTests/scripting/NewScriptEventButton_HappyPath_ContainsSCCategory.py
- AutomatedTesting/Gem/PythonTests/scripting/NodeCategory_ExpandOnClick.py
- AutomatedTesting/Gem/PythonTests/scripting/NodePalette_HappyPath_CanSelectNode.py
- AutomatedTesting/Gem/PythonTests/scripting/NodePalette_HappyPath_ClearSelection.py
- AutomatedTesting/Gem/PythonTests/scripting/Node_HappyPath_DuplicateNode.py
- AutomatedTesting/Gem/PythonTests/scripting/Pane_HappyPath_DocksProperly.py
- AutomatedTesting/Gem/PythonTests/scripting/Pane_HappyPath_OpenCloseSuccessfully.py
- AutomatedTesting/Gem/PythonTests/scripting/Pane_HappyPath_ResizesProperly.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptCanvasComponent_OnEntityActivatedDeactivated_PrintMessage.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptCanvas_ChangingAssets_ComponentStable.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptCanvas_TwoComponents_InteractSuccessfully.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptCanvas_TwoEntities_UseSimultaneously.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptEvent_AddRemoveMethod_UpdatesInSC.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptEvent_AddRemoveParameter_ActionsSuccessful.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptEvents_AllParamDatatypes_CreationSuccess.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptEvents_Default_SendReceiveSuccessfully.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptEvents_HappyPath_SendReceiveAcrossMultiple.py
- AutomatedTesting/Gem/PythonTests/scripting/ScriptEvents_ReturnSetType_Successfully.py
- AutomatedTesting/Gem/PythonTests/scripting/TestSuite_Periodic.py
- AutomatedTesting/Gem/PythonTests/scripting/TestSuite_Sandbox.py
- AutomatedTesting/Gem/PythonTests/scripting/VariableManager_ExposeVarsToComponent.py
- AutomatedTesting/Gem/PythonTests/scripting/VariableManager_UnpinVariableType_Works.py
- AutomatedTesting/Gem/PythonTests/scripting/scripting_utils/__init__.py
- AutomatedTesting/Gem/PythonTests/scripting/scripting_utils/scripting_constants.py
- AutomatedTesting/Gem/PythonTests/scripting/scripting_utils/scripting_tools.py
- AutomatedTesting/Gem/PythonTests/smoke/CMakeLists.txt
- AutomatedTesting/Gem/PythonTests/smoke/__init__.py
- AutomatedTesting/Gem/PythonTests/streaming/benchmark/asset_load_benchmark_test.py
- AutomatedTesting/Gem/Sponza/Assets/Prefabs/test_sponza_material_conversion.prefab
- AutomatedTesting/Levels/AtomFeatureIntegrationBenchmark/AtomFeatureIntegrationBenchmark.prefab
- AutomatedTesting/Levels/DefaultLevel/DefaultLevel.prefab
- AutomatedTesting/Levels/Graphics/SilhouetteTest/SilhouetteTest.prefab
- AutomatedTesting/Levels/Graphics/base_empty/base_empty.prefab
- AutomatedTesting/Levels/HW4/HW4.prefab
- AutomatedTesting/Levels/Multiplayer/AutoComponent_NetworkInput/AutoComponent_NetworkInput.prefab
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/AutoComponent_RPC.prefab
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/AutoComponent_RPC.scriptcanvas
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/AutoComponent_RPC_NetLevelEntity.scriptcanvas
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/GlobalGameData.scriptcanvas
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/GlobalGameData.scriptevents
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/Player.prefab
- AutomatedTesting/Levels/Multiplayer/AutoComponent_RPC/tags.txt
- AutomatedTesting/Levels/Multiplayer/BasicConnectivity_Connects/BasicConnectivity_Connects.prefab
- AutomatedTesting/Levels/Multiplayer/BasicConnectivity_Connects/Player.prefab
- AutomatedTesting/Levels/Multiplayer/BasicConnectivity_Connects/tags.txt
- AutomatedTesting/Levels/Multiplayer/ReactivatingNetEntity/ReactivatingNetEntity.prefab
- AutomatedTesting/Levels/Multiplayer/SimpleNetworkLevelEntity/Player.prefab
- AutomatedTesting/Levels/Multiplayer/SimpleNetworkLevelEntity/SimpleNetworkLevelEntity.prefab
- AutomatedTesting/Levels/Multiplayer/SimpleNetworkLevelEntity/SimpleNetworkLevelEntity.scriptcanvas
- AutomatedTesting/Levels/Multiplayer/SimpleNetworkLevelEntity/tags.txt
- AutomatedTesting/Levels/Physics/ForceRegion_PrefabInstantiates/ForceRegionEntity.prefab
- AutomatedTesting/Levels/Physics/ForceRegion_PrefabInstantiates/ForceRegion_PrefabInstantiates.prefab
- AutomatedTesting/ScriptCanvas/T92563191_test.scriptcanvas
- AutomatedTesting/ScriptCanvas/T92567321A.scriptcanvas
- AutomatedTesting/ScriptCanvas/T92567321B.scriptcanvas
- Code/Editor/PythonEditorFuncs.cpp
- Code/Editor/Util/ModalWindowDismisser.cpp
- Code/Editor/Util/ModalWindowDismisser.h
- Code/Tools/TestImpactFramework/CMakeLists.txt
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Artifact/Factory/TestImpactModuleCoverageFactory.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Artifact/Factory/TestImpactTestEnumerationSuiteFactory.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Artifact/Factory/TestImpactTestRunSuiteFactory.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Artifact/Factory/TestImpactTestTargetMetaMapFactoryUtils.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Artifact/Static/TestImpactTargetDescriptor.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/BuildTarget/Common/TestImpactBuildGraph.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/BuildTarget/Common/TestImpactBuildTarget.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/BuildTarget/Common/TestImpactBuildTargetException.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/BuildTarget/Common/TestImpactBuildTargetList.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Dependency/TestImpactChangeDependencyList.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Dependency/TestImpactDynamicDependencyMap.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Dependency/TestImpactSourceDependency.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Dependency/TestImpactTestSelectorAndPrioritizer.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Target/Common/TestImpactTarget.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/Target/Common/TestImpactTargetList.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/TestEngine/Common/Enumeration/TestImpactTestEngineEnumeration.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/TestEngine/Common/Run/TestImpactTestEngineInstrumentedRun.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/TestEngine/Common/Run/TestImpactTestEngineRegularRun.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Include/Static/TestRunner/Common/Enumeration/TestImpactTestEnumerationSerializer.h
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/Artifact/Factory/TestImpactTargetDescriptorFactory.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/Artifact/Factory/TestImpactTestEnumerationSuiteFactory.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/Artifact/Factory/TestImpactTestRunSuiteFactory.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/Artifact/Factory/TestImpactTestTargetMetaMapFactoryUtils.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/Target/Common/TestImpactTarget.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/TestImpactChangeListSerializer.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/Source/TestRunner/Common/Job/TestImpactTestRunWithCoverageJobData.cpp
- Code/Tools/TestImpactFramework/Runtime/Common/Code/testimpactframework_runtime_common_files.cmake
- Code/Tools/TestImpactFramework/Runtime/Python/Code/Source/Dependency/TestImpactPythonTestSelectorAndPrioritizer.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Utils/FrameCaptureTestBus.h
- Gems/Atom/Tools/MaterialCanvas/Scripts/TestGraphAPIs.py
- Gems/Atom/Tools/MaterialEditor/Scripts/GenerateAllMaterialScreenshots.py
- Gems/Atom/Utils/Code/Include/Atom/Utils/ImageComparison.h
- Gems/Atom/Utils/Code/Source/ImageComparison.cpp
- Gems/Atom/Utils/Code/Tests/ImageComparisonTests.cpp
- Gems/AtomContent/Sponza/Assets/Prefabs/test_sponza_material_conversion.prefab
- Gems/AtomLyIntegration/CommonFeatures/Assets/LevelAssets/default.slice
- Gems/AtomTressFX/Code/Assets/HairAsset.h
- Gems/AtomTressFX/Code/Passes/HairPPLLResolvePass.cpp
- Gems/AtomTressFX/Code/Rendering/HairCommon.cpp
- Gems/AtomTressFX/Code/Rendering/HairGlobalSettings.cpp
- Gems/AtomTressFX/Code/Rendering/HairGlobalSettings.h
- Gems/AtomTressFX/External/Code/src/TressFX/TressFXSettings.cpp
- Tools/LyTestTools/ly_test_tools/__init__.py
- Tools/LyTestTools/ly_test_tools/_internal/exceptions.py
- Tools/LyTestTools/ly_test_tools/_internal/managers/abstract_resource_locator.py
- Tools/LyTestTools/ly_test_tools/_internal/managers/artifact_manager.py
- Tools/LyTestTools/ly_test_tools/_internal/managers/ly_process_killer.py
- Tools/LyTestTools/ly_test_tools/_internal/managers/workspace.py
- Tools/LyTestTools/ly_test_tools/_internal/pytest_plugin/failed_test_rerun_command.py
- Tools/LyTestTools/ly_test_tools/_internal/pytest_plugin/multi_testing.py
- Tools/LyTestTools/ly_test_tools/_internal/pytest_plugin/terminal_report.py
- Tools/LyTestTools/ly_test_tools/_internal/pytest_plugin/test_tools_fixtures.py
- Tools/LyTestTools/ly_test_tools/builtin/helpers.py
- Tools/LyTestTools/ly_test_tools/cli/__init__.py
- Tools/LyTestTools/ly_test_tools/cli/codeowners_hint.py
- Tools/LyTestTools/ly_test_tools/environment/file_system.py
- Tools/LyTestTools/ly_test_tools/environment/process_utils.py
- Tools/LyTestTools/ly_test_tools/environment/watchdog.py
- Tools/LyTestTools/ly_test_tools/launchers/__init__.py
- Tools/LyTestTools/ly_test_tools/launchers/launcher_helper.py
- Tools/LyTestTools/ly_test_tools/launchers/platforms/android/launcher.py
- Tools/LyTestTools/ly_test_tools/launchers/platforms/base.py
- Tools/LyTestTools/ly_test_tools/launchers/platforms/linux/launcher.py
- Tools/LyTestTools/ly_test_tools/launchers/platforms/mac/launcher.py
- Tools/LyTestTools/ly_test_tools/launchers/platforms/win/launcher.py
- Tools/LyTestTools/ly_test_tools/log/log_monitor.py
- Tools/LyTestTools/ly_test_tools/mobile/android.py
- Tools/LyTestTools/ly_test_tools/o3de/ap_log_parser.py
- Tools/LyTestTools/ly_test_tools/o3de/asset_processor.py
- Tools/LyTestTools/ly_test_tools/o3de/asset_processor_config_util.py
- Tools/LyTestTools/ly_test_tools/o3de/asset_processor_utils.py
- Tools/LyTestTools/ly_test_tools/o3de/atom_tools_test.py
- Tools/LyTestTools/ly_test_tools/o3de/editor_test.py
- Tools/LyTestTools/ly_test_tools/o3de/editor_test_utils.py
- Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py
- Tools/LyTestTools/ly_test_tools/o3de/pipeline_utils.py
- Tools/LyTestTools/ly_test_tools/o3de/settings.py
- Tools/LyTestTools/setup.py
- Tools/LyTestTools/tests/CMakeLists.txt
- Tools/LyTestTools/tests/integ/__init__.py
- Tools/LyTestTools/tests/integ/sanity_tests.py
- Tools/LyTestTools/tests/integ/test_o3de_codeowners.py
- Tools/LyTestTools/tests/unit/test_abstract_resource_locator.py
- Tools/LyTestTools/tests/unit/test_artifact_manager.py
- Tools/LyTestTools/tests/unit/test_asset_processor.py
- Tools/LyTestTools/tests/unit/test_builtin_helpers.py
- Tools/LyTestTools/tests/unit/test_codeowners_hint.py
- Tools/LyTestTools/tests/unit/test_editor_test_utils.py
- Tools/LyTestTools/tests/unit/test_file_system.py
- Tools/LyTestTools/tests/unit/test_fixtures.py
- Tools/LyTestTools/tests/unit/test_launcher_android.py
- Tools/LyTestTools/tests/unit/test_launcher_base.py
- Tools/LyTestTools/tests/unit/test_launcher_linux.py
- Tools/LyTestTools/tests/unit/test_launcher_mac.py
- Tools/LyTestTools/tests/unit/test_launcher_win.py
- Tools/LyTestTools/tests/unit/test_log_monitor.py
- Tools/LyTestTools/tests/unit/test_o3de_editor_test.py
- Tools/LyTestTools/tests/unit/test_o3de_multi_test_framework.py
- Tools/LyTestTools/tests/unit/test_process_utils.py
- Tools/LyTestTools/tests/unit/test_py_logging_util.py
- Tools/LyTestTools/tests/unit/test_pytest_plugin_editor_test.py
- Tools/LyTestTools/tests/unit/test_settings.py
- Tools/LyTestTools/tests/unit/test_terminal_report.py
- Tools/LyTestTools/tests/unit/test_workspace.py
- cmake/LYTestWrappers.cmake
- cmake/TestImpactFramework/ConsoleFrontendConfig.in
- cmake/TestImpactFramework/EnumeratedTests.in
- cmake/TestImpactFramework/LYTestImpactFramework.cmake
- cmake/TestImpactFramework/LYTestImpactTestData.in
- cmake/TestImpactFramework/SourceToTargetMapping.in
- cmake/TestImpactFramework/TestImpactTestTargetConfig.cmake
- pytest.ini
- scripts/build/TestImpactAnalysis/Testing/__init__.py
- scripts/build/TestImpactAnalysis/Testing/conftest.py
- scripts/build/TestImpactAnalysis/Testing/test_tiaf_tools.py
- scripts/build/TestImpactAnalysis/Testing/test_tiaf_unit_tests.py
- scripts/build/TestImpactAnalysis/git_utils.py
- scripts/build/TestImpactAnalysis/mars_utils.py
- scripts/build/TestImpactAnalysis/persistent_storage/__init__.py
- scripts/build/TestImpactAnalysis/persistent_storage/tiaf_persistent_storage.py
- scripts/build/TestImpactAnalysis/persistent_storage/tiaf_persistent_storage_local.py
- scripts/build/TestImpactAnalysis/persistent_storage/tiaf_persistent_storage_s3.py
- scripts/build/TestImpactAnalysis/storage_query_tool/__init__.py
- scripts/build/TestImpactAnalysis/storage_query_tool/base_storage_query_tool.py
- scripts/build/TestImpactAnalysis/storage_query_tool/local_storage_query_tool.py
- scripts/build/TestImpactAnalysis/storage_query_tool/s3_storage_query_tool.py
- scripts/build/TestImpactAnalysis/test_impact/__init__.py
- scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py
- scripts/build/TestImpactAnalysis/test_impact/native_test_impact.py
- scripts/build/TestImpactAnalysis/test_impact/python_test_impact.py
- scripts/build/TestImpactAnalysis/test_impact/runtime_test_impact_args.py
- scripts/build/TestImpactAnalysis/tiaf_driver.py
- scripts/build/TestImpactAnalysis/tiaf_report_constants.py
- scripts/build/TestImpactAnalysis/tiaf_tools.py
- scripts/build/codeowners_hint.py

</details>



This page details the testing infrastructure used within O3DE, focusing on the `LyTestTools` Python testing framework, the Test Impact Analysis Framework (TIAF), automated editor tests utilizing the hydra pattern, and the pytest-based organization of test suites. The goal is to provide a comprehensive understanding of how tests are structured, executed, and managed within the O3DE ecosystem.

## LyTestTools Python Testing Framework

The `LyTestTools` framework provides a set of Python utilities designed to simplify the creation and execution of O3DE tests. It supports various test execution patterns, including single, shared, batched, and parallel tests, to optimize test run duration and manage environmental side-effects.

The core of the framework is built around the `MultiTestSuite` class [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:132-132](), which serves as a base for defining test suites. For editor-specific tests, `EditorTestSuite` [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:132-132]() extends `MultiTestSuite` to provide functionalities tailored for the O3DE Editor.

### Test Types

`LyTestTools` defines several test types to cater to different testing needs:

*   **`SingleTest`**: [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:68-73]() Runs a single test in a dedicated executable instance. This is useful for isolating tests and debugging. `EditorSingleTest` [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:41-46]() is its editor-specific counterpart.
*   **`SharedTest`**: [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:100-108]() A base class for tests that can be run in parallel across multiple instances or batched serially within a single instance. It aims to minimize overall test run duration.
*   **`ParallelTest`**: [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:115-117]() Inherits from `SharedTest` and is designed to run in parallel across multiple instances. It is not batched serially. `EditorParallelTest` [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:110-119]() is the editor-specific version.
*   **`BatchedTest`**: [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:121-124]() Inherits from `SharedTest` and is designed to run serially batched within a single instance. It is not executed in parallel across multiple instances. `EditorBatchedTest` [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:121-129]() is the editor-specific version.

These test types are defined in `Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py` [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:1-124]().

### Test Suite Structure

A typical test suite using `LyTestTools` involves subclassing `EditorTestSuite` and defining inner classes for each test case. For example, `AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Main.py` defines `TestAutomation` which inherits from `EditorTestSuite`.

```python
# AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Main.py
class TestAutomation(EditorTestSuite):
    class test_PhysX_Primitive_Collider_Component_CRUD(EditorBatchedTest):
        from .tests.EntityComponentTests import PhysX_Primitive_Collider_Component_CRUD as test_module
```

Another common pattern is using the `TestAutomationBase` class which provides standard `_run_test` logic for regular `pytest` functions as seen in the Physics periodic suite [AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Periodic.py:24-42]().

Sources:
* [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:41-46]()
* [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:110-132]()
* [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:68-132]()
* [AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Periodic.py:24-42]()

### Editor Test Utilities

The `editor_python_test_tools/utils.py` [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:1-7]() module provides a collection of static helper methods for editor tests. These include:

*   `TestHelper.init_idle()`: Enables the editor's idle mode via `azlmbr.legacy.general.idle_enable(True)` [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:50-52]().
*   `TestHelper.create_level(level_name: str)`: Creates a new level from a template [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:54-85]().
*   `TestHelper.open_level(directory: str, level: str, no_prompt: bool = True)`: Opens an existing level using `general.open_level_no_prompt` [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:88-118]().
*   `TestHelper.enter_game_mode(msgtuple_success_fail: Tuple[str, str])`: Transitions the editor into game mode [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:119-129]().
*   `TestHelper.succeed_if_log_line_found(...)` and `TestHelper.fail_if_log_line_found(...)`: Utilities for asserting the presence or absence of specific log messages [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:147-160]().

These utilities are crucial for automating interactions with the O3DE Editor during tests.

Sources:
* [AutomatedTesting/Gem/PythonTests/EditorPythonTestTools/editor_python_test_tools/utils.py:1-160]()

## Test Impact Analysis Framework (TIAF)

The Test Impact Analysis Framework (TIAF) is a system designed to optimize test execution by identifying and running only those tests that are impacted by recent code changes. TIAF operates by tracking code coverage and dependencies between source files and test targets.

### TIAF Components

TIAF consists of several key components:

*   **CMake Integration**: `LYTestImpactFramework.cmake` [cmake/TestImpactFramework/LYTestImpactFramework.cmake:1-125]() defines CMake functions and variables to configure TIAF, including paths for artifacts, mappings, and dependency graphs. It sets the `LY_TEST_IMPACT_WORKING_DIR` [cmake/TestImpactFramework/LYTestImpactFramework.cmake:26-26]() for storage.
*   **Python Driver**: `tiaf_driver.py` [scripts/build/TestImpactAnalysis/tiaf_driver.py:1-233]() is the main entry point. It parses command-line arguments and selects the appropriate runtime: `NativeTestImpact` or `PythonTestImpact` [scripts/build/TestImpactAnalysis/tiaf_driver.py:200-203]().
*   **`BaseTestImpact`**: [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:46-46]() An abstract base class that manages the logic for determining change lists [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:58-59]() and sequence types.
*   **Persistent Storage**: TIAF handles historic data via `PersistentStorageLocal` and `PersistentStorageS3` [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:100-114]().

### TIAF Workflow and Data Flow

TIAF flow transitions from arguments to the selected runtime implementation.

Diagram: TIAF Runtime Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["CLI Arguments"]
        Storage["Historic Data"]
        Selection["Test Subset"]
    end

    subgraph "Code Entity Space (TIAF)"
        Driver["tiaf_driver.py:main"]
        RuntimeMapping["tiaf_driver.py:SUPPORTED_RUNTIMES"]
        NativeImpact["NativeTestImpact"]
        PythonImpact["PythonTestImpact"]
        BaseImpact["BaseTestImpact"]
        SeqType["BaseTestImpact._determine_source_of_truth"]
    end

    Input --> Driver
    Driver --> RuntimeMapping
    RuntimeMapping -- "native" --> NativeImpact
    RuntimeMapping -- "python" --> PythonImpact
    NativeImpact -- "inherits" --> BaseImpact
    PythonImpact -- "inherits" --> BaseImpact
    Storage --> SeqType
    SeqType --> Selection
```
Sources:
* [scripts/build/TestImpactAnalysis/tiaf_driver.py:200-203]()
* [scripts/build/TestImpactAnalysis/tiaf_driver.py:206-210]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:46-46]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:58-59]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:100-114]()

### TIAF Workflow Steps

1.  **Configuration**: TIAF uses a `tiaf.json` config file [cmake/TestImpactFramework/LYTestImpactFramework.cmake:56-59]().
2.  **Sequence Determination**: TIAF decides on the test sequence type based on whether a change list exists or if the branch is the "source of truth":
    *   `TIA_SEED`: Runs all instrumented tests to generate initial coverage [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:130-132]().
    *   `TIA_ON`: Runs only impacted tests with instrumentation [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:120-120]().
    *   `TIA_REGULAR`: Runs all tests without instrumentation [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:135-135]().

Sources:
* [cmake/TestImpactFramework/LYTestImpactFramework.cmake:1-110]()
* [cmake/TestImpactFramework/LYTestImpactFramework.cmake:56-59]()
* [scripts/build/TestImpactAnalysis/tiaf_driver.py:1-233]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:1-144]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:120-120]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:130-132]()
* [scripts/build/TestImpactAnalysis/test_impact/base_test_impact.py:135-135]()

## Automated Editor Tests using the Hydra Pattern

The "Hydra Pattern" refers to launching and managing concurrent O3DE Editor instances. This is orchestrated via `EditorTestSuite` [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:132-132]().

### Integration with Launchers

Launchers in `ly_test_tools.launchers.platforms` handle the OS-level process management. `EditorTestSuite` configures these via `global_extra_cmdline_args` which defaults to `["-BatchMode", "-autotest_mode"]` [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:138-138]().

Diagram: Editor Test Execution Flow
```mermaid
graph TD
    subgraph "Execution Controller"
        Suite["EditorTestSuite:pytest_multitest_makeitem"]
        Collector["EditorTestSuite.MultiTestCollector"]
    end

    subgraph "Process Management"
        WinLaunch["WinEditor"]
        LinuxLaunch["LinuxEditor"]
        BatchArgs["EditorTestSuite.global_extra_cmdline_args"]
    end

    subgraph "Test Types"
        Single["EditorSingleTest"]
        Parallel["EditorParallelTest"]
        Batched["EditorBatchedTest"]
    end

    Suite --> Collector
    Collector --> Single
    Collector --> Parallel
    Collector --> Batched
    Single --> WinLaunch
    Parallel --> LinuxLaunch
    BatchArgs --> WinLaunch
```
Sources:
* [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:41-162]()
* [Tools/LyTestTools/ly_test_tools/o3de/editor_test.py:138-138]()
* [Tools/LyTestTools/ly_test_tools/o3de/multi_test_framework.py:1-132]()

## Pytest-based Test Suite Organization

O3DE organizes tests into subdirectories within `AutomatedTesting/Gem/PythonTests/` [AutomatedTesting/Gem/PythonTests/CMakeLists.txt:17-66]().

### Directory Structure and Markers

Test suites use `pytest` markers to categorize runs (e.g., `@pytest.mark.SUITE_periodic` [AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Periodic.py:24-24](), `@pytest.mark.REQUIRES_gpu` [AutomatedTesting/Gem/PythonTests/scripting/TestSuite_Periodic.py:26-26]()).

### Test Utilities and Constants

Tests rely on shared constants and helpers:
*   **Atom Constants**: [AutomatedTesting/Gem/PythonTests/Atom/atom_utils/atom_constants.py:10-211]() defines enums for lighting types, shadow filter methods, and AO settings.
*   **Atom Component Properties**: The `AtomComponentProperties` class [AutomatedTesting/Gem/PythonTests/Atom/atom_utils/atom_constants.py:214-259]() provides property path strings for reflective editing in Python scripts.

Sources:
* [AutomatedTesting/Gem/PythonTests/CMakeLists.txt:1-66]()
* [AutomatedTesting/Gem/PythonTests/Physics/TestSuite_Periodic.py:11-45]()
* [AutomatedTesting/Gem/PythonTests/scripting/TestSuite_Periodic.py:26-100]()
* [AutomatedTesting/Gem/PythonTests/Atom/atom_utils/atom_constants.py:10-259]()

---

# Page: Project and Gem Management

# Project and Gem Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Tools/ProjectManager/Source/GemRepo/GemRepoAddDialog.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoAddDialog.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoInfo.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoInspector.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoItemDelegate.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoItemDelegate.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoListView.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoListView.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoModel.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoModel.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoScreen.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoScreen.h
- Code/Tools/ProjectManager/Source/ProjectInfo.cpp
- Code/Tools/ProjectManager/Source/ProjectInfo.h
- Code/Tools/ProjectManager/Source/ProjectManagerDefs.h
- Code/Tools/ProjectManager/Source/PythonBindings.cpp
- Code/Tools/ProjectManager/Source/PythonBindings.h
- Code/Tools/ProjectManager/Source/PythonBindingsInterface.h
- scripts/o3de.py
- scripts/o3de/o3de/cmake.py
- scripts/o3de/o3de/compatibility.py
- scripts/o3de/o3de/disable_gem.py
- scripts/o3de/o3de/download.py
- scripts/o3de/o3de/enable_gem.py
- scripts/o3de/o3de/engine_properties.py
- scripts/o3de/o3de/engine_template.py
- scripts/o3de/o3de/get_registration.py
- scripts/o3de/o3de/global_project.py
- scripts/o3de/o3de/manifest.py
- scripts/o3de/o3de/print_registration.py
- scripts/o3de/o3de/project_properties.py
- scripts/o3de/o3de/register.py
- scripts/o3de/o3de/repo.py
- scripts/o3de/o3de/sha256.py
- scripts/o3de/o3de/utils.py
- scripts/o3de/o3de/validation.py
- scripts/o3de/tests/test_disable_gem.py
- scripts/o3de/tests/test_download.py
- scripts/o3de/tests/test_enable_gem.py
- scripts/o3de/tests/test_engine_template.py
- scripts/o3de/tests/test_manifest.py
- scripts/o3de/tests/test_print_registration.py
- scripts/o3de/tests/test_project_properties.py
- scripts/o3de/tests/test_register.py
- scripts/o3de/tests/test_repo.py
- scripts/o3de/tests/test_utils.py

</details>



## Purpose and Scope

The Project and Gem Management system handles the complete lifecycle of Open 3D Engine (O3DE) projects and gems, covering creation, registration, dependency resolution, and remote repository integration. This parent page provides a high-level overview of the manifest-driven architecture, Python lifecycle management modules, and their integration with user interfaces. 

For detailed information on specific subsystems, refer to the following child pages:
- **Project Manager**: For details on the Project Manager application, C++/Python interop, remote repository discovery, and CLI tools, see [Project Manager](#6.1).
- **Templates and Scaffolding**: For details on project/gem template schemas, variable substitution, and file transformation pipelines, see [Templates and Scaffolding](#6.2).

Sources:
- [scripts/o3de/o3de/manifest.py:1-109]()
- [scripts/o3de/o3de/repo.py:1-22]()
- [scripts/o3de/o3de/register.py:1-27]()

## Overview

Lifecycle management in O3DE is implemented through a Python package (`scripts/o3de/o3de/`) that manipulates JSON manifest files (`engine.json`, `project.json`, `gem.json`, and `o3de_manifest.json`). These capabilities are exposed via the command-line interface `scripts/o3de.py` and embedded into graphical tools via the C++ `PythonBindings` class.

| Capability | Description | Key Modules & Classes |
|------------|-------------|-----------------------|
| Creation | Instantiate projects and gems from templates with parameter substitution | `scripts/o3de/o3de/engine_template.py` [scripts/o3de/o3de/engine_template.py:1-20]() |
| Registration | Register objects with the O3DE manifest system for engine-wide or user discovery | `scripts/o3de/o3de/register.py` [scripts/o3de/o3de/register.py:1-27]() |
| Dependency Resolution | Resolve gem dependencies, compatibility specifiers, and enabled lists | `scripts/o3de/o3de/compatibility.py`, `Code/Tools/ProjectManager/Source/PythonBindings.cpp` [Code/Tools/ProjectManager/Source/PythonBindings.cpp:50-52]() |
| Remote Repository Integration | Download, cache, validate, and query remote archives and repos | `scripts/o3de/o3de/repo.py`, `scripts/o3de/o3de/download.py` [scripts/o3de/o3de/repo.py:1-22](), [scripts/o3de/o3de/download.py:1-11]() |
| Manifest Management | Read and write JSON manifests tracking registered entities | `scripts/o3de/o3de/manifest.py` [scripts/o3de/o3de/manifest.py:1-10]() |

Sources:
- [scripts/o3de.py:1-15]()
- [scripts/o3de/o3de/manifest.py:1-109]()
- [Code/Tools/ProjectManager/Source/PythonBindings.cpp:34-52]()

## System Architecture

The management infrastructure decouples core lifecycle execution logic (implemented in Python) from the interface layers (the CLI script `scripts/o3de.py` and the GUI application `ProjectManager`).

### System Architecture and Code Entity Mapping

Diagram: Project and Gem Management System Architecture

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        CLI_Interface["Command Line Entry"]
        GUI_Interface["Project Manager GUI"]
        ManifestStorage["Manifest Storage"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        o3de_script["scripts/o3de.py"]
        PythonBindings_cpp["O3DE::ProjectManager::PythonBindings"]
        IPythonBindings_h["O3DE::ProjectManager::IPythonBindings"]
        manifest_py["o3de.manifest"]
        repo_py["o3de.repo"]
        register_py["o3de.register"]
        engine_template_py["o3de.engine_template"]
        download_py["o3de.download"]
        o3de_manifest_json["o3de_manifest.json"]
        engine_json["engine.json"]
    end

    CLI_Interface --> o3de_script
    GUI_Interface --> PythonBindings_cpp
    PythonBindings_cpp -- "implements" --> IPythonBindings_h
    PythonBindings_cpp -- "pybind11 calls" --> manifest_py
    PythonBindings_cpp -- "pybind11 calls" --> repo_py
    PythonBindings_cpp -- "pybind11 calls" --> download_py
    o3de_script --> register_py
    o3de_script --> engine_template_py
    manifest_py --> o3de_manifest_json
    engine_template_py --> engine_json
```

Sources:
- [scripts/o3de.py:1-25]()
- [Code/Tools/ProjectManager/Source/PythonBindings.h:24-100]()
- [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:29-50]()
- [scripts/o3de/o3de/manifest.py:1-20]()

## Project Manager Application

The C++/Qt Project Manager application provides a graphical shell for managing projects, gems, and remote repository catalogs. It embeds a Python interpreter via `pybind11` inside `O3DE::ProjectManager::PythonBindings` to delegate operations like repository refreshing, gem downloading, and project scaffolding to the Python library.

For deep technical details on the C++/Python interop layer, UI models (`GemRepoModel`), manifest systems, and CLI tools, see [Project Manager](#6.1).

Sources:
- [Code/Tools/ProjectManager/Source/PythonBindings.h:24-119]()
- [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:29-100]()
- [Code/Tools/ProjectManager/Source/PythonBindings.cpp:34-70]()

## Templates and Scaffolding

O3DE uses a template-driven scaffolding engine to initialize new projects, gems, and components. Templates define file sets, metadata schemas (`template.json`), and rules for variable substitution and license header manipulation.

For complete coverage of the template schema, file transformation pipelines, and built-in template hierarchies, see [Templates and Scaffolding](#6.2).

Sources:
- [scripts/o3de/o3de/engine_template.py:1-24]()
- [scripts/o3de/o3de/engine_template.py:174-200]()

## Manifest System and Configuration

Entity discovery relies on structured JSON manifests. The engine root contains `engine.json`, which defines engine metadata, default built-in gems, and supported template paths [engine.json:1-135](). User-level configuration and external registrations are stored in `~/.o3de/o3de_manifest.json` [scripts/o3de/o3de/manifest.py:164-165]().

Sources:
- [engine.json:1-135]()
- [scripts/o3de/o3de/manifest.py:164-165]()

## Remote Repository Integration

Remote repositories allow developers to fetch external projects and gems. The `o3de.repo` module handles `repo.json` downloading and caching [scripts/o3de/o3de/repo.py:62-71](), validation of remote objects [scripts/o3de/o3de/repo.py:105-166](), and cryptographic verification via SHA256 hashes (`o3de.download`) [scripts/o3de/o3de/download.py:45-81]().

Sources:
- [scripts/o3de/o3de/repo.py:62-166]()
- [scripts/o3de/o3de/download.py:45-81]()

---

# Page: Project Manager

# Project Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Tools/ProjectManager/Platform/Linux/ProjectBuilderWorker_linux.cpp
- Code/Tools/ProjectManager/Platform/Linux/ProjectUtils_linux.cpp
- Code/Tools/ProjectManager/Platform/Mac/ProjectBuilderWorker_mac.cpp
- Code/Tools/ProjectManager/Platform/Mac/ProjectUtils_mac.cpp
- Code/Tools/ProjectManager/Platform/Windows/ProjectBuilderWorker_windows.cpp
- Code/Tools/ProjectManager/Platform/Windows/ProjectUtils_windows.cpp
- Code/Tools/ProjectManager/Resources/ProjectManager.qrc
- Code/Tools/ProjectManager/Resources/ProjectManager.qss
- Code/Tools/ProjectManager/Source/AddRemoteProjectDialog.cpp
- Code/Tools/ProjectManager/Source/Application.cpp
- Code/Tools/ProjectManager/Source/Application.h
- Code/Tools/ProjectManager/Source/CreateAGemScreen.cpp
- Code/Tools/ProjectManager/Source/CreateAGemScreen.h
- Code/Tools/ProjectManager/Source/CreateProjectCtrl.cpp
- Code/Tools/ProjectManager/Source/CreateProjectCtrl.h
- Code/Tools/ProjectManager/Source/DownloadController.cpp
- Code/Tools/ProjectManager/Source/DownloadController.h
- Code/Tools/ProjectManager/Source/DownloadWorker.cpp
- Code/Tools/ProjectManager/Source/DownloadWorker.h
- Code/Tools/ProjectManager/Source/EditAGemScreen.cpp
- Code/Tools/ProjectManager/Source/EditAGemScreen.h
- Code/Tools/ProjectManager/Source/EngineScreenCtrl.cpp
- Code/Tools/ProjectManager/Source/EngineScreenCtrl.h
- Code/Tools/ProjectManager/Source/FormOptionsWidget.cpp
- Code/Tools/ProjectManager/Source/FormOptionsWidget.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogHeaderWidget.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogHeaderWidget.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogScreen.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogScreen.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemFilterWidget.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemFilterWidget.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemInfo.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemInfo.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemInspector.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemInspector.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemItemDelegate.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemItemDelegate.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemListHeaderWidget.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemListHeaderWidget.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemListView.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemListView.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemModel.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemModel.h
- Code/Tools/ProjectManager/Source/GemCatalog/GemSortFilterProxyModel.cpp
- Code/Tools/ProjectManager/Source/GemCatalog/GemSortFilterProxyModel.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoAddDialog.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoAddDialog.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoInfo.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoInspector.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoItemDelegate.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoItemDelegate.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoListView.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoListView.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoModel.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoModel.h
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoScreen.cpp
- Code/Tools/ProjectManager/Source/GemRepo/GemRepoScreen.h
- Code/Tools/ProjectManager/Source/ProjectBuilderController.cpp
- Code/Tools/ProjectManager/Source/ProjectBuilderController.h
- Code/Tools/ProjectManager/Source/ProjectBuilderWorker.cpp
- Code/Tools/ProjectManager/Source/ProjectBuilderWorker.h
- Code/Tools/ProjectManager/Source/ProjectButtonWidget.cpp
- Code/Tools/ProjectManager/Source/ProjectButtonWidget.h
- Code/Tools/ProjectManager/Source/ProjectExportController.cpp
- Code/Tools/ProjectManager/Source/ProjectExportController.h
- Code/Tools/ProjectManager/Source/ProjectExportWorker.cpp
- Code/Tools/ProjectManager/Source/ProjectExportWorker.h
- Code/Tools/ProjectManager/Source/ProjectInfo.cpp
- Code/Tools/ProjectManager/Source/ProjectInfo.h
- Code/Tools/ProjectManager/Source/ProjectManagerBuses.h
- Code/Tools/ProjectManager/Source/ProjectManagerDefs.h
- Code/Tools/ProjectManager/Source/ProjectManagerWindow.cpp
- Code/Tools/ProjectManager/Source/ProjectManagerWindow.h
- Code/Tools/ProjectManager/Source/ProjectUtils.cpp
- Code/Tools/ProjectManager/Source/ProjectUtils.h
- Code/Tools/ProjectManager/Source/ProjectsScreen.cpp
- Code/Tools/ProjectManager/Source/ProjectsScreen.h
- Code/Tools/ProjectManager/Source/PythonBindings.cpp
- Code/Tools/ProjectManager/Source/PythonBindings.h
- Code/Tools/ProjectManager/Source/PythonBindingsInterface.h
- Code/Tools/ProjectManager/Source/ScreenDefs.h
- Code/Tools/ProjectManager/Source/ScreenFactory.cpp
- Code/Tools/ProjectManager/Source/ScreenWidget.h
- Code/Tools/ProjectManager/Source/ScreensCtrl.cpp
- Code/Tools/ProjectManager/Source/ScreensCtrl.h
- Code/Tools/ProjectManager/Source/TextOverflowWidget.cpp
- Code/Tools/ProjectManager/Source/TextOverflowWidget.h
- Code/Tools/ProjectManager/Source/UpdateProjectCtrl.cpp
- Code/Tools/ProjectManager/Source/UpdateProjectCtrl.h
- Code/Tools/ProjectManager/Source/main.cpp
- Code/Tools/ProjectManager/project_manager_files.cmake
- Code/Tools/ProjectManager/project_manager_tests_files.cmake
- Code/Tools/ProjectManager/tests/ApplicationTests.cpp
- Code/Tools/ProjectManager/tests/PythonBindingsTests.cpp
- Code/Tools/ProjectManager/tests/TextOverflowTests.cpp
- Templates/RemoteRepo/Template/Gems/README.md
- Templates/RemoteRepo/Template/Projects/README.md
- Templates/RemoteRepo/Template/Templates/README.md
- Templates/RemoteRepo/Template/repo.json
- Templates/RemoteRepo/preview.png
- Templates/RemoteRepo/template.json
- scripts/o3de.py
- scripts/o3de/o3de/cmake.py
- scripts/o3de/o3de/compatibility.py
- scripts/o3de/o3de/disable_gem.py
- scripts/o3de/o3de/download.py
- scripts/o3de/o3de/enable_gem.py
- scripts/o3de/o3de/engine_properties.py
- scripts/o3de/o3de/engine_template.py
- scripts/o3de/o3de/gem_properties.py
- scripts/o3de/o3de/get_registration.py
- scripts/o3de/o3de/git_utils.py
- scripts/o3de/o3de/github_utils.py
- scripts/o3de/o3de/gitproviderinterface.py
- scripts/o3de/o3de/global_project.py
- scripts/o3de/o3de/manifest.py
- scripts/o3de/o3de/print_registration.py
- scripts/o3de/o3de/project_properties.py
- scripts/o3de/o3de/register.py
- scripts/o3de/o3de/repo.py
- scripts/o3de/o3de/repo_properties.py
- scripts/o3de/o3de/sha256.py
- scripts/o3de/o3de/utils.py
- scripts/o3de/o3de/validation.py
- scripts/o3de/tests/test_disable_gem.py
- scripts/o3de/tests/test_download.py
- scripts/o3de/tests/test_enable_gem.py
- scripts/o3de/tests/test_engine_template.py
- scripts/o3de/tests/test_gem_properties.py
- scripts/o3de/tests/test_manifest.py
- scripts/o3de/tests/test_print_registration.py
- scripts/o3de/tests/test_project_properties.py
- scripts/o3de/tests/test_register.py
- scripts/o3de/tests/test_repo.py
- scripts/o3de/tests/test_repo_properties.py
- scripts/o3de/tests/test_utils.py

</details>



The Project Manager is O3DE's comprehensive system for creating, configuring, and managing projects, engines, gems, and templates. It provides both a graphical user interface and command-line tools for developers to work with O3DE content, handle remote repositories, and automate development workflows.

The Project Manager bridges C++ GUI components with Python-based automation scripts, offering functionality for project creation, gem management, engine registration, template instantiation, and remote content downloading.

## Architecture Overview

The Project Manager follows a layered architecture that separates the user interface from the business logic through a Python bindings interface.

```mermaid
graph TD
    subgraph "User Interface Layer"
        GUI["O3DE::ProjectManager::ProjectsScreen"]
        CLI["o3de.py CLI"]
    end
    
    subgraph "Interface Layer" 
        PythonBindings["O3DE::ProjectManager::PythonBindings"]
        IPythonBindings["O3DE::ProjectManager::IPythonBindings"]
    end
    
    subgraph "Python Business Logic"
        Manifest["o3de.manifest"]
        Register["o3de.register"] 
        Repo["o3de.repo"]
        Template["o3de.engine_template"]
        Download["o3de.download"]
    end
    
    subgraph "Data Layer"
        O3DEManifest["o3de_manifest.json"]
        ProjectJSON["project.json"]
        EngineJSON["engine.json"]
        GemJSON["gem.json"]
        RepoCache["Repository Cache"]
    end
    
    GUI --> IPythonBindings
    CLI --> Manifest
    CLI --> Register
    CLI --> Repo
    
    IPythonBindings --> PythonBindings
    PythonBindings --> Manifest
    PythonBindings --> Register
    PythonBindings --> Repo
    PythonBindings --> Template
    PythonBindings --> Download
    
    Manifest --> O3DEManifest
    Manifest --> ProjectJSON
    Manifest --> EngineJSON
    Manifest --> GemJSON
    Register --> O3DEManifest
    Repo --> RepoCache
```

Sources: [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:29-32](), [Code/Tools/ProjectManager/Source/PythonBindings.h:24-26](), [scripts/o3de/o3de/manifest.py:164-165]()

## Python Bindings Interface

The `IPythonBindings` interface serves as the contract between the C++ GUI and Python automation scripts [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:29-36](). The `PythonBindings` class implements this interface using `pybind11` to execute Python code from C++ [Code/Tools/ProjectManager/Source/PythonBindings.h:24-26](), [Code/Tools/ProjectManager/Source/PythonBindings.cpp:16-20]().

```mermaid
graph LR
    subgraph "C++ Interface Space"
        IPythonBindings["IPythonBindings"]
        PythonBindings["PythonBindings"]
        ExecuteWithLock["ExecuteWithLock"]
    end
    
    subgraph "Python Execution Space"
        pybind11["pybind11::embed"]
        m_register["o3de.register"]
        m_manifest["o3de.manifest"] 
        m_engineTemplate["o3de.engine_template"]
        m_download["o3de.download"]
        m_repo["o3de.repo"]
    end
    
    IPythonBindings --> PythonBindings
    PythonBindings --> ExecuteWithLock
    ExecuteWithLock --> pybind11
    pybind11 --> m_register
    pybind11 --> m_manifest
    pybind11 --> m_engineTemplate
    pybind11 --> m_download
    pybind11 --> m_repo
```

Sources: [Code/Tools/ProjectManager/Source/PythonBindings.h:24-119](), [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:29-167]()

The interface provides methods for:

| Category | Key Methods | Purpose |
|----------|-------------|---------|
| Engine Management | `GetEngineInfo()`, `SetEngineInfo()`, `GetAllEngineInfos()` | Engine registration and metadata [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:64-92]() |
| Project Management | `CreateProject()`, `GetProjects()`, `AddProject()`, `UpdateProject()` | Project lifecycle management [Code/Tools/ProjectManager/Source/PythonBindings.h:57-64]() |
| Gem Management | `CreateGem()`, `GetGemInfo()`, `RegisterGem()`, `GetEnabledGems()` | Gem installation and configuration [Code/Tools/ProjectManager/Source/PythonBindings.h:47-54]() |
| Repository Management | `ValidateRepository()`, `RefreshGemRepo()`, `DownloadGem()` | Remote content management [Code/Tools/ProjectManager/Source/PythonBindings.h:44-44](), [Code/Tools/ProjectManager/Source/PythonBindings.h:75-84]() |
| Template Management | `GetProjectTemplates()`, `GetGemTemplates()` | Template discovery and instantiation [Code/Tools/ProjectManager/Source/PythonBindings.h:93-96]() |

Sources: [Code/Tools/ProjectManager/Source/PythonBindingsInterface.h:29-415](), [Code/Tools/ProjectManager/Source/PythonBindings.h:37-96]()

### Python Output Redirection

The `PythonBindings` class handles redirecting Python's `stdout` and `stderr` to C++ logging mechanisms. This is achieved by replacing `sys.stdout` and `sys.stderr` with custom Python objects (`RedirectOutput`) that call C++ functions [Code/Tools/ProjectManager/Source/PythonBindings.cpp:72-201]().

```mermaid
graph TD
    subgraph "C++ Space"
        PythonBindingsClass["PythonBindings"]
        OnStdOutFunc["OnStdOut"]
        OnStdErrorFunc["OnStdError"]
    end

    subgraph "Python Bindings Space"
        RedirectOutputModule["azlmbr_redirect"]
        RedirectOutputType["RedirectOutputType"]
        RedirectWriteFunc["RedirectWrite"]
        RedirectFlushFunc["RedirectFlush"]
    end

    subgraph "Python Standard Library"
        SysModule["sys"]
        SysStdout["sys.stdout"]
        SysStderr["sys.stderr"]
    end

    PythonBindingsClass -- "Initializes" --> RedirectOutputModule
    RedirectOutputModule -- "Defines" --> RedirectOutputType
    RedirectOutputType -- "Methods" --> RedirectWriteFunc
    RedirectOutputType -- "Methods" --> RedirectFlushFunc

    PythonBindingsClass -- "Calls SetRedirection" --> SysModule
    SysModule -- "Replaces" --> SysStdout
    SysModule -- "Replaces" --> SysStderr

    SysStdout -- "Calls" --> RedirectWriteFunc
    SysStderr -- "Calls" --> RedirectWriteFunc
    RedirectWriteFunc -- "Calls C++ Callback" --> OnStdOutFunc
    RedirectWriteFunc -- "Calls C++ Callback" --> OnStdErrorFunc
```

The `RedirectOutput` struct holds a `RedirectOutputFunc` which is an `AZStd::function<void(const char*)>` [Code/Tools/ProjectManager/Source/PythonBindings.cpp:74-79](). This function is set during initialization to `OnStdOut` or `OnStdError` [Code/Tools/ProjectManager/Source/PythonBindings.cpp:184-201](). When Python's `write` method is called on the redirected `sys.stdout` or `sys.stderr` objects, `RedirectWrite` is invoked [Code/Tools/ProjectManager/Source/PythonBindings.cpp:81-96](), which then calls the stored C++ callback with the Python output [Code/Tools/ProjectManager/Source/PythonBindings.cpp:92-92]().

Sources: [Code/Tools/ProjectManager/Source/PythonBindings.cpp:73-201](), [Code/Tools/ProjectManager/Source/PythonBindings.h:101-102]()

## Python Business Logic Modules

### Manifest Management

The `manifest.py` module manages O3DE's registration system through manifest files that track engines, projects, gems, and repositories.

| Function | Purpose |
|----------|---------|
| `get_o3de_folder()` | Returns the path to `~/.o3de` [scripts/o3de/o3de/manifest.py:40-47]() |
| `load_o3de_manifest()` | Loads the JSON data from `o3de_manifest.json` [scripts/o3de/o3de/manifest.py:168-170]() |
| `get_default_o3de_manifest_json_data()` | Generates default structure for a new manifest [scripts/o3de/o3de/manifest.py:117-162]() |

Sources: [scripts/o3de/o3de/manifest.py:40-188]()

### Registration System

The `register.py` module handles adding and removing O3DE objects from the manifest system. It includes bulk registration functions like `register_all_in_folder` which crawls a directory for `engine.json`, `project.json`, `gem.json`, etc., and registers them [scripts/o3de/o3de/register.py:63-132]().

Sources: [scripts/o3de/o3de/register.py:29-60](), [scripts/o3de/o3de/register.py:63-132](), [scripts/o3de/o3de/register.py:135-170]()

### Repository Management

The `repo.py` module manages remote repositories for downloading gems, projects, and templates. It handles the download of `repo.json` manifests and caches them in the O3DE cache folder using a SHA256 hash of the URI [scripts/o3de/o3de/repo.py:27-36](). The `repo_properties.py` module provides functionality for creating remote object archives and merging JSON data for repository properties [scripts/o3de/o3de/repo_properties.py:29-65](). It also includes functions to retrieve repository properties from a file path [scripts/o3de/o3de/repo_properties.py:158-164]().

Sources: [scripts/o3de/o3de/repo.py:27-47](), [scripts/o3de/o3de/repo.py:62-71](), [scripts/o3de/o3de/repo.py:105-151](), [scripts/o3de/o3de/repo_properties.py:29-65](), [scripts/o3de/o3de/repo_properties.py:158-164]()

## Template System and Content Creation

The Project Manager uses a template system for creating new projects and gems. Templates are defined by a `template.json` file.

### Template Processing

The `engine_template.py` module handles the instantiation of these templates. Key features include:
- **Variable Substitution**: Replaces patterns like `${Random_Uuid}` in source files [scripts/o3de/o3de/engine_template.py:190-191]().
- **Binary Detection**: Files with extensions like `.png`, `.fbx`, or `.pak` are treated as binary and copied without transformation [scripts/o3de/o3de/engine_template.py:28-62]().
- **License Management**: Automatically manages license markers like `{BEGIN_LICENSE}` and `{END_LICENSE}` in source files [scripts/o3de/o3de/engine_template.py:110-171]().
- **Reserved Words**: Prevents the use of restricted keywords (e.g., `project`, `module`, `target`) in names [scripts/o3de/o3de/engine_template.py:100-105]().

Sources: [scripts/o3de/o3de/engine_template.py:28-105](), [scripts/o3de/o3de/engine_template.py:110-197]()

## Gem Catalog UI

The `GemCatalogScreen` provides the UI for browsing and managing Gems. It uses a `GemModel` to represent the available gems and a `GemSortFilterProxyModel` for searching and filtering [Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogScreen.cpp:58-63]().

```mermaid
graph TD
    subgraph "Gem Catalog UI Space"
        GemCatalogScreen["O3DE::ProjectManager::GemCatalogScreen"]
        GemCatalogHeaderWidget["O3DE::ProjectManager::GemCatalogHeaderWidget"]
        GemFilterWidget["O3DE::ProjectManager::GemFilterWidget"]
        GemListView["O3DE::ProjectManager::GemListView"]
        GemInspector["O3DE::ProjectManager::GemInspector"]
    end

    subgraph "Data Models"
        GemModel["O3DE::ProjectManager::GemModel"]
        GemSortFilterProxyModel["O3DE::ProjectManager::GemSortFilterProxyModel"]
    end

    GemCatalogScreen -- "Initializes" --> GemModel
    GemCatalogScreen -- "Initializes" --> GemSortFilterProxyModel
    GemCatalogScreen -- "Contains" --> GemListView
    GemCatalogScreen -- "Contains" --> GemInspector
    GemCatalogScreen -- "Contains" --> GemFilterWidget
    
    GemListView -- "Uses" --> GemSortFilterProxyModel
    GemInspector -- "Uses" --> GemModel
```

Sources: [Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogScreen.cpp:46-121]()

The `GemInspector` class handles the display of metadata for a selected gem and triggers actions like `DownloadGem`, `UpdateGem`, or `UninstallGem` [Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogScreen.cpp:96-109]().

Sources: [Code/Tools/ProjectManager/Source/GemCatalog/GemCatalogScreen.cpp:46-160]()

## CLI Tools and Utilities

The Project Manager utilizes the `o3de.utils` module for process management and logging.

### CLI Process Execution
The `CLICommand` class in `utils.py` provides a robust way to run subprocesses, poll for output, and handle termination [scripts/o3de/o3de/utils.py:70-153]().

```mermaid
graph LR
    subgraph "o3de.utils Module"
        CLICommand["CLICommand"]
        run["CLICommand.run"]
        poll_process["CLICommand._poll_process"]
        cleanup_process["CLICommand._cleanup_process"]
    end
    
    subgraph "Subprocess Layer"
        Popen["subprocess.Popen"]
        Stdout["stdout pipe"]
    end
    
    CLICommand -- "Calls" --> Popen
    run -- "Calls" --> poll_process
    poll_process -- "Reads" --> Stdout
    run -- "Calls" --> cleanup_process
```

Sources: [scripts/o3de/o3de/utils.py:70-153]()

## Projects Screen

The `ProjectsScreen` class manages the primary project selection interface. It uses a `QStackedWidget` to toggle between a "First Time" view (for users with no registered projects) and a "Projects Content" view [Code/Tools/ProjectManager/Source/ProjectsScreen.cpp:71-79]().

Key UI components:
- `CreateFirstTimeContent()`: Displays the welcome screen with "Create a project", "Open a project", and "Add a remote project" buttons [Code/Tools/ProjectManager/Source/ProjectsScreen.cpp:89-133]().
- `CreateProjectsContent()`: Displays a layout representing registered projects [Code/Tools/ProjectManager/Source/ProjectsScreen.cpp:135-170]().
- `QFileSystemWatcher`: Monitors project files for external changes to trigger UI refreshes [Code/Tools/ProjectManager/Source/ProjectsScreen.cpp:68-69]().

Sources: [Code/Tools/ProjectManager/Source/ProjectsScreen.cpp:59-180]()

---

# Page: Templates and Scaffolding

# Templates and Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/CMakeLists.txt
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntityInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/ReadOnly/ReadOnlyEntitySystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabSaveLoadHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabSaveLoadHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyFilePathCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyFilePathCtrl.h
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityFixture.h
- Code/Framework/AzToolsFramework/Tests/Entity/ReadOnly/ReadOnlyEntityTests.cpp
- Gems/Gestures/Code/gestures_test_files.cmake
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientBakerComponent.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientBakerRequestBus.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientImageCreatorRequestBus.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/EditorGradientImageCreatorUtils.h
- Gems/GradientSignal/Code/Include/GradientSignal/Editor/PaintableImageAssetHelper.h
- Gems/GradientSignal/Code/Source/Editor/EditorGradientBakerComponent.cpp
- Gems/GradientSignal/Code/Source/Editor/PaintableImageAssetHelper.cpp
- Gems/GradientSignal/Code/Source/GradientSignalEditorModule.cpp
- Gems/GradientSignal/Code/Source/GradientSignalEditorModule.h
- Gems/GradientSignal/Code/gradientsignal_editor_files.cmake
- Templates/AssetGem/Template/CMakeLists.txt
- Templates/CMakeLists.txt
- Templates/CppToolGem/Template/CMakeLists.txt
- Templates/CppToolGem/Template/Code/CMakeLists.txt
- Templates/DefaultGem/Template/CMakeLists.txt
- Templates/DefaultGem/Template/Code/CMakeLists.txt
- Templates/DefaultProject/Template/CMakeLists.txt
- Templates/DefaultProject/Template/Gem/CMakeLists.txt
- Templates/DefaultProject/template.json
- Templates/EngineFinder/Template/cmake/EngineFinder.cmake
- Templates/EngineFinder/template.json
- Templates/GraphicsGem/Template/Code/CMakeLists.txt
- Templates/MinimalProject/Template/CMakeLists.txt
- Templates/MinimalProject/Template/Gem/CMakeLists.txt
- Templates/MinimalProject/template.json
- Templates/PrebuiltGem/Template/CMakeLists.txt
- Templates/PrebuiltGem/Template/Code/CMakeLists.txt
- Templates/PythonToolGem/Template/CMakeLists.txt
- Templates/PythonToolGem/Template/Code/CMakeLists.txt
- Templates/ScriptCanvasNode/Template/${Name}_files.cmake
- Templates/ScriptCanvasNode/Template/CMakeLists.txt
- Templates/ScriptCanvasNode/Template/Include/${Name}.h
- Templates/ScriptCanvasNode/Template/README.md
- Templates/ScriptCanvasNode/Template/Source/${Name}.ScriptCanvasNodeable.xml
- Templates/ScriptCanvasNode/Template/Source/${Name}.cpp
- Templates/ScriptCanvasNode/preview.png
- Templates/ScriptCanvasNode/template.json
- Templates/ScriptOnlyProject/Template/.command_settings
- Templates/ScriptOnlyProject/template.json
- Templates/UnifiedMultiplayerGem/Template/CMakeLists.txt
- Templates/UnifiedMultiplayerGem/Template/Code/CMakeLists.txt
- Tools/ClassCreationWizard/ClassWizard.py
- Tools/ClassCreationWizard/command_plugin.py
- Tools/ClassCreationWizard/wizard_logging.py
- cmake/3rdParty/BuiltInPackages.cmake
- cmake/CompilerSettings.cmake
- cmake/Gems.cmake
- cmake/PAL.cmake
- cmake/Platform/Android/PALDetection_android.cmake
- cmake/Platform/Linux/PALDetection_linux.cmake
- cmake/SettingsRegistry.cmake
- cmake/Subdirectories.cmake
- cmake/Version.cmake
- cmake/install/engine.json.in
- engine.json

</details>



This page details the Open 3D Engine (O3DE) template system, which provides a structured way to create new projects, gems, and components. It covers the `template.json` schema, variable substitution mechanisms, the file transformation pipeline, and the built-in templates available in O3DE.

## Purpose and Scope

The O3DE template system streamlines the creation of new O3DE assets by providing predefined structures and automated content generation. This reduces boilerplate code and ensures consistency across projects and gems. This system is primarily driven by Python scripts that handle file manipulation, variable replacement, and repository management.

Sources:
- [Templates/DefaultProject/template.json:1-12]()
- [engine.json:113-131]()

## Template System Overview

The O3DE template system is primarily implemented in Python, specifically within the `o3de.engine_template` module. It handles the copying of template files, performing variable substitutions, and applying file transformations. The system is designed to be extensible, allowing developers to define their own templates via a standardized JSON manifest.

The core workflow involves:
1.  **Template Discovery**: Identifying available templates via the O3DE manifest and registered repositories.
2.  **Variable Definition**: Defining variables specific to the new asset (e.g., project name, gem name).
3.  **File Copying and Transformation**: Copying template files to the destination and applying transformations based on defined variables.

### Key Components

*   **`template.json`**: A manifest file that defines the template's metadata, variables, and file processing rules (`copyFiles`) [Templates/DefaultProject/template.json:21-25]().
*   **`o3de.engine_template` module**: Contains the Python logic for template instantiation, including file copying, variable substitution, and license handling.
*   **`o3de.manifest` module**: Manages the discovery and loading of `template.json` files from local and user directories.
*   **`o3de.register` module**: Handles the registration of templates within the O3DE environment so they appear in tools like the Project Manager.
*   **`o3de.repo` module**: Manages remote repositories that can host and distribute templates.

Sources:
- [Templates/DefaultProject/template.json:21-34]()
- [engine.json:113-131]()

## `template.json` Schema

The `template.json` file is the heart of any O3DE template. It's a JSON file that describes the template's properties and how it should be processed. For instance, `Templates/DefaultProject/template.json` and `Templates/MinimalProject/template.json` define metadata like `template_name`, `display_name`, `summary`, and an array of `copyFiles` entries indicating whether each file is templated.

### Key Schema Fields

| Field | Description |
| :--- | :--- |
| `template_name` | A unique identifier for the template (e.g., `DefaultProject`, `MinimalProject`) [Templates/DefaultProject/template.json:2](). |
| `display_name` | A user-friendly name for the template [Templates/DefaultProject/template.json:10](). |
| `summary` | Description of the template's use case [Templates/DefaultProject/template.json:11](). |
| `inherits` | Base template or finder from which properties are inherited [Templates/DefaultProject/template.json:12](). |
| `copyFiles` | An array of objects, each specifying a file path and an `isTemplated` boolean flag [Templates/DefaultProject/template.json:21-25](). |

Sources:
- [Templates/DefaultProject/template.json:1-35]()
- [Templates/MinimalProject/template.json:1-35]()

## Template Discovery and Registration

Templates are discovered and registered by the O3DE Project Manager and the registration scripts. The `o3de.manifest` module provides functions to locate template directories, and the `o3de.register` module handles the process of adding them to the O3DE manifest.

```mermaid
graph TD
    Start["Start Project Manager"] --> LoadManifest["manifest.ReadManifest()"]
    LoadManifest --> GetFolders["manifest.get_o3de_templates_folder()"]
    GetFolders --> ScanFolder["register.register_all_templates_in_folder()"]
    ScanFolder --> CheckJson{"Scan For template.json"}
    CheckJson -- "Found" --> Register["register.register()"]
    Register --> Ready["Template Available for Use"]
    CheckJson -- "Not Found" --> Continue["Continue Scanning"]
    Continue --> CheckJson

    subgraph "Code Entity Space"
    GetFolders["manifest.get_o3de_templates_folder"]
    ScanFolder["register.register_all_templates_in_folder"]
    Register["register.register"]
    end
```
**Figure 1: Template Discovery and Registration Flow**

Sources:
- [engine.json:113-131]()
- [Templates/CMakeLists.txt:9-36]()

## Variable Substitution

The template system supports variable substitution, allowing dynamic content generation based on user input or predefined values. Variables are defined in `template.json` and can be of various types, including strings and UUIDs.

During instantiation, placeholders in template files (e.g., `${Name}`, `${NameLower}`) are replaced with actual values [Templates/DefaultProject/template.json:43-61](). The transformation engine iterates through a list of key-value pairs to apply substitutions across file contents and file paths.

### Reserved Words
The system maintains a set of reserved words that cannot be used as project or gem names to avoid conflicts with build targets, CMake functions, or Python keywords.

Sources:
- [Templates/DefaultProject/template.json:43-61]()
- [Templates/MinimalProject/template.json:211-217]()

## File Transformation Pipeline

The file transformation pipeline involves copying files from the template source to the destination and applying various modifications based on the `isTemplated` flag found in `template.json`.

```mermaid
graph TD
    Invoke["engine_template.create_project()"] --> Iterate{"Iterate copyFiles entries"}
    Iterate --> TransformPath["engine_template._transform_path()"]
    TransformPath --> CheckBinary{"Is File Binary / isTemplated=false?"}
    CheckBinary -- "Yes" --> CopyDirect["shutil.copy2()"]
    CheckBinary -- "No" --> TransformContent["engine_template._transform()"]
    TransformContent --> ReplaceLicense["engine_template._replace_license_text()"]
    ReplaceLicense --> WriteFile["Write Transformed Content"]
    WriteFile --> Iterate
    Iterate -- "Done" --> End["End Scaffolding Pipeline"]

    subgraph "Code Entity Space"
    Invoke["engine_template.create_project"]
    TransformPath["engine_template._transform_path"]
    TransformContent["engine_template._transform"]
    ReplaceLicense["engine_template._replace_license_text"]
    end
```
### Key Transformation Logic

*   **File Name Transformation**: Renaming files and directories based on variable substitutions using `_transform_path`.
*   **Content Transformation**: Modifying the content of text files using variable substitutions via `_transform`.
*   **Binary File Handling**: Files marked with `"isTemplated": false` or binary extensions are copied directly without text manipulation [Templates/DefaultProject/template.json:21-25]().
*   **License Management**: Inserting or removing license headers using specialized license markers.

Sources:
- [Templates/DefaultProject/template.json:21-45]()
- [Templates/MinimalProject/template.json:21-45]()

## Built-in Templates

O3DE ships with several built-in templates for common asset types, as registered in `engine.json` and installed via `Templates/CMakeLists.txt`. These templates provide the foundation for most O3DE development workflows.

| Template Path | Purpose |
| :--- | :--- |
| `Templates/DefaultProject` | Standard O3DE project structure with common gems enabled [engine.json:120]() |
| `Templates/MinimalProject` | Lightweight project for testing or simple apps [engine.json:124]() |
| `Templates/DefaultGem` | Standard C++ Gem structure including module and system component [engine.json:119]() |
| `Templates/DefaultComponent` | Boilerplate for new C++ components within an existing gem [engine.json:118]() |
| `Templates/PythonToolGem` | Gem structure optimized for Python-based editor tools [engine.json:126]() |
| `Templates/UnifiedMultiplayerGem` | Specialized gem for multiplayer projects [engine.json:130]() |

Sources:
- [engine.json:113-131]()
- [Templates/CMakeLists.txt:9-36]()

## Project Manager Integration

The Project Manager UI interacts with the Python template system through C++/Python bindings. These bindings expose creation workflows (such as project and gem generation) directly to the UI layer, triggering template instantiation routines.

Sources:
- [engine.json:113-131]()
- [Templates/CMakeLists.txt:9-36]()

---

# Page: AzCore Framework

# AzCore Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/AzCore/Math/ColorGradient.cpp
- Code/Framework/AzCore/AzCore/Math/ColorGradient.h
- Code/Framework/AzCore/AzCore/Math/CrcSerializer.cpp
- Code/Framework/AzCore/AzCore/Math/CrcSerializer.h
- Code/Framework/AzCore/AzCore/Math/MathReflection.cpp
- Code/Framework/AzCore/AzCore/RTTI/TypeInfo.h
- Code/Framework/AzCore/AzCore/RTTI/TypeInfoSimple.h
- Code/Framework/AzCore/AzCore/azcore_files.cmake
- Code/Framework/AzCore/AzCore/std/azstd_files.cmake
- Code/Framework/AzCore/AzCore/std/bit.h
- Code/Framework/AzCore/AzCore/std/containers/span.h
- Code/Framework/AzCore/AzCore/std/containers/span_fwd.h
- Code/Framework/AzCore/AzCore/std/ranges/filter_view.h
- Code/Framework/AzCore/AzCore/std/ranges/reverse_view.h
- Code/Framework/AzCore/AzCore/std/utility/expected.h
- Code/Framework/AzCore/Tests/AZStd/BitTests.cpp
- Code/Framework/AzCore/Tests/AZStd/RangesViewTests.cpp
- Code/Framework/AzCore/Tests/Math/ColorGradientTests.cpp
- Code/Framework/AzCore/Tests/Math/MathTest.h
- Code/Framework/AzCore/Tests/RTTI/IsTypeofBenchmarks.cpp
- Code/Framework/AzCore/Tests/Serialization/Json/CrcSerializerTests.cpp
- Code/Framework/AzCore/Tests/azcoretests_files.cmake
- Code/Framework/AzFramework/AzFramework/AzFrameworkModule.cpp
- Code/Framework/AzFramework/AzFramework/Quality/QualityCVarGroup.cpp
- Code/Framework/AzFramework/AzFramework/Quality/QualityCVarGroup.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorGradientCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorGradientCtrl.hxx

</details>



The **AzCore Framework** is the foundational C++ library for the Open 3D Engine (O3DE). It provides essential low-level systems including memory management, a specialized entity-component model, a high-performance messaging system (EBus), and a robust reflection and serialization engine. AzCore is designed to be platform-agnostic and provides the core `AZStd` library (`Code/Framework/AzCore/AzCore/std/azstd_files.cmake`), which implements a subset of the C++ Standard Template Library (STL) optimized for game development.

As a parent page, this document provides a high-level overview of AzCore's major subsystems. For deep technical details, see the child pages:
- **[Entity and Component System](#7.1)** — AzCore entity-component model, ComponentApplication lifecycle, TransformComponent, entity contexts, EBus events, BehaviorContext reflection, Spawnable entities manager.
- **[Memory, Debugging, and Profiling](#7.2)** — AzCore allocators (SystemAllocator, PoolAllocator), debug trace infrastructure, CPU/GPU profiling via ImGui, the DOM value system, and asset manager loading.

Sources: [`Code/Framework/AzCore/AzCore/azcore_files.cmake:1-228](), [`Code/Framework/AzCore/AzCore/std/azstd_files.cmake:1-231]()

---

## Core Application Lifecycle

The lifecycle of an O3DE application is managed by `AZ::ComponentApplication` (`Code/Framework/AzCore/AzCore/Component/ComponentApplication.h`). It orchestrates the initialization of core systems, modules, and the main game loop. The application uses a `Descriptor` to configure memory limits and module loading. At runtime, the `Launcher` initializes the application and manages the tick loop (`Code/LauncherUnified/Launcher.cpp`).

### Application Startup Sequence
The startup sequence involves initializing the `AZ::Environment`, setting up memory allocators, and registering core components.

| Stage | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Pre-Init** | Sets up the `AZ::Environment` and basic tracing. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:177-183]() |
| **Memory Init** | Initializes the `SystemAllocator` and `AllocatorManager`. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:21-23]() |
| **Reflection** | Initializes the `ReflectionEnvironment` for RTTI and serialization. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:180-183]() |
| **Module Loading** | Loads engine modules and Gems via `ModuleManager`. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:52-53]() |

Sources: [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:1-190](), [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:16-16]()

---

## EBus Messaging System

The **EBus** (Event Bus) is O3DE's primary communication pattern. It is a high-performance, type-safe notification and request system that replaces traditional singleton patterns and direct class dependencies (`Code/Framework/AzCore/AzCore/EBus/EBus.h`).

### EBus Architecture
EBuses are defined using `AZ::EBus<Interface>` (`Code/Framework/AzCore/AzCore/EBus/EBus.h`). They can be configured with different storage policies (e.g., `SingleHandler` vs `MultipleHandlers`) and addressing schemes (e.g., `AddressPolicy::ById`) defined in `AZ::EBus/Policies.h` (`Code/Framework/AzCore/AzCore/EBus/Policies.h`).

Diagram: EBus Component Interaction
```mermaid
graph TD
    subgraph "EBus_Core_Logic"
        Bus["AZ::EBus<Interface>"]
        Handler["AZ::EBus<Interface>::Handler"]
        Address["AZ::EBusId"]
    end

    Caller["AZ::Interface<T>::Get()"] -- "Broadcast/Event" --> Bus
    Bus -- "Dispatch" --> Handler
    Handler -- "BusConnect()" --> Bus
    
    style Bus stroke-width:2px
```

For details on EBus implementation and usage within the entity system, see **[Entity and Component System](#7.1)**.

Sources: [`Code/Framework/AzCore/AzCore/EBus/EBus.h:135-140](), [`Code/Framework/AzCore/AzCore/EBus/Policies.h:147-147]()

---

## Memory Management

AzCore implements a specialized memory allocation system to minimize fragmentation. The `AZ::SystemAllocator` serves as the primary entry point for engine allocations (`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h`).

### Key Allocators
* **SystemAllocator**: The default allocator for engine-wide systems (`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h`). It can be configured to use `MimallocSchema` or `AZ_OS_MALLOC` (`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp`).
* **PoolAllocator**: Optimized for frequent, fixed-size allocations (`Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h`).
* **HphaAllocator**: A High Performance Heap Allocator, often implemented by `MimallocAllocator` (`Code/Framework/AzCore/Tests/Memory/AllocatorBenchmarks.cpp`).

For details on debugging leaks and profiling memory, see **[Memory, Debugging, and Profiling](#7.2)**.

Sources: [`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h:16-16](), [`Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h:15-15](), [`Code/Framework/AzCore/Tests/Memory/AllocatorBenchmarks.cpp:48-48](), [`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:29-33]()

---

## Reflection and Serialization

AzCore provides a reflection system that allows C++ code to be inspected and manipulated at runtime. This is primarily used for serialization (saving/loading), UI generation, and scripting (`Code/Framework/AzCore/AzCore/RTTI/TypeInfo.h`).

### Contexts
Reflection is managed via specific contexts:
1. **SerializeContext**: Handles data persistence to XML, JSON, or Binary formats (`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp`).
2. **EditContext**: Provides metadata for property appearance in the Editor (`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp`).
3. **BehaviorContext**: Bridges C++ classes and EBuses to scripting via `BehaviorClass` and `BehaviorMethod` (`Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h`).

### Data Object Model (DOM)
The `AZ::Dom::Value` (`Code/Framework/AzCore/AzCore/DOM/DomValue.h`) class provides a hierarchical, copy-on-write data structure. It supports types like `Object`, `Array`, and `Node` (`Code/Framework/AzCore/AzCore/DOM/DomValue.h`).

Diagram: DOM Code Entity Mapping
```mermaid
graph TD
    subgraph "AZ::Dom_Namespace"
        Value["AZ::Dom::Value"]
        Visitor["AZ::Dom::Visitor"]
        Backend["AZ::Dom::Backend"]
    end

    subgraph "Storage_Types"
        Obj["AZ::Dom::Object"]
        Arr["AZ::Dom::Array"]
        Node["AZ::Dom::Node"]
    end

    Value -- "holds" --> Obj
    Value -- "holds" --> Arr
    Value -- "Accepts" --> Visitor
    Backend -- "produces" --> Value
```

Sources: [`Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h:43-152](), [`Code/Framework/AzCore/AzCore/DOM/DomValue.h:32-160](), [`Code/Framework/AzCore/AzCore/DOM/DomUtils.h:43-53]()

---

## Settings Registry

The **Settings Registry** (`AZ::SettingsRegistryInterface`) is a centralized service for managing configuration data. It merges settings from `.setreg` files, `engine.json`, and `project.json` (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`).

### Configuration Hierarchy
The registry resolves settings using a path-based key system. The `ALLOW_SETTINGS_REGISTRY_DEVELOPMENT_OVERRIDES` CMake variable (`Code/Framework/AzCore/CMakeLists.txt`) controls which development settings are allowed to override defaults.

| Key Type | Example Path | Priority |
| :--- | :--- | :--- |
| **Command Line** | `/O3DE/Runtime/CommandLine` | Highest (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`) |
| **Project Root** | `/O3DE/Runtime/Internal/project_root_scan_up_path` | Medium (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`) |
| **Bootstrap** | `/Amazon/AzCore/Bootstrap/project_path` | Lowest (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`) |

Diagram: Settings Registry Merge Process
```mermaid
graph TD
    A["User Registry Files"] --> B["Project Registry Files"]
    B --> C["Gem Registry Files"]
    C --> D["Engine Registry Files"]
    D --> E["Command Line Arguments"]
    E --> F["Final Settings Registry"]

    subgraph "Merge Order (Lowest to Highest Priority)"
        A -- "Overrides" --> B
        B -- "Overrides" --> C
        C -- "Overrides" --> D
        D -- "Overrides" --> E
    end
```

Sources: [`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:46-130](), [`Code/LauncherUnified/Launcher.cpp:131-134](), [`Code/Framework/AzCore/CMakeLists.txt:29-41]()

---

## Sub-Pages

For more detailed technical documentation on specific AzCore subsystems, refer to the following child pages:

* **[Entity and Component System](#7.1)**: Detailed look at `AZ::Entity`, `AZ::Component`, and the `ComponentApplication` lifecycle.
* **[Memory, Debugging, and Profiling](#7.2)**: In-depth coverage of allocators, `AZ_Trace`, and performance monitoring tools.

Sources: [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:16-16]()

---

# Page: Entity and Component System

# Entity and Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Assets/Engine/Engine_Dependencies.xml
- Assets/Engine/SeedAssetList.seed
- Code/Framework/AzCore/AzCore/Asset/AssetCommon.h
- Code/Framework/AzCore/AzCore/AzCoreModule.cpp
- Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp
- Code/Framework/AzCore/AzCore/Component/ComponentApplication.h
- Code/Framework/AzCore/AzCore/Component/ComponentApplicationBus.h
- Code/Framework/AzCore/AzCore/Component/ComponentApplicationLifecycle.cpp
- Code/Framework/AzCore/AzCore/Component/ComponentApplicationLifecycle.h
- Code/Framework/AzCore/AzCore/Component/Entity.cpp
- Code/Framework/AzCore/AzCore/Component/Entity.h
- Code/Framework/AzCore/AzCore/Component/EntityActiveSystemBus.h
- Code/Framework/AzCore/AzCore/Component/EntityActiveSystemComponent.cpp
- Code/Framework/AzCore/AzCore/Component/EntityActiveSystemComponent.h
- Code/Framework/AzCore/AzCore/Component/TransformBus.h
- Code/Framework/AzCore/AzCore/IO/FileReader.cpp
- Code/Framework/AzCore/AzCore/IO/FileReader.h
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistry.cpp
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistry.h
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryImpl.cpp
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryImpl.h
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp
- Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.h
- Code/Framework/AzCore/AzCore/UnitTest/Mocks/MockSettingsRegistry.h
- Code/Framework/AzCore/Platform/Android/profile_telemetry_platform_android.cmake
- Code/Framework/AzCore/Platform/Common/WinAPI/AzCore/Socket/AzSocket_WinAPI.h
- Code/Framework/AzCore/Platform/Mac/profile_telemetry_platform_mac.cmake
- Code/Framework/AzCore/Platform/Windows/profile_telemetry_platform_windows.cmake
- Code/Framework/AzCore/Platform/iOS/profile_telemetry_platform_ios.cmake
- Code/Framework/AzCore/Tests/EntityTests.cpp
- Code/Framework/AzCore/Tests/IO/FileReaderTests.cpp
- Code/Framework/AzCore/Tests/Serialization/Json/TransformSerializerTests.cpp
- Code/Framework/AzCore/Tests/Settings/SettingsRegistryTests.cpp
- Code/Framework/AzFramework/AzFramework/Application/Application.cpp
- Code/Framework/AzFramework/AzFramework/Application/Application.h
- Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp
- Code/Framework/AzFramework/AzFramework/Components/TransformComponent.h
- Code/Framework/AzFramework/AzFramework/Entity/GameEntityContextBus.h
- Code/Framework/AzFramework/AzFramework/Entity/GameEntityContextComponent.cpp
- Code/Framework/AzFramework/AzFramework/Entity/GameEntityContextComponent.h
- Code/Framework/AzFramework/AzFramework/Entity/PrefabEntityOwnershipService.h
- Code/Framework/AzFramework/AzFramework/FileTag/FileTagComponent.cpp
- Code/Framework/AzFramework/AzFramework/FileTag/FileTagComponent.h
- Code/Framework/AzFramework/AzFramework/Input/System/InputSystemComponent.cpp
- Code/Framework/AzFramework/AzFramework/Network/IRemoteTools.h
- Code/Framework/AzFramework/AzFramework/Network/IRemoteTools.inl
- Code/Framework/AzFramework/AzFramework/Script/ScriptDebugMsgReflection.cpp
- Code/Framework/AzFramework/AzFramework/Script/ScriptRemoteDebuggingConstants.h
- Code/Framework/AzFramework/AzFramework/Spawnable/InMemorySpawnableAssetContainer.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/InMemorySpawnableAssetContainer.h
- Code/Framework/AzFramework/AzFramework/Spawnable/RootSpawnableInterface.h
- Code/Framework/AzFramework/AzFramework/Spawnable/Spawnable.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/Spawnable.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableAssetBus.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableAssetHandler.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableAssetHandler.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableAssetUtils.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableAssetUtils.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesContainer.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesContainer.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesInterface.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesInterface.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.h
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableSystemComponent.cpp
- Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableSystemComponent.h
- Code/Framework/AzFramework/AzFramework/azframework_files.cmake
- Code/Framework/AzFramework/Tests/Mocks/MockSpawnableEntitiesInterface.h
- Code/Framework/AzFramework/Tests/Spawnable/SpawnableEntitiesManagerTests.cpp
- Code/Framework/AzFramework/Tests/Spawnable/SpawnableScriptMediatorTests.cpp
- Code/Framework/AzFramework/Tests/Spawnable/SpawnableTests.cpp
- Code/Framework/AzGameFramework/AzGameFramework/Application/GameApplication.cpp
- Code/Framework/AzGameFramework/AzGameFramework/Application/GameApplication.h
- Code/Framework/AzNetworking/Platform/Common/WinAPI/AzNetworking/Utilities/NetworkCommon_WinAPI.cpp
- Code/Framework/AzNetworking/Platform/Common/WinAPI/AzNetworking/Utilities/NetworkIncludes_WinAPI.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabInMemorySpawnableConverter.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/PrefabToInMemorySpawnableNotificationBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/TransformComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/TransformComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/TransformComponentBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyEntityIdCtrl.hxx
- Code/Framework/AzToolsFramework/Tests/TransformComponent.cpp
- Code/LauncherUnified/Launcher.cpp
- Code/LauncherUnified/Launcher.h
- Code/LauncherUnified/Platform/Android/Launcher_Traits_Android.h
- Code/LauncherUnified/Platform/Linux/Launcher_Traits_Linux.h
- Code/LauncherUnified/Platform/Mac/Launcher_Traits_Mac.h
- Code/LauncherUnified/Platform/Windows/Launcher_Traits_Windows.h
- Code/LauncherUnified/Platform/iOS/Launcher_Traits_iOS.h
- Code/Tools/AssetProcessor/native/InternalBuilders/SettingsRegistryBuilder.cpp
- Code/Tools/LuaIDE/Source/LUA/LUADebuggerComponent.cpp
- Code/Tools/LuaIDE/Source/LUA/LUADebuggerComponent.h
- Code/Tools/LuaIDE/Source/LUA/LUAEditorContextMessages.h
- Code/Tools/LuaIDE/Source/StandaloneToolsApplication.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Animation/EditorAttachmentComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Animation/EditorAttachmentComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/CapsuleLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/CapsuleLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/LightDelegateBase.inl
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/PolygonLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/QuadLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SimplePointLightDelegate.cpp
- Gems/EMotionFX/Code/Source/Integration/Editor/Components/EditorAnimGraphComponent.cpp
- Gems/MultiplayerCompression/Code/CMakeLists.txt
- Gems/RemoteTools/Code/CMakeLists.txt
- Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.cpp
- Gems/RemoteTools/Code/Source/RemoteToolsSystemComponent.h
- Gems/RemoteTools/Code/Source/Utilities/RemoteToolsJoinThread.cpp
- Gems/RemoteTools/Code/Source/Utilities/RemoteToolsJoinThread.h
- Gems/RemoteTools/Code/Tests/RemoteToolsTest.cpp
- Gems/RemoteTools/Code/remotetools_files.cmake
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/CreateSpawnTicketNodeable.ScriptCanvasNodeable.xml
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/CreateSpawnTicketNodeable.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/CreateSpawnTicketNodeable.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/DespawnNodeable.ScriptCanvasNodeable.xml
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/DespawnNodeable.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/DespawnNodeable.h
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/SpawnNodeable.ScriptCanvasNodeable.xml
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/SpawnNodeable.cpp
- Gems/ScriptCanvas/Code/Include/ScriptCanvas/Libraries/Spawning/SpawnNodeable.h
- Registry/application_lifecycle_events.setreg
- cmake/3rdParty/FindWwise.cmake
- cmake/Projects.cmake
- scripts/o3de.bat

</details>



The **Entity and Component System (ECS)** in O3DE is the foundational architectural pattern for managing game objects and their behaviors. Built on the **AzCore** framework, it provides a high-performance, modular environment where functionality is encapsulated in `AZ::Component` instances attached to `AZ::Entity` containers. This system is supported by the **EBus** (Event Bus) for decoupled communication, the **SettingsRegistry** for configuration, and the **BehaviorContext** for exposing C++ logic to scripting environments like Lua and ScriptCanvas.

## ComponentApplication Lifecycle

The `AZ::ComponentApplication` is the entry point for any O3DE-based application. It manages the initialization of memory allocators, the reflection system, and the lifecycle of system entities.

### Initialization Sequence
1.  **Memory Setup**: Before any objects are created, the application initializes the `SystemAllocator` and `OSAllocator` [Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:90-93]().
2.  **Settings Registry**: Merges configuration from `engine.json`, `project.json`, and command-line overrides via `MergeEngineAndProjectSettings` [Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:85-129]().
3.  **Module Loading**: Loads static and dynamic modules (Gems) which contain the component definitions [Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:139-155]().
4.  **Reflection**: Initializes `ReflectionManager` and `ReflectionEnvironment` to enable RTTI and serialization [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:178-190]().
5.  **System Entity**: Creates the "System Entity" which hosts core components like the `AssetManager` and `InputSystem`.

### The Main Loop
The application drives the engine via the `Tick()` function, which broadcasts updates through the `AZ::TickBus`.

Title: "ComponentApplication Main Loop Data Flow"
```mermaid
graph TD
    subgraph "LauncherUnified/Launcher.cpp"
        A["RunMainLoop"] --> B["gameApplication.TickSystem()"]
        B --> C["gameApplication.Tick()"]
    end

    subgraph "AzCore/Component/ComponentApplication.cpp"
        C --> D["ComponentApplication::Tick()"]
        D --> E["AZ::TickBus::Broadcast(OnTick)"]
    end

    subgraph "Subsystems"
        E --> F["TransformComponent::OnTick"]
        E --> G["ScriptCanvas::Execution"]
    end
```
Sources: [Code/LauncherUnified/Launcher.cpp:83-125](), [Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:94-97](), [Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:178-190]()

---

## Entity and Component Model

An `AZ::Entity` is a unique container identified by an `AZ::EntityId`. It contains a collection of `AZ::Component` objects that define its data and behavior.

### Key Classes
| Class | Responsibility |
| :--- | :--- |
| `AZ::Entity` | Container for components; manages activation/deactivation state [Code/Framework/AzCore/AzCore/Component/Entity.h:35-50](). |
| `AZ::Component` | Base class for all logic. Implements `Init()`, `Activate()`, and `Deactivate()`. |
| `AZ::EntityId` | A 64-bit unique identifier for an entity. |
| `AzFramework::EntityContext` | Manages a group of entities (e.g., a Level context or a UI context) [Code/Framework/AzFramework/AzFramework/Application/Application.cpp:44-45](). |

### Component Lifecycle
Components transition through states:
1.  **Init**: `Init()` is called to set up internal data structures and connect to initial buses [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:165-172]().
2.  **Activate**: `Activate()` is called when the entity is added to the world. This is where components connect to EBuses and start processing logic [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:174-177]().
3.  **Deactivate**: `Deactivate()` disconnects from buses and stops logic [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:179-179]().

Sources: [Code/Framework/AzCore/AzCore/Component/Entity.h:35-50](), [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:165-180]()

---

## TransformComponent

The `TransformComponent` provides spatial data (position, rotation, scale) and manages parent-child hierarchies.

### Hierarchy and Coordinate Spaces
-   **Local Transform**: Position relative to the parent (`m_localTM`).
-   **World Transform**: Absolute position in world space (`m_worldTM`).
-   **Parenting**: When a parent moves, it triggers notifications via the `AZ::TransformNotificationBus` [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:184-190]().
-   **Static Entities**: Components can be marked as static via `m_isStatic`, which is handled during serialization and version conversion [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:89-94]().

Title: "Transform Update Propagation"
```mermaid
sequenceDiagram
    participant P as "AzFramework::TransformComponent(Parent)"
    participant C as "AzFramework::TransformComponent(Child)"
    participant B as "AZ::TransformNotificationBus"

    P->>P: "SetLocalTM()"
    P->>P: "UpdateWorldTM()"
    P->>B: "Event(OnTransformChanged)"
    B-->>C: "OnParentTransformChanged()"
    C->>C: "UpdateWorldTM()"
    C->>B: "Event(OnTransformChanged)"
```
Sources: [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:112-126](), [Code/Framework/AzToolsFramework/AzToolsFramework/ToolsComponents/TransformComponent.cpp:55-61](), [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.h:123-150]()

---

## Entity Contexts and Prefabs

Entities are managed within `AZ::EntityContext` instances, which provide isolation between different engine states (e.g., Editor vs. Runtime).

### Context Types
-   **GameEntityContextComponent**: Manages entities during runtime execution [Code/Framework/AzFramework/AzFramework/Entity/GameEntityContextComponent.h:35-40]().
-   **EditorEntityContextComponent**: Manages entities within the O3DE Editor, handling tools-specific logic like selection and prefab overrides [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:46-46]().

### Prefab Integration
The `PrefabSystemComponent` facilitates the conversion of complex prefab hierarchies into runtime-ready entities. It handles override propagation and template-instance relationships [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:55-56]().

Sources: [Code/Framework/AzFramework/AzFramework/Entity/EntityContext.h:30-45](), [Code/Framework/AzToolsFramework/AzToolsFramework/Application/ToolsApplication.cpp:46-60]()

---

## EBus (Event Bus)

EBuses are the primary communication mechanism in O3DE. They provide a type-safe, decoupled way for components to interact without direct pointers.

### Components of an EBus
-   **Bus Interface**: A C++ class defining the virtual functions (events), such as `AZ::TransformBus`.
-   **Handler**: A class that implements the interface and calls `BusConnect()` [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:167-167]().
-   **Sender**: A call site using `EBus::Broadcast()` (to all handlers) or `EBus::Event(id, ...)` (to a specific handler) [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:184-184]().

Sources: [Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h:11-12](), [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:23-58]()

---

## BehaviorContext and Scripting

The `AZ::BehaviorContext` is a reflection context specifically designed to expose C++ classes, methods, and EBuses to scripting languages like Lua and ScriptCanvas.

### Reflection Process
To expose a component to scripting, it must be reflected in the `Reflect` function:
1.  **Class Reflection**: Mapping the C++ class name and methods using `behaviorContext->Class<T>()` [Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h:43-44]().
2.  **EBus Reflection**: Mapping EBus events using `AZ_EBUS_BEHAVIOR_BINDER` so scripts can trigger or handle them [Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h:12-13]().

Title: "C++ to Script Mapping (BehaviorContext)"
```mermaid
graph LR
    subgraph "C++ Space"
        CC["AZ::TransformComponent"]
        CM["SetLocalTranslation()"]
        CB["AZ::TransformBus"]
    end

    subgraph "AZ::BehaviorContext"
        BC["BehaviorContext::Class"]
        BCM["BehaviorContext::Method"]
        BCE["BehaviorContext::EBus"]
        BC --> CC
        BCM --> CM
        BCE --> CB
    end

    subgraph "Scripting Space"
        SC["ScriptCanvas Node"]
        LU["Lua Script"]
        SC -.->|"Invokes"| BCM
        LU -.->|"Handles"| BCE
    end
```
Sources: [Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h:38-45](), [Code/Framework/AzFramework/AzFramework/Components/TransformComponent.cpp:23-58](), [Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.cpp:10-50]()

---

## Spawnable Entities Manager

The `AzFramework::SpawnableEntitiesManager` is responsible for managing the lifecycle of "spawnable" entities, which are pre-configured entity templates that can be instantiated at runtime. This system is crucial for efficient content streaming and dynamic world generation.

### Key Concepts
-   **Spawnable**: An `AzFramework::Spawnable` asset represents a collection of entities and their components, serialized into a reusable template [Code/Framework/AzFramework/AzFramework/Spawnable/Spawnable.h:30-35]().
-   **EntitySpawnTicket**: A ticket (`AzFramework::EntitySpawnTicket`) is used to track a group of spawned entities. It allows for managing their collective lifecycle, including despawning and reloading [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesInterface.h:169-174]().
-   **Prioritization**: Spawn requests can be assigned a `SpawnablePriority` (e.g., `SpawnablePriority_Highest`, `SpawnablePriority_Default`, `SpawnablePriority_Lowest`) to control the order of processing [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesInterface.h:33-38]().
-   **Entity ID Remapping**: When spawning entities from a template, their `AZ::EntityId`s are remapped to ensure uniqueness within the current game context. The `m_entityIdReferenceMap` within a `Ticket` tracks these remappings [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.h:106-113]().

### Core Functionality
The manager provides methods for:
-   `SpawnAllEntities()`: Spawns all entities defined within a `Spawnable` asset [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:55-66]().
-   `SpawnEntities()`: Spawns a subset of entities from a `Spawnable` based on their indices [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:68-81]().
-   `DespawnAllEntities()`: Removes all entities associated with a given `EntitySpawnTicket` [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:83-89]().
-   `DespawnEntity()`: Removes a specific entity associated with a ticket [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:94-103]().
-   `ReloadSpawnable()`: Reloads a `Spawnable` asset, updating the entities associated with a ticket [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:125-137]().
-   `ProcessQueue()`: This function, intended to be run from the main thread, processes pending spawn/despawn requests from internal queues (`m_highPriorityQueue`, `m_regularPriorityQueue`) [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.h:90-90]().

Title: "Spawnable Entities Manager Data Flow"
```mermaid
graph TD
    A["AzFramework::SpawnableEntitiesManager"] --> B{"QueueRequest(ticket, priority, command)"};
    B -- High Priority --> C["m_highPriorityQueue"];
    B -- Regular Priority --> D["m_regularPriorityQueue"];
    C -- Push Command --> E["Pending Requests"];
    D -- Push Command --> E;
    F["Main Thread"] --> G{"ProcessQueue(priority)"};
    G -- High Priority --> H["Process m_highPriorityQueue"];
    G -- Regular Priority --> I["Process m_regularPriorityQueue"];
    H --> J["Execute Command (Spawn/Despawn)"];
    I --> J;
    J --> K["Update Entity ID Map"];
    J --> L["Trigger Callbacks"];
```
Sources: [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.cpp:23-34](), [Code/Framework/AzFramework/AzFramework/Spawnable/SpawnableEntitiesManager.h:106-128]()

---

# Page: Memory, Debugging, and Profiling

# Memory, Debugging, and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/3rdParty/sqlite/CMakeLists.txt
- Code/3rdParty/sqlite/LICENSE.txt
- Code/3rdParty/sqlite/PackageInfo.json
- Code/3rdParty/sqlite/files.cmake
- Code/Editor/CMakeLists.txt
- Code/Editor/Lib/Tests/test_EditorUtils.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetCommon.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetContainer.h
- Code/Framework/AzCore/AzCore/Asset/AssetInternal/WeakAsset.h
- Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp
- Code/Framework/AzCore/AzCore/Asset/AssetManager.h
- Code/Framework/AzCore/AzCore/Asset/AssetManager_private.h
- Code/Framework/AzCore/AzCore/DOM/Backends/JSON/JsonBackend.h
- Code/Framework/AzCore/AzCore/DOM/Backends/JSON/JsonSerializationUtils.cpp
- Code/Framework/AzCore/AzCore/DOM/Backends/JSON/JsonSerializationUtils.h
- Code/Framework/AzCore/AzCore/DOM/DomBackend.cpp
- Code/Framework/AzCore/AzCore/DOM/DomBackend.h
- Code/Framework/AzCore/AzCore/DOM/DomUtils.cpp
- Code/Framework/AzCore/AzCore/DOM/DomUtils.h
- Code/Framework/AzCore/AzCore/DOM/DomValue.cpp
- Code/Framework/AzCore/AzCore/DOM/DomValue.h
- Code/Framework/AzCore/AzCore/DOM/DomValueWriter.cpp
- Code/Framework/AzCore/AzCore/DOM/DomValueWriter.h
- Code/Framework/AzCore/AzCore/DOM/DomVisitor.cpp
- Code/Framework/AzCore/AzCore/DOM/DomVisitor.h
- Code/Framework/AzCore/AzCore/Debug/Trace.cpp
- Code/Framework/AzCore/AzCore/Debug/Trace.h
- Code/Framework/AzCore/AzCore/IO/AnsiTerminalUtils.cpp
- Code/Framework/AzCore/AzCore/IO/AnsiTerminalUtils.h
- Code/Framework/AzCore/AzCore/Memory/AllocationRecords.cpp
- Code/Framework/AzCore/AzCore/Memory/AllocationRecords.h
- Code/Framework/AzCore/AzCore/Memory/AllocatorBase.cpp
- Code/Framework/AzCore/AzCore/Memory/AllocatorBase.h
- Code/Framework/AzCore/AzCore/Memory/AllocatorManager.cpp
- Code/Framework/AzCore/AzCore/Memory/AllocatorManager.h
- Code/Framework/AzCore/AzCore/Memory/ChildAllocatorSchema.h
- Code/Framework/AzCore/AzCore/Memory/IAllocator.h
- Code/Framework/AzCore/AzCore/Memory/Memory.cpp
- Code/Framework/AzCore/AzCore/Memory/Memory.h
- Code/Framework/AzCore/AzCore/Memory/Memory_fwd.h
- Code/Framework/AzCore/AzCore/Memory/NewAndDelete.inl
- Code/Framework/AzCore/AzCore/Memory/OSAllocator.cpp
- Code/Framework/AzCore/AzCore/Memory/OSAllocator.h
- Code/Framework/AzCore/AzCore/Memory/PoolAllocator.cpp
- Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h
- Code/Framework/AzCore/AzCore/Memory/SimpleSchemaAllocator.h
- Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp
- Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h
- Code/Framework/AzCore/AzCore/Preprocessor/Sequences.h
- Code/Framework/AzCore/AzCore/RTTI/RTTI.h
- Code/Framework/AzCore/AzCore/Serialization/Json/JsonUtils.cpp
- Code/Framework/AzCore/AzCore/Serialization/Json/JsonUtils.h
- Code/Framework/AzCore/AzCore/UnitTest/TestTypes.h
- Code/Framework/AzCore/AzCore/Utils/Utils.cpp
- Code/Framework/AzCore/AzCore/Utils/Utils.h
- Code/Framework/AzCore/AzCore/std/concepts/concepts.h
- Code/Framework/AzCore/AzCore/std/containers/node_handle.h
- Code/Framework/AzCore/AzCore/std/containers/rbtree.h
- Code/Framework/AzCore/AzCore/std/function/invoke.h
- Code/Framework/AzCore/AzCore/std/hash.cpp
- Code/Framework/AzCore/AzCore/std/hash_table.h
- Code/Framework/AzCore/AzCore/std/iterator.h
- Code/Framework/AzCore/AzCore/std/ranges/ranges.h
- Code/Framework/AzCore/AzCore/std/string/conversions.h
- Code/Framework/AzCore/AzCore/std/string/utf8/unchecked.h
- Code/Framework/AzCore/AzCore/std/typetraits/alignment_of.h
- Code/Framework/AzCore/AzCore/variadic.h
- Code/Framework/AzCore/CMakeLists.txt
- Code/Framework/AzCore/Platform/Android/AzCore/Utils/Utils_Android.cpp
- Code/Framework/AzCore/Platform/Common/Apple/AzCore/Debug/Trace_Apple.cpp
- Code/Framework/AzCore/Platform/Common/Unimplemented/AzCore/Utils/Utils_Unimplemented.cpp
- Code/Framework/AzCore/Platform/Common/UnixLike/AzCore/Debug/Trace_UnixLike.cpp
- Code/Framework/AzCore/Platform/Common/UnixLike/AzCore/IO/AnsiTerminalUtils_UnixLike.cpp
- Code/Framework/AzCore/Platform/Common/UnixLike/AzCore/Utils/Utils_UnixLike.cpp
- Code/Framework/AzCore/Platform/Common/WinAPI/AzCore/Debug/Trace_WinAPI.cpp
- Code/Framework/AzCore/Platform/Common/WinAPI/AzCore/IO/AnsiTerminalUtils_WinAPI.cpp
- Code/Framework/AzCore/Platform/Common/WinAPI/AzCore/Utils/Utils_WinAPI.cpp
- Code/Framework/AzCore/Platform/Linux/AzCore/Debug/Trace_Linux.cpp
- Code/Framework/AzCore/Platform/Windows/AzCore/Utils/Utils_Windows.cpp
- Code/Framework/AzCore/Tests/AZStd/Hashed.cpp
- Code/Framework/AzCore/Tests/AZStd/LockFreeQueues.cpp
- Code/Framework/AzCore/Tests/AZStd/Ordered.cpp
- Code/Framework/AzCore/Tests/AZStd/Parallel.cpp
- Code/Framework/AzCore/Tests/Asset/AssetCommon.cpp
- Code/Framework/AzCore/Tests/Asset/AssetManagerLoadingTests.cpp
- Code/Framework/AzCore/Tests/Asset/AssetManagerStreamingTests.cpp
- Code/Framework/AzCore/Tests/Asset/BaseAssetManagerTest.cpp
- Code/Framework/AzCore/Tests/Asset/BaseAssetManagerTest.h
- Code/Framework/AzCore/Tests/Asset/TestAssetTypes.h
- Code/Framework/AzCore/Tests/DOM/DomFixtures.h
- Code/Framework/AzCore/Tests/DOM/DomJsonBenchmarks.cpp
- Code/Framework/AzCore/Tests/DOM/DomJsonTests.cpp
- Code/Framework/AzCore/Tests/DOM/DomValueBenchmarks.cpp
- Code/Framework/AzCore/Tests/DOM/DomValueTests.cpp
- Code/Framework/AzCore/Tests/Memory.cpp
- Code/Framework/AzCore/Tests/Memory/AllocatorBenchmarkRecordings.bin
- Code/Framework/AzCore/Tests/Memory/AllocatorBenchmarks.cpp
- Code/Framework/AzCore/Tests/Memory/LeakDetection.cpp
- Code/Framework/AzCore/Tests/Platform/Android/Tests/Memory/AllocatorBenchmarks_Android.cpp
- Code/Framework/AzCore/Tests/Platform/Common/Apple/Tests/UtilsTests_Apple.cpp
- Code/Framework/AzCore/Tests/Platform/Common/UnixLike/Tests/UtilsTests_UnixLike.cpp
- Code/Framework/AzCore/Tests/Platform/Common/WinAPI/Tests/UtilsTests_WinAPI.cpp
- Code/Framework/AzCore/Tests/TestCatalog.cpp
- Code/Framework/AzCore/Tests/TestCatalog.h
- Code/Framework/AzFramework/CMakeLists.txt
- Code/Framework/AzManipulatorTestFramework/CMakeLists.txt
- Code/Framework/AzToolsFramework/CMakeLists.txt
- Code/Framework/AzToolsFramework/Tests/UI/PropertyAssetCtrlTests.cpp
- Code/Legacy/CrySystem/AZCoreLogSink.h
- Code/Legacy/CrySystem/AZCrySystemInitLogSink.cpp
- Code/Tools/AssetProcessor/CMakeLists.txt
- Code/Tools/DeltaCataloger/CMakeLists.txt
- Code/Tools/SceneAPI/SceneUI/RowWidgets/ManifestVectorHandler.cpp
- Gems/Atom/Asset/ImageProcessingAtom/Code/CMakeLists.txt
- Gems/EMotionFX/Code/CMakeLists.txt
- Gems/FastNoise/Code/Tests/FastNoiseTest.h
- Gems/LyShine/Code/Source/LyShineLoadScreen.cpp
- Gems/Microphone/Code/Source/Platform/Mac/MicrophoneSystemComponent_Mac.mm
- Gems/Prefab/PrefabBuilder/CMakeLists.txt
- Gems/ScriptCanvasTesting/Code/CMakeLists.txt
- Gems/SurfaceData/Code/Source/Editor/EditorSurfaceDataSystemComponent.cpp
- Gems/SurfaceData/Code/Source/Editor/EditorSurfaceDataSystemComponent.h
- Gems/Terrain/Code/Include/Terrain/TerrainDataConstants.h

</details>



This page documents the foundational infrastructure in O3DE for managing memory, handling debug diagnostics, profiling performance across CPU and GPU, and orchestrating the asynchronous loading of assets. These systems are primarily located within the `AzCore` framework and the `ImGui` gem.

## Memory Management System

O3DE uses a specialized allocator architecture designed to minimize fragmentation and provide high-performance memory operations. The system is built around `AZ::IAllocator` [Code/Framework/AzCore/AzCore/Memory/IAllocator.h:1-20]() and managed by the `AZ::AllocatorManager` [Code/Framework/AzCore/AzCore/Memory/AllocatorManager.h:15-30]().

### Allocator Hierarchy and Schemas

The engine employs different "Schemas" to handle specific allocation patterns:
*   **SystemAllocator**: The primary allocator for general engine usage. It typically wraps the `MimallocSchema` (High Performance Heap Allocator) [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:49](). It can be configured to use `AZCORE_SYSTEM_ALLOCATOR_MALLOC` for debugging with tools like ASAN, which tracks allocated bytes via `g_AllocatedBytes` [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:57-66](). The choice between `MimallocSchema` and `malloc` is determined by the `AZCORE_SYSTEM_ALLOCATOR` define, which defaults to `AZCORE_SYSTEM_ALLOCATOR_MIMALLOC` [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:41]().
*   **PoolAllocator**: Used for frequent allocations of fixed or small sizes to prevent fragmentation [Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h:22-26](). It includes a `ThreadPoolSchema` for thread-safe local pools [Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h:64-72]().
*   **HphaAllocator**: A High Performance Heap Allocator that provides the underlying logic for the `SystemAllocator` [Code/Framework/AzCore/AzCore/Memory/HphaAllocator.h:18-25]().
*   **OSAllocator**: A low-level wrapper that communicates directly with the Operating System (e.g., `malloc` or `VirtualAlloc`) [Code/Framework/AzCore/AzCore/Memory/OSAllocator.cpp:13-20]().

### Memory Profiling and Tracking
Memory tracking is managed via `AZ::Debug::AllocationRecords`. When enabled, it captures stack traces for every allocation to detect leaks [Code/Framework/AzCore/AzCore/Memory/AllocationRecords.cpp:15-25](). The `AllocatorManager` allows entering profiling mode to track allocations globally [Code/Framework/AzCore/Tests/Memory.cpp:42-46](). The `O3DE_STACK_CAPTURE_DEPTH` CMake variable controls the depth of stack traces captured for memory allocations [Code/Framework/AzCore/CMakeLists.txt:111-119]().

#### Diagram: Memory Allocator Entity Space
This diagram maps the code entities involved in a memory allocation request.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        UserCode["User Code"] -- "AZ_New<T>" --> AllocInstance["AZ::AllocatorInstance<T>::Get()"]
        AllocInstance --> SysAlloc["AZ::SystemAllocator"]
        SysAlloc -- "allocate()" --> MimallocSchema["AZ::MimallocSchema"]
        MimallocSchema -- "OS-specific allocation" --> OSAlloc["AZ::OSAllocator"]
        
        SysAlloc -- "Debug Info" --> Records["AZ::Debug::AllocationRecords"]
        Records -- "Capture" --> StackTracer["AZ::Debug::StackTracer::RecordStack"]
    end

    subgraph "Files"
        SysAllocPath["Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp"]
        MimallocSchemaPath["Code/Framework/AzCore/AzCore/Memory/MimallocAllocator.h"]
        OSAllocPath["Code/Framework/AzCore/AzCore/Memory/OSAllocator.cpp"]
        RecordsPath["Code/Framework/AzCore/AzCore/Memory/AllocationRecords.cpp"]
    end
```
Sources: [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:72-78](), [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:121-163](), [Code/Framework/AzCore/AzCore/Memory/AllocationRecords.cpp:15-25](), [Code/Framework/AzCore/Tests/Memory.cpp:93-105](), [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:49](), [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:57-66](), [Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:41](), [Code/Framework/AzCore/CMakeLists.txt:111-119]().

---

## Debug Trace Infrastructure

The `AzCore` Debug system provides macros and buses for reporting errors, warnings, and informational messages.

### Key Components
*   **Trace Macros**: `AZ_Assert`, `AZ_Error`, `AZ_Warning`, and `AZ_Printf`. These are handled in `Trace.cpp`.
*   **TraceBus**: An EBus (`AZ::Debug::TraceMessageBus`) that allows systems to intercept debug messages [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:14-21]().
*   **Assert Verbosity**: Controlled via CVars like `bg_traceLogLevel` (defaulting to `LogLevel::Info`) [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:92]() and `bg_assertsAutoBreak` which triggers a debugger break on asserts [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:74-80]().

### Implementation Detail
When an assert triggers, the system checks `g_ignoredAsserts` to see if the user has opted to skip the specific instance (identified by a CRC of the file and line) [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:136-150](). It also supports redirection of raw output to `stdout` or `stderr` via `bg_redirectrawoutput` [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:118-123](). The `Trace::Init()` function initializes environment variables for tracking ignored asserts and setting verbosity levels [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:138-152]().

Sources: [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:44-51](), [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:136-180](), [Code/Framework/AzCore/AzCore/Debug/Trace.cpp:138-152]().

---

## Profiling and Debug UI via ImGui

O3DE integrates `ImGui` for real-time debugging and profiling. The `ImGuiManager` handles the lifecycle of the ImGui context and input mapping [Gems/ImGui/Code/Source/ImGuiManager.cpp:125-151]().

### Common Debug Menus
The `ImGuiLYCommonMenu` provides a suite of engine-specific tools [Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp:47-60]():
*   **Asset Explorer**: Browsing runtime assets via `m_assetExplorer` [Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp:53]().
*   **Entity Outliner**: Inspecting the entity-component hierarchy via `m_entityOutliner` [Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp:55]().
*   **Performance Histograms**: Visualizing frame delta time (`m_deltaTimeHistogram`) [Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp:58]().

### Profiling Integration
The engine uses `AZ_PROFILE_FUNCTION` and `AZ_PROFILE_SCOPE` macros to feed data into the profiling system [Gems/ImGui/Code/Source/ImGuiManager.cpp:12-13]().

#### Diagram: ImGui Debug Infrastructure
```mermaid
graph LR
    subgraph "ImGui_Infrastructure"
        Mgr["ImGuiManager"] -- "Updates" --> UpdateBus["ImGuiUpdateListenerBus"]
        UpdateBus -- "Notifies" --> CommonMenu["ImGuiLYCommonMenu"]
        CommonMenu --> AssetExp["ImGuiLYAssetExplorer"]
        CommonMenu --> EntOutliner["ImGuiLYEntityOutliner"]
        CommonMenu --> DeltaHist["HistogramContainer (DeltaTime)"]
    end
    
    subgraph "Input_Mapping"
        InputBus["InputChannelEventListener"] --> Mgr
        Mgr --> KeyMap["io.KeyMap[ImGuiKey_Tab]"]
    end
```
Sources: [Gems/ImGui/Code/Source/ImGuiManager.cpp:119-170](), [Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp:47-73](), [Gems/ImGui/Code/Source/LYCommonMenu/ImGuiLYCommonMenu.cpp:109-180]().

---

## DOM Value System

The Document Object Model (DOM) Value system in AzCore provides a flexible, typed union (`AZStd::variant`) for representing various data types, analogous to JSON or XML structures. The `AZ::Dom::Value` class is a copy-on-write data structure, meaning heap-allocated data (like objects, arrays, and nodes) are only copied when their contents are modified [Code/Framework/AzCore/AzCore/DOM/DomValue.h:145-148]().

### Key Components
*   **`AZ::Dom::Value`**: The core class representing a typed value. It can hold `Null`, `Bool`, `Object`, `Array`, `String`, `Int64`, `Uint64`, `Double`, `Node`, or `Opaque` types [Code/Framework/AzCore/AzCore/DOM/DomValue.h:31-44]().
*   **`AZ::Dom::Type`**: An enum defining the possible types a `Value` can hold [Code/Framework/AzCore/AzCore/DOM/DomValue.h:31-44]().
*   **`AZ::Dom::Array`**: Internal storage for an ordered list of `Value` objects [Code/Framework/AzCore/AzCore/DOM/DomValue.h:53-68]().
*   **`AZ::Dom::Object`**: Internal storage for an ordered list of `Name`/`Value` pairs [Code/Framework/AzCore/AzCore/DOM/DomValue.h:74-89]().
*   **`AZ::Dom::Node`**: Storage for a named `Value` with properties (Name/Value pairs) and children (Values), similar to an XML node [Code/Framework/AzCore/AzCore/DOM/DomValue.h:95-122]().
*   **`ValueAllocator`**: A child allocator schema used by `Value` for its container storage, backed by `SystemAllocator` [Code/Framework/AzCore/AzCore/DOM/DomValue.h:47-48]().

### Serialization and Deserialization
The `AZ::Dom::Utils` namespace provides utilities for converting `Value` objects to and from serialized strings, and for JSON serialization/deserialization of C++ types using `Value` as an intermediate representation [Code/Framework/AzCore/AzCore/DOM/DomUtils.h:20-22]().
*   `ReadFromString`: Reads a serialized string into a `Dom::Value` via a `Backend` and `Visitor` [Code/Framework/AzCore/AzCore/DOM/DomUtils.cpp:24-26]().
*   `ValueToSerializedString`: Converts a `Dom::Value` into a serialized string [Code/Framework/AzCore/AzCore/DOM/DomUtils.cpp:43-56]().
*   `LoadViaJsonSerialization` / `StoreViaJsonSerialization`: Functions to convert between C++ objects and `Dom::Value` using the JSON serialization system [Code/Framework/AzCore/AzCore/DOM/DomUtils.h:46-74]().

#### Diagram: DOM Value System Overview
```mermaid
graph TD
    subgraph "AZ::Dom"
        Value[("Value")]
        Type[("Type Enum")]
        Array["Array (AZStd::vector<Value>)"]
        Object["Object (AZStd::vector<AZStd::pair<KeyType, Value>> )"]
        Node["Node (Name, Properties, Children)"]
        ValueAllocator["ValueAllocator (Child of SystemAllocator)"]
    end

    subgraph "AZ::Dom::Utils"
        ReadFromString["ReadFromString(Backend, string, Lifetime, Visitor)"]
        ValueToSerializedString["ValueToSerializedString(Backend, Value, string&)"]
        LoadViaJsonSerialization["LoadViaJsonSerialization(object, TypeId, Value)"]
        StoreViaJsonSerialization["StoreViaJsonSerialization(object, TypeId, Value&)"]
    end

    Value -- "Can be" --> Type
    Value -- "Contains" --> Array
    Value -- "Contains" --> Object
    Value -- "Contains" --> Node
    Value -- "Uses" --> ValueAllocator

    ReadFromString -- "Input" --> Value
    ValueToSerializedString -- "Output" --> Value
    LoadViaJsonSerialization -- "Input" --> Value
    StoreViaJsonSerialization -- "Output" --> Value
```
Sources: [Code/Framework/AzCore/AzCore/DOM/DomValue.h:31-44](), [Code/Framework/AzCore/AzCore/DOM/DomValue.h:53-68](), [Code/Framework/AzCore/AzCore/DOM/DomValue.h:74-89](), [Code/Framework/AzCore/AzCore/DOM/DomValue.h:95-122](), [Code/Framework/AzCore/AzCore/DOM/DomValue.h:47-48](), [Code/Framework/AzCore/AzCore/DOM/DomUtils.cpp:24-26](), [Code/Framework/AzCore/AzCore/DOM/DomUtils.cpp:43-56](), [Code/Framework/AzCore/AzCore/DOM/DomUtils.h:46-74](), [Code/Framework/AzCore/AzCore/DOM/DomValue.h:145-148]().

---

## Asset Manager Loading System

The `AZ::Data::AssetManager` handles the lifecycle of assets, including asynchronous loading, dependency resolution, and reference counting [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:9-33]().

### Asynchronous Loading Flow
1.  **Request**: A caller requests an asset via `AssetManager::GetAsset`.
2.  **Container Creation**: The manager creates an `AssetContainer` to track the root asset and its dependencies [Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp:16-23]().
3.  **Dependency Resolution**: The `AssetContainer` queries the `AssetCatalog` for product dependencies [Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp:96-100]().
4.  **Job Orchestration**: `LoadAssetJob` is queued. It uses `AZ::IO::Streamer` to read data from disk [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:127-149]().
5.  **Handling**: Once data is loaded, the `AssetHandler` performs the type-specific loading logic [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:135]().

### Asset Container Logic
The `AssetContainer` ensures that an asset is not marked "Ready" until all its dependencies are also loaded. It uses `m_waitingCount` to track pending loads [Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp:25-33](). The `BlockingAssetLoadEvents` EBus allows threads to block and be notified upon asset load completion or cancellation [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:79-120]().

| Class | Responsibility |
| :--- | :--- |
| `AssetManager` | Central authority for asset requests and caching [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:159-165](). |
| `AssetContainer` | Tracks a group of assets (root + dependencies) [Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp:16-23](). |
| `LoadAssetJob` | A `Job` that executes the asynchronous loading and handler calls [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:127-149](). |
| `AssetLoadBus` | EBus for receiving notifications like `OnAssetReady` [Code/Framework/AzCore/Tests/Asset/AssetManagerLoadingTests.cpp:61-71](). |
| `BlockingAssetLoadBus` | EBus for blocking threads until an asset load completes or is canceled [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:122](). |

Sources: [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:127-173](), [Code/Framework/AzCore/AzCore/Asset/AssetContainer.cpp:16-73](), [Code/Framework/AzCore/Tests/Asset/AssetManagerLoadingTests.cpp:61-71](), [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:79-120](), [Code/Framework/AzCore/AzCore/Asset/AssetManager.cpp:122]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/Gem/AssetProcessorGemConfig.setreg
- Code/Framework/AzCore/AzCore/Math/ColorGradient.cpp
- Code/Framework/AzCore/AzCore/Math/ColorGradient.h
- Code/Framework/AzCore/AzCore/Math/CrcSerializer.cpp
- Code/Framework/AzCore/AzCore/Math/CrcSerializer.h
- Code/Framework/AzCore/AzCore/Math/MathReflection.cpp
- Code/Framework/AzCore/AzCore/RTTI/TypeInfo.h
- Code/Framework/AzCore/AzCore/RTTI/TypeInfoSimple.h
- Code/Framework/AzCore/AzCore/azcore_files.cmake
- Code/Framework/AzCore/AzCore/std/azstd_files.cmake
- Code/Framework/AzCore/AzCore/std/bit.h
- Code/Framework/AzCore/AzCore/std/containers/span.h
- Code/Framework/AzCore/AzCore/std/containers/span_fwd.h
- Code/Framework/AzCore/AzCore/std/ranges/filter_view.h
- Code/Framework/AzCore/AzCore/std/ranges/reverse_view.h
- Code/Framework/AzCore/AzCore/std/utility/expected.h
- Code/Framework/AzCore/Tests/AZStd/BitTests.cpp
- Code/Framework/AzCore/Tests/AZStd/RangesViewTests.cpp
- Code/Framework/AzCore/Tests/Math/ColorGradientTests.cpp
- Code/Framework/AzCore/Tests/Math/MathTest.h
- Code/Framework/AzCore/Tests/RTTI/IsTypeofBenchmarks.cpp
- Code/Framework/AzCore/Tests/Serialization/Json/CrcSerializerTests.cpp
- Code/Framework/AzCore/Tests/azcoretests_files.cmake
- Code/Framework/AzFramework/AzFramework/Asset/Benchmark/BenchmarkCommands.cpp
- Code/Framework/AzFramework/AzFramework/AzFrameworkModule.cpp
- Code/Framework/AzFramework/AzFramework/Quality/QualityCVarGroup.cpp
- Code/Framework/AzFramework/AzFramework/Quality/QualityCVarGroup.h
- Code/Framework/AzFramework/AzFramework/Visibility/OcclusionBus.cpp
- Code/Framework/AzFramework/AzFramework/Visibility/OcclusionBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Entity/PrefabEditorEntityOwnershipService.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceToTemplateInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceToTemplatePropagator.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceToTemplatePropagator.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceUpdateExecutor.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceUpdateExecutor.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Instance/InstanceUpdateExecutorInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabDomUtils.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoader.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabLoaderInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicRequestBus.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicRequestHandler.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicRequestHandler.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponentInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabUndoHelpers.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabUndoHelpers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/ProceduralPrefabSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/ProceduralPrefabSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/ProceduralPrefabSystemComponentInterface.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/InMemorySpawnableAssetUtils.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Spawnable/InMemorySpawnableAssetUtils.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoDeleteAsOverride.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoDeleteAsOverride.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoEntityOverrides.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/Undo/PrefabUndoEntityOverrides.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Slice/SliceDependencyBrowserComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/ActionManagerIdentifiers/PrefabActionUpdaterIdentifiers.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorGradientCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorGradientCtrl.hxx
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.h
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabAssetFixupTests.cpp
- Code/Framework/AzToolsFramework/Tests/Prefab/PrefabUndoEditEntityTests.cpp
- Code/Tools/AssetProcessor/AssetBuilder/AssetBuilderApplication.cpp
- Code/Tools/AssetProcessor/assetprocessor_static_files.cmake
- Code/Tools/AssetProcessor/assetprocessor_test_files.cmake
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.h
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.h
- Code/Tools/AssetProcessor/native/AssetManager/ControlRequestHandler.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.h
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h
- Code/Tools/AssetProcessor/native/assetprocessor.h
- Code/Tools/AssetProcessor/native/connection/connection.cpp
- Code/Tools/AssetProcessor/native/connection/connection.h
- Code/Tools/AssetProcessor/native/connection/connectionManager.cpp
- Code/Tools/AssetProcessor/native/connection/connectionManager.h
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.cpp
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.h
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.h
- Code/Tools/AssetProcessor/native/tests/AssetCatalog/AssetCatalogUnitTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorMessagesTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/BaseAssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/MissingDependencyScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/PathDependencyManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.h
- Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetdatabase/AssetDatabaseTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/InitialScanSkippingTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/IntermediateAssetTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/TestEventSignal.cpp
- Code/Tools/AssetProcessor/native/tests/assetscanner/AssetScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.h
- Code/Tools/AssetProcessor/native/tests/resourcecompiler/RCJobTest.cpp
- Code/Tools/AssetProcessor/native/tests/utilities/assetUtilsTest.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessingStateDataUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.h
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.cpp
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.h
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.cpp
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.h
- Code/Tools/AssetProcessor/native/utilities/UuidManager.cpp
- Code/Tools/AssetProcessor/native/utilities/UuidManager.h
- Code/Tools/AssetProcessor/native/utilities/assetUtils.cpp
- Code/Tools/AssetProcessor/native/utilities/assetUtils.h
- Code/Tools/AssetProcessor/testdata/config_regular/AssetProcessorPlatformConfig.setreg
- Code/Tools/AssetProcessor/testdata/config_regular_platform_scanfolder/AssetProcessorPlatformConfig.setreg
- Gems/Atom/Feature/Common/Code/CMakeLists.txt
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Culling.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/ParentPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystem.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystemInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RenderPipeline.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Scene.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/SceneBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderReloadNotificationBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderVariant.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/View.h
- Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/DllMain.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/ParentPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderVariant.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp
- Gems/Atom/RPI/Code/Tests/System/CullingTests.cpp
- Gems/AtomContent/Sponza/Registry/AssetProcessorPlatformConfig.setreg
- Registry/AssetProcessorPlatformConfig.setreg

</details>



This glossary defines technical terms, domain-specific jargon, and abbreviations used throughout the O3DE codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level engine concepts and their specific implementations.

## Core Framework (AzCore)

### EBus (Event Bus)
A multi-handler, multi-address communication system used for decoupled messaging between components and systems. It is the primary way systems interact in O3DE.
*   **Implementation:** Defined in `AzCore/EBus/EBus.h`.
*   **Key Classes:** `AZ::EBus<Interface, Traits>` [Code/Framework/AzCore/AzCore/EBus/EBus.h:136-136]().

### DOM (Document Object Model)
A hierarchical data representation used for structured data manipulation, serialization, and patching. It is heavily utilized by the Prefab system and the Document Property Editor (DPE).
*   **Implementation:** Found in `AzCore/DOM/`.
*   **Key Classes:** `AZ::Dom::Value` [Code/Framework/AzCore/AzCore/DOM/DomValue.h:123-123](), `AZ::Dom::Utils` [Code/Framework/AzCore/AzCore/DOM/DomUtils.h:120-120]().

### Reflection
The process of exposing C++ types, methods, and properties to the engine's runtime systems (like Script Canvas, Serialization, or the UI).
*   **Implementation:** Classes implement a static `Reflect(AZ::ReflectContext* context)` function [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:67-68]().
*   **Behavior Context Reflection:** Methods and properties are exposed to scripting via `AZ::BehaviorContext` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:86-88]().

### Settings Registry
A central repository for engine and project configuration, merging values from multiple JSON files and command-line arguments.
*   **Implementation:** `AZ::SettingsRegistry` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:18-18]().
*   **Usage:** Used to retrieve project paths and cache locations [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:130-139]().

Sources: [Code/Framework/AzCore/AzCore/EBus/EBus.h:136-136](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:18-139](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabSystemComponent.cpp:67-94]()

---

## Editor UI (AzToolsFramework)

### DPE (Document Property Editor)
A UI framework that generates property grids and editors based on a DOM-based architecture. It uses adapters to bridge between raw data (like reflected C++ objects) and the UI representation.
*   **Implementation:** `AzToolsFramework::DocumentPropertyEditor` [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:185-185]().
*   **Integration:** Relies on interface registration and component lifecycles found across `AzToolsFramework`.

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:185-185](), [Code/Framework/AzToolsFramework/AzToolsFramework/UI/Prefab/PrefabIntegrationManager.cpp:23-24]()

---

## Asset Pipeline

### Asset Processor (AP)
A background service that monitors source files and orchestrates the transformation of source assets (e.g., `.fbx`, `.png`) into runtime-ready products (e.g., `.azmodel`, `.azimage`).
*   **Implementation:** Managed by `AssetProcessor::AssetProcessorManager` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-54]().
*   **Database:** Uses `AssetDatabaseConnection` to track asset metadata and job status [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:58-62]().
*   **Key Logic:** `PopulateJobStateCache` tracks the status of asset transformation jobs [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-95]().

### Scan Folder
A directory monitored by the Asset Processor for source assets.
*   **Implementation:** `MigrateScanFolders` handles scan folder initialization [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:64-64]().

### Builder
A plugin or internal module responsible for processing a specific type of asset.
*   **Implementation:** Builders are identified by a unique `m_builderGuid` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:113-114]().

Sources: [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-120]()

---

## Prefab System

### Instance
A concrete realization of a Prefab template within a level or another prefab. It maintains a link to its source template while allowing local overrides.
*   **Implementation:** `AzToolsFramework::Prefab::Instance` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:30-30]().

### Template
The source definition of a prefab, stored on disk as a `.prefab` file.
*   **Implementation:** Templates are managed via `PrefabSystemComponent` and `PrefabLoaderInterface` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:72-73]().

### Overrides
Modifications made to a prefab instance that differ from its template. These are handled via update executors and DOM generators.
*   **Implementation:** Managed via `InstanceDomGeneratorInterface` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:69-70]().

### Prefab Public Handler
The primary interface for high-level prefab operations like instantiation and saving.
*   **Implementation:** `AzToolsFramework::Prefab::PrefabPublicHandler` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-38]().
*   **Key Functions:** `CreatePrefabInMemory` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:106-106]() and `InstantiatePrefab` [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:53-54]().

Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.cpp:69-106](), [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:30-54]()

---

## Rendering (Atom / RPI)

### RPI (Render Pipeline Interface)
The high-level rendering layer that sits above the hardware abstraction (RHI). It manages scenes, views, and the pass system.
*   **Implementation:** `AZ::RPI::RPISystemInterface` provides global RPI service hooks [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:13-13]().

### Pass
A single unit of work in the frame graph (e.g., a Shadow Pass or a Post-Processing Pass). Passes are organized in a hierarchy.
*   **Implementation:** `AZ::RPI::Pass` [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-46]().
*   **Descriptor:** Configured using `PassDescriptor` which includes the pass name and template [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-52]().

### Feature Processor
A system responsible for managing the render logic and data for specific engine features (e.g., meshes, lights, terrain) within a `Scene`.
*   **Implementation:** Interacts with scene management and culling structures like `CullingScene` [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-127]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-52](), [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:13-127]()

---

## System Architecture Diagrams

### Asset Pipeline Data Flow
This diagram illustrates the flow from a source file change to a processed product in the `AssetDatabase`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FileChange["File modified on disk"]
        ProcessReq["Request to process asset"]
        Result["Final game asset"]
    end

    subgraph "Code Entity Space"
        APM["AssetProcessor::AssetProcessorManager"]
        DB["AzToolsFramework::AssetDatabase::AssetDatabaseConnection"]
        Builder["AssetBuilderSDK::AssetBuilderBus"]

        APM -- "Check Job Fingerprint" --> DB
        APM -- "Dispatch Job" --> Builder
        Builder -- "Write Product Entry" --> DB
    end

    FileChange --> APM
    ProcessReq --> APM
    Builder --> Result
```
Sources: [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-120](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:153-165]()

### Rendering Pass Lifecycle
This diagram bridges the concept of a "Render Frame" to the RPI Pass system entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Frame["A Single Render Frame"]
        Step["Individual Draw Step"]
    end

    subgraph "Code Entity Space"
        RPI["AZ::RPI::RPISystemInterface"]
        Pass["AZ::RPI::Pass"]
        Cull["AZ::RPI::CullingScene"]

        RPI -- "Initializes Systems" --> Pass
        Pass -- "Registers Cullable" --> Cull
    end

    Frame --> RPI
    Step --> Pass
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-96](), [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137]()

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RPI** | Render Pipeline Interface | High-level Atom rendering API. | [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:13-13]() |
| **RHI** | Render Hardware Interface | Low-level GPU abstraction (DX12/Vulkan/Metal). | [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:14-16]() |
| **AZTF** | AzToolsFramework | Core library for Editor-specific functionality. | [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-37]() |
| **CVAR** | Console Variable | Configurable variable exposed via the engine console. | [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:46-46]() |
| **DPE** | Document Property Editor | The framework for the Editor's property grids. | [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:185-185]() |
| **AP** | Asset Processor | Background service for asset transformation. | [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-54]() |

Sources: 
- [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-54]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/Prefab/PrefabPublicHandler.h:37-37]()
- [Code/Framework/AzToolsFramework/AzToolsFramework/UI/DocumentPropertyEditor/DocumentPropertyEditor.h:185-185]()
- [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:14-16]()
- [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:13-46]()