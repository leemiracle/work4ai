<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 8 Testing and CI · fetched 2026-11-17 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.rs](build.rs)
- [check/tests/fail.rs](check/tests/fail.rs)
- [check/tests/pass.rs](check/tests/pass.rs)
- [check/tests/support/mod.rs](check/tests/support/mod.rs)
- [scripts/before_deploy.sh](scripts/before_deploy.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_cross.sh](scripts/install_cross.sh)
- [scripts/install_mdbook.sh](scripts/install_mdbook.sh)
- [scripts/install_sccache.sh](scripts/install_sccache.sh)
- [tests/api.rs](tests/api.rs)
- [tests/io.rs](tests/io.rs)
- [tests/main.rs](tests/main.rs)
- [tests/parallel.rs](tests/parallel.rs)
- [tests/support/mod.rs](tests/support/mod.rs)
- [tests/tutorial.rs](tests/tutorial.rs)
- [tests/vm.rs](tests/vm.rs)

</details>



This document explains the testing framework and continuous integration setup used in the Gluon project. It covers how tests are organized, how to write and run tests, and how the CI pipeline is configured.

## Testing Framework Overview

Gluon uses a comprehensive testing approach that covers multiple aspects of the language implementation, from type checking to VM execution to standard library functionality.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction TB
        TypeChecking["Type Checking Tests"]
        VMTests["VM Execution Tests"]
        APITests["API Integration Tests"]
        IOTests["IO Tests"]
        DocTests["Documentation Tests"]
    end

    TypeChecking --> PassTests["Pass Tests\n(check/tests/pass.rs)"]
    TypeChecking --> FailTests["Fail Tests\n(check/tests/fail.rs)"]
    
    VMTests --> ExprTests["Expression Tests\n(tests/vm.rs)"]
    APITests --> APIIntegration["API Integration\n(tests/api.rs)"]
    IOTests --> IOOperations["IO Operations\n(tests/io.rs)"]
    IOTests --> ParallelExec["Parallel Execution\n(tests/parallel.rs)"]
    
    Runner["Test Runner\n(tests/main.rs)"] --> DocTests
    Runner --> VMTests
    Runner --> IOTests
```

Sources: [tests/main.rs:1-108](), [check/tests/pass.rs:1-30](), [check/tests/fail.rs:1-30](), [tests/vm.rs:1-30]()

## Test Categories

### Type Checking Tests

The type checking tests validate the static type system of Gluon. These tests ensure that the type checker properly validates well-typed programs and rejects ill-typed ones with appropriate error messages.

#### Pass Tests

Pass tests in `check/tests/pass.rs` verify that valid programs successfully type check and infer the expected types. These tests cover a wide range of language features like functions, records, variants, generics, and implicit parameters.

```rust
// Example of a pass test from check/tests/pass.rs
#[test]
fn function_type_new() {
    let text = r"
    \x -> x #Int+ 1
    ";
    let result = support::typecheck(text);
    assert_req!(result, Ok(Type::function(vec![typ("Int")], typ("Int"))));
}
```

Sources: [check/tests/pass.rs:43-51](), [check/tests/pass.rs:177-190]()

#### Fail Tests

Fail tests in `check/tests/fail.rs` ensure that programs with type errors are properly rejected with specific error messages. These tests verify the error reporting capabilities of the type checker.

```rust
// Example of a fail test from check/tests/fail.rs
#[test]
fn record_missing_field() {
    let _ = env_logger::try_init();
    let text = r"
    match { x = 1 } with
    | { x, y } -> 1
    ";
    let result = support::typecheck(text);
    assert_unify_err!(result, Other(MissingFields(..)));
}
```

Sources: [check/tests/fail.rs:20-29](), [check/tests/fail.rs:32-42]()

### VM Tests

VM tests in `tests/vm.rs` validate the runtime behavior of Gluon programs. These tests execute Gluon code and verify that it produces the expected results.

```rust
// Example of a VM test from tests/vm.rs
test_expr! { add_operator,
r"
#[infix(left, 6)]
let (+) = \x y -> x #Int+ y in 1 + 2 + 3
",
6i32
}
```

The VM tests verify various aspects of the runtime system:

- Function application and partial application
- Pattern matching and destructuring
- Primitive operations
- Records and variants
- Recursive functions
- Error handling and stack traces

Sources: [tests/vm.rs:22-46](), [tests/vm.rs:149-171](), [tests/vm.rs:716-784]()

### IO and Parallel Tests

The IO and parallel tests verify the IO monad implementation and the concurrent execution capabilities of Gluon:

- Reading and writing files
- Standard input/output
- Error handling in IO operations
- Thread creation and synchronization
- Channel-based communication between threads

Sources: [tests/io.rs:19-51](), [tests/parallel.rs:16-90]()

### Integration and API Tests

Integration tests verify the interoperability between Gluon and Rust. They test:

- Calling Gluon functions from Rust
- Calling Rust functions from Gluon
- Type conversions between Gluon and Rust
- Using Gluon's API from Rust applications

Sources: [tests/api.rs:52-71](), [tests/api.rs:97-121]()

### Documentation Tests

Documentation tests are extracted from code comments and examples in the codebase. The `tests/main.rs` file contains logic for gathering and running these tests.

```mermaid
flowchart LR
    DocComments["Documentation Comments"] --> Extraction["Extract Code Examples\n(tests/main.rs:gather_doc_tests)"]
    Extraction --> TestCompilation["Compile as Tests"]
    TestCompilation --> TestExecution["Execute Tests"]
    TestExecution --> Results["Test Results"]
