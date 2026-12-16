<!-- source: DeepWiki mcp.deepwiki.com · repo shadow/shadow · page 6 Testing and Quality Assurance · fetched 2026-11-19 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_maintenance.yml](.github/workflows/ci_maintenance.yml)
- [.github/workflows/extra_tests.yml](.github/workflows/extra_tests.yml)
- [.github/workflows/git.yml](.github/workflows/git.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.github/workflows/sanitizers.yml](.github/workflows/sanitizers.yml)
- [ci/container_scripts/build_and_install.sh](ci/container_scripts/build_and_install.sh)
- [ci/container_scripts/install_deps.sh](ci/container_scripts/install_deps.sh)
- [ci/container_scripts/install_extra_deps.sh](ci/container_scripts/install_extra_deps.sh)
- [ci/container_scripts/test.sh](ci/container_scripts/test.sh)
- [ci/run.sh](ci/run.sh)
- [docs/ci.md](docs/ci.md)
- [docs/extra_tests.md](docs/extra_tests.md)
- [docs/install_dependencies.md](docs/install_dependencies.md)
- [docs/supported_platforms.md](docs/supported_platforms.md)
- [src/main/CMakeLists.txt](src/main/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tgen/fixed_duration/verify.sh](src/test/tgen/fixed_duration/verify.sh)
- [src/test/tgen/fixed_size/verify.sh](src/test/tgen/fixed_size/verify.sh)
- [src/test/tor/minimal/CMakeLists.txt](src/test/tor/minimal/CMakeLists.txt)
- [src/test/tor/minimal/verify.sh](src/test/tor/minimal/verify.sh)

</details>



This page provides an overview of Shadow's comprehensive testing infrastructure and quality assurance processes. It covers the test framework architecture, continuous integration pipeline, and various quality assurance mechanisms that ensure Shadow's reliability and correctness across multiple platforms and configurations.

