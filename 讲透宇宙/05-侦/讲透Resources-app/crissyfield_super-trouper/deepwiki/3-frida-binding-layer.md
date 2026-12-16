<!-- source: DeepWiki mcp.deepwiki.com · repo crissyfield/super-trouper · page 3 Frida Binding Layer · fetched 2026-11-16 -->

# Frida Binding Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/frida/device_type.go](internal/frida/device_type.go)
- [internal/frida/export.go](internal/frida/export.go)
- [internal/frida/library.go](internal/frida/library.go)
- [internal/frida/manager.go](internal/frida/manager.go)

</details>



The `internal/frida` package provides a CGO wrapper around the Frida Core DevKit, enabling Super Trouper to interact with Frida's powerful dynamic instrumentation capabilities. This layer is responsible for managing the lifecycle of Frida resources, from device enumeration and process attachment to script compilation and execution. It bridges the Go application logic with the underlying C-based Frida library.

This page offers a high-level overview of the `internal/frida` package's structure and its key components. For detailed information on each sub-topic, refer to the linked child pages.

## Manager & Library Lifecycle

The `Manager` struct [internal/frida/manager.go:28-38]() is the central entry point for interacting with the Frida binding layer. It owns a native Frida device manager (`*C.FridaDeviceManager`) and manages the lifecycle of various Frida-related subsystems, such as the package manager, compiler, and pattern compiler. The `Manager` handles the initialization and deinitialization of the underlying Frida library, ensuring that resources are properly acquired and released. It also tracks active `Device` instances created through it.

