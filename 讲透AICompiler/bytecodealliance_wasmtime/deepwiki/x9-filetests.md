<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Filetests · fetched 2026-11-17 -->

# Filetests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/src/opts/arithmetic.isle](cranelift/codegen/src/opts/arithmetic.isle)
- [cranelift/codegen/src/opts/bitops.isle](cranelift/codegen/src/opts/bitops.isle)
- [cranelift/codegen/src/opts/cprop.isle](cranelift/codegen/src/opts/cprop.isle)
- [cranelift/codegen/src/opts/extends.isle](cranelift/codegen/src/opts/extends.isle)
- [cranelift/codegen/src/opts/shifts.isle](cranelift/codegen/src/opts/shifts.isle)
- [cranelift/filetests/filetests/egraph/arithmetic-precise.clif](cranelift/filetests/filetests/egraph/arithmetic-precise.clif)
- [cranelift/filetests/filetests/egraph/arithmetic.clif](cranelift/filetests/filetests/egraph/arithmetic.clif)
- [cranelift/filetests/filetests/egraph/bitops.clif](cranelift/filetests/filetests/egraph/bitops.clif)
- [cranelift/filetests/filetests/egraph/cprop-splat.clif](cranelift/filetests/filetests/egraph/cprop-splat.clif)
- [cranelift/filetests/filetests/egraph/cprop.clif](cranelift/filetests/filetests/egraph/cprop.clif)
- [cranelift/filetests/filetests/egraph/extends.clif](cranelift/filetests/filetests/egraph/extends.clif)
- [cranelift/filetests/filetests/egraph/fold-bitops.clif](cranelift/filetests/filetests/egraph/fold-bitops.clif)
- [cranelift/filetests/filetests/egraph/shifts.clif](cranelift/filetests/filetests/egraph/shifts.clif)
- [cranelift/filetests/filetests/egraph/skeleton.clif](cranelift/filetests/filetests/egraph/skeleton.clif)
- [cranelift/filetests/filetests/isa/aarch64/extr.clif](cranelift/filetests/filetests/isa/aarch64/extr.clif)
- [cranelift/filetests/filetests/runtests/arithmetic.clif](cranelift/filetests/filetests/runtests/arithmetic.clif)
- [cranelift/filetests/filetests/runtests/bitops.clif](cranelift/filetests/filetests/runtests/bitops.clif)
- [cranelift/filetests/filetests/runtests/fold-bitops.clif](cranelift/filetests/filetests/runtests/fold-bitops.clif)
- [cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif](cranelift/filetests/filetests/runtests/i128-arithmetic-extends.clif)
- [cranelift/filetests/src/concurrent.rs](cranelift/filetests/src/concurrent.rs)
- [cranelift/filetests/src/function_runner.rs](cranelift/filetests/src/function_runner.rs)
- [cranelift/filetests/src/lib.rs](cranelift/filetests/src/lib.rs)
- [cranelift/filetests/src/runner.rs](cranelift/filetests/src/runner.rs)
- [cranelift/filetests/src/runone.rs](cranelift/filetests/src/runone.rs)
- [cranelift/filetests/src/subtest.rs](cranelift/filetests/src/subtest.rs)
- [cranelift/filetests/src/test_optimize.rs](cranelift/filetests/src/test_optimize.rs)
- [cranelift/filetests/src/test_run.rs](cranelift/filetests/src/test_run.rs)
- [cranelift/filetests/src/test_unwind.rs](cranelift/filetests/src/test_unwind.rs)
- [cranelift/reader/src/error.rs](cranelift/reader/src/error.rs)
- [cranelift/reader/src/isaspec.rs](cranelift/reader/src/isaspec.rs)
- [cranelift/reader/src/lib.rs](cranelift/reader/src/lib.rs)
- [cranelift/reader/src/run_command.rs](cranelift/reader/src/run_command.rs)
- [cranelift/src/cat.rs](cranelift/src/cat.rs)
- [cranelift/src/clif-util.rs](cranelift/src/clif-util.rs)
- [cranelift/src/interpret.rs](cranelift/src/interpret.rs)
- [cranelift/src/print_cfg.rs](cranelift/src/print_cfg.rs)
- [cranelift/src/run.rs](cranelift/src/run.rs)
- [cranelift/src/souper_harvest.rs](cranelift/src/souper_harvest.rs)
- [cranelift/src/utils.rs](cranelift/src/utils.rs)
- [tests/disas/aarch64-extr.wat](tests/disas/aarch64-extr.wat)
- [tests/disas/x64-optimize-vector-types.wat](tests/disas/x64-optimize-vector-types.wat)
- [tests/misc_testsuite/aarch64-extr.wast](tests/misc_testsuite/aarch64-extr.wast)

</details>



## Purpose and Scope

Filetests are Cranelift's primary testing framework, providing a declarative way to test the compiler's intermediate representation (IR), optimizations, instruction lowering, and code generation. This document describes the filetest system architecture, test file format, test commands, and execution model.

