<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · page 4 Support Utilities & Safety Mechanisms · fetched 2026-11-16 -->

# Support Utilities & Safety Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CommonDefines.m](CommonDefines.m)
- [CommonFunctions.m](CommonFunctions.m)

</details>



## Purpose & Scope
The support utilities and safety mechanisms in `classdump-dyld` provide the foundational checks, blocklists, macro definitions, and helper functions necessary to keep mass-dumping operations stable. When traversing the dynamic loader shared cache or inspecting arbitrary third-party and system frameworks, the tool encounters binary formats, memory constraints, and unstable Objective-C classes that can trigger segmentation faults or unhandled exceptions. This section provides a high-level overview of how `classdump-dyld` validates binaries and shields the runtime environment from crashes.

For deep technical details, see the child pages:
- [CommonFunctions: Mach-O checks, help, progress, memory guard](#4.1)
- [Forbidden Classes & Paths and Shared Defines](#4.2)

---

## 4.1. CommonFunctions: Mach-O checks, help, progress, memory guard

The codebase relies on file-level inspection routines to ensure targets are valid Mach-O executables or dynamic libraries before attempting runtime metadata extraction. Functions such as `isMachOExecutable()` and `is64BitMachO()` read file headers directly from disk [CommonFunctions.m:17-59](). Additionally, architectural queries (`arch64()`) and execution environment helpers manage memory bounds and user-facing progress reporting during heavy multi-image processing.

### Mach-O Validation & Utility Mapping

```mermaid
Title: "Mach-O Validation and Utility Flow"
graph TD
    A["FileValidation"] -->|InspectsHeader| B["isMachOExecutable"]
    A -->|VerifiesBitness| C["is64BitMachO"]
    D["ArchitectureQuery"] -->|ChecksLP64| E["arch64"]
    F["RuntimeDiagnostics"] -->|MonitorsMemory| G["print_free_memory"]
    F -->|DisplaysProgress| H["loadBar"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

For complete details on Mach-O validation, memory checks, and UI progress bars, see [CommonFunctions: Mach-O checks, help, progress, memory guard](#4.1).

Sources: `CommonFunctions.m:1-83`

---

## 4.2. Forbidden Classes & Paths and Shared Defines

To prevent crashes caused by querying classes that misbehave when accessed outside of their native execution context (such as certain UIKit extensions, WebKit components, and iWork internal style engines), `classdump-dyld` maintains dynamic blocklists. The function `generateForbiddenClassesArray` constructs this blocklist at runtime depending on the OS version and execution mode [CommonFunctions.m:94-114](). Accompanying these blocklists, `CommonDefines.m` establishes shared global variables, terminal formatting macros, and framework imports used across both the CLI tool and the injectable library [CommonDefines.m:1-36]().

### Blocklist Generation and Global State Mapping

```mermaid
Title: "Blocklist Generation and Global State Architecture"
graph TD
    A["CrashPrevention"] -->|ConstructsBlocklist| B["generateForbiddenClassesArray"]
    A -->|ExcludesPaths| C["generateForbiddenPathsArray"]
    D["GlobalExecutionState"] -->|Includes| E["CommonDefines.m"]
    E -->|TracksStructs| F["allStructsFound"]
    E -->|TracksImages| G["processedImages"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

For complete details on blocklist criteria, OS-version checks, and shared global states, see [Forbidden Classes & Paths and Shared Defines](#4.2).

Sources: `CommonFunctions.m:94-194`, `CommonDefines.m:1-37`

---

