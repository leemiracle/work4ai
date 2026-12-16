<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Parsing, AST, and Macro Expansion · fetched 2026-11-17 -->

# Parsing, AST, and Macro Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/rust/Make-lang.in](gcc/rust/Make-lang.in)
- [gcc/rust/ast/rust-ast-collector.cc](gcc/rust/ast/rust-ast-collector.cc)
- [gcc/rust/ast/rust-ast-collector.h](gcc/rust/ast/rust-ast-collector.h)
- [gcc/rust/ast/rust-ast-dump.cc](gcc/rust/ast/rust-ast-dump.cc)
- [gcc/rust/ast/rust-ast-dump.h](gcc/rust/ast/rust-ast-dump.h)
- [gcc/rust/ast/rust-ast-full-decls.h](gcc/rust/ast/rust-ast-full-decls.h)
- [gcc/rust/ast/rust-ast-pointer-visitor.cc](gcc/rust/ast/rust-ast-pointer-visitor.cc)
- [gcc/rust/ast/rust-ast-pointer-visitor.h](gcc/rust/ast/rust-ast-pointer-visitor.h)
- [gcc/rust/ast/rust-ast-visitor.cc](gcc/rust/ast/rust-ast-visitor.cc)
- [gcc/rust/ast/rust-ast-visitor.h](gcc/rust/ast/rust-ast-visitor.h)
- [gcc/rust/ast/rust-ast.cc](gcc/rust/ast/rust-ast.cc)
- [gcc/rust/ast/rust-ast.h](gcc/rust/ast/rust-ast.h)
- [gcc/rust/ast/rust-collect-lang-items.cc](gcc/rust/ast/rust-collect-lang-items.cc)
- [gcc/rust/ast/rust-collect-lang-items.h](gcc/rust/ast/rust-collect-lang-items.h)
- [gcc/rust/ast/rust-desugar-for-loops.cc](gcc/rust/ast/rust-desugar-for-loops.cc)
- [gcc/rust/ast/rust-desugar-while-let.cc](gcc/rust/ast/rust-desugar-while-let.cc)
- [gcc/rust/ast/rust-expr.h](gcc/rust/ast/rust-expr.h)
- [gcc/rust/ast/rust-fmt.cc](gcc/rust/ast/rust-fmt.cc)
- [gcc/rust/ast/rust-fmt.h](gcc/rust/ast/rust-fmt.h)
- [gcc/rust/ast/rust-item.h](gcc/rust/ast/rust-item.h)
- [gcc/rust/ast/rust-macro.h](gcc/rust/ast/rust-macro.h)
- [gcc/rust/backend/rust-compile-base.cc](gcc/rust/backend/rust-compile-base.cc)
- [gcc/rust/checks/errors/feature/rust-feature-gate.cc](gcc/rust/checks/errors/feature/rust-feature-gate.cc)
- [gcc/rust/checks/errors/feature/rust-feature-gate.h](gcc/rust/checks/errors/feature/rust-feature-gate.h)
- [gcc/rust/checks/errors/rust-attribute-checker.cc](gcc/rust/checks/errors/rust-attribute-checker.cc)
- [gcc/rust/checks/errors/rust-attribute-checker.h](gcc/rust/checks/errors/rust-attribute-checker.h)
- [gcc/rust/checks/errors/rust-builtin-attribute-checker.cc](gcc/rust/checks/errors/rust-builtin-attribute-checker.cc)
- [gcc/rust/checks/errors/rust-builtin-attribute-checker.h](gcc/rust/checks/errors/rust-builtin-attribute-checker.h)
- [gcc/rust/expand/rust-derive.h](gcc/rust/expand/rust-derive.h)
- [gcc/rust/expand/rust-expand-visitor.cc](gcc/rust/expand/rust-expand-visitor.cc)
- [gcc/rust/expand/rust-expand-visitor.h](gcc/rust/expand/rust-expand-visitor.h)
- [gcc/rust/expand/rust-macro-builtins-asm.cc](gcc/rust/expand/rust-macro-builtins-asm.cc)
- [gcc/rust/expand/rust-macro-builtins-format-args.cc](gcc/rust/expand/rust-macro-builtins-format-args.cc)
- [gcc/rust/expand/rust-macro-builtins-helpers.cc](gcc/rust/expand/rust-macro-builtins-helpers.cc)
- [gcc/rust/expand/rust-macro-builtins-include.cc](gcc/rust/expand/rust-macro-builtins-include.cc)
- [gcc/rust/expand/rust-macro-expand.cc](gcc/rust/expand/rust-macro-expand.cc)
- [gcc/rust/expand/rust-macro-expand.h](gcc/rust/expand/rust-macro-expand.h)
- [gcc/rust/expand/rust-macro-invoc-lexer.cc](gcc/rust/expand/rust-macro-invoc-lexer.cc)
- [gcc/rust/expand/rust-macro-invoc-lexer.h](gcc/rust/expand/rust-macro-invoc-lexer.h)
- [gcc/rust/hir/rust-ast-lower-base.cc](gcc/rust/hir/rust-ast-lower-base.cc)
- [gcc/rust/hir/rust-ast-lower-base.h](gcc/rust/hir/rust-ast-lower-base.h)
- [gcc/rust/hir/rust-ast-lower-expr.cc](gcc/rust/hir/rust-ast-lower-expr.cc)
- [gcc/rust/metadata/rust-export-metadata.cc](gcc/rust/metadata/rust-export-metadata.cc)
- [gcc/rust/metadata/rust-export-metadata.h](gcc/rust/metadata/rust-export-metadata.h)
- [gcc/rust/parse/rust-cfg-parser.cc](gcc/rust/parse/rust-cfg-parser.cc)
- [gcc/rust/parse/rust-parse-error.h](gcc/rust/parse/rust-parse-error.h)
- [gcc/rust/parse/rust-parse-impl-expr.hxx](gcc/rust/parse/rust-parse-impl-expr.hxx)
- [gcc/rust/parse/rust-parse-impl-path.hxx](gcc/rust/parse/rust-parse-impl-path.hxx)
- [gcc/rust/parse/rust-parse-impl-ttree.hxx](gcc/rust/parse/rust-parse-impl-ttree.hxx)
- [gcc/rust/parse/rust-parse-impl.hxx](gcc/rust/parse/rust-parse-impl.hxx)
- [gcc/rust/parse/rust-parse.h](gcc/rust/parse/rust-parse.h)
- [gcc/rust/rust-attribs.cc](gcc/rust/rust-attribs.cc)
- [gcc/rust/rust-session-manager.cc](gcc/rust/rust-session-manager.cc)
- [gcc/rust/rust-session-manager.h](gcc/rust/rust-session-manager.h)
- [gcc/rust/typecheck/rust-casts.cc](gcc/rust/typecheck/rust-casts.cc)
- [gcc/rust/util/rust-attribute-values.h](gcc/rust/util/rust-attribute-values.h)
- [gcc/rust/util/rust-attributes.cc](gcc/rust/util/rust-attributes.cc)
- [gcc/rust/util/rust-attributes.h](gcc/rust/util/rust-attributes.h)
- [gcc/rust/util/rust-lang-item.cc](gcc/rust/util/rust-lang-item.cc)
- [gcc/rust/util/rust-lang-item.h](gcc/rust/util/rust-lang-item.h)
- [gcc/testsuite/rust/compile/attr-allocator1.rs](gcc/testsuite/rust/compile/attr-allocator1.rs)
- [gcc/testsuite/rust/compile/attr-allocator2.rs](gcc/testsuite/rust/compile/attr-allocator2.rs)
- [gcc/testsuite/rust/compile/attr-allocator3.rs](gcc/testsuite/rust/compile/attr-allocator3.rs)
- [gcc/testsuite/rust/compile/attr_malformed_path.rs](gcc/testsuite/rust/compile/attr_malformed_path.rs)
- [gcc/testsuite/rust/compile/doc_macro_2.rs](gcc/testsuite/rust/compile/doc_macro_2.rs)
- [gcc/testsuite/rust/compile/empty_path.rs](gcc/testsuite/rust/compile/empty_path.rs)
- [gcc/testsuite/rust/compile/empty_path2.rs](gcc/testsuite/rust/compile/empty_path2.rs)
- [gcc/testsuite/rust/compile/empty_path3.rs](gcc/testsuite/rust/compile/empty_path3.rs)
- [gcc/testsuite/rust/compile/format_args_concat.rs](gcc/testsuite/rust/compile/format_args_concat.rs)
- [gcc/testsuite/rust/compile/freeze-lang-item.rs](gcc/testsuite/rust/compile/freeze-lang-item.rs)
- [gcc/testsuite/rust/compile/global-allocator.rs](gcc/testsuite/rust/compile/global-allocator.rs)
- [gcc/testsuite/rust/compile/lang-pin-unpin.rs](gcc/testsuite/rust/compile/lang-pin-unpin.rs)
- [gcc/testsuite/rust/compile/macros/builtin/eager4.rs](gcc/testsuite/rust/compile/macros/builtin/eager4.rs)
- [gcc/testsuite/rust/compile/macros/mbe/macro-duplicate-binding.rs](gcc/testsuite/rust/compile/macros/mbe/macro-duplicate-binding.rs)
- [gcc/testsuite/rust/compile/needs_allocator.rs](gcc/testsuite/rust/compile/needs_allocator.rs)
- [gcc/testsuite/rust/compile/rustc_conversion_suggestion.rs](gcc/testsuite/rust/compile/rustc_conversion_suggestion.rs)
- [gcc/testsuite/rust/compile/torture/range-lang-item1.rs](gcc/testsuite/rust/compile/torture/range-lang-item1.rs)
- [gcc/testsuite/rust/compile/va_list-lang-item.rs](gcc/testsuite/rust/compile/va_list-lang-item.rs)
- [gcc/testsuite/rust/execute/drop-explicit-return.rs](gcc/testsuite/rust/execute/drop-explicit-return.rs)
- [gcc/testsuite/rust/execute/drop-function-boundary-moves.rs](gcc/testsuite/rust/execute/drop-function-boundary-moves.rs)
- [gcc/testsuite/rust/execute/drop-function-params.rs](gcc/testsuite/rust/execute/drop-function-params.rs)
- [gcc/testsuite/rust/execute/drop-function-scope-non-unit-tail.rs](gcc/testsuite/rust/execute/drop-function-scope-non-unit-tail.rs)
- [gcc/testsuite/rust/execute/drop-function-scope-unit-tail.rs](gcc/testsuite/rust/execute/drop-function-scope-unit-tail.rs)
- [gcc/testsuite/rust/execute/drop-function-scope-unit.rs](gcc/testsuite/rust/execute/drop-function-scope-unit.rs)
- [gcc/testsuite/rust/execute/drop-function-scope.rs](gcc/testsuite/rust/execute/drop-function-scope.rs)
- [gcc/testsuite/rust/execute/drop-if-else-local.rs](gcc/testsuite/rust/execute/drop-if-else-local.rs)
- [gcc/testsuite/rust/link/simple_function_0.rs](gcc/testsuite/rust/link/simple_function_0.rs)
- [libgrust/libformat_parser/src/lib.rs](libgrust/libformat_parser/src/lib.rs)

