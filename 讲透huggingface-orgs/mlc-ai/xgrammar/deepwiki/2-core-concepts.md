<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 2 Core Concepts · fetched 2026-11-18 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar.cc](cpp/grammar.cc)
- [include/xgrammar/grammar.h](include/xgrammar/grammar.h)
- [tests/python/test_grammar_parser.py](tests/python/test_grammar_parser.py)

</details>



## Purpose and Scope

This page provides a high-level conceptual overview of the fundamental components underlying XGrammar. It explains what grammars are, how they are compiled into optimized execution artifacts, and how runtime components guide Large Language Model (LLM) generation via token masking. 

As a parent page, this section outlines the big-picture architecture and data flow. For deep technical details, internal implementations, and data structures, please refer to the dedicated child pages:
- For grammar structures and representations, see [Grammar Representation](#2.1).
- For compilation pipelines and optimizations, see [Grammar Compilation](#2.2).
- For runtime matching algorithms and bitmask generation, see [Grammar Matching](#2.3).

Sources: [include/xgrammar/grammar.h:37-82]()

---

## 2.1 Grammar Representation

The `Grammar` object represents the abstract syntax tree (AST) and structural definition of a context-free grammar (CFG) [include/xgrammar/grammar.h:37-41](). XGrammar uses extended Backus-Naur Form (EBNF) and supports conversions from various schema languages like JSON Schema [include/xgrammar/grammar.h:101-116](), regular expressions [include/xgrammar/grammar.h:133-135](), and Lark [include/xgrammar/grammar.h:137-146](). 

Internally, grammars are stored using memory-efficient Compressed Sparse Row (CSR) style arrays (`grammar_expr_data_` and `grammar_expr_indptr_`) to represent grammar expressions and rule expansions without excessive pointer overhead [include/xgrammar/grammar.h:73-76](). Rules are organized into named productions, where the root rule defines the entry point of valid LLM outputs [include/xgrammar/grammar.h:42-46]().

For detailed information on AST structures, rule definitions, and internal CSR layouts, see [Grammar Representation](#2.1).

Sources: [include/xgrammar/grammar.h:37-82](), [cpp/grammar.cc:43-88]()

---

## 2.2 Grammar Compilation

To enable real-time token masking during inference, raw grammars must be processed by the `GrammarCompiler` class. Grammar compilation bridges abstract grammar rules with concrete tokenizer vocabularies defined in `TokenizerInfo` [include/xgrammar/grammar.h:139-141]().

During compilation, the compiler simplifies rules, constructs Finite State Machines (FSMs), and precomputes token masks [cpp/grammar.cc:43-66](). The output is a `CompiledGrammar` object, which encapsulates the preprocessed artifacts and supports serialization for persistent caching [include/xgrammar/grammar.h:37-82]().

For detailed information on the compilation pipeline, multi-threaded worker pools, caching strategies, and tokenizer integration, see [Grammar Compilation](#2.2).

Sources: [include/xgrammar/grammar.h:137-156](), [cpp/grammar.cc:43-88]()

---

## 2.3 Grammar Matching

At runtime, the `GrammarMatcher` tracks the parser state and enforces structural correctness token by token [include/xgrammar/grammar.h:37-82](). Built upon an optimized `EarleyParser` implementation, the matcher processes accepted tokens and queries precomputed bitmasks [cpp/grammar.cc:90-175]().

The resulting bitmasks are packed into memory-efficient bitsets that directly mask LLM logits on CPU or GPU hardware [cpp/grammar.cc:90-175](). The matcher also supports speculative decoding via draft tree traversal and state rollbacks.

For detailed information on state management, token acceptance, and hardware acceleration kernels, see [Grammar Matching](#2.3).

Sources: [include/xgrammar/grammar.h:37-82](), [cpp/grammar.cc:90-175]()

---

## System Architecture & Data Flow

The following diagrams illustrate how XGrammar's components interact and bridge natural grammar specifications with execution-level code entities.

Title: "XGrammarObjectPipeline"
```mermaid
graph LR
    Grammar["Grammar<br/>include/xgrammar/grammar.h"]
    CompiledGrammar["CompiledGrammar<br/>include/xgrammar/compiler.h"]
    GrammarMatcher["GrammarMatcher<br/>include/xgrammar/matcher.h"]
    TokenizerInfo["TokenizerInfo<br/>include/xgrammar/tokenizer_info.h"]
    GrammarCompiler["GrammarCompiler<br/>include/xgrammar/compiler.h"]

    Grammar -->|"compile_grammar()"| GrammarCompiler
    TokenizerInfo -->|"vocabulary"| GrammarCompiler
    GrammarCompiler -->|"CompiledGrammar"| CompiledGrammar
    CompiledGrammar -->|"initialize"| GrammarMatcher
    GrammarMatcher -->|"fill_next_token_bitmask()"| TokenBitmask["TokenBitmask<br/>allocate_token_bitmask()"]
    TokenBitmask -->|"apply_token_bitmask_inplace()"| Logits["LLM Logits"]
```
Sources: [include/xgrammar/grammar.h:37-164]()

Title: "NaturalLanguageToCodeEntitySpace"
```mermaid
graph TB
    subgraph "Natural Language & Input Space"
        InputSpec["User EBNF / JSON Schema / Regex"]
    end

    subgraph "High-Level Python/C++ API"
        PyGrammar["xgrammar::Grammar<br/>include/xgrammar/grammar.h"]
        PyCompiler["xgrammar::GrammarCompiler<br/>include/xgrammar/compiler.h"]
        PyMatcher["xgrammar::GrammarMatcher<br/>include/xgrammar/matcher.h"]
    end

    subgraph "C++ Core Entity Space"
        CppGrammarImpl["xgrammar::Grammar::Impl<br/>cpp/grammar.cc"]
        CppGrammarParser["xgrammar::ParseEBNF<br/>cpp/grammar.cc"]
        CppJsonConverter["xgrammar::JSONSchemaToGrammar<br/>cpp/grammar.cc"]
        CppCompiledGrammar["xgrammar::CompiledGrammar<br/>include/xgrammar/compiler.h"]
    end

    InputSpec --> PyGrammar
    PyGrammar --> PyCompiler
    PyCompiler --> PyMatcher

    PyGrammar -.->|"PImpl Handle"| CppGrammarImpl
    PyGrammar -.->|"EBNF Parser"| CppGrammarParser
    PyGrammar -.->|"JSON Schema"| CppJsonConverter
    PyCompiler -.->|"outputs"| CppCompiledGrammar
```
Sources: [include/xgrammar/grammar.h:37-164](), [cpp/grammar.cc:40-88]()

---

