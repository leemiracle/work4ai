<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [pyplugins/apis/events.py](pyplugins/apis/events.py)
- [pyplugins/apis/execs.py](pyplugins/apis/execs.py)
- [pyplugins/apis/fs.py](pyplugins/apis/fs.py)
- [pyplugins/apis/kffi.py](pyplugins/apis/kffi.py)
- [pyplugins/apis/mem.py](pyplugins/apis/mem.py)
- [pyplugins/apis/osi.py](pyplugins/apis/osi.py)
- [pyplugins/apis/send_hypercall.py](pyplugins/apis/send_hypercall.py)
- [pyplugins/apis/signals.py](pyplugins/apis/signals.py)
- [pyplugins/apis/syscalls.py](pyplugins/apis/syscalls.py)
- [pyplugins/apis/uprobes.py](pyplugins/apis/uprobes.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/arch.py](src/penguin/arch.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/config_patchers.py](src/penguin/config_patchers.py)
- [src/penguin/defaults.py](src/penguin/defaults.py)
- [src/penguin/gen_config.py](src/penguin/gen_config.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_prep.py](src/penguin/penguin_prep.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)
- [src/penguin/static_analyses.py](src/penguin/static_analyses.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the Penguin codebase.

## Core Concepts

### Igloo
The internal name for the guest-side environment and the associated kernel module. It refers to the isolated "cold" environment where the firmware is rehosted.
*   **igloo.ko**: The guest kernel module providing hypercall wrappers and memory-mapped communication support. [src/penguin/gen_image.py:114-116]()
*   **igloo_init**: The entry point binary or script for the guest system (e.g., `/sbin/init` or a custom setup script). [src/penguin/penguin_run.py:123-125]()
*   **/igloo**: The directory on the guest filesystem containing Penguin-specific utilities and configuration. [src/penguin/gen_image.py:71-78]()

### Portal
The primary communication bridge between the Python host (running PANDA) and the guest system. It uses memory-mapped I/O (MMIO) regions and hypercalls to pass commands and data.
*   **Portal Plugin**: Manages interrupt handling and memory region state. [pyplugins/hyper/portal.py:129-143]()
*   **PortalCmd**: A structured object encapsulating an operation (OP), address, size, and PID for guest-host requests. [pyplugins/hyper/portal.py:55-70]()

### ISF (Intermediate Symbol Format)
A JSON-based format (often compressed as `.json.xz`) containing type definitions, struct layouts, and function signatures extracted from DWARF debugging information.
*   **Implementation**: Used by **KFFI** to provide type-safe access to kernel memory and functions. [pyplugins/apis/kffi.py:80-88]()

---

## Technical Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Cosi** | Context-sensitive ISF. A version of ISF mapping specifically to a kernel build. | [pyplugins/apis/kffi.py:80]() |
| **Hypercall** | A software instruction used by the guest to request services from the hypervisor (PANDA). | [pyplugins/hyper/portal.py:181-187]() |
| **KFFI** | Kernel Foreign Function Interface. Allows Python plugins to call guest kernel functions. | [pyplugins/apis/kffi.py:58-69]() |
| **Patch** | A YAML file containing modifications to the base configuration (e.g., adding a pseudofile). | [src/penguin/gen_config.py:145-154]() |
| **Pseudofile** | An emulated file in the guest `/dev` or `/proc` that intercepts I/O to provide mock data. | [src/penguin/config_patchers.py:31]() |
| **Uprobe** | User-space probe. A mechanism to hook functions inside guest user-space binaries. | [pyplugins/apis/uprobes.py:22-28]() |

---

## Architecture Diagrams

### From Natural Language to Code: System Initialization
This diagram maps the high-level concept of "Starting an Analysis" to the specific classes and files responsible for the lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run the firmware'"]
        B["'Generate Disk Image'"]
        C["'Start PANDA'"]
    end

    subgraph "Code Entity Space"
        D["penguin_run.py:run_config()"]
        E["gen_image.py:make_image()"]
        F["PandaRunner:run()"]
        G["Panda(arch=...)"]
    end

    A --> D
    D --> E
    D --> F
    F --> G
    
    style D ffill:#fff,stroke-dasharray: 5 5
    style E ffill:#fff,stroke-dasharray: 5 5
    style F ffill:#fff,stroke-dasharray: 5 5
```
**Sources**: [src/penguin/penguin_run.py:68-115](), [src/penguin/gen_image.py:119-131](), [src/penguin/manager.py:156-168]()

### From Natural Language to Code: Guest-Host Communication
This diagram maps "Requesting Data from Guest" to the underlying Portal implementation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        H["'Call Kernel Function'"]
        I["'Handle Interrupt'"]
    end

    subgraph "Code Entity Space"
        J["KFFI:call_function()"]
        K["Portal:queue_interrupt()"]
        L["PortalCmd(op, addr, ...)"]
        M["IGLOO_HYPER_PORTAL_INTERRUPT"]
    end

    H --> J
    J --> L
    L --> K
    I --> M
    M --> K
```
**Sources**: [pyplugins/apis/kffi.py:68](), [pyplugins/hyper/portal.py:55-68](), [pyplugins/hyper/portal.py:186-187]()

---

## Domain Concepts

### Scoring Categories
Penguin uses a multi-dimensional scoring system to evaluate the "health" of a rehosted firmware instance.
*   **execs**: Number of successful `execve` calls.
*   **bound_sockets**: Number of network sockets bound to ports.
*   **nopanic**: Boolean (1 or 0) indicating if the kernel crashed.
*   **blocks_covered**: Unique basic blocks executed in the guest.
*   **Implementation**: Calculated in `manager.py`. [src/penguin/manager.py:28-38]()

### Search Strategies
Algorithms used to explore the configuration space to find a working emulation.
*   **Graph Search**: Explores a dependency graph of mitigations. [src/penguin/__main__.py:125-129]()
*   **Genetic Algorithm (GA)**: Evolves configurations using mutation and crossover. [src/penguin/__main__.py:131-135]()
*   **Patch Minimizer**: Reduces a working configuration to the smallest set of necessary patches. [src/penguin/__main__.py:143-147]()

### Static Analysis Modules
Modules that run before emulation to gather facts about the firmware filesystem.
*   **ArchId**: Identifies CPU architecture and endianness. [src/penguin/gen_config.py:114]()
*   **InitFinder**: Locates potential init binaries. [src/penguin/gen_config.py:115]()
*   **LibrarySymbols**: Extracts exported symbols from shared objects. [src/penguin/gen_config.py:120]()

---

## Abbreviations

*   **ABI**: Application Binary Interface (e.g., `mips-o32`, `arm-hf`). [pyplugins/apis/kffi.py:120-123]()
*   **MMIO**: Memory Mapped Input/Output. [pyplugins/hyper/portal.py:5]()
*   **NVRAM**: Non-Volatile RAM. Emulated via `libnvram` and pseudofiles. [Dockerfile:8]()
*   **QCOW2**: QEMU Copy-On-Write version 2. The disk image format used for guests. [src/penguin/penguin_run.py:165]()
*   **SMP**: Symmetric Multi-Processing (Number of CPUs). [pyplugins/hyper/portal.py:161-162]()

**Sources**:
*   [src/penguin/penguin_run.py]()
*   [src/penguin/manager.py]()
*   [pyplugins/hyper/portal.py]()
*   [pyplugins/apis/kffi.py]()
*   [src/penguin/gen_config.py]()
*   [src/penguin/gen_image.py]()
*   [src/penguin/__main__.py]()