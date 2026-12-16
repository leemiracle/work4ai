<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 7 Testing System · fetched 2026-11-17 -->

# Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [build.zig](build.zig)
- [cmake/Findclang.cmake](cmake/Findclang.cmake)
- [cmake/Findlld.cmake](cmake/Findlld.cmake)
- [cmake/Findllvm.cmake](cmake/Findllvm.cmake)
- [doc/langref.html.in](doc/langref.html.in)
- [lib/std/log.zig](lib/std/log.zig)
- [test/behavior/align.zig](test/behavior/align.zig)
- [test/behavior/array.zig](test/behavior/array.zig)
- [test/behavior/basic.zig](test/behavior/basic.zig)
- [test/behavior/bitcast.zig](test/behavior/bitcast.zig)
- [test/behavior/cast.zig](test/behavior/cast.zig)
- [test/behavior/decl_literals.zig](test/behavior/decl_literals.zig)
- [test/behavior/enum.zig](test/behavior/enum.zig)
- [test/behavior/error.zig](test/behavior/error.zig)
- [test/behavior/eval.zig](test/behavior/eval.zig)
- [test/behavior/floatop.zig](test/behavior/floatop.zig)
- [test/behavior/inline_switch.zig](test/behavior/inline_switch.zig)
- [test/behavior/math.zig](test/behavior/math.zig)
- [test/behavior/maximum_minimum.zig](test/behavior/maximum_minimum.zig)
- [test/behavior/muladd.zig](test/behavior/muladd.zig)
- [test/behavior/optional.zig](test/behavior/optional.zig)
- [test/behavior/packed-struct.zig](test/behavior/packed-struct.zig)
- [test/behavior/pointers.zig](test/behavior/pointers.zig)
- [test/behavior/slice.zig](test/behavior/slice.zig)
- [test/behavior/struct.zig](test/behavior/struct.zig)
- [test/behavior/switch.zig](test/behavior/switch.zig)
- [test/behavior/union.zig](test/behavior/union.zig)
- [test/behavior/vector.zig](test/behavior/vector.zig)
- [test/behavior/widening.zig](test/behavior/widening.zig)
- [test/compile_errors.zig](test/compile_errors.zig)
- [test/src/Cases.zig](test/src/Cases.zig)
- [test/tests.zig](test/tests.zig)

</details>



## Purpose and Scope

