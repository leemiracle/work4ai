<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 8 Runtime Matching Engine · fetched 2026-11-18 -->

# Runtime Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)

</details>



The Runtime Matching Engine is the core component that performs real-time grammar matching during LLM generation. It accepts tokens from the LLM, validates them against the compiled grammar, and generates bitmasks that constrain which tokens are valid for the next generation step [cpp/grammar_matcher.cc:4-7](). This page covers the matching algorithm, state management, bitmask generation, and hardware acceleration.

**Related Pages**: For grammar compilation that prepares grammars for matching, see [Grammar Compilation](#2.2). For conceptual overview of matching, see [Grammar Matching](#2.3).

## System Architecture

The runtime matching engine consists of several interconnected components working together to enable grammar-guided generation:

Title: Runtime Matching Engine Data Flow
```mermaid
graph TB
    subgraph "InputSpace"
        CompiledGrammar["CompiledGrammar"]
        Token["TokenIDOrString"]
    end
    
    subgraph "GrammarMatcher[cpp/grammar_matcher.cc]"
        EarleyParser["EarleyParser[cpp/earley_parser.cc]"]
        StateHistory["StateHistory"]
    end
    
    subgraph "Token Acceptance Logic"
        AtomicPath["AtomicTokenPath"]
        BytePath["ByteByBytePath"]
        Merge["MergeResults"]
    end
    
    subgraph "Bitmask Generation"
        EpsilonClosure["EpsilonClosure"]
        MaskQuery["AdaptiveTokenMaskQuery"]
        Simulation["UncertainTokenSimulation"]
        Assembly["BitmaskAssembly"]
    end
    
    subgraph "Hardware Acceleration Kernels"
        Bitmask["TokenBitmask"]
        CPUKernel["ApplyTokenBitmaskInplaceCPU"]
        TritonKernel["apply_token_bitmask_inplace_triton"]
        CUDAKernel["apply_token_bitmask_inplace_cuda"]
        MLXKernel["apply_token_bitmask_inplace_mlx"]
    end
    
    subgraph "OutputSpace"
        Logits["MaskedLogits"]
    end
    
    CompiledGrammar --> EarleyParser
    Token --> AtomicPath
    Token --> BytePath
    
    AtomicPath --> Merge
    BytePath --> Merge
    Merge --> StateHistory
    StateHistory --> EarleyParser
    
    EarleyParser --> EpsilonClosure
    EpsilonClosure --> MaskQuery
    MaskQuery --> Simulation
    Simulation --> Assembly
    
    Assembly --> Bitmask
    Bitmask --> CPUKernel
    Bitmask --> TritonKernel
    Bitmask --> CUDAKernel
    Bitmask --> MLXKernel
    
    CPUKernel --> Logits
    TritonKernel --> Logits
    CUDAKernel --> Logits
    MLXKernel --> Logits
```

**Sources**: [cpp/grammar_matcher.cc:4-7](), [cpp/earley_parser.cc:3-4](), [cpp/grammar_matcher.cc:332-422]()

The matching engine operates in two main phases:
1. **Token Acceptance Phase**: Updates parser state by accepting a token (either via atomic token edges or byte-by-byte character matching) [cpp/grammar_matcher.cc:99]().
2. **Bitmask Generation Phase**: Computes which tokens are valid for the next step by querying precomputed masks and simulating uncertain tokens [cpp/grammar_matcher.cc:104]().

## Core Components and Data Structures

### GrammarMatcher Class Hierarchy

Title: GrammarMatcher Implementation Hierarchy
```mermaid
graph TB
    subgraph "Python Layer"
        PyGrammarMatcher["GrammarMatcher"]
    end
    
    subgraph "C++ Layer"
        CppGrammarMatcher["GrammarMatcherImpl"]
        EarleyParserBase["EarleyParser[cpp/earley_parser.h]"]
    end
    
    subgraph "Core Data Structures"
        ParserState["ParserState[cpp/earley_parser.h]"]
        StateHistory["scanable_state_history_"]
        CompletableStates["rule_id_to_completable_states_"]
    end
    
    PyGrammarMatcher --> CppGrammarMatcher
    CppGrammarMatcher -.inherits.-> EarleyParserBase
    
    CppGrammarMatcher --> ParserState
    EarleyParserBase --> StateHistory
    EarleyParserBase --> CompletableStates
```

**Sources**: [cpp/grammar_matcher.cc:332-422](), [cpp/earley_parser.h:44-162]()

### ParserState Structure

The `ParserState` struct encapsulates a position in the Earley parsing process [cpp/earley_parser.h:44-162]():

| Field | Type | Purpose |
|-------|------|---------|
| `rule_id` | `int32_t` | Current rule being matched [cpp/earley_parser.h:77]() |
| `sequence_id` | `int32_t` | Which choice/sequence within the rule [cpp/earley_parser.h:80]() |
| `element_id` | `int32_t` | Position within the sequence or FSM node ID [cpp/earley_parser.h:86]() |
| `rule_start_pos` | `int32_t` | Input position where this rule was predicted [cpp/earley_parser.h:89]() |
| `sub_element_id` | `int32_t` | Position within current element (byte offset or UTF-8 state) [cpp/earley_parser.h:97]() |
| `repeat_count` | `int32_t` | Number of repetitions completed for `kRepeat` [cpp/earley_parser.h:100]() |
| `partial_codepoint` | `int32_t` | Accumulated UTF-8 codepoint during decoding [cpp/earley_parser.h:103]() |
| `budget_deadline` | `int32_t` | Token budget constraint for the current rule [cpp/earley_parser.h:94]() |
| `active_temperature_rule_id` | `int32_t` | Innermost rule specifying sampling temperature [cpp/earley_parser.h:106]() |
| `char_budget_deadline` | `int32_t` | Character budget constraint for the current rule [cpp/earley_parser.h:110]() |

**Sources**: [cpp/earley_parser.h:44-162]()

---

## Earley Parser Implementation

The Earley parser is a top-down chart parsing algorithm optimized for LLM token generation with specific enhancements for FSM-based rules and token edges [cpp/earley_parser.cc:3-4](). It handles Scan, Predict, and Complete operations, manages parser states, and utilizes `RepeatDetector` for loop detection.

For full technical details, see [Earley Parser Implementation](#8.1).

**Sources**: [cpp/earley_parser.cc:3-132](), [cpp/earley_parser.h:44-176]()

---

## Token Acceptance and State Management

XGrammar employs a dual-path token acceptance mechanism supporting both atomic tokens and byte-by-byte matching [cpp/grammar_matcher.cc:99](). It manages state histories, supports rollbacks for speculative decoding [cpp/grammar_matcher.cc:124](), enforces token and character budgets, tracks captures, and validates stop tokens.

For full technical details, see [Token Acceptance and State Management](#8.2).

**Sources**: [cpp/grammar_matcher.cc:99-135](), [cpp/earley_parser.cc:107-124]()

---

## Token Bitmask Generation

The bitmask generation routine (`FillNextTokenBitmask`) computes the set of legal tokens for the next inference step [cpp/grammar_matcher.cc:104](). It executes epsilon closure traversal, queries `AdaptiveTokenMask` structures, simulates uncertain tokens, and assembles the compressed bitmask via `DynamicBitset` [cpp/grammar_matcher.cc:42]().

For full technical details, see [Token Bitmask Generation](#8.3).

**Sources**: [cpp/grammar_matcher.cc:42-53](), [cpp/grammar_matcher.cc:104]()

---

## Hardware Acceleration Kernels

XGrammar provides multi-backend acceleration kernels (`apply_token_bitmask_inplace`) to apply bitmasks directly to model logits [cpp/grammar_matcher.cc:166-193](). Supported backends include CPU, Triton, CUDA, MLX, and Torch Compile, automatically selected based on device specifications.

For full technical details, see [Hardware Acceleration Kernels](#8.4).

**Sources**: [cpp/grammar_matcher.cc:166-193]()

---

## LLM Integration Patterns

Integration with LLM serving engines and frameworks (such as HuggingFace `LogitsProcessor` or `mlx-lm`) is achieved by coordinating bitmask generation, in-place logit masking, and token acceptance [cpp/grammar_matcher.cc:99-110]().

For full technical details, see [LLM Integration Patterns](#8.5).

**Sources**: [cpp/grammar_matcher.cc:99-110]()

---

