<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 7 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.cmake](package.cmake)
- [tests/cs2bug.cpp](tests/cs2bug.cpp)
- [tests/cs2bug.light.out](tests/cs2bug.light.out)
- [tests/cs2bug.light.res](tests/cs2bug.light.res)
- [tests/cs2bug.out](tests/cs2bug.out)
- [tests/cs2bug.res](tests/cs2bug.res)
- [tests/cs2bug.wrap.out](tests/cs2bug.wrap.out)
- [tests/cs2bug.wrap.res](tests/cs2bug.wrap.res)
- [tests/cs2bugMTd.out](tests/cs2bugMTd.out)
- [tests/cs2bugMTd.res](tests/cs2bugMTd.res)
- [tests/reachable.out](tests/reachable.out)
- [tests/reachable.res](tests/reachable.res)
- [tests/runsuite.cmake](tests/runsuite.cmake)
- [tests/runsuite_wrapper.pl](tests/runsuite_wrapper.pl)
- [tests/runtest.cmake](tests/runtest.cmake)

</details>



Dr. Memory employs a comprehensive testing system that validates memory debugging functionality across multiple platforms, build configurations, and execution modes. This infrastructure orchestrates test execution, validates results against expected patterns, and integrates with continuous integration systems to ensure code quality and functionality.