</details>



## Purpose and Scope

This page details the second major phase of the `gccrs` (GCC Rust frontend) pipeline: lexical analysis integration, recursive descent and Pratt parsing (`rust-parse-impl.hxx`), Abstract Syntax Tree (AST) representation (`rust-ast.h`), attribute classification and validation (`rust-attributes.cc`), and macro expansion including declarative rules, eager evaluations, and builtin macro processing (`rust-macro-expand.cc`).

Sources: [gcc/rust/parse/rust-parse-impl.hxx:1-40](), [gcc/rust/ast/rust-ast.h:19-42](), [gcc/rust/expand/rust-macro-expand.cc:19-35]()

---

## Compilation and Token Pipeline Architecture

The parser consumes tokens streamed from `libcpp`-backed source locations and lexer facilities, constructing hierarchical `AST` nodes. These nodes are subsequently visited by macro expanders, attribute checkers, and lowerers.

```mermaid
graph TD
    SourceFile["Source File (.rs)"] --> Lexer["Rust::Lexer<br/>gcc/rust/lex/rust-lex.cc"]
    Lexer --> TokenStream["Token Stream<br/>std::vector<std::unique_ptr<Token>>"]
    TokenStream --> Parser["Parser<ManagedTokenSource><br/>gcc/rust/parse/rust-parse-impl.hxx"]
    
    subgraph "AST Construction"
        Parser --> ASTNode["AST::Crate / AST::Item / AST::Expr<br/>gcc/rust/ast/rust-ast.h"]
        ASTNode --> AttrCheck["Attribute Checker<br/>gcc/rust/util/rust-attributes.cc"]
    end
    
    AttrCheck --> MacroExpand["Macro Expander<br/>gcc/rust/expand/rust-macro-expand.cc"]
    MacroExpand --> ExpandedAST["Expanded AST Fragment<br/>gcc/rust/ast/rust-ast-fragment.h"]

    style Parser fill:none,stroke:#000,stroke-width:2px
    style MacroExpand fill:none,stroke:#000,stroke-width:2px
    style ASTNode fill:none,stroke:#000,stroke-width:2px
```

