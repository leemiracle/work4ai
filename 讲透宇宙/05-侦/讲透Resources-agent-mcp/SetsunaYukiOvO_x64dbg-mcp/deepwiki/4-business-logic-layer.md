<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 4 Business Logic Layer · fetched 2026-11-16 -->

# Business Logic Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/business/DebugController.cpp](src/business/DebugController.cpp)
- [src/core/X64DBGBridge.h](src/core/X64DBGBridge.h)

</details>



The **Business Logic Layer** serves as the core engine of the x64dbg-mcp plugin. It consists of a suite of singleton manager classes located in the `src/business/` directory. These managers abstract the low-level x64dbg SDK calls into high-level, thread-safe operations that are consumed by the [Handler Layer](#5).

By encapsulating the debugger's state and operations, this layer ensures that complex tasks—such as PE unpacking, multi-step execution, or memory searching—are decoupled from the communication and JSON-RPC parsing logic.

### Architectural Role

The Business Logic Layer sits between the raw x64dbg SDK and the MCP Handlers. It utilizes `X64DBGBridge.h` to maintain compatibility across x64 and x86 architectures while providing a consistent API to the rest of the system.

```mermaid
graph TD
    subgraph "Handler Layer"
        H["Handlers (e.g., DebugHandler)"]
    end

    subgraph "Business Logic Layer (Singletons)"
        DC["DebugController"]
        MM["MemoryManager"]
        BM["BreakpointManager"]
        DM["DumpManager"]
        TR["ThreadManager"]
        SR["SymbolResolver"]
    end

    subgraph "SDK Abstraction"
        Bridge["X64DBGBridge.h"]
        SDK["x64dbg SDK (DbgCmdExec, etc.)"]
    end

    H --> DC
    H --> MM
    H --> BM
    H --> DM
    
    DC --> Bridge
    MM --> Bridge
    BM --> Bridge
    DM --> Bridge
    Bridge --> SDK
```
Sources: [src/business/DebugController.cpp:1-23](), [src/core/X64DBGBridge.h:1-20]()

### Key Manager Components

| Manager | Responsibility | Primary SDK Interactions |
| :--- | :--- | :--- |
| `DebugController` | Execution flow (Run, Step, Pause) | `DbgCmdExec`, `DbgIsDebugging`, `DbgIsPaused` |
| `MemoryManager` | Read/Write/Search/Alloc operations | `DbgMemRead`, `DbgMemWrite`, `VirtualAllocEx` |
| `BreakpointManager` | Software, Hardware, and Memory BPs | `DbgSetBreakpoint`, `DbgSetHardwareBreakpoint` |
| `RegisterManager` | CPU state management (GPR/SSE/AVX) | `DbgGetRegDump`, `DbgSetRegister` |
| `DumpManager` | PE Reconstruction and Unpacking | `Scylla`, `DbgMemRead`, `PE File I/O` |
| `SymbolResolver` | Name-to-Address and Module info | `DbgGetSymbolAt`, `DbgGetAddrFromName` |

### Execution Control Flow

The `DebugController` is the primary interface for controlling the target process. It wraps standard commands like `run`, `sti` (Step Into), and `sto` (Step Over) while adding robust error handling and timeout-based synchronization.

```mermaid
sequenceDiagram
    participant H as DebugHandler
    participant DC as DebugController
    participant SDK as x64dbg Engine

    H->>DC: StepInto()
    DC->>SDK: DbgCmdExec("sti")
    loop WaitForPause
        DC->>SDK: DbgIsPaused()
    end
    Note over DC: sleep_for(20ms) for<br/>Register Sync
    DC->>SDK: DbgValFromString("cip")
    SDK-->>DC: Current IP
    DC-->>H: uint64_t Address
```
Sources: [src/business/DebugController.cpp:81-100](), [src/business/DebugController.cpp:183-193]()

### Detailed Subsystems

#### [Debug Control and Execution](#4.1)
The `DebugController` manages the debugger lifecycle. It provides the `GetState()` method to distinguish between `Stopped`, `Running`, and `Paused` states [src/business/DebugController.cpp:13-23](). It also implements `WaitForPause` [src/business/DebugController.cpp:195-213]() to ensure synchronous-like behavior for LLM tools that expect the debugger to be ready before returning a result.

#### [Memory, Register, and Stack Managers](#4.2)
These managers handle data retrieval and modification. The `MemoryManager` supports various encodings (Hex, Base64) for transferring binary data over JSON-RPC. The `RegisterManager` provides access to over 50 registers across different architectures.

#### [Breakpoint Manager](#4.3)
`BreakpointManager` provides a unified interface for managing `BRIDGEBP` structures [src/core/X64DBGBridge.h:214-224](). It handles software INT3 breakpoints, hardware DRx registers, and memory page protection breakpoints.

#### [Disassembly Engine and Symbol Resolver](#4.4)
The `DisassemblyEngine` uses `DbgDisasmFastAt` to populate `BASIC_INSTRUCTION_INFO` [src/core/X64DBGBridge.h:136-149](), providing mnemonics and control flow metadata (isBranch, isCall). The `SymbolResolver` maps these addresses back to human-readable labels and module exports.

#### [Thread Manager](#4.5)
The `ThreadManager` facilitates multi-threaded debugging by allowing clients to enumerate active threads and switch the execution context (active thread) before performing register or stack operations.

#### [Dump Manager and PE Unpacking](#4.6)
The most complex business logic component, `DumpManager`, handles automated unpacking. It implements heuristics for OEP (Original Entry Point) detection and orchestrates the reconstruction of PE headers and import tables (via Scylla integration) after a process has been dumped from memory.

---
Sources: [src/business/DebugController.cpp:1-216](), [src/core/X64DBGBridge.h:1-234]()

---

