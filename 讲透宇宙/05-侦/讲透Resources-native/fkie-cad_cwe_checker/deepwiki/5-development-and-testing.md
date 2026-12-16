<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/cwe_checker · page 5 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/acceptance-tests.yml](.github/workflows/acceptance-tests.yml)
- [.github/workflows/codestyle_checks.yml](.github/workflows/codestyle_checks.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [test/artificial_samples/.dockerignore](test/artificial_samples/.dockerignore)
- [test/artificial_samples/SConstruct](test/artificial_samples/SConstruct)
- [test/artificial_samples/cwe_252.c](test/artificial_samples/cwe_252.c)
- [test/artificial_samples/install_cross_compilers.sh](test/artificial_samples/install_cross_compilers.sh)
- [test/lkm_samples/build.sh](test/lkm_samples/build.sh)
- [test/src/lib.rs](test/src/lib.rs)

</details>



This page documents the development workflow, build process, and testing infrastructure for the cwe_checker project. It covers setting up a development environment, building the project, running tests across multiple architectures, and understanding the continuous integration pipeline.

For information about building and running cwe_checker in a production environment, see [Installation and Setup](#1.1).

## Development Environment Setup

The cwe_checker project is written in Rust and uses Ghidra for binary analysis. To set up a development environment:

1. Install Rust using [rustup](https://rustup.rs/)
2. Install Ghidra
3. Clone the repository

```bash
# Install latest stable Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Clone the repository
git clone https://github.com/fkie-cad/cwe_checker.git
cd cwe_checker
```

Sources: [Dockerfile:1-8](), [Makefile:4-6]()

## Build System

The cwe_checker project uses Cargo (Rust's package manager and build tool) along with a Makefile for common operations. There are several ways to build the project:

### Local Build

```bash
# Build and install with default Ghidra path
make

# Or specify the Ghidra path
make GHIDRA_PATH=/path/to/ghidra
```

### Docker Build

For reproducible builds and to avoid setting up dependencies locally:

```bash
# Build Docker image
make docker

# Or manually build the Docker image
docker build -t cwe_checker .
```

### Diagram: Build Process Overview

```mermaid
flowchart TD
    subgraph "Development Environment"
        Source["Source Code"] --> CargoCheck["cargo check"]
        Source --> CargoBuild["cargo build"]
        CargoBuild --> BinaryArtifacts["cwe_checker binary"]
    end
    
    subgraph "Docker Build"
        DockerFile["Dockerfile"] --> BuildStage["Build Stage (rust:1.82-alpine)"]
        BuildStage --> RustBinary["Compiled x86_64-linux-musl Binary"]
        RustBinary --> RuntimeStage["Runtime Stage (ghidra_headless_base)"]
        RuntimeStage --> DockerImage["cwe_checker Docker Image"]
    end
    
    subgraph "Installation"
        BinaryArtifacts --> LocalInstall["Local Installation"]
        DockerImage --> ContainerRun["Container Runtime"]
    end
```

Sources: [Dockerfile:1-46](), [Makefile:4-7](), [Makefile:54-56]()

## Testing Framework

The cwe_checker has a comprehensive testing infrastructure that includes unit tests, integration tests, and acceptance tests across multiple architectures.

### Unit Tests

Unit tests verify individual components of the codebase:

```bash
# Run unit tests
cargo test --locked
```

### Acceptance Tests

Acceptance tests verify that cwe_checker correctly identifies vulnerabilities in specially crafted binaries. These tests are run against binaries compiled for different architectures and with different compilers.

```bash
# Run acceptance tests
make test
```

These tests require pre-compiled test binaries. You can compile them with:

```bash
# Compile test binaries
make compile_test_files
```

### Diagram: Testing Framework Architecture

```mermaid
flowchart TD
    subgraph "Test Source Files"
        TestSamples["Test C/C++ Files"] --> CrossCompile["Cross-Compilation (SCons)"]
        CrossCompile --> CompiledBinaries["Compiled Test Binaries"]
    end
    
    subgraph "Test Framework"
        TestCase["CweTestCase Struct"] --> TestFunctions["Test Functions"]
        TestFunctions --> TestRunner["Test Runner"]
    end
    
    subgraph "Test Execution"
        CompiledBinaries --> TestRunner
        TestRunner --> Docker["Docker Execution"]
        TestRunner --> Native["Native Execution"]
        Docker --> Results["Test Results"]
        Native --> Results
    end
    
    CompiledBinaries --> ArchitectureTests["Tests for Different Architectures"]
    ArchitectureTests --> Aarch64["aarch64"]
    ArchitectureTests --> Arm["arm"]
    ArchitectureTests --> Mips["mips/mips64"]
    ArchitectureTests --> X86_64["x86/x86_64"]
    ArchitectureTests --> PowerPC["ppc/ppc64"]
    ArchitectureTests --> RISCV["riscv64"]
```

Sources: [test/src/lib.rs:6-19](), [test/src/lib.rs:24-139](), [Makefile:8-18]()

### Test Case Structure

The testing framework is built around the `CweTestCase` struct, which represents an individual test case with specific architecture, compiler, and expected results.

```mermaid
classDiagram
    class CweTestCase {
        +String cwe
        +String architecture
        +String compiler
        +String check_name
        +bool skipped
        +bool is_lkm
        +get_filepath()
        +run_test()
    }
    
    CweTestCase --> TestExecution : uses
    
    class TestExecution {
        +execute_tests()
        +check_results()
        +report_errors()
    }
```

Sources: [test/src/lib.rs:24-39](), [test/src/lib.rs:51-139]()

### Supported Test Architectures and Compilers

The testing framework supports a wide range of architectures and compilers to ensure cwe_checker works correctly across different platforms:

| Architecture | Linux Compilers | Windows Compilers | LKM Support |
|--------------|-----------------|-------------------|-------------|
| x86_64       | gcc, clang      | mingw32-gcc       | No          |
| x86          | gcc, clang      | mingw32-gcc       | No          |
| arm          | gcc, clang      | -                 | No          |
| aarch64      | gcc, clang      | -                 | Yes         |
| mips/mipsel  | gcc, clang      | -                 | No          |
| mips64/mips64el | gcc, clang   | -                 | No          |
| ppc          | gcc             | -                 | No          |
| ppc64/ppc64le | gcc, clang     | -                 | No          |
| riscv64      | gcc, clang      | -                 | No          |

Sources: [test/src/lib.rs:6-22](), [test/artificial_samples/SConstruct:5-71]()

## Cross-Compilation Infrastructure

The test framework relies on cross-compilation to build test binaries for multiple architectures:

### Diagram: Cross-Compilation System

```mermaid
flowchart TD
    subgraph "Cross-Compilation Environment"
        TestSource["Test Source Files"] --> SCons["SCons Build Tool"]
        CompilerConfig["Architecture/Compiler Config"] --> SCons
    end
    
    subgraph "Compiler Infrastructure"
        GCCMulti["GCC Cross-Compilers"]
        Clang["Clang with Targets"]
        MinGW["MinGW for Windows"]
    end
    
    GCCMulti --> SCons
    Clang --> SCons
    MinGW --> SCons
    
    SCons --> TestBinaries["Test Binaries"]
    
    subgraph "Binary Types"
        ELF["ELF Binaries (Linux)"]
        PE["PE Binaries (Windows)"]
        LKM["Kernel Modules (.ko)"]
    end
    
    TestBinaries --> ELF
    TestBinaries --> PE
    TestBinaries --> LKM
```

Sources: [test/artificial_samples/SConstruct:1-165](), [test/artificial_samples/install_cross_compilers.sh:1-43](), [test/lkm_samples/build.sh:1-19]()

## Continuous Integration

The project uses GitHub Actions for continuous integration, with several workflows to ensure code quality and correctness:

### Diagram: CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        PR["Pull Request/Push"] --> CodeStyleChecks["Code Style Checks"]
        PR --> UnitTests["Unit Tests"]
        PR --> AcceptanceTests["Acceptance Tests"]
        
        CodeStyleChecks --> RustFmt["Rust Format Check"]
        CodeStyleChecks --> Clippy["Clippy Lints"]
        CodeStyleChecks --> Docs["Documentation Build"]
        
        AcceptanceTests --> CrossCompile["Cross-Compile Test Binaries"]
        CrossCompile --> DockerBuild["Docker Image Build"]
        DockerBuild --> TestRun["Run Tests in Docker"]
    end
    
    subgraph "Artifacts"
        TestRun --> TestBinaries["Test Binaries Archive"]
        DockerBuild --> DockerImage["Docker Image"]
    end
    
    subgraph "Results"
        RustFmt --> CodeQuality["Code Quality Status"]
        Clippy --> CodeQuality
        Docs --> CodeQuality
        UnitTests --> BuildStatus["Build Status"]
        TestRun --> BuildStatus
    end
```

Sources: [.github/workflows/codestyle_checks.yml:1-63](), [.github/workflows/unit-tests.yml:1-25](), [.github/workflows/acceptance-tests.yml:1-62]()

### CI Workflow Details

1. **Code Style Checks**:
   - Runs `rustfmt` to verify code formatting
   - Runs `clippy` to check for common coding mistakes and issues
   - Builds documentation to ensure it compiles without warnings

2. **Unit Tests**:
   - Runs unit tests across the codebase

3. **Acceptance Tests**:
   - Builds Docker image
   - Cross-compiles test binaries
   - Runs acceptance tests against the binaries
   - Archives test binaries as artifacts

Sources: [.github/workflows/codestyle_checks.yml:12-62](), [.github/workflows/unit-tests.yml:11-24](), [.github/workflows/acceptance-tests.yml:16-50]()

## Code Style and Quality

The project enforces code style and quality using several tools:

```bash
# Run code style and quality checks
make check
```

This runs:
- `cargo fmt -- --check`: Verifies code formatting
- `cargo clippy -- -D clippy::all -D missing_docs`: Checks for code issues and ensures documentation
- `cargo doc`: Builds documentation to verify it compiles without warnings

Sources: [Makefile:37-41](), [.github/workflows/codestyle_checks.yml:12-62]()

## Benchmarking

The project includes benchmarking capabilities to measure performance:

```bash
# Run benchmarks
make bench
```

This requires benchmark binaries in the `src/cwe_checker_lib/benches/_data/` directory.

Sources: [Makefile:30-35]()

## Test Case Details

Test cases are designed to validate cwe_checker's ability to detect specific vulnerabilities. Each test case targets a specific CWE (Common Weakness Enumeration) with known vulnerabilities.

### Example: CWE-252 Test Structure

The CWE-252 test file includes multiple test cases with different patterns:

```mermaid
flowchart TD
    subgraph "CWE-252 Test Structure"
        TestFile["cwe_252.c"] --> TestCases["Test Cases"]
        TestCases --> InterCaller["Inter-procedural Caller"]
        TestCases --> InterCallee["Inter-procedural Callee"]
        TestCases --> Intra["Intra-procedural Tests"]
        
        InterCaller --> VariousPatterns1["Different Storage Locations"]
        InterCallee --> VariousPatterns2["Different Return Methods"]
        Intra --> VariousPatterns3["Different Checking Patterns"]
    end
    
    subgraph "Test Execution"
        TestFile --> Compilation["Cross-Compilation"]
        Compilation --> Architectures["Multiple Architectures"]
        Compilation --> Compilers["Multiple Compilers"]
        Architectures --> TestBinaries["Test Binaries"]
        Compilers --> TestBinaries
        TestBinaries --> CweCheckerRun["cwe_checker Execution"]
        CweCheckerRun --> Results["Test Results Verification"]
    end
```

Sources: [test/artificial_samples/cwe_252.c:1-376](), [test/src/lib.rs:494-515]()

## Running the Tests

The project provides several ways to run tests:

### Command-Line Test Execution

```bash
# Run all tests
make test

# Run unit tests only
cargo test --locked

# Run acceptance tests with Docker
cargo test --locked --no-fail-fast -p acceptance_tests_ghidra -F docker -- --show-output --ignored
```

Tests are also run automatically in the CI/CD pipeline for each pull request and push to the master branch.

Sources: [Makefile:8-18](), [.github/workflows/acceptance-tests.yml:36-39]()

## Development Workflow

The recommended development workflow is:

1. Make code changes
2. Run unit tests: `cargo test`
3. Run code style checks: `make check`
4. Build and test locally: `make` and `make test`
5. If applicable, compile test files and run acceptance tests
6. Submit a pull request

Changes are verified by the CI/CD pipeline, which runs all tests and checks.

Sources: [Makefile:1-57](), [.github/workflows/unit-tests.yml:1-25](), [.github/workflows/codestyle_checks.yml:1-63](), [.github/workflows/acceptance-tests.yml:1-62]()

---

