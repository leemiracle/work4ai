# Page: Avatar² Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [avatar2.Dockerfile](avatar2.Dockerfile)
- [avatar2/installer/__init__.py](avatar2/installer/__init__.py)
- [avatar2/installer/__main__.py](avatar2/installer/__main__.py)
- [avatar2/installer/avatar2_installer.py](avatar2/installer/avatar2_installer.py)
- [avatar2/installer/config.py](avatar2/installer/config.py)
- [generate_dockerfile.py](generate_dockerfile.py)
- [targets/build_panda.sh](targets/build_panda.sh)
- [targets/build_qemu.sh](targets/build_qemu.sh)

</details>



This page provides a technical guide for installing the Avatar² framework and its associated endpoint binaries. It covers automated installation via the `avatar2.installer` module, manual build processes, Docker-based deployments, and the configuration of the framework's environment.

## Installation Overview

Avatar² consists of a core Python library and several external "endpoints" (e.g., QEMU, PANDA, OpenOCD) that act as execution backends. While the core library is installed via standard Python tooling, the endpoints often require specific patches and build configurations to support the Avatar² protocols.

### Core Dependencies
The core framework requires Python 3, `pip`, `setuptools`, and `cmake` [README.md:16-20](). Runtime dependencies include `libcapstone`, `gdb`, and `gdb-multiarch` [generate_dockerfile.py:18-23]().

### Standard Installation
The simplest way to install the core is via PyPI:
```bash
pip install avatar2
```
[README.md:22-26]()

For manual installation from source:
```bash
git clone https://github.com/avatartwo/avatar2.git
cd avatar2
sudo python setup.py install
```
[README.md:57-59]()

---

## Automated Endpoint Installation

Avatar² includes an interactive installer module, `avatar2.installer`, which simplifies fetching, patching, and building endpoint binaries.

### The Installer Module
The installer is invoked as a Python module:
```bash
python -m avatar2.installer
```
[README.md:32-34]()

The `Avatar2Installer` class [avatar2/installer/__main__.py:4-4]() uses `npyscreen` to provide a TUI for selecting targets. It manages the installation lifecycle through several specialized menu forms:
*   `AvatarInstallerTargetMenu`: Selection of installation method (Git, APT, or manual path) [avatar2/installer/avatar2_installer.py:66-82]().
*   `AvatarInstallerGitMenu`: Configuration of repository URLs, branches, and build options [avatar2/installer/avatar2_installer.py:110-164]().

### Configuration Management
The installer stores target paths and settings in `~/.avatar2/settings.cfg` [avatar2/installer/config.py:7-7](). The `AvatarConfig` class handles reading and writing these settings [avatar2/installer/config.py:50-58]().

| Target Key | Default Repository | Build Command |
| :--- | :--- | :--- |
| `avatar-qemu` | `https://github.com/avatartwo/avatar-qemu` | `configure`, `make` |
| `panda` | `https://github.com/panda-re/panda` | `install_ubuntu.sh` |
| `openocd` | `https://git.code.sf.net/p/openocd/code` | `bootstrap`, `configure`, `make` |

**Sources:** [avatar2/installer/config.py:17-47](), [avatar2/installer/avatar2_installer.py:52-109]()

---

## Building Endpoint Binaries Manually

If the automated installer is not used, endpoints can be built using provided shell scripts located in the `targets/` directory.

### Avatar-QEMU
The `build_qemu.sh` script automates the compilation of the patched QEMU version required for Avatar².
1.  **Dependencies**: Adds `deb-src` to `/etc/apt/sources.list` to fetch QEMU build dependencies [targets/build_qemu.sh:8-37]().
2.  **Submodules**: Initializes the `avatar-qemu` and `dtc` submodules [targets/build_qemu.sh:52-56]().
3.  **Compilation**: Configures the build with `--disable-sdl` and the specified architecture list (default: `arm-softmmu,mips-softmmu`) [targets/build_qemu.sh:7-62]().

### PANDA
The `build_panda.sh` script targets Ubuntu systems and utilizes PANDA's internal installation scripts [targets/build_panda.sh:12-35]().

### Environment Variables
After manual builds, you must point Avatar² to the resulting binaries by exporting environment variables:
*   `AVATAR2_PANDA_EXECUTABLE`: Path to the PANDA binary [targets/build_panda.sh:39-39]().
*   `AVATAR2_QEMU_EXECUTABLE`: Path to the QEMU binary (implied by [targets/build_qemu.sh:68-68]()).

**Sources:** [targets/build_qemu.sh:1-68](), [targets/build_panda.sh:1-39]()

---

## Docker-based Setup

For isolated environments, Avatar² provides a `Dockerfile` and a generation script to customize the image.

### Using the Pre-built Dockerfile
The default `Dockerfile` uses a multi-stage build process:
1.  **Stage 0 (base)**: Installs runtime dependencies like `gdb-multiarch` [avatar2.Dockerfile:2-8]().
2.  **Stage 1 (build-core)**: Builds the Avatar² Python core [avatar2.Dockerfile:13-22]().
3.  **Stage 2 (build-avatar-qemu)**: Compiles the patched QEMU [avatar2.Dockerfile:27-44]().
4.  **Stage 3 (panda)**: Pulls the official PANDA image [avatar2.Dockerfile:49-49]().
5.  **Stage 4 (avatar2)**: Assembles the final image by copying binaries from previous stages [avatar2.Dockerfile:54-72]().

### Customizing with `generate_dockerfile.py`
The `generate_dockerfile.py` script allows users to select specific endpoints and QEMU architectures to minimize image size.
```bash
python3 generate_dockerfile.py --endpoint_list avatar-qemu --qemu_targets arm-softmmu
docker build -t avatar2 .
```
[README.md:45-50](), [generate_dockerfile.py:91-144]()

### Data Flow: Docker Image Assembly
The following diagram illustrates how `generate_dockerfile.py` assembles the final environment using stages defined in the templates.

Title: Docker Generation and Assembly Flow
```mermaid
graph TD
    subgraph "generate_dockerfile.py Logic"
        A["generate()"] --> B["TEMPLATE_CORE_BASE"]
        B --> C["TEMPLATE_CORE_GIT_BUILD"]
        C --> D{"Endpoint Selection"}
        D -- "avatar-qemu" --> E["TEMPLATE_QEMU_BUILD"]
        D -- "panda" --> F["TEMPLATE_PANDA"]
    end

    subgraph "Code Entities"
        E --> G["QEMU_TARGETS Arg"]
        F --> H["pandare/panda:latest"]
        C --> I["setup.py install"]
    end

    subgraph "Final Image (Stage: avatar2)"
        I --> J["/usr/local (Core)"]
        G --> K["/usr/local (Binaries)"]
        H --> L["/usr/local (PANDA)"]
    end
```
**Sources:** [generate_dockerfile.py:33-87](), [generate_dockerfile.py:91-144](), [avatar2.Dockerfile:1-74]()

---

## Hello World Walkthrough

Once installed, a basic Avatar² script follows a standard orchestration pattern.

### Orchestration Workflow
The orchestration typically involves:
1.  **Initializing the Avatar Object**: The central coordinator.
2.  **Adding Targets**: Defining backends (e.g., `QemuTarget`).
3.  **Defining Memory Layout**: Mapping peripheral ranges or memory-forwarding rules.
4.  **Execution**: Controlling the state of the targets.

Title: Core Entity Association - Orchestration Setup
```mermaid
graph LR
    subgraph "Natural Language"
        Direction["Orchestrator"]
        Backend["Execution Backend"]
        MemMap["Memory Layout"]
    end

    subgraph "Code Entity Space"
        Direction --- CO["Avatar Class"]
        Backend --- TG["Target Subclasses"]
        MemMap --- MR["MemoryRange Class"]
        
        CO -->|manages| TG
        TG -->|uses| MR
        
        subgraph "Installer Config"
            CFG["settings.cfg"]
            INST["AvatarConfig"]
        end
        
        INST -.->|provides paths to| TG
    end
```

### Verification
To verify the installation, you can run a simple check:
```bash
docker run --rm avatar2 python3 -c "import avatar2; print(avatar2.__file__)"
```
[README.md:42-43]()

For more complex examples, such as the `hello_world.py` smoke test, refer to the `handbook` and `avatar2-examples` repositories [README.md:75-86]().

**Sources:** [README.md:75-86](), [avatar2/installer/config.py:50-84](), [generate_dockerfile.py:6-12]()

---

# Page: Core Concepts & Architecture

# Core Concepts & Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/avatar2.py](avatar2/avatar2.py)
- [avatar2/message.py](avatar2/message.py)
- [avatar2/watchmen.py](avatar2/watchmen.py)
- [handbook/0x01_intro.md](handbook/0x01_intro.md)

</details>



The architecture of Avatar² is designed as a flexible orchestration framework for dynamic analysis of embedded firmware. It enables the synchronization of state and execution between multiple heterogeneous analysis environments (e.g., emulators and physical hardware).

## The Four-Component Model

Avatar²'s architecture consists of four distinct layers that bridge the gap between high-level Python orchestration and low-level execution environments [handbook/0x01_intro.md:32-40]().

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Avatar Object** | `Avatar` | The central orchestrator and root object. Manages the global state, memory layout, and message queues [avatar2/avatar2.py:28-40](). |
| **Targets** | `Target` | Python abstractions representing an execution backend. They provide a unified API for execution control and state access [avatar2/avatar2.py:198-204](). |
| **Protocols** | `*Protocol` | Implementation-specific communication layers (GDB, QMP, RMP) that translate Target actions into wire-format commands [handbook/0x01_intro.md:54-59](). |
| **Endpoints** | (External) | The actual binary processes or hardware devices (e.g., `avatar-qemu`, `OpenOCD`, `PANDA`) [handbook/0x01_intro.md:36-37](). |

### System Entity Relationship
The following diagram maps the logical architecture to specific classes and files within the codebase.

**Title: Component to Code Mapping**
```mermaid
graph TD
    subgraph "Orchestration Layer (avatar2/avatar2.py)"
        A["Avatar (Class)"]
    end

    subgraph "Abstraction Layer (avatar2/targets/)"
        T["Target (Base Class)"]
        QT["QemuTarget"]
        GT["GDBTarget"]
    end

    subgraph "Communication Layer (avatar2/protocols/)"
        GP["GDBProtocol"]
        QP["QMPProtocol"]
        RP["RemoteMemoryProtocol"]
    end

    subgraph "Execution Layer (External)"
        E1["avatar-qemu (Binary)"]
        E2["gdbserver (Process)"]
        E3["Physical HW (JTAG)"]
    end

    A -->|"manages"| T
    T --> QT
    T --> GT
    QT -->|"uses"| GP
    QT -->|"uses"| QP
    GT -->|"uses"| GP
    GP --> E2
    QP --> E1
    GP --> E3
```
**Sources:** [avatar2/avatar2.py:28-40](), [handbook/0x01_intro.md:44-65](), [avatar2/avatar2.py:198-204]().

---

## Message-Queue Threading Model

Avatar² utilizes a multi-threaded architecture to ensure that communication with targets does not block the main orchestration logic. The `Avatar` object inherits from `threading.Thread` [avatar2/avatar2.py:28-41]().

### Message Queues
The system maintains two primary queues for handling asynchronous events from targets [avatar2/avatar2.py:96-97]():

1.  **Standard Queue (`self.queue`)**: Used for general events like state updates or breakpoint hits.
2.  **Fast Queue (`self.fast_queue`)**: Dedicated to high-priority requests that require low latency, such as remote memory I/O requests. It is processed by a specialized `AvatarFastQueueProcessor` [avatar2/avatar2.py:98]().

### Message Flow
When a target encounters an event (e.g., a memory read in an emulator that must be forwarded to hardware), it generates an `AvatarMessage`.

**Title: Message Dispatch Pipeline**
```mermaid
sequenceDiagram
    participant T as "Target (e.g. QemuTarget)"
    participant FQ as "Avatar.fast_queue"
    participant FQP as "AvatarFastQueueProcessor"
    participant A as "Avatar.message_handlers"

    T->>FQ: "RemoteMemoryReadMessage"
    FQ->>FQP: "pop message"
    FQP->>A: "dispatch to _handle_remote_memory_read_message"
    A-->>T: "Return Memory Value"
```
**Sources:** [avatar2/avatar2.py:94-105](), [avatar2/message.py:4-114]().

---

## Watchmen: The Event System

The **Watchmen** system provides a synchronous and asynchronous hook mechanism for reacting to internal Avatar² events [avatar2/watchmen.py:142-153]().

### Key Concepts
*   **WatchedTypes**: A predefined list of triggerable events, such as `TargetCont`, `BreakpointHit`, or `TargetWriteMemory` [avatar2/watchmen.py:6-39]().
*   **BEFORE / AFTER**: Hooks can be registered to fire before the actual function execution or after it has returned [avatar2/watchmen.py:59-60]().
*   **AsyncReaction**: A specialized thread used to execute callbacks without blocking the triggering target's execution [avatar2/watchmen.py:99-109]().

### The @watch Decorator
The `@watch` decorator is applied to Target and Avatar methods. It automatically triggers the Watchmen system when the method is called [avatar2/watchmen.py:63-96]().

**Sources:** [avatar2/watchmen.py:6-140](), [avatar2/avatar2.py:25]().

---

## Data Flow: Memory Forwarding

One of the core strengths of Avatar² is its ability to forward memory accesses between targets based on a defined memory layout.

1.  **Memory Ranges**: Defined via `Avatar.add_memory_range()`, these are stored in an `IntervalTree` [avatar2/avatar2.py:57]().
2.  **Forwarding**: When a `RemoteMemoryReadMessage` is received, Avatar looks up the address in its `memory_ranges` [avatar2/avatar2.py:103]().
3.  **Redirection**: If the range is marked as forwarded, Avatar issues a read command to the destination target and returns the result to the origin [avatar2/avatar2.py:126-139]().

**Title: Memory Access Forwarding Logic**
```mermaid
graph LR
    subgraph "Target A (Emulator)"
        R["Memory Access (0x4000)"]
    end

    subgraph "Avatar Orchestrator"
        MT["memory_ranges (IntervalTree)"]
        H["_handle_remote_memory_read_message"]
    end

    subgraph "Target B (Hardware)"
        D["Physical Read"]
    end

    R -->|"RemoteMemoryReadMessage"| H
    H -->|"lookup 0x4000"| MT
    MT -->|"forwarded_to: Target B"| H
    H -->|"TargetReadMemory"| D
    D -->|"Value"| H
    H -->|"Response"| R
```
**Sources:** [avatar2/avatar2.py:126-139](), [avatar2/message.py:34-44](), [avatar2/avatar2.py:57]().

---

# Page: Avatar Orchestrator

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

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/avatar2.py](avatar2/avatar2.py)
- [avatar2/memory_range.py](avatar2/memory_range.py)
- [avatar2/peripherals/avatar_peripheral.py](avatar2/peripherals/avatar_peripheral.py)
- [avatar2/peripherals/max32_usart.py](avatar2/peripherals/max32_usart.py)
- [avatar2/peripherals/nucleo_usart.py](avatar2/peripherals/nucleo_usart.py)
- [avatar2/plugins/assembler.py](avatar2/plugins/assembler.py)
- [handbook/0x03_memory.md](handbook/0x03_memory.md)

</details>



Memory management in Avatar² is centered around the definition and orchestration of a global memory layout that is synchronized across multiple heterogeneous targets. The `Avatar` object maintains this layout using an interval-tree-based structure, allowing for complex configurations including memory forwarding, file-backing, and Python-based peripheral emulation.

## The MemoryRange Class

The `MemoryRange` class is the fundamental data structure representing a segment of the address space. It encapsulates metadata required by various backends to map memory correctly.

| Attribute | Description |
|---|---|
| `address` | The base load-address of the range. |
| `size` | The size of the memory range in bytes. |
| `permissions` | Unix-style string (e.g., `'rwx'`, `'rw-'`). |
| `file` | Path to a file for initial memory contents. |
| `forwarded` | Boolean flag indicating if access should be redirected. |
| `forwarded_to` | The target object (or `AvatarPeripheral`) handling the redirected access. |
| `is_special` | Flag for non-standard memory like MMIO. |

**Sources:** [avatar2/memory_range.py:7-45](), [handbook/0x03_memory.md:22-30]()

## Memory Layout Orchestration

The `Avatar` class manages all memory ranges through the `add_memory_range()` method. Internally, ranges are stored in an `intervaltree.IntervalTree` named `memory_ranges`, which facilitates efficient lookup and overlap detection.

### Range Splitting and Overlap
When a new memory range is added via `add_memory_range()`, Avatar² checks for overlaps with existing ranges. If an overlap is detected, the `IntervalTree` allows the framework to manage these boundaries. The `Avatar` object uses this tree to generate target-specific configurations (e.g., QEMU memory maps or GDB memory segments).

### Key Functions
- `add_memory_range(address, size, **kwargs)`: The primary interface for adding memory. It creates a `MemoryRange` object and inserts it into the tree. [avatar2/avatar2.py:231-274]()
- `dictify()`: Converts a `MemoryRange` into a dictionary for JSON configuration storage, resolving object references (like `forwarded_to`) into names. [avatar2/memory_range.py:47-75]()
- `generate_config()`: Aggregates all ranges from the interval tree into a serializable format. [avatar2/avatar2.py:143-159]()

**Sources:** [avatar2/avatar2.py:57-57](), [avatar2/avatar2.py:231-274](), [handbook/0x03_memory.md:9-15]()

## Memory Forwarding Rules

Forwarding is a core mechanism that separates execution from state. It allows one target (e.g., QEMU) to execute code while redirecting memory I/O to another target (e.g., a hardware debugger).

### Data Flow for Forwarded Access
1. A target attempts a memory access within a range marked `forwarded=True`.
2. The target's protocol (e.g., `RemoteMemoryProtocol`) catches the access.
3. The request is sent to the `Avatar` message queue.
4. `Avatar` identifies the `forwarded_to` destination and routes the request to that target's memory read/write methods.

**Sources:** [handbook/0x03_memory.md:31-53](), [avatar2/avatar2.py:103-104]()

### Memory Configuration Entities
This diagram illustrates how natural language configuration concepts map to specific code entities within the Avatar² framework.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Memory Map"]
        B["Forwarding Rule"]
        C["File Backing"]
    end

    subgraph "Code Entity Space"
        A --- D["Avatar.memory_ranges (IntervalTree)"]
        D --- E["MemoryRange (class)"]
        B --- F["MemoryRange.forwarded_to"]
        C --- G["MemoryRange.file"]
        E --- H["add_memory_range()"]
    end
```
**Sources:** [avatar2/avatar2.py:57-57](), [avatar2/memory_range.py:7-30](), [avatar2/avatar2.py:231-231]()

## Peripheral Emulation with `emulate`

The `emulate` keyword in `add_memory_range()` allows attaching a Python-based peripheral to a memory range. This is particularly useful when QEMU does not support a specific hardware component.

### The AvatarPeripheral Base Class
Custom peripherals must inherit from `AvatarPeripheral`. This class provides its own internal `IntervalTree` for mapping specific offsets within the peripheral's range to Python handler functions.

- `read_handler`: An `IntervalTree` mapping offsets to read functions. [avatar2/peripherals/avatar_peripheral.py:17-17]()
- `write_handler`: An `IntervalTree` mapping offsets to write functions. [avatar2/peripherals/avatar_peripheral.py:18-18]()

### Implementation Example: NucleoUSART
The `NucleoUSART` implementation demonstrates how to map specific registers (Status, Data) to distinct Python methods.

```python
# From avatar2/peripherals/nucleo_usart.py
self.read_handler[0:4] = self.read_status_register
self.read_handler[4:8] = self.read_data_register
self.write_handler[4:8] = self.write_data_register
```

### Handler Invocation
When `Avatar` receives a memory request for an emulated range, it calls `AvatarPeripheral.read_memory()` or `write_memory()`. These methods calculate the `offset` and dispatch the call to the registered handler.

**Sources:** [avatar2/peripherals/avatar_peripheral.py:41-94](), [avatar2/peripherals/nucleo_usart.py:70-73](), [handbook/0x03_memory.md:81-128]()

## File-Backed Ranges

Memory ranges can be initialized with data from files using the `file`, `file_offset`, and `file_bytes` parameters. 
- **Initialization**: Targets like `QemuTarget` use these attributes to generate `-device loader,file=...` arguments or to write the file content directly into the target's memory during startup.
- **Persistence**: The `file` path is stored as an absolute path to ensure consistency when configurations are saved and reloaded.

**Sources:** [avatar2/memory_range.py:38-40](), [handbook/0x03_memory.md:50-52]()

## Summary of Memory Interaction
The following diagram bridges the interaction between the `Avatar` orchestrator, the `MemoryRange` definitions, and the specialized `AvatarPeripheral` handlers.

```mermaid
sequenceDiagram
    participant T as Target (e.g. QemuTarget)
    participant A as Avatar Orchestrator
    participant MR as MemoryRange
    participant AP as AvatarPeripheral

    T->>A: RemoteMemoryReadMessage(addr)
    A->>A: memory_ranges.search(addr)
    A->>MR: Get data (forwarded_to)
    alt is forwarded to Target
        A->>T2: target.read_memory(addr)
    else is emulated
        A->>AP: read_memory(addr)
        AP->>AP: read_handler.search(offset)
        AP-->>A: return value
    end
    A-->>T: RemoteMemoryResponse(value)
```
**Sources:** [avatar2/avatar2.py:103-104](), [avatar2/peripherals/avatar_peripheral.py:69-78](), [avatar2/memory_range.py:41-44]()

---

# Page: Watchmen & Messaging System

# Watchmen & Messaging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/avatar2.py](avatar2/avatar2.py)
- [avatar2/message.py](avatar2/message.py)
- [avatar2/watchmen.py](avatar2/watchmen.py)

</details>



The Avatar² framework utilizes a robust asynchronous event and messaging system to orchestrate interactions between the central orchestrator, multiple targets, and external peripherals. This system is built upon two primary pillars: the **Watchmen** event-hook system for synchronous and asynchronous callbacks, and the **AvatarMessage** hierarchy for inter-thread communication via specialized queues.

## Watchmen Event-Hook System

The Watchmen system allows users and plugins to register callbacks ("watchmen") that trigger when specific actions occur within the framework. It supports both `BEFORE` and `AFTER` hooks, enabling the inspection or modification of arguments and return values.

### WatchedTypes and Event Registration
The system tracks a predefined list of events in `WatchedTypes` [avatar2/watchmen.py:6-39](). These include lifecycle events (e.g., `TargetInit`, `TargetShutdown`), execution events (e.g., `BreakpointHit`, `TargetStep`), and memory operations (e.g., `RemoteMemoryRead`).

New watchmen are registered using `add_watchman` (or its alias `add`) [avatar2/watchmen.py:159-182]().

| Parameter | Description |
|---|---|
| `watch_type` | A string from `WatchedTypes` identifying the event. |
| `when` | Either `BEFORE` or `AFTER` [avatar2/watchmen.py:59-60](). |
| `callback` | The function to execute. Receives `avatar` as the first argument. |
| `is_async` | If `True`, the callback runs in a separate `AsyncReaction` thread [avatar2/watchmen.py:99-109](). |
| `overwrite_return` | If `True` (only for `AFTER`), the callback's return value replaces the original function's return [avatar2/watchmen.py:138-140](). |

### The @watch Decorator
Internal framework functions are instrumented with the `@watch` decorator [avatar2/watchmen.py:63-96](). When a decorated function is called, the decorator automatically:
1. Triggers all `BEFORE` watchmen for that type [avatar2/watchmen.py:87]().
2. Executes the original function [avatar2/watchmen.py:88]().
3. Triggers all `AFTER` watchmen, passing the original return value as `watched_return` [avatar2/watchmen.py:89-90]().

**Sources:** [avatar2/watchmen.py:6-201](), [avatar2/avatar2.py:25]()

## Messaging System & Queues

Avatar² operates using a multi-threaded model where targets and protocols run in their own contexts. Communication back to the main `Avatar` object is handled via `AvatarMessage` objects placed into two distinct queues.

### Queue Processing Model
The `Avatar` class inherits from `threading.Thread` and maintains two `queue.Queue` instances [avatar2/avatar2.py:96-97]():

1.  **Standard Queue (`self.queue`)**: Handled by the main `Avatar.run()` loop. It processes messages sequentially, typically those that trigger state changes or user-defined logic.
2.  **Fast Queue (`self.fast_queue`)**: Handled by a dedicated `AvatarFastQueueProcessor` [avatar2/avatar2.py:98](). This queue is reserved for high-priority, time-sensitive requests like `RemoteMemoryReadMessage` and `RemoteMemoryWriteMessage` that require immediate responses to prevent target timeouts.

### Message Hierarchy
All messages derive from the `AvatarMessage` base class [avatar2/message.py:4-12]().

| Message Class | Purpose |
|---|---|
| `UpdateStateMessage` | Signals a target state change (e.g., to `STOPPED`) [avatar2/message.py:15-19](). |
| `BreakpointHitMessage` | Indicates a hardware/software breakpoint was reached [avatar2/message.py:21-26](). |
| `RemoteMemoryReadMessage` | Request from a target to read memory from the Avatar orchestrator [avatar2/message.py:34-44](). |
| `RemoteMemoryWriteMessage` | Request from a target to write memory to the Avatar orchestrator [avatar2/message.py:46-55](). |
| `RemoteInterruptEnterMessage` | Signals the entry into an interrupt service routine [avatar2/message.py:57-62](). |

### Data Flow: Message to Code Entity

The following diagram illustrates how a message originates in a target protocol and flows through the queues to specific handler methods in the `Avatar` class.

**Title: Avatar² Message Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Target Context"
        A["TargetProtocol"] -- "instantiates" --> B["AvatarMessage"]
        B -- "put()" --> C["Fast Queue"]
        B -- "put()" --> D["Standard Queue"]
    end

    subgraph "Avatar Orchestrator"
        C -- "get()" --> E["AvatarFastQueueProcessor"]
        D -- "get()" --> F["Avatar.run() loop"]

        E -- "dispatch" --> G["_handle_remote_memory_read_message"]
        E -- "dispatch" --> H["_handle_remote_memory_write_message"]

        F -- "lookup self.message_handlers" --> I["_handle_breakpoint_hit_message"]
        F -- "lookup self.message_handlers" --> J["_handle_update_state_message"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [avatar2/avatar2.py:94-105](), [avatar2/avatar2.py:107](), [avatar2/message.py:4-114]()

## Implementation Detail: Watchmen Triggering

The `Watchmen.trigger` (aliased as `t`) method is the engine of the hook system. It iterates through registered events and handles the logic for asynchronous execution and return-value overwriting.

**Title: Watchmen Trigger Logic Flow**
```mermaid
flowchart TD
    Start["Watchmen.trigger(watch_type, when)"] --> Loop["For each watchman in _watched_events[watch_type]"]
    Loop --> CheckWhen{"watchman.when == when?"}
    CheckWhen -- "Yes" --> CheckAsync{"watchman.is_async?"}
    CheckWhen -- "No" --> Loop
    
    CheckAsync -- "Yes" --> Thread["Spawn AsyncReaction Thread"]
    Thread --> Loop
    
    CheckAsync -- "No" --> React["watchman.react()"]
    React --> CheckOverwrite{"overwrite_return == True?"}
    
    CheckOverwrite -- "Yes" --> UpdateRet["Update ret & kwargs['watched_return']"]
    UpdateRet --> Loop
    CheckOverwrite -- "No" --> Loop
    
    Loop -- "Done" --> End["Return ret"]
