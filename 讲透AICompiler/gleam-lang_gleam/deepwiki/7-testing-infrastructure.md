<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 7 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [compiler-cli/templates/erlang-shipment-entrypoint.sh](compiler-cli/templates/erlang-shipment-entrypoint.sh)
- [compiler-core/src/erlang/tests/bit_arrays.rs](compiler-core/src/erlang/tests/bit_arrays.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap)
- [compiler-core/src/javascript/tests/bit_arrays.rs](compiler-core/src/javascript/tests/bit_arrays.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap)
- [compiler-core/src/tests.rs](compiler-core/src/tests.rs)
- [compiler-core/templates/gleam@@main.erl](compiler-core/templates/gleam@@main.erl)
- [compiler-core/templates/prelude.d.mts](compiler-core/templates/prelude.d.mts)
- [compiler-core/templates/prelude.mjs](compiler-core/templates/prelude.mjs)
- [deny.toml](deny.toml)
- [pretty-arena/Cargo.toml](pretty-arena/Cargo.toml)
- [test-helpers-rs/src/lib.rs](test-helpers-rs/src/lib.rs)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_lsp.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_lsp.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_prod.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_prod.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_dev.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_dev.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_lsp.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_lsp.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap)
- [test/javascript_prelude/main.mjs](test/javascript_prelude/main.mjs)
- [test/language/test/language_test.gleam](test/language/test/language_test.gleam)

</details>



This page provides an overview of the comprehensive testing strategy used to verify the Gleam compiler's correctness. The infrastructure spans unit tests, integration tests, snapshot-based validation, and cross-platform verification across multiple compilation targets and runtime environments.

## Overview

Gleam's testing infrastructure is designed to ensure parity between the Erlang and JavaScript backends while maintaining high confidence in the compiler's type system and code generation.

1.  **Unit Tests**: Rust-based tests within `compiler-core` and `compiler-cli` verifying individual components like the lexer, parser, and type inferrer.
2.  **Integration Tests**: Full project scenarios in the `test/` directory that verify end-to-end compilation, dependency resolution, and execution.
3.  **Language Feature Tests**: A dedicated suite written in Gleam that validates language semantics across all supported runtimes.
4.  **Snapshot Tests**: Extensive use of the `insta` crate to verify that generated code (Erlang, JS, TypeScript) matches expected outputs.
5.  **Cross-Platform Validation**: CI matrix testing across 7 platform targets (Linux, macOS, Windows) and multiple architectures (x86_64, ARM64).
6.  **Multi-Runtime Validation**: JavaScript tests are executed against Node.js, Deno, and Bun to ensure compatibility.

Sources: [test/language/test/language_test.gleam:1-8](), [test-helpers-rs/src/lib.rs:15-18]()

### Test Infrastructure Architecture

The following diagram illustrates how different test suites map to code entities and how they are orchestrated.

```mermaid
flowchart TB
    subgraph "Unit & Snapshot Tests"
        CoreTests["compiler-core/src/.../tests/\nassert_js!, assert_erl!"]
        PkgCompTests["test-package-compiler\nPackageCompiler snapshots"]
        CLITests["compiler-cli/src/.../tests.rs\nCLI commands"]
    end

    subgraph "Integration & Runtime Tests"
        LangTests["test/language/\nlanguage_test.gleam"]
        JSPreTests["test/javascript_prelude/\nmain.mjs (Runtime tests)"]
        ProjTests["test-project-compiler\nDependency scenarios"]
    end

    subgraph "Runners & Tools"
        Cargo["cargo test"]
        Insta["insta crate\n(Snapshot management)"]
        Gleeunit["gleeunit\n(Gleam test runner)"]
        Helpers["test-helpers-rs\nTestCompileOutput"]
    end

    CoreTests --> Cargo
    PkgCompTests --> Insta
    LangTests --> Gleeunit
    Helpers --> PkgCompTests
    
    JSPreTests --> Cargo
```

