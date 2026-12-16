<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 4 CUDA API Interception · fetched 2026-11-19 -->

# CUDA API Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [detours-sys/build.rs](detours-sys/build.rs)
- [geekbench.svg](geekbench.svg)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)
- [zluda_inject/Cargo.toml](zluda_inject/Cargo.toml)
- [zluda_inject/src/bin.rs](zluda_inject/src/bin.rs)
- [zluda_redirect/Cargo.toml](zluda_redirect/Cargo.toml)
- [zluda_redirect/src/lib.rs](zluda_redirect/src/lib.rs)
- [zluda_trace/Cargo.toml](zluda_trace/Cargo.toml)
- [zluda_trace/src/lib.rs](zluda_trace/src/lib.rs)
- [zluda_trace/src/log.rs](zluda_trace/src/log.rs)
- [zluda_trace/src/trace.rs](zluda_trace/src/trace.rs)
- [zluda_trace_common/src/lib.rs](zluda_trace_common/src/lib.rs)

</details>



This page provides an overview of ZLUDA's API interception system, which redirects CUDA API calls from applications to ZLUDA's implementations. The interception layer operates transparently at the library loading and function call level, requiring no modifications to target applications.

**Scope**: This page covers the high-level architecture of API interception, including library redirection mechanisms and the interaction between injection, redirection, and tracing components. For detailed information about specific subsystems:
- API tracing and logging infrastructure: see [API Tracing and Logging](#4.1)
- Library redirection implementation details: see [Library Redirection and Process Injection](#4.2)
- CUDA dark API handling: see [Dark API and Export Tables](#4.3)
- Type system and code generation: see [Type System and Code Generation](#4.4)

## System Architecture

ZLUDA's API interception operates through a layered architecture that intercepts library loading, redirects API calls, and optionally traces execution for debugging purposes.

Title: ZLUDA Interception Flow
```mermaid
graph TB
    subgraph "Application Process"
        [App] --> [AppLib]
        [AppLib] -- "LoadLibrary('nvcuda.dll')<br/>or dlopen('libcuda.so')" --> [Hooks]
    end
    
    subgraph "Interception Layer [zluda_redirect]"
        [Hooks] --> [Lookup]
        [Lookup] -- "DetourPaths / DllLookup" --> [ZLUDA]
    end
    
    subgraph "Optional Tracing [zluda_trace]"
        [Lookup] -. "Optional" .-> [Trace]
        [Trace] --> [GlobalState2]
        [GlobalState2] --> [FnCallLog]
        [Trace] -- "Wraps calls to" --> [ZLUDA]
    end
    
    subgraph "ZLUDA Implementation [zluda]"
        [ZLUDA] -- "nvcuda.dll / cublas.dll" --> [Backend]
    end
    
    [Hooks] -- "Recursive injection<br/>for child processes" --> [Redirect]
```

**Sources**: [zluda_redirect/src/lib.rs:1-112](), [zluda_inject/src/bin.rs:43-79](), [zluda_trace/src/lib.rs:1-165]()

## Interception Mechanisms

ZLUDA uses platform-specific mechanisms to intercept library loading and function calls:

| Platform | Mechanism | Implementation | Key Functions |
|----------|-----------|----------------|---------------|
| **Windows** | Microsoft Detours library | `zluda_redirect.dll` | `ZludaLoadLibraryA/W`, `ZludaLoadLibraryExA/W`, `ZludaCreateProcessA/W` |
| **Linux** | LD_PRELOAD / Linker API | `zluda` crate | `implemented!` macro for `no_mangle` exports |

In the core `zluda` crate, API functions are defined using macros like `implemented!` [zluda/src/lib.rs:33-48]() and `unimplemented!` [zluda/src/lib.rs:19-31](). These macros generate the actual FFI exports that an application links against.

**Sources**: [zluda/src/lib.rs:19-211](), [zluda_redirect/src/lib.rs:131-173](), [zluda_redirect/Cargo.toml:10-23]()

### Windows: Detours-Based Interception

On Windows, ZLUDA uses the Microsoft Detours library to hook system API functions. The core interception logic resides in `zluda_redirect.dll`, which is injected into the target process.

Title: Windows Injection Logic
```mermaid
graph LR
    subgraph "Process Creation [zluda_inject]"
        [main_impl] -- "detours_sys::<br/>DetourCreateProcessWithDllsW" --> [Child]
    end
    
    subgraph "DLL Injection [zluda_redirect]"
        [Child] --> [DllMain]
        [DllMain] --> [DetourAttach]
        [DetourAttach] -- "Redirects" --> [LoadLibraryW]
        [DetourAttach] -- "Redirects" --> [CreateProcessW]
    end
    
    [LoadLibraryW] -. "Now calls" .-> [ZludaLoadLibraryW]
    [CreateProcessW] -. "Now calls" .-> [ZludaCreateProcessW]
```

**Sources**: [zluda_redirect/src/lib.rs:707-736](), [zluda_inject/src/bin.rs:43-79]()

## Library Redirection Flow

When an application attempts to load a CUDA library, ZLUDA's interception layer redirects it to the corresponding ZLUDA implementation. This is managed by the `DetourPaths` structure [zluda_redirect/src/lib.rs:46-50]().

Title: DetourPaths Redirection
```mermaid
graph TB
    [App] -- "LoadLibraryW('nvcuda.dll')" --> [Hook]
    [Hook] -- "ZludaLoadLibraryW" --> [DetourPaths]
    [DetourPaths] -- "utf16_override()" --> [DllLookup]
    [DllLookup] -- "lookup_utf16()" --> [Check]
    
    [Check] -- "Library in LIBRARIES?" --> [Override]
    [Check] -- "No" --> [Original]
    [Override] -- "Returns ZLUDA path" --> [Original]
    [Original] -- "Call LoadLibraryExW" --> [HMODULE]
```

**Sources**: [zluda_redirect/src/lib.rs:46-112](), [zluda_windows/src/lib.rs:1-100]() (Note: `zluda_windows` referenced in [zluda_redirect/src/lib.rs:40]())

## Process Injection and Recursive Propagation

ZLUDA ensures that child processes spawned by the application also receive the interception layer. This is achieved by hooking process creation functions (like `CreateProcessW` [zluda_redirect/src/lib.rs:162-173]()) and injecting `zluda_redirect.dll` into child processes.

The `InjectionConfig` struct in `zluda_inject` manages the environment variables and DLL paths required for the initial launch [zluda_inject/src/bin.rs:82-86]().

| Component | Purpose | Location |
|-----------|---------|----------|
| `DetourCreateProcessWithDllsW` | Creates process with specified DLLs injected | [zluda_inject/src/bin.rs:56-71]() |
| `DetourUpdateProcessWithDll` | Injects a DLL into an existing process handle | [zluda_redirect/src/lib.rs:262-351]() |
| `DetourCopyPayloadToProcess` | Copies configuration data to child process memory | [zluda_inject/src/bin.rs:73]() |

**Sources**: [zluda_inject/src/bin.rs:43-185](), [zluda_redirect/src/lib.rs:262-351]()

## Key Components

### zluda_redirect Module
The core redirection logic is implemented in `zluda_redirect`. It maintains a list of `LIBRARIES` to intercept [zluda_redirect/src/lib.rs:40]() and uses `DllLookup` to match library names against this list [zluda_redirect/src/lib.rs:53]().

### zluda_trace Module
The `zluda_trace` module provides a wrapping layer for the CUDA Driver API. It uses a `GlobalState2` singleton to manage logging state [zluda_trace/src/lib.rs:117-126](). It also includes a `StateTracker` for recording loaded modules and kernels [zluda_trace/src/trace.rs:21-36]().

### Type Normalization
ZLUDA uses the `FromCuda` trait to convert raw FFI types into internal ZLUDA types during interception [zluda_common/src/lib.rs:94-97](). The `implemented!` macro in the main `zluda` crate uses this trait to normalize arguments before passing them to the implementation layer [zluda/src/lib.rs:43]().

**Sources**: [zluda/src/lib.rs:33-48](), [zluda_common/src/lib.rs:94-193](), [zluda_trace/src/lib.rs:143-165]()

## Integration with ZLUDA Runtime

The interception layer eventually calls into the core ZLUDA implementation. For example, `cuLaunchKernel` is explicitly redirected to the implementation in the `function` module [zluda/src/lib.rs:210]().

For details on how these intercepted calls are processed by the core runtime, see [Core Runtime Implementation](#5).

---

