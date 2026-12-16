<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/glossary.py](spacy/glossary.py)
- [spacy/language.py](spacy/language.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/util.py](spacy/util.py)
- [website/.eslintrc](website/.eslintrc)
- [website/docs/usage/v3-6.mdx](website/docs/usage/v3-6.mdx)
- [website/meta/languages.json](website/meta/languages.json)
- [website/meta/sidebars.json](website/meta/sidebars.json)
- [website/meta/site.json](website/meta/site.json)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/progress.js](website/src/components/progress.js)
- [website/src/components/search.js](website/src/components/search.js)
- [website/src/components/section.js](website/src/components/section.js)
- [website/src/templates/index.js](website/src/templates/index.js)

</details>



This document provides an introduction to spaCy, an industrial-strength Natural Language Processing (NLP) library implemented in Python and Cython. It explains the core architecture, key components, and fundamental design principles that make spaCy a powerful tool for processing and analyzing human language.

## What is spaCy?

spaCy is an open-source library for **advanced Natural Language Processing** in Python and Cython. It is built on the latest research and designed for real-world products [README.md:3-7](). spaCy provides pretrained pipelines for over 70 languages and features neural network models for tagging, parsing, named entity recognition (NER), text classification, and more [README.md:9-14]().

```mermaid
flowchart TD
    subgraph "spaCy Core Functionality"
        nlp["Language Object (nlp)"] --> |processes| text["Text Input"]
        text --> |creates| doc["Doc Object"]
        doc --> |contains| token["Tokens"]
        doc --> |contains| span["Spans"]
        doc --> |has| ents["Named Entities"]
        doc --> |has| sent["Sentences"]
        doc --> |has| pos["Part-of-speech tags"]
        doc --> |has| deps["Dependency parse"]
    end
```

Sources: [spacy/__init__.py:50-81](), [spacy/language.py:138-147](), [README.md:3-18]()

## Core Architecture

spaCy's architecture is built around a central `Language` class that coordinates the NLP pipeline. High-performance data structures like `Doc`, `Token`, and `Span` are backed by Cython-optimized C-structs to ensure efficiency [spacy/language.py:138-150]().

For deep technical details, see [Architecture](#1.1).

### The Language Class

The `Language` class is the main entry point. It manages the `Vocab`, a `Tokenizer`, and a sequence of pipeline components [spacy/language.py:138-226](). When a text is processed, the `Language` object coordinates the transformation from a raw string to an annotated `Doc`. It also manages language-specific `Defaults` such as stop words and punctuation rules [spacy/language.py:88-105]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Language & Vocab"
        nlp["Language Class (spacy/language.py)"] --> vocab["Vocab (spacy/vocab.py)"]
        nlp --> tokenizer["Tokenizer (spacy/tokenizer.py)"]
        nlp --> config["Config (thinc.api.Config)"]
        
        vocab --> strings["StringStore (spacy/strings.py)"]
        vocab --> vectors["BaseVectors (spacy/vectors.py)"]
        vocab --> morphology["Morphology (spacy/morphology.py)"]
        
        nlp --> pipeline["Pipeline Components (spacy/pipeline/*)"]
    end
```

Sources: [spacy/language.py:138-226](), [spacy/language.py:88-105](), [spacy/util.py:181-209]()

### Data Structures and Memory

spaCy uses a unique memory model where the `Doc` object owns the data (an array of `TokenC` structs), while `Token` and `Span` objects are lightweight views into that memory. Strings are interned in a `StringStore` to save memory and allow fast integer comparisons via hashes [spacy/language.py:72]().

```mermaid
flowchart TD
    subgraph "Natural Language to Code Entity Mapping"
        text["'Hello world' (Raw String)"] --> Tokenizer["Tokenizer (spacy/tokenizer.py)"]
        Tokenizer --> Doc["Doc (spacy/tokens/doc.py)"]
        
        subgraph "Code Entities"
            Doc --> T1["Token (View at index 0)"]
            Doc --> T2["Token (View at index 1)"]
            T1 --> Lex["Lexeme (Context-independent)"]
            T2 --> Lex
        end
        
        Lex --> Vocab["Vocab (spacy/vocab.py)"]
        Vocab --> SS["StringStore (spacy/strings.py)"]
    end
```

Sources: [spacy/language.py:55-56](), [spacy/util.py:73-79](), [spacy/language.py:158-166]()

## Processing Pipeline

The pipeline is a sequence of components applied to a `Doc` in order. Each component typically adds annotations like part-of-speech tags, dependency arcs, or named entity labels. Components are registered in a global `registry` using `catalogue` [spacy/util.py:181-209]().

| Component | Purpose | Key Code Reference |
|-----------|---------|--------------------|
| **Tokenizer** | Segments text into tokens | [spacy/tokenizer.py]() |
| **DependencyParser** | Predicts syntactic dependencies | [spacy/pipeline/dep_parser.py]() |
| **EntityRecognizer** | Identifies named entities | [spacy/pipeline/ner.py]() |
| **Tagger** | Assigns part-of-speech tags | [spacy/pipeline/tagger.py]() |

Sources: [spacy/language.py:186-192](), [spacy/util.py:181-209](), [spacy/language.py:74]()

## Training & Configuration

spaCy v3+ uses a configuration-driven training system. The `config.cfg` file defines the entire training setup, including the model architecture (via Thinc), optimizer, and data loaders [spacy/language.py:78-82]().

*   **Config System**: Uses `thinc.api.Config` to handle settings and dependency injection. The `registry` manages custom functions [spacy/util.py:181-209]().
*   **Training Workflow**: Managed via the CLI (e.g., `spacy train`). The `train` command initializes the pipeline via `init_nlp` and starts the training loop [spacy/cli/train.py:76-103]().
*   **Initialization**: The `init_nlp` function sets up the pipeline and vocabulary based on the configuration [spacy/training/initialize.py:10]().

Sources: [spacy/language.py:194-205](), [spacy/cli/train.py:76-103](), [spacy/training/initialize.py:10]()

## Installation & Setup

spaCy can be installed via `pip` or `conda` [README.md:24-25](). It requires a compatible Python environment and often involves downloading specific language models. GPU support is provided via `thinc` and `cupy` integrations [spacy/__init__.py:11](), [spacy/util.py:59-62]().

For detailed setup instructions, including GPU setup and model downloads, see [Installation & Setup](#1.2).

Sources: [README.md:22-30](), [spacy/__init__.py:11-16](), [spacy/util.py:59-62]()

## Extension System

Users can extend spaCy by adding custom attributes to `Doc`, `Token`, or `Span` objects using the `Underscore` class [spacy/language.py:57](). Custom pipeline components and architectures can be registered into the `registry` and used in the configuration file [spacy/util.py:181-209]().

Sources: [spacy/language.py:57](), [spacy/util.py:181-209](), [spacy/language.py:186-192]()

---

