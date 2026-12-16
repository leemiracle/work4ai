<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 8 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/container.yml](.github/workflows/container.yml)
- [.github/workflows/rust_custom_mutator.yml](.github/workflows/rust_custom_mutator.yml)
- [Dockerfile](Dockerfile)
- [test/test-all.sh](test/test-all.sh)
- [test/test-basic.sh](test/test-basic.sh)
- [test/test-custom-mutators.sh](test/test-custom-mutators.sh)
- [test/test-frida-mode.sh](test/test-frida-mode.sh)
- [test/test-gcc-plugin.sh](test/test-gcc-plugin.sh)
- [test/test-ijon-complete.c](test/test-ijon-complete.c)
- [test/test-ijon-complete.sh](test/test-ijon-complete.sh)
- [test/test-llvm-lto.sh](test/test-llvm-lto.sh)
- [test/test-llvm.sh](test/test-llvm.sh)
- [test/test-nyx-mode.sh](test/test-nyx-mode.sh)
- [test/test-performance.sh](test/test-performance.sh)
- [test/test-post.sh](test/test-post.sh)
- [test/test-pre.sh](test/test-pre.sh)
- [test/test-qemu-mode.sh](test/test-qemu-mode.sh)
- [test/test-unicorn-mode.sh](test/test-unicorn-mode.sh)

</details>



This page documents AFL++'s comprehensive testing infrastructure, continuous integration pipeline, and development workflow. It covers the test suite organization, execution mechanisms, CI/CD automation, containerized testing, and code quality practices.

