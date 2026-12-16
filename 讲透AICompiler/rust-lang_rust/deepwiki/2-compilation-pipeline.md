<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 2 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/rustc_ast/src/ast.rs](compiler/rustc_ast/src/ast.rs)
- [compiler/rustc_ast/src/ast_traits.rs](compiler/rustc_ast/src/ast_traits.rs)
- [compiler/rustc_ast/src/mut_visit.rs](compiler/rustc_ast/src/mut_visit.rs)
- [compiler/rustc_ast/src/token.rs](compiler/rustc_ast/src/token.rs)
- [compiler/rustc_ast/src/tokenstream.rs](compiler/rustc_ast/src/tokenstream.rs)
- [compiler/rustc_ast/src/visit.rs](compiler/rustc_ast/src/visit.rs)
- [compiler/rustc_ast_lowering/src/asm.rs](compiler/rustc_ast_lowering/src/asm.rs)
- [compiler/rustc_ast_lowering/src/block.rs](compiler/rustc_ast_lowering/src/block.rs)
- [compiler/rustc_ast_lowering/src/contract.rs](compiler/rustc_ast_lowering/src/contract.rs)
- [compiler/rustc_ast_lowering/src/expr.rs](compiler/rustc_ast_lowering/src/expr.rs)
- [compiler/rustc_ast_lowering/src/expr/closure.rs](compiler/rustc_ast_lowering/src/expr/closure.rs)
- [compiler/rustc_ast_lowering/src/index.rs](compiler/rustc_ast_lowering/src/index.rs)
- [compiler/rustc_ast_lowering/src/item.rs](compiler/rustc_ast_lowering/src/item.rs)
- [compiler/rustc_ast_lowering/src/lib.rs](compiler/rustc_ast_lowering/src/lib.rs)
- [compiler/rustc_ast_lowering/src/pat.rs](compiler/rustc_ast_lowering/src/pat.rs)
- [compiler/rustc_ast_lowering/src/path.rs](compiler/rustc_ast_lowering/src/path.rs)
- [compiler/rustc_ast_pretty/src/lib.rs](compiler/rustc_ast_pretty/src/lib.rs)
- [compiler/rustc_ast_pretty/src/pp.rs](compiler/rustc_ast_pretty/src/pp.rs)
- [compiler/rustc_ast_pretty/src/pp/ring.rs](compiler/rustc_ast_pretty/src/pp/ring.rs)
- [compiler/rustc_ast_pretty/src/pprust/state.rs](compiler/rustc_ast_pretty/src/pprust/state.rs)
- [compiler/rustc_ast_pretty/src/pprust/state/expr.rs](compiler/rustc_ast_pretty/src/pprust/state/expr.rs)
- [compiler/rustc_ast_pretty/src/pprust/state/fixup.rs](compiler/rustc_ast_pretty/src/pprust/state/fixup.rs)
- [compiler/rustc_ast_pretty/src/pprust/state/item.rs](compiler/rustc_ast_pretty/src/pprust/state/item.rs)
- [compiler/rustc_ast_pretty/src/pprust/tests.rs](compiler/rustc_ast_pretty/src/pprust/tests.rs)
- [compiler/rustc_attr_ir/src/target.rs](compiler/rustc_attr_ir/src/target.rs)
- [compiler/rustc_attr_parsing/src/attributes/non_exhaustive.rs](compiler/rustc_attr_parsing/src/attributes/non_exhaustive.rs)
- [compiler/rustc_codegen_llvm/src/attributes.rs](compiler/rustc_codegen_llvm/src/attributes.rs)
- [compiler/rustc_codegen_ssa/src/codegen_attrs.rs](compiler/rustc_codegen_ssa/src/codegen_attrs.rs)
- [compiler/rustc_driver_impl/src/lib.rs](compiler/rustc_driver_impl/src/lib.rs)
- [compiler/rustc_errors/src/annotate_snippet_emitter_writer.rs](compiler/rustc_errors/src/annotate_snippet_emitter_writer.rs)
- [compiler/rustc_errors/src/decorate_diag.rs](compiler/rustc_errors/src/decorate_diag.rs)
- [compiler/rustc_errors/src/diagnostic.rs](compiler/rustc_errors/src/diagnostic.rs)
- [compiler/rustc_errors/src/diagnostic_impls.rs](compiler/rustc_errors/src/diagnostic_impls.rs)
- [compiler/rustc_errors/src/emitter.rs](compiler/rustc_errors/src/emitter.rs)
- [compiler/rustc_errors/src/json.rs](compiler/rustc_errors/src/json.rs)
- [compiler/rustc_errors/src/json/tests.rs](compiler/rustc_errors/src/json/tests.rs)
- [compiler/rustc_errors/src/lib.rs](compiler/rustc_errors/src/lib.rs)
- [compiler/rustc_expand/src/mbe/transcribe.rs](compiler/rustc_expand/src/mbe/transcribe.rs)
- [compiler/rustc_hir/src/hir.rs](compiler/rustc_hir/src/hir.rs)
- [compiler/rustc_hir/src/intravisit.rs](compiler/rustc_hir/src/intravisit.rs)
- [compiler/rustc_hir_analysis/src/collect/resolve_bound_vars.rs](compiler/rustc_hir_analysis/src/collect/resolve_bound_vars.rs)
- [compiler/rustc_hir_pretty/src/lib.rs](compiler/rustc_hir_pretty/src/lib.rs)
- [compiler/rustc_interface/src/interface.rs](compiler/rustc_interface/src/interface.rs)
- [compiler/rustc_interface/src/passes.rs](compiler/rustc_interface/src/passes.rs)
- [compiler/rustc_interface/src/queries.rs](compiler/rustc_interface/src/queries.rs)
- [compiler/rustc_interface/src/tests.rs](compiler/rustc_interface/src/tests.rs)
- [compiler/rustc_interface/src/util.rs](compiler/rustc_interface/src/util.rs)
- [compiler/rustc_middle/src/middle/codegen_fn_attrs.rs](compiler/rustc_middle/src/middle/codegen_fn_attrs.rs)
- [compiler/rustc_parse/src/parser/attr.rs](compiler/rustc_parse/src/parser/attr.rs)
- [compiler/rustc_parse/src/parser/attr_wrapper.rs](compiler/rustc_parse/src/parser/attr_wrapper.rs)
- [compiler/rustc_parse/src/parser/diagnostics.rs](compiler/rustc_parse/src/parser/diagnostics.rs)
- [compiler/rustc_parse/src/parser/expr.rs](compiler/rustc_parse/src/parser/expr.rs)
- [compiler/rustc_parse/src/parser/item.rs](compiler/rustc_parse/src/parser/item.rs)
- [compiler/rustc_parse/src/parser/mod.rs](compiler/rustc_parse/src/parser/mod.rs)
- [compiler/rustc_parse/src/parser/nonterminal.rs](compiler/rustc_parse/src/parser/nonterminal.rs)
- [compiler/rustc_parse/src/parser/pat.rs](compiler/rustc_parse/src/parser/pat.rs)
- [compiler/rustc_parse/src/parser/path.rs](compiler/rustc_parse/src/parser/path.rs)
- [compiler/rustc_parse/src/parser/stmt.rs](compiler/rustc_parse/src/parser/stmt.rs)
- [compiler/rustc_parse/src/parser/tests.rs](compiler/rustc_parse/src/parser/tests.rs)
- [compiler/rustc_parse/src/parser/ty.rs](compiler/rustc_parse/src/parser/ty.rs)
- [compiler/rustc_resolve/src/build_reduced_graph.rs](compiler/rustc_resolve/src/build_reduced_graph.rs)
- [compiler/rustc_resolve/src/check_unused.rs](compiler/rustc_resolve/src/check_unused.rs)
- [compiler/rustc_resolve/src/def_collector.rs](compiler/rustc_resolve/src/def_collector.rs)
- [compiler/rustc_resolve/src/effective_visibilities.rs](compiler/rustc_resolve/src/effective_visibilities.rs)
- [compiler/rustc_resolve/src/ident.rs](compiler/rustc_resolve/src/ident.rs)
- [compiler/rustc_resolve/src/imports.rs](compiler/rustc_resolve/src/imports.rs)
- [compiler/rustc_resolve/src/late.rs](compiler/rustc_resolve/src/late.rs)
- [compiler/rustc_resolve/src/late/diagnostics.rs](compiler/rustc_resolve/src/late/diagnostics.rs)
- [compiler/rustc_resolve/src/lib.rs](compiler/rustc_resolve/src/lib.rs)
- [compiler/rustc_resolve/src/macros.rs](compiler/rustc_resolve/src/macros.rs)
- [compiler/rustc_session/src/config.rs](compiler/rustc_session/src/config.rs)
- [compiler/rustc_session/src/options.rs](compiler/rustc_session/src/options.rs)
- [compiler/rustc_session/src/parse.rs](compiler/rustc_session/src/parse.rs)
- [compiler/rustc_session/src/session.rs](compiler/rustc_session/src/session.rs)
- [src/librustdoc/clean/render_macro_matchers.rs](src/librustdoc/clean/render_macro_matchers.rs)
- [src/librustdoc/config.rs](src/librustdoc/config.rs)
- [src/librustdoc/core.rs](src/librustdoc/core.rs)
- [src/librustdoc/doctest.rs](src/librustdoc/doctest.rs)
- [src/librustdoc/doctest/extracted.rs](src/librustdoc/doctest/extracted.rs)
- [src/librustdoc/doctest/make.rs](src/librustdoc/doctest/make.rs)
- [src/librustdoc/doctest/markdown.rs](src/librustdoc/doctest/markdown.rs)
- [src/librustdoc/doctest/runner.rs](src/librustdoc/doctest/runner.rs)
- [src/librustdoc/doctest/rust.rs](src/librustdoc/doctest/rust.rs)
- [src/librustdoc/doctest/tests.rs](src/librustdoc/doctest/tests.rs)
- [src/librustdoc/externalfiles.rs](src/librustdoc/externalfiles.rs)
- [src/librustdoc/html/markdown.rs](src/librustdoc/html/markdown.rs)
- [src/librustdoc/html/markdown/tests.rs](src/librustdoc/html/markdown/tests.rs)
- [src/librustdoc/lib.rs](src/librustdoc/lib.rs)
- [src/librustdoc/markdown.rs](src/librustdoc/markdown.rs)
- [src/librustdoc/passes/lint/check_code_block_syntax.rs](src/librustdoc/passes/lint/check_code_block_syntax.rs)
- [src/librustdoc/theme.rs](src/librustdoc/theme.rs)
- [src/tools/clippy/clippy_lints/src/unnested_or_patterns.rs](src/tools/clippy/clippy_lints/src/unnested_or_patterns.rs)
- [src/tools/clippy/clippy_utils/src/ast_utils/mod.rs](src/tools/clippy/clippy_utils/src/ast_utils/mod.rs)
- [src/tools/rustfmt/src/attr.rs](src/tools/rustfmt/src/attr.rs)
- [src/tools/rustfmt/src/expr.rs](src/tools/rustfmt/src/expr.rs)
- [src/tools/rustfmt/src/items.rs](src/tools/rustfmt/src/items.rs)
- [src/tools/rustfmt/src/matches.rs](src/tools/rustfmt/src/matches.rs)
- [src/tools/rustfmt/src/overflow.rs](src/tools/rustfmt/src/overflow.rs)
- [src/tools/rustfmt/src/parse/session.rs](src/tools/rustfmt/src/parse/session.rs)
- [src/tools/rustfmt/src/patterns.rs](src/tools/rustfmt/src/patterns.rs)
- [src/tools/rustfmt/src/utils.rs](src/tools/rustfmt/src/utils.rs)
- [src/tools/rustfmt/src/visitor.rs](src/tools/rustfmt/src/visitor.rs)
- [src/tools/rustfmt/tests/source/pattern.rs](src/tools/rustfmt/tests/source/pattern.rs)
- [src/tools/rustfmt/tests/source/postfix-match/pf-match.rs](src/tools/rustfmt/tests/source/postfix-match/pf-match.rs)
- [src/tools/rustfmt/tests/target/pattern.rs](src/tools/rustfmt/tests/target/pattern.rs)
- [src/tools/rustfmt/tests/target/postfix-match/pf-match.rs](src/tools/rustfmt/tests/target/postfix-match/pf-match.rs)
- [tests/rustdoc-ui/doctest/edition-2024-error-output.rs](tests/rustdoc-ui/doctest/edition-2024-error-output.rs)
- [tests/rustdoc-ui/doctest/edition-2024-error-output.stdout](tests/rustdoc-ui/doctest/edition-2024-error-output.stdout)
- [tests/rustdoc-ui/extract-doctests-result.rs](tests/rustdoc-ui/extract-doctests-result.rs)
- [tests/rustdoc-ui/extract-doctests-result.stdout](tests/rustdoc-ui/extract-doctests-result.stdout)
- [tests/rustdoc-ui/extract-doctests.rs](tests/rustdoc-ui/extract-doctests.rs)
- [tests/rustdoc-ui/extract-doctests.stdout](tests/rustdoc-ui/extract-doctests.stdout)
- [tests/rustdoc-ui/remap-path-prefix-failed-doctest-output.stdout](tests/rustdoc-ui/remap-path-prefix-failed-doctest-output.stdout)
- [tests/rustdoc-ui/remap-path-prefix-invalid-doctest.stdout](tests/rustdoc-ui/remap-path-prefix-invalid-doctest.stdout)
- [tests/rustdoc-ui/remap-path-prefix-passed-doctest-output.stdout](tests/rustdoc-ui/remap-path-prefix-passed-doctest-output.stdout)
- [tests/ui-fulldeps/auxiliary/parser.rs](tests/ui-fulldeps/auxiliary/parser.rs)
- [tests/ui-fulldeps/mod_dir_path_canonicalized.rs](tests/ui-fulldeps/mod_dir_path_canonicalized.rs)
- [tests/ui-fulldeps/pprust-expr-roundtrip.rs](tests/ui-fulldeps/pprust-expr-roundtrip.rs)
- [tests/ui-fulldeps/pprust-parenthesis-insertion.rs](tests/ui-fulldeps/pprust-parenthesis-insertion.rs)
- [tests/ui/macros/stringify.rs](tests/ui/macros/stringify.rs)
- [tests/ui/macros/trace_faulty_macros.rs](tests/ui/macros/trace_faulty_macros.rs)
- [tests/ui/macros/trace_faulty_macros.stderr](tests/ui/macros/trace_faulty_macros.stderr)

