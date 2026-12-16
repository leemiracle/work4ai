<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 13 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/fsm.cc](cpp/fsm.cc)
- [cpp/fsm.h](cpp/fsm.h)
- [cpp/grammar_functor.cc](cpp/grammar_functor.cc)
- [cpp/grammar_functor.h](cpp/grammar_functor.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)
- [cpp/grammar_parser.h](cpp/grammar_parser.h)
- [cpp/structural_tag.h](cpp/structural_tag.h)
- [cpp/support/union_find_set.h](cpp/support/union_find_set.h)
- [docs/structural_tag/structural_tag.md](docs/structural_tag/structural_tag.md)
- [python/xgrammar/structural_tag.py](python/xgrammar/structural_tag.py)
- [tests/cpp/test_fsm.cc](tests/cpp/test_fsm.cc)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout XGrammar. It covers core data structures, algorithms, and system components required for onboarding engineers to understand the implementation and data flow.

## Core Concepts

### EBNF (Extended Backus-Naur Form)
The primary input format for XGrammar. The library uses a specific flavor of EBNF to define the structural constraints of LLM generation, following the GBNF (GGML BNF) specification. It supports standard constructs (sequences, choices) and custom extensions like `TagDispatch`, `Token`, and `ExcludeToken` macros [cpp/grammar_impl.h:160-170]().
*   **Implementation**: `EBNFLexer` and `EBNFParser` process the string into a `GrammarBuilder` [cpp/grammar_parser.h:17-104]().
*   **Code Pointers**: `xgrammar::Grammar::FromEBNF` [cpp/grammar.cc:40-44](), `ParseEBNF` [cpp/grammar_parser.h:103-103]().

### Structural Tag
A high-level abstraction for defining complex structured outputs (like tool calls or reasoning blocks) without writing raw EBNF. It allows for dynamic dispatch based on triggers and handles transitions between "Any Text" and structured segments [cpp/structural_tag.h:222-235]().
*   **Implementation**: Defined as a `std::variant` of various format types (e.g., `ConstStringFormat`, `JSONSchemaFormat`, `TriggeredTagsFormat`) in `cpp/structural_tag.h` [cpp/structural_tag.h:52-72]().
*   **Code Pointers**: `xgrammar.structural_tag` [python/xgrammar/structural_tag.py:186-196](), `xgrammar::Grammar::FromStructuralTag` [cpp/grammar.cc:81-85]().

### Token Bitmask
A compressed bit-vector (using `int32_t` elements) where each bit corresponds to a token ID in the LLM's vocabulary. A `1` indicates the token is accepted by the grammar at the current state, and `0` indicates it is rejected [cpp/grammar_matcher.cc:42-45]().
*   **Implementation**: The bitmask uses `int32` for PyTorch and FFI compatibility [cpp/grammar_matcher.cc:167-170](). It is managed via `DynamicBitset` [cpp/grammar_matcher.cc:29-29]().
*   **Code Pointers**: `CheckAndGetBitmaskPtr` [cpp/grammar_matcher.cc:166-166](), `FillNextTokenBitmask` [cpp/grammar_matcher.cc:104-104]().

Sources: [cpp/structural_tag.h:52-72](), [cpp/grammar_matcher.cc:29-170](), [cpp/grammar.cc:40-85](), [cpp/grammar_impl.h:160-170](), [cpp/grammar_parser.h:17-104](), [python/xgrammar/structural_tag.py:186-196]().

---

## Data Structures

### Grammar (Internal Representation)
The internal representation of the parsed EBNF. It stores rules and grammar expressions in a CSR-style (Compressed Sparse Row) format for memory efficiency.
*   **Implementation**: `Grammar::Impl` stores expressions using an `indptr` and `data` structure [cpp/grammar_impl.h:233-234]().
*   **Code Pointers**: `Grammar` class [cpp/grammar.cc:37-37](), `GrammarBuilder` [cpp/grammar_functor.cc:26-26]().

### FSM (Finite State Machine)
XGrammar converts grammar rules into FSMs (NFAs or DFAs) to perform byte-level or token-level matching.
*   **Implementation**: FSMs use specific edge types to handle characters, rule references, and tokens [cpp/fsm.h:40-59]().
*   **Edge Types**: Includes `kCharRange`, `kRuleRef`, `kToken`, and `kExcludeToken` [cpp/fsm.h:42-58]().
*   **Storage**: Uses `CompactFSM` with `Compact2DArray` for efficient edge lookups [cpp/fsm.h:22-24]().

