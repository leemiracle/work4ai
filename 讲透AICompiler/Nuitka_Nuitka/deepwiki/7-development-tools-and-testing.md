<!-- source: DeepWiki mcp.deepwiki.com · repo Nuitka/Nuitka · page 7 Development Tools and Testing · fetched 2026-11-17 -->

# Development Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/check-nuitka-with-codespell](bin/check-nuitka-with-codespell)
- [bin/compare_with_cpython](bin/compare_with_cpython)
- [misc/codespell-ignore.txt](misc/codespell-ignore.txt)
- [nuitka/tools/quality/Git.py](nuitka/tools/quality/Git.py)
- [nuitka/tools/quality/ScanSources.py](nuitka/tools/quality/ScanSources.py)
- [nuitka/tools/quality/codespell/__init__.py](nuitka/tools/quality/codespell/__init__.py)
- [nuitka/tools/quality/codespell/__main__.py](nuitka/tools/quality/codespell/__main__.py)
- [nuitka/tools/quality/pylint/PyLint.py](nuitka/tools/quality/pylint/PyLint.py)
- [nuitka/tools/quality/pylint/__main__.py](nuitka/tools/quality/pylint/__main__.py)
- [nuitka/tools/testing/Common.py](nuitka/tools/testing/Common.py)
- [nuitka/tools/testing/SearchModes.py](nuitka/tools/testing/SearchModes.py)
- [nuitka/tools/testing/compare_with_cpython/__main__.py](nuitka/tools/testing/compare_with_cpython/__main__.py)
- [nuitka/tools/watch/AutoStage.py](nuitka/tools/watch/AutoStage.py)
- [nuitka/tools/watch/GitHub.py](nuitka/tools/watch/GitHub.py)
- [nuitka/tree/TreeHelpers.py](nuitka/tree/TreeHelpers.py)
- [nuitka/utils/CStrings.py](nuitka/utils/CStrings.py)
- [requirements-devel.txt](requirements-devel.txt)
- [requirements.txt](requirements.txt)
- [tests/basics/run_all.py](tests/basics/run_all.py)
- [tests/library/compile_extension_modules.py](tests/library/compile_extension_modules.py)
- [tests/library/compile_python_modules.py](tests/library/compile_python_modules.py)
- [tests/onefile/run_all.py](tests/onefile/run_all.py)
- [tests/optimizations/run_all.py](tests/optimizations/run_all.py)
- [tests/packages/run_all.py](tests/packages/run_all.py)
- [tests/programs/run_all.py](tests/programs/run_all.py)
- [tests/reflected/compile_itself.py](tests/reflected/compile_itself.py)
- [tests/standalone/run_all.py](tests/standalone/run_all.py)
- [tests/syntax/run_all.py](tests/syntax/run_all.py)
- [tests/test-runners/run_all.py](tests/test-runners/run_all.py)

</details>



This page documents Nuitka's development infrastructure, including the testing framework, code quality tools, and CI/CD pipeline. Understanding these systems is essential for contributing to Nuitka development and verifying compilation correctness.

