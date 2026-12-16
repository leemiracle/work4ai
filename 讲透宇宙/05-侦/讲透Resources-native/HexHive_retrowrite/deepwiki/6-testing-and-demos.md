<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 6 Testing and Demos · fetched 2026-11-16 -->

# Testing and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/user_demo/README.md](demos/user_demo/README.md)
- [demos/user_demo/heap.c](demos/user_demo/heap.c)
- [demos/user_demo/stack.c](demos/user_demo/stack.c)
- [tests/integration/amd64_cpp/Makefile](tests/integration/amd64_cpp/Makefile)
- [tests/integration/amd64_cpp/shapes.cpp](tests/integration/amd64_cpp/shapes.cpp)

</details>



This section provides an overview of the testing infrastructure and demonstration programs used to validate RetroWrite's rewriting and instrumentation capabilities. The repository includes a variety of test suites ranging from simple C/C++ unit tests to complex kernel module fuzzing setups and full-scale integration benchmarks.

### Testing and Demo Overview

The testing ecosystem is designed to verify the correctness of the symbolization and rewriting pipeline across different languages (C, C++, Go) and environments (Userspace, Kernel).

```mermaid
graph TD
    subgraph "Test & Demo Infrastructure"
        A["retrowrite CLI"] --> B["Integration Tests"]
        A --> C["Userspace Demos"]
        A --> D["Kernel & Fuzzing Demos"]
    end

    subgraph "Code Entities"
        B --> B1["tests/integration/"]
        B --> B2["tests/coreutils_testsuite/"]
        C --> C1["demos/user_demo/"]
        C --> C2["demos/cpp_demo/"]
        D --> D1["demos/kernel_demo/"]
        D --> D2["demos/fuzzing/"]
    end

    B1 -.->|"validates"| L64["librw_x64"]
    B1 -.->|"validates"| L86["librw_arm64"]
    C1 -.->|"demonstrates"| ASAN["rwtools_x64/asan"]
```
Sources: [tests/integration/amd64_cpp/Makefile:29-34](), [demos/user_demo/README.md:1-18]()

---

## [Integration and Unit Tests](#6.1)

The `tests/` directory contains automated scripts and source files for validating core functionality. These tests ensure that rewritten binaries maintain functional parity with their original counterparts and that instrumentation (like ASan) correctly identifies bugs.

*   **C++ Integration**: Programs like `shapes.cpp` and `cppabi.cpp` test complex C++ features including inheritance, virtual tables, and exception handling [tests/integration/amd64_cpp/shapes.cpp:10-140]().
*   **Automated Suites**: Scripts such as `clone_and_test_coreutils.sh` and `clone_and_test_sqlite.sh` provide real-world validation by rewriting standard Linux utilities and libraries using the `retrowrite` CLI [tests/integration/amd64_cpp/Makefile:29-31]().
*   **Historical Evaluation**: The `old_evaluation` scripts provide analysis tools for benchmarking against datasets like Juliet or SPEC.

For details, see [Integration and Unit Tests](#6.1).

---

## [Demo Programs: Userspace](#6.2)

The `demos/` directory provides simple, human-readable examples of RetroWrite in action. These are categorized by the specific feature or language construct they demonstrate.

| Demo Category | Files | Purpose |
| :--- | :--- | :--- |
| **C Memory Safety** | `user_demo/heap.c`, `stack.c` | Demonstrates Heap/Stack Out-of-Bounds (OOB) and Use-After-Free (UAF) detection [demos/user_demo/heap.c:6-18](). |
| **C++ Vtables** | `cpp_demo/simple_inheritance.cpp` | Shows how virtual function calls are handled after rewriting. |
| **Exceptions** | `exception_demo/exception.cpp` | Validates LSDA and `.gcc_except_table` symbolization [tests/integration/amd64_cpp/shapes.cpp:261-280](). |
| **Full Output** | `throw_catch_demo/` | Provides a reference for the assembly generated when instrumenting C++ exceptions with ASan. |

For details, see [Demo Programs: Userspace](#6.2).

---

## [Demo Programs: Kernel Module and Fuzzing](#6.3)

RetroWrite supports kernel-level rewriting (KRetrowrite) and integration with fuzzing engines. These demos focus on the `instrument_module.sh` workflow and Syzkaller integration.

*   **Kernel Modules**: The `kernel_demo/` includes a `demo_module.c` that can be instrumented with KASan or KCov and loaded into a running kernel via `launch_vm.sh`.
*   **Fuzzing Integration**: The `fuzzing/` directory contains Docker-based setups for AFL and configuration files for fuzzing kernel filesystems (btrfs, ext4) using Syzkaller.

For details, see [Demo Programs: Kernel Module and Fuzzing](#6.3).

---

### System Component Mapping

The following diagram maps high-level demonstration goals to the specific code entities and scripts used to execute them.

```mermaid
graph LR
    subgraph "User Goals"
        G1["Test C++ Exceptions"]
        G2["Detect Heap Corruption"]
        G3["Fuzz Kernel Module"]
    end

    subgraph "Code Components"
        G1 --> C_SHAPES["tests/integration/amd64_cpp/shapes.cpp"]
        G2 --> C_HEAP["demos/user_demo/heap.c"]
        G3 --> S_KMOD["demos/kernel_demo/instrument_module.sh"]
    end

    C_SHAPES --> RW["retrowrite CLI"]
    C_HEAP --> RW
    S_KMOD --> KRW["krw.py / asantool.py"]
```
Sources: [tests/integration/amd64_cpp/shapes.cpp:220-256](), [demos/user_demo/heap.c:1-24](), [demos/user_demo/README.md:5-11]()

---

