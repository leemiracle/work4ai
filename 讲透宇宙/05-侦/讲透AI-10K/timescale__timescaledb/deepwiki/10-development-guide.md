<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci_settings.py](.github/ci_settings.py)
- [.github/gh_config_reader.py](.github/gh_config_reader.py)
- [.github/gh_matrix_builder.py](.github/gh_matrix_builder.py)
- [.github/workflows/abi.yaml](.github/workflows/abi.yaml)
- [.github/workflows/coccinelle.yaml](.github/workflows/coccinelle.yaml)
- [.github/workflows/code_style.yaml](.github/workflows/code_style.yaml)
- [.github/workflows/coverity.yaml](.github/workflows/coverity.yaml)
- [.github/workflows/libfuzzer.yaml](.github/workflows/libfuzzer.yaml)
- [.github/workflows/linux-32bit-build-and-test.yaml](.github/workflows/linux-32bit-build-and-test.yaml)
- [.github/workflows/linux-build-and-test.yaml](.github/workflows/linux-build-and-test.yaml)
- [.github/workflows/memory-tests.yaml](.github/workflows/memory-tests.yaml)
- [.github/workflows/pg_upgrade-test.yaml](.github/workflows/pg_upgrade-test.yaml)
- [.github/workflows/sanitizer-build-and-test.yaml](.github/workflows/sanitizer-build-and-test.yaml)
- [.github/workflows/shellcheck.yaml](.github/workflows/shellcheck.yaml)
- [.github/workflows/snapshot-abi.yaml](.github/workflows/snapshot-abi.yaml)
- [.github/workflows/sqlsmith.yaml](.github/workflows/sqlsmith.yaml)
- [.github/workflows/tests-fail-on-old-code.yaml](.github/workflows/tests-fail-on-old-code.yaml)
- [.github/workflows/update-test.yaml](.github/workflows/update-test.yaml)
- [.github/workflows/windows-build-and-test.yaml](.github/workflows/windows-build-and-test.yaml)
- [.unreleased/pr_9610](.unreleased/pr_9610)
- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/build-defs.cmake](src/build-defs.cmake)
- [src/cache.c](src/cache.c)
- [src/cache.h](src/cache.h)
- [src/init.c](src/init.c)
- [tsl/src/CMakeLists.txt](tsl/src/CMakeLists.txt)
- [tsl/src/build-defs.cmake](tsl/src/build-defs.cmake)
- [tsl/test/src/CMakeLists.txt](tsl/test/src/CMakeLists.txt)

</details>





## Purpose and Scope

This guide provides practical instructions for developers contributing to TimescaleDB. It covers setting up your development environment, building the extension, running tests, and understanding the CI/CD pipeline. For architectural concepts, see page 1.1 (Extension Architecture and License Model). For detailed build system documentation, see page 10.1 (Build System and Compilation).

This guide assumes familiarity with C programming, PostgreSQL extension development, and Git workflows.

---

## Development Workflow Overview

The typical development workflow for TimescaleDB involves local development followed by automated CI testing:

**Diagram: Development Workflow**
```mermaid
graph TB
    Setup["Initial Setup"]
    Edit["Edit Source Code"]
    Build["Build Extension"]
    Install["Install Extension"]
    Test["Run Tests Locally"]
    Commit["Git Commit"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    CI["CI/CD Pipeline"]
    Review["Code Review"]
    Merge["Merge"]
    
    Setup --> Edit
    Edit --> Build
    Build -->|Success| Install
    Build -->|Failure| Edit
    Install --> Test
    Test -->|Pass| Commit
    Test -->|Fail| Edit
    Commit --> Push
    Push --> PR
    PR --> CI
    CI -->|Pass| Review
    CI -->|Fail| Edit
    Review -->|Approved| Merge
    Review -->|Changes Requested| Edit
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:1-396](), [CMakeLists.txt:1-727]()

---

## Getting Started

### Prerequisites

Before contributing to TimescaleDB, ensure you have:

**Diagram: Development Environment Setup**
```mermaid
graph LR
    Dev["Development<br/>Machine"]
    PG["PostgreSQL<br/>15/16/17/18"]
    CMake["CMake 3.15+"]
    Compiler["C Compiler<br/>GCC/Clang"]
    Git["Git"]
    Tools["Development Tools<br/>pg_config, make"]
    
    Dev --> PG
    Dev --> CMake
    Dev --> Compiler
    Dev --> Git
    Dev --> Tools
