<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 1 Avatar² Overview · fetched 2026-11-16 -->

# Avatar² Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [avatar2/__init__.py](avatar2/__init__.py)
- [handbook/0x01_intro.md](handbook/0x01_intro.md)
- [setup.py](setup.py)

</details>



Avatar² is a multi-target orchestration framework designed for the dynamic analysis of embedded firmware [README.md:7-9](). It allows analysts to execute firmware across multiple heterogeneous "targets"—such as physical hardware, emulators (QEMU, PANDA), and symbolic execution engines—simultaneously, while transparently forwarding memory and I/O accesses between them [handbook/0x01_intro.md:14-20]().

### Core Components

The framework is built upon four primary abstractions:

1.  **Avatar Object**: The central orchestrator responsible for managing targets, memory layouts, and the global analysis state [handbook/0x01_intro.md:34-37]().
2.  **Targets**: Python-side representations of execution environments (e.g., `QemuTarget`, `GDBTarget`) [handbook/0x01_intro.md:37-39]().
3.  **Protocols**: The communication layer that translates Avatar² commands into endpoint-specific actions (e.g., GDB Remote Serial Protocol, QMP) [handbook/0x01_intro.md:33-34]().
4.  **Endpoints**: The actual external processes or hardware being controlled, such as a running QEMU instance or a J-Link debugger [handbook/0x01_intro.md:36-37]().

#### High-Level Architecture

The following diagram illustrates how the `Avatar` class orchestrates multiple `Target` instances, which in turn utilize specific `Protocol` implementations to communicate with their respective `Endpoints`.

**Diagram: Avatar² System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Orchestrator["Orchestrator"]
        Device["Physical Device"]
        Emulator["Emulator"]
    end

    subgraph "Code Entity Space"
        A["Avatar (avatar2/avatar2.py)"]
        T1["Target_1 (avatar2/targets/target.py)"]
        T2["Target_2 (avatar2/targets/target.py)"]
        P1["Protocol_1 (avatar2/protocols/)"]
        P2["Protocol_2 (avatar2/protocols/)"]
        E1["Endpoint_1 (e.g. OpenOCD)"]
        E2["Endpoint_2 (e.g. QEMU)"]

        A -->|"manages"| T1
        A -->|"manages"| T2
        T1 -->|"uses"| P1
        T2 -->|"uses"| P2
        P1 -->|"talks to"| E1
        P2 -->|"talks to"| E2
    end

    Orchestrator --- A
    Device --- E1
    Emulator --- E2
```
**Sources:** [handbook/0x01_intro.md:45-65](), [avatar2/avatar2.py:10-10](), [avatar2/targets/__init__.py:9-9]()

---

### Core Concepts

An Avatar² analysis script typically defines three elements:

*   **Targets**: Responsible for code execution and analysis [handbook/0x01_intro.md:14-16]().
*   **Memory Layout**: Defines `MemoryRange` objects and rules for forwarding operations (e.g., forwarding peripheral access from QEMU to hardware) [handbook/0x01_intro.md:17-20]().
*   **Execution Plan**: The logic that dictates when to switch execution between targets or transfer state [handbook/0x01_intro.md:21-22]().

#### Data Flow and Entities
The diagram below maps the conceptual flow of a memory access being forwarded from an emulator to a hardware debugger.

**Diagram: Memory Forwarding Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Access["Memory Access (0x40001000)"]
    end

    subgraph "Code Entity Space"
        MR["MemoryRange (avatar2/memory_range.py)"]
        QT["QemuTarget (avatar2/targets/qemu_target.py)"]
        RMP["RemoteMemoryProtocol (avatar2/protocols/remote_memory.py)"]
        GT["GDBTarget (avatar2/targets/gdb_target.py)"]

        QT -->|"traps access via"| MR
        MR -->|"forwards via"| RMP
        RMP -->|"dispatches to"| GT
        GT -->|"writes to hardware"| HW["Physical Hardware"]
    end

    Access --- QT
```
**Sources:** [handbook/0x01_intro.md:17-20](), [avatar2/memory_range.py:5-5](), [avatar2/protocols/remote_memory.py:1-10]()

---

### Installation and Setup

Avatar² supports installation via `pip` and provides an automated installer for complex dependencies like specialized QEMU or PANDA builds [README.md:22-34]().

*   **Core Installation**: `pip install avatar2` [README.md:25-25]().
*   **Endpoint Installation**: `python -m avatar2.installer` handles fetching and building binary endpoints [README.md:33-34]().
*   **Docker**: A `Dockerfile` and `generate_dockerfile.py` are provided for containerized environments [README.md:36-50]().

For detailed instructions, see **[Getting Started & Installation (#1.1)]()**.

---

### Architecture & Technical Details

The framework uses a message-driven architecture to handle asynchronous events from targets (like breakpoint hits) [CHANGELOG.md:114-114]().

*   **Watchmen**: An event-hook system that allows reacting to state changes or memory accesses [CHANGELOG.md:63-63]().
*   **State Transfer**: Mechanisms to synchronize registers and memory between different target types (e.g., from `GDBTarget` to `UnicornTarget`) [CHANGELOG.md:60-60]().

For a deep dive into the internal threading and event models, see **[Core Concepts & Architecture (#1.2)]()**.

---

### Supported Architectures & Backends

Avatar² provides robust support for multiple ISAs and tools:
*   **Architectures**: ARM (Cortex-M and Standard), x86/x86_64, and MIPS [CHANGELOG.md:78-80]().
*   **Backends**: QEMU, PANDA, OpenOCD, J-Link, GDB, and Unicorn [CHANGELOG.md:1-15]().

**Sources:** [setup.py:17-33](), [CHANGELOG.md:1-15](), [handbook/0x01_intro.md:1-134]()

---

