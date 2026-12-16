<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 3 Targets · fetched 2026-11-16 -->

# Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/targets/__init__.py](avatar2/targets/__init__.py)
- [avatar2/targets/dummy_target.py](avatar2/targets/dummy_target.py)
- [avatar2/targets/panda_target.py](avatar2/targets/panda_target.py)
- [avatar2/targets/target.py](avatar2/targets/target.py)
- [handbook/0x04_execution.md](handbook/0x04_execution.md)

</details>



The **Target** abstraction layer is a central component of avatar², providing a unified interface to interact with diverse execution backends such as emulators (QEMU, PANDA, Unicorn) and hardware debuggers (OpenOCD, J-Link). Every backend in avatar² inherits from the `Target` base class, ensuring that common operations like `step()`, `cont()`, `read_register()`, and `write_memory()` behave consistently regardless of the underlying protocol.

### Target State Management

Each target follows a strict state machine defined by the `TargetStates` enumeration. Transitions between these states are typically triggered by protocol events (e.g., a breakpoint hit) or manual orchestration commands.

#### TargetStates Enum
The states are implemented as an `IntEnum`, allowing for bitmask comparisons:
*   `CREATED`: Target object instantiated but not yet started [avatar2/targets/target.py:93]().
*   `INITIALIZED`: Backend process/connection established [avatar2/targets/target.py:94]().
*   `STOPPED`: Execution is paused; registers and memory are accessible [avatar2/targets/target.py:95]().
*   `RUNNING`: Target is currently executing code [avatar2/targets/target.py:96]().
*   `SYNCING`: Internal state used during state transfers [avatar2/targets/target.py:97]().
*   `EXITED`: The backend process has terminated [avatar2/targets/target.py:98]().

#### Action Validation and Synchronization
To prevent invalid operations (e.g., reading registers while a target is `RUNNING`), avatar² uses the `action_valid_decorator_factory`. This decorator checks both the current `TargetStates` and the availability of the required protocol before executing a method [avatar2/targets/target.py:13-39]().

For complex orchestration, the `synchronize_state` decorator ensures a target has reached a specific state before proceeding, optionally blocking the main thread until a `UpdateStateMessage` is received via the `Watchmen` system [avatar2/targets/target.py:41-86]().

**Sources:** [avatar2/targets/target.py:89-101](), [avatar2/targets/target.py:13-39](), [avatar2/targets/target.py:41-86]()

---

### Target Architecture Overview

The following diagram illustrates how the `Target` class interacts with its internal `TargetProtocolStore` and the external `Avatar` orchestrator.

**Diagram: Target Component Interaction**
```mermaid
graph TD
    subgraph "Target Entity Space"
        T["Target (Base Class)"]
        TPS["TargetProtocolStore"]
        TR["TargetRegs"]
    end

    subgraph "Logic & State"
        TSM["TargetStates (Enum)"]
        AVD["action_valid_decorator_factory"]
        SYNC["synchronize_state"]
    end

    T --> TPS
    T --> TR
    AVD -.->|"Validates"| T
    SYNC -.->|"Wait for"| TSM
    TPS -->|"Execution Protocol"| EP["e.g. GDBProtocol"]
    TPS -->|"Memory Protocol"| MP["e.g. RemoteMemoryProtocol"]
    TR -->|"read_register()"| T
```
**Sources:** [avatar2/targets/target.py:102-132](), [avatar2/targets/target.py:133-190](), [avatar2/targets/target.py:193-210]()

---

### Protocol Management

The `TargetProtocolStore` manages the different communication channels associated with a target. By default, a target expects three primary protocol types: `memory`, `registers`, and `execution` [avatar2/targets/target.py:136]().

*   **`set_all(instance)`**: Assigns a single protocol instance (like `GDBProtocol`) to handle all default roles [avatar2/targets/target.py:145-156]().
*   **Protocol Reference Counting**: The store tracks how many roles a protocol instance fulfills. When a protocol is replaced or set to `None`, its reference count decreases; when it hits zero, the store automatically calls `shutdown()` on the protocol [avatar2/targets/target.py:163-189]().

**Sources:** [avatar2/targets/target.py:133-192]()

---

### Concrete Target Backends

Avatar² provides several specialized target implementations. Each backend handles the complexities of spawning processes, managing configurations, and translating avatar² commands into protocol-specific packets.

| Target Class | Primary Use Case | Key Protocols |
| :--- | :--- | :--- |
| `QemuTarget` | Emulation of complex systems | GDB, QMP, RemoteMemory |
| `PyPandaTarget` | Reverse engineering with record/replay | GDB, PANDA Monitor |
| `GDBTarget` | Connecting to existing gdbservers | GDB |
| `OpenOCDTarget` | Hardware debugging via JTAG/SWD | GDB, OpenOCD TCL |
| `UnicornTarget` | Lightweight, in-process CPU emulation | Unicorn |
| `JLinkTarget` | SEGGER J-Link hardware support | GDB |

**Target Inheritance and Implementation Space**
```mermaid
classDiagram
    class Target {
        +init()
        +cont()
        +stop()
        +read_register(name)
        +write_memory(addr, size, val)
    }
    class QemuTarget {
        +executable
        +assemble_cmd_line()
    }
    class PandaTarget {
        +begin_record()
        +load_plugin()
    }
    class GDBTarget {
        +gdb_port
    }
    
    Target <|-- QemuTarget
    QemuTarget <|-- PandaTarget
    Target <|-- GDBTarget
    Target <|-- OpenOCDTarget
    Target <|-- UnicornTarget
```
**Sources:** [avatar2/targets/__init__.py:1-10](), [avatar2/targets/panda_target.py:6-12](), [avatar2/targets/dummy_target.py:53-61]()

---

### Backend Details and Child Pages

#### [QemuTarget & PyPandaTarget](#3.1)
Covers the `QemuTarget`, which manages the lifecycle of the QEMU emulator, including automatic generation of machine configurations and support for `avatar-rmemory` devices. It also covers `PyPandaTarget`, which extends QEMU with PANDA-specific features like plugin loading and execution recording [avatar2/targets/panda_target.py:17-100]().

#### [GDBTarget & OpenOCDTarget](#3.2)
Focuses on targets used for hardware interaction. `GDBTarget` provides a generic wrapper for any backend exposing a GDB stub, while `OpenOCDTarget` adds support for the OpenOCD TCL interface to manage hardware-level resets and flash programming.

#### [JLinkTarget, InceptionTarget & UnicornTarget](#3.3)
Details specialized backends: `JLinkTarget` for SEGGER debug probes, `InceptionTarget` for low-latency Cortex-M3 debugging, and `UnicornTarget` for high-performance, in-process instruction emulation using the Unicorn engine.

---
**Sources:**
*   `avatar2/targets/target.py`
*   `avatar2/targets/panda_target.py`
*   `avatar2/targets/__init__.py`
*   `handbook/0x04_execution.md`

---