```

| Tool | Purpose | Version | Detection |
|------|---------|---------|-----------|
| PostgreSQL | Target database | 15.10+, 16.6+, 17.2+, 18.0+ | [CMakeLists.txt:78-86]() |
| CMake | Build system | 3.15+ | [CMakeLists.txt:1]() |
| C Compiler | Code compilation | GCC 8+, Clang 14+ | [CMakeLists.txt:205-213]() |
| Git | Version control | Any recent | [CMakeLists.txt:344]() |
| pg_config | PostgreSQL config | From PG install | [CMakeLists.txt:78-86]() |

**Supported Platforms:**
- Linux: Ubuntu 22.04+, Debian, RHEL, CentOS
- macOS: Intel and Apple Silicon
- Windows: Windows Server 2025 (limited support)

**PostgreSQL Version Support:**

Defined in [.github/ci_settings.py:14-28]():
- PostgreSQL 15: 15.10 - 15.17
- PostgreSQL 16: 16.6 - 16.13
- PostgreSQL 17: 17.2 - 17.9
- PostgreSQL 18: 18.0 - 18.3

The build system validates PostgreSQL version at [CMakeLists.txt:372-376]().

**Sources:** [CMakeLists.txt:1-86](), [.github/ci_settings.py:1-32](), [CMakeLists.txt:205-213](), [CMakeLists.txt:372-376]()

### Initial Setup

**1. Clone the repository:**
```bash
git clone https://github.com/timescale/timescaledb.git
cd timescaledb
```

**2. Ensure PostgreSQL is installed and accessible:**
```bash
# Verify pg_config is in PATH
which pg_config
pg_config --version

# Or specify explicitly
export PG_CONFIG=/path/to/pg_config
```

**3. Install development dependencies:**

On Ubuntu/Debian:
```bash
sudo apt-get install cmake gcc make postgresql-server-dev-15
```

On macOS:
```bash
brew install cmake gcc postgresql@15
```

**Sources:** [CMakeLists.txt:64-86]()

---

## Building TimescaleDB

### Quick Build

The simplest way to build TimescaleDB:

```bash
# Configure and build (creates build/ directory)
./bootstrap
make -C build

# Install to PostgreSQL
sudo make -C build install
```

The `bootstrap` script is a wrapper around CMake that configures the build in the `build/` directory. For details, see [Build System and Compilation](#10.1).

**Sources:** [CMakeLists.txt:1-10]()

### Common Build Configurations

**Debug build with assertions:**
```bash
./bootstrap -DCMAKE_BUILD_TYPE=Debug -DASSERTIONS=ON
make -C build
sudo make -C build install
```

**Apache-only build (no TSL features):**
```bash
./bootstrap -DAPACHE_ONLY=ON
make -C build
sudo make -C build install
```

**Build with code coverage:**
```bash
./bootstrap -DCODECOVERAGE=ON
make -C build
make -C build installcheck
make -C build coverage  # Generate HTML report
```

**Build with linting enabled:**
```bash
./bootstrap -DLINTER=ON -DWARNINGS_AS_ERRORS=ON
make -C build
```

**Sources:** [CMakeLists.txt:11-36](), [CMakeLists.txt:154-231](), [CMakeLists.txt:524-571]()

### Build System Overview

**Diagram: Build System Components**
```mermaid
graph TB
    Bootstrap["./bootstrap"]
    CMakeRoot["CMakeLists.txt"]
    VersionCfg["version.config"]
    
    Bootstrap --> CMakeRoot
    CMakeRoot --> VersionCfg
    CMakeRoot --> FindPG["Find PostgreSQL<br/>pg_config"]
    CMakeRoot --> SrcBuild["src/CMakeLists.txt"]
    CMakeRoot --> TSLBuild["tsl/CMakeLists.txt"]
    CMakeRoot --> SQLBuild["sql/CMakeLists.txt"]
    CMakeRoot --> TestBuild["test/CMakeLists.txt"]
    
    FindPG --> Validate["Validate Version<br/>15-18 supported"]
    
    SrcBuild --> CoreSO["timescaledb-VERSION.so"]
    TSLBuild --> TSLSO["timescaledb-tsl-VERSION.so"]
    SQLBuild --> SQLFiles["*.sql, *.control"]
    TestBuild --> TestSched["Test schedules"]
    
    CoreSO --> Install["make install"]
    TSLSO --> Install
    SQLFiles --> Install
