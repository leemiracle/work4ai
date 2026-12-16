<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 4 Grammar Input Formats · fetched 2026-11-18 -->

# Grammar Input Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/lark_converter.cc](cpp/lark_converter.cc)
- [docs/defining_structures/ebnf_grammar.md](docs/defining_structures/ebnf_grammar.md)
- [docs/defining_structures/lark_grammar.md](docs/defining_structures/lark_grammar.md)
- [tests/python/test_lark.py](tests/python/test_lark.py)

</details>



## Purpose and Scope

XGrammar supports multiple specification formats for defining grammars and structural constraints. These formats range from low-level Extended Backus-Naur Form (EBNF) to higher-level abstractions like JSON Schema, regular expressions, Lark grammars, and the dynamic Structural Tags system. Regardless of the input format, all specifications are ultimately normalized and converted into XGrammar's internal CSR-style representation within `Grammar::Impl` [include/xgrammar/grammar.h:73-75]() before compilation into Finite State Machines.

This page provides a high-level overview of each format and its use cases. For deep technical details, syntax references, and conversion specifics, refer to the child pages linked in each section.

Sources: [include/xgrammar/grammar.h:73-75](), [cpp/grammar.cc:40-85]()

## 4.1 EBNF Grammar Specification

Extended Backus-Naur Form (EBNF) is XGrammar's native grammar specification format [docs/defining_structures/ebnf_grammar.md:3-9](). It provides fine-grained control over grammar rules, sequences, choices, quantifiers (`*`, `+`, `?`, `{m,n}`), character classes (`[...]`), and special constructs like token macros and `TagDispatch`. 

EBNF serves as XGrammar's common intermediate language: all other frontends (JSON Schema, regular expressions, Lark, structural tags) translate their definitions into EBNF before final normalization and automaton construction [docs/defining_structures/ebnf_grammar.md:9-12](). 

For complete details on EBNF syntax, rules, and macros, see [EBNF Grammar Specification](#4.1).

Sources: [docs/defining_structures/ebnf_grammar.md:3-16](), [python/xgrammar/grammar.py:158-175]()

## 4.2 JSON Schema Conversion

XGrammar provides robust conversion from JSON schemas—whether supplied as JSON strings, Python dictionaries, or Pydantic `BaseModel` classes—into underlying EBNF rules [docs/defining_structures/ebnf_grammar.md:9-12](), [python/xgrammar/grammar.py:178-216](). This allows developers to enforce strict JSON structure output from LLMs without manual grammar authoring.

The conversion pipeline supports a wide array of JSON Schema keywords (such as `type`, `properties`, `required`, `anyOf`, `allOf`, and `$ref`) and offers configuration controls for whitespace, indentation, strict mode (rejecting unexpected extra properties), and object key ordering [python/xgrammar/grammar.py:178-216]().

For details on schema feature support, Pydantic integration, and configuration flags, see [JSON Schema Conversion](#4.2).

Sources: [python/xgrammar/grammar.py:178-216](), [cpp/grammar.cc:46-63]()

## 4.3 Regular Expression Grammars

Regular expression grammars allow developers to specify lexical constraints using standard regex patterns [docs/defining_structures/ebnf_grammar.md:129-143](). XGrammar compiles regex patterns via an internal `RegexToEBNF` converter [cpp/grammar.cc:66-71]() into equivalent EBNF representations.

While extremely convenient for validating identifiers, numeric strings, or custom formats, XGrammar's regex support has limitations compared to full-featured backtracking regex engines (e.g., lack of arbitrary lookaround assertions and backreferences) due to the constraints of real-time token bitmask generation.

For details on supported syntax, flags, and conversion rules, see [Regular Expression Grammars](#4.3).

Sources: [cpp/grammar.cc:65-71](), [include/xgrammar/grammar.h:129-134]()

## 4.4 Structural Tags System

The Structural Tags system is an advanced feature designed for dynamic, multi-modal generation scenarios such as function/tool calling and mixed text-plus-structured output [python/xgrammar/grammar.py:228-261](). It uses JSON-configurable format hierarchies (`Format` type hierarchy) to dynamically dispatch between free-form text, reasoning blocks, and structured JSON parameter payloads.

Behind the scenes, structural tags are analyzed and converted into EBNF grammars utilizing special `TagDispatch` constructs, enabling seamless transitions during LLM generation.

For details on format types, tool-calling specs, and analysis pipelines, see [Structural Tags System](#4.4).

Sources: [python/xgrammar/grammar.py:228-261](), [include/xgrammar/grammar.h:148-156]()

## 4.5 Lark Grammar Specification

XGrammar supports a robust dialect of the Lark grammar language via `Grammar.from_lark` [docs/defining_structures/lark_grammar.md:3-9](). Lark provides a highly readable and compact notation for writing rules, terminals, and directives (such as `%import` and `%ignore`) that is fully compatible with the `llguidance` ecosystem [docs/defining_structures/lark_grammar.md:28-30]().

The Lark parser handles terminals, case-insensitive literals, custom regular expression terminals, and external named grammars referenced via `@name` [docs/defining_structures/lark_grammar.md:34-47]().

For details on Lark syntax, terminals, directives, and compiler integration, see [Lark Grammar Specification](#4.5).

Sources: [docs/defining_structures/lark_grammar.md:3-48](), [python/xgrammar/grammar.py:218-226]()

## Format Conversion Architecture

To bridge natural language input specifications to internal code entities, XGrammar routes each input format through dedicated parsers and converters before applying the `GrammarNormalizer` [cpp/grammar.cc:40-85]().

Diagram: "Format-to-Grammar Conversion Pipeline"
```mermaid
graph TB
    subgraph "Natural Language Space"
        EBNFInput["EBNFString"]
        JSONInput["JSONSchemaOrPydantic"]
        RegexInput["RegexPattern"]
        LarkInput["LarkString"]
        STInput["StructuralTagJSON"]
    end

    subgraph "Code Entity Space"
        EBNFParser["Grammar::from_ebnf"]
        JSONConv["Grammar::from_json_schema"]
        RegexConv["Grammar::from_regex"]
        LarkConv["Grammar::from_lark"]
        STConv["Grammar::from_structural_tag"]
        Normalizer["GrammarNormalizer"]
        GrammarObj["Grammar::Impl"]
    end

    EBNFInput --> EBNFParser
    JSONInput --> JSONConv
    RegexInput --> RegexConv
    LarkInput --> LarkConv
    STInput --> STConv

    EBNFParser --> Normalizer
    JSONConv --> Normalizer
    RegexConv --> Normalizer
    LarkConv --> Normalizer
    STConv --> Normalizer

    Normalizer --> GrammarObj
```

Sources: [cpp/grammar.cc:40-85](), [python/xgrammar/grammar.py:158-261]()

Diagram: "Grammar Compilation Flow"
```mermaid
graph LR
    subgraph "Input Space"
        Grammar["Grammar"]
        Tokenizer["TokenizerInfo"]
    end

    subgraph "Code Entity Space"
        Compiler["GrammarCompiler"]
        Cache["ThreadSafeLRU"]
        CompiledGrammar["CompiledGrammar"]
    end

    Grammar & Tokenizer --> Compiler
    Compiler --> Cache
    Cache --> CompiledGrammar
```

Sources: [include/xgrammar/grammar.h:73-75](), [include/xgrammar/compiler.h:57-112]()

---

