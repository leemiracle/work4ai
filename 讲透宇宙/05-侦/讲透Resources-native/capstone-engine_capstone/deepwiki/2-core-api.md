<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 2 Core API · fetched 2026-11-16 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Mapping.c](Mapping.c)
- [Mapping.h](Mapping.h)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cs_simple_types.h](cs_simple_types.h)
- [cstool/cstool.c](cstool/cstool.c)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



The Core API of Capstone provides the fundamental interface for initializing the disassembly engine, configuring options, disassembling machine code, and accessing the results. This page covers the essential functions and data structures that form the foundation of Capstone's functionality, regardless of the target architecture.

For information about architecture-specific features and options, see [Architecture-Specific Modules](#3).

## Overview of the Core API

Capstone's Core API is designed to provide a consistent and straightforward interface for disassembling machine code across multiple architectures. The API follows a simple pattern of initialization, configuration, disassembly, and cleanup.

### Engine Workflow
```mermaid
flowchart TD
    A["Initialize Engine (cs_open)"] --> B["Configure Options (cs_option)"]
    B --> C["Disassemble Code (cs_disasm)"]
    C --> D["Process Results"]
    D --> E["Cleanup (cs_close)"]
```
Sources: [include/capstone/capstone.h:90-91](), [cs.c:804-886]()

### API Component Hierarchy
```mermaid
graph TD
    subgraph "Handle Space"
        H["csh (uintptr_t)"]
    end

    subgraph "Function Space"
        H -->|"Init"| F1["cs_open()"]
        H -->|"Config"| F2["cs_option()"]
        H -->|"Action"| F3["cs_disasm()"]
        H -->|"Action"| F4["cs_disasm_iter()"]
        H -->|"Cleanup"| F5["cs_close()"]
    end

    subgraph "Data Entity Space"
        F3 -->|"Allocates"| I["cs_insn"]
        I -->|"Optional"| D["cs_detail"]
        D -->|"Arch Union"| U["cs_x86 / cs_arm / etc"]
    end
```
Sources: [include/capstone/capstone.h:90-127](), [cs_priv.h:85-124](), [cs.c:1208-1451]()

## API Initialization and Cleanup

### Creating a Capstone Handle

All operations in Capstone begin with creating a handle using the `cs_open()` function. This handle represents the internal state of the engine for a specific architecture and mode.

```c
cs_err cs_open(cs_arch arch, cs_mode mode, csh *handle);
```

Parameters:
- `arch`: The desired architecture (e.g., `CS_ARCH_X86`, `CS_ARCH_ARM`). [include/capstone/capstone.h:93-127]()
- `mode`: The mode of operation (e.g., `CS_MODE_32`, `CS_MODE_64`, `CS_MODE_THUMB`). [include/capstone/capstone.h:144-201]()
- `handle`: Pointer to a `csh` variable to receive the handle.

Return value:
- `CS_ERR_OK` on success, or an error code otherwise. [include/capstone/capstone.h:242-257]()

Sources: [cs.c:804-851](), [include/capstone/capstone.h:90-201]()

### Releasing Resources

When finished with disassembly operations, resources should be released using `cs_close()` to avoid memory leaks.

```c
cs_err cs_close(csh *handle);
```

Sources: [cs.c:853-886]()

## Disassembly Operations

### Disassembling Code

The primary function for disassembly is `cs_disasm()`. It allocates an array of `cs_insn` structures that must later be freed with `cs_free()`. For details on the streaming alternative, see [Basic Usage](#2.1).

```c
size_t cs_disasm(csh handle, const uint8_t *code, size_t code_size, 
                 uint64_t address, size_t count, cs_insn **insn);
```

Sources: [cs.c:1208-1451]()

### Instruction Pipeline
```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "cs_disasm"
    participant Arch as "Arch Module (e.g. X86Module)"
    participant Mapping as "Mapping.c"
    
    App->>API: code, address, count
    API->>Arch: Decode bytes
    Arch->>Mapping: map_cs_id()
    Mapping-->>Arch: Capstone Instruction ID
    Arch->>API: MCInst (Internal)
    API->>App: cs_insn array
```
Sources: [cs.c:912-964](), [Mapping.c:109-111](), [cs_priv.h:61-83]()

### Instruction Structure

The result of disassembly is an array of `cs_insn` structures, containing basic instruction data.

```c
typedef struct cs_insn {
    unsigned int id;          // Instruction ID (arch-specific)
    uint64_t address;         // Address of instruction
    uint16_t size;            // Size of instruction in bytes
    uint8_t bytes[24];        // Machine bytes
    char mnemonic[32];        // Instruction mnemonic
    char op_str[160];         // Operand string
    cs_detail *detail;        // Optional detailed information
} cs_insn;
```
Sources: [include/capstone/capstone.h:459-493]()

## Configuration Options

### Setting Options

Capstone is configured using `cs_option()`. Some options (like `CS_OPT_MEM`) can be set globally by passing a handle of `0`.

```c
cs_err cs_option(csh handle, cs_opt_type type, size_t value);
```
Sources: [cs.c:1046-1172]()

### Common Options

| Option Type | Description | Values |
|-------------|-------------|----------------|
| `CS_OPT_SYNTAX` | Assembly syntax | `CS_OPT_SYNTAX_INTEL`, `CS_OPT_SYNTAX_ATT`, etc. |
| `CS_OPT_DETAIL` | Enable detailed info | `CS_OPT_ON`, `CS_OPT_OFF` |
| `CS_OPT_MODE` | Change mode at runtime | `CS_MODE_THUMB`, etc. |
| `CS_OPT_SKIPDATA` | Skip unknown bytes | `CS_OPT_ON`, `CS_OPT_OFF` |

Sources: [include/capstone/capstone.h:219-241](), [cs.c:1046-1172]()

## Memory Management

### Custom Allocators

By default, Capstone uses system `malloc`/`free`. In constrained environments (like kernel mode), users can provide custom allocators via `CS_OPT_MEM`.

For details, see [Memory Management](#2.4).

Sources: [cs.c:479-515](), [include/capstone/capstone.h:236-238]()

## Error Handling

### Error Codes and Information

Capstone uses `cs_err` to signal issues. You can retrieve the last error for a handle or convert a code to a human-readable string.

- `cs_errno(handle)`: Returns the last error code. [cs.c:752-755]()
- `cs_strerror(code)`: Returns a string description. [cs.c:757-801]()

Sources: [include/capstone/capstone.h:242-257](), [cs.c:752-801]()

## Utility Functions

### Version and Support

- `cs_version(major, minor)`: Returns the library version. [cs.c:526-535]()
- `cs_support(query)`: Checks if an architecture or feature (like `CS_SUPPORT_DIET`) was compiled in. [cs.c:711-750]()

Sources: [cs.c:526-750]()

## Architecture Support

Capstone supports a wide range of architectures defined in the `cs_arch` enum.

| Architecture | Macro | Module Location |
|--------------|-------|-----------------|
| X86 | `CS_ARCH_X86` | `arch/X86/` |
| ARM | `CS_ARCH_ARM` | `arch/ARM/` |
| AArch64 | `CS_ARCH_AARCH64` | `arch/AArch64/` |
| RISC-V | `CS_ARCH_RISCV` | `arch/RISCV/` |
| PowerPC | `CS_ARCH_PPC` | `arch/PowerPC/` |

Sources: [include/capstone/capstone.h:93-127](), [cs.c:59-82](), [CMakeLists.txt:109-110]()

## Thread Safety

Capstone is designed to be thread-safe as long as:
1. Each thread uses its own `csh` handle. [cs.c]()
2. Global configuration (like `CS_OPT_MEM`) is performed before spawning threads. [cs.c:1054-1064]()

Sources: [cs.c]()

---

