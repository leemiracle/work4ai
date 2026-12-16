<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/profiler_events.py](speakeasy/profiler_events.py)
- [speakeasy/report.py](speakeasy/report.py)
- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [speakeasy/winenv/api/usermode/kernel32.py](speakeasy/winenv/api/usermode/kernel32.py)
- [tests/test_error_context.py](tests/test_error_context.py)
- [tests/test_profiler_artifacts.py](tests/test_profiler_artifacts.py)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Speakeasy malware emulation framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Concepts

### BinaryEmulator
The abstract base class for all emulators in Speakeasy. It manages the underlying CPU emulation engine (Unicorn), memory management via `MemoryManager`, and the event profiling system.
*   **Implementation**: [speakeasy/binemu.py:30-38]()
*   **Key Function**: `start` begins the emulation loop and sets up instruction-level hooks. [speakeasy/binemu.py:158-173]()

### WindowsEmulator
A specialized subclass of `BinaryEmulator` that provides common Windows-specific functionality shared between user-mode and kernel-mode emulation. It initializes core OS managers like the `ObjectManager`, `RegistryManager`, and `FileManager`.
*   **Implementation**: [speakeasy/windows/winemu.py:51-146]()
*   **Bootstrap Phases**: Tracks the initialization state of the OS environment. [speakeasy/windows/winemu.py:44-49]()

### Run
The basic unit of execution within the emulator. A "run" can represent a thread, a callback, an exported function, or a child process. Each run tracks its own instruction count, API calls, and memory access patterns.
*   **Implementation**: [speakeasy/profiler.py:91-124]()

---

## Architecture and Implementation Diagrams

### Emulation Layer Hierarchy
The following diagram illustrates the relationship between the base emulation classes and the OS-specific implementations.

```mermaid
graph TD
    subgraph "Base Classes"
        A["BinaryEmulator (speakeasy/binemu.py)"] --> B["MemoryManager (speakeasy/memmgr.py)"]
        A --> C["Profiler (speakeasy/profiler.py)"]
    end

    subgraph "Windows Subsystem"
        D["WindowsEmulator (speakeasy/windows/winemu.py)"] -- "Inherits" --> A
        D --> E["ObjectManager (speakeasy/windows/objman.py)"]
        D --> F["FileManager (speakeasy/windows/fileman.py)"]
        D --> G["RegistryManager (speakeasy/windows/regman.py)"]
    end

    subgraph "Specialized Emulators"
        H["Win32Emulator"] -- "Inherits" --> D
        I["WinKernelEmulator"] -- "Inherits" --> D
    end
```
**Sources**: [speakeasy/binemu.py:30-38](), [speakeasy/windows/winemu.py:51-146](), [speakeasy/windows/objman.py:1-12]()

### API Hooking Data Flow
This diagram shows how a call from the emulated binary is intercepted and routed to a Python-based API handler.

```mermaid
sequenceDiagram
    participant B as "Emulated Binary"
    participant S as "Import Sentinel (winemu.IMPORT_HOOK_ADDR)"
    participant E as "WindowsEmulator (speakeasy/windows/winemu.py)"
    participant H as "ApiHandler (speakeasy/winenv/api/api.py)"
    participant K as "Kernel32 (speakeasy/winenv/api/usermode/kernel32.py)"

    B->>S: Call imported function (e.g. CreateFileW)
    S->>E: Trigger code hook
    E->>H: Lookup handler for sentinel address
    H->>K: Invoke @apihook decorated function
    K-->>E: Return status/handle
    E-->>B: Resume execution with return value
```
**Sources**: [speakeasy/windows/winemu.py:103-104](), [speakeasy/winenv/api/api.py:18-46](), [speakeasy/winenv/api/usermode/kernel32.py:47-58]()

---

## Technical Terms and Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ApiHandler** | Base class for implementing exported functions from DLLs or the kernel. | [speakeasy/winenv/api/api.py:18]() |
| **apihook** | A decorator used to register a Python method as an emulated API handler. | [speakeasy/winenv/api/api.py:25-34]() |
| **impdata** | A decorator used to define emulated global data exports (e.g., `KeTickCount`). | [speakeasy/winenv/api/api.py:36-45]() |
| **ObjectManager** | Manages Windows kernel objects (handles, IDs, and reference counts). | [speakeasy/windows/objman.py:73-127]() |
| **ArtifactStore** | A storage system for binary data (dropped files, memory writes) collected during emulation. | [speakeasy/profiler.py:151]() |
| **Sentinel** | A dummy address placed in the IAT to trigger a hook when called. | [speakeasy/windows/winemu.py:104]() |
| **BootstrapPhase** | Enum tracking the OS initialization state (e.g., `ENGINE_API_READY`). | [speakeasy/windows/winemu.py:44-49]() |
| **EmuStruct** | Base class for Python representations of C structures used in memory. | [speakeasy/winenv/api/api.py:11]() |

---

## Subsystem Definitions

### Object Manager (ObjMan)
The `ObjectManager` is responsible for tracking `KernelObject` instances. Each object is assigned a unique handle and ID.
*   **KernelObject**: The base class for objects like `Driver`, `Device`, and `File`. [speakeasy/windows/objman.py:73-81]()
*   **Handle Allocation**: Handles are incremented by 4, starting at `0x220`. [speakeasy/windows/objman.py:78]()

### Profiler and Reporting
The `Profiler` collects `Event` objects during execution and aggregates them into a final `Report`.
*   **TracePosition**: Metadata identifying the `tick` (instruction count), `tid`, `pid`, and `pc` for every event. [speakeasy/profiler_events.py:41-75]()
*   **ErrorInfo**: Captures fault context including register state and stack traces when emulation fails. [speakeasy/report.py:133-212]()
*   **Memory Mapping Tags**: Speakeasy uses string tags (e.g., `emu.process_heap`) to identify the purpose of memory regions. [speakeasy/winenv/api/usermode/kernel32.py:132]()

### API Emulation
API handlers translate Windows-specific types to Speakeasy's internal representations.
*   **Calling Conventions**: Handlers specify conventions like `CALL_CONV_STDCALL` or `CALL_CONV_FASTCALL`. [speakeasy/winenv/api/api.py:26]()
*   **Permission Mapping**: Functions like `win_perms_to_emu_perms` convert Windows `PAGE_` constants to internal `PERM_MEM_` flags. [speakeasy/winenv/api/usermode/kernel32.py:137-154]()

**Sources**: 
- [speakeasy/windows/winemu.py:44-146]()
- [speakeasy/windows/objman.py:73-127]()
- [speakeasy/profiler.py:91-188]()
- [speakeasy/profiler_events.py:41-125]()
- [speakeasy/report.py:133-212]()
- [speakeasy/winenv/api/api.py:18-100]()
- [speakeasy/winenv/api/usermode/kernel32.py:47-154]()