For information about build system organization and compilation targets, see [Build System and Installation](#1.2). For specific test cases validating individual features, refer to the relevant feature documentation (e.g., [CmpLog and RedQueen](#7.1), [Custom Mutator API](#5.1)).

---

## Testing Philosophy and Scope

AFL++ employs a multi-layered testing strategy that validates:
- **Compilation modes**: LLVM (PCGUARD, LTO, Classic), GCC plugin.
- **Binary-only modes**: QEMU, FRIDA, Unicorn, Nyx.
- **Advanced features**: CmpLog, LAF-Intel, persistent mode, IJON.
- **Utilities**: `afl-showmap`, `afl-cmin`, `afl-tmin`, `afl-analyze`.
- **Custom mutators**: C/C++ and Python API compliance.
- **Cross-platform compatibility**: Linux (x86_64, ARM64), macOS.
- **Compiler compatibility**: LLVM 14-21 (and experimental support for 22/23), GCC 10-14.

The test suite runs both locally (via `make tests`) and in CI environments (GitHub Actions), ensuring consistent behavior across platforms and compiler versions.

---

## Test Suite Architecture

### Test Execution Hierarchy

The testing infrastructure is orchestrated through a series of shell scripts that manage environment isolation and execution flow.

**Diagram: Testing Workflow Orchestration**
```mermaid
graph TB
    subgraph "Entry Points"
        MAKE["make tests"]
        TESTALL["test-all.sh"]
    end
    
    subgraph "Test Orchestration"
        TESTPRE["test-pre.sh<br/>Environment Setup"]
        TESTPOST["test-post.sh<br/>Cleanup & Reporting"]
    end
    
    subgraph "Core Test Scripts"
        BASIC["test-basic.sh<br/>Fundamental functionality"]
        LLVM["test-llvm.sh<br/>LLVM instrumentation"]
        GCC["test-gcc-plugin.sh<br/>GCC plugin"]
        LTO["test-llvm-lto.sh<br/>LTO mode"]
    end
    
    subgraph "Advanced Feature Tests"
        CUSTOM["test-custom-mutators.sh<br/>C/Python mutator API"]
        IJON["test-ijon-complete.sh<br/>State-aware coverage"]
        QEMU["test-qemu-mode.sh<br/>Binary-only emulation"]
        FRIDA["test-frida-mode.sh<br/>FRIDA mode"]
        UNICORN["test-unicorn-mode.sh<br/>Unicorn mode"]
        NYX["test-nyx-mode.sh<br/>Nyx mode"]
        PERF["test-performance.sh<br/>Execution speed benchmarks"]
    end
    
    subgraph "Test Infrastructure"
        ENVVARS["Environment Variables<br/>AFL_SKIP_CPUFREQ<br/>AFL_EXIT_WHEN_DONE<br/>AFL_PATH"]
        HELPERS["Helper Functions<br/>test_compcov_binary_functionality<br/>unset_afl_env"]
        COLORS["Output Formatting<br/>GREY, BLUE, GREEN<br/>RED, YELLOW, RESET"]
    end
    
    MAKE --> TESTALL
    TESTALL --> TESTPRE
    
    TESTPRE --> BASIC
    TESTPRE --> LLVM
    TESTPRE --> GCC
    TESTPRE --> LTO
    TESTPRE --> CUSTOM
    TESTPRE --> IJON
    TESTPRE --> QEMU
    TESTPRE --> FRIDA
    TESTPRE --> UNICORN
    TESTPRE --> NYX
    TESTPRE --> PERF
    
    BASIC --> TESTPOST
    LLVM --> TESTPOST
    GCC --> TESTPOST
    LTO --> TESTPOST
    CUSTOM --> TESTPOST
    IJON --> TESTPOST
    QEMU --> TESTPOST
    FRIDA --> TESTPOST
    UNICORN --> TESTPOST
    NYX --> TESTPOST
    PERF --> TESTPOST
    
    TESTPRE --> ENVVARS
    TESTPRE --> HELPERS
    TESTPRE --> COLORS
```
Sources: [test/test-all.sh:1-52](), [test/test-pre.sh:1-136]()

### Test Script Organization

Each test script follows a standardized three-phase pattern:

| Phase | File | Purpose |
|-------|------|---------|
| **Setup** | `test-pre.sh` | Initialize `CODE` and `INCOMPLETE` variables, set environment variables, validate dependencies, define color codes and helper functions. |
| **Execution** | `test-*.sh` | Run specific test cases, compile test programs, execute fuzzer, validate outputs. |
| **Teardown** | `test-post.sh` | Report results, cleanup temporary files, decrement test depth counter, exit with status code. |

The `test-all.sh` orchestrator dynamically discovers and executes all `test-*.sh` scripts while excluding infrastructure files (`test-pre.sh`, `test-post.sh`, `test-all.sh`) [test/test-all.sh:12-20]().
Sources: [test/test-all.sh:12-47](), [test/test-pre.sh:6-11]()

---

## Test Environment Setup

### Environment Variable Configuration

The testing environment is strictly controlled to ensure reproducible results. The `unset_afl_env()` function [test/test-pre.sh:76-88]() ensures clean test isolation by clearing all `AFL_*` environment variables except `AFL_TEST_*`, `AFL_PATH`, and `AFL_TRY_AFFINITY` before each test script executes.

**Diagram: Test Environment Isolation**
```mermaid
graph LR
    subgraph "Required Variables"
        AFL_PATH["AFL_PATH"]
        AFL_EXIT_WHEN_DONE["AFL_EXIT_WHEN_DONE=1"]
        AFL_EXIT_ON_TIME["AFL_EXIT_ON_TIME=60"]
        AFL_SKIP_CPUFREQ["AFL_SKIP_CPUFREQ=1"]
        AFL_I_DONT_CARE["AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1"]
    end
    
    subgraph "Optional CI Variables"
        AFL_TRY_AFFINITY["AFL_TRY_AFFINITY=1"]
        ASAN_OPTIONS["ASAN_OPTIONS"]
    end
    
    subgraph "Test-Specific Variables"
        MEM_LIMIT["MEM_LIMIT=none"]
        SYS["SYS"]
        LLVM_CONFIG["LLVM_CONFIG"]
    end
    
    subgraph "Cleanup Mechanism"
        UNSET["unset_afl_env"]
    end
    
    AFL_PATH --> UNSET
    AFL_EXIT_WHEN_DONE --> UNSET
    AFL_TRY_AFFINITY --> UNSET
```
Sources: [test/test-pre.sh:22-127]()

### Dependency Validation

`test-pre.sh` validates required commands and functionality [test/test-pre.sh:13-62]():
- **Command availability**: Checks for `test`, `grep`, `type`, and `diff`.
- **Grep features**: Ensures support for `-q` (quiet) and `-E` (extended regex).
- **Output formatting**: Validates `printf` support for octal character codes for colorized terminal output.
Sources: [test/test-pre.sh:13-62]()

---

## Core Test Scripts

### test-basic.sh: Fundamental Functionality

Validates core AFL++ functionality using `afl-clang-fast` [test/test-basic.sh:7-12]().

**Test Coverage:**

| Test Case | Purpose | Validation Method |
|-----------|---------|-------------------|
| **Compilation** | Verify compiler wrapper builds instrumented binary. | Check `test-instr.plain` exists [test/test-basic.sh:13](). |
| **Instrumentation Detection** | Different inputs produce different coverage. | Compare `afl-showmap` output for different inputs [test/test-basic.sh:17-25](). |
| **Consistency** | Same input produces same coverage. | Compare two runs with identical input [test/test-basic.sh:32-40](). |
| **File Input Mode** | `@@` placeholder works with `-i` flag. | Compare coverage for different input files [test/test-basic.sh:51-59](). |
| **Hardening** | `AFL_HARDEN=1` enables stack protection. | Check `nm` output for `stack_chk_fail` symbols [test/test-basic.sh:140](). |
| **Fuzzing Loop** | `afl-fuzz` discovers new paths. | Verify queue growth in `out/default/queue/` [test/test-basic.sh:154](). |
Sources: [test/test-basic.sh:1-234]()

### test-llvm.sh: LLVM Instrumentation Validation

Comprehensive testing of LLVM-based instrumentation modes, including PCGUARD, LTO, and thread-safe modes [test/test-llvm.sh:1-42]().

**Instrumentation Verification:**
- Validates that instrumentation produces different coverage for different inputs [test/test-llvm.sh:18-22]().
- Verifies thread-safe instrumentation functionality [test/test-llvm.sh:42-71]().
- Checks shared object instrumentation via `AFL_PRELOAD` [test/test-llvm.sh:72-115]().
Sources: [test/test-llvm.sh:1-325]()

### test-gcc-plugin.sh: GCC Plugin Validation

Validates GCC plugin instrumentation with special attention to `setjmp`/`returns_twice` handling [test/test-gcc-plugin.sh:113-159](). GCC 13+ requires `returns_twice` calls (like `setjmp`) to be the first statement in their basic block. The test validates that instrumentation is correctly placed in a trampoline to avoid internal compiler errors.
Sources: [test/test-gcc-plugin.sh:113-159]()

### test-qemu-mode.sh: Binary-only Emulation

Validates `qemu_mode` functionality, including `AFL_ENTRYPOINT` selection [test/test-qemu-mode.sh:46-65](), CmpLog support [test/test-qemu-mode.sh:95-112](), and persistent mode performance gains [test/test-qemu-mode.sh:114-155]().
Sources: [test/test-qemu-mode.sh:1-155]()

### test-frida-mode.sh: FRIDA Mode Validation

The `test-frida-mode.sh` script verifies the functionality of FRIDA-based instrumentation. It compiles a test target and then uses `afl-fuzz` with FRIDA mode (`-F`) to ensure that fuzzing proceeds correctly and new paths are discovered.
Sources: [test/test-frida-mode.sh]()

### test-unicorn-mode.sh: Unicorn Mode Validation

The `test-unicorn-mode.sh` script tests the Unicorn emulation mode. It checks both persistent mode fuzzing [test/test-unicorn-mode.sh:37-49]() and Python-based harness execution [test/test-unicorn-mode.sh:60-78](). It also validates Unicorn's CompCov [test/test-unicorn-mode.sh:80-98]() and CmpLog [test/test-unicorn-mode.sh:100-114]() features.
Sources: [test/test-unicorn-mode.sh:1-131]()

### test-nyx-mode.sh: Nyx Mode Validation

The `test-nyx-mode.sh` script validates the Nyx hypervisor-based fuzzing mode. It uses `nyx_packer.py` to prepare a target for Nyx [test/test-nyx-mode.sh:18-26]() and then runs `afl-fuzz` in Nyx mode (`-X`) [test/test-nyx-mode.sh:41-45]() to ensure proper operation and path discovery. This test is typically skipped in CI environments due to specific hardware requirements [test/test-nyx-mode.sh:7-9]().
Sources: [test/test-nyx-mode.sh:1-81]()

### test-ijon-complete.sh: State-Aware Fuzzing

Validates IJON instrumentation across different modes (PCGUARD, LTO) [test/test-ijon-complete.sh:18-40](). It verifies that IJON macros like `IJON_MAX`, `IJON_SET`, and `IJON_STATE` correctly increase coverage granularity compared to baseline instrumentation [test/test-ijon-complete.sh:124-150]().
Sources: [test/test-ijon-complete.sh:1-166]()

---

## CI/CD and Container Deployment

AFL++ uses GitHub Actions for continuous integration, covering a wide matrix of LLVM and GCC versions.

### GitHub Actions Workflows

The CI infrastructure runs tests across multiple environments, defined in `.github/workflows/`:
- `ci.yml`: Performs comprehensive matrix testing for LLVM (versions 14-21) [.github/workflows/ci.yml:21,51]() and GCC compiler passes [.github/workflows/ci.yml:86-126](). It includes building AFL++ with different configurations (e.g., `ASAN_BUILD=1`, `NO_NYX=1`) [.github/workflows/ci.yml:42]() and running the `make tests` suite [.github/workflows/ci.yml:46]().
- `container.yml`: Manages Docker image builds and pushes to `docker.io` [.github/workflows/container.yml:57-79](). It supports multi-architecture builds (`linux/amd64`, `linux/arm64`) [.github/workflows/container.yml:75]() and includes a test step to validate the built container image [.github/workflows/container.yml:39-45]().
- `codeql-analysis.yml`: Integrates CodeQL static analysis for C/C++ and Python codebases [.github/workflows/codeql-analysis.yml:32]().
- `rust_custom_mutator.yml`: Specifically tests the Rust custom mutator API.

**Diagram: CI/CD Workflow Overview**
```mermaid
graph TD
    A[Push/Pull Request] --> B{GitHub Actions Trigger};

    subgraph "CI Workflows (.github/workflows/)"
        B -- ci.yml --> C1[Compiler Matrix Testing];
        B -- container.yml --> C2[Container Build & Test];
        B -- codeql-analysis.yml --> C3[CodeQL Static Analysis];
        B -- rust_custom_mutator.yml --> C4[Rust Custom Mutator Test];
    end

    subgraph "ci.yml Jobs"
        C1 --> J1_1[check-compiler-passes-old<br/>LLVM 14, 15 on Ubuntu 22.04];
        C1 --> J1_2[check-compiler-passes-new<br/>LLVM 16-21 on Ubuntu 24.04];
        C1 --> J1_3[check-gcc<br/>GCC 10, 14 on Ubuntu 22.04, 24.04];
        C1 --> J1_4[linux<br/>Ubuntu 24.04 (amd64, arm64)];
        C1 --> J1_5[macos<br/>macOS-latest];
        J1_1 --> T1[make tests];
        J1_2 --> T1;
        J1_3 --> T1;
        J1_4 --> T1;
        J1_5 --> T1;
    end

    subgraph "container.yml Jobs"
        C2 --> J2_1[build-and-test<br/>Multi-arch Docker Build];
        J2_1 --> J2_2[Test Container<br/>make tests inside Docker];
        J2_2 --> J2_3[push<br/>Push Multi-arch Image to Docker Hub];
    end

    subgraph "codeql-analysis.yml Job"
        C3 --> J3_1[analyze<br/>CodeQL Scan (C++, Python)];
    end
```
Sources: [.github/workflows/ci.yml:1-164](), [.github/workflows/container.yml:1-79](), [.github/workflows/codeql-analysis.yml:1-39]()

### Container Deployment

The `Dockerfile` [Dockerfile:1-99]() defines the build process for the official AFL++ Docker image, based on Ubuntu 24.04 [Dockerfile:8](). It installs necessary dependencies [Dockerfile:31-55](), sets up multiple LLVM and GCC versions [Dockerfile:59-63](), and prepares the environment for fuzzing (e.g., `AFL_SKIP_CPUFREQ=1`) [Dockerfile:72]().

For details, see [CI/CD and Container Deployment](#8.2).
Sources: [Dockerfile:1-99](), [.github/workflows/container.yml:1-79]()

---

## Code Quality and Development Practices

- **Code Formatting**: Automated style checks using `clang-format` are enforced via `.clang-format` and the `code-format.yml` GitHub Actions workflow.
- **Static Analysis**: CodeQL analysis (`codeql-analysis.yml`) is integrated into the CI pipeline to identify potential bugs and security vulnerabilities early [.github/workflows/codeql-analysis.yml:1-39]().
- **Custom Mutator API**: Validation of C/Python mutator compliance is performed by `test-custom-mutators.sh` [test/test-custom-mutators.sh:1-117]().
- **Performance Benchmarking**: The `test-performance.sh` script tracks execution speed regressions across LLVM, GCC, and QEMU modes [test/test-performance.sh:65-136]().
- **Symbol Export**: The `dynamic_list.txt` file specifies symbols to be exported from shared libraries, crucial for proper linking.

For details, see [Code Quality and Development Practices](#8.3).
Sources: [test/test-custom-mutators.sh:1-117](), [test/test-performance.sh:1-194](), [.github/workflows/codeql-analysis.yml:1-39]()

---

