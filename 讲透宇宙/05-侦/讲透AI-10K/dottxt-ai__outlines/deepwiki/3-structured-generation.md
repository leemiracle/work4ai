<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · page 3 Structured Generation · fetched 2026-11-19 -->

# Structured Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/advanced/logits_processors.md](docs/features/advanced/logits_processors.md)
- [docs/features/core/generator.md](docs/features/core/generator.md)
- [docs/features/core/output_types.md](docs/features/core/output_types.md)
- [docs/features/index.md](docs/features/index.md)
- [docs/features/utility/application.md](docs/features/utility/application.md)
- [outlines/types/__init__.py](outlines/types/__init__.py)
- [outlines/types/dsl.py](outlines/types/dsl.py)
- [outlines/types/json_schema_utils.py](outlines/types/json_schema_utils.py)
- [tests/types/test_dsl.py](tests/types/test_dsl.py)
- [tests/types/test_json_schema_utils.py](tests/types/test_json_schema_utils.py)

</details>



Structured generation is the core capability of Outlines that guarantees LLM outputs match a specified structure **during token generation**, not through post-processing. This page documents the type system and constraint enforcement mechanisms that enable structured generation.

For information about specific model integrations and how they implement structured generation, see [Model Integrations](#2). For details on how constraints are enforced via logits manipulation, see [Structured Generation Backends](#4.3).

---

## Overview

Structured generation works by constraining the model's token generation to only produce valid outputs according to a specification. Outlines supports four primary constraint types:

| Constraint Type | Description | Use Case |
|-----------------|-------------|----------|
| **JsonSchema** | Matches JSON schemas, Pydantic models, TypedDicts, dataclasses | Structured data extraction, API responses |
| **Regex** | Matches regular expression patterns | Phone numbers, emails, custom formats |
| **CFG** | Context-free grammars in EBNF notation | Complex nested structures, domain-specific languages |
| **Choice** | Selects from predefined options | Classification, multiple choice |

The constraint enforcement mechanism differs based on model type:

```mermaid
graph TB
    subgraph "User Input"
        PT["Python Type<br/>(int, str, Pydantic, etc.)"]
    end
    
    subgraph "Type System Conversion"
        PTT["python_types_to_terms()"]
        Term["Term Instance<br/>(JsonSchema, Regex, CFG)"]
    end
    
    subgraph "Steerable Models"
        TR["to_regex()"]
        Backend["Backend creates<br/>LogitsProcessor"]
        TokenMask["Token-level masking<br/>during generation"]
    end
    
    subgraph "Black Box Models"
        TypeAdapter["TypeAdapter formats<br/>to API config"]
        NativeAPI["Native API<br/>enforcement"]
    end
    
    PT --> PTT
    PTT --> Term
    
    Term --> TR
    Term --> TypeAdapter
    
    TR --> Backend
    Backend --> TokenMask
    
    TypeAdapter --> NativeAPI
```

**Diagram: Structured Generation Flow**

Sources: [outlines/types/dsl.py:10-13](), [docs/features/core/output_types.md:7-23](), [docs/features/advanced/logits_processors.md:15-25]()

---

## The Type System and DSL

### Term Base Class

All constraint types inherit from the `Term` base class, which provides the foundational DSL for defining output structures.

```mermaid
classDiagram
    class Term {
        +validate(value: str) str
        +matches(value: str) bool
        +optional() Optional
        +exactly(count: int) QuantifyExact
        +at_least(count: int) QuantifyMinimum
        +at_most(count: int) QuantifyMaximum
        +between(min, max) QuantifyBetween
        +one_or_more() KleenePlus
        +zero_or_more() KleeneStar
        +__add__(other) Sequence
        +__or__(other) Alternatives
    }
    
    class String {
        +value: str
    }
    
    class Regex {
        +pattern: str
    }
    
    class JsonSchema {
        +schema: str
        +whitespace_pattern: Optional~str~
    }
    
    class CFG {
        +definition: str
    }
    
    class Choice {
        +items: List~Any~
    }
    
    class Sequence {
        +terms: List~Term~
    }
    
    class Alternatives {
        +terms: List~Term~
    }
    
    class KleeneStar {
        +term: Term
    }
    
    class KleenePlus {
        +term: Term
    }
    
    class Optional {
        +term: Term
    }
    
    class QuantifyExact {
        +term: Term
        +count: int
    }
    
    Term <|-- String
    Term <|-- Regex
    Term <|-- JsonSchema
    Term <|-- CFG
    Term <|-- Choice
    Term <|-- Sequence
    Term <|-- Alternatives
    Term <|-- KleeneStar
    Term <|-- KleenePlus
    Term <|-- Optional
    Term <|-- QuantifyExact
```

**Diagram: Term Class Hierarchy**

The `Term` class provides:
- **Validation**: `validate()` checks if a value matches the constraint using the generated regex [outlines/types/dsl.py:144-151]().
- **Matching**: `matches()` returns boolean for constraint satisfaction [outlines/types/dsl.py:153-164]().
- **DSL Operators**: Methods for composing constraints like `__add__` and `__or__` [outlines/types/dsl.py:104-126]().
- **Quantifiers**: Repetition methods like `exactly`, `at_least`, and `between` [outlines/types/dsl.py:188-208]().

Sources: [outlines/types/dsl.py:82-208](), [tests/types/test_dsl.py:69-156]()

### Converting Python Types to Terms

The `python_types_to_terms()` function is the entry point for converting Python type annotations into `Term` instances. This allows users to pass standard Python types directly to a `Generator` [docs/features/core/generator.md:53-82]().

The conversion handles:

| Python Type | Output Term | Example / Pattern |
|-------------|-------------|---------|
| `int` | `types.integer` | `[+-]?(0\|[1-9][0-9]*)` |
| `float` | `types.number` | Scientific notation support |
| `str` | `types.string` | `"[^"]*"` |
| `bool` | `types.boolean` | `(True\|False)` |
| `Pydantic/TypedDict/dataclass` | `JsonSchema` | Schema derived from model |
| `Literal["a", "b"]` | `Alternatives` | Choice between literals |
| `Union[T1, T2]` | `Alternatives` | Choice between types |
| `list[T]` | `Sequence` | JSON-style list structure |
| `Enum` | `Alternatives` | Choice between members |

Sources: [outlines/types/dsl.py:707-799](), [outlines/types/__init__.py:94-140](), [docs/features/core/output_types.md:72-101]()

### String and Regex Terms

**String Term**: Represents literal string values [outlines/types/dsl.py:211-220]().

**Regex Term**: Represents regular expression patterns [outlines/types/dsl.py:222-239]().

Pre-defined regex patterns available in `outlines.types`:

| Pattern | Definition |
|---------|------------|
| `email` | RFC 5322 compliant [outlines/types/__init__.py:128-130]() |
| `uuid4` | Version 4 UUID [outlines/types/__init__.py:109-115]() |
| `ipv4` | IPv4 address [outlines/types/__init__.py:116-119]() |
| `isbn` | ISBN-10 or ISBN-13 [outlines/types/__init__.py:138-140]() |
| `datetime` | ISO-like datetime [outlines/types/__init__.py:101]() |

Sources: [outlines/types/dsl.py:211-239](), [outlines/types/__init__.py:94-140]()

### JsonSchema Term

The `JsonSchema` class handles JSON structure constraints. It accepts JSON schema strings, dictionaries, or Pydantic models [outlines/types/dsl.py:294-336]().

Key features:
- **Whitespace Control**: `whitespace_pattern` allows customizing JSON formatting [outlines/types/dsl.py:330]().
- **Validation**: Ensures schemas follow Draft7 [outlines/types/dsl.py:316]().
- **File Loading**: `JsonSchema.from_file(path)` [outlines/types/dsl.py:460-477]().

Sources: [outlines/types/dsl.py:283-478](), [docs/features/core/output_types.md:133-183]()

### CFG (Context-Free Grammar) Term

The `CFG` class represents grammars in EBNF notation, allowing for highly complex structural constraints like programming languages or nested mathematical expressions [outlines/types/dsl.py:241-281]().

Key features:
- **Lark Syntax**: Uses standard EBNF [outlines/types/dsl.py:241]().
- **File Loading**: `CFG.from_file(path)` [outlines/types/dsl.py:264-280]().

Sources: [outlines/types/dsl.py:241-281](), [docs/features/core/output_types.md:197-205]()

---

## Converting Terms to Regular Expressions

The `to_regex()` function is the internal engine that converts the abstract `Term` tree into a concrete regular expression string used by logits processors [outlines/types/dsl.py:899-948]().

```mermaid
graph LR
    subgraph "Term DSL"
        T_ALT["Alternatives"]
        T_SEQ["Sequence"]
        T_JSON["JsonSchema"]
    end
    
    subgraph "Conversion Engine"
        TR["to_regex()"]
        JS_B["build_regex_from_schema()"]
    end
    
    subgraph "Output Regex"
        R_STR["(a|b)"]
        R_CON["ab"]
        R_COMP["Complex JSON Regex"]
    end
    
    T_ALT --> TR
    T_SEQ --> TR
    T_JSON --> JS_B
    
    TR --> R_STR
    TR --> R_CON
    JS_B --> R_COMP
```

**Diagram: Term to Regex Pipeline**

Conversion rules:
- **Alternatives**: Joins sub-terms with `|` and wraps in parentheses [outlines/types/dsl.py:917]().
- **Sequence**: Concatenates sub-term regexes [outlines/types/dsl.py:919]().
- **JsonSchema**: Delegates to `outlines_core.json_schema.build_regex_from_schema` [outlines/types/dsl.py:915]().

Sources: [outlines/types/dsl.py:899-948]()

---

## Type Conversion Utilities

The `outlines.types.json_schema_utils` module provides utilities for bidirectional conversion between JSON schemas and Python types.

- **`schema_type_to_python`**: Converts a JSON schema dictionary into a Python type (str, int, List, etc.) [outlines/types/json_schema_utils.py:15-64]().
- **`json_schema_dict_to_pydantic`**: Generates a Pydantic `BaseModel` dynamically from a schema [outlines/types/json_schema_utils.py:100-131]().
- **`json_schema_dict_to_typeddict`**: Generates a `TypedDict` from a schema [outlines/types/json_schema_utils.py:67-97]().
- **`json_schema_dict_to_dataclass`**: Generates a dataclass from a schema [outlines/types/json_schema_utils.py:134-175]().

Sources: [outlines/types/json_schema_utils.py](), [tests/types/test_json_schema_utils.py]()

---

## Child Pages

For detailed documentation on specific constraint types and the underlying type system, see:

- [Type System and DSL](#3.1) — Term DSL, `python_types_to_terms`, and Python type mapping.
- [JSON Schema Generation](#3.2) — Pydantic models, TypedDicts, and schema utilities.
- [Regex-Guided Generation](#3.3) — Regex patterns and FSM-based enforcement.
- [Grammar-Based Generation](#3.4) — Context-free grammars and EBNF syntax.
- [Type Constraints and Choices](#3.5) — Enum, Literal, and Choice types.

---

