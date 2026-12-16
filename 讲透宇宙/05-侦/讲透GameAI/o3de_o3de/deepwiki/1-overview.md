<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · page 1 Overview · fetched 2026-11-12 -->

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