Sources: [gcc/rust/parse/rust-parse-impl.hxx:1-108](), [gcc/rust/ast/rust-ast.h:38-114](), [gcc/rust/expand/rust-macro-expand.cc:36-133]()

---

## The Rust Parser and Pratt Parsing Infrastructure

The parser is implemented as a C++ template class `Parser<ManagedTokenSource>` defined in `gcc/rust/parse/rust-parse.h` [gcc/rust/parse/rust-parse.h:197-198]() and implemented across multiple modular include files such as `gcc/rust/parse/rust-parse-impl.hxx` [gcc/rust/parse/rust-parse-impl.hxx:1-25]() and expression parsing helpers in `gcc/rust/parse/rust-parse-impl-expr.hxx` [gcc/rust/parse/rust-parse-impl-expr.hxx:1-25]().

### Operator Precedence and Binding Powers

Binary and unary operators are structured using left binding powers (`binding_powers`) to support Pratt parsing expressions correctly within Rust grammar rules:

| Precedence Category | Binding Power Range | Key Operators / Constructs |
| :--- | :--- | :--- |
| **Highest / Paths** | `LBP_PATH` (95) - `LBP_HIGHEST` (100) | `SCOPE_RESOLUTION`, method calls, field access (`LBP_FIELD_EXPR`) |
| **Unary & Casts** | `LBP_AS` (65) - `LBP_QUESTION_MARK` (75) | `?`, `as`, dereference (`*`), borrow (`&`) |
| **Arithmetic & Bitwise** | `LBP_PIPE` (35) - `LBP_MUL` (60) | `*`, `/`, `%`, `+`, `-`, `<<`, `>>`, `&`, `^`, `\|` |
| **Comparisons & Logic** | `LBP_LOGICAL_OR` (20) - `LBP_EQUAL` (30) | `==`, `!=`, `<`, `<=`, `>`, `>=`, `&&`, `\|\|` |
| **Assignment & Jumps** | `LBP_LOWEST` (0) - `LBP_ASSIG` (10) | `=`, `+=`, `-=`, `return`, `break`, `LBP_CLOSURE` |

