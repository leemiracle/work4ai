<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 2 Core Compiler · fetched 2026-11-17 -->

# Core Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [images/lucy.png](images/lucy.png)

</details>



The `compiler-core` crate (`gleam-core`) is the pure compilation engine at the heart of the Gleam compiler. It is intentionally designed as a library without any I/O operations, making it reusable across different frontends: the CLI tool, the Language Server Protocol (LSP) implementation, and the WebAssembly compiler for browser-based environments.

Sources:
- [compiler-core/src/parse.rs:163-191]()
- [compiler-core/src/analyse.rs:151-161]()

## Design Principles

The core compiler follows these key principles:

1.  **Pure Functional Design**: No I/O operations - all file reading, network requests, and system interactions are handled by the frontend.
2.  **Reusability**: Shared by `gleam-bin` (CLI), `language-server`, and `compiler-wasm`.
3.  **Target Independence**: Can generate code for both Erlang (via BEAM) and JavaScript (Node.js/Deno/Bun).
4.  **Single-Pass Type Inference**: Implements a robust type system that flows through the AST.

Sources:
- [compiler-core/src/parse.rs:163-191]()
- [compiler-core/src/analyse.rs:167-194]()

## Frontend Integration

The frontends provide I/O capabilities while `compiler-core` provides the compilation logic.

#### Frontend to Code Entity Mapping

```mermaid
graph TB
    subgraph "Frontends (I/O Layer)"
        CLI["compiler-cli"]
        LSP["language-server"]
        WASM["compiler-wasm"]
    end
    
    subgraph "compiler-core (Pure Engine)"
        parse_mod["parse::parse_module()"]
        infer_mod["analyse::ModuleAnalyzerConstructor::infer_module()"]
        erl_gen["erlang::module()"]
        js_gen["javascript::Generator::compile()"]
        pretty_fmt["format::pretty()"]
    end
    
    CLI --> parse_mod
    CLI --> infer_mod
    CLI --> erl_gen
    CLI --> js_gen
    
    LSP --> parse_mod
    LSP --> infer_mod
    LSP --> pretty_fmt
    
    WASM --> parse_mod
    WASM --> js_gen
```

Sources:
- [compiler-core/src/parse.rs:163-167]()
- [compiler-core/src/analyse.rs:167-172]()
- [compiler-core/src/ast.rs:71-74]()

## Compilation Phase Data Flow

The compiler transforms source code through several distinct representations, starting with a raw string and ending with target-specific code.

```mermaid
graph LR
    subgraph "Phase 1: Lexing & Parsing"
        lexer["lexer::make_tokenizer()"]
        parser["Parser::parse_module()"]
    end
    
    subgraph "Phase 2: Semantic Analysis"
        typer["type_::expression::ExprTyper"]
        analyser["analyse::ModuleAnalyzer"]
    end
    
    subgraph "Phase 3: Code Generation"
        erl["erlang::module()"]
        js["javascript::Generator"]
    end

    Source["Source Code"] --> lexer
    lexer --> parser
    parser --> UntypedModule["ast::UntypedModule"]
    UntypedModule --> analyser
    analyser --> TypedModule["ast::TypedModule"]
    TypedModule --> erl
    TypedModule --> js
```

Sources:
- [compiler-core/src/parse.rs:168-171]()
- [compiler-core/src/analyse.rs:173-193]()
- [compiler-core/src/ast.rs:55-56]()

### Key Data Structures

The compiler operates on several core types throughout the compilation pipeline:

| Type | File Reference | Purpose |
| :--- | :--- | :--- |
| `UntypedModule` | [compiler-core/src/ast.rs:55]() | AST after parsing but before type checking. |
| `TypedModule` | [compiler-core/src/ast.rs:56]() | AST annotated with full type information and module interfaces. |
| `Type` | [compiler-core/src/type_.rs:56]() | Recursive enum representing Gleam types (Named, Fn, Var, Tuple). |
| `UntypedExpr` | [compiler-core/src/ast.rs:13]() | Expressions before type assignment. |
| `TypedExpr` | [compiler-core/src/ast.rs:12]() | Expressions with an `Arc<Type>` attached. |

Sources:
- [compiler-core/src/ast.rs:55-57]()
- [compiler-core/src/type_.rs:56-117]()

### Major Subsystems

#### 1. Parser and Lexer
The parser converts Gleam source into an `UntypedModule`. It uses a Simple Precedence Parser algorithm for expressions and operators.
- **Entry Point**: `parse::parse_module` [compiler-core/src/parse.rs:163-191]()
- **Lexer**: `lexer::make_tokenizer` [compiler-core/src/parse.rs:168]()
- For details, see [Compilation Pipeline](#2.1).

#### 2. Type System and Inference
Gleam uses a Hindley-Milner based type system. The `ExprTyper` traverses the AST, performing unification and managing the `Environment`.
- **Key Types**: `ExprTyper` [compiler-core/src/type_.rs:21]() and `Type` [compiler-core/src/type_.rs:56]()
- For details, see [Type Inference System](#2.3).

#### 3. AST and Analysis
The AST is split into `Untyped` and `Typed` variants. Analysis involves resolving imports, checking name casing, and building call graphs via the `ModuleAnalyzer`.
- **Analysis Entry**: `ModuleAnalyzerConstructor::infer_module` [compiler-core/src/analyse.rs:167-172]()
- For details, see [AST Structure](#2.2).

#### 4. Exhaustiveness Checking
Ensures that `case` expressions cover all possible patterns. It transforms patterns into decision trees for efficient code generation.
- **Location**: `exhaustiveness` module referenced in [compiler-core/src/type_/expression.rs:21]()
- For details, see [Pattern Matching and Exhaustiveness](#2.4).

#### 5. Code Generation
Target-specific generators for Erlang and JavaScript.
- **Erlang**: Generates `.erl` and `.hrl` files.
- **JavaScript**: Generates `.mjs` and `.d.mts` files.

#### 6. Formatting and Fixes
A pretty-printing system that handles indentation and comment preservation using a `Document` tree representation.
- **Formatter**: Logic utilized by `gleam format`.
- For details, see [Code Formatting](#2.6) and [Code Fixes and Transformations](#2.7).

#### 7. Error Handling
The compiler collects `Problems` during analysis rather than bailing on the first error, enabling better IDE feedback.
- **Location**: `error::Error` [compiler-core/src/error.rs:128]() and `type_::error::Problems` [compiler-core/src/type_/error.rs:25-29]()
- For details, see [Error Handling and Diagnostics](#2.5).

Sources:
- [compiler-core/src/parse.rs:34-53]()
- [compiler-core/src/analyse.rs:173-193]()
- [compiler-core/src/error.rs:128-144]()
- [compiler-core/src/type_/error.rs:25-66]()

---

