<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 12 Advanced Topics and Troubleshooting · fetched 2026-11-16 -->

# Advanced Topics and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/CustomGameConfigs/Readme.md](assets/CustomGameConfigs/Readme.md)
- [docs/custom-game-configs.md](docs/custom-game-configs.md)
- [docs/guides/fixing-compatibility-problems-advanced.md](docs/guides/fixing-compatibility-problems-advanced.md)
- [docs/guides/fixing-compatibility-problems.md](docs/guides/fixing-compatibility-problems.md)
- [docs/guides/generating-uht-compatible-headers.md](docs/guides/generating-uht-compatible-headers.md)
- [docs/lua-api/classes/ftext.md](docs/lua-api/classes/ftext.md)
- [docs/lua-api/examples.md](docs/lua-api/examples.md)
- [docs/lua-api/global-functions/ftext.md](docs/lua-api/global-functions/ftext.md)
- [docs/lua-api/global-functions/notifyonnewobject.md](docs/lua-api/global-functions/notifyonnewobject.md)

</details>



## Purpose and Scope

This section covers advanced usage scenarios, diagnostic techniques, and solutions for common problems encountered when working with UE4SS. It addresses compatibility issues across different Unreal Engine versions, custom game configurations, pattern scanning failures, performance optimization, and build-related problems.

For basic installation instructions, see [Installation and Quick Start](#2). For creating mods, see [Lua Modding System](#5.1) or [C++ Modding System](#5.2). For debugging your mods, see [Development and Debugging Tools](#6).

Sources: [docs/guides/fixing-compatibility-problems.md:1-23](), [assets/CustomGameConfigs/ReadMe.md:1-4]()

---

## Common Troubleshooting Workflow

When UE4SS fails to work correctly with a game, follow this diagnostic approach to isolate the issue:

```mermaid
flowchart TD
    Start["UE4SSProgram Initialization"]
    CheckLog["Check UE4SS.log in working directory"]
    
    AOBFail{"Log shows<br/>AOB scan failure?"}
    CacheFail{"Log shows<br/>cache issues?"}
    GUIFail{"GUI window<br/>blank/white?"}
    CrashStart{"Crashes on<br/>startup?"}
    
    FixAOB["See Fixing Compatibility Problems (#12.1)"]
    FixCache["Set UseCache = 0 or InvalidateCacheIfDLLDiffers = 1"]
    FixGUI["Set GraphicsAPI = dx11 in UE4SS-settings.ini"]
    FixCache2["Set bUseUObjectArrayCache = false in UE4SS-settings.ini"]
    
    CheckGameConfig{"Game has<br/>custom config?"}
    UseGameConfig["Copy custom config from assets/CustomGameConfigs/"]
    
    Start --> CheckLog
    CheckLog --> AOBFail
    AOBFail -->|Yes| FixAOB
    AOBFail -->|No| CacheFail
    CacheFail -->|Yes| FixCache
    CacheFail -->|No| GUIFail
    GUIFail -->|Yes| FixGUI
    GUIFail -->|No| CrashStart
    CrashStart -->|Yes| FixCache2
    CrashStart -->|No| CheckGameConfig
    CheckGameConfig -->|Yes| UseGameConfig
```

Sources: [assets/CustomGameConfigs/Star Wars Jedi Survivor/UE4SS-settings.ini:34-58](), [docs/guides/fixing-compatibility-problems.md:27-35]()

---

## Fixing Compatibility Problems

If a game is not supported out-of-the-box, it usually results from missing Array of Bytes (AOB) signatures or engine modifications. Users can provide custom signatures via Lua scripts in the `UE4SS_Signatures` directory, implementing `Register` and `OnMatchFound` functions.

For details, see [Fixing Compatibility Problems](#12.1).

Sources: [docs/guides/fixing-compatibility-problems.md:25-55]()

---

## Advanced AOB and Pattern Matching Techniques

The internal pattern scanner uses advanced matching via patternsleuth to locate engine symbols at runtime. When standard signatures fail due to compiler optimizations or custom engine builds, custom AOB patterns and helper utilities like `DerefToInt32` or `LoadExport` can be employed within Lua signature files.

For details, see [Advanced AOB and Pattern Matching Techniques](#12.2).

Sources: [docs/guides/fixing-compatibility-problems.md:100-116](), [docs/guides/fixing-compatibility-problems-advanced.md:21-35]()

---

## Unreal Engine Version Compatibility Guide

UE4SS maintains compatibility across a wide range of Unreal Engine versions (from 4.12 up to 5.8). Differences in internal object structures, VTable layouts, and property flags are handled through version-specific layouts and the UVTD (Unreal VTable Dumper) pipeline.

For details, see [Unreal Engine Version Compatibility Guide](#12.3).

Sources: [docs/guides/generating-uht-compatible-headers.md:3-5](), [docs/custom-game-configs.md:6-8]()

---

## Custom Game Configurations

Certain titles alter the Unreal Engine runtime in ways that prevent standard initialization. Game-specific configurations located in `assets/CustomGameConfigs` provide targeted settings overrides, signature Lua files, and layout INIs for memory offsets.

For details, see [Custom Game Configurations](#12.4).

Sources: [assets/CustomGameConfigs/ReadMe.md:1-4](), [docs/custom-game-configs.md:6-21]()

---

## Performance Optimization and Profiling

Mod performance can be impacted by inefficient object iteration, frequent hooking, or excessive asset loading. UE4SS provides configuration safeguards such as `MaxMemoryUsageDuringAssetLoading` and integrations with profiling tools like Tracy and Superluminal to diagnose bottlenecks.

For details, see [Performance Optimization and Profiling](#12.5).

Sources: [docs/lua-api/global-functions/notifyonnewobject.md:47-50]()

---