```

The build system uses CMake to detect PostgreSQL, validate versions, and compile the extension. Key build options are defined at [CMakeLists.txt:11-36]() and compiler flags at [CMakeLists.txt:233-322]().

For detailed build system documentation, see [Build System and Compilation](#10.1).

**Sources:** [CMakeLists.txt:1-727](), [src/CMakeLists.txt:1-137]()

### Module Initialization

When the extension is loaded, PostgreSQL calls the `_PG_init()` function defined at [src/init.c:94-133](). This function:

1. Validates extension version and server compatibility
2. Initializes internal caches (`_cache_init` at [src/cache.c:100-103](), `_hypertable_cache_init` at [src/hypertable_cache.c:100-103]())
3. Sets up cache invalidation callbacks (`_cache_invalidate_init` at [src/cache_invalidate.c:100-103]())
4. Registers planner and executor hooks (`_planner_init` at [src/planner/planner.c:100-103](), `_executor_init` at [src/executor/executor.c:100-103]())
5. Initializes process utility hooks (`_process_utility_init` at [src/process_utility.c:100-103]())
6. Sets up GUC parameters (`_guc_init` at [src/guc.c:100-103]())
7. Registers cleanup callback (`cleanup_on_pg_proc_exit` at [src/init.c:70-91]())

The TSL module is loaded separately via `ts_post_load_init()` at [src/init.c:136-146]() to avoid parallel worker issues.

For detailed module initialization documentation, see [Module Initialization](#10.2).

**Diagram: Extension Initialization Sequence**
```mermaid
sequenceDiagram
    participant PG as PostgreSQL
    participant Init as _PG_init
    participant Subsys as Subsystems
    participant TSL as TSL Module
    
    PG->>Init: "Load extension"
    Init->>Init: "ts_extension_check_version()"
    Init->>Init: "ts_extension_check_server_version()"
    Init->>Subsys: "_cache_init()"
    Init->>Subsys: "_hypertable_cache_init()"
    Init->>Subsys: "_cache_invalidate_init()"
    Init->>Subsys: "_planner_init()"
    Init->>Subsys: "_process_utility_init()"
    Init->>Subsys: "_guc_init()"
    Init->>Subsys: "_executor_init()"
    Init->>PG: "Register on_proc_exit callback"
    
    Note over Init,TSL: "TSL loaded later via ts_post_load_init()"
    
    PG->>TSL: "Call ts_post_load_init()"
    TSL->>TSL: "ts_license_enable_module_loading()"
```

**Sources:** [src/init.c:94-146](), [src/init.c:70-91]()

---

## Testing

### Test Types

TimescaleDB uses multiple test frameworks to ensure correctness:

| Test Type | Framework | Location | Purpose |
|-----------|-----------|----------|---------|
| SQL Regression | `pg_regress` | `test/sql/`, `tsl/test/sql/` | Functional correctness |
| Isolation | `pg_isolation_regress` | `test/isolation/specs/` | Concurrency behavior |
| TAP | Perl `Test::More` | `test/perl/` | Complex scenarios |
| Update | Shell script | `scripts/test_updates.sh` | Version migrations |

For detailed testing framework documentation, see [Testing Framework](#10.3).

**Sources:** [test/sql/CMakeLists.txt:1-176](), [CMakeLists.txt:500-521](), [CMakeLists.txt:668-700]()

### Running Tests

**Run all regression tests:**
```bash
make -C build installcheck
```

**Run specific tests:**
```bash
make -C build installcheck TESTS="create_hypertable compression"
```

**Run TSL tests:**
```bash
make -C build regresschecklocal-t
```

**Run with ignored tests:**
```bash
make -C build installcheck IGNORES="bgw_launcher telemetry net"
```

**Run update tests:**
```bash
./scripts/test_updates.sh
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:205-215](), [.github/workflows/update-test.yaml:54-63]()

### Test Organization

Tests are organized into parallel groups for efficiency:

**Diagram: Test Execution Organization**
```mermaid
graph TB
    TestSuite["Test Suite"]
    
    Solo["Solo Tests<br/>Run serially first"]
    Parallel["Parallel Tests<br/>Run in groups"]
    
    TestSuite --> Solo
    TestSuite --> Parallel
    
    Solo --> SoloList["alter<br/>bgw_launcher<br/>index<br/>tablespace<br/>telemetry"]
    
    Parallel --> Group1["Group 1<br/>20 tests"]
    Parallel --> Group2["Group 2<br/>20 tests"]
    Parallel --> GroupN["Group N<br/>..."]
```

