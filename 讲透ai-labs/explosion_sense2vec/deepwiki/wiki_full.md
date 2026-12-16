# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sense2vec/__init__.py](sense2vec/__init__.py)
- [setup.cfg](setup.cfg)

</details>



This document provides a high-level introduction to the sense2vec system, explaining its core concepts, architecture, and usage patterns. sense2vec ([Trask et. al](https://arxiv.org/abs/1511.06388), 2015) is a library that extends traditional word2vec embeddings with contextual "sense" information, allowing for more nuanced semantic representations of words and phrases [README.md:3-9]().

For detailed implementation of the core classes, see [Core Architecture](#2). For information about training custom models, see [Model Training Pipeline](#3). For integration examples and usage patterns, see [Integration and Usage](#4).

## What is sense2vec?

sense2vec is a contextually-keyed word vector system that improves upon traditional word2vec by incorporating grammatical and semantic context. Instead of learning a single vector representation for each word, sense2vec learns separate vectors for different "senses" of the same word based on part-of-speech tags and named entity labels [README.md:3-12]().

### Core Concept: Contextual Keys

The fundamental innovation of sense2vec is the use of contextual keys that combine words with their grammatical or semantic roles:

- Traditional word2vec: `"duck"` → single vector
- sense2vec: `"duck|NOUN"`, `"duck|VERB"`, `"Duck|PERSON"` → separate vectors

This approach allows the system to distinguish between different meanings and uses of the same word, such as "duck" the animal versus "duck" the action of avoiding something [README.md:237-240]().

**Key Format**: All sense2vec keys follow the pattern `word_phrase|SENSE`, where multi-word phrases use underscores and senses are uppercase labels like `NOUN`, `VERB`, `ORG`, `PERSON` [README.md:237-240]().

Sources: [README.md:3-12](), [README.md:237-240]()

## System Architecture Overview

sense2vec consists of three primary layers that work together to provide contextual word embeddings:

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "User Interface Layer"
        StandaloneAPI["Sense2Vec Class<br/>Direct vector operations"]
        SpacyComponent["Sense2VecComponent<br/>spaCy pipeline integration"]
        ProdigyRecipes["Prodigy Recipes<br/>Annotation workflows"]
    end
    
    subgraph "Core Processing Layer"
        Registry["Registry System<br/>Extensible utilities"]
        VectorOps["Vector Operations<br/>similarity, most_similar"]
        KeyManagement["Key Management<br/>make_key, split_key"]
        Serialization["Serialization<br/>to_disk, from_disk"]
    end
    
    subgraph "Data Storage Layer"
        Vectors["Vector Storage<br/>numpy arrays"]
        StringStore["String Store<br/>spaCy StringStore"]
        Frequencies["Frequency Data<br/>word counts"]
        SimilarityCache["Similarity Cache<br/>precomputed neighbors"]
    end
    
    StandaloneAPI --> Registry
    SpacyComponent --> Registry
    ProdigyRecipes --> StandaloneAPI
    
    Registry --> VectorOps
    Registry --> KeyManagement
    Registry --> Serialization
    
    VectorOps --> Vectors
    VectorOps --> Frequencies
    VectorOps --> SimilarityCache
    KeyManagement --> StringStore
```

**Core Classes and Components**

The system centers around two primary classes:
- `Sense2Vec`: Standalone class for direct vector operations and queries [sense2vec/__init__.py:1]().
- `Sense2VecComponent`: spaCy pipeline component that adds sense2vec functionality to NLP pipelines [sense2vec/__init__.py:2]().

Sources: [README.md:244-261](), [README.md:564-580](), [sense2vec/__init__.py:1-3]()

## Usage Patterns

sense2vec supports three primary usage patterns, each targeting different use cases and integration requirements:

**Usage Flow Diagram**
```mermaid
graph LR
    subgraph "Standalone Usage"
        Direct["Sense2Vec Class<br/>s2v = Sense2Vec().from_disk()"]
        Operations["Vector Operations<br/>most_similar, similarity"]
    end
    
    subgraph "spaCy Integration"
        Pipeline["spaCy Pipeline<br/>nlp.add_pipe('sense2vec')"]
        Extensions["Token/Span Extensions<br/>_.s2v_vec, _.s2v_most_similar"]
    end
    
    subgraph "Prodigy Integration"
        Teach["sense2vec.teach<br/>Bootstrap terminology"]
        Patterns["sense2vec.to-patterns<br/>Generate match patterns"]
        Eval["sense2vec.eval<br/>Model evaluation"]
    end
    
    Direct --> Operations
    Pipeline --> Extensions
    Teach --> Patterns
```

### 1. Standalone Usage
Direct interaction with the `Sense2Vec` class for custom applications requiring vector operations without spaCy dependencies [README.md:44-58]().

### 2. spaCy Pipeline Integration
Integration as a `Sense2VecComponent` via `nlp.add_pipe("sense2vec")`, automatically adding sense2vec attributes to processed documents. This pattern enables seamless integration with existing spaCy workflows [README.md:60-83]().

### 3. Prodigy Annotation Workflows
Specialized recipes for the Prodigy annotation tool, enabling interactive data collection, model evaluation, and terminology development [README.md:749-768]().

Sources: [README.md:44-58](), [README.md:60-83](), [README.md:749-768](), [setup.cfg:43-48]()

## Training Pipeline Architecture

sense2vec models are created through a multi-stage training pipeline that transforms raw text into deployable vector models:

**Training Pipeline Data Flow**
```mermaid
flowchart TD
    RawText["Raw Text Corpus<br/>(billions of words)"] --> Parse["01_parse.py<br/>spaCy parsing"]
    Parse --> DocBin["Parsed Documents<br/>.spacy DocBin files"]
    DocBin --> Preprocess["02_preprocess.py<br/>sense2vec formatting"]
    Preprocess --> S2VFiles["Preprocessed Text<br/>.s2v format"]
    
    S2VFiles --> VectorChoice{Vector Training Method}
    
    VectorChoice -->|GloVe Path| GloveCounts["03_glove_build_counts.py<br/>vocabulary + cooccurrence"]
    VectorChoice -->|FastText Path| FastTextTrain["04_fasttext_train_vectors.py<br/>direct vector training"]
    
    GloveCounts --> GloveVectors["04_glove_train_vectors.py<br/>vector training"]
    GloveVectors --> VectorFile["vectors.txt"]
    FastTextTrain --> VectorFile
    
    VectorFile --> Export["05_export.py<br/>model assembly"]
    Export --> S2VComponent["Deployable sense2vec model"]
    
    S2VComponent --> Cache["06_precompute_cache.py<br/>similarity optimization"]
    Cache --> OptimizedModel["Production-ready model<br/>with similarity cache"]
```

**Training Stages**:
1. **Text Parsing**: Convert raw text to spaCy documents with linguistic annotations [README.md:702-710]().
2. **Preprocessing**: Extract sense2vec phrases and format for vector training [README.md:711-717]().
3. **Vector Training**: Use GloVe or FastText to learn vector representations [README.md:718-729]().
4. **Model Export**: Assemble vectors into deployable sense2vec components [README.md:730-738]().
5. **Performance Optimization**: Precompute similarity caches for production use [README.md:739-747]().

Sources: [README.md:702-747]()

## Integration Ecosystem

sense2vec integrates with several external tools and libraries to provide a complete NLP workflow solution:

**Ecosystem Integration Map**
```mermaid
graph TB
    subgraph "sense2vec Core"
        S2VCore["Sense2Vec Class<br/>sense2vec.Sense2Vec"]
        S2VComp["Sense2VecComponent<br/>sense2vec.Sense2VecComponent"]
    end
    
    subgraph "spaCy Ecosystem"
        SpacyNLP["spaCy Language<br/>nlp = spacy.load()"]
        SpacyFactory["make_sense2vec<br/>sense2vec.component.make_sense2vec"]
        SpacyExtensions["Custom Attributes<br/>Token._.s2v_*, Span._.s2v_*"]
    end
    
    subgraph "Prodigy Ecosystem" 
        TeachRecipe["sense2vec.teach<br/>prodigy_recipes.teach"]
        PatternsRecipe["sense2vec.to-patterns<br/>prodigy_recipes.to_patterns"]
        EvalRecipes["Evaluation Recipes<br/>eval, eval-most-similar, eval-ab"]
    end
    
    subgraph "Vector Training"
        GloVe["GloVe Binary<br/>external dependency"]
        FastText["FastText Binary<br/>external dependency"]
        SpacyModels["spaCy Models<br/>linguistic annotations"]
    end
    
    S2VComp --> S2VCore
    SpacyFactory --> S2VComp
    SpacyNLP --> SpacyFactory
    SpacyFactory --> SpacyExtensions
    
    TeachRecipe --> S2VCore
    PatternsRecipe --> SpacyNLP
    EvalRecipes --> S2VCore
    
    GloVe --> S2VCore
    FastText --> S2VCore
    SpacyModels --> S2VCore
```

**Key Integration Points**:
- **spaCy Pipeline**: Registered as `"sense2vec"` component via entry points in `setup.cfg` pointing to `sense2vec.component.make_sense2vec` [setup.cfg:41-42]().
- **Prodigy Recipes**: Five specialized recipes for annotation and evaluation workflows [setup.cfg:43-48]().
- **External Vector Training**: Support for both GloVe and FastText vector training algorithms [README.md:718-729]().
- **Serialization**: Full compatibility with spaCy's serialization system for model packaging via `to_disk` and `from_disk` [README.md:29-30]().

Sources: [README.md:140-157](), [README.md:751-933](), [setup.cfg:40-48]()

## Data Structures and Key Concepts

### Vector Keys and Senses

sense2vec uses a specific key format to encode contextual information [README.md:237-240]():

| Component | Description | Example |
|-----------|-------------|---------|
| Word/Phrase | Text with underscores for spaces | `natural_language_processing` |
| Separator | Pipe character | `\|` |
| Sense | POS tag or entity label | `NOUN`, `ORG`, `PERSON` |
| Full Key | Complete contextual identifier | `natural_language_processing\|NOUN` |

### Available Senses

The system supports two types of senses:
- **Part-of-Speech Tags**: `NOUN`, `VERB`, `ADJ`, etc. (from spaCy's POS tagger) [README.md:237-240]().
- **Named Entity Labels**: `PERSON`, `ORG`, `GPE`, etc. (from spaCy's NER system) [README.md:237-240]().

### Registry System

sense2vec uses an extensible registry system powered by the `catalogue` library to allow customization of core functions [sense2vec/util.py:3]():

| Registry Function | Purpose | Default Implementation |
|------------------|---------|----------------------|
| `make_key` | Generate keys from word/sense | `word\|sense` format |
| `split_key` | Parse keys into components | Split on `\|` character |
| `get_phrases` | Extract phrases from documents | Noun phrases + entities |
| `make_spacy_key` | Generate keys from spaCy objects | Use POS/NER labels |
| `merge_phrases` | Merge phrases into single tokens | spaCy token merging |

Sources: [README.md:656-698](), [README.md:936-973](), [sense2vec/util.py:1-3]()

## File Structure Overview

The codebase is organized into several key areas:

- **Core Library**: `sense2vec/` - Main package with `Sense2Vec` and `Sense2VecComponent` classes [sense2vec/__init__.py:1-2]().
- **Training Scripts**: `scripts/` - Six-stage training pipeline from raw text to deployable models [README.md:702-747]().
- **Prodigy Integration**: `sense2vec/prodigy_recipes.py` - Annotation and evaluation recipes [setup.cfg:43-48]().
- **Utility Functions**: `sense2vec/util.py` - Key management and phrase extraction utilities [sense2vec/__init__.py:3]().
- **Configuration**: `setup.cfg` - Package configuration and entry points [setup.cfg:1-50]().

This overview provides the foundation for understanding sense2vec's architecture and capabilities.

Sources: [README.md:1-973](), [setup.cfg:1-50](), [sense2vec/__init__.py:1-12]()

---

# Page: Core Architecture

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

# Page: Sense2Vec Class

# Sense2Vec Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sense2vec/__init__.py](sense2vec/__init__.py)
- [sense2vec/sense2vec.py](sense2vec/sense2vec.py)
- [sense2vec/tests/test_issue155.py](sense2vec/tests/test_issue155.py)

</details>



The `Sense2Vec` class is the core data structure that manages contextual word embeddings in the sense2vec system. It provides vector storage, similarity operations, and sense disambiguation functionality for multi-sense word representations by extending spaCy's vector management capabilities.

This page covers the internal architecture, data structures, and methods of the `Sense2Vec` class. For information about integrating this class with spaCy pipelines, see [spaCy Pipeline Component](2.2). For details about the utility functions and registry system it uses, see [Utilities and Registry System](2.3).

## Class Architecture Overview

The `Sense2Vec` class serves as a container for contextual word vectors with associated metadata including frequency counts and configurable processing functions. It encapsulates a `spacy.vectors.Vectors` object and a `spacy.strings.StringStore`.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Sense2Vec Class Structure"
        S2V["Sense2Vec"]
        
        subgraph "Core Data Storage"
            Vectors["self.vectors<br/>spacy.vectors.Vectors<br/>Vector storage & operations"]
            Strings["self.strings<br/>spacy.strings.StringStore<br/>String-to-int mapping"]
            Freqs["self.freqs<br/>Dict[int, int]<br/>Frequency counts"]
            Cache["self.cache<br/>Dict<br/>Precomputed similarities"]
        end
        
        subgraph "Configuration"
            Config["self.cfg<br/>Dict[str, Any]<br/>Configuration settings"]
            Registry["registry system<br/>Pluggable functions"]
        end
        
        subgraph "Internal State"
            Row2Key["self._row2key<br/>Dict[int, int]<br/>Row-to-key mapping cache"]
        end
    end
    
    S2V --> Vectors
    S2V --> Strings
    S2V --> Freqs
    S2V --> Cache
    S2V --> Config
    S2V --> Row2Key
    
    Config --> Registry
    Vectors --> Row2Key
```

Sources: [sense2vec/sense2vec.py:13-45](), [sense2vec/sense2vec.py:3-5]()

## Data Structures

### Vector Storage System

The `Sense2Vec` class uses spaCy's `Vectors` object as its underlying storage mechanism, providing efficient numpy-based operations. All keys are internally converted to integer hashes using the `StringStore`.

```mermaid
graph LR
    subgraph "Vector Storage Flow"
        StringKey["String Key<br/>'duck|NOUN'"]
        IntKey["Integer Key<br/>StringStore hash"]
        VectorData["Vector Data<br/>numpy.ndarray"]
        
        StringKey -->|"strings.add()"| IntKey
        IntKey -->|"vectors.add()"| VectorData
        
        subgraph "Lookup Operations"
            Contains["__contains__<br/>Key existence check"]
            GetItem["__getitem__<br/>Vector retrieval"]
            SetItem["__setitem__<br/>Vector update"]
        end
        
        IntKey --> Contains
        IntKey --> GetItem
        IntKey --> SetItem
    end
```

Sources: [sense2vec/sense2vec.py:61-93](), [sense2vec/sense2vec.py:129-142](), [sense2vec/sense2vec.py:164-171]()

### Frequency Management

The class maintains frequency counts for statistical operations and sense disambiguation. Frequencies are stored in a dictionary mapping integer keys to integer counts.

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `get_freq()` | Retrieve frequency count | `key`, `default=None` | `int` or `None` |
| `set_freq()` | Set frequency count | `key`, `freq` | `None` |
| `frequencies` | Get all frequencies sorted | None | `List[Tuple[str, int]]` |

Sources: [sense2vec/sense2vec.py:143-163](), [sense2vec/sense2vec.py:52-55](), [sense2vec/sense2vec.py:37-37]()

## Core Operations

### Vector Similarity Operations

The class provides two main similarity operations: pairwise similarity (which can handle sets of keys by averaging their vectors) and nearest neighbor search (`most_similar`).

```mermaid
graph TD
    subgraph "Similarity Operations"
        Input["Input Keys<br/>str or List[str]"]
        
        Input --> Similarity["similarity()<br/>Pairwise comparison"]
        Input --> MostSimilar["most_similar()<br/>Nearest neighbors"]
        
        Similarity --> CosineCalc["cosine_similarity()<br/>Average vectors"]
        MostSimilar --> CacheCheck{"Cache available?"}
        
        CacheCheck -->|Yes| CachedResult["Return cached<br/>indices & scores"]
        CacheCheck -->|No| VectorCalc["vectors.most_similar()<br/>Compute similarities"]
        
        VectorCalc --> FilterResults["Filter out<br/>input keys"]
        CachedResult --> FilterResults
        FilterResults --> Results["List[Tuple[str, float]]"]
    end
```

Sources: [sense2vec/sense2vec.py:172-191](), [sense2vec/sense2vec.py:192-236](), [sense2vec/util.py:102-105]()

### Sense Disambiguation

The class provides methods to resolve the "best" sense of a word based on frequency or to find all available senses for a given word string.

```mermaid
graph TD
    subgraph "Sense Disambiguation Flow"
        Word["Input Word<br/>'duck'"]
        
        Word --> GetOther["get_other_senses()<br/>Find alternative senses"]
        Word --> GetBest["get_best_sense()<br/>Find best sense by frequency"]
        
        GetOther --> SplitKey["split_key()<br/>Extract word & sense"]
        GetOther --> MakeKey["make_key()<br/>Generate new keys"]
        GetOther --> CheckExists["Check existence<br/>in vectors"]
        
        GetBest --> CaseVariants["Generate case variants<br/>duck, Duck, DUCK"]
        GetBest --> SenseIteration["Iterate through<br/>available senses"]
        GetBest --> FreqCheck["Check frequencies"]
        
        CheckExists --> OtherSenses["List[str]<br/>Other sense keys"]
        FreqCheck --> BestSense["str<br/>Best sense key"]
    end
```

Sources: [sense2vec/sense2vec.py:238-261](), [sense2vec/sense2vec.py:263-290]()

## Configuration and Registry Integration

### Configuration System

The `Sense2Vec` class uses a configuration dictionary to manage settings and identifiers for pluggable functions registered in the `sense2vec.util.registry`.

| Configuration Key | Type | Default | Purpose |
|------------------|------|---------|---------|
| `senses` | `List[str]` | `[]` | List of available sense tags (e.g., NOUN, VERB) |
| `make_key` | `str` | `"default"` | Registry name for key generation function |
| `split_key` | `str` | `"default"` | Registry name for key splitting function |

```mermaid
graph LR
    subgraph "Registry Function Access"
        Config["self.cfg<br/>Configuration dict"]
        Registry["registry module<br/>Function registry"]
        
        Config -->|"make_key name"| MakeKeyProp["make_key property"]
        Config -->|"split_key name"| SplitKeyProp["split_key property"]
        
        MakeKeyProp --> Registry
        SplitKeyProp --> Registry
        
        Registry --> MakeKeyFunc["make_key function<br/>word, sense -> key"]
        Registry --> SplitKeyFunc["split_key function<br/>key -> word, sense"]
    end
```

Sources: [sense2vec/sense2vec.py:39-44](), [sense2vec/sense2vec.py:120-127](), [sense2vec/util.py:12-25]()

## Serialization Architecture

The class supports both binary (via `msgpack`) and disk-based serialization.

### Serialization Methods

```mermaid
graph TB
    subgraph "Serialization Methods"
        S2V["Sense2Vec instance"]
        
        S2V --> ToBytes["to_bytes()<br/>Binary serialization"]
        S2V --> ToDisk["to_disk()<br/>Directory serialization"]
        
        ToBytes --> BytesData["bytes<br/>msgpack format"]
        ToDisk --> DiskFiles["Directory with files"]
        
        BytesData --> FromBytes["from_bytes()<br/>Binary deserialization"]
        DiskFiles --> FromDisk["from_disk()<br/>Directory deserialization"]
        
        FromBytes --> S2VRestore["Sense2Vec instance"]
        FromDisk --> S2VRestore
        
        subgraph "Serialized Components"
            VecBytes["vectors.to_bytes()"]
            StrBytes["strings.to_bytes()"]
            ConfigJson["cfg -> JSON"]
            FreqsJson["freqs -> JSON"]
            CacheMsgpack["cache -> msgpack"]
        end
        
        ToBytes --> VecBytes
        ToBytes --> StrBytes
        ToBytes --> ConfigJson
        ToBytes --> FreqsJson
        ToBytes --> CacheMsgpack
    end
```

Sources: [sense2vec/sense2vec.py:292-305](), [sense2vec/sense2vec.py:307-326](), [sense2vec/sense2vec.py:328-342](), [sense2vec/sense2vec.py:343-366]()

### Disk Format Structure

When serialized via `to_disk()`, the following files are created in the target directory:

| File | Content | Format |
|------|---------|---------|
| `vectors.cfg` | Vector configuration (shape, name) | JSON |
| `vectors` | Raw vector data | Binary |
| `key2row` | Mapping of string hashes to vector rows | Binary |
| `strings.json` | `StringStore` contents | JSON |
| `cfg` | `Sense2Vec` specific configuration | JSON |
| `freqs.json` | Frequency mapping | JSON |
| `cache` | Precomputed similarity cache | msgpack |

Sources: [sense2vec/sense2vec.py:334-341](), [sense2vec/sense2vec.py:350-364]()

## Performance Optimizations

### Similarity Caching System

To accelerate `most_similar()` queries, `Sense2Vec` can load a precomputed cache. This is particularly useful for production environments where real-time vector math is too slow.

```mermaid
graph TD
    subgraph "Cache System Architecture"
        MostSimilarCall["most_similar() call"]
        
        MostSimilarCall --> CacheExists{"self.cache exists?"}
        
        CacheExists -->|Yes| CacheSize{"Cache size >= n?"}
        CacheExists -->|No| ComputeVectors["Compute vectors.most_similar()"]
        
        CacheSize -->|Yes| KeyLookup["Find key row<br/>vectors.find(key)"]
        CacheSize -->|No| ComputeVectors
        
        KeyLookup --> RowInCache{"Row < cache.shape[0]?"}
        
        RowInCache -->|Yes| CacheHit["Return cached<br/>indices & scores"]
        RowInCache -->|No| ComputeVectors
        
        ComputeVectors --> DirectResult["Direct computation result"]
        CacheHit --> CachedResult["Cached result"]
        
        subgraph "Cache Data Structure"
            CacheIndices["cache['indices']<br/>numpy array of indices"]
            CacheScores["cache['scores']<br/>numpy array of scores"]
        end
        
        CacheHit --> CacheIndices
        CacheHit --> CacheScores
    end
```

Sources: [sense2vec/sense2vec.py:211-224](), [sense2vec/sense2vec.py:38-38]()

### Memory and Device Management

The class implements strategies to handle large vector sets and GPU/CPU interoperability:

- **Lazy Row Mapping**: The `row2key` dictionary is only computed when first accessed.
- **Device Pinning**: During deserialization, vectors are moved to CPU using `NumpyOps` to ensure consistency if the system is currently using a GPU.
- **Cupy Support**: The class is compatible with GPU-backed arrays via `cupy` when Thinc's ops are set to `cupy`.

Sources: [sense2vec/sense2vec.py:114-117](), [sense2vec/sense2vec.py:316-318](), [sense2vec/tests/test_issue155.py:11-13]()

## Usage Patterns

### Basic Vector Operations

```python
from sense2vec import Sense2Vec
import numpy as np

# Initialize
s2v = Sense2Vec(shape=(10, 128))

# Add data
vec = np.random.uniform(size=(128,))
s2v.add("apple|NOUN", vec, freq=500)

# Similarity
score = s2v.similarity("apple|NOUN", "orange|NOUN")

# Disambiguation
best = s2v.get_best_sense("apple") # returns "apple|NOUN"
```

Sources: [sense2vec/sense2vec.py:129-142](), [sense2vec/sense2vec.py:172-191](), [sense2vec/sense2vec.py:263-290]()

### Integration Points

| Integration Point | Component | Purpose |
|------------------|-----------|---------|
| spaCy Vectors | `self.vectors` | Underlying vector storage |
| spaCy StringStore | `self.strings` | String-to-integer mapping |
| Registry System | `self.cfg` | Pluggable functions for key logic |
| Thinc Ops | `NumpyOps()` | Forcing CPU operations during load |

Sources: [sense2vec/sense2vec.py:34-36](), [sense2vec/sense2vec.py:120-127](), [sense2vec/sense2vec.py:316-318]()

---

# Page: spaCy Pipeline Component

# spaCy Pipeline Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sense2vec/component.py](sense2vec/component.py)
- [setup.cfg](setup.cfg)

</details>



This document covers the `Sense2VecComponent` class and its integration with spaCy's processing pipeline. The component provides a bridge between spaCy's natural language processing capabilities and sense2vec's semantic vector functionality, allowing users to access contextual word embeddings directly through spaCy's token and span objects.

For information about the core sense2vec functionality, see [Sense2Vec Class](). For details about the utility functions used by the component, see [Utilities and Registry System]().

## Component Registration and Factory

The sense2vec component is registered with spaCy's pipeline system using the `@Language.factory` decorator [sense2vec/component.py:14-35](), which creates an entry point that allows users to add the component to any spaCy pipeline using `nlp.add_pipe("sense2vec")`. This registration is also exposed via the `spacy_factories` entry point in `setup.cfg` [setup.cfg:41-42]().

### Factory Function

The factory function `make_sense2vec` [sense2vec/component.py:36-50]() serves as the entry point for creating component instances:

**System to Code Mapping: Factory Initialization**
```mermaid
graph TB
    Factory["make_sense2vec() [sense2vec/component.py:36]"] --> Config["Configuration Parameters"]
    Factory --> Component["Sense2VecComponent Instance [sense2vec/component.py:53]"]
    
    Config --> Shape["shape: (int, int)<br/>Vector dimensions"]
    Config --> Merge["merge_phrases: bool<br/>Merge multi-word phrases"]
    Config --> Lemma["lemmatize: bool<br/>Prefer lemmatized forms"]
    Config --> Over["overrides: Dict[str, str]<br/>Custom function mappings"]
    
    Component --> S2V["Internal Sense2Vec instance [sense2vec/sense2vec.py:22]"]
    Component --> Vocab["spaCy Vocab reference [spacy/vocab.py]"]
```

Sources: [sense2vec/component.py:14-50](), [setup.cfg:41-42]()

### Component Requirements and Assignments

The factory decorator specifies pipeline requirements and the custom attributes that will be assigned to spaCy objects:

| Category | Attributes | Purpose |
|----------|------------|---------|
| **Requirements** | `token.pos`, `token.dep`, `token.ent_type`, `token.ent_iob`, `doc.ents` | POS tags, dependencies, and named entities needed for key generation [sense2vec/component.py:16]() |
| **Doc Extensions** | `doc._._s2v`, `doc._.s2v_phrases` | Internal component reference and phrase extraction [sense2vec/component.py:18-19]() |
| **Token/Span Extensions** | `_.in_s2v`, `_.s2v_key`, `_.s2v_vec`, `_.s2v_freq` | Basic vector operations and metadata [sense2vec/component.py:20-23,27-30]() |
| **Token/Span Methods** | `_.s2v_other_senses()`, `_.s2v_most_similar()`, `_.s2v_similarity()` | Advanced semantic analysis methods [sense2vec/component.py:24-26,31-33]() |

Sources: [sense2vec/component.py:14-35]()

## Pipeline Integration

The component integrates into spaCy's processing pipeline via the `__call__` method [sense2vec/component.py:97-112](), automatically processing documents and adding semantic vector capabilities.

### Document Processing Flow

**System to Code Mapping: Doc Processing Lifecycle**
```mermaid
flowchart TD
    Input["Doc Object [spacy/tokens/doc.py]"] --> Check{"self.first_run? [sense2vec/component.py:103]"}
    Check -->|Yes| Init["init_component() [sense2vec/component.py:114]<br/>Register extensions"]
    Check -->|No| Store["Store s2v reference<br/>doc._._s2v = self.s2v [sense2vec/component.py:107]"]
    Init --> Store
    
    Store --> Merge{"self.merge_phrases<br/>enabled? [sense2vec/component.py:108]"}
    Merge -->|Yes| MergeFunc["Apply merge_phrases<br/>from registry [sense2vec/component.py:111]"]
    Merge -->|No| Output["Enhanced Doc Object"]
    MergeFunc --> Output
    
    Output --> Attrs["Custom attributes available<br/>on all tokens and spans"]
```

Sources: [sense2vec/component.py:97-112]()

### Extension Attribute Registration

The `init_component` method [sense2vec/component.py:114-129]() dynamically registers custom attributes when the component is first called. This ensures attributes are only available when the component is active in the pipeline.

Sources: [sense2vec/component.py:114-129]()

## Custom Attributes and Methods

The component provides a comprehensive set of custom attributes that extend spaCy's `Token` and `Span` objects.

### Core Attributes

#### Key Generation
The `s2v_key` attribute [sense2vec/component.py:165-181]() generates sense2vec keys (e.g., "duck|NOUN") from spaCy objects:
- It uses the `make_spacy_key` function from the registry [sense2vec/component.py:173]().
- If `lemmatize` is enabled in `self.s2v.cfg`, it attempts to look up the lemmatized key first [sense2vec/component.py:174-178]().
- It respects the `merge_phrases` setting when determining whether to prefer entity labels [sense2vec/component.py:175,179]().

#### Vector Operations
- `in_s2v`: Returns `True` if the object's key exists in the `Sense2Vec` table [sense2vec/component.py:141-148]().
- `s2v_vec`: Retrieves the `numpy.ndarray` vector for the key [sense2vec/component.py:149-155]().
- `s2v_freq`: Retrieves the frequency count for the key via `self.s2v.get_freq` [sense2vec/component.py:157-163]().

Sources: [sense2vec/component.py:141-181]()

### Advanced Methods

#### Similarity Analysis
The `s2v_similarity` method [sense2vec/component.py:182-194]() estimates the similarity between two tokens or spans by comparing their generated sense2vec keys using the underlying `Sense2Vec.similarity` method.

#### Most Similar Terms
The `s2v_most_similar` method [sense2vec/component.py:196-208]() finds the most similar entries in the vector space. It returns a list of `((word, sense), score)` tuples, automatically splitting the internal sense2vec keys for the user.

#### Alternative Senses
The `s2v_other_senses` method [sense2vec/component.py:210-217]() returns a list of other available senses for the given word form (e.g., for "duck", it might return `["duck|VERB"]` if the current token is `duck|NOUN`).

Sources: [sense2vec/component.py:182-217]()

## Configuration and Registry

The component supports initialization via `__init__` [sense2vec/component.py:54-73]() and `from_nlp` [sense2vec/component.py:86-95]().

### Registry Integration

The component relies on the `registry` [sense2vec/util.py:12]() to look up implementation details for key tasks:
- `make_spacy_key`: Used for generating keys from Doc/Token/Span [sense2vec/component.py:173]().
- `get_phrases`: Used by `doc._.s2v_phrases` to extract candidate spans [sense2vec/component.py:138]().
- `merge_phrases`: Used during the `__call__` pass to transform the Doc [sense2vec/component.py:110]().

Sources: [sense2vec/component.py:53-85, 108-111, 131-140, 172-174]()

## Serialization and Persistence

The component implements spaCy's standard serialization interface to allow saving and loading pipelines.

| Method | Description |
|--------|-------------|
| `to_bytes` | Serializes the internal `Sense2Vec` object to bytes [sense2vec/component.py:237-245](). |
| `from_bytes` | Loads data into the internal `Sense2Vec` object [sense2vec/component.py:247-255](). |
| `to_disk` | Saves the `Sense2Vec` model to a directory [sense2vec/component.py:257-261](). |
| `from_disk` | Loads the `Sense2Vec` model from a directory [sense2vec/component.py:263-267](). |
| `initialize` | spaCy v3 initialization hook to load data from a `data_path` [sense2vec/component.py:219-235](). |

Sources: [sense2vec/component.py:219-267]()

---

# Page: Utilities and Registry System

# Utilities and Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [sense2vec/util.py](sense2vec/util.py)

</details>



This document covers sense2vec's extensible utility functions and registry system that enables customization of core text processing operations. The registry system allows users to register custom implementations of key functions like phrase extraction, key generation, and text processing while maintaining a clean API.

For information about the core `Sense2Vec` class that uses these utilities, see [Core Sense2Vec Class](). For details about spaCy integration that leverages these utilities, see [spaCy Pipeline Component]().

## Registry Architecture

The registry system is built on the `catalogue` library and provides extensible function registries for core sense2vec operations. This allows users to customize behavior without modifying the core codebase.

### Registry Structure

```mermaid
graph TB
    subgraph "Registry_System"
        RegClass["registry class (sense2vec/util.py)"]
        MakeKeyReg["registry.make_key"]
        SplitKeyReg["registry.split_key"] 
        MakeSpacyKeyReg["registry.make_spacy_key"]
        GetPhrasesReg["registry.get_phrases"]
        MergePhrasesReg["registry.merge_phrases"]
    end
    
    subgraph "Default_Implementations"
        MakeKeyDefault["make_key()"]
        SplitKeyDefault["split_key()"]
        MakeSpacyKeyDefault["make_spacy_key()"]
        GetPhrasesDefault["get_phrases()"]
        MergePhrasesDefault["merge_phrases()"]
    end
    
    subgraph "Custom_Implementations"
        CustomFunc1["Custom make_key implementation"]
        CustomFunc2["Custom get_phrases implementation"]
        CustomFunc3["Custom merge_phrases implementation"]
    end
    
    RegClass --> MakeKeyReg
    RegClass --> SplitKeyReg
    RegClass --> MakeSpacyKeyReg
    RegClass --> GetPhrasesReg
    RegClass --> MergePhrasesReg
    
    MakeKeyReg -->|"@registry.make_key.register('default')"| MakeKeyDefault
    SplitKeyReg -->|"@registry.split_key.register('default')"| SplitKeyDefault
    MakeSpacyKeyReg -->|"@registry.make_spacy_key.register('default')"| MakeSpacyKeyDefault
    GetPhrasesReg -->|"@registry.get_phrases.register('default')"| GetPhrasesDefault
    MergePhrasesReg -->|"@registry.merge_phrases.register('default')"| MergePhrasesDefault
    
    MakeKeyReg -.-> CustomFunc1
    GetPhrasesReg -.-> CustomFunc2
    MergePhrasesReg -.-> CustomFunc3
```

The `registry` class creates separate catalogues for each type of function, enabling independent customization of different aspects of text processing.

**Sources:** [sense2vec/util.py:14-20]()

### Function Registration Pattern

Each registry follows a consistent pattern where default implementations are registered with the `"default"` key using `catalogue`.

| Registry | Purpose | Default Function |
|----------|---------|-----------------|
| `make_key` | Create keys from word/sense pairs | `make_key` [sense2vec/util.py:22-31]() |
| `split_key` | Parse keys back to word/sense | `split_key` [sense2vec/util.py:34-44]() |
| `make_spacy_key` | Generate keys from spaCy objects | `make_spacy_key` [sense2vec/util.py:47-78]() |
| `get_phrases` | Extract phrase spans from documents | `get_phrases` [sense2vec/util.py:124-140]() |
| `merge_phrases` | Merge phrase spans in documents | `merge_phrases` [sense2vec/util.py:155-168]() |

**Sources:** [sense2vec/util.py:22-169]()

## Key Generation Utilities

The key generation system handles the conversion between text and sense2vec's internal key format, which uses the pattern `word|SENSE` where spaces in words are replaced with underscores.

### Key Creation and Parsing Flow

```mermaid
flowchart LR
    subgraph "Input_Sources"
        TextSense["Text + Sense"]
        SpacyToken["spacy.tokens.Token"]
        SpacySpan["spacy.tokens.Span"]
        KeyString["Key String ('word|SENSE')"]
    end
    
    subgraph "Key_Functions"
        MakeKey["make_key() [sense2vec/util.py:23]"]
        MakeSpacyKey["make_spacy_key() [sense2vec/util.py:48]"]
        SplitKey["split_key() [sense2vec/util.py:35]"]
    end
    
    subgraph "Processing_Logic"
        SpaceReplace["re.sub(r'\s', '_', word)"]
        PosExtract["Extract pos_ or ent_type_"]
        CaseCorrect["get_true_cased_text()"]
        KeySplit["rsplit('|', 1)"]
    end
    
    subgraph "Output_Data"
        S2VKey["sense2vec key string"]
        WordSense["(word, sense) tuple"]
    end
    
    TextSense --> MakeKey
    SpacyToken --> MakeSpacyKey
    SpacySpan --> MakeSpacyKey
    KeyString --> SplitKey
    
    MakeKey --> SpaceReplace
    SpaceReplace --> S2VKey
    
    MakeSpacyKey --> CaseCorrect
    MakeSpacyKey --> PosExtract
    PosExtract --> S2VKey
    CaseCorrect --> S2VKey
    
    SplitKey --> KeySplit
    KeySplit --> WordSense
```

**Sources:** [sense2vec/util.py:22-78]()

### spaCy Object Key Generation

The `make_spacy_key` function handles the complex logic of extracting appropriate sense information from spaCy objects:

- **Tokens:** Uses POS tags (`Token.pos_`) by default [sense2vec/util.py:74](). Special handling for URLs converts text to `%%URL` and sense to `X` [sense2vec/util.py:68-70]().
- **Spans:** Uses entity labels (`Span.label_`) if available, otherwise falls back to `Span.root.pos_` [sense2vec/util.py:76]().
- **Casing:** Applies true-case correction via `get_true_cased_text` to handle sentence-initial capitalization [sense2vec/util.py:66]().

The function also includes lemmatization support [sense2vec/util.py:89-90]() and handles missing senses by defaulting to `?` [sense2vec/util.py:65]().

**Sources:** [sense2vec/util.py:47-78](), [sense2vec/util.py:80-103]()

## Phrase Extraction System

The phrase extraction system identifies multi-word expressions that should be treated as single units in sense2vec, combining named entities and noun chunks while avoiding overlaps.

### Phrase Extraction Pipeline

```mermaid
flowchart TD
    subgraph "Input_Processing"
        SpacyDoc["spacy.tokens.Doc"]
        HasDep{"doc.has_annotation('DEP')"}
    end
    
    subgraph "Entity_Processing"
        ExtractEnts["list(doc.ents)"]
        BuildEntSet["Set of token indices (i)"]
    end
    
    subgraph "Noun_Chunk_Processing"
        ExtractNPs["doc.noun_chunks"]
        TrimDets["Trim leading tokens NOT in ('advmod', 'amod', 'compound')"]
        CheckOverlap["Check if NP token indices overlap with entities"]
    end
    
    subgraph "Consolidation"
        CombineSpans["Combine entities + filtered noun phrases"]
        FilterSpans["spacy.util.filter_spans()"]
        Retokenize["doc.retokenize().merge(span)"]
    end
    
    SpacyDoc --> ExtractEnts
    ExtractEnts --> BuildEntSet
    
    SpacyDoc --> HasDep
    HasDep -->|Yes| ExtractNPs
    ExtractNPs --> TrimDets
    TrimDets --> CheckOverlap
    BuildEntSet --> CheckOverlap
    
    BuildEntSet --> CombineSpans
    CheckOverlap -->|"If no overlap"| CombineSpans
    CombineSpans --> FilterSpans
    FilterSpans --> Retokenize
```

**Sources:** [sense2vec/util.py:105-141](), [sense2vec/util.py:155-169]()

### Phrase Processing Functions

| Function | Purpose | Implementation Details |
|----------|---------|----------------------|
| `get_noun_phrases` | Extract noun chunks | Trims determiners using dependency labels `advmod`, `amod`, and `compound` [sense2vec/util.py:114-121](). |
| `get_phrases` | Extract all phrase types | Combines `doc.ents` and non-overlapping noun chunks [sense2vec/util.py:125-140](). |
| `merge_phrases` | Merge spans into tokens | Uses `doc.retokenize()` to merge spans returned by `get_phrases` [sense2vec/util.py:156-168](). |
| `is_particle` | Detect phrasal verb particles | Checks if `token.pos_ == "PART"` or `token.dep_ == "prt"` [sense2vec/util.py:143-152](). |

The system prioritizes named entities over noun chunks when they overlap, ensuring that entity spans take precedence in the final output [sense2vec/util.py:137-139]().

**Sources:** [sense2vec/util.py:105-169]()

## Text Processing Utilities

### Case Correction System

The `get_true_cased_text` function implements logic to handle sentence-initial words appropriately:

- **Entities:** Always preserves original casing [sense2vec/util.py:91-94]().
- **Sentence Start:** If a word starts a sentence, is not an entity, and is title-cased (but not "I"), it is converted to lowercase [sense2vec/util.py:101-102]().
- **Lemmatization:** If `lemmatize=True`, returns `obj.lemma_` regardless of other conditions [sense2vec/util.py:89-90]().

**Sources:** [sense2vec/util.py:80-103]()

## Mathematical Utilities

### Cosine Similarity Implementation

The `cosine_similarity` function provides vector similarity computation:

- **Zero vectors:** Returns `0.0` similarity if `vec1.all() == 0` or `vec2.all() == 0` [sense2vec/util.py:173-174]().
- **Identical vectors:** Returns `1.0` similarity if norms are equal [sense2vec/util.py:178-179]().
- **Array backend:** Uses `thinc.api.get_array_module` for NumPy/CuPy compatibility [sense2vec/util.py:175]().

The function implements the formula: `xp.dot(vec1, vec2) / (norm1 * norm2)` [sense2vec/util.py:180]().

**Sources:** [sense2vec/util.py:171-181]()

## Extension and Customization

Users can register custom implementations for any registry function via the `catalogue` system defined in the `registry` class [sense2vec/util.py:14-20]().

```python
from sense2vec.util import registry

@registry.get_phrases.register("custom_extractor")  
def custom_phrase_extractor(doc):
    # Custom logic to return a list of Span objects
    return [doc[0:2]]

@registry.make_key.register("custom_format")
def custom_key_maker(word, sense):
    # Custom key format using double colons
    return f"{word}::{sense}"
```

This extensibility allows adaptation to different languages, domains, or processing requirements without modifying the core sense2vec codebase.

**Sources:** [sense2vec/util.py:14-20]()

---

# Page: Model Training Pipeline

# Model Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/01_parse.py](scripts/01_parse.py)
- [scripts/02_preprocess.py](scripts/02_preprocess.py)
- [scripts/05_export.py](scripts/05_export.py)
- [scripts/06_precompute_cache.py](scripts/06_precompute_cache.py)

</details>



The Model Training Pipeline provides a complete system for creating sense2vec models from raw text data. This pipeline transforms unstructured text into high-quality contextual word vectors that can be used for semantic similarity tasks and NLP applications.

This document covers the overall pipeline architecture and workflow. For detailed information about specific stages, see:
- Data preparation steps: [Data Preparation](#3.1)
- Vector training algorithms: [Vector Training](#3.2) 
- Model export and filtering: [Model Export](#3.3)
- Performance optimization: [Performance Optimization](#3.4)

## Pipeline Architecture

The training pipeline consists of six sequential stages that transform raw text into production-ready sense2vec models. The scripts are located in the `scripts` directory of the repository.

Title: Training Pipeline Data Flow
```mermaid
flowchart TD
    RawText["Raw Text Corpus<br/>(One sentence per line)"] --> Parse["01_parse.py<br/>(spaCy DocBin Creation)"]
    Parse --> DocBin["spacy.tokens.DocBin<br/>(.spacy files)"]
    DocBin --> Preprocess["02_preprocess.py<br/>(Sense-Tagging)"]
    Preprocess --> S2VFiles["Preprocessed Text<br/>(.s2v files)"]
    
    S2VFiles --> VectorChoice{"Vector Training<br/>Algorithm Choice"}
    VectorChoice -->|GloVe| GloveCounts["03_glove_build_counts.py<br/>(Co-occurrence)"]
    VectorChoice -->|FastText| FastTextTrain["04_fasttext_train_vectors.py<br/>(Direct Training)"]
    
    GloveCounts --> GloveVectors["04_glove_train_vectors.py<br/>(GloVe Binary)"]
    GloveVectors --> VectorFile["vectors.txt<br/>(Trained Vectors)"]
    FastTextTrain --> VectorFile
    
    VectorFile --> Export["05_export.py<br/>(Model Assembly)"]
    Export --> Component["sense2vec.Sense2Vec<br/>(Production Model)"]
    Component --> Cache["06_precompute_cache.py<br/>(Similarity Cache)"]
    Cache --> OptimizedModel["Optimized sense2vec<br/>(with .cache file)"]
```

Sources: [scripts/01_parse.py:19-24](), [scripts/02_preprocess.py:19-25](), [scripts/05_export.py:20-25](), [scripts/06_precompute_cache.py:23-30]()

## Requirements

The training pipeline requires several components and substantial computational resources to produce high-quality vectors.

| Component | Purpose | Requirements |
|-----------|---------|--------------|
| **Raw Text Corpus** | Training data | At least 1 billion words recommended for high quality |
| **spaCy Model** | Text processing | Pretrained model (e.g., `en_core_web_sm`) for POS and NER [scripts/01_parse.py:32-34]() |
| **Vector Training** | Embedding creation | External GloVe or FastText binaries |
| **Computational Resources** | Processing power | Multi-core CPU for parsing, GPU (optional) for caching [scripts/06_precompute_cache.py:14-14]() |

### External Dependencies

The pipeline integrates with external tools for the core vector training mathematics:

Title: System Dependencies and Code Entities
```mermaid
graph LR
    subgraph "External Tooling"
        GloVe["GloVe Binary<br/>(C implementation)"]
        FastText["FastText Binary<br/>(C++ implementation)"]
        SpaCyModels["spaCy Models<br/>(en_core_web_sm)"]
    end
    
    subgraph "sense2vec.scripts"
        GloveBuild["03_glove_build_counts.py"]
        GloveTrain["04_glove_train_vectors.py"] 
        FastTextTrain["04_fasttext_train_vectors.py"]
        Parse["01_parse.py"]
        Preprocess["02_preprocess.py"]
    end
    
    GloVe --> GloveBuild
    GloVe --> GloveTrain
    FastText --> FastTextTrain
    SpaCyModels --> Parse
    SpaCyModels --> Preprocess
```

Sources: [scripts/01_parse.py:32-32](), [scripts/05_export.py:72-78](), [scripts/06_precompute_cache.py:34-40]()

## Training Scripts Overview

The pipeline is implemented as a series of command-line scripts using `typer`. For details on each, see the respective child pages.

| Script | Input | Output | Function |
|--------|-------|--------|----------|
| `01_parse.py` | Raw text | `DocBin` (.spacy) | Uses `nlp.pipe` to parse text with `POS`, `TAG`, `DEP`, `ENT_TYPE` [scripts/01_parse.py:34-39]() |
| `02_preprocess.py` | `DocBin` | `.s2v` text | Applies `merge_phrases` and `make_spacy_key` to format text [scripts/02_preprocess.py:53-58]() |
| `03_glove_build_counts.py` | `.s2v` files | `vocab.txt` | Builds vocabulary for GloVe training |
| `04_glove_train_vectors.py` | vocab + counts | `vectors.txt` | Interface to GloVe vector training |
| `04_fasttext_train_vectors.py` | `.s2v` files | `vectors.txt` | Interface to FastText training |
| `05_export.py` | `vectors.txt` | `Sense2Vec` model | Uses `s2v.add` and `s2v.to_disk` to create the model [scripts/05_export.py:61-68]() |
| `06_precompute_cache.py` | Model directory | `cache` file | Precomputes `most_similar` using `cupy` or `numpy` [scripts/06_precompute_cache.py:31-34]() |

Sources: [scripts/01_parse.py:1-66](), [scripts/02_preprocess.py:1-70](), [scripts/05_export.py:1-150](), [scripts/06_precompute_cache.py:1-147]()

## Data Transformation Flow

The pipeline transforms data through several key formats to bridge the gap between natural language and vector space.

### Text Processing Stages

Title: Natural Language to Sense-Key Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        RawExample["'Rats, mould and broken furniture'"]
    end
    
    subgraph "Code Entity: spacy.tokens.Doc"
        ParsedDoc["Doc with attributes:<br/>token.pos_<br/>token.ent_type_<br/>span.label_"]
    end
    
    subgraph "Code Entity: sense2vec.util.make_key"
        S2VExample["'Rats|NOUN ,|PUNCT mould|NOUN and|CCONJ broken_furniture|NOUN'"]
    end
    
    subgraph "Code Entity: sense2vec.Sense2Vec"
        VectorSpace["s2v.vectors<br/>(numpy.ndarray)<br/>keyed by sense-tagged strings"]
    end
    
    RawExample --> ParsedDoc
    ParsedDoc --> S2VExample  
    S2VExample --> VectorSpace
```

### Key Transformations

The pipeline applies several critical transformations:

1. **Phrase Merging**: Uses `merge_phrases` to combine noun chunks and entities into single tokens [scripts/02_preprocess.py:53-53]().
2. **Sense Tagging**: Uses `make_spacy_key` to generate the `word|SENSE` format [scripts/02_preprocess.py:57-58]().
3. **Filtering**: `05_export.py` removes minority senses via `get_minority_keys` and redundant vectors via `get_redundant_keys` [scripts/05_export.py:58-59]().
4. **Optimization**: `06_precompute_cache.py` normalizes vectors and computes dot products to create a `most_similar` lookup table [scripts/06_precompute_cache.py:49-68]().

Sources: [scripts/02_preprocess.py:53-58](), [scripts/05_export.py:101-145](), [scripts/06_precompute_cache.py:49-82]()

## Integration with Core System

The training pipeline produces a directory structure that is directly compatible with the `Sense2Vec` class.

- The `05_export.py` script initializes a `Sense2Vec` object with the calculated shape and senses [scripts/05_export.py:61-61]().
- It populates the model using `s2v.add(key, vector)` and `s2v.set_freq(key, freq)` [scripts/05_export.py:64-65]().
- The final output is saved via `s2v.to_disk(output_path)`, which creates the standard model directory containing `vectors`, `key2row`, and `senses` [scripts/05_export.py:68-68]().
- The optional `06_precompute_cache.py` script adds a `cache` file to this directory using `srsly.write_msgpack` [scripts/06_precompute_cache.py:95-97]().

For details on the model structure, see [Model Export](#3.3). For details on the similarity cache, see [Performance Optimization](#3.4).

Sources: [scripts/05_export.py:61-69](), [scripts/06_precompute_cache.py:95-98]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/01_parse.py](scripts/01_parse.py)
- [scripts/02_preprocess.py](scripts/02_preprocess.py)

</details>



This section covers the initial stage of the sense2vec model training pipeline, which transforms raw text data into the specialized format required for vector training. The data preparation process consists of two sequential steps: parsing raw text with spaCy to extract linguistic features, and preprocessing the parsed documents into sense2vec's training format.

For information about the subsequent vector training stages, see [Vector Training](#3.2). For details on the final model export process, see [Model Export](#3.3).

## Overview

The data preparation pipeline converts unprocessed text files into sense2vec training data through a two-stage process. This transformation is essential because sense2vec requires contextual sense information (part-of-speech tags, named entity types) to differentiate between different meanings of the same word.

### Data Flow Pipeline

```mermaid
flowchart TD
    A["Raw Text File<br/>(one sentence per line)"] --> B["01_parse.py"]
    B --> C["Parsed Documents<br/>(.spacy DocBin files)"]
    C --> D["02_preprocess.py"]
    D --> E["sense2vec Training Data<br/>(.s2v files)"]
    
    subgraph "Step 1: Parsing"
        B
    end
    
    subgraph "Step 2: Preprocessing"
        D
    end
    
    subgraph "spaCy Integration"
        F["spacy.load()"]
        G["spacy.tokens.DocBin<br/>(POS, TAG, DEP, ENT_TYPE, ENT_IOB)"]
    end
    
    F --> B
    B --> G
    G --> C
```

Sources: [scripts/01_parse.py:1-66](), [scripts/02_preprocess.py:1-70]()

## Step 1: Text Parsing

The first stage uses the `01_parse.py` script to parse raw text files with spaCy, extracting linguistic annotations needed for sense disambiguation.

### Input Requirements

The parser expects input files with one sentence per line in plain text format [scripts/01_parse.py:22-23](). This structure allows for efficient batch processing and memory management during parsing.

### Parsing Process

```mermaid
flowchart LR
    A["input_path"] --> B["spacy.load(spacy_model)"]
    B --> C["nlp.pipe(texts, n_process=n_process)"]
    C --> D["spacy.tokens.DocBin"]
    D --> E["output_file (.spacy)"]
    
    subgraph "spaCy Processing"
        F["POS Tagging"]
        G["Dependency Parsing"] 
        H["Named Entity Recognition"]
        I["Token Attributes"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
    
    F --> D
    G --> D
    H --> D
    I --> D
```

The script performs the following operations:

| Component | Function | Output |
|-----------|----------|---------|
| `spacy.load()` | Loads specified language model [scripts/01_parse.py:32]() | NLP pipeline object |
| `nlp.pipe()` | Processes text with multiprocessing support [scripts/01_parse.py:39]() | Generator of `Doc` objects |
| `DocBin()` | Serializes docs with specific attributes [scripts/01_parse.py:34]() | Binary format for storage |
| Batching | Splits large datasets into manageable chunks [scripts/01_parse.py:45-53]() | Multiple `.spacy` files |

### Key Parameters

The parsing script accepts several configuration options via `typer` [scripts/01_parse.py:10-18]():

- `spacy_model`: spaCy language model to use (default: `en_core_web_sm`).
- `n_process`: Number of processes for multiprocessing.
- `max_docs`: Maximum documents per batch for memory management (default: 10^6).

### Linguistic Annotations

The `DocBin` object stores the following linguistic attributes as specified in [scripts/01_parse.py:34]():

```python
doc_bin = DocBin(attrs=["POS", "TAG", "DEP", "ENT_TYPE", "ENT_IOB"])
```

- **POS**: Universal part-of-speech tags (NOUN, VERB, ADJ, etc.).
- **TAG**: Fine-grained part-of-speech tags.
- **DEP**: Syntactic dependency relations.
- **ENT_TYPE**: Named entity types (PERSON, ORG, GPE, etc.).
- **ENT_IOB**: IOB code of named entity tag.

Sources: [scripts/01_parse.py:10-66]()

## Step 2: Preprocessing to sense2vec Format

The second stage uses the `02_preprocess.py` script to convert parsed spaCy documents into sense2vec's training format, which combines words with their contextual senses.

### Format Transformation

The preprocessing step transforms parsed documents using utility functions from the sense2vec library:

```mermaid
flowchart TD
    A["doc_bin.get_docs(nlp.vocab)"] --> B["sense2vec.util.merge_phrases(doc)"]
    B --> C["sense2vec.util.make_spacy_key(token, prefer_ents=True)"]
    C --> D["sense2vec.util.make_key(word, sense)"]
    D --> E["sense2vec Training Format (.s2v)"]
    
    subgraph "Utility Functions"
        F["merge_phrases"]
        G["make_spacy_key"] 
        H["make_key"]
    end
    
    B -.-> F
    C -.-> G
    D -.-> H
    
    subgraph "Code Entity Mapping"
        I["'broken furniture'<br/>+ NOUN tag"]
        J["'broken_furniture|NOUN'"]
    end
    
    C --> I
    I --> J
```

### Processing Steps

The preprocessing pipeline performs these operations for each document [scripts/02_preprocess.py:52-59]():

1. **Phrase Merging**: `merge_phrases(doc)` combines related tokens (like noun phrases) into single units [scripts/02_preprocess.py:53]().
2. **Key Generation**: `make_spacy_key(token, prefer_ents=True)` extracts the word string and the appropriate sense tag from a `Token` [scripts/02_preprocess.py:57]().
3. **Format Creation**: `make_key(word, sense)` creates the final string representation (e.g., `word|SENSE`) [scripts/02_preprocess.py:58]().

### Example Transformation

The script includes a detailed example of the format transformation in [scripts/02_preprocess.py:27-33]():

**Input text:**
```
Rats, mould and broken furniture: the scandal of the UK's refugee housing
```

**Output sense2vec format:**
```
Rats|NOUN ,|PUNCT mould|NOUN and|CCONJ broken_furniture|NOUN :|PUNCT the|DET scandal|NOUN of|ADP the|DET UK|GPE 's|PART refugee_housing|NOUN
```

### Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Phrase merging | Combines multi-word expressions into single tokens | `merge_phrases(doc)` [scripts/02_preprocess.py:53]() |
| Sense tagging | Adds grammatical/semantic context to every token | `make_spacy_key` [scripts/02_preprocess.py:57]() |
| Entity preference | Prioritizes named entity types over POS tags | `prefer_ents=True` [scripts/02_preprocess.py:57]() |
| Token filtering | Excludes whitespace-only tokens from the output | `not token.is_space` [scripts/02_preprocess.py:56]() |

Sources: [scripts/02_preprocess.py:1-70](), [scripts/02_preprocess.py:53-58]()

## Data Format Specifications

### Input Format Requirements

- **Raw text files**: One sentence per line, UTF-8 encoding [scripts/01_parse.py:22-38]().
- **File size**: Handled via configurable batch processing in `01_parse.py` to manage memory [scripts/01_parse.py:41-53]().
- **Content**: Natural language text suitable for spaCy processing.

### Output Format Structure

The final `.s2v` files contain space-separated tokens in the format:

```
word|SENSE_TAG
```

Where `SENSE_TAG` can be:
- Part-of-speech tags (e.g., NOUN, VERB, ADJ).
- Named entity types (e.g., PERSON, ORG, GPE).
- Other linguistic labels from spaCy's annotation scheme.

### File Organization

The pipeline creates organized output structures [scripts/01_parse.py:49-55](), [scripts/02_preprocess.py:48]():

```
output_directory/
├── input_file-1.spacy    # Parsed documents (batch 1)
├── input_file-2.spacy    # Parsed documents (batch 2)
└── input_file.s2v        # Preprocessed training data
```

Sources: [scripts/01_parse.py:48-61](), [scripts/02_preprocess.py:48-65]()

## Configuration and Usage

### Command-Line Interface

Both scripts provide command-line interfaces using the `typer` library [scripts/01_parse.py:65](), [scripts/02_preprocess.py:69]():

**Parsing command:**
```bash
python 01_parse.py input.txt output_dir/ en_core_web_sm --n-process 4 --max-docs 1000000
```

**Preprocessing command:**
```bash
python 02_preprocess.py input.spacy output_dir/ en_core_web_sm --n-process 4
```

### Performance Considerations

- **Multiprocessing**: Both scripts support parallel processing via the `n_process` parameter [scripts/01_parse.py:15](), [scripts/02_preprocess.py:16]().
- **Memory management**: `01_parse.py` uses `max_docs` to prevent memory overflow when serializing large collections of `Doc` objects [scripts/01_parse.py:16]().
- **Progress tracking**: Built-in progress bars using `tqdm` for monitoring processing speed and completion [scripts/01_parse.py:40](), [scripts/02_preprocess.py:52]().

### Dependencies

The data preparation scripts require:
- spaCy language models for parsing [scripts/01_parse.py:32]().
- sense2vec utility functions (`make_key`, `make_spacy_key`, `merge_phrases`) for format conversion [scripts/02_preprocess.py:2]().
- Standard libraries: `pathlib`, `tqdm`, `typer`, `wasabi`.

Sources: [scripts/01_parse.py:1-18](), [scripts/02_preprocess.py:1-18]()

---

# Page: Vector Training

# Vector Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/03_glove_build_counts.py](scripts/03_glove_build_counts.py)
- [scripts/04_fasttext_train_vectors.py](scripts/04_fasttext_train_vectors.py)
- [scripts/04_glove_train_vectors.py](scripts/04_glove_train_vectors.py)
- [scripts/requirements.txt](scripts/requirements.txt)

</details>



This document covers the vector training stage of the sense2vec model training pipeline. Vector training transforms preprocessed sense2vec data (`.s2v` files) into dense vector representations using either GloVe or FastText algorithms. This stage produces text-based vector files and vocabulary files that are subsequently processed by the model export stage.

For information about data preprocessing that precedes vector training, see [Data Preparation](#3.1). For information about converting trained vectors into deployable models, see [Model Export](#3.3).

## Overview

Vector training is the core computational step that learns dense vector representations for sense-disambiguated terms. The sense2vec training pipeline supports two algorithms:

- **GloVe**: A two-step process that first builds co-occurrence statistics, then trains vectors.
- **FastText**: A single-step process that trains vectors directly from preprocessed text.

Both approaches consume preprocessed `.s2v` files and produce text-based vector files compatible with the export stage.

```mermaid
flowchart TD
    A[".s2v files"] --> B{Training Algorithm}
    
    B -->|GloVe Path| C["03_glove_build_counts.py"]
    B -->|FastText Path| D["04_fasttext_train_vectors.py"]
    
    C --> E["vocab.txt + cooccurrence files"]
    E --> F["04_glove_train_vectors.py"]
    
    F --> G["vectors.txt"]
    D --> G
    
    G --> H["05_export.py<br/>(Model Export)"]
```

**Vector Training Workflow**

Sources: [scripts/03_glove_build_counts.py:19-29](), [scripts/04_fasttext_train_vectors.py:25-36](), [scripts/04_glove_train_vectors.py:21-30]()

## GloVe-Based Training

GloVe training follows a two-step process that explicitly models word co-occurrence statistics before learning vector representations.

### Step 1: Building Co-occurrence Statistics

The `03_glove_build_counts.py` script processes `.s2v` files to generate vocabulary counts and co-occurrence statistics required by GloVe. It interfaces with a compiled GloVe build.

```mermaid
flowchart LR
    subgraph "Shell Command Space"
    A[".s2v files"] --> B["vocab_count"]
    A --> C["cooccur"]
    B --> D["vocab.txt"]
    C --> E["cooccurrence.bin"]
    E --> F["shuffle"]
    F --> G["cooccurrence.shuf.bin"]
    end

    subgraph "Python Script: 03_glove_build_counts.py"
    H["main()"] -- "os.system()" --> B
    H -- "os.system()" --> C
    H -- "os.system()" --> F
    end
```

**GloVe Co-occurrence Building Process**

The script executes three GloVe binaries in sequence using `os.system()` [scripts/03_glove_build_counts.py:54-77]():

| Binary | Purpose | Input | Output |
|--------|---------|-------|--------|
| `vocab_count` | Generate vocabulary with frequency counts | `.s2v` files | `vocab.txt` |
| `cooccur` | Build co-occurrence matrix | `.s2v` files + `vocab.txt` | `cooccurrence.bin` |
| `shuffle` | Randomize co-occurrence data | `cooccurrence.bin` | `cooccurrence.shuf.bin` |

Key parameters include:
- `--min-count`: Minimum frequency threshold for vocabulary inclusion (default: 5) [scripts/03_glove_build_counts.py:13-13]()
- `--memory`: Soft limit for memory consumption in GB (default: 4.0) [scripts/03_glove_build_counts.py:14-14]()
- `--window-size`: Context window size for co-occurrence counting (default: 15) [scripts/03_glove_build_counts.py:15-15]()

Sources: [scripts/03_glove_build_counts.py:44-80]()

### Step 2: Training Vectors

The `04_glove_train_vectors.py` script uses the shuffled co-occurrence data to train vector representations by calling the `glove` binary [scripts/04_glove_train_vectors.py:43-50]().

```mermaid
flowchart LR
    A["cooccurrence.shuf.bin"] --> B["glove binary"]
    C["vocab.txt"] --> B
    B --> D["vectors_glove_128dim.txt"]
    
    subgraph "04_glove_train_vectors.py: main()"
    E["n_threads: 8"]
    F["n_iter: 15"]
    G["vector_size: 128"]
    end
    
    E & F & G --> B
```

**GloVe Vector Training Process**

The training process involves a single call to the GloVe binary with the following key parameters:

- `--n-threads`: Number of parallel threads (default: 8) [scripts/04_glove_train_vectors.py:14-14]()
- `--n-iter`: Training iterations (default: 15) [scripts/04_glove_train_vectors.py:15-15]()
- `--x-max`: Cutoff parameter for weighting function (default: 10) [scripts/04_glove_train_vectors.py:16-16]()
- `--vector-size`: Vector dimensionality (default: 128) [scripts/04_glove_train_vectors.py:17-17]()

Sources: [scripts/04_glove_train_vectors.py:41-53]()

## FastText-Based Training

FastText training provides a single-step alternative that trains vectors directly from preprocessed text data without explicit co-occurrence modeling. It uses the `fasttext` Python library [scripts/04_fasttext_train_vectors.py:5-5]().

```mermaid
flowchart TD
    subgraph "Python Script: 04_fasttext_train_vectors.py"
    A[".s2v files"] --> B["tmp_path.open('a')"]
    B --> C["s2v_input.tmp"]
    C --> D["fasttext.train_unsupervised()"]
    D --> E["fasttext_model"]
    E --> F["fasttext_model.get_word_vector()"]
    E --> G["fasttext_model.get_words()"]
    F --> H["vectors.txt"]
    G --> I["vocab.txt"]
    end
```

**FastText Training Process**

The `04_fasttext_train_vectors.py` script supports two modes:

### Training Mode
When provided with an `in_dir` containing `.s2v` files, the script:

1. Concatenates all `.s2v` files into a temporary file `s2v_input.tmp` [scripts/04_fasttext_train_vectors.py:65-75]().
2. Trains a FastText model using `fasttext.train_unsupervised()` [scripts/04_fasttext_train_vectors.py:76-85]().
3. Extracts word vectors and vocabulary from the trained model [scripts/04_fasttext_train_vectors.py:102-131]().
4. Optionally saves the FastText model as a `.bin` file using `fasttext_model.save_model()` [scripts/04_fasttext_train_vectors.py:91-95]().

### Loading Mode
When provided with a `fasttext_filepath` (a `.bin` file), the script:

1. Loads the existing model using `fasttext.load_model()` [scripts/04_fasttext_train_vectors.py:57-57]().
2. Extracts vectors and vocabulary without retraining.

Key training parameters include:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--n-threads` | Parallel processing threads | 10 [scripts/04_fasttext_train_vectors.py:16-16]() |
| `--min-count` | Minimum word frequency | 50 [scripts/04_fasttext_train_vectors.py:17-17]() |
| `--vector-size` | Vector dimensionality | 300 [scripts/04_fasttext_train_vectors.py:18-18]() |
| `--epoch` | Training epochs | 5 [scripts/04_fasttext_train_vectors.py:19-19]() |

The script uses FastText with `minn=0` and `maxn=0` to disable subword information [scripts/04_fasttext_train_vectors.py:81-82](), focusing on word-level representations suitable for sense2vec.

Sources: [scripts/04_fasttext_train_vectors.py:76-131]()

## Output Format and Integration

Both training approaches produce standardized output files that interface with the export stage:

### Vector File Format
The `vectors.txt` file follows the word2vec text format. For FastText, the first line contains the total word count and dimension [scripts/04_fasttext_train_vectors.py:115-117](), followed by space-separated word and vector components [scripts/04_fasttext_train_vectors.py:119-125]().

### Vocabulary File Format
The `vocab.txt` file contains frequency information. In FastText training, it is written as `word frequency word` [scripts/04_fasttext_train_vectors.py:103-105]().

### Processing Pipeline Integration

The vector training stage integrates with the broader pipeline as follows:

```mermaid
flowchart LR
    A["02_preprocess.py"] --> B[".s2v files"]
    B --> C["Vector Training<br/>(GloVe or FastText)"]
    C --> D["vectors.txt + vocab.txt"]
    D --> E["05_export.py"]
    E --> F["Sense2Vec Model"]
```

**Pipeline Integration Flow**

The output files are consumed by `05_export.py`, which reads the vector and vocabulary files to create a deployable `Sense2Vec` instance.

Sources: [scripts/03_glove_build_counts.py:1-85](), [scripts/04_fasttext_train_vectors.py:1-136](), [scripts/04_glove_train_vectors.py:1-58]()

## Configuration and Performance Considerations

### Memory Usage
- **GloVe**: Memory usage is primarily controlled by the `--memory` parameter during co-occurrence building [scripts/03_glove_build_counts.py:14-14]().
- **FastText**: Memory usage scales with vocabulary size and vector dimensions, though it utilizes a temporary file on disk for concatenation to handle large inputs [scripts/04_fasttext_train_vectors.py:71-75]().

### Training Time
- **GloVe**: A multi-stage process that can be tuned via iterations (`--n-iter`) [scripts/04_glove_train_vectors.py:15-15]().
- **FastText**: Tuned via epochs (`--epoch`) [scripts/04_fasttext_train_vectors.py:19-19]().

Both approaches support multi-threading (`--n-threads`) for improved performance on multi-core systems [scripts/04_fasttext_train_vectors.py:16-16](), [scripts/04_glove_train_vectors.py:14-14]().

Sources: [scripts/03_glove_build_counts.py:13-17](), [scripts/04_fasttext_train_vectors.py:16-22](), [scripts/04_glove_train_vectors.py:14-18]()

---

# Page: Model Export

# Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/05_export.py](scripts/05_export.py)

</details>



## Purpose and Scope

The Model Export step converts trained word vectors and vocabulary files into deployable sense2vec models. This is step 5 in the training pipeline, which takes text-based vectors (from GloVe or FastText training) and creates optimized `Sense2Vec` objects that can be loaded and used for semantic similarity operations.

For information about vector training that precedes this step, see [Vector Training](3.2). For performance optimization that follows this step, see [Performance Optimization](3.4).

## Export Process Overview

The export process transforms raw vector data into structured sense2vec models through filtering, validation, and object creation. The main entry point is the `05_export.py` script which orchestrates the entire export workflow.

### Export Data Flow

```mermaid
flowchart TD
    VectorsTxt["vectors.txt<br/>Text-based vectors"] --> ReadVectors["_get_shape()<br/>Read vector dimensions"]
    VocabTxt["vocab.txt<br/>Word frequencies"] --> ReadVocab["read_vocab()<br/>Parse frequencies"]
    
    ReadVectors --> ParseVectors["Parse vector data<br/>Extract keys & vectors"]
    ReadVocab --> ParseVectors
    
    ParseVectors --> FilterMinority["get_minority_keys()<br/>Filter low-frequency senses"]
    ParseVectors --> FilterRedundant["get_redundant_keys()<br/>Filter similar vectors"]
    
    FilterMinority --> CreateModel["Sense2Vec()<br/>Initialize model"]
    FilterRedundant --> CreateModel
    
    CreateModel --> AddVectors["s2v.add()<br/>Add filtered vectors"]
    AddVectors --> SetFreqs["s2v.set_freq()<br/>Set frequencies"]
    SetFreqs --> SaveModel["s2v.to_disk()<br/>Save deployable model"]
    
    SaveModel --> DeployableModel["sense2vec model<br/>Ready for use"]
```

Sources: [scripts/05_export.py:1-149]()

## Input Requirements

The export process requires two primary input files generated by the vector training stage:

### Vector File Format

The script accepts text-based vector files in either word2vec/FastText format (with header) or GloVe format (without header). The `_get_shape()` function automatically detects the format by checking the length of the first line split by whitespace:

| Format | Header | Structure | Implementation |
|--------|--------|-----------|----------------|
| word2vec/FastText | Yes | `<n_vectors> <vector_size>` | [scripts/05_export.py:76-78]() |
| GloVe | No | Direct vector entries | [scripts/05_export.py:79-84]() |

### Vocabulary File Structure

The vocabulary file contains word frequencies. The `read_vocab()` function handles both standard and FastText-specific vocabulary formats (where entries might end with " word") by parsing the last whitespace-separated value as the frequency:

```
<key> <frequency> [word]
```

Sources: [scripts/05_export.py:72-98]()

## Filtering Mechanisms

The export process applies two filtering strategies to optimize the final model by removing low-quality or redundant vectors.

### Frequency-Based Filtering

The `get_minority_keys()` function removes senses that are significantly less frequent than the dominant sense for the same word. It groups keys by `term.lower()` and compares the frequency of secondary senses against the most frequent one using the `min_freq_ratio`.

```mermaid
flowchart TD
    AllKeys["All sense keys from read_vocab()"] --> GroupByWord["Group by base word<br/>term.lower()"]
    GroupByWord --> CheckMultipleSenses{"len(values) >= 2?"}
    
    CheckMultipleSenses -->|Yes| SortByFreq["Sort by frequency descending"]
    CheckMultipleSenses -->|No| Keep["Keep all senses"]
    
    SortByFreq --> CalcRatio["ratio = freq2 / freq1"]
    CalcRatio --> CheckThreshold{"ratio < min_freq_ratio?"}
    
    CheckThreshold -->|Yes| Discard["discarded.append(key2)"]
    CheckThreshold -->|No| Keep
    
    Discard --> FilteredKeys["discarded set"]
    Keep --> FilteredKeys
```

Sources: [scripts/05_export.py:101-120]()

### Similarity-Based Filtering

The `get_redundant_keys()` function removes vectors that are too similar to more frequent vectors of related words. It specifically looks at the last part of a multi-word key (e.g., the head of a noun phrase) to identify potential redundancies.

```mermaid
flowchart TD
    VectorPairs["Vector pairs from by_word"] --> CalcSimilarity["cosine_similarity(vector1, vector2)"]
    CalcSimilarity --> CheckDistance{"sim >= (1 - min_distance)?"}
    
    CheckDistance -->|Yes| DiscardLessFreq["too_similar.append(key2)"]
    CheckDistance -->|No| KeepBoth["Keep both vectors"]
    
    DiscardLessFreq --> FilteredSet["too_similar set"]
    KeepBoth --> FilteredSet
```

Sources: [scripts/05_export.py:123-145]()

## Model Creation and Serialization

After filtering, the export process creates the final `Sense2Vec` object and populates it with the validated data.

### Sense2Vec Object Construction

```mermaid
flowchart TD
    FilteredData["Filtered vectors<br/>& frequencies"] --> InitModel["Sense2Vec(shape=(n_vectors, vector_size), senses=list(all_senses))"]
    
    InitModel --> AddLoop["For key, vector in vectors.items()"]
    AddLoop --> FilterCheck{"key not in discarded?"}
    FilterCheck -->|Yes| AddVector["s2v.add(key, vector)"]
    AddVector --> SetFreq["s2v.set_freq(key, vocab[key])"]
    
    SetFreq --> CheckMore{"More vectors?"}
    FilterCheck -->|No| CheckMore
    CheckMore -->|Yes| AddLoop
    CheckMore -->|No| CompleteModel["Complete Sense2Vec object"]
    
    CompleteModel --> Serialize["s2v.to_disk(output_path)"]
    Serialize --> DeployableModel["Deployable model directory"]
```

The process extracts all unique senses from the vector keys to initialize the `Sense2Vec` instance. Each non-discarded vector is added via `s2v.add()`, and its frequency is set via `s2v.set_freq()`.

Sources: [scripts/05_export.py:61-69]()

## Configuration Parameters

The `main()` function in `05_export.py` uses `typer` to define the following CLI arguments and options:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `in_file` | Argument | Required | Path to text-based vectors file |
| `vocab_file` | Argument | Required | Path to vocabulary file with frequencies |
| `out_dir` | Argument | Required | Output directory for sense2vec model |
| `min_freq_ratio` | Option | 0.0 | Threshold for discarding minority senses (`-r`) |
| `min_distance` | Option | 0.0 | Similarity threshold for redundant vectors (`-s`) |

### Usage Example

```bash
python 05_export.py vectors.txt vocab.txt ./output_model \
    --min-freq-ratio 0.1 \
    --min-distance 0.05
```

This command would:
- Filter out senses with less than 10% frequency of the dominant sense for that word.
- Remove vectors with cosine similarity above 0.95 (1 - 0.05).
- Save the resulting model to `./output_model/`.

Sources: [scripts/05_export.py:11-25]()

## Integration with Training Pipeline

The export step serves as the critical bridge between vector training and deployment, accepting outputs from either GloVe or FastText training workflows:

### Pipeline Integration

```mermaid
flowchart LR
    GloVe["04_glove_train_vectors.py<br/>vectors.txt"] --> Export["05_export.py<br/>Model Export"]
    FastText["04_fasttext_train_vectors.py<br/>vectors.txt + vocab.txt"] --> Export
    
    Export --> Model["Sense2Vec model directory"]
    Model --> Cache["06_precompute_cache.py<br/>Performance optimization"]
    Model --> Usage["Sense2Vec.from_disk()"]
```

The export process ensures that regardless of the vector training method used, the output is a standardized `Sense2Vec` model that can be loaded and used consistently across different applications.

Sources: [scripts/05_export.py:20-25]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/06_precompute_cache.py](scripts/06_precompute_cache.py)

</details>



This document covers the performance optimization system for sense2vec models, specifically the precomputation of similarity caches to accelerate `most_similar` queries in production environments. This optimization is the final step in the model training pipeline and is optional but highly recommended for production deployments.

For information about the preceding model export step, see [Model Export](3.3). For details about integrating optimized models into applications, see [spaCy Integration](4.1).

## Overview

The performance optimization system precomputes nearest-neighbor relationships for all vectors in a sense2vec model, dramatically reducing query time for similarity searches. Instead of computing similarities on-demand, the system creates a cache containing pre-calculated neighbor indices and similarity scores.

### System Data Flow: From Vectors to Cache

The following diagram illustrates how the `06_precompute_cache.py` script transforms raw vector data into an optimized cache structure.

```mermaid
flowchart TD
    ExportedModel["Exported sense2vec Model<br/>(from 05_export.py)"] --> CacheScript["06_precompute_cache.py<br/>main()"]
    CacheScript --> VectorLoad["Load vectors file<br/>numpy/cupy arrays"]
    VectorLoad --> Normalize["Normalize vectors<br/>Unit norm calculation"]
    Normalize --> BatchProcess["Batch Processing<br/>Compute similarities"]
    BatchProcess --> CacheFile["cache file<br/>msgpack format"]
    CacheFile --> OptimizedModel["Optimized Sense2Vec<br/>Fast similarity queries"]
    
    subgraph "Configuration Options (Typer)"
        BatchSize["batch_size<br/>Memory management"]
        Neighbors["n_neighbors<br/>Cache depth"]
        Cutoff["cutoff<br/>Frequency filtering"]
        GPUId["gpu_id<br/>CPU/GPU selection"]
    end
    
    BatchSize --> BatchProcess
    Neighbors --> BatchProcess
    Cutoff --> BatchProcess
    GPUId --> VectorLoad
```

**Sources:** [scripts/06_precompute_cache.py:1-147]()

## Cache Precomputation Process

The cache precomputation follows a multi-stage process that handles large vector spaces efficiently through batching and memory management.

### Vector Loading and Normalization

The system loads vectors from the exported model directory and normalizes them to unit norm for cosine similarity calculations. This ensures that the dot product calculated during batch processing is equivalent to cosine similarity.

```mermaid
flowchart LR
    VectorsDir["vectors_dir/<br/>sense2vec directory"] --> VectorsFile["vectors file<br/>numpy array"]
    VectorsFile --> LoadVectors["xp.load()<br/>CPU/GPU arrays"]
    LoadVectors --> CalcNorms["xp.linalg.norm()<br/>Vector magnitudes"]
    CalcNorms --> Normalize["vectors /= norms<br/>Unit normalization"]
    Normalize --> NormStats["mean/variance<br/>Validation metrics"]
```

The normalization process includes validation metrics to ensure proper vector loading and prevents division by zero for null vectors by setting zero-norms to 1.

**Sources:** [scripts/06_precompute_cache.py:41-59]()

### Batch Similarity Computation

The core computation processes vectors in configurable batches to manage memory usage while computing similarity matrices. The `cutoff` parameter is critical here; it restricts the "search space" for neighbors to the top-N most frequent rows, while still computing neighbors for all rows in the `start` to `end` range.

| Parameter | Purpose | Default | Impact |
|-----------|---------|---------|---------|
| `batch_size` | Vectors processed per iteration | 1024 | Memory usage vs. processing speed |
| `n_neighbors` | Cached neighbors per vector | 100 | Cache size vs. query coverage |
| `cutoff` | Limit neighbors to top-N rows | 0 (all) | Quality vs. computation time |
| `start`/`end` | Vector range for processing | 0/None | Partial processing support |

The algorithm iterates through the vector space, computing a dot product between the current batch and the `subset` defined by the `cutoff`.

```mermaid
flowchart TD
    StartBatch["for i in range(start, end, batch_size)"] --> LoadBatch["batch = vectors[i:i+size]<br/>Current batch vectors"]
    LoadBatch --> ComputeSims["sims = xp.dot(batch, subset.T)<br/>Similarity matrix"]
    ComputeSims --> MaskSelf["sims[j, i+j] = -inf<br/>Remove self-similarities"]
    MaskSelf --> SortSims["ranks = xp.argsort(sims, axis=1)<br/>Sort by similarity"]
    SortSims --> SelectTop["batch_rows = ranks[:, -n:]<br/>Top N neighbors"]
    SelectTop --> ExtractScores["batch_scores = take_along_axis()<br/>Corresponding scores"]
    ExtractScores --> StoreBatch["best_rows[i:i+size] = batch_rows<br/>Cache batch results"]
    StoreBatch --> NextBatch["Next batch iteration"]
```

**Sources:** [scripts/06_precompute_cache.py:61-82]()

## GPU Acceleration Support

The script leverages `cupy` for GPU acceleration. If a `gpu_id` is provided, the script switches its array provider `xp` from `numpy` to `cupy`.

```mermaid
flowchart LR
    GPUIDAParam["gpu_id parameter"] --> CheckGPU{"gpu_id == -1"}
    CheckGPU -->|Yes| UseNumpy["xp = numpy<br/>CPU computation"]
    CheckGPU -->|No| UseCupy["xp = cupy<br/>GPU computation"]
    UseCupy --> SetDevice["device.use()<br/>GPU selection"]
    UseCupy --> AddMissing["xp.take_along_axis<br/>Custom implementation"]
    
    UseNumpy --> CommonOps["Unified xp interface<br/>dot, argsort, linalg.norm"]
    SetDevice --> CommonOps
    AddMissing --> CommonOps
```

Because older versions of `cupy` lacked `take_along_axis`, the script provides a custom implementation to ensure compatibility when extracting scores from the similarity matrix on the GPU.

**Sources:** [scripts/06_precompute_cache.py:31-40](), [scripts/06_precompute_cache.py:102-142]()

## Cache File Format and Usage

The precomputed cache is stored as a `msgpack` file named `cache` within the model directory. The `Sense2Vec` class checks for this file during initialization to determine if it can use optimized lookups.

| Field | Type | Purpose | Precision |
|-------|------|---------|-----------|
| `indices` | `int32` array | Neighbor vector indices | Full precision |
| `scores` | `float16` array | Similarity scores | Half precision |
| `start` | `int` | Processing range start | Metadata |
| `end` | `int` | Processing range end | Metadata |
| `cutoff` | `int` | Frequency cutoff used | Metadata |

The use of `float16` for scores provides substantial space savings (50% reduction compared to `float32`) with negligible impact on the ranking of similar terms.

```mermaid
flowchart TD
    CacheData["Cache Dictionary"] --> Indices["indices: best_rows<br/>Shape: (n_vectors, n_neighbors)"]
    CacheData --> Scores["scores: batch_scores<br/>float16 precision"]
    CacheData --> Metadata["start/end/cutoff<br/>Processing parameters"]
    
    Indices --> SaveCache["srsly.write_msgpack()<br/>vectors_dir/cache"]
    Scores --> SaveCache
    Metadata --> SaveCache
```

**Sources:** [scripts/06_precompute_cache.py:88-98]()

## Memory and Performance Considerations

The cache precomputation process requires careful memory management due to the large matrix operations involved.

### Memory Usage Patterns
- **Vector Storage**: Primary vectors are loaded entirely into memory (CPU or GPU memory).
- **Similarity Matrix**: The intermediate `sims` matrix has dimensions of `batch_size` × `cutoff`. For a `batch_size` of 1024 and a `cutoff` of 200,000, this matrix contains ~204 million floats.
- **Results Storage**: The `best_rows` and `scores` arrays grow to the size of the total vocabulary multiplied by `n_neighbors`.

### Optimization Strategies
1. **Batching**: The `batch_size` parameter [scripts/06_precompute_cache.py:16]() allows users to tune memory consumption against overhead.
2. **Frequency Cutoff**: By setting a `cutoff` [scripts/06_precompute_cache.py:17](), the search space for neighbors is limited to the most frequent (and usually highest quality) vectors, significantly speeding up the `xp.dot` operation.
3. **Sorting vs. Partitioning**: While `argpartition` is theoretically faster for finding the top-N elements, the script uses `argsort` [scripts/06_precompute_cache.py:76]() for better readability and more reliable behavior across different versions of `numpy` and `cupy`.

**Sources:** [scripts/06_precompute_cache.py:11-30](), [scripts/06_precompute_cache.py:65-82]()

---

# Page: Integration and Usage

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)

</details>



This document covers the various ways to integrate sense2vec with external tools and frameworks for NLP workflows. It provides an overview of integration patterns, configuration mechanisms, and deployment strategies for using sense2vec in different contexts.

For specific details on spaCy pipeline integration, see [spaCy Integration](#4.1). For Prodigy annotation workflows, see [Prodigy Integration](#4.2).

## Integration Architecture Overview

The sense2vec system provides multiple integration points through well-defined interfaces and entry points, enabling seamless integration with various NLP tools and frameworks.

```mermaid
graph TB
    subgraph "Core sense2vec System"
        S2V["Sense2Vec"]
        S2VComp["Sense2VecComponent"]
        Registry["registry"]
    end
    
    subgraph "Integration Entry Points"
        SpacyFactory["spacy_factories<br/>sense2vec"]
        ProdigyRecipes["prodigy_recipes<br/>teach, eval, to-patterns"]
    end
    
    subgraph "External Framework Integration"
        SpacyPipeline["spaCy Language Pipeline"]
        ProdigyUI["Prodigy Annotation Interface"]
        StreamlitApp["Streamlit Demo App"]
        CustomApps["Custom Applications"]
    end
    
    subgraph "Configuration & Setup"
        SetupCfg["setup.cfg<br/>Entry Points"]
        InitConfig["initialize.components"]
        DiskSerialization["to_disk/from_disk"]
    end
    
    %% Entry point connections
    SetupCfg --> SpacyFactory
    SetupCfg --> ProdigyRecipes
    
    %% Core component relationships
    SpacyFactory --> S2VComp
    S2VComp --> S2V
    S2V --> Registry
    
    %% Integration pathways
    SpacyFactory --> SpacyPipeline
    ProdigyRecipes --> ProdigyUI
    S2V --> StreamlitApp
    S2V --> CustomApps
    
    %% Configuration flow
    InitConfig --> S2VComp
    DiskSerialization --> S2V
    DiskSerialization --> S2VComp
```

Sources: [setup.cfg:40-48](), [README.md:142-157](), [README.md:749-767]()

## Core Integration Patterns

sense2vec supports three primary integration patterns, each optimized for different use cases and workflows.

### Standalone Usage Pattern

The `Sense2Vec` class can be used directly for vector operations and similarity queries without external framework dependencies.

```mermaid
graph LR
    App["Application Code"]
    S2V["Sense2Vec"]
    VectorOps["Vector Operations<br/>similarity, most_similar"]
    DiskStorage["Disk Storage<br/>from_disk, to_disk"]
    
    App --> S2V
    S2V --> VectorOps
    S2V --> DiskStorage
```

This pattern is used when applications need direct access to vector operations without spaCy's linguistic processing pipeline.

Sources: [README.md:44-58](), [README.md:226-240]()

### Pipeline Component Pattern

The `Sense2VecComponent` integrates with spaCy's processing pipeline through the factory system, enabling automatic phrase detection and vector assignment.

```mermaid
graph TB
    NLP["nlp = spacy.load()"]
    Factory["make_sense2vec"]
    Component["Sense2VecComponent"]
    Pipeline["Processing Pipeline"]
    Extensions["Token/Span Extensions<br/>_.s2v_vec, _.s2v_most_similar"]
    
    NLP --> Factory
    Factory --> Component
    Component --> Pipeline
    Pipeline --> Extensions
```

The component factory is registered via entry points and can be added to any spaCy pipeline using `nlp.add_pipe("sense2vec")`.

Sources: [setup.cfg:41-42](), [README.md:140-157](), [README.md:564-599]()

### Recipe Integration Pattern

Prodigy recipes provide pre-built annotation interfaces that leverage sense2vec for various NLP tasks.

```mermaid
graph TB
    CLI["prodigy command"]
    Recipes["Recipe Functions<br/>teach, eval, to_patterns"]
    S2V["Sense2Vec"]
    UI["Prodigy Web Interface"]
    
    CLI --> Recipes
    Recipes --> S2V
    Recipes --> UI
```

Each recipe is registered as an entry point and provides a complete annotation workflow.

Sources: [setup.cfg:43-48](), [README.md:749-933]()

## Integration Mechanisms

### Entry Point Registration

The package registers its integration points through setuptools entry points defined in `setup.cfg`.

| Entry Point Type | Name | Target Function |
|------------------|------|----------------|
| `spacy_factories` | `sense2vec` | `sense2vec:component.make_sense2vec` |
| `prodigy_recipes` | `sense2vec.teach` | `sense2vec:prodigy_recipes.teach` |
| `prodigy_recipes` | `sense2vec.eval` | `sense2vec:prodigy_recipes.evaluate` |
| `prodigy_recipes` | `sense2vec.eval-most-similar` | `sense2vec:prodigy_recipes.eval_most_similar` |
| `prodigy_recipes` | `sense2vec.eval-ab` | `sense2vec:prodigy_recipes.eval_ab` |

Sources: [setup.cfg:40-48]()

### Component Factory System

The `make_sense2vec` factory function creates and configures `Sense2VecComponent` instances within spaCy pipelines.

```mermaid
graph LR
    SpacyConfig["spaCy Config"]
    Factory["make_sense2vec"]
    Component["Sense2VecComponent"]
    Vocab["Shared Vocab"]
    
    SpacyConfig --> Factory
    Vocab --> Factory
    Factory --> Component
```

The factory supports configuration parameters for customizing component behavior, including shape, merge_phrases, and lemmatize options.

Sources: [README.md:568-583](), [README.md:585-599]()

### Extension Attribute System

The component registers custom attributes on spaCy's `Token`, `Span`, and `Doc` objects through the extension system.

| Object Type | Attribute | Type | Description |
|-------------|-----------|------|-------------|
| `Doc` | `s2v_phrases` | property | All sense2vec-compatible phrases |
| `Token/Span` | `in_s2v` | property | Whether key exists in vectors |
| `Token/Span` | `s2v_key` | property | The sense2vec key |
| `Token/Span` | `s2v_vec` | property | Vector for the key |
| `Token/Span` | `s2v_freq` | property | Frequency of the key |
| `Token/Span` | `s2v_most_similar` | method | Get n most similar terms |
| `Token/Span` | `s2v_similarity` | method | Similarity to another object |

Sources: [README.md:182-202]()

## Configuration and Deployment

### Training Pipeline Integration

The component can be included in trained spaCy pipelines through configuration in the `[initialize]` block.

```mermaid
graph TB
    TrainingConfig["Training Config<br/>[initialize.components]"]
    DataPath["data_path parameter"]
    InitBlock["Component Initialization"]
    TrainedPipeline["Trained Pipeline<br/>with sense2vec"]
    
    TrainingConfig --> DataPath
    DataPath --> InitBlock
    InitBlock --> TrainedPipeline
```

This allows sense2vec to be packaged with trained models for distribution.

Sources: [README.md:212-224]()

### Serialization Integration

Both `Sense2Vec` and `Sense2VecComponent` support spaCy's serialization protocols for disk and bytes operations.

```mermaid
graph LR
    Component["Sense2VecComponent"]
    Serialization["Serialization Methods<br/>to_disk, from_disk<br/>to_bytes, from_bytes"]
    Storage["Persistent Storage"]
    
    Component --> Serialization
    Serialization --> Storage
```

This enables seamless integration with spaCy's model packaging and deployment workflows.

Sources: [README.md:617-652]()

## Integration Workflow Patterns

### Development Workflow

```mermaid
flowchart TD
    Install["pip install sense2vec"]
    LoadModel["Load/Train sense2vec Model"]
    Choose{Integration Type}
    
    Choose -->|Standalone| Standalone["Direct Sense2Vec Usage"]
    Choose -->|spaCy Pipeline| Pipeline["Add to spaCy Pipeline"]
    Choose -->|Prodigy| Recipes["Use Prodigy Recipes"]
    
    Standalone --> StandaloneOps["Vector Operations<br/>similarity queries"]
    Pipeline --> PipelineOps["Document Processing<br/>with s2v extensions"]
    Recipes --> RecipeOps["Annotation Workflows<br/>terminology building"]
    
    StandaloneOps --> Deploy["Deploy Application"]
    PipelineOps --> Deploy
    RecipeOps --> Deploy
```

### Production Deployment

```mermaid
graph TB
    subgraph "Development Environment"
        DevCode["Application Code"]
        DevModel["sense2vec Model"]
    end
    
    subgraph "Packaging"
        Package["Package Application"]
        ModelData["Model Data Files"]
    end
    
    subgraph "Production Environment"
        ProdApp["Production Application"]
        LoadModel["from_disk() Loading"]
        Runtime["Runtime Operations"]
    end
    
    DevCode --> Package
    DevModel --> ModelData
    Package --> ProdApp
    ModelData --> LoadModel
    ProdApp --> LoadModel
    LoadModel --> Runtime
```

The deployment pattern supports both bundled model distribution and separate model loading for different deployment scenarios.

Sources: [README.md:105-136](), [README.md:534-560]()

---

# Page: spaCy Integration

# spaCy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/streamlit_sense2vec.py](scripts/streamlit_sense2vec.py)
- [sense2vec/component.py](sense2vec/component.py)
- [setup.cfg](setup.cfg)

</details>



This document covers how `sense2vec` integrates with spaCy as a pipeline component, enabling seamless access to contextual word vectors within spaCy's NLP processing pipeline. The integration leverages spaCy's extension attribute system and component factory architecture.

## Component Registration and Factory

The `sense2vec` spaCy integration is implemented through a factory function that registers the component with spaCy's pipeline system. This is enabled via the `spacy_factories` entry point in `setup.cfg`.

### Code Entity Space: Factory and Registry

The following diagram maps the entry point configuration to the internal Python classes and functions.

```mermaid
graph TD
    Entry["setup.cfg [41-42]<br/>'spacy_factories'"] -- "refers to" --> Factory["sense2vec/component.py [36-50]<br/>make_sense2vec()"]
    Factory -- "instantiates" --> S2VComp["sense2vec/component.py [53]<br/>Sense2VecComponent"]
    S2VComp -- "wraps" --> S2VCore["sense2vec/sense2vec.py [19]<br/>Sense2Vec"]
    
    subgraph "Configuration Flow"
        Cfg["Config Dict"] -- "passed to" --> Factory
        Factory -- "sets" --> S2VComp_init["__init__"]
        S2VComp_init -- "configures" --> S2V_cfg["Sense2Vec.cfg"]
    end
```

The `make_sense2vec` factory function creates and configures a `Sense2VecComponent` instance. The component is registered with spaCy using the `@Language.factory` decorator [sense2vec/component.py:14-35](), which specifies the linguistic features it requires (like POS tags and entities) and the attributes it assigns to the `Doc`, `Token`, and `Span` objects.

**Sources:** [setup.cfg:40-42](), [sense2vec/component.py:14-50](), [sense2vec/component.py:53-85]()

## Pipeline Execution and Phrase Merging

The `Sense2VecComponent` integrates into spaCy's processing pipeline as a standard component. It requires linguistic annotations (POS, DEP, NER) to be available to generate accurate sense keys.

### Natural Language Space to Code Entity Space

This diagram shows how natural language text flows through the spaCy pipeline into the `Sense2VecComponent` logic.

```mermaid
graph LR
    subgraph "spaCy Pipeline [component.py:16-34]"
        Input["'Apple Inc. is a company'"] --> NLP["nlp(doc)"]
        NLP --> S2VComp["Sense2VecComponent.__call__() [97-112]"]
    end

    subgraph "Internal Logic"
        S2VComp -- "if merge_phrases=True" --> Merger["registry.merge_phrases [109-111]"]
        Merger -- "produces" --> MergedDoc["'Apple Inc.' (Single Token)"]
        S2VComp -- "sets" --> DocS2V["doc._._s2v [107]"]
    end

    subgraph "Key Generation [component.py:165-180]"
        MergedDoc --> S2VKey["s2v_key()"]
        S2VKey -- "uses" --> RegistryKey["registry.make_spacy_key"]
        RegistryKey -- "outputs" --> FinalKey["'Apple_Inc.|ORG'"]
    end
```

The component's `__call__` method processes each document. If `merge_phrases` is enabled, it retrieves the merging function from the registry and applies it to the `Doc` [sense2vec/component.py:108-111](). On the first run, the component initializes extension attributes via `init_component()` [sense2vec/component.py:114-130]().

**Sources:** [sense2vec/component.py:16-34](), [sense2vec/component.py:97-112](), [sense2vec/component.py:165-180]()

## Extension Attributes

The component extends spaCy's core objects with custom attributes, providing direct access to vector operations and contextual information.

### Attribute Summary

| Attribute | Object | Type | Description |
|-----------|--------|------|-------------|
| `doc._._s2v` | `Doc` | `Sense2Vec` | Reference to the underlying `Sense2Vec` object [sense2vec/component.py:120](). |
| `doc._.s2v_phrases` | `Doc` | `List[Span]` | Extracted phrases (entities and noun chunks) [sense2vec/component.py:131-139](). |
| `_.in_s2v` | `Token/Span` | `bool` | Whether the object's key exists in the vector table [sense2vec/component.py:141-147](). |
| `_.s2v_key` | `Token/Span` | `str` | The generated sense2vec key (e.g., "duck\|NOUN") [sense2vec/component.py:165-180](). |
| `_.s2v_vec` | `Token/Span` | `ndarray` | The vector representation [sense2vec/component.py:149-155](). |
| `_.s2v_freq` | `Token/Span` | `int` | The frequency count of the key [sense2vec/component.py:157-163](). |
| `_.s2v_other_senses`| `Token/Span` | `List[str]` | Other available senses for the same text [sense2vec/component.py:210-217](). |
| `_.s2v_similarity` | `Token/Span` | `method` | Method to calculate similarity to another object [sense2vec/component.py:182-194](). |
| `_.s2v_most_similar`| `Token/Span` | `method` | Method to find the N most similar entries [sense2vec/component.py:196-208](). |

**Sources:** [sense2vec/component.py:114-130](), [sense2vec/component.py:141-217]()

## Configuration and Registry

The component is highly configurable through the `overrides` dictionary, which maps specific tasks to functions registered in `sense2vec.util.registry`.

*   **`make_spacy_key`**: Logic for converting a spaCy `Token` or `Span` into a string key [sense2vec/component.py:172-173]().
*   **`get_phrases`**: Logic for identifying multi-word phrases in a `Doc` [sense2vec/component.py:138-139]().
*   **`merge_phrases`**: Logic for merging identified phrases into single tokens [sense2vec/component.py:109-110]().
*   **`lemmatize`**: If `True`, the component first attempts to look up the lemmatized version of a word in the vectors [sense2vec/component.py:174-178]().

**Sources:** [sense2vec/component.py:54-85](), [sense2vec/component.py:131-139](), [sense2vec/component.py:172-180]()

## Serialization and Lifecycle

The component implements spaCy's serialization protocol, allowing it to be saved to and loaded from disk or bytes.

*   **`to_disk` / `from_disk`**: Handles saving the `Sense2Vec` model and configuration to a directory [sense2vec/component.py:246-267]().
*   **`initialize`**: A specialized method used by `nlp.initialize` to load data from a `data_path` during pipeline setup [sense2vec/component.py:219-232]().
*   **`to_bytes` / `from_bytes`**: Serializes the component to a byte string, excluding `strings` to prevent conflicts with spaCy's shared `Vocab` [sense2vec/component.py:234-244]().

**Sources:** [sense2vec/component.py:219-267]()

## Streamlit Visualizer

The package includes a Streamlit script (`scripts/streamlit_sense2vec.py`) for interactive exploration of the vectors.

*   **Loading**: It uses `Sense2Vec().from_disk(path)` to load vector models [scripts/streamlit_sense2vec.py:20-22]().
*   **Interaction**: Users can input a word and select a sense (or "auto" to use the best sense). The script calls `s2v.most_similar` to display results in a table [scripts/streamlit_sense2vec.py:50-75]().
*   **Execution**: It is run via `streamlit run scripts/streamlit_sense2vec.py /path/to/model`.

**Sources:** [scripts/streamlit_sense2vec.py:12-76]()

---

# Page: Prodigy Integration

# Prodigy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sense2vec/prodigy_recipes.py](sense2vec/prodigy_recipes.py)
- [setup.cfg](setup.cfg)

</details>



This page documents the integration between sense2vec and Prodigy, a commercial annotation tool. The integration provides five Prodigy recipes that enable interactive annotation workflows for terminology extraction, pattern generation, and model evaluation using sense2vec vectors.

For information about the core sense2vec system, see [Core Architecture](#2). For spaCy integration details, see [spaCy Integration](#4.1).

## Overview

The Prodigy integration consists of five recipes that are automatically registered as entry points when sense2vec is installed. These recipes leverage the core `Sense2Vec` class to provide interactive annotation workflows.

```mermaid
graph TB
    subgraph "Prodigy Recipe Entry Points"
        teach["sense2vec.teach<br/>Interactive terminology collection"]
        patterns["sense2vec.to-patterns<br/>Convert phrases to spaCy patterns"]
        eval["sense2vec.eval<br/>Model evaluation via similarity triples"]
        evalSim["sense2vec.eval-most-similar<br/>Evaluate most similar results"]
        evalAB["sense2vec.eval-ab<br/>A/B test two models"]
    end
    
    subgraph "Core Integration Components"
        s2vClass["Sense2Vec class<br/>Vector operations"]
        prodigyDB["Prodigy DB<br/>connect()"]
        spacyNLP["spaCy NLP<br/>Tokenization"]
    end
    
    subgraph "Data Flow"
        vectors["sense2vec vectors<br/>.s2v files"]
        datasets["Prodigy datasets<br/>Annotations"]
        patterns_out["spaCy patterns<br/>JSON output"]
    end
    
    teach --> s2vClass
    patterns --> spacyNLP
    eval --> s2vClass
    evalSim --> s2vClass
    evalAB --> s2vClass
    
    teach --> prodigyDB
    patterns --> prodigyDB
    eval --> prodigyDB
    evalSim --> prodigyDB
    evalAB --> prodigyDB
    
    s2vClass --> vectors
    prodigyDB --> datasets
    patterns --> patterns_out
```

Sources: [setup.cfg:40-48](), [sense2vec/prodigy_recipes.py:1-12]()

## Recipe Registration

All Prodigy recipes are registered as entry points in the package configuration, making them automatically available when sense2vec is installed.

| Recipe Name | Function | Purpose |
|-------------|----------|---------|
| `sense2vec.teach` | `teach()` | Interactive terminology collection |
| `sense2vec.to-patterns` | `to_patterns()` | Convert annotated phrases to patterns |
| `sense2vec.eval` | `evaluate()` | Evaluate models with similarity triples |
| `sense2vec.eval-most-similar` | `eval_most_similar()` | Review most similar entries |
| `sense2vec.eval-ab` | `eval_ab()` | A/B test two vector models |

Sources: [setup.cfg:43-48](), [sense2vec/prodigy_recipes.py:22-671]()

## Interactive Terminology Collection

### sense2vec.teach Recipe

The `sense2vec.teach` recipe bootstraps terminology lists by suggesting similar phrases based on seed terms. It uses the sense2vec model's `most_similar()` method to find related phrases and adjusts suggestions based on user feedback.

```mermaid
flowchart TD
    seeds["Seed terms<br/>Command line input"] --> getBestSense["s2v.get_best_sense()<br/>Find best sense key"]
    getBestSense --> acceptKeys["accept_keys list<br/>Accepted terminology"]
    
    acceptKeys --> mostSimilar["s2v.most_similar()<br/>Get similar phrases"]
    mostSimilar --> threshold["Threshold filter<br/>similarity > threshold"]
    threshold --> seen["Seen filter<br/>Avoid duplicates"]
    seen --> task["Prodigy task<br/>HTML + metadata"]
    
    task --> user["User annotation<br/>Accept/reject"]
    user --> update["update() callback<br/>Add to accept_keys"]
    update --> acceptKeys
    
    threshold --> lowerThreshold["Lower threshold<br/>threshold -= 0.1"]
    lowerThreshold --> mostSimilar
```

Key parameters:
- `threshold`: Similarity threshold (default 0.85). If no results are found, the threshold decays by 0.1 [sense2vec/prodigy_recipes.py:146-153]().
- `n_similar`: Number of similar items to retrieve (default 100) [sense2vec/prodigy_recipes.py:38]().
- `case_sensitive`: Whether to treat different cases as unique [sense2vec/prodigy_recipes.py:40]().
- `resume`: Continue from existing dataset [sense2vec/prodigy_recipes.py:41]().

Sources: [sense2vec/prodigy_recipes.py:22-163]()

## Pattern Generation

### sense2vec.to-patterns Recipe

The `to_patterns()` recipe converts annotated terminology datasets into spaCy-compatible token patterns that can be used with `EntityRuler` or similar components.

```mermaid
graph LR
    subgraph "Input Processing"
        dataset["Prodigy dataset<br/>Accepted phrases"]
        spacyModel["spaCy model<br/>Tokenization"]
    end
    
    subgraph "Pattern Generation"
        tokenize["nlp.make_doc()<br/>Tokenize phrases"]
        caseLogic{"case_sensitive<br/>flag"}
        textPattern["{'text': token.text}<br/>Exact match"]
        lowerPattern["{'lower': token.lower_}<br/>Case-insensitive"]
    end
    
    subgraph "Output"
        jsonl["JSONL patterns<br/>spaCy EntityRuler format"]
    end
    
    dataset --> tokenize
    spacyModel --> tokenize
    tokenize --> caseLogic
    caseLogic -->|True| textPattern
    caseLogic -->|False| lowerPattern
    textPattern --> jsonl
    lowerPattern --> jsonl
```

The recipe supports both exact text matching and case-insensitive matching based on the `case_sensitive` flag [sense2vec/prodigy_recipes.py:199-203]().

Sources: [sense2vec/prodigy_recipes.py:166-212]()

## Model Evaluation Recipes

### sense2vec.eval Recipe

The `evaluate()` recipe implements phrase similarity evaluation using triple comparisons. Users are asked to choose which of two phrases is more similar to a target phrase.

```mermaid
graph TB
    subgraph "Evaluation Strategy Selection"
        strategies["eval_strategies registry<br/>Pluggable evaluation methods"]
        random["random strategy<br/>Random phrase selection"]
        mostSim["most_similar strategy<br/>Use similarity rankings"]
        leastSim["most_least_similar strategy<br/>Contrasting similarities"]
    end
    
    subgraph "Task Generation"
        frequencies["s2v.frequencies<br/>Most frequent entries"]
        filterSenses["Filter by senses<br/>Include/exclude lists"]
        strategy["Strategy function<br/>Generate phrase triples"]
        confidence["Confidence score<br/>1.0 - (min/max similarity)"]
    end
    
    subgraph "Evaluation Output"
        choiceView["Choice view<br/>A vs B comparison"]
        agreement["Agreement calculation<br/>User vs model consensus"]
    end
    
    strategies --> random
    strategies --> mostSim
    strategies --> leastSim
    
    frequencies --> filterSenses
    filterSenses --> strategy
    strategy --> confidence
    confidence --> choiceView
    choiceView --> agreement
```

The recipe includes three evaluation strategies registered in the `eval_strategies` catalogue [sense2vec/prodigy_recipes.py:16]():
- `random`: Random phrase selection [sense2vec/prodigy_recipes.py:382-386]().
- `most_similar`: Uses similarity rankings [sense2vec/prodigy_recipes.py:389-397]().
- `most_least_similar`: Contrasts most and least similar phrases [sense2vec/prodigy_recipes.py:400-412]().

Sources: [sense2vec/prodigy_recipes.py:215-375](), [sense2vec/prodigy_recipes.py:378-412]()

### sense2vec.eval-most-similar Recipe

The `eval_most_similar()` recipe presents users with the most similar phrases for a given term, allowing them to unselect incorrect suggestions.

```mermaid
graph LR
    subgraph "Input Selection"
        freqEntries["s2v.frequencies<br/>Most frequent entries"]
        randomChoice["random.choice()<br/>Select evaluation term"]
        senseFilter["Sense filtering<br/>Include/exclude logic"]
    end
    
    subgraph "Similarity Generation"
        mostSimilar["s2v.most_similar()<br/>Get n_similar results"]
        preSelect["Pre-select all<br/>accept: [all_keys]"]
        taskGen["Task generation<br/>Multiple choice format"]
    end
    
    subgraph "Evaluation"
        userReview["User review<br/>Unselect incorrect items"]
        agreement["Agreement calculation<br/>accepted / total"]
    end
    
    freqEntries --> randomChoice
    randomChoice --> senseFilter
    senseFilter --> mostSimilar
    mostSimilar --> preSelect
    preSelect --> taskGen
    taskGen --> userReview
    userReview --> agreement
```

Sources: [sense2vec/prodigy_recipes.py:415-521]()

### sense2vec.eval-ab Recipe

The `eval_ab()` recipe performs A/B testing between two sense2vec models by comparing their most similar results for the same phrases.

```mermaid
graph TB
    subgraph "Model Loading"
        pathA["vectors_path_a<br/>First model"]
        pathB["vectors_path_b<br/>Second model"]
        s2vA["s2v_a = Sense2Vec()<br/>Model A instance"]
        s2vB["s2v_b = Sense2Vec()<br/>Model B instance"]
    end
    
    subgraph "Comparison Logic"
        keySelection["Random key selection<br/>From both models"]
        similarA["s2v_a.most_similar()<br/>Model A results"]
        similarB["s2v_b.most_similar()<br/>Model B results"]
        overlap["Intersection calculation<br/>Common results highlighted"]
    end
    
    subgraph "User Interface"
        randomize["random.shuffle(options)<br/>Blind A/B presentation"]
        choiceUI["Choice interface<br/>Select preferred results"]
        stats["Preference statistics<br/>Counter of A vs B choices"]
    end
    
    pathA --> s2vA
    pathB --> s2vB
    s2vA --> similarA
    s2vB --> similarB
    keySelection --> similarA
    keySelection --> similarB
    similarA --> overlap
    similarB --> overlap
    overlap --> randomize
    randomize --> choiceUI
    choiceUI --> stats
```

The interface highlights overlapping results in normal weight and unique results in bold [sense2vec/prodigy_recipes.py:646-651](), helping users focus on the differences between models.

Sources: [sense2vec/prodigy_recipes.py:524-671]()

## Configuration and Dependencies

The Prodigy integration requires the `prodigy` package and uses several key imports:

```python
import prodigy
from prodigy.components.db import connect
from prodigy.util import log, split_string, set_hashes
```

Key configuration constants:
- `EVAL_EXCLUDE_SENSES`: Default senses to exclude from evaluation such as `SYM`, `MONEY`, `PUNCT`, etc. [sense2vec/prodigy_recipes.py:17-18]().
- `eval_strategies`: Catalogue registry for evaluation strategies [sense2vec/prodigy_recipes.py:16]().

All recipes support common parameters:
- `dataset`: Target Prodigy dataset name.
- `vectors_path`: Path to sense2vec model.
- `batch_size`: Annotation batch size.

Sources: [sense2vec/prodigy_recipes.py:1-19](), [sense2vec/prodigy_recipes.py:16-18]()

---

# Page: Development and Setup

# Development and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the development environment setup, package configuration, and project structure for the sense2vec codebase. It provides essential information for developers contributing to the project, including dependency management, build configuration, and development tooling setup.

For detailed installation instructions for end users, see [Installation and Dependencies](#5.1). For information about the test suite and running tests, see [Testing Framework](#5.2). For understanding the codebase organization, see [Project Structure](#5.3).

## Development Environment Overview

The sense2vec project uses a standard Python package structure with `setuptools` for build management and distribution. The development environment is configured to support Python 3.6+ with comprehensive linting and type checking tools.

### Development Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["setup.py"]
    B --> C["Install Dependencies"]
    C --> D["Development Tasks"]
    
    subgraph "Package Configuration"
        E["setup.cfg"]
        F["requirements.txt"]
        G["setup.py"]
    end
    
    subgraph "Development Tools"
        H["flake8"]
        I["mypy"]
        J["pytest"]
    end
    
    subgraph "Entry Points"
        K["spacy_factories"]
        L["prodigy_recipes"]
    end
    
    B --> E
    E --> F
    E --> H
    E --> I
    E --> K
    E --> L
    
    D --> H
    D --> I
    D --> J
```

**Sources:** [setup.cfg:1-67](), [setup.py:1-7](), [requirements.txt:1-11]()

## Package Configuration

The project configuration is centralized in `setup.cfg`, which defines package metadata, dependencies, and development tool settings. The package follows modern Python packaging standards with declarative configuration.

### Core Package Metadata

| Configuration | Value | Location |
|---------------|-------|----------|
| Package Name | `sense2vec` | [setup.py:6]() |
| Version | `2.0.2` | [setup.cfg:2]() |
| Python Support | `>=3.6` | [setup.cfg:31]() |
| License | MIT | [setup.cfg:7](), [LICENSE:1-21]() |
| Status | Production/Stable | [setup.cfg:11]() |

### Package Structure Configuration

```mermaid
graph TD
    subgraph "Package Configuration"
        A["setup.cfg"] --> B["metadata"]
        A --> C["options"]
        A --> D["options.entry_points"]
        A --> E["development_tools"]
    end
    
    subgraph "Metadata Section"
        B --> F["version = 2.0.2"]
        B --> G["description"]
        B --> H["author = Explosion"]
        B --> I["license = MIT"]
    end
    
    subgraph "Options Section"
        C --> J["python_requires = >=3.6"]
        C --> K["install_requires"]
        C --> L["include_package_data = true"]
    end
    
    subgraph "Entry Points"
        D --> M["spacy_factories"]
        D --> N["prodigy_recipes"]
    end
    
    subgraph "Development Tools"
        E --> O["flake8"]
        E --> P["mypy"]
        E --> Q["bdist_wheel"]
    end
```

**Sources:** [setup.cfg:1-27](), [setup.cfg:28-39](), [setup.cfg:40-48]()

## Development Dependencies

The project has carefully managed dependencies to ensure compatibility across different Python versions and maintain integration with the spaCy ecosystem.

### Core Runtime Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `spacy` | `>=3.0.0,<4.0.0` | Core NLP pipeline integration |
| `wasabi` | `>=0.8.1,<1.2.0` | Pretty printing and logging |
| `srsly` | `>=2.4.0,<3.0.0` | Serialization utilities |
| `catalogue` | `>=2.0.1,<2.1.0` | Function registry system |
| `numpy` | `>=1.15.0` | Numerical operations |
| `importlib_metadata` | `>=0.20` | Python <3.8 compatibility |

### Dependency Management Strategy

```mermaid
graph LR
    subgraph "Core Dependencies"
        A["spacy>=3.0.0,<4.0.0"]
        B["numpy>=1.15.0"]
        C["wasabi>=0.8.1,<1.2.0"]
    end
    
    subgraph "Utility Dependencies"
        D["srsly>=2.4.0,<3.0.0"]
        E["catalogue>=2.0.1,<2.1.0"]
    end
    
    subgraph "Version Compatibility"
        F["importlib_metadata>=0.20"]
        G["python_version < '3.8'"]
    end
    
    subgraph "Version Constraints Strategy"
        H["Major Version Pinning"]
        I["Minor Version Flexibility"]
        J["Backward Compatibility"]
    end
    
    A --> H
    C --> H
    D --> H
    E --> H
    
    B --> I
    F --> J
    G --> J
```

**Sources:** [setup.cfg:32-38](), [requirements.txt:1-8]()

## Entry Points and Integration Setup

The package defines entry points for seamless integration with spaCy and Prodigy frameworks. These entry points enable automatic discovery and registration of sense2vec components.

### spaCy Factory Registration

The `spacy_factories` entry point registers the sense2vec component with spaCy's factory system:

`sense2vec = sense2vec:component.make_sense2vec` [setup.cfg:41-42]()

This allows users to add sense2vec to spaCy pipelines using `nlp.add_pipe('sense2vec')`.

### Prodigy Recipe Registration

Five Prodigy recipes are registered for annotation workflows:

| Recipe Name | Module Path | Purpose |
|-------------|-------------|---------|
| `sense2vec.teach` | `sense2vec:prodigy_recipes.teach` | Interactive annotation |
| `sens2vec.to-patterns` | `sense2vec:prodigy_recipes.to_patterns` | Pattern generation |
| `sense2vec.eval` | `sense2vec:prodigy_recipes.evaluate` | Model evaluation |
| `sense2vec.eval-most-similar` | `sense2vec:prodigy_recipes.eval_most_similar` | Similarity evaluation |
| `sense2vec.eval-ab` | `sense2vec:prodigy_recipes.eval_ab` | A/B testing |

**Sources:** [setup.cfg:43-48]()

## Development Tools Configuration

The project includes configuration for code quality, testing, and type checking tools to maintain consistent standards.

### Code Linting and Type Checking

The `flake8` and `mypy` configurations balance code quality with practical development needs:

| Tool | Setting | Value | Purpose |
|------|---------|-------|---------|
| `flake8` | `max-line-length` | `80` | Enforce line length limit [setup.cfg:58]() |
| `flake8` | `ignore` | `E203, E266, E501, E731, W503` | Skip specific style rules [setup.cfg:57]() |
| `mypy` | `ignore_missing_imports` | `True` | Allows development with libraries lacking type stubs [setup.cfg:66]() |

### Build and Distribution

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `bdist_wheel` | `universal = true` | Create universal wheels [setup.cfg:51]() |
| `sdist` | `formats = gztar` | Source distribution format [setup.cfg:54]() |
| `MANIFEST.in` | `include LICENSE` | Ensure license is included in distribution [MANIFEST.in:1]() |

### Ignored Files
The `.gitignore` file ensures that build artifacts (`build/`, `dist/`, `*.egg-info/`), compiled files (`*.so`, `__pycache__/`), and development environment files (`.env/`, `.vscode/`) are not tracked by version control.

**Sources:** [setup.cfg:50-67](), [.gitignore:1-76](), [MANIFEST.in:1-4]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the installation process, dependency requirements, and environment configuration for sense2vec. It provides comprehensive information for both end users installing the package and developers setting up the development environment.

For information about the project structure and development workflow, see [Project Structure](#5.3). For testing setup and configuration, see [Testing Framework](#5.2).

## Installation Methods

### Standard Installation

The primary installation method is through pip:

```bash
pip install sense2vec
```

This installs sense2vec with all required dependencies from PyPI.

### Development Installation

For development work, install from source. The project uses a `pyproject.toml` file to specify `setuptools` as the build system [pyproject.toml:1-5]().

```bash
git clone https://github.com/explosion/sense2vec.git
cd sense2vec
pip install -e .
```

The development installation uses an editable install (`-e` flag). The `setup.py` script acts as a shim that calls `setuptools.setup()` and utilizes `find_packages()` to locate the source code [setup.py:1-7]().

### Package Configuration

The package metadata and configuration are primarily stored in `setup.cfg`.

```mermaid
flowchart TD
    A["setup.py"] --> B["setuptools.setup()"]
    B --> C["find_packages()"]
    
    D["setup.cfg"] --> E["[metadata]"]
    D --> F["[options]"]
    D --> G["[options.entry_points]"]
    
    E --> H["version = 2.0.2"]
    E --> I["python_requires = >=3.6"]
    
    F --> J["install_requires"]
    F --> K["include_package_data = true"]
    
    G --> L["spacy_factories"]
    G --> M["prodigy_recipes"]
    
    L --> N["sense2vec = sense2vec:component.make_sense2vec"]
    M --> O["sense2vec.teach = sense2vec:prodigy_recipes.teach"]
    M --> P["sense2vec.eval = sense2vec:prodigy_recipes.evaluate"]
```

Sources: [setup.py:1-7](), [setup.cfg:1-67](), [pyproject.toml:1-5]()

## Core Dependencies

### Required Dependencies

The core dependencies are defined in the `install_requires` section of `setup.cfg` [setup.cfg:32-38]() and mirrored in `requirements.txt` [requirements.txt:1-8]().

| Package | Version Range | Purpose |
|---------|---------------|---------|
| `spacy` | `>=3.0.0,<4.0.0` | NLP pipeline integration and text processing |
| `wasabi` | `>=0.8.1,<1.2.0` | Pretty printing and logging utilities |
| `srsly` | `>=2.4.0,<3.0.0` | Serialization utilities (JSON, MessagePack, pickle) |
| `catalogue` | `>=2.0.1,<2.1.0` | Function registry system for extensibility |
| `numpy` | `>=1.15.0` | Numerical operations and vector storage |
| `importlib_metadata` | `>=0.20` | Metadata access for Python < 3.8 |

### Dependency Relationships

The following diagram illustrates how the core code entities within `sense2vec` depend on the external dependency stack.

```mermaid
graph TB
    subgraph "sense2vec Code Space"
        S2V["Sense2Vec Class"]
        Component["sense2vec:component.make_sense2vec"]
        Registry["sense2vec.util.registry"]
        Prodigy["sense2vec:prodigy_recipes"]
    end
    
    subgraph "External Dependency Stack"
        spaCy["spacy (v3.x)"]
        Wasabi["wasabi (Logging)"]
        Srsly["srsly (Serialization)"]
        Catalogue["catalogue (Registry)"]
        NumPy["numpy (Vectors)"]
        ImportlibMeta["importlib_metadata"]
    end
    
    S2V --> NumPy
    S2V --> Srsly
    S2V --> Wasabi
    Component --> spaCy
    Registry --> Catalogue
    Prodigy --> spaCy
    
    ImportlibMeta -.->|python_version < 3.8| S2V
```

Sources: [setup.cfg:32-38](), [requirements.txt:1-11](), [setup.cfg:41-48]()

## Entry Points and Integrations

### spaCy Factory Registration

The package registers a spaCy pipeline component through entry points in `setup.cfg` [setup.cfg:40-42](). This allows spaCy to recognize `sense2vec` as a valid factory name.

```ini
[options.entry_points]
spacy_factories =
    sense2vec = sense2vec:component.make_sense2vec
```

This enables usage like:
```python
nlp.add_pipe("sense2vec")
```

### Prodigy Recipe Registration

Multiple Prodigy recipes are registered for annotation workflows [setup.cfg:43-48]():

| Recipe | Entry Point | Purpose |
|--------|-------------|---------|
| `sense2vec.teach` | `sense2vec:prodigy_recipes.teach` | Interactive teaching interface |
| `sense2vec.to-patterns` | `sense2vec:prodigy_recipes.to_patterns` | Pattern generation |
| `sense2vec.eval` | `sense2vec:prodigy_recipes.evaluate` | Model evaluation |
| `sense2vec.eval-most-similar` | `sense2vec:prodigy_recipes.eval_most_similar` | Similarity evaluation |
| `sense2vec.eval-ab` | `sense2vec:prodigy_recipes.eval_ab` | A/B testing |

Sources: [setup.cfg:40-48]()

## Python Version Compatibility

### Supported Versions

sense2vec supports Python 3.6 through 3.11, as defined in the project classifiers [setup.cfg:19-25](). The minimum required version is Python 3.6 [setup.cfg:31]().

### Version-Specific Dependencies

The `importlib_metadata` dependency is conditionally required for Python versions before 3.8 [setup.cfg:38]():

```
importlib_metadata>=0.20; python_version < "3.8"
```

This provides metadata access functionality that was integrated into the standard library starting with Python 3.8.

Sources: [setup.cfg:19-25](), [setup.cfg:31](), [setup.cfg:38]()

## Platform Support

### Operating Systems

The package supports multiple operating systems as specified in the metadata [setup.cfg:16-18]():

- **Linux**: `Operating System :: POSIX :: Linux`
- **macOS**: `Operating System :: MacOS :: MacOS X`  
- **Windows**: `Operating System :: Microsoft :: Windows`

### Package Distribution

The package is configured to be distributed as both source distributions and universal wheels [setup.cfg:50-54]():

```ini
[bdist_wheel]
universal = true

[sdist]
formats = gztar
```

Sources: [setup.cfg:16-18](), [setup.cfg:50-54]()

## Development Dependencies

### Testing Framework

Development installations include additional testing dependencies defined in `requirements.txt` [requirements.txt:10-11]():

```
pytest>=5.2.0,!=7.1.0
```

The exclusion of `pytest 7.1.0` indicates a specific compatibility requirement for the test suite.

### Code Quality Tools

The configuration includes settings for `flake8` and `mypy` to maintain code quality [setup.cfg:56-66]().

- **Flake8**: Enforces a max-line-length of 80 and ignores specific errors like E203 and W503 [setup.cfg:56-59]().
- **MyPy**: Configured to ignore missing imports [setup.cfg:65-66]().

```mermaid
flowchart LR
    subgraph "Development Tools"
        A["flake8"] --> B["Code Style Checking"]
        C["mypy"] --> D["Type Checking"]
        E["pytest"] --> F["Unit Testing"]
    end
    
    subgraph "Configuration Files"
        G["setup.cfg [flake8]"] --> A
        H["setup.cfg [mypy]"] --> C
        I["requirements.txt"] --> E
    end
```

Sources: [requirements.txt:10-11](), [setup.cfg:56-66]()

## Installation Verification

After installation, verify the setup by checking the entry points are properly registered with spaCy:

```python
import spacy
nlp = spacy.blank("en")
nlp.add_pipe("sense2vec")  # Should resolve via sense2vec:component.make_sense2vec
```

For Prodigy integration, verify recipes are available in the environment:

```bash
prodigy --help  # Should list sense2vec.* recipes registered in setup.cfg
```

Sources: [setup.cfg:40-48]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [sense2vec/tests/data/cache](sense2vec/tests/data/cache)
- [sense2vec/tests/data/cfg](sense2vec/tests/data/cfg)
- [sense2vec/tests/data/freqs.json](sense2vec/tests/data/freqs.json)
- [sense2vec/tests/data/key2row](sense2vec/tests/data/key2row)
- [sense2vec/tests/data/strings.json](sense2vec/tests/data/strings.json)
- [sense2vec/tests/data/vectors](sense2vec/tests/data/vectors)
- [sense2vec/tests/test_component.py](sense2vec/tests/test_component.py)
- [sense2vec/tests/test_model.py](sense2vec/tests/test_model.py)
- [sense2vec/tests/test_sense2vec.py](sense2vec/tests/test_sense2vec.py)
- [sense2vec/tests/test_util.py](sense2vec/tests/test_util.py)

</details>



This document covers the sense2vec testing framework, including test structure, coverage areas, and how to run the test suite. The testing framework validates core functionality of the `Sense2Vec` class, spaCy pipeline integration, model loading, and utility functions.

## Test Structure and Organization

The sense2vec test suite is organized into focused test modules that validate different aspects of the system:

```mermaid
graph TB
    subgraph "Test Suite Organization"
        TestSuite["sense2vec/tests/"]
        
        TestCore["test_sense2vec.py<br/>Core functionality tests"]
        TestComponent["test_component.py<br/>spaCy integration tests"]
        TestModel["test_model.py<br/>Model loading & cache tests"]
        TestUtil["test_util.py<br/>Utility & text processing tests"]
        TestData["data/<br/>Test fixtures and models"]
        
        TestSuite --> TestCore
        TestSuite --> TestComponent
        TestSuite --> TestModel
        TestSuite --> TestUtil
        TestSuite --> TestData
    end
    
    subgraph "Core Test Categories"
        ObjectTests["Object Creation & Basic Operations"]
        FreqTests["Frequency Handling"]
        SenseTests["Sense Disambiguation"]
        SimTests["Similarity & Vector Operations"]
        SerTests["Serialization (bytes/disk)"]
        RegTests["Registry System"]
        
        TestCore --> ObjectTests
        TestCore --> FreqTests
        TestCore --> SenseTests
        TestCore --> SimTests
        TestCore --> SerTests
        TestCore --> RegTests
    end
```

**Sources:** [sense2vec/tests/test_sense2vec.py:1-5](), [sense2vec/tests/test_component.py:1-8](), [sense2vec/tests/test_model.py:1-5](), [sense2vec/tests/test_util.py:1-5]()

## Core Functionality Tests

The primary test module validates all essential `Sense2Vec` operations through comprehensive test functions.

### Object Creation and Vector Operations
The `test_sense2vec_object` function validates the basic object lifecycle and vector storage [sense2vec/tests/test_sense2vec.py:6-25]().

| Test Aspect | Validation |
|-------------|------------|
| Object initialization | Creates `Sense2Vec` with specified shape [sense2vec/tests/test_sense2vec.py:7-9]() |
| Vector addition | `add()` method stores vectors correctly [sense2vec/tests/test_sense2vec.py:11-12]() |
| Key membership | `in` operator works for both string keys and hashes [sense2vec/tests/test_sense2vec.py:12-14]() |
| Vector retrieval | Indexing returns correct numpy arrays [sense2vec/tests/test_sense2vec.py:16-17]() |
| Key enumeration | `keys()` method lists all stored keys [sense2vec/tests/test_sense2vec.py:18-21]() |

### Frequency Management
The `test_sense2vec_freqs` function validates frequency storage and retrieval [sense2vec/tests/test_sense2vec.py:27-39](). It ensures that `get_freq()` returns correct values or defaults, and `set_freq()` updates the internal frequency table [sense2vec/tests/test_sense2vec.py:33-38]().

### Sense Disambiguation
Two key functions test the core sense disambiguation capabilities:
*   **Other Senses Discovery**: `test_sense2vec_other_senses` validates finding alternative senses for a word, ensuring it handles case-insensitive queries correctly [sense2vec/tests/test_sense2vec.py:41-54]().
*   **Best Sense Selection**: `test_sense2vec_best_sense` validates selecting the most frequent sense based on stored counts, with support for case-sensitivity toggles and sense filtering [sense2vec/tests/test_sense2vec.py:56-70]().

### Similarity and Search
*   **Similarity Calculations**: `test_sense2vec_similarity` validates cosine similarity between single keys or averaged lists of keys [sense2vec/tests/test_sense2vec.py:72-85]().
*   **Most Similar Queries**: `test_sense2vec_most_similar` validates nearest neighbor search, including handling of multiple query keys and result limits [sense2vec/tests/test_sense2vec.py:87-110]().

### Registry System
The `test_registry` function ensures that custom functions registered via `registry.make_key` and `registry.split_key` are correctly utilized by the `Sense2Vec` instance when provided in the `overrides` configuration [sense2vec/tests/test_sense2vec.py:138-162]().

**Sources:** [sense2vec/tests/test_sense2vec.py:27-162]()

## spaCy Component Integration Tests

The component test module validates seamless integration with spaCy pipelines via `Sense2VecComponent`.

### Custom Attributes and Extensions
The `test_component_attributes` function validates custom spaCy extensions [sense2vec/tests/test_component.py:19-31]().

| Attribute | Type | Purpose |
|-----------|------|---------|
| `Token._.s2v_key` | `str` | Generated sense2vec key for the token [sense2vec/tests/test_component.py:24-25]() |
| `Token._.in_s2v` | `bool` | Boolean flag indicating if the key exists in the model [sense2vec/tests/test_component.py:26-27]() |
| `Token._.s2v_freq` | `int` | Frequency count retrieved from the model [sense2vec/tests/test_component.py:28-29]() |
| `Token._.s2v_vec` | `ndarray` | The actual vector representation [sense2vec/tests/test_component.py:30]() |

### Entity and Phrase Handling
The `test_component_attributes_ents` function validates that named entities (`doc.ents`) correctly generate phrase-level keys (e.g., using the entity label instead of POS tag) and populate the `doc._.s2v_phrases` attribute [sense2vec/tests/test_component.py:33-48]().

### Lemmatization and Similarity
*   **Lemmatization**: `test_component_lemmatize` verifies that if `lemmatize=True` is set, the component uses the `token.lemma_` for key generation [sense2vec/tests/test_component.py:61-85]().
*   **Similarity**: `test_component_similarity` validates the `_.s2v_similarity` extension method on `Token` and `Span` objects [sense2vec/tests/test_component.py:50-59]().

**Sources:** [sense2vec/tests/test_component.py:19-85]()

## Model and Utility Tests

### Model Loading and Cache
The `test_model.py` module uses real (but minimal) test data from the `sense2vec/tests/data/` directory.
*   **Disk Loading**: Validates `Sense2Vec().from_disk(data_path)` [sense2vec/tests/test_model.py:9-10]().
*   **Similarity Cache**: `test_model_most_similar_cache` specifically tests that if a precomputed cache exists, the system uses the values from the cache instead of computing them at runtime [sense2vec/tests/test_model.py:21-43]().

### Text Utilities
The `test_util.py` module validates text processing helpers:
*   **True-casing**: `test_get_true_cased_text` ensures that `get_true_cased_text` correctly handles casing based on POS tags and entity status (e.g., lowercase for general words, preserve case for proper nouns) [sense2vec/tests/test_util.py:14-47]().
*   **Key Parsing**: `test_make_split_key` validates the round-trip of `make_key` and `split_key` for various string inputs [sense2vec/tests/test_util.py:49-59]().

```mermaid
graph LR
    subgraph "Text to Code Entity Space"
        InputText["'Obama' (PROPN)"]
        UtilCall["get_true_cased_text()"]
        KeyGen["make_key('Obama', 'PERSON')"]
        S2VKey["'Obama|PERSON'"]
        
        InputText --> UtilCall
        UtilCall --> KeyGen
        KeyGen --> S2VKey
    end
```

**Sources:** [sense2vec/tests/test_model.py:7-54](), [sense2vec/tests/test_util.py:14-59]()

## CI/CD and Automation

The project uses **GitHub Actions** for continuous integration, defined in `.github/workflows/tests.yml`.

### Workflow Steps
The `tests` job runs on a matrix of operating systems (`ubuntu`, `windows`, `macos`) and Python versions (3.7 through 3.11) [.github/workflows/tests.yml:25-33]().

```mermaid
graph TD
    subgraph "GitHub Actions Pipeline"
        Checkout["actions/checkout"]
        SetupPython["actions/setup-python"]
        Build["Build sdist (python -m build)"]
        Install["Install from sdist"]
        TestImport["python -c 'import sense2vec'"]
        RunPytest["python -m pytest --pyargs sense2vec"]
        
        Checkout --> SetupPython
        SetupPython --> Build
        Build --> Install
        Install --> TestImport
        TestImport --> RunPytest
    end
```

**Sources:** [.github/workflows/tests.yml:19-85]()

## Running the Tests

Tests are executed using `pytest`. The configuration ensures that warnings are treated as errors via `-Werror` in the CI environment [.github/workflows/tests.yml:85]().

```bash
# Run all tests in the package
python -m pytest --pyargs sense2vec

# Run specific test file
pytest sense2vec/tests/test_sense2vec.py

# Run tests and show local variables on failure
pytest sense2vec/tests/ -l
```

**Sources:** [.github/workflows/tests.yml:82-85](), [sense2vec/tests/test_sense2vec.py:1-4]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [bin/push-tag.sh](bin/push-tag.sh)
- [pyproject.toml](pyproject.toml)
- [sense2vec/tests/__init__.py](sense2vec/tests/__init__.py)

</details>



This document describes the organization and structure of the sense2vec codebase, explaining how files and directories are arranged to support the core functionality, training pipeline, and integrations. For information about the core architecture components, see [Core Architecture](#2). For details about setting up the development environment, see [Installation and Dependencies](#5.1).

## Directory Organization

The sense2vec project follows a standard Python package structure with additional directories for training scripts, build configuration, and utility binaries.

### High-Level Directory Structure

```mermaid
graph TD
    Root["/"]
    
    Root --> PkgDir["sense2vec/"]
    Root --> ScriptsDir["scripts/"]
    Root --> BinDir["bin/"]
    Root --> ConfigFiles["Configuration Files"]
    Root --> DevFiles["Development Files"]
    
    PkgDir --> CoreModule["__init__.py"]
    PkgDir --> MainClasses["Core Classes"]
    PkgDir --> UtilsModule["util.py"]
    PkgDir --> TestsDir["tests/"]
    
    ScriptsDir --> TrainingScripts["Training Pipeline Scripts"]
    
    BinDir --> ShellScripts["push-tag.sh"]
    
    ConfigFiles --> SetupCfg["setup.cfg"]
    ConfigFiles --> PyProject["pyproject.toml"]
    ConfigFiles --> ManifestIn["MANIFEST.in"]
    ConfigFiles --> License["LICENSE"]
    
    DevFiles --> Gitignore[".gitignore"]
```

**Sources:** [.gitignore:1-76](), [LICENSE:1-22](), [MANIFEST.in:1-4](), [pyproject.toml:1-6](), [bin/push-tag.sh:1-16]()

### Core Package Structure

The main `sense2vec/` directory contains the core library code organized around the primary components shown in the system architecture.

```mermaid
graph LR
    subgraph "sense2vec Package"
        Init["__init__.py<br/>Package exports"]
        SenseVec["Sense2Vec<br/>Main vector class"]
        Component["Sense2VecComponent<br/>spaCy integration"]
        Registry["Registry functions<br/>Extensible utilities"]
        Util["util.py<br/>Helper functions"]
        Tests["tests/<br/>Test suite"]
    end
    
    subgraph "Key Functions"
        Init --> Exports["sense2vec.Sense2Vec<br/>sense2vec.Sense2VecComponent"]
        Registry --> KeyFuncs["make_key functions<br/>split_key functions<br/>get_phrases functions"]
        Util --> UtilFuncs["Key generation<br/>Phrase extraction<br/>String operations"]
    end
    
    subgraph "Test Organization"
        Tests --> TestData["tests/data/<br/>Sample vectors & models"]
        Tests --> TestModules["test_*.py<br/>Unit tests"]
        Tests --> TestInit["__init__.py"]
    end
    
    SenseVec --> Registry
    Component --> Registry
    Component --> SenseVec
```

**Sources:** [MANIFEST.in:3](), [sense2vec/tests/__init__.py:1]()

## Training Scripts and Binaries

The project separates runtime logic from model generation and maintenance utilities.

### Training Pipeline File Structure

The training pipeline is implemented as a series of numbered scripts in the `scripts/` directory, each handling a specific stage of the model creation process.

```mermaid
flowchart TD
    ScriptsDir["scripts/"]
    
    ScriptsDir --> Parse["01_parse.py<br/>Raw text → spaCy docs"]
    ScriptsDir --> Preprocess["02_preprocess.py<br/>Docs → sense2vec format"]
    ScriptsDir --> GloveCounts["03_glove_build_counts.py<br/>Build cooccurrence counts"]
    ScriptsDir --> TrainVectors["04_*_train_vectors.py<br/>FastText/GloVe training"]
    ScriptsDir --> Export["05_export.py<br/>Create deployable model"]
    ScriptsDir --> Cache["06_precompute_cache.py<br/>Optimize similarity queries"]
    
    subgraph "Vector Training Options"
        TrainVectors --> FastText["04_fasttext_train_vectors.py"]
        TrainVectors --> GloVe["04_glove_train_vectors.py"]
    end
```

### Maintenance Binaries

The `bin/` directory contains utility scripts for repository management, such as `push-tag.sh`, which automates version tagging by extracting the version string from `setup.cfg`.

[bin/push-tag.sh:12-15]()

**Sources:** [bin/push-tag.sh:1-16]()

## Configuration Files

The project uses several configuration files to manage dependencies, packaging, and build systems.

### Configuration File Roles

| File | Purpose | Key Contents |
|------|---------|--------------|
| `setup.cfg` | Package configuration | Metadata, Entry points, spaCy factories, Prodigy recipes |
| `pyproject.toml` | Build system specification | Defines `setuptools` as the build backend |
| `MANIFEST.in` | Package distribution | Included files for PyPI distribution (LICENSE, README, test data) |
| `LICENSE` | Legal license | MIT license terms |
| `.gitignore` | Version control | Ignored files and directories |

**Sources:** [MANIFEST.in:1-4](), [LICENSE:1-22](), [pyproject.toml:1-6](), [bin/push-tag.sh:12]()

### Package Distribution Configuration

```mermaid
graph TD
    subgraph "Distribution Files"
        Manifest["MANIFEST.in"]
        License["LICENSE"]
        Readme["README.md"]
        TestData["sense2vec/tests/data/*"]
    end
    
    subgraph "Included in Package"
        Manifest --> License
        Manifest --> Readme
        Manifest --> TestData
    end
    
    subgraph "Build System"
        PyProject["pyproject.toml"]
        PyProject --> BuildBackend["setuptools.build_meta"]
    end
```

**Sources:** [MANIFEST.in:1-4](), [LICENSE:1-22](), [pyproject.toml:1-6]()

## Development and Testing Files

The project includes standard development infrastructure files for maintaining code quality and managing the development environment.

### Development Infrastructure

```mermaid
graph LR
    subgraph "Version Control"
        Gitignore[".gitignore"]
        Gitignore --> TempFiles["tmp/<br/>cythonize.dat<br/>*.cpp"]
        Gitignore --> CacheFiles[".pytest_cache<br/>.mypy_cache<br/>__pycache__/"]
        Gitignore --> BuildFiles["build/<br/>dist/<br/>*.egg-info/"]
    end
    
    subgraph "IDE Support"
        Gitignore --> IDEFiles[".vscode<br/>.idea/<br/>.prettierrc"]
        Gitignore --> EnvFiles[".python-version<br/>.env/"]
    end
    
    subgraph "Testing"
        Gitignore --> TestFiles[".coverage<br/>htmlcov/<br/>nosetests.xml"]
        Gitignore --> HypothesisFiles[".hypothesis/"]
    end
```

**Sources:** [.gitignore:1-76]()

### Ignored File Categories

The `.gitignore` file excludes several categories of files from version control:

| Category | Examples | Lines |
|----------|----------|-------|
| Temporary files | `tmp/`, `cythonize.dat`, `*.cpp` | [.gitignore:1-3]() |
| Python bytecode | `__pycache__/`, `*.py[cod]`, `*$py.class` | [.gitignore:10-13]() |
| Build artifacts | `build/`, `dist/`, `*.egg-info/` | [.gitignore:18-35]() |
| Test artifacts | `.pytest_cache`, `.coverage`, `htmlcov/` | [.gitignore:4,48-57]() |
| IDE files | `.vscode`, `.idea/`, `.prettierrc` | [.gitignore:5,7,75]() |
| Environment files | `.python-version`, `.env/`, `env/` | [.gitignore:8,20-21]() |

**Sources:** [.gitignore:1-76]()

## Integration Points

The project structure supports multiple integration points with external tools and frameworks via entry points defined in `setup.cfg`.

### External Integration Structure

```mermaid
graph TB
    subgraph "Core Package Structure"
        CorePkg["sense2vec/__init__.py<br/>Main exports"]
        Component["Sense2VecComponent<br/>spaCy integration"]
        Registry["Registry system<br/>Extensible functions"]
    end
    
    subgraph "spaCy Integration"
        SpacyFactory["setup.cfg entry points<br/>spacy_factories"]
        SpacyFactory --> ComponentFactory["sense2vec = make_sense2vec"]
    end
    
    subgraph "Prodigy Integration"
        ProdigyRecipes["setup.cfg entry points<br/>prodigy_recipes"]
        ProdigyRecipes --> TeachRecipe["sense2vec.teach"]
        ProdigyRecipes --> PatternsRecipe["sense2vec.to-patterns"]
        ProdigyRecipes --> EvalRecipes["sense2vec.eval-*"]
    end
```

**Sources:** [bin/push-tag.sh:12]() (references `setup.cfg` as the source of package metadata and configuration).

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sense2vec/component.py](sense2vec/component.py)
- [sense2vec/prodigy_recipes.py](sense2vec/prodigy_recipes.py)
- [sense2vec/sense2vec.py](sense2vec/sense2vec.py)
- [sense2vec/tests/test_issue155.py](sense2vec/tests/test_issue155.py)
- [sense2vec/util.py](sense2vec/util.py)

</details>



This glossary defines codebase-specific terminology, technical jargon, and abbreviations used throughout the `sense2vec` project. It covers the core vector engine, the spaCy integration layer, the training pipeline, and the Prodigy annotation recipes.

## Core Concepts & Data Structures

### Sense Key
The primary identifier for a vector in the `sense2vec` system. Unlike standard word vectors (where the key is just the text), a sense key combines the text with a "sense" (contextual label).
*   **Format**: `text|SENSE` (e.g., `apple|NOUN` vs `apple|ORG`).
*   **Implementation**: Keys are managed as strings but stored internally as integers using a spaCy `StringStore` [sense2vec/sense2vec.py:36-37]().
*   **Generation**: Handled by `make_key` [sense2vec/util.py:23-31]() and `make_spacy_key` [sense2vec/util.py:48-77]().

### Frequency Table
A mapping of sense keys to their occurrence counts in the training corpus.
*   **Role**: Used to filter "most similar" results and provide the `s2v_freq` extension attribute [sense2vec/component.py:157-163]().
*   **Storage**: A dictionary `self.freqs` mapping integer keys to integer counts [sense2vec/sense2vec.py:37]().

### Similarity Cache
A precomputed matrix used to accelerate `most_similar` queries.
*   **Role**: Avoids $O(N)$ dot-product calculations during runtime by storing the most similar neighbors for every key.
*   **Usage**: The `Sense2Vec` class checks `self.cache` before performing manual similarity calculations [sense2vec/sense2vec.py:38]().

### Registry
A system provided by the `catalogue` library that allows users to swap out core logic (like key generation or phrase merging) with custom functions.
*   **Implementation**: Defined in `sense2vec.util.registry` [sense2vec/util.py:14-19]().
*   **Function Types**: `make_key`, `split_key`, `make_spacy_key`, `get_phrases`, `merge_phrases`.

**Sources:** [sense2vec/sense2vec.py:13-55](), [sense2vec/util.py:14-44](), [sense2vec/component.py:157-163]()

---

## Code Entity Mapping: Natural Language to Implementation

The following diagram maps high-level NLP concepts to the specific classes and functions that implement them within the `sense2vec` codebase.

### System Entity Map
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Word Sense"]
        B["Multi-word Phrase"]
        C["Semantic Similarity"]
    end

    subgraph "Code Entity Space"
        A -->|"represented by"| D["sense2vec.util.make_key"]
        B -->|"extracted by"| E["sense2vec.util.get_phrases"]
        C -->|"calculated by"| F["sense2vec.sense2vec.Sense2Vec.similarity"]
        
        G["sense2vec.Sense2Vec"] -->|"manages"| D
        H["sense2vec.Sense2VecComponent"] -->|"calls"| E
        F -->|"uses"| I["sense2vec.util.cosine_similarity"]
    end
```
**Sources:** [sense2vec/sense2vec.py:13-190](), [sense2vec/util.py:23-140](), [sense2vec/component.py:53-139]()

---

## spaCy Integration Terms

### Extension Attributes
Custom properties added to spaCy's `Doc`, `Token`, and `Span` objects by the `Sense2VecComponent`.
*   **`s2v_key`**: The generated sense key for the object [sense2vec/component.py:165-180]().
*   **`s2v_vec`**: The vector associated with the key [sense2vec/component.py:149-155]().
*   **`in_s2v`**: Boolean check for existence in the vector table [sense2vec/component.py:141-147]().

### Phrase Merging
The process of transforming a `Doc` so that multi-word entities or noun phrases become single tokens.
*   **Implementation**: `registry.merge_phrases` [sense2vec/util.py:155-168]().
*   **Logic**: Uses `doc.retokenize()` to collapse spans identified by `get_phrases` [sense2vec/util.py:165-167]().

### True-casing
A preprocessing step to ensure words at the start of sentences are normalized (usually lowercased) unless they are proper nouns.
*   **Function**: `get_true_cased_text` [sense2vec/util.py:80-102]().

**Sources:** [sense2vec/component.py:120-180](), [sense2vec/util.py:80-168]()

---

## Training & Pipeline Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DocBin** | spaCy's binary format for efficient storage of `Doc` objects. | `scripts/01_parse.py` |
| **Sense Augmentation** | The process of appending the POS/Entity tag to the word in raw text. | `scripts/02_preprocess.py` |
| **Reconcile** | Matching frequency counts from raw data with the final trained vector keys. | `scripts/05_export.py` |
| **Normalization** | Unit-normalizing vectors to length 1 to allow similarity via dot product. | `scripts/06_precompute_cache.py` |

---

## Prodigy Recipe Concepts

### Stream
A Python generator that yields annotation tasks (dictionaries) to the Prodigy UI.
*   **Logic**: In `sense2vec.teach`, the stream dynamically updates based on the user's "accept" actions [sense2vec/prodigy_recipes.py:111-155]().

### Threshold Decay
The mechanism where the similarity requirement is lowered if no results are found.
*   **Implementation**: If no phrases are found above the current `threshold`, it is decremented by 0.1 [sense2vec/prodigy_recipes.py:146-153]().

### Task Hash
A unique identifier for an annotation task to prevent duplicates.
*   **Logic**: Generated using `set_hashes` [sense2vec/prodigy_recipes.py:75]().

### Data Flow: Sense2Vec to Prodigy
```mermaid
graph LR
    subgraph "sense2vec.prodigy_recipes"
        S["Seeds"] -->|"get_best_sense"| K["Initial Keys"]
        K -->|"most_similar"| M["Candidates"]
        M -->|"score > threshold"| Y["Yield Task"]
        Y -->|"User Accept"| U["Update accept_keys"]
        U -->|"Loop"| K
    end
    
    subgraph "sense2vec.Sense2Vec"
        K -.->|"calls"| GBS["get_best_sense"]
        M -.->|"calls"| MS["most_similar"]
    end
```
**Sources:** [sense2vec/prodigy_recipes.py:33-163](), [sense2vec/sense2vec.py:192-230]()