</details>



## Purpose and Scope

This page gives a high-level map of how `rustc` processes Rust source, from compiler entry and parsing through analysis and code generation. It names the principal compiler crates and links to child pages for phase details. The driver entry point and the interface’s parsing and expansion flow are visible in `rustc_driver_impl` and `rustc_interface` [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_interface/src/passes.rs:131-168]().

Sources: [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_interface/src/passes.rs:131-168]()

## Compilation Pipeline Overview

Compilation moves through representations and analyses: the driver obtains input and configuration, parsing builds an AST, expansion and resolution prepare the crate for lowering, and later compiler phases analyze and transform it before backend code generation. The interface’s early phases explicitly include `cfg` processing, syntax expansion, test-harness synthesis, standard-library/prelude injection, and name resolution. `rustc_parse` produces an AST crate, while `rustc_ast_lowering` provides the `lower_to_hir` provider [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_interface/src/passes.rs:131-168](), [compiler/rustc_ast_lowering/src/lib.rs:102-107]().

**Diagram: Pipeline phases and code entities**

```mermaid
graph TB
    Source["Rust source"]
    Driver["rustc_driver_impl::compiler_entrypoint"]
    Parse["rustc_interface::passes::parse"]
    Parser["rustc_parse::Parser"]
    AST["rustc_ast::Crate"]
    Expand["rustc_interface::passes::configure_and_expand"]
    Resolve["rustc_resolve"]
    Lower["rustc_ast_lowering::lower_to_hir"]
    HIR["rustc_hir"]
    Analysis["HIR analysis and type checking"]
    MIR["MIR building and borrow checking"]
    Transform["MIR transformation and optimization"]
    Backend["rustc_codegen_ssa and codegen backend"]
    Output["Machine-code and linked outputs"]

    Source --> Driver --> Parse --> Parser --> AST
    AST --> Expand
    Expand --> Resolve --> Lower --> HIR
    HIR --> Analysis --> MIR --> Transform --> Backend --> Output
```

