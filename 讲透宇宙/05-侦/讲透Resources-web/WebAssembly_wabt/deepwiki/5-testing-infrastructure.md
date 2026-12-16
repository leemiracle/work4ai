<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/wabt · page 5 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/wabt/binary.h](include/wabt/binary.h)
- [test/README.md](test/README.md)
- [test/binary/unrecognized-layer.txt](test/binary/unrecognized-layer.txt)
- [test/binary/unsupported-component.txt](test/binary/unsupported-component.txt)
- [test/find_exe.py](test/find_exe.py)
- [test/gen-spec-js.py](test/gen-spec-js.py)
- [test/gen-wasm.py](test/gen-wasm.py)
- [test/run-roundtrip.py](test/run-roundtrip.py)
- [test/run-tests.py](test/run-tests.py)
- [test/spec/binary-leb128.txt](test/spec/binary-leb128.txt)
- [test/spec/binary.txt](test/spec/binary.txt)
- [test/spec/data.txt](test/spec/data.txt)
- [test/spec/elem.txt](test/spec/elem.txt)
- [test/spec/exception-handling/binary.txt](test/spec/exception-handling/binary.txt)
- [test/spec/extended-const/data.txt](test/spec/extended-const/data.txt)
- [test/spec/extended-const/elem.txt](test/spec/extended-const/elem.txt)
- [test/spec/extended-const/global.txt](test/spec/extended-const/global.txt)
- [test/spec/global.txt](test/spec/global.txt)
- [test/spec/labels.txt](test/spec/labels.txt)
- [test/spec/left-to-right.txt](test/spec/left-to-right.txt)
- [test/spec/memory64/binary.txt](test/spec/memory64/binary.txt)
- [test/spec/multi-memory/binary.txt](test/spec/multi-memory/binary.txt)
- [test/spec/multi-memory/data.txt](test/spec/multi-memory/data.txt)
- [test/spec/relaxed-simd/relaxed_laneselect.txt](test/spec/relaxed-simd/relaxed_laneselect.txt)
- [test/spec/select.txt](test/spec/select.txt)
- [test/spec/switch.txt](test/spec/switch.txt)
- [test/spec/unreachable.txt](test/spec/unreachable.txt)
- [test/spec/unreached-valid.txt](test/spec/unreached-valid.txt)
- [test/update-spec-tests.py](test/update-spec-tests.py)
- [test/utils.py](test/utils.py)
- [test/wasm2c/spec/elem.txt](test/wasm2c/spec/elem.txt)
- [test/wasm2c/spec/extended-const/elem.txt](test/wasm2c/spec/extended-const/elem.txt)

</details>



This document describes the testing infrastructure used in the WebAssembly Binary Toolkit (WABT). It covers how tests are organized, executed, and how to create new tests. The testing framework is designed to be flexible, supporting various test types including tool tests, specification tests, roundtrip tests, and interpreter tests.

## Overview

The WABT testing system uses a custom Python-based test runner that executes test cases defined in text files. Each test file specifies the tool to run, input data, and expected outputs. The system supports a wide range of test types and can run tests in parallel for better performance.

```mermaid
flowchart TB
    subgraph "Test System Components"
        TestRunner["Test Runner\n(run-tests.py)"]
        TestFiles["Test Files\n(.txt Format)"]
        TestUtils["Test Utilities\n(utils.py)"]
        FindExe["Executable Finder\n(find_exe.py)"]
        GenWasm["WASM Generator\n(gen-wasm.py)"]
        UpdateSpec["Spec Test Updater\n(update-spec-tests.py)"]
    end

    subgraph "WABT Tools"
        Wat2Wasm["wat2wasm"]
        Wasm2Wat["wasm2wat"]
        WasmInterp["wasm-interp"]
        WasmObjdump["wasm-objdump"]
        SpectestInterp["spectest-interp"]
        OtherTools["Other Tools"]
    end

    TestFiles --> TestRunner
    TestUtils --> TestRunner
    FindExe --> TestRunner
    TestRunner --> WABT["WABT Tools Execution"]
    
    WABT --> Wat2Wasm
    WABT --> Wasm2Wat
    WABT --> WasmInterp
    WABT --> WasmObjdump
    WABT --> SpectestInterp
    WABT --> OtherTools
    
    UpdateSpec --> TestFiles
    GenWasm --> TestFiles
```