Solo tests defined at [test/sql/CMakeLists.txt:93-104]() run first to avoid interference. Parallel groups are generated at [test/sql/CMakeLists.txt:166-173]().

**Sources:** [test/sql/CMakeLists.txt:93-104](), [test/sql/CMakeLists.txt:166-173]()

### Understanding Test Failures

When tests fail, check:

**1. Regression diffs:**
```bash
find build -name regression.diffs -exec cat {} \;
```

**2. PostgreSQL logs:**
```bash
cat postmaster.log
cat postmaster.json  # Structured log format
```

**3. Test output:**
```bash
cat build/test/results/*.out
diff -u test/expected/testname.out build/test/results/testname.out
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:235-253]()

---

## CI/CD Pipeline

The CI/CD pipeline runs automatically on pull requests and provides comprehensive testing across platforms and PostgreSQL versions. For detailed CI/CD documentation, see [CI/CD Pipeline](#10.4).

### CI Workflow Overview

**Diagram: CI/CD Pipeline Execution**
```mermaid
graph TB
    PR["Pull Request<br/>or Push"]
    PathFilter["Path Filter<br/>Check changed files"]
    MatrixGen["Matrix Generator<br/>gh_matrix_builder.py"]
    
    PR --> PathFilter
    PathFilter -->|Changed .github/,src/,test/| MatrixGen
    PathFilter -->|No relevant changes| Skip["Skip CI"]
    
    MatrixGen --> Matrix["Test Matrix"]
    
    Matrix --> Linux["Linux Jobs<br/>PG 15-18"]
    Matrix --> Windows["Windows Jobs<br/>PG 15-18"]
    Matrix --> Mac["macOS Jobs<br/>PG 15-18"]
    Matrix --> Special["Special Jobs<br/>32-bit, sanitizer"]
    
    Linux --> BuildTest["Build & Test"]
    Windows --> BuildTest
    Mac --> BuildTest
    Special --> BuildTest
    
    BuildTest --> Artifacts["Collect Artifacts"]
    BuildTest --> Upload["Upload Results"]
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:18-76](), [.github/gh_matrix_builder.py:1-418]()

### Key CI Workflows

| Workflow | File | Purpose |
|----------|------|---------|
| Regression | `linux-build-and-test.yaml` | Main test suite on Linux |
| Windows | `windows-build-and-test.yaml` | Windows platform tests |
| 32-bit | `linux-32bit-build-and-test.yaml` | 32-bit architecture |
| Sanitizer | `sanitizer-build-and-test.yaml` | Memory error detection |
| Update | `update-test.yaml` | Version migration |
| ABI | `abi.yaml` | Binary compatibility |
| SQLsmith | `sqlsmith.yaml` | Fuzz testing |
| Memory Tests | `memory-tests.yaml` | Memory leak detection |
| Code Style | `code_style.yaml` | Code formatting and linting |
| Coccinelle | `coccinelle.yaml` | Semantic patching |

**Sources:** [.github/workflows/linux-build-and-test.yaml:1-397](), [.github/workflows/windows-build-and-test.yaml:1-366](), [.github/workflows/linux-32bit-build-and-test.yaml:1-183](), [.github/workflows/sanitizer-build-and-test.yaml:1-174](), [.github/workflows/update-test.yaml:1-131](), [.github/workflows/abi.yaml:1-140](), [.github/workflows/sqlsmith.yaml:1-174](), [.github/workflows/memory-tests.yaml](), [.github/workflows/code_style.yaml:1-170](), [.github/workflows/coccinelle.yaml]()

### CI Test Matrix

The matrix builder at [.github/gh_matrix_builder.py:45-414]() generates test configurations based on:

**For Pull Requests:**
- PostgreSQL 15.17, 16.13, 17.9, 18.3 (latest versions)
- Debug build type
- Ubuntu 22.04, macOS 15
- Coverage enabled on PG 18

**For Scheduled/Push:**
- All PostgreSQL versions (earliest and latest)
- Debug, Release, and ApacheOnly builds
- Additional platforms and configurations
- PostgreSQL snapshot testing