### AdaptiveTokenMask
A precomputed structure associated with a grammar state. It categorizes the entire vocabulary into sets of accepted, rejected, and uncertain tokens (tokens that require further simulation) [cpp/grammar_compiler.cc:135-140]().
*   **Implementation**: Managed by the `GrammarCompiler` and cached to avoid redundant bitmask computations [cpp/grammar_compiler.cc:62-84]().

### ParserState
Represents the current position of the Earley Parser within a grammar rule.
*   **Fields**: Includes `rule_id`, `sequence_id`, `element_id`, and `rule_start_pos` [cpp/earley_parser.h:44-68]().
*   **Sub-elements**: Tracks `sub_element_id` for multi-byte UTF-8 sequences and `partial_codepoint` [cpp/earley_parser.h:97-103]().

Sources: [cpp/grammar_impl.h:233-234](), [cpp/fsm.h:22-59](), [cpp/earley_parser.h:44-103](), [cpp/grammar_compiler.cc:62-140](), [cpp/grammar_functor.cc:26-26]().

---

## Algorithms

### Earley Parsing
The core algorithm used for matching strings against the grammar. It supports context-free grammars and handles recursion. XGrammar optimizes this by using FSMs for the "Scan" phase [cpp/earley_parser.cc:126-150]().
*   **Operations**: Implements `Scan`, `Predict`, and `Complete` [cpp/earley_parser.cc:126-150]().
*   **Implementation**: `EarleyParser` serves as the base for the matching engine [cpp/earley_parser.h:40-40]().

### JSON Schema to EBNF Conversion
A two-stage process that parses JSON Schema into a `SchemaSpec` IR and then generates EBNF rules.
*   **Implementation**: `JSONSchemaToGrammar` handles the conversion of JSON types into EBNF [cpp/grammar.cc:56-58](). The `JSONSchemaConverter` class is responsible for this process [cpp/json_schema_converter.cc:6-6]().
*   **Formatting**: Supports options like `max_whitespace_cnt` for generated JSON [cpp/json_schema_converter.h:92-92]().

Sources: [cpp/earley_parser.cc:126-150](), [cpp/earley_parser.h:40](), [cpp/grammar.cc:56-58](), [cpp/json_schema_converter.cc:6-6](), [cpp/json_schema_converter.h:92-92]().

---

## System Components

### GrammarCompiler
The component responsible for taking a `Grammar` and a `TokenizerInfo` and producing a `CompiledGrammar`. It precomputes `AdaptiveTokenMask` objects and manages the rule-level cache [cpp/grammar_compiler.cc:42-56]().

### GrammarMatcher
The runtime engine that tracks the state of generation. It accepts tokens/strings and fills bitmasks for the LLM [cpp/grammar_matcher.cc:3-7]().
*   **Key Methods**: `AcceptToken`, `AcceptString`, `FillNextTokenBitmask`, `Rollback` [cpp/grammar_matcher.cc:99-124]().

### TokenizerInfo
A wrapper around LLM tokenizer metadata. It provides the decoded vocabulary used to build FSM edges and bitmasks [cpp/grammar_matcher.cc:167-184]().

Sources: [cpp/grammar_compiler.cc:42-56](), [cpp/grammar_matcher.cc:3-184]().

---

## Architecture Diagrams

### From Grammar Definition to Code Entities
This diagram maps high-level input formats to the specific C++ and Python classes that handle them.

```mermaid
graph TD
    subgraph Natural_Language_User_Space
        EBNF_Str["EBNF String"]
        JSON_Schema["JSON Schema / Pydantic"]
        ST_Dict["Structural Tag Dict"]
    end

    subgraph Python_Entity_Space
        PyGrammar["xgrammar.Grammar"]
        PyCompiler["xgrammar.GrammarCompiler"]
        PyMatcher["xgrammar.GrammarMatcher"]
    end

    subgraph Cpp_Entity_Space_Core
        CppGrammar["xgrammar::Grammar::Impl"]
        GrammarBuilder["xgrammar::GrammarBuilder"]
        JSONSchemaConverter["xgrammar::JSONSchemaConverter"]
        EarleyParser["xgrammar::EarleyParser"]
    end

    EBNF_Str -->|"from_ebnf"| GrammarBuilder
    JSON_Schema -->|"from_json_schema"| JSONSchemaConverter
    ST_Dict -->|"from_structural_tag"| GrammarBuilder
    
    JSONSchemaConverter --> GrammarBuilder
    GrammarBuilder --> CppGrammar
    
    CppGrammar -->|"Compiled_by"| PyCompiler
    PyCompiler -->|"Produces"| PyMatcher
    PyMatcher -->|"Uses"| EarleyParser
```
Sources: [cpp/grammar.cc:40-85](), [cpp/grammar_functor.cc:26-26](), [cpp/earley_parser.h:40](), [cpp/json_schema_converter.cc:6-6]().

