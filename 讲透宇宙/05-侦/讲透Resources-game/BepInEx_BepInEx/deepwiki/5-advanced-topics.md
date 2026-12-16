<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · page 5 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BepInEx.Preloader.Core/AssemblyBuildInfo.cs](BepInEx.Preloader.Core/AssemblyBuildInfo.cs)
- [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs](BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs)
- [BepInEx.Preloader.Core/PlatformUtils.cs](BepInEx.Preloader.Core/PlatformUtils.cs)

</details>



## Purpose and Scope

This section covers internal implementation details and advanced systems within BepInEx. These topics are intended for framework developers who need to extend BepInEx's core functionality, advanced plugin developers requiring deep integration with internals, and troubleshooters diagnosing complex loading or compatibility issues. 

As a parent page, this document provides a high-level overview of BepInEx's advanced sub-systems. Detailed technical descriptions, architecture breakdowns, and implementation specifics are delegated to the child pages: [Preloader System](#5.1), [IL2CPP Interop](#5.2), [Memory Allocation and Hooking](#5.3), [Console Management](#5.4), and [Utility Systems](#5.5).

---

## System Overview

BepInEx's advanced systems operate across multiple layers of the framework lifecycle, managing platform detection, assembly preprocessing, caching, and runtime integration through specific core classes and modules.

```mermaid
graph TB
    subgraph "Initialization & Platform"
        Preloader["Preloader System<br/>(5.1)"]
        PlatformUtils["PlatformUtils.SetPlatform()<br/>[BepInEx.Preloader.Core/PlatformUtils.cs:40-136]()"]
        ChainloaderLogHelper["ChainloaderLogHelper.PrintLogInfo()<br/>[BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]()"]
    end
    
    subgraph "Assembly Processing"
        AssemblyPatcher["AssemblyPatcher<br/>[BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs]()"]
        TypeLoader["TypeLoader<br/>[BepInEx.Core/Bootstrap/TypeLoader.cs]()"]
        AssemblyBuildInfo["AssemblyBuildInfo.DetermineInfo()<br/>[BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()"]
    end
    
    subgraph "Runtime & Low-Level"
        ConsoleManagement["Console Management<br/>(5.4)"]
        UtilitySystems["Utility Systems<br/>(5.5)"]
        MemoryHooking["Memory & Hooking<br/>(5.3)"]
        IL2CPPInterop["IL2CPP Interop<br/>(5.2)"]
    end
    
    Preloader --> PlatformUtils
    PlatformUtils --> ChainloaderLogHelper
    Preloader --> AssemblyPatcher
    
    AssemblyPatcher --> TypeLoader
    TypeLoader --> AssemblyBuildInfo
    
    Preloader --> ConsoleManagement
    AssemblyPatcher --> UtilitySystems
    TypeLoader --> UtilitySystems
    
    Preloader --> IL2CPPInterop
    IL2CPPInterop --> MemoryHooking
```

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs](), [BepInEx.Core/Bootstrap/TypeLoader.cs](), [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]()

---

## Core Advanced Systems

### Platform Detection and Initialization

The preloader performs early platform detection via `PlatformUtils.SetPlatform()` [BepInEx.Preloader.Core/PlatformUtils.cs:40-136]() to configure environment-specific behaviors, bypass OS version restrictions, and detect architecture or virtualization layers like Wine [BepInEx.Preloader.Core/PlatformUtils.cs:79-90](). The results are subsequently formatted and logged by `ChainloaderLogHelper.PrintLogInfo()` [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50](). For detailed initialization flows, see [Preloader System](#5.1).

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]()

---

### Assembly Metadata Caching and Build Analysis

`TypeLoader` implements a caching system to optimize startup times by persisting discovered assembly metadata using `ICacheable` and `CachedAssembly<T>` [BepInEx.Core/Bootstrap/TypeLoader.cs:17-47](). Concurrently, `AssemblyBuildInfo.DetermineInfo()` analyzes target runtimes, target frameworks via `TargetFrameworkAttribute`, and CPU architecture flags to ensure environment compatibility [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]().

```mermaid
graph TB
    AssemblyDef["AssemblyDefinition"]
    DetermineInfo["AssemblyBuildInfo.DetermineInfo()<br/>[BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()"]
    
    CheckRuntime["Check MainModule.Runtime"]
    Net1["Net_1_0 / Net_1_1 / Net_2_0"]
    Net4["Net_4_0+ → TargetFrameworkAttribute"]
    
    ParseAttr["Parse Framework & Version"]
    CheckArch["Check MainModule.Architecture<br/>& ModuleAttributes"]
    
    Result["AssemblyBuildInfo Result"]
    
    AssemblyDef --> DetermineInfo
    DetermineInfo --> CheckRuntime
    
    CheckRuntime --> Net1
    CheckRuntime --> Net4
    Net4 --> ParseAttr
    
    DetermineInfo --> CheckArch
    Net1 --> Result
    ParseAttr --> Result
    CheckArch --> Result
```

Sources: [BepInEx.Core/Bootstrap/TypeLoader.cs:17-47](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()

---

### Assembly Patching Pipeline

The `AssemblyPatcher` manages pre-load assembly modification using `Mono.Cecil`. It discovers patcher plugins implementing `BasePatcher` and executes targeted modifications before assemblies are loaded into memory. For more details on assembly resolution and helper utilities, see [Utility Systems](#5.5).

Sources: [BepInEx.Preloader.Core/Patching/AssemblyPatcher.cs:21-548]()

---

## Subsection Guide

The following child pages provide detailed coverage of specific advanced systems:

- [Preloader System](#5.1) — Details preloader initialization, platform detection, and environment setup.
- [IL2CPP Interop](#5.2) — Covers IL2CPP interop architecture, assembly generation, and managed-native bridging.
- [Memory Allocation and Hooking](#5.3) — Documents native memory allocation, hooking systems, and detour generation.
- [Console Management](#5.4) — Explains platform-specific console drivers, TTY handling, and console output redirection.
- [Utility Systems](#5.5) — Documents shared utilities including assembly resolution, hashing, topological sorting, and Cecil helpers.

---

## When to Use These Systems

- **Framework Extension Developers** must understand preloader hooks, `PlatformUtils` [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), and `AssemblyPatcher` pipelines to extend core loading mechanics.
- **Advanced Plugin Developers** utilize `TypeLoader` caching structures and utility helpers for complex assembly inspection.
- **Troubleshooters** analyze `AssemblyBuildInfo` [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]() and log outputs from `ChainloaderLogHelper` [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50]() to resolve architecture mismatches or load-order errors.

Sources: [BepInEx.Preloader.Core/PlatformUtils.cs:40-136](), [BepInEx.Preloader.Core/Logging/ChainloaderLogHelper.cs:36-50](), [BepInEx.Preloader.Core/AssemblyBuildInfo.cs:71-150]()

---