```
**Sources:** [avatar2/watchmen.py:189-201](), [avatar2/watchmen.py:123-140]()

### Key Functions and Classes

*   **`Watchmen` [avatar2/watchmen.py:142-201]()**: The manager class stored in `avatar.watchmen`. It holds the `_watched_events` dictionary mapping event types to lists of `WatchedEvent` objects.
*   **`WatchedEvent` [avatar2/watchmen.py:111-140]()**: A container for a single hook, storing the callback, its priority (`when`), and whether it should run asynchronously.
*   **`AvatarFastQueueProcessor` [avatar2/avatar2.py:98]()**: A specialized thread that bypasses the main message loop to handle memory I/O requests with minimal latency.
*   **`self.message_handlers` [avatar2/avatar2.py:99-105]()**: A dictionary in the `Avatar` class that maps `AvatarMessage` types to their respective processing methods (e.g., `_handle_breakpoint_hit_message`).

**Sources:** [avatar2/avatar2.py:94-105](), [avatar2/watchmen.py:142-180]()

---

# Page: State Transfer & Orchestration Plugin

# State Transfer & Orchestration Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/avatar2.py](avatar2/avatar2.py)
- [avatar2/plugins/instruction_forwarder.py](avatar2/plugins/instruction_forwarder.py)
- [avatar2/plugins/orchestrator.py](avatar2/plugins/orchestrator.py)

</details>



The State Transfer and Orchestration systems in Avatar² allow for the seamless migration of execution context between multiple targets. This enables automated multi-target execution flows, such as running firmware on a physical hardware target until a specific point of interest is reached, then transferring the entire processor state to an emulator (like QEMU) for heavy instrumentation or symbolic execution.

## State Transfer

State transfer is the process of synchronizing the register set and memory contents between two distinct `Target` instances. This functionality is implemented directly in the core `Avatar` class and is frequently consumed by the Orchestrator plugin.

### Implementation and Data Flow

The primary entry point is the `transfer_state()` method. It performs the following operations:
1.  **Register Synchronization**: If `sync_regs` is enabled, it reads all register values from the source target and writes them to the destination target [avatar2/avatar2.py:255-263]().
2.  **Memory Synchronization**: If `synced_ranges` (a list of `MemoryRange` objects) is provided, it reads the memory content from the source and writes it to the destination [avatar2/avatar2.py:265-271]().

### State Transfer Flow
This diagram illustrates how the `Avatar` object coordinates the movement of data between two targets using the protocol interfaces.

| Entity | Role |
| --- | --- |
| `Avatar.transfer_state` | Orchestrator of the transfer logic [avatar2/avatar2.py:241](). |
| `Target.read_register` | Protocol call to extract CPU state [avatar2/avatar2.py:259](). |
| `Target.write_register` | Protocol call to inject CPU state [avatar2/avatar2.py:260](). |
| `Target.read_memory` | Protocol call to extract RAM/Flash segments [avatar2/avatar2.py:269](). |
| `Target.write_memory` | Protocol call to inject RAM/Flash segments [avatar2/avatar2.py:270](). |

**Data Migration Sequence**
```mermaid
sequenceDiagram
    participant A as Avatar (avatar2.py)
    participant T1 as Source Target
    participant T2 as Destination Target

    A->>T1: read_register(reg)
    T1-->>A: value
    A->>T2: write_register(reg, value)
    
    loop for each MemoryRange in synced_ranges
        A->>T1: read_memory(addr, size)
        T1-->>A: data
        A->>T2: write_memory(addr, data)
    end
```
**Sources:** [avatar2/avatar2.py:241-271]()

---

## Orchestrator Plugin

The Orchestrator plugin provides a high-level framework for defining execution "transitions" between targets. It automates the process of stopping execution on one target, transferring state, and resuming on another based on breakpoints.

### Key Components

| Class / Function | Description |
| --- | --- |
| `Transition` | A data class defining a trigger point (address), source target, destination target, and synchronization requirements [avatar2/plugins/orchestrator.py:26-39](). |
| `add_transition()` | Registers a new `Transition` in the `avatar.transitions` dictionary [avatar2/plugins/orchestrator.py:72-83](). |
| `start_orchestration()` | Initializes targets and begins execution on the `start_target` [avatar2/plugins/orchestrator.py:115-124](). |
| `transition_callback()` | The core logic triggered by a `BreakpointHitMessage`. It executes the state transfer and resumes the next target [avatar2/plugins/orchestrator.py:49-70](). |
| `OrchestrationStopReason` | Enum defining why orchestration halted (e.g., `USER_REQUESTED`, `TARGET_EXITED`) [avatar2/plugins/orchestrator.py:19-23](). |

### Orchestration Lifecycle
The orchestrator relies on the `Watchmen` system to hook into `BreakpointHit` events. When a target hits a breakpoint that matches a registered transition address, the orchestrator intervenes.

**Orchestration Logic Mapping**
```mermaid
graph TD
    subgraph "Avatar Object"
        AV["Avatar Class"]
        TRANS["transitions { (addr, target): Transition }"]
    end

    subgraph "Orchestrator Plugin Entities"
        TR_FUNC["transition_callback()"]
        START["start_orchestration()"]
        STOP["stop_orchestration()"]
    end

    subgraph "Event System"
        WM["Watchmen"]
        BKPT_MSG["BreakpointHitMessage"]
    end

    START -->|Sets Up| WM
    WM -->|Triggers| TR_FUNC
    BKPT_MSG -.->|Input to| TR_FUNC
    TR_FUNC -->|Consults| TRANS
    TR_FUNC -->|Calls| TS["transfer_state()"]
    TS -->|Resumes| NT["Next Target"]
```

### Automated Multi-Target Execution Flow

1.  **Setup**: Load the plugin via `avatar.load_plugin('orchestrator')` [avatar2/plugins/orchestrator.py:143]().
2.  **Define Transitions**: Use `avatar.add_transition(address, from_target, to_target)` to specify where execution should switch targets [avatar2/plugins/orchestrator.py:72]().
3.  **Execution**: Call `avatar.start_orchestration()`. This enables breakpoints on all transition addresses across all targets [avatar2/plugins/orchestrator.py:102](), [avatar2/plugins/orchestrator.py:115]().
4.  **Handling Hits**: When a breakpoint is hit, `transition_callback` is invoked. It checks if the address and origin target match a transition. If so, it calls `transfer_state()` and resumes the `to_target` [avatar2/plugins/orchestrator.py:53-66]().

**Sources:** [avatar2/plugins/orchestrator.py:1-165]()

---

## Instruction Forwarder Plugin

Building upon the Orchestrator, the `instruction_forwarder` plugin automates the creation of transitions for specific instructions that cannot be emulated on a particular target (e.g., hardware-specific instructions in QEMU).

### Functionality
The `forward_instructions()` function disassembles a memory region and automatically adds transitions to move execution to a hardware target for specific "unemulated" instructions, and then transitions back to the emulator for the subsequent instruction [avatar2/plugins/instruction_forwarder.py:6-34]().

- **Input**: A source target, a destination target, and a `MemoryRange`.
- **Logic**: Uses Capstone to find instructions (defaulting to `arch.unemulated_instructions`) [avatar2/plugins/instruction_forwarder.py:25-27]().
- **Result**: Creates a pair of transitions:
    1.  `addr`: `from_target` -> `to_target` [avatar2/plugins/instruction_forwarder.py:30-31]().
    2.  `addr + size`: `to_target` -> `from_target` [avatar2/plugins/instruction_forwarder.py:32-33]().

**Sources:** [avatar2/plugins/instruction_forwarder.py:1-40]()

---

# Page: Targets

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

# Page: QemuTarget & PyPandaTarget

# QemuTarget & PyPandaTarget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/targets/pypanda_target.py](avatar2/targets/pypanda_target.py)
- [avatar2/targets/qemu_target.py](avatar2/targets/qemu_target.py)
- [tests/test_pypandatarget.py](tests/test_pypandatarget.py)

</details>



This page describes the implementation and usage of `QemuTarget` and `PyPandaTarget` within the Avatar² framework. These targets provide high-performance emulation capabilities, specialized peripheral attachment via `avatar-rmemory` and `avatar-pyperipheral`, and advanced analysis features through the PANDA framework.

## QemuTarget

`QemuTarget` is a core target implementation that manages a QEMU process configured as a "configurable machine." This machine type allows Avatar² to dynamically define the memory layout and peripheral devices at runtime via a JSON configuration file.

### Initialization and Configuration
When a `QemuTarget` is initialized, it gathers parameters for the QEMU binary, CPU model, and communication ports [avatar2/targets/qemu_target.py:21-39](). It defaults to using the architecture-specific QEMU and GDB executables defined in the `Arch` classes [avatar2/targets/qemu_target.py:44-60]().

Key configuration steps include:
1.  **JSON Config Generation**: The `generate_qemu_config` method converts the Avatar² memory layout into a JSON format understood by the `configurable` QEMU machine [avatar2/targets/qemu_target.py:171-186]().
2.  **Command Line Assembly**: The `assemble_cmd_line` method constructs the execution string, including flags for the JSON config (`-kernel`), GDB server (`-gdb`), and QMP (`-qmp`) [avatar2/targets/qemu_target.py:84-113]().
3.  **Protocol Setup**: It utilizes `GDBProtocol` for execution control and `QMPProtocol` for monitor commands [avatar2/targets/qemu_target.py:5-6]().

### Specialized Devices
Avatar² extends QEMU with custom devices to facilitate memory forwarding and Python-based emulation:

| Device | Purpose | Implementation Detail |
| --- | --- | --- |
| `avatar-rmemory` | Forwards MMIO accesses to Avatar² over POSIX message queues. | Uses `RemoteMemoryProtocol` with RX/TX queues named after the target [avatar2/targets/qemu_target.py:73-74, 205-211](). |
| `avatar-pyperipheral` | Allows Python classes to implement peripheral logic directly. | Configured with `python_peripheral` and `inline_module` properties in the JSON config [avatar2/targets/qemu_target.py:161-162, 191](). |

### QemuTarget Component Interaction
The following diagram illustrates how the `QemuTarget` class interacts with the underlying QEMU process and protocols.

**Title: QemuTarget Orchestration Flow**
```mermaid
graph TD
    subgraph "Avatar² Process"
        QT["QemuTarget"]
        GDBP["GDBProtocol"]
        QMPP["QMPProtocol"]
        RMP["RemoteMemoryProtocol"]
        JSON["Config Generator"]
    end

    subgraph "QEMU Process"
        QM["Configurable Machine"]
        ARMEM["avatar-rmemory"]
        PYPER["avatar-pyperipheral"]
        GDBS["GDB Stub"]
        QMPS["QMP Server"]
    end

    QT -->|"generate_qemu_config()"| JSON
    JSON -->|"_conf.json"| QM
    QT -->|"assemble_cmd_line()"| QM
    GDBP <-->|"TCP/Unix Socket"| GDBS
    QMPP <-->|"TCP/Unix Socket"| QMPS
    RMP <-->|"POSIX Message Queues"| ARMEM
```
Sources: [avatar2/targets/qemu_target.py:5-12](), [avatar2/targets/qemu_target.py:84-113](), [avatar2/targets/qemu_target.py:171-186](), [avatar2/targets/qemu_target.py:205-215]()

---

## PyPandaTarget

`PyPandaTarget` inherits from `PandaTarget` and integrates the PANDA (Platform for Architecture-Neutral Dynamic Analysis) framework via the `pandare` Python library [avatar2/targets/pypanda_target.py:10-15]().

### Execution and Lifecycle
Unlike `QemuTarget`, which spawns QEMU as a separate process, `PyPandaTarget` typically runs PANDA within a background thread using the `pandare` API [avatar2/targets/pypanda_target.py:69-70](). 

*   **Initialization**: The `init` method sets up the PANDA instance with architecture-specific arguments and custom signal handlers to ensure Avatar² can intercept interrupts (like Ctrl+C) [avatar2/targets/pypanda_target.py:42-67]().
*   **Shutdown**: It ensures the analysis is ended and the background thread is joined before completing the target shutdown [avatar2/targets/pypanda_target.py:30-39]().

### Analysis Features
`PyPandaTarget` exposes PANDA's powerful instrumentation capabilities directly to Avatar²:

1.  **Callbacks**: Register functions to trigger on specific PANDA events (e.g., `mmio_before_write`) using `register_callback` [avatar2/targets/pypanda_target.py:76-91]().
2.  **Hooks**: Add code execution hooks at specific addresses using `add_hook`. These default to the `before_block_exec` callback type [avatar2/targets/pypanda_target.py:101-113]().
3.  **Raw Memory Access**: While standard `read_memory` uses protocols, `PyPandaTarget` can perform "raw" physical memory access directly through the PANDA API [avatar2/targets/pypanda_target.py:118-131]().

### PyPandaTarget Implementation Mapping
This diagram maps the high-level PANDA analysis concepts to the specific methods and attributes in `PyPandaTarget`.

**Title: PyPandaTarget Code Entity Mapping**
```mermaid
graph LR
    subgraph "PANDA API (pandare)"
        P_RUN["panda.run()"]
        P_CB["panda.register_callback()"]
        P_HOOK["panda.hook()"]
        P_MEM["physical_memory_read/write"]
    end

    subgraph "PyPandaTarget Entities"
        PPT["PyPandaTarget Class"]
        T_INIT["init()"]
        T_REG_CB["register_callback()"]
        T_ADD_HK["add_hook()"]
        T_RAW_MEM["read_memory(raw=True)"]
        T_THREAD["_thread"]
    end

    T_INIT --> T_THREAD
    T_THREAD --> P_RUN
    T_REG_CB --> P_CB
    T_ADD_HK --> P_HOOK
    T_RAW_MEM --> P_MEM
```
Sources: [avatar2/targets/pypanda_target.py:42-72](), [avatar2/targets/pypanda_target.py:76-91](), [avatar2/targets/pypanda_target.py:101-113](), [avatar2/targets/pypanda_target.py:118-131]()

### Usage Example: Nucleo USART Analysis
In integration tests, `PyPandaTarget` is used to emulate an ARM Cortex-M3 device while monitoring MMIO writes to a USART peripheral [tests/test_pypandatarget.py:38-51]().

```python
# Example of registering a callback in PyPandaTarget
def cb(env, pc, addr, size, buf):
    if addr == 0x40004404: # USART Data Register
        print(f"Write to USART: {buf[0]}")

panda.register_callback('mmio_before_write', cb)
```
Sources: [tests/test_pypandatarget.py:95-101]()

## Comparison of Key Features

| Feature | QemuTarget | PyPandaTarget |
| --- | --- | --- |
| **Process Model** | External Subprocess [avatar2/targets/qemu_target.py:69]() | Threaded via `pandare` [avatar2/targets/pypanda_target.py:69]() |
| **Config Format** | JSON (configurable machine) [avatar2/targets/qemu_target.py:79]() | JSON (via `Panda` args) [avatar2/targets/pypanda_target.py:50-54]() |
| **Instrumentation** | GDB/Breakpoints [avatar2/targets/qemu_target.py:96]() | Callbacks/Hooks/Plugins [avatar2/targets/pypanda_target.py:76-113]() |
| **Memory Forwarding** | `avatar-rmemory` [avatar2/targets/qemu_target.py:205]() | `PyPeripheral` integration [tests/test_pypandatarget.py:50]() |

Sources: [avatar2/targets/qemu_target.py:69, 79, 96, 205](), [avatar2/targets/pypanda_target.py:50-54, 69, 76-113](), [tests/test_pypandatarget.py:50]()

---

# Page: GDBTarget & OpenOCDTarget

# GDBTarget & OpenOCDTarget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/protocols/jlink.py](avatar2/protocols/jlink.py)
- [avatar2/targets/gdb_target.py](avatar2/targets/gdb_target.py)
- [avatar2/targets/jlink_target.py](avatar2/targets/jlink_target.py)
- [avatar2/targets/openocd_target.py](avatar2/targets/openocd_target.py)
- [handbook/0x02_targets.md](handbook/0x02_targets.md)
- [tests/smoke/target_wait.py](tests/smoke/target_wait.py)

</details>



This page details the implementation and usage of `GDBTarget` and `OpenOCDTarget`. These targets provide the primary mechanisms for interfacing Avatar² with existing debuggers and physical hardware. While `GDBTarget` acts as a flexible bridge to any GDB-compatible stub, `OpenOCDTarget` extends this capability to orchestrate OpenOCD instances for low-level hardware access via JTAG or SWD.

## GDBTarget

`GDBTarget` is designed to connect to an existing `gdbserver` instance. This instance can be running on the local host, a remote system, or within an embedded device. It supports multiple connection mediums, including TCP/IP, Unix sockets, and Serial interfaces [avatar2/targets/gdb_target.py:8-21]().

### Implementation and Data Flow

The `GDBTarget` class inherits from the base `Target` class and primarily serves as a wrapper for the `GDBProtocol` [avatar2/targets/gdb_target.py:7-23](). Unlike targets that spawn their own emulator (like `QemuTarget`), `GDBTarget` focuses on establishing a communication channel to a pre-existing endpoint.

#### Connection Lifecycle
1.  **Initialization**: Upon calling `init()`, the target instantiates a `GDBProtocol` object [avatar2/targets/gdb_target.py:40-49]().
2.  **Connection Establishment**: Depending on the configuration, it calls one of the following `GDBProtocol` methods:
    *   `remote_connect(ip, port)` for TCP [avatar2/targets/gdb_target.py:60]().
    *   `remote_connect_unix(path)` for Unix Sockets [avatar2/targets/gdb_target.py:55]().
    *   `remote_connect_serial(device, baud, parity)` for Serial connections [avatar2/targets/gdb_target.py:65-67]().
3.  **Local Execution**: If `local_binary` is provided, the target can debug a local process directly rather than connecting to a remote stub [avatar2/targets/gdb_target.py:53-72]().
4.  **Protocol Mapping**: The initialized GDB protocol is assigned to all protocol roles (execution, memory, registers) [avatar2/targets/gdb_target.py:74]().

### Code Entity Mapping: GDBTarget

The following diagram illustrates how the `GDBTarget` class interacts with the `GDBProtocol` and the underlying connection types.

**Diagram: GDBTarget Architecture**
```mermaid
graph TD
    subgraph "Avatar² Framework"
        A["Avatar"] -- "add_target()" --> GT["GDBTarget"]
        GT -- "instantiates" --> GP["GDBProtocol"]
    end

    subgraph "Connection Methods"
        GP -- "remote_connect()" --> TCP["TCP/IP Socket"]
        GP -- "remote_connect_unix()" --> US["Unix Domain Socket"]
        GP -- "remote_connect_serial()" --> SER["Serial /dev/tty"]
    end

    subgraph "External Endpoints"
        TCP -.-> GS1["gdbserver (Remote)"]
        US -.-> GS2["gdbserver (Local)"]
        SER -.-> GS3["Embedded HW GDB Stub"]
    end

    GT -- "init()" --> GP
    GT -- "wait()" --> GP
```
Sources: [avatar2/targets/gdb_target.py:40-80](), [handbook/0x02_targets.md:67-72]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `gdb_executable` | str | Arch Default | Path to the GDB binary [avatar2/targets/gdb_target.py:25-26](). |
| `gdb_ip` | str | '127.0.0.1' | IP address of the remote gdbserver [avatar2/targets/gdb_target.py:28](). |
| `gdb_port` | int | 3333 | TCP port of the remote gdbserver [avatar2/targets/gdb_target.py:29](). |
| `serial` | bool | False | If True, use serial connection instead of TCP [avatar2/targets/gdb_target.py:34](). |
| `gdb_serial_device` | str | '/dev/ttyACM0' | Device path for serial connection [avatar2/targets/gdb_target.py:31](). |
| `local_binary` | str | None | Path to a local binary for native debugging [avatar2/targets/gdb_target.py:35](). |

Sources: [avatar2/targets/gdb_target.py:8-21](), [handbook/0x02_targets.md:76-85]()

---

## OpenOCDTarget

The `OpenOCDTarget` provides hardware-level debugging by managing an [OpenOCD](http://openocd.org/) process. It is unique because it simultaneously utilizes two different protocols to interact with the hardware: `GDBProtocol` for standard execution control and `OpenOCDProtocol` (via Telnet/TCL) for hardware-specific "monitor" commands (e.g., JTAG tap reset, flash programming) [avatar2/targets/openocd_target.py:72-73]().

### Dual-Protocol Setup

When `init()` is called on an `OpenOCDTarget`, it performs the following steps:
1.  **Spawn OpenOCD**: It initializes `OpenOCDProtocol`, which starts the OpenOCD daemon using the provided `openocd_script` [avatar2/targets/openocd_target.py:41-46]().
2.  **TCL Connection**: It connects to the OpenOCD TCL/Telnet port (default 6666) to send low-level commands [avatar2/targets/openocd_target.py:48-49]().
3.  **GDB Connection**: It initializes a `GDBProtocol` and connects it to the GDB port exposed by OpenOCD (default 3333) [avatar2/targets/openocd_target.py:51-56]().
4.  **Target Reset**: Unless the script specifically contains "reset halt", the target explicitly calls `openocd.reset()` to ensure the hardware is in a known state [avatar2/targets/openocd_target.py:57-70]().

### Code Entity Mapping: OpenOCD Orchestration

This diagram shows how `OpenOCDTarget` manages two separate protocols to control a single physical device.

**Diagram: OpenOCDTarget Protocol Interaction**
```mermaid
graph DT
    subgraph "Avatar² Target Layer"
        OOT["OpenOCDTarget"]
    end

    subgraph "Protocol Layer"
        OOT -- "protocols.monitor" --> OOP["OpenOCDProtocol"]
        OOT -- "protocols.execution" --> GP["GDBProtocol"]
    end

    subgraph "External Process"
        OPENOCD["OpenOCD Process"]
        OOP -- "TCL Port (6666)" --> OPENOCD
        GP -- "GDB Port (3333)" --> OPENOCD
    end

    subgraph "Hardware"
        OPENOCD -- "JTAG / SWD" --> HW["Physical Target"]
    end

    style OOT stroke-width:2px
    style OPENOCD stroke-dasharray: 5 5
