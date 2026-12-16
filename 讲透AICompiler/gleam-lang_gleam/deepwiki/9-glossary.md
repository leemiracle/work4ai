<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [compiler-cli/Cargo.toml](compiler-cli/Cargo.toml)
- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/cli.rs](compiler-cli/src/cli.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/dependencies.rs](compiler-cli/src/dependencies.rs)
- [compiler-cli/src/dependencies/dependency_manager.rs](compiler-cli/src/dependencies/dependency_manager.rs)
- [compiler-cli/src/dependencies/tests.rs](compiler-cli/src/dependencies/tests.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/fs/tests.rs](compiler-cli/src/fs/tests.rs)
- [compiler-cli/src/hex.rs](compiler-cli/src/hex.rs)
- [compiler-cli/src/hex/auth.rs](compiler-cli/src/hex/auth.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/Cargo.toml](compiler-core/Cargo.toml)
- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/build/telemetry.rs](compiler-core/src/build/telemetry.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/dependency.rs](compiler-core/src/dependency.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/docs/source_links.rs](compiler-core/src/docs/source_links.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/exhaustiveness.rs](compiler-core/src/exhaustiveness.rs)
- [compiler-core/src/exhaustiveness/missing_patterns.rs](compiler-core/src/exhaustiveness/missing_patterns.rs)
- [compiler-core/src/exhaustiveness/printer.rs](compiler-core/src/exhaustiveness/printer.rs)
- [compiler-core/src/hex.rs](compiler-core/src/hex.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/decision.rs](compiler-core/src/javascript/decision.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/import.rs](compiler-core/src/javascript/import.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/case.rs](compiler-core/src/javascript/tests/case.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/manifest.rs](compiler-core/src/manifest.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [compiler-core/src/requirement.rs](compiler-core/src/requirement.rs)
- [compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap](compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/printer.rs](compiler-core/src/type_/printer.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/exhaustiveness.rs](compiler-core/src/type_/tests/exhaustiveness.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)
- [compiler-wasm/Cargo.toml](compiler-wasm/Cargo.toml)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [gleam-bin/Cargo.toml](gleam-bin/Cargo.toml)
- [hexpm/Cargo.toml](hexpm/Cargo.toml)
- [hexpm/src/lib.rs](hexpm/src/lib.rs)
- [hexpm/src/tests.rs](hexpm/src/tests.rs)
- [language-server/Cargo.toml](language-server/Cargo.toml)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [pretty-arena/src/lib.rs](pretty-arena/src/lib.rs)
- [test-output/Cargo.toml](test-output/Cargo.toml)
- [test-package-compiler/Cargo.toml](test-package-compiler/Cargo.toml)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)
- [test-project-compiler/Cargo.toml](test-project-compiler/Cargo.toml)
- [test/language/test/language/directly_matching_case_subject_test.gleam](test/language/test/language/directly_matching_case_subject_test.gleam)
- [test/project_git_deps_path/test.sh](test/project_git_deps_path/test.sh)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Gleam compiler and build tool. It serves as a reference for onboarding engineers to understand the internal language of the repository.

## Core Compilation Terms

### AST (Abstract Syntax Tree)
The internal tree representation of Gleam source code. The compiler transitions through several states of the AST:
*   **Untyped AST**: Produced by the parser [compiler-core/src/parse.rs:163-191](). It represents the structure of the code without type information. Defined as `UntypedModule` [compiler-core/src/ast.rs:55-55]().
*   **Typed AST**: Produced by the type analyzer [compiler-core/src/analyse.rs:167-193](). Every node is annotated with its inferred type. Defined as `TypedModule` [compiler-core/src/ast.rs:56-56]().

### Unification
The process of determining if two types are compatible and finding a common type that satisfies both. This is the heart of the type inference system. Errors during this process are captured in `UnifyErrorSituation` [compiler-core/src/type_.rs:20-20]().

### Purity
An approximation of whether a function has side effects. Gleam tracks this to emit warnings for unused pure functions [compiler-core/src/type_/expression.rs:92-122]().
*   `Pure`: No side effects (no `panic`, `echo`, or FFI) [compiler-core/src/type_/expression.rs:93-97]().
*   `Impure`: Contains side-effecting operations like `echo`, `panic`, or FFI [compiler-core/src/type_/expression.rs:102-104]().
*   `TrustedPure`: Standard library functions that use FFI but are guaranteed to be pure [compiler-core/src/type_/expression.rs:98-101]().

### Hydrator
A utility used during type inference to convert `TypeAst` (the syntactic representation of a type in source code) into a `Type` (the internal semantic representation used by the inference engine) [compiler-core/src/analyse.rs:38-38](). It is managed within the `ModuleAnalyzer` [compiler-core/src/analyse.rs:206-206]().

**Sources:** [compiler-core/src/ast.rs:55-56](), [compiler-core/src/parse.rs:163-191](), [compiler-core/src/type_/expression.rs:92-122](), [compiler-core/src/analyse.rs:38-38]()

---

## Build System Jargon