Sources: [gcc/rust/parse/rust-parse.h:36-133]()

### Generics Splitting and Token Management

When parsing nested generic arguments, the lexer handles multi-character tokens like `>>` and `>=` via `Parser::skip_generics_right_angle()` [gcc/rust/parse/rust-parse-impl.hxx:60-108](), splitting tokens dynamically to fit expected grammar boundaries:

```mermaid
graph TD
    PeekToken["lexer.peek_token()"] --> CheckTok{TokenId}
    
    CheckTok -->|RIGHT_ANGLE| Skip["lexer.skip_token()<br/>Return true"]
    CheckTok -->|RIGHT_SHIFT| SplitRShift["lexer.split_current_token(RIGHT_ANGLE, RIGHT_ANGLE)"]
    CheckTok -->|GREATER_OR_EQUAL| SplitGE["lexer.split_current_token(RIGHT_ANGLE, EQUAL)"]
    CheckTok -->|RIGHT_SHIFT_EQ| SplitRSEq["lexer.split_current_token(RIGHT_ANGLE, GREATER_OR_EQUAL)"]
    CheckTok -->|Other| Err["add_error(...)<br/>Return false"]

    SplitRShift --> Skip
    SplitGE --> Skip
    SplitRSEq --> Skip

    style ParserCode fill:none,stroke:#000,stroke-width:1px
```

Sources: [gcc/rust/parse/rust-parse-impl.hxx:60-108]()

---

## Abstract Syntax Tree (AST) Data Structures

The AST is anchored by `AST::Crate` [gcc/rust/ast/rust-ast.cc:204-236]() and polymorphic nodes managed via `AST::Visitable` [gcc/rust/ast/rust-ast.h:43-48]() and `AST::SingleASTNode` [gcc/rust/ast/rust-ast.cc:46-79]().

### Core AST Hierarchies

| Class / Structure | Role / Description | Source Location |
| :--- | :--- | :--- |
| `AST::Crate` | Root compilation unit holding inner attributes and top-level items. | [gcc/rust/ast/rust-ast.cc:204-236]() |
| `AST::SingleASTNode` | Variant container holding expressions, items, statements, types, or patterns. | [gcc/rust/ast/rust-ast.cc:46-79]() |
| `AST::TokenTree` | Abstract base for delimited or single token trees used in macro expansions. | [gcc/rust/ast/rust-ast.h:94-114]() |
| `AST::MacroMatch` | Base class for macro matcher fragments, repetitions, and tokens. | [gcc/rust/ast/rust-ast.h:117-144]() |
| `AST::Attribute` | Represents outer and inner attributes attached to items or expressions. | [gcc/rust/ast/rust-ast.cc:253-272]() |

