<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 9 Native Extensions and Build Infrastructure · fetched 2026-11-16 -->

# Native Extensions and Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [angr/analyses/fcp/fcp.py](angr/analyses/fcp/fcp.py)
- [angr/rustylib/__init__.pyi](angr/rustylib/__init__.pyi)
- [angr/rustylib/fuzzer.pyi](angr/rustylib/fuzzer.pyi)
- [native/angr/Cargo.toml](native/angr/Cargo.toml)
- [native/angr/src/fuzzer.rs](native/angr/src/fuzzer.rs)
- [native/angr/src/fuzzer/corpus.rs](native/angr/src/fuzzer/corpus.rs)
- [native/angr/src/fuzzer/executor.rs](native/angr/src/fuzzer/executor.rs)
- [native/angr/src/fuzzer/monitor.rs](native/angr/src/fuzzer/monitor.rs)
- [native/angr/src/lib.rs](native/angr/src/lib.rs)
- [native/angr/src/segmentlist.rs](native/angr/src/segmentlist.rs)
- [native/unicornlib/log.c](native/unicornlib/log.c)
- [native/unicornlib/log.h](native/unicornlib/log.h)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/test_fuzzer.py](tests/test_fuzzer.py)

</details>



Oxidizer extends the core angr framework with high-performance native components written in Rust and C. These extensions provide critical functionality for Rust binary analysis, such as fast segment management for CFG recovery, concrete emulation backends, and feedback-driven fuzzing. The project also employs a robust CI/CD infrastructure to ensure cross-platform compatibility and maintain high code quality across its hybrid codebase.

## Native Extensions Overview

The native components are integrated into the Python environment via two primary libraries: `rustylib` and `unicornlib`. These libraries allow angr to offload computationally expensive tasks to compiled code while maintaining the flexibility of a Python-driven analysis pipeline.

### rustylib: Rust Native Extension
`rustylib` is a PyO3-based extension that bridges the Rust ecosystem with angr. It provides high-performance data structures and integrates advanced binary analysis tools like the Icicle emulator and LibAFL.

*   **SegmentList**: Optimized management of memory segments used during `CFGFast` analysis [native/angr/src/segmentlist.rs:1-10]().
*   **Icicle Integration**: Provides a concrete emulation backend through the `UberIcicleEngine` [native/angr/src/fuzzer/executor.rs:67-70]().
*   **LibAFL Fuzzer**: Implements a feedback-driven fuzzer used for analysis tasks like Function Call Path (FCP) discovery [native/angr/src/fuzzer.rs:50-56]().

For details, see [rustylib: Rust Native Extension](#9.1).

### unicornlib: Unicorn Engine Integration
`unicornlib` provides the bridge to the Unicorn Engine for concrete acceleration of symbolic states. It includes a native C library (`libsimunicorn`) that handles memory mapping, taint tracking, and execution hooks.

*   **SimEngineUnicorn**: The Python-side engine that manages state transitions in Unicorn [native/unicornlib/log.h:1-5]().
*   **Memory Hooks**: Native hooks for tracking memory access and implementing the "cooldown" system for symbolic variables.

For details, see [unicornlib: Unicorn Engine Integration](#9.2).

## Build and CI/CD Infrastructure

Oxidizer uses a modern build stack centered around `uv` for Python dependency management and `cargo` for Rust components. The CI/CD pipeline ensures that both the Python and native codebases are tested across Linux, macOS, and Windows.

### System Architecture Bridge

The following diagram illustrates how the build infrastructure and native extensions interact with the core Python framework.

**Native and Build Integration Map**
```mermaid
graph TD
    subgraph "Python Space (angr)"
        A["angr.Project"] --> B["angr.engines.icicle.UberIcicleEngine"]
        A --> C["angr.engines.unicorn.SimEngineUnicorn"]
        D["angr.analyses.fcp.FCPAnalysis"] --> E["angr.rustylib.fuzzer.Fuzzer"]
    end

    subgraph "Native Extension Space (rustylib)"
        E -- "PyO3" --> F["native/angr/src/fuzzer.rs: Fuzzer"]
        F --> G["libafl::StdFuzzer"]
        F --> H["native/angr/src/fuzzer/executor.rs: PyExecutorInner"]
        H -- "Concrete Exec" --> I["icicle_vm::Vm"]
    end

    subgraph "Build & CI Space"
        J[".github/workflows/ci.yml"] --> K["uv sync"]
        J --> L["cargo test"]
        M[".github/workflows/coverage.yml"] --> N["llvm-cov"]
    end

    B -- "Wraps" --> I
    K -- "Builds" --> F
```
Sources: [.github/workflows/ci.yml:31-32](), [native/angr/src/fuzzer.rs:50-56](), [native/angr/src/fuzzer/executor.rs:67-74](), [native/angr/Cargo.toml:6-18]()

### Build Toolchain
The project enforces specific toolchain versions to ensure reproducibility:
*   **Rust**: Pinned via `rust-toolchain.toml` to version 1.88 [rust-toolchain.toml:1-3]().
*   **Python**: Managed by `uv`, typically targeting Python 3.10 in CI environments [.github/workflows/ci.yml:55-57]().
*   **Dependencies**: Cargo handles Rust crates (including `libafl` and `pyo3`) [native/angr/Cargo.toml:10-22](), while `uv` manages Python requirements and development groups [.github/workflows/coverage.yml:37-38]().

### CI/CD Workflows
The GitHub Actions suite covers several critical areas:
1.  **Standard CI**: Runs installation smoke tests on Windows and macOS, and full Rust lints (`clippy`, `fmt`) and tests on Linux [.github/workflows/ci.yml:19-58]().
2.  **Coverage**: Generates combined coverage reports for both Python (via `pytest-cov`) and Rust (via `llvm-cov`) [.github/workflows/coverage.yml:151-156]().
3.  **Nightly CI**: Performs extended test runs across multiple runners to catch regressions in long-running analyses [.github/workflows/nightly-ci.yml:17-30]().

**CI Execution Flow**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant UV as uv (Python)
    participant CG as Cargo (Rust)
    participant PT as Pytest

    GH->>UV: uv sync --all-groups
    UV->>CG: Build rustylib (native/angr)
    CG-->>UV: rustylib.so / .pyd
    GH->>PT: Run tests/test_fuzzer.py
    PT->>UV: import angr.rustylib.fuzzer
    UV->>PT: Fuzzer Class
    PT->>GH: JUnit & Coverage Results
```
Sources: [.github/workflows/coverage.yml:73-81](), [tests/test_fuzzer.py:6-34](), [native/angr/src/fuzzer.rs:185-192]()

For details, see [CI/CD, Testing, and Corpus Tests](#9.3).

## Native and Python Interaction Summary

| Component | Language | Implementation File | Python Exposure |
| :--- | :--- | :--- | :--- |
| **Fuzzer** | Rust | [native/angr/src/fuzzer.rs:51]() | `angr.rustylib.fuzzer.Fuzzer` |
| **SegmentList** | Rust | [native/angr/src/segmentlist.rs:1]() | `angr.rustylib.SegmentList` |
| **Corpus** | Rust | [native/angr/src/fuzzer/corpus.rs:51]() | `angr.rustylib.fuzzer.InMemoryCorpus` |
| **Logging** | C | [native/unicornlib/log.c:1]() | Internal to `unicornlib` |

Sources: [native/angr/src/fuzzer.rs:185-192](), [native/angr/src/fuzzer/corpus.rs:49-53](), [native/angr/src/lib.rs:1-10]()

---

