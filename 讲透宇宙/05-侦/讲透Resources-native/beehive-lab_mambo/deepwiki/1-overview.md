<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dbm.c](dbm.c)
- [dbm.h](dbm.h)
- [makefile](makefile)

</details>



MAMBO is a low-overhead dynamic binary modification (DBM) and dynamic binary instrumentation (DBI) framework designed for ARM (A32, T32, A64) and RISC-V architectures [README.md:1-1](), [dbm.h:2-3](). It intercepts application execution at runtime, translates native basic blocks and traces into a dedicated code cache, applies optimizations or instrumentation plugins, and executes the modified code natively to achieve high performance while enabling powerful runtime analysis and profiling capabilities.

### MAMBO Thread State and Code Cache Architecture

```mermaid
graph TD
    subgraph "Thread Runtime Context"
        A["dbm_thread"] --> B["dbm_code_cache"]
        A --> C["entry_address"]
        A --> D["code_cache_meta"]
    end
    subgraph "Cache Layout"
        B --> E["blocks"]
        B --> F["traces"]
        D --> G["dbm_code_cache_meta"]
    end
```
Sources: [dbm.h:235-258]()

The repository is organized into core execution engines, architecture-specific backends, the Program Independent Encoding (PIE) instruction translation layer, and an extensible plugin interface [makefile:36-71]().

### Repository Source Layout and Build Components

```mermaid
graph TD
    subgraph "Build System"
        MK["makefile"] --> ARCH["ARCH Detection & OPTS"]
        MK --> PIE_TARGET["pie/ Submodule"]
    end
    subgraph "Source Modules"
        SRC["Core: dbm.c, common.c, dispatcher.c, traces.c"] --> OUT["dbm Executable"]
        ARCH_DIR["arch/: aarch32, aarch64, riscv"] --> OUT
        API_DIR["api/: plugin_support.c, helpers.c"] --> OUT
        PIE_DIR["pie/: Encoders & Decoders"] --> OUT
    end
```
Sources: [makefile:36-71]()

---

## 1.1. Getting Started and Build System

Building and running MAMBO requires a compatible target system (ARM or RISC-V 64-bit) along with standard build utilities such as `gcc`, `libelf-dev`, and `ruby` [README.md:53-53](). The build system automatically detects the host architecture using compiler target inspections, compiles the underlying instruction encoding/decoding `pie` submodule, and links core runtime components with user-selected plugins [makefile:40-91]().

For comprehensive details on makefile targets, compiler optimization flags (`OPTS`), plugin build variants (`cachesim`, `memcheck`, `datarace`), Docker images, and continuous integration workflows, see [Getting Started and Build System](#1.1).

Sources: [makefile:1-114](), [README.md:50-59]()

---

## 1.2. Tutorials and Learning Resources

MAMBO provides extensive documentation and training materials under the `docs/` directory, including getting-started guides, conference talks, and hands-on tutorial exercises with complete solutions developed for venues such as HiPEAC and FOSDEM [README.md:6-7](), [README.md:14](). 

For full guides, tutorial exercises, and presentation slide decks, see [Tutorials and Learning Resources](#1.2).

Sources: [README.md:6-18]()

---