For detailed information about specific aspects of testing, see [Test Framework and Infrastructure](#7.1), [Integration Tests and Test Applications](#7.2), and [Continuous Integration and Automated Testing](#7.3).

## Testing Strategy and Organization

Shadow employs a multi-layered testing approach that includes unit tests, integration tests, system tests, and specialized validation tests. The testing infrastructure is designed to validate Shadow's simulation accuracy, system call interception correctness, and network behavior fidelity.

## Test Framework Architecture

Shadow's test framework is built around CMake's CTest infrastructure with custom macros that standardize test execution across different environments. The framework supports both Linux native tests and Shadow simulation tests.

### Test Framework Components

```mermaid
graph TD
    subgraph "Test Framework Core"
        CMAKE["CMakeLists.txt<br/>Test Definitions"]
        LAUNCHER["shadow-test-launcher<br/>Multi-process Helper"]
        LAUNCHER_FAIL["shadow-test-launcher-fail<br/>Failure Testing Helper"]
    end
    
    subgraph "Test Macros"
        LINUX_MACRO["add_linux_tests()<br/>Native Linux Tests"]
        SHADOW_MACRO["add_shadow_tests()<br/>Shadow Simulation Tests"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>Individual Components"]
        INTEGRATION["Integration Tests<br/>System Interactions"]
        NETWORK["Network Tests<br/>Protocol Validation"]
        SYSTEM["System Tests<br/>Full Application Tests"]
    end
    
    subgraph "Specialized Tests"
        TOR["Tor Tests<br/>Tor Network Simulation"]
        TGEN["TGen Tests<br/>Traffic Generation"]
        EXAMPLES["Example Tests<br/>Documentation Validation"]
    end
    
    CMAKE --> LINUX_MACRO
    CMAKE --> SHADOW_MACRO
    CMAKE --> LAUNCHER
    CMAKE --> LAUNCHER_FAIL
    
    LINUX_MACRO --> UNIT
    SHADOW_MACRO --> INTEGRATION
    SHADOW_MACRO --> NETWORK
    SHADOW_MACRO --> SYSTEM
    
    SHADOW_MACRO --> TOR
    SHADOW_MACRO --> TGEN
    SHADOW_MACRO --> EXAMPLES
```

Sources: [src/test/CMakeLists.txt:30-159]()

### Test Execution Workflow

```mermaid
flowchart TD
    START["Test Execution Started"]
    
    subgraph "Test Configuration"
        CONFIG["Load Test Configuration<br/>shadow.yaml"]
        ARGS["Apply Test Arguments<br/>--pin-cpus, --parallelism"]
        ENV["Set Environment<br/>RUST_BACKTRACE=1"]
    end
    
    subgraph "Test Types"
        LINUX_TEST["Linux Native Test<br/>Direct System Execution"]
        SHADOW_TEST["Shadow Simulation Test<br/>Simulated Environment"]
    end
    
    subgraph "Shadow Test Execution"
        SHADOW_BIN["shadow Binary"]
        DATA_DIR["Create Data Directory<br/>test-name.data"]
        LOG_LEVEL["Set Log Level<br/>trace/info/debug"]
        POST_CMD["Execute Post Command<br/>Verification Scripts"]
    end
    
    subgraph "Validation"
        OUTPUT_CHECK["Check Output"]
        LEAK_CHECK["Memory Leak Detection<br/>Reference Count Validation"]
        REGEX_CHECK["Fail Regex Matching"]
    end
    
    subgraph "Results"
        PASS["Test Passed"]
        FAIL["Test Failed<br/>Artifacts Collected"]
    end
    
    START --> CONFIG
    CONFIG --> ARGS
    ARGS --> ENV
    ENV --> LINUX_TEST
    ENV --> SHADOW_TEST
    
    LINUX_TEST --> OUTPUT_CHECK
    
    SHADOW_TEST --> SHADOW_BIN
    SHADOW_BIN --> DATA_DIR
    DATA_DIR --> LOG_LEVEL
    LOG_LEVEL --> POST_CMD
    POST_CMD --> OUTPUT_CHECK
    
    OUTPUT_CHECK --> LEAK_CHECK
    LEAK_CHECK --> REGEX_CHECK
    REGEX_CHECK --> PASS
    REGEX_CHECK --> FAIL
```

Sources: [src/test/CMakeLists.txt:62-159](), [ci/container_scripts/test.sh:1-25]()

## Continuous Integration Pipeline

Shadow's CI infrastructure runs tests across multiple platforms and configurations using GitHub Actions. The pipeline includes build validation, comprehensive testing, and specialized quality checks.

### CI Workflow Architecture

```mermaid
graph LR
    subgraph "Trigger Events"
        PR["Pull Request<br/>opened/synchronized"]
        SCHEDULE["Scheduled Runs<br/>Maintenance"]
        MANUAL["Manual Dispatch<br/>workflow_dispatch"]
    end
    
    subgraph "Main Test Workflow"
        BUILD["Build Shadow<br/>Multiple Platforms"]
        TEST["Run Tests<br/>Platform Matrix"]
        UPLOAD["Upload Artifacts<br/>Failure Analysis"]
    end
    
    subgraph "Quality Checks"
        LINT["Lint Checks<br/>Python/Rust/Shell"]
        CLIPPY["Clippy<br/>Rust Linting"]
        FMT["Format Check<br/>rustfmt"]
        DOC["Documentation<br/>cargo doc"]
    end
    
    subgraph "Specialized Tests"
        SANITIZERS["Rust Sanitizers<br/>Miri/Loom"]
        EXTRA["Extra Tests<br/>Tor/TGen/Examples"]
        GIT_CHECKS["Git Checks<br/>Commit Validation"]
    end
    
    subgraph "Platform Matrix"
        UBUNTU["Ubuntu 20.04/22.04/24.04"]
        DEBIAN["Debian 11/12"]
        FEDORA["Fedora 40"]
        COMPILERS["GCC/Clang"]
        BUILD_TYPES["Debug/Release"]
    end
    
    PR --> BUILD
    PR --> LINT
    PR --> SANITIZERS
    PR --> EXTRA
    PR --> GIT_CHECKS
    
    BUILD --> TEST
    TEST --> UPLOAD
    
    LINT --> CLIPPY
    LINT --> FMT
    LINT --> DOC
    
    BUILD --> UBUNTU
    BUILD --> DEBIAN
    BUILD --> FEDORA
    BUILD --> COMPILERS
    BUILD --> BUILD_TYPES
```

Sources: [.github/workflows/run_tests.yml:18-174](), [.github/workflows/lint.yml:14-151](), [.github/workflows/extra_tests.yml:31-510]()

## Test Categories and Organization

Shadow's tests are organized into focused categories that validate different aspects of the simulation system:

| Test Category | Directory | Purpose | Key Components |
|---------------|-----------|---------|----------------|
| **System Calls** | `src/test/socket/`, `src/test/pipe/`, `src/test/file/` | Validate syscall interception | `SyscallHandler`, `MemoryManager` |
| **Network Simulation** | `src/test/tcp/`, `src/test/udp/`, `src/test/netlink/` | Test network protocols | `Router`, `Relay`, `NetworkNamespace` |
| **Process Management** | `src/test/clone/`, `src/test/threads/`, `src/test/exit/` | Validate process lifecycle | `Process`, `Thread`, `Host` |
| **Time and Events** | `src/test/time/`, `src/test/timerfd/`, `src/test/sleep/` | Test simulation timing | `EmulatedTime`, `EventQueue` |
| **System Integration** | `src/test/tor/`, `src/test/tgen/` | End-to-end validation | Complete applications |

Sources: [src/test/CMakeLists.txt:162-208]()

## Quality Assurance Mechanisms

### Memory Safety and Leak Detection

Shadow implements comprehensive memory leak detection that validates reference-counted object cleanup:

- **Reference Count Validation**: Tests fail if any reference-counted objects are leaked
- **Memory Manager Validation**: Ensures proper cleanup of shared memory regions
- **Rust Memory Safety**: Leverages Rust's ownership system for memory safety

Sources: [src/test/CMakeLists.txt:147-152]()

### Determinism Validation

Shadow includes specialized tests that validate simulation determinism:

- **Determinism Tests**: Verify that identical simulations produce identical results
- **ASLR Disabling**: Uses `personality` syscall to ensure deterministic memory layouts
- **Seeded Random Number Generation**: Ensures reproducible random behavior

Sources: [src/test/determinism/](), [ci/run.sh:130-139]()

### Sanitizer Integration

Shadow integrates advanced Rust sanitizers for comprehensive error detection:

```mermaid
graph TD
    subgraph "Rust Sanitizers"
        MIRI["Miri<br/>Undefined Behavior Detection"]
        LOOM["Loom<br/>Concurrency Testing"]
    end
    
    subgraph "Miri Configuration"
        MIRI_FLAGS["MIRIFLAGS<br/>-Zmiri-disable-isolation<br/>-Zmiri-ignore-leaks"]
        MIRI_WORKSPACE["cargo miri test --workspace"]
    end
    
    subgraph "Loom Configuration"
        LOOM_FLAGS["RUSTFLAGS --cfg loom"]
        LOOM_VASI["vasi-sync crate testing"]
        LOOM_THREADS["--test-threads 1"]
    end
    
    MIRI --> MIRI_FLAGS
    MIRI_FLAGS --> MIRI_WORKSPACE
    
    LOOM --> LOOM_FLAGS
    LOOM_FLAGS --> LOOM_VASI
    LOOM_VASI --> LOOM_THREADS
```

Sources: [.github/workflows/sanitizers.yml:13-82]()

## Local Testing Infrastructure

Shadow provides comprehensive local testing capabilities that mirror the CI environment:

### Docker-based Testing

The `ci/run.sh` script enables local testing in containerized environments:

- **Container Matrix**: Supports same platforms as CI (Ubuntu, Debian, Fedora)
- **Incremental Builds**: Reuses Docker layers for faster iteration
- **Failure Analysis**: Copies build artifacts on test failures
- **Security Configuration**: Configures container permissions for Shadow's requirements

Sources: [ci/run.sh:1-183](), [docs/ci.md:11-72]()

### Test Execution Options

```bash
# Run specific test categories
./setup test -- --label-regex "socket|network"

# Exclude long-running tests
./setup test -- --label-exclude "tgen|tor|example"

# Run with specific parallelism
./setup test -j$(nproc) --extra

# Run individual test
./setup test -- --test-name "tcp-listen-shadow"
```

Sources: [ci/container_scripts/test.sh:5-25](), [docs/extra_tests.md:17-26]()

## Test Validation Scripts

Many Shadow tests include custom verification scripts that validate simulation correctness beyond simple exit codes:

### Network Performance Validation

TGen tests include sophisticated performance validation that accounts for TCP overhead and network characteristics:

```bash
# Example from TGen fixed-duration test validation
server_Bps_read="$(grep -r --include="tgen.*.stdout" "driver-heartbeat" ./hosts/server/ \
    | cut -d' ' -f8 | cut -d'[' -f2 | cut -d',' -f1 | cut -d'=' -f2 \
    | sort -n | tail -1)"
```

Sources: [src/test/tgen/fixed_duration/verify.sh:16-22]()

### Tor Network Validation

Tor tests validate complete bootstrap processes and stream success rates:

```bash
# Verify bootstrap completion
bootstrapped_count="$(grep -r --include="tor.*.stdout" "Bootstrapped 100" | wc -l)"

# Validate stream success rates
stream_success_count=$(grep -c stream-success hosts/"$NAME"/tgen.*.stdout)
```

Sources: [src/test/tor/minimal/verify.sh:10-25]()

This comprehensive testing and quality assurance framework ensures Shadow maintains high reliability and accuracy across all supported platforms and use cases. The multi-layered approach catches issues at different levels of abstraction, from individual system calls to complete distributed applications.

---

