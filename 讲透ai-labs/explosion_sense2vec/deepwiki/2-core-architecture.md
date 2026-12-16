<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/sense2vec · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sense2vec/component.py](sense2vec/component.py)
- [sense2vec/sense2vec.py](sense2vec/sense2vec.py)
- [sense2vec/tests/test_issue155.py](sense2vec/tests/test_issue155.py)
- [sense2vec/util.py](sense2vec/util.py)

</details>



## Purpose and Scope

This document explains the main components that make up the sense2vec system and how they work together at the code level. It covers the core classes, data structures, and utility systems that enable sense2vec functionality. For information about training models from raw text, see [Model Training Pipeline](#3). For usage examples and integration details, see [Integration and Usage](#4).

## Component Overview

The sense2vec architecture consists of three primary layers: a core vector operations layer, a spaCy integration layer, and an extensible utilities layer. These components work together to provide contextual word vectors with part-of-speech and entity sense information.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        S2V["Sense2Vec<br/>(sense2vec.py)"]
        S2VComp["Sense2VecComponent<br/>(component.py)"]
    end
    
    subgraph "Utility Layer (util.py)"
        Registry["registry<br/>catalogue.create"]
        MakeKey["make_key<br/>@registry.make_key"]
        SplitKey["split_key<br/>@registry.split_key"]
        GetPhrases["get_phrases<br/>@registry.get_phrases"]
        MergePhrases["merge_phrases<br/>@registry.merge_phrases"]
        MakeSpacyKey["make_spacy_key<br/>@registry.make_spacy_key"]
    end
    
    subgraph "Data Storage Layer"
        Vectors["spacy.vectors.Vectors"]
        Strings["spacy.strings.StringStore"]
        Freqs["freqs: Dict[int, int]"]
        Cache["cache: Optional[Dict]"]
    end
    
    subgraph "Serialization Layer"
        ToDisk["to_disk / from_disk"]
        ToBytes["to_bytes / from_bytes"]
    end
    
    S2VComp -- "wraps" --> S2V
    S2V -- "looks up" --> Registry
    S2VComp -- "looks up" --> Registry
    
    S2V -- "manages" --> Vectors
    S2V -- "manages" --> Strings
    S2V -- "manages" --> Freqs
    S2V -- "manages" --> Cache
    
    S2V -- "implements" --> ToDisk
    S2V -- "implements" --> ToBytes
    S2VComp -- "implements" --> ToDisk
    S2VComp -- "implements" --> ToBytes
```

Sources: [sense2vec/sense2vec.py:13-44](), [sense2vec/component.py:53-85](), [sense2vec/util.py:14-20]()

## Core Components

### Sense2Vec Class

The `Sense2Vec` class is the fundamental component that stores and operates on contextual word vectors. It maintains vector embeddings, string mappings, frequency data, and optional similarity caches. For details, see [Sense2Vec Class](#2.1).

#### Key Responsibilities
- Vector storage and retrieval using `spacy.vectors.Vectors` [sense2vec/sense2vec.py:34]().
- String-to-index mapping via spaCy's `StringStore` [sense2vec/sense2vec.py:36]().
- Frequency tracking for sense disambiguation [sense2vec/sense2vec.py:37]().
- Similarity calculations and nearest neighbor queries [sense2vec/sense2vec.py:172-192]().

#### Data Structures
The class manages four primary data structures:

| Component | Type | Purpose |
|-----------|------|---------|
| `vectors` | `spacy.vectors.Vectors` | Stores vector embeddings [sense2vec/sense2vec.py:34]() |
| `strings` | `spacy.strings.StringStore` | Maps strings to integer IDs [sense2vec/sense2vec.py:36]() |
| `freqs` | `Dict[int, int]` | Tracks frequency counts for integer keys [sense2vec/sense2vec.py:37]() |
| `cache` | `Any` | Optional precomputed similarity cache [sense2vec/sense2vec.py:38]() |

Sources: [sense2vec/sense2vec.py:13-44]()

### Sense2VecComponent Class

The `Sense2VecComponent` provides spaCy pipeline integration, enabling sense2vec functionality within standard spaCy NLP workflows. It wraps a `Sense2Vec` instance and adds custom attributes to spaCy's `Token` and `Span` objects. For details, see [spaCy Pipeline Component](#2.2).

#### Integration Features
- Automatic phrase detection using `get_phrases` [sense2vec/component.py:131-139]().
- Custom extension attributes for tokens and spans registered in `init_component` [sense2vec/component.py:114-129]().
- Optional phrase merging into single tokens via `merge_phrases` [sense2vec/component.py:108-111]().

#### Extension Attributes Added
The component assigns attributes to `Doc`, `Token`, and `Span` [sense2vec/component.py:14-35](). Common attributes include:
- `s2v_key`: The generated sense2vec key (e.g., "duck|NOUN") [sense2vec/component.py:165-180]().
- `in_s2v`: Boolean check for vector existence [sense2vec/component.py:141-147]().
- `s2v_vec`: The vector representation [sense2vec/component.py:149-155]().
- `s2v_freq`: The frequency count [sense2vec/component.py:157-163]().

Sources: [sense2vec/component.py:14-50](), [sense2vec/component.py:114-129]()

### Registry System

The registry system, defined in `sense2vec.util`, provides extensible customization of core utility functions through a function registry pattern powered by `catalogue`. For details, see [Utilities and Registry System](#2.3).

#### Registered Function Types
The registry manages several hooks [sense2vec/util.py:14-20]():
- `make_key`: word + sense → key [sense2vec/util.py:22-31]().
- `split_key`: key → word + sense [sense2vec/util.py:34-44]().
- `make_spacy_key`: spaCy object → word + sense [sense2vec/util.py:47-77]().
- `get_phrases`: Doc → phrase spans [sense2vec/util.py:124-140]().
- `merge_phrases`: Doc → merged tokens [sense2vec/util.py:155-168]().

#### Registry Usage Pattern
The `Sense2Vec` and `Sense2VecComponent` classes look up these functions by name from their internal configuration [sense2vec/sense2vec.py:120-127](), [sense2vec/component.py:172-173]().

Sources: [sense2vec/util.py:14-20](), [sense2vec/sense2vec.py:120-127]()

## Data Flow Architecture

### Natural Language to Code Entity Mapping

The following diagram bridges how a natural language document is transformed into specific code entities and lookups.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        RawText["'The Apple Store'"]
    end

    subgraph "spaCy Pipeline (Code Entity Space)"
        DocObj["spacy.tokens.Doc"]
        SpanObj["spacy.tokens.Span<br/>(label_='ORG')"]
        
        S2VComp["Sense2VecComponent<br/>(__call__)"]
    end

    subgraph "Sense2Vec Processing"
        MSK["util.make_spacy_key()"]
        MK["util.make_key()"]
        KeyStr["'Apple_Store|ORG'"]
        
        S2V["sense2vec.Sense2Vec"]
        VecStore["spacy.vectors.Vectors"]
    end

    RawText --> DocObj
    DocObj --> S2VComp
    S2VComp -- "identifies phrases" --> SpanObj
    SpanObj -- "passed to" --> MSK
    MSK -- "returns ('Apple Store', 'ORG')" --> MK
    MK -- "returns" --> KeyStr
    KeyStr -- "lookup in" --> S2V
    S2V -- "retrieves from" --> VecStore
```

Sources: [sense2vec/component.py:97-112](), [sense2vec/util.py:47-77](), [sense2vec/util.py:22-31](), [sense2vec/sense2vec.py:70-80]()

## Serialization Architecture

Both `Sense2Vec` and `Sense2VecComponent` support binary and disk-based serialization for model persistence.

### Serialization Methods

| Method | Use Case |
|--------|----------|
| `to_disk` / `from_disk` | Directory-based storage for model files. |
| `to_bytes` / `from_bytes` | Binary serialization (using `srsly`) for network or memory. |

The `Sense2Vec` class handles the heavy lifting of serializing the `Vectors` table, `StringStore`, and `freqs` dictionary.

Sources: [sense2vec/sense2vec.py:13-44](), [sense2vec/component.py:53-62]()

---

