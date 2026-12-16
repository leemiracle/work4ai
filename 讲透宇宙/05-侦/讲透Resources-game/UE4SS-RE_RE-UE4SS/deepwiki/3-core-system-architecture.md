<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 3 Core System Architecture · fetched 2026-11-16 -->

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/UE4SSProgram.hpp](UE4SS/include/UE4SSProgram.hpp)
- [UE4SS/src/UE4SSProgram.cpp](UE4SS/src/UE4SSProgram.cpp)
- [deps/first/patternsleuth_bind/src/lib.rs](deps/first/patternsleuth_bind/src/lib.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the fundamental architecture of the UE4SS runtime system. It details how the main program orchestrates subsystems, manages configuration, handles execution contexts, and interfaces with support libraries. 

Because this is a parent architecture page, detailed technical deep-dives are delegated to specialized child pages. Use the links provided in each subsection to explore specific subsystems.

Sources: [UE4SS/include/UE4SSProgram.hpp:85-169](), [UE4SS/src/UE4SSProgram.cpp:182-378]()

---

## High-Level System Overview

The UE4SS runtime is centered around the `UE4SSProgram` orchestrator class, which manages subsystem initialization, lifecycle hooks, threading boundaries, and configuration state.

```mermaid
graph TB
    subgraph "Core Runtime Architecture"
        Program["UE4SSProgram<br/>Main Orchestrator"]
        Settings["SettingsManager<br/>INI Configuration"]
        CrashDumper["CrashDumper<br/>Exception Handling"]
    end
    
    subgraph "Subsystems & Utilities"
        EventSystem["Event Queue & Threading"]
        SupportLibs["deps/first Libraries<br/>DynamicOutput / Input / Parsers"]
        ProxyDLL["Proxy DLL<br/>dwmapi.dll Injection"]
    end
    
    ProxyDLL -->|loads| Program
    Program --> Settings
    Program --> CrashDumper
    Program --> EventSystem
    Program --> SupportLibs
```

Sources: [UE4SS/include/UE4SSProgram.hpp:85-169](), [UE4SS/src/UE4SSProgram.cpp:182-214]()

---

## 3.1. UE4SSProgram - Main Orchestrator

The `UE4SSProgram` class (inheriting from `MProgram`) acts as the central coordinator for all UE4SS operations [UE4SS/include/UE4SSProgram.hpp:85](). It manages staged initialization—separating early constructor-phase setup (paths, settings deserialization, crash dumper initialization) from deferred runtime setup (Unreal engine discovery, pattern scanning, property initialization)—and provides static global access via `get_program()` [UE4SS/include/UE4SSProgram.hpp:353-356]().

For detailed information on the `UE4SSProgram` lifecycle, initialization phases, and internal coordination, see [UE4SSProgram - Main Orchestrator](#3.1).

Sources: [UE4SS/include/UE4SSProgram.hpp:85-169](), [UE4SS/src/UE4SSProgram.cpp:182-444]()

---

## 3.2. Settings and Configuration System

Configuration is handled by the `SettingsManager` class [UE4SS/include/UE4SSProgram.hpp:96](), which deserializes user preferences and engine overrides from `UE4SS-settings.ini`. It manages structured sections covering general behavior, debugging options, hook toggles, threading parameters, and crash dumping rules.

For details on configuration loading, INI structures, and application rules, see [Settings and Configuration System](#3.2).

Sources: [UE4SS/include/SettingsManager.hpp:21-131](), [UE4SS/src/SettingsManager.cpp:44-193]()

---

## 3.3. Proxy DLL and Injection Mechanism

UE4SS relies on a proxy DLL mechanism (commonly replacing `dwmapi.dll` in the game binary directory) to intercept execution at game startup. This mechanism handles export forwarding and ensures UE4SS code executes inside the game's address space before the engine fully initializes.

For technical details on proxy DLL generation, export forwarding, and injection mechanics, see [Proxy DLL and Injection Mechanism](#3.3).

Sources: [UE4SS/include/UE4SSProgram.hpp:145-157]()

---

## 3.4. Event System and Threading Model

The runtime operates across multiple execution contexts: the main game thread (executing Unreal Engine logic and hook callbacks), an event loop thread (`m_event_loop`) [UE4SS/include/UE4SSProgram.hpp:107](), and an optional render thread (`m_render_thread`) [UE4SS/include/UE4SSProgram.hpp:110]() for ImGui. Thread-safe communication between asynchronous contexts and the main event loop is maintained via a guarded event queue (`m_queued_events`) [UE4SS/include/UE4SSProgram.hpp:140-141]().

For details on thread synchronization, event queues, and execution context bridging, see [Event System and Threading Model](#3.4).

Sources: [UE4SS/include/UE4SSProgram.hpp:107-144](), [UE4SS/src/UE4SSProgram.cpp:2085-2101]()

---

## 3.5. Support Libraries and Utilities

UE4SS incorporates a collection of first-party support libraries located in `deps/first`. These utilities provide foundational services including `DynamicOutput` logging, file I/O operations, input handling (`Input::Handler`) [UE4SS/include/UE4SSProgram.hpp:105](), JSON/INI parsing, performance profiling, and exception crash dumping (`CrashDumper`) [UE4SS/include/UE4SSProgram.hpp:113]().

For complete documentation on logging, input handling, parsing utilities, and crash dumping, see [Support Libraries and Utilities](#3.5).

Sources: [UE4SS/include/UE4SSProgram.hpp:105-115](), [UE4SS/src/UE4SSProgram.cpp:209-255]()

---

