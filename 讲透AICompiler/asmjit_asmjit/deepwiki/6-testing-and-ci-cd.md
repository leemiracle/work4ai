<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 6 Testing and CI/CD · fetched 2026-11-17 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)

</details>



## Purpose and Scope

This document describes AsmJit's comprehensive testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline. It covers the test suite components, the GitHub Actions-based CI/CD workflow, diagnostic builds with sanitizers, and cross-platform testing strategies across 89+ build configurations.

For information about the build system configuration and CMake options, see [Build System](#5). For information about feature flags that affect testing, see [Feature Flags and Modularity](#5.2).

---

## Overview

AsmJit employs a multi-layered testing strategy that ensures code quality, portability, and correctness across diverse platforms, compilers, and configurations. The testing infrastructure consists of:

1.  **Test Suite**: A collection of specialized test executables that validate different components.
2.  **CI/CD Pipeline**: GitHub Actions workflow with 89+ build configurations.
3.  **Diagnostic Builds**: Sanitizer and analysis tools for detecting memory issues and undefined behavior.
4.  **Cross-Platform Testing**: Native builds, VM-based testing, and QEMU emulation for comprehensive coverage.

The entire CI/CD system is automated through GitHub Actions and runs on every push and pull request, with concurrency control to cancel outdated builds [.github/workflows/build.yml:1-9]().

**Testing Philosophy**: Every component is tested in isolation and in combination. Feature flags are tested to ensure modular builds work correctly. Multiple compilers and architectures are tested to catch platform-specific issues.

Sources: [.github/workflows/build.yml:1-220](), [.github/workflows/build-config.json:1-27]()

---

## Test Suite Architecture

### Test Executables

The test suite consists of several specialized test executables, each targeting specific aspects of the library. These are enabled via the `ASMJIT_TEST=ON` CMake option [CMakeLists.txt:39-42](), [CMakeLists.txt:66-66]().

| Executable | Purpose | Validation Level |
| :--- | :--- | :--- |
| `asmjit_test_runner` | Quick smoke tests and basic functionality | High-level integration |
| `asmjit_test_environment` | Environment detection and platform capabilities | System-level |
| `asmjit_test_assembler` | Direct instruction emission via Assembler | Low-level encoding |
| `asmjit_test_emitters` | All three emitter levels (Assembler/Builder/Compiler) | Mid-level abstraction |
| `asmjit_test_compiler` | Register allocation and virtual registers | High-level codegen |
| `asmjit_test_unicompiler` | Cross-platform UniCompiler API | Architecture-agnostic |
| `asmjit_test_instinfo` | Instruction database and metadata | Metadata validation |
| `asmjit_test_x86_sections` | x86-specific section handling | Architecture-specific |
| `asmjit_bench_codegen` | Code generation performance benchmarks | Performance measurement |

### Test Execution Modes

Tests support multiple execution modes to balance speed and thoroughness, as defined in the build configuration [.github/workflows/build-config.json:14-25]():

*   **Quick Mode**: `--quick` flag for rapid smoke testing (used by `asmjit_test_runner` and `asmjit_bench_codegen`).
*   **Validation Mode**: `--validate` flag for thorough verification (used by `asmjit_test_assembler`).
*   **Standard Mode**: Full test suite execution without flags.

```mermaid
graph TD
    subgraph "Test Suite Components"
        RUNNER["asmjit_test_runner<br/>Quick smoke tests"]
        ENV["asmjit_test_environment<br/>Platform capabilities"]
        ASM["asmjit_test_assembler<br/>Instruction encoding"]
        EMIT["asmjit_test_emitters<br/>All emitter types"]
        COMP["asmjit_test_compiler<br/>Register allocation"]
        UNI["asmjit_test_unicompiler<br/>Cross-platform API"]
        INFO["asmjit_test_instinfo<br/>Instruction metadata"]
        SEC["asmjit_test_x86_sections<br/>x86 sections"]
        BENCH["asmjit_bench_codegen<br/>Performance benchmarks"]
    end
    
    subgraph "Component Coverage"
        RUNNER -->|validates| CORE["Core Components"]
        ENV -->|validates| VIRT["asmjit::VirtMem & asmjit::JitAllocator"]
        ASM -->|validates| X86ASM["asmjit::x86::Assembler"]
        ASM -->|validates| A64ASM["asmjit::a64::Assembler"]
        EMIT -->|validates| BUILDER["asmjit::BaseBuilder"]
        EMIT -->|validates| COMPILER_BASE["asmjit::BaseCompiler"]
        COMP -->|validates| RA["Register Allocation"]
        UNI -->|validates| UCMP["UniCompiler API"]
        INFO -->|validates| INSTDB["InstDB tables"]
        SEC -->|validates| SECTIONS["Section handling"]
        BENCH -->|measures| PERF["Generation speed"]
    end
    
    subgraph "Test Configuration"
        CONFIG["build-config.json"]
        CONFIG -->|defines| TESTS["Test list"]
        CONFIG -->|defines| VALGRIND["valgrind_arguments"]
        CONFIG -->|defines| DIAG["diagnostics"]
    end
    
    TESTS -->|specifies| RUNNER
    TESTS -->|specifies| ENV
    TESTS -->|specifies| ASM
    TESTS -->|specifies| EMIT
    TESTS -->|specifies| COMP
    TESTS -->|specifies| UNI
    TESTS -->|specifies| INFO
    TESTS -->|specifies| SEC
    TESTS -->|specifies| BENCH
```

Sources: [.github/workflows/build-config.json:14-25](), [CMakeLists.txt:66-66](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:11-41]()

---

## CI/CD Pipeline Structure

### Workflow Organization

The CI/CD pipeline is defined in `.github/workflows/build.yml` and uses a job-based architecture with two primary jobs:

1.  **source-check**: Validates that generated enumerations are up-to-date by running `node enumgen.js --verify` [.github/workflows/build.yml:15-32]().
2.  **build**: Executes 89+ build configurations in parallel using a matrix strategy [.github/workflows/build.yml:33-135]().

```mermaid
graph TB
    subgraph "Workflow Triggers"
        PUSH["Push to repository"]
        PR["Pull request"]
    end
    
    subgraph "Concurrency Control"
        CONC["Concurrency group: github.ref"]
        CANCEL["Cancel outdated builds<br/>except master branch"]
    end
    
    PUSH --> CONC
    PR --> CONC
    CONC --> CANCEL
    
    subgraph "Job: source-check"
        CHECKOUT1["Checkout repository"]
        NODE["Setup Node.js"]
        ENUMGEN["node enumgen.js --verify"]
        
        CHECKOUT1 --> NODE
        NODE --> ENUMGEN
    end
    
    subgraph "Job: build (matrix strategy)"
        MATRIX["Build Matrix<br/>89 configurations"]
        
        CHECKOUT2["Checkout source"]
        CHECKOUT_BA["Checkout build-actions"]
        PYTHON["Setup Python 3.x"]
        
        MATRIX --> CHECKOUT2
        CHECKOUT2 --> CHECKOUT_BA
        CHECKOUT_BA --> PYTHON
        
        PYTHON --> DECISION{Build Type?}
        
        DECISION -->|Native| NATIVE["Native build & test"]
        DECISION -->|VM| VM["cross-platform-actions<br/>FreeBSD/NetBSD/OpenBSD"]
        DECISION -->|Docker| DOCKER["Docker + QEMU<br/>Debian ARM/RISC-V/PPC"]
        
        NATIVE --> TESTS["Run test suite"]
        VM --> TESTS
        DOCKER --> TESTS
    end
    
    CANCEL --> ENUMGEN
    CANCEL --> MATRIX
```

### Build Matrix Dimensions

The build matrix defines configurations spanning multiple dimensions [.github/workflows/build.yml:34-135]():

*   **Operating Systems**: Linux (Ubuntu 24.04), macOS (Intel & Apple Silicon), Windows (2022, 11-ARM).
*   **Compilers**: GCC 9-14, Clang 14-20, MSVC (VS2022).
*   **Architectures**: x86, x64, arm64, arm/v7, riscv64, ppc64le.
*   **Build Types**: Debug, Release.
*   **Special Variants**: UWP, BSD variants (FreeBSD, NetBSD, OpenBSD).

Sources: [.github/workflows/build.yml:1-135]()

---

## Diagnostic and Sanitizer Builds

### Sanitizer Coverage

AsmJit employs multiple sanitizers to detect memory safety issues and undefined behavior. These are controlled via the `ASMJIT_SANITIZE` CMake variable [CMakeLists.txt:61-62]().

| Diagnostic | Purpose | Implementation |
| :--- | :--- | :--- |
| **ASan** (AddressSanitizer) | Detects memory errors (use-after-free, buffer overflows, leaks) | `ASMJIT_SANITIZE=address` |
| **MSan** (MemorySanitizer) | Detects uninitialized memory reads | `ASMJIT_SANITIZE=memory` |
| **UBSan** (UndefinedBehaviorSanitizer) | Detects undefined behavior (overflow, misaligned access, etc.) | `ASMJIT_SANITIZE=undefined` |
| **Valgrind** | Runtime memory analysis with detailed leak checking | `--leak-check=full` [.github/workflows/build-config.json:9-11]() |
| **analyze-build** | Clang static analyzer for code quality | `diagnostics: analyze-build` |
| **hardened** | Compiler hardening flags for security | `diagnostics: hardened` |

```mermaid
graph TB
    subgraph "Sanitizer Mapping"
        CFG["build-config.json"]
        ASAN["ASMJIT_SANITIZE=address"]
        MSAN["ASMJIT_SANITIZE=memory"]
        UBSAN["ASMJIT_SANITIZE=undefined"]
        
        CFG --> ASAN
        CFG --> MSAN
        CFG --> UBSAN
    end
    
    subgraph "CI Job Configurations"
        L_ASAN["linux/asan"]
        L_MSAN["linux/msan"]
        L_UBSAN["linux/ubsan"]
        L_VAL["linux/valgrind"]
    end
    
    ASAN --> L_ASAN
    MSAN --> L_MSAN
    UBSAN --> L_UBSAN
    
    subgraph "Validation Targets"
        L_ASAN -->|detects| MEM["Buffer Overflows / Leaks"]
        L_MSAN -->|detects| UNINIT["Uninitialized Reads"]
        L_UBSAN -->|detects| UB["Undefined Behavior"]
        L_VAL -->|detects| V_MEM["Memory Access Errors"]
    end
```

Sources: [.github/workflows/build.yml:38-43](), [.github/workflows/build-config.json:2-12](), [CMakeLists.txt:61-62]()

---

## Feature Flag Testing

AsmJit tests various feature flag combinations to ensure modular builds work correctly. These tests verify that disabling components doesn't break the build or cause unexpected behavior [.github/workflows/build.yml:44-51]():

| Test Configuration | Disabled Components | CMake Flag |
| :--- | :--- | :--- |
| `linux/no-logging` | Logging infrastructure | `ASMJIT_NO_LOGGING=1` |
| `linux/no-logging-text` | Logging + text representation | `ASMJIT_NO_TEXT=1` |
| `linux/no-builder` | Builder emitter | `ASMJIT_NO_BUILDER=1` |
| `linux/no-compiler` | Compiler emitter + RA | `ASMJIT_NO_COMPILER=1` |
| `linux/no-introspection`| Validation API | `ASMJIT_NO_INTROSPECTION=1` |
| `linux/no-jit` | JIT runtime & memory | `ASMJIT_NO_JIT=1` |
| `linux/no-x86` | x86/x64 backend | `ASMJIT_NO_X86=1` |
| `linux/no-aarch64` | AArch64 backend | `ASMJIT_NO_AARCH64=1` |

Sources: [.github/workflows/build.yml:44-51](), [CMakeLists.txt:72-80]()

---

## Cross-Platform Testing Strategy

### Native and VM-Based Testing

AsmJit uses a combination of native runners and VM-based actions to cover a wide range of platforms:

*   **Native**: Linux, macOS, and Windows runners execute tests directly [.github/workflows/build.yml:160-171]().
*   **VM-Based**: FreeBSD, NetBSD, and OpenBSD are tested using `cross-platform-actions/action` [.github/workflows/build.yml:172-200]().
*   **QEMU-Emulated**: Debian containers with QEMU are used for `arm/v7`, `riscv64`, and `ppc64le` architectures [.github/workflows/build.yml:202-219]().

```mermaid
graph LR
    subgraph "Platform Abstraction"
        BA["build-actions/action.py"]
    end
    
    subgraph "Native Execution"
        LINUX["Ubuntu 24.04"]
        MACOS["macOS 15"]
        WIN["Windows 2022"]
    end
    
    subgraph "Virtualization (QEMU/VM)"
        BSD["FreeBSD/NetBSD/OpenBSD"]
        EXOTIC["RISC-V / PPC / ARMv7"]
    end
    
    BA --> LINUX
    BA --> MACOS
    BA --> WIN
    BA --> BSD
    BA --> EXOTIC
    
    LINUX --> TESTS["asmjit_test_runner<br/>asmjit_test_compiler<br/>..."]
    MACOS --> TESTS
    WIN --> TESTS
    BSD --> TESTS
    EXOTIC --> TESTS
```

Sources: [.github/workflows/build.yml:154-219](), [.github/workflows/build-config.json:14-25]()

---

## Summary

AsmJit's testing and CI/CD infrastructure provides comprehensive validation through:

*   **9 specialized test executables** covering different library components.
*   **89+ build configurations** spanning 6 operating systems and 7 architectures.
*   **6 diagnostic variants** (ASan, MSan, UBSan, Valgrind, etc.) for deep issue detection.
*   **Intelligent concurrency control** to optimize resource usage.

For details, see [Test Suite](#6.1), [CI/CD Pipeline](#6.2), [Diagnostic and Sanitizer Builds](#6.3), and [Cross-Platform Testing Strategy](#6.4).

Sources: [.github/workflows/build.yml:1-220](), [.github/workflows/build-config.json:1-27]()

---