### Data Flow: Token Acceptance and Masking
This diagram illustrates how a token is processed and how the next mask is generated, bridging system logic to code symbols.

```mermaid
sequenceDiagram
    participant LLM as "LLM Inference Engine"
    participant GM as "GrammarMatcher (cpp/grammar_matcher.cc)"
    participant EP as "EarleyParser (cpp/earley_parser.cc)"
    participant FSM as "CompactFSM (cpp/fsm.h)"

    LLM->>GM: "AcceptToken(token_id)"
    GM->>EP: "Advance state"
    EP->>FSM: "Check FSMEdgeType::kToken"
    Note over EP: "Updates ParserState<br/>(rule_id, element_id)"
    
    LLM->>GM: "FillNextTokenBitmask(bitmask)"
    GM->>EP: "Get possible transitions"
    EP->>FSM: "GetEdges(state_id)"
    
    alt is uncertain
        GM->>EP: "Simulation via Scan/Predict/Complete"
    end
    
    GM->>LLM: "apply_token_bitmask_inplace(logits)"
```
Sources: [cpp/grammar_matcher.cc:95-124](), [cpp/earley_parser.cc:126-150](), [cpp/fsm.h:40-59]().

---

## Technical Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CSR Storage** | Compressed Sparse Row format used to store grammar expressions. | `grammar_expr_data_` in [cpp/grammar_impl.h:234]() |
| **TagDispatch** | A grammar expression that routes matching to different sub-rules based on triggers. | `kTagDispatch` in [cpp/grammar_impl.h:168]() |
| **Lookahead Assertion** | A constraint that requires a pattern to follow a rule without consuming it. | `lookahead_assertion_id` in [cpp/grammar_impl.h:81]() |
| **EdgeAuxData** | Auxiliary data storage for FSM edges like `kRepeatRef` or `kToken`. | `edge_aux_data_` in [cpp/fsm.h:215]() |
| **Epsilon Closure** | The set of states reachable from a given state using only epsilon transitions. | `GetEpsilonClosure` in [cpp/fsm.cc:157]() |
| **GrammarFunctor** | Base class for visitors and mutators of the BNF grammar. | `GrammarFunctor` in [cpp/grammar_functor.h:34]() |
| **RepeatEdgeRef** | View into auxiliary data for a repeat edge. | `RepeatEdgeRef` in [cpp/fsm.h:145]() |
| **Earley Parser** | The underlying engine used to handle context-free grammars. | `EarleyParser` in [cpp/earley_parser.h:40]() |
| **SubGrammarAdder** | Helper to visit a subgrammar and add its rules to a builder. | `SubGrammarAdderImpl` in [cpp/grammar_functor.cc:47]() |
| **SchemaSpec** | Intermediate Representation (IR) for JSON Schema elements. | `SchemaSpec` in [cpp/json_schema_converter.h:176]() |
| **SuffixStopInfo** | Metadata for handling dynamic termination markers (e.g. `</think>`). | `SuffixStopInfo` in [cpp/grammar_impl.h:116]() |
| **JSONFormat** | Enum specifying model-specific structured output flavors (JSON, XML variants). | `JSONFormat` in [cpp/json_schema_converter.h:196]() |
| **CaptureOccurrence** | Represents a specific instance of a captured rule during parsing. | `CaptureOccurrence` in [cpp/earley_parser.cc:38-44]() |
| **LarkToGrammar** | Converter for the Lark grammar dialect into XGrammar's internal representation. | `LarkToGrammar` in [cpp/grammar.cc:78]() |

Sources: [cpp/grammar_impl.h:81-234](), [cpp/fsm.h:145-215](), [cpp/fsm.cc:157](), [cpp/grammar_functor.cc:47](), [cpp/grammar_functor.h:34](), [cpp/earley_parser.h:40](), [cpp/json_schema_converter.h:176-204](), [cpp/earley_parser.cc:38-44](), [cpp/grammar.cc:78]().