```
Sources: [avatar2/targets/openocd_target.py:40-75](), [handbook/0x02_targets.md:90-92]()

### Implementation Details

The `OpenOCDTarget` class handles the lifecycle of the background OpenOCD process. It uses the architecture's default OpenOCD executable if none is provided [avatar2/targets/openocd_target.py:26-27]().

Key methods:
*   `__init__`: Stores configuration for both OpenOCD (TCL port, script path) and the GDB client (executable, port) [avatar2/targets/openocd_target.py:16-37]().
*   `init()`: The core orchestration logic that sequences the startup of the OpenOCD process and the subsequent GDB connection [avatar2/targets/openocd_target.py:40-75]().

### Configuration Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `openocd_script` | str | **Mandatory** | Path to the OpenOCD configuration file (.cfg) [avatar2/targets/openocd_target.py:29](). |
| `tcl_port` | int | 6666 | Port for the OpenOCD TCL machine interface [avatar2/targets/openocd_target.py:34](). |
| `gdb_port` | int | 3333 | Port where OpenOCD will host its gdbserver [avatar2/targets/openocd_target.py:36](). |
| `executable` | str | Arch Default | Path to the `openocd` binary [avatar2/targets/openocd_target.py:26-27](). |
| `additional_args` | list | [] | Extra flags passed to the OpenOCD process [avatar2/targets/openocd_target.py:30](). |

Sources: [avatar2/targets/openocd_target.py:16-22](), [handbook/0x02_targets.md:94-102]()

---

# Page: JLinkTarget, InceptionTarget & UnicornTarget

# JLinkTarget, InceptionTarget & UnicornTarget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/arm/unicorn_caller.py](avatar2/plugins/arm/unicorn_caller.py)
- [avatar2/protocols/inception.py](avatar2/protocols/inception.py)
- [avatar2/protocols/jlink.py](avatar2/protocols/jlink.py)
- [avatar2/protocols/unicorn_protocol.py](avatar2/protocols/unicorn_protocol.py)
- [avatar2/targets/inception_target.py](avatar2/targets/inception_target.py)
- [avatar2/targets/jlink_target.py](avatar2/targets/jlink_target.py)
- [avatar2/targets/unicorn_target.py](avatar2/targets/unicorn_target.py)
- [handbook/0x02_targets.md](handbook/0x02_targets.md)
- [tests/inception/README.md](tests/inception/README.md)

</details>



This page details three specialized target implementations in Avatar²: the **JLinkTarget** for SEGGER hardware debugging, the **InceptionTarget** for high-speed Cortex-M3 hardware access, and the **UnicornTarget** for in-process CPU emulation with memory forwarding capabilities.

## 1. JLinkTarget

The `JLinkTarget` provides direct access to physical hardware via SEGGER J-Link debug probes. Unlike the `OpenOCDTarget`, it does not require complex configuration scripts for each device, instead leveraging the extensive device database provided by SEGGER [handbook/0x02_targets.md:103-105](). It uses the `pylink-square` library to communicate with the J-Link hardware [avatar2/protocols/jlink.py:4]().

### Implementation and Data Flow
The target initializes a `JLinkProtocol` which runs a background thread to poll the target state. Because the J-Link SDK does not provide asynchronous notifications for target halts, the protocol must manually poll the device state [avatar2/protocols/jlink.py:81-87]().

**Target-Protocol Interaction:**
- **Initialization**: `JLinkTarget.init()` instantiates `JLinkProtocol` and sets it as the provider for all protocol interfaces (execution, memory, registers) [avatar2/targets/jlink_target.py:27-30]().
- **State Management**: The `run()` loop in `JLinkProtocol` polls `jlink.halted()`. If a transition from `RUNNING` to `STOPPED` is detected, it pushes an `UpdateStateMessage` to the Avatar `fast_queue` [avatar2/protocols/jlink.py:89-96]().
- **Breakpoint Detection**: If halted, the protocol checks if the current PC matches a known breakpoint using `jlink.breakpoint_find(pc)` and dispatches a `BreakpointHitMessage` [avatar2/protocols/jlink.py:99-103]().

### JLink System Architecture
The following diagram illustrates the relationship between the Avatar² target, the protocol thread, and the underlying hardware via the J-Link library.

**JLink Component Map**
```mermaid
graph TD
    subgraph "Avatar2 Process"
        A["JLinkTarget"] -- "init()" --> B["JLinkProtocol (Thread)"]
        B -- "jlink.connect()" --> C["pylink.JLink"]
        B -- "poll state" --> C
        C -- "UpdateStateMessage" --> D["Avatar.fast_queue"]
    end
    subgraph "External"
        C -- "USB/TCP" --> E["SEGGER J-Link Probe"]
        E -- "SWD/JTAG" --> F["Physical Target MCU"]
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
Sources: [avatar2/targets/jlink_target.py:12-43](), [avatar2/protocols/jlink.py:21-117]()

## 2. InceptionTarget

The `InceptionTarget` is designed for low-latency security testing of Cortex-M3 firmware. It interfaces with the Inception framework's custom hardware debugger to provide significantly higher memory throughput compared to standard JTAG/GDB setups [tests/inception/README.md:3-6]().

### Key Characteristics
- **Low Latency**: Optimized for high-speed read/write operations (e.g., ~40 KB/sec read, ~72 KB/sec write) [tests/inception/README.md:17-19]().
- **Protocol**: Implemented via `InceptionProtocol`, which uses `pyusb` to communicate with the Inception-debugger hardware (Vendor ID: `0x04b4`, Product ID: `0x00f1`) [avatar2/protocols/inception.py:31-37]().
- **Cortex-M3 Specialization**: Specifically utilizes the `IPCortexM3` class for register and execution control [avatar2/targets/inception_target.py:38-42]().

### Data Flow
1. **Connection**: `InceptionProtocol.connect()` finds the USB device and claims the interfaces [avatar2/protocols/inception.py:76-118]().
2. **Memory Access**: Bypasses standard GDB serial protocols to perform bulk transfers over USB endpoints `0x01` (OUT) and `0x81` (IN) [avatar2/protocols/inception.py:103-111]().
3. **Interrupts**: Monitors endpoint `0x82` for hardware-generated IRQ notifications [avatar2/protocols/inception.py:113-116]().

Sources: [avatar2/targets/inception_target.py:6-61](), [avatar2/protocols/inception.py:24-122](), [tests/inception/README.md:1-31]()

## 3. UnicornTarget

The `UnicornTarget` provides in-process emulation using the Unicorn Engine. It is particularly useful for executing small code snippets or performing "playground" execution without the overhead of a full system emulator like QEMU.

### Memory Forwarding and Hooks
The `UnicornProtocol` integrates tightly with Avatar²'s memory layout. During initialization, it iterates through all `avatar.memory_ranges` and maps them into the Unicorn instance [avatar2/protocols/unicorn_protocol.py:62-71]().
- **Local Memory**: Ranges backed by files are pre-loaded using `uc.mem_write()` [avatar2/protocols/unicorn_protocol.py:73-75]().
- **Forwarded Memory**: Ranges marked as `forwarded` are registered with a `UC_HOOK_MEM_VALID` hook. When the emulator accesses these addresses, the protocol triggers a memory request to other targets via Avatar² [avatar2/protocols/unicorn_protocol.py:77-79]().

### Execution Control
The `UnicornWorker` (a background thread) manages the emulation lifecycle. It listens for `UnicornWorkerEmuStartMessage` to begin execution via `uc.emu_start()` [avatar2/protocols/unicorn_protocol.py:29-31, 86-88]().

### Unicorn Execution Workflow
This diagram maps the Python classes to the execution and memory hook flow.

**UnicornTarget Execution Flow**
```mermaid
graph LR
    subgraph "Target Control"
        UT["UnicornTarget"] -- "cont()" --> UP["UnicornProtocol"]
        UP -- "put(EmuStart)" --> WQ["_worker_queue"]
    end
    
    subgraph "Emulation Thread"
        W["UnicornWorker"] -- "get()" --> WQ
        W -- "uc.emu_start()" --> UE["Unicorn Engine"]
        UE -- "Invalid Memory Access" --> FH["_forward_hook"]
        FH -- "RemoteMemoryRead" --> AM["Avatar Orchestrator"]
    end

    subgraph "Avatar Memory Space"
        AM -- "Fetch from Hardware" --> HW["Other Target (e.g. JLink)"]
    end
```
Sources: [avatar2/targets/unicorn_target.py:5-23](), [avatar2/protocols/unicorn_protocol.py:34-114]()

## 4. Summary Table of Target Properties

| Feature | JLinkTarget | InceptionTarget | UnicornTarget |
| :--- | :--- | :--- | :--- |
| **Backend** | pylink-square / SEGGER | Inception USB Debugger | Unicorn Engine |
| **Execution** | Hardware (Physical) | Hardware (Physical) | Emulated (In-process) |
| **Primary Use** | General HW Debugging | High-speed testing | Rapid prototyping / Callbacks |
| **Arch Support** | Multi-Arch (via SEGGER) | ARM Cortex-M3 | Multi-Arch (Unicorn) |
| **Communication** | USB / J-Link SDK | USB (Raw Endpoints) | C-Bindings (Direct) |

### Comparison of Key Methods

| Method | JLinkProtocol | InceptionProtocol | UnicornProtocol |
| :--- | :--- | :--- | :--- |
| `set_breakpoint` | `jlink.breakpoint_set` [138]() | (Not fully shown) | `uc.hook_add(UC_HOOK_CODE)` [138]() |
| `read_memory` | `jlink.memory_read` [187]() | USB Endpoint 0x81 [108]() | `uc.mem_read` [204]() |
| `write_memory` | `jlink.memory_write` [172]() | USB Endpoint 0x01 [103]() | `uc.mem_write` [223]() |

Sources: [avatar2/protocols/jlink.py:118-190](), [avatar2/protocols/inception.py:103-111](), [avatar2/protocols/unicorn_protocol.py:115-225]()

---

# Page: Protocols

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

# Page: GDB Protocol

# GDB Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/protocols/gdb.py](avatar2/protocols/gdb.py)

</details>



The `GDBProtocol` and its companion `GDBResponseListener` provide the primary interface for interacting with targets that expose a GDB server. This implementation leverages the GDB Machine Interface (MI2) to provide a robust, programmatic way to control execution, inspect memory, and manage registers.

## Architecture Overview

The GDB protocol implementation is split into two main components: the `GDBProtocol` class, which handles outgoing commands and high-level logic, and the `GDBResponseListener` thread, which asynchronously processes incoming MI2 responses from the GDB controller.

### Component Interaction

The following diagram illustrates the flow of a command from the `GDBProtocol` through the `GDBResponseListener` and back.

**GDB Command and Response Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User requests memory read"]
    end

    subgraph "Code Entity Space"
        GDBP["GDBProtocol (gdb.py)"]
        GC["pygdbmi.gdbcontroller"]
        GRL["GDBResponseListener (gdb.py)"]
        AQ["Avatar Queue"]
    end

    UserAction --> GDBP
    GDBP -- "get_token()" --> GRL
    GDBP -- "write_payload(token + cmd)" --> GC
    GC -- "raw MI2 output" --> GRL
    GRL -- "parse_async_notify()" --> AQ
    GRL -- "Condition.notify() (Sync)" --> GDBP
    
    style GDBP stroke-width:2px
    style GRL stroke-width:2px
```
Sources: [avatar2/protocols/gdb.py:28-60](), [avatar2/protocols/gdb.py:307-330]()

## GDBResponseListener: The Event Loop

The `GDBResponseListener` is a dedicated thread that continuously polls the GDB controller for output. It distinguishes between synchronous responses (replies to specific commands) and asynchronous notifications (events like breakpoints or state changes).

### Token-Based Synchronization
For synchronous commands, the protocol uses a token system. When `GDBProtocol` sends a command, it requests a unique token from the listener via `get_token()` [avatar2/protocols/gdb.py:62-67](). The MI2 command is then prefixed with this token. When the listener receives a response with a matching token, it stores the result in `_sync_responses` and signals the waiting `GDBProtocol` thread using a `Condition` variable [avatar2/protocols/gdb.py:177-195]().

### Async Notify Handling
Asynchronous messages (e.g., `*stopped`, `*running`) are parsed by `parse_async_notify()` [avatar2/protocols/gdb.py:69-149](). These are converted into `AvatarMessage` types such as `UpdateStateMessage`, `BreakpointHitMessage`, or `SyscallCatchedMessage` and pushed onto the Avatar message queues [avatar2/protocols/gdb.py:21-25]().

**State Transition Mapping**
| GDB MI2 Message | Payload Reason | Avatar Message | Target State |
| --- | --- | --- | --- |
| `*stopped` | `breakpoint-hit` | `BreakpointHitMessage` | `STOPPED` |
| `*stopped` | `end-stepping-range` | `UpdateStateMessage` | `STOPPED` |
| `*stopped` | `exited-normally` | `UpdateStateMessage` | `EXITED` |
| `*running` | N/A | `UpdateStateMessage` | `RUNNING` |

Sources: [avatar2/protocols/gdb.py:101-145](), [avatar2/protocols/gdb.py:204-225]()

## Memory and Register Operations

The protocol implements high-level methods for memory and register access, often involving architecture-specific logic.

### Memory Chunking
To prevent GDB or the underlying transport from crashing on large memory requests, `GDBProtocol` implements chunking in `read_memory` and `write_memory`.
- **Read**: Requests are split into chunks defined by `self._chunk_size` [avatar2/protocols/gdb.py:465-495]().
- **Write**: Data is written in smaller segments to ensure reliability [avatar2/protocols/gdb.py:503-529]().

### Special Registers
Registers are handled via `read_register` and `write_register`. However, some architectures require special handling (e.g., x86 floating point or ARM system registers).
- `GDBProtocol` checks if a register is "special" by querying the architecture object [avatar2/protocols/gdb.py:431-435]().
- If special, it uses `evaluate_expression` (mapping to the GDB `data-evaluate-expression` MI command) to retrieve or set the value [avatar2/protocols/gdb.py:441-445]().

Sources: [avatar2/protocols/gdb.py:421-463](), [avatar2/protocols/gdb.py:465-530]()

## Console Collection

The protocol can capture GDB's internal console output, which is often useful for debugging the GDB session itself or capturing output from GDB scripts.
- `enable_console_collection()` sets a flag in the listener [avatar2/protocols/gdb.py:292-295]().
- When MI2 responses of type `console` arrive, `collect_console_output()` appends them to a buffer [avatar2/protocols/gdb.py:158-159]().
- The user can retrieve this via `get_console_output()` [avatar2/protocols/gdb.py:297-305]().

## Architecture Integration

The `GDBProtocol` is tightly coupled with Avatar²'s architecture definitions. During initialization, it uses the architecture's register map to inform GDB of the expected register set.

**Register and Arch Interaction**
```mermaid
graph LR
    subgraph "Architecture (archs/)"
        ARM["ARM Architecture"]
        REGS["Register Map"]
    end

    subgraph "GDB Protocol"
        GP["GDBProtocol"]
        RR["read_register()"]
        WR["write_register()"]
    end

    GP -- "queries" --> ARM
    RR -- "looks up index" --> REGS
    WR -- "validates size" --> REGS
```
Sources: [avatar2/protocols/gdb.py:421-430](), [avatar2/protocols/gdb.py:19-20]()

## Key Implementation Details

### Execution Control
Execution is managed through MI2 commands:
- `cont()`: `-exec-continue` [avatar2/protocols/gdb.py:532-537]()
- `stop()`: `-exec-interrupt` [avatar2/protocols/gdb.py:539-544]()
- `step()`: `-exec-step` (or `-exec-next-instruction` if `instruction` is True) [avatar2/protocols/gdb.py:546-554]()

### Breakpoints
The protocol supports software breakpoints and watchpoints:
- `set_breakpoint()`: Uses `-break-insert` [avatar2/protocols/gdb.py:556-578]().
- `set_watchpoint()`: Uses `-break-watch` with support for read, write, or access types [avatar2/protocols/gdb.py:588-614]().

### Connection Management
The protocol supports connecting via TCP/IP or Serial.
- `remote_connect()`: Sends `-target-select remote <addr>:<port>` [avatar2/protocols/gdb.py:348-360]().
- `remote_connect_serial()`: Configures baud rate and connects to a TTY device [avatar2/protocols/gdb.py:362-378]().

Sources: [avatar2/protocols/gdb.py:307-378](), [avatar2/protocols/gdb.py:532-614]()

---

# Page: OpenOCD Protocol

# OpenOCD Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/protocols/openocd.py](avatar2/protocols/openocd.py)

</details>



The `OpenOCDProtocol` provides a machine-level interface to OpenOCD, leveraging its TCL server to perform fine-grained target control, memory operations, and hardware tracing. Unlike the standard GDB protocol, the OpenOCD TCL interface allows for asynchronous target notifications and raw access to JTAG/SWD transport layers.

## Architecture and Process Management

The protocol manages an external OpenOCD process and communicates with it via a Telnet-based TCL interface (typically on port 6666). It inherits from `threading.Thread` to maintain a persistent background listener loop for asynchronous events.

### Lifecycle and Connection
1.  **Initialization**: The constructor `__init__` prepares the command line arguments, including the mandatory `mem_helper.tcl` script and specified configuration files [avatar2/protocols/openocd.py:25-97]().
2.  **Process Spawn**: It starts the OpenOCD process using `subprocess.Popen`, redirecting output to `openocd_out.txt` and `openocd_err.txt` [avatar2/protocols/openocd.py:92-96]().
3.  **Connection**: The `connect()` method establishes a `telnetlib` connection to the TCL port. It verifies the connection with an `ocd_echo` command before starting the background listener thread [avatar2/protocols/openocd.py:100-128]().
4.  **Notifications**: Once connected, it enables asynchronous notifications via `tcl_notifications on` [avatar2/protocols/openocd.py:123]().

### Component Interaction Diagram
This diagram shows how the `OpenOCDProtocol` class bridges the Avatar² core with the external `openocd` binary.

```mermaid
graph TD
    subgraph "Avatar2 Process"
        A["Avatar Core"] -- "manages" --> T["OpenOCDTarget"]
        T -- "owns" --> P["OpenOCDProtocol (Thread)"]
        P -- "in_queue / out_queue" --> L["Listener Loop (run)"]
        P -- "trace_queue" --> CS["CoreSightProtocol"]
    end

    subgraph "External Process"
        O["openocd binary"]
        O -- "TCL Server (Port 6666)" <--> P
        O -- "GDB Server (Port 3333)" <--> G["GDBProtocol"]
    end

    O -- "JTAG/SWD" --> HW["Hardware Target"]
```
Sources: [avatar2/protocols/openocd.py:25-76](), [avatar2/protocols/openocd.py:92-96](), [avatar2/protocols/openocd.py:114-123]()

## Command Execution and Synchronization

The protocol implements a synchronous command execution pattern on top of an asynchronous telnet stream using a `cmd_lock`.

### Synchronous Execution Flow
The `execute_command(cmd)` function:
1.  Acquires `self.cmd_lock` to ensure only one command is processed at a time [avatar2/protocols/openocd.py:236]().
2.  Sends the command string appended with the `END_OF_MSG` delimiter (`\x1a`) [avatar2/protocols/openocd.py:237]().
3.  Waits on `self.out_queue.get()` for the response dispatched by the background thread [avatar2/protocols/openocd.py:238]().

### Background Listener Loop
The `run()` method continuously reads from the telnet socket:
1.  It buffers incoming data until the `END_OF_MSG` character is encountered [avatar2/protocols/openocd.py:246-251]().
2.  **Target Notifications**: If the message starts with `type target_...`, it is passed to `handle_target_notification()` [avatar2/protocols/openocd.py:253-254]().
3.  **Command Responses**: Otherwise, the message is placed into `out_queue` to unblock a pending `execute_command` call [avatar2/protocols/openocd.py:256]().

### Code Entity Mapping: Execution Pipeline
| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| Command Lock | `self.cmd_lock` | Prevents race conditions on the TCL socket [avatar2/protocols/openocd.py:74]() |
| Message Delimiter | `END_OF_MSG` | Hex `0x1a` used to signal end of TCL response [avatar2/protocols/openocd.py:22]() |
| Dispatcher | `run()` | Thread loop processing raw telnet data [avatar2/protocols/openocd.py:241-258]() |
| Command Interface | `execute_command()` | Public API for sending TCL commands [avatar2/protocols/openocd.py:231-239]() |

Sources: [avatar2/protocols/openocd.py:231-258](), [avatar2/protocols/openocd.py:74]()

## Target Notifications and Tracing

OpenOCD provides real-time updates regarding the target's state. The protocol parses these via regex in `handle_target_notification`.

### Supported Notifications
*   **target_state**: Updates the internal target state (e.g., `STOPPED`, `RUNNING`) and pushes an `UpdateStateMessage` to the avatar fast queue [avatar2/protocols/openocd.py:158, 185-187]().
*   **target_reset**: Handles reset events, specifically transitioning the target to `STOPPED` if the reset mode is `halt` [avatar2/protocols/openocd.py:154, 170-172]().
*   **target_trace**: Captures hardware trace data (e.g., from ITM/DWT). Hex-encoded data is decoded and pushed into `self.trace_queue` [avatar2/protocols/openocd.py:156, 176-183]().
*   **target_event**: Logs generic OpenOCD events [avatar2/protocols/openocd.py:160, 189-191]().

### Trace Data Flow
```mermaid
sequenceDiagram
    participant HW as "Hardware (CoreSight)"
    participant OCD as "OpenOCD"
    participant P as "OpenOCDProtocol"
    participant TQ as "trace_queue"
    participant CS as "CoreSightProtocol"

    HW->>OCD: Raw Trace Packets
    OCD->>P: "type target_trace data [hex]"
    P->>P: handle_target_notification()
    P->>TQ: put(decoded_bytes)
    TQ->>CS: get() & parse
```
Sources: [avatar2/protocols/openocd.py:147-191](), [avatar2/protocols/openocd.py:68]()

## Memory Operations

The protocol provides direct memory access functions. These rely on the `mem_helper.tcl` script being loaded in OpenOCD to provide standardized memory access commands.

### Implementation Details
*   **Read Memory**: `read_memory(address, size, words=1)` calculates the number of chunks based on word size and executes `mdw` (memory display word) or similar TCL commands [avatar2/protocols/openocd.py:193-214]().
*   **Write Memory**: `write_memory(address, size, value, words=1)` uses `mww` (memory write word) commands. It handles value conversion from integers or raw bytes into the format expected by the TCL interface [avatar2/protocols/openocd.py:216-229]().

| Function | TCL Command Used | Description |
| :--- | :--- | :--- |
| `read_memory` | `mr{size}` / `md{size}` | Reads memory from address. Returns integer or list of integers [avatar2/protocols/openocd.py:193]() |
| `write_memory` | `mw{size}` | Writes a value to a specific memory address [avatar2/protocols/openocd.py:216]() |

Sources: [avatar2/protocols/openocd.py:193-229](), [avatar2/protocols/openocd.py:28]()

---

# Page: Remote Memory Protocol

# Remote Memory Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/protocols/remote_memory.py](avatar2/protocols/remote_memory.py)

</details>



The Remote Memory Protocol (RMP) is a high-performance Inter-Process Communication (IPC) mechanism used by Avatar² to facilitate memory forwarding between an emulator (such as QEMU) and the Avatar² orchestrator. It utilizes POSIX message queues to pass memory access requests and responses, allowing a target to "offload" memory operations at specific addresses to Avatar² for handling by other targets or Python-based peripheral models.

### Protocol Components and Data Structures

The protocol relies on fixed-size C-style structures defined using `ctypes` to ensure binary compatibility between the Python orchestrator and the native endpoint (e.g., a QEMU memory device).

#### Data Structures
The protocol defines two primary structures for communication:

| Structure | Purpose | Fields |
| --- | --- | --- |
| `RemoteMemoryReq` | Encapsulates a memory access request from the target. | `id`, `pc`, `address`, `value`, `size`, `operation` |
| `RemoteMemoryResp` | Encapsulates the result of a memory access sent back to the target. | `id`, `value`, `success` |

The `operation` field in `RemoteMemoryReq` is governed by the `Operation` enum:
* `READ` (0) [avatar2/protocols/remote_memory.py:14-14]()
* `WRITE` (1) [avatar2/protocols/remote_memory.py:15-15]()

**Sources:** [avatar2/protocols/remote_memory.py:13-35]()

---

### RemoteMemoryRequestListener

The `RemoteMemoryRequestListener` is a background thread responsible for monitoring the incoming POSIX message queue (`rx_queue`) for requests emitted by the target.

#### Request Deserialization Pipeline
1.  **Receive**: The thread calls `self._rx_queue.receive(0.5)` in a loop [avatar2/protocols/remote_memory.py:59-59]().
2.  **Lift**: It converts the raw buffer into a `RemoteMemoryReq` structure using `from_buffer_copy` [avatar2/protocols/remote_memory.py:63-63]().
3.  **Message Conversion**: Based on the `operation` type, it instantiates either a `RemoteMemoryReadMessage` or a `RemoteMemoryWriteMessage` [avatar2/protocols/remote_memory.py:65-83]().
4.  **Dispatch**: The message is placed into the central `avatar_queue` for processing by the Avatar² orchestrator [avatar2/protocols/remote_memory.py:88-88]().

**Sources:** [avatar2/protocols/remote_memory.py:37-96]()

---

### RemoteMemoryProtocol Implementation

The `RemoteMemoryProtocol` class manages the lifecycle of the IPC channels and provides the interface for sending responses back to the hardware/emulator.

#### Connection Lifecycle
When `connect()` is invoked, the protocol initializes two POSIX message queues:
1.  **RX Queue**: Opened with `O_RDONLY`. It is immediately unlinked after opening to ensure it is cleaned up by the OS when the file descriptors are closed [avatar2/protocols/remote_memory.py:133-135]().
2.  **TX Queue**: Opened with `O_WRONLY`. Similarly unlinked [avatar2/protocols/remote_memory.py:141-143]().

Once queues are established, the `RemoteMemoryRequestListener` is started as a daemon thread [avatar2/protocols/remote_memory.py:148-152]().

#### Response Dispatch
To complete a memory transaction, the orchestrator calls `send_response()`. This method:
1.  Wraps the `id`, `value`, and `success` status into a `RemoteMemoryResp` structure [avatar2/protocols/remote_memory.py:179-179]().
2.  Sends the binary structure over the `_tx_queue` [avatar2/protocols/remote_memory.py:181-181]().

**Sources:** [avatar2/protocols/remote_memory.py:97-187]()

---

### Data Flow Diagrams

#### Request and Response Pipeline
This diagram illustrates the flow from a memory access in the Target (e.g., QEMU) through the RMP structures into the Avatar² message queue.

```mermaid
graph TD
    subgraph "Target (e.g. QEMU)"
        "Target_Memory_Access"["Memory Access"]
    end

    subgraph "RemoteMemoryProtocol (Code Entity Space)"
        "MQ_RX"["POSIX Message Queue (RX)"]
        "RML"["RemoteMemoryRequestListener"]
        "RMReq"["RemoteMemoryReq (ctypes)"]
        "RMResp"["RemoteMemoryResp (ctypes)"]
        "MQ_TX"["POSIX Message Queue (TX)"]
    end

    subgraph "Avatar² Core"
        "AV_Q"["avatar_queue (Message Queue)"]
        "RM_Read_Msg"["RemoteMemoryReadMessage"]
        "RM_Write_Msg"["RemoteMemoryWriteMessage"]
    end

    "Target_Memory_Access" -- "Sends Binary Data" --> "MQ_RX"
    "MQ_RX" -- "receive()" --> "RML"
    "RML" -- "from_buffer_copy()" --> "RMReq"
    "RMReq" -- "Lifts to" --> "RM_Read_Msg"
    "RMReq" -- "Lifts to" --> "RM_Write_Msg"
    "RM_Read_Msg" -- "put()" --> "AV_Q"
    "RM_Write_Msg" -- "put()" --> "AV_Q"
    
    "AV_Q" -- "send_response()" --> "RMResp"
    "RMResp" -- "send()" --> "MQ_TX"
    "MQ_TX" -- "Resumes Execution" --> "Target_Memory_Access"
