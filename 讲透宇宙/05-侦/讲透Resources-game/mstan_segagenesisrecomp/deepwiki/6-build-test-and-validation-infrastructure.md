<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · page 6 Build, Test and Validation Infrastructure · fetched 2026-11-16 -->

# Build, Test and Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/GenesisBuildInfo.cmake](cmake/GenesisBuildInfo.cmake)
- [cmake/GenesisRecompNetplay.cmake](cmake/GenesisRecompNetplay.cmake)
- [cmake/GenesisRecompRunner.cmake](cmake/GenesisRecompRunner.cmake)
- [docs/RECOMP_NET.md](docs/RECOMP_NET.md)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/tools/test_build_info.py](tests/tools/test_build_info.py)

</details>



The purpose of this page is to provide a high-level overview of the build configuration modules, automated test suites, performance benchmarking mechanisms, and differential correctness validation workflows used across `segagenesisrecomp`. 

As a parent page, this document summarizes the subsystem interactions and directs developers to specialized child pages for detailed technical instructions.

```mermaid
graph TD
    subgraph "Infrastructure Architecture"
        A["CMake Configuration" --> B["GenesisRecompRunner.cmake"]
        A --> C["GenesisBuildInfo.cmake"]
        A --> D["GenesisRecompNetplay.cmake"]
        B --> E["Test Suites (tests/CMakeLists.txt)"]
        E --> F["Co-Simulation & Validation"]
        E --> G["Performance Gates"]
    end
```
Sources: [cmake/GenesisRecompRunner.cmake:1-160](), [tests/CMakeLists.txt:1-131](), [cmake/GenesisBuildInfo.cmake:1-67]()

---

## 6.1. CMake Build System and Vendored Dependencies

The build infrastructure relies on modular CMake scripts to orchestrate the static recompiler, native runtime targets, and external submodules. Central management of runner translation units is handled via `cmake/GenesisRecompRunner.cmake`, which exposes functions like `genesisrecomp_runner_sources()` and `genesisrecomp_runner_target()` [cmake/GenesisRecompRunner.cmake:7-10](). 

Build provenance and version metadata are managed via `cmake/GenesisBuildInfo.cmake`, which generates human-readable build headers (`genesis_build_info.h`) capturing Git commit hashes and dirty working tree status [cmake/GenesisBuildInfo.cmake:1-67](). Optional extensions such as netplay capabilities are conditionally compiled using `cmake/GenesisRecompNetplay.cmake` and the `recomp-net` submodule [cmake/GenesisRecompNetplay.cmake:22-25]().

```mermaid
graph LR
    subgraph "Build System Entities"
        H["GenesisRecompRunner.cmake"] -->|defines| I["genesisrecomp_runner_sources"]
        H -->|defines| J["genesisrecomp_runner_target"]
        K["GenesisBuildInfo.cmake"] -->|writes| L["genesis_build_info.h"]
        M["GenesisRecompNetplay.cmake"] -->|integrates| N["recomp_net"]
    end
```
Sources: [cmake/GenesisRecompRunner.cmake:7-10](), [cmake/GenesisBuildInfo.cmake:1-67](), [cmake/GenesisRecompNetplay.cmake:22-25]()

For details, see [CMake Build System and Vendored Dependencies](#6.1).

---

## 6.2. Test Suites

The test infrastructure is rooted in `tests/CMakeLists.txt` and provides frameworks for verifying decoder correctness, audio subsystem behavior (including `psg_span` and `audio_event_order`), local state persistence, and build info integrity [tests/CMakeLists.txt:1-131](). 

Tests are integrated with CTest, allowing developers to execute unit harnesses using standard CMake test commands. Specialized test scripts, such as `tests/tools/test_build_info.py`, validate build identity preservation under clean, dirty, and detached Git states [tests/tools/test_build_info.py:1-57]().

```mermaid
graph TD
    subgraph "Test Harness Organization"
        O["tests/CMakeLists.txt"] --> P["psg_span_test"]
        O --> Q["audio_event_order_test"]
        O --> R["local_states_test"]
        O --> S["test_build_info.py"]
    end
```
Sources: [tests/CMakeLists.txt:34-127](), [tests/tools/test_build_info.py:1-57]()

For details, see [Test Suites](#6.2).

---

## 6.3. Performance Measurement and Optimization Burndown

Performance validation infrastructure ensures that static recompilation targets execute within strict timing budgets relative to hardware. This includes the `paired_benchmark_gate` test registered in `tests/CMakeLists.txt` [tests/CMakeLists.txt:116-117](), which measures execution contracts and detects regressions across engine revisions. Optimization backlogs and performance reports are maintained to track scalar vs. batched VDP rendering performance.

```mermaid
graph TD
    subgraph "Performance Verification"
        T["tests/CMakeLists.txt"] -->|registers| U["paired_benchmark_gate"]
        U -->|executes| V["test_paired_benchmark.py"]
    end
```
Sources: [tests/CMakeLists.txt:116-117]()

For details, see [Performance Measurement and Optimization Burndown](#6.3).

---

## 6.4. Co-simulation and Coverage Validation

To ensure clean-room correctness of recompiled M68K instructions and peripheral execution, the engine incorporates differential co-simulation harnesses (`GENESIS_BUILD_COSIM`) and boot smoke test gates. These frameworks compare recompiled execution states against reference interpreters to isolate divergence bugs and track instruction coverage.

```mermaid
graph TD
    subgraph "Validation Pipeline"
        W["Recompiled Code"] --> X["GENESIS_BUILD_COSIM"]
        Y["Reference Interpreter"] --> X
        X --> Z["Divergence Reports"]
    end
```
Sources: [tests/CMakeLists.txt:8-10]()

For details, see [Co-simulation and Coverage Validation](#6.4).

---

## 6.5. Release Packaging

Release pipelines automate the packaging of standalone ports and bundles. Using release scripts (such as `package_release.py`), the infrastructure verifies allowlists, manages RELEASING documentation flows, handles asset staging, and packages build artifacts for distribution.

```mermaid
graph TD
    subgraph "Release Workflow"
        AA["RELEASING.md Flow"] --> AB["package_release.py"]
        AB --> AC["Allowlist Verification"]
        AC --> AD["Asset Packaging"]
    end
```
Sources: [.gitmodules:1-15]()

For details, see [Release Packaging](#6.5).

---

