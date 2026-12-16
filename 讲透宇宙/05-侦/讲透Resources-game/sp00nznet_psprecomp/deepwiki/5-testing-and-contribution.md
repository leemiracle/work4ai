<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · page 5 Testing and Contribution · fetched 2026-11-16 -->

# Testing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/README.md](tests/README.md)
- [tests/test_crypto.c](tests/test_crypto.c)
- [tests/test_kirk.c](tests/test_kirk.c)
- [tools/allegrexrecomp/crypto/aes.c](tools/allegrexrecomp/crypto/aes.c)
- [tools/allegrexrecomp/crypto/aes.h](tools/allegrexrecomp/crypto/aes.h)

</details>



The testing and contribution framework of `psprecomp` ensures that components of the static recompiler, runtime, and HLE firmware layer are rigorously verified without relying on proprietary game data, ROMs, or confidential key material. All test suites operate entirely on hand-written instruction encodings, synthetic buffers, or published standard vectors [tests/README.md:1-6] [tests/test_crypto.c:1-10]. 

This is a parent page. For deep technical details, see the child pages:
- [Test Suite Structure](#5.1)
- [Contributing and Roadmap](#5.2)

---

## 5.1 Test Suite Structure

The test suite is defined in `tests/CMakeLists.txt` [tests/CMakeLists.txt:1-62] and comprises self-contained executables targeting individual subsystems such as instruction decoding, execution runtime, container parsing, cryptography, scheduling, and graphics rasterization. Each test binary is integrated into CTest for automated validation [tests/CMakeLists.txt:5-62].

To execute the test suite locally using CMake and CTest, run:

```powershell
ctest --test-dir build -C Release --output-on-failure
``` [tests/README.md:8-10]

The test binaries protect specific failure domains across the toolchain, ensuring semantic correctness before components interact with real binaries [tests/README.md:27-79].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Decoder Verification"]
        B["Runtime Semantics"]
        C["Container Parsing"]
        D["Cryptography"]
    end

    subgraph "Code Entity Space"
        E["test_decode" --> tests/CMakeLists.txt:5]
        F["test_runtime" --> tests/CMakeLists.txt:9]
        G["test_container" --> tests/CMakeLists.txt:13]
        H["test_crypto" --> tests/CMakeLists.txt:19]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Diagram 1: Mapping test concepts to test executables defined in the build system.*

Sources: `tests/CMakeLists.txt`, `tests/README.md`

For detailed coverage of registration targets, timeout properties, and per-area test suites (`emit`, `runtime`, `decode`, `hle`, `raster`, `vfpu`, `scheduler`, `crypto`, `container`), see [Test Suite Structure](#5.1).

---

## 5.2 Contributing and Roadmap

Contributing to `psprecomp` requires adherence to strict architectural boundaries, maintaining zero external dependencies in core translation tools, and ensuring all new code paths are accompanied by self-contained unit tests. Because the project focuses on static recompilation of Allegrex binaries into C [1.1] and native runtime execution [3.], contributions that touch decoding [2.2], lowering [2.4], or HLE subsystems [4.] must preserve cross-platform portability.

```mermaid
graph TD
    subgraph "Process Workflow"
        I["Local Build"] --> J["CTest Execution"]
        J --> K["Pull Request Review"]
    end

    subgraph "Code Components"
        L["allegrex_core" --> tools/allegrexrecomp]
        M["psprecomp Runtime" --> src/]
    end

    K --> L
    K --> M
```
*Diagram 2: Contribution validation pipeline linking verification stages to core project entities.*

Sources: `tests/CMakeLists.txt`, `tests/README.md`

For contribution workflows, coding standards, release roadmap milestones, and changelog conventions, see [Contributing and Roadmap](#5.2).

---