```
**Sources:** [avatar2/protocols/remote_memory.py:52-89](), [avatar2/protocols/remote_memory.py:178-186]()

#### Shutdown Lifecycle
The shutdown sequence ensures that the listener thread is joined and message queues are properly unlinked to prevent resource leaks in `/dev/mqueue`.

```mermaid
sequenceDiagram
    participant P as RemoteMemoryProtocol
    participant L as RemoteMemoryRequestListener
    participant Q as POSIX Message Queues

    Note over P: shutdown() called
    P->>L: stop()
    L->>L: _close.set()
    L-->>L: wait for loop exit
    L->>L: _closed.set()
    L-->>P: return from stop()
    
    P->>Q: _rx_queue.unlink()
    P->>Q: _rx_queue.close()
    P->>Q: _tx_queue.unlink()
    P->>Q: _tx_queue.close()
    Note over P,Q: IPC Resources Released
```
**Sources:** [avatar2/protocols/remote_memory.py:159-176](), [avatar2/protocols/remote_memory.py:92-94]()

---

### Summary of Key Classes

| Class | Role |
| --- | --- |
| `RemoteMemoryProtocol` | Main interface for managing the IPC connection and sending responses. [avatar2/protocols/remote_memory.py:97]() |
| `RemoteMemoryRequestListener` | Threaded listener that deserializes raw bytes into Avatar² messages. [avatar2/protocols/remote_memory.py:37]() |
| `RemoteMemoryReq` | C-compatible structure for incoming memory requests. [avatar2/protocols/remote_memory.py:18]() |
| `RemoteMemoryResp` | C-compatible structure for outgoing memory responses. [avatar2/protocols/remote_memory.py:29]() |

**Sources:** [avatar2/protocols/remote_memory.py:1-187]()

---

# Page: QMP, Unicorn & Other Protocols

# QMP, Unicorn & Other Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/arm/unicorn_caller.py](avatar2/plugins/arm/unicorn_caller.py)
- [avatar2/protocols/inception.py](avatar2/protocols/inception.py)
- [avatar2/protocols/jlink.py](avatar2/protocols/jlink.py)
- [avatar2/protocols/qmp.py](avatar2/protocols/qmp.py)
- [avatar2/protocols/unicorn_protocol.py](avatar2/protocols/unicorn_protocol.py)
- [avatar2/targets/inception_target.py](avatar2/targets/inception_target.py)
- [avatar2/targets/jlink_target.py](avatar2/targets/jlink_target.py)
- [avatar2/targets/unicorn_target.py](avatar2/targets/unicorn_target.py)
- [handbook/0x02_targets.md](handbook/0x02_targets.md)
- [tests/inception/README.md](tests/inception/README.md)

</details>



This page covers the specialized protocols in Avatar² that provide advanced control over emulators and hardware debuggers. These protocols extend beyond the standard GDB or Remote Memory interfaces to provide direct monitor access (QMP), in-process high-performance emulation (Unicorn), and low-latency hardware interaction (J-Link and Inception).

## QMPProtocol (QEMU Machine Protocol)

The `QMPProtocol` implements a JSON-based interface to communicate with QEMU's monitor. While Avatar² primarily uses GDB for execution control, QMP is used for tasks that GDB cannot perform efficiently or at all, such as accessing architecture-specific registers while the target is running [avatar2/protocols/qmp.py:77-81]().

### Implementation Details
- **Connection**: It connects via Telnet to a local port (usually managed by a `QemuTarget`) and negotiates capabilities using the `qmp_capabilities` command [avatar2/protocols/qmp.py:30-34]().
- **Command Execution**: The `execute_command` method wraps commands in JSON objects, assigns an incrementing ID, and waits for a response with a matching ID while ignoring asynchronous events [avatar2/protocols/qmp.py:36-61]().
- **Register Access**: A key feature is `get_registers()`, which uses the `human-monitor-command` with `info registers`. This is particularly useful because it works even when the target is in the `RUNNING` state [avatar2/protocols/qmp.py:77-88]().

### Architecture-Specific Helpers
For x86 targets, the protocol includes `x86_get_segment_register_base()`, which parses the HMP output to extract segment bases (like GS or FS) that are often difficult to retrieve via standard GDB stubs [avatar2/protocols/qmp.py:100-113]().

Sources: [avatar2/protocols/qmp.py:1-114]()

## UnicornProtocol

The `UnicornProtocol` integrates the Unicorn Engine to provide in-process CPU emulation. Unlike other targets that run in separate processes, `UnicornTarget` runs within the Avatar² process, allowing for high-performance memory access and fine-grained instrumentation [avatar2/protocols/unicorn_protocol.py:34-41]().

### Memory Forwarding & Hooks
The protocol automatically maps Avatar² memory ranges into the Unicorn instance [avatar2/protocols/unicorn_protocol.py:62-71](). If a range is marked as `forwarded`, a `UC_HOOK_MEM_VALID` hook is attached to redirect access back to the original hardware or emulator via Avatar²'s remote memory system [avatar2/protocols/unicorn_protocol.py:77-79]().

### Execution Model: The UnicornWorker
Execution is handled by a background `UnicornWorker` thread to prevent blocking the main Avatar² loop.
- **`cont()` / `step()`**: These methods send messages to the worker to start or single-step the emulation [avatar2/protocols/unicorn_protocol.py:103-113]().
- **Breakpoints**: Implemented using `UC_HOOK_CODE`. When hit, the hook triggers a `BreakpointHitMessage` sent to the Avatar² queue [avatar2/protocols/unicorn_protocol.py:137-142]().

### Protocol Data Flow
The following diagram illustrates how the `UnicornProtocol` bridges the Unicorn Engine's callback-based system with Avatar²'s message-based architecture.

**Unicorn Execution and Memory Bridge**
```mermaid
graph TD
    subgraph "Avatar2 Process"
        A["UnicornTarget"] -- "init()" --> B["UnicornProtocol"]
        B -- "spawn" --> C["UnicornWorker (Thread)"]
        
        subgraph "Unicorn Engine"
            D["CPU Emulation Loop"]
            E["Memory Hooks (UC_HOOK_MEM_VALID)"]
            F["Code Hooks (UC_HOOK_CODE)"]
        end
        
        C -- "uc_emu_start()" --> D
        E -- "forwarded access" --> G["_forward_hook()"]
        G -- "RemoteMemoryReadMessage" --> H["Avatar Fast Queue"]
        F -- "breakpoint hit" --> I["_breakpoint_hook()"]
        I -- "BreakpointHitMessage" --> J["Avatar Standard Queue"]
    end
```
Sources: [avatar2/protocols/unicorn_protocol.py:34-142](), [avatar2/targets/unicorn_target.py:1-23]()

## JLinkProtocol

The `JLinkProtocol` provides a direct interface to SEGGER J-Link debug probes using the `pylink-square` library. It is often preferred over `OpenOCDTarget` for its ease of use and lack of complex configuration files [handbook/0x02_targets.md:103-105]().

### Key Components
- **Polling Thread**: Since J-Link does not provide asynchronous notifications for state changes, the protocol inherits from `Thread` and constantly polls `jlink.halted()` [avatar2/protocols/jlink.py:81-90]().
- **State Synchronization**: When a halt is detected, it pushes an `UpdateStateMessage` to the `fast_queue` and checks if the halt was caused by a breakpoint [avatar2/protocols/jlink.py:91-103]().
- **Memory Operations**: Implements `read_memory` and `write_memory` using `jlink.memory_read` and `jlink.memory_write`, supporting various word sizes (8, 16, 32 bits) [avatar2/protocols/jlink.py:150-175]().

Sources: [avatar2/protocols/jlink.py:21-175](), [avatar2/targets/jlink_target.py:12-43]()

## InceptionProtocol

The `InceptionProtocol` is designed to interface with the Inception low-latency hardware debugger, specifically for Cortex-M3 targets [avatar2/targets/inception_target.py:6-21](). It focuses on high-speed memory transfers between the host and the physical device [tests/inception/README.md:1-6]().

### Implementation Features
- **USB Interface**: Communicates directly with the Inception hardware via `pyusb` using specific vendor/product IDs (default `0x04b4:0x00f1`) [avatar2/protocols/inception.py:35-43]().
- **Endpoints**: Uses three USB endpoints: `0x01` (Out), `0x81` (In Response), and `0x82` (In IRQ) [avatar2/protocols/inception.py:103-116]().
- **Cortex-M3 Specialization**: The protocol is typically instantiated via the `IPCortexM3` class, which provides the register maps and control logic specific to that architecture [avatar2/targets/inception_target.py:38-42]().

### Protocol Class Hierarchy
The following diagram maps the logical protocol names to the concrete classes and their underlying dependencies.

**Protocol Implementation Mapping**
```mermaid
classDiagram
    class Target {
        <<Interface>>
        +protocols
    }
    class JLinkTarget {
        +init()
    }
    class UnicornTarget {
        +init()
    }
    class InceptionTarget {
        +init()
    }

    class JLinkProtocol {
        -pylink.JLink jlink
        +run() Polling Loop
    }
    class UnicornProtocol {
        -unicorn.Uc uc
        -UnicornWorker worker
    }
    class InceptionProtocol {
        -usb.core.Device _device
        +connect()
    }
    class QMPProtocol {
        -telnetlib.Telnet _telnet
        +execute_command()
    }

    JLinkTarget --> JLinkProtocol : uses
    UnicornTarget --> UnicornProtocol : uses
    InceptionTarget --> InceptionProtocol : uses
    Target <|-- JLinkTarget
    Target <|-- UnicornTarget
    Target <|-- InceptionTarget
```
Sources: [avatar2/protocols/jlink.py:21-29](), [avatar2/protocols/unicorn_protocol.py:34-50](), [avatar2/protocols/inception.py:24-38](), [avatar2/protocols/qmp.py:16-25]()

---

# Page: Architecture Definitions

# Architecture Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/archs/__init__.py](avatar2/archs/__init__.py)
- [avatar2/archs/architecture.py](avatar2/archs/architecture.py)
- [avatar2/archs/arm.py](avatar2/archs/arm.py)
- [avatar2/archs/mips.py](avatar2/archs/mips.py)
- [avatar2/archs/x86.py](avatar2/archs/x86.py)
- [tests/pyperipheral/test_pyperipheral.py](tests/pyperipheral/test_pyperipheral.py)
- [tests/smoke/panda_thumb.py](tests/smoke/panda_thumb.py)

</details>



The **Architecture** abstraction layer in Avatar² provides a centralized repository for ISA-specific metadata. It ensures that various targets (QEMU, PANDA, GDB, etc.) and protocols share a consistent understanding of register layouts, instruction set properties, and toolchain configurations.

### The Architecture Base Class

All architecture definitions inherit from the `Architecture` base class defined in [avatar2/archs/architecture.py:6-49](). This class defines the interface for resolving executable paths for endpoints and provides a template for register mappings.

#### Executable Resolution
Avatar² uses a lazy resolution mechanism for toolchain binaries (like `arm-none-eabi-gdb` or `qemu-system-arm`). The `Architecture.resolve()` method [avatar2/archs/architecture.py:33-39]() allows targets to find their required executables only when needed, leveraging the `AvatarConfig` generated during installation [avatar2/archs/architecture.py:23]().

#### Architecture Entity Map
The following diagram illustrates how the `Architecture` class connects high-level ISA concepts to specific code entities used by protocols and targets.

**Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Architecture Class [avatar2/archs/architecture.py]"
        A["Architecture Base"]
        B["registers (dict)"]
        C["special_registers (dict)"]
        D["resolve()"]
    end

    subgraph "Code Consumption"
        E["GDBProtocol"]
        F["UnicornTarget"]
        G["QemuTarget"]
        H["Capstone/Keystone Plugins"]
    end

    B -->|"Register Indices"| E
    C -->|"GDB Expressions"| E
    A -->|"capstone_arch"| H
    D -->|"Executable Paths"| G
    B -->|"UC_REG_*"| F
```
Sources: [avatar2/archs/architecture.py:6-49](), [avatar2/archs/arm.py:11-40]()

---

### Architecture Metadata

Each concrete architecture class defines several key attributes used across the framework:

| Attribute | Description | Example (ARM) |
| --- | --- | --- |
| `registers` | Map of register names to their GDB-protocol indices. | `{'r0': 0, ...}` [avatar2/archs/arm.py:21-24]() |
| `unicorn_registers` | Map of names to Unicorn Engine constants. | `{'r0': UC_ARM_REG_R0, ...}` [avatar2/archs/arm.py:25-30]() |
| `special_registers` | Complex registers requiring GDB expressions. | `{'xpsr': {'gdb_expression': '$xpsr'}}` [avatar2/archs/arm.py:54]() |
| `capstone_arch` | Constant for the Capstone disassembler. | `CS_ARCH_ARM` [avatar2/archs/arm.py:34]() |
| `keystone_arch` | Constant for the Keystone assembler. | `KS_ARCH_ARM` [avatar2/archs/arm.py:36]() |
| `qemu_name` | The name used for QEMU executable/machine. | `'arm'` [avatar2/archs/arm.py:18]() |

---

### Supported Architectures

Avatar² groups architectures by family. Detailed information on each family is available in the respective child pages.

#### 1. ARM & ARM Cortex-M3
The ARM implementation supports both standard ARM and the M-class profile. It includes logic to handle the "Thumb-bit" discrepancy between different execution backends (e.g., PANDA vs. QEMU) via the `register_write_cb` [avatar2/archs/arm.py:57-78]().

