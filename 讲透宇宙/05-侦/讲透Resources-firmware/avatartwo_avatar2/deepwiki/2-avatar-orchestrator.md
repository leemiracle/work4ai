<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 2 Avatar Orchestrator · fetched 2026-11-16 -->

# Avatar Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/avatar2.py](avatar2/avatar2.py)

</details>



The `Avatar` class, defined in `avatar2/avatar2.py`, is the central orchestrator of the avatar² framework. It functions as a specialized `Thread` that manages the lifecycle of multiple execution targets, coordinates memory layouts, handles inter-target messaging, and facilitates state transfers. By acting as the glue between diverse backends (like QEMU, GDB, or OpenOCD), the `Avatar` object provides a unified interface for complex security analyses and firmware emulation.

### Core Lifecycle and Management

The `Avatar` object manages the global state of an analysis session. Upon initialization, it sets up an output directory for logs and configuration files, initializes the target architecture, and starts the internal message processing loops.

| Feature | Description | Code Entity |
| --- | --- | --- |
| **Initialization** | Sets up architecture, logging, and message queues. | `Avatar.__init__` [avatar2/avatar2.py:38-107]() |
| **Target Registration** | Instantiates and tracks backend targets. | `Avatar.add_target` [avatar2/avatar2.py:198-212]() |
| **Plugin Loading** | Dynamically extends Avatar functionality. | `Avatar.load_plugin` [avatar2/avatar2.py:186-195]() |
| **Shutdown** | Gracefully exits targets and peripheral threads. | `Avatar.shutdown` [avatar2/avatar2.py:168-180]() |

**Orchestrator Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Avatar Object"]
        B["Target Backends"]
        C["Plugins"]
    end

    subgraph "Code Entity Space"
        A_code["class Avatar (avatar2/avatar2.py)"]
        B_code["class Target (avatar2/targets/target.py)"]
        C_code["load_plugin() (avatar2/avatar2.py)"]
        
        A_code -- "manages" --> B_code
        A_code -- "extends via" --> C_code
        
        T1["QemuTarget"]
        T2["GDBTarget"]
        B_code -- "Inherited by" --> T1
        B_code -- "Inherited by" --> T2
    end
```
Sources: [avatar2/avatar2.py:28-107](), [avatar2/avatar2.py:186-212]()

### Memory Layout and Forwarding

Avatar² uses an `IntervalTree` to manage the memory map across all targets. This allows the orchestrator to route memory accesses between targets—for example, directing a QEMU memory access to a hardware target via GDB.

*   **Memory Ranges**: Defined via `MemoryRange` objects, which specify start, end, and permissions.
*   **Forwarding**: Memory ranges can be "forwarded" to specific targets or "emulated" via Python-based peripherals.
*   **Conflicts**: The orchestrator handles range splitting and overlapping via the `intervaltree` library.

For a deep dive into range types and the emulation keyword, see **[Memory Management (#2.1)]**.

Sources: [avatar2/avatar2.py:57](), [avatar2/avatar2.py:214-232]()

### Messaging and Event Handling

The orchestrator utilizes a dual-queue system to handle asynchronous events from targets (e.g., breakpoints, memory reads).

1.  **Fast Queue**: Processed by `AvatarFastQueueProcessor` for time-critical requests like remote memory access.
2.  **Standard Queue**: Handles status updates and breakpoint hits.
3.  **Watchmen**: A sophisticated hook system that allows users to register callbacks (`add_watchman`) on specific events like `TargetState.STOPPED`.

**Message Flow Architecture**
```mermaid
graph LR
    subgraph "Targets"
        Q["QemuTarget"]
        G["GDBTarget"]
    end

    subgraph "Avatar Orchestrator"
        FQ["fast_queue (avatar2/avatar2.py:97)"]
        SQ["queue (avatar2/avatar2.py:96)"]
        WM["Watchmen (avatar2/watchmen.py)"]
    end

    Q -- "RemoteMemoryReadMessage" --> FQ
    G -- "BreakpointHitMessage" --> SQ
    SQ -- "Triggers" --> WM
```

For details on message types and the hook system, see **[Watchmen & Messaging System (#2.2)]**.

Sources: [avatar2/avatar2.py:95-105](), [avatar2/avatar2.py:52]()

### State Transfer and Orchestration

The `Avatar` class provides high-level methods to synchronize state between disparate targets. This is critical when switching execution from a hardware debugger to an emulator.

*   **`transfer_state`**: Copies register values and memory contents from a source target to a destination target.
*   **Transitions**: Managed by the `Orchestrator` plugin, allowing for automated execution flows (e.g., "Run on Hardware until Address X, then transfer to QEMU").

For details on automated flows, see **[State Transfer & Orchestration Plugin (#2.3)]**.

Sources: [avatar2/avatar2.py:246-267]()

### Configuration Persistence

Avatar² can persist the state of the orchestrator, including all registered targets and memory mappings, to a JSON configuration file.

*   **`generate_config()`**: Serializes the current `cpu_model`, `memory_mapping`, and `targets` into a dictionary [avatar2/avatar2.py:143-159]().
*   **`save_config()`**: Writes the serialized configuration to `conf.json` in the output directory [avatar2/avatar2.py:161-166]().
*   **`load_config()`**: Reconstructs the Avatar environment from a saved file, automatically re-instantiating target backends and memory ranges [avatar2/avatar2.py:109-141]().

Sources: [avatar2/avatar2.py:109-166]()

---

