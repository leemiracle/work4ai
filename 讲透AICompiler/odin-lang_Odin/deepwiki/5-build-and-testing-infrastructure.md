<!-- source: DeepWiki mcp.deepwiki.com · repo odin-lang/Odin · page 5 Build and Testing Infrastructure · fetched 2026-11-17 -->

# Build and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [build_odin.sh](build_odin.sh)
- [ci/build_linux_static.sh](ci/build_linux_static.sh)
- [ci/nightly.py](ci/nightly.py)
- [misc/shell.bat](misc/shell.bat)
- [src/path.cpp](src/path.cpp)
- [tests/core/compress/test_core_compress.odin](tests/core/compress/test_core_compress.odin)
- [tests/core/image/test_core_image.odin](tests/core/image/test_core_image.odin)
- [tests/core/math/noise/test_core_math_noise.odin](tests/core/math/noise/test_core_math_noise.odin)
- [tests/core/odin/test_parser.odin](tests/core/odin/test_parser.odin)
- [tests/core/strings/test_core_strings.odin](tests/core/strings/test_core_strings.odin)
- [tests/core/text/match/test_core_text_match.odin](tests/core/text/match/test_core_text_match.odin)
- [tests/issues/run.bat](tests/issues/run.bat)
- [tests/issues/run.sh](tests/issues/run.sh)
- [tests/issues/test_issue_1592.odin](tests/issues/test_issue_1592.odin)
- [tests/issues/test_issue_2056.odin](tests/issues/test_issue_2056.odin)
- [tests/issues/test_issue_2395.odin](tests/issues/test_issue_2395.odin)
- [tests/issues/test_issue_2466.odin](tests/issues/test_issue_2466.odin)
- [tests/issues/test_issue_829.odin](tests/issues/test_issue_829.odin)
- [tests/vendor/glfw/test_vendor_glfw.odin](tests/vendor/glfw/test_vendor_glfw.odin)

</details>



This document describes the build and testing infrastructure of the Odin programming language, including build scripts, testing frameworks, continuous integration, and nightly build processes. It covers how to build Odin from source across different platforms, how tests are organized and executed, and how the automated CI/CD pipeline ensures code quality.

## Build System

The Odin compiler can be built on multiple platforms (Windows, macOS, Linux, FreeBSD, NetBSD) using a combination of build scripts and Makefiles that automatically detect platform parameters and LLVM configurations.

### Build Scripts

The primary build scripts that handle compilation of the Odin compiler are:

- `build_odin.sh` - Used on Unix-like systems (Linux, macOS, FreeBSD, NetBSD)
- `build.bat` - Used on Windows systems (referenced in CI but not provided in files)

These scripts handle the detection of the host platform, LLVM configuration, and compilation with appropriate flags.

```mermaid
flowchart TD
    subgraph "Build System Components"
        BuildScripts["Build Scripts\nbuild_odin.sh/build.bat"]
        Makefile["Makefile"]
        CI["CI Scripts\nci/build_linux_static.sh"]
    end

    subgraph "Build Process"
        LLVMDetection["LLVM Detection"]
        PlatformDetection["Platform Detection"]
        CompilerFlags["Compiler Flag Generation"]
        Compilation["Compilation Process"]
        Output["Output\nodin executable"]
    end

    BuildScripts --> LLVMDetection
    BuildScripts --> PlatformDetection
    LLVMDetection --> CompilerFlags
    PlatformDetection --> CompilerFlags
    Makefile --> BuildScripts
    CompilerFlags --> Compilation
    CI --> Compilation
    Compilation --> Output
```

Sources: [build_odin.sh:1-189](), [Makefile:1-26]()

### Build Modes

The build system supports several compilation modes:

| Mode | Command | Flags | Purpose |
|------|---------|-------|---------|
| Debug | `make debug` | `-g` | Development build with debugging symbols |
| Release | `make release` | `-O3` | Optimized build for distribution |
| Release Native | `make release-native` | `-O3 -march=native` or `-O3 -mcpu=native` (ARM) | Optimized for specific CPU architecture |
| Nightly | `make nightly` | `-DNIGHTLY -O3` | Nightly build with version flag |

### Platform Detection

The `build_odin.sh` script automatically detects:

- Operating system (Windows, Linux, macOS, FreeBSD, NetBSD, OpenBSD, Haiku)
- CPU architecture (x86, x86_64, arm64, etc.)
- LLVM installation (supports versions 11-14 and 17-20)

It then configures the appropriate compiler and linker flags for the detected platform.

