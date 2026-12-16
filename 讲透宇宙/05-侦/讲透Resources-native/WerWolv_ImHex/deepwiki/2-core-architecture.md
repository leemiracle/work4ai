<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/api/imhex_api.cpp](lib/libimhex/source/api/imhex_api.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [main/gui/source/init/splash_window.cpp](main/gui/source/init/splash_window.cpp)
- [main/gui/source/window/window.cpp](main/gui/source/window/window.cpp)
- [plugins/builtin/source/content/events.cpp](plugins/builtin/source/content/events.cpp)
- [plugins/builtin/source/content/init_tasks.cpp](plugins/builtin/source/content/init_tasks.cpp)
- [plugins/builtin/source/content/main_menu_items.cpp](plugins/builtin/source/content/main_menu_items.cpp)
- [plugins/builtin/source/content/recent.cpp](plugins/builtin/source/content/recent.cpp)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/ui_items.cpp](plugins/builtin/source/content/ui_items.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/builtin/source/content/welcome_screen.cpp](plugins/builtin/source/content/welcome_screen.cpp)

</details>



## Purpose and Scope

This page introduces the fundamental architectural systems that underpin ImHex's functionality. ImHex follows a layered, modular architecture where core systems provide infrastructure that higher-level components, views, and plugins build upon. 

For detailed information on specific architectural subsystems, see the following child pages:
- [Application Lifecycle & Window System](#2.1) — Details the main application loop, window initialization, frame rendering pipeline, and GLFW/ImGui integration.
- [Provider System](#2.2) — Explains the data provider abstraction layer, concrete implementations (`prv::Provider`), overlay system, and undo/redo stacks.
- [Event System](#2.3) — Documents the event-driven architecture using `EventManager`, event definitions, and publish-subscribe patterns.
- [Task Management](#2.4) — Covers the `TaskManager` system for background operations, deferred execution, and thread pool management.
- [Content Registry](#2.5) — Explains the `ContentRegistry` extension system enabling plugins to register UI elements, providers, and settings.
- [Helpers & Utility Libraries](#2.6) — Covers `libimhex` helper modules for filesystem, crypto, tar, HTTP requests, and codepages.
- [Projects, Workspaces & Layouts](#2.7) — Documents the project manager, workspace/layout managers, auto-backup, and session persistence.

Sources: [main/gui/source/window/window.cpp:61-67](), [lib/libimhex/source/api/content_registry.cpp:51-53]()

---

## Architectural Overview

ImHex's architecture decouples core infrastructure from plugins and UI views using centralized API facades (`ImHexApi`) and an event-driven messaging layer (`EventManager`).

Diagram: Core Architectural Layers and Code Entities
```mermaid
graph TB
    subgraph "Application Foundation"
        Window["hex::Window<br/>(main/gui/source/window/window.cpp)"]
        GLFWInit["glfwInit()<br/>(window.cpp)"]
        ImGuiInit["ImGui::CreateContext()<br/>(window.cpp)"]
    end
    
    subgraph "Communication Infrastructure"
        EventManager["hex::EventManager<br/>(event_manager.hpp)"]
        EventDefs["EventFrameBegin<br/>EventProviderChanged<br/>EventRegionSelected"]
    end
    
    subgraph "Central API Facade"
        ImHexApi["namespace hex::ImHexApi<br/>(lib/libimhex/source/api/imhex_api.cpp)"]
        SystemAPI["ImHexApi::System"]
        ProviderAPI["ImHexApi::Provider"]
        HexEditorAPI["ImHexApi::HexEditor"]
    end
    
    subgraph "Extensibility & Background"
        ContentRegistry["hex::ContentRegistry<br/>(content_registry.cpp)"]
        TaskManager["hex::TaskManager"]
        PluginManager["hex::PluginManager"]
    end
    
    Window --> GLFWInit
    Window --> ImGuiInit
    Window --> EventManager
    
    ImHexApi --> EventManager
    ImHexApi --> ContentRegistry
    ImHexApi --> TaskManager
    
    EventManager --> EventDefs
```
Sources: [main/gui/source/window/window.cpp:61-67](), [lib/libimhex/source/api/imhex_api.cpp:59-126](), [lib/libimhex/source/api/content_registry.cpp:51-53]()

For details, see the respective child pages linked above.

---

## Application Lifecycle

The application transitions through initialization (managed by `WindowSplash`), main rendering loop execution (`Window::fullFrame()`), and controlled teardown (`Window::~Window`).

Diagram: Initialization and Loop Flow Entities
```mermaid
graph TB
    subgraph "Init Phase"
        Splash["hex::init::WindowSplash<br/>(splash_window.cpp)"]
        InitTask["RequestAddInitTask<br/>(splash_window.cpp:43)"]
    end
    
    subgraph "Main Window"
        MainWin["hex::Window<br/>(window.cpp:61)"]
        Loop["Window::fullFrame()<br/>(window.cpp:195)"]
    end
    
    Splash --> InitTask
    InitTask --> MainWin
    MainWin --> Loop
```
Sources: [main/gui/source/init/splash_window.cpp:42-60](), [main/gui/source/window/window.cpp:61-67](), [main/gui/source/window/window.cpp:193-207]()

For details on window initialization, frame pipelines, and crash handlers, see [Application Lifecycle & Window System](#2.1).

---

## Provider System

Data sources in ImHex are abstracted behind the `prv::Provider` base class. Concrete implementations support file loading, disk access, process memory reading, and remote connections.

For details on concrete providers, overlay systems, and undo/redo handling, see [Provider System](#2.2).

---

## Event System

Decoupled communication between plugins, views, and core modules relies on `EventManager` and static event classes (`EventProviderChanged`, `EventRegionSelected`, etc.).

For details on publish-subscribe patterns and custom event creation, see [Event System](#2.3).

---

## Task Management

Background operations, thread pool execution, and deferred tasks (`TaskManager::doLater`) ensure the UI remains responsive during heavy computations.

For details on task lifecycles, progress tracking, and thread management, see [Task Management](#2.4).

---

## Content Registry

Plugins extend ImHex's capabilities by registering UI views, data inspectors, settings widgets, and custom providers via `ContentRegistry`.

For details on registration APIs and extension points, see [Content Registry](#2.5).

---

## Summary

ImHex's core architecture integrates a robust rendering foundation, an event-driven message bus, centralized API facades, and extensible registries. 

For further details on utility libraries, helper modules, projects, and workspaces, consult:
- [Helpers & Utility Libraries](#2.6)
- [Projects, Workspaces & Layouts](#2.7)

Sources: [main/gui/source/window/window.cpp:61-127](), [lib/libimhex/source/api/content_registry.cpp:51-53]()

---