For information about fuzzing Cranelift's end-to-end compilation, see [Fuzzing Infrastructure](#5.1). For details about the Cranelift interpreter used in test validation, see [Cranelift Interpreter](#5.2.2). For general Cranelift architecture, see [Cranelift Compiler](#4.1).

---

## Filetest System Architecture

The `cranelift-filetests` crate implements a test driver that parses test files written in a custom format, executes test commands against the Cranelift compiler, and validates the output using filecheck-style pattern matching.

### Architecture Overview

```mermaid
graph TB
    subgraph "Test Input Space"
        TestFile["Test File (.clif)"]
        TestFile --> FunctionDef["ir::Function definitions"]
        TestFile --> Directives["TestCommand directives"]
        TestFile --> Checks["FileCheck patterns"]
    end
    
    subgraph "Code Entity Space (cranelift-filetests)"
        TestRunner["runner::TestRunner"]
        SubTest["subtest::SubTest trait"]
        TestFileCompiler["function_runner::TestFileCompiler"]
        FileUpdate["runone::FileUpdate"]
        
        TestRunner --> SubTest
        SubTest --> TestFileCompiler
    end
    
    subgraph "Execution Flow"
        Parser["reader::parse_test"]
        NewSubTest["filetests::new_subtest"]
        RunTarget["SubTest::run_target"]
        
        Parser --> NewSubTest
        NewSubTest --> RunTarget
    end
    
    subgraph "Validation & Output"
        FileCheck["run_filecheck"]
        JITMod["cranelift_module::Module"]
        Interp["cranelift_interpreter"]
    end
    
    RunTarget --> JITMod
    RunTarget --> Interp
    RunTarget --> FileCheck
```

**Sources:** [cranelift/filetests/src/lib.rs:1-113](), [cranelift/filetests/src/runner.rs:1-50](), [cranelift/filetests/src/subtest.rs:1-60]()

---

## Test File Format

Filetest files use the `.clif` extension and contain Cranelift IR function definitions along with test directives and validation patterns.

### Basic Structure

```clif
test compile
target x86_64

function %example(i32) -> i32 {
block0(v0: i32):
    v1 = iadd_imm v0, 42
    return v1
}

; check: function %example
; check: iadd_imm
```

The file format consists of:

1.  **Test directives** - Lines starting with `test` specify which test commands to run. These are parsed into `TestCommand` objects [cranelift/reader/src/testcommand.rs:1-30]().
2.  **Target specification** - Optional `target` directive sets the compilation target, parsed via `IsaSpec` [cranelift/reader/src/isaspec.rs:1-50]().
3.  **Function definitions** - Cranelift IR functions using the text format, parsed into `ir::Function` [cranelift/reader/src/parser.rs:1-100]().
4.  **FileCheck patterns** - Comments starting with `; check:` or similar prefixes for output validation.

### Test Directives and Commands

The system supports various subtests mapped from strings in the `.clif` file to trait implementations:

| Directive | Command Mapping | Source |
| :--- | :--- | :--- |
| `test alias-analysis`| `test_alias_analysis::subtest` | [cranelift/filetests/src/lib.rs:89]() |
| `test cat` | `test_cat::subtest` | [cranelift/filetests/src/lib.rs:90]() |
| `test compile` | `test_compile::subtest` | [cranelift/filetests/src/lib.rs:91]() |
| `test domtree` | `test_domtree::subtest` | [cranelift/filetests/src/lib.rs:92]() |
| `test inline` | `test_inline::subtest` | [cranelift/filetests/src/lib.rs:93]() |
| `test interpret` | `test_interpret::subtest` | [cranelift/filetests/src/lib.rs:94]() |
| `test optimize` | `test_optimize::subtest` | [cranelift/filetests/src/lib.rs:96]() |
| `test print-cfg` | `test_print_cfg::subtest` | [cranelift/filetests/src/lib.rs:97]() |
| `test run` | `test_run::subtest` | [cranelift/filetests/src/lib.rs:98]() |
| `test safepoint` | `test_safepoint::subtest` | [cranelift/filetests/src/lib.rs:99]() |
| `test unwind` | `test_unwind::subtest` | [cranelift/filetests/src/lib.rs:100]() |
| `test verifier` | `test_verifier::subtest` | [cranelift/filetests/src/lib.rs:101]() |

**Sources:** [cranelift/filetests/src/lib.rs:87-104](), [cranelift/reader/src/lib.rs:1-15]()

---

## Test Command Implementations

### The `run` Command and `TestFileCompiler`

The `run` command compiles CLIF IR for the host machine and executes it natively. It utilizes the `TestFileCompiler` to manage the lifecycle of JIT compilation.

```mermaid
graph TD
    subgraph "function_runner::TestFileCompiler"
        JITModule["cranelift_jit::JITModule"]
        Ctx["cranelift_codegen::Context"]
        DefFuncs["HashMap<UserFuncName, DefinedFunction>"]
    end

    subgraph "Native Execution Flow"
        AddTest["add_testfile()"]
        Compile["compile()"]
        GetTrampoline["get_trampoline()"]
        Call["trampoline.call()"]
    end

    AddTest --> JITModule
    Compile --> JITModule
    GetTrampoline --> DefFuncs
    Call --> NativeCode["Executable Memory"]
```

