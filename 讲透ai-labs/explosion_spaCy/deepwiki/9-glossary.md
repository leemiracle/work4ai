<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/attrs.pxd](spacy/attrs.pxd)
- [spacy/attrs.pyx](spacy/attrs.pyx)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/glossary.py](spacy/glossary.py)
- [spacy/language.py](spacy/language.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/parts_of_speech.pxd](spacy/parts_of_speech.pxd)
- [spacy/parts_of_speech.pyx](spacy/parts_of_speech.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/symbols.pxd](spacy/symbols.pxd)
- [spacy/symbols.pyx](spacy/symbols.pyx)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pxd](spacy/tokens/token.pxd)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/util.py](spacy/util.py)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



This page provides a reference for codebase-specific terms, abbreviations, and domain concepts used throughout the spaCy repository. It is intended to help onboarding engineers navigate the transition between linguistic concepts and their specific implementations in Cython and Python.

## Core Data Structures

The "Big Three" of spaCy data structures are the `Doc`, `Span`, and `Token`. These are Python-level views into highly optimized C-level memory.

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Doc** | A container for accessing linguistic annotations for a sequence of tokens. It owns the memory for the `TokenC` array. | [spacy/tokens/doc.pyx:130-146]() |
| **Token** | An individual word, punctuation symbol, or whitespace. It is a view into a specific index of a `Doc`. | [spacy/tokens/token.pyx:44-49]() |
| **Span** | A slice from a `Doc` object (e.g., `doc[start:end]`). Used for entities, sentences, and noun chunks. | [spacy/tokens/span.pyx:24-28]() |
| **Lexeme** | A word-type entry in the `Vocab`. Unlike a `Token`, a `Lexeme` has no context (no POS tag, no dependency head). | [spacy/lexeme.pyx:43-50]() |
| **Vocab** | The storage container for lexical types (`Lexeme`) and the `StringStore`. It allows sharing data across multiple `Doc` objects. | [spacy/vocab.pyx:46-52]() |

### Data Flow: Text to Code Entities

The following diagram illustrates how raw text is transformed into the primary code entities within the spaCy architecture.

**Text to Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TEXT["Raw String: 'Apple is tasty'"]
    end

    subgraph "CodeEntitySpace"
        NLP["Language (spacy/language.py)"]
        TOKENIZER["Tokenizer (spacy/tokenizer.pyx)"]
        DOC_OBJ["Doc (spacy/tokens/doc.pyx)"]
        VOCAB_OBJ["Vocab (spacy/vocab.pyx)"]
        STR_STORE["StringStore (spacy/strings.pyx)"]
        TOK_C["TokenC Struct (spacy/structs.pxd)"]
        LEX_C["LexemeC Struct (spacy/structs.pxd)"]
    end

    TEXT -->|"nlp.__call__"| NLP
    NLP -->|"tokenizer.__call__"| TOKENIZER
    TOKENIZER -->|"creates"| DOC_OBJ
    DOC_OBJ -->|"references"| VOCAB_OBJ
    DOC_OBJ -->|"owns TokenC array"| TOK_C
    TOK_C -->|"points to"| LEX_C
    LEX_C -->|"orth ID lookup"| STR_STORE
```
Sources: [spacy/language.py:138-150](), [spacy/tokenizer.pyx:25-30](), [spacy/tokens/doc.pyx:130-146](), [spacy/vocab.pyx:46-52](), [spacy/lexeme.pyx:43-50]()

## Memory and Optimization Jargon

spaCy uses specific patterns to maintain its "industrial-strength" performance, largely relying on Cython and manual memory management.

### String Interning & StringStore
To save memory, spaCy avoids storing the same string multiple times. Instead, every unique string is mapped to a 64-bit hash (an `attr_t`).
*   **StringStore**: A lookup table that maps strings to hashes and vice versa. [spacy/strings.pyx:116-120]()
*   **ORTH**: The attribute ID for the verbatim text of a token. [spacy/tokens/token.pyx:30]()

### Memory Zones
A mechanism to handle temporary allocations during high-volume processing.
*   **Pool (cymem)**: spaCy uses `cymem.Pool` to track C-level memory allocations and ensure they are freed when the Python object is garbage collected. [spacy/vocab.pyx:80]()
*   **memory_zone**: A context manager that allows resources (like new strings or lexemes) to be allocated into a temporary pool that is cleared at the end of the block. [spacy/vocab.pyx:131-158](), [spacy/strings.pyx:195-210]()

### C-Level Structs
Most core logic happens in `nogil` blocks operating on these structs:
*   **TokenC**: The C-struct representing a token's data (POS, head, dep, etc.). [spacy/tokens/doc.pyx:133-135]()
*   **LexemeC**: The C-struct for lexical types, stored in the `Vocab`. [spacy/lexeme.pyx:60-62]()
*   **MorphAnalysisC**: Stores morphological features in a packed format. [spacy/morphology.pyx:125-131]()

**Internal Data Hierarchy**
```mermaid
graph LR
    subgraph "PythonLayer"
        DOC["Doc Object"]
        TOK["Token Object"]
    end

    subgraph "CythonLayer"
        MEM["cymem.Pool"]
        TC_ARRAY["TokenC* array"]
        LC_STRUCT["LexemeC* struct"]
        SS["StringStore Map"]
    end

    DOC -->|"owns"| TC_ARRAY
    TOK -->|"c pointer to"| TC_ARRAY
    TC_ARRAY -->|"lex pointer"| LC_STRUCT
    LC_STRUCT -->|"orth attr_t"| SS
    MEM -->|"allocates"| TC_ARRAY
    MEM -->|"allocates"| LC_STRUCT
```
Sources: [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:104-116](), [spacy/lexeme.pyx:51-63](), [spacy/vocab.pyx:80-98]()

## Pipeline and Training Concepts

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Component** | A function or object that takes a `Doc`, modifies it, and returns it. | [spacy/language.py:74]() |
| **Factory** | A registered function that creates a pipeline component instance from a configuration. | [spacy/language.py:153-154]() |
| **Registry** | A `catalogue`-powered system for mapping string names in config files to Python functions/classes. | [spacy/util.py:181-209]() |
| **Example** | A data structure holding a "reference" `Doc` (truth) and a "predicted" `Doc`, used during training. | [spacy/language.py:58]() |
| **Listener** | A mechanism where multiple components share a single sub-network (like a `Tok2Vec`), updating it once per batch. | [spacy/errors.py:120-135]() |

## Domain Specific Terms

*   **Affix**: General term for prefixes, suffixes, and infixes handled by the `Tokenizer`. [spacy/tokenizer.pyx:165-170]()
*   **IOB/BILUO**: Schemes for encoding entity boundaries. spaCy internally uses `ENT_IOB`. [spacy/tokens/doc.pyx:29](), [spacy/tokens/token.pyx:39]()
*   **Noun Chunks**: "Base noun phrases"—flat phrases which have a noun as their head. Computed via `syntax_iterators`. [spacy/vocab.pyx:73-75]()
*   **UFEATS**: Universal Dependencies format for morphological features (e.g., `Gender=Masc\|Number=Sing`). [spacy/morphology.pyx:40-45]()
*   **Special Case**: A rule for the tokenizer to handle specific strings (like "don't" or "U.S.") that shouldn't follow standard prefix/suffix rules. [spacy/tokenizer.pyx:71-72]()

Sources: [spacy/tokenizer.pyx:31-59](), [spacy/morphology.pyx:14-27](), [spacy/tokens/doc.pyx:64-65](), [spacy/util.py:83-90]()