Sources: [test/run-tests.py:1-1025](), [test/utils.py:1-174](), [test/find_exe.py:1-114](), [test/gen-wasm.py:1-572](), [test/update-spec-tests.py:1-141]()

## Test Organization

### Test File Format

Each test file follows a specific format with directives, input content, and expected outputs:

```
;;; KEY1: VALUE1A VALUE1B...
;;; KEY2: VALUE2A VALUE2B...
(input (to)
  (the executable))
(;; STDOUT ;;;
expected stdout
;;; STDOUT ;;)
(;; STDERR ;;;
expected stderr
;;; STDERR ;;)
```

The directives (lines starting with `;;;`) define how the test should be executed. The most common directives include:

| Directive | Description |
|-----------|-------------|
| `TOOL` | Specifies a predefined tool configuration |
| `RUN` | Specifies the executable to run |
| `ARGS` | Additional arguments to pass to the executable |
| `ARGS{N}` | Arguments for the Nth `RUN` command (zero-based) |
| `STDIN_FILE` | File to use for STDIN instead of the contents of the test file |
| `ERROR` | Expected return code from the executable (defaults to 0) |
| `SLOW` | Marks the test as slow, increasing its timeout |
| `SKIP` | If defined, this test is skipped |

Sources: [test/run-tests.py:42-161](), [test/README.md:82-115]()

### Test Categories

The tests are organized into different categories based on their purpose:

```mermaid
flowchart LR
    subgraph "Test Categories"
        Format["Format Conversion Tests"]
        Analysis["Analysis Tests"]
        Execution["Execution Tests"]
        Transformation["Transformation Tests"]
        SpecTests["WebAssembly Spec Tests"]
    end
    
    Format --> wat2wasm["wat2wasm (Text → Binary)"]
    Format --> wasm2wat["wasm2wat (Binary → Text)"]
    Format --> wast2json["wast2json (Test Format → JSON)"]
    
    Analysis --> objdump["wasm-objdump (Disassembler)"]
    Analysis --> validate["wasm-validate (Validator)"]
    Analysis --> stats["wasm-stats (Statistics)"]
    
    Execution --> interp["wasm-interp (Interpreter)"]
    Execution --> spectest["spectest-interp (Test Runner)"]
    
    Transformation --> wasm2c["wasm2c (Binary → C)"]
    Transformation --> desugar["wat-desugar (Format Text)"]
    Transformation --> decompile["wasm-decompile (Binary → C-like)"]
    
    SpecTests --> CoreSpec["Core WebAssembly Spec"]
    SpecTests --> ProposalSpec["Proposal Tests"]
```

Sources: [test/run-tests.py:42-161](), [test/README.md:159-191]()

### Directory Structure

Tests are placed in subdirectories under the `test/` directory, with each directory containing tests for specific components or features:

| Directory | Description |
|-----------|-------------|
| `binary/` | Tests for binary files that are impossible to generate via wat2wasm |
| `dump/` | Tests for verbose output of wat2wasm and wasm-objdump |
| `interp/` | Tests for the wasm-interp tool |
| `parse/` | Tests for parsing via the wat2wasm tool |
| `roundtrip/` | Tests for roundtripping (text → binary → text) |
| `spec/` | Official WebAssembly specification tests |
| `typecheck/` | Tests for WAT validation |

Sources: [test/README.md:159-191]()

## Test Runner Architecture

The test runner (`run-tests.py`) is the central component of the testing infrastructure. It manages test discovery, execution, and result reporting.

```mermaid
flowchart TD
    Start[Start run-tests.py] --> ParseArgs["Parse Arguments"]
    ParseArgs --> FindTests["Find Test Files\n(FindTestFiles)"]
    FindTests --> GetInfo["Collect Test Info\n(GetAllTestInfo)"]
    GetInfo --> Decision{"Multi-threaded?"}
    
    Decision -- Yes --> MT["Run Multi-threaded\n(RunMultiThreaded)"]
    Decision -- No --> ST["Run Single-threaded\n(RunSingleThreaded)"]
    
    MT --> Results["Process Test Results\n(HandleTestResult)"]
    ST --> Results
    
    Results --> Report["Generate Report"]
    Report --> End[End]
    
    subgraph "Test Execution"
        Execute["Run Test\n(RunTest)"]
        Command["Build Command\n(GetCommand)"]
        Run["Execute Command\n(Command.Run)"]
        Compare["Compare Outputs\n(TestInfo.Diff)"]
        
        Execute --> Command
        Command --> Run
        Run --> Compare
    end
    
    MT --> Execute
    ST --> Execute
```

