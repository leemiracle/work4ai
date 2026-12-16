<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/ltp · page 4 Python Implementation · fetched 2026-11-19 -->

# Python Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/core/ltp_core/algorithms/get_entities.py](python/core/ltp_core/algorithms/get_entities.py)
- [python/core/setup.py](python/core/setup.py)
- [python/extension/ltp_extension/perceptron/perceptron.pyi](python/extension/ltp_extension/perceptron/perceptron.pyi)
- [python/extension/src/lib.rs](python/extension/src/lib.rs)
- [python/extension/src/perceptron/alg.rs](python/extension/src/perceptron/alg.rs)
- [python/extension/src/utils/mod.rs](python/extension/src/utils/mod.rs)
- [python/extension/src/utils/parallelism.rs](python/extension/src/utils/parallelism.rs)
- [python/interface/ltp/__init__.py](python/interface/ltp/__init__.py)
- [python/interface/ltp/legacy.py](python/interface/ltp/legacy.py)
- [python/interface/ltp/nerual.py](python/interface/ltp/nerual.py)
- [python/interface/setup.py](python/interface/setup.py)

</details>



This page documents the Python implementation of the Language Technology Platform (LTP), which provides interfaces, deep learning models, and processing pipelines for Chinese language processing tasks. The Python implementation consists of multiple packages that work together to provide both neural network-based and legacy perceptron-based NLP functionality.

