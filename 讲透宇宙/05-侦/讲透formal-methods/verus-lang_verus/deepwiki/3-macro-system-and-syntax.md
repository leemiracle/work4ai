<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 3 Macro System and Syntax · fetched 2026-11-19 -->

# Macro System and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/syn/src/parse.rs](dependencies/syn/src/parse.rs)
- [source/builtin_macros/src/attr_block_trait.rs](source/builtin_macros/src/attr_block_trait.rs)
- [source/builtin_macros/src/attr_rewrite.rs](source/builtin_macros/src/attr_rewrite.rs)
- [source/builtin_macros/src/lib.rs](source/builtin_macros/src/lib.rs)
- [source/builtin_macros/src/syntax.rs](source/builtin_macros/src/syntax.rs)
- [source/rust_verify_test/tests/lifetime.rs](source/rust_verify_test/tests/lifetime.rs)
- [source/rust_verify_test/tests/regression.rs](source/rust_verify_test/tests/regression.rs)
- [source/rust_verify_test/tests/syntax_attr.rs](source/rust_verify_test/tests/syntax_attr.rs)

</details>



## Overview

Verus extends Rust syntax with verification annotations through a procedural macro system. The macro layer transforms verification-specific syntax (specifications, ghost code, proof blocks) into standard Rust code annotated with attributes that the verifier can process. The system supports selective ghost code erasure, allowing the same source to compile for both verification and executable builds.

The macro system consists of three primary child topics, documented in detail below:
1. **`verus!` and attribute-based syntax** — Documented in [verus! Macro and Attribute System](#3.1) [source/builtin_macros/src/lib.rs:84-116]()
2. **State machine macros** — Documented in [State Machine Macros](#3.2) [source/state_machines_macros/src/lib.rs:1-40]()
3. **Parser and pretty-printer forks** — Documented in [verus_syn and prettyplease Forks](#3.3)

**Related Pages**: For VIR translation of macro output, see [Rust to VIR Translation](#2.1). For the mode system, see [Three-Mode System (Spec/Proof/Exec)](#5.1).

**Sources**: [source/builtin_macros/src/lib.rs:1-50](), [source/state_machines_macros/src/lib.rs:1-40]()

---

## High-Level Architecture

The macro system transforms user-written Verus syntax through multiple stages in the `builtin_macros` and `state_machines_macros` crates before reaching the verifier (`rust_verify`).

**Diagram: Macro System Processing Flow**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VerusMacro["VerusMacroCode<br/>verus! { fn f() requires x > 0 { } }"]
        AttrSyntax["AttributeSyntax<br/>#[verus_spec(...)] fn f() { }"]
        StateMachine["ProtocolDSL<br/>state_machine! { ... }"]
    end
    
    subgraph "CodeEntitySpace"
        BuiltinMacros["builtin_macros::syntax<br/>syntax.rs, attr_rewrite.rs"]
        SMacros["state_machines_macros<br/>parse_transition.rs"]
        VerusSyn["verus_syn::parse<br/>Extended Rust grammar"]
        ExtractSpecs["syntax::Visitor<br/>Extract specifications"]
        EraseGhost["EraseGhost::erase<br/>Ghost code erasure"]
        VerifierAttrs["rust_verify::attributes<br/>#[verifier::*] attributes"]
    end
    
    VerusMacro --> BuiltinMacros
    AttrSyntax --> BuiltinMacros
    StateMachine --> SMacros
    
    BuiltinMacros --> VerusSyn
    SMacros --> VerusSyn
    
    VerusSyn --> ExtractSpecs
    VerusSyn --> EraseGhost
    
    ExtractSpecs --> VerifierAttrs
    EraseGhost --> VerifierAttrs
```

**Sources**: [source/builtin_macros/src/lib.rs:86-136](), [source/builtin_macros/src/syntax.rs:74-100]()

---

## 3.1. verus! Macro and Attribute System

The `verus!` macro is the primary interface for adding verification annotations to Rust code. It processes Verus-specific syntax and converts it to standard Rust with verifier attributes. For executable code that needs verification without wrapping blocks, `#[verus_spec]` and `#[verus_verify]` attributes provide an alternative attribute-based syntax.

**Diagram: verus! Macro Transformation**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserSpecs["UserSpecifications<br/>requires, ensures, invariant, decreases"]
        GhostBlocks["GhostAndProofBlocks<br/>ghost, tracked, proof! { }"]
    end
    
    subgraph "CodeEntitySpace"
    classDef codeClass font-family:monospace;
        VisitorStruct["syntax::Visitor<br/>source/builtin_macros/src/syntax.rs:81"]
        RewriteItems["syntax::rewrite_items<br/>source/builtin_macros/src/lib.rs:91"]
        AttrRewrite["attr_rewrite::rewrite_verus_attribute<br/>source/builtin_macros/src/attr_rewrite.rs:109"]
        VerifierAttrs["verifier::* attributes<br/>#[verifier::spec], #[verifier::proof]"]
    end
    
    UserSpecs --> VisitorStruct
    GhostBlocks --> VisitorStruct
    RewriteItems --> VisitorStruct
    AttrRewrite --> VisitorStruct
    VisitorStruct --> VerifierAttrs
```

For full details on syntax transformation, ghost code erasure, attribute-based specs, and specification statement handling, see [verus! Macro and Attribute System](#3.1).

**Sources**: [source/builtin_macros/src/lib.rs:86-116](), [source/builtin_macros/src/syntax.rs:74-100](), [source/builtin_macros/src/attr_rewrite.rs:109-150]()

---

## 3.2. State Machine Macros

State machine macros provide a domain-specific language (`state_machine!` and `tokenized_state_machine!`) for specifying protocols and concurrent systems. They generate verified state machine implementations with strong safety guarantees and concurrency tokens.

**Key Concepts**:
- **Field Declarations**: Sharding strategies for partitioning resources (`#[sharding(option)]`, `#[sharding(variable)]`)
- **Transition DSL**: Special statements like `update`, `add`, `remove`, `have`, `guard`
- **Token Generation**: Creating proof token types and exchange methods for concurrent access

For detailed information on the transition DSL, parsing logic, and token generation, see [State Machine Macros](#3.2).

**Sources**: [source/state_machines_macros/src/parse_transition.rs:1-100](), [source/state_machines_macros/src/to_token_stream.rs:33-85]()

---

## 3.3. verus_syn and prettyplease Forks

Verus maintains specialized forks of the popular Rust parsing and pretty-printing libraries (`syn` and `prettyplease`), referred to as `verus_syn`. These forks extend the standard Rust grammar to support Verus-specific constructs (such as spec clauses, quantifiers, and ghost syntax) without conflicting with standard Rust macro parsing.

For details on the forked parser structure, grammar extensions, and pretty-printing support, see [verus_syn and prettyplease Forks](#3.3).

**Sources**: [source/builtin_macros/src/syntax.rs:15-45](), [dependencies/syn/src/parse.rs:1-50]()

---