```mermaid
flowchart LR
    subgraph "Platform Detection"
        OS["Operating System\nDetection"]
        LLVM["LLVM Version\nDetection"]
        Arch["Architecture\nDetection"]
    end

    subgraph "Build Configuration"
        BuildFlags["Build Flags"]
        LDFlags["Linker Flags"]
        CompileCmd["Compile Command"]
    end

    OS --> BuildFlags
    LLVM --> BuildFlags
    Arch --> BuildFlags
    
    BuildFlags --> CompileCmd
    LDFlags --> CompileCmd
    
    CompileCmd --> OdinExe["odin executable"]
```

Sources: [build_odin.sh:13-128]()

## Testing Framework

Odin includes a comprehensive testing framework that allows developers to write and run tests for different components of the language.

### Test Organization

Tests in the Odin codebase are organized into several categories:

1. **Core Tests** - Tests for the core library functionality
2. **Vendor Tests** - Tests for vendor library bindings
3. **Issue Tests** - Tests that verify fixes for specific GitHub issues
4. **Internal Tests** - Tests for compiler internals

```mermaid
flowchart TD
    subgraph "Test Categories"
        CoreTests["Core Tests\n(tests/core/)"]
        VendorTests["Vendor Tests\n(tests/vendor/)"]
        IssueTests["Issue Tests\n(tests/issues/)"]
        InternalTests["Internal Tests\n(tests/internal/)"]
    end

    subgraph "Test Commands"
        OdinTest["odin test"]
        OdinCheck["odin check"]
        OdinBuild["odin build"]
        IssueScripts["Issue Scripts\nrun.sh/run.bat"]
    end

    CoreTests --> OdinTest
    VendorTests --> OdinTest
    InternalTests --> OdinTest
    IssueTests --> IssueScripts
    IssueScripts --> OdinTest
    IssueScripts --> OdinBuild
```

Sources: [tests/core/image/test_core_image.odin:1-1153](), [tests/issues/run.sh:1-32](), [tests/issues/run.bat:1-25]()

### Test Structure

Tests in Odin use the `core:testing` package and are marked with the `@test` attribute:

```mermaid
flowchart LR
    subgraph "Test File Structure"
        Import["Import testing\npackage"]
        TestFunc["@test Function\nDefinition"]
        ExpectFunc["testing.expect()\ntesting.expectf()"]
    end

    Import --> TestFunc
    TestFunc --> ExpectFunc
```

Sources: [tests/core/strings/test_core_strings.odin:8-13](), [tests/issues/test_issue_2056.odin:6-20]()

### Running Tests

Tests can be run using the following commands:

| Command | Description |
|---------|-------------|
| `odin test <path>` | Run tests in a package or directory |
| `odin test <file> -file` | Run tests in a specific file |
| `odin check <path>` | Statically check code without running |
| `odin build <file>` | Build a test file (for certain issue tests) |

Additional flags often used with tests:

- `-vet` - Perform additional static analysis
- `-strict-style` - Enforce strict coding style
- `-disallow-do` - Disallow do expressions
- `-define:ODIN_TEST_FANCY=false` - Disable fancy test output
- `-define:ODIN_TEST_FAIL_ON_BAD_MEMORY=true` - Fail on bad memory access

Sources: [tests/issues/run.sh:7-31](), [tests/issues/run.bat:6-19]()

## Continuous Integration

The Odin project uses GitHub Actions for continuous integration and automated testing across multiple platforms.

### CI Workflow

The CI workflow is defined in `.github/workflows/ci.yml` and runs on:

- Push to the repository
- Pull requests
- Manual workflow dispatch

It builds and tests Odin on multiple platforms:

```mermaid
flowchart TD
    subgraph "CI Triggers"
        Push["Push to Repository"]
        PR["Pull Request"]
        Manual["Manual Workflow Dispatch"]
    end

    subgraph "CI Matrix"
        Ubuntu["Ubuntu Linux\nx86_64"]
        MacOSIntel["macOS Intel\nx86_64"]
        MacOSARM["macOS ARM\narm64"]
        Windows["Windows\nx86_64"]
        FreeBSD["FreeBSD\nx86_64"]
        NetBSD["NetBSD\nx86_64"]
        RISCV["Linux RISC-V\nemulated"]
    end

    subgraph "Build & Test Steps"
        Setup["Setup Environment"]
        BuildOdin["Build Odin"]
        RunTests["Run Tests"]
        CheckExamples["Check Examples"]
        CrossCompile["Cross-Compilation"]
    end

    Push --> CI["CI Workflow"]
    PR --> CI
    Manual --> CI
    
    CI --> Ubuntu
    CI --> MacOSIntel
    CI --> MacOSARM
    CI --> Windows
    CI --> FreeBSD
    CI --> NetBSD
    CI --> RISCV
    
    Ubuntu --> Setup
    MacOSIntel --> Setup
    MacOSARM --> Setup
    Windows --> Setup
    FreeBSD --> Setup
    NetBSD --> Setup
    RISCV --> Setup
    
    Setup --> BuildOdin
    BuildOdin --> RunTests
    RunTests --> CheckExamples
    CheckExamples --> CrossCompile
```