This document describes the comprehensive testing infrastructure for the Zig compiler and standard library. It covers the test execution pipeline, test framework architecture, test target matrix, and the organization of different test categories. For information about the language-level testing features available to Zig users (the `test` keyword, `std.testing` namespace, etc.), see the [Language Reference](#6.1). For details about the build system that orchestrates test execution, see [Zig Build System](#5.3).

## Overview

The Zig testing system validates compiler functionality, standard library behavior, and language semantics across multiple target platforms and optimization modes. The system consists of several layers:

1. **Test Runner** - The default test harness provided by [lib/compiler/test_runner.zig]()
2. **Test Framework** - Infrastructure for defining and executing test cases via the `Cases` type in [test/src/Cases.zig]()
3. **Test Orchestration** - Configuration and coordination through `addCases()` in [test/tests.zig]() and build steps in [build.zig]()
4. **Test Suites** - Collections of tests organized by purpose:
   - Behavior tests: `test/behavior/*.zig`
   - Compile error tests: `test/compile_errors.zig`
   - Standalone tests: `test/standalone/*`
   - Stack/error trace tests: `test/stack_traces.zig`, `test/error_traces.zig`

The testing infrastructure executes tests across a matrix defined by the `test_targets` array ([test/tests.zig:39-1400]()), covering target architectures, ABIs, optimization levels, and linking configurations.

**Sources:** [doc/langref.html.in:812-953](), [build.zig:16-448](), [test/tests.zig:1-38](), [test/tests.zig:39-44]()

## Test Categories

```mermaid
graph TB
    TestSystem["Testing System"]
    
    BehaviorTests["Behavior Tests<br/>test/behavior/"]
    CompileErrors["Compile Error Tests<br/>test/compile_errors.zig"]
    StandaloneTests["Standalone Tests<br/>test/standalone/"]
    ModuleTests["Module Tests<br/>Various .zig files"]
    
    BehaviorSub1["Language Semantics<br/>cast.zig, math.zig, basic.zig"]
    BehaviorSub2["Data Structures<br/>struct.zig, union.zig, array.zig"]
    BehaviorSub3["Type System<br/>enum.zig, optional.zig, vector.zig"]
    BehaviorSub4["Memory & Pointers<br/>pointers.zig, align.zig, slice.zig"]
    
    ErrorValidation["Error Message Validation"]
    IntegrationTests["Full Program Tests"]
    
    TestSystem --> BehaviorTests
    TestSystem --> CompileErrors
    TestSystem --> StandaloneTests
    TestSystem --> ModuleTests
    
    BehaviorTests --> BehaviorSub1
    BehaviorTests --> BehaviorSub2
    BehaviorTests --> BehaviorSub3
    BehaviorTests --> BehaviorSub4
    
    CompileErrors --> ErrorValidation
    StandaloneTests --> IntegrationTests
```

### Behavior Tests

Located in [test/behavior/](), these tests validate language semantics and runtime behavior. Each file focuses on a specific feature area:

- **Type Operations**: [test/behavior/cast.zig](), [test/behavior/bitcast.zig]()
- **Numeric Operations**: [test/behavior/math.zig](), [test/behavior/floatop.zig]()
- **Aggregate Types**: [test/behavior/struct.zig](), [test/behavior/union.zig](), [test/behavior/array.zig]()
- **Memory**: [test/behavior/pointers.zig](), [test/behavior/align.zig](), [test/behavior/slice.zig]()
- **Control Flow**: [test/behavior/switch.zig](), [test/behavior/eval.zig]()
- **Error Handling**: [test/behavior/error.zig]()

Behavior tests use the standard `test` declaration syntax and are executed by the default test runner.

### Compile Error Tests

Defined in [test/compile_errors.zig](), these tests verify that the compiler produces correct error messages for invalid code. The test framework compares actual compiler output against expected error text, ensuring diagnostic quality.

### Standalone Tests

Located in [test/standalone/](), these are complete programs that test integration scenarios, complex compilation configurations, and end-to-end workflows that cannot be expressed as simple test declarations.

**Sources:** [test/compile_errors.zig:1-254](), [test/behavior/cast.zig:1-10](), [build.zig:418-438]()

## Test Execution Pipeline

**Test Execution Pipeline**

```mermaid
graph LR
    BuildZig["build.zig<br/>b.step('test')"]
    AddCases["tests.addCases(b, test_cases_step)"]
    CasesObj["Cases struct<br/>gpa, arena, cases: ArrayList"]
    CaseMethod["case.obj() / case.exe()<br/>creates Case struct"]
    CompileStep["Compilation.create()<br/>via zig test"]
    TestRunner["test_runner.zig<br/>main() function"]
    Execute["Child.run()<br/>Execute test binary"]
    
    BuildZig -->|"invokes"| AddCases
    AddCases -->|"creates"| CasesObj
    CasesObj -->|"builds via"| CaseMethod
    CaseMethod -->|"triggers"| CompileStep
    CompileStep -->|"embeds"| TestRunner
    TestRunner -->|"runs tests,<br/>reports to stderr"| Execute
```

### Execution Flow

1. **Configuration Phase** ([build.zig:16-448]()):
   - `build()` function parses command-line options via `b.option()`
   - Constructs `chosen_opt_modes_buf` array based on skip flags ([build.zig:382-400]())
   - Creates test steps: `b.step("test")`, `b.step("test-cases")`, `b.step("test-modules")`

2. **Test Discovery** ([test/tests.zig:1-437]()):
   - `pub fn addCases(ctx: *Cases, b: *std.Build)` registers test cases ([test/tests.zig:5-254]())
   - Iterates through test categories (compile errors, behavior, standalone)
   - Filters applied via `test_target_filters` and platform skip flags
   - Each test case is added via `ctx.obj(name, target)` or `case.addError()`

3. **Test Execution** ([test/src/Cases.zig:1-100]()):
   - `Cases` struct holds `gpa: Allocator`, `arena: Allocator`, `cases: ArrayList`
   - For each case, creates `Compilation` with appropriate `Config`
   - Invokes compiler: `zig test` for behavior tests, `zig build-obj/build-exe` for others
   - Validates output against expected errors or execution results

4. **Test Running** ([lib/compiler/test_runner.zig]() referenced in [doc/langref.html.in:826-834]()):
   - `main()` function in test runner binary
   - Iterates through test declarations found during `@import` resolution
   - Prints progress: `"{d}/{d} {s}..."` format to stderr
   - Catches errors, handles `error.SkipZigTest` ([doc/langref.html.in:906]())
   - Reports summary: `"All {d} tests passed."`

**Sources:** [build.zig:16-30](), [build.zig:382-438](), [test/tests.zig:1-20](), [test/tests.zig:5-254](), [test/src/Cases.zig:1-10](), [doc/langref.html.in:825-852]()

## Test Target Matrix

The testing system validates the compiler across a comprehensive matrix of target configurations defined in [test/tests.zig:39-1200]().

```mermaid
graph TB
    TestMatrix["Test Target Matrix<br/>test_targets array"]
    
    Native["Native Targets<br/>Index 0-12"]
    CrossCompile["Cross-Compilation Targets<br/>Index 13+"]
    
    OptModes["Optimization Modes<br/>Debug, ReleaseFast, ReleaseSafe, ReleaseSmall"]
    LinkModes["Link Modes<br/>Static, Dynamic"]
    LibC["libc Integration<br/>Bundled musl, System glibc"]
    Threading["Threading<br/>Single/Multi-threaded"]
    Backend["Backend Selection<br/>LLVM, Self-hosted, C"]
    
    Architectures["Architectures"]
    OSTargets["Operating Systems"]
    
    Arch1["x86_64, aarch64, arm, armeb"]
    Arch2["riscv64, powerpc64, loongarch64"]
    Arch3["mips/mipsel, mips64/mips64el"]
    Arch4["hexagon, wasm32, spirv64"]
    
    OS1["Linux: none, musl, gnu"]
    OS2["FreeBSD, NetBSD, OpenBSD"]
    OS3["Windows: msvc, gnu"]
    OS4["Darwin: macos, ios"]
    OS5["WASI"]
    
    TestMatrix --> Native
    TestMatrix --> CrossCompile
    
    Native --> OptModes
    Native --> LinkModes
    Native --> LibC
    Native --> Threading
    Native --> Backend
    
    CrossCompile --> Architectures
    CrossCompile --> OSTargets
    
    Architectures --> Arch1
    Architectures --> Arch2
    Architectures --> Arch3
    Architectures --> Arch4
    
    OSTargets --> OS1
    OSTargets --> OS2
    OSTargets --> OS3
    OSTargets --> OS4
    OSTargets --> OS5
```

### TestTarget Structure

The `TestTarget` struct ([test/tests.zig:21-37]()) defines a test configuration:

| Field | Type | Description |
|-------|------|-------------|
| `linkage` | `?std.builtin.LinkMode` | Static or dynamic linking |
| `target` | `std.Target.Query` | Target architecture/OS/ABI |
| `optimize_mode` | `std.builtin.OptimizeMode` | Debug/ReleaseFast/ReleaseSafe/ReleaseSmall |
| `link_libc` | `?bool` | Whether to link against libc |
| `single_threaded` | `?bool` | Enable single-threaded mode |
| `use_llvm` | `?bool` | Use LLVM backend vs self-hosted |
| `use_lld` | `?bool` | Use LLD linker |
| `pic` | `?bool` | Position-independent code |
| `strip` | `?bool` | Strip debug information |
| `skip_modules` | `[]const []const u8` | Modules to skip for this target |
| `extra_target` | `bool` | Not run by default (slower targets) |

### Native Target Configurations

The first 13 entries in `test_targets` ([test/tests.zig:44-96]()) test the native platform with various configurations:

- Index 0: Default configuration (Debug, no special flags)
- Indices 1-2: libc linking and single-threaded variants
- Indices 3-5: ReleaseFast mode variants
- Indices 6-8: ReleaseSafe mode variants
- Indices 9-11: ReleaseSmall mode variants
- Index 12: C backend (`ofmt = .c`)

### Cross-Compilation Targets

Indices 13+ define cross-compilation targets covering:

- **FreeBSD** ([test/tests.zig:100-152]()): aarch64, arm, powerpc64, powerpc64le, riscv64, x86_64
- **Linux** ([test/tests.zig:156-1063]()): Extensive coverage of architectures with various ABIs (none, musl, gnu)
- **Windows** ([test/tests.zig:1065-1148]()): x86, x86_64 with msvc and gnu ABIs
- **Darwin** ([test/tests.zig:1150-1188]()): x86_64, aarch64 for macOS and iOS
- **NetBSD, OpenBSD** ([test/tests.zig:1190-1234]())
- **WASI** ([test/tests.zig:1236-1254]()): wasm32 WebAssembly
- **Bare Metal** ([test/tests.zig:1256-1400+]()): freestanding targets for embedded systems

**Sources:** [test/tests.zig:21-37](), [test/tests.zig:39-1400](), [build.zig:84-100]()

## Test Configuration Options

The build system provides extensive configuration through command-line options defined in [build.zig:84-130]():

### Test Filtering

| Option | Description |
|--------|-------------|
| `--test-filter [text]` | Run only tests whose names contain the filter text |
| `--test-target-filter [text]` | Run only tests for targets matching the filter |
| `-Dno-matrix` | Limit test matrix to exactly one target configuration |
| `-Dskip-non-native` | Skip non-native cross-compilation targets |
| `-Dtest-extra-targets` | Include slower/experimental targets (marked with `extra_target`) |

### Optimization Mode Selection

| Option | Description |
|--------|-------------|
| `-Dskip-debug` | Skip Debug mode tests |
| `-Dskip-release` | Skip all release mode tests |
| `-Dskip-release-small` | Skip ReleaseSmall mode tests |
| `-Dskip-release-fast` | Skip ReleaseFast mode tests |
| `-Dskip-release-safe` | Skip ReleaseSafe mode tests |

### Platform-Specific Skipping

| Option | Description |
|--------|-------------|
| `-Dskip-freebsd` | Skip FreeBSD targets |
| `-Dskip-netbsd` | Skip NetBSD targets |
| `-Dskip-windows` | Skip Windows targets |
| `-Dskip-darwin` | Skip Darwin (macOS/iOS) targets |
| `-Dskip-linux` | Skip Linux targets |

### Feature-Specific Skipping

| Option | Description |
|--------|-------------|
| `-Dskip-libc` | Skip tests that link libc |
| `-Dskip-single-threaded` | Skip single-threaded tests |
| `-Dskip-compile-errors` | Skip compile error validation tests |
| `-Dskip-llvm` | Skip tests using LLVM backend |

### SDK Requirements

| Option | Description |
|--------|-------------|
| `-Denable-macos-sdk` | Run tests requiring macOS SDK and frameworks |
| `-Denable-ios-sdk` | Run tests requiring iOS SDK and frameworks |
| `-Denable-symlinks-windows` | Run tests requiring symlinks on Windows |

**Sources:** [build.zig:84-130](), [build.zig:378-380](), [build.zig:419-437]()

## Test Framework Components

```mermaid
graph TB
    Cases["Cases<br/>test/src/Cases.zig<br/>Main Test Framework"]
    
    ErrorTrace["ErrorTracesContext<br/>test/src/ErrorTrace.zig"]
    StackTrace["StackTracesContext<br/>test/src/StackTrace.zig"]
    Debugger["DebuggerContext<br/>test/src/Debugger.zig"]
    LlvmIr["LlvmIrContext<br/>test/src/LlvmIr.zig"]
    Libc["LibcContext<br/>test/src/Libc.zig"]
    
    CaseTypes["Test Case Types"]
    ObjCase["obj()<br/>Compile Object"]
    ExeCase["exe()<br/>Compile Executable"]
    ErrorCase["compile_error<br/>Expected Errors"]
    
    RunExecution["Run Execution"]
    CompareOutput["Compare Output"]
    CheckErrors["Check Error Messages"]
    
    Cases --> ErrorTrace
    Cases --> StackTrace
    Cases --> Debugger
    Cases --> LlvmIr
    Cases --> Libc
    
    Cases --> CaseTypes
    
    CaseTypes --> ObjCase
    CaseTypes --> ExeCase
    CaseTypes --> ErrorCase
    
    ExeCase --> RunExecution
    RunExecution --> CompareOutput
    ErrorCase --> CheckErrors
```

### Cases Framework

The `Cases` type ([test/src/Cases.zig:1-100]()) provides the core testing API:

```zig
const Cases = @This();
gpa: Allocator,
arena: Allocator,
cases: ArrayList(Case),
```

**Key Methods:**
- `obj(name: []const u8, target: std.Target.Query) *Case` - Create test case that compiles to object file
- `exe(name: []const u8, target: std.Target.Query) *Case` - Create test case that compiles and runs executable
- `Case.addError(source: []const u8, expected_errors: []const []const u8)` - Add expected compile errors
- `Case.addSourceFile(path: []const u8, content: []const u8)` - Add multi-file test sources
- `Case.addCSource(source: []const u8)` - Add C source for FFI tests
- `Case.addDepModule(name: []const u8, path: []const u8)` - Add dependency module

**Test Case Lifecycle:**
1. `addCases()` creates `Cases` instance with allocators
2. Call `ctx.obj()` or `ctx.exe()` to get `*Case`
3. Add source via `case.addError()` or set expected output
4. Framework invokes compiler via `Compilation.create()`
5. Validates compiler output against expectations
6. Reports pass/fail via `std.debug.print()`

### Specialized Test Contexts

The test framework includes specialized context types ([test/tests.zig:15-19]()):

```zig
pub const ErrorTracesContext = @import("src/ErrorTrace.zig");
pub const StackTracesContext = @import("src/StackTrace.zig");
pub const DebuggerContext = @import("src/Debugger.zig");
pub const LlvmIrContext = @import("src/LlvmIr.zig");
pub const LibcContext = @import("src/Libc.zig");
```

- **ErrorTracesContext**: Tests `@errorReturnTrace()` functionality ([test/error_traces.zig]())
- **StackTracesContext**: Tests `@returnAddress()` and stack unwinding ([test/stack_traces.zig]())
- **DebuggerContext**: Tests DWARF info and debugger integration ([test/src/Debugger.zig]())
- **LlvmIrContext**: Tests LLVM IR generation correctness ([test/llvm_ir.zig]())
- **LibcContext**: Tests libc linking and integration ([test/libc.zig]())

**Sources:** [test/src/Cases.zig:1-10](), [test/tests.zig:8-19](), [test/tests.zig:15-19](), [test/compile_errors.zig:1-254]()

## Test Invocation Workflow

### Command-Line Usage

```
# Run all tests
zig build test

# Run specific test category
zig build test-cases
zig build test-modules

# Run with filters
zig build test -- --test-filter "behavior"
zig build test -- --test-target-filter "x86_64-linux"

# Skip certain configurations
zig build test -Dskip-release -Dskip-non-native
```

### Internal Test Step Organization

The build system creates several test steps ([build.zig:29-30](), [build.zig:418-442]()):

1. **`test` step**: Top-level step that depends on all test substeps
2. **`test-cases` step**: Runs compiler test cases (behavior, compile errors, standalone)
3. **`test-modules` step**: Runs module tests across target matrix
4. **`test-fmt` step**: Validates source code formatting
5. **`test-incremental` step**: Tests incremental compilation (optional)

### Module Tests

Module tests are executed per-target using `addModuleTests()` ([build.zig:443-455]()):

```zig
test_modules_step.dependOn(tests.addModuleTests(b, .{
    .test_filters = test_filters,
    .test_target_filters = test_target_filters,
    .test_extra_targets = test_extra_targets,
    .root_src = "test/behavior.zig",
    // Options from build.zig
}, .{
    .enable_llvm = enable_llvm,
    .llvm_has_m68k = llvm_has_m68k,
    .llvm_has_csky = llvm_has_csky,
    .llvm_has_arc = llvm_has_arc,
    .llvm_has_xtensa = llvm_has_xtensa,
}));
```

**`addModuleTests()` Implementation Flow:**
1. Iterates through `test_targets` array ([test/tests.zig:39-1400]())
2. Checks `extra_target` field, skips if not enabled ([test/tests.zig:36]())
3. Creates `b.addTest()` with `root_module.target` and `optimize_mode`
4. Applies skip conditions based on OS tags and backend requirements
5. Adds test step to dependency chain
6. Returns aggregate `*Step` that runs all selected tests

**Sources:** [build.zig:29-30](), [build.zig:382-438](), [build.zig:443-455](), [test/tests.zig:21-37](), [test/tests.zig:39-44]()

## Test Output and Reporting

The default test runner ([lib/compiler/test_runner.zig]()) produces output to stderr in this format:

```
1/2 test_name.test.description...
2/2 test_name.decltest.identifier...
All 2 tests passed.
```

**Output Components:**
- Progress indicator: `{d}/{d}` - current test / total tests
- Test identifier: `{s}` - module path + test name/description
- Progress lines are cleared on success (when stderr is a terminal)
- Final summary: `"All {d} tests passed."` or failure report

**Failure Reporting:**

When tests fail, the runner reports ([doc/langref.html.in:888-895]()):
- Source location: `path/to/file.zig:line:column: error: message`
- Error name: `error.TestExpectedEqual` or similar
- Error return trace if `anyerror!void` is returned
- Memory leak detection via `std.testing.allocator`:
  - Allocation stack traces with `--test-no-exec` disabled
  - Leak count and locations

**Test Runner Internals:**

The test runner ([lib/compiler/test_runner.zig]()):
- Contains `main()` function that serves as program entry point
- Iterates test declarations using compile-time reflection
- Prints to `std.io.getStdErr().writer()`
- Handles `error.SkipZigTest` specially (doesn't count as failure)
- Tracks counts: `tests_run`, `tests_passed`, `tests_skipped`, `tests_failed`

### Skipping Tests

Tests can be skipped programmatically by returning `error.SkipZigTest` ([doc/langref.html.in:897-910]()):

```zig
test "skip on certain backends" {
    if (builtin.zig_backend == .stage2_spirv) return error.SkipZigTest;
    // test body runs on other backends
}
```

**Skip Behavior:**
- Test runner catches `error.SkipZigTest` specifically
- Increments `tests_skipped` counter
- Does not count as failure
- Final summary: `"All {d} tests passed. {d} skipped."`

**Common Skip Patterns** ([test/behavior/cast.zig](), [test/behavior/math.zig]()):
- Backend limitations: `if (builtin.zig_backend == .stage2_arm) return error.SkipZigTest;`
- CPU features: `if (!builtin.cpu.arch.isX86()) return error.SkipZigTest;`
- Build mode: `if (builtin.mode != .Debug) return error.SkipZigTest;`

**Sources:** [doc/langref.html.in:825-952](), [doc/langref.html.in:888-895](), [doc/langref.html.in:897-910](), [test/behavior/cast.zig:11-18](), [test/behavior/math.zig:12-16]()

---

This testing system ensures the Zig compiler maintains correctness across its entire supported platform matrix while providing fast iteration times for developers through intelligent filtering and caching mechanisms.

---