Sources: [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_interface/src/passes.rs:131-168](), [compiler/rustc_ast_lowering/src/lib.rs:102-107]()

**Diagram: From compiler phase names to implementation entities**

```mermaid
flowchart LR
    Natural["Read and configure compilation"]
    Entry["rustc_driver_impl::compiler_entrypoint"]
    Config["rustc_session::config"]
    Natural --> Entry --> Config

    Source["Parse source text"]
    Parse["rustc_interface::passes::parse"]
    Expr["rustc_parse::Parser::parse_expr"]
    AST["rustc_ast::ast::Crate"]
    Source --> Parse --> Expr --> AST

    Names["Resolve names and expand macros"]
    Expand["rustc_interface::passes::configure_and_expand"]
    Resolver["rustc_resolve::Resolver"]
    Names --> Expand --> Resolver

    Lowering["Lower AST into HIR"]
    Lower["rustc_ast_lowering::lower_to_hir"]
    HIR["rustc_hir"]
    Lowering --> Lower --> HIR
```

Sources: [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_session/src/config.rs:1-47](), [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_parse/src/parser/expr.rs:53-60](), [compiler/rustc_ast/src/ast.rs:1-18](), [compiler/rustc_interface/src/passes.rs:131-168](), [compiler/rustc_resolve/src/lib.rs:1-8](), [compiler/rustc_ast_lowering/src/lib.rs:102-107]()