Sources: [test-helpers-rs/src/lib.rs:15-18](), [test/language/test/language_test.gleam:4-8](), [compiler-core/src/javascript/tests/bit_arrays.rs:12-21]()

## Language Feature Tests

The `test/language/` suite is the primary mechanism for ensuring Gleam code behaves identically regardless of the target backend. Unlike unit tests, these are written in Gleam and use `gleeunit` for assertions [test/language/test/language_test.gleam:4-7]().

For details, see [Language Feature Tests](#7.1).

The suite validates language constructs like bit arrays across Erlang [compiler-core/src/erlang/tests/bit_arrays.rs:6-19]() and JavaScript targets [compiler-core/src/javascript/tests/bit_arrays.rs:12-21](), ensuring that the semantic behavior remains consistent.

## Package Compiler Tests

The `test-package-compiler` and `test-project-compiler` suites focus on the `PackageCompiler` and `ProjectCompiler` logic. They verify how the compiler handles module discovery, dependency ordering, and target-specific output generation.

For details, see [Package Compiler Tests](#7.2).

These tests utilize `TestCompileOutput` from `test-helpers-rs` to capture the state of the `InMemoryFileSystem` after compilation [test-helpers-rs/src/lib.rs:15-18](). Snapshots capture the generated `.erl` or `.mjs` files, as well as metadata like `.cache` files [test-helpers-rs/src/lib.rs:41-44]().

Sources: [test-helpers-rs/src/lib.rs:15-83](), [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap:1-10]()

## JavaScript Prelude Tests

Gleam relies on a JavaScript runtime (the "prelude") to implement features like `BitArray` operations and structural equality. The tests in `test/javascript_prelude/main.mjs` ensure the prelude's correctness across different JS engines [test/javascript_prelude/main.mjs:4-26]().

For details, see [JavaScript Prelude Tests](#7.3).

This suite validates:
- **BitArray**: Correctness of bit-string construction and slicing [test/javascript_prelude/main.mjs:158-180]().
- **Equality**: Structural equality using `isEqual` [test/javascript_prelude/main.mjs:95-120]().
- **Custom Types**: Proper inheritance and field management via `CustomType` [test/javascript_prelude/main.mjs:83-90]().

Sources: [compiler-core/templates/prelude.mjs:1-135](), [test/javascript_prelude/main.mjs:1-280]()

## Snapshot Normalization

Because tests are run on multiple operating systems, Gleam uses a normalization layer in `test-helpers-rs` to ensure snapshots remain stable across environments.

| Normalization Type | Implementation | Code Reference |
| :--- | :--- | :--- |
| **Path Normalization** | Converts backslashes to forward slashes. | [test-helpers-rs/src/lib.rs:24-36]() |
| **Version Masking** | Replaces compiler version with a placeholder. | [test-helpers-rs/src/lib.rs:77-77]() |
| **Diagnostic Cleaning** | Squashes platform-specific caret symbols (`^`). | [test-helpers-rs/src/lib.rs:121-131]() |
| **Erlang Macros** | Normalizes `-file` and `-define(FILEPATH, ...)` macros. | [test-helpers-rs/src/lib.rs:61-76]() |

Sources: [test-helpers-rs/src/lib.rs:21-91](), [test-helpers-rs/src/lib.rs:121-131]()

## Specialized Integration Tests

The repository contains several specialized integration tests to verify specific compiler behaviors, particularly regarding project structures and dependency configurations.

| Test Case | Purpose | Snapshot Pointer |
| :--- | :--- | :--- |
| `with_dep` | Validates compilation with standard dependencies. | [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap:1-5]() |
| `with_dev_dep` | Validates dev-only dependency exclusion in prod builds. | [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap:1-5]() |
| `bit_arrays` | Verifies complex bit-string generation for Erlang. | [compiler-core/src/erlang/tests/bit_arrays.rs:7-19]() |

Sources: [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap:1-10](), [compiler-core/src/erlang/tests/bit_arrays.rs:1-19]()

---

