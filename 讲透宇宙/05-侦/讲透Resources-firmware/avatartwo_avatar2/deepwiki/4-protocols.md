<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 4 Protocols · fetched 2026-11-16 -->

# Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/protocols/__init__.py](avatar2/protocols/__init__.py)
- [avatar2/targets/target.py](avatar2/targets/target.py)

</details>



The protocol layer in avatar² acts as the abstraction bridge between high-level target actions (like stepping execution or reading memory) and the specific machine interfaces provided by various backends (such as GDB, OpenOCD, or QEMU). Protocols implement standardized interfaces for memory, register, and execution control, allowing the `Target` class to remain backend-agnostic.

### Protocol Abstraction Model

Every `Target` maintains a `TargetProtocolStore` [avatar2/targets/target.py:133-143](), which categorizes protocols into three primary functional areas:
1.  **Memory**: Handles `read_memory` and `write_memory` operations.
2.  **Registers**: Handles `read_register` and `write_register` operations.
3.  **Execution**: Manages the lifecycle and state of the target (e.g., `run`, `stop`, `step`).

Targets use the `action_valid_decorator_factory` [avatar2/targets/target.py:13-39]() to ensure that a protocol is both defined and in a valid state (e.g., `STOPPED` for register reads) before attempting an operation.

#### Protocol Lifecycle and Code Entities

The following diagram illustrates how the `Target` interacts with the `TargetProtocolStore` to dispatch commands to specific protocol implementations.

**Diagram: Protocol Dispatch Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User calls target.read_register()"]
        StateCheck["Verify Target is STOPPED"]
        ProtocolLookup["Retrieve Protocol Instance"]
    end

    subgraph "Code Entity Space"
        Target["Target Class [avatar2/targets/target.py:193]"]
        TPS["TargetProtocolStore [avatar2/targets/target.py:133]"]
        AVD["action_valid_decorator_factory [avatar2/targets/target.py:13]"]
        ConcreteProt["Concrete Protocol (e.g., GDBProtocol)"]
        
        Target -- "uses" --> AVD
        AVD -- "checks" --> TPS
        TPS -- "holds" --> ConcreteProt
    end

    UserAction --> Target
    Target --> StateCheck
    StateCheck --> ProtocolLookup
    ProtocolLookup --> ConcreteProt
```
Sources: [avatar2/targets/target.py:13-39](), [avatar2/targets/target.py:133-143](), [avatar2/targets/target.py:193-200]()

---

### Major Protocol Families

Avatar² groups its protocols based on the communication medium and the backend endpoint.

#### GDB Protocol
The `GDBProtocol` is the most common interface, utilized by `GDBTarget`, `QemuTarget`, and `PyPandaTarget`. It communicates via the GDB Remote Serial Protocol (RSP) and uses a `GDBResponseListener` to handle asynchronous notifications from the backend.
*   **Key Features**: Token-based command synchronization, memory chunking for large transfers, and architecture-specific register mapping.
*   For details, see [GDB Protocol](#4.1).

#### OpenOCD Protocol
The `OpenOCDProtocol` interacts with hardware via the OpenOCD TCL machine interface. It is unique in that it often works alongside a GDB protocol to provide low-level JTAG/SWD control and trace collection.
*   **Key Features**: Background listener loop for target state changes, TCL-based memory operations, and hardware trace queue management.
*   For details, see [OpenOCD Protocol](#4.2).

#### Remote Memory Protocol
The `RemoteMemoryProtocol` (RMP) is a specialized IPC mechanism using POSIX message queues. It allows an emulator (like QEMU) to forward memory accesses to avatar² in real-time.
*   **Key Features**: `RemoteMemoryReq` and `RemoteMemoryResp` structures for low-latency communication, and a dedicated `RemoteMemoryRequestListener` thread.
*   For details, see [Remote Memory Protocol](#4.3).

#### Monitor and Emulation Protocols
This category includes protocols for direct machine control and in-process emulation.
*   **QMPProtocol**: Uses the QEMU Machine Protocol (JSON-based) for monitor commands like hot-plugging devices or querying status.
*   **UnicornProtocol**: Interfaces with the Unicorn Engine for in-process emulation, using hooks to redirect memory access.
*   **Inception Protocol**: A low-latency protocol designed for the Inception debugger.
*   For details, see [QMP, Unicorn & Other Protocols](#4.4).

---

### Protocol Management

The `TargetProtocolStore` manages the lifecycle of these connections. When a protocol is set to `None` or the store is shut down, it decrements reference counts and triggers the `shutdown()` method of the protocol instance to clean up sockets, threads, and file descriptors [avatar2/targets/target.py:157-189]().

**Diagram: Protocol Initialization Flow**
```mermaid
graph LR
    subgraph "Target Initialization"
        init["__init__ [avatar2/targets/target.py:202]"]
        set_prot["init_protocols()"]
    end

    subgraph "Protocol Store Logic"
        TPS_SET["TPS.set_all() [avatar2/targets/target.py:145]"]
        UNIQUE["unique_protocols counter [avatar2/targets/target.py:174]"]
    end

    init --> set_prot
    set_prot --> TPS_SET
    TPS_SET --> UNIQUE
```
Sources: [avatar2/targets/target.py:145-156](), [avatar2/targets/target.py:174-184](), [avatar2/targets/target.py:202-210]()

| Protocol Attribute | Typical Implementation | Purpose |
| :--- | :--- | :--- |
| `execution` | `GDBProtocol` / `OpenOCDProtocol` | `run()`, `stop()`, `step()`, `set_breakpoint()` |
| `memory` | `GDBProtocol` / `RemoteMemoryProtocol` | `read_memory()`, `write_memory()` |
| `registers` | `GDBProtocol` | `read_register()`, `write_register()` |
| `monitor` | `QMPProtocol` | Backend-specific configuration and management |

Sources: [avatar2/targets/target.py:136-138]()

---