Sources: [test/run-tests.py:687-999](), [test/run-tests.py:167-366]()

### Key Components

1. **TestInfo Class**: Parses and stores information about a test.
2. **CommandTemplate Class**: Creates commands to be executed.
3. **Command Class**: Executes commands and captures outputs.
4. **RunResult Class**: Stores and compares execution results.
5. **Status Class**: Tracks test execution progress and results.

Sources: [test/run-tests.py:167-337](), [test/run-tests.py:339-366](), [test/run-tests.py:368-452]()

### Command Execution Flow

When a test is executed:

1. The test file is parsed to extract directives and content.
2. A temporary directory is created for test outputs.
3. Commands are constructed based on the test directives.
4. Commands are executed with appropriate timeout handling.
5. Outputs are captured and compared with expected results.
6. Test results are reported (pass, fail, or skip).

Sources: [test/run-tests.py:618-768](), [test/run-tests.py:254-318]()

## Running Tests

### Basic Usage

The test runner can be invoked directly or through make targets:

```
# Run all tests
make test

# Run tests for a specific build configuration
make test-gcc-debug

# Run directly with python
test/run-tests.py
```

You can specify test patterns to run a subset of tests:

```
# Run specific tests matching a pattern
test/run-tests.py interp/binary

# Run with verbose output
test/run-tests.py -v
```

Sources: [test/README.md:12-59](), [test/run-tests.py:896-965]()

### Command-line Options

The test runner supports various command-line options:

| Option | Description |
|--------|-------------|
| `-a, --arg` | Additional arguments to pass to executables |
| `--bindir` | Directory to search for executables |
| `-v, --verbose` | Print more diagnostic messages |
| `-f, --fail-fast` | Exit on first failure |
| `-j, --jobs` | Number of jobs to use (parallel execution) |
| `-t, --timeout` | Per-test timeout in seconds |
| `-r, --rebase` | Rebase test outputs (update expected outputs) |
| `-p, --print-cmd` | Print the commands being run |
| `--no-roundtrip` | Skip roundtrip.py tests |

Sources: [test/run-tests.py:896-965](), [test/README.md:30-59]()

## Creating Tests

### Writing New Test Files

To create a new test:

1. Create a `.txt` file in the appropriate test directory.
2. Add directives using the `;;; KEY: VALUE` syntax.
3. Add the test input content.
4. Add expected stdout/stderr (optional when using rebase).

Example of a simple test:

```
;;; TOOL: wat2wasm
(module
  (func $add (param $a i32) (param $b i32) (result i32)
    local.get $a
    local.get $b
    i32.add)
  (export "add" (func $add))
)
```

Sources: [test/README.md:192-240]()

### Rebasing Tests

If you create a test without expected outputs, or if the expected outputs change, you can use the rebase feature to automatically update them:

```
# Run a test and update expected outputs
test/run-tests.py my-test -r
```

This will run the test and update the expected stdout/stderr in the test file.

Sources: [test/README.md:227-240](), [test/run-tests.py:596-610](), [test/run-tests.py:772-788]()

## Predefined Test Tools

The testing infrastructure includes several predefined tool configurations that set up the appropriate commands and arguments for common testing scenarios.

```mermaid
flowchart TB
    subgraph "Test Tools Configuration"
        TestTools["TOOLS Dictionary"]
        
        subgraph "Binary Processing Tools"
            wat2wasm["wat2wasm"]
            wast2json["wast2json"]
            wat-desugar["wat-desugar"]
        end
        
        subgraph "Analysis Tools"
            run-objdump["run-objdump"]
            run-objdump-spec["run-objdump-spec"]
            run-stats["run-stats"]
        end
        
        subgraph "Execution Tools"
            run-interp["run-interp"]
            run-interp-spec["run-interp-spec"]
            run-interp-wasi["run-interp-wasi"]
        end
        
        subgraph "Roundtrip Tools"
            run-roundtrip["run-roundtrip"]
        end
        
        subgraph "Code Generation Tools"
            run-gen-wasm["run-gen-wasm"]
            run-gen-wasm-interp["run-gen-wasm-interp"]
            run-wasm2c["run-wasm2c"]
            run-spec-wasm2c["run-spec-wasm2c"]
            run-wasm-decompile["run-wasm-decompile"]
        end
    end
    
    TestTools --> Binary["Binary Processing Tools"]
    TestTools --> Analysis["Analysis Tools"]
    TestTools --> Execution["Execution Tools"]
    TestTools --> Roundtrip["Roundtrip Tools"]
    TestTools --> CodeGen["Code Generation Tools"]
    
    Binary --> wat2wasm
    Binary --> wast2json
    Binary --> wat-desugar
    
    Analysis --> run-objdump
    Analysis --> run-objdump-spec
    Analysis --> run-stats
    
    Execution --> run-interp
    Execution --> run-interp-spec
    Execution --> run-interp-wasi
    
    Roundtrip --> run-roundtrip
    
    CodeGen --> run-gen-wasm
    CodeGen --> run-gen-wasm-interp
    CodeGen --> run-wasm2c
    CodeGen --> run-spec-wasm2c
    CodeGen --> run-wasm-decompile
```

