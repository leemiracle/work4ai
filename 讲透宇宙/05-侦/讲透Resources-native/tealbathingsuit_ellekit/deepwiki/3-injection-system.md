<!-- source: DeepWiki mcp.deepwiki.com · repo tealbathingsuit/ellekit · page 3 Injection System · fetched 2026-11-16 -->

# Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ellekitc/ellekitc.c](ellekitc/ellekitc.c)
- [ellekitc/include/ellekit.h](ellekitc/include/ellekit.h)
- [injector/injector.c](injector/injector.c)
- [launchd/Implementations.swift](launchd/Implementations.swift)
- [launchd/Rebinds.swift](launchd/Rebinds.swift)
- [launchd/entry.swift](launchd/entry.swift)

</details>



The Injection System is the core component of ElleKit responsible for dynamically loading tweak code into target processes. It works by intercepting process creation, filtering target processes based on bundle identifiers or executable names, and injecting the appropriate dylibs. This page describes the architecture and implementation of the injection system.

For information about the function hooking mechanisms used to modify behavior after injection, see [Function Hooking System](#2.1).

## Architecture Overview

The ElleKit injection system consists of multiple components working together to inject code into processes at launch time. The system is designed to be compatible with both rootful and rootless jailbreak environments, as well as supporting both iOS and macOS platforms.

```mermaid
graph TD
    subgraph "Process Creation"
        A["launchd"] --> |"creates"| B["New Process"]
    end
    
    subgraph "Injection System"
        C["pspawn.dylib"] --> |"hooks into"| A
        C --> |"intercepts"| B
        C --> |"determines injection"| D["Check bundle ID/executable"]
        D --> |"if matched"| E["libinjector.dylib"]
        E --> |"loads"| F["Tweak dylibs"]
        F --> |"modify"| B
    end
    
    subgraph "Safe Mode Protection"
        G["Safe Mode Check"] --> |"if enabled"| H["Skip injection"]
        G --> |"if disabled"| D
    end
```

Sources: [launchd/Implementations.swift:50-248](), [injector/injector.c:236-305](), [launchd/entry.swift:47-60]()

## Injection Flow

The injection process follows a specific sequence of events from process creation to tweak loading:

```mermaid
sequenceDiagram
    participant launchd as "launchd"
    participant pspawn as "pspawn.dylib"
    participant process as "Target Process"
    participant injector as "libinjector.dylib"
    participant tweaks as "Tweak dylibs"
    
    launchd->>+pspawn: posix_spawn/posix_spawnp call
    pspawn->>pspawn: Identify process path
    pspawn->>pspawn: Check blacklist
    pspawn->>pspawn: Check safe mode
    
    alt Process should be injected
        pspawn->>process: Add DYLD_INSERT_LIBRARIES environment
        pspawn->>process: Add sandbox extension
        process->>+injector: Load at process start
        injector->>injector: Check filters (bundle/executable)
        injector->>+tweaks: Load matching tweaks
        tweaks->>process: Modify behavior
    else Process blacklisted or safe mode
        pspawn->>process: Launch without injection
    end
    
    pspawn->>-launchd: Return from spawn
```

Sources: [launchd/Implementations.swift:50-248](), [injector/injector.c:307-345]()

## Key Components

### pspawn.dylib

The pspawn.dylib component serves as the entry point for the injection system by hooking into the launchd process and intercepting all process creation calls.

#### Function Hooking

pspawn.dylib hooks two key system functions:
- `posix_spawn`
- `posix_spawnp`

Both hooks redirect to the `spawn_replacement` function which implements the process interception and injection logic.

```mermaid
graph LR
    A["System posix_spawn calls"] --> B["Rebinds"]
    B --> C["spawn_replacement function"]
    C --> D["Process filtering"]
    D --> E["DYLD_INSERT_LIBRARIES injection"]
    E --> F["Original posix_spawn"]
```

Sources: [launchd/Rebinds.swift:11-87](), [launchd/Implementations.swift:50-69]()

#### Process Filtering

The injection system uses several criteria to determine whether a process should receive tweak injection:

1. Blacklist check - certain system processes are excluded from injection:
   - BlastDoor
   - mobile_assertion_agent
   - watchdog
   - webkit
   - jailbreakd
   - loader
   - GSSCred
   - Certain XPC services (especially on iOS 16+)

2. Safe mode check - if safe mode is enabled (`/var/mobile/.eksafemode` exists), regular tweaks are not injected.

Sources: [launchd/Implementations.swift:74-101](), [launchd/Implementations.swift:138-146]()

### libinjector.dylib

The libinjector.dylib component is responsible for the actual loading of tweak dylibs into the target process.

#### Tweak Loading Process

1. On library initialization, libinjector checks if safe mode is enabled
2. It scans the tweak directory for dylib files (location varies by platform and jailbreak type)
3. For each dylib, it checks if it should be loaded based on filter criteria
4. Loads tweak manager dylibs first (marked with `IsTweakManager` in their plists)
5. Then loads remaining dylib files that match the process

```mermaid
graph TD
    A["injector_init constructor"] --> B["Check safe mode"]
    B --> C["Scan tweak directory"]
    C --> D["For each dylib"]
    D --> E["Check filter criteria"]
    E --> F["Should inject?"]
    F --> |"Yes - Is TweakManager?"| G["Store for loading first"]
    F --> |"Yes - Regular tweak"| H["Load tweak dylib"]
    H --> I["Apply hooks to process"]
```

Sources: [injector/injector.c:238-305](), [injector/injector.c:307-345]()

#### Filter Criteria

libinjector uses several filter mechanisms to determine which tweaks should be loaded into a process:

1. **Bundle Filter**: Matches the process's bundle identifier against the tweak's `Filter > Bundles` array
2. **Class Filter**: Checks if any of the classes specified in `Filter > Classes` exist in the process
3. **Executable Filter**: Matches the process's executable name against the tweak's `Filter > Executables` array
4. **CoreFoundationVersion Filter**: Ensures the tweak is compatible with the current iOS/macOS version

Sources: [injector/injector.c:66-234]()

### Injection Mechanism

The actual injection occurs through the `DYLD_INSERT_LIBRARIES` environment variable, which is modified before the target process is launched:

```mermaid
graph TD
    A["spawn_replacement function"] --> B["Prepare environment"]
    B --> C["Check if process should be injected"]
    C --> |"Yes"| D["Add DYLD_INSERT_LIBRARIES=libinjector.dylib"]
    D --> E["Add sandbox extension"]
    E --> F["Launch process with modified environment"]
    F --> G["Dynamic linker loads injector"]
    G --> H["Injector loads tweaks"]
```

Sources: [launchd/Implementations.swift:110-122](), [launchd/Implementations.swift:147-248]()

## Platform-Specific Considerations

### Rootful vs. Rootless

The injection system supports both traditional (rootful) and modern (rootless) jailbreak environments:

| Environment | Tweak Directory | Path Detection |
|-------------|----------------|----------------|
| Rootful | `/usr/lib/TweakInject/` | Checks file existence at `/usr/lib/ellekit/pspawn.dylib` |
| Rootless | `/var/jb/usr/lib/TweakInject/` | Uses resolved symlink path |

Sources: [injector/injector.c:29-36](), [launchd/entry.swift:8-32]()

### iOS vs. macOS

The injection system has specific adaptations for each platform:

| Platform | Differences |
|----------|-------------|
| iOS | Uses both rootful and rootless paths, handles SpringBoard specially |
| macOS | Uses `/Library/TweakInject/` directory, has different bundle detection logic |

Special handling exists for SpringBoard on iOS, which serves as a trigger for tweak refreshing and safe mode toggling.

Sources: [launchd/Implementations.swift:124-127](), [launchd/Implementations.swift:169-243]()

## Safety Features

The injection system includes several safety measures:

1. **Safe Mode**: When enabled, regular tweaks are not loaded, only the safety module
2. **SpringBoard Crash Protection**: If SpringBoard fails to launch, safe mode is automatically enabled
3. **Process Blacklisting**: Critical system processes are excluded from injection
4. **Sandbox Extension**: Creates extensions to allow access to the tweak directory

Sources: [launchd/Implementations.swift:108-109](), [launchd/Implementations.swift:323-326](), [injector/injector.c:307-316]()

## Sandbox Extensions

To allow processes to access files outside their sandbox, the injection system creates and adds sandbox extensions:

```mermaid
graph LR
    A["spawn_replacement"] --> B["Create sandbox extension"]
    B --> C["Add extension to environment"]
    C --> D["Process consumes extension"]
    D --> E["Process can access restricted paths"]
```

On iOS, a read-only extension is created for `/var/jb`, while on macOS, a read-write extension is created for `/Library/TweakInject`.

Sources: [launchd/Implementations.swift:249-266](), [injector/injector.c:339-342]()

## Summary

The Injection System forms the foundation of ElleKit's tweak functionality by providing the mechanism to inject code into target processes. It uses low-level system function hooking to intercept process creation, applies sophisticated filtering to determine which processes should receive which tweaks, and includes safety measures to prevent system instability. The system is designed to be compatible with different jailbreak environments and platforms, making it a versatile solution for dynamic code injection.

---