For information about the Rust implementation that provides the backend for some features, see [Rust Implementation](#3). For details on specific NLP tasks, see [NLP Pipeline Flow](#2.2).

## Package Structure

The Python implementation of LTP consists of three main packages that form a layered architecture:

```mermaid
graph TD
    subgraph "Python Implementation"
        ltp["ltp (interface package)"]
        ltp_core["ltp_core (neural models)"]
        ltp_extension["ltp_extension (rust bindings)"]
    end
    
    subgraph "External Dependencies"
        torch["PyTorch"]
        transformers["Transformers"]
        huggingface["Hugging Face Hub"]
    end
    
    subgraph "Rust Implementation"
        rust_core["Rust Core Library"]
    end
    
    ltp --> ltp_core
    ltp --> ltp_extension
    ltp_extension --> rust_core
    ltp_core --> torch
    ltp_core --> transformers
    ltp --> huggingface
```

1. **ltp**: The main interface package that provides a unified API for both neural and legacy implementations
2. **ltp_core**: Contains neural models and training utilities based on PyTorch and Transformers
3. **ltp_extension**: Python bindings to the Rust implementation, providing perceptron models and efficient algorithms

Sources: [python/interface/setup.py:10-39](), [python/core/setup.py:10-53]()

## Python Implementation Variants

LTP provides two distinct Python implementations that serve different use cases:

```mermaid
graph TD
    User["User Code"] --> Interface["ltp Interface"]
    Interface --> Neural["Neural Implementation"]
    Interface --> Legacy["Legacy Implementation"]
    
    Neural --> |"PyTorch, Transformers"| Tasks1["All NLP Tasks:
    CWS, POS, NER, SRL, DEP, SDP"]
    
    Legacy --> |"Rust Perceptron Models"| Tasks2["Basic NLP Tasks:
    CWS, POS, NER"]
    
    subgraph "Key Classes"
        Class1["LTP (neural.py)"]
        Class2["LTP (legacy.py)"]
    end
    
    Neural --- Class1
    Legacy --- Class2
```

### Neural Implementation

The neural implementation (`ltp.nerual.LTP`) provides state-of-the-art accuracy for all NLP tasks using PyTorch-based deep learning models. This implementation is defined in [python/interface/ltp/nerual.py]() (note: the filename contains a typo but is kept for compatibility).

Key features:
- Supports all NLP tasks (CWS, POS, NER, SRL, DEP, SDP)
- Utilizes transformer models from Hugging Face
- Allows efficient batched processing
- Provides model loading from Hugging Face Hub

Sources: [python/interface/ltp/nerual.py:33-556]()

### Legacy Implementation

The legacy implementation (`ltp.legacy.LTP`) provides faster processing for a subset of tasks using Rust-based perceptron models. This implementation is more efficient for basic tasks but doesn't support advanced features like semantic dependency parsing.

Key features:
- Supports basic NLP tasks (CWS, POS, NER)
- Uses efficient Rust-based perceptron models
- Provides rule-based customization for word segmentation
- Generally faster than neural implementation for supported tasks

Sources: [python/interface/ltp/legacy.py:13-163]()

## Unified Interface 

Both implementations share a common interface pattern that makes them interchangeable for supported tasks:

```mermaid
classDiagram
    class BaseLTP {
        +pipeline(text, tasks, raw_format, return_dict)
        +add_word(word, freq)
        +add_words(words, freq)
        +version
    }
    
    class NeuralLTP {
        -model: LTPModule
        -tokenizer
        -post: Dict
        -supported_tasks: Set
        +_cws_post()
        +_pos_post()
        +_ner_post()
        +_srl_post()
        +_dep_post()
        +_sdp_post()
    }
    
    class LegacyLTP {
        -cws_model: CWSModel
        -pos_model: POSModel
        -ner_model: NERModel
        -supported_tasks: Set
        +enable_type_cut()
        +enable_type_concat()
        +disable_rule()
    }
    
    BaseLTP <|-- NeuralLTP
    BaseLTP <|-- LegacyLTP
```

Both implementations provide:
1. A `pipeline()` method that processes text through multiple NLP tasks
2. Methods for adding custom words to the vocabulary
3. Consistent output formats using `LTPOutput`
4. Factory methods for loading models from local or remote sources

Sources: [python/interface/ltp/nerual.py:94-227](), [python/interface/ltp/legacy.py:67-118]()

## Pipeline Architecture

The LTP pipeline processes text through a series of NLP tasks, where each task builds upon the results of previous tasks:

```mermaid
flowchart LR
    Input["Chinese Text"] --> CWS["Chinese Word Segmentation"]
    CWS --> POS["Part-of-Speech Tagging"]
    POS --> NER["Named Entity Recognition"]
    NER --> SRL["Semantic Role Labeling"]
    SRL --> DEP["Dependency Parsing"]
    DEP --> SDP["Semantic Dependency Parsing"]
    
    subgraph "Neural Only"
        SRL
        DEP
        SDP
    end
    
    subgraph "Both Implementations"
        CWS
        POS
        NER
    end
```

The pipeline is flexible and allows users to execute only the specific tasks they need. For example, if only POS tagging is required, the pipeline will automatically run CWS first (if input is raw text) and then POS.

Sources: [python/interface/ltp/nerual.py:94-227](), [python/interface/ltp/legacy.py:67-118]()

## Task Implementations

### Neural Task Implementation

The neural implementation uses PyTorch models to implement NLP tasks:

1. **Chinese Word Segmentation (CWS)**: Tokenizes Chinese text into words using BIO tagging
2. **Part-of-Speech Tagging (POS)**: Assigns grammatical categories to words
3. **Named Entity Recognition (NER)**: Identifies and classifies named entities
4. **Semantic Role Labeling (SRL)**: Identifies predicate-argument structures
5. **Dependency Parsing (DEP)**: Creates a tree of syntactic relationships
6. **Semantic Dependency Parsing (SDP)**: Creates a graph of semantic relationships

Each task has a dedicated post-processing method (e.g., `_cws_post`, `_pos_post`) that converts model outputs into user-friendly formats.

Sources: [python/interface/ltp/nerual.py:230-504]()

### Perceptron Task Implementation

The legacy implementation uses Rust-based perceptron models exposed through Python bindings:

1. **CWSModel**: Fast word segmentation using a perceptron model
2. **POSModel**: Part-of-speech tagging for pre-segmented text
3. **NERModel**: Named entity recognition using both words and POS tags

These models are defined in Rust and exposed to Python through PyO3 bindings in the ltp_extension package.

Sources: [python/interface/ltp/legacy.py:13-33](), [python/extension/src/lib.rs:48-90]()

## Algorithm Implementations

LTP includes various algorithms implemented in both Python and Rust:

```mermaid
graph TD
    subgraph "Python Algorithms"
        get_entities["get_entities()"]
    end
    
    subgraph "Rust Algorithms (Python Bindings)"
        eisner["py_eisner()"]
        viterbi["py_viterbi_decode_postprocess()"]
        hook["PyHook"]
    end
    
    subgraph "Used For"
        ne["Named Entity Extraction"]
        dp["Dependency Parsing"]
        sdp["Semantic Dependency Parsing"]
        cws["Custom Word Segmentation"]
    end
    
    get_entities --> ne
    eisner --> dp
    eisner --> sdp
    viterbi --> dp
    hook --> cws
```

Key algorithms include:
- `get_entities`: Extracts entity spans from BIO/BIOES tagged sequences
- `eisner`: Efficient implementation of Eisner algorithm for dependency parsing
- `Hook`: Allows custom word insertion for word segmentation

Sources: [python/core/ltp_core/algorithms/get_entities.py:7-131](), [python/extension/src/lib.rs:15-22]()

## Extension Mechanism

The ltp_extension package provides Python bindings to the Rust implementation through PyO3:

```mermaid
graph TD
    PyAPI["Python API"] --> PyO3["PyO3 Bindings"] --> RustImpl["Rust Implementation"]
    
    subgraph "Key Bindings"
        Alg["Algorithms Module"]
        Perceptron["Perceptron Module"]
    end
    
    PyO3 --- Alg
    PyO3 --- Perceptron
    
    Alg --> Functions["- StnSplit
    - Hook
    - py_eisner
    - py_get_entities"]
    
    Perceptron --> Models["- CWSModel
    - POSModel
    - NERModel
    - PyTrainer"]
```

The extension provides:
1. Fast algorithms implemented in Rust
2. Perceptron models for basic NLP tasks
3. Utilities for sentence splitting and custom word handling
4. Thread-safety mechanisms for multiprocessing environments

Sources: [python/extension/src/lib.rs:48-90](), [python/extension/ltp_extension/perceptron/perceptron.pyi:2-463]()

## Parallelism Management

LTP includes sophisticated parallelism management for the Rust-based implementation:

1. **Environment variable control**: The `LTP_EXTENSION_PARALLELISM` environment variable controls parallel execution
2. **Fork safety**: Includes mechanisms to handle Python multiprocessing forks safely
3. **Conditional parallelism**: The `MaybeParallelIterator` trait enables conditional parallel execution

This ensures that the Rust implementation works correctly in various Python environments, including multiprocessing scenarios.

Sources: [python/extension/src/utils/parallelism.rs:5-173](), [python/extension/src/lib.rs:26-45]()

## Package Dependencies

The Python implementation has the following key dependencies:

| Package | Core Dependencies | Optional Dependencies |
|---------|------------------|------------------------|
| ltp | ltp_core, ltp_extension, huggingface_hub | None |
| ltp_core | torch, transformers | pytorch-lightning, datasets, hydra-core (for training) |
| ltp_extension | None (Rust bindings) | None |

Sources: [python/interface/setup.py:19-23](), [python/core/setup.py:19-36]()

This layered dependency structure allows users to install only what they need, with the full installation providing all features and the minimal installation providing just the basic functionality.

---