Sources: [.github/workflows/ci.yml:1-316]()

### CI Test Execution

For each platform, the CI workflow executes:

1. Core library tests (`tests/core/normal.odin` and `tests/core/speed.odin`)
2. Vendor library tests (`tests/vendor`)
3. Internal tests (`tests/internal`)
4. Issue-specific tests (`tests/issues/run.sh` or `tests/issues/run.bat`)
5. Example checks (`examples/all`)

Sources: [.github/workflows/ci.yml:126-138](), [.github/workflows/ci.yml:224-241]()

## Nightly Builds

The Odin project provides nightly builds for users who want to test the latest features and fixes.

### Nightly Workflow

The nightly build workflow runs:

- Daily at 20:00 UTC (scheduled)
- On manual workflow dispatch

It builds nightly versions of Odin for:

- Windows (x86_64)
- Linux (x86_64)
- macOS (x86_64)
- macOS (ARM64)

```mermaid
flowchart TD
    subgraph "Nightly Triggers"
        Schedule["Daily Schedule\n20:00 UTC"]
        ManualNightly["Manual Workflow Dispatch"]
    end

    subgraph "Nightly Builds"
        WindowsNightly["Windows\nx86_64"]
        LinuxNightly["Linux\nx86_64"]
        MacOSIntelNightly["macOS Intel\nx86_64"]
        MacOSARMNightly["macOS ARM\narm64"]
    end

    subgraph "Distribution"
        CreateArchive["Create ZIP/Tarball"]
        UploadB2["Upload to Backblaze B2"]
        UpdateJSON["Update nightly.json"]
        PruneOld["Prune Old Builds"]
    end

    Schedule --> Nightly["Nightly Workflow"]
    ManualNightly --> Nightly
    
    Nightly --> WindowsNightly
    Nightly --> LinuxNightly
    Nightly --> MacOSIntelNightly
    Nightly --> MacOSARMNightly
    
    WindowsNightly --> CreateArchive
    LinuxNightly --> CreateArchive
    MacOSIntelNightly --> CreateArchive
    MacOSARMNightly --> CreateArchive
    
    CreateArchive --> UploadB2
    UploadB2 --> UpdateJSON
    UploadB2 --> PruneOld
```

Sources: [.github/workflows/nightly.yml:1-226]()

### Nightly Build Contents

Each nightly build archive contains:

- Odin executable
- Core library (`core/`)
- Base library (`base/`)
- Shared library (`shared/`)
- Vendor library (`vendor/`)
- Examples (`examples/`)
- License file
- Required libraries (platform-specific)

Sources: [.github/workflows/nightly.yml:27-37](), [.github/workflows/nightly.yml:105-115]()

### Backblaze B2 Integration

The nightly builds are managed using Backblaze B2 storage through the `ci/nightly.py` script, which:

- Creates and uploads build artifacts
- Prunes old builds (older than the configured number of days)
- Updates the `nightly.json` file with build metadata

Sources: [ci/nightly.py:1-146](), [.github/workflows/nightly.yml:164-226]()

## Windows-Specific Build Process

For Windows, the build process involves:

1. Initializing Visual Studio environment variables
2. Building Odin using the `build.bat` script
3. Running tests using the Windows-specific test runners

The `misc/shell.bat` script provides a convenient way to set up the Windows build environment with the appropriate Visual Studio configuration.

Sources: [misc/shell.bat:1-15](), [.github/workflows/ci.yml:182-256]()

## Static Builds for Linux

For Linux nightly builds, the `ci/build_linux_static.sh` script is used to create statically linked binaries that can run on various Linux distributions without dependency issues.

Sources: [ci/build_linux_static.sh:1-20]()

## Testing Issue Fixes

The Odin codebase includes a special test suite for verifying fixes to specific GitHub issues. These tests ensure that previously fixed bugs remain fixed as the codebase evolves.

The issue tests are run using:
- `tests/issues/run.sh` (Unix-like systems)
- `tests/issues/run.bat` (Windows)

These scripts compile and run tests for specific issue numbers, helping to maintain compatibility and prevent regressions.

Sources: [tests/issues/run.sh:1-32](), [tests/issues/run.bat:1-25](), [tests/issues/test_issue_829.odin:1-18](), [tests/issues/test_issue_1592.odin:1-458]()