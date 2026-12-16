<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 6 Language Server Protocol · fetched 2026-11-17 -->

# Language Server Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/feedback.rs](language-server/src/feedback.rs)
- [language-server/src/files.rs](language-server/src/files.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/messages.rs](language-server/src/messages.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/server.rs](language-server/src/server.rs)
- [language-server/src/tests.rs](language-server/src/tests.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/folding_range.rs](language-server/src/tests/folding_range.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_separated_comment_blocks.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_separated_comment_blocks.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_single_line_comments.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_single_line_comments.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments_breaked_with_code.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments_breaked_with_code.snap)

</details>



The Gleam Language Server implements the Language Server Protocol (LSP) to provide IDE features including code completion, hover information, go-to-definition, diagnostics, and code actions. It enables Gleam language support in LSP-compatible editors such as Visual Studio Code, Vim/Neovim, Emacs, and others.

## Crate Structure

The language server functionality is distributed across the workspace to separate core logic from CLI integration:

| Crate | Purpose |
|-------|---------|
| `gleam-language-server` | Core LSP implementation, message routing, and engine logic. |
| `compiler-cli` | CLI entry point (`gleam lsp`), stdio transport setup, and build locking. |
| `compiler-core` | Underlying compiler logic, AST structures, and type inference used by the server. |

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/code_action.rs:7-32]()

## Entry Point and Transport

The language server is invoked via the `gleam lsp` command [compiler-cli/src/lib.rs:172-177](). It uses a stdio-based transport for communication, where JSON-RPC messages are exchanged over standard input and output.

**LSP Startup Flow**
```mermaid
flowchart LR
    CLI["gleam lsp command"] --> Main["lsp::main()"]
    Main["lsp::main()"] --> Connection["lsp_server::Connection::stdio()"]
    Connection --> LSServer["LanguageServer::new()"]
    LSServer --> Run["server.run()"]
    Run --> IOThreads["I/O threads (stdin/stdout)"]
    
    IOThreads -->|"Read LSP messages"| LSServer
    LSServer -->|"Write LSP responses"| IOThreads
```

The initialization process sets up the `LanguageServerEngine`, which handles the heavy lifting of compilation and feature resolution [language-server/src/engine.rs:133-176]().

Sources: [language-server/src/engine.rs:133-176](), [compiler-cli/src/lib.rs:172-177]()

## Architecture Overview

The Language Server architecture is designed to handle multiple projects by routing requests to specific project engines.

**LSP System Components**
```mermaid
flowchart TD
    subgraph Transport["Transport Layer"]
        Stdin["stdin"] --> Connection["lsp_server::Connection"]
        Connection --> Stdout["stdout"]
    end
    
    Connection <--> LS["LanguageServer (State & Loop)"]
    LS --> Router["Router (Project Management)"]
    
    subgraph ProjectEngines["Project Engines"]
        Router --> Engine["LanguageServerEngine"]
    end
    
    Engine --> Compiler["LspProjectCompiler"]
    Engine --> Features["LSP Features"]
    
    subgraph Features["LSP Features"]
        Completer["Completer"]
        CodeActions["CodeActionBuilder"]
        Refs["FindVariableReferences"]
    end
```

For details on the internal structure and message routing, see [LSP Server Architecture](#6.1).

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/engine.rs:150-152]()

## Key Components

### LanguageServerEngine
This is the core logic provider for a single Gleam project. It maintains the compilation state using an `LspProjectCompiler` [language-server/src/engine.rs:105-105]() and provides methods for every LSP feature. It manages `hex_deps` [language-server/src/engine.rs:117-117]() to provide documentation links and uses a `progress_reporter` [language-server/src/engine.rs:113-113]() to notify the client of background tasks.

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/engine.rs:178-180]()

### LspProjectCompiler
A specialized compiler wrapper that supports repeat compilation of the root package within the LSP context [language-server/src/engine.rs:101-105](). It tracks `modules_compiled_since_last_feedback` [language-server/src/engine.rs:107-107]() to efficiently update diagnostics.

Sources: [language-server/src/engine.rs:101-107](), [language-server/src/engine.rs:183-189]()

### CodeActionBuilder
A helper utility used to construct `lsp_types::CodeAction` objects [language-server/src/code_action.rs:56-58](). It simplifies the process of attaching `TextEdit` changes [language-server/src/code_action.rs:82-90]() and setting action metadata like `is_preferred` [language-server/src/code_action.rs:101-104]().

Sources: [language-server/src/code_action.rs:56-109]()

## Language Features

### Code Completion
The server provides context-aware completions. It uses the `Completer` struct [language-server/src/engine.rs:68-68]() to suggest variables, module functions, types, and record fields based on the cursor position and the current `TypedModule` state.

For details, see [Code Completion](#6.2).

Sources: [language-server/src/engine.rs:68-68](), [language-server/src/engine.rs:31-35]()

### Code Actions and Refactoring
Gleam supports a wide array of automated refactorings [language-server/src/tests/action.rs:167-200](). These include complex transformations like `GenerateDynamicDecoder` [language-server/src/code_action.rs:182-182](), which generates a full decoder function for a custom type, and `RedundantTupleInCaseSubject` [language-server/src/code_action.rs:183-190](), which flattens nested tuples in pattern matching.

**Code Action Dispatch**
```mermaid
flowchart TD
    Req["LSP CodeAction Request"] --> Engine["LanguageServerEngine::code_actions"]
    Engine --> Builder["CodeActionBuilder"]
    
    subgraph Actions["Available Actions"]
        Decoder["GenerateDynamicDecoder"]
        Extract["ExtractVariable / ExtractFunction"]
        Imports["RemoveUnusedImports"]
        Annotations["AddAnnotations"]
    end
    
    Actions --> Builder
    Builder --> Resp["LSP CodeAction Response"]
```

For details, see [Code Actions and Refactoring](#6.3).

Sources: [language-server/src/code_action.rs:183-200](), [language-server/src/tests/action.rs:167-200]()

### Diagnostics and Navigation
Real-time feedback is provided via compilation diagnostics. Navigation features like "Find References" use `FindVariableReferences` [language-server/src/engine.rs:71-71]() and `reference_for_ast_node` [language-server/src/reference.rs:79-82]() to scan the AST for occurrences of local variables or module-level entities.

**Reference Tracking**
```mermaid
flowchart TD
    UserReq["LSP References Request"] --> FindRef["FindVariableReferences"]
    FindRef --> Visit["ast::visit::Visit"]
    
    subgraph Entities["Code Entity Space"]
        Var["ValueConstructorVariant::LocalVariable"]
        ModVal["ValueConstructorVariant::ModuleFn"]
        ModType["Referenced::ModuleType"]
    end
    
    Visit --> Entities
    Entities --> Locs["List of Location"]
    Locs --> UserReq
```

For details, see [Diagnostics and Navigation](#6.4).

Sources: [language-server/src/reference.rs:28-77](), [language-server/src/reference.rs:79-181](), [compiler-core/src/reference.rs:117-121]()

## Build Locking and Concurrency

The LSP integrates with the compiler's `BuildLock` system to safely perform incremental builds. The `LanguageServerEngine` initializes a locker via `io.inner().make_locker(&paths, config.target)` [language-server/src/engine.rs:139-139]() to ensure that background compilation does not conflict with external CLI commands.

Sources: [language-server/src/engine.rs:139-139](), [compiler-cli/src/lib.rs:65-65]()

---