**Key Functions:**
*   `TestFileCompiler::new`: Initializes a `JITModule` with the host ISA [cranelift/filetests/src/function_runner.rs:100-126]().
*   `TestFileCompiler::add_testfile`: Registers functions from a `TestFile` into the JIT context [cranelift/filetests/src/function_runner.rs:171-180]().
*   `TestFileCompiler::compile`: Finalizes compilation and returns a `CompiledTestFile` [cranelift/filetests/src/function_runner.rs:250-270]().
*   `is_isa_compatible`: Ensures the host can actually run the requested ISA (e.g., checking Pulley support or architecture flags) [cranelift/filetests/src/test_run.rs:51-143]().

**Sources:** [cranelift/filetests/src/function_runner.rs:79-180](), [cranelift/filetests/src/test_run.rs:1-180]()

### The `unwind` Command

The `unwind` command verifies that the generated unwind information (Windows x64 or System V CIE/FDE) matches expected patterns. It uses `gimli` for DWARF emission and internal helpers to dump binary unwind structures to text for FileCheck [cranelift/filetests/src/test_unwind.rs:37-73]().

**Sources:** [cranelift/filetests/src/test_unwind.rs:1-73]()

---

## Test Execution Pipeline

The execution is managed by `TestRunner`, which handles file discovery and parallelization.

1.  **Discovery**: `iterate_files` scans directories for `.clif` files [cranelift/src/utils.rs:28-48]().
2.  **Parsing**: `parse_test` converts file contents into a `TestFile` struct containing functions and commands [cranelift/reader/src/lib.rs:10]().
3.  **Command Setup**: `new_subtest` instantiates the appropriate `SubTest` implementation [cranelift/filetests/src/lib.rs:87]().
4.  **Verification**: Before running a test, the IR is passed through `verify_function` to ensure SSA and type safety [cranelift/filetests/src/runone.rs:102-109]().
5.  **Execution**: `SubTest::run_target` is invoked for each ISA specified in the test file [cranelift/filetests/src/runone.rs:95]().
6.  **Auto-Updating**: The `FileUpdate` utility allows tests to be updated in-place when expectations change (e.g., during development) [cranelift/filetests/src/runone.rs:148-172]().

**Sources:** [cranelift/filetests/src/runone.rs:22-99](), [cranelift/filetests/src/runner.rs:1-50](), [cranelift/src/utils.rs:28-48]()

---

## Integration with clif-util

The `clif-util` tool is the primary CLI interface for interacting with filetests.

### Command Mapping

| CLI Command | Logic Implementation | Source |
| :--- | :--- | :--- |
| `clif-util test` | `cranelift_filetests::run` | [cranelift/src/clif-util.rs:96]() |
| `clif-util run` | `cranelift_src::run::run` | [cranelift/src/clif-util.rs:81]() |
| `clif-util interpret` | `cranelift_src::interpret::run` | [cranelift/src/clif-util.rs:82]() |
| `clif-util compile` | `cranelift_src::compile::run` | [cranelift/src/clif-util.rs:84]() |
| `clif-util pass` | `cranelift_filetests::run_passes` | [cranelift/src/clif-util.rs:105]() |
| `clif-util cat` | `cranelift_src::cat::run` | [cranelift/src/clif-util.rs:80]() |
| `clif-util print-cfg` | `cranelift_src::print_cfg::run` | [cranelift/src/clif-util.rs:83]() |
| `clif-util bugpoint` | `cranelift_src::bugpoint::run` | [cranelift/src/clif-util.rs:85]() |
| `clif-util souper-harvest` | `cranelift_src::souper_harvest::run` | [cranelift/src/clif-util.rs:88]() |

### The `run` subcommand
Unlike `test`, the `run` subcommand specifically looks for `; run` comments in CLIF files to execute functions and verify results via `parse_run_command` [cranelift/reader/src/run_command.rs:1-100]().

**Sources:** [cranelift/src/clif-util.rs:18-117](), [cranelift/src/run.rs:1-126](), [cranelift/reader/src/run_command.rs:1-100]()

---

## Wast Tests in Wasmtime

While Cranelift uses `.clif` filetests, the broader Wasmtime project uses `.wast` (WebAssembly Spec Test) files. These are managed via `test-util/src/wast.rs`.

*   **Discovery**: `find_tests` locates spec tests, component model tests, and miscellaneous testsuites [crates/test-util/src/wast.rs:33-72]().
*   **Configuration**: `TestConfig` is inferred based on the file path (e.g., enabling `simd`, `multi_memory`, or `component_model_async`) [crates/test-util/src/wast.rs:121-185]().
*   **Limits**: Minimum resource thresholds for these tests are defined in `limits` [crates/test-util/src/wast.rs:18-29]().

**Sources:** [crates/test-util/src/wast.rs:1-204]()

---