Sources: [gcc/rust/ast/rust-ast.cc:46-272](), [gcc/rust/ast/rust-ast.h:43-144]()

---

## Attribute Handling and Builtin Attributes

Attributes are parsed into `AST::Attribute` objects and validated against known compiler attributes and tool namespaces (`clippy`, `rustfmt`, `miri`, etc.) in `gcc/rust/util/rust-attributes.cc` [gcc/rust/util/rust-attributes.cc:29-159]().

### Attribute Classification Matrix

Builtin attribute definitions map attribute symbols to pipeline phases where they take effect:

| Attribute Name | Phase / Scope | Code Symbol (`Values::Attributes`) |
| :--- | :--- | :--- |
| `inline`, `cold`, `link_name` | `CODE_GENERATION` | `Values::Attributes::INLINE` [gcc/rust/util/rust-attributes.cc:31-32]() |
| `cfg`, `cfg_attr`, `derive` | `EXPANSION` | `Values::Attributes::CFG` [gcc/rust/util/rust-attributes.cc:33-35]() |
| `allow`, `warn`, `deny` | `STATIC_ANALYSIS` | `Values::Attributes::ALLOW` [gcc/rust/util/rust-attributes.cc:36-39]() |
| `lang`, `doc` | `HIR_LOWERING` | `Values::Attributes::LANG` [gcc/rust/util/rust-attributes.cc:41-43]() |
| `macro_use`, `macro_export` | `NAME_RESOLUTION` | `Values::Attributes::MACRO_USE` [gcc/rust/util/rust-attributes.cc:53-54]() |

Sources: [gcc/rust/util/rust-attributes.cc:29-108](), [gcc/rust/util/rust-attribute-values.h:25-130]()

---

## Macro Expansion and Builtin Macros

Macro expansion is managed by `MacroExpander` in `gcc/rust/expand/rust-macro-expand.cc` [gcc/rust/expand/rust-macro-expand.cc:36-133](). It handles declarative macro matching (`expand_decl_macro`), eager evaluation of nested macro calls (`expand_eager_invocations`), and builtin macro lowering.

### Macro Expansion Data Flow

```mermaid
graph TD
    MacroInvoc["AST::MacroInvocation<br/>gcc/rust/ast/rust-macro.h"] --> Desugar["AST::TokenTreeDesugar<br/>Desugar doc comments"]
    Desugar --> MatchRules["MacroExpander::try_match_rule()<br/>Backtracking matcher"]
    
    MatchRules -->|Match Found| Transcribe["MacroExpander::transcribe_rule()<br/>Substitute metavariables ($i)"]
    MatchRules -->|No Match| Err["AST::Fragment::create_error()"]
    
    Transcribe --> EagerCheck{Pending Eager Invocations?}
    EagerCheck -->|Yes| ExpandEager["MacroExpander::expand_eager_invocations()"]
    EagerCheck -->|No| FinalFragment["AST::Fragment<br/>Ready for AST integration"]
    ExpandEager --> FinalFragment

    style MacroExpanderCode fill:none,stroke:#000,stroke-width:1px
```

Sources: [gcc/rust/expand/rust-macro-expand.cc:36-171]()

---

## Source Files and Build Integration

The parser, AST, and macro expansion subsystems are compiled via the frontend makefile fragment (`gcc/rust/Make-lang.in`):

| Subsystem Component | Source Directory / Files | Make Object Target |
| :--- | :--- | :--- |
| **Lexer & Tokens** | `gcc/rust/lex/` | `rust/rust-lex.o`, `rust/rust-token.o` [gcc/rust/Make-lang.in:72-73]() |
| **Parser Implementation** | `gcc/rust/parse/` | `rust/rust-parse.o`, `rust/rust-parse-impl-macro.o` [gcc/rust/Make-lang.in:75-77]() |
| **AST Nodes & Visitors** | `gcc/rust/ast/` | `rust/rust-ast.o`, `rust/rust-ast-visitor.o` [gcc/rust/Make-lang.in:78-86]() |
| **Macro Expansion** | `gcc/rust/expand/` | `rust/rust-macro-expand.o`, `rust/rust-macro-builtins.o` [gcc/rust/Make-lang.in:96-124]() |
| **Attributes & Utilities** | `gcc/rust/util/` | `rust/rust-attributes.o` [gcc/rust/Make-lang.in:129-130]() |

Sources: [gcc/rust/Make-lang.in:65-194]()

---

