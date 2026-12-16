<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/sense2vec · page 3 Model Training Pipeline · fetched 2026-11-19 -->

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