Sources: [test/run-tests.py:42-161](), [test/README.md:117-157]()

### Common Tool Configurations

| Tool | Description |
|------|-------------|
| `wat2wasm` | Parse a WAT file and convert it to WASM |
| `wast2json` | Parse a WAST file and convert it to JSON and WASM files |
| `run-roundtrip` | Convert WAT to WASM, then back to WAT, then to WASM again |
| `run-interp` | Run a module in the WASM interpreter |
| `run-interp-spec` | Run spec tests with the interpreter |
| `run-objdump` | Run wasm-objdump on a WASM file |
| `run-wasm2c` | Convert WASM to C source code |
| `run-gen-wasm` | Generate WASM from test description language |

Sources: [test/run-tests.py:42-161](), [test/README.md:117-157]()

## WebAssembly Specification Tests

WABT includes tests from the official WebAssembly specification test suite. These tests validate that WABT tools correctly implement the WebAssembly specification.

### Spec Test Integration

Spec tests are maintained in a separate repository and included as a submodule in WABT. They are automatically processed to work with WABT's testing infrastructure.

The script `update-spec-tests.py` is used to:
1. Find all spec tests in the WebAssembly test suite
2. Create corresponding test files in WABT's `test/spec/` directory
3. Configure each test to use the appropriate WABT tool

Sources: [test/update-spec-tests.py:1-141]()

### Running Spec Tests

Spec tests can be run like any other test:

```
# Run all spec tests
test/run-tests.py spec

# Run a specific spec test
test/run-tests.py spec/binary
```

For proposals that aren't fully implemented in the main branch, older snapshots of the spec tests may be used.

Sources: [test/update-spec-tests.py:86-134](), [test/spec/binary.txt:1-238]()

## Testing Advanced Features

### Testing Binary Generation

For testing complex binary features, the test system includes a specialized tool (`gen-wasm.py`) that can generate binary WASM files from a text description. This is useful for testing edge cases and error handling in the binary format.

```
;;; TOOL: run-gen-wasm
magic
version
section "Type" {
  leb_u32(1)
  function {
    leb_u32(0) ; param count
    leb_u32(1) ; result count
    i32        ; result type
  }
}
```

Sources: [test/gen-wasm.py:1-572]()

### Testing Roundtrip Conversions

Roundtrip tests validate that converting from text to binary and back preserves semantics:

```
;;; TOOL: run-roundtrip
(module
  (func $add (param $a i32) (param $b i32) (result i32)
    local.get $a
    local.get $b
    i32.add)
)
```

The `run-roundtrip.py` script:
1. Converts the input WAT to WASM using `wat2wasm`
2. Converts the WASM back to WAT using `wasm2wat`
3. Converts the new WAT to WASM again
4. Compares the two WASM files to ensure they are identical

Sources: [test/run-roundtrip.py:1-200]()

### Testing Interpreter Features

Interpreter tests verify that WASM code executes correctly using WABT's interpreter:

```
;;; TOOL: run-interp
(module
  (func (export "add") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.add)
)
(;; STDOUT ;;;
add(1, 2) => i32:3
;;; STDOUT ;;)
```

The interpreter tests can verify both successful execution and proper error handling.

Sources: [test/run-tests.py:86-90]()

## Conclusion

WABT's testing infrastructure provides a comprehensive framework for testing all aspects of WebAssembly tools. The flexible test format and various predefined tool configurations make it easy to write tests for different components and features. The system also integrates with the official WebAssembly specification tests to ensure compatibility with the standard.

---