```

Sources: [tests/main.rs:237-327](), [build.rs:12-92]()

## Test Infrastructure

### Support Module

The `tests/support/mod.rs` file provides utilities for writing tests:

- `make_vm()`: Creates a VM instance for testing
- `run_expr()`: Runs a Gluon expression and returns the result
- `load_script()`: Loads a Gluon script into the VM
- Various assertion macros

Sources: [tests/support/mod.rs:15-39](), [tests/support/mod.rs:42-62]()

### Test Macros

Several macros make writing tests more concise:

- `test_expr!`: For testing expression evaluation
- `test_check!`: For testing type checking
- `assert_req!`: For custom assertions
- `assert_err!`: For expecting errors
- `assert_unify_err!`: For expecting unification errors

Sources: [check/tests/support/mod.rs:382-428](), [check/tests/support/mod.rs:429-440](), [tests/support/mod.rs:65-132]()

## Writing Tests

### Writing Type Checking Tests

To write a new type checking test:

1. For successful type checking, add a test to `check/tests/pass.rs`
2. For type errors, add a test to `check/tests/fail.rs`

Each test should:
- Define a Gluon program as a string
- Pass it to `support::typecheck()`
- Assert on the expected result using the appropriate assertion macro

### Writing VM Tests

To write a new VM test:

1. Use the `test_expr!` macro with three arguments:
   - Test name
   - Gluon program as a string
   - Expected result

2. For more complex tests, use the `make_vm()` function to create a VM instance and then use its methods to run and evaluate Gluon code.

## Running Tests

### Running Tests Locally

To run the tests locally:

```bash
# Run all tests
cargo test

# Run type checking tests only
cargo test -p gluon_check

# Run VM tests only
cargo test -p gluon_vm

# Run a specific test
cargo test function_type_new
```

### Running Tests with Filters

The `tests/main.rs` file provides ways to filter tests:

```bash
# Run only tests matching a pattern
cargo test -- my_test_pattern

# Run only documentation tests
cargo test -- @std
```

Sources: [tests/main.rs:375-385]()

## Continuous Integration

Gluon uses GitHub Actions for continuous integration. The CI pipeline runs tests, checks code formatting, and automates releases.

```mermaid
flowchart TD
    Push["Git Push"] --> GHActions["GitHub Actions"]
    
    subgraph "CI Pipeline"
        BuildTest["Build & Test\n(across platforms)"]
        Clippy["Lint with Clippy"]
        Docs["Generate Documentation"]
        Deploy["Deploy (on tags only)"]
    end
    
    GHActions --> BuildTest
    GHActions --> Clippy
    GHActions --> Docs
    GHActions --> Deploy
    
    BuildTest --> CrossCompile["Cross Compilation\n(scripts/install_cross.sh)"]
    BuildTest --> CacheSetup["Cache Setup\n(scripts/install_sccache.sh)"]
    
    Deploy --> PackageRelease["Package Release\n(scripts/before_deploy.sh)"]
    Deploy --> CreateGitHubRelease["Create GitHub Release\n(.github/workflows/release.yml)"]
```

Sources: [scripts/install_cross.sh:1-20](), [scripts/install_sccache.sh:1-51](), [scripts/before_deploy.sh:1-44](), [.github/workflows/release.yml:1-27]()

### Cross Compilation

Gluon uses the `cross` tool for cross-compilation to different platforms. The `scripts/install_cross.sh` script installs and configures `cross`.

### Caching

The `scripts/install_sccache.sh` script installs and configures `sccache` for caching compiled artifacts between CI runs, improving build times.

### Release Automation

When a tag is pushed, the CI pipeline automatically:

1. Builds the project with `cross`
2. Packages the release using `scripts/before_deploy.sh`
3. Creates a GitHub release with the generated artifacts

Sources: [scripts/before_deploy.sh:1-44](), [.github/workflows/release.yml:1-27]()

## Test Coverage

The test suite aims for comprehensive coverage of:

- Core language features (lambdas, pattern matching, type inference)
- Standard library functionality
- Edge cases and error handling
- Real-world usage patterns

While there's no formal coverage measurement in place, the extensive test suite ensures that most aspects of the language implementation are verified through multiple test cases.