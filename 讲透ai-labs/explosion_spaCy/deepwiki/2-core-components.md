<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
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
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/util.py](spacy/util.py)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



spaCy's core components form the backbone of its functionality, serving as the essential building blocks upon which the NLP processing pipeline operates. This page provides a technical overview of these fundamental components, their relationships, and how they interact to process text.

## System Architecture

The following diagram illustrates the main core components of spaCy and their relationships, mapping the high-level concepts to their primary C-level and Python implementations.

```mermaid
classDiagram
    class Language {
        <<Python>>
        +Vocab vocab
        +Tokenizer tokenizer
        +list _components
        +__call__(text) Doc
        +pipe(texts) Iterator~Doc~
        +add_pipe(factory_name)
    }
    
    class Vocab {
        <<Cython>>
        +StringStore strings
        +Morphology morphology
        +Vectors vectors
        +Lookups lookups
        +Pool mem
        +__getitem__(key) Lexeme
    }
    
    class Doc {
        <<Cython>>
        +TokenC* c
        +Vocab vocab
        +__getitem__(i) Token
        +__getitem__(slice) Span
    }
    
    class Token {
        <<Cython>>
        +TokenC* c
        +Doc doc
        +int i
    }
    
    class Span {
        <<Cython>>
        +SpanC c
        +Doc doc
        +label
    }
    
    class Tokenizer {
        <<Cython>>
        +Vocab vocab
        +PreshMap _specials
        +__call__(string) Doc
    }
    
    Language o-- Vocab
    Language o-- Tokenizer
    Doc o-- Vocab
    Doc "1" *-- "many" Token : view
    Doc "1" *-- "many" Span : view
    Token --> Doc
    Span --> Doc
    Tokenizer o-- Vocab
```

Sources: [spacy/language.py:138-166](), [spacy/vocab.pyx:46-92](), [spacy/tokens/doc.pyx:130-217](), [spacy/tokens/token.pyx:44-117](), [spacy/tokens/span.pyx:24-126](), [spacy/tokenizer.pyx:25-74]()

## Processing Flow

The following diagram shows the transition from "Natural Language Space" (raw text) to "Code Entity Space" (structured objects) via the `Language.__call__` entry point.

```mermaid
flowchart LR
    subgraph Natural_Language_Space ["Raw Input"]
        raw_text["Unicode String"]
    end

    subgraph Code_Entity_Space ["spaCy Internals"]
        nlp_call["Language.__call__"]
        tokenizer["Tokenizer.__call__"]
        doc_obj["Doc (TokenC array)"]
        
        subgraph Pipeline_Loop ["Pipeline Execution"]
            pipe_func["PipeCallable(doc)"]
        end
    end

    raw_text --> nlp_call
    nlp_call --> tokenizer
    tokenizer --> doc_obj
    doc_obj --> pipe_func
    pipe_func --> doc_obj
    doc_obj --> final_output["Processed Doc"]
```

Sources: [spacy/language.py:1011-1025](), [spacy/tokenizer.pyx:152-162](), [spacy/language.py:74-74]()

## Language Pipeline
The `Language` class is the central coordinator [spacy/language.py:138-147](). It holds the shared `Vocab` instance and a sequence of pipeline components (functions or classes) that modify the `Doc` in place. Components are typically created via the `registry` [spacy/util.py:181-209]() and `factories` system [spacy/language.py:153-154](), allowing for modular configuration. The pipeline execution flow is managed by the `Language.pipe` and `Language.__call__` methods.

For details, see [Language Pipeline](#2.1).

Sources: [spacy/language.py:138-200](), [spacy/util.py:181-209](), [spacy/language.py:1011-1025]()

## Data Structures
spaCy uses high-performance Cython structures to manage data. The `Doc` object owns an array of `TokenC` structs [spacy/tokens/doc.pyx:130-136](). `Token` and `Span` objects are lightweight Python-level views that point back into this memory [spacy/tokens/token.pyx:104-116](). Attribute access is optimized via C-level getters like `get_token_attr` [spacy/tokens/doc.pyx:74-107]().

For details, see [Data Structures](#2.2).

Sources: [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:44-49](), [spacy/tokens/span.pyx:24-28](), [spacy/tokens/doc.pyx:74-107]()

## Vocabulary System
The `Vocab` class [spacy/vocab.pyx:46-52]() acts as a central registry for lexical information. It contains the `StringStore` [spacy/vocab.pyx:82](), which interns all strings into 64-bit hashes to ensure that the same word across different documents shares the same memory-efficient representation (`Lexeme`). The system supports memory efficiency through `memory_zone` allocations [spacy/vocab.pyx:131-158]().

For details, see [Vocabulary System](#2.3).

Sources: [spacy/vocab.pyx:46-92](), [spacy/lexeme.pyx:43-50](), [spacy/vocab.pyx:131-158]()

## Morphology System
Morphological information is managed by the `Morphology` class [spacy/morphology.pyx:14-21](), which maps unique morphological feature combinations (like `Number=Sing|Person=3`) to single integer IDs. These IDs are stored on the `TokenC` struct via the `morph` field [spacy/tokens/doc.pyx:85-86](). The system handles UD FEATS format normalization and storage [spacy/morphology.pyx:77-96]().

For details, see [Morphology System](#2.4).

Sources: [spacy/morphology.pyx:14-32](), [spacy/morphology.pyx:38-75](), [spacy/tokens/doc.pyx:85-86]()

## Component Interaction
The core components interact primarily through the `Doc` object. The `Tokenizer` produces the initial `Doc` by scanning the input string for affixes and special cases [spacy/tokenizer.pyx:152-162](). Subsequent components in the `Language` pipeline receive this `Doc`, perform computations (often using the `Vocab`), and write results back to the `TokenC` attributes.

Sources: [spacy/language.py:1011-1025](), [spacy/tokenizer.pyx:152-162]()

## Extension System
spaCy allows users to add custom attributes to `Doc`, `Token`, and `Span` objects via the `set_extension` method. These are stored in the `Underscore` proxy class [spacy/tokens/doc.pyx:55](), separating built-in C-level attributes from user-defined Python-level data.

Sources: [spacy/tokens/doc.pyx:149-165](), [spacy/tokens/token.pyx:51-67](), [spacy/tokens/span.pyx:30-46]()

---

