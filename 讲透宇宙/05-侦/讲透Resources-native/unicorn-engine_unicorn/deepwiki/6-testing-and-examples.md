<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 6 Testing and Examples · fetched 2026-11-16 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/Testing.md](docs/Testing.md)
- [samples/Makefile](samples/Makefile)
- [tests/README.md](tests/README.md)
- [tests/regress/Makefile](tests/regress/Makefile)
- [tests/regress/map_crash.c](tests/regress/map_crash.c)
- [tests/regress/map_write.c](tests/regress/map_write.c)
- [tests/regress/rw_hookstack.c](tests/regress/rw_hookstack.c)
- [tests/regress/sigill.c](tests/regress/sigill.c)
- [tests/regress/sigill2.c](tests/regress/sigill2.c)
- [tests/regress/sysenter_hook_x86.c](tests/regress/sysenter_hook_x86.c)
- [tests/regress/x86_vex](tests/regress/x86_vex)

</details>



This page documents the testing infrastructure and example code available in the Unicorn Engine project. It covers the organization of unit tests, sample code examples, and how these components can be used to understand Unicorn's capabilities and verify its functionality.

For information about the API itself, see [Core API](#2), and for development guidelines and contribution processes, see [Development and Contributing](#8).

## Testing Architecture

The Unicorn Engine employs a multi-layered testing strategy to ensure stability across supported architectures. The testing infrastructure consists of C-based unit tests, regression tests in multiple languages, and fuzzing drivers.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests (tests/unit/)"]
        RegressTests["Regression Tests (tests/regress/)"]
        Fuzzing["Fuzzing (tests/fuzz/)"]
        Samples["Sample Code (samples/)"]
    end
    
    subgraph "Test Execution"
        C_Runner["C/C++ Runner"]
        Py_Runner["Python Runner"]
        OSS_Fuzz["OSS-Fuzz Infrastructure"]
    end
    
    UnitTests --> C_Runner
    RegressTests --> C_Runner
    RegressTests --> Py_Runner
    Fuzzing --> OSS_Fuzz
    Samples --> C_Runner
```

Sources: [docs/Testing.md:1-9](), [tests/regress/Makefile:1-24](), [samples/Makefile:1-100]()

## Unit Tests
*For details, see [Unit Tests](#6.1)*

Unicorn 2 introduced a formal C unit testing framework located in `tests/unit/`. These tests focus on verifying the core engine and specific architecture behaviors using a lightweight framework defined in `unicorn_test.h`.

### Unit Test Structure
Each architecture has its own test suite (e.g., `test_arm.c`, `test_x86.c`). A typical test initializes the engine, maps memory, writes instructions, and validates register states using macros like `TEST_CHECK()` and `OK()`.

Sources: [docs/Testing.md:5-5](), [tests/unit/test_arm.c:15-34](), [tests/unit/test_arm64.c:20-57]()

## Sample Code
*For details, see [Sample Code](#6.2)*

The `samples/` directory contains practical demonstrations of Unicorn's features. These serve as a primary reference for developers learning how to integrate the engine into their own projects.

### Sample Organization
Samples are categorized by architecture and specific feature sets:
- **Architecture Samples**: `sample_x86.c`, `sample_arm.c`, `sample_mips.c`, etc., showing basic setup for each CPU.
- **Feature Demos**: `mem_apis.c` for memory management and `shellcode.c` for practical execution of arbitrary payloads.

```mermaid
flowchart LR
    subgraph "samples/ Directory"
        direction TB
        X86["sample_x86.c"]
        ARM["sample_arm.c"]
        MMU["sample_mmu.c"]
        MEM["mem_apis.c"]
        BATCH["sample_batch_reg.c"]
    end

    subgraph "Code Entities"
        uc_open["uc_open()"]
        uc_mem_map["uc_mem_map()"]
        uc_reg_write["uc_reg_write()"]
        uc_emu_start["uc_emu_start()"]
    end

    X86 -.-> uc_open
    MEM -.-> uc_mem_map
    BATCH -.-> uc_reg_write
    ARM -.-> uc_emu_start
```

Sources: [samples/Makefile:64-96](), [samples/sample_x86.c:1-650](), [samples/mem_apis.c:1-270]()

## Regression Tests and Fuzzing
*For details, see [Regression Tests and Fuzzing](#6.3)*

### Regression Tests
The `tests/regress/` directory contains tests designed to prevent the reintroduction of previously fixed bugs. These tests often target specific edge cases found in real-world usage, such as `map_crash.c` or `rw_hookstack.c`.

| Test File | Purpose |
|-----------|---------|
| `map_crash.c` | Verifies memory mapping stability [tests/regress/map_crash.c:1-32]() |
| `rw_hookstack.c` | Tests memory read/write hooks on stack memory [tests/regress/rw_hookstack.c:12-33]() |
| `sigill.c` | Verifies handling of illegal instructions [tests/regress/sigill.c:9-17]() |
| `sysenter_hook_x86.c` | Specifically tests x86 `SYSENTER` instruction hooking [tests/regress/sysenter_hook_x86.c:11-14]() |

### Fuzzing
Unicorn integrates with **OSS-Fuzz** to perform continuous automated testing. The drivers in `tests/fuzz/` provide multi-architecture fuzzing targets that feed random data into the emulator to identify crashes or hangs.

```mermaid
flowchart TD
    subgraph "Fuzzing Loop"
        Fuzzer["Fuzzer (LibFuzzer/AFL)"]
        Driver["Fuzz Driver (tests/fuzz/)"]
        Target["uc_emu_start()"]
    end
    
    Fuzzer -- "Mutated Input" --> Driver
    Driver -- "uc_mem_write" --> Target
    Target -- "Crash/Timeout" --> Fuzzer
```

Sources: [docs/Testing.md:8-8](), [tests/regress/rw_hookstack.c:78-78](), [tests/regress/sysenter_hook_x86.c:39-42]()

---

