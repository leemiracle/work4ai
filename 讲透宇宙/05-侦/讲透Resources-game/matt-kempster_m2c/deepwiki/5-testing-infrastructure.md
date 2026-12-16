<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 5 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [run_tests.py](run_tests.py)

</details>



## Purpose and Scope

This document describes m2c's comprehensive testing infrastructure, which validates the correctness of the decompiler through automated test execution. The testing system includes end-to-end tests comparing decompiled output against expected C code, integration tests with real decompilation projects, and Python unit tests for individual components.

For information about adding new test cases, see [Test Generation](#5.3). For details on CI/CD automation, see [CI/CD Pipeline](#5.4). For test case organization by category, see [End-to-End Tests](#5.2).

---

## Test Orchestration System

The testing infrastructure is orchestrated by [run_tests.py:1-508](), which coordinates test discovery, execution, validation, and reporting across multiple test types.

### Core Data Structures

The system uses two primary data structures to represent test configuration and individual test cases:

**TestOptions Configuration**

[run_tests.py:24-32]() defines `TestOptions`, which controls test execution behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `should_overwrite` | `bool` | Whether to update expected output files |
| `diff_context` | `int` | Lines of context in diff output (default: 3) |
| `filter_re` | `Pattern[str]` | Regex to filter test names |
| `fraction` | `Optional[int]` | Run only every Nth test |
| `parallel` | `Optional[int]` | Number of parallel processes |
| `extra_flags` | `List[str]` | Additional m2c flags to pass |
| `coverage` | `Any` | Coverage tracking object |

**TestCase Structure**

[run_tests.py:35-41]() defines `TestCase`, representing a single test:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Human-readable test identifier |
| `asm_file` | `Path` | Input assembly file path |
| `output_file` | `Path` | Expected output C file path |
| `flags_path` | `Optional[Path]` | Optional per-test flags file |
| `flags` | `List[str]` | Additional command-line flags |

### Test Orchestration Flow

```mermaid
flowchart TD
    Start["run_tests.py main()"]
    
    ParseArgs["Parse Command-Line Arguments<br/>[run_tests.py:368-466]"]
    
    SetupCov["Setup Coverage Tracking<br/>[run_tests.py:469-477]"]
    
    DiscoverE2E["Discover E2E Tests<br/>create_e2e_tests()<br/>[run_tests.py:131-151]"]
    
    DiscoverProject["Discover Project Tests<br/>create_project_tests()<br/>[run_tests.py:207-259]"]
    
    FilterTests["Apply Filters<br/>filter_re, fraction<br/>[run_tests.py:312-316]"]
    
    ExecModel{"Parallel<br/>Execution?"}
    
    ParallelExec["Parallel Execution<br/>multiprocessing.Pool<br/>[run_tests.py:319-325]"]
    
    SerialExec["Serial Execution<br/>Generator<br/>[run_tests.py:327]"]
    
    RunTest["run_test()<br/>[run_tests.py:262-269]"]
    
    Decompile["decompile_and_compare()<br/>[run_tests.py:67-112]"]
    
    Compare["Compare Output<br/>difflib.unified_diff<br/>[run_tests.py:102-111]"]
    
    UnitTests["Run Python Unit Tests<br/>unittest.defaultTestLoader<br/>[run_tests.py:345-357]"]
    
    Report["Report Results<br/>[run_tests.py:329-361]"]
    
    CovReport["Generate Coverage Report<br/>[run_tests.py:496-501]"]
    
    Start --> ParseArgs
    ParseArgs --> SetupCov
    SetupCov --> DiscoverE2E
    DiscoverE2E --> DiscoverProject
    DiscoverProject --> FilterTests
    FilterTests --> ExecModel
    
    ExecModel -->|"parallel > 0"| ParallelExec
    ExecModel -->|"None"| SerialExec
    
    ParallelExec --> RunTest
    SerialExec --> RunTest
    
    RunTest --> Decompile
    Decompile --> Compare
    
    Compare --> Report
    
    Report --> UnitTests
    UnitTests --> CovReport
```

**Test Orchestration Flow Diagram**

Sources: [run_tests.py:1-508]()

### Test Execution Modes

The system supports two execution modes controlled by the `-j/--parallel` flag:

**Serial Execution**: [run_tests.py:327]() uses a generator to execute tests sequentially in the main process. This mode is useful for debugging and produces deterministic output order.

**Parallel Execution**: [run_tests.py:319-325]() uses `multiprocessing.Pool` to execute tests concurrently across multiple processes. The `chunksize=4` parameter optimizes batch processing, and `imap_unordered` allows results to be processed as they complete rather than in submission order.

Sources: [run_tests.py:319-327]()

---

## Test Discovery and Creation

The test orchestration system discovers tests through specialized functions that understand different project structures and assembly file organizations.

### End-to-End Test Discovery

```mermaid
graph TD
    E2EDir["tests/end_to_end/<br/>Directory Structure"]
    
    Glob["Glob Pattern: *.s<br/>[run_tests.py:136]"]
    
    AsmFile["Assembly File<br/>example.s"]
    
    OutputFile["Expected Output<br/>example-out.c<br/>[run_tests.py:137]"]
    
    FlagsFile["Optional Flags<br/>example-flags.txt<br/>[run_tests.py:138]"]
    
    TestCase["TestCase Object<br/>name='e2e:category/example.s'<br/>flags=['--function', 'test']<br/>[run_tests.py:141-148]"]
    
    E2EDir --> Glob
    Glob --> AsmFile
    
    AsmFile --> OutputFile
    AsmFile --> FlagsFile
    
    OutputFile --> TestCase
    FlagsFile --> TestCase
    AsmFile --> TestCase
```

**End-to-End Test Structure Diagram**

The function [run_tests.py:131-151]() `create_e2e_tests()` discovers E2E tests by:

1. Iterating through subdirectories under `tests/end_to_end/`
2. Finding all `.s` assembly files via `glob("*.s")`
3. Deriving the expected output filename as `{stem}-out.c`
4. Checking for optional per-test flags in `{stem}-flags.txt`
5. Creating test names in the format `e2e:{relative_path}`
6. Adding the base flag `--function test` to all E2E tests

The [run_tests.py:51-64]() `get_test_flags()` function handles the flags file format, using `shlex.split()` to parse shell-style arguments and automatically making path-based flags (like `--context` and `--incbin-dir`) relative to the flags file's directory.

Sources: [run_tests.py:131-151](), [run_tests.py:51-64]()

### Project Test Discovery

Project tests integrate m2c with real decompilation projects. The system supports multiple project layouts through specialized discovery functions:

```mermaid
graph TB
    subgraph "Project Type Detection"
        BaseDir["Project Base Directory"]
        
        OoTCheck{"'oot' in path?<br/>[run_tests.py:215]"}
        MMCheck{"'mm' in path?<br/>[run_tests.py:218]"}
        PMCheck{"'papermario' in path?<br/>[run_tests.py:221]"}
        
        BaseDir --> OoTCheck
        OoTCheck -->|No| MMCheck
        MMCheck -->|No| PMCheck
    end
    
    subgraph "Project-Specific Handlers"
        OoTHandler["find_tests_oot()<br/>[run_tests.py:160-175]<br/>Handles .rodata suffixes"]
        
        MMHandler["find_tests_mm()<br/>[run_tests.py:178-189]<br/>Handles .text.s pattern"]
        
        PMHandler["find_tests_splat()<br/>[run_tests.py:192-204]<br/>Handles nonmatchings/ dir"]
        
        BasicHandler["find_tests_basic()<br/>[run_tests.py:154-157]<br/>All .s files"]
        
        OoTCheck -->|Yes| OoTHandler
        MMCheck -->|Yes| MMHandler
        PMCheck -->|Yes| PMHandler
        PMCheck -->|No| BasicHandler
    end
    
    subgraph "Flag Configuration"
        OoTFlags["--target=mips-ido-c<br/>--stack-structs<br/>--unk-underscore<br/>[run_tests.py:217]"]
        
        MMFlags["--target=mips-ido-c<br/>--stack-structs<br/>--unk-underscore<br/>[run_tests.py:220]"]
        
        PMFlags["--target=mips-gcc-c<br/>--stack-structs<br/>--unk-underscore<br/>--pointer-style=left<br/>[run_tests.py:223-228]"]
        
        BasicFlags["--incbin-dir<br/>--stack-structs<br/>--unk-underscore<br/>[run_tests.py:231-236]"]
        
        OoTHandler --> OoTFlags
        MMHandler --> MMFlags
        PMHandler --> PMFlags
        BasicHandler --> BasicFlags
    end
```

**Project Test Discovery System Diagram**

#### Zelda: Ocarina of Time (OoT) Pattern

[run_tests.py:160-175]() `find_tests_oot()` handles the OoT project structure where rodata sections are stored in separate files:

- Searches for all `.s` files recursively in `asm/` directory
- Skips files ending in `.rodata.s` or `.rodata2.s` 
- For each code file, checks for corresponding rodata files in the same directory
- Groups code and rodata files into a single test case list

#### Majora's Mask (MM) Pattern

[run_tests.py:178-189]() `find_tests_mm()` handles the MM project where text and data sections are separated:

- Searches for `.text.s` files in the `asm/` directory tree
- Translates paths from `asm/overlays/` to `data/` or `asm/` to `data/`
- Collects all `.s` files in the corresponding data directory
- Groups text and data files together

#### Paper Mario (Splat) Pattern

[run_tests.py:192-204]() `find_tests_splat()` handles splat-based projects:

- Searches for `.s` files under `asm/nonmatchings/` directory
- Translates paths from `nonmatchings/` to `data/`
- Navigates up one directory level (`parent.parent`) to find data sections
- Collects all data section files

#### Generic (Basic) Pattern

[run_tests.py:154-157]() `find_tests_basic()` provides fallback handling for other project structures, simply finding all `.s` files recursively.

Sources: [run_tests.py:154-204](), [run_tests.py:207-259]()

---

## Test Validation System

The core validation logic compares decompiler output against expected results and reports differences.

### Decompilation and Comparison Process

```mermaid
sequenceDiagram
    participant Orch as "Test Orchestrator"
    participant Validate as "decompile_and_compare()<br/>[run_tests.py:67-112]"
    participant Parse as "m2c.main.parse_flags()"
    participant Decompile as "decompile_and_capture_output()<br/>[run_tests.py:115-128]"
    participant M2C as "m2c.main.run()"
    participant Diff as "difflib.unified_diff"
    
    Orch->>Validate: run_test(TestCase, TestOptions)
    
    Validate->>Validate: Read expected output file<br/>[run_tests.py:77-84]
    
    Note over Validate: Build test flags:<br/>--sanitize-tracebacks --stop-on-error
    
    Validate->>Parse: parse_flags(test_flags)
    Parse-->>Validate: Options object
    
    Validate->>Decompile: decompile_and_capture_output(options)
    
    Decompile->>M2C: contextlib.redirect_stdout()<br/>decompile(options)
    
    alt Decompilation Success
        M2C-->>Decompile: returncode = 0
        Decompile-->>Validate: output text
    else Decompilation Crash
        M2C-->>Decompile: returncode != 0
        Decompile-->>Validate: "CRASHED\n" + traceback
    end
    
    alt Overwrite Mode
        Validate->>Validate: Write output to file<br/>[run_tests.py:96-98]
    end
    
    Validate->>Validate: Compare output<br/>[run_tests.py:100]
    
    alt Output Changed
        Validate->>Diff: unified_diff(original, final)
        Diff-->>Validate: Difference lines
        Validate-->>Orch: (False, diff_output)
    else Output Matches
        Validate-->>Orch: (True, "")
    end
```

**Test Validation Sequence Diagram**

### Output Capture and Path Normalization

[run_tests.py:115-128]() `decompile_and_capture_output()` isolates the decompilation process:

1. Creates an `io.StringIO()` buffer to capture stdout
2. Uses `contextlib.redirect_stdout()` to redirect m2c's output
3. Calls `decompile(options)` from m2c.main
4. Normalizes paths in output by replacing the absolute repository path with `.` [run_tests.py:124]()
5. Returns the captured output or `CRASH_STRING` plus traceback on failure

The path normalization ensures test output is reproducible across different development environments and CI runners.

### Overwrite Mode

When `--overwrite` is specified [run_tests.py:394-398](), the system updates expected output files rather than comparing against them [run_tests.py:96-98](). This mode is essential for:

- Creating initial expected outputs for new tests
- Updating tests after intentional decompiler improvements
- Bulk-updating tests after API changes

The workflow requires manual review of changes before committing updated test files.

Sources: [run_tests.py:67-128]()

---

## Test Result Reporting

The test runner collects and aggregates results across all test types, providing a comprehensive summary.

### Result Aggregation

```mermaid
flowchart LR
    subgraph "Test Execution Results"
        E2EPass["E2E Tests<br/>Passed"]
        E2EFail["E2E Tests<br/>Failed"]
        E2ESkip["E2E Tests<br/>Skipped"]
        
        ProjPass["Project Tests<br/>Passed"]
        ProjFail["Project Tests<br/>Failed"]
        ProjSkip["Project Tests<br/>Skipped"]
        
        UnitPass["Unit Tests<br/>Passed"]
        UnitFail["Unit Tests<br/>Failed/Errors"]
        UnitSkip["Unit Tests<br/>Skipped"]
    end
    
    subgraph "Aggregation Logic"
        PassCount["Total Passed<br/>[run_tests.py:310,335,351]"]
        FailCount["Total Failed<br/>[run_tests.py:310,337,353-354]"]
        SkipCount["Total Skipped<br/>[run_tests.py:316,332,352]"]
    end
    
    subgraph "Output"
        Summary["Test summary:<br/>X passed, Y skipped, Z failed, N total<br/>[run_tests.py:359-361]"]
        
        ExitCode["Exit Code<br/>0 if no failures, 1 otherwise<br/>[run_tests.py:363-365]"]
    end
    
    E2EPass --> PassCount
    ProjPass --> PassCount
    UnitPass --> PassCount
    
    E2EFail --> FailCount
    ProjFail --> FailCount
    UnitFail --> FailCount
    
    E2ESkip --> SkipCount
    ProjSkip --> SkipCount
    UnitSkip --> SkipCount
    
    PassCount --> Summary
    FailCount --> Summary
    SkipCount --> Summary
    
    Summary --> ExitCode
```

**Test Result Aggregation Diagram**

### Test Status Logging

[run_tests.py:329-340]() processes results from each test:

- **PASS** [run_tests.py:333-335](): Test succeeded, increment passed counter
- **FAIL** [run_tests.py:336-338](): Output differs from expected, increment failed counter, log diff
- **SKIP** [run_tests.py:330-332](): Test could not run (e.g., missing output file), increment skipped counter

### Unit Test Integration

[run_tests.py:345-357]() integrates Python's unittest framework:

1. Uses `unittest.defaultTestLoader.discover("tests/unit")` to find unit tests
2. Runs tests with `unittest.TextTestRunner`
3. Captures output to a `StringIO` buffer
4. Aggregates results: `testsRun - failures - errors` counts as passed
5. Logs unit test output only on failure

### Final Summary

[run_tests.py:359-361]() prints a comprehensive summary showing total counts across all test types. The exit code [run_tests.py:363-365]() returns non-zero if any test failed, unless `--overwrite` mode is active (in which case failures are expected).

Sources: [run_tests.py:310-365]()

---

## Command-Line Interface

The test runner provides extensive command-line options for controlling test execution.

### Core Test Control Options

| Option | Type | Purpose | Reference |
|--------|------|---------|-----------|
| `--debug` | flag | Enable debug logging | [run_tests.py:372-373]() |
| `-j, --parallel N` | int | Run N parallel test processes | [run_tests.py:376-382]() |
| `--overwrite` | flag | Update expected output files | [run_tests.py:392-398]() |
| `--filter REGEX` | regex | Run only matching tests | [run_tests.py:401-405]() |
| `-K, --fraction N` | int | Run every Nth test | [run_tests.py:408-413]() |

### Project Integration Options

| Option | Purpose | Reference |
|--------|---------|-----------|
| `--project DIR` | Add decompilation project tests | [run_tests.py:416-426]() |
| `--project-with-context DIR` | Add project tests with ctx.c context file | [run_tests.py:434-444]() |

Projects specified with `--project-with-context` must have a `ctx.c` file in their base directory [run_tests.py:291-297](), which provides type information to the decompiler.

### Coverage Options

| Option | Purpose | Reference |
|--------|---------|-----------|
| `--coverage` | Enable code coverage tracking | [run_tests.py:448-451]() |
| `--coverage-html DIR` | Output HTML coverage report directory | [run_tests.py:454-458]() |
| `--coverage-emit-data` | Write .coverage data file | [run_tests.py:461-464]() |

When coverage is enabled [run_tests.py:469-477](), the system uses the `coverage` library with `include="src/*"` and `branch=True` for comprehensive coverage analysis.

### Extra m2c Flags

Any arguments after `--` are passed directly to m2c [run_tests.py:429-432](), [run_tests.py:482-483](), [run_tests.py:91]():

```bash
./run_tests.py -- --stack-structs --visualize
```

This allows testing specific m2c configurations across all tests.

Sources: [run_tests.py:368-466]()

---

## Code Coverage System

The testing infrastructure integrates with Python's `coverage` library to track which code paths are exercised during testing.

### Coverage Configuration and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: run_tests.py main()
    
    ParseArgs --> CoverageCheck: Check --coverage flag
    
    CoverageCheck --> InitCoverage: If coverage enabled<br/>[run_tests.py:469-477]
    CoverageCheck --> TestExecution: If coverage disabled
    
    InitCoverage --> CreateCoverage: Coverage(include="src/*"<br/>branch=True)
    CreateCoverage --> StartCoverage: cov.start()
    
    StartCoverage --> TestExecution
    
    TestExecution --> ContextSwitch: For each test<br/>[run_tests.py:266-267]
    
    ContextSwitch --> TestExecution: Continue tests
    
    TestExecution --> StopCoverage: All tests complete<br/>[run_tests.py:497]
    
    StopCoverage --> GenerateReport: cov.html_report()<br/>[run_tests.py:498-500]
    
    GenerateReport --> [*]: Exit
```

**Coverage Tracking Lifecycle Diagram**

### Coverage Instrumentation

The coverage system is initialized before test discovery [run_tests.py:469-477]():

```python
cov = Coverage(include="src/*", data_file=coverage_data_file, branch=True)
cov.start()
```

Key configuration:
- **include="src/*"**: Only track coverage for source files, not tests or dependencies
- **branch=True**: Track branch coverage, not just line coverage
- **data_file**: Optional `.coverage` file for persistent coverage data

### Per-Test Context Tracking

[run_tests.py:266-267]() switches coverage context for each test:

```python
if test_options.coverage:
    test_options.coverage.switch_context(test_case.name)
```

This enables the HTML report to show which specific tests exercise each code path [run_tests.py:498-500]():

```python
cov.html_report(
    directory=args.coverage_html, show_contexts=True, skip_empty=True
)
```

The `show_contexts=True` parameter generates detailed HTML showing test-level coverage granularity.

### Deferred Imports for Coverage

[run_tests.py:70-71]() and [run_tests.py:116-117]() defer imports of m2c modules:

```python
# This import is deferred so it can be profiled by the coverage tool
from m2c.main import parse_flags
```

This ensures coverage tracking begins before m2c modules are loaded, capturing module-level code execution.

Sources: [run_tests.py:266-267](), [run_tests.py:469-501](), [run_tests.py:70-71](), [run_tests.py:116-117]()

---

## CI/CD Pipeline

The continuous integration system ensures code quality through automated testing on every push and pull request.

### GitHub Actions Workflow

```mermaid
flowchart TD
    Trigger["GitHub Push/PR<br/>Branch: master"]
    
    Checkout["Checkout Code<br/>actions/checkout@v2<br/>[python-app.yml:14]"]
    
    InstallPoetry["Install Poetry<br/>pipx install poetry<br/>[python-app.yml:15-16]"]
    
    SetupPython["Setup Python 3.8<br/>actions/setup-python@v4<br/>with poetry cache<br/>[python-app.yml:17-21]"]
    
    InstallDeps["Install Dependencies<br/>poetry install --with=dev<br/>[python-app.yml:22-24]"]
    
    RunTests["Run Tests<br/>poetry run ./run_tests.py<br/>[python-app.yml:25-27]"]
    
    TypeCheck["Type Check<br/>poetry run mypy<br/>[python-app.yml:28-30]"]
    
    FormatCheck["Format Check<br/>poetry run black --check .<br/>[python-app.yml:31-33]"]
    
    Success["Build Success"]
    Failure["Build Failure"]
    
    Trigger --> Checkout
    Checkout --> InstallPoetry
    InstallPoetry --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunTests
    
    RunTests -->|Pass| TypeCheck
    RunTests -->|Fail| Failure
    
    TypeCheck -->|Pass| FormatCheck
    TypeCheck -->|Fail| Failure
    
    FormatCheck -->|Pass| Success
    FormatCheck -->|Fail| Failure
```

**CI/CD Pipeline Workflow Diagram**

### Pipeline Stages

The [.github/workflows/python-app.yml:1-34]() workflow defines four validation stages:

**1. Environment Setup** [.github/workflows/python-app.yml:14-24]()
- Checks out repository code
- Installs Poetry package manager via pipx
- Sets up Python 3.8 with Poetry dependency caching
- Installs all dependencies including dev dependencies

**2. Test Execution** [.github/workflows/python-app.yml:25-27]()
- Runs `poetry run ./run_tests.py` without arguments
- Executes all E2E tests, project tests, and unit tests
- Fails the build if any test fails

**3. Type Checking** [.github/workflows/python-app.yml:28-30]()
- Runs `poetry run mypy` to validate type annotations
- Uses mypy configuration from `pyproject.toml` or default settings
- Ensures type safety across the codebase

**4. Code Formatting** [.github/workflows/python-app.yml:31-33]()
- Runs `poetry run black --check .` to verify code formatting
- Uses Black configuration from [pyproject.toml:28-29]()
- Excludes `m2c_pycparser/` directory from formatting checks

### Development Dependencies

[pyproject.toml:22-26]() specifies development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| pre-commit | ^2.20.0 | Git hook framework for automated checks |
| mypy | ^1.8.0 | Static type checker for Python |
| coverage | ^7.2.7 | Code coverage measurement |
| black | 24.4.2 | Python code formatter |

These tools ensure code quality, type safety, and consistent formatting across the codebase.

Sources: [.github/workflows/python-app.yml:1-34](), [pyproject.toml:22-29]()

---

## Performance Optimization

The test infrastructure includes several optimizations to minimize execution time while maintaining comprehensive validation.

### Parallel Execution Architecture

```mermaid
graph TB
    subgraph "Main Process"
        MainProc["Main Process<br/>run_tests.py"]
        Pool["multiprocessing.Pool<br/>processes=N<br/>[run_tests.py:320]"]
        Results["Result Collection<br/>imap_unordered<br/>[run_tests.py:321-324]"]
    end
    
    subgraph "Worker Processes"
        Worker1["Worker 1<br/>run_test()"]
        Worker2["Worker 2<br/>run_test()"]
        Worker3["Worker N<br/>run_test()"]
    end
    
    subgraph "Test Queue"
        Chunk1["Test Chunk 1<br/>chunksize=4"]
        Chunk2["Test Chunk 2<br/>chunksize=4"]
        ChunkN["Test Chunk N<br/>chunksize=4"]
    end
    
    MainProc --> Pool
    Pool --> Worker1
    Pool --> Worker2
    Pool --> Worker3
    
    Chunk1 --> Worker1
    Chunk2 --> Worker2
    ChunkN --> Worker3
    
    Worker1 --> Results
    Worker2 --> Results
    Worker3 --> Results
    
    Results --> MainProc
```

**Parallel Test Execution Architecture Diagram**

### Chunked Work Distribution

[run_tests.py:321-324]() configures parallel execution with optimized batching:

```python
test_iterator = pool.imap_unordered(
    run_test,
    ((t, test_options) for t in test_cases),
    chunksize=4,
)
```

- **chunksize=4**: Sends 4 tests to each worker at once, reducing inter-process communication overhead
- **imap_unordered**: Returns results as they complete rather than in submission order, maximizing throughput
- **Generator input**: Memory-efficient lazy evaluation of test cases

### Test Filtering Strategies

The system provides multiple filtering mechanisms to reduce test execution time during development:

**Regex Filtering** [run_tests.py:312-313]()
```bash
./run_tests.py --filter "e2e:mips"  # Only MIPS E2E tests
./run_tests.py --filter "papermario"  # Only Paper Mario project tests
```

**Fractional Sampling** [run_tests.py:314-315]()
```bash
./run_tests.py -K 10  # Run every 10th test (10% sample)
```

This is useful for quick smoke testing during active development.

### Process Pool Cleanup

[run_tests.py:342-343]() ensures proper cleanup of worker processes:

```python
if test_options.parallel:
    pool.terminate()
```

The `terminate()` call forcefully kills all worker processes, preventing resource leaks or zombie processes that could impact subsequent test runs.

Sources: [run_tests.py:312-325](), [run_tests.py:342-343]()

---

## Integration with Development Workflow

The testing infrastructure integrates seamlessly with typical development workflows through pre-commit hooks and local validation.

### Pre-commit Hook Configuration

The [pyproject.toml:23]() dependency on `pre-commit` enables automated validation before commits. While the repository doesn't include a visible `.pre-commit-config.yaml` in the provided files, the typical workflow would execute:

1. Format code with Black
2. Type-check with mypy
3. Run a subset of fast tests

This catches issues early, before they reach CI.

### Local Development Testing Workflow

Developers typically follow this progression:

**1. Single Test Development**
```bash
./run_tests.py --filter "specific_test_name"  # Test one case
```

**2. Category Validation**
```bash
./run_tests.py --filter "e2e:mips/.*"  # Test MIPS architecture changes
```

**3. Full Validation**
```bash
./run_tests.py -j 8  # Parallel execution before pushing
```

**4. Coverage Analysis**
```bash
./run_tests.py --coverage --coverage-html htmlcov/
# Opens htmlcov/index.html to review coverage
```

### Expected Output Management

When intentionally changing decompiler output:

1. Run tests normally to see failures
2. Review diffs carefully to ensure changes are intentional
3. Run with `--overwrite` to update expected outputs
4. Review git diff of updated test files
5. Commit both code and test changes together

This workflow ensures test updates are explicit and reviewable.

Sources: [pyproject.toml:22-26](), [run_tests.py:368-466]()

---

