<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 8 CI/CD Pipeline · fetched 2026-11-17 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yml](.github/workflows/build-and-test.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Delivery (CI/CD) pipeline implemented for the Tengine framework. It covers the automated build, test, and code quality processes that ensure the reliability and stability of the codebase across multiple platforms and hardware configurations. For information about the testing framework itself, see [Testing Framework](#7), and for benchmarking methodology, see [Benchmarking](#9).

## Overview of CI/CD Infrastructure

Tengine employs GitHub Actions as its primary CI/CD platform. The pipeline consists of a series of workflows that automatically execute when code changes are pushed to the repository or when pull requests are created.

```mermaid
flowchart TD
    A["Git Push/PR to 'tengine-lite' branch"] --> B{"Trigger Workflows"}
    B --> C["Build and Test Workflow"]
    B --> D["CodeQL Analysis"]
    B --> E["Code Format Check"]
    
    C --> F1["Cross-Platform Builds"]
    C --> F2["Backend-Specific Builds"]
    C --> F3["Tools Builds"]
    
    F1 --> G1["Android Builds"]
    F1 --> G2["Linux Builds"]
    F1 --> G3["Windows Builds"]
    
    G1 --> H1["ARMv7"]
    G1 --> H2["ARMv8"]
    
    G2 --> I1["ARMv7"]
    G2 --> I2["ARMv8"]
    G2 --> I3["MIPS"]
    G2 --> I4["x64 (GCC)"]
    G2 --> I5["x64 (Clang)"]
    
    G3 --> J1["x86 (VS2017)"]
    G3 --> J2["x86 (VS2019)"]
    G3 --> J3["x64 (VS2017)"]
    G3 --> J4["x64 (VS2019)"]
    
    F2 --> K1["TIM-VX (x64)"]
    F2 --> K2["TIM-VX (AArch64)"]
    
    F3 --> L1["Model Conversion Tool"]
    F3 --> L2["Quantization Tool"]
```

Sources: [.github/workflows/build-and-test.yml:3-16](), [.github/workflows/codeql-analysis.yml:8-17](), [.github/workflows/code-format.yml:3]()

## Build and Test Workflow

The primary workflow is defined in `build-and-test.yml`, which handles building Tengine across various platforms and architectures. This workflow is triggered on pushes to the `tengine-lite` branch and on pull requests targeting this branch, excluding documentation changes.

### Supported Platforms and Architectures

| Platform | Architectures | Compiler/Toolchain | Job Name |
|----------|---------------|-------------------|----------|
| Android | ARMv7 | NDK | android-armv7-cpu |
| Android | ARMv8 | NDK | android-armv8-cpu |
| Linux | ARMv7 | GCC | linux-armv7-cpu-gcc |
| Linux | ARMv8 | GCC | linux-armv8-cpu-gcc |
| Linux | MIPS64el | GCC | linux-gcc-mipsisa64r6el |
| Linux | x64 | GCC | linux-x64-cpu-gcc |
| Linux | x64 | Clang | linux-x64-cpu-clang |
| Windows | x86 | VS2017 | windows-x86-cpu-vs2017 |
| Windows | x86 | VS2019 | windows-x86-cpu-vs2019 |
| Windows | x64 | VS2017 | windows-x64-cpu-vs2017 |
| Windows | x64 | VS2019 | windows-x64-cpu-vs2019 |

Sources: [.github/workflows/build-and-test.yml:19-188]()

### Hardware Backend-Specific Builds

The workflow includes specialized jobs for building with hardware acceleration backends:

| Backend | Platform | Job Name |
|---------|----------|----------|
| TIM-VX | Linux x64 | linux-x64-timvx-gcc |
| TIM-VX | Linux AArch64 | linux-aarch64-timvx-gcc |

Sources: [.github/workflows/build-and-test.yml:191-231]()

### Tool Builds

Dedicated jobs build the conversion and quantization tools:

| Tool | Job Name |
|------|----------|
| Model Conversion | linux-x64-cpu-tools-convert |
| Quantization | linux-x64-cpu-tools-quant |

Sources: [.github/workflows/build-and-test.yml:265-289]()

## Build Process

Each build job follows a similar pattern, with platform-specific configuration and dependencies:

```mermaid
sequenceDiagram
    participant G as "GitHub Actions Runner"
    participant C as "Checkout Action"
    participant D as "Dependencies"
    participant CM as "CMake Configure"
    participant B as "Build Process"
    
    G->>C: Checkout repository
    alt Platform-specific dependencies
        G->>D: Install toolchain (e.g., ARM GCC)
        G->>D: Setup QEMU (for ARM/MIPS)
        G->>D: Install libraries (OpenCV, Protobuf)
        G->>D: Setup TIM-VX dependencies
    end
    G->>CM: Configure with CMake (platform flags)
    G->>B: Build with specified parallelism
    Note over B: Default is 2 parallel jobs (j2)
```

Sources: [.github/workflows/build-and-test.yml:19-289]()

## Platform-Specific Build Configurations

### Cross-Compilation Setup

For ARM and MIPS architectures, the workflow uses QEMU for emulation and installs appropriate cross-compilers:

```mermaid
flowchart TD
    A["linux-armv7/armv8/mips Build"] --> B{"Cache QEMU?"}
    B -- "No cache hit" --> C["Clone QEMU repository"]
    C --> D["Configure and build QEMU"]
    D --> E["Install to workspace"]
    B -- "Cache hit" --> F["Use cached QEMU"]
    E --> G["Install cross-compiler"]
    F --> G
    G --> H["CMake with toolchain file"]
    H --> I["Build project"]
```

Sources: [.github/workflows/build-and-test.yml:44-106](), [.github/workflows/build-and-test.yml:116-144]()

### TIM-VX Backend Setup

For TIM-VX backend builds, the workflow clones the TIM-VX repository and sets up the necessary libraries:

```mermaid
flowchart TD
    A["TIM-VX Build"] --> B["Clone TIM-VX repository"]
    B --> C["Copy include files to Tengine"]
    C --> D["Copy library files to Tengine"]
    D --> E["Copy source files to device/tim-vx"]
    E --> F["Configure CMake with TIM-VX flag"]
    F --> G["Build project"]
```

Sources: [.github/workflows/build-and-test.yml:191-231]()

## Code Quality Workflows

### CodeQL Analysis

The CodeQL workflow analyzes the C++ code for security vulnerabilities and code quality issues:

```mermaid
flowchart LR
    A["CodeQL Workflow"] --> B["Checkout repository"]
    B --> C["Initialize CodeQL"]
    C --> D["Autobuild project"]
    D --> E["Perform static analysis"]
    E --> F["Upload results to GitHub"]
```

Sources: [.github/workflows/codeql-analysis.yml:20-77]()

### Code Formatting

The code format workflow ensures consistent code styling across the codebase:

```mermaid
flowchart LR
    A["Code Format Workflow"] --> B["Checkout repository"]
    B --> C["Install clang-format-12"]
    C --> D["Run formatting script"]
    D --> E["Auto-commit formatting changes"]
```

Sources: [.github/workflows/code-format.yml:6-22]()

## Build Flags and Configuration Options

The CI/CD pipeline uses various CMake flags to enable or disable specific features based on the build target:

| Flag | Purpose | Used In |
|------|---------|---------|
| DTENGINE_BUILD_TESTS | Enable test suite building | linux-armv7-cpu-gcc, linux-armv8-cpu-gcc, linux-x64-cpu-clang, linux-aarch64-timvx-gcc |
| DTENGINE_ENABLE_TIM_VX | Enable TIM-VX backend | linux-x64-timvx-gcc, linux-aarch64-timvx-gcc |
| DTENGINE_BUILD_EXAMPLES | Control example building | Disabled in many builds to speed up CI |
| DTENGINE_OPENMP | Control OpenMP support | Disabled in Windows VS2017 builds |
| DTENGINE_BUILD_CONVERT_TOOL | Enable model conversion tools | linux-x64-cpu-tools-convert |
| DTENGINE_BUILD_QUANT_TOOL | Enable quantization tools | linux-x64-cpu-tools-quant |

Sources: [.github/workflows/build-and-test.yml:69](), [.github/workflows/build-and-test.yml:104](), [.github/workflows/build-and-test.yml:142](), [.github/workflows/build-and-test.yml:154](), [.github/workflows/build-and-test.yml:165](), [.github/workflows/build-and-test.yml:176](), [.github/workflows/build-and-test.yml:187](), [.github/workflows/build-and-test.yml:212](), [.github/workflows/build-and-test.yml:229](), [.github/workflows/build-and-test.yml:260](), [.github/workflows/build-and-test.yml:274](), [.github/workflows/build-and-test.yml:287]()

## Workflow Execution Flow

The following diagram illustrates the execution flow for a pull request to the `tengine-lite` branch:

```mermaid
sequenceDiagram
    actor D as "Developer"
    participant G as "GitHub"
    participant A as "GitHub Actions"
    participant R as "Repository"
    
    D->>G: Create Pull Request
    G->>A: Trigger CI Workflows
    
    par Build and Test
        A->>R: Checkout code
        A->>A: Run build-and-test workflow
        A->>G: Report build status
    and CodeQL Analysis
        A->>R: Checkout code
        A->>A: Initialize CodeQL
        A->>A: Build and analyze
        A->>G: Report analysis results
    and Code Format
        A->>R: Checkout code
        A->>A: Run formatting check
        A->>A: Auto-commit format fixes
        A->>G: Report formatting status
    end
    
    G->>D: Display workflow results
    alt All checks pass
        D->>G: Ready for review
    else Any check fails
        D->>R: Fix issues
        D->>G: Update Pull Request
        G->>A: Re-trigger workflows
    end
```

Sources: [.github/workflows/build-and-test.yml:3-16](), [.github/workflows/codeql-analysis.yml:8-17](), [.github/workflows/code-format.yml:3]()

## Path-Ignore Configuration

The CI workflows are configured to ignore certain file changes to avoid unnecessary builds:

| Workflow | Ignored Paths |
|----------|---------------|
| build-and-test | doc/*, README.md, README_EN.md |
| codeql-analysis | *.md |
| code-format | None (runs on all changes) |

Sources: [.github/workflows/build-and-test.yml:6-10](), [.github/workflows/codeql-analysis.yml:11](), [.github/workflows/code-format.yml:3]()

## CI/CD and Development Workflow Integration

The CI/CD pipeline integrates with the development workflow as follows:

1. **Pull Request Validation**:
   - When a PR is created, all workflows run to validate the changes
   - Failed checks block merging to maintain code quality
   - Code formatting issues are automatically fixed

2. **Branch Protection**:
   - The `tengine-lite` branch is protected to require passing CI checks
   - This ensures that only code that builds correctly on all platforms is merged

3. **Scheduled Runs**:
   - The CodeQL analysis also runs weekly (Thursday at 20:00 UTC) to catch newly discovered vulnerabilities

Sources: [.github/workflows/codeql-analysis.yml:16-17]()

## Resource Optimization

To optimize CI resources and execution time, various strategies are employed:

1. **Parallelism Control**: Most build jobs use `-j 2` to limit parallel compilation
2. **Caching**: QEMU installations are cached to speed up cross-compilation setups
3. **Previous Run Cancellation**: Some jobs use the cancel-workflow-action to stop redundant builds
4. **Selective Testing**: Some builds disable examples or tests to reduce build time

Sources: [.github/workflows/build-and-test.yml:26](), [.github/workflows/build-and-test.yml:44-48](), [.github/workflows/build-and-test.yml:112-113]()

## Special Build Environments

Most jobs run on standard GitHub-hosted runners, but there is one exception:

| Job | Runner | Purpose |
|-----|--------|---------|
| linux-aarch64-timvx-gcc | vim3 | Tests on actual AArch64 hardware with TIM-VX |

This custom runner allows testing on real hardware with the TIM-VX backend, providing more accurate validation than emulated environments.

Sources: [.github/workflows/build-and-test.yml:218]()

---