For details on how the `Manager` is initialized, how it enumerates devices, handles remote devices, resolves the workspace root, and manages lazy subsystems and reference-counted library initialization, see [Manager & Library Lifecycle](#3.1).

Sources:
- [internal/frida/manager.go:28-38]()
- [internal/frida/manager.go:49-81]()
- [internal/frida/manager.go:83-141]()
- [internal/frida/library.go:23-35]()
- [internal/frida/library.go:37-48]()

## Devices, Processes & Applications

The Frida binding layer provides abstractions for interacting with Frida devices, processes, and applications. A `Device` wrapper encapsulates a native Frida device, allowing Super Trouper to query its parameters, attach to processes, and spawn, resume, or kill applications. It also supports enumerating processes and querying application details.

For a comprehensive understanding of the `Device` wrapper, including its parameters, methods for attaching to processes, spawning/resuming/killing applications, and how it handles process enumeration and application queries, see [Devices, Processes & Applications](#3.2).

Sources:
- [internal/frida/device_type.go:8-24]()
- [internal/frida/device_type.go:27-38]()
- [internal/frida/device_type.go:41-55]()

## Sessions, Scripts & Messaging

This section covers the core interaction with Frida's instrumentation capabilities: sessions and scripts. A `Session` wrapper represents an active Frida session on a target process, allowing scripts to be loaded and executed. The binding layer manages the lifecycle of these scripts, including message buffering and snapshot transport. It also defines how messages are exchanged between the injected script and the Go application.

For an in-depth look at the `Session` wrapper, the script lifecycle, message buffering, snapshot transport mechanisms, and the various script runtimes supported, see [Sessions, Scripts & Messaging](#3.3).

Sources:
- [internal/frida/export.go:18-34]()

## Persistent Evaluator

The `Persistent Evaluator` provides a Go API for executing JavaScript code within a Frida session. It leverages an embedded `evaluator.ts` script to handle requests and responses, enabling dynamic evaluation and memory manipulation (read/write operations). This component is crucial for agents that need to interact with the target process's memory or execute arbitrary JavaScript logic.

For details on the `Evaluator` Go API, the wire format for requests and responses, and how `eval`, memory read, and memory write operations are performed, see [Persistent Evaluator](#3.4).

## Compiler, Builds & Package Manager

The Frida binding layer integrates with `frida-compile` to build and manage Frida scripts. It includes a `Compiler` struct [internal/frida/manager.go:36]() responsible for compiling JavaScript and TypeScript sources into Frida-compatible scripts. The `PackageManager` [internal/frida/manager.go:35]() handles workspace npm package management and synchronization, ensuring that all necessary dependencies are available for script compilation.

For more information on `frida-compile` integration, the `BuildScript` process, and how workspace npm packages are managed and synchronized, see [Compiler, Builds & Package Manager](#3.5).

Sources:
- [internal/frida/manager.go:35]()
- [internal/frida/manager.go:36]()
- [internal/frida/manager.go:174-194]()
- [internal/frida/manager.go:197-219]()

## Pattern Compiler & Modules

This component focuses on the compilation and management of Hexpat/pat patterns, which are used for memory scanning and pattern matching. The `PatternCompiler` [internal/frida/manager.go:37]() handles the compilation of these patterns, and the binding layer manages the lifecycle and locking rules for pattern modules, including target ABI selection.

For a detailed explanation of Hexpat/pat compilation, target ABI selection, and the lifecycle and locking rules for pattern modules, see [Pattern Compiler & Modules](#3.6).

Sources:
- [internal/frida/manager.go:37]()
- [internal/frida/manager.go:221-238]()

## CGO Utilities & Conventions

The `internal/frida` package relies heavily on CGO for interoperability with the Frida Core library. This section outlines common utilities and conventions used for CGO interactions, such as `newCancellable` for context cancellation, `consumeGError` for error handling, and `GVariant` conversion for data exchange. It also details memory management and ownership rules crucial for safe C interop.

For a deeper dive into `newCancellable`, `consumeGError`, `GVariant` conversion, and the memory/ownership rules for C interop, see [CGO Utilities & Conventions](#3.7).

Sources:
- [internal/frida/manager.go:123]()
- [internal/frida/manager.go:128]()

## Frida Binding Layer Architecture

The following diagram illustrates the high-level architecture of the Frida Binding Layer and its key components.

```mermaid
graph TD
    subgraph "Super Trouper Application"
        A[Go Application Logic] --> B(internal/frida.Manager)
    end

    subgraph "internal/frida Package"
        B --> C{Frida Core DevKit}
        B --> D(internal/frida.Device)
        B --> E(internal/frida.PackageManager)
        B --> F(internal/frida.Compiler)
        B --> G(internal/frida.PatternCompiler)
        D --> H(internal/frida.Session)
        H --> I(internal/frida.Script)
        I --> J(internal/frida.Evaluator)
    end

    subgraph "Frida Core DevKit (C Library)"
        C --> K[frida_device_manager_new]
        C --> L[frida_device_manager_close_sync]
        C --> M[frida_init]
        C --> N[frida_deinit]
        C --> O[frida_version_string]
        C --> P[frida_device_type_local]
        C --> Q[frida_script_message_handler]
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [internal/frida/manager.go:28-38]()
- [internal/frida/manager.go:49-81]()
- [internal/frida/manager.go:83-141]()
- [internal/frida/library.go:19-20]()
- [internal/frida/library.go:29-32]()
- [internal/frida/library.go:44-47]()
- [internal/frida/device_type.go:28-30]()
- [internal/frida/export.go:18-34]()

## Manager Subsystem Initialization

This diagram illustrates how the `Manager` lazily initializes its various subsystems (PackageManager, Compiler, PatternCompiler) upon their first request.

```mermaid
graph TD
    A[NewManager()] --> B{Manager.manager initialized}
    B --> C{Manager.closed = false}

    subgraph "Lazy Initialization"
        C --> D{Manager.PackageManager() called}
        D -- "if Manager.packageManager == nil" --> E[newPackageManager()]
        E --> F[Manager.packageManager = packages]

        C --> G{Manager.Compiler() called}
        G -- "if Manager.compiler == nil" --> H[newCompiler()]
        H --> I[Manager.compiler = compiler]

        C --> J{Manager.PatternCompiler() called}
        J -- "if Manager.patternCompiler == nil" --> K[newPatternCompiler()]
        K --> L[Manager.patternCompiler = compiler]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [internal/frida/manager.go:174-194]()
- [internal/frida/manager.go:197-219]()
- [internal/frida/manager.go:221-238]()
- [internal/frida/manager.go:29-30]()
- [internal/frida/manager.go:51-53]()

---

