<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 6 Structural Tags Deep Dive · fetched 2026-11-18 -->

# Structural Tags Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/structural_tag.cc](cpp/structural_tag.cc)
- [tests/python/test_structural_tag_converter.py](tests/python/test_structural_tag_converter.py)

</details>



## Purpose and Scope

This document provides a technical exploration of the **Structural Tag** system in XGrammar. Structural tags are XGrammar's most advanced feature, providing a JSON-configurable framework for dynamic grammar generation. Unlike static EBNF, structural tags allow for flexible, context-output formats that can mix free-form text with strictly constrained structures like tool calls and reasoning blocks [tests/python/test_structural_tag_converter.py:1-14]().

The system is designed to be:
*   **Flexible**: Supports complex nested structures including reasoning tags and parallel tool calling [tests/python/test_structural_tag_converter.py:152-184]().
*   **Dynamic**: Dispatches to specific grammars only when pre-set string or token triggers are encountered [cpp/structural_tag.cc:80-139]().
*   **Model-Agnostic**: Provides built-in support for various model families through standardized format generators.

Sources: [tests/python/test_structural_tag_converter.py:1-14](), [cpp/structural_tag.cc:80-139]()

## System Architecture

The Structural Tag system operates as a high-level abstraction layer over the core EBNF engine. It follows a multi-phase transformation pipeline to turn a JSON-based `Format` specification into a compiled `Grammar` object.

### Structural Tag Transformation Pipeline

Title: "Structural Tag Transformation Pipeline"
```mermaid
graph TB
    subgraph "InputSpace"
        [ST]"StructuralTagObject/JSON"
        [BT]"get_model_structural_tag"
    end

    subgraph "AnalysisAndResolution"
        [STR]"xgrammar::StructuralTagTokenResolver"
        [STA]"xgrammar::StructuralTagAnalyzer"
    end

    subgraph "Conversion"
        [STGC]"xgrammar::StructuralTagGrammarConverter"
        [GB]"xgrammar::GrammarBuilder"
    end

    subgraph "CodeEntitySpace"
        [G]"xgrammar::Grammar"
        [TD]"TagDispatchExpression"
    end

    ST --> STR
    BT --> STR
    STR -- "ResolveTokenIDs" --> STA
    STA -- "PropagateEndConditions" --> STGC
    STGC -- "VisitFormats" --> GB
    GB -- "BuildEBNFAST" --> G
    STGC -- "InjectSpecialOp" --> TD
```

**Pipeline Phases:**
1.  **Token Resolution**: `StructuralTagTokenResolver` converts human-readable token strings or integer IDs into the internal vocabulary mapping used by `TokenizerInfo`.
2.  **Structural Analysis**: `StructuralTagAnalyzer` performs a recursive pass to detect "unlimited" formats (like `any_text`) and automatically propagates "end conditions" from parent tags to child content.
3.  **Grammar Conversion**: `StructuralTagGrammarConverter` visits the format hierarchy and generates EBNF rules, utilizing the `TagDispatch` construct for efficient trigger-based switching [cpp/structural_tag.cc:80-139]().

Sources: [cpp/structural_tag.cc:80-196]()

## Format Type Hierarchy

The system defines a rich hierarchy of `Format` types, categorized into basic atomic units and combinatorial structures. These are implemented as a `std::variant` in C++ and Pydantic models in Python [tests/python/test_structural_tag_converter.py:1-12]().

