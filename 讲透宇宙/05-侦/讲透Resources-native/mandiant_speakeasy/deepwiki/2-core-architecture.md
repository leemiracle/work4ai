<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/windows/kernel.py](speakeasy/windows/kernel.py)
- [speakeasy/windows/win32.py](speakeasy/windows/win32.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)

</details>



This page documents the layered architecture of Speakeasy's emulation engine, covering the inheritance hierarchy from the abstract `BinaryEmulator` base class through `WindowsEmulator` to the concrete user-mode and kernel-mode emulator implementations.

## Architecture Overview

Speakeasy employs a three-tier inheritance model to separate generic binary emulation from Windows-specific functionality and further distinguish between user-mode and kernel-mode execution contexts.

**Inheritance Hierarchy**

```mermaid
graph TB
    BinaryEmulator["BinaryEmulator<br/>(speakeasy/binemu.py)"]
    WindowsEmulator["WindowsEmulator<br/>(speakeasy/windows/winemu.py)"]
    Win32Emulator["Win32Emulator<br/>(speakeasy/windows/win32.py)"]
    WinKernelEmulator["WinKernelEmulator<br/>(speakeasy/windows/kernel.py)"]
    
    BinaryEmulator --> WindowsEmulator
    WindowsEmulator --> Win32Emulator
    WindowsEmulator --> WinKernelEmulator
    
    BinaryEmulator -.->|"inherits"| MemoryManager["MemoryManager<br/>(speakeasy/memmgr.py)"]
    BinaryEmulator -.->|"uses"| Unicorn["unicorn_eng.EmuEngine<br/>(speakeasy/engines/unicorn_eng.py)"]
    WindowsEmulator -.->|"uses"| ObjectManager["ObjectManager<br/>(speakeasy/windows/objman.py)"]
    WinKernelEmulator -.->|"inherits"| IoManager["IoManager<br/>(speakeasy/windows/ioman.py)"]
```

Sources: [speakeasy/binemu.py:30-30](), [speakeasy/windows/winemu.py:51-51](), [speakeasy/windows/win32.py:29-29](), [speakeasy/windows/kernel.py:25-25]()

## BinaryEmulator Layer

The `BinaryEmulator` class provides architecture-agnostic binary emulation capabilities. It inherits from `MemoryManager` and defines the abstract interface that all emulators must implement.

### Core Responsibilities

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| CPU Emulation | Interfaces with Unicorn engine for instruction execution | `reg_read()`, `reg_write()`, `start()`, `stop()` |
| Memory Management | Inherited from `MemoryManager` base class | `mem_read()`, `mem_write()`, `mem_map()` |
| Hook System | Multi-tier hook registration and dispatch | `set_hooks()`, `_set_emu_hooks()` |
| Disassembly | Capstone-based instruction disassembly | `disasm()`, `_cs_disasm()` |
| Profiling | Event collection infrastructure | `get_profiler()`, `get_report()` |

Sources: [speakeasy/binemu.py:30-234]()

For details, see [Binary Emulator](#2.1).

## WindowsEmulator Layer

The `WindowsEmulator` class extends `BinaryEmulator` with Windows-specific functionality while remaining agnostic to user-mode vs. kernel-mode execution.

### Manager Objects

The `WindowsEmulator` maintains several subsystem managers initialized during construction to handle OS resources:

```python
self.regman: RegistryManager = RegistryManager(self.config.registry)
self.fileman: FileManager = FileManager(config, self)
self.netman: NetworkManager = NetworkManager(config=self.config.network)
self.driveman: DriveManager = DriveManager(config=self.config.drives)
self.cryptman: CryptoManager = CryptoManager()
self.hammer: ApiHammer = ApiHammer(self)
```

Sources: [speakeasy/windows/winemu.py:139-144]()

### Bootstrap Phase System

`WindowsEmulator` implements a state machine (`BootstrapPhase`) to ensure components initialize in the correct order, such as the `ObjectManager` and GDT.

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED
    INITIALIZED --> ENGINE_API_READY: "Engine + API handlers ready"
    ENGINE_API_READY --> OBJECT_MANAGER_READY: "ObjectManager initialized"
    ENGINE_API_READY --> FULL_SETUP_READY: "Direct transition"
    OBJECT_MANAGER_READY --> FULL_SETUP_READY: "All setup complete"
    FULL_SETUP_READY --> [*]
```

Sources: [speakeasy/windows/winemu.py:44-49](), [speakeasy/windows/winemu.py:155-172]()

For details, see [Windows Emulator](#2.2).

## User-Mode Emulation (Win32Emulator)

The `Win32Emulator` specializes `WindowsEmulator` for user-mode PE files (EXE/DLL) and shellcode. It manages the lifecycle of a process, including its PEB, TEB, and heap.

### Execution Contexts

When a module is loaded, `Win32Emulator` identifies entry points (TLS callbacks, `DllMain`, `WinMain`) and queues them as `Run` objects.

```mermaid
flowchart TD
    PE["PeLoader.make_image()"] --> Load["load_image()"]
    Load --> Prep["prepare_module_for_emulation()"]
    Prep --> TLS["Queue TLS Callbacks"]
    Prep --> EP["Queue Entry Point"]
    Prep --> Exp["Queue Exports (if requested)"]
    TLS & EP & Exp --> RunQ["run_queue.append(Run)"]
```

Sources: [speakeasy/windows/win32.py:175-186](), [speakeasy/windows/win32.py:223-288]()

For details, see [User-Mode Emulation](#2.3).

## Kernel-Mode Emulation (WinKernelEmulator)

The `WinKernelEmulator` handles `.sys` driver files. It inherits from both `WindowsEmulator` and `IoManager` to handle kernel-specific structures like IRPs and Driver Objects.

### Driver Lifecycle

Drivers are initialized with a `Driver` object and their `DriverEntry` is queued for emulation.

| Feature | Description |
|---------|-------------|
| Driver Objects | Created via `create_driver_object()` |
| Pool Memory | Allocated via `pool_alloc()` (Paged/NonPaged) |
| IRQL | Managed via `get_current_irql()` and `set_current_irql()` |
| System Time | Managed via `get_system_time()` |

Sources: [speakeasy/windows/kernel.py:25-46](), [speakeasy/windows/kernel.py:68-85](), [speakeasy/windows/kernel.py:137-156]()

For details, see [Kernel-Mode Emulation](#2.4).

## Hooking and Instrumentation

Speakeasy uses a multi-tier hook system. API calls are intercepted via an "import sentinel" mechanism where IAT entries are patched with unique invalid addresses. When these addresses are accessed, an interrupt or memory fault is triggered, which the emulator catches and dispatches to the corresponding Python API handler.

```mermaid
sequenceDiagram
    participant CPU as "Unicorn Engine"
    participant Hook as "Invalid Mem Hook"
    participant Emu as "WindowsEmulator"
    participant API as "ApiHandler (e.g. Kernel32)"

    CPU->>Hook: "Execute Sentinel (e.g. 0x70001)"
    Hook->>Emu: "Lookup 0x70001 in import_table"
    Emu->>API: "Call hooked function (VirtualAlloc)"
    API-->>Emu: "Return result"
    Emu-->>CPU: "Resume at return address"
```

Sources: [speakeasy/windows/winemu.py:103-104](), [speakeasy/windows/winemu.py:824-827]()

For details, see [Hooking and Instrumentation](#2.5).

---