### Target
The compilation backend for Gleam code. Currently, Gleam supports two primary targets:
*   `Erlang`: Compiles to Erlang source code for the BEAM VM [compiler-core/src/ast.rs:20-20]().
*   `JavaScript`: Compiles to JavaScript modules [compiler-core/src/ast.rs:20-20]().

### Manifest
A file (`manifest.toml`) that records the exact versions and checksums of all dependencies in a project, ensuring reproducible builds [compiler-cli/src/dependencies.rs:26-26](). It is represented by the `Manifest` struct [compiler-cli/src/dependencies.rs:26-26]().

### Prelude
A special module containing the core types and functions built into the language (e.g., `Int`, `String`, `Nil`). It is automatically constructed during analysis [compiler-core/src/type_/tests.rs:11-11]().

---

## Code Entity Mapping

The following diagrams bridge the gap between natural language concepts and the specific Rust entities used in the implementation.

### Type Analysis Flow
This diagram shows how a module moves from raw source to a fully typed representation via the `ModuleAnalyzer`.

```mermaid
graph TD
    "Source Code" --> |"parse_module()"| UntypedModule["UntypedModule [compiler-core/src/ast.rs:55]"]
    UntypedModule --> |"ModuleAnalyzerConstructor::infer_module()"| TypedModule["TypedModule [compiler-core/src/ast.rs:56]"]
    
    subgraph "Analysis Entities [compiler-core/src/analyse.rs]"
        "ModuleAnalyzer [line 196]"
        "ExprTyper [line 36]"
        "Hydrator [line 38]"
    end
    
    TypedModule --> |"Generator::new()"| ErlangCode["Erlang Output [compiler-core/src/erlang.rs:193]"]
    TypedModule --> |"javascript::module()"| JSCode["JS Output"]
```
**Sources:** [compiler-core/src/ast.rs:55-56](), [compiler-core/src/analyse.rs:167-193](), [compiler-core/src/analyse.rs:196-206](), [compiler-core/src/erlang.rs:193-214]()

### JavaScript Expression Positions
Gleam handles expressions differently in JavaScript depending on their location in the code to handle JS's statement/expression distinction.

```mermaid
graph TD
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Tail["Tail: Uses 'return' keyword [line 23]"]
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Statement["Statement: Value is discarded [line 26]"]
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Expression["Expression: Used as value [line 29]"]
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Assign["Assign: Stored in '_block' variable [line 36]"]

    subgraph "Ordering Logic [compiler-core/src/javascript/expression.rs]"
        "Ordering::Strict [line 86]"
        "Ordering::Loose [line 87]"
    end
```
**Sources:** [compiler-core/src/javascript/expression.rs:20-37](), [compiler-core/src/javascript/expression.rs:85-88]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **FFI** | Foreign Function Interface | Used when calling Erlang or JS from Gleam via `@external` attributes [compiler-core/src/type_/expression.rs:56-59](). |
| **LSP** | Language Server Protocol | The backend for IDE features implemented in `compiler-cli/src/lsp.rs` [compiler-cli/src/lsp.rs:1-10](). |
| **AST** | Abstract Syntax Tree | The internal data structure representing code [compiler-core/src/ast.rs:1-15](). |
| **MFA** | Module, Function, Arity | A standard identifier for functions in the Erlang ecosystem. |

---

## Implementation Details

### External Implementation Tracking
The `Implementations` struct tracks which targets a specific function supports. This is critical for cross-platform compatibility checks [compiler-core/src/type_/expression.rs:35-60]().

```rust
pub struct Implementations {
    pub gleam: bool,
    pub can_run_on_erlang: bool,
    pub can_run_on_javascript: bool,
    pub uses_erlang_externals: bool,
    pub uses_javascript_externals: bool,
}
```
**Sources:** [compiler-core/src/type_/expression.rs:35-60]()

### Pattern Matching Exhaustiveness
The compiler checks if a `case` expression covers all possible variants of a type. This uses a decision tree algorithm.
*   **Compiled Case**: The result of compiling a pattern match into a structure suitable for code generation [compiler-core/src/type_/expression.rs:21-21]().
*   **Reachability**: Used during analysis to detect unreachable patterns [compiler-core/src/type_/expression.rs:21-21]().

### Build Locking
To prevent concurrent Gleam processes from corrupting the build directory (e.g., an LSP build and a CLI build running simultaneously), the compiler uses a `BuildLock` [compiler-cli/src/dependencies.rs:42-42]().

### Variable Renaming (Erlang)
Erlang does not allow variable shadowing. The `FunctionGenerator` tracks `variable_names` to map Gleam `SrcSpan` locations to unique Erlang identifiers like `Wibble@1` [compiler-core/src/erlang.rs:155-191]().

**Sources:**
* [compiler-core/src/ast.rs:1-124]()
* [compiler-core/src/analyse.rs:1-206]()
* [compiler-core/src/type_/expression.rs:1-172]()
* [compiler-core/src/javascript/expression.rs:1-180]()
* [compiler-cli/src/dependencies.rs:1-116]()
* [compiler-core/src/erlang.rs:123-191]()