**Related Pages**: For plugin development, see [Plugin Architecture](#3). For the main compilation pipeline, see [Core Compilation Pipeline](#2).

## Testing Framework Architecture

Nuitka's testing framework validates compilation correctness by comparing Nuitka-compiled program output against CPython execution. The framework supports multiple test categories, selective execution modes, and automated verification of standalone packaging.

### Core Testing Infrastructure

The testing infrastructure is centered around `nuitka/tools/testing/Common.py`, which provides shared utilities for all test runners:

**Testing Framework Core Components**

```mermaid
flowchart TB
    subgraph "Common.py Core Functions"
        setup["setup(suite, needs_io_encoding)
        Line 142-186
        Initialize PYTHON env, python_version"]
        
        compareWithCPython["compareWithCPython(dirname, filename, extra_flags)
        Line 458-521
        Main test execution dispatcher"]
        
        createSearchMode["createSearchMode()
        Line 810-914
        Parse CLI options, return SearchMode"]
        
        scanDirectoryForTestCases["scanDirectoryForTestCases(dirname)
        Line 1182-1233
        Find .py files, apply decideFilenameVersionSkip"]
    end
    
    subgraph "Test Runners"
        basics["tests/basics/run_all.py
        Basic functionality tests"]
        standalone["tests/standalone/run_all.py
        Standalone packaging tests"]
        programs["tests/programs/run_all.py
        Multi-module programs"]
        onefile["tests/onefile/run_all.py
        Single-file executables"]
        optimizations["tests/optimizations/run_all.py
        XML-based optimization verification"]
        reflected["tests/reflected/compile_itself.py
        Self-compilation passes"]
    end
    
    subgraph "Output Comparison"
        compareTool["bin/compare_with_cpython
        Subprocess execution"]
        mainModule["nuitka.tools.testing.compare_with_cpython.__main__
        main() function line 181-875"]
        getCPythonResults["getCPythonResults()
        Line 116-178 with caching"]
        compareOutput["compareOutput()
        stdout/stderr/exit_code validation"]
    end
    
    basics --> setup
    standalone --> setup
    programs --> setup
    onefile --> setup
    
    basics --> scanDirectoryForTestCases
    standalone --> scanDirectoryForTestCases
    
    basics --> createSearchMode
    standalone --> createSearchMode
    
    compareWithCPython --> compareTool
    compareTool --> mainModule
    mainModule --> getCPythonResults
    mainModule --> compareOutput
    
    reflected --> setup
    optimizations --> setup
```

Sources: [nuitka/tools/testing/Common.py:142-186](), [nuitka/tools/testing/Common.py:458-521](), [nuitka/tools/testing/Common.py:810-914](), [nuitka/tools/testing/Common.py:1182-1233](), [bin/compare_with_cpython:1-38](), [nuitka/tools/testing/compare_with_cpython/__main__.py:181-875](), [tests/basics/run_all.py:1-125](), [tests/standalone/run_all.py:1-317](), [tests/reflected/compile_itself.py:1-535]()

### Test Categories

Each test category validates a specific aspect of Nuitka compilation:

| Test Suite | Entry Point | Purpose | Extra Flags | Key Validation |
|------------|-------------|---------|-------------|----------------|
| **Basics** | `tests/basics/run_all.py` | Core Python features | `--nofollow-imports`, `--file-reference-choice=original` | Output comparison |
| **Standalone** | `tests/standalone/run_all.py` | Standalone mode packaging | `--mode=standalone` (via project options) | `checkLoadedFileAccesses()` runtime tracing |
| **Programs** | `tests/programs/run_all.py` | Multi-module programs | `--follow-imports`, `two_step_execution` | Module recursion |
| **Packages** | `tests/packages/run_all.py` | Package compilation | `--mode=module`, `two_step_execution` | Package structure |
| **Onefile** | `tests/onefile/run_all.py` | Single-file executables | `--mode=onefile` (via project options) | File access validation |
| **Syntax** | `tests/syntax/run_all.py` | Syntax error handling | `expect_failure`, `syntax_errors` | Error message matching |
| **Optimizations** | `tests/optimizations/run_all.py` | Constant folding | `--xml`, `--generate-c-only` | XML tree analysis with `checkSequence()` |
| **Reflection** | `tests/reflected/compile_itself.py` | Self-compilation | Multi-pass with `diffRecursive()` | Build output consistency |
| **Library Modules** | `tests/library/compile_python_modules.py` | Standard library .py files | `--mode=module`, `--nofollow-imports` | Compilation success |
| **Library Extensions** | `tests/library/compile_extension_modules.py` | Extension modules (.so/.pyd) | `--mode=standalone` | Runtime execution |

### Output Comparison System

The `compare_with_cpython` tool executes test programs with both CPython and Nuitka, then validates that outputs match:

**compare_with_cpython Execution Flow**

```mermaid
flowchart LR
    subgraph "main() in __main__.py"
        parseArgs["Parse arguments
        Line 184-289
        filename, flags, modes"]
        
        setupEnv["Setup environment
        Line 328-334
        PYTHONHASHSEED=0"]
        
        buildCommands["Build commands
        Line 385-610
        cpython_cmd, nuitka_cmd1, nuitka_cmd2"]
    end
    
    subgraph "CPython Execution"
        getCPythonResults["getCPythonResults()
        Line 116-178"]
        
        cpythonCache["CPython cache
        getTestingCPythonOutputsCacheDir()
        MD5 hash-based caching"]
        
        cpythonProcess["createProcess(cpython_cmd)
        Execute with PYTHONPATH"]
    end
    
    subgraph "Nuitka Execution"
        twoStepCheck{{"two_step_execution?"}}
        
        compileStep["nuitka_cmd1
        Compile to binary"]
        
        executeStep["nuitka_cmd2
        Run compiled binary"]
        
        oneStepRun["nuitka --run
        Compile and execute"]
    end
    
    subgraph "Comparison"
        compareOutput["compareOutput()
        Compare stdout/stderr/exit_code"]
        
        displayResults["displayOutput()
        Show any differences"]
    end
    
    parseArgs --> setupEnv
    setupEnv --> buildCommands
    
    buildCommands --> getCPythonResults
    getCPythonResults --> cpythonCache
    cpythonCache --> cpythonProcess
    
    buildCommands --> twoStepCheck
    twoStepCheck -->|Yes| compileStep
    compileStep --> executeStep
    twoStepCheck -->|No| oneStepRun
    
    cpythonProcess --> compareOutput
    executeStep --> compareOutput
    oneStepRun --> compareOutput
    
    compareOutput --> displayResults
```

**Key Functions**:
- `main()` [nuitka/tools/testing/compare_with_cpython/__main__.py:181-875](): Parse flags, build commands, execute comparison
- `getCPythonResults()` [nuitka/tools/testing/compare_with_cpython/__main__.py:116-178](): Run CPython with caching
- `compareOutput()` [nuitka/tools/testing/OutputComparison.py](): Validate output matching
- `getTestingCPythonOutputsCacheDir()` [nuitka/tools/testing/Common.py:1173-1180](): Cache directory for CPython outputs

Sources: [nuitka/tools/testing/compare_with_cpython/__main__.py:181-875](), [nuitka/tools/testing/compare_with_cpython/__main__.py:116-178](), [nuitka/tools/testing/Common.py:1173-1180](), [bin/compare_with_cpython:1-38]()

### Core Testing Functions

**Common.py Key Functions**

```mermaid
flowchart TD
    subgraph "Test Environment Setup"
        setup["setup(suite, needs_io_encoding, silent, go_main)
        Line 142-186"]
        
        goMainDir["goMainDir()
        Line 79-84
        cd to test directory"]
        
        parsePythonVersion["_parsePythonVersionOutput(python_binary)
        Line 99-139
        Extract version, arch, vendor"]
    end
    
    subgraph "Test Discovery"
        scanCases["scanDirectoryForTestCases(dirname, template_context)
        Line 1182-1233
        Yield .py files"]
        
        decideSkip["decideFilenameVersionSkip(filename)
        Line 295-389
        Check Python version requirements"]
        
        scanFolders["scanDirectoryForTestCaseFolders(dirname, allow_none)
        Line 1235-1255
        Yield test directories"]
    end
    
    subgraph "Test Execution"
        compareWithCPython["compareWithCPython(dirname, filename, extra_flags, search_mode)
        Line 458-521
        Subprocess to compare_with_cpython"]
        
        checkSucceeds["checkSucceedsWithCPython(filename)
        Line 539-549
        Verify CPython execution"]
        
        executeReferenceChecked["executeReferenceChecked(prefix, names, tests_skipped)
        Line 923-969
        Memory leak detection"]
    end
    
    subgraph "Utilities"
        getTempDir["getTempDir()
        Line 211-236
        tempfile.mkdtemp() with cleanup"]
        
        getTestingCacheDir["getTestingCacheDir()
        Line 1167-1171
        getCacheDir('tests_state')"]
        
        setupCacheHashSalt["setupCacheHashSalt(test_code_path)
        Line 1257-1297
        Git-based cache invalidation"]
    end
    
    setup --> goMainDir
    setup --> parsePythonVersion
    
    scanCases --> decideSkip
    
    compareWithCPython --> getTempDir
    executeReferenceChecked --> getTempDir
```

**Function Reference**:
- `setup()` [nuitka/tools/testing/Common.py:142-186](): Initialize `PYTHON` env var, detect Python version
- `scanDirectoryForTestCases()` [nuitka/tools/testing/Common.py:1182-1233](): Find `.py` test files, apply version filtering
- `compareWithCPython()` [nuitka/tools/testing/Common.py:458-521](): Execute `bin/compare_with_cpython` subprocess
- `decideFilenameVersionSkip()` [nuitka/tools/testing/Common.py:295-389](): Check version suffixes (e.g., `Test27.py`, `Test_2.py`)
- `checkReferenceCount()` [nuitka/tools/testing/Common.py:726-808](): Detect memory leaks via `sys.gettotalrefcount()`

Sources: [nuitka/tools/testing/Common.py:142-186](), [nuitka/tools/testing/Common.py:458-521](), [nuitka/tools/testing/Common.py:1182-1233](), [nuitka/tools/testing/Common.py:295-389](), [nuitka/tools/testing/Common.py:726-808]()

## Test Search and Execution Modes

The testing framework uses `SearchModes` to control test execution patterns, filtering, and resumption capabilities:

### Search Mode System

The `SearchModes` module controls test execution patterns and filtering:

**SearchModes Class Hierarchy**

```mermaid
flowchart TB
    subgraph "SearchModeBase (Line 21-83)"
        baseConsider["consider(dirname, filename)
        Return True to run test"]
        
        baseFinish["finish()
        Cleanup and validation"]
        
        baseAbortOnFinding["abortOnFinding(dirname, filename)
        Check may_fail list"]
        
        baseMatch["_match(dirname, filename, candidate)
        Line 47-71
        Pattern matching logic"]
    end
    
    subgraph "Concrete Modes"
        immediate["SearchModeImmediate
        Line 85-86
        Run all tests"]
        
        byPattern["SearchModeByPattern(start_at)
        Line 89-109
        Start from pattern, run rest"]
        
        resume["SearchModeResume(tests_path, skip)
        Line 111-165
        Resume from cached position"]
        
        coverage["SearchModeCoverage(start_at)
        Line 167-173
        Add 'coverage' extra flag"]
        
        only["SearchModeOnly(start_at)
        Line 175-193
        Run single test only"]
    end
    
    subgraph "createSearchMode() - Line 810-914"
        parseOptions["OptionParser
        --pattern, --all, --jobs, --debug, --commands"]
        
        determineMode["Determine mode from positional_args[0]
        search/resume/skip/only/coverage"]
        
        returnMode["Return SearchMode instance"]
    end
    
    baseConsider --> baseMatch
    
    immediate -.inherits.-> baseConsider
    byPattern -.inherits.-> baseConsider
    resume -.inherits.-> baseConsider
    coverage -.inherits.-> byPattern
    only -.inherits.-> byPattern
    
    parseOptions --> determineMode
    determineMode --> returnMode
```

Sources: [nuitka/tools/testing/SearchModes.py:21-194](), [nuitka/tools/testing/Common.py:810-914]()

### Search Mode Configuration Table

| Search Mode | Command Line | Implementation | Use Case |
|-------------|-------------|----------------|----------|
| **Immediate** | `search` (default) | `SearchModeImmediate` | Run all tests without filtering |
| **Pattern** | `search pattern` or `--pattern=pattern` | `SearchModeByPattern(start_at)` | Run tests matching pattern |
| **Resume** | `resume` | `SearchModeResume(skip=False)` | Continue from last test position |
| **Skip** | `skip` | `SearchModeResume(skip=True)` | Skip to next test after last position |
| **Only** | `only pattern` | `SearchModeOnly(pattern)` | Run only the specified test |
| **Coverage** | `coverage [pattern]` | `SearchModeCoverage(start_at)` | Run with coverage flags |

Sources: [nuitka/tools/testing/SearchModes.py:21-194](), [nuitka/tools/testing/Common.py:810-914]()

**Usage Examples**:

```bash
# Run all tests (default search mode)
python tests/basics/run_all.py

# Start from specific test and continue
python tests/basics/run_all.py search GeneratorTest

# Run only one specific test
python tests/basics/run_all.py only ImportingTest

# Resume from last test that ran
python tests/basics/run_all.py resume

# Skip to next test after last position
python tests/basics/run_all.py skip

# Run with coverage instrumentation
python tests/basics/run_all.py coverage

# Pattern with --all continues after errors
python tests/standalone/run_all.py --all --pattern=PySide

# Increase parallelism
python tests/basics/run_all.py --jobs=8
```

**SearchModeResume Cache Mechanism**:
- Cache file location: `getCacheDir("tests_state")/<md5(tests_path + sys.version).hexdigest()>` [nuitka/tools/testing/SearchModes.py:116-128]()
- Updated after each test: `putTextFileContents(cache_filename, contents=path)` [nuitka/tools/testing/SearchModes.py:149]()
- Deleted on finish: `os.unlink(cache_filename)` [nuitka/tools/testing/SearchModes.py:162]()

Sources: [nuitka/tools/testing/SearchModes.py:111-165](), [nuitka/tools/testing/Common.py:810-914](), [tests/basics/run_all.py:35-105]()

### Runtime Tracing and File Access Validation

Standalone and onefile tests use system tracing tools to verify compiled executables don't access source files:

**Runtime Tracing Flow in Standalone Tests**

```mermaid
flowchart LR
    subgraph "Standalone Test Runner (run_all.py)"
        compileTest["compareWithCPython()
        Line 233-239
        Compile with --mode=standalone"]
        
        parseReport["parseCompilationReport()
        Get binary_filename"]
        
        checkSupport["doesSupportTakingRuntimeTrace()
        Line 262-264"]
    end
    
    subgraph "Runtime Tracing (RuntimeTracing.py)"
        getRuntimeTrace["getRuntimeTraceOfLoadedFiles(command)
        Execute binary with tracing"]
        
        platformCheck{{"Platform?"}}
        
        linuxTrace["Linux: strace -s4096 -e file
        Parse open/openat calls"]
        
        macOSTrace["macOS: dtruss
        Parse open calls"]
        
        windowsSkip["Windows: Not supported
        Return None"]
    end
    
    subgraph "Validation (Common.py)"
        checkAccesses["checkLoadedFileAccesses(loaded_filenames, current_dir)
        Validate file paths"]
        
        allowedPaths["Allowed:
        /lib*, /usr/lib*, /proc, /sys, /dev"]
        
        forbiddenPaths["Forbidden:
        Source paths, /home, /tmp"]
        
        illegalAccesses["Return illegal_accesses list"]
    end
    
    compileTest --> parseReport
    parseReport --> checkSupport
    checkSupport --> getRuntimeTrace
    
    getRuntimeTrace --> platformCheck
    platformCheck --> linuxTrace
    platformCheck --> macOSTrace
    platformCheck --> windowsSkip
    
    linuxTrace --> checkAccesses
    macOSTrace --> checkAccesses
    
    checkAccesses --> allowedPaths
    checkAccesses --> forbiddenPaths
    allowedPaths --> illegalAccesses
    forbiddenPaths --> illegalAccesses
```

**Key Functions**:
- `getRuntimeTraceOfLoadedFiles()` [nuitka/tools/testing/RuntimeTracing.py](): Execute binary with `strace`/`dtruss`
- `checkLoadedFileAccesses()` [nuitka/tools/testing/Common.py](): Validate no source files accessed
- `displayRuntimeTraces()` [nuitka/tools/testing/Common.py:584-604](): Show trace on error

**Validation in run_all.py**:
```python
# tests/standalone/run_all.py:261-287
loaded_filenames = getRuntimeTraceOfLoadedFiles(
    logger=test_logger, command=[binary_filename]
)
illegal_accesses = checkLoadedFileAccesses(
    loaded_filenames=loaded_filenames, current_dir=os.getcwd()
)
if illegal_accesses:
    displayError(None, filename)
    displayRuntimeTraces(test_logger, binary_filename)
    search_mode.onErrorDetected(1)
```

Sources: [tests/standalone/run_all.py:261-287](), [tests/onefile/run_all.py:166-188](), [nuitka/tools/testing/Common.py:584-604]()

## Code Quality Tools

Nuitka uses automated code quality tools to maintain consistency and catch errors.

### PyLint Static Analysis

The PyLint integration provides Python code linting with Nuitka-specific configurations:

**PyLint Execution Flow**

```mermaid
flowchart TB
    subgraph "pylint.__main__.py (Line 35-170)"
        parseArgs["Parse arguments
        --diff, --unpushed, --verbose"]
        
        determineFiles["Determine files to check
        getModifiedPaths() or default targets"]
        
        scanTargets["scanTargets(files, suffixes)
        Filter .py and .scons files"]
    end
    
    subgraph "PyLint.py (Line 149-330)"
        getOptions["getOptions()
        Line 149-208
        Build PyLint option list"]
        
        checkVersion["checkVersion()
        Line 21-44
        Verify pylint installed"]
        
        executePyLint["executePyLint(filenames, show_todo, verbose, one_by_one)
        Line 304-330"]
        
        cleanupOutput["_cleanupPylintOutput(output)
        Line 214-239
        Filter noise from output"]
    end
    
    subgraph "Disabled Checks"
        disabledGlobal["Global disables:
        I0011, I0012, E1103, W0632
        C0123, C0411, C0413
        inconsistent-return-statements
        import-outside-toplevel"]
        
        disabledVersion["Version-specific:
        bad-whitespace (< 2.17)
        unnecessary-lambda-assignment (>= 2.17)"]
    end
    
    parseArgs --> determineFiles
    determineFiles --> scanTargets
    scanTargets --> checkVersion
    checkVersion --> getOptions
    getOptions --> executePyLint
    executePyLint --> cleanupOutput
    
    getOptions --> disabledGlobal
    getOptions --> disabledVersion
```

**PyLint Configuration**:
- Default options: [nuitka/tools/quality/pylint/PyLint.py:154-188]()
- Max line length: 125
- Max args: 11
- Max nested blocks: 10
- Disabled checks: [nuitka/tools/quality/pylint/PyLint.py:47-147]()

**Usage**:
```bash
# Check all code
python -m nuitka.tools.quality.pylint

# Check modified files
python -m nuitka.tools.quality.pylint --diff

# Check unpushed commits
python -m nuitka.tools.quality.pylint --unpushed

# Check specific files
python -m nuitka.tools.quality.pylint nuitka/MainControl.py

# One-by-one for detailed output
python -m nuitka.tools.quality.pylint --one-by-one bin/nuitka
```

Sources: [nuitka/tools/quality/pylint/__main__.py:35-170](), [nuitka/tools/quality/pylint/PyLint.py:21-347]()

### Codespell Spell Checking

Codespell validates spelling in code comments and documentation:

**Codespell Integration**

```mermaid
flowchart LR
    subgraph "codespell.__main__.py (Line 89-154)"
        parseOptions["Parse options
        --verbose, --write"]
        
        resolvePatterns["resolveShellPatternToFilenames()
        Default: bin, nuitka, rpm, misc, tests/*/run_all.py"]
        
        scanFiles["scanTargets()
        Filter .py, .rst, .txt, .md, .c, .h"]
    end
    
    subgraph "runCodespell() (Line 32-86)"
        getCodespellBinary["getExecutablePath('codespell')
        Check Scripts/ on Windows"]
        
        buildCommand["Build command:
        codespell -f -I codespell-ignore.txt"]
        
        callProcess["callProcess(command)
        Execute codespell"]
        
        applyReplacements["Apply custom replacements
        Line 78-84
        organisational, Developer Manual"]
    end
    
    subgraph "Ignore List"
        ignoreFile["misc/codespell-ignore.txt
        Line 1-12
        asend, compiletime, connexion"]
    end
    
    parseOptions --> resolvePatterns
    resolvePatterns --> scanFiles
    scanFiles --> getCodespellBinary
    getCodespellBinary --> buildCommand
    buildCommand --> ignoreFile
    buildCommand --> callProcess
    callProcess --> applyReplacements
```

**Ignored Words**: [misc/codespell-ignore.txt:1-12]()
- `asend` - async generator method
- `compiletime` - Nuitka terminology
- `connexion` - Package name
- `NotIn` - Operator name
- `thirdparty` - isort category

Sources: [nuitka/tools/quality/codespell/__main__.py:32-154](), [misc/codespell-ignore.txt:1-12]()

### Source File Scanning

The `ScanSources.py` module provides file discovery for quality tools:

**File Discovery Functions**

```mermaid
flowchart TD
    subgraph "ScanSources.py"
        scanTargets["scanTargets(positional_args, suffixes, ignore_list)
        Line 64-72
        Process directories and files"]
        
        addFromDirectory["_addFromDirectory(path, suffixes, ignore_list)
        Line 15-61
        Walk directory tree"]
        
        isPythonFile["isPythonFile(filename, effective_filename)
        Line 75-94
        Check extension or shebang"]
    end
    
    subgraph "Filtering Logic"
        defaultIgnore["Default ignore:
        inline_copy, __pycache__
        .build, .dist, .egg-info
        CPython*, venv_*"]
        
        extensionCheck["Extension check:
        .py, .pyw, .scons"]
        
        shebangCheck["Shebang check:
        #!/usr/bin/env python"]
    end
    
    subgraph "Usage by Tools"
        pylintUsage["PyLint: suffixes=('.py', '.scons')"]
        codespellUsage["Codespell: suffixes=('.py', '.rst', '.txt', '.md', '.c', '.h')"]
        autoformatUsage["Autoformat: suffixes based on file type"]
    end
    
    scanTargets --> addFromDirectory
    addFromDirectory --> defaultIgnore
    addFromDirectory --> isPythonFile
    
    isPythonFile --> extensionCheck
    isPythonFile --> shebangCheck
    
    scanTargets --> pylintUsage
    scanTargets --> codespellUsage
    scanTargets --> autoformatUsage
```

**Key Functions**:
- `scanTargets()` [nuitka/tools/quality/ScanSources.py:64-72](): Iterate positional args, delegate to `_addFromDirectory()`
- `_addFromDirectory()` [nuitka/tools/quality/ScanSources.py:15-61](): Walk directory, filter by suffix and ignore patterns
- `isPythonFile()` [nuitka/tools/quality/ScanSources.py:75-94](): Check `.py` extension or Python shebang

Sources: [nuitka/tools/quality/ScanSources.py:1-111]()

### Git Integration

The `Git.py` module provides Git repository operations for quality tools:

**Git Utility Functions**

```mermaid
flowchart LR
    subgraph "Git.py Core Functions"
        getModifiedPaths["getModifiedPaths()
        Line 82-101
        git diff + git diff --cached"]
        
        getUnPushedPaths["getUnPushedPaths()
        Line 125-143
        git diff @{upstream}"]
        
        getCurrentBranchName["getCurrentBranchName()
        Line 113-122
        git branch --show-current"]
        
        getCheckoutFileChangeDesc["getCheckoutFileChangeDesc(staged)
        Line 64-79
        git diff-index with parsing"]
    end
    
    subgraph "Staged Content Operations"
        getFileHashContent["getFileHashContent(object_hash)
        Line 146-147
        git cat-file -p"]
        
        putFileHashContent["putFileHashContent(filename)
        Line 150-160
        git hash-object -w --stdin"]
        
        updateGitFile["updateGitFile(path, orig_hash, new_hash, staged)
        Line 176-230
        Generate and apply patch"]
    end
    
    subgraph "Usage in Tools"
        pylintDiff["PyLint --diff mode
        Check modified files"]
        
        autoformatStaged["Autoformat staged files
        Pre-commit hook integration"]
    end
    
    getModifiedPaths --> pylintDiff
    getCheckoutFileChangeDesc --> autoformatStaged
    putFileHashContent --> autoformatStaged
    updateGitFile --> autoformatStaged
```

**Usage in PyLint**:
```python
# nuitka/tools/quality/pylint/__main__.py:117-130
if options.diff:
    positional_args = [
        filename
        for filename in getModifiedPaths()
        if isPythonFile(filename)
        if not isIgnoredFile(filename)
    ]
```

Sources: [nuitka/tools/quality/Git.py:1-247](), [nuitka/tools/quality/pylint/__main__.py:117-130]()

## Self-Compilation Testing

The reflection test (`tests/reflected/compile_itself.py`) verifies Nuitka can compile itself through multiple passes:

**Self-Compilation Multi-Pass Verification**

```mermaid
flowchart TD
    subgraph "PASS 1: executePASS1() Line 189-305"
        listPackages["PACKAGE_LIST
        Line 59-83
        nuitka, nuitka/nodes, etc."]
        
        compileModules["For each package:
        nuitka --mode=module --nofollow-imports"]
        
        compileRunner["Compile nuitka-runner.py
        to nuitka.exe/nuitka.bin"]
        
        copyDataFiles["Copy data files:
        Backend.scons, templates_c/,
        standard.nuitka-package.config.yml"]
    end
    
    subgraph "PASS 2: executePASS2() Line 384-411"
        useCompiledNuitka["Use nuitka.exe to recompile
        all sources"]
        
        diffRecursive["diffRecursive(module.build, target_dir)
        Line 95-182
        Compare generated .c files"]
        
        verifyIdentical["Verify build outputs identical"]
    end
    
    subgraph "PASS 3: executePASS3() Line 414-456"
        compileStandalone["Compile full standalone:
        --follow-imports
        --include-package=nuitka.plugins.standard"]
        
        generateReport["Generate compilation-report-pass3.xml
        Line 444"]
    end
    
    subgraph "PASS 4: executePASS4() Line 459-470"
        useStandaloneBinary["Use standalone binary
        getCompilationOutputBinary()"]
        
        recompileAgain["compileAndCompareWith()
        Line 308-381
        Recompile all sources"]
        
        finalVerification["Final diffRecursive() check"]
    end
    
    subgraph "PASS 5: executePASS5() Line 473-506"
        compilePackage["Compile entire nuitka package
        --mode=module nuitka/"]
        
        cleanupExtension["Delete nuitka.so/nuitka.pyd"]
    end
    
    listPackages --> compileModules
    compileModules --> compileRunner
    compileRunner --> copyDataFiles
    
    copyDataFiles --> useCompiledNuitka
    useCompiledNuitka --> diffRecursive
    diffRecursive --> verifyIdentical
    
    verifyIdentical --> compileStandalone
    compileStandalone --> generateReport
    
    generateReport --> useStandaloneBinary
    useStandaloneBinary --> recompileAgain
    recompileAgain --> finalVerification
    
    finalVerification --> compilePackage
    compilePackage --> cleanupExtension
```

**Key Validation Function**:
```python
# tests/reflected/compile_itself.py:95-182
def diffRecursive(dir1, dir2):
    """Compare build outputs recursively, ignoring binary files."""
    # Skip: .o, .os, .obj, .dblite, .bin, .const
    # Compare: .c, .h files line-by-line with difflib.unified_diff()
    return has_differences
```

**Package List** [tests/reflected/compile_itself.py:59-83]():
- `nuitka`, `nuitka/nodes`, `nuitka/specs`, `nuitka/tree`
- `nuitka/importing`, `nuitka/build`, `nuitka/freezer`
- `nuitka/code_generation`, `nuitka/optimizations`
- `nuitka/plugins`, `nuitka/plugins/standard`
- Commercial packages excluded if not available

Sources: [tests/reflected/compile_itself.py:189-516](), [tests/reflected/compile_itself.py:95-182](), [tests/reflected/compile_itself.py:59-83]()

## Library Compilation Testing

Two test suites validate standard library compilation:

### Extension Module Testing

`tests/library/compile_extension_modules.py` compiles all `.so`/`.pyd` extension modules:

**Extension Module Compilation Flow**

```mermaid
flowchart TB
    subgraph "Main Entry Point"
        main["main()
        Line 74-229"]
        
        setupTest["setup(suite='extension_modules')
        createSearchMode()"]
        
        compileLibraryTest["compileLibraryTest(search_mode, stage_dir, decide, action)
        From Common.py"]
    end
    
    subgraph "decide() Filter - Line 82-101"
        findExtensions["Find .so and .pyd files
        Skip libpython*.so"]
        
        ignorePackages["Ignore: matplotlib, black, Cython, msgpack, numba
        Line 67-71"]
        
        deduplicate["Deduplicate by first_part
        Track in done set"]
    end
    
    subgraph "action() Compile - Line 106-226"
        generateImporter["Generate importer.py
        Line 130-161
        # nuitka-project: options
        import module_name"]
        
        detectPlugins["Detect plugins:
        PySide2/6, PyQt5/6, or no-qt"]
        
        compileStandalone["nuitka --standalone --run
        --noinclude-default-mode=error"]
        
        validateRuntime["getRuntimeTraceOfLoadedFiles()
        checkLoadedFileAccesses()
        Verify output == b'OK.'"]
    end
    
    setupTest --> compileLibraryTest
    compileLibraryTest --> findExtensions
    findExtensions --> ignorePackages
    ignorePackages --> deduplicate
    
    deduplicate --> generateImporter
    generateImporter --> detectPlugins
    detectPlugins --> compileStandalone
    compileStandalone --> validateRuntime
```

**Plugin Detection Logic** [tests/library/compile_extension_modules.py:131-142]():
```python
plugin_names = set(["pylint-warnings"])
if module_name.hasNamespace("PySide2"):
    plugin_names.add("pyside2")
elif module_name.hasNamespace("PySide6"):
    plugin_names.add("pyside6")
elif module_name.hasNamespace("PyQt5"):
    plugin_names.add("pyqt5")
elif module_name.hasNamespace("PyQt6"):
    plugin_names.add("pyqt6")
else:
    plugin_names.add("no-qt")
```

Sources: [tests/library/compile_extension_modules.py:74-250](), [tests/library/compile_extension_modules.py:131-142]()

### Python Module Testing

`tests/library/compile_python_modules.py` compiles all `.py` standard library modules:

**Python Module Compilation Flow**

```mermaid
flowchart LR
    subgraph "Main Execution"
        setup["setup(suite='python_modules')
        Line 40"]
        
        compileLibraryTest["compileLibraryTest()
        Stage dir based on Python version/arch"]
    end
    
    subgraph "decide() Filter - Line 69-75"
        filterPython["filename.endswith('.py')
        filename.count('.') == 1"]
        
        ignoreList["Ignore:
        __phello__.foo.py
        idnadata, test_spin.py"]
    end
    
    subgraph "action() Compile - Line 78-122"
        determineTarget["Determine target:
        __init__.py -> package name
        module.py -> module name"]
        
        compileModule["nuitka --mode=module
        --output-dir=stage_dir
        --nofollow-imports"]
        
        handleError["On CalledProcessError:
        checkCompilesNotWithCPython()
        Verify CPython also fails"]
        
        cleanup["os.unlink() .so/.pyd file"]
    end
    
    setup --> compileLibraryTest
    compileLibraryTest --> filterPython
    filterPython --> ignoreList
    
    ignoreList --> determineTarget
    determineTarget --> compileModule
    compileModule --> handleError
    compileModule --> cleanup
```

**Late Syntax Errors** [tests/library/compile_python_modules.py:60-66]():
Some files compile with `compileall` but have runtime syntax errors:
- `_identifier.py`, `bench.py`, `_tweedie_compound_poisson.py`, `session.py`

Sources: [tests/library/compile_python_modules.py:40-153](), [tests/library/compile_python_modules.py:60-66]()

## Development Environment Setup

### Required Dependencies

Development dependencies are specified in `requirements-devel.txt`:

| Category | Packages | Minimum Python | Purpose |
|----------|----------|----------------|---------|
| **Performance** | `ordered-set==4.1.0`, `orderedset==2.0.3` | 3.7 / 2.7-3.6 | Speed up Nuitka compilation |
| **Testing** | `subprocess32==3.5.4` | 2.7 | Timeout features for tests |
| **Linting** | `pylint==3.0.3`, `astroid==3.0.2` | 3.9+ | Static analysis |
| **RST Linting** | `restructuredtext-lint==1.4.0`, `Pygments==2.15.1`, `rstcheck==6.2.0` | 3.9+ | Documentation validation |
| **Formatting** | `black==24.10.0`, `isort==5.13.2`, `toml>=0.10.1` | 3.9+ | Code formatting |
| **YAML Tools** | `yamllint==1.28.0`, `ruamel.yaml==0.17.21` | 3.9+ | YAML validation/formatting |
| **Other Format** | `rstfmt==0.0.14`, `mdformat==0.7.16` with plugins | 3.9+ | Documentation formatting |
| **JSON Schema** | `jsonschema==4.6.0`, `deepdiff==8.6.1` | 3.9+ | Configuration validation |
| **Spell Check** | `codespell` | 3.9+ | Spell checking |
| **Documentation** | `doxypypy==0.8.8.6` | 2.7+ | API doc generation |
| **Templates** | `Jinja2==2.11.3` / `3.1.4` | 2.7 / 3.7+ | Code generation |
| **Progress** | `tqdm==4.64.1` / `4.66.4` | <3.7 / 3.7+ | Progress bars |
| **Packaging** | `virtualenv`, `pytest`, `wheel` | Various | Distribution testing |
| **Compression** | `zstandard>=0.15` | 3.5+ | Onefile mode |
| **Plugin Config** | `pyyaml==5.4.1` / `5.3.1` / `6.0.1` | 2.7 / 3.5 / 3.6+ | Plugin system |

Sources: [requirements-devel.txt:1-74](), [requirements.txt:1-46]()

### Installation

```bash
# Clone repository
git clone https://github.com/Nuitka/Nuitka
cd Nuitka

# Install development dependencies
pip install -r requirements-devel.txt

# Install Nuitka in development mode
pip install -e .

# Run tests
python tests/basics/run_all.py
```

### Running Tests

```bash
# All basic tests
python tests/basics/run_all.py

# Specific test category
python tests/standalone/run_all.py
python tests/programs/run_all.py
python tests/onefile/run_all.py

# With search modes
python tests/basics/run_all.py search GeneratorTest
python tests/basics/run_all.py only ImportingTest.py
python tests/basics/run_all.py resume

# Self-compilation verification
python tests/reflected/compile_itself.py

# Library compilation
python tests/library/compile_python_modules.py
python tests/library/compile_extension_modules.py

# Optimization verification
python tests/optimizations/run_all.py
```

### Running Quality Checks

```bash
# PyLint all code
python -m nuitka.tools.quality.pylint

# PyLint modified files only
python -m nuitka.tools.quality.pylint --diff

# Codespell check
python -m nuitka.tools.quality.codespell

# Codespell fix
python -m nuitka.tools.quality.codespell --write
```

Sources: [tests/basics/run_all.py:35-105](), [tests/standalone/run_all.py:116-296](), [nuitka/tools/quality/pylint/__main__.py:35-170](), [nuitka/tools/quality/codespell/__main__.py:89-154]()

## Release Process and Distribution

Nuitka includes comprehensive tooling for managing releases, package distribution, and quality assurance.

### Release Automation Infrastructure

```mermaid
flowchart TD
    subgraph "Release Management Tools"
        MakeRelease["make-release.py
        Main release orchestrator"]
        CheckRelease["check-release.py  
        Pre-release validation"]
        UploadRelease["upload-release.py
        Distribution to PyPI, repositories"]
    end
    
    subgraph "Quality Gates"
        QualityChecks["Quality checks
        PyLint, RestLint, YamlLint"]
        TestSuites["Full test suite execution
        All test categories"]
        DocumentationBuild["Documentation generation
        Sphinx, manual builds"]
    end
    
    subgraph "Package Building"
        SourceDist["Source distribution
        python setup.py sdist"]
        WheelBuild["Wheel building
        Multiple platforms"]
        DebianPackaging["Debian package
        debian/ directory"]
        RPMPackaging["RPM package  
        rpm/ specifications"]
    end
    
    subgraph "Distribution Targets"
        PyPIUpload["PyPI upload
        twine upload"]
        GitHubRelease["GitHub release
        Tag and assets"]
        RepositoryUpload["Linux repository upload
        apt, yum repositories"]
    end
    
    MakeRelease --> QualityChecks
    QualityChecks --> TestSuites
    TestSuites --> DocumentationBuild
    DocumentationBuild --> SourceDist
    SourceDist --> WheelBuild
    WheelBuild --> DebianPackaging
    DebianPackaging --> RPMPackaging
    
    CheckRelease --> QualityChecks
    UploadRelease --> PyPIUpload
    UploadRelease --> GitHubRelease  
    UploadRelease --> RepositoryUpload
```

### Development Environment Setup

#### Required Development Dependencies

| Category | Packages | Purpose | Used By |
|----------|----------|---------|---------|
| **Code Quality** | `pylint`, `black`, `isort`, `codespell` | Static analysis and formatting | Quality tools, CI |
| **Documentation** | `sphinx`, `mdformat`, `rstfmt` | Documentation generation | Release process |
| **Testing** | `pytest`, `lxml` | Test execution and XML parsing | Test suites |
| **Performance** | `ordered-set`, `tqdm` | Optimization and progress display | Core compilation |
| **Packaging** | `zstandard`, `wheel` | Compression and distribution | Onefile mode, releases |
| **Template Rendering** | `Jinja2` | Code generation templates | C code generation |

Sources: [requirements-devel.txt:1-75](), [requirements.txt:1-47]()

#### Test Execution Commands

```bash
# Run all test suites
python -m nuitka.tools.testing.run_nuitka_tests

# Run specific test categories  
python tests/basics/run_all.py search pattern
python tests/standalone/run_all.py coverage
python tests/programs/run_all.py only specific_test
python tests/reflected/compile_itself.py

# Search mode examples
python tests/basics/run_all.py search --pattern=Generator
python tests/standalone/run_all.py resume  
python tests/optimizations/run_all.py coverage
```

Sources: [tests/basics/run_all.py:35-105](), [tests/standalone/run_all.py:116-296](), [tests/reflected/compile_itself.py:508-516]()

## Optimization Tests

Nuitka includes specific tests to verify that code optimizations are working correctly:

```mermaid
flowchart TD
    subgraph "Optimization Tests"
        OM["Optimization Modules"] --> XML["XML Tree Generation"]
        XML --> CT["Constant Tracking"]
        XML --> VAROPT["Variable Optimization"]
        XML --> SF["Static Function Calls"]
        CT --> VERIFY["Verification"]
    end
    
    OM --> EXP["Expected Optimizations"]
    VERIFY -->|compare with| EXP
```

Sources: [tests/optimizations/run_all.py:1-274]()

## Pylint Warnings Plugin

Nuitka includes a plugin for managing pylint warnings in the codebase:

```mermaid
flowchart LR
    subgraph "PyLint Warnings System"
        PYF["Python Files"] --> PL["PyLint Execution"]
        PL --> PWP["Pylint-Warnings Plugin"]
        PWP --> WR["Warnings Report"]
    end
    
    subgraph "Warning Categories"
        DC["Deprecated Constructs"]
        UF["Undefined Functions"]
        UV["Unused Variables"]
        IS["Import Style Issues"]
    end
    
    PWP --> DC
    PWP --> UF
    PWP --> UV
    PWP --> IS
```

Sources: [nuitka/tools/quality/pylint/PyLint.py:46-206]()

## Testing Performance Tools

The testing framework includes tools to measure performance:

```mermaid
flowchart TD
    subgraph "Performance Testing"
        PT["Performance Tests"]
        TM["Timing Measurements"]
        RT["Runtime Tracing"]
    end
    
    PT -->|executes| TM
    PT -->|uses| RT
    
    TM -->|reports| CE["Compilation Efficiency"]
    RT -->|reports| RM["Runtime Memory Usage"]
    RT -->|reports| RF["Runtime File Access"]
```

Sources: [nuitka/tools/testing/Common.py:575-621](), [nuitka/tools/testing/RuntimeTracing.py]()

---