**Sources:** [.github/gh_matrix_builder.py:45-414](), [.github/ci_settings.py:14-31]()

### Monitoring CI Results

**Check CI status:**
1. View GitHub Actions tab in pull request
2. Click on failed jobs to see logs
3. Download artifacts (regression diffs, coredumps, logs)

**Common CI failures:**
- Regression test differences: Check `regression.diffs` artifact
- Coredumps: Check `Stacktraces` artifact
- Build errors: Check job logs

**Sources:** [.github/workflows/linux-build-and-test.yaml:254-311]()

---

## Code Quality and Formatting

### Code Formatting

TimescaleDB enforces consistent formatting with automated tools:

```bash
# Format all code
make -C build format

# Format C code only
make -C build clang-format

# Format CMake files
make -C build cmake-format

# Format Perl tests
make -C build perltidy
```

| Tool | Language | Configuration | Required Version |
|------|----------|---------------|------------------|
| clang-format | C | `.clang-format` | 14+ |
| cmake-format | CMake | (defaults) | Any |
| perltidy | Perl | `.perltidyrc` | Any |

The formatting targets are defined at [CMakeLists.txt:425-498]().

**Sources:** [CMakeLists.txt:425-498](), [.github/workflows/code_style.yaml:10-108]()

### Static Analysis

**Enable clang-tidy linting:**
```bash
./bootstrap -DLINTER=ON
make -C build
```

Configured at [CMakeLists.txt:524-571]() with checks:
- `clang-diagnostic-*`: Compiler diagnostics
- `clang-analyzer-*`: Static analyzer
- `bugprone-*`: Bug-prone patterns
- `readability-*`: Code readability

**Sources:** [CMakeLists.txt:524-571]()

### Compiler Warnings

Warning flags are configured at [CMakeLists.txt:233-322](). Key settings:

**Strict warnings enabled:**
- `-Wall -Wextra`: Standard sets
- `-Wmissing-prototypes`: Require function declarations
- `-Werror=vla`: Ban variable-length arrays
- `-Wimplicit-fallthrough`: Require fallthrough annotations

**Warnings as errors:** Enabled by default in Debug builds, controlled by `-DWARNINGS_AS_ERRORS`.

**Sources:** [CMakeLists.txt:217-231](), [CMakeLists.txt:233-322]()

---

## Common Development Tasks

### Adding a New Feature

**1. Create a branch:**
```bash
git checkout -b feature/my-feature
```

**2. Implement the feature:**
- Add C code in `src/` (Apache) or `tsl/src/` (TSL)
- Add SQL functions in `sql/` or `tsl/sql/`
- Update catalog schema if needed

**3. Add tests:**
- Create test file in `test/sql/` or `tsl/test/sql/`
- Add expected output in `test/expected/`
- Update test schedule in CMakeLists.txt if adding new test

**4. Build and test:**
```bash
./bootstrap
make -C build
sudo make -C build install
make -C build installcheck
```

**5. Format and lint:**
```bash
make -C build format
```

### Fixing a Bug

**1. Reproduce the issue:**
- Create a minimal test case
- Add to test suite if not covered

**2. Debug:**
```bash
# Build with debug symbols
./bootstrap -DCMAKE_BUILD_TYPE=Debug -DASSERTIONS=ON
make -C build
sudo make -C build install

# Run specific test
make -C build installcheck TESTS="failing_test"

# Use GDB if needed
gdb --args postgres -D /path/to/datadir
```

**3. Fix and verify:**
- Make code changes
- Rebuild and retest
- Ensure all tests pass

### Updating Tests

**When test output changes legitimately:**

```bash
# Run test and capture new output
make -C build installcheck TESTS="test_name"

# Copy new output to expected/
cp build/test/results/test_name.out test/expected/test_name.out

# Commit the updated expected output
git add test/expected/test_name.out
git commit -m "Update test_name expected output"
```

### Working with TSL Features

TSL (Timescale Software License) features are in `tsl/`:

```bash
# Build with TSL (default)
./bootstrap
make -C build

# Build Apache-only (no TSL)
./bootstrap -DAPACHE_ONLY=ON
make -C build
```

The CrossModuleFunctions system at [src/cross_module_fn.c]() dispatches between Apache and TSL implementations. See page 1.1 (Extension Architecture and License Model).

### Debugging Coredumps

