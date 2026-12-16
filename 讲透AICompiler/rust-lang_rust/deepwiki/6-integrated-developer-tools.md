<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 6 Integrated Developer Tools · fetched 2026-11-17 -->

# Integrated Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/miri/rust-version](src/tools/miri/rust-version)
- [src/tools/rust-analyzer/Cargo.lock](src/tools/rust-analyzer/Cargo.lock)
- [src/tools/rust-analyzer/Cargo.toml](src/tools/rust-analyzer/Cargo.toml)
- [src/tools/rust-analyzer/crates/base-db/Cargo.toml](src/tools/rust-analyzer/crates/base-db/Cargo.toml)
- [src/tools/rust-analyzer/crates/base-db/src/change.rs](src/tools/rust-analyzer/crates/base-db/src/change.rs)
- [src/tools/rust-analyzer/crates/cfg/Cargo.toml](src/tools/rust-analyzer/crates/cfg/Cargo.toml)
- [src/tools/rust-analyzer/crates/hir-def/Cargo.toml](src/tools/rust-analyzer/crates/hir-def/Cargo.toml)
- [src/tools/rust-analyzer/crates/hir-expand/Cargo.toml](src/tools/rust-analyzer/crates/hir-expand/Cargo.toml)
- [src/tools/rust-analyzer/crates/hir-ty/Cargo.toml](src/tools/rust-analyzer/crates/hir-ty/Cargo.toml)
- [src/tools/rust-analyzer/crates/hir/Cargo.toml](src/tools/rust-analyzer/crates/hir/Cargo.toml)
- [src/tools/rust-analyzer/crates/hir/src/db.rs](src/tools/rust-analyzer/crates/hir/src/db.rs)
- [src/tools/rust-analyzer/crates/ide-assists/Cargo.toml](src/tools/rust-analyzer/crates/ide-assists/Cargo.toml)
- [src/tools/rust-analyzer/crates/ide-completion/Cargo.toml](src/tools/rust-analyzer/crates/ide-completion/Cargo.toml)
- [src/tools/rust-analyzer/crates/ide-db/Cargo.toml](src/tools/rust-analyzer/crates/ide-db/Cargo.toml)
- [src/tools/rust-analyzer/crates/ide-db/src/apply_change.rs](src/tools/rust-analyzer/crates/ide-db/src/apply_change.rs)
- [src/tools/rust-analyzer/crates/ide-diagnostics/Cargo.toml](src/tools/rust-analyzer/crates/ide-diagnostics/Cargo.toml)
- [src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/inactive_code.rs](src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/inactive_code.rs)
- [src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/no_such_field.rs](src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/no_such_field.rs)
- [src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/private_field.rs](src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/private_field.rs)
- [src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/trait_impl_redundant_assoc_item.rs](src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/trait_impl_redundant_assoc_item.rs)
- [src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/unresolved_field.rs](src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/unresolved_field.rs)
- [src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/unresolved_method.rs](src/tools/rust-analyzer/crates/ide-diagnostics/src/handlers/unresolved_method.rs)
- [src/tools/rust-analyzer/crates/ide-ssr/Cargo.toml](src/tools/rust-analyzer/crates/ide-ssr/Cargo.toml)
- [src/tools/rust-analyzer/crates/ide-ssr/src/lib.rs](src/tools/rust-analyzer/crates/ide-ssr/src/lib.rs)
- [src/tools/rust-analyzer/crates/ide-ssr/src/search.rs](src/tools/rust-analyzer/crates/ide-ssr/src/search.rs)
- [src/tools/rust-analyzer/crates/ide-ssr/src/tests.rs](src/tools/rust-analyzer/crates/ide-ssr/src/tests.rs)
- [src/tools/rust-analyzer/crates/ide/Cargo.toml](src/tools/rust-analyzer/crates/ide/Cargo.toml)
- [src/tools/rust-analyzer/crates/ide/src/annotations/fn_references.rs](src/tools/rust-analyzer/crates/ide/src/annotations/fn_references.rs)
- [src/tools/rust-analyzer/crates/ide/src/ssr.rs](src/tools/rust-analyzer/crates/ide/src/ssr.rs)
- [src/tools/rust-analyzer/crates/load-cargo/Cargo.toml](src/tools/rust-analyzer/crates/load-cargo/Cargo.toml)
- [src/tools/rust-analyzer/crates/parser/Cargo.toml](src/tools/rust-analyzer/crates/parser/Cargo.toml)
- [src/tools/rust-analyzer/crates/paths/Cargo.toml](src/tools/rust-analyzer/crates/paths/Cargo.toml)
- [src/tools/rust-analyzer/crates/profile/Cargo.toml](src/tools/rust-analyzer/crates/profile/Cargo.toml)
- [src/tools/rust-analyzer/crates/profile/src/memory_usage.rs](src/tools/rust-analyzer/crates/profile/src/memory_usage.rs)
- [src/tools/rust-analyzer/crates/profile/src/stop_watch.rs](src/tools/rust-analyzer/crates/profile/src/stop_watch.rs)
- [src/tools/rust-analyzer/crates/project-model/Cargo.toml](src/tools/rust-analyzer/crates/project-model/Cargo.toml)
- [src/tools/rust-analyzer/crates/rust-analyzer/Cargo.toml](src/tools/rust-analyzer/crates/rust-analyzer/Cargo.toml)
- [src/tools/rust-analyzer/crates/rust-analyzer/src/lib.rs](src/tools/rust-analyzer/crates/rust-analyzer/src/lib.rs)
- [src/tools/rust-analyzer/crates/rust-analyzer/src/task_pool.rs](src/tools/rust-analyzer/crates/rust-analyzer/src/task_pool.rs)
- [src/tools/rust-analyzer/crates/stdx/Cargo.toml](src/tools/rust-analyzer/crates/stdx/Cargo.toml)
- [src/tools/rust-analyzer/crates/stdx/src/lib.rs](src/tools/rust-analyzer/crates/stdx/src/lib.rs)
- [src/tools/rust-analyzer/crates/stdx/src/thread.rs](src/tools/rust-analyzer/crates/stdx/src/thread.rs)
- [src/tools/rust-analyzer/crates/stdx/src/thread/pool.rs](src/tools/rust-analyzer/crates/stdx/src/thread/pool.rs)
- [src/tools/rust-analyzer/crates/syntax/Cargo.toml](src/tools/rust-analyzer/crates/syntax/Cargo.toml)
- [src/tools/rust-analyzer/crates/vfs-notify/Cargo.toml](src/tools/rust-analyzer/crates/vfs-notify/Cargo.toml)
- [src/tools/rust-analyzer/crates/vfs-notify/src/lib.rs](src/tools/rust-analyzer/crates/vfs-notify/src/lib.rs)
- [src/tools/rust-analyzer/crates/vfs/src/lib.rs](src/tools/rust-analyzer/crates/vfs/src/lib.rs)
- [src/tools/rust-analyzer/crates/vfs/src/loader.rs](src/tools/rust-analyzer/crates/vfs/src/loader.rs)

