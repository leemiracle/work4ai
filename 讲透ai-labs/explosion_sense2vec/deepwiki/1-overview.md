<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/sense2vec · page 1 Overview · fetched 2026-11-19 -->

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