*   **Key Classes:** `ARM`, `ARM_CORTEX_M3`, `ARMBE`.
*   **Special Features:** Automatic `xpsr` Thumb-bit enforcement during register writes [avatar2/archs/arm.py:81-82]().
*   **For details, see [ARM & ARM Cortex-M3 Architecture](#5.1).**

#### 2. x86 / x86_64
The x86 implementation handles both 32-bit and 64-bit modes. It provides extensive `special_registers` definitions for SSE (`xmm`) and AVX (`ymm`) registers, including the GDB expressions required to format these vector registers correctly [avatar2/archs/x86.py:34-134]().

*   **Key Classes:** `X86`, `X86_64`.
*   **Special Features:** Complex GDB formatting for vector registers (e.g., `$xmm0.v4_int32`).
*   **For details, see [x86 / x86_64 & MIPS Architecture](#5.2).**

#### 3. MIPS
MIPS support includes both Big Endian and Little Endian variants, with specific configurations for the 24Kf CPU model [avatar2/archs/mips.py:82-86]().

*   **Key Classes:** `MIPS32`, `MIPS_BE`, `MIPS_LE`, `MIPS_24KF`.
*   **For details, see [x86 / x86_64 & MIPS Architecture](#5.2).**

---

### ISA Inheritance and Specialization

The architecture layer uses Python inheritance to minimize redundancy. For example, `ARM_CORTEX_M3` inherits the base register map from `ARM` but overrides the `capstone_mode` to include `CS_MODE_THUMB` and `CS_MODE_MCLASS` [avatar2/archs/arm.py:42-51]().

**Inheritance Hierarchy and Tool Constants**
```mermaid
graph TD
    subgraph "Architecture Definitions"
        BASE["Architecture [architecture.py]"]
        ARM["ARM [arm.py]"]
        M3["ARM_CORTEX_M3 [arm.py]"]
        X86["X86 [x86.py]"]
        X64["X86_64 [x86.py]"]
    end

    BASE --> ARM
    ARM --> M3
    BASE --> X86
    X86 --> X64

    subgraph "Constants & Logic"
        M3_C["capstone_mode: CS_MODE_THUMB"]
        M3_L["register_write_cb()"]
        X64_W["word_size: 64"]
    end

    M3 -.-> M3_C
    M3 -.-> M3_L
    X64 -.-> X64_W
```
Sources: [avatar2/archs/arm.py:42-82](), [avatar2/archs/x86.py:143-175]()

**Sources:**
- [avatar2/archs/architecture.py:1-49]()
- [avatar2/archs/arm.py:1-94]()
- [avatar2/archs/x86.py:1-176]()
- [avatar2/archs/mips.py:1-86]()
- [avatar2/archs/__init__.py:1-5]()

---

# Page: ARM & ARM Cortex-M3 Architecture

# ARM & ARM Cortex-M3 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/archs/arm.py](avatar2/archs/arm.py)
- [avatar2/archs/x86.py](avatar2/archs/x86.py)

</details>



This page details the implementation of the ARM architecture family within Avatar². It covers the base `ARM` class, which provides metadata for standard 32-bit ARM processors, and the `ARM_CORTEX_M3` specialization, which includes specific logic for Thumb-mode enforcement and M-class register handling.

## ARM Base Architecture

The `ARM` class serves as the foundation for all ARM-based targets in Avatar². It defines the register layouts, executable resolution logic, and constants required for third-party libraries like Capstone, Keystone, and Unicorn.

### Executable Resolution
The `ARM` class uses the `Architecture.resolve` descriptor to locate the necessary backend binaries on the host system. This ensures that when a `QemuTarget` or `GDBTarget` is initialized with the ARM architecture, the framework can find the correct version of `qemu-system-arm` or `arm-none-eabi-gdb` [avatar2/archs/arm.py:13-16]().

### Register Mapping
Avatar² maintains two primary register maps for the ARM architecture:
1.  **Standard Registers**: Used for GDB and general target interaction. It includes core registers `r0`-`r12`, `sp` (r13), `lr` (r14), `pc` (r15), and `cpsr` [avatar2/archs/arm.py:21-24]().
2.  **Unicorn Registers**: Specifically mapped to `unicorn.arm_const` values (e.g., `UC_ARM_REG_R0`) for in-process emulation [avatar2/archs/arm.py:25-30]().

### Library Constants
The class defines the modes for disassembly, assembly, and emulation:
*   **Capstone**: `CS_ARCH_ARM` with `CS_MODE_LITTLE_ENDIAN` [avatar2/archs/arm.py:34-35]().
*   **Keystone**: `KS_ARCH_ARM` with `KS_MODE_ARM` [avatar2/archs/arm.py:36-37]().
*   **Unicorn**: `UC_ARCH_ARM` with `UC_MODE_ARM` [avatar2/archs/arm.py:38-39]().

**Sources:** [avatar2/archs/arm.py:11-40]()

---

## ARM Cortex-M3 Specialization

The `ARM_CORTEX_M3` class extends `ARM` to support the specific requirements of the ARMv7-M profile, most notably the exclusive use of Thumb mode and the presence of the `xpsr` (Execution Program Status Register).

### Architecture Configuration
The Cortex-M3 configuration overrides the base ARM modes to enforce Thumb and M-Class settings:
*   **Capstone**: Adds `CS_MODE_THUMB` and `CS_MODE_MCLASS` [avatar2/archs/arm.py:47]().
*   **Keystone/Unicorn**: Configured for `KS_MODE_THUMB` and `UC_MODE_THUMB` [avatar2/archs/arm.py:49-51]().
*   **Special Registers**: The `sr_name` is set to `xpsr`. Because `xpsr` register numbers vary between QEMU and OpenOCD, it is defined in `special_registers` to force access by name using the GDB expression `$xpsr` [avatar2/archs/arm.py:52-54]().

### Thumb-Bit Enforcement
A critical feature of the `ARM_CORTEX_M3` implementation is the `register_write_cb`. Cortex-M processors must operate in Thumb mode; if the Thumb bit in the status register is cleared, the processor will fault.

When a `TargetRegisterWrite` event occurs, the `register_write_cb` is triggered [avatar2/archs/arm.py:81-82](). If the write target is a `QemuTarget` (or its derivative `PandaTarget`), the callback checks if the `pc` or `cpsr` (the underlying register for `xpsr` in many backends) is being modified [avatar2/archs/arm.py:71]().

The callback calculates the correct `shiftval` for the Thumb bit:
*   **PandaTarget**: Uses bit 5 [avatar2/archs/arm.py:67]().
*   **Standard QemuTarget**: Uses bit 24 [avatar2/archs/arm.py:69]().

If the bit is not set, the callback manually reads the register, sets the Thumb bit, and writes it back to ensure execution remains valid [avatar2/archs/arm.py:72-77]().

### ARMV7M Alias
The framework provides an `ARMV7M` alias (as a list containing `ARM_CORTEX_M3`) for compatibility with various plugin systems that expect architecture lists [avatar2/archs/arm.py:88]().

**Sources:** [avatar2/archs/arm.py:42-88]()

---

## Entity Relationship Diagrams

### ARM Architecture Class Hierarchy
The following diagram shows the relationship between the base `Architecture` class and the ARM specializations, including the tools they resolve.

Title: ARM Architecture Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["ARMv7-A"]
        A2["ARMv7-M (Cortex-M3)"]
        A3["ARM Big Endian"]
    end

    subgraph "Code Entity Space (avatar2/archs/arm.py)"
        Base["class Architecture"]
        ARMClass["class ARM"]
        M3Class["class ARM_CORTEX_M3"]
        BEClass["class ARMBE"]
        
        ARMClass -- "inherits" --> Base
        M3Class -- "inherits" --> ARMClass
        BEClass -- "inherits" --> ARMClass
        
        ARMClass -- "resolves" --> QEMU_BIN["QEMU (arm)"]
        ARMClass -- "resolves" --> GDB_BIN["GDB_MULTI"]
        
        M3Class -- "defines" --> xpsr["special_registers['xpsr']"]
        M3Class -- "uses" --> RWCB["register_write_cb()"]
    end

    A1 -.-> ARMClass
    A2 -.-> M3Class
    A3 -.-> BEClass
```
**Sources:** [avatar2/archs/arm.py:11-16](), [avatar2/archs/arm.py:42-54](), [avatar2/archs/arm.py:91-94]()

### Register Write Callback Data Flow
This diagram illustrates the flow of data during a register write to a Cortex-M3 target, highlighting the intervention of the `Watchmen` system.

Title: Cortex-M3 Thumb-Bit Enforcement Flow
```mermaid
sequenceDiagram
    participant T as Target (QemuTarget)
    participant W as Watchmen System
    participant CB as ARM_CORTEX_M3.register_write_cb
    participant P as RegistersProtocol

    T->>W: trigger('TargetRegisterWrite', 'after', ...)
    W->>CB: register_write_cb(avatar, ...)
    Note over CB: Check if target is Qemu/Panda
    CB->>P: read_register('cpsr')
    P-->>CB: current_cpsr_value
    Note over CB: Check shiftval (24 for QEMU, 5 for PANDA)
    alt Thumb bit is 0
        Note over CB: Set Thumb bit
        CB->>P: write_register('cpsr', new_cpsr)
    else Thumb bit is 1
        Note over CB: No action needed
    end
```
**Sources:** [avatar2/archs/arm.py:57-82]()

---

## Summary of Architecture Metadata

| Feature | ARM (Base) | ARM_CORTEX_M3 |
| :--- | :--- | :--- |
| **CPU Model** | N/A | `cortex-m3` |
| **Status Register** | `cpsr` | `xpsr` |
| **Capstone Mode** | `CS_MODE_LITTLE_ENDIAN` | `... \| CS_MODE_THUMB \| CS_MODE_MCLASS` |
| **Keystone Mode** | `KS_MODE_ARM` | `... \| KS_MODE_THUMB` |
| **Unicorn Mode** | `UC_MODE_ARM` | `... \| UC_MODE_THUMB` |
| **Watchmen Hooks** | None | `TargetRegisterWrite` (After) |

**Sources:** [avatar2/archs/arm.py:11-88]()

---

# Page: x86 / x86_64 & MIPS Architecture

# x86 / x86_64 & MIPS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/archs/__init__.py](avatar2/archs/__init__.py)
- [avatar2/archs/arm.py](avatar2/archs/arm.py)
- [avatar2/archs/mips.py](avatar2/archs/mips.py)
- [avatar2/archs/x86.py](avatar2/archs/x86.py)

</details>



This page details the implementation of the x86, x86_64, and MIPS architecture families within the Avatar² framework. These classes extend the `Architecture` base class to provide register maps, toolchain resolutions, and specific configurations for emulation (Unicorn), disassembly (Capstone), and assembly (Keystone) engines.

## x86 and x86_64 Architectures

The x86 implementation supports both 32-bit (`X86`) and 64-bit (`X86_64`) variants. A key feature of these classes is the handling of vector registers (SSE/AVX) through the `special_registers` mechanism, which allows GDB to fetch complex register types using specific expressions.

### Register Mapping and Tooling
The `X86` class defines the standard 32-bit register set and maps them to GDB register indices. The `X86_64` class inherits from `X86`, overriding the register map for 64-bit registers and updating the word size.

| Property | `X86` Value | `X86_64` Value |
|---|---|---|
| **QEMU Name** | `i386` [avatar2/archs/x86.py:14]() | `x86_64` [avatar2/archs/x86.py:144]() |
| **GDB Name** | `i386` [avatar2/archs/x86.py:15]() | `i386:x86-64` [avatar2/archs/x86.py:145]() |
| **Word Size** | 32 [avatar2/archs/x86.py:140]() | 64 [avatar2/archs/x86.py:175]() |
| **Capstone Mode** | `CS_MODE_32` [avatar2/archs/x86.py:139]() | `CS_MODE_64` [avatar2/archs/x86.py:172]() |

### Special Registers (SSE/AVX)
Avatar² uses the `special_registers` dictionary to handle registers that require specific formatting or GDB expressions to retrieve correctly. For x86, this includes:
* **SSE (xmm0-xmm15):** Accessed via `$xmmN.v4_int32` to retrieve four 32-bit integers [avatar2/archs/x86.py:36-83]().
* **AVX (ymm0-ymm15):** Accessed via `$ymmN.v8_int32` to retrieve eight 32-bit integers [avatar2/archs/x86.py:85-132]().

### x86 Entity Relationship
The following diagram illustrates how the `X86` and `X86_64` classes bridge the gap between high-level architecture definitions and the underlying binary tools.

**Title: x86 Architecture Class Structure**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["class X86(Architecture)"]
        B["class X86_64(X86)"]
        C["special_registers"]
        D["get_gdb_executable"]
    end

    subgraph "System/Tool Space"
        GDB["gdb-multiarch / gdb-x86"]
        QEMU["qemu-system-i386 / x86_64"]
        CS["Capstone (CS_ARCH_X86)"]
    end

    A -->|"word_size: 32"| CS
    B -->|"word_size: 64"| CS
    A --> C
    C -->|"$xmm0.v4_int32"| GDB
    D -->|"Architecture.resolve(GDB_X86)"| GDB
    A -->|"qemu_name: i386"| QEMU
    B -->|"qemu_name: x86_64"| QEMU
```
**Sources:** [avatar2/archs/x86.py:7-176](), [avatar2/archs/architecture.py]()

---

## MIPS Architecture

The MIPS implementation provides support for 32-bit MIPS with specializations for Big Endian (`MIPS_BE`) and Little Endian (`MIPS_LE`) configurations, as well as specific CPU models like the `MIPS_24KF`.

### Register Definitions
The `MIPS32` class defines a comprehensive register map including named registers (zero, at, v0-v1, a0-a3, t0-t9, s0-s7, k0-k1, gp, sp, fp, ra) and the program counter (pc) [avatar2/archs/mips.py:19-29](). It also provides a mapping to Unicorn Engine register constants (`UC_MIPS_REG_*`) [avatar2/archs/mips.py:31-43]().

### Endianness and Variants
Endianness is handled by specialized subclasses that adjust the `qemu_name` and the modes for Capstone, Keystone, and Unicorn.

| Class | Endian | QEMU Name | Capstone Mode |
|---|---|---|---|
| `MIPS_BE` | `big` | `mips` | `CS_MODE_BIG_ENDIAN + CS_MODE_MIPS32` |
| `MIPS_LE` | `little` | `mipsel` | `CS_MODE_LITTLE_ENDIAN + CS_MODE_MIPS32` |

The `MIPS_24KF` class is a further specialization of `MIPS_BE` that sets the `cpu_model` to `24Kf`, which is passed to QEMU during target initialization [avatar2/archs/mips.py:82-84]().

### MIPS Data Flow
This diagram shows how the `MIPS32` class hierarchy organizes metadata for different execution and analysis backends.

**Title: MIPS Architecture Configuration Flow**
```mermaid
graph TD
    subgraph "Architecture Definitions"
        M32["class MIPS32"]
        MBE["class MIPS_BE"]
        MLE["class MIPS_LE"]
        M24["class MIPS_24KF"]
    end

    subgraph "Backend Constants"
        UC["Unicorn (UC_ARCH_MIPS)"]
        KS["Keystone (KS_ARCH_MIPS)"]
        CS["Capstone (CS_ARCH_MIPS)"]
    end

    M32 -->|"registers"| UC
    MBE -->|"endian: big"| UC
    MBE -->|"KS_MODE_BIG_ENDIAN"| KS
    MLE -->|"endian: little"| CS
    M24 -->|"cpu_model: 24Kf"| MBE
```
**Sources:** [avatar2/archs/mips.py:11-86]()

---

## Implementation Details

### Executable Resolution
Both x86 and MIPS classes utilize the `Architecture.resolve()` method to locate the necessary binaries (QEMU, GDB, OpenOCD) based on the paths configured in the `avatar2.installer` [avatar2/archs/x86.py:9-10](), [avatar2/archs/mips.py:13-16]().

### Engine Modes
The architectures define specific constants for the three main engines used by Avatar²:
1.  **Capstone (`capstone_arch`, `capstone_mode`):** Used for disassembly. For example, `MIPS_LE` sets `CS_MODE_LITTLE_ENDIAN + CS_MODE_MIPS32` [avatar2/archs/mips.py:76]().
2.  **Keystone (`keystone_arch`, `keystone_mode`):** Used for assembly. `X86` defaults to 32-bit mode, while `X86_64` overrides this where necessary.
3.  **Unicorn (`unicorn_arch`, `unicorn_mode`):** Used for in-process emulation. `MIPS32` defines the base architecture as `UC_ARCH_MIPS` [avatar2/archs/mips.py:51]().

**Sources:** [avatar2/archs/x86.py:138-140](), [avatar2/archs/mips.py:48-52](), [avatar2/archs/mips.py:63-65](), [avatar2/archs/mips.py:76-78]()

---

# Page: Peripheral Emulation

# Peripheral Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/peripherals/__init__.py](avatar2/peripherals/__init__.py)
- [avatar2/peripherals/avatar_peripheral.py](avatar2/peripherals/avatar_peripheral.py)
- [avatar2/peripherals/max32_usart.py](avatar2/peripherals/max32_usart.py)
- [avatar2/peripherals/nucleo_usart.py](avatar2/peripherals/nucleo_usart.py)
- [handbook/0x03_memory.md](handbook/0x03_memory.md)

</details>



Avatar² provides a flexible system for emulating peripherals directly within Python. This system allows users to define custom hardware behavior that can be integrated into the memory layout of any target. When a target performs a memory access to a range marked for emulation, the request is intercepted and dispatched to a Python-based peripheral object.

### System Overview

The peripheral emulation system is built around the `AvatarPeripheral` base class. It utilizes `intervaltree` structures to map specific register offsets to Python handler functions. This allows for fine-grained control over how different registers within a single peripheral address space behave.

The following diagram illustrates the relationship between the memory configuration and the peripheral implementation:

**Peripheral Emulation Architecture**
```mermaid
graph TD
    subgraph "Avatar² Orchestrator"
        A["Avatar Object"] -- "add_memory_range(..., emulate=Class)" --> B["MemoryRange"]
    end

    subgraph "Code Entity Space: avatar2.peripherals"
        B -- "instantiates" --> C["AvatarPeripheral"]
        C -- "contains" --> D["read_handler: IntervalTree"]
        C -- "contains" --> E["write_handler: IntervalTree"]
        
        F["Target Access"] -- "read_memory()" --> C
        C -- "lookup offset" --> D
        D -- "dispatch" --> G["User Defined Callback"]
    end
```
Sources: [avatar2/peripherals/avatar_peripheral.py:12-19](), [handbook/0x03_memory.md:81-93]()

### The AvatarPeripheral Base Class

`AvatarPeripheral` is the foundational class for all custom peripherals. It manages the address space allocated to the peripheral and provides the `read_memory` and `write_memory` dispatchers. These dispatchers calculate the relative offset from the peripheral's base address and query the internal `IntervalTree` to find the appropriate handler.

Key features include:
*   **Offset-based Dispatching**: Handlers are registered for specific byte ranges within the peripheral's memory.
*   **PC-Awareness**: The system can detect if handlers accept a `pc` (Program Counter) argument, allowing the peripheral to change behavior based on which instruction triggered the access.
*   **Shutdown Hooks**: Peripherals can implement a `shutdown()` method to clean up resources (like sockets or file handles) when the simulation ends.

For details, see [AvatarPeripheral Base Class](#6.1).

Sources: [avatar2/peripherals/avatar_peripheral.py:12-41](), [avatar2/peripherals/avatar_peripheral.py:69-94]()

### Built-in Peripherals and Integration

Avatar² includes several pre-implemented peripherals that serve as both utility components and examples for developers. These include serial controllers (USART) and timers (TIM).

| Peripheral Class | Target Hardware | Features |
|---|---|---|
| `NucleoUSART` | STM32 Nucleo | Socket-based I/O, status/data register logic |
| `Max32UART` | Maxim MAX32600 | FIFO emulation, configuration registers |
| `NucleoTIM` | STM32 Timer | Basic NOP (No-Operation) handlers for compatibility |

Beyond internal Python peripherals, Avatar² integrates with `avatar-pyperipheral` for QEMU. This allows QEMU to load these Python classes directly into its address space, providing high-performance emulation without the overhead of the Remote Memory Protocol for every access.

For details, see [Built-in Peripherals & PyPeripheral Integration](#6.2).

**Peripheral Class Hierarchy**
```mermaid
graph BT
    subgraph "avatar2.peripherals"
        direction BT
        B["NucleoUSART"] --> A["AvatarPeripheral"]
        C["NucleoRTC"] --> A["AvatarPeripheral"]
        D["NucleoTIM"] --> A["AvatarPeripheral"]
        E["Max32UART"] --> A["AvatarPeripheral"]
        
        B -- "mixins" --> F["threading.Thread"]
        E -- "mixins" --> F
    end
```
Sources: [avatar2/peripherals/nucleo_usart.py:11-33](), [avatar2/peripherals/max32_usart.py:26-26]()

### Usage in Memory Layout

To use a peripheral, it must be passed to the `emulate` keyword during memory range definition. The Avatar orchestrator then ensures that the selected target(s) route accesses in that range to the Python object.

```python
# Example of attaching a custom peripheral
from avatar2.peripherals import NucleoUSART

# Define the peripheral at 0x40004400 with size 0x100
avatar.add_memory_range(0x40004400, 0x100, name='usart',
                        emulate=NucleoUSART,
                        nucleo_usart_port=1234)
```

Sources: [handbook/0x03_memory.md:126-128](), [avatar2/peripherals/nucleo_usart.py:62-65]()

---

# Page: AvatarPeripheral Base Class

# AvatarPeripheral Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/peripherals/avatar_peripheral.py](avatar2/peripherals/avatar_peripheral.py)
- [avatar2/peripherals/max32_usart.py](avatar2/peripherals/max32_usart.py)
- [avatar2/peripherals/nucleo_usart.py](avatar2/peripherals/nucleo_usart.py)
- [handbook/0x03_memory.md](handbook/0x03_memory.md)

</details>



The `AvatarPeripheral` class serves as the base abstraction for implementing custom, Python-based peripheral models within the Avatar² framework. It provides a structured way to define memory-mapped I/O (MMIO) behavior by mapping specific address offsets to Python handler functions. This mechanism allows developers to emulate hardware components (like USARTs, Timers, or RTCs) without modifying the underlying emulator's source code.

### Implementation Overview

The core of `AvatarPeripheral` relies on the `intervaltree` library to manage memory offsets. When a memory range is marked for emulation via the `emulate` keyword in `add_memory_range()`, the orchestrator dispatches incoming read/write requests to an instance of an `AvatarPeripheral` subclass.

#### Class Structure and Data Flow

The following diagram illustrates how a memory access from a target is dispatched through the `AvatarPeripheral` logic to a specific user-defined handler.

**Peripheral Dispatch Workflow**
```mermaid
graph TD
    subgraph "Target / Protocol Space"
        A["Target (e.g., QemuTarget)"] -->|Memory Access| B["RemoteMemoryProtocol"]
    end

    subgraph "AvatarPeripheral Entity Space"
        B -->|dispatch| C["AvatarPeripheral.read_memory() / write_memory()"]
        C --> D["Calculate offset = address - self.address"]
        D --> E{"Search IntervalTree"}
        E -->|Match Found| F["Invoke rh.data(offset, size, ...)"]
        E -->|No Match| G["Raise Exception"]
    end

    subgraph "Concrete Implementation Space"
        F --> H["NucleoUSART.read_status_register()"]
        F --> I["NucleoUSART.write_data_register()"]
    end
```
**Sources:** [avatar2/peripherals/avatar_peripheral.py:12-95](), [handbook/0x03_memory.md:81-128]()

---

### Core Components

#### 1. Constructor and Initialization
The constructor initializes the basic memory parameters and sets up two `IntervalTree` objects to store the mappings for read and write operations.

*   **`name`**: A unique identifier. If not provided, it defaults to `ClassName_Address`.
*   **`address`**: The base address of the peripheral in the system memory map.
*   **`size`**: The total size of the MMIO range.
*   **`read_handler` / `write_handler`**: `IntervalTree` instances used to map `[start_offset : end_offset]` to specific functions.

**Sources:** [avatar2/peripherals/avatar_peripheral.py:13-18]()

#### 2. Handler Registration
Subclasses populate the `read_handler` and `write_handler` during `__init__`. Handlers are assigned using slice notation on the interval trees.

| Method | Description |
| :--- | :--- |
| `read_handler[start:end] = func` | Maps a read access within the offset range to `func(offset, size, **kwargs)`. |
| `write_handler[start:end] = func` | Maps a write access within the offset range to `func(offset, size, value, **kwargs)`. |

**Example (NucleoUSART):**
[avatar2/peripherals/nucleo_usart.py:70-73]()
```python
self.read_handler[0:4] = self.read_status_register
self.read_handler[4:8] = self.read_data_register
self.write_handler[0:4] = self.nop_write
self.write_handler[4:8] = self.write_data_register
```

#### 3. PC-Aware Support Detection
Avatar² supports "Program Counter aware" peripheral emulation. If the underlying protocol/target provides the PC of the instruction causing the MMIO access, `AvatarPeripheral` can pass this to the handler.

The class uses `cached_property` and the `inspect.signature` module to detect if **all** registered handlers for a peripheral accept a `pc` keyword argument.

*   **`read_supports_pc`**: Scans `read_handler` signatures for a `pc` parameter. [avatar2/peripherals/avatar_peripheral.py:20-25]()
*   **`write_supports_pc`**: Scans `write_handler` signatures for a `pc` parameter. [avatar2/peripherals/avatar_peripheral.py:27-32]()

---

### Memory Dispatch Logic

The `read_memory` and `write_memory` methods act as the entry points for the Avatar² orchestrator.

#### Read Dispatch (`read_memory`)
1.  **Validation**: Ensures `num_words=1` and `raw=False`, as `AvatarPeripheral` only supports single-word logical accesses. [avatar2/peripherals/avatar_peripheral.py:70-74]()
2.  **Offset Calculation**: `offset = address - self.address`. [avatar2/peripherals/avatar_peripheral.py:76]()
3.  **Interval Lookup**: Queries `self.read_handler[offset : offset + size]`. [avatar2/peripherals/avatar_peripheral.py:77]()
4.  **Error Handling**: Raises an exception if no handler or multiple overlapping handlers are found. [avatar2/peripherals/avatar_peripheral.py:79-90]()
5.  **Execution**: Calls the handler with `offset`, `size`, and optionally `pc` if supported. [avatar2/peripherals/avatar_peripheral.py:91-94]()

#### Write Dispatch (`write_memory`)
The logic is identical to `read_memory`, but it extracts the `value` to be written and invokes the handler found in `self.write_handler`. [avatar2/peripherals/avatar_peripheral.py:41-67]()

**Sources:** [avatar2/peripherals/avatar_peripheral.py:41-95]()

---

### Lifecycle and Shutdown

The `shutdown()` hook is a stub in the base class intended for cleanup operations (e.g., closing sockets, stopping threads).

**Shutdown Sequence**
```mermaid
sequenceDiagram
    participant A as Avatar Orchestrator
    participant P as AvatarPeripheral (Subclass)
    participant S as External Resources (Socket/File)

    A->>P: shutdown()
    Note over P: NucleoUSART implementation
    P->>P: self._close.set()
    P->>S: self.conn.close()
    P->>S: self.sock.close()
    Note over P: Thread terminates
```

In complex peripherals like `NucleoUSART` or `Max32UART`, which inherit from both `AvatarPeripheral` and `threading.Thread`, the `shutdown()` method is critical for releasing the listening sockets and stopping the background polling loop.

**Sources:** [avatar2/peripherals/avatar_peripheral.py:34-39](), [avatar2/peripherals/nucleo_usart.py:87-95](), [avatar2/peripherals/max32_usart.py:102-110]()

---

### Summary Table: Key Methods

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `__init__` | [avatar2/peripherals/avatar_peripheral.py:13]() | Initializes `IntervalTree` for read/write handlers. |
| `read_memory` | [avatar2/peripherals/avatar_peripheral.py:69]() | Primary entry point for reading from the peripheral. |
| `write_memory` | [avatar2/peripherals/avatar_peripheral.py:41]() | Primary entry point for writing to the peripheral. |
| `read_supports_pc`| [avatar2/peripherals/avatar_peripheral.py:20]() | Cached check for `pc` kwarg support in handlers. |
| `shutdown` | [avatar2/peripherals/avatar_peripheral.py:34]() | Hook for cleaning up peripheral resources. |

**Sources:** [avatar2/peripherals/avatar_peripheral.py:1-95]()

---

# Page: Built-in Peripherals & PyPeripheral Integration

# Built-in Peripherals & PyPeripheral Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/peripherals/avatar_peripheral.py](avatar2/peripherals/avatar_peripheral.py)
- [avatar2/peripherals/max32_usart.py](avatar2/peripherals/max32_usart.py)
- [avatar2/peripherals/nucleo_usart.py](avatar2/peripherals/nucleo_usart.py)
- [avatar2/peripherals/utility_peripherals.py](avatar2/peripherals/utility_peripherals.py)
- [avatar2/plugins/arm/HWRunner.py](avatar2/plugins/arm/HWRunner.py)
- [avatar2/plugins/arm/INTForwarder.py](avatar2/plugins/arm/INTForwarder.py)
- [avatar2/plugins/arm/armv7m_interupt_recorder.py](avatar2/plugins/arm/armv7m_interupt_recorder.py)
- [avatar2/plugins/arm/hal.py](avatar2/plugins/arm/hal.py)
- [avatar2/targets/qemu_target.py](avatar2/targets/qemu_target.py)
- [handbook/0x03_memory.md](handbook/0x03_memory.md)

</details>



Avatar² provides a flexible system for peripheral emulation, ranging from simple Python-based register handlers to complex integration with QEMU's device model. This page details the built-in peripheral implementations, the mechanism for loading Python classes into QEMU via `avatar-pyperipheral`, and the inline emulation modes.

## Built-in Peripheral Implementations

Avatar² includes several pre-defined peripheral classes that inherit from `AvatarPeripheral`. These implementations serve as both functional emulators for common hardware (like USART) and as utility templates for debugging.

### Nucleo and MAX32 Peripherals
These peripherals emulate specific hardware blocks found in STM32 (Nucleo) and Maxim Integrated (MAX32) microcontrollers. They often utilize Python threading to handle asynchronous I/O, such as socket-based serial communication.

| Class | File | Description |
|-------|------|-------------|
| `NucleoUSART` | [avatar2/peripherals/nucleo_usart.py:33-141]() | Emulates an STM32 USART. It opens a TCP socket (default port 5656) to provide interactive serial I/O [avatar2/peripherals/nucleo_usart.py:62-65](). |
| `NucleoRTC` | [avatar2/peripherals/nucleo_usart.py:11-18]() | A "No-Op" Real-Time Clock that returns `0x00` for all reads. |
| `NucleoTIM` | [avatar2/peripherals/nucleo_usart.py:20-30]() | A basic Timer peripheral that ignores writes and returns `0x00` on reads. |
| `Max32UART` | [avatar2/peripherals/max32_usart.py:26-166]() | Emulates the UART found in MAX32600 series. Supports status register flags like `ST_TX_FIFO_EMPTY` [avatar2/peripherals/max32_usart.py:16-23](). |

### Utility Peripherals
Located in `avatar2/peripherals/utility_peripherals.py`, these classes are designed for system introspection and complex forwarding logic.

*   **`InspectionPeripheral`**: Logs every read and write access to its range before forwarding the request to the target's default memory protocol [avatar2/peripherals/utility_peripherals.py:5-22]().
*   **`PartialForwardingPeripheral`**: Allows selective forwarding. It can be configured to "ignore" specific offsets (dropping the access) or to handle certain offsets locally while forwarding others to a `forward_to` target [avatar2/peripherals/utility_peripherals.py:25-68]().
*   **`PeripheralTracePeripheral`**: Specifically designed to record a trace of register accesses. It maps offsets to register names and stores the history in `self.trace` [avatar2/peripherals/utility_peripherals.py:70-101]().

**Sources:** [avatar2/peripherals/nucleo_usart.py:1-141](), [avatar2/peripherals/max32_usart.py:1-166](), [avatar2/peripherals/utility_peripherals.py:1-102]()

---

## PyPeripheral Integration

The `PyPeripheral` system allows Avatar² to instantiate Python classes directly as devices within a QEMU instance. This is achieved through the `avatar-pyperipheral` device in the configurable QEMU machine.

### Data Flow: QEMU to Python
When a `QemuTarget` is initialized, it generates a JSON configuration file [avatar2/targets/qemu_target.py:171-175](). If a memory range is marked for emulation with a Python class, the `generate_qemu_config` method sets the `qemu_name` to `avatar-pyperipheral` [avatar2/targets/qemu_target.py:191]().

**PyPeripheral Loading Logic:**
1.  **Configuration**: The `QemuTarget` populates properties for the peripheral, including `python_peripheral` (the class name) and `inline_module` (the source file) [avatar2/targets/qemu_target.py:221-231]().
2.  **Execution**: QEMU loads the specified Python module and instantiates the class.
3.  **MMIO Handling**: When the guest CPU accesses the peripheral's address range, QEMU's memory subsystem traps the access and invokes the Python methods `read_memory` or `write_memory` defined in the `AvatarPeripheral` base class [avatar2/peripherals/avatar_peripheral.py:41-94]().

### Peripheral Registration Diagram
This diagram shows how a user-defined class in "Natural Language/User Space" becomes a concrete "Code Entity" inside the emulated environment.

**Natural Language to Code Entity: Peripheral Attachment**
```mermaid
graph TD
    UserClass["User-defined Peripheral Class (e.g., HelloWorldPeripheral)"] -- "Passed to 'emulate' kwarg" --> AddMR["avatar.add_memory_range()"]
    AddMR -- "Stores in" --> MR["MemoryRange Object"]
    
    subgraph "Code Entity Space: QemuTarget"
        GenConfig["generate_qemu_config()"]
        JSON["conf_json"]
    end
    
    MR -- "If 'emulate' is set" --> GenConfig
    GenConfig -- "Sets qemu_name to" --> PyDev["'avatar-pyperipheral'"]
    PyDev -- "Writes class path to" --> JSON
    JSON -- "Loaded by" --> QEMU["avatar-qemu binary"]
```
**Sources:** [avatar2/targets/qemu_target.py:171-231](), [handbook/0x03_memory.md:81-128]()

---

## Inline Emulation & PC-Awareness

Avatar² supports "inline" emulation where the peripheral logic runs in the same process as the orchestrator or is directly coupled with the target's execution loop.

### PC-Aware Handlers
A powerful feature of `AvatarPeripheral` is the ability to sense the Program Counter (PC) of the instruction triggering the peripheral access.
*   The base class uses `inspect.signature` to check if the registered handlers accept a `pc` parameter [avatar2/peripherals/avatar_peripheral.py:20-32]().
*   The result is cached in `read_supports_pc` and `write_supports_pc` [avatar2/peripherals/avatar_peripheral.py:25, 32]().
*   When `read_memory` or `write_memory` is called, if PC-support is detected, the `pc` value is passed into the handler's `kwargs` [avatar2/peripherals/avatar_peripheral.py:65-67, 92-94]().

### Implementation of Handlers
Peripherals use an `IntervalTree` to map specific offsets within their range to specific Python functions [avatar2/peripherals/avatar_peripheral.py:17-18]().

| Method | Role | Implementation Detail |
|--------|------|-----------------------|
| `__init__` | Setup | Initializes `read_handler` and `write_handler` IntervalTrees [avatar2/peripherals/avatar_peripheral.py:13-18](). |
| `read_memory` | Dispatch | Calculates `offset = address - self.address` and calls the handler associated with that interval [avatar2/peripherals/avatar_peripheral.py:69-94](). |
| `write_memory` | Dispatch | Similar to read, but passes the `value` to the registered function [avatar2/peripherals/avatar_peripheral.py:41-67](). |

### Data Flow: MMIO Dispatch
```mermaid
sequenceDiagram
    participant T as Target (QEMU/Unicorn)
    participant AP as AvatarPeripheral
    participant IT as IntervalTree (read_handler)
    participant H as User Handler (e.g., read_status_reg)

    T->>AP: read_memory(address, size, pc)
    AP->>AP: Calculate offset (address - base)
    AP->>IT: search(offset)
    IT-->>AP: interval.data (Handler Function)
    AP->>AP: check write_supports_pc
    AP->>H: handler(offset, size, pc=pc)
    H-->>AP: return data
    AP-->>T: return data
```
**Sources:** [avatar2/peripherals/avatar_peripheral.py:12-94](), [avatar2/peripherals/utility_peripherals.py:43-68]()

---

# Page: Plugins

# Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/__init__.py](avatar2/plugins/__init__.py)
- [avatar2/plugins/gdb_core_dumper.py](avatar2/plugins/gdb_core_dumper.py)
- [avatar2/plugins/gdb_memory_map_loader.py](avatar2/plugins/gdb_memory_map_loader.py)
- [handbook/0x06_plugins.md](handbook/0x06_plugins.md)
- [tests/gdb_memory_map_loader.py](tests/gdb_memory_map_loader.py)

</details>



The Avatar² plugin system allows for extending the functionality of the `Avatar` orchestrator and its `Target` objects without bloating the core codebase [handbook/0x06_plugins.md:3-7](). Plugins can add new methods to existing classes, register callbacks to the [Watchmen & Messaging System](#2.2), or introduce entirely new orchestration logic.

## Plugin Loading Mechanism

Plugins are loaded via the `load_plugin()` method of the `Avatar` instance. When a plugin is loaded, Avatar² looks for a `load_plugin(avatar)` function within the plugin module and executes it [avatar2/plugins/gdb_memory_map_loader.py:65-72]().

```python
from avatar2 import Avatar
avatar = Avatar()
avatar.load_plugin('orchestrator') # Loads the orchestrator plugin
```

### The Plugin Namespace
Plugins typically perform the following actions during initialization:
1.  **Inject Methods**: Use `MethodType` to attach new functions to the `Avatar` object or all currently registered `Target` objects [avatar2/plugins/gdb_core_dumper.py:60-66]().
2.  **Register Watchmen**: Add callbacks to events like `AddTarget` to ensure that targets added *after* the plugin is loaded also receive the new methods [avatar2/plugins/gdb_memory_map_loader.py:60-68]().
3.  **State Management**: Initialize internal variables within the `Avatar` object to track plugin-specific state (e.g., orchestration transitions).

### Plugin-to-Entity Association
The following diagram illustrates how the `load_plugin` mechanism bridges the plugin code with the core Avatar² entities.

**Plugin Injection Architecture**
```mermaid
graph TD
    subgraph "Avatar² Core"
        A["Avatar (Class)"]
        T["Target (Class)"]
        W["Watchmen (Event System)"]
    end

    subgraph "Plugin: gdb_memory_map_loader"
        LP["load_plugin(avatar)"]
        T_CB["target_added_callback()"]
        LMM["load_memory_mappings()"]
    end

    LP -->| "MethodType()" | A
    LP -->| "add_watchman('AddTarget')" | W
    W -->| "triggers" | T_CB
    T_CB -->| "injects methods" | T
    LMM -.->| "calls" | GDB["GDBProtocol.get_mappings()"]
```
Sources: [avatar2/plugins/gdb_memory_map_loader.py:10-72](), [avatar2/plugins/gdb_core_dumper.py:51-67]()

---

## Bundled Plugins Overview

### Orchestrator, Disassembler & Assembler
These plugins provide the foundational tools for automated execution and code analysis.
*   **Orchestrator**: Moves beyond sequential scripts by defining `Transition` objects. It automates state synchronization (registers and memory) between targets when specific execution addresses are hit [handbook/0x06_plugins.md:21-50]().
*   **Disassembler**: Integrates the Capstone engine to provide `disassemble()` and `disassemble_pretty()` methods to all targets [handbook/0x06_plugins.md:54-60]().
*   **Assembler**: Integrates the Keystone engine to allow for on-the-fly assembly of instructions into target memory.

For details, see [Orchestrator, Disassembler & Assembler Plugins](#7.1).

### GDB-Specific Plugins
These plugins extend `GDBTarget` with features specific to the GDB protocol and debugging workflows.
*   **GDB Core Dumper**: Adds `dump_core(filename)` to targets. It leverages the GDB `generate-core-file` command to save the current execution state to disk [avatar2/plugins/gdb_core_dumper.py:16-48]().
*   **GDB Memory Map Loader**: Automates the population of the Avatar memory layout by parsing `info proc mappings` from a remote GDB session [avatar2/plugins/gdb_memory_map_loader.py:18-53]().
*   **GDB Server**: Allows Avatar² to act as a GDB stub, exposing a virtualized or forwarded target to external debuggers like IDA Pro or Ghidra.

For details, see [GDB Plugins (Core Dumper, Memory Map Loader, GDB Server)](#7.2).

### ARM-Specific Plugins
Specialized plugins for ARM architectures, focusing on hardware-in-the-loop and interrupt handling.
*   **ARMv7-M Interrupt Forwarder**: Forwards hardware interrupts from a physical microcontroller to a virtual target (like QEMU) [8.2]().
*   **HWRunner**: Facilitates "Hardware-in-the-loop" function calls, allowing a virtual target to execute specific functions on physical hardware.
*   **SVD Mapper**: Parses System View Description (SVD) files to automatically create peripheral memory ranges and register definitions.

For details, see [ARM-Specific Plugins](#7.3).

---

## Summary Table of Key Methods

| Plugin | Method Added to Target | Description |
| :--- | :--- | :--- |
| `orchestrator` | `add_transition()` | Defines a trigger for state transfer between targets [handbook/0x06_plugins.md:40]() |
| `disassembler` | `disassemble_pretty()` | Returns a string of disassembled instructions at the current PC [handbook/0x06_plugins.md:58]() |
| `gdb_core_dumper` | `dump_core()` | Triggers a core dump via the GDB protocol [avatar2/plugins/gdb_core_dumper.py:52]() |
| `gdb_memory_map_loader` | `load_memory_mappings()` | Syncs Avatar memory ranges with the target's OS mappings [avatar2/plugins/gdb_memory_map_loader.py:57]() |

**Entity Mapping: GDB Plugin Interactions**
```mermaid
graph LR
    subgraph "Target Space"
        GT["GDBTarget"]
    end

    subgraph "Plugin Space"
        GCD["gdb_core_dumper"]
        GML["gdb_memory_map_loader"]
    end

    subgraph "Protocol Space"
        GEP["GDBProtocol.execution"]
    end

    GCD -- "target.dump_core()" --> GEP
    GML -- "target.load_memory_mappings()" --> GEP
    GEP -- "console_command('generate-core-file')" --> GCD
    GEP -- "get_mappings()" --> GML
```
Sources: [avatar2/plugins/gdb_core_dumper.py:36-46](), [avatar2/plugins/gdb_memory_map_loader.py:28-39]()

---

# Page: Orchestrator, Disassembler & Assembler Plugins

# Orchestrator, Disassembler & Assembler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/memory_range.py](avatar2/memory_range.py)
- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/assembler.py](avatar2/plugins/assembler.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/plugins/instruction_forwarder.py](avatar2/plugins/instruction_forwarder.py)
- [avatar2/plugins/orchestrator.py](avatar2/plugins/orchestrator.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)

</details>



This page details the Avatar² plugins responsible for high-level execution control and binary analysis integration. These plugins extend the `Avatar` and `Target` classes to provide automated execution flows (Orchestrator), instruction inspection (Disassembler), and code modification (Assembler).

## 1. Orchestrator Plugin

The Orchestrator plugin provides the logic for automated multi-target execution. It allows the user to define "transitions" where execution switches from one target to another based on breakpoints at specific addresses, automatically synchronizing state between them.

### 1.1 Core Components and Data Flow

The orchestrator relies on the `Transition` class to define the relationship between two targets at a specific memory address.

| Class / Entity | Role |
| --- | --- |
| `Transition` | Container for transition metadata: source/destination targets, address, and synchronization requirements [avatar2/plugins/orchestrator.py:26-40](). |
| `OrchestrationStopReason` | Enum defining why orchestration halted (e.g., `TARGET_EXITED`, `USER_REQUESTED`) [avatar2/plugins/orchestrator.py:19-24](). |
| `transition_callback` | The primary logic executed when a breakpoint is hit; it triggers state transfer and resumes the destination target [avatar2/plugins/orchestrator.py:49-70](). |

### 1.2 Orchestration Lifecycle

Orchestration is managed through the `Avatar` object. When a plugin is loaded, it injects methods like `start_orchestration` and `add_transition` into the `Avatar` instance [avatar2/plugins/orchestrator.py:158-164]().

**Orchestration Execution Flow**
1. **Definition**: User calls `add_transition(address, from_target, to_target, ...)` to populate `avatar.transitions` [avatar2/plugins/orchestrator.py:72-84]().
2. **Activation**: `enable_transitions()` is called, which sets physical or software breakpoints on all `from_target` instances at the specified addresses [avatar2/plugins/orchestrator.py:86-93]().
3. **Execution**: `start_orchestration()` initializes targets and calls `target.cont()` on the `start_target` [avatar2/plugins/orchestrator.py:115-124]().
4. **Trigger**: Upon hitting a breakpoint, `transition_callback` is invoked via the `Watchmen` system [avatar2/plugins/orchestrator.py:153-156]().
5. **State Transfer**: The orchestrator calls `avatar.transfer_state()` to synchronize registers and memory ranges between the targets [avatar2/plugins/orchestrator.py:57-58]().
6. **Handover**: Execution resumes on the `to_target` unless the transition is marked with `stop=True` [avatar2/plugins/orchestrator.py:61-65]().

### 1.3 Entity Mapping: Orchestrator Logic
This diagram bridges the high-level orchestration concepts to the internal code entities.

"Orchestrator Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Transition Point"]
        B["State Sync"]
        C["Stop Reason"]
    end

    subgraph "Code Entity Space"
        A1["Transition Object"]
        A2["add_transition()"]
        B1["avatar.transfer_state()"]
        B2["transition_callback()"]
        C1["OrchestrationStopReason (Enum)"]
        C2["stop_orchestration()"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2

    A2 -- "populates" --> A1
    B2 -- "calls" --> B1
    C2 -- "sets" --> C1
```
Sources: [avatar2/plugins/orchestrator.py:19-40](), [avatar2/plugins/orchestrator.py:49-84](), [avatar2/plugins/orchestrator.py:133-142]()

---

## 2. Disassembler Plugin

The Disassembler plugin integrates the **Capstone** engine into Avatar² targets. It allows for on-the-fly disassembly of memory from any active target.

### 2.1 Key Functions
- `disassemble(addr, insns, arch, mode, detail)`: Fetches bytes from the target's memory and returns a list of Capstone instruction objects [avatar2/plugins/disassembler.py:6-42]().
- `disassemble_pretty(addr, insns)`: A wrapper that returns a human-readable string of the disassembly [avatar2/plugins/disassembler.py:45-57]().

### 2.2 Implementation Details
The plugin dynamically attaches these methods to `Target` objects using `MethodType` when a target is added to the Avatar instance [avatar2/plugins/disassembler.py:60-71](). It automatically retrieves the architecture and mode (e.g., Thumb mode for ARM) from the target's `_arch` attribute [avatar2/plugins/disassembler.py:22-24]().

Sources: [avatar2/plugins/disassembler.py:1-72]()

---

## 3. Assembler Plugin

The Assembler plugin utilizes the **Keystone** engine to provide assembly and code injection capabilities.

### 3.1 Functionality
The plugin provides two primary interfaces for targets:
1. `assemble(asmstr, addr)`: Converts an assembly string into raw bytes based on the target's current architecture and PC [avatar2/plugins/assembler.py:7-26]().
2. `inject_asm(asmstr, addr, patch)`: Assembles the string and immediately writes the resulting bytes into the target's memory using `write_memory` [avatar2/plugins/assembler.py:29-53]().

### 3.2 Code Injection Flow
The `inject_asm` function supports a `patch` dictionary, allowing users to overwrite specific offsets within the assembled block before injection [avatar2/plugins/assembler.py:50-52]().

"Assembler & Disassembler Data Flow"
```mermaid
graph LR
    subgraph "Target Context"
        PC["target.regs.pc"]
        MEM["target.read_memory()"]
        WRITE["target.write_memory()"]
    end

    subgraph "Disassembler Plugin"
        CS["Capstone Engine"]
        DIS["disassemble()"]
    end

    subgraph "Assembler Plugin"
        KS["Keystone Engine"]
        ASM["assemble()"]
        INJ["inject_asm()"]
    end

    MEM --> DIS
    DIS --> CS
    ASM --> KS
    KS --> INJ
    INJ --> WRITE
    PC -. "Default Address" .-> DIS
    PC -. "Default Address" .-> ASM
```
Sources: [avatar2/plugins/disassembler.py:24-33](), [avatar2/plugins/assembler.py:19-26](), [avatar2/plugins/assembler.py:42-53]()

---

## 4. Instruction Forwarder Plugin

The Instruction Forwarder is a specialized plugin that leverages both the Orchestrator and Disassembler to handle "unemulated" instructions [avatar2/plugins/instruction_forwarder.py:6-34]().

### 4.1 Mechanism
1. It scans a memory region (either from a file or from a target) using Capstone [avatar2/plugins/instruction_forwarder.py:19-26]().
2. It identifies specific instructions that the current target cannot execute (e.g., hardware-specific MSR/MRS instructions in a QEMU target).
3. It automatically calls `add_transition` for every occurrence of these instructions, switching execution to a hardware target to execute the instruction and then switching back [avatar2/plugins/instruction_forwarder.py:30-33]().

Sources: [avatar2/plugins/instruction_forwarder.py:1-40]()

---

# Page: GDB Plugins (Core Dumper, Memory Map Loader, GDB Server)

# GDB Plugins (Core Dumper, Memory Map Loader, GDB Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/gdb/arm-target.xml](avatar2/plugins/gdb/arm-target.xml)
- [avatar2/plugins/gdb/x86_64-target.xml](avatar2/plugins/gdb/x86_64-target.xml)
- [avatar2/plugins/gdb_core_dumper.py](avatar2/plugins/gdb_core_dumper.py)
- [avatar2/plugins/gdb_memory_map_loader.py](avatar2/plugins/gdb_memory_map_loader.py)
- [avatar2/plugins/gdbserver.py](avatar2/plugins/gdbserver.py)
- [handbook/0x06_plugins.md](handbook/0x06_plugins.md)
- [tests/gdb_memory_map_loader.py](tests/gdb_memory_map_loader.py)

</details>



The GDB-related plugins in Avatar² extend the capabilities of `GDBTarget` objects and allow Avatar² to act as a GDB server (RSP stub) for external debuggers. These plugins facilitate state extraction (core dumps), automated memory layout discovery from remote processes, and interoperability with standard GDB clients.

## GDB Core Dumper

The `gdb_core_dumper` plugin enables the generation of ELF core dumps from a running `GDBTarget` [avatar2/plugins/gdb_core_dumper.py:1-6]() [handbook/0x06_plugins.md:74-78](). This is particularly useful for capturing the state of a remote process or firmware for offline analysis.

### Implementation and Usage
When loaded via `avatar.load_plugin('gdb_core_dumper')`, the plugin injects the `dump_core` method into the `Avatar` instance and all existing/future `GDBTarget` objects [avatar2/plugins/gdb_core_dumper.py:60-67]().

The plugin utilizes the GDB maintenance command `generate-core-file` via the target's execution protocol [avatar2/plugins/gdb_core_dumper.py:36-46]().

| Method | Parameters | Description |
| --- | --- | --- |
| `dump_core(file)` | `core_filename` (str) | Saves the core dump. If no path is provided, it uses `avatar.output_directory` and the remote PID [avatar2/plugins/gdb_core_dumper.py:16-21](). |

### Data Flow: Core Dumping
The following diagram illustrates how the `dump_core` call traverses from the plugin to the GDB backend.

**Core Dumper Logic Flow**
```mermaid
graph TD
    subgraph "Plugin Space"
        A["dump_core_target()"] --> B["dump_core()"]
    end
    
    subgraph "Avatar Core"
        B --> C["target.protocols.execution.console_command()"]
    end
    
    subgraph "GDB Backend"
        C --> D["GDB/MI: 'generate-core-file'"]
        D --> E[".core file on disk"]
    end
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: [avatar2/plugins/gdb_core_dumper.py:8-48](), [handbook/0x06_plugins.md:93-101]()

---

## GDB Memory Map Loader

The `gdb_memory_map_loader` plugin automates the population of Avatar²'s `MemoryLayout` by querying a `GDBTarget` for its remote process mappings [avatar2/plugins/gdb_memory_map_loader.py:10-18]().

### Mapping Extraction
The plugin calls `target.protocols.execution.get_mappings()`, which typically executes the GDB command `info proc mappings` [avatar2/plugins/gdb_memory_map_loader.py:28-29](). It parses the output to extract:
*   **Start/End Addresses**: The boundaries of the memory segment [avatar2/plugins/gdb_memory_map_loader.py:32-33]().
*   **Size**: The length of the mapping [avatar2/plugins/gdb_memory_map_loader.py:34]().
*   **Object**: The file or backing store associated with the mapping [avatar2/plugins/gdb_memory_map_loader.py:36]().

### Integration with Avatar² Memory
By default, the plugin can update the global `avatar.memory_ranges` using an `IntervalTree` [avatar2/plugins/gdb_memory_map_loader.py:40-53](). It also supports setting the `forwarded` flag, allowing Avatar² to automatically redirect access to these ranges back to the source GDB target [avatar2/plugins/gdb_memory_map_loader.py:47-48]().

**Entity Mapping: GDB Info to Avatar Memory**
```mermaid
graph LR
    subgraph "GDB 'info proc mappings'"
        GDB_S["Start Addr"]
        GDB_E["End Addr"]
        GDB_O["objfile"]
    end

    subgraph "avatar2.plugins.gdb_memory_map_loader"
        L["load_memory_mappings()"]
    end

    subgraph "Avatar Core Entities"
        AMR["MemoryRange"]
        AIT["IntervalTree"]
    end

    GDB_S --> L
    GDB_E --> L
    GDB_O --> L
    L --> AMR
    AMR --> AIT
    AIT -- "update=True" --> AV["avatar.memory_ranges"]

    style GDB_S fill:none
    style GDB_E fill:none
    style GDB_O fill:none
    style L fill:none
    style AMR fill:none
    style AIT fill:none
    style AV fill:none
```
Sources: [avatar2/plugins/gdb_memory_map_loader.py:18-53](), [tests/gdb_memory_map_loader.py:53-61]()

---

## GDB Server Plugin

The `gdbserver` plugin provides the `GDBRSPServer` class, which implements the GDB Remote Serial Protocol (RSP). This allows a standard GDB client to connect to Avatar² and debug any Avatar² target as if it were a native GDB stub [avatar2/plugins/gdbserver.py:28-41]().

### Implementation Details
`GDBRSPServer` inherits from `threading.Thread` and runs a socket listener loop [avatar2/plugins/gdbserver.py:28-34](). It translates incoming RSP packets into Avatar² target actions.

#### Key Packet Handlers
The server maps RSP command characters to internal methods in the `self.handlers` dictionary [avatar2/plugins/gdbserver.py:53-70]():

| RSP Packet | Method | Avatar² Action |
| --- | --- | --- |
| `g` | `read_registers` | Calls `target.read_register()` for all registers in XML [avatar2/plugins/gdbserver.py:181-193](). |
| `m` | `mem_read` | Calls `target.read_memory()` or forwards via `avatar.get_memory_range()` [avatar2/plugins/gdbserver.py:209-218](). |
| `Z0`/`z0` | `insert_breakpoint` | Calls `target.set_breakpoint()` / `remove_breakpoint()` [avatar2/plugins/gdbserver.py:270-279](). |
| `c` / `s` | `cont` / `step` | Calls `target.cont()` or `target.step()` [avatar2/plugins/gdbserver.py:246-261](). |
| `qRcmd` | `query` | Executes arbitrary Python code via `eval()` and returns result [avatar2/plugins/gdbserver.py:142-152](). |

### XML Register Descriptions
To support different architectures, the server requires an XML register description file [avatar2/plugins/gdbserver.py:40-51](). Avatar² provides default XMLs for:
*   **x86_64**: [avatar2/plugins/gdb/x86_64-target.xml:1-80]()
*   **ARM**: [avatar2/plugins/gdb/arm-target.xml:1-35]()

### Data Flow: External GDB to Avatar² Target
The diagram below shows how an external GDB client interacts with a target (e.g., a `UnicornTarget` or `QemuTarget`) through the `GDBRSPServer`.

**GDBRSPServer Communication Pipeline**
```mermaid
sequenceDiagram
    participant GDB as External GDB Client
    participant RSP as GDBRSPServer (Thread)
    participant AV as Avatar Target (e.g. Unicorn)

    GDB->>RSP: $m<addr>,<len># (Read Memory)
    RSP->>RSP: receive_packet()
    RSP->>AV: target.read_memory(addr, len)
    AV-->>RSP: bytearray
    RSP->>GDB: + (ACK)
    RSP->>GDB: $<hex_data># (Response)
```
Sources: [avatar2/plugins/gdbserver.py:76-105](), [avatar2/plugins/gdbserver.py:209-224]()

### Monitor Commands
The `qRcmd` handler allows the external GDB user to interact with the Avatar² Python environment directly using the `monitor` command in GDB:
```gdb
(gdb) monitor avatar.targets['my_qemu'].stop()
```
The command is received as a hex-encoded string, decoded, and passed to Python's `eval()` [avatar2/plugins/gdbserver.py:142-152]().

Sources: [avatar2/plugins/gdbserver.py:1-280]()

---

# Page: ARM-Specific Plugins

# ARM-Specific Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/peripherals/utility_peripherals.py](avatar2/peripherals/utility_peripherals.py)
- [avatar2/plugins/arm/HWRunner.py](avatar2/plugins/arm/HWRunner.py)
- [avatar2/plugins/arm/INTForwarder.py](avatar2/plugins/arm/INTForwarder.py)
- [avatar2/plugins/arm/__init__.py](avatar2/plugins/arm/__init__.py)
- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/arm/armv7m_interupt_recorder.py](avatar2/plugins/arm/armv7m_interupt_recorder.py)
- [avatar2/plugins/arm/coresight_finder.py](avatar2/plugins/arm/coresight_finder.py)
- [avatar2/plugins/arm/hal.py](avatar2/plugins/arm/hal.py)
- [avatar2/plugins/arm/svd_mapper.py](avatar2/plugins/arm/svd_mapper.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/plugins/instruction_forwarder.py](avatar2/plugins/instruction_forwarder.py)
- [avatar2/plugins/orchestrator.py](avatar2/plugins/orchestrator.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)

</details>



Avatar² provides a suite of plugins specifically designed for the ARM architecture, with a heavy focus on the **ARMv7-M** profile (Cortex-M). These plugins facilitate complex orchestration tasks such as hardware-assisted interrupt forwarding, hardware-in-the-loop function calls (HWRunner), and automated peripheral discovery via CoreSight and SVD.

## 1. ARMv7-M Interrupt Forwarding

The interrupt forwarding system allows a virtual target (e.g., QEMU) to receive and process hardware interrupts from a physical device in real-time. This is achieved by bridging the hardware's CoreSight debug infrastructure with Avatar²'s internal message queue.

### Implementation Details
The system relies on two primary protocols and a plugin to coordinate them:
1.  **CoreSightProtocol**: Manages the hardware target (via OpenOCD). It can inject a "monitor stub" into the hardware RAM to intercept ISR execution [avatar2/protocols/coresight.py:190-199]().
2.  **ARMV7MInterruptProtocol**: Manages the virtual target (QEMU). it uses POSIX message queues to communicate interrupt entry/exit events between the Avatar² python process and the QEMU process [avatar2/protocols/armv7m_interrupt.py:54-61]().
3.  **armv7m_interrupts plugin**: Orchestrates the state between the two. It listens for `BreakpointHitMessage` on the hardware target (at the stub address) and triggers `inject_interrupt` on the virtual target [avatar2/plugins/arm/armv7m_interrupts.py:47-52]().

### Interrupt Forwarding Data Flow
The following diagram illustrates how an interrupt event travels from physical hardware to the virtual execution environment.

**Diagram: ARMv7-M Interrupt Forwarding Pipeline**
```mermaid
sequenceDiagram
    participant HW as Physical Hardware
    participant OOCD as OpenOCDTarget
    participant CS as CoreSightProtocol
    participant PL as armv7m_interrupts Plugin
    participant QEMU as QemuTarget
    participant V7MP as ARMV7MInterruptProtocol

    HW->>OOCD: Hardware Interrupt Triggers
    OOCD->>CS: Detects ISR Entry (via Stub/Trace)
    CS->>PL: Dispatch BreakpointHitMessage
    PL->>PL: Read xPSR for IRQ Number
    PL->>V7MP: inject_interrupt(irq_num)
    V7MP->>QEMU: execute_command('avatar-armv7m-inject-irq')
    QEMU->>QEMU: Virtual NVIC Triggers ISR
```
Sources: [avatar2/plugins/arm/armv7m_interrupts.py:41-53](), [avatar2/protocols/armv7m_interrupt.py:166-172](), [avatar2/protocols/coresight.py:148-190]()

---

## 2. HWRunner (HAL Function Bridging)

The **HWRunner** plugin enables "Function-Level Forwarding." It allows a virtual target to execute specific functions (like complex HAL drivers) on the actual hardware target and then resume virtual execution with the returned results.

### Key Components
*   **HWFunction**: A class defining the target address, arguments (`FuncArg`), and return values for a hardware-side call [avatar2/plugins/arm/hal.py:64-81]().
*   **RegisterFuncArg**: Specialized argument type that pulls values from the virtual target's registers to pass to the hardware [avatar2/plugins/arm/hal.py:28-34]().
*   **HWEnterMessage / HWExitMessage**: Messages that trigger the context transfer between targets [avatar2/plugins/arm/HWRunner.py:13-13]().

### Implementation
When a `HWEnterMessage` is received, the plugin:
1.  Reads argument values from the `virtual_target` [avatar2/plugins/arm/HWRunner.py:31-32]().
2.  Optionally transfers memory buffers from the virtual environment to the hardware [avatar2/plugins/arm/HWRunner.py:33-36]().
3.  Triggers the function call on the hardware via the `hal` protocol [avatar2/plugins/arm/HWRunner.py:44-44]().

**Diagram: HWRunner Entity Mapping**
```mermaid
graph TD
    subgraph "Avatar Plugin Space"
        HWR["HWRunnerPlugin"]
        HWF["HWFunction"]
        FA["FuncArg / RegisterFuncArg"]
    end

    subgraph "Target Protocol Space"
        VHAL["QemuARMv7MHWRunnerProtocol"]
        HHAL["ARMv7MHWRunnerProtocol"]
    end

    subgraph "Message Space"
        ENT["HWEnterMessage"]
        EXT["HWExitMessage"]
    end

    HWR -->|Manages| HWF
    HWF -->|Contains| FA
    VHAL -->|Emits| ENT
    HHAL -->|Emits| EXT
    ENT -->|Triggers| HWR
    EXT -->|Triggers| HWR
```
Sources: [avatar2/plugins/arm/HWRunner.py:18-41](), [avatar2/plugins/arm/hal.py:64-81](), [avatar2/protocols/qemu_HWRunner.py:1-10]()

---

## 3. CoreSight Finder & SVD Mapper

These plugins automate the discovery and mapping of ARM peripheral registers.

### CoreSight Finder
This plugin monitors `RemoteMemoryWrite` events. If a target writes the "magic" CoreSight unlock value (`0xC5ACCE55`), the plugin automatically probes the surrounding memory to identify the CoreSight component type (e.g., Trace Sink, Trace Source, Debug Logic) by reading the `CIDR0-3` and `Device Type` registers [avatar2/plugins/arm/coresight_finder.py:76-98]().

### SVD Mapper
The `svd_mapper` plugin integrates the `cmsis-svd` parser. It allows Avatar² to load a vendor-provided SVD (System View Description) file and automatically populate the memory layout with peripheral ranges defined in the XML [avatar2/plugins/arm/svd_mapper.py:10-17]().

| Plugin | Trigger | Action |
| :--- | :--- | :--- |
| **CoreSight Finder** | `RemoteMemoryWrite` of `0xC5ACCE55` [avatar2/plugins/arm/coresight_finder.py:77]() | Parses `CIDR` registers and identifies component type [avatar2/plugins/arm/coresight_finder.py:86-98]() |
| **SVD Mapper** | Manual call to `avatar.load_svd()` [avatar2/plugins/arm/svd_mapper.py:26]() | Iterates peripherals and calls `add_memory_range()` [avatar2/plugins/arm/svd_mapper.py:12-17]() |

Sources: [avatar2/plugins/arm/coresight_finder.py:10-109](), [avatar2/plugins/arm/svd_mapper.py:1-27]()

---

## 4. INTForwarder (Advanced Interrupt Handling)

The `INTForwarder` is a more advanced version of the interrupt forwarding logic, designed to handle interrupt state synchronization and queuing.

### Key Capabilities
*   **State Transfer**: The `transfer_interrupt_state` function copies the Vector Table Offset Register (VTOR) and NVIC enabled-interrupt bitmask from hardware to the virtual target [avatar2/plugins/arm/INTForwarder.py:91-106]().
*   **Interrupt Queuing**: If the virtual target is not in a `RUNNING` state when a hardware interrupt occurs, the plugin can queue the IRQ using `queue_irq` to be delivered once the target resumes [avatar2/plugins/arm/INTForwarder.py:114-117]().
*   **NVIC Forwarding**: Writes to the virtual NVIC memory range (0xE000E000 - 0xE000F000) can be forwarded back to the hardware NVIC to keep the physical peripheral state in sync [avatar2/plugins/arm/INTForwarder.py:155-171]().

**Diagram: INTForwarder Logic**
```mermaid
graph LR
    subgraph "Virtual Target (QEMU)"
        VNVIC["Virtual NVIC"]
        VIRQ["QEmuARMV7MInterruptProtocol"]
    end

    subgraph "INTForwarder Plugin"
        FH["forward_interrupt()"]
        TIS["transfer_interrupt_state()"]
        RNVIC["_remote_memory_write_nvic()"]
    end

    subgraph "Hardware Target (OpenOCD)"
        HVIC["Physical NVIC"]
        HIRQ["ARMV7INTForwarderProtocol"]
    end

    HIRQ -->|TargetInterruptEnter| FH
    FH -->|inject_interrupt| VIRQ
    VNVIC -->|RemoteMemoryWrite| RNVIC
    RNVIC -->|write_memory| HVIC
    HVIC -->|get_vtor / get_enabled| TIS
    TIS -->|set_vector_table_base| VIRQ
```
Sources: [avatar2/plugins/arm/INTForwarder.py:21-133](), [avatar2/plugins/arm/armv7m_interrupts.py:155-171]()

---

## 5. Summary of ARM-Specific Entities

| Class/Function | File | Role |
| :--- | :--- | :--- |
| `CoreSightProtocol` | [avatar2/protocols/coresight.py:55]() | Manages hardware trace and monitor stub injection. |
| `ARMV7MInterruptProtocol` | [avatar2/protocols/armv7m_interrupt.py:36]() | Communicates with QEMU's virtual NVIC via POSIX MQ. |
| `HWRunnerPlugin` | [avatar2/plugins/arm/HWRunner.py:18]() | Orchestrates cross-target function calls. |
| `enable_interrupt_forwarding` | [avatar2/plugins/arm/armv7m_interrupts.py:61]() | Main entry point to enable IRQ synchronization. |
| `load_svd` | [avatar2/plugins/arm/svd_mapper.py:10]() | Populates memory layout from SVD files. |

Sources: [avatar2/protocols/coresight.py:1-55](), [avatar2/protocols/armv7m_interrupt.py:1-36](), [avatar2/plugins/arm/HWRunner.py:1-18](), [avatar2/plugins/arm/armv7m_interrupts.py:1-61](), [avatar2/plugins/arm/svd_mapper.py:1-10]()

---

# Page: ARM Interrupt Forwarding & CoreSight

# ARM Interrupt Forwarding & CoreSight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)

</details>



The ARM Interrupt Forwarding subsystem is a specialized component of Avatar² designed to synchronize the interrupt state between a hardware target (typically an ARMv7-M microcontroller) and an emulator (typically QEMU). This allows for high-fidelity "hybrid" execution where peripheral interrupts triggered on real hardware can be transparently injected into the emulated environment.

The system relies on two primary mechanisms: **CoreSight** for hardware-side event detection and **POSIX Message Queues** for low-latency Inter-Process Communication (IPC) with QEMU.

### System Architecture Overview

The following diagram illustrates the relationship between the hardware target, the Avatar² orchestrator, and the QEMU emulator.

**Interrupt Forwarding Control Flow**
```mermaid
graph TD
    subgraph "Hardware Target (ARMv7-M)"
        HW_CPU["CPU Core"]
        CS["CoreSight (DWT/ITM/TPIU)"]
        STUB["Monitor Stub (IVT Hijack)"]
    end

    subgraph "Avatar² Orchestrator"
        PLUGIN["armv7m_interrupts Plugin"]
        CSP["CoreSightProtocol"]
        AV7MP["ARMV7MInterruptProtocol"]
    end

    subgraph "Emulator (QEMU)"
        Q_CORE["QEMU V7M Core"]
        Q_MON["QMP Monitor"]
        Q_IPC["QEMU IPC Bridge"]
    end

    HW_CPU -- "Triggers IRQ" --> CS
    CS -- "Trace Stream" --> CSP
    STUB -- "Breakpoint Hit" --> CSP
    CSP -- "RemoteInterruptEnterMessage" --> PLUGIN
    PLUGIN -- "inject_interrupt()" --> AV7MP
    AV7MP -- "POSIX MQ" --> Q_IPC
    Q_IPC -- "NVIC Injection" --> Q_CORE
    Q_MON -- "Enable Command" --> Q_IPC
```
**Sources:** [avatar2/plugins/arm/armv7m_interrupts.py:41-53](), [avatar2/protocols/coresight.py:148-190](), [avatar2/protocols/armv7m_interrupt.py:110-123]()

---

### Hardware Tracing via CoreSight

The `CoreSightProtocol` manages the hardware-side of interrupt detection. It primarily interacts with an `OpenOCDTarget` to configure the ARM CoreSight components (DWT, ITM, and TPIU) or to inject a monitor stub for more reliable event trapping.

Key features include:
*   **Vector Table Manipulation**: Reading and writing the Vector Table Offset Register (`SCB_VTOR`) [avatar2/protocols/coresight.py:102-113]().
*   **Interrupt Injection**: Using the Software Trigger Interrupt Register (`SCB_STIR`) to trigger interrupts on the hardware [avatar2/protocols/coresight.py:83-86]().
*   **Monitor Stub**: A small assembly loop injected into the target's RAM. By hijacking the Interrupt Vector Table (IVT), Avatar² can redirect interrupts to this stub, which then triggers a breakpoint that Avatar² catches to identify the firing IRQ [avatar2/protocols/coresight.py:194-205]().

For a deep dive into bitstream parsing and stub assembly, see **[CoreSight Protocol & Hardware Tracing (#8.1)]**.

**Sources:** [avatar2/protocols/coresight.py:55-78](), [avatar2/protocols/coresight.py:148-190]()

---

### QEMU IPC Bridge

The `ARMV7MInterruptProtocol` facilitates communication with a modified QEMU instance. It uses POSIX message queues to pass structured notifications about interrupt entry and exit events.

*   **Message Structures**: Uses `V7MRemoteInterruptNotification` to communicate IRQ numbers and operation types (ENTER/EXIT) [avatar2/protocols/armv7m_interrupt.py:19-25]().
*   **QMP Integration**: Enables forwarding by sending the `avatar-armv7m-enable-irq` command to the QEMU monitor [avatar2/protocols/armv7m_interrupt.py:116-123]().
*   **Synchronization**: Handles the "magic" PC values used by ARMv7-M for exception return to ensure the emulator and hardware stay in sync during context switches [avatar2/protocols/armv7m_interrupt.py:43-52]().

For details on the message queue implementation and QEMU commands, see **[ARMV7MInterruptProtocol & QEMU IPC Bridge (#8.2)]**.

**Sources:** [avatar2/protocols/armv7m_interrupt.py:36-52](), [avatar2/protocols/armv7m_interrupt.py:166-172]()

---

### The Interrupt Forwarding Plugin

The `armv7m_interrupts` plugin acts as the glue logic. It extends `Avatar` and `Target` objects with the methods necessary to orchestrate the forwarding process.

| Function | Description |
| --- | --- |
| `enable_interrupt_forwarding` | Main entry point to setup source and destination targets for IRQ redirection [avatar2/plugins/arm/armv7m_interrupts.py:61-62](). |
| `forward_interrupt` | Callback that catches hardware breakpoints (from the monitor stub) and triggers injection into the destination [avatar2/plugins/arm/armv7m_interrupts.py:41-53](). |
| `_handle_remote_interrupt_exit_message` | Ensures that when the emulator finishes an ISR, the hardware is also notified or updated [avatar2/plugins/arm/armv7m_interrupts.py:135-153](). |

**Code Entity Mapping**
```mermaid
classDiagram
    class Avatar {
        +enable_interrupt_forwarding()
    }
    class armv7m_interrupts_plugin {
        +forward_interrupt(message)
        +_handle_remote_interrupt_enter_message()
    }
    class CoreSightProtocol {
        +inject_monitor_stub()
        +inject_interrupt(irq_num)
    }
    class ARMV7MInterruptProtocol {
        +inject_interrupt(irq_num)
        +send_interrupt_exit_response()
    }

    Avatar --> armv7m_interrupts_plugin : loads
    armv7m_interrupts_plugin --> CoreSightProtocol : manages HW source
    armv7m_interrupts_plugin --> ARMV7MInterruptProtocol : manages QEMU sink
```
**Sources:** [avatar2/plugins/arm/armv7m_interrupts.py:19-39](), [avatar2/plugins/arm/armv7m_interrupts.py:174-185]()

---

### Child Pages
*   **[CoreSight Protocol & Hardware Tracing](#8.1)**: Details on DWT/ITM configuration and the Monitor Stub assembly.
*   **[ARMV7MInterruptProtocol & QEMU IPC Bridge](#8.2)**: Details on POSIX message queues and QEMU-specific monitor commands.

---

# Page: CoreSight Protocol & Hardware Tracing

# CoreSight Protocol & Hardware Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)
- [avatar2/protocols/openocd.py](avatar2/protocols/openocd.py)

</details>



The `CoreSightProtocol` provides a mechanism for extracting hardware trace information from ARM Cortex-M microcontrollers, specifically focusing on interrupt events and exception entry/exit. It leverages ARM's CoreSight debug architecture, utilizing the Data Watchpoint and Trace (DWT), Instrumentation Trace Macrocell (ITM), and Trace Port Interface Unit (TPIU) components.

## CoreSight Protocol Overview

The `CoreSightProtocol` class [avatar2/protocols/coresight.py:55-77]() inherits from `Thread` and is designed to run as a background parser for trace data. It requires an `OpenOCDProtocol` [avatar2/protocols/coresight.py:11-11]() to be active on the target to provide the underlying transport for trace packets.

### Implementation Logic
The protocol supports two primary modes for capturing execution and interrupt data:
1.  **TCL Tracing**: Utilizing OpenOCD's `tcl_trace` feature to stream hardware trace packets (DWT/ITM) over the TCL machine interface.
2.  **Monitor Stub Injection**: Injecting a small assembly blob into the target's memory to intercept interrupts manually by hijacking the Interrupt Vector Table (IVT).

### Hardware Configuration Flow
When `enable_interrupts(use_tcl_tracing=True)` is called, the protocol configures the hardware registers via OpenOCD [avatar2/protocols/coresight.py:148-188]():
*   **DEMCR**: Sets `TRCENA` (bit 24) to enable access to trace registers [avatar2/protocols/coresight.py:173-174]().
*   **DWT**: Configures `DWT_CTRL` to enable exception tracing [avatar2/protocols/coresight.py:175-176]().
*   **ITM**: Unlocks the ITM via `ITM_LAR` (0xC5ACCE55) and enables stimulus ports [avatar2/protocols/coresight.py:179-183]().
*   **TPIU**: Configures the TPIU for internal UART mode to output trace data [avatar2/protocols/coresight.py:168-170]().

### Protocol Component Interaction
The following diagram illustrates how the `CoreSightProtocol` interacts with the hardware and the Avatar² message system.

**CoreSight Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Hardware (Cortex-M)"
        DWT["DWT (Data Watchpoint & Trace)"]
        ITM["ITM (Instrumentation Trace)"]
        TPIU["TPIU (Trace Port Interface Unit)"]
    end

    subgraph "Avatar2 Code Space"
        OCDP["OpenOCDProtocol"]
        CSP["CoreSightProtocol (Thread)"]
        MS["MONITOR_STUB (Assembly)"]
        AQ["avatar.queue"]
    end

    DWT -->|Exception Events| ITM
    ITM -->|Trace Packets| TPIU
    TPIU -->|Hex Stream| OCDP
    OCDP -->|trace_queue| CSP
    CSP -->|Parse Bitstream| CSP
    CSP -->|RemoteInterruptEnterMessage| AQ
    
    CSP -.->|inject_monitor_stub| MS
    MS -.->|IVT Hijack| DWT
```
**Sources:** [avatar2/protocols/coresight.py:55-188](), [avatar2/protocols/openocd.py:129-146](), [avatar2/plugins/arm/armv7m_interrupts.py:19-39]()

---

## Monitor Stub Injection

For targets where hardware tracing is unreliable or unsupported, `inject_monitor_stub()` [avatar2/protocols/coresight.py:190-190]() provides an alternative.

### MONITOR_STUB Assembly
The stub consists of a loop and an Interrupt Service Routine (ISR) wrapper. The `MONITOR_STUB` is a pre-compiled assembly blob that performs the following:
1.  **Loop**: Hangs the CPU in a tight loop at a known address.
2.  **ISR Wrapper**: When an interrupt triggers, the CPU jumps to the stub. The stub checks a "writeme" memory location. If non-zero, it jumps to that address (allowing for dynamic redirection of execution) [avatar2/protocols/coresight.py:194-200]().

### IVT Hijacking
The protocol hijacks the target's interrupt handling by:
1.  Locating the Vector Table via `SCB_VTOR` [avatar2/protocols/coresight.py:102-110]().
2.  Overwriting specific ISR entries in the IVT using `set_isr(interrupt_num, addr)` [avatar2/protocols/coresight.py:118-120]().
3.  The `armv7m_interrupts` plugin uses this to set a hardware breakpoint on the stub's ISR address [avatar2/plugins/arm/armv7m_interrupts.py:93-97]().

**Sources:** [avatar2/protocols/coresight.py:190-200](), [avatar2/plugins/arm/armv7m_interrupts.py:93-97]()

---

## Interrupt Injection and Control

The protocol provides direct methods to manipulate the Cortex-M Nested Vectored Interrupt Controller (NVIC).

### Key Functions
| Function | Mechanism | Description |
|---|---|---|
| `inject_interrupt(irq_num)` | `SCB_STIR` | Writes the IRQ number to the Software Trigger Interrupt Register [avatar2/protocols/coresight.py:83-85](). |
| `enable_interrupt(irq_num)` | `NVIC_ISER0` | Calculates the correct Interrupt Set-Enable Register and enables the IRQ [avatar2/protocols/coresight.py:87-100](). |
| `get_vtor()` / `set_vtor()` | `SCB_VTOR` | Reads/Writes the Vector Table Offset Register [avatar2/protocols/coresight.py:102-112](). |

**Sources:** [avatar2/protocols/coresight.py:83-112]()

---

## Trace Bitstream Parser

When `use_tcl_tracing` is enabled, the `CoreSightProtocol` thread runs a loop that consumes data from `self.trace_queue` (populated by `OpenOCDProtocol`) [avatar2/protocols/coresight.py:166-187]().

### Data Flow
1.  **OpenOCD Side**: `OpenOCDProtocol.handle_target_notification` identifies `type target_trace` messages, hex-decodes the data, and puts it into `trace_queue` [avatar2/openocd.py:156-176]().
2.  **CoreSight Side**: The thread accumulates data into a `BitStream` [avatar2/protocols/coresight.py:62-62]().
3.  **Parsing**: It looks for ITM/DWT packet headers. Specifically, it looks for exception tracing packets that indicate whether an interrupt has been entered, exited, or returned to [avatar2/protocols/coresight.py:202-210]().

**Entity Mapping: Trace Parsing Pipeline**
```mermaid
sequenceDiagram
    participant HW as Hardware TPIU
    participant OCD as OpenOCDProtocol
    participant CSP as CoreSightProtocol Thread
    participant AV as Avatar Queue

    HW->>OCD: Hex-encoded Trace Data
    OCD->>OCD: regex match "target_trace"
    OCD->>CSP: self.trace_queue.put(binary_data)
    CSP->>CSP: BitStream.append(binary_data)
    Note over CSP: Parse DWT Packet
    CSP->>AV: RemoteInterruptEnterMessage
```
**Sources:** [avatar2/protocols/coresight.py:55-77](), [avatar2/protocols/openocd.py:156-176]()

---

## ARMv7-M Interrupt Forwarding Integration

The `armv7m_interrupts` plugin bridges the `CoreSightProtocol` (hardware side) with the `ARMV7MInterruptProtocol` (emulation side, typically QEMU).

### Forwarding Logic
When a hardware interrupt is detected via CoreSight (either via trace or the stub breakpoint), the plugin:
1.  Reads the `xPSR` register to determine the current `irq_num` [avatar2/plugins/arm/armv7m_interrupts.py:49-50]().
2.  Calls `inject_interrupt(irq_num)` on the destination target (e.g., QEMU) [avatar2/plugins/arm/armv7m_interrupts.py:52-52]().
3.  Synchronizes the NVIC state by forwarding memory writes in the range `0xe000e000` to `0xe000f000` to the hardware target [avatar2/plugins/arm/armv7m_interrupts.py:155-171]().

**Sources:** [avatar2/plugins/arm/armv7m_interrupts.py:41-53](), [avatar2/plugins/arm/armv7m_interrupts.py:155-171]()

---

# Page: ARMV7MInterruptProtocol & QEMU IPC Bridge

# ARMV7MInterruptProtocol & QEMU IPC Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/arm/armv7m_interrupts.py](avatar2/plugins/arm/armv7m_interrupts.py)
- [avatar2/plugins/disassembler.py](avatar2/plugins/disassembler.py)
- [avatar2/protocols/armv7_INTForwarder.py](avatar2/protocols/armv7_INTForwarder.py)
- [avatar2/protocols/armv7_interrupt_recording.py](avatar2/protocols/armv7_interrupt_recording.py)
- [avatar2/protocols/armv7m_interrupt.py](avatar2/protocols/armv7m_interrupt.py)
- [avatar2/protocols/coresight.py](avatar2/protocols/coresight.py)

</details>



The `ARMV7MInterruptProtocol` provides a specialized communication channel between the Avatar² orchestrator and a `QemuTarget` to manage ARMv7-M hardware interrupts. It facilitates two primary workflows: injecting interrupts into a running QEMU instance and extracting interrupt entry/exit notifications to synchronize execution state across multiple targets.

## Overview and Purpose

In ARMv7-M architectures, interrupt handling is tightly coupled with the hardware (NVIC). When an interrupt occurs, the hardware automatically saves the context and branches to the Vector Table. To replicate this behavior in a distributed emulation environment, Avatar² uses a POSIX message queue-based IPC bridge.

This protocol allows:
1.  **Injection**: Forcing QEMU to trigger a specific IRQ via QMP monitor commands.
2.  **Extraction**: Receiving asynchronous notifications when QEMU enters or exits an ISR, which are then converted into `AvatarMessage` objects for the orchestrator.
3.  **Synchronization**: Ensuring that if one target (e.g., a hardware board) takes an interrupt, the corresponding emulated target (QEMU) follows suit.

Sources: [avatar2/protocols/armv7m_interrupt.py:37-52](), [avatar2/plugins/arm/armv7m_interrupts.py:61-70]()

## POSIX Message Queue Setup

The bridge relies on two POSIX message queues for bi-directional communication. These queues are typically initialized when `enable_interrupts()` is called on the protocol.

| Queue Name | Direction | Purpose |
|---|---|---|
| `rx_queue` | QEMU -> Avatar² | Receives interrupt entry/exit notifications from QEMU. |
| `tx_queue` | Avatar² -> QEMU | Sends acknowledgment messages back to QEMU. |

### Initialization Flow
The protocol is initialized as a `Thread` and requires the QEMU monitor to be active to enable the backend support.

1.  **Command Execution**: It sends the `avatar-armv7m-enable-irq` command to the QEMU monitor, passing the names of the message queues and remote memory queues [avatar2/protocols/armv7m_interrupt.py:116-123]().
2.  **Queue Binding**: It opens the local POSIX message queues using the `posix_ipc` library [avatar2/protocols/armv7m_interrupt.py:128-141]().
3.  **Listener Start**: The protocol starts its internal `run()` loop as a daemon thread [avatar2/protocols/armv7m_interrupt.py:143-144]().

Sources: [avatar2/protocols/armv7m_interrupt.py:54-70](), [avatar2/protocols/armv7m_interrupt.py:110-146]()

## Data Structures (Ctypes)

The protocol uses `ctypes.Structure` to ensure binary compatibility with the QEMU C implementation of the IPC bridge.

### V7MRemoteInterruptNotification
This structure is received from QEMU on the `rx_queue` when an interrupt event occurs.
```python
class V7MRemoteInterruptNotification(Structure):
    _fields_ = [
        ('id', c_uint64),       # Unique message ID for tracking
        ('num_irq', c_uint32),  # The IRQ number (0-255)
        ('operation', c_uint32),# 0 for ENTER, 1 for EXIT
        ('type', c_uint32)      # The EXC_RETURN value for EXIT operations
    ]
```
Sources: [avatar2/protocols/armv7m_interrupt.py:14-25]()

### V7MInterruptNotificationAck
This structure is sent back to QEMU on the `tx_queue` to acknowledge receipt and processing of the notification.
```python
class V7MInterruptNotificationAck(Structure):
    _fields_ = [
        ('id', c_uint64),       # Matching ID from the notification
        ('success', c_uint32),  # Success/Failure flag
        ('operation', c_uint32),# Matching operation type
    ]
```
Sources: [avatar2/protocols/armv7m_interrupt.py:28-33]()

## The Listener Loop (`run`)

The `run()` method implements the background listener that monitors the `rx_queue`.

### Data Flow Diagram: Notification Processing
The following diagram illustrates how a notification from QEMU is transformed into an Avatar² message.

```mermaid
graph TD
    subgraph "QEMU Process"
        Q_IPC["V7M IPC Bridge"]
    end

    subgraph "Avatar2 ARMV7MInterruptProtocol (Thread)"
        RX_Q["posix_ipc.MessageQueue (rx)"]
        BUF_COPY["from_buffer_copy()"]
        OP_CHECK{"Check Operation"}
        MSG_ENTER["RemoteInterruptEnterMessage"]
        MSG_EXIT["RemoteInterruptExitMessage"]
    end

    subgraph "Avatar2 Orchestrator"
        AV_Q["avatar.queue"]
    end

    Q_IPC -- "Binary Struct" --> RX_Q
    RX_Q -- "request[0]" --> BUF_COPY
    BUF_COPY --> OP_CHECK
    OP_CHECK -- "ENTER (0)" --> MSG_ENTER
    OP_CHECK -- "EXIT (1)" --> MSG_EXIT
    MSG_ENTER --> AV_Q
    MSG_EXIT --> AV_Q
```

1.  **Receive**: The loop calls `self._rx_queue.receive(0.5)` with a timeout to allow for clean shutdown [avatar2/protocols/armv7m_interrupt.py:78]().
2.  **Deserialize**: The raw buffer is copied into a `V7MRemoteInterruptNotification` instance [avatar2/protocols/armv7m_interrupt.py:82-83]().
3.  **Dispatch**:
    *   If `operation == ENTER`: A `RemoteInterruptEnterMessage` is created containing the IRQ number [avatar2/protocols/armv7m_interrupt.py:85-87]().
    *   If `operation == EXIT`: A `RemoteInterruptExitMessage` is created containing the `type` (EXC_RETURN value) and the IRQ number [avatar2/protocols/armv7m_interrupt.py:88-91]().
4.  **Queue**: The message is placed in the main `avatar_queue` for processing by the orchestrator or plugins [avatar2/protocols/armv7m_interrupt.py:102]().

Sources: [avatar2/protocols/armv7m_interrupt.py:71-105]()

## Key Implementation Functions

### Interrupt Injection
The `inject_interrupt` method allows the orchestrator to manually trigger an IRQ within the emulated target. This is performed via a QMP command rather than the message queue to ensure immediate handling by the QEMU execution engine.

```python
def inject_interrupt(self, interrupt_number, cpu_number=0):
    if isinstance(self._origin, QemuTarget):
        self._origin.protocols.monitor.execute_command(
            'avatar-armv7m-inject-irq',
            {'num_irq': interrupt_number, 'num_cpu': cpu_number}
        )
```
Sources: [avatar2/protocols/armv7m_interrupt.py:166-172]()

### Acknowledgment Messages
QEMU often waits for an acknowledgment before proceeding (depending on the configuration) to ensure synchronization. The protocol provides methods to send these ACKs back via the `tx_queue`.

*   **`send_interrupt_enter_response`**: Confirms entry into an ISR [avatar2/protocols/armv7m_interrupt.py:182-185]().
*   **`send_interrupt_exit_response`**: Confirms completion of an ISR and context restoration [avatar2/protocols/armv7m_interrupt.py:187-190]().

Sources: [avatar2/protocols/armv7m_interrupt.py:182-190]()

## Interaction with Plugins

The `armv7m_interrupts` plugin acts as the glue between this protocol and the rest of the system. It handles the high-level logic of forwarding interrupts between a hardware target (via `CoreSightProtocol`) and a QEMU target (via `ARMV7MInterruptProtocol`).

### Bridge Entity Mapping
The following diagram maps the high-level system names to the specific code entities involved in the IPC bridge.

```mermaid
graph LR
    subgraph "Avatar2 Python Side"
        P_PROTO["ARMV7MInterruptProtocol"]
        P_PLUGIN["armv7m_interrupts.py"]
        P_MSG["RemoteInterruptEnterMessage"]
    end

    subgraph "IPC Layer"
        MQ_RX["POSIX MQ (rx_queue)"]
        MQ_TX["POSIX MQ (tx_queue)"]
    end

    subgraph "QEMU C Side"
        Q_MON["avatar-armv7m-enable-irq (Monitor Cmd)"]
        Q_INJ["avatar-armv7m-inject-irq (Monitor Cmd)"]
        Q_BRIDGE["v7m_remote_interrupt_notification (C Struct)"]
    end

    P_PROTO -- "run() loop" --> MQ_RX
    MQ_RX -- "from_buffer_copy()" --> P_PROTO
    P_PROTO -- "put()" --> P_MSG
    P_MSG -- "handle_message()" --> P_PLUGIN
    P_PLUGIN -- "inject_interrupt()" --> Q_INJ
    P_PROTO -- "execute_command()" --> Q_MON
    P_PROTO -- "send_response()" --> MQ_TX
```

Sources: [avatar2/plugins/arm/armv7m_interrupts.py:35-39](), [avatar2/plugins/arm/armv7m_interrupts.py:118-120](), [avatar2/protocols/armv7m_interrupt.py:110-123]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [tests/binaries/hello_world](tests/binaries/hello_world)
- [tests/binaries/infinite_loop](tests/binaries/infinite_loop)
- [tests/binaries/qemu_arm_test](tests/binaries/qemu_arm_test)
- [tests/test_gdbplugin.py](tests/test_gdbplugin.py)
- [tests/test_gdbprotocol.py](tests/test_gdbprotocol.py)
- [tests/test_inceptionprotocol.py](tests/test_inceptionprotocol.py)
- [tests/test_qemutarget.py](tests/test_qemutarget.py)
- [tests/test_remote_memoryprotocol.py](tests/test_remote_memoryprotocol.py)

</details>



The Avatar² framework includes a comprehensive test suite designed to ensure the reliability of its multi-target orchestration capabilities. The suite covers everything from low-level protocol implementations to complex integration scenarios involving hardware-in-the-loop and peripheral emulation.

Testing is primarily driven by `pytest` and integrated into a CI/CD workflow that validates changes across multiple Python versions and architectures.

### Test Categories

The test suite is divided into several functional areas:

*   **Unit Tests**: Validate individual components like protocols (`GDBProtocol`, `RemoteMemoryProtocol`) and architecture definitions in isolation.
*   **Integration Tests**: Focus on the interaction between the `Avatar` orchestrator and specific targets, such as `QemuTarget` or `PyPandaTarget`.
*   **Smoke Tests**: High-level scripts that execute basic firmware samples to ensure the entire pipeline (loading, execution, and state transfer) is functional.
*   **Peripheral Tests**: Specialized tests for `pyperipheral` integration, ensuring Python-defined peripherals correctly handle I/O from emulated targets.

### Code Entity Mapping

The following diagram illustrates how the test suite interacts with the core Avatar² components.

**Test Suite to Core Component Mapping**
```mermaid
graph TD
    subgraph "Test Suite"
        A["pytest / unittest"]
        B["tests/test_qemutarget.py"]
        C["tests/test_gdbprotocol.py"]
        D["tests/test_remote_memoryprotocol.py"]
    end

    subgraph "Avatar² Core"
        E["avatar2.Avatar"]
        F["avatar2.targets.QemuTarget"]
        G["avatar2.protocols.gdb.GDBProtocol"]
        H["avatar2.protocols.remote_memory.RemoteMemoryProtocol"]
    end

    B -->|Instantiates| E
    B -->|Tests| F
    C -->|Tests| G
    D -->|Tests| H
    F -->|Uses| G
    F -->|Uses| H
```
**Sources:** [tests/test_qemutarget.py:9-14](), [tests/test_gdbprotocol.py:10-11](), [tests/test_remote_memoryprotocol.py:9-12]()

---

### CI Workflow

Avatar² uses GitHub Actions for Continuous Integration. The workflow automates the environment setup, including the compilation of `avatar-qemu` and `PANDA`, before running the test matrix.

| Step | Description | Key Commands / Files |
| :--- | :--- | :--- |
| **Dependency Setup** | Installs `cmake`, `libcapstone`, and `gdb-multiarch`. | [.github/workflows/continuous_integration.yml:30-37]() |
| **Target Build** | Compiles the custom QEMU and PANDA endpoints. | [.github/workflows/continuous_integration.yml:52-57]() |
| **Execution** | Runs tests across Python 3.7, 3.8, and 3.9. | [.github/workflows/continuous_integration.yml:21-21]() |
| **Architecture Coverage** | Explicitly tests `ARM` and `MIPS` targets. | [.github/workflows/continuous_integration.yml:70-93]() |

**Sources:** [.github/workflows/continuous_integration.yml:1-131]()

---

### Unit & Integration Tests

These tests verify the core mechanics of target control and protocol communication.

*   **QemuTarget Lifecycle**: Tests found in `test_qemutarget.py` verify target initialization, single-stepping, and memory R/W operations [tests/test_qemutarget.py:128-165]().
*   **Protocol Integrity**: `test_gdbprotocol.py` ensures that `GDBProtocol` correctly handles register access and breakpoint management [tests/test_gdbprotocol.py:77-122]().
*   **Remote Memory**: `test_remote_memoryprotocol.py` validates the POSIX message queue-based IPC used for forwarding memory requests between targets [tests/test_remote_memoryprotocol.py:25-53]().

For details, see [Unit & Integration Tests](#9.1).

---

### Smoke Tests & PyPeripheral Tests

Smoke tests provide a "big picture" validation by running actual binaries.

*   **Binary Testing**: The suite uses pre-compiled binaries like `hello_world` and `infinite_loop` to verify that GDB plugins and server components can attach and control execution [tests/test_gdbplugin.py:84-147]().
*   **PyPeripheral Integration**: Validates the ability to attach Python-based peripheral models to a `QemuTarget` using the `avatar-rmemory` device [tests/test_qemutarget.py:93-95]().
*   **Hardware Simulation**: `test_inceptionprotocol.py` uses a `FakeCortexM3` class to simulate hardware responses for testing the Inception protocol without requiring physical debuggers [tests/test_inceptionprotocol.py:15-81]().

For details, see [Smoke Tests & PyPeripheral Tests](#9.2).

### Test Environment Layout

The test suite relies on a specific directory structure for binaries and temporary files.

**Test Resource Relationship**
```mermaid
graph LR
    subgraph "Filesystem"
        BIN["tests/binaries/"]
        TMP["/tmp/testava/"]
    end

    subgraph "Tests"
        QT["QemuTargetTestCase"]
        GP["GdbPluginTestCase"]
    end

    QT -->|Loads| BIN
    QT -->|Writes Firmware| TMP
    GP -->|Spawns| BIN
```
**Sources:** [tests/test_qemutarget.py:18-20](), [tests/test_gdbplugin.py:24-31]()

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [avatar2/targets/pypanda_target.py](avatar2/targets/pypanda_target.py)
- [tests/test_gdbplugin.py](tests/test_gdbplugin.py)
- [tests/test_gdbprotocol.py](tests/test_gdbprotocol.py)
- [tests/test_inceptionprotocol.py](tests/test_inceptionprotocol.py)
- [tests/test_pypandatarget.py](tests/test_pypandatarget.py)
- [tests/test_qemutarget.py](tests/test_qemutarget.py)
- [tests/test_remote_memoryprotocol.py](tests/test_remote_memoryprotocol.py)

</details>



The Avatar² test suite is designed to validate the lifecycle management of targets, the correctness of communication protocols, and the integration between emulated components and physical hardware. These tests ensure that the framework's core abstractions—such as memory forwarding and register synchronization—function consistently across different architectures like ARM, MIPS, and x86.

## Test Infrastructure and CI

Avatar² utilizes `pytest` for executing its test suite. The Continuous Integration (CI) pipeline, defined in `.github/workflows/continuous_integration.yml`, automates testing across multiple Python versions (3.7, 3.8, 3.9) and architectures.

The CI environment performs the following setup:
1.  **Dependency Installation**: Installs `cmake`, `build-essential`, `libcapstone-dev`, and `gdb-multiarch` [[.github/workflows/continuous_integration.yml:29-35]]().
2.  **Target Compilation**: Builds `avatar-qemu` with support for `arm-softmmu` and `mips-softmmu` [[.github/workflows/continuous_integration.yml:52-58]]().
3.  **PANDA Setup**: Clones and builds the PANDA analysis framework to support `PyPandaTarget` tests [[.github/workflows/continuous_integration.yml:96-107]]().

**Sources:** [[.github/workflows/continuous_integration.yml:1-131]]()

---

## QemuTarget Lifecycle & Memory Tests

`test_qemutarget.py` focuses on the `QemuTarget` class, specifically its initialization, execution control, and memory interaction capabilities. It validates the "Remote Memory" feature where QEMU forwards memory accesses to a secondary target (often a `FakeTarget` in unit tests).

### Key Test Components
*   **Target Initialization**: `test_initilization` verifies that `qemu.init()` transitions the target to `TargetStates.STOPPED` [[tests/test_qemutarget.py:128-131]]().
*   **Execution Control**: `test_step` ensures that the program counter (`pc`) increments correctly after a single-step operation [[tests/test_qemutarget.py:133-141]]().
*   **Memory Forwarding**: `test_remote_memory_read` and `test_remote_memory_write` verify that accesses to a `MemoryRange` configured with `forwarded=True` and `qemu_name='avatar-rmemory'` correctly reach the `forwarded_to` target [[tests/test_qemutarget.py:166-186]]().

### Data Flow: QEMU Remote Memory Forwarding
The following diagram illustrates how a memory write in QEMU is intercepted and forwarded to a `FakeTarget` during the `test_remote_memory_write` test case.

**QEMU Remote Memory Flow**
```mermaid
sequenceDiagram
    participant T as QemuTargetTestCase
    participant Q as QemuTarget
    participant A as Avatar
    participant F as FakeTarget

    T->>A: add_memory_range(0x101f2000, 0x1000, forwarded=True, forwarded_to=FakeTarget)
    T->>Q: init()
    T->>Q: write_memory(0x101f2000, 4, 0x41414141)
    Note over Q: QEMU intercepts write via<br/>avatar-rmemory device
    Q->>F: write_memory(addr, size, val)
    F-->>Q: True
    T->>F: assert fake_write_val == 0x41414141
```
**Sources:** [[tests/test_qemutarget.py:85-101]](), [[tests/test_qemutarget.py:166-178]]()

---

## GDB Protocol & Plugin Tests

Testing the `GDBProtocol` ensures that Avatar² can reliably communicate with standard debuggers. These tests use a real `gdbserver` instance as the backend.

### GDBProtocol Validation
`test_gdbprotocol.py` validates the GDB Machine Interface (MI) implementation:
*   **Register Access**: Verifies reading and writing registers like `rax` on X86_64 [[tests/test_gdbprotocol.py:82-87]]().
*   **Execution Hooks**: Tests `set_breakpoint` and `set_watchpoint` to ensure execution stops at the desired locations [[tests/test_gdbprotocol.py:89-122]]().
*   **Connection Types**: Validates both TCP and Unix Socket connections via `remote_connect` and `remote_connect_unix` [[tests/test_gdbprotocol.py:40-48]]().

### GDB Server Plugin
`test_gdbplugin.py` tests the `gdbserver` plugin, which allows an Avatar² target to act as a GDB stub itself. This is a "loopback" test where a `GDBProtocol` instance connects to an Avatar² `spawn_gdb_server` instance [[tests/test_gdbplugin.py:40-48]]().

**Sources:** [[tests/test_gdbprotocol.py:25-158]](), [[tests/test_gdbplugin.py:35-151]]()

---

## PyPandaTarget & Inception Tests

### PyPandaTarget
`test_pypandatarget.py` integrates the PANDA analysis framework. It specifically tests:
*   **Callback Registration**: Uses `register_callback` for events like `mmio_before_write` [[avatar2/targets/pypanda_target.py:76-91]](), [[tests/test_pypandatarget.py:93-108]]().
*   **Instruction Hooks**: Uses `add_hook` to execute Python code at specific guest addresses [[avatar2/targets/pypanda_target.py:101-113]](), [[tests/test_pypandatarget.py:111-124]]().
*   **Peripheral Integration**: Attaches a `NucleoUSART` pyperipheral to the PANDA instance [[tests/test_pypandatarget.py:50-51]]().

### Inception Protocol
`test_inceptionprotocol.py` validates the low-latency hardware debugger protocol. Since this requires specific USB hardware, the test uses a `FakeIPCortexM3` to mock the `pyusb` interactions [[tests/test_inceptionprotocol.py:82-110]](). It verifies that memory commands are correctly packed into JTAG/SWD bitstreams [[tests/test_inceptionprotocol.py:36-80]]().

**Sources:** [[avatar2/targets/pypanda_target.py:10-138]](), [[tests/test_pypandatarget.py:28-171]](), [[tests/test_inceptionprotocol.py:113-154]]()

---

## Remote Memory Protocol IPC

The `RemoteMemoryProtocol` handles high-performance memory forwarding via POSIX message queues. `test_remote_memoryprotocol.py` validates the serialization and deserialization of memory requests.

### Request Structure
Requests are encapsulated in the `RemoteMemoryReq` ctypes structure:
| Field | Purpose |
| :--- | :--- |
| `id` | Unique request identifier |
| `pc` | Program Counter of the instruction triggering the access |
| `address` | Target memory address |
| `value` | Data to be written (if applicable) |
| `size` | Access size (1, 2, 4, or 8 bytes) |

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "IPC Space (POSIX MQ)"
        MQ_A["/a (RX Queue)"]
        MQ_B["/b (TX Queue)"]
    end

    subgraph "Code Entity Space"
        RMP["RemoteMemoryProtocol"]
        REQ["RemoteMemoryReq (ctypes)"]
        MSG["RemoteMemoryMsg (AvatarMessage)"]
    end

    MQ_A -- "Raw Bytes" --> RMP
    RMP -- "Deserializes to" --> REQ
    REQ -- "Converted to" --> MSG
    MSG -- "Put into" --> AvatarQueue["Avatar Message Queue"]
```

**Sources:** [[tests/test_remote_memoryprotocol.py:25-54]](), [[avatar2/protocols/remote_memory.py:1-50]]() (implied by usage in test).

---

# Page: Smoke Tests & PyPeripheral Tests

# Smoke Tests & PyPeripheral Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/archs/architecture.py](avatar2/archs/architecture.py)
- [avatar2/targets/gdb_target.py](avatar2/targets/gdb_target.py)
- [tests/hello_world.py](tests/hello_world.py)
- [tests/pyperipheral/firmware.bin](tests/pyperipheral/firmware.bin)
- [tests/pyperipheral/rcc_dump.bin](tests/pyperipheral/rcc_dump.bin)
- [tests/pyperipheral/sram_dump.bin](tests/pyperipheral/sram_dump.bin)
- [tests/pyperipheral/test_pyperipheral.py](tests/pyperipheral/test_pyperipheral.py)
- [tests/smoke/54_sync_hooks.py](tests/smoke/54_sync_hooks.py)
- [tests/smoke/panda_thumb.py](tests/smoke/panda_thumb.py)
- [tests/smoke/target_wait.py](tests/smoke/target_wait.py)

</details>



This page covers the validation suite for the avatar² framework, focusing on smoke tests for core functionality and integration tests for the `avatar-pyperipheral` system. These tests ensure that the orchestrator, target backends, and peripheral emulation layers interact correctly across different architectures and protocols.

## Smoke Tests

Smoke tests are minimal scripts designed to verify specific features or identify regressions in complex interaction patterns like race conditions and architecture-specific quirks.

### Hello World (x86_64)
The `hello_world.py` script serves as the basic functional test for the `GDBTarget` and `X86_64` architecture.
*   **Implementation**: It creates a minimal ELF file and spawns a `gdbserver` instance [tests/hello_world.py:28-37]().
*   **Data Flow**: It attaches an `avatar2` target via `GDBTarget`, writes x86 shellcode directly into memory at the current PC, and resumes execution [tests/hello_world.py:40-53]().
*   **Purpose**: Validates basic memory writing, register reading, and execution control via the GDB protocol.

### Target Wait & Race Conditions
The `target_wait.py` test addresses internal synchronization issues within the `wait()` and `cont()` methods.
*   **Race Condition Handling**: It uses a `Watchman` on the `TargetWait` event with a `before` callback that introduces a 1-second sleep [tests/smoke/target_wait.py:15-25]().
*   **Stress Testing**: It performs 1000 consecutive `step()` operations to ensure the state machine transitions correctly between `RUNNING` and `STOPPED` without hanging [tests/smoke/target_wait.py:32-37]().

### Synchronous Hooks & Breakpoints
The `54_sync_hooks.py` test validates the `Watchmen` system's ability to handle synchronous callbacks during execution.
*   **Setup**: It uses a `TargetLauncher` to manage a QEMU process independently of the Avatar object [tests/smoke/54_sync_hooks.py:14-29]().
*   **Mechanism**: A synchronous watchman is added to the `BreakpointHit` event. When the breakpoint is hit, the callback must be able to read registers from the target immediately [tests/smoke/54_sync_hooks.py:37-40, 61]().

### PANDA Thumb Mode Validation
The `panda_thumb.py` test specifically targets a known divergence in how `PandaTarget` and `QemuTarget` handle the Thumb bit in the `xPSR` register for Cortex-M CPUs.
*   **Implementation**: It sets up an `ARM_CORTEX_M3` environment with a specific entry point (0x08005105) where the LSB indicates Thumb mode [tests/smoke/panda_thumb.py:32-45]().
*   **Verification**: It ensures that `PandaTarget` correctly transitions to `STOPPED` upon hitting a breakpoint, validating the Thumb-bit logic implemented in the `avatar2/archs/arm.py` watchmen [tests/smoke/panda_thumb.py:52-56]().

---

## PyPeripheral Integration Tests

The `test_pyperipheral.py` suite validates the integration between QEMU and Python-based peripheral models via the `avatar-pyperipheral` bridge.

### Test Environment Setup
The test uses a real-world firmware scenario for an STM32 (Cortex-M3) target.
*   **Memory Mapping**: It maps three binary blobs: `firmware.bin` (Flash), `sram_dump.bin` (SRAM), and `rcc_dump.bin` (Reset and Clock Control) [tests/pyperipheral/test_pyperipheral.py:25-45]().
*   **Emulated Peripheral**: A `NucleoUSART` peripheral is attached at `0x40004400` using the `emulate` keyword [tests/pyperipheral/test_pyperipheral.py:42-44]().

### Communication Pipeline
The diagram below illustrates the data flow between the QEMU target and the Python peripheral model.

**PyPeripheral Data Flow**
```mermaid
graph TD
    subgraph "QEMU Process"
        A["Guest Code (firmware.bin)"] -- "Memory Access (0x40004400)" --> B["avatar-pyperipheral (C)"]
    end

    subgraph "Avatar2 Process"
        B -- "POSIX Message Queue / IPC" --> C["RemoteMemoryProtocol"]
        C -- "Dispatch" --> D["NucleoUSART (Python Class)"]
        D -- "Socket I/O" --> E["External TCP Client (Test)"]
    end

    E -- "Verification" --> F["Nose/Pytest Assertions"]
```
*Sources: [tests/pyperipheral/test_pyperipheral.py:42-44](), [avatar2/targets/gdb_target.py:42-49]()*

### Key Test Cases
1.  **test_nucleo_usart_read**: Validates that when the guest writes to the USART data register, the Python model correctly forwards the data to a network socket [tests/pyperipheral/test_pyperipheral.py:60-70]().
2.  **test_nucleo_usart_debug_read**: Uses `qemu.rm()` (Remote Memory Read) to verify that the Avatar orchestrator can read from the Python peripheral registers while the target is running [tests/pyperipheral/test_pyperipheral.py:76-87]().
3.  **test_nucleo_usart_debug_write**: Uses `qemu.wm()` (Remote Memory Write) to inject data into the peripheral, which is then verified by reading from the connected socket [tests/pyperipheral/test_pyperipheral.py:102-111]().

---

## GDB Memory Map Loader Test

This test verifies the `gdb_memory_map_loader` plugin, which automates the configuration of an Avatar instance by parsing GDB's internal process mappings.

### Implementation Logic
The plugin interacts with the `GDBProtocol` to execute `info proc mappings` or `maintenance info sections`.

**Memory Map Extraction Flow**
```mermaid
sequenceDiagram
    participant A as Avatar
    participant P as GDBMemoryMapLoader
    participant T as GDBTarget
    participant G as GDB Executable

    A->>P: load_plugin('gdb_memory_map_loader')
    P->>T: get_mappings()
    T->>G: "-stack-list-variables" / "info proc mappings"
    G-->>T: Raw Mapping String
    T->>P: Parse Table
    P->>A: add_memory_range(address, size, name, ...)
```
*Sources: [avatar2/targets/gdb_target.py:42-49](), [avatar2/archs/architecture.py:9-30]()*

### Executable Resolution
The tests also verify that `Architecture._resolve_executable` correctly identifies the required GDB and QEMU binaries using the `AvatarConfig` or environment variables like `AVATAR2_GDB_EXECUTABLE` [avatar2/archs/architecture.py:9-30]().

---

## Summary of Test Components

| Test File | Target Architecture | Primary Target Class | Key Feature Tested |
| :--- | :--- | :--- | :--- |
| `hello_world.py` | `X86_64` | `GDBTarget` | Basic memory/register I/O [tests/hello_world.py:34-40]() |
| `target_wait.py` | `X86_64` | `GDBTarget` | State machine synchronization [tests/smoke/target_wait.py:22-30]() |
| `54_sync_hooks.py` | `ARM` | `GDBTarget` | Synchronous Watchmen callbacks [tests/smoke/54_sync_hooks.py:44-61]() |
| `panda_thumb.py` | `ARM_CORTEX_M3` | `PandaTarget` | Thumb-mode execution logic [tests/smoke/panda_thumb.py:32-34]() |
| `test_pyperipheral.py`| `ARM_CORTEX_M3` | `QemuTarget` | Python-based peripheral I/O [tests/pyperipheral/test_pyperipheral.py:31-45]() |

**Sources:**
* `tests/hello_world.py`
* `tests/smoke/target_wait.py`
* `tests/smoke/54_sync_hooks.py`
* `tests/smoke/panda_thumb.py`
* `tests/pyperipheral/test_pyperipheral.py`
* `avatar2/targets/gdb_target.py`
* `avatar2/archs/architecture.py`

---

# Page: Glossary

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