<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 7 Grammar Processing Pipeline · fetched 2026-11-18 -->

# Grammar Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar_functor.cc](cpp/grammar_functor.cc)
- [cpp/grammar_functor.h](cpp/grammar_functor.h)
- [cpp/grammar_parser.h](cpp/grammar_parser.h)

</details>



## Purpose and Scope

This document provides a high-level examination of the grammar processing pipeline in `xgrammar`. It traces how grammar definitions from diverse input formats—such as EBNF, JSON Schema, Regex, and Structural Tags—are parsed, optimized, converted into finite state machines, and precomputed into adaptive token masks ready for LLM inference.

As a parent page, this section outlines the overarching architecture and data flow. For detailed technical specifications on each stage, please refer to the respective child pages:
- [EBNF Parser and Grammar Construction](#7.1) — Explains `EBNFLexer`, `ParseEBNF`, macro functions, and `GrammarBuilder` usage [cpp/grammar_parser.h:17-103]().
- [Grammar Optimization Passes](#7.2) — Documents the `GrammarOptimizer` pipeline passes and structural analyzers [cpp/grammar_functor.h:34-85]().
- [Finite State Machine Generation](#7.3) — Details FSM construction, NFA generation, subset construction, minimization, and `CompactFSM` storage [cpp/fsm.h:33-228]().
- [Adaptive Token Mask Precomputation](#7.4) — Explains how `AdaptiveTokenMask` objects are precomputed for tokenizer integration.

For runtime matching using compiled grammars, see [Runtime Matching Engine](#8).

Sources: [cpp/grammar_parser.h:1-107](), [cpp/grammar_functor.h:1-187]()

## Pipeline Overview

The grammar processing pipeline bridges high-level user specifications (Natural Language / Schema Space) with low-level executable data structures (Code Entity Space). The system ingests text representations, builds a CSR-style internal AST via `GrammarBuilder`, applies optimization passes, compiles finite state machines, and precomputes token masks.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["InputFormats<br/>(EBNF, JSON Schema, Regex, Structural Tags)"]
    end

    subgraph "ConversionAndParsing"
        Convert["FormatConverters<br/>(JSONSchemaConverter, etc.)"]
        Lexer["EBNFLexer::Tokenize"]
        Parser["ParseEBNF"]
        Builder["GrammarBuilder"]
    end

    subgraph "NormalizationAndOptimization"
        Mutator["GrammarMutator / GrammarFunctor"]
        Optimizer["GrammarOptimizer<br/>(Inliner, Fuser, DCE)"]
    end

    subgraph "CompilationAndExecution"
        FSM["FSMConstruction<br/>(NFA -> DFA -> CompactFSM)"]
        Masks["AdaptiveTokenMaskPrecomputation"]
        Cache["ThreadSafeLRU / CompiledGrammar"]
    end

    Input --> Convert
    Convert --> Lexer
    Lexer --> Parser
    Parser --> Builder
    Builder --> Mutator
    Mutator --> Optimizer
    Optimizer --> FSM
    FSM --> Masks
    Masks --> Cache
    Cache --> Compiled["CompiledGrammarObject"]
```
**Title**: Complete Grammar Processing Data Flow

Sources: [cpp/grammar_parser.cc:28-104](), [cpp/grammar_functor.cc:47-188](), [cpp/grammar_builder.h:26-164]()

## Stage 1: EBNF Parser and Grammar Construction

The parsing stage ingests EBNF text and constructs an Abstract Syntax Tree (AST) using a Compact Sparse Row (CSR)-style storage format within `Grammar::Impl`. 

Lexical analysis is performed by `EBNFLexer` [cpp/grammar_parser.h:17-87](), which recognizes rule definitions, string literals, character classes, and special attribute blocks (such as `max_tokens`, `capture`, `lazy`, and `temperature`) [cpp/grammar_parser.h:55-81](). The parser `ParseEBNF` [cpp/grammar_parser.h:103-103]() processes these tokens and drives `GrammarBuilder` to construct rule bodies and handle macro functions like `TagDispatch`, `Token`, `ExcludeToken`, and `TokenTagDispatch`.

For details on tokenization rules, macro handling, and AST construction, see [EBNF Parser and Grammar Construction](#7.1).

Sources: [cpp/grammar_parser.h:17-107](), [cpp/grammar_builder.h:26-164]()

## Stage 2: Grammar Optimization Passes

Once the initial grammar is constructed, it undergoes a series of normalization and optimization passes. These passes are implemented as subclasses of `GrammarFunctor` [cpp/grammar_functor.h:34-35]() and `GrammarMutator` [cpp/grammar_functor.cc:47-48](), enabling transformations such as subgrammar merging via `SubGrammarAdderImpl` [cpp/grammar_functor.cc:47-88](), rule unions via `GrammarUnionFunctorImpl` [cpp/grammar_functor.cc:132-153](), and concatenations via `GrammarConcatFunctorImpl` [cpp/grammar_functor.cc:169-188]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        BaseGrammar["Grammar Object"] --> Functor["GrammarFunctor / GrammarMutator"]
        Functor --> SubAdd["SubGrammarAdderImpl"]
        Functor --> Union["GrammarUnionFunctorImpl"]
        Functor --> Concat["GrammarConcatFunctorImpl"]
        SubAdd --> Optimized["Optimized Grammar AST"]
        Union --> Optimized
        Concat --> Optimized
    end
```
**Title**: Grammar Mutator and Functor Processing Workflow

| Component | Role | Code Reference |
|-----------|------|----------------|
| `SubGrammarAdderImpl` | Merges subgrammar rules into a main builder while remapping rule IDs. | [cpp/grammar_functor.cc:47-88]() |
| `GrammarUnionFunctorImpl` | Combines multiple grammars into a single choice-based root rule. | [cpp/grammar_functor.cc:132-153]() |
| `GrammarConcatFunctorImpl` | Concatenates multiple grammars in sequential order. | [cpp/grammar_functor.cc:169-188]() |
| `GrammarFunctor` | Template base class for visitors and mutators across expression types. | [cpp/grammar_functor.h:34-35]() |

For detailed documentation on each optimizer pass, see [Grammar Optimization Passes](#7.2).

Sources: [cpp/grammar_functor.cc:47-188](), [cpp/grammar_functor.h:34-164]()

## Stage 3: Finite State Machine Generation

To achieve high-performance runtime validation, grammar expressions are compiled into Finite State Machines (FSMs). The core FSM architecture utilizes `FSM` [cpp/fsm.h:204-204]() and `FSMEdge` [cpp/fsm.h:33-33]() structures to represent state transitions over character ranges, rule references, and tokens.

1. **NFA Generation**: Grammar expressions are translated into Non-deterministic Finite Automata.
2. **Subset Construction**: NFAs are converted into Deterministic Finite Automata (DFAs).
3. **Hopcroft Minimization**: DFAs are minimized to reduce the state space.
4. **CompactFSM Format**: Minimized DFAs are serialized into a cache-friendly `CompactFSM` [cpp/fsm.h:198-198]() container using `Compact2DArray` [cpp/fsm.h:22-22]().

```mermaid
classDiagram
    class Rule {
      +string name
      +int32_t body_expr_id
      +int32_t lookahead_assertion_id
      +bool is_lazy
      +float temperature
    }
    class GrammarBuilder {
      +AddRule(Rule rule)
      +AddSequence(vector~int32_t~ elements)
      +AddChoices(vector~int32_t~ choices)
      +AddRepeat(int32_t ref_rule_id, int32_t min, int32_t max)
    }
    class FSMEdge {
      +int32_t min
      +int32_t max
      +int32_t target
      +IsCharRange()
      +IsRuleRef()
      +IsToken()
    }
    class FSM {
      +NumStates()
      +GetEdges(int state)
      +ToCompact()
    }
    GrammarBuilder ..> Rule : configures
    FSM *-- FSMEdge : contains
```
**Title**: Grammar Rule and FSM Entity Relationships

For detailed algorithms and data structures, see [Finite State Machine Generation](#7.3).

Sources: [cpp/grammar_builder.h:26-192](), [cpp/fsm.h:33-228]()

## Stage 4: Adaptive Token Mask Precomputation

The final phase of compilation precomputes `AdaptiveTokenMask` objects. This subsystem bridges the grammar state machine with the LLM tokenizer vocabulary. 

Key techniques include:
- **First-Character Filtering**: Prunes vocabulary tokens using character-level bitsets.
- **Token Edge Fast Paths**: Optimizes matching for multi-byte tokens.
- **Lookahead Assertions & LCP Optimization**: Uses Longest Common Prefix matching to avoid redundant parsing during lookahead simulation.
- **Categorization**: Classifies vocabulary tokens into accepted, rejected, or uncertain states for efficient runtime bitmask assembly.

For detailed information on mask precomputation strategies and caching, see [Adaptive Token Mask Precomputation](#7.4).

Sources: [cpp/grammar_parser.cc:28-33](), [cpp/grammar_functor.cc:47-88]()

---

