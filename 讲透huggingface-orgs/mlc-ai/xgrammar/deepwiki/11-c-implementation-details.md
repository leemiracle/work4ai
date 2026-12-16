<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 11 C++ Implementation Details · fetched 2026-11-18 -->

# C++ Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar.cc](cpp/grammar.cc)
- [include/xgrammar/grammar.h](include/xgrammar/grammar.h)
- [tests/python/test_grammar_parser.py](tests/python/test_grammar_parser.py)

</details>



## Purpose and Scope

This page documents the internal C++ implementation details of XGrammar, intended for advanced users and contributors who need to understand or modify the core library. It covers the internal representation of grammars, the finite state machine (FSM) architecture, the Earley parser matching engine, and the TVM-FFI binding layer.

For a high-level architecture overview, see [System Architecture](#10). For the grammar compilation pipeline, see [Grammar Processing Pipeline](#7).

Sources: `[cpp/grammar.cc](), [include/xgrammar/grammar.h]()`

---

## Grammar Internal Representation

The `Grammar::Impl` class stores the abstract syntax tree (AST) of the Backus-Naur Form (BNF) grammar using a **Compressed Sparse Row (CSR) matrix-style** format for high memory efficiency and cache locality. Grammar expressions (`GrammarExpr`) are stored consecutively in a single data vector, with an `indptr` vector tracking starting positions. 

For detailed information on CSR expression storage, rule management, and grammar printing, see [Grammar Internal Representation](#11.1).

Title: Grammar Internal Data Layout
```mermaid
graph LR
    subgraph "CodeEntities"
        GrammarImpl["Grammar::Impl"]
        rules_["rules_ vector"]
        expr_data["grammar_expr_data_ vector"]
        expr_indptr["grammar_expr_indptr_ vector"]
        complete_fsm["complete_fsm"]
    end
    GrammarImpl --> rules_
    GrammarImpl --> expr_data
    GrammarImpl --> expr_indptr
    GrammarImpl --> complete_fsm
    expr_indptr -->|"Indexing"| expr_data
```
Sources: `[include/xgrammar/grammar.h](), [cpp/grammar.cc]()`

---

## FSM Implementation

Finite state machines are the core data structure for both token-level precomputation and character-level matching. XGrammar uses a packed edge representation via the `FSMEdge` struct to minimize the memory footprint across character ranges and special transition types.

For detailed information on `FSM`, `FSMWithStartEnd`, `CompactFSM`, and NFA/DFA operations, see [FSM Implementation](#11.2).

Sources: `[cpp/grammar.cc]()`

---

## GrammarMatcher Internal Architecture

The `GrammarMatcher` logic is driven by an `EarleyParser` implementation capable of handling non-deterministic context-free grammars. The parser manages state histories, partial UTF-8 codepoints, and repetition tracking via `RepeatDetector`.

For detailed information on `GrammarMatcher::Impl`, state histories, and parsing operations, see [GrammarMatcher Internal Architecture](#11.3).

Title: Runtime Matching State Machine
```mermaid
graph TD
    subgraph "ParserEntities"
        EarleyParser["EarleyParser"]
        ParserState["ParserState"]
        History["scanable_state_history_"]
    end
    subgraph "Operations"
        Predict["Predict()"]
        Complete["Complete()"]
    end
    EarleyParser --> ParserState
    EarleyParser --> History
    ParserState --> Predict
    Predict --> Complete
```
Sources: `[cpp/grammar.cc]()`

---

## Python Bindings with TVM-FFI

The C++ core is exposed to Python via the Apache TVM-FFI bridge located in `cpp/tvm_ffi/tvm_ffi.cc`. This layer handles type conversion, memory management via reference counting, and exception mapping.

For detailed information on module registration, class bindings, and DLTensor conversions, see [Python Bindings with TVM-FFI](#11.4).

Title: Python Bridge Architecture
```mermaid
graph TD
    subgraph "PythonLayer"
        PyGrammar["Grammar"]
    end
    subgraph "FFIBridge"
        FFIReg["TVM_FFI_REGISTER_GLOBAL"]
    end
    subgraph "CppCore"
        CppGrammar["xgrammar::Grammar"]
        XGRObj["xgrammar::XGRObject"]
    end
    PyGrammar --> FFIReg
    FFIReg --> CppGrammar
    CppGrammar --|> XGRObj
```
Sources: `[cpp/grammar.cc]()`

---

## Serialization and Persistence

XGrammar provides JSON serialization and deserialization routines for `Grammar` and `CompiledGrammar`. The system employs automated metadata validation and versioning fields to guarantee compatibility.

For detailed information on serialization schemas and error types, see [Serialization and Persistence](#11.5).

Sources: `[cpp/grammar.cc]()`

---

## Error Handling and Result Types

XGrammar uses robust logging and error reporting patterns, including `XGRAMMAR_LOG` macros, `Result<T, Error>` containers, and integration with `cpptrace` for stack trace collection during failures.

For detailed information on exception types, recursion guards, and error codes, see [Error Handling and Result Types](#11.6).

Sources: `[cpp/grammar.cc]()`

---

### Child Pages
- [Grammar Internal Representation](#11.1) — Grammar::Impl structure: CSR expression storage, rule management, FSM storage, GrammarBuilder, grammar printing/EBNF script creation.
- [FSM Implementation](#11.2) — FSM and FSMWithStartEnd classes, FSMEdge types, edge auxiliary data, CompactFSM, NFA/DFA operations, union-find helpers.
- [GrammarMatcher Internal Architecture](#11.3) — GrammarMatcher::Impl inheritance from EarleyParser, state histories, UTF-8 handling, RepeatDetector.
- [Python Bindings with TVM-FFI](#11.4) — The TVM-FFI binding layer in cpp/tvm_ffi/tvm_ffi.cc: module definition, class bindings, DLTensor conversions, tvm_ffi_binding package.
- [Serialization and Persistence](#11.5) — JSON serialization/deserialization for Grammar and CompiledGrammar; versioning, metadata validation, error types.
- [Error Handling and Result Types](#11.6) — Error handling patterns: XGRAMMAR_LOG macros, Result<T,Error>, exception types, cpptrace integration, recursion guard, error reporting.

---

