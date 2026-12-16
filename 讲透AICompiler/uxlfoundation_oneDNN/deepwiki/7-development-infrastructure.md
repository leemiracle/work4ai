<!-- source: DeepWiki mcp.deepwiki.com · repo uxlfoundation/oneDNN · page 7 Development Infrastructure · fetched 2026-11-17 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/build-acl-aarch64/action.yml](.github/actions/build-acl-aarch64/action.yml)
- [.github/actions/build-onednn-aarch64/action.yml](.github/actions/build-onednn-aarch64/action.yml)
- [.github/actions/update-wiki/action.yml](.github/actions/update-wiki/action.yml)
- [.github/automation/aarch64/bisect_ctest.py](.github/automation/aarch64/bisect_ctest.py)
- [.github/automation/aarch64/build.sh](.github/automation/aarch64/build.sh)
- [.github/automation/aarch64/build_acl.sh](.github/automation/aarch64/build_acl.sh)
- [.github/automation/aarch64/common.sh](.github/automation/aarch64/common.sh)
- [.github/automation/aarch64/ctest_utils.py](.github/automation/aarch64/ctest_utils.py)
- [.github/automation/aarch64/git_bisect.sh](.github/automation/aarch64/git_bisect.sh)
- [.github/automation/aarch64/test.sh](.github/automation/aarch64/test.sh)
- [.github/automation/aarch64/wiki_utils.py](.github/automation/aarch64/wiki_utils.py)
- [.github/automation/clang-format.sh](.github/automation/clang-format.sh)
- [.github/automation/commit-msg-check.py](.github/automation/commit-msg-check.py)
- [.github/automation/riscv/build.sh](.github/automation/riscv/build.sh)
- [.github/automation/riscv/ci.json](.github/automation/riscv/ci.json)
- [.github/automation/riscv/common.sh](.github/automation/riscv/common.sh)
- [.github/automation/riscv/skipped-tests.sh](.github/automation/riscv/skipped-tests.sh)
- [.github/automation/riscv/test.sh](.github/automation/riscv/test.sh)
- [.github/automation/x64/build_linters.sh](.github/automation/x64/build_linters.sh)
- [.github/azure/build.bat](.github/azure/build.bat)
- [.github/azure/build.sh](.github/azure/build.sh)
- [.github/azure/ci-x64.yml](.github/azure/ci-x64.yml)
- [.github/azure/env/clang.sh](.github/azure/env/clang.sh)
- [.github/azure/test.bat](.github/azure/test.bat)
- [.github/azure/test.sh](.github/azure/test.sh)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/labels.yml](.github/labels.yml)
- [.github/workflows/ci-aarch64.yml](.github/workflows/ci-aarch64.yml)
- [.github/workflows/ci-riscv.yml](.github/workflows/ci-riscv.yml)
- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/nightly-aarch64.yml](.github/workflows/nightly-aarch64.yml)
- [.github/workflows/openssf-scorecard.yml](.github/workflows/openssf-scorecard.yml)
- [.github/workflows/performance-aarch64.yml](.github/workflows/performance-aarch64.yml)
- [.github/workflows/pr-linter.yml](.github/workflows/pr-linter.yml)
- [.github/workflows/weekly-riscv.yml](.github/workflows/weekly-riscv.yml)
- [.gitignore](.gitignore)
- [MAINTAINERS.md](MAINTAINERS.md)
- [cmake/Doxygen.cmake](cmake/Doxygen.cmake)
- [cmake/FindBLAS.cmake](cmake/FindBLAS.cmake)
- [cmake/FindcublasLt.cmake](cmake/FindcublasLt.cmake)
- [cmake/SYCL.cmake](cmake/SYCL.cmake)
- [cmake/TBB.cmake](cmake/TBB.cmake)
- [cmake/blas.cmake](cmake/blas.cmake)
- [cmake/config.cmake.in](cmake/config.cmake.in)
- [cmake/configuring_primitive_list.cmake](cmake/configuring_primitive_list.cmake)
- [cmake/dnnl_compat.cmake](cmake/dnnl_compat.cmake)
- [cmake/doc.cmake](cmake/doc.cmake)
- [cmake/options.cmake](cmake/options.cmake)
- [cmake/toolchains/riscv64.cmake](cmake/toolchains/riscv64.cmake)
- [cmake/win/TBBConfig.cmake](cmake/win/TBBConfig.cmake)
- [doc/build/build_options.md](doc/build/build_options.md)
- [examples/CMakeLists.txt.in](examples/CMakeLists.txt.in)
- [include/oneapi/dnnl/dnnl_config.h.in](include/oneapi/dnnl/dnnl_config.h.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/impl_registration.hpp](src/common/impl_registration.hpp)
- [src/cpu/gemm/gemm_pack.cpp](src/cpu/gemm/gemm_pack.cpp)
- [src/cpu/gemm/os_blas.hpp](src/cpu/gemm/os_blas.hpp)
- [src/cpu/x64/CMakeLists.txt](src/cpu/x64/CMakeLists.txt)
- [src/gpu/CMakeLists.txt](src/gpu/CMakeLists.txt)
- [src/xpu/CMakeLists.txt](src/xpu/CMakeLists.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the development infrastructure that supports oneDNN development, including the build system, continuous integration (CI/CD) pipelines, automated testing, and code quality tools. It provides an overview of how developers interact with these systems and how they ensure code quality and correctness across multiple architectures (x64, AArch64, RISC-V) and platforms.

For detailed information about CI/CD workflows and automation scripts, see [CI/CD and Automation](#7.1). For details on build options and platform integration, see [Build System and Configuration](#7.2).

## Build System Architecture

oneDNN uses CMake as its build system generator. The build system is designed to be highly configurable, allowing developers to tailor the library for specific workloads, architectures, and runtimes.

### Build System Component Hierarchy

```mermaid
graph TB
    subgraph "Build Entry Points"
        RootCMake["CMakeLists.txt<br/>Root configuration"]
        SrcCMake["src/CMakeLists.txt<br/>Library components"]
        Options["cmake/options.cmake<br/>Feature toggles"]
    end
    
    subgraph "Platform Scripts"
        AArch64Build[".github/automation/aarch64/build.sh<br/>AArch64 orchestration"]
        RISCVBuild[".github/automation/riscv/build.sh<br/>RISC-V cross-compilation"]
        LinterBuild[".github/automation/x64/build_linters.sh<br/>x64 config"]
    end
    
    subgraph "Configuration Space"
        Runtime["DNNL_CPU_RUNTIME / DNNL_GPU_RUNTIME<br/>OMP, TBB, SYCL, OCL"]
        Arch["DNNL_TARGET_ARCH<br/>X64, AARCH64, RV64"]
        Features["ONEDNN_BUILD_GRAPH<br/>DNNL_ENABLE_PRIMITIVE_CACHE"]
    end
    
    subgraph "Output Entities"
        LibDNNL["libdnnl.so / dnnl.lib<br/>Core Library"]
        BenchDNN["benchdnn<br/>Test Driver"]
        GTests["gtests<br/>Unit Tests"]
    end
    
    RootCMake --> Options
    Options --> Runtime
    Options --> Arch
    RootCMake --> SrcCMake
    
    AArch64Build --> RootCMake
    RISCVBuild --> RootCMake
    LinterBuild --> RootCMake
    
    SrcCMake --> LibDNNL
    Runtime --> LibDNNL
    Features --> LibDNNL
    
    RootCMake --> BenchDNN
    RootCMake --> GTests
```

**Build Configuration Logic**

The build process is governed by `cmake/options.cmake`, which defines the available features and runtimes [cmake/options.cmake:33-155](). The core library is assembled in `src/CMakeLists.txt`, which conditionally adds subdirectories for common code, CPU backends, and GPU backends based on the selected runtimes [src/CMakeLists.txt:128-136]().

**Key Build Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `DNNL_CPU_RUNTIME` | `OMP` | Threading runtime for CPU (OMP, TBB, SEQ, SYCL) [doc/build/build_options.md:9]() |
| `DNNL_GPU_RUNTIME` | `NONE` | Runtime for GPU (OCL, SYCL) [doc/build/build_options.md:10]() |
| `ONEDNN_BUILD_GRAPH` | `ON` | Controls building the Graph API component [cmake/options.cmake:55]() |
| `DNNL_ENABLE_PRIMITIVE_CACHE` | `ON` | Enables the internal primitive cache [cmake/options.cmake:44]() |
| `DNNL_VERBOSE` | `ON` | Enables verbose logging [cmake/options.cmake:33]() |

**Sources:** [cmake/options.cmake:1-160](), [src/CMakeLists.txt:1-190](), [doc/build/build_options.md:1-50]()

## Continuous Integration Architecture

oneDNN's CI infrastructure is primarily hosted on GitHub Actions, supplemented by Azure Pipelines for x64 validation. It covers a wide matrix of compilers, threading runtimes, and hardware architectures.

### CI/CD Workflow Topology

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request<br/>opened/sync"]
        Push["Push<br/>main/rls-*"]
        Cron["Schedule<br/>Nightly/Weekly"]
    end

    subgraph "Workflows"
        CIAArch64["ci-aarch64.yml<br/>PR Validation"]
        CIRISCV["ci-riscv.yml<br/>Cross-compilation"]
        NightlyAArch64["nightly-aarch64.yml<br/>Deep Testing"]
        PerfAArch64["performance-aarch64.yml<br/>Regression Tracking"]
        Linter["pr-linter.yml<br/>Static Checks"]
    end

    subgraph "Job Execution"
        Build["build-artifacts<br/>Matrix: gcc/clang, OMP/SEQ"]
        Smoke["smoke-test<br/>Basic validation"]
        Unit["unit-test<br/>Full suite on c6g/c7g/c8g"]
        Bisect["bisect-ctest<br/>Automated regression find"]
    end

    PR --> CIAArch64
    PR --> CIRISCV
    PR --> Linter
    Push --> CIAArch64
    Cron --> NightlyAArch64
    
    CIAArch64 --> Build
    Build --> Smoke
    Build --> Unit
    
    NightlyAArch64 --> PerfAArch64
    NightlyAArch64 --> Bisect
```

**Workflow Strategy**

1.  **PR Validation**: Every PR undergoes linting and smoke testing. For AArch64, this includes building with GCC and Clang on Ubuntu and macOS runners [.github/workflows/ci-aarch64.yml:96-102]().
2.  **Nightly Testing**: Extended tests run daily on AWS Graviton instances (c6g, c7g, c8g) [.github/workflows/nightly-aarch64.yml:62-69]().
3.  **Cross-Platform Support**: RISC-V builds are cross-compiled and tested using QEMU user-mode emulation with varying vector lengths (VLEN 128/256) [.github/workflows/ci-riscv.yml:136-139]().

**Sources:** [.github/workflows/ci-aarch64.yml:1-160](), [.github/workflows/nightly-aarch64.yml:1-130](), [.github/workflows/ci-riscv.yml:1-189]()

## Code Quality and Security

The project employs a multi-layered approach to code quality, combining linters, static analysis, and security scorecards.

### Quality Check Pipeline

```mermaid
graph LR
    subgraph "Linter Pipeline (pr-linter.yml)"
        Commit["Commit Msg<br/>commit-msg-check.py"]
        Format["Clang-Format<br/>clang-format-18"]
        Header["Header Guards<br/>fix_header_guards.py"]
        License["License Header<br/>skywalking-eyes"]
    end

    subgraph "Static Analysis"
        CodeQL["CodeQL<br/>Semantic Scan"]
        ClangTidy["Clang-Tidy<br/>Modernization/Bugs"]
        Scorecard["OpenSSF Scorecard<br/>Supply Chain"]
    end

    PR_Update["PR Update"] --> Commit
    PR_Update --> Format
    PR_Update --> Header
    PR_Update --> License
    
    Push_Main["Push to Main"] --> CodeQL
    Push_Main --> Scorecard
```

**Automated Enforcement**

*   **Linters**: The `pr-linter.yml` workflow ensures consistent style and legal compliance [.github/workflows/pr-linter.yml:34-120]().
*   **Static Analysis**: CodeQL analyzes Python and Actions scripts for vulnerabilities [.github/workflows/codeql.yml:46-50]().
*   **Supply Chain**: The OpenSSF Scorecard monitors branch protection and maintenance health [.github/workflows/openssf-scorecard.yml:17-54]().

**Sources:** [.github/workflows/pr-linter.yml:1-145](), [.github/workflows/codeql.yml:1-60](), [.github/workflows/openssf-scorecard.yml:1-54]()

## Automated Regression Detection

oneDNN includes infrastructure to automatically identify performance and correctness regressions.

### Regression Analysis Flow

```mermaid
graph TB
    subgraph "Detection"
        NightlyFail["Nightly Test Failure"]
        PerfDrop["Performance Drop"]
    end

    subgraph "Automation"
        StableHash["stable.sha<br/>Last known good"]
        BisectScript["bisect_ctest.py<br/>Binary search"]
        GitBisect["git bisect run<br/>build & test"]
    end

    subgraph "Reporting"
        WikiUpdate["update-wiki action<br/>Publish results"]
        StepSummary["GITHUB_STEP_SUMMARY"]
    end

    NightlyFail --> StableHash
    StableHash --> BisectScript
    BisectScript --> GitBisect
    GitBisect --> StepSummary
    
    PerfDrop --> WikiUpdate
```

**Git Bisect Integration**

If a nightly test fails, the system attempts to find the culprit commit. It restores a "stable hash" from the GitHub Actions cache [.github/workflows/nightly-aarch64.yml:133-137]() and runs `bisect_ctest.py`. This script performs a binary search over the commit history, rebuilding the library and running the specific failing `ctest` or `benchdnn` case at each step [.github/workflows/nightly-aarch64.yml:148-158]().

**Sources:** [.github/workflows/nightly-aarch64.yml:131-160](), [.github/workflows/performance-aarch64.yml:176-192]()

## Governance and Roles

The development process is managed by a tiered contributor model defined in `MAINTAINERS.md`.

| Role | Responsibility | Requirements |
|------|----------------|--------------|
| **Contributor** | Submit code/feedback | Follow Code of Conduct [MAINTAINERS.md:16-31]() |
| **Code Owner** | Area-specific maintenance | 6 months experience, 25% time [MAINTAINERS.md:35-61]() |
| **Maintainer** | Strategic direction | 12 months experience, PR override rights [MAINTAINERS.md:74-101]() |

The `CODEOWNERS` file automatically assigns reviewers based on the file path, such as `@uxlfoundation/onednn-cpu-aarch64` for `src/cpu/aarch64/` [.github/CODEOWNERS:24]().

**Sources:** [MAINTAINERS.md:1-105](), [.github/CODEOWNERS:1-72]()

---

