<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [avatar2/archs/arm.py](avatar2/archs/arm.py)
- [avatar2/archs/x86.py](avatar2/archs/x86.py)
- [avatar2/avatar2.py](avatar2/avatar2.py)
- [avatar2/message.py](avatar2/message.py)
- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)
- [avatar2/protocols/remote_memory.py](avatar2/protocols/remote_memory.py)
- [avatar2/targets/target.py](avatar2/targets/target.py)
- [avatar2/watchmen.py](avatar2/watchmen.py)
- [setup.py](setup.py)

</details>



This page provides definitions for Avatar²-specific terminology, architectural components, and domain concepts. It serves as a technical reference for onboarding engineers to understand the mapping between high-level concepts and the underlying implementation.

## Core Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Avatar Object** | The central orchestrator and entry point for the framework. It manages the lifecycle of targets, memory ranges, and the message dispatch loop. | `Avatar` [avatar2/avatar2.py:28-40]() |
| **Target** | An abstraction of an execution environment (e.g., QEMU, GDB, OpenOCD). It provides a unified interface for execution control and state access. | `Target` [avatar2/targets/target.py:193-195](), `TargetStates` [avatar2/targets/target.py:89-98]() |
| **Protocol** | The communication layer between Avatar² and a Target backend (e.g., GDB RSP, Remote Memory Protocol). | `TargetProtocolStore` [avatar2/targets/target.py:133-144]() |
| **Watchmen** | An event-hook system that allows executing callbacks before or after specific framework actions. | `Watchmen` [avatar2/watchmen.py:142-153](), `@watch` [avatar2/watchmen.py:63-96]() |
| **Fast Queue** | A high-priority message queue used for time-sensitive events (like memory requests) to minimize latency in the orchestration loop. | `Avatar.fast_queue` [avatar2/avatar2.py:97-98]() |

**Sources:** [avatar2/avatar2.py:28-108](), [avatar2/targets/target.py:13-195](), [avatar2/watchmen.py:6-153]()

## Messaging and Events

Avatar² uses an asynchronous message-passing architecture to handle events from various targets.

### System Data Flow: Target to Orchestrator
The following diagram illustrates how a hardware event (like a breakpoint) is lifted from a protocol into the Avatar² message system.

```mermaid
graph TD
    subgraph "Target Space"
        A["GDB/OpenOCD Backend"] -- "RSP/TCL Stop" --> B["Protocol Listener Thread"]
    end

    subgraph "Avatar² Core"
        B -- "instantiate" --> C["BreakpointHitMessage"]
        C -- "put()" --> D["Avatar.queue"]
        D -- "get()" --> E["Avatar._run_loop"]
        E -- "lookup" --> F["Avatar.message_handlers"]
        F -- "dispatch" --> G["_handle_breakpoint_hit_message"]
    end

    subgraph "Watchmen Space"
        G -- "trigger(BEFORE)" --> H["Watchmen.t()"]
        H -- "execute" --> I["Registered Callbacks"]
    end
```
**Sources:** [avatar2/avatar2.py:94-105](), [avatar2/message.py:4-27](), [avatar2/watchmen.py:189-200]()

### Key Message Types
*   **`UpdateStateMessage`**: Notifies the orchestrator of a target state change (e.g., from `RUNNING` to `STOPPED`). [avatar2/message.py:15-19]()
*   **`RemoteMemoryReadMessage`**: Generated when a target (usually QEMU) requests a memory read from a forwarded range. [avatar2/message.py:34-44]()
*   **`BreakpointHitMessage`**: Encapsulates breakpoint metadata including address and breakpoint ID. [avatar2/message.py:21-26]()

## Memory Forwarding Concepts

*   **MemoryRange**: A contiguous block of memory defined in the Avatar object. It can be backed by a target, a peripheral, or forwarded to another target. [avatar2/avatar2.py:57](), [avatar2/avatar2.py:139]()
*   **Remote Memory Protocol (RMP)**: A custom POSIX message-queue based protocol used to forward memory accesses from an emulator (like QEMU) to Avatar². [avatar2/protocols/remote_memory.py:97-111]()
*   **`RemoteMemoryReq`**: A `ctypes.Structure` defining the binary layout of a memory request (id, pc, address, value, size, operation). [avatar2/protocols/remote_memory.py:18-26]()

### Remote Memory Data Flow
This diagram bridges the "Natural Language" concept of memory forwarding to the "Code Entities" involved in the IPC.

```mermaid
graph LR
    subgraph "QEMU Process"
        Q["avatar-rmemory device"] -- "mq_send" --> MQ["POSIX Message Queue"]
    end

    subgraph "Avatar² Process"
        MQ -- "mq_receive" --> RML["RemoteMemoryRequestListener"]
        RML -- "deserializes" --> RMS["RemoteMemoryReq"]
        RMS -- "wraps" --> RMM["RemoteMemoryReadMessage"]
        RMM -- "queue.put()" --> AQ["Avatar.fast_queue"]
    end
```
**Sources:** [avatar2/protocols/remote_memory.py:18-88](), [avatar2/protocols/remote_memory.py:126-154]()

## ARM-Specific Domain Terms

*   **CoreSight**: ARM's hardware trace and debug architecture. Avatar² uses it for non-intrusive interrupt extraction. [avatar2/protocols/coresight.py:55-78]()
*   **NVIC (Nested Vectored Interrupt Controller)**: The peripheral responsible for interrupt handling in Cortex-M microcontrollers. [avatar2/protocols/coresight.py:32-34]()
*   **STIR (Software Trigger Interrupt Register)**: A register used to trigger interrupts via software, utilized by Avatar² for interrupt injection. [avatar2/protocols/coresight.py:29-86]()
*   **VTOR (Vector Table Offset Register)**: Determines the base address of the interrupt vector table. [avatar2/protocols/coresight.py:30-112]()
*   **Monitor Stub**: A small assembly blob injected into a hardware target to intercept execution during interrupts. [avatar2/protocols/coresight.py:190-200]()

**Sources:** [avatar2/protocols/coresight.py:27-53](), [avatar2/plugins/arm/armv7m_interrupts.py:19-40]()

## Implementation Details Reference

### Target States
Targets transition through states defined in `TargetStates`. Methods are often wrapped in `action_valid_decorator_factory` to ensure they are only called in valid states (e.g., `read_register` requires `STOPPED`).

| State | Hex Value | Description |
| :--- | :--- | :--- |
| `CREATED` | `0x1` | Target object instantiated but not started. |
| `INITIALIZED` | `0x2` | Backend process/connection established. |
| `STOPPED` | `0x4` | Execution is paused; registers/memory are accessible. |
| `RUNNING` | `0x8` | Target is currently executing code. |
| `EXITED` | `0x20` | Backend process has terminated. |

**Sources:** [avatar2/targets/target.py:13-39](), [avatar2/targets/target.py:89-98]()

### Architecture Abstraction
The `Architecture` classes (e.g., `ARM`, `X86`) define register maps and toolchain paths.
*   **`registers`**: Mapping of register names to GDB register numbers. [avatar2/archs/arm.py:21-24]()
*   **`special_registers`**: Metadata for registers requiring complex expressions (e.g., SSE/AVX registers in X86). [avatar2/archs/x86.py:34-134]()
*   **`register_write_cb`**: A callback often used to enforce architecture-specific behavior, such as setting the Thumb bit in the `xPSR` for Cortex-M targets. [avatar2/archs/arm.py:57-84]()

**Sources:** [avatar2/archs/arm.py:11-40](), [avatar2/archs/x86.py:7-32]()