</details>



The `rust-lang/rust` repository includes not only the core Rust compiler (`rustc`) and standard library but also several integrated developer tools that augment the Rust development experience. These tools leverage the compiler’s internals—such as parsing, type checking, and the MIR representation—to provide advanced features including IDE support, runtime analysis, code formatting, and linting.

This page gives a high-level overview of the major integrated developer tools bundled alongside the compiler:

- **rust-analyzer**: IDE support and language server [src/tools/rust-analyzer/crates/rust-analyzer/src/main_loop.rs:41-72]()
- **Miri**: MIR interpreter and undefined behavior detector [src/tools/miri/src/machine.rs:1-20]()
- **rustfmt**: Rust code formatter
- **Clippy**: Linting tool to catch common mistakes and improve code quality [compiler/rustc_lint/src/lib.rs:140-149]()

Each tool is described briefly with pointers to its own dedicated child page for deeper architectural details.

---

## Rust Analyzer: IDE Support

`rust-analyzer` is a Language Server Protocol (LSP) server tailored for Rust. It provides rich editor features such as code completion, goto-definition, diagnostics, inline documentation, refactoring support, and macro expansion integration. The tool supports popular editors including VS Code, Neovim, and Emacs.

Within the `rust-lang/rust` repository, a synchronized mirror of `rust-analyzer` is maintained under `src/tools/rust-analyzer` to align its development tightly with `rustc` internals. The LSP server core is managed by a main loop that processes editor requests, manages server state, and orchestrates background tasks like incremental Flycheck diagnostics. The server-wide state and workspace configuration are tracked in `GlobalState`, enabling coordination between virtual file system updates and compiler analyses [src/tools/rust-analyzer/crates/rust-analyzer/src/main_loop.rs:41-72](), [src/tools/rust-analyzer/crates/rust-analyzer/src/global_state.rs]().

Rust Analyzer models Cargo projects and their dependencies via the `ProjectWorkspace` abstraction layer, basing on a `CrateGraph` that reflects the compilation units and crate relations [src/tools/rust-analyzer/crates/project-model/src/workspace.rs:55-74](). This work feeds into layered compiler representations, most notably the High-level Intermediate Representation (HIR) provided by the `hir` crate. The HIR offers an object-oriented abstraction for semantic information about the code, bridging syntax trees with name resolution, macro expansion, and type inference results [src/tools/rust-analyzer/crates/hir/src/lib.rs:1-19]().

### Semantic Mapping in Rust Analyzer

```mermaid
graph TD
    ST["syntax::SyntaxNode"] -->|analyzed by| SEM["semantics::Semantics"]
    SEM -->|resolves paths to| PR["semantics::PathResolution"]
    PR -->|points to| MD["hir::ModuleDef"]
    PR -->|points to| LC["hir::Local"]
    PR -->|points to| TP["hir::TypeParam"]

    MD --> ADT["hir::Adt"]
    MD --> FN["hir::Function"]

    SEM -->|provides| TI["semantics::TypeInfo"]
    TI -->|original type| TY["hir::Type"]
    TI -->|adjusted type| ATY["hir::Type"]

    subgraph "hir crate"
        MD; LC; TP; ADT; FN; TY;
    end
```
*Figure 1: Mapping syntax nodes to semantic entities in `rust-analyzer`.*

Sources:
- [src/tools/rust-analyzer/crates/rust-analyzer/src/main_loop.rs:41-72]()
- [src/tools/rust-analyzer/crates/rust-analyzer/src/global_state.rs]()
- [src/tools/rust-analyzer/crates/project-model/src/workspace.rs:55-74]()
- [src/tools/rust-analyzer/crates/hir/src/lib.rs:1-19]()

For comprehensive details on rust-analyzer’s architecture as an LSP server—including the main loop, global server state, workspace model, layered HIR (including `hir-def` for definitions and `hir-ty` for inference), syntax handling, IDE crates for code completions, assists, hover info, macro support via the proc-macro server, and editor integration—please see the dedicated child page [Rust Analyzer](#6.1).

---

## Miri: MIR Interpreter and UB Detector

Miri is an interpreter for Rust’s Mid-level Intermediate Representation (MIR), designed to detect Undefined Behavior (UB) during runtime analysis of Rust programs. It serves as a dynamic analysis tool that can run binaries and tests to detect safety violations that static analysis or the compiler alone might miss.

Some of Miri’s primary capabilities include:

- Detecting out-of-bounds memory accesses and use-after-free conditions
- Identifying invalid use of uninitialized or improperly aligned data
- Checking violations of pointer aliasing rules through Stacked Borrows and Tree Borrows
- Catching invalid enum discriminants and malformed primitive values
- Data race detection with partial weak memory model emulation
- Reporting memory leaks where allocated memory is unreachable from any references

Miri builds on top of the `rustc_const_eval` infrastructure for constant evaluation but extends it by implementing the `Machine` trait, which manages the interpretation of MIR instructions, the memory model, provenance, and borrow checking [src/tools/miri/src/machine.rs:1-20](), [src/tools/miri/src/lib.rs:104-111](). Its borrow tracking is implemented through specialized components like stacked borrows and tree borrows. Miri also implements shims to emulate foreign function calls, system calls, environment variables, and file I/O in a deterministic or isolated manner [src/tools/miri/src/shims/foreign_items.rs:171-174]().

Cross-interpretation features allow Miri to run code on various simulated architectures and endianness, aiding in portability and correctness testing [src/tools/miri/rust-version:1]().

### Miri Interpreter Architecture

```mermaid
graph TD
    ECX["miri::MiriInterpCx"] -->|implements| MC["rustc_const_eval::Machine"]
    ECX --> BT["miri::borrow_tracker::BorrowTracker"]
    BT --> SB["miri::borrow_tracker::stacked_borrows::StackedBorrows"]
    BT --> TB["miri::borrow_tracker::tree_borrows::TreeBorrows"]
    ECX --> TM["miri::concurrency::thread::ThreadManager"]
    ECX --> AL["miri::alloc_addresses::AllocationAddressSpace"]
    ECX --> SH["miri::shims::foreign_items"]

    subgraph "miri crate"
        BT; TM; AL; SH; SB; TB;
    end
```
*Figure 2: Core components of the Miri interpreter engine.*

Sources:
- [src/tools/miri/src/machine.rs:1-20]()
- [src/tools/miri/src/lib.rs:104-111]()
- [src/tools/miri/src/shims/foreign_items.rs:171-174]()
- [src/tools/miri/rust-version:1]()

For extensive coverage of Miri’s internals such as its MIR machine trait implementation, the const evaluator integration, memory and provenance model, borrow tracking, concurrency and data-race detection, cargo integration via `cargo-miri`, scripting tools, its test infrastructure, and experimental features like the Priroda debugger frontend, consult the child page [Miri: MIR Interpreter and UB Detector](#6.2).

---

## Rustfmt: Code Formatter

`rustfmt` is the official Rust code formatter that enforces style consistency across Rust codebases. It applies an idempotent formatting step using a visitor-based approach, ensuring suspicious or incorrect formatting is eliminated while respecting Rust syntax complexity.

`rustfmt` leverages the compiler's parser (`rustc_parse`) to parse Rust code into an Abstract Syntax Tree (AST). It then formats various AST components including items, expressions, types, patterns, and macros based on configuration options defined in `rustfmt.toml` or via command-line arguments.

This close integration with the compiler’s parsing stage allows `rustfmt` to handle macros and complex syntax accurately. It uses visitor patterns to traverse the syntax tree and apply formatting consistently based on the rules chosen in the configuration system.

Sources:
- [src/tools/rust-fmt/src/lib.rs]()

Additional details on `rustfmt`’s architecture—including parse session handling, configuration, visitor-based formatting algorithms, macro support, and compiler parser integration—can be found in the child page [Rustfmt: Code Formatter](#6.3).

---

## Clippy: Lint Collection

`Clippy` is a comprehensive linting tool built on top of the Rust compiler’s linting infrastructure. It includes a wide variety of lints aimed at improving correctness, code style, performance, complexity, and adherence to Rust best practices.

Clippy registers its lints through the `LintStore`, and implements the `EarlyLintPass` and `LateLintPass` traits to analyze the code during various compilation phases [compiler/rustc_lint/src/lib.rs:140-149](), [compiler/rustc_lint/src/context.rs:140-143](). The lints provide user-friendly diagnostics and suggestions with applicable fixes, helping developers catch common mistakes and improve code quality early.

Configuration of Clippy can be customized with `clippy.toml`, including gating certain lints by MSRV (Minimum Supported Rust Version) to preserve compatibility across Rust releases.

### Lint System Architecture

```mermaid
graph TD
    LS["rustc_lint::LintStore"] -->|registers| LP["rustc_lint::EarlyLintPass / LateLintPass"]
    LP -->|analyzes code using| LC["rustc_lint::LateContext / EarlyContext"]
    LC -->|emits| DIAG["rustc_lint::lints::Diagnostic"]
    DIAG -->|includes| SUGG["rustc_errors::Applicability"]

    subgraph "rustc_lint crate"
        LS; LP; LC; DIAG;
    end
```
*Figure 3: Integration of lints within the `rustc_lint` compiler framework.*

Sources:
- [compiler/rustc_lint/src/lib.rs:140-149]()
- [compiler/rustc_lint/src/context.rs:140-143]()

For a deep dive into Clippy’s architecture—including lint registration, the `clippy_utils` helper library, `clippy_dev` tooling for lint development, configuration, and lint categories—see the child page [Clippy: Lint Collection](#6.4).

---

## Summary

These integrated developer tools collectively enhance Rust’s ecosystem by providing:

- IDE-level semantic features and editor integrations (`rust-analyzer`)
- Runtime correctness and undefined behavior detection (`Miri`)
- Enforced code formatting for style consistency (`rustfmt`)
- Extensive static analysis and linting (`Clippy`)

All rely heavily on compiler internals and intermediate representations to provide precise and robust tooling closely aligned with the Rust compiler infrastructure. They are maintained as part of the main `rust-lang/rust` repository, ensuring tight synchronization and quality.

For detailed architectural information, visit the respective child pages:

- [Rust Analyzer](#6.1)
- [Miri: MIR Interpreter and UB Detector](#6.2)
- [Rustfmt: Code Formatter](#6.3)
- [Clippy: Lint Collection](#6.4)

Sources:
- [src/tools/rust-analyzer/crates/rust-analyzer/src/main_loop.rs:41-72]()
- [src/tools/miri/src/lib.rs:104-111]()
- [compiler/rustc_lint/src/lib.rs:140-149]()

---