For information about individual test framework mechanics, see [Test Framework](#7.1). For details about complete test suite orchestration, see [Test Suite Orchestration](#7.2). For continuous integration workflows, see [Continuous Integration](#7.4).

## Testing Architecture Overview

The Dr. Memory testing infrastructure operates through a multi-layered architecture that separates individual test execution from suite orchestration and packaging validation.

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        RUNSUITE[runsuite.cmake<br/>"Test Suite Controller"]
        WRAPPER[runsuite_wrapper.pl<br/>"CI Integration Layer"]
        PACKAGE[package.cmake<br/>"Release Testing"]
    end
    
    subgraph "Test Execution Layer"
        RUNTEST[runtest.cmake<br/>"Individual Test Runner"]
        TESTBUILD[testbuild_ex<br/>"Build Configuration"]
    end
    
    subgraph "Test Validation Layer"
        OUTPAT[".out files<br/>Expected stdout/stderr"]
        RESPAT[".res files<br/>Expected results"]
        PATTERNS["Pattern Matching Engine<br/>remove_up_to_and_including_line()"]
    end
    
    subgraph "Test Assets"
        TESTCPP["Test Source Files<br/>cs2bug.cpp, registers.c"]
        SUPPFILES["Suppression Files<br/>Error Filtering"]
        LOGFILES["Log Files<br/>DrMemory output"]
    end
    
    WRAPPER --> RUNSUITE
    RUNSUITE --> TESTBUILD
    TESTBUILD --> RUNTEST
    RUNTEST --> PATTERNS
    PATTERNS --> OUTPAT
    PATTERNS --> RESPAT
    RUNTEST --> TESTCPP
    RUNTEST --> LOGFILES
    RUNSUITE --> PACKAGE
```

**Test Orchestration Layer**
- `runsuite.cmake` coordinates multiple build configurations and test runs
- `runsuite_wrapper.pl` provides CI system integration and result parsing
- `package.cmake` validates packaging and release builds

**Test Execution Layer** 
- `runtest.cmake` executes individual tests with timeout and validation
- `testbuild_ex()` function manages build configuration variants

**Test Validation Layer**
- Pattern matching engine compares actual vs expected output
- Conditional pattern support for platform-specific variations
- Results file analysis for memory error detection validation

Sources: [tests/runsuite.cmake:1-429](), [tests/runtest.cmake:1-725](), [tests/runsuite_wrapper.pl:1-329](), [package.cmake:1-267]()

## Test Execution Framework

The `runtest.cmake` script provides the core test execution framework, handling individual test runs with comprehensive validation and error reporting.

### Test Execution Parameters

The test runner accepts multiple configuration parameters that control test behavior:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `cmd` | Command to execute with space encoding | `drmemory@@-logdir@@/tmp@target.exe` |
| `outpat` | Expected stdout/stderr patterns file | `cs2bug.out` |
| `respat` | Expected results file patterns | `cs2bug.res` |
| `resmark` | Prefix marking results file paths | `Results saved to ` |
| `nudge` | Command for nudge testing | Perl script for process signaling |
| `exit_code` | Expected exit code or "ANY" | `0` or `ANY` |
| `timeout` | Test timeout in seconds | `120` |

### Pattern Matching Engine

The framework implements sophisticated pattern matching to validate test output against expected results:

```mermaid
graph TD
    INPUT[cmd_err<br/>"Test Output"]
    PREPROCESS[["Preprocessing:<br/>- Remove platform paths<br/>- Normalize brackets<br/>- Strip trailing spaces"]]
    CONDITIONAL[["Conditional Processing:<br/>- %if WINDOWS/%if UNIX<br/>- %if X64/%if X32<br/>- Platform version checks"]]
    PATTERNS[["Pattern Matching:<br/>- Sequential line matching<br/>- %ANYLINE alternatives<br/>- %OPTIONAL sections"]]
    VALIDATION[["Validation Functions:<br/>- remove_up_to_and_including_line()<br/>- strip_trailing_newline_regex()"]]
    RESULT[["Test Result:<br/>PASS/FAIL with diagnostics"]]
    
    INPUT --> PREPROCESS
    PREPROCESS --> CONDITIONAL 
    CONDITIONAL --> PATTERNS
    PATTERNS --> VALIDATION
    VALIDATION --> RESULT
```

**Conditional Pattern Support**
- `%if WINDOWS` / `%if UNIX` for platform-specific expectations
- `%if X64` / `%if X32` for architecture-specific patterns  
- `%OPTIONAL` / `%ENDOPTIONAL` for variability across compiler versions
- `%ANYLINE` / `%ENDANYLINE` for alternative acceptable outputs

**Pattern Processing Functions**
- [`remove_up_to_and_including_line()`](tests/runtest.cmake:409-422) ensures ordered pattern matching
- [`strip_trailing_newline_regex()`](tests/runtest.cmake:425-429) normalizes line endings
- Regex character escaping converts literals to safe patterns

Sources: [tests/runtest.cmake:22-51](), [tests/runtest.cmake:324-403](), [tests/runtest.cmake:409-429]()

### Nudge Testing Support

The framework provides specialized support for testing background processes through nudge mechanisms:

```mermaid
sequenceDiagram
    participant T as "Test Runner"
    participant BG as "Background Process" 
    participant N as "Nudge Script"
    participant F as "Output File"
    
    T->>BG: Execute run_app_in_bg
    BG->>F: Write "starting" marker
    T->>T: Wait for startup confirmation
    T->>N: Execute nudge command (twice)
    N->>BG: Send nudge signal
    BG->>F: Write summary output
    T->>T: Wait for completion markers
    T->>BG: Kill process (DRkill.exe/pkill)
    T->>F: Read final output for validation
```

**Nudge Test Process**
- Background process execution via `run_app_in_bg`
- Startup synchronization through output file monitoring
- Dual nudge execution to test accumulation behavior
- Platform-specific process termination (`DRkill.exe` on Windows, `pkill` on Unix)
- Timeout handling with configurable limits (`TIMEOUT_SHORT`, `TIMEOUT_APP`)

Sources: [tests/runtest.cmake:146-297]()

## Build Configuration Matrix

The testing infrastructure validates Dr. Memory across an extensive matrix of build configurations and target platforms:

### Primary Build Configurations

```mermaid
graph TD
    subgraph "Build Types"
        DEBUG["Debug Builds<br/>CMAKE_BUILD_TYPE=Debug"]
        RELEASE["Release Builds<br/>CMAKE_BUILD_TYPE=Release"] 
    end
    
    subgraph "Architectures"
        X86_32["32-bit x86<br/>testbuild_ex(..., OFF, ...)"]
        X86_64["64-bit x86<br/>testbuild_ex(..., ON, ...)"]
    end
    
    subgraph "Tools"
        DRMEMORY["Dr. Memory<br/>TOOL_DR_MEMORY:BOOL=ON"]
        DRHEAPSTAT["Dr. Heapstat<br/>TOOL_DR_HEAPSTAT:BOOL=ON"]
    end
    
    subgraph "Cross-Platform Targets"
        ARM32["ARM Linux<br/>toolchain-arm32.cmake"]
        ANDROID["Android<br/>toolchain-android-gcc.cmake"]
        VMKERNEL["VMkernel<br/>VMKERNEL:BOOL=ON"]
    end
    
    DEBUG --> X86_32
    DEBUG --> X86_64
    RELEASE --> X86_32  
    RELEASE --> X86_64
    
    X86_32 --> DRMEMORY
    X86_32 --> DRHEAPSTAT
    X86_64 --> DRMEMORY
    X86_64 --> DRHEAPSTAT
    
    DRMEMORY --> ARM32
    DRMEMORY --> ANDROID
    DRMEMORY --> VMKERNEL
```

**Standard Configuration Matrix**
- Debug and Release builds for both 32-bit and 64-bit architectures
- Tool-specific builds (Dr. Memory vs Dr. Heapstat) 
- Platform exclusions (Dr. Heapstat not supported on ARM/Mac)

**Cross-Compilation Support**
- ARM Linux cross-compilation using `CMAKE_TOOLCHAIN_FILE`
- Android testing with `adb` device integration
- VMkernel builds for ESXi environments

Sources: [tests/runsuite.cmake:225-305](), [tests/runsuite.cmake:307-393]()

## Pre-Commit Quality Gates

The test suite implements automated source code quality checks as part of the pre-commit validation process:

### Source Code Validation

The `runsuite.cmake` script performs comprehensive source file analysis before executing functional tests:

| Check Type | Pattern | Purpose |
|------------|---------|---------|
| NOTIFY Macro Usage | `NOTIFY[^(\n]*\\([^)]*\\\\n` | Enforce NL macro over `\n` |
| Development Markers | `NOCHECKIN` | Prevent accidental commits |
| Trailing Whitespace | ` \n` | Code formatting consistency |
| Line Endings | `\r\n` via Perl | Prevent DOS line endings |

**File Filtering Logic**
- Excludes `dynamorio/`, `.git/`, `.svn/`, `third_party/` directories
- Skips binary files (`.png`) and temporary files (`~`)
- Processes all source files for consistent formatting

**Error Reporting**
- `FATAL_ERROR` with context for formatting violations
- Detailed pattern matching with surrounding context
- Integration with CI systems for automated enforcement

Sources: [tests/runsuite.cmake:155-212]()

## Cross-Platform Testing Strategy

Dr. Memory's testing infrastructure addresses platform-specific variations through conditional test patterns and CI integration:

### Platform-Specific Test Variations

Test result files use conditional patterns to handle platform differences:

```bash
# Example from cs2bug.res
%if WINDOWS
~~Dr.M~~       9 unique,    12 total invalid heap argument(s)
%endif
%if UNIX  
~~Dr.M~~      11 unique,    12 total invalid heap argument(s)
%endif
```

**Conditional Pattern Types**
- Operating system: `%if WINDOWS`, `%if UNIX`, `%if MACOS`
- Architecture: `%if X64`, `%if X32`
- Compiler variations: `%OPTIONAL` blocks for version-specific behavior
- Build configuration: Debug vs Release pattern differences

### CI Integration and Failure Handling

The `runsuite_wrapper.pl` script provides sophisticated CI integration with platform-specific failure tolerance:

```mermaid
graph TD
    WRAPPER[runsuite_wrapper.pl<br/>"CI Entry Point"]
    PARSE[["Result Parsing:<br/>- Extract test failures<br/>- Count error types<br/>- Identify flaky tests"]]
    IGNORE[["Platform Ignore Lists:<br/>- Windows: cs2bug, winthreads<br/>- Linux: pcache-use, fuzz_threads<br/>- Mac: malloc issues"]]
    REPORT[["Failure Classification:<br/>- Real failures → exit code<br/>- Ignored failures → warnings<br/>- Flaky tests → no impact"]]
    
    WRAPPER --> PARSE
    PARSE --> IGNORE
    IGNORE --> REPORT
```

**Platform-Specific Ignore Lists**
- Windows: Known issues with threading tests, GDI operations
- Linux: Performance cache issues, thread synchronization  
- Mac: Limited platform support with basic test subset

**CI Target Handling**
- Package builds disable test execution to prevent deployment issues
- Travis clang builds skip tests due to known compiler issues
- Flaky test identification through `_FLAKY` suffix convention

Sources: [tests/runsuite_wrapper.pl:172-276](), [tests/cs2bug.res:22-133]()

---