**On Linux:**
```bash
# List coredumps
coredumpctl list

# Examine most recent
coredumpctl gdb

# Commands in GDB:
bt full          # Full backtrace
frame N          # Switch to frame
info locals      # Local variables
```

**On macOS:**
```bash
# Coredumps in /cores
ls -l /cores

# Debug with lldb
lldb /path/to/postgres -c /cores/core.PID
```

**Sources:** [.github/workflows/linux-build-and-test.yaml:270-291]()

---

## Best Practices

### Before Submitting a Pull Request

**Pre-submission checklist:**

```bash
# 1. Format code
make -C build format

# 2. Build with warnings as errors
./bootstrap -DWARNINGS_AS_ERRORS=ON
make -C build

# 3. Run full test suite
make -C build installcheck

# 4. Check symbol exports
./build/scripts/export_prefix_check.sh

# 5. Run update tests (if changing catalog/SQL)
./scripts/test_updates.sh
```

**Sources:** [CMakeLists.txt:425-498](), [.github/workflows/linux-build-and-test.yaml:202-203]()

### Code Style Guidelines

**General principles:**
- Follow existing code style in the file
- Use descriptive variable and function names
- Add comments for complex logic
- Avoid variable-length arrays (VLAs)
- Mark intentional switch fallthroughs with `/* fallthrough */`

**Function naming:**
- Public API: `ts_*` prefix
- Internal: `module_*` prefix
- Static functions: no prefix

**Memory management:**
- Use PostgreSQL memory contexts
- Free allocated memory or use appropriate context
- Check for NULL returns from allocation

**Error handling:**
- Use `ereport()` for errors
- Set appropriate error codes (ERRCODE_*)
- Provide helpful error messages

### Testing Best Practices

**Write good tests:**
- Test both success and failure cases
- Use meaningful test names
- Keep tests focused and independent
- Add comments explaining test purpose

**Test organization:**
- Core functionality: `test/sql/`
- TSL features: `tsl/test/sql/`
- Concurrency: `test/isolation/specs/`
- Complex scenarios: `test/perl/`

**Version-specific tests:**
- Use templates (`.sql.in`) for version differences
- Test with all supported PostgreSQL versions locally if possible

### Performance Considerations

**When adding new features:**
- Profile performance impact on large datasets
- Consider impact on query planning time
- Avoid unnecessary catalog lookups
- Use caches where appropriate

**Memory usage:**
- Be mindful of memory context lifetime
- Clean up long-lived allocations
- Test with large datasets

### Documentation

**When adding public APIs:**
- Add SQL function documentation
- Update relevant wiki pages
- Add examples in comments
- Consider user-facing documentation needs

**Internal documentation:**
- Document complex algorithms
- Explain non-obvious design decisions
- Add references to related code

---

## Troubleshooting Common Issues

### Build Failures

**PostgreSQL not found:**
- Ensure `pg_config` is in PATH
- Use `PG_CONFIG=/path/to/pg_config ./bootstrap`

**OpenSSL mismatch:**
- PostgreSQL must be built with `--with-openssl`
- Error at [CMakeLists.txt:604-609]()

**Compiler version mismatch:**
- Build system tries to use same compiler as PostgreSQL
- Logic at [CMakeLists.txt:118-145]()

### Test Failures

**Test output differs from expected:**
- May be due to PostgreSQL version differences
- Check if test has version-specific expected output
- Update test template if needed

**Test database startup fails:**
- Check port conflicts (tests use non-standard ports)
- Check `postmaster.log` for startup errors

**Coredumps:**
- CI automatically captures stack traces
- Locally: `coredumpctl list` and `coredumpctl gdb`

**Sources:** [CMakeLists.txt:570-609](), [.github/workflows/linux-build-and-test.yaml:263-291]()

---

## Summary

Contributing to TimescaleDB involves:

1. **Building**: Use CMake-based build system with PostgreSQL detection
2. **Testing**: Run regression, isolation, and TAP tests via pg_regress
3. **CI/CD**: Automated testing across multiple platforms and PostgreSQL versions
4. **Quality**: Code formatting, linting, and sanitizer testing

The comprehensive CI/CD pipeline ensures code quality and prevents regressions across a wide range of configurations. Local development follows the standard edit-build-test cycle with extensive tooling support for debugging failures.

**Sources:** [CMakeLists.txt:1-724](), [.github/workflows/linux-build-and-test.yaml:1-355](), [.github/gh_matrix_builder.py:1-415]()

---