Sources: [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_session/src/config.rs:1-47](), [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_parse/src/parser/expr.rs:53-60](), [compiler/rustc_ast/src/ast.rs:1-18](), [compiler/rustc_interface/src/passes.rs:131-168](), [compiler/rustc_resolve/src/lib.rs:1-8](), [compiler/rustc_ast_lowering/src/lib.rs:102-107]()

### 2.1. Compiler Driver and Session Management

`rustc_driver_impl::compiler_entrypoint` is the primary compiler entry point. Compiler configuration, including command-line options, is provided by `rustc_session`; the driver also exposes callbacks at points such as configuration, after crate-root parsing, after expansion, and after analysis [compiler/rustc_driver_impl/src/lib.rs:120-150](), [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_session/src/config.rs:1-47]().

For details, see [Compiler Driver and Session Management](#2.1).

Sources: [compiler/rustc_driver_impl/src/lib.rs:120-150](), [compiler/rustc_driver_impl/src/lib.rs:171-180](), [compiler/rustc_session/src/config.rs:1-47]()

### 2.2. Parsing and AST Construction

`rustc_interface::passes::parse` creates a parser for file or in-memory input and parses a crate module. The parser constructs AST nodes defined in `rustc_ast`; for example, its expression parser is exposed as `Parser::parse_expr` [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_parse/src/parser/expr.rs:53-60](), [compiler/rustc_ast/src/ast.rs:1-18]().

For details, see [Parsing and AST Construction](#2.2).

Sources: [compiler/rustc_interface/src/passes.rs:54-87](), [compiler/rustc_parse/src/parser/expr.rs:53-60](), [compiler/rustc_ast/src/ast.rs:1-18]()

### 2.3. Name Resolution and Macro Expansion

The interface’s early-phase setup registers builtin macros, injects standard-library imports when applicable, expands macros, and includes name resolution. `rustc_resolve` handles paths in macros, imports, expressions, types, and patterns, as well as labels and lifetimes; its late-resolution pass runs after expansion and walks the expanded crate [compiler/rustc_interface/src/passes.rs:131-168](), [compiler/rustc_resolve/src/lib.rs:1-8](), [compiler/rustc_resolve/src/late.rs:1-7]().

For details, see [Name Resolution and Macro Expansion](#2.3).

Sources: [compiler/rustc_interface/src/passes.rs:131-168](), [compiler/rustc_resolve/src/lib.rs:1-8](), [compiler/rustc_resolve/src/late.rs:1-7]()

### 2.4. AST to HIR Lowering

`rustc_ast_lowering` lowers AST into HIR. The crate provides the `lower_to_hir` query provider; lowering preserves or assigns node identities and maintains spans used for diagnostics and mapping semantics back to source [compiler/rustc_ast_lowering/src/lib.rs:1-30](), [compiler/rustc_ast_lowering/src/lib.rs:102-107]().

For details, see [AST to HIR Lowering](#2.4).

Sources: [compiler/rustc_ast_lowering/src/lib.rs:1-30](), [compiler/rustc_ast_lowering/src/lib.rs:102-107]()

### 2.5. Type Checking and Method Resolution

HIR analysis and type checking follow lowering and establish the semantic information needed by later compilation phases. Name resolution distinguishes this work from its own: type-relative resolution for methods, fields, and associated items happens in `rustc_hir_analysis` [compiler/rustc_resolve/src/lib.rs:1-8]().

For details, see [Type Checking and Method Resolution](#2.5).

Sources: [compiler/rustc_resolve/src/lib.rs:1-8]()

### 2.6. MIR Building and Borrow Checking

After HIR analysis, the pipeline proceeds to MIR construction and borrow checking. These phases prepare and validate program operations for subsequent MIR transformations.

For details, see [MIR Building and Borrow Checking](#2.6).

Sources: No phase-specific implementation files were included in the provided contents.

### 2.7. MIR Transformation and Optimization

MIR transformation and optimization operate after MIR construction and borrow checking, preparing compiler representations for code generation.

For details, see [MIR Transformation and Optimization](#2.7).

Sources: No phase-specific implementation files were included in the provided contents.

### 2.8. Code Generation Backends

The driver uses the `rustc_codegen_ssa` backend interface and obtains a codegen backend through `rustc_interface`. Backend selection and final output production belong to the code-generation portion of the pipeline [compiler/rustc_driver_impl/src/lib.rs:29-45]().

For details, see [Code Generation Backends](#2.8).

Sources: [compiler/rustc_driver_impl/src/lib.rs:29-45]()

---