| Category | Type | Code Reference | Purpose |
| :--- | :--- | :--- | :--- |
| **Atomic** | `ConstStringFormat` | [cpp/structural_tag.cc:87-92]() | Matches a literal string exactly. |
| | `JSONSchemaFormat` | [cpp/structural_tag.cc:94-111]() | Generates EBNF from a JSON Schema with XML style support. |
| | `AnyTextFormat` | [cpp/structural_tag.cc:127-139]() | Matches arbitrary text with exclusions. |
| | `TokenFormat` | [cpp/structural_tag.cc:187-196]() | Matches a specific token ID or string. |
| | `RegexFormat` | [cpp/structural_tag.cc:120-125]() | Matches a regular expression pattern. |
| **Composite** | `SequenceFormat` | [cpp/structural_tag.cc:147-152]() | Ordered list of formats. |
| | `OrFormat` | [cpp/structural_tag.cc:154-159]() | Choice between multiple formats. |
| | `TagFormat` | [cpp/structural_tag.cc:161-185]() | Wraps content in `begin` and `end` tags. |
| **Dynamic** | `TriggeredTagsFormat` | [cpp/structural_tag.cc:80-86]() | String-trigger based dispatching for tool calling. |
| | `TokenTriggeredTagsFormat` | [cpp/structural_tag.cc:80-86]() | Token-trigger based dispatching for special tokens. |

For a full specification of each format type and its parameters, see **[Format Type Hierarchy and Specification](#6.1)**.

Sources: [cpp/structural_tag.cc:80-207](), [tests/python/test_structural_tag_converter.py:1-12]()

## Dynamic Dispatch and Tool Calling

The core strength of Structural Tags lies in dynamic dispatch mechanisms that allow the model to generate free-form text until a specific "trigger" is encountered, at which point the grammar switches to a constrained mode for tool calls or structured payloads [tests/python/test_structural_tag_converter.py:175-184]().

### The Triggering Mechanism

Title: "Dynamic Trigger and Dispatch Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [Input]"'I will check the weather.'"
        [Trigger]"'<function='"
        [Content]"'get_weather({\"city\": \"London\"})'"
        [End]"'</function>'"
    end

    subgraph "CodeEntitySpace"
        [Matcher]"xgrammar::GrammarMatcher"
        [TD]"TagDispatch"
        [JS]"xgrammar::JSONSchemaConverter"
        [STC]"xgrammar::StructuralTagGrammarConverter"
    end

    Input --> Matcher
    Trigger -- "Matches AC Automaton" --> TD
    TD -- "Activate Schema Rule" --> JS
    Content --> JS
    End -- "Exit Dispatch" --> TD
    STC -- "Generates Rules" --> TD
```

**Key Features:**
*   **Automatic End Detection**: Unlimited formats like `any_text` automatically inherit the `end` strings of their parent `TagFormat` as exclusion rules via detected end strings [cpp/structural_tag.cc:131-131]().
*   **Dispatch Controls**: Parameters allow fine-grained control over parallel tool calling and forced responses.

For details on implementing tool calling patterns, see **[Triggered Tags and Tool Calling](#6.3)**.

Sources: [cpp/structural_tag.cc:120-139](), [tests/python/test_structural_tag_converter.py:175-184]()

## Model-Specific Built-ins

To simplify deployment, XGrammar provides built-in model structural tag utilities. These functions abstract the complexities of different model providers' tool-calling formats (e.g., Llama's JSON-in-text vs. Qwen's XML-style parameters) into a single API call [tests/python/test_structural_tag_converter.py:175-176]().

Supported model styles include:
*   `llama`: Meta-Llama family integration.
*   `qwen`: Qwen family XML-based parameter tags.
*   `deepseek`: Support for reasoning (`<think>`) and specialized tool tokens.
*   `minimax`, `glm`, `cohere`, `exaone`, `kimi`: XML and structured formats for various model providers.

For documentation on model-specific configurations and reasoning support, see **[Built-in Structural Tags for Model Types](#6.4)**.

Sources: [tests/python/test_structural_tag_converter.py:175-184]()

## Child Pages

*   **[Format Type Hierarchy and Specification](#6.1)**: Detailed reference for all `Format` subclasses and their JSON/Python parameters.
*   **[Analysis and Conversion Pipeline](#6.2)**: Deep dive into `StructuralTagAnalyzer`, `StructuralTagTokenResolver`, and the EBNF generation logic.
*   **[Triggered Tags and Tool Calling](#6.3)**: Advanced implementation guide for dynamic dispatch, parallel tool calling, and complex tool-use patterns.
*   **[Built-in Structural Tags for Model Types](#6.4)**: Guide to using structural tag builders for production model integration with reasoning and tool definition.

---

