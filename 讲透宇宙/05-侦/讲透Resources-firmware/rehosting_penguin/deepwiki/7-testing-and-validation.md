<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 7 Testing and Validation · fetched 2026-11-16 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [pyplugins/testing/verifier.py](pyplugins/testing/verifier.py)
- [src/resources/testinit.sh](src/resources/testinit.sh)
- [tests/unit_tests/basic_target/patch.yaml](tests/unit_tests/basic_target/patch.yaml)
- [tests/unit_tests/basic_target/test.py](tests/unit_tests/basic_target/test.py)
- [tests/unit_tests/test_target/patches/tests/live_image.yaml](tests/unit_tests/test_target/patches/tests/live_image.yaml)
- [tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml](tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml)
- [tests/unit_tests/test_target/test.py](tests/unit_tests/test_target/test.py)

</details>



The Penguin rehosting system includes a comprehensive testing framework that validates functionality across 10 different architectures using automated CI/CD pipelines. This document describes the test infrastructure, execution strategies, and validation mechanisms used to ensure correctness across the diverse set of supported architectures and configurations. The testing framework validates both basic functionality and comprehensive multi-kernel scenarios through automated matrix testing with JUnit reporting.

For information about the build pipeline that executes these tests, see [Docker Multi-Stage Build](#8.1) and [CI/CD Pipeline](#8.2). For details on the code quality standards enforced during testing, see [Code Quality and Testing Standards](#8.5).

---

## Test Infrastructure Overview

The Penguin test infrastructure is organized into a layered architecture that separates test orchestration, execution, and validation. Tests are defined as Python scripts that invoke the Penguin system with specific configurations and validate the results against expected outcomes.

### Test Organization Structure

The testing system is organized into distinct test suites located in `tests/unit_tests/`:

| Test Suite | Purpose | Architecture Coverage | Validation Strategy |
|------------|---------|----------------------|---------------------|
| `basic_target/` | Minimal functionality validation | Single architecture per run | Basic boot and execution checks |
| `test_target/` | Comprehensive multi-kernel testing | All available kernels per architecture | Full health metrics, coverage, and output validation |

Tests are executed through Python scripts (`test.py`) that:
1. Generate or load test configurations [tests/unit_tests/test_target/test.py:79-100]()
2. Invoke Penguin through the Docker wrapper [tests/unit_tests/test_target/test.py:23-36]()
3. Collect execution artifacts (logs, coverage, health metrics) [pyplugins/testing/verifier.py:182-191]()
4. Validate results against expected criteria [pyplugins/testing/verifier.py:192-200]()
5. Generate JUnit XML reports for CI/CD integration [pyplugins/testing/verifier.py:8-10]()

**Sources:** [tests/unit_tests/test_target/test.py:1-160](), [pyplugins/testing/verifier.py:1-200]()

---

## CI/CD Test Execution Pipeline

The testing pipeline is triggered on pull requests and validates changes through a multi-stage workflow implemented in GitHub Actions. The pipeline enforces quality gates before allowing code to merge.

### System Flow: CI to Code Execution
The following diagram maps the GitHub Actions workflow stages to the specific Python scripts and parameters used to execute the test suite.

```mermaid
flowchart TB
    subgraph "GitHub Actions (YAML Space)"
        Trigger["PR Triggered"]
        Matrix["Matrix Strategy<br/>arch: 10 types"]
        Build["build_container job"]
    end
    
    subgraph "Python Test Runner (Code Space)"
        BasicPy["tests/unit_tests/basic_target/test.py"]
        TargetPy["tests/unit_tests/test_target/test.py"]
        
        InitCmd["penguin init"]
        RunCmd["penguin run"]
    end

    Trigger --> Build
    Build --> Matrix
    Matrix -->|"executes"| BasicPy
    Matrix -->|"executes"| TargetPy
    
    BasicPy -->|"calls"| InitCmd
    BasicPy -->|"calls"| RunCmd
    TargetPy -->|"calls"| RunCmd
```
**Sources:** [.github/workflows/build.yaml:130-200](), [tests/unit_tests/basic_target/test.py:32-75](), [tests/unit_tests/test_target/test.py:23-41]()

### Pipeline Stages

**1. Change Detection** [.github/workflows/build.yaml:16-38]()

The `changes` job uses `dorny/paths-filter@v3` to determine what needs testing:
- `run_lint`: Set to `true` if any Python files changed
- `run_tests`: Set to `true` if any code outside documentation changed

**2. Linting** [.github/workflows/build.yaml:39-74]()

The `lint` job runs `flake8` for code quality validation. It integrates with `lintly` to post inline PR comments [.github/workflows/build.yaml:60-70]().

**3. Container Build** [.github/workflows/build.yaml:76-128]()

The `build_container` job uses Docker Buildx with BuildKit for efficient caching and tags images with commit SHA [.github/workflows/build.yaml:113-129]().

**4. Matrix Testing** [.github/workflows/build.yaml:130-228]()

The `run_tests` job executes tests across 10 architectures in parallel: `armel`, `mipsel`, `mipseb`, `mips64el`, `mips64eb`, `powerpc64`, `loongarch64`, `aarch64`, `x86_64`, `riscv64` [.github/workflows/build.yaml:136-137]().

---

## Test Script Architecture

Test scripts follow a standardized pattern for configuration, execution, and validation.

### Test Execution Flow

**1. Configuration Loading**
Tests load a `base_config.yaml` and apply architecture-specific and test-specific patches [.tests/unit_tests/test_target/test.py:79-86]().

**2. Penguin Invocation**
Tests invoke the Penguin wrapper script via `subprocess.run` [.tests/unit_tests/test_target/test.py:25-36]().

**3. Artifact Collection**
After execution, tests collect artifacts from the output directory, including `console.log` and the `plugins.db` SQLite database [pyplugins/testing/verifier.py:132-135]().

**Sources:** [tests/unit_tests/test_target/test.py:23-106](), [pyplugins/testing/verifier.py:132-180]()

---

## Basic Target Tests

The `basic_target` test suite provides minimal validation that Penguin can boot and execute on each architecture.

### Basic Test Characteristics
The script `tests/unit_tests/basic_target/test.py` performs a `penguin init` followed by a `penguin run` on an empty filesystem containing only a busybox binary [.tests/unit_tests/basic_target/test.py:78-105]().

| Aspect | Configuration |
|--------|---------------|
| Execution time | ~10 minutes timeout [.github/workflows/build.yaml:195]() |
| Scope | Single kernel per architecture [.tests/unit_tests/basic_target/test.py:108]() |
| Validation | `file_contains` check for "ran" string [tests/unit_tests/basic_target/patch.yaml:11-13]() |

**Sources:** [tests/unit_tests/basic_target/test.py:1-152](), [tests/unit_tests/basic_target/patch.yaml:1-25]()

---

## Comprehensive Target Tests

The `test_target` test suite performs exhaustive validation across multiple kernels for each architecture.

### Multi-Kernel Testing Strategy
The script `tests/unit_tests/test_target/test.py` iterates through a list of kernels (e.g., `4.10`, `6.13`) and architectures, enforcing kernel-architecture compatibility restrictions [.tests/unit_tests/test_target/test.py:107-116]().

**Sources:** [tests/unit_tests/test_target/test.py:107-157]()

---

## Test Plugins and Verification

Validation is handled by specialized plugins, primarily the `Verifier` plugin, which checks for specific conditions after or during execution.

### Verification Logic Mapping
The following diagram bridges the natural language "Conditions" defined in YAML patches to the internal Python methods in the `Verifier` class.

```mermaid
graph LR
    subgraph "YAML Condition (Natural Language)"
        C1["type: file_contains"]
        C2["type: syscall_log_contains"]
        C3["type: yaml_contains"]
    end
    
    subgraph "Verifier Plugin (Code Space)"
        V1["test_file_contains()"]
        V2["test_syscall_log_contains()"]
        V3["test_yaml_contains()"]
        DB["syscall_filter()"]
    end

    C1 --> V1
    C2 --> V2
    C3 --> V3
    V2 --> DB
```
**Sources:** [pyplugins/testing/verifier.py:47-66](), [pyplugins/testing/verifier.py:90-118](), [pyplugins/testing/verifier.py:119-181]()

### Verifier Plugin Capabilities
- **Continuous Evaluation**: Can monitor for success conditions in a background thread and terminate analysis early if all tests pass [pyplugins/testing/verifier.py:32-41]().
- **Syscall Validation**: Queries the `plugins.db` using `pengutils.utils.cli_db.syscall_filter` to verify that specific syscalls (like `sys_write` or `sys_execve`) were called with expected arguments [pyplugins/testing/verifier.py:119-181]().
- **File Validation**: Checks for strings within guest logs or generated artifacts [pyplugins/testing/verifier.py:47-66]().

**Sources:** [pyplugins/testing/verifier.py:17-181](), [tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml:1-24]()

---

## Child Pages

For more granular technical details, refer to the following sub-pages:

- **[Test Architecture and Execution](#7.1)**: Detailed documentation of the test structure, architecture matrix (10 arches), and JUnit reporting.
- **[Test Plugins and Verification](#7.2)**: Deep dive into the `Verifier` plugin, syscall/uprobe/portal test plugins, and specific verification strategies.

---

