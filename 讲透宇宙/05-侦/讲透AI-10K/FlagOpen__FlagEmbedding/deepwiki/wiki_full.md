# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [Tutorials/README.md](Tutorials/README.md)
- [Tutorials/tutorial_map.png](Tutorials/tutorial_map.png)
- [setup.py](setup.py)

</details>



FlagEmbedding is a comprehensive toolkit designed for text retrieval and Retrieval-Augmented Generation (RAG) applications. Developed by BAAI (Beijing Academy of Artificial Intelligence), it provides a collection of embedding models and reranking models (collectively known as BGE - BAAI General Embedding) along with systems for inference, fine-tuning, and evaluation.

This document provides a high-level overview of the FlagEmbedding system, its architecture, components, and typical use cases. For detailed information about specific components like embedder models, see [Embedder Models](#2), reranker models, see [Reranker Models](#3), or fine-tuning, see [Fine-tuning](#5).

## System Architecture

FlagEmbedding consists of several interconnected components that work together to enable efficient text retrieval and reranking capabilities.

```mermaid
graph TD
    subgraph "FlagEmbedding Toolkit"
        Embedders["Embedder Models"] --- Rerankers["Reranker Models"]
        Embedders --> Inference["Inference"]
        Rerankers --> Inference
        Embedders --> Finetune["Fine-tuning"]
        Rerankers --> Finetune
        Embedders --> Evaluation["Evaluation"]
        Rerankers --> Evaluation
    end

    subgraph "BGE Model Variants"
        BGE_Base["BGE v1/v1.5"] --> Embedders
        BGE_M3["BGE-M3"] --> Embedders
        BGE_ICL["BGE-ICL"] --> Embedders
        BGE_Reranker["BGE-Reranker"] --> Rerankers
        BGE_Reranker_v2["BGE-Reranker-v2"] --> Rerankers
        BGE_VL["BGE-VL"] --> Embedders
    end

    subgraph "Applications"
        RAG["Retrieval-Augmented Generation"]
        Search["Semantic Search"]
        Clustering["Text Clustering"]
    end

    Inference --> RAG
    Inference --> Search
    Inference --> Clustering
```

Sources:
- [README.md:39-48]()
- [README.md:87-114]()

## Key Components

### Embedder Models

Embedder models convert text into vector representations (embeddings) that capture semantic meaning, allowing for efficient similarity comparison. FlagEmbedding offers several types:

| Model Type | Description | Examples |
|------------|-------------|----------|
| BGE v1/v1.5 | Standard embedding models for text-to-vector conversion | `BAAI/bge-large-en-v1.5`, `BAAI/bge-base-zh-v1.5` |
| BGE-M3 | Multi-functional (dense, sparse, multi-vector), multi-lingual (100+ languages), multi-granularity (up to 8192 tokens) model | `BAAI/bge-m3` |
| BGE-ICL | Embedding model with in-context learning capabilities | `BAAI/bge-en-icl` |
| BGE-VL | Multimodal embedding models supporting visual search | `BGE-VL` series |

For details, see [Models Overview](#1.3).

Sources:
- [README.md:45-45]()
- [README.md:53-54]()
- [README.md:66-68]()
- [FlagEmbedding/inference/embedder/model_mapping.py:42-111]()

### Reranker Models

Reranker models refine search results by scoring document-query pairs directly, providing more accurate ranking but at higher computational cost:

| Model Type | Description | Examples |
|------------|-------------|----------|
| Base Rerankers | Standard cross-encoder models | `BAAI/bge-reranker-large`, `BAAI/bge-reranker-base` |
| LLM Rerankers | Rerankers based on large language models | `BAAI/bge-reranker-v2-gemma` |
| Specialized Rerankers | Optimized for specific use cases (layerwise, lightweight) | `BAAI/bge-reranker-v2-minicpm-layerwise`, `BAAI/bge-reranker-v2.5-gemma2-lightweight` |

For details, see [Models Overview](#1.3).

Sources:
- [README.md:55-55]()
- [README.md:64-64]()
- [FlagEmbedding/inference/reranker/model_mapping.py:31-75]()

### Core System Design

The FlagEmbedding system architecture is built around a set of abstract classes that define interfaces for different model types, with concrete implementations for specific model variants. The `FlagAutoModel` and `FlagAutoReranker` classes provide a convenient way to load models using a registry system.

```mermaid
flowchart TB
    subgraph "Core Interfaces [FlagEmbedding/abc/inference.py]"
        AbsEmbedder["AbsEmbedder"]
        AbsReranker["AbsReranker"]
    end
    
    subgraph "Model Loading System"
        FlagAutoModel["FlagAutoModel [inference/auto_embedder.py]"]
        FlagAutoReranker["FlagAutoReranker [inference/auto_reranker.py]"]
        EMBED_MAP["AUTO_EMBEDDER_MAPPING [inference/embedder/model_mapping.py]"]
        RERANK_MAP["AUTO_RERANKER_MAPPING [inference/reranker/model_mapping.py]"]
    end
    
    subgraph "Concrete Embedders [FlagEmbedding/inference/embedder/]"
        FlagModel["FlagModel (Encoder-only)"]
        BGEM3FlagModel["BGEM3FlagModel (M3)"]
        FlagLLMModel["FlagLLMModel (Decoder-only)"]
        FlagICLModel["FlagICLModel (ICL)"]
        FlagPseudoMoEModel["FlagPseudoMoEModel (MoE)"]
    end
    
    subgraph "Concrete Rerankers [FlagEmbedding/inference/reranker/]"
        FlagReranker["FlagReranker (Base)"]
        FlagLLMReranker["FlagLLMReranker (LLM)"]
        LayerWise["LayerWiseFlagLLMReranker"]
        LightWeight["LightWeightFlagLLMReranker"]
    end
    
    FlagAutoModel -- "uses" --> EMBED_MAP
    EMBED_MAP -- "instantiates" --> FlagModel
    EMBED_MAP -- "instantiates" --> BGEM3FlagModel
    
    FlagAutoReranker -- "uses" --> RERANK_MAP
    RERANK_MAP -- "instantiates" --> FlagReranker
    RERANK_MAP -- "instantiates" --> FlagLLMReranker
```

For details, see [Architecture](#1.1).

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-115]()
- [FlagEmbedding/inference/auto_reranker.py:14-81]()
- [FlagEmbedding/inference/embedder/model_mapping.py:18-24]()
- [FlagEmbedding/inference/reranker/model_mapping.py:17-22]()

## Typical Workflow: RAG Pipeline

A typical Retrieval-Augmented Generation (RAG) pipeline using FlagEmbedding involves several steps:

```mermaid
graph LR
    subgraph "RAG Pipeline"
        Query["User Query"] --> QueryEmb["Query Embedding"]
        Corpus["Document Corpus"] --> CorpusEmb["Corpus Embeddings"]
        QueryEmb --> Similarity["Similarity Calculation"]
        CorpusEmb --> Similarity
        Similarity --> TopK["Top-K Retrieved Documents"]
        TopK --> Reranking["Reranker"]
        Reranking --> RerankedResults["Reranked Results"]
        RerankedResults --> LLM["Large Language Model"]
        LLM --> Answer["Generated Answer"]
    end
    
    subgraph "FlagEmbedding Components"
        FAM["FlagAutoModel.from_finetuned()"] -.-> QueryEmb
        FAM -.-> CorpusEmb
        FAR["FlagAutoReranker.from_finetuned()"] -.-> Reranking
    end
```

Sources:
- [Tutorials/README.md:59-73]()
- [FlagEmbedding/inference/auto_embedder.py:23-37]()
- [FlagEmbedding/inference/auto_reranker.py:24-31]()

1. **Embedding Generation**: Convert queries and documents into vector representations using `FlagAutoModel`.
2. **Initial Retrieval**: Find the most similar documents based on vector similarity (often using indexing tools like Faiss).
3. **Reranking**: Refine the top-k results using a more precise but computationally intensive reranker via `FlagAutoReranker`.
4. **LLM Integration**: Feed the most relevant documents to an LLM to generate a response.

## Installation and Quick Start

### Installation

The toolkit can be installed via pip, with an optional `finetune` group for training dependencies like `deepspeed`.

```bash
# Basic installation for inference and evaluation
pip install -U FlagEmbedding

# Installation with fine-tuning capability
pip install -U FlagEmbedding[finetune]
```

For details, see [Installation & Quick Start](#1.2).

Sources:
- [README.md:87-96]()
- [setup.py:27-29]()

### Quick Usage Example

Here's a simple example demonstrating how to encode text with a BGE embedding model:

```python
from FlagEmbedding import FlagAutoModel

# Load the model
model = FlagAutoModel.from_finetuned('BAAI/bge-base-en-v1.5',
                                    query_instruction_for_retrieval="Represent this sentence for searching relevant passages:",
                                    use_fp16=True)

# Encode sentences
sentences = ["I love NLP", "I love machine learning"]
embeddings = model.encode(sentences)
```

Sources:
- [README.md:117-130]()
- [FlagEmbedding/inference/auto_embedder.py:23-37]()

## Additional Capabilities

FlagEmbedding also supports:

1. **Fine-tuning**: Adapt models to custom data and tasks. See [Fine-tuning](#5).
2. **Evaluation**: Assess model performance on various benchmarks. See [Evaluation](#6).
3. **Hard Negative Mining**: Generate challenging negative examples for training using `hn_mine.py`. See [Utilities](#7).
4. **Research Projects**: Specialized models like BGE-Coder, Visualized-BGE, and Long Context LLMs. See [Research Projects](#10).

Sources:
- [README.md:43-48]()
- [Tutorials/README.md:43-57]()
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py:9-38]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [Tutorials/README.md](Tutorials/README.md)
- [Tutorials/tutorial_map.png](Tutorials/tutorial_map.png)
- [setup.py](setup.py)

</details>



This page describes the overall architecture of FlagEmbedding, a comprehensive toolkit for text embeddings and reranking focused on retrieval-augmented LLMs. The architecture is designed to provide a modular and extensible framework for different embedding and reranking models, with unified interfaces for easy use in various downstream applications.

## System Architecture Overview

FlagEmbedding is built around a set of abstract base classes that define the interfaces for core functionalities: inference (embedding generation and reranking), fine-tuning, and evaluation. These base classes are extended by concrete implementations for different model types.

```mermaid
graph TD
    subgraph "Core System"
        direction TB
        AbsClasses["Abstract Base Classes"] --> Auto["Auto Model Loading"]
        AbsClasses --> InferenceSystem["Inference System"]
        AbsClasses --> EvaluationFramework["Evaluation Framework"]
        AbsClasses --> FinetuningSystem["Fine-tuning System"]
    end
    
    subgraph "Model Implementations"
        direction TB
        EncoderModels["Encoder-Only Models"] --> FlagModel["FlagModel"]
        EncoderModels --> BGEM3FlagModel["BGEM3FlagModel"]
        DecoderModels["Decoder-Only Models"] --> FlagLLMModel["FlagLLMModel"]
        DecoderModels --> FlagICLModel["FlagICLModel"]
        RerankerModels["Reranker Models"] --> FlagReranker["FlagReranker"]
        RerankerModels --> FlagLLMReranker["FlagLLMReranker"]
        RerankerModels --> LightWeightFlagLLMReranker["LightWeightFlagLLMReranker"]
        RerankerModels --> LayerWiseFlagLLMReranker["LayerWiseFlagLLMReranker"]
    end
    
    AbsClasses --"Implements"--> EncoderModels
    AbsClasses --"Implements"--> DecoderModels
    AbsClasses --"Implements"--> RerankerModels
    
    Auto --> Applications
    InferenceSystem --> Applications
    
    subgraph "Applications"
        RAG["Retrieval-Augmented Generation"]
        Search["Semantic Search"]
        Research["Research Projects"]
    end
```

Sources:
- [README.md:39-48]()
- [FlagEmbedding/inference/embedder/model_mapping.py:10-24]()
- [FlagEmbedding/inference/reranker/model_mapping.py:10-22]()

## Abstract Base Classes (ABC)

The toolkit uses an abstraction layer to ensure consistent behavior across different model backbones (BERT, Gemma, Llama, etc.).

### Inference Abstractions
These classes define the standard interface for generating embeddings and computing reranking scores.
- `AbsEmbedder`: Defines `encode()`, `encode_queries()`, and `encode_corpus()`.
- `AbsReranker`: Defines `compute_score()`.

### Fine-tuning Abstractions
The fine-tuning system is built on top of the HuggingFace `Trainer` but abstracts the data loading and model wrapping logic.
- `AbsEmbedderTrainDataset`: Handles JSONL loading, hard negative sampling, and instruction formatting [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:23-34]().
- `AbsRerankerTrainDataset`: Manages query-passage pair preparation for cross-encoders [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:23-34]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:23-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:23-177]()
- [FlagEmbedding/__init__.py:1-2]()

## Concrete Model Implementations

FlagEmbedding implements several types of models, categorized by their architecture and functionality:

### Embedder Models
The embedder implementations handle different pooling strategies and multi-vector capabilities.

| Class Name | Architecture | Pooling Method | Key Feature |
| :--- | :--- | :--- | :--- |
| `FlagModel` | Encoder-only | `CLS` or `MEAN` | Standard BGE v1.5 models [FlagEmbedding/inference/embedder/model_mapping.py:19-19]() |
| `BGEM3FlagModel` | Encoder-only | `CLS` | Dense, Sparse, and ColBERT retrieval [FlagEmbedding/inference/embedder/model_mapping.py:20-20]() |
| `FlagLLMModel` | Decoder-only | `LAST_TOKEN` | LLM-based embeddings (e.g., Gemma, Qwen) [FlagEmbedding/inference/embedder/model_mapping.py:21-21]() |
| `FlagICLModel` | Decoder-only | `LAST_TOKEN` | In-Context Learning for embeddings [FlagEmbedding/inference/embedder/model_mapping.py:22-22]() |
| `FlagPseudoMoEModel`| Decoder-only | `LAST_TOKEN` | Experimental MoE-based embedding [FlagEmbedding/inference/embedder/model_mapping.py:23-23]() |

Sources:
- [FlagEmbedding/inference/embedder/model_mapping.py:10-24]()
- [FlagEmbedding/inference/embedder/__init__.py:1-12]()

### Reranker Models
Rerankers are implemented as Cross-Encoders, processing query-document pairs simultaneously.

| Class Name | Description |
| :--- | :--- |
| `FlagReranker` | Standard encoder-only cross-encoder [FlagEmbedding/inference/reranker/model_mapping.py:18-18](). |
| `FlagLLMReranker` | Decoder-only reranker using the "Yes/No" token probability [FlagEmbedding/inference/reranker/model_mapping.py:19-19](). |
| `LayerWiseFlagLLMReranker`| Optimized LLM reranker that can output scores from intermediate layers [FlagEmbedding/inference/reranker/model_mapping.py:20-20](). |
| `LightWeightFlagLLMReranker`| Supports token compression and layerwise operations for efficiency [FlagEmbedding/inference/reranker/model_mapping.py:21-21](). |

Sources:
- [FlagEmbedding/inference/reranker/model_mapping.py:10-22]()

## Auto Model Loading System

To simplify usage, the toolkit provides `FlagAutoModel` and `FlagAutoReranker`. These classes use a registry to map model names to their corresponding implementation classes and default configurations (like pooling methods and instruction formats).

```mermaid
flowchart LR
    subgraph "Registry Logic"
        direction TB
        Name["Model Name/Path"] --> Map{"Check Mapping"}
        Map -->|"bge-m3"| M3Config["BGEM3FlagModel + CLS"]
        Map -->|"bge-en-icl"| ICLConfig["FlagICLModel + LAST_TOKEN"]
        Map -->|"Custom/Other"| DefaultConfig["FlagModel + CLS"]
    end
    
    subgraph "Instantiation"
        direction TB
        M3Config --> Loader["FlagAutoModel.from_finetuned"]
        ICLConfig --> Loader
        DefaultConfig --> Loader
        Loader --> Instance["Concrete Model Instance"]
    end
```

The mapping is defined in `AUTO_EMBEDDER_MAPPING` [FlagEmbedding/inference/embedder/model_mapping.py:42-111]() and `AUTO_RERANKER_MAPPING` [FlagEmbedding/inference/reranker/model_mapping.py:31-75]().

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-115]()
- [FlagEmbedding/inference/auto_reranker.py:14-81]()
- [FlagEmbedding/inference/embedder/model_mapping.py:34-111]()

## Fine-tuning Architecture

The fine-tuning subsystem is designed for high-throughput training with support for advanced techniques like DeepSpeed and Knowledge Distillation.

```mermaid
flowchart TD
    Data["JSONL Training Data"] --> Dataset["AbsEmbedderTrainDataset"]
    Dataset --> Collator["AbsEmbedderCollator"]
    
    subgraph "Training Pipeline"
        Collator --> Trainer["AbsEmbedderTrainer"]
        Trainer --> Model["AbsEmbedderModel"]
        Model --> Loss["Contrastive Loss / Distillation Loss"]
    end
    
    subgraph "Features"
        HardNegs["Hard Negative Mining"] -.-> Data
        TeacherScores["Teacher Scores (Distillation)"] -.-> Data
    end
```

The data flow in `AbsEmbedderTrainDataset` handles:
1. **Query Instructions**: Formats queries using `query_instruction_format` [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:110-114]().
2. **Negative Sampling**: Randomly selects negatives from the provided `neg` list based on `train_group_size` [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:124-132]().
3. **Distillation**: If enabled, it loads `pos_scores` and `neg_scores` to compute KL-divergence loss against a teacher model [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:133-141]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:23-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:23-177]()
- [setup.py:27-29]()

## Evaluation and Research

FlagEmbedding is not just a library but a research ecosystem. The architecture extends into specialized projects:

- **BGE-M3**: Unifies dense, sparse (lexical), and multi-vector (ColBERT) retrieval [README.md:66-68]().
- **Long LLM**: Includes `Activation-Beacon` and `LongLLM QLoRA` for extending context windows [README.md:63-69]().
- **Visualized-BGE**: Equips BGE with visual capabilities for hybrid image-text data [README.md:65-65]().
- **BGE-VL**: State-of-the-art multimodal embedding models [README.md:45-45]().

The evaluation framework supports standard benchmarks like MTEB, C-MTEB, and AIR-Bench [README.md:62-62]().

Sources:
- [README.md:43-83]()
- [Tutorials/README.md:43-57]()

---

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [Tutorials/README.md](Tutorials/README.md)
- [Tutorials/quick_start.ipynb](Tutorials/quick_start.ipynb)
- [Tutorials/tutorial_map.png](Tutorials/tutorial_map.png)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/FAQ/index.rst](docs/source/FAQ/index.rst)
- [docs/source/Introduction/embedder.rst](docs/source/Introduction/embedder.rst)
- [docs/source/Introduction/index.rst](docs/source/Introduction/index.rst)
- [docs/source/Introduction/installation.rst](docs/source/Introduction/installation.rst)
- [docs/source/Introduction/quick_start.rst](docs/source/Introduction/quick_start.rst)
- [docs/source/Introduction/reranker.rst](docs/source/Introduction/reranker.rst)
- [docs/source/bge/bge_m3.rst](docs/source/bge/bge_m3.rst)
- [docs/source/bge/bge_reranker.rst](docs/source/bge/bge_reranker.rst)
- [docs/source/bge/bge_v1_v1.5.rst](docs/source/bge/bge_v1_v1.5.rst)
- [docs/source/community/index.rst](docs/source/community/index.rst)
- [docs/source/tutorial/index.rst](docs/source/tutorial/index.rst)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing the FlagEmbedding library and getting started with basic operations. FlagEmbedding is a toolkit for text embedding models and rerankers, primarily used for retrieval and RAG (Retrieval-Augmented Generation) applications. For detailed information about specific models, see [Models Overview](#1.3).

## Installation Options

FlagEmbedding can be installed using `pip` or directly from the source code, with options to include or exclude fine-tuning dependencies based on your needs.

```mermaid
flowchart TD
    start["Choose Installation Method"]
    pip["Use pip"]
    source["Install from source"]
    basic["Basic installation<br>(Inference only)"]
    finetune["Full installation<br>(Inference + Fine-tuning)"]
    dev["Development installation<br>(Editable mode)"]
    prod["Production installation"]
    
    start --> pip
    start --> source
    pip --> basic
    pip --> finetune
    source --> dev
    source --> prod
    
    basic --> |"pip install -U FlagEmbedding"| end["Ready to use"]
    finetune --> |"pip install -U FlagEmbedding[finetune]"| end
    prod --> |"pip install .<br>or<br>pip install .[finetune]"| end
    dev --> |"pip install -e .<br>or<br>pip install -e .[finetune]"| end
```

Sources: [README.md:87-114](), [setup.py:6-30](), [docs/source/Introduction/installation.rst:1-46]()

### Using pip

If you only need to use models for inference (not fine-tuning):

```bash
pip install -U FlagEmbedding
```

If you want to fine-tune the models, use the `finetune` extra, which adds dependencies like `deepspeed` and `flash-attn`:

```bash
pip install -U FlagEmbedding[finetune]
```

### Install from source

Clone the repository and install using `setup.py` [setup.py:6-30]():

```bash
git clone https://github.com/FlagOpen/FlagEmbedding.git
cd FlagEmbedding
# For inference only:
pip install .
# For fine-tuning capability:
pip install .[finetune]
```

For development in editable mode:

```bash
# For inference only:
pip install -e .
# For fine-tuning capability:
pip install -e .[finetune]
```

### PyTorch-CUDA

If you want to use CUDA GPUs during inference and fine-tuning, make sure to install an appropriate version of PyTorch with CUDA support from the [official site](https://pytorch.org/get-started/locally/).

Sources: [README.md:87-114](), [docs/source/Introduction/installation.rst:45-48]()

## Dependencies

The main dependencies of FlagEmbedding as defined in `setup.py` [setup.py:16-30]() include:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| `torch` | 1.6.0 | Deep learning framework |
| `transformers` | 4.44.2 | Transformer models (supports < 6.0.0) |
| `datasets` | 2.19.0 | Dataset handling |
| `accelerate` | 0.20.1 | Distributed training and inference |
| `sentence_transformers` | - | Sentence embedding utilities |
| `peft` | - | Parameter-efficient fine-tuning (LoRA, etc.) |
| `ir-datasets` | - | Retrieval dataset loading |

Additional dependencies for the `finetune` group:
- `deepspeed`
- `flash-attn`

Sources: [setup.py:16-30]()

## Quick Start

The following examples demonstrate how to use FlagEmbedding for basic tasks using the high-level API.

### Loading a Model

FlagEmbedding provides a convenient `FlagAutoModel` class that automatically loads the appropriate model class based on the model name.

```python
from FlagEmbedding import FlagAutoModel

# Load a standard BGE v1.5 model
model = FlagAutoModel.from_finetuned('BAAI/bge-base-en-v1.5',
                                     query_instruction_for_retrieval="Represent this sentence for searching relevant passages:",
                                     use_fp16=True)
```

### Generating Embeddings

Once you've loaded a model, you can generate embeddings for text. For retrieval tasks, it is recommended to add instructions for short queries [docs/source/FAQ/index.rst:19-24]().

```python
sentences_1 = ["I love NLP", "I love machine learning"]
sentences_2 = ["I love BGE", "I love text retrieval"]
embeddings_1 = model.encode(sentences_1)
embeddings_2 = model.encode(sentences_2)
```

### Computing Similarity

You can compute the similarity between embeddings using the inner product:

```python
similarity = embeddings_1 @ embeddings_2.T
print(similarity)
```

Sources: [README.md:116-149](), [docs/source/Introduction/quick_start.rst:1-35]()

## Model Types and Loading System

FlagEmbedding maps Hugging Face model IDs to specific internal classes to handle different architectures (Encoder-only, Decoder-only, M3, ICL).

```mermaid
flowchart TD
    user["User Application"] --> FlagAutoModel["FlagAutoModel.from_finetuned()"]
    user --> FlagAutoReranker["FlagAutoReranker.from_finetuned()"]
    
    FlagAutoModel --> AUTO_EMBEDDER_MAPPING["Internal Registry (Embedders)"]
    FlagAutoReranker --> AUTO_RERANKER_MAPPING["Internal Registry (Rerankers)"]
    
    AUTO_EMBEDDER_MAPPING --> FlagModel["FlagModel<br>(BGE v1/v1.5)"]
    AUTO_EMBEDDER_MAPPING --> BGEM3FlagModel["BGEM3FlagModel<br>(BGE-M3)"]
    AUTO_EMBEDDER_MAPPING --> FlagICLModel["FlagICLModel<br>(BGE-ICL)"]
    
    AUTO_RERANKER_MAPPING --> FlagReranker["FlagReranker<br>(Encoder-only)"]
    AUTO_RERANKER_MAPPING --> FlagLLMReranker["FlagLLMReranker<br>(Decoder-only)"]
    AUTO_RERANKER_MAPPING --> LayerWiseReranker["LayerWiseFlagLLMReranker"]
```

Sources: [docs/source/bge/bge_m3.rst:106-124](), [docs/source/bge/bge_v1_v1.5.rst:51-99](), [docs/source/bge/bge_reranker.rst:21-37]()

### Embedder Examples

#### BGE-M3 Model (Multi-Functionality)
BGE-M3 supports dense, sparse (lexical), and multi-vector (ColBERT) retrieval modes [docs/source/bge/bge_m3.rst:5-9]().

```python
from FlagEmbedding import BGEM3FlagModel

model = BGEM3FlagModel('BAAI/bge-m3')
sentences = ["What is BGE M3?", "Definition of BM25"]

# Get all three output types simultaneously
output = model.encode(sentences, return_dense=True, return_sparse=True, return_colbert_vecs=True)
dense = output['dense_vecs']
sparse = output['lexical_weights']
multiv = output['colbert_vecs']
```

Sources: [docs/source/bge/bge_m3.rst:106-124]()

### Reranker Examples

#### Base Reranker (Cross-Encoder)
Rerankers jointly encode query-passage pairs for higher accuracy than bi-encoders [docs/source/Introduction/reranker.rst:8-12]().

```python
from FlagEmbedding import FlagReranker

reranker = FlagReranker('BAAI/bge-reranker-base', use_fp16=True)
# Score a single pair
score = reranker.compute_score(['query', 'passage'])
# Normalize the score to [0,1] using sigmoid
score = reranker.compute_score(['query', 'passage'], normalize=True)
```

#### LLM-based Reranker
Supports larger inputs and improved performance using decoder-only backbones.

```python
from FlagEmbedding import FlagLLMReranker

reranker = FlagLLMReranker('BAAI/bge-reranker-v2-gemma', use_fp16=True)
score = reranker.compute_score(['query', 'passage'])
```

Sources: [docs/source/bge/bge_reranker.rst:21-37](), [README.md:64-68]()

## Device Selection

By default, FlagEmbedding will automatically use all available CUDA devices [docs/source/FAQ/index.rst:29-30]().

### Controlling Device Usage

```python
# Use CPU only via environment variable
import os
os.environ['CUDA_VISIBLE_DEVICES'] = ''

# Or specify during model initialization (if supported by specific class)
from FlagEmbedding import FlagModel
model = FlagModel('BAAI/bge-base-en-v1.5', devices='cpu')

# Use a specific GPU
model = FlagModel('BAAI/bge-base-en-v1.5', devices='cuda:0')
```

Sources: [docs/source/FAQ/index.rst:26-38]()

## Common Issues

### Hugging Face Connection Issues
If you encounter network issues when connecting to Hugging Face, set the `HF_ENDPOINT` to a mirror [docs/source/FAQ/index.rst:10-18]():

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### Precision Discrepancies
The `encode` function uses FP16 by default if a GPU is available. To ensure consistent results with CPU (which uses FP32), set `use_fp16=False` [docs/source/FAQ/index.rst:33-38]().

### Performance Overhead
For single sentences, multi-GPU processing might be slower than CPU/single-GPU due to multi-process startup overhead [docs/source/FAQ/index.rst:26-31]().

Sources: [docs/source/FAQ/index.rst:10-62]()

---

# Page: Models Overview

# Models Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [Tutorials/1_Embedding/1.2.6_BGE_VL.ipynb](Tutorials/1_Embedding/1.2.6_BGE_VL.ipynb)
- [Tutorials/1_Embedding/1.2.7_BGE_Code_v1.ipynb](Tutorials/1_Embedding/1.2.7_BGE_Code_v1.ipynb)
- [Tutorials/README.md](Tutorials/README.md)
- [Tutorials/tutorial_map.png](Tutorials/tutorial_map.png)
- [docs/source/Introduction/similarity.rst](docs/source/Introduction/similarity.rst)
- [docs/source/bge/bge_code.rst](docs/source/bge/bge_code.rst)
- [docs/source/bge/bge_vl.rst](docs/source/bge/bge_vl.rst)
- [docs/source/bge/index.rst](docs/source/bge/index.rst)
- [imgs/cir_candi_1.png](imgs/cir_candi_1.png)
- [imgs/cir_candi_2.png](imgs/cir_candi_2.png)
- [imgs/cir_query.png](imgs/cir_query.png)
- [research/BGE_M3/README.md](research/BGE_M3/README.md)
- [research/C_MTEB/README.md](research/C_MTEB/README.md)
- [research/LM_Cocktail/README.md](research/LM_Cocktail/README.md)
- [research/baai_general_embedding/README.md](research/baai_general_embedding/README.md)
- [research/llm_reranker/README.md](research/llm_reranker/README.md)
- [research/reranker/README.md](research/reranker/README.md)
- [setup.py](setup.py)

</details>



This page provides a technical overview of the embedding and reranker models available in the FlagEmbedding repository. It details model architectures, capabilities, and relationships within the codebase. BGE (BAAI General Embedding) focuses on the retrieval-augmented generation (RAG) ecosystem, offering a spectrum of models from lightweight encoder-only structures to massive multi-modal large language models.

## Model Families

### Diagram: BGE Model Family Overview

```mermaid
graph TD
    ["BGE_Toolkit"] --> ["Embedder_Models"]
    ["BGE_Toolkit"] --> ["Reranker_Models"]
    
    subgraph "Embedders"
    ["Embedder_Models"] --> ["Encoder_Only"]
    ["Embedder_Models"] --> ["Decoder_Only_LLM"]
    ["Embedder_Models"] --> ["Multi_Modal_VL"]
    
    ["Encoder_Only"] --> ["BGE_Base_v1_v1.5"]
    ["Encoder_Only"] --> ["BGE_M3_Dense_Sparse_ColBERT"]
    
    ["Decoder_Only_LLM"] --> ["BGE_EN_ICL"]
    ["Decoder_Only_LLM"] --> ["BGE_Multilingual_Gemma2"]
    ["Decoder_Only_LLM"] --> ["BGE_Code_v1"]
    
    ["Multi_Modal_VL"] --> ["BGE_VL_CLIP"]
    ["Multi_Modal_VL"] --> ["BGE_VL_MLLM"]
    end
    
    subgraph "Rerankers"
    ["Reranker_Models"] --> ["Cross_Encoder_Base"]
    ["Reranker_Models"] --> ["LLM_Rerankers"]
    
    ["LLM_Rerankers"] --> ["Layerwise_Rerankers"]
    ["LLM_Rerankers"] --> ["Lightweight_Rerankers"]
    end
```

Sources: [README.md:175-201](), [README_zh.md:39-48](), [docs/source/bge/index.rst:10-25]()

### Embedder Models

Embedder models convert text, code, or images into vector representations for similarity search.

#### BGE Base Models (v1, v1.5)
Encoder-only models based on BERT architectures. Version 1.5 improves similarity distribution (interval [0.6, 1]) and retrieval without instructions [research/baai_general_embedding/README.md:40-44]().
*   **Architectures**: `large`, `base`, `small`.
*   **Pooling**: Uses the last hidden state of the `[CLS]` token [research/baai_general_embedding/README.md:8-10]().

#### BGE-M3 Models
M3 stands for **M**ulti-linguality (100+ languages), **M**ulti-granularities (up to 8192 tokens), and **M**ulti-Functionality (Dense, Lexical/Sparse, and Multi-vector/ColBERT) [README.md:66-68]().

#### In-Context Learning (ICL) Models
`bge-en-icl` incorporates in-context learning by providing task-relevant query-response examples to encode semantically richer queries [README.md:53-53]().

#### BGE-VL (Visualized BGE)
Supports multi-modal retrieval (text-to-image, image-to-text, image&prompt-to-image).
*   **BGE-VL-CLIP**: Uses score-fusion of visual and text encoder outputs [docs/source/bge/bge_vl.rst:26-28]().
*   **BGE-VL-MLLM**: Based on LLaVA-1.6; uses the normalized last hidden state of the `[EOS]` token as the embedding [docs/source/bge/bge_vl.rst:65-75]().

#### BGE-Code
`bge-code-v1` is an LLM-based model (Qwen-2.5-Coder backbone) supporting code retrieval across 20 programming languages [docs/source/bge/bge_code.rst:4-7](), [Tutorials/1_Embedding/1.2.7_BGE_Code_v1.ipynb:39-39]().

Sources: [README.md:45-70](), [docs/source/bge/bge_vl.rst:1-20](), [docs/source/bge/bge_code.rst:1-13]()

### Reranker Models

Rerankers use query-document pairs as input and output a relevance score.

*   **Base Rerankers**: Encoder-only cross-encoders (e.g., `bge-reranker-v2-m3`) [research/llm_reranker/README.md:19-21]().
*   **LLM Rerankers**: Decoder-only models (e.g., `bge-reranker-v2-gemma`) that use a Yes/No classification approach [research/llm_reranker/README.md:22-23]().
*   **Layerwise Rerankers**: Allows selecting specific layers (e.g., 8-40) for scoring to accelerate inference [research/llm_reranker/README.md:23-23]().
*   **Lightweight Rerankers**: Supports token compression and layerwise operations to save resources [README.md:55-55]().

Sources: [research/llm_reranker/README.md:10-34](), [README.md:55-55]()

## Implementation Architecture

### Diagram: Code Entity Space Association

This diagram maps the natural language model types to the specific classes and registration dictionaries found in the `FlagEmbedding` source code.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
    ["Dense_Retriever"]
    ["M3_Retriever"]
    ["LLM_Embedder"]
    ["Cross_Encoder"]
    end

    subgraph "Code_Entity_Space"
    ["FlagModel"]
    ["BGEM3FlagModel"]
    ["FlagLLMModel"]
    ["FlagReranker"]
    ["FlagAutoModel"]
    ["FlagAutoReranker"]
    end

    ["Dense_Retriever"] --> ["FlagModel"]
    ["M3_Retriever"] --> ["BGEM3FlagModel"]
    ["LLM_Embedder"] --> ["FlagLLMModel"]
    ["Cross_Encoder"] --> ["FlagReranker"]

    ["FlagAutoModel"] -- "loads via" --> ["AUTO_EMBEDDER_MAPPING"]
    ["FlagAutoReranker"] -- "loads via" --> ["AUTO_RERANKER_MAPPING"]
```

Sources: [FlagEmbedding/inference/embedder/model_mapping.py:10-22](), [FlagEmbedding/inference/reranker/model_mapping.py:10-22](), [setup.py:16-29]()

### Model Loading System

The toolkit uses a factory pattern to load models based on their HuggingFace repository ID or local path.

#### FlagAutoModel
Used to instantiate embedders. It maps model strings to specific classes in `AUTO_EMBEDDER_MAPPING`.
```python
from FlagEmbedding import FlagAutoModel
model = FlagAutoModel.from_finetuned('BAAI/bge-base-en-v1.5')
```
Sources: [README_zh.md:118-124]()

#### FlagAutoReranker
Used to instantiate rerankers. It identifies if a model is encoder-only or decoder-only and applies the correct logic from `AUTO_RERANKER_MAPPING`.
```python
from FlagEmbedding import FlagReranker, FlagLLMReranker
# Standard Reranker
reranker = FlagReranker('BAAI/bge-reranker-v2-m3')
# LLM Reranker
llm_reranker = FlagLLMReranker('BAAI/bge-reranker-v2-gemma')
```
Sources: [research/llm_reranker/README.md:47-70]()

## Model Capabilities and Data Flow

### Diagram: Retrieval Pipeline Data Flow

This diagram illustrates how data flows through the different model types in a standard RAG pipeline, utilizing the specific classes provided by the library.

```mermaid
sequenceDiagram
    participant U as "User Query"
    participant E as "FlagAutoModel (Embedder)"
    participant V as "Vector DB (Faiss/Milvus)"
    participant R as "FlagAutoReranker (Reranker)"

    U->>E: "encode_queries()"
    E->>U: "Dense/Sparse Vectors"
    U->>V: "Search top-k"
    V->>U: "Candidate Passages"
    U->>R: "compute_score([query, passage])"
    R->>U: "Relevance Scores (Logits)"
```

Sources: [Tutorials/README.md:31-73](), [research/baai_general_embedding/README.md:98-105](), [research/llm_reranker/README.md:50-51]()

### Summary Table

| Model Type | Core Class | Primary Use Case | Languages |
| :--- | :--- | :--- | :--- |
| **Base Embedder** | `FlagModel` | General text retrieval | EN, ZH |
| **M3 Embedder** | `BGEM3FlagModel` | Multi-lingual/Multi-vector | 100+ |
| **LLM Embedder** | `FlagLLMModel` | Complex semantic retrieval | Multilingual |
| **ICL Embedder** | `FlagICLModel` | Few-shot retrieval tasks | EN |
| **VL Embedder** | `AutoModel` (Remote) | Multi-modal / Image search | EN |
| **Base Reranker** | `FlagReranker` | Efficient top-k refinement | EN, ZH, Multi |
| **LLM Reranker** | `FlagLLMReranker` | High-precision reranking | Multilingual |
| **Layerwise** | `LayerWiseFlagLLMReranker` | Inference-speed optimization | EN, ZH |

Sources: [README.md:175-201](), [docs/source/bge/bge_vl.rst:8-20](), [research/llm_reranker/README.md:17-24](), [docs/source/bge/bge_code.rst:9-13]()

---

# Page: Embedder Models

# Embedder Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)

</details>



Embedder models in FlagEmbedding are neural network-based systems that convert text into vector representations (embeddings) for semantic search, retrieval, and clustering tasks. This page documents the various embedder model architectures supported by the toolkit, their capabilities, and how they relate to each other. For information about reranker models, see [Reranker Models](#3).

## Core Concepts and Architecture

Embedder models transform text inputs into numerical vectors that capture semantic meaning. FlagEmbedding provides several types of embedder models with different capabilities. All inference embedder classes inherit from the abstract base class `AbsEmbedder` [FlagEmbedding/abc/inference/AbsEmbedder.py:24](), which defines the common interface for encoding queries and corpus.

```mermaid
classDiagram
    class AbsEmbedder {
        <<abstract>>
        +encode_queries(queries)
        +encode_corpus(corpus)
        +encode(sentences)
        +get_detailed_instruct(format, instruction, sentence)
    }

    class BaseEmbedder {
        +pooling_method: str
        +model: AutoModel
        +tokenizer: AutoTokenizer
    }

    class M3Embedder {
        +compute_lexical_matching_score()
        +convert_id_to_token()
    }

    class BaseLLMEmbedder {
        +pooling_method: "last_token"
    }

    class ICLLLMEmbedder {
        +set_examples(examples)
        +get_detailed_example()
    }

    AbsEmbedder <|-- BaseEmbedder
    AbsEmbedder <|-- M3Embedder
    AbsEmbedder <|-- BaseLLMEmbedder
    BaseLLMEmbedder <|-- ICLLLMEmbedder
```

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:24-180](), [FlagEmbedding/inference/embedder/encoder_only/base.py:11-60](), [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-110](), [FlagEmbedding/inference/embedder/decoder_only/base.py:32-108](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-128]().

## Embedder Model Types

FlagEmbedding provides four main types of embedder models, each with distinct characteristics:

```mermaid
graph TD
    subgraph "Embedder Model Types"
        BGEBase["BGE Base Models\n(Encoder-Only)"]
        BGEM3["BGE-M3 Models\n(Multi-Functionality)"]
        BGELLM["LLM-Based Models\n(Decoder-Only)"]
        BGEICL["In-Context Learning Models\n(ICL)"]
    end
    
    BGEBase --> Features1["Single dense vector\nCLS/Mean pooling\nEncoder architecture"]
    BGEM3 --> Features2["Multiple embedding types\n(Dense, Sparse, Colbert)\nMulti-lingual (100+ langs)\nLong context (8192 tokens)"]
    BGELLM --> Features3["LLM-based embeddings\nLast-token pooling\nDecoder architecture"]
    BGEICL --> Features4["Few-shot adaptation\nIn-context examples\nTask-specific embeddings"]
```

### BGE Base Models (Encoder-Only)

The standard BGE models (v1, v1.5) are encoder-based transformer models that generate fixed-size dense vector representations. These are implemented via the `BaseEmbedder` class [FlagEmbedding/inference/embedder/encoder_only/base.py:11]().

Key features:
- Single dense vector per text input.
- Default pooling strategy is `cls` [FlagEmbedding/inference/embedder/encoder_only/base.py:38]().
- Efficient for most retrieval use cases.

For details, see [BGE Base Models](#2.1).

### BGE-M3 Models

BGE-M3 represents an advanced embedding architecture supporting multiple retrieval modes. It is implemented in the `M3Embedder` class [FlagEmbedding/inference/embedder/encoder_only/m3.py:20]().
- **Multi-Functionality**: Supports dense, sparse (lexical), and ColBERT-style embeddings [FlagEmbedding/inference/embedder/encoder_only/m3.py:68-70]().
- **Multi-Linguality**: Trained on 100+ languages.
- **Multi-Granularity**: Handles long texts (up to 8192 tokens).

For details, see [BGE-M3 Models](#2.2).

### LLM-Based Embedders

LLM-based embedders use decoder-only language models. These are implemented via `BaseLLMEmbedder` [FlagEmbedding/inference/embedder/decoder_only/base.py:32](). They typically extract the last token's hidden representation as the embedding using `last_token_pool` [FlagEmbedding/inference/embedder/decoder_only/base.py:12-29]().

Key features:
- Uses powerful LLM architectures (e.g., Qwen, Mistral, Gemma).
- Mandatory `last_token` pooling strategy [FlagEmbedding/inference/embedder/decoder_only/base.py:106-107]().
- Deeper semantic understanding and strong cross-lingual capabilities.

### In-Context Learning (ICL) Embedders

ICL embedders allow for few-shot adaptation through examples provided in the prompt. This is implemented in the `ICLLLMEmbedder` class [FlagEmbedding/inference/embedder/decoder_only/icl.py:36]().

Key features:
- Adapts to specific tasks through `examples_for_task` [FlagEmbedding/inference/embedder/decoder_only/icl.py:50]().
- No fine-tuning required; uses `examples_instruction_format` to structure few-shot demonstrations [FlagEmbedding/inference/embedder/decoder_only/icl.py:78]().

For details, see [In-Context Learning Models](#2.3).

## Model Loading and Inference

FlagEmbedding provides a unified interface for loading models through `FlagAutoModel`.

### Auto Model Loading System

The `FlagAutoModel` class [FlagEmbedding/inference/auto_embedder.py:13]() automatically selects the appropriate embedder class based on the model name using a mapping registry.

```mermaid
flowchart TB
    subgraph "FlagAutoModel.from_finetuned()"
        Auto["FlagAutoModel"] --> Map["AUTO_EMBEDDER_MAPPING"]
        Map --> Config["EmbedderConfig"]
        Config --> Class["Model Class Selection"]
    end
    
    subgraph "Inference Classes"
        Class --> Base["FlagModel (Encoder-only)"]
        Class --> M3["BGEM3FlagModel"]
        Class --> LLM["FlagLLMModel"]
        Class --> ICL["FlagICLModel"]
    end
```

The `EmbedderConfig` [FlagEmbedding/inference/embedder/model_mapping.py:34]() stores the `model_class`, `pooling_method`, and `query_instruction_format` for each model.

Sources: [FlagEmbedding/inference/auto_embedder.py:13-115](), [FlagEmbedding/inference/embedder/model_mapping.py:10-245]().

## Pooling Methods

Embedder models use different strategies to convert transformer outputs into fixed-size embeddings, defined in the `PoolingMethod` enum [FlagEmbedding/inference/embedder/model_mapping.py:27]():

| Pooling Method | Description | Suitable Models |
|----------------|-------------|-----------------|
| `cls` | Uses the `[CLS]` token representation | Encoder models (BGE v1.5) |
| `mean` | Average of all token representations | Encoder models (E5, GTE) |
| `last_token` | Uses the final non-padding token | Decoder models (LLM, ICL) |

Sources: [FlagEmbedding/inference/embedder/model_mapping.py:27-30](), [FlagEmbedding/inference/embedder/decoder_only/base.py:12-29]().

## Performance and Device Support

The toolkit supports multiple execution backends. The `get_target_devices` method [FlagEmbedding/abc/inference/AbsEmbedder.py:109]() automatically detects and configures:
- **CUDA**: Standard NVIDIA GPU support.
- **NPU**: Huawei Ascend support via `is_torch_npu_available`.
- **MUSA**: Moore Threads GPU support.
- **MPS**: Apple Silicon support.
- **CPU**: Fallback for environments without accelerators.

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]().

---

# Page: BGE Base Models

# BGE Base Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [Tutorials/1_Embedding/1.2.2_Auto_Embedder.ipynb](Tutorials/1_Embedding/1.2.2_Auto_Embedder.ipynb)
- [Tutorials/1_Embedding/1.2.3_BGE_v1&1.5.ipynb](Tutorials/1_Embedding/1.2.3_BGE_v1&1.5.ipynb)
- [Tutorials/1_Embedding/1.2.4_BGE-M3.ipynb](Tutorials/1_Embedding/1.2.4_BGE-M3.ipynb)
- [research/BGE_M3/README.md](research/BGE_M3/README.md)
- [research/C_MTEB/README.md](research/C_MTEB/README.md)
- [research/LM_Cocktail/README.md](research/LM_Cocktail/README.md)
- [research/baai_general_embedding/README.md](research/baai_general_embedding/README.md)
- [research/llm_reranker/README.md](research/llm_reranker/README.md)
- [research/reranker/README.md](research/reranker/README.md)

</details>



This document provides comprehensive information about the BGE (BAAI General Embedding) Base Models in the FlagEmbedding toolkit. These models form the foundation of the BGE model family and are designed for high-performance text embedding and retrieval tasks.

## Overview

BGE Base Models (v1 and v1.5) are encoder-only transformer models that convert text into fixed-length dense vector representations. These models are built upon standard transformer architectures (like BERT or RoBERTa) and are optimized for semantic retrieval. 

The primary characteristic of these models is their use of the **CLS pooling** strategy, where the representation of the `[CLS]` token from the last hidden state is used as the sentence embedding.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Q["User Query"]
        D["Document/Corpus"]
    end

    subgraph "Code Entity Space: FlagEmbedding.inference"
        BaseEmbedder["BaseEmbedder (encoder_only/base.py)"]
        FlagModel["FlagModel (alias of BaseEmbedder)"]
        AbsEmbedder["AbsEmbedder (abc/inference/AbsEmbedder.py)"]
    end

    Q -->|encode_queries| FlagModel
    D -->|encode_corpus| FlagModel
    FlagModel --|> BaseEmbedder
    BaseEmbedder --|> AbsEmbedder
    
    subgraph "Processing Pipeline"
        direction LR
        T["AutoTokenizer"] --> M["AutoModel (Transformer)"]
        M --> P["CLS Pooling"]
        P --> N["Normalization"]
    end

    FlagModel --> T
```

Sources: [FlagEmbedding/inference/embedder/encoder_only/base.py:11-36](), [FlagEmbedding/abc/inference/AbsEmbedder.py:24-47](), [research/baai_general_embedding/README.md:8-10]()

## Architecture & Implementation

BGE Base models follow an encoder-only architecture. The implementation is encapsulated in the `BaseEmbedder` class, which is often used via its alias `FlagModel`.

### Key Functions and Classes
- **`BaseEmbedder`**: The primary class for BGE v1/v1.5 models. It inherits from `AbsEmbedder` and handles model loading via `AutoModel.from_pretrained` and tokenization via `AutoTokenizer.from_pretrained`. [FlagEmbedding/inference/embedder/encoder_only/base.py:11-88]()
- **`CLS Pooling`**: Unlike models that use mean pooling, BGE specifically extracts the first token (`[CLS]`) embedding. [research/baai_general_embedding/README.md:8-10]()
- **`encode_queries`**: A method that applies task-specific instructions to queries before transformation. [FlagEmbedding/inference/embedder/encoder_only/base.py:90-116]()
- **`encode_corpus`**: A method for document encoding, typically without instructions. [FlagEmbedding/inference/embedder/encoder_only/base.py:118-144]()

### Data Flow for Embedding Generation

```mermaid
sequenceDiagram
    participant U as User
    participant FM as FlagModel (BaseEmbedder)
    participant TK as AutoTokenizer
    participant AM as AutoModel (Encoder)
    
    U->>FM: encode_queries(["query text"])
    FM->>FM: get_detailed_instruct(format, instruct, query)
    FM->>TK: tokenize(text)
    TK-->>FM: input_ids, attention_mask
    FM->>AM: forward(input_ids)
    AM-->>FM: last_hidden_state
    FM->>FM: pooling (extract [CLS])
    FM->>FM: normalize (L2)
    FM-->>U: Dense Vector (Embedding)
```

Sources: [FlagEmbedding/inference/embedder/encoder_only/base.py:90-116](), [FlagEmbedding/abc/inference/AbsEmbedder.py:157-173](), [research/baai_general_embedding/README.md:8-10]()

## Model Variants (v1 vs v1.5)

The BGE family includes two primary iterations of the base models:

| Feature | BGE v1 | BGE v1.5 |
| :--- | :--- | :--- |
| **Architecture** | Encoder-only (BERT-style) | Encoder-only (BERT-style) |
| **Pooling** | CLS Token | CLS Token |
| **Similarity Dist.** | Concentrated (often > 0.6) | Improved distribution |
| **Instruction** | Required for best performance | Optional (slight degradation if omitted) |
| **Sizes** | Small, Base, Large | Small, Base, Large |

**Note on Similarity Scores:** In BGE models, the absolute similarity value (e.g., 0.8) is less important than the relative ranking. Version 1.5 was specifically released to alleviate issues where dissimilar sentences still received high similarity scores (often > 0.5). [research/baai_general_embedding/README.md:40-51]()

## Usage Patterns

### Standard Retrieval Pattern
For Short-to-Long (s2p) retrieval, it is recommended to use `encode_queries` for the query (with instructions) and `encode_corpus` for the documents (without instructions).

```python
from FlagEmbedding import FlagModel

model = FlagModel(
    'BAAI/bge-large-en-v1.5', 
    query_instruction_for_retrieval="Represent this sentence for searching relevant passages: ",
    use_fp16=True
)

# Queries use instructions automatically via encode_queries
q_embeddings = model.encode_queries(["How to fine-tune BGE?"])
# Documents do not need instructions
p_embeddings = model.encode_corpus(["Check the fine-tune example in the repo..."])
```

Sources: [research/baai_general_embedding/README.md:86-105](), [FlagEmbedding/inference/embedder/encoder_only/base.py:40-75]()

### Multi-Device Inference
The `AbsEmbedder` base class provides built-in support for multi-device inference by detecting available GPUs or NPUs and managing a process pool for parallel encoding. [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]()

## Technical Specifications

### Input Constraints
- **Query Max Length**: Default is 512 tokens. [FlagEmbedding/inference/embedder/encoder_only/base.py:29]()
- **Passage Max Length**: Default is 512 tokens. [FlagEmbedding/inference/embedder/encoder_only/base.py:30]()
- **Batch Size**: Default is 256. [FlagEmbedding/inference/embedder/encoder_only/base.py:28]()

### Normalization
Embeddings are typically L2 normalized by default. This ensures that the dot product between two embeddings is equivalent to their cosine similarity. [FlagEmbedding/inference/embedder/encoder_only/base.py:18](), [FlagEmbedding/abc/inference/AbsEmbedder.py:32]()

Sources:
- `FlagEmbedding/inference/embedder/encoder_only/base.py`
- `FlagEmbedding/abc/inference/AbsEmbedder.py`
- `research/baai_general_embedding/README.md`

---

# Page: BGE-M3 Models

# BGE-M3 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py](FlagEmbedding/finetune/embedder/decoder_only/base/runner.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/icl/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/icl/modeling.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py](FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py)
- [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py)
- [FlagEmbedding/finetune/embedder/encoder_only/base/runner.py](FlagEmbedding/finetune/embedder/encoder_only/base/runner.py)
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py](FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py)
- [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py](FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [Tutorials/1_Embedding/1.1_Intro&Inference.ipynb](Tutorials/1_Embedding/1.1_Intro&Inference.ipynb)
- [Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb](Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb)
- [docs/source/Introduction/retrieval_demo.ipynb](docs/source/Introduction/retrieval_demo.ipynb)
- [docs/source/_static/img/BGE_WeChat_Group.png](docs/source/_static/img/BGE_WeChat_Group.png)
- [docs/source/bge/bge_icl.rst](docs/source/bge/bge_icl.rst)
- [docs/source/bge/bge_reranker_v2.rst](docs/source/bge/bge_reranker_v2.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/finetune/ds_stage1.json](examples/finetune/ds_stage1.json)
- [research/BGE_M3/modeling.py](research/BGE_M3/modeling.py)

</details>



BGE-M3 represents the multi-functional, multi-lingual, and multi-granularity embedding models in the FlagEmbedding toolkit. These advanced models support three retrieval methods simultaneously (dense retrieval, lexical matching, and multi-vector/ColBERT interaction), handle 100+ languages, and process long inputs up to 8192 tokens in length. This page explains the architecture, capabilities, and usage of BGE-M3 models, which serve as powerful text embedders for retrieval-augmented generation (RAG), semantic search, and other information retrieval systems.

## Architecture Overview

BGE-M3 extends the capabilities of standard embedding models by offering three different representation methods in a single model:

Title: BGE-M3 Multi-Mode Architecture
```mermaid
flowchart TD
    subgraph "BGE-M3_Architecture"
        direction TB
        Input["Input Text"] --> Encoder["Encoder Model"]
        Encoder --> LastHiddenState["Last Hidden State"]
        
        LastHiddenState --> DenseEmb["Dense Embedding\n(CLS/Mean/Last Token)"]
        LastHiddenState --> SparseEmb["Sparse Embedding\n(Lexical Weights)"]
        LastHiddenState --> ColBERTEmb["ColBERT Vectors\n(Token-Level Embeddings)"]
        
        DenseEmb --> EmbeddingOutput["Unified Embedding Output"]
        SparseEmb --> EmbeddingOutput
        ColBERTEmb --> EmbeddingOutput
    end
```

Sources: [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:81-165](), [research/BGE_M3/modeling.py:94-135]()

The model unifies three key representation approaches:

1.  **Dense embeddings**: Typical vector representations using pooling strategies like `cls` or `mean` [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:94-114]().
2.  **Sparse embeddings**: Lexical matching weights generated via a `sparse_linear` layer [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:116-157]().
3.  **ColBERT vectors**: Multi-vector embeddings for token-level interactions using a `colbert_linear` layer [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:159-165]().

The architecture is implemented through the `EncoderOnlyEmbedderM3Model` class (for training) and utilized by the `M3Embedder` class for inference [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-109]().

## Key Components and Code Entities

The following diagram maps the logical retrieval modes to the specific classes and methods in the codebase.

Title: BGE-M3 Natural Language to Code Entity Space
```mermaid
classDiagram
    class AbsEmbedder {
        <<Abstract>>
        +encode_queries()
        +encode_corpus()
    }
    
    class M3Embedder {
        +tokenizer: AutoTokenizer
        +model: EncoderOnlyEmbedderM3ModelForInference
        +compute_lexical_matching_score()
        +convert_id_to_token()
    }
    
    class EncoderOnlyEmbedderM3Model {
        +model: PreTrainedModel
        +colbert_linear: Linear
        +sparse_linear: Linear
        +_dense_embedding()
        +_sparse_embedding()
        +_colbert_embedding()
    }
    
    class EncoderOnlyEmbedderM3Runner {
        +get_model()
        +load_tokenizer_and_model()
    }

    AbsEmbedder <|-- M3Embedder
    M3Embedder ..> EncoderOnlyEmbedderM3Model : uses
    EncoderOnlyEmbedderM3Runner ..> EncoderOnlyEmbedderM3Model : creates
```

Sources: [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-109](), [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:15-73](), [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:22-103]()

### Multi-Functional Embedding Generation

The BGE-M3 model produces three types of embeddings from a single forward pass:

1.  **Dense Embeddings**:
    *   Generated in `_dense_embedding` [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:81-114]().
    *   Supports `cls` (default), `mean`, and `last_token` pooling [FlagEmbedding/inference/embedder/encoder_only/m3.py:48-60]().

2.  **Sparse/Lexical Embeddings**:
    *   Computed in `_sparse_embedding` using a ReLU activation on the `sparse_linear` output [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:128-150]().
    *   Special tokens (CLS, EOS, PAD, UNK) are zeroed out to focus on lexical content [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:152-156]().

3.  **ColBERT Vectors**:
    *   Generated in `_colbert_embedding` by projecting hidden states through `colbert_linear` [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:159-165]().
    *   The dimension can be customized via the `colbert_dim` parameter [FlagEmbedding/inference/embedder/encoder_only/m3.py:63-102]().

## Data Flow and Scoring

The inference process for BGE-M3 involves tokenization followed by a forward pass that can return multiple vector types.

Title: BGE-M3 Inference Data Flow
```mermaid
flowchart LR
    Input["Text Input"] --> Tokenizer["AutoTokenizer"]
    Tokenizer --> IDs["input_ids / attention_mask"]
    IDs --> Model["EncoderOnlyEmbedderM3Model"]
    
    subgraph "Scoring_Logic"
        Model --> Dense["Dense Reps"]
        Model --> Sparse["Sparse Reps"]
        Model --> ColBERT["ColBERT Reps"]
        
        Dense --> DenseScore["Dot Product"]
        Sparse --> LexicalScore["compute_lexical_matching_score()"]
        ColBERT --> MultiVectorScore["ColBERT Interaction"]
    end
```

Sources: [FlagEmbedding/inference/embedder/encoder_only/m3.py:134-156](), [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:189-231]()

### Lexical Matching Score
The `M3Embedder` provides a specific method `compute_lexical_matching_score` to calculate similarity between sparse representations by summing the products of overlapping token weights [FlagEmbedding/inference/embedder/encoder_only/m3.py:134-156]().

### ColBERT Score Computation
The token-level interaction score is computed by finding the maximum similarity for each query token across all document tokens and then averaging these maximums [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:217-231]().

## Usage Examples

### Initialization and Inference
The `M3Embedder` class is the primary entry point for using BGE-M3 models in the FlagEmbedding library.

```python
from FlagEmbedding.inference.embedder.encoder_only.m3 import M3Embedder

model = M3Embedder(
    model_name_or_path='BAAI/bge-m3',
    devices="cuda:0",
    batch_size=256,
    return_dense=True,
    return_sparse=True,
    return_colbert_vecs=True
)

# Generate multi-mode embeddings
embeddings = model.encode(["Example sentence"])
# Access results
dense = embeddings['dense_vecs']
sparse = embeddings['lexical_weights']
colbert = embeddings['colbert_vecs']
```

Sources: [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-73](), [FlagEmbedding/inference/embedder/encoder_only/m3.py:98-109]()

## Training and Fine-tuning

BGE-M3 models are fine-tuned using the `EncoderOnlyEmbedderM3Trainer` [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:16](). The training objective supports:
*   **Unified Fine-tuning**: Jointly optimizing dense, sparse, and ColBERT objectives [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:64-73]().
*   **Self-Distillation**: Using the model's own predictions as a signal for training, controlled by `use_self_distill` and `self_distill_start_step` [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:77-78]().
*   **Knowledge Distillation**: Training against teacher scores using `kd_loss_type` (e.g., `m3_kd_loss`) [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:41-59]().

Sources: [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:15-79](), [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:129-143]()

---

# Page: In-Context Learning Models

# In-Context Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)
- [Tutorials/1_Embedding/1.2.5_BGE_EN_ICL.ipynb](Tutorials/1_Embedding/1.2.5_BGE_EN_ICL.ipynb)
- [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb](Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb)
- [Tutorials/7_Fine-tuning/7.1.2_Fine-tune.ipynb](Tutorials/7_Fine-tuning/7.1.2_Fine-tune.ipynb)
- [Tutorials/7_Fine-tuning/7.1.3_Eval_FT_Model.ipynb](Tutorials/7_Fine-tuning/7.1.3_Eval_FT_Model.ipynb)
- [Tutorials/7_Fine-tuning/config/ds_stage0.json](Tutorials/7_Fine-tuning/config/ds_stage0.json)
- [Tutorials/7_Fine-tuning/config/ds_stage1.json](Tutorials/7_Fine-tuning/config/ds_stage1.json)
- [docs/source/Introduction/overview.rst](docs/source/Introduction/overview.rst)

</details>



This document covers the In-Context Learning (ICL) embedding models within the FlagEmbedding framework. These specialized models leverage decoder-only architectures to utilize example query-response pairs, enhancing embedding quality through few-shot learning capabilities.

## Overview

In-Context Learning Models represent a significant advancement in text embedding capability, enabling the embedding generation process to adapt to specific tasks by providing relevant examples during inference. The primary model in this category is `bge-en-icl`, a decoder-only LLM-based embedding model that adapts its representation based on task-specific examples.

```mermaid
flowchart TD
    subgraph "Embedding Model Types"
        EncoderOnly["Encoder-Only Models\n(e.g., BGE Base, BGE-M3)"]
        DecoderOnly["Decoder-Only Models"]
        ICL["In-Context Learning Models\n(e.g., bge-en-icl)"] --> DecoderOnly
    end

    subgraph "ICL Model Architecture"
        InputText["Input Text\nwith Examples"] --> InstructFormat["Format with\n<instruct>+<query>"]
        InstructFormat --> ModelProcessing["LLM Processing"]
        ModelProcessing --> Embedding["Embedding Vector"]
    end
    
    subgraph "Capabilities"
        FewShot["Few-Shot Learning"]
        TaskAdaptation["Task Adaptation"]
        RicherSemantics["Richer Semantic Representation"]
    end
    
    ICL --> FewShot
    ICL --> TaskAdaptation
    ICL --> RicherSemantics
```

Sources: [FlagEmbedding/inference/embedder/model_mapping.py:52-54](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-63]()

## Technical Architecture

In-Context Learning Models in FlagEmbedding are implemented via the `ICLLLMEmbedder` class (aliased as `FlagICLModel`). Unlike encoder-only models that use `[CLS]` pooling, these models typically utilize `last_token` pooling from the hidden states of a decoder-only LLM.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["Task Instructions + Few-shot Examples"]
        TargetQuery["Target Query Text"]
    end

    subgraph "Code Entity Space"
        AbsEmbedder["AbsEmbedder (abc/inference/AbsEmbedder.py)"]
        ICLLLMEmbedder["ICLLLMEmbedder (inference/embedder/decoder_only/icl.py)"]
        LastTokenPool["last_token_pool (function)"]
        AutoModel["transformers.AutoModel"]
        
        AbsEmbedder -- "Inherited by" --> ICLLLMEmbedder
        ICLLLMEmbedder -- "Calls" --> LastTokenPool
        ICLLLMEmbedder -- "Wraps" --> AutoModel
    end

    UserPrompt --> ICLLLMEmbedder
    TargetQuery --> ICLLLMEmbedder
    AutoModel -- "Hidden States" --> LastTokenPool
    LastTokenPool -- "Result" --> FinalEmbedding["Task-Aware Embedding"]
```

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:24-65](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:16-34](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-128]()

### Decoder-Only Architecture and Pooling

Unlike the BERT-style architecture, ICL models use a causal decoder. The embedding is derived from the last token's hidden state. The `last_token_pool` function handles different padding strategies (left vs. right) to ensure the correct token representation is extracted.

*   **Left Padding**: If the attention mask indicates left padding, the embedding is taken directly from the last index `[-1]`.
*   **Right Padding**: The function calculates `sequence_lengths` by summing the attention mask to find the actual end of the text.

Sources: [FlagEmbedding/inference/embedder/decoder_only/icl.py:16-34](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:64-64]()

## Integration with FlagEmbedding Framework

ICL models are managed through the `FlagAutoModel` factory, which uses a registry to map model names to the specific `FlagICLModel` class.

### Model Loading and Configuration

The `FlagAutoModel.from_finetuned` method identifies ICL models using `AUTO_EMBEDDER_MAPPING`. For `bge-en-icl`, it automatically configures the `last_token` pooling method and the specific instruction format.

```mermaid
graph LR
    subgraph "Model Registry"
        Registry["AUTO_EMBEDDER_MAPPING (model_mapping.py)"]
        ICLConfig["EmbedderConfig (DECODER_ONLY_ICL)"]
    end

    subgraph "Inference Initialization"
        AutoModel["FlagAutoModel.from_finetuned"]
        FlagICL["FlagICLModel (inference/embedder/__init__.py)"]
    end

    AutoModel -- "Lookup 'bge-en-icl'" --> Registry
    Registry -- "Returns" --> ICLConfig
    ICLConfig -- "Instantiates" --> FlagICL
```

Sources: [FlagEmbedding/inference/auto_embedder.py:23-115](), [FlagEmbedding/inference/embedder/model_mapping.py:18-24](), [FlagEmbedding/inference/embedder/model_mapping.py:52-54]()

## Practical Usage and Few-Shot Examples

The `ICLLLMEmbedder` includes a specialized `set_examples` method to prepend few-shot context to the query. This context is constructed using an `examples_instruction_format`.

### Example Formatting Logic

The model constructs a `prefix` by iterating through `examples_for_task`. Each example is formatted using a template (default: `<instruct>{}\n<query>{}\n<response>{}`) and joined with double newlines.

```python
# Internal formatting logic in ICLLLMEmbedder
def set_examples(self, examples_for_task: Optional[List[dict]] = None):
    # ... logic to format each dict in examples_for_task ...
    self.prefix = '\n\n'.join(eg_pairs) + '\n\n'
```

When `encode_queries` is called, this `prefix` is prepended to the formatted query, allowing the LLM to "see" the patterns before generating the final embedding for the target query.

Sources: [FlagEmbedding/inference/embedder/decoder_only/icl.py:77-78](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-162]()

### Default Formats

| Component | Default Template |
| :--- | :--- |
| **Query Format** | `<instruct>{}\n<query>{}` |
| **Example Format** | `<instruct>{}\n<query>{}\n<response>{}` |
| **Response Suffix** | `\n<response>` |

Sources: [FlagEmbedding/inference/embedder/decoder_only/icl.py:73-78]()

## Implementation Details

### Instruction Combination

The `AbsEmbedder.get_detailed_instruct` method is used to merge the system instruction with the user query. For ICL models, this logic is extended to handle the multi-part structure of few-shot examples via `get_detailed_example`.

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:157-172](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:164-182]()

### Device Support

ICL models support multi-GPU inference through the `AbsEmbedder` pooling mechanism. The `get_target_devices` static method identifies available hardware (CUDA, NPU, MUSA, MPS, or CPU) and distributes the workload accordingly.

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:110-154]()

---

# Page: Reranker Models

# Reranker Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)

</details>



This document provides an overview of reranker models in the FlagEmbedding toolkit, explaining their purpose, architecture, and integration into retrieval pipelines. Rerankers are used to score query-document pairs for relevance, typically after an initial retrieval stage. Unlike embedders which generate vector representations, rerankers directly compute relevance scores between query-document pairs. For information about embedder models, see [Embedder Models](#2).

## Purpose and Architecture

Rerankers serve as a crucial component in a retrieval pipeline, particularly in Retrieval-Augmented Generation (RAG) systems. They refine the initial set of retrieved documents to improve the relevance of candidates passed to downstream processes like large language models. Rerankers achieve higher accuracy than embedding models but at a higher computational cost, making them ideal for re-scoring a limited set of candidate documents.

### Retrieval Pipeline Integration

The following diagram shows how the reranker component fits into a standard RAG pipeline, bridging the natural language query to the final generated response.

Title: Reranker in RAG Pipeline
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Query["Query Text"]
        Answer["Generated Answer"]
    end

    subgraph "Code Entity Space"
        [AbsEmbedder] -- "initial_retrieval" --> [TopK_Docs]
        [TopK_Docs] --> [AbsReranker]
        [AbsReranker] -- "compute_score" --> [Ranked_Docs]
    end
    
    Query --> [AbsEmbedder]
    [Ranked_Docs] --> [LLM_Generator]
    [LLM_Generator] --> Answer

    style [AbsReranker] fill:#f96,stroke:#333,stroke-width:2px
```

### Class Hierarchy

The reranker architecture is built on the core abstraction `AbsReranker` [FlagEmbedding/abc/inference/AbsReranker.py:23-45](), which defines the interface for all reranker implementations. Concrete classes implement `compute_score_single_gpu` [FlagEmbedding/inference/reranker/encoder_only/base.py:78-87]() to handle model-specific logic.

Title: Reranker Class Architecture
```mermaid
classDiagram
    class AbsReranker {
        <<abstract>>
        +compute_score()
        +compute_score_single_gpu()*
        +get_detailed_inputs()
    }
    
    class BaseReranker {
        +tokenizer: AutoTokenizer
        +model: AutoModelForSequenceClassification
        +compute_score_single_gpu()
    }
    
    class BaseLLMReranker {
        +tokenizer: AutoTokenizer
        +model: AutoModelForCausalLM
        +compute_score_single_gpu()
    }
    
    class LayerWiseLLMReranker {
        +cutoff_layers: List[int]
        +compute_score_single_gpu()
    }
    
    class LightweightLLMReranker {
        +compress_ratio: int
        +compress_layers: List[int]
        +compute_score_single_gpu()
    }
    
    AbsReranker <|-- BaseReranker
    AbsReranker <|-- BaseLLMReranker
    BaseLLMReranker <|-- LayerWiseLLMReranker
    BaseLLMReranker <|-- LightweightLLMReranker
```

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:23-141](), [FlagEmbedding/inference/reranker/encoder_only/base.py:14-51](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-205](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-102](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Types of Reranker Models

FlagEmbedding includes several types of reranker models designed for different use cases and performance requirements:

### Base Rerankers
Base rerankers utilize encoder-only transformer architectures. They process query and passage inputs through a cross-encoder architecture, typically using `AutoModelForSequenceClassification` [FlagEmbedding/inference/reranker/encoder_only/base.py:71-75](). These models output a single logit which is often passed through a `sigmoid` function [FlagEmbedding/inference/reranker/encoder_only/base.py:10-11]() to obtain a relevance score.
For details, see [Base Rerankers](#3.1).

### LLM Rerankers
LLM rerankers are built on decoder-only language model architectures. Instead of a classification head, they use a prompt-based approach, often asking the model to predict "Yes" or "No" [FlagEmbedding/inference/reranker/decoder_only/base.py:69-70](). They utilize `last_logit_pool` [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32]() to extract the relevant prediction from the sequence.
For details, see [LLM Rerankers](#3.2).

### Specialized Rerankers
Specialized variants optimize for different deployment constraints:
- **Layerwise Rerankers**: Allow selecting specific `cutoff_layers` [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:104]() for inference, providing a flexible speed-accuracy tradeoff.
- **Lightweight Rerankers**: Implement token compression via `compress_ratio` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:113-114]() and specific `compress_layers` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:112]() to reduce computational overhead.
For details, see [Specialized Rerankers](#3.3).

| Model Category | Base Class | Architecture | Key Parameters |
| :--- | :--- | :--- | :--- |
| **Encoder-Only** | `BaseReranker` | Cross-Encoder | `normalize`, `use_fp16` |
| **Decoder-Only** | `BaseLLMReranker` | Generative (Yes/No) | `prompt`, `peft_path` |
| **Layerwise** | `LayerWiseLLMReranker` | Decoder-Only | `cutoff_layers` |
| **Lightweight** | `LightweightLLMReranker` | Decoder-Only | `compress_ratio`, `compress_layers` |

Sources: [FlagEmbedding/inference/reranker/encoder_only/base.py:14-33](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-205](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-88](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Inference and Usage

Rerankers can be instantiated through the `FlagAutoReranker` factory class (defined in `FlagEmbedding/inference/auto_reranker.py`), which maps model names to their corresponding classes.

### Scoring Mechanism
All rerankers implement the `compute_score` method inherited from `AbsReranker`. This method processes input `sentence_pairs` [FlagEmbedding/abc/inference/AbsReranker.py:157-165]() and returns a list of floating-point relevance scores. For LLM-based models, this involves complex prompt formatting including instructions and separators [FlagEmbedding/inference/reranker/decoder_only/base.py:69-84]().

### Configuration
Key configuration parameters shared across most rerankers include:
- `query_max_length`: Maximum tokens for the query [FlagEmbedding/abc/inference/AbsReranker.py:58]().
- `max_length`: Total maximum sequence length [FlagEmbedding/abc/inference/AbsReranker.py:59]().
- `devices`: Target inference hardware (CPU, CUDA, NPU, MUSA, MPS) [FlagEmbedding/abc/inference/AbsReranker.py:99-141]().

For detailed usage examples and API documentation, see [Reranker Inference](#4.2) and [Auto Model Loading](#4.3).

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:47-84](), [FlagEmbedding/inference/reranker/decoder_only/base.py:35-120](), [FlagEmbedding/inference/auto_reranker.py:13-20]()

## Fine-tuning and Adaptation

Rerankers can be fine-tuned using the `FlagEmbedding.finetune.reranker` module. The process typically involves:
1. **Data Preparation**: Formatting data into JSONL with queries, positive passages, and negative passages.
2. **Hard Negative Mining**: Using utilities like `hn_mine.py` to find challenging examples.
3. **Training**: Using `Trainer` with specific loss functions suitable for cross-encoders or Yes/No classification.

For more information on the fine-tuning pipeline, see [Reranker Fine-tuning](#5.3).

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:33-38]()

---

# Page: Base Rerankers

# Base Rerankers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/finetune/reranker/AbsArguments.py](FlagEmbedding/abc/finetune/reranker/AbsArguments.py)
- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/runner.py](FlagEmbedding/finetune/reranker/decoder_only/base/runner.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/runner.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/runner.py)
- [FlagEmbedding/finetune/reranker/encoder_only/base/runner.py](FlagEmbedding/finetune/reranker/encoder_only/base/runner.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [Tutorials/5_Reranking/5.1_Intro.ipynb](Tutorials/5_Reranking/5.1_Intro.ipynb)
- [Tutorials/5_Reranking/5.2_BGE_Reranker.ipynb](Tutorials/5_Reranking/5.2_BGE_Reranker.ipynb)

</details>



Base Rerankers are fundamental components in the FlagEmbedding toolkit that directly score the relevance between query-passage pairs. Unlike embedding models that encode queries and passages separately (bi-encoders), rerankers are **cross-encoders** that process both the query and passage together through the model's self-attention layers to produce a single relevance score, enabling more precise document ranking in retrieval pipelines.

This document covers the standard base reranker models and their architecture. For specialized reranker variants like LLM rerankers or layerwise rerankers, see **LLM Rerankers** and **Specialized Rerankers**.

## Architecture Overview

Base rerankers follow a cross-encoder architecture. The FlagEmbedding framework includes both encoder-only rerankers (based on models like RoBERTa) and decoder-only rerankers (based on LLMs).

### System Architecture and Code Entities

The following diagram maps the conceptual reranking flow to the specific classes and methods implemented in the codebase.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Q["User Query"]
        P["Candidate Passage"]
    end

    subgraph "Code Entity Space: FlagEmbedding/inference/reranker"
        direction TB
        Reranker["BaseReranker Class"]
        Tokenize["tokenizer.prepare_for_model"]
        Forward["AutoModelForSequenceClassification"]
        Sig["sigmoid function"]
    end

    Q & P --> |"sentence_pairs"| Reranker
    Reranker --> |"Joint Tokenization"| Tokenize
    Tokenize --> |"input_ids"| Forward
    Forward --> |"logits"| Sig
    Sig --> Score["Relevance Score (float)"]
```
Sources: [FlagEmbedding/inference/reranker/encoder_only/base.py:14-118](), [FlagEmbedding/inference/reranker/encoder_only/base.py:147-154]()

### Class Hierarchy

All rerankers in the toolkit inherit from the `AbsReranker` abstract base class, which defines the standard interface for scoring.

```mermaid
classDiagram
    class AbsReranker {
        <<Abstract>>
        +model_name_or_path: str
        +batch_size: int
        +max_length: int
        +compute_score(sentence_pairs)
        +compute_score_single_gpu()*
    }
    
    class BaseReranker {
        +tokenizer: AutoTokenizer
        +model: AutoModelForSequenceClassification
        +compute_score_single_gpu()
    }
    
    class BaseLLMReranker {
        +tokenizer: AutoTokenizer
        +model: AutoModelForCausalLM
        +compute_score_single_gpu()
    }

    class LightweightLLMReranker {
        +cutoff_layers: List[int]
        +compress_ratio: int
        +compute_score_single_gpu()
    }
    
    AbsReranker <|-- BaseReranker
    AbsReranker <|-- BaseLLMReranker
    BaseLLMReranker <|-- LightweightLLMReranker
```
Sources: [FlagEmbedding/abc/inference/AbsReranker.py:23-62](), [FlagEmbedding/inference/reranker/encoder_only/base.py:14-51](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-178](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-121]()

## Key Components

### Abstract Reranker Class (`AbsReranker`)

The `AbsReranker` class manages device allocation, multi-process pools for parallel inference, and instruction formatting. It ensures that queries and passages are combined according to specified templates before being sent to the model.

Key attributes:
- `query_instruction_format`: Template for query instructions (default `"{}{}"`) [[FlagEmbedding/abc/inference/AbsReranker.py:52-52]()].
- `target_devices`: Automatically detected list of available devices (CUDA, NPU, MUSA, MPS, or CPU) [[FlagEmbedding/abc/inference/AbsReranker.py:99-140]()].

### Encoder-Only Base Reranker (`BaseReranker`)

The `BaseReranker` class implements the standard BGE reranker (e.g., `bge-reranker-v2-m3`). It uses `AutoModelForSequenceClassification` with a single output label [[FlagEmbedding/inference/reranker/encoder_only/base.py:71-75]()].

**Scoring Mechanism:**
1. **Concatenation**: Query and passage tokens are concatenated into a single sequence: `[CLS] query [SEP] passage [SEP]` [[FlagEmbedding/inference/reranker/encoder_only/base.py:147-154]()].
2. **Forward Pass**: The model processes the sequence, and the logit from the classification head is extracted.
3. **Normalization**: If `normalize=True`, a `sigmoid` function is applied to map the raw logit to a `[0, 1]` range [[FlagEmbedding/inference/reranker/encoder_only/base.py:10-11](), [FlagEmbedding/inference/reranker/encoder_only/base.py:108-108]()].

### Decoder-Only Base Reranker (`BaseLLMReranker`)

For LLM-based reranking, the model uses a "Yes/No" classification approach or extracts a specific logit from the last token.

**Data Flow for LLM Reranking:**
```mermaid
flowchart LR
    subgraph "DatasetForReranker"
        Prompt["System Prompt"]
        Sep["Separator (\n)"]
        Item["Item[input_ids]"]
    end

    subgraph "Inference"
        Logits["Model Logits"]
        Pool["last_logit_pool"]
    end

    Prompt --> Item
    Sep --> Item
    Item --> Logits
    Logits --> Pool
    Pool --> Score["Final Score"]
```
Sources: [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32](), [FlagEmbedding/inference/reranker/decoder_only/base.py:35-83]()

## Technical Implementation Details

### Input Processing and Batching
To optimize performance, the `BaseReranker` sorts inputs by length before inference to minimize padding overhead within a batch [[FlagEmbedding/inference/reranker/encoder_only/base.py:156-157]()].

### Multi-Device Support
The `AbsReranker` class provides a `compute_score` method that can distribute the workload across multiple GPUs using a `multiprocessing` pool, where each process handles a subset of the data on a specific device [[FlagEmbedding/abc/inference/AbsReranker.py:195-212]()].

## Fine-tuning Configuration

Fine-tuning base rerankers involves the `CrossEncoderModel` wrapper which calculates the loss (typically `CrossEntropyLoss`) between positive and negative passage scores for a given query.

| Parameter | Description | Source |
|-----------|-------------|--------|
| `train_group_size` | Number of passages (1 positive + N negatives) per query | [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:65-65]() |
| `knowledge_distillation` | Whether to use teacher scores for training | [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:106-109]() |
| `query_max_len` | Max length for the query portion | [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:67-72]() |

Sources: [FlagEmbedding/finetune/reranker/encoder_only/base/runner.py:52-56](), [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:9-142]()

## Summary of Base Models

| Model Type | Class | Backend | Scoring |
|------------|-------|---------|---------|
| **Encoder-Only** | `BaseReranker` | `AutoModelForSequenceClassification` | Sequence Classification Logit |
| **Decoder-Only** | `BaseLLMReranker` | `AutoModelForCausalLM` | Last Token Logit / Prompting |

Sources: [FlagEmbedding/inference/reranker/encoder_only/base.py](), [FlagEmbedding/inference/reranker/decoder_only/base.py]()

---

# Page: LLM Rerankers

# LLM Rerankers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py](FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/utils/transformers_compat.py](FlagEmbedding/utils/transformers_compat.py)
- [research/BGE_M3/README.md](research/BGE_M3/README.md)
- [research/C_MTEB/README.md](research/C_MTEB/README.md)
- [research/LM_Cocktail/README.md](research/LM_Cocktail/README.md)
- [research/baai_general_embedding/README.md](research/baai_general_embedding/README.md)
- [research/llm_reranker/README.md](research/llm_reranker/README.md)
- [research/reranker/README.md](research/reranker/README.md)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports_v5.py](tests/test_imports_v5.py)
- [tests/test_infer_embedder_basic.py](tests/test_infer_embedder_basic.py)
- [tests/test_infer_reranker_basic.py](tests/test_infer_reranker_basic.py)

</details>



This page documents the LLM-based reranker components in FlagEmbedding, which utilize large language models (LLMs) to perform text reranking. Unlike traditional encoder-only rerankers that use siamese networks, LLM rerankers leverage the power of decoder-based language models to directly score query-passage pairs using a classification-like approach.

## Overview

LLM Rerankers represent an advanced approach to text reranking that uses transformer-based language models to assess the relevance between a query and a document. Instead of encoding texts separately into vectors like embedders do, rerankers take both the query and passage as input and directly output a relevance score.

The FlagEmbedding toolkit implements several variations of LLM Rerankers:

1.  **Base LLM Reranker** - The standard implementation using decoder-only language models.
2.  **Layerwise LLM Reranker** - An optimized variant that allows accessing intermediate layer outputs.
3.  **Lightweight LLM Reranker** - A performance-optimized implementation with layer compression capabilities.

### Class Hierarchy and Model Mapping

The following diagram bridges the Natural Language concepts to the specific Code Entities within the `FlagEmbedding` inference system.

**Reranker Class Architecture**
```mermaid
flowchart TD
    AbsReranker["AbsReranker (abc.inference.AbsReranker)"]
    BaseLLMReranker["BaseLLMReranker (inference.reranker.decoder_only.base)"]
    LayerWiseLLMReranker["LayerWiseLLMReranker (inference.reranker.decoder_only.layerwise)"]
    LightweightLLMReranker["LightweightLLMReranker (inference.reranker.decoder_only.lightweight)"]
    
    AbsReranker --> BaseLLMReranker
    AbsReranker --> LayerWiseLLMReranker
    AbsReranker --> LightweightLLMReranker
    
    BaseLLMReranker --> Model1["BAAI/bge-reranker-v2-gemma"]
    LayerWiseLLMReranker --> Model2["BAAI/bge-reranker-v2-minicpm-layerwise"]
    LightweightLLMReranker --> Model3["Compressed Gemma Models"]
    
    subgraph "Logic Entities"
        Model1
        Model2
        Model3
    end
```

Sources:
- [FlagEmbedding/abc/inference/AbsReranker.py:23-45]()
- [FlagEmbedding/inference/reranker/decoder_only/base.py:171-188]()
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-66]()
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-121]()

## Architecture and Data Flow

LLM Rerankers follow a specific workflow to compute relevance scores. They treat the reranking task as a completion task where the model predicts if a passage is relevant ("Yes") or not ("No").

### Data Flow Diagram
```mermaid
sequenceDiagram
    participant U as User
    participant R as "BaseLLMReranker"
    participant D as "DatasetForReranker"
    participant L as "AutoModelForCausalLM"
    
    U->>R: compute_score(sentence_pairs)
    R->>D: Initialize with pairs & prompt
    Note over D: Formats: Query + Sep + Passage + Sep + Prompt
    D-->>R: Tokenized Input IDs
    R->>L: Forward Pass (logits)
    L-->>R: Raw Logits
    Note over R: last_logit_pool()
    R->>R: Extract "Yes" token logit
    R-->>U: Final Scores
```

### Input Formatting and Yes/No Classification
The `DatasetForReranker` class handles the concatenation of inputs. By default, it appends a prompt asking the model to predict 'Yes' or 'No' [FlagEmbedding/inference/reranker/decoder_only/base.py:69-70]().

The input is structured as follows:
1.  **Query**: Formatted with `query_instruction_format` [FlagEmbedding/abc/inference/AbsReranker.py:142-155]().
2.  **Separator**: Usually a newline `\n` [FlagEmbedding/inference/reranker/decoder_only/base.py:76-81]().
3.  **Passage**: Formatted with `passage_instruction_format`.
4.  **Prompt**: "Given a query A and a passage B, determine whether the passage contains an answer to the query by providing a prediction of either 'Yes' or 'No'." [FlagEmbedding/inference/reranker/decoder_only/base.py:69-70]().

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/base.py:35-119]()
- [FlagEmbedding/abc/inference/AbsReranker.py:142-155]()

## LLM Reranker Types

### Base LLM Reranker
The `BaseLLMReranker` is the standard implementation for decoder-only models like Gemma or Llama. It uses the `last_logit_pool` function to extract the logits of the very last token in the sequence [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32]().

Key parameters:
- `use_fp16` / `use_bf16`: Controls precision [FlagEmbedding/inference/reranker/decoder_only/base.py:178-180]().
- `normalize`: If True, applies a Sigmoid function to the resulting logits [FlagEmbedding/inference/reranker/decoder_only/base.py:12-12]().

### Layerwise LLM Reranker
`LayerWiseLLMReranker` utilizes specialized models like `LayerWiseMiniCPMForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:15-15](). It allows the user to specify `cutoff_layers`, which determines which intermediate layers are used to compute the score [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:81-81](). This is highly efficient for "early-exit" scenarios where a full forward pass isn't required for a score.

### Lightweight LLM Reranker
`LightweightLLMReranker` is designed for optimized inference using `CostWiseGemmaForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:147-147](). It supports:
- `compress_layers`: Specific layers to target for compression [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:137-137]().
- `compress_ratio`: Ratios like 1, 2, 4, or 8 to reduce computational cost [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:138-138]().

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-134]()
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Implementation Details

### Pooling Strategies
Unlike encoder-only models that use the `[CLS]` token, decoder-only rerankers use the logit of the last token (which corresponds to the model's prediction of "Yes" or "No").

| Function | Class | Behavior |
| :--- | :--- | :--- |
| `last_logit_pool` | `BaseLLMReranker` | Returns `logits[:, -1, :]` if left-padded, else uses mask [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32](). |
| `last_logit_pool_layerwise` | `LayerWiseLLMReranker` | Extracts logits from specific layers for the last token [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:18-36](). |
| `last_logit_pool_lightweight` | `LightweightLLMReranker` | Specialized pooling for compressed architectures [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:15-33](). |

### Comparison: Encoder-only vs. Decoder-only Rerankers

| Feature | Encoder-only (`BaseReranker`) | Decoder-only (`BaseLLMReranker`) |
| :--- | :--- | :--- |
| **Architecture** | BERT/RoBERTa (Encoder) | Gemma/Llama/MiniCPM (Decoder) |
| **Input Format** | `[CLS] query [SEP] passage [SEP]` | Instruction + Query + Passage + Prompt |
| **Scoring** | Sequence Classification Head | Logit of the last predicted token |
| **Advantages** | Faster, lower memory footprint | Better reasoning, instruction following |

Sources:
- [FlagEmbedding/inference/reranker/encoder_only/base.py:14-75]()
- [FlagEmbedding/inference/reranker/decoder_only/base.py:171-300]()
- [research/baai_general_embedding/README.md:23-23]()

## Advanced Usage: Layerwise Inference

The `LayerWiseLLMReranker` provides a `compute_score` method that can return scores from multiple layers simultaneously. This is implemented in `compute_score_single_gpu` [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:136-149]().

```python
# Conceptual usage of Layerwise Reranker
reranker = LayerWiseLLMReranker(
    model_name_or_path="BAAI/bge-reranker-v2-minicpm-layerwise",
    cutoff_layers=[8, 16, 24, 40]
)
# Returns scores from each specified layer
scores = reranker.compute_score([("query", "passage")])
```

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:81-134]()
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:136-155]()

---

# Page: Specialized Rerankers

# Specialized Rerankers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/configuration_minicpm_reranker.py](FlagEmbedding/inference/reranker/decoder_only/models/configuration_minicpm_reranker.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/gemma_config.py](FlagEmbedding/inference/reranker/decoder_only/models/gemma_config.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/gemma_model.py](FlagEmbedding/inference/reranker/decoder_only/models/gemma_model.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py](FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/utils/transformers_compat.py](FlagEmbedding/utils/transformers_compat.py)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports_v5.py](tests/test_imports_v5.py)
- [tests/test_infer_embedder_basic.py](tests/test_infer_embedder_basic.py)
- [tests/test_infer_reranker_basic.py](tests/test_infer_reranker_basic.py)

</details>



This document provides detailed information about specialized reranker models in the FlagEmbedding toolkit. Specialized rerankers are advanced implementations that offer specific optimizations or capabilities beyond standard rerankers, particularly for decoder-only (LLM-based) reranking architectures.

## Overview of Specialized Rerankers

FlagEmbedding offers two primary types of specialized rerankers:

1.  **Layerwise Rerankers**: Allow selecting specific layers from LLM models to control the inference process and obtain scores from multiple depths.
2.  **Lightweight Rerankers**: Employ layer compression and token compression techniques to improve efficiency while maintaining performance.

Both specialized reranker types extend the base reranker architecture while providing additional optimization capabilities.

### Class Hierarchy and Data Flow

The following diagram illustrates how specialized rerankers inherit from the abstract base and the relationship between the high-level inference classes and the underlying model implementations.

**Reranker Inheritance and Entity Mapping**
```mermaid
graph TD
    subgraph "Inference Interface Space"
        direction TB
        AbsReranker["AbsReranker (abc/inference/AbsReranker.py)"]
        BaseLLMReranker["BaseLLMReranker (inference/reranker/decoder_only/base.py)"]
        LayerWiseLLMReranker["LayerWiseLLMReranker (inference/reranker/decoder_only/layerwise.py)"]
        LightweightLLMReranker["LightweightLLMReranker (inference/reranker/decoder_only/lightweight.py)"]
        
        AbsReranker --> BaseLLMReranker
        BaseLLMReranker --> LayerWiseLLMReranker
        BaseLLMReranker --> LightweightLLMReranker
    end

    subgraph "Code Entity Space (Models)"
        direction TB
        LayerWiseMiniCPM["LayerWiseMiniCPMForCausalLM (modeling_minicpm_reranker.py)"]
        CostWiseGemma["CostWiseGemmaForCausalLM (gemma_model.py)"]
    end

    LayerWiseLLMReranker -.->|"instantiates"| LayerWiseMiniCPM
    LightweightLLMReranker -.->|"instantiates"| CostWiseGemma
```

Sources:
- [FlagEmbedding/abc/inference/AbsReranker.py:23-84]()
- [FlagEmbedding/inference/reranker/decoder_only/base.py:171-180]()
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-134]()
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-196]()

---

## Layerwise Rerankers

Layerwise rerankers allow selecting specific layers from LLM models for generating relevance scores. This provides more control over the inference process and can optimize the performance-efficiency tradeoff.

### Architecture and Implementation

Layerwise rerankers are implemented in the `LayerWiseLLMReranker` class [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38](). The key innovation is the ability to specify which layers of the underlying LLM to use for generating relevance scores via the `cutoff_layers` parameter.

The layerwise reranker uses a specialized pooling function `last_logit_pool_layerwise` [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:18-36]() to extract the final token's logits from each layer's output.

**Layerwise Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Q["Query Text"]
        P["Passage Text"]
    end

    subgraph "Code Entity Space"
        direction TB
        Tokenizer["AutoTokenizer"]
        Model["LayerWiseMiniCPMForCausalLM"]
        Pool["last_logit_pool_layerwise"]
    end

    Q & P --> Tokenizer
    Tokenizer -->|"input_ids"| Model
    Model -->|"hidden_states/logits"| Pool
    Pool -->|"layer_scores"| Output["List of Scores per Layer"]
```

Key implementation details:
-   **Model Class**: Uses `LayerWiseMiniCPMForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py:15]() which is designed to return outputs from multiple depths.
-   **Cutoff Layers**: The `cutoff_layers` parameter [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:104]() determines which model layers are activated for score computation.
-   **Device Management**: Inherits target device detection from `AbsReranker` [FlagEmbedding/abc/inference/AbsReranker.py:99-140]().

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:18-134]()
- [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py:15-54]()

---

## Lightweight Rerankers

Lightweight rerankers are designed to improve inference efficiency by compressing certain layers and tokens of the underlying LLM model. This approach reduces computational requirements while maintaining competitive performance.

### Architecture and Implementation

Lightweight rerankers are implemented in the `LightweightLLMReranker` class [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90](). It utilizes `CostWiseGemmaForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/models/gemma_model.py:84]() and a custom `Collater_for_lightweight` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:35]() to handle compressed model architecture.

**Lightweight Compression Logic**
```mermaid
graph TD
    subgraph "Inference Pipeline"
        direction TB
        Input["Query + Passage"]
        Collater["Collater_for_lightweight"]
        Model["CostWiseGemmaForCausalLM"]
        Compress["token_compress (gemma_model.py)"]
        Pool["last_logit_pool_lightweight"]
    end

    Input --> Collater
    Collater -->|"features + lengths"| Model
    Model --> Compress
    Compress -->|"reduced hidden_states"| Pool
    Pool --> Score["Relevance Score"]
```

Key implementation details:
-   **Token Compression**: The `token_compress` function [FlagEmbedding/inference/reranker/decoder_only/models/gemma_model.py:128-161]() reduces the passage length based on a `compress_ratio`.
-   **Layer Compression**: Parameters `compress_layers` and `compress_ratio` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:112-114]() control which layers are subjected to the reduction.
-   **Prompt Handling**: Supports a specific `prompt` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:115]() to guide the model's "Yes/No" relevance determination.

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:15-144]()
- [FlagEmbedding/inference/reranker/decoder_only/models/gemma_model.py:128-161]()

---

## Comparison of Specialized Rerankers

The table below compares the technical specifications of the specialized reranker implementations:

| Feature | LayerWiseLLMReranker | LightweightLLMReranker |
| :--- | :--- | :--- |
| **Model Type** | Decoder-only (MiniCPM based) | Decoder-only (Gemma based) |
| **Optimization** | Cutoff Layers | Token/Layer Compression |
| **Pooling** | `last_logit_pool_layerwise` | `last_logit_pool_lightweight` |
| **Normalization** | Optional Sigmoid | Optional Sigmoid |
| **Primary Class** | `LayerWiseLLMReranker` | `LightweightLLMReranker` |
| **Specialized Model** | `LayerWiseMiniCPMForCausalLM` | `CostWiseGemmaForCausalLM` |

### Configuration Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `cutoff_layers` | `List[int]` | Used by Layerwise to select specific depths for scoring [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:81](). |
| `compress_layers`| `List[int]` | Used by Lightweight to choose layers for compression [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:112](). |
| `compress_ratio` | `int` | Ratio (1, 2, 4, 8) for reducing sequence length in Lightweight models [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:113](). |

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:67-105]()
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:122-145]()
- [FlagEmbedding/inference/reranker/decoder_only/models/gemma_model.py:128-135]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)

</details>



This document explains how to use FlagEmbedding's models for inference tasks, including embedding generation and reranking. It covers the core inference components, their usage patterns, and optimization techniques. For information about fine-tuning models, see [Fine-tuning](#5), and for evaluation, see [Evaluation](#6).

## Inference Architecture Overview

FlagEmbedding provides two main types of inference capabilities:

1. **Embedding generation** - Converting text into vector representations.
2. **Reranking** - Scoring relevance between query-document pairs using cross-encoders or LLMs.

The inference system is designed with abstraction layers that make it easy to use different model types with a consistent API.

### Natural Language to Code Entity Space: Inference Flow
The following diagram maps high-level inference tasks to the specific classes and methods implemented in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Task"
        TaskEmbed["Generate Embeddings"]
        TaskRerank["Relevance Scoring"]
    end

    subgraph "Code Entity Space (Embedders)"
        AbsEmbedder["AbsEmbedder (abc/inference/AbsEmbedder.py)"]
        FlagModel["FlagModel (inference/embedder/encoder_only/base.py)"]
        BGEM3FlagModel["BGEM3FlagModel (inference/embedder/encoder_only/m3.py)"]
        FlagICLModel["FlagICLModel (inference/embedder/decoder_only/icl.py)"]
        FlagLLMModel["FlagLLMModel (inference/embedder/decoder_only/base.py)"]
    end

    subgraph "Code Entity Space (Rerankers)"
        AbsReranker["AbsReranker (abc/inference/AbsReranker.py)"]
        FlagReranker["FlagReranker (inference/reranker/encoder_only/base.py)"]
        FlagLLMReranker["FlagLLMReranker (inference/reranker/decoder_only/base.py)"]
        LayerWiseFlagLLMReranker["LayerWiseFlagLLMReranker (inference/reranker/decoder_only/layerwise.py)"]
    end

    TaskEmbed --> AbsEmbedder
    AbsEmbedder --> FlagModel
    AbsEmbedder --> BGEM3FlagModel
    AbsEmbedder --> FlagICLModel
    AbsEmbedder --> FlagLLMModel

    TaskRerank --> AbsReranker
    AbsReranker --> FlagReranker
    AbsReranker --> FlagLLMReranker
    AbsReranker --> LayerWiseFlagLLMReranker
```

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:24-82]()
- [FlagEmbedding/abc/inference/AbsReranker.py:23-85]()

## Core Abstractions

FlagEmbedding uses abstract base classes to define the interfaces for embedders and rerankers. These abstractions ensure all implementations provide consistent behaviors while allowing for model-specific optimizations.

### AbsEmbedder

The `AbsEmbedder` class defines the interface for all embedders, providing methods to:

- Encode queries: `encode_queries()` [FlagEmbedding/abc/inference/AbsEmbedder.py:159-183]()
- Encode corpus documents: `encode_corpus()` [FlagEmbedding/abc/inference/AbsEmbedder.py:185-209]()
- Handle multi-device inference via `start_multi_process_pool()` [FlagEmbedding/abc/inference/AbsEmbedder.py:306-342]()

### AbsReranker

The `AbsReranker` class defines the interface for all rerankers, providing methods to:

- Compute relevance scores: `compute_score()` [FlagEmbedding/abc/inference/AbsReranker.py:157-190]()
- Execute single-GPU inference: `compute_score_single_gpu()` [FlagEmbedding/abc/inference/AbsReranker.py:234-248]()

## Embedding Generation

The embedding generation process converts text into vector representations. For details, see [Embedder Inference](#4.1).

### Embedder Types

| Embedder Type | Model Class | Description |
|---------------|-------------|-------------|
| **Base Embedders** | `FlagModel` | Standard encoder-only models (BGE v1/v1.5). Uses `cls` pooling [FlagEmbedding/inference/embedder/encoder_only/base.py:38](). |
| **M3 Embedders** | `BGEM3FlagModel` | Supports dense, sparse (lexical), and multi-vector (ColBERT) retrieval [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-44](). |
| **LLM Embedders** | `FlagLLMModel` | Decoder-only models using `last_token` pooling [FlagEmbedding/inference/embedder/decoder_only/base.py:56](). |
| **ICL Embedders** | `FlagICLModel` | LLM embedders supporting few-shot examples via `set_examples()` [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-153](). |

## Reranking

Reranking scores document pairs to refine retrieval results. For details, see [Reranker Inference](#4.2).

### Reranker Types

| Reranker Type | Model Class | Description |
|---------------|-------------|-------------|
| **Base Rerankers** | `FlagReranker` | Standard cross-encoders based on `AutoModelForSequenceClassification` [FlagEmbedding/inference/reranker/encoder_only/base.py:71](). |
| **LLM Rerankers** | `FlagLLMReranker` | Uses LLM logits (Yes/No) to score relevance [FlagEmbedding/inference/reranker/decoder_only/base.py:171-180](). |
| **LayerWise** | `LayerWiseFlagLLMReranker` | Optimized LLM reranker that can output scores from specific layers [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-66](). |
| **Lightweight** | `LightWeightFlagLLMReranker` | Uses layer compression and cost-wise strategies for faster inference [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-121](). |

## Auto Model Loading

FlagEmbedding provides `FlagAutoModel` and `FlagAutoReranker` to automatically select the correct class based on the model name or path. For details, see [Auto Model Loading](#4.3).

### Auto-Loading Logic
The system uses a registry mapping model names to configurations.

```mermaid
graph LR
    subgraph "Auto-Loading Registry"
        Mapping["AUTO_EMBEDDER_MAPPING (inference/embedder/model_mapping.py)"]
        Config["EmbedderConfig"]
    end

    AutoModel["FlagAutoModel.from_finetuned()"] --> Mapping
    Mapping --> Config
    Config -->|"Instantiates"| TargetClass["Specific Model Class (e.g., BGEM3FlagModel)"]
```

- **Registry**: `AUTO_EMBEDDER_MAPPING` contains pre-defined configurations for BGE, E5, GTE, and Qwen models [FlagEmbedding/inference/embedder/model_mapping.py:42-245]().
- **Config**: `EmbedderConfig` stores the `model_class`, `pooling_method`, and `query_instruction_format` [FlagEmbedding/inference/embedder/model_mapping.py:33-39]().

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-115]()
- [FlagEmbedding/inference/embedder/model_mapping.py:1-245]()
- [FlagEmbedding/inference/auto_reranker.py:13-113]()

## Multi-Device Support

Both embedders and rerankers support multi-device inference using Python's `multiprocessing`.

- **Device Detection**: `get_target_devices()` automatically identifies available CUDA, NPU, MUSA, or MPS devices [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]().
- **Execution**: The `encode()` method in `AbsEmbedder` handles the switch between `encode_single_device()` and `encode_multi_process()` based on the number of target devices [FlagEmbedding/abc/inference/AbsEmbedder.py:265-285]().

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]()
- [FlagEmbedding/abc/inference/AbsReranker.py:98-140]()

---

# Page: Embedder Inference

# Embedder Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [examples/inference/embedder/decoder_only/auto_base_multi_devices.py](examples/inference/embedder/decoder_only/auto_base_multi_devices.py)
- [examples/inference/embedder/decoder_only/auto_base_single_device.py](examples/inference/embedder/decoder_only/auto_base_single_device.py)
- [examples/inference/embedder/decoder_only/auto_icl_multi_devices.py](examples/inference/embedder/decoder_only/auto_icl_multi_devices.py)
- [examples/inference/embedder/decoder_only/auto_icl_single_device.py](examples/inference/embedder/decoder_only/auto_icl_single_device.py)
- [examples/inference/embedder/decoder_only/base_multi_devices.py](examples/inference/embedder/decoder_only/base_multi_devices.py)
- [examples/inference/embedder/decoder_only/base_single_device.py](examples/inference/embedder/decoder_only/base_single_device.py)
- [examples/inference/embedder/decoder_only/icl_multi_devices.py](examples/inference/embedder/decoder_only/icl_multi_devices.py)
- [examples/inference/embedder/decoder_only/icl_single_device.py](examples/inference/embedder/decoder_only/icl_single_device.py)
- [examples/inference/embedder/encoder_only/auto_base_multi_devices.py](examples/inference/embedder/encoder_only/auto_base_multi_devices.py)
- [examples/inference/embedder/encoder_only/auto_m3_multi_devices.py](examples/inference/embedder/encoder_only/auto_m3_multi_devices.py)
- [examples/inference/embedder/encoder_only/auto_m3_single_device.py](examples/inference/embedder/encoder_only/auto_m3_single_device.py)
- [examples/inference/embedder/encoder_only/base_multi_devices.py](examples/inference/embedder/encoder_only/base_multi_devices.py)
- [examples/inference/embedder/encoder_only/m3_multi_devices.py](examples/inference/embedder/encoder_only/m3_multi_devices.py)
- [examples/inference/embedder/encoder_only/m3_multi_devices_compute_score.py](examples/inference/embedder/encoder_only/m3_multi_devices_compute_score.py)
- [examples/inference/embedder/encoder_only/m3_single_device.py](examples/inference/embedder/encoder_only/m3_single_device.py)
- [examples/inference/embedder/encoder_only/m3_single_device_compute_score.py](examples/inference/embedder/encoder_only/m3_single_device_compute_score.py)

</details>



This document explains how to efficiently generate embeddings (vector representations of text) using the FlagEmbedding toolkit. Embedder inference is the process of transforming text into numerical vectors that capture semantic meaning, which is essential for retrieval-augmented generation (RAG), semantic search, and text clustering applications.

## 1. Overview of Embedder Inference

The FlagEmbedding toolkit provides a unified interface for generating embeddings across multiple model architectures while offering optimized inference capabilities. The primary functionality includes:

- Encoding queries and documents into vector representations.
- Supporting multiple model architectures (encoder-only, decoder-only, multi-vector).
- Enabling multi-device inference for scalability.
- Customizing embeddings with instructions and pooling strategies.

### System Architecture and Data Flow

The following diagram illustrates the data flow from natural language input to the specific code entities responsible for generating embeddings.

**Natural Language to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Input["Text Input (Query/Passage)"]
    end

    subgraph "Code Entity Space (FlagEmbedding/inference/embedder/)"
        direction TB
        Base["BaseEmbedder\n(encoder_only/base.py)"]
        M3["M3Embedder\n(encoder_only/m3.py)"]
        LLM["BaseLLMEmbedder\n(decoder_only/base.py)"]
        ICL["ICLLLMEmbedder\n(decoder_only/icl.py)"]
    end

    subgraph "Model Processing"
        HF["HuggingFace AutoModel"]
        M3Model["EncoderOnlyEmbedderM3ModelForInference"]
    end

    Input --> Base
    Input --> M3
    Input --> LLM
    Input --> ICL

    Base --> HF
    LLM --> HF
    ICL --> HF
    M3 --> M3Model
```
Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:24-89](), [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-109](), [FlagEmbedding/inference/embedder/encoder_only/base.py:11-88](), [FlagEmbedding/inference/embedder/decoder_only/base.py:32-104]()

## 2. Embedder Class Hierarchy

The embedder functionality is built around a class hierarchy that enables consistent usage patterns while accommodating different model architectures. All embedders inherit from the abstract base class `AbsEmbedder` [FlagEmbedding/abc/inference/AbsEmbedder.py:24-444]().

**Embedder Class Structure**
```mermaid
classDiagram
    class AbsEmbedder {
        <<abstract>>
        +model_name_or_path: str
        +normalize_embeddings: bool
        +use_fp16: bool
        +query_instruction_for_retrieval: str
        +encode_queries()
        +encode_corpus()
        +encode()
        +get_target_devices()
    }
    
    class BaseEmbedder {
        +DEFAULT_POOLING_METHOD: "cls"
        +pooling_method: str
        +encode_single_device()
    }
    
    class M3Embedder {
        +DEFAULT_POOLING_METHOD: "cls"
        +return_dense: bool
        +return_sparse: bool
        +return_colbert_vecs: bool
        +compute_lexical_matching_score()
    }
    
    class BaseLLMEmbedder {
        +DEFAULT_POOLING_METHOD: "last_token"
        +encode_single_device()
    }
    
    class ICLLLMEmbedder {
        +DEFAULT_POOLING_METHOD: "last_token"
        +examples_for_task: List
        +set_examples()
    }
    
    AbsEmbedder <|-- BaseEmbedder
    AbsEmbedder <|-- BaseLLMEmbedder
    AbsEmbedder <|-- M3Embedder
    BaseLLMEmbedder <|-- ICLLLMEmbedder
```
Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:24-108](), [FlagEmbedding/inference/embedder/encoder_only/base.py:11-40](), [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-90](), [FlagEmbedding/inference/embedder/decoder_only/base.py:32-56](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-126]()

## 3. Core Embedding Methods

The `AbsEmbedder` class defines the standard interface for all embedding tasks.

### 3.1 `encode_queries`
Used for encoding search queries. It automatically prepends instructions if `query_instruction_for_retrieval` is provided [FlagEmbedding/abc/inference/AbsEmbedder.py:159-189]().

### 3.2 `encode_corpus`
Designed for encoding the document collection. Unlike queries, corpus entries typically do not receive instructions unless explicitly configured [FlagEmbedding/abc/inference/AbsEmbedder.py:191-218]().

### 3.3 `encode`
A general-purpose method that handles list of strings or single strings, routing them through the appropriate device-specific encoding logic [FlagEmbedding/abc/inference/AbsEmbedder.py:220-251]().

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:159-251]()

## 4. Multi-Device Inference

FlagEmbedding supports distributing the embedding workload across multiple GPUs (or CPUs/NPUs) using a multi-processing pool [FlagEmbedding/abc/inference/AbsEmbedder.py:253-294]().

**Multi-Device Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant AbsEmbedder as "AbsEmbedder.encode()"
    participant Pool as "multiprocessing.Pool"
    participant Worker as "encode_multi_process_worker()"

    User->>AbsEmbedder: List[str]
    AbsEmbedder->>AbsEmbedder: get_target_devices()
    AbsEmbedder->>Pool: Create processes for each device
    Pool->>Worker: Send text chunks + device_id
    Worker->>Worker: encode_single_device()
    Worker-->>Pool: Return embeddings
    Pool-->>AbsEmbedder: Gather results
    AbsEmbedder-->>User: Concatenated np.ndarray
```
Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:253-334](), [FlagEmbedding/abc/inference/AbsEmbedder.py:110-154]()

## 5. Model-Specific Implementations

### 5.1 BGE-M3 (Multi-Vector)
The `M3Embedder` is specialized for the BGE-M3 model, which supports dense, sparse (lexical), and ColBERT retrieval [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-47](). It uses `EncoderOnlyEmbedderM3ModelForInference` to wrap the underlying transformer [FlagEmbedding/inference/embedder/encoder_only/m3.py:98-109]().

### 5.2 In-Context Learning (ICL)
The `ICLLLMEmbedder` allows providing few-shot examples to guide the embedding generation [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-60](). These examples are formatted and prepended as a prefix to the query [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-161]().

### 5.3 Decoder-Only (LLM) Embedders
Classes like `BaseLLMEmbedder` use the last hidden state of the model for pooling [FlagEmbedding/inference/embedder/decoder_only/base.py:32-56](). The pooling logic specifically targets the last non-padding token [FlagEmbedding/inference/embedder/decoder_only/base.py:12-30]().

Sources: [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-109](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-161](), [FlagEmbedding/inference/embedder/decoder_only/base.py:12-30]()

## 6. Pooling Strategies

Different architectures require specific pooling methods to derive a single vector from token-level hidden states.

| Strategy | Description | Implementation |
| :--- | :--- | :--- |
| **CLS** | Uses the first token's hidden state. | `BaseEmbedder.pooling` [FlagEmbedding/inference/embedder/encoder_only/base.py:284-285]() |
| **Mean** | Averages all token hidden states (mask-aware). | `BaseEmbedder.pooling` [FlagEmbedding/inference/embedder/encoder_only/base.py:286-289]() |
| **Last Token** | Uses the hidden state of the final token in the sequence. | `last_token_pool` [FlagEmbedding/inference/embedder/decoder_only/base.py:12-30]() |

Sources: [FlagEmbedding/inference/embedder/encoder_only/base.py:278-303](), [FlagEmbedding/inference/embedder/decoder_only/base.py:12-30]()

## 7. Performance and Batching

To optimize inference, the toolkit implements:
1.  **Length-based Sorting**: Sentences are sorted by length before batching to minimize padding overhead [FlagEmbedding/inference/embedder/encoder_only/base.py:227-233]().
2.  **Dynamic Batching**: The system can handle large datasets by processing them in chunks defined by `batch_size` [FlagEmbedding/abc/inference/AbsEmbedder.py:59]().
3.  **Precision Control**: Support for `use_fp16` and `use_bf16` to leverage hardware acceleration [FlagEmbedding/abc/inference/AbsEmbedder.py:90-95]().

Sources: [FlagEmbedding/inference/embedder/encoder_only/base.py:227-243](), [FlagEmbedding/abc/inference/AbsEmbedder.py:90-95]()

---

# Page: Reranker Inference

# Reranker Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [examples/inference/reranker/decoder_only/auto_layerwise_multi_devices.py](examples/inference/reranker/decoder_only/auto_layerwise_multi_devices.py)
- [examples/inference/reranker/decoder_only/auto_layerwise_single_device.py](examples/inference/reranker/decoder_only/auto_layerwise_single_device.py)
- [examples/inference/reranker/decoder_only/auto_lightweight_multi_devices.py](examples/inference/reranker/decoder_only/auto_lightweight_multi_devices.py)
- [examples/inference/reranker/decoder_only/auto_lightweight_single_device.py](examples/inference/reranker/decoder_only/auto_lightweight_single_device.py)
- [examples/inference/reranker/decoder_only/layerwise_multi_devices.py](examples/inference/reranker/decoder_only/layerwise_multi_devices.py)
- [examples/inference/reranker/decoder_only/layerwise_single_device.py](examples/inference/reranker/decoder_only/layerwise_single_device.py)
- [examples/inference/reranker/decoder_only/lightweight_multi_devices.py](examples/inference/reranker/decoder_only/lightweight_multi_devices.py)
- [examples/inference/reranker/decoder_only/lightweight_single_device.py](examples/inference/reranker/decoder_only/lightweight_single_device.py)
- [examples/inference/reranker/encoder_only/auto_base_multi_devices.py](examples/inference/reranker/encoder_only/auto_base_multi_devices.py)
- [examples/inference/reranker/encoder_only/auto_base_single_device.py](examples/inference/reranker/encoder_only/auto_base_single_device.py)
- [examples/inference/reranker/encoder_only/base_multi_devices.py](examples/inference/reranker/encoder_only/base_multi_devices.py)
- [examples/inference/reranker/encoder_only/base_single_device.py](examples/inference/reranker/encoder_only/base_single_device.py)

</details>



This document provides a comprehensive guide to using rerankers for inference in the FlagEmbedding toolkit. Unlike embedders which generate vector representations (see [Embedder Inference](#4.1)), rerankers directly compute relevance scores between query-passage pairs. Rerankers typically provide higher accuracy than embedder-based retrieval alone and are commonly used as a second-stage ranker to re-score the top results from an initial retrieval system.

## Overview of Reranker Inference

Rerankers in FlagEmbedding are designed to compute relevance scores between query-passage pairs. The toolkit provides several types of rerankers with different architectures, capabilities, and efficiency characteristics. All rerankers follow a consistent API for inference while providing specialized functionality.

### Data Flow and Code Entity Mapping

The following diagram bridges the natural language retrieval process to the specific code entities used in `FlagEmbedding`.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Q["Query Text"]
        P["Passage Text"]
    end
    
    subgraph "Code Entity Space (FlagEmbedding)"
        pair["sentence_pairs: List[Tuple[str, str]]"]
        Reranker["AbsReranker / FlagAutoReranker"]
        Score["compute_score()"]
        Model["AbsRerankerModel"]
    end

    Q & P --> pair
    pair --> Reranker
    Reranker --> Score
    Score --> Model
    Model --> Out["float / List[float]"]

    style Reranker stroke-dasharray: 5 5
```
Sources: [FlagEmbedding/abc/inference/AbsReranker.py:23-61](), [FlagEmbedding/inference/reranker/encoder_only/base.py:14-61](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-219]()

## Reranker Classes and Hierarchy

The FlagEmbedding toolkit provides several reranker implementations to accommodate different use cases, performance requirements, and model architectures. Each type of reranker offers different trade-offs in terms of accuracy, inference speed, and resource utilization.

```mermaid
classDiagram
    class AbsReranker {
        <<abstract>>
        +compute_score()
        +compute_score_single_gpu()
        +get_detailed_inputs()
    }
    class BaseReranker {
        +AutoModelForSequenceClassification
    }
    class BaseLLMReranker {
        +AutoModelForCausalLM
        +last_logit_pool()
    }
    class LayerWiseLLMReranker {
        +LayerWiseMiniCPMForCausalLM
        +cutoff_layers
    }
    class LightweightLLMReranker {
        +CostWiseGemmaForCausalLM
        +compress_ratio
    }

    AbsReranker <|-- BaseReranker
    AbsReranker <|-- BaseLLMReranker
    BaseLLMReranker <|-- LayerWiseLLMReranker
    BaseLLMReranker <|-- LightweightLLMReranker
```

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:23-45](), [FlagEmbedding/inference/reranker/encoder_only/base.py:14-51](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-219](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-105](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:91-162]()

## Loading Reranker Models

FlagEmbedding provides a convenient way to load reranker models using the `FlagAutoReranker` class. This class automatically determines the appropriate reranker implementation based on the model name.

```python
from FlagEmbedding import FlagAutoReranker

# Load a standard reranker model
reranker = FlagAutoReranker.from_finetuned('BAAI/bge-reranker-large', 
                                         use_fp16=True,
                                         devices=['cuda:0'])

# Load an LLM-based reranker
llm_reranker = FlagAutoReranker.from_finetuned('BAAI/bge-reranker-v2-gemma',
                                             use_fp16=True,
                                             devices=['cuda:0'])
```

The `FlagAutoReranker.from_finetuned()` method accepts several parameters that control model loading and inference behavior:

| Parameter | Description | Default |
| --------- | ----------- | ------- |
| `model_name_or_path` | Model name or path to the model files | Required |
| `use_fp16` | Use half-precision for faster inference | `False` |
| `use_bf16` | Use bfloat16 precision (for LLM models) | `False` |
| `devices` | List of devices to use for inference | All available GPUs |
| `batch_size` | Batch size for inference | `128` |
| `normalize` | Apply sigmoid normalization to scores | `False` |
| `max_length` | Maximum combined sequence length | `512` |

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:47-62](), [FlagEmbedding/inference/reranker/encoder_only/base.py:34-65](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-219]()

## Computing Relevance Scores

Once a reranker is loaded, you can compute relevance scores between query-passage pairs using the `compute_score()` method. This method takes a list of query-passage pairs and returns a list of relevance scores.

### Score Normalization
By default, reranker scores are unbounded logits. You can normalize scores to the [0,1] range using the `normalize=True` parameter, which applies a `sigmoid` function to the raw scores.

```python
def sigmoid(x):
    return float(1 / (1 + np.exp(-x)))
```
Sources: [FlagEmbedding/inference/reranker/encoder_only/base.py:10-11](), [FlagEmbedding/abc/inference/AbsReranker.py:200-229]()

## Inference Process Flow

The following diagram illustrates the internal workflow of the reranker inference process, specifically how `AbsReranker` manages multi-device distribution.

```mermaid
sequenceDiagram
    participant U as User
    participant A as AbsReranker
    participant P as MultiProcessPool
    participant M as Model (on Device)
    
    U->>A: compute_score(sentence_pairs)
    alt multi-device
        A->>P: map(compute_score_single_gpu, chunks)
        P->>M: Forward Pass
        M-->>P: Logits
        P-->>A: Aggregated Results
    else single-device
        A->>M: compute_score_single_gpu()
    end
    A-->>U: List[float] scores
```

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:200-229](), [FlagEmbedding/abc/inference/AbsReranker.py:234-281](), [FlagEmbedding/inference/reranker/encoder_only/base.py:78-195]()

## Specialized Reranker Types

### Decoder-Only (LLM) Rerankers
LLM rerankers like `BaseLLMReranker` use a prompt-based approach. They often prompt the model to predict "Yes" or "No" and use the logit of the "Yes" token as the score.

Sources: [FlagEmbedding/inference/reranker/decoder_only/base.py:171-219](), [FlagEmbedding/inference/reranker/decoder_only/base.py:69-70]()

### Layerwise Rerankers
`LayerWiseLLMReranker` allows for "early exiting" by computing scores at specific layers rather than just the final layer. This is controlled by the `cutoff_layers` parameter.

```python
# Example from layerwise inference
scores = model.compute_score(pairs, cutoff_layers=[28])
```
Sources: [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-105](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:136-148]()

### Lightweight Rerankers
`LightweightLLMReranker` implements compression strategies, allowing for faster inference through `compress_ratio` and `compress_layers`.

```python
# Example from lightweight multi-device test
scores = model.compute_score(pairs, cutoff_layers=[28], compress_ratio=2, compress_layers=[24, 40])
```
Sources: [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-162](), [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:23]()

## Multi-Device Usage

The library supports multi-device inference out-of-the-box by passing a list of device strings. It uses `multiprocessing` to spawn a pool where each process handles a specific device.

```python
model = LightWeightFlagLLMReranker(
    'BAAI/bge-reranker-v2.5-gemma2-lightweight',
    use_fp16=True,
    devices=["cuda:3", "cuda:4"]
)
```

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:99-140](), [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:6-14]()

## Conclusion

Reranker inference in `FlagEmbedding` provides a unified interface (`compute_score`) across diverse architectures. Whether using lightweight models for speed or large LLM rerankers for accuracy, the toolkit manages the underlying complexity of tokenization, pooling, and device distribution.

---

# Page: Auto Model Loading

# Auto Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)
- [examples/README.md](examples/README.md)
- [examples/evaluation/README.md](examples/evaluation/README.md)
- [examples/finetune/embedder/README.md](examples/finetune/embedder/README.md)
- [examples/finetune/reranker/README.md](examples/finetune/reranker/README.md)
- [examples/inference/embedder/README.md](examples/inference/embedder/README.md)
- [examples/inference/reranker/README.md](examples/inference/reranker/README.md)

</details>



## Purpose and Overview

The Auto Model Loading system in `FlagEmbedding` provides a simplified interface for loading embedding and reranking models without needing to know the specific model implementation details. This system follows a factory pattern, automatically selecting the appropriate concrete model class based on model name mappings or explicit class indicators.

The primary entry points are the `FlagAutoModel` class for embedders and the `FlagAutoReranker` class for rerankers.

## Auto Model Loading Architecture

The architecture bridges the gap between high-level user requests and specialized model implementations like `BGEM3FlagModel` or `LayerWiseFlagLLMReranker`.

### System Entity Mapping

The following diagram maps the high-level loading logic to the specific code entities responsible for model instantiation.

```mermaid
graph TD
    subgraph "Inference Entry Points"
        FAM["FlagAutoModel.from_finetuned()"]
        FAR["FlagAutoReranker.from_finetuned()"]
    end

    subgraph "Registry & Configuration"
        AEM["AUTO_EMBEDDER_MAPPING"]
        ARM["AUTO_RERANKER_MAPPING"]
        ECFG["EmbedderConfig"]
        RCFG["RerankerConfig"]
    end

    subgraph "Embedder Implementations"
        FlagModel["FlagModel (Encoder-only)"]
        BGEM3["BGEM3FlagModel (Multi-mode)"]
        FlagLLM["FlagLLMModel (Decoder-only)"]
        FlagICL["FlagICLModel (In-Context)"]
        FlagMoE["FlagPseudoMoEModel (Domain-specific)"]
    end

    subgraph "Reranker Implementations"
        FlagReranker["FlagReranker (Cross-Encoder)"]
        FlagLLMReranker["FlagLLMReranker (LLM-based)"]
        LayerWise["LayerWiseFlagLLMReranker"]
        LightWeight["LightWeightFlagLLMReranker"]
    end

    FAM --> AEM
    FAR --> ARM
    
    AEM --> ECFG
    ARM --> RCFG
    
    ECFG --> FlagModel
    ECFG --> BGEM3
    ECFG --> FlagLLM
    ECFG --> FlagICL
    ECFG --> FlagMoE
    
    RCFG --> FlagReranker
    RCFG --> FlagLLMReranker
    RCFG --> LayerWise
    RCFG --> LightWeight
```

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-37]()
- [FlagEmbedding/inference/auto_reranker.py:14-31]()
- [FlagEmbedding/inference/embedder/model_mapping.py:10-24]()
- [FlagEmbedding/inference/reranker/model_mapping.py:10-22]()

## Data Flow and Logic

When a user calls `from_finetuned`, the system determines the model type through a sequence of checks against the internal registries.

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Auto as "FlagAutoModel / FlagAutoReranker"
    participant Registry as "model_mapping.py"
    participant Instance as "Concrete Model Instance"

    User->>Auto: from_finetuned(model_name_or_path, model_class=None)
    
    alt model_class is provided
        Auto->>Registry: Lookup in EMBEDDER_CLASS_MAPPING / RERANKER_CLASS_MAPPING
        Registry-->>Auto: Return Class Reference
    else model_class is None
        Auto->>Registry: Lookup model_name in AUTO_EMBEDDER_MAPPING / AUTO_RERANKER_MAPPING
        Registry-->>Auto: Return EmbedderConfig / RerankerConfig
    end

    Auto->>Instance: __init__(model_name_or_path, **kwargs)
    Instance-->>Auto: initialized_object
    Auto-->>User: initialized_object
```

Sources:
- [FlagEmbedding/inference/auto_embedder.py:62-115]()
- [FlagEmbedding/inference/auto_reranker.py:49-81]()

## Using `FlagAutoModel` for Embedders

`FlagAutoModel` handles the complexities of pooling methods and instruction formats for different architectures.

### Parameters and Implementation
The `from_finetuned` method [FlagEmbedding/inference/auto_embedder.py:23-37]() extracts the base name of the model path to perform a lookup in the registry.

| Parameter | Type | Role |
|-----------|------|------|
| `model_name_or_path` | `str` | Path to local weights or HuggingFace repo ID. |
| `model_class` | `str` | Optional. If provided, uses `EMBEDDER_CLASS_MAPPING` [FlagEmbedding/inference/embedder/model_mapping.py:18-24](). |
| `pooling_method` | `str` | Overrides the default `PoolingMethod` (cls, mean, or last_token). |
| `query_instruction_format` | `str` | Template for queries (e.g., `"Instruct: {}\nQuery: {}"`). |
| `devices` | `List[str]` | List of devices for multi-device inference. |

### EmbedderConfig Registry
The `EmbedderConfig` class [FlagEmbedding/inference/embedder/model_mapping.py:34-38]() stores metadata for pre-registered models.
- **BGE Models**: Includes `bge-m3`, `bge-large-en-v1.5`, and `bge-en-icl` [FlagEmbedding/inference/embedder/model_mapping.py:42-111]().
- **Qwen3-Embedding**: Uses `FlagLLMModel` with `last_token` pooling [FlagEmbedding/inference/embedder/model_mapping.py:114-127]().
- **Pseudo-MoE Support**: Uses `FlagPseudoMoEModel` which supports `domain_for_pseudo_moe` (e.g., "general", "coding") [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py:33-57]().

Sources:
- [FlagEmbedding/inference/auto_embedder.py:23-115]()
- [FlagEmbedding/inference/embedder/model_mapping.py:34-127]()

## Using `FlagAutoReranker` for Rerankers

`FlagAutoReranker` supports standard cross-encoders, LLM-based rerankers, and specialized variants like layerwise or lightweight models.

### Reranker Classes
The system maps strings to the following concrete classes via `RERANKER_CLASS_MAPPING` [FlagEmbedding/inference/reranker/model_mapping.py:17-22]():
- `encoder-only-base` -> `FlagReranker`
- `decoder-only-base` -> `FlagLLMReranker`
- `decoder-only-layerwise` -> `LayerWiseFlagLLMReranker`
- `decoder-only-lightweight` -> `LightWeightFlagLLMReranker`

### Configuration and Mapping
The `AUTO_RERANKER_MAPPING` [FlagEmbedding/inference/reranker/model_mapping.py:31-75]() includes:
- **BGE Rerankers**: `bge-reranker-v2-m3` (Encoder-only), `bge-reranker-v2-gemma` (Decoder-only), and `bge-reranker-v2-minicpm-layerwise` [FlagEmbedding/inference/reranker/model_mapping.py:33-56]().
- **Third-party**: Jina, GTE, and BCE rerankers are also supported via the `FlagReranker` class [FlagEmbedding/inference/reranker/model_mapping.py:58-73]().

Sources:
- [FlagEmbedding/inference/auto_reranker.py:14-81]()
- [FlagEmbedding/inference/reranker/model_mapping.py:10-75]()

## Examples

### Loading a Registered Model
```python
from FlagEmbedding import FlagAutoModel

# Automatically detects bge-m3 and uses BGEM3FlagModel
model = FlagAutoModel.from_finetuned(
    'BAAI/bge-m3',
    use_fp16=True
)
```
[examples/README.md:41-52]()

### Loading a Custom Model
For models not in the registry, the `model_class` and `pooling_method` must be specified.
```python
from FlagEmbedding import FlagAutoModel

model = FlagAutoModel.from_finetuned(
    'your_model_path',
    model_class='encoder-only-base',
    pooling_method='cls',
    devices=['cuda:0']
)
```
[examples/inference/embedder/README.md:70-78]()

### Reranker with Specific Layer Output
```python
from FlagAutoReranker import FlagAutoReranker

# Automatically uses LayerWiseFlagLLMReranker
reranker = FlagAutoReranker.from_finetuned(
    'BAAI/bge-reranker-v2-minicpm-layerwise',
    cutoff_layers=[28]
)
```
[examples/inference/reranker/README.md:65-74]()

Sources:
- [examples/README.md:41-78]()
- [examples/inference/embedder/README.md:44-78]()
- [examples/inference/reranker/README.md:40-80]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py](FlagEmbedding/abc/finetune/embedder/AbsArguments.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py](FlagEmbedding/abc/finetune/embedder/AbsModeling.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py)

</details>



This page explains the fine-tuning system in the FlagEmbedding toolkit, which enables you to adapt pre-trained embedding and reranking models to specific domains, tasks, or datasets. For information about using pre-trained models for inference, see [Inference](#4), and for evaluating model performance, see [Evaluation](#6).

Fine-tuning allows you to improve model performance on domain-specific data or tailor general-purpose models to specific use cases. The FlagEmbedding toolkit supports fine-tuning for different types of models:

- Embedding models (both encoder-only and decoder-only architectures)
- Reranking models (cross-encoder architectures)

## System Architecture

The fine-tuning system is built around abstract base classes that define common interfaces, with specialized implementations for different model types.

```mermaid
flowchart TD
    subgraph "Abstract Base Classes"
        AbsEmbedderModel["AbsEmbedderModel"]
        AbsRerankerModel["AbsRerankerModel"]
        AbsEmbedderRunner["AbsEmbedderRunner"]
        AbsRerankerRunner["AbsRerankerRunner"]
    end

    subgraph "Embedder Implementations" 
        EncoderOnlyEmbedderRunner["EncoderOnlyEmbedderRunner"]
        EncoderOnlyEmbedderM3Runner["EncoderOnlyEmbedderM3Runner"]
        DecoderOnlyEmbedderRunner["DecoderOnlyEmbedderRunner"]
        DecoderOnlyEmbedderICLRunner["DecoderOnlyEmbedderICLRunner"]
    end

    subgraph "Reranker Implementations"
        EncoderOnlyRerankerRunner["EncoderOnlyRerankerRunner"]
        DecoderOnlyRerankerRunner["DecoderOnlyRerankerRunner"]
        DecoderOnlyLayerwiseRerankerRunner["DecoderOnlyLayerwiseRerankerRunner"]
    end

    AbsEmbedderRunner --> EncoderOnlyEmbedderRunner
    AbsEmbedderRunner --> EncoderOnlyEmbedderM3Runner
    AbsEmbedderRunner --> DecoderOnlyEmbedderRunner
    AbsEmbedderRunner --> DecoderOnlyEmbedderICLRunner

    AbsRerankerRunner --> EncoderOnlyRerankerRunner
    AbsRerankerRunner --> DecoderOnlyRerankerRunner
    AbsRerankerRunner --> DecoderOnlyLayerwiseRerankerRunner

    EncoderOnlyEmbedderRunner --> BiEncoderOnlyEmbedderModel["BiEncoderOnlyEmbedderModel"]
    EncoderOnlyEmbedderM3Runner --> EncoderOnlyEmbedderM3Model["EncoderOnlyEmbedderM3Model"]
    DecoderOnlyEmbedderRunner --> BiDecoderOnlyEmbedderModel["BiDecoderOnlyEmbedderModel"]
    DecoderOnlyEmbedderICLRunner --> BiDecoderOnlyEmbedderICLModel["BiDecoderOnlyEmbedderICLModel"]

    BiEncoderOnlyEmbedderModel --> AbsEmbedderModel
    EncoderOnlyEmbedderM3Model --> AbsEmbedderModel
    BiDecoderOnlyEmbedderModel --> AbsEmbedderModel
    BiDecoderOnlyEmbedderICLModel --> AbsEmbedderModel
```

Sources: 
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-108]()
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:20-66]()
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-76]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-76]()

## Fine-tuning Process

The fine-tuning process follows these general steps:

```mermaid
flowchart LR
    DataPrep["Data Preparation"] --> ModelConfig["Model Configuration"]
    ModelConfig --> Train["Training"]
    Train --> ModelSave["Model Saving"]

    subgraph "Data Preparation"
        RawData["Raw Data"] --> DataFormat["Format Data"]
        DataFormat --> HardNeg["Hard Negative Mining"]
        HardNeg --> TeacherScores["Teacher Scores"]
    end

    subgraph "Training"
        BatchPrep["Batch Preparation"] --> ForwardPass["Forward Pass"]
        ForwardPass --> LossCalc["Loss Calculation"]
        LossCalc --> BackProp["Backpropagation"]
        BackProp --> ModelUpdate["Model Update"]
    end
```

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:142-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:135-144]()

## Data Preparation

For a deep dive into preparing your training datasets, including mining hard negatives and generating teacher scores, see [Data Preparation](#5.1).

### Data Format

Training data is typically loaded via `AbsEmbedderTrainDataset` or `AbsRerankerTrainDataset`. It should be in JSON/JSONL format [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:40-52](). Each line contains a query, positive samples, and negative samples:

```json
{
  "query": "the query text",
  "pos": ["positive passage 1"],
  "neg": ["negative passage 1", "negative passage 2"],
  "pos_scores": [0.95],
  "neg_scores": [0.1, 0.2],
  "prompt": "optional prompt text"
}
```

- `query`: The query text.
- `pos`: List of positive passages [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:119-122]().
- `neg`: List of negative passages.
- `pos_scores`/`neg_scores`: Optional digit scores for knowledge distillation [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:133-141]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:105-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:127-177]()

## Fine-tuning Embedder Models

Detailed configurations for different embedder architectures (Encoder-only, M3, Decoder-only, ICL) are covered in [Embedder Fine-tuning](#5.2).

### Common Parameters

The system uses `AbsEmbedderDataArguments`, `AbsEmbedderModelArguments`, and `AbsEmbedderTrainingArguments` to manage configurations [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:8-144]().

- `train_group_size`: Number of passages per query in each batch (1 pos + N negs) [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:57]().
- `query_max_len`: Maximum length for queries [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:59]().
- `passage_max_len`: Maximum length for passages [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:66]().
- `negatives_cross_device`: Share negatives across GPUs [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:135]().
- `use_mrl`: Enables Matryoshka Representation Learning [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:142]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:8-144]()
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:41-70]()

## Fine-tuning Reranker Models

For details on fine-tuning cross-encoders, LLM-based rerankers, and layerwise optimization, see [Reranker Fine-tuning](#5.3).

Rerankers process query-passage pairs directly. The `AbsRerankerModel` computes scores using a cross-entropy loss against a target (usually index 0 for the positive sample) [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:84-91]().

```mermaid
graph TD
    subgraph "Reranker Training Flow"
        Input["Query + Passage Pairs"] --> Model["AbsRerankerModel.encode"]
        Model --> Logits["ranker_logits"]
        Logits --> Loss["AbsRerankerModel.compute_loss"]
        Teacher["Teacher Scores"] -.-> Distill["KD Loss"]
        Loss --> FinalLoss["Total Loss"]
    end
```

Sources:
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:68-111]()
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:106-125]()

## Technical Implementation Details

### Embedding Model Architecture

The toolkit provides a hierarchy for different embedding strategies, all inheriting from `AbsEmbedderModel`.

```mermaid
classDiagram
    class AbsEmbedderModel {
        <<Abstract>>
        +encode(features)*
        +compute_loss(scores, target)*
        +compute_score(q_reps, p_reps)*
        +forward(query, passages, teacher_scores)
    }
    
    class BiDecoderOnlyEmbedderModel {
        +sentence_pooling_method: str
        +normalize_embeddings: bool
        +encode(features)
        +_sentence_embedding(last_hidden_state, attention_mask)
    }
    
    AbsEmbedderModel <|-- BiDecoderOnlyEmbedderModel
```

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-108]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py:12-55]()

### Runner Architecture

The `AbsEmbedderRunner` and `AbsRerankerRunner` classes handle the boilerplate of initializing tokenizers, models, datasets, and the HuggingFace `Trainer` [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:73-76]().

- `load_tokenizer_and_model()`: Loads the base architecture [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:79]().
- `load_train_dataset()`: Handles standard or `same_dataset_within_batch` sampling [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:96-118]().
- `load_trainer()`: Instantiates the specific `AbsEmbedderTrainer` [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:88]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-144]()

## Advanced Features

### Knowledge Distillation

Distillation is supported for both embedders and rerankers. It uses `kd_loss_type` (e.g., `kl_div`) to align student scores with teacher scores [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:157-164]().

- For Embedders: `AbsEmbedderModel.distill_loss` [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:279]().
- For Rerankers: `AbsRerankerModel.forward` computes KD loss if `teacher_scores` are provided [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:88-91]().

### Parameter-Efficient Fine-tuning (PEFT)

For LLM-based models, LoRA is natively supported through `DecoderOnlyEmbedderModelArguments` [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:19-38]().

- `use_lora`: Boolean to toggle PEFT [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:19]().
- `target_modules`: Specific layers (e.g., `q_proj`, `v_proj`) to adapt [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:35]().

Sources:
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:12-77]()
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:48-50]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [dataset/README.md](dataset/README.md)
- [examples/finetune/embedder/example_data/classification-no_in_batch_neg/AmazonClassification.jsonl](examples/finetune/embedder/example_data/classification-no_in_batch_neg/AmazonClassification.jsonl)
- [examples/finetune/embedder/example_data/classification-no_in_batch_neg/Banking77Classification.jsonl](examples/finetune/embedder/example_data/classification-no_in_batch_neg/Banking77Classification.jsonl)
- [examples/finetune/embedder/example_data/clustering-no_in_batch_neg/arXiv_title.jsonl](examples/finetune/embedder/example_data/clustering-no_in_batch_neg/arXiv_title.jsonl)
- [examples/finetune/embedder/example_data/clustering-no_in_batch_neg/bioRXiv_title.jsonl](examples/finetune/embedder/example_data/clustering-no_in_batch_neg/bioRXiv_title.jsonl)
- [examples/finetune/embedder/example_data/retrieval/msmarco.jsonl](examples/finetune/embedder/example_data/retrieval/msmarco.jsonl)
- [examples/finetune/embedder/example_data/retrieval/nli.jsonl](examples/finetune/embedder/example_data/retrieval/nli.jsonl)
- [examples/finetune/embedder/example_data/retrieval/nq.jsonl](examples/finetune/embedder/example_data/retrieval/nq.jsonl)
- [examples/finetune/embedder/example_data/sts/sts.jsonl](examples/finetune/embedder/example_data/sts/sts.jsonl)
- [scripts/README.md](scripts/README.md)
- [scripts/add_reranker_score.py](scripts/add_reranker_score.py)
- [scripts/hn_mine.py](scripts/hn_mine.py)
- [scripts/split_data_by_length.py](scripts/split_data_by_length.py)

</details>



This page details the process of preparing training data for fine-tuning embedding and reranking models in the FlagEmbedding toolkit. Proper data preparation is crucial for achieving high-quality embeddings and effective reranking performance.

## Basic Data Format

Both embedding and reranking models in FlagEmbedding use a consistent JSON-based data format for training, with slight variations depending on the model type.

### Common Format

Training data should be stored as a JSONL file (JSON Lines), where each line is a dictionary with the following fields:

```json
{
  "query": "user query text",
  "pos": ["positive text 1", "positive text 2", ...],
  "neg": ["negative text 1", "negative text 2", ...],
  "pos_scores": [0.95, 0.82, ...],
  "neg_scores": [0.15, 0.21, ...],
  "prompt": "optional instruction",
  "type": "task type"
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `query` | Yes | The query text (question, search term, etc.) |
| `pos` | Yes | List of positive texts (relevant to the query) |
| `neg` | Yes | List of negative texts (not relevant to the query) |
| `pos_scores` | No | Scores corresponding to the positive texts (required for knowledge distillation) |
| `neg_scores` | No | Scores corresponding to the negative texts (required for knowledge distillation) |
| `prompt` | No | Custom prompt to use for the input (overrides default instructions) |
| `type` | No | Task type identifier (e.g., for symmetric tasks) |

Sources: [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:109-114](), [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:133-139](), [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:131-136]()

## Data Preparation Workflow

The following diagram illustrates the standard workflow for preparing training data for fine-tuning:

```mermaid
flowchart TD
    A["Raw Data Collection"] --> B["Initial Data Formatting"]
    B --> C["Data Validation"]
    C --> D["Hard Negative Mining (hn_mine.py)"]
    D --> E["Teacher Score Generation (add_reranker_score.py)"]
    E --> F["Data Splitting by Length (split_data_by_length.py)"]
    F --> G["Fine-tuning Execution"]

    style A stroke-dasharray: 5 5
    style G stroke-width: 2px
```

Sources: [scripts/README.md:14-105](), [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:142-151]()

## Data Enhancement Techniques

FlagEmbedding provides several utilities to enhance the quality of training data, which can significantly improve model performance.

### Hard Negative Mining

Hard negatives are examples that are difficult for the model to distinguish from positive examples. These are more informative for training than randomly sampled negatives. The script `hn_mine.py` uses an existing embedder and FAISS to find documents that are semantically similar to the query but are not labeled as positive.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Q["User Query"]
        C["Corpus Texts"]
    end

    subgraph "Code Entity Space: hn_mine.py"
        direction TB
        M["AbsEmbedder.encode()"]
        IDX["faiss.IndexFlatIP"]
        S["batch_search()"]
        F["find_knn_neg()"]
    end

    Q --> M
    C --> M
    M --> IDX
    IDX --> S
    S --> F
    F --> R["JSONL with 'neg' field"]
```

#### Using the Hard Negative Mining Script
The utility `hn_mine.py` automates the retrieval and sampling process.

```bash
python hn_mine.py \
--embedder_name_or_path BAAI/bge-base-en-v1.5 \
--input_file toy_finetune_data.jsonl \
--output_file toy_finetune_data_minedHN.jsonl \
--range_for_sampling 2-200 \
--negative_number 15 \
--use_gpu_for_searching
```

Key parameters:
- `range_for_sampling`: The rank range to sample negatives from (e.g., `2-200` samples from top 2 to top 200 retrieved results). [scripts/hn_mine.py:28-30]()
- `candidate_pool`: Optional JSONL file to serve as the retrieval corpus. If `None`, the script combines all `neg` texts from the input file. [scripts/hn_mine.py:25-27]()

Sources: [scripts/hn_mine.py:138-195](), [scripts/README.md:14-47]()

### Knowledge Distillation with Teacher Scores

Teacher scores allow you to distill knowledge from stronger models (like cross-encoders) into your fine-tuning process. The script `add_reranker_score.py` uses `FlagAutoReranker` to compute relevance scores for query-passage pairs.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Pairs["Query-Passage Pairs"]
    end

    subgraph "Code Entity Space: add_reranker_score.py"
        direction TB
        AR["FlagAutoReranker.from_finetuned()"]
        CS["reranker.compute_score()"]
        DATA["data_dict['pos_scores'] / ['neg_scores']"]
    end

    Pairs --> CS
    AR --> CS
    CS --> DATA
    DATA --> Out["Distillation-ready JSONL"]
```

#### Using the Teacher Score Generation Script
This script adds `pos_scores` and `neg_scores` fields to the JSONL.

```bash
python add_reranker_score.py \
--input_file toy_finetune_data_minedHN.jsonl \
--output_file toy_finetune_data_score.jsonl \
--reranker_name_or_path BAAI/bge-reranker-v2-m3 \
--reranker_batch_size 3000
```

Sources: [scripts/add_reranker_score.py:84-134](), [scripts/README.md:50-81]()

### Data Splitting by Length

For models like BGE-M3 that handle long contexts, it is useful to split training data based on token length to optimize batching and memory usage.

```bash
python split_data_by_length.py \
--input_path train_data \
--output_dir train_data_split \
--length_list 0 500 1000 2000 3000 4000 5000 6000 7000 \
--model_name_or_path BAAI/bge-m3
```

The `SplitByLengthHandler` uses the tokenizer to calculate the `max_length` of each example (query + positives + negatives) and filters them into separate JSONL files. [scripts/split_data_by_length.py:38-74]()

Sources: [scripts/split_data_by_length.py:135-149](), [scripts/README.md:82-105]()

## Dataset Classes and Data Flow

FlagEmbedding uses abstract dataset and collator classes to handle the transformation of JSONL data into model inputs.

### Embedder Data Processing
The `AbsEmbedderTrainDataset` loads multiple JSONL files and concatenates them into a single HuggingFace `datasets.Dataset`. [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:39-52]()

- **Knowledge Distillation Check**: If `knowledge_distillation` is enabled in arguments, the dataset validates that `pos_scores` and `neg_scores` are present. [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:78-81]()
- **Instruction Formatting**: Applies query and passage instructions using `query_instruction_format` and `passage_instruction_format`. [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:110-114](), [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:143-149]()
- **Text Shuffling**: Supports random shuffling of input text based on a `shuffle_ratio`. [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:83-100]()

### Reranker Data Processing
The `AbsRerankerTrainDataset` prepares pairs for cross-encoding. It creates examples using `create_one_example`, which tokenizes the query and document and prepares them for the model using `tokenizer.prepare_for_model`. [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:106-125]()

```mermaid
classDiagram
    class AbsEmbedderTrainDataset {
        +args: AbsEmbedderDataArguments
        +tokenizer: PreTrainedTokenizer
        +_load_dataset(file_path)
        +_shuffle_text(text)
        +__getitem__(item)
    }
    class AbsRerankerTrainDataset {
        +args: AbsRerankerDataArguments
        +create_one_example(qry, doc)
        +__getitem__(item)
    }
    class AbsEmbedderCollator {
        +query_max_len: int
        +passage_max_len: int
        +__call__(features)
    }
```

Sources: [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:23-151](), [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:23-177]()

## Data Loading in Training Runners

The `AbsEmbedderRunner` and `AbsRerankerRunner` manage the instantiation of these data components.

1. **Load Dataset**: Calls `load_train_dataset()`. If `same_dataset_within_batch` is true, it uses `AbsEmbedderSameDatasetTrainDataset` to ensure each batch contains examples from only one source file. [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:96-118]()
2. **Load Collator**: Calls `load_data_collator()` to instantiate the appropriate collator (e.g., `AbsEmbedderCollator`). [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:120-140]()
3. **Trainer Initialization**: The trainer uses these components to provide batches to the model during the `train()` call. [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:149-150]()

Sources: [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:73-77](), [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py:17-37]()

---

# Page: Embedder Fine-tuning

# Embedder Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py](FlagEmbedding/abc/finetune/embedder/AbsArguments.py)
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py](FlagEmbedding/abc/finetune/embedder/AbsModeling.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/load_model.py](FlagEmbedding/finetune/embedder/decoder_only/base/load_model.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py](FlagEmbedding/finetune/embedder/decoder_only/base/runner.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/trainer.py](FlagEmbedding/finetune/embedder/decoder_only/base/trainer.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/icl/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/dataset.py](FlagEmbedding/finetune/embedder/decoder_only/icl/dataset.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/load_model.py](FlagEmbedding/finetune/embedder/decoder_only/icl/load_model.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/icl/modeling.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py](FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/trainer.py](FlagEmbedding/finetune/embedder/decoder_only/icl/trainer.py)
- [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py)
- [FlagEmbedding/finetune/embedder/encoder_only/base/runner.py](FlagEmbedding/finetune/embedder/encoder_only/base/runner.py)
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py](FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py)
- [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py](FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/load_model.py](FlagEmbedding/finetune/reranker/decoder_only/base/load_model.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/load_model.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/load_model.py)
- [examples/finetune/ds_stage1.json](examples/finetune/ds_stage1.json)
- [examples/finetune/embedder/decoder_only/base.sh](examples/finetune/embedder/decoder_only/base.sh)
- [examples/finetune/embedder/decoder_only/base_same_dataset.sh](examples/finetune/embedder/decoder_only/base_same_dataset.sh)
- [examples/finetune/embedder/decoder_only/icl_same_dataset.sh](examples/finetune/embedder/decoder_only/icl_same_dataset.sh)
- [examples/finetune/embedder/encoder_only/base.sh](examples/finetune/embedder/encoder_only/base.sh)
- [examples/finetune/embedder/encoder_only/base_same_dataset.sh](examples/finetune/embedder/encoder_only/base_same_dataset.sh)
- [examples/finetune/embedder/encoder_only/m3.sh](examples/finetune/embedder/encoder_only/m3.sh)
- [examples/finetune/embedder/encoder_only/m3_same_dataset.sh](examples/finetune/embedder/encoder_only/m3_same_dataset.sh)
- [research/BGE_M3/modeling.py](research/BGE_M3/modeling.py)

</details>



This page provides a detailed guide to fine-tuning embedding models using the FlagEmbedding toolkit. It covers the process of adapting pre-trained embedding models to specific tasks or domains, focusing on the technical aspects and code components involved. For data preparation prior to fine-tuning, see [Data Preparation](#5.1). For fine-tuning rerankers, see [Reranker Fine-tuning](#5.3).

## Overview of Embedder Fine-tuning

FlagEmbedding supports fine-tuning various embedding models, including encoder-only models (BGE Base models, BGE-M3) and decoder-only models (BGE-ICL, LLM-based models). The fine-tuning system provides a unified framework while accommodating model-specific requirements.

```mermaid
flowchart TD
    subgraph "Embedder Fine-tuning System"
        direction LR
        ModelTypes["Embedder Models"] --- EncoderOnly["Encoder-Only Models"]
        ModelTypes --- DecoderOnly["Decoder-Only Models"]
        
        EncoderOnly --- BaseEncoder["BGE Base Embedders"]
        EncoderOnly --- M3Encoder["BGE-M3 Embedders"]
        
        DecoderOnly --- BaseDecoder["Base Decoder Models"]
        DecoderOnly --- ICLDecoder["In-Context Learning Models"]
        
        RunnerComponents["Runner Components"] --- ModelLoading["Model & Tokenizer Loading"]
        RunnerComponents --- DatasetLoading["Dataset Loading"]
        RunnerComponents --- TrainerSetup["Trainer Configuration"]
        
        TrainingProcess["Training Process"] --- BatchGen["Batch Generation"]
        TrainingProcess --- LossComp["Loss Computation"]
        TrainingProcess --- ModelSaving["Model Saving"]
    end
```

Sources:
- [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:22-40]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py:17-35]()
- [FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py:18-36]()

## Fine-tuning Architecture

The embedder fine-tuning system is built around abstract base classes that define common interfaces and functionality, with concrete implementations for specific model types.

```mermaid
classDiagram
    class AbsEmbedderModel {
        <<abstract>>
        +encode()
        +compute_loss()
        +compute_score()
        +save()
        +forward()
    }
    class AbsEmbedderRunner {
        <<abstract>>
        +load_tokenizer_and_model()
        +load_train_dataset()
        +load_trainer()
        +run()
    }
    class EncoderOnlyEmbedderM3Model {
        +_dense_embedding()
        +_sparse_embedding()
        +_colbert_embedding()
        +compute_score()
    }
    class BiDecoderOnlyEmbedderModel {
        +_sentence_embedding()
        +compute_score()
    }
    class BiDecoderOnlyEmbedderICLModel {
        +_sentence_embedding()
        +compute_score()
    }
    
    AbsEmbedderModel <|-- EncoderOnlyEmbedderM3Model
    AbsEmbedderModel <|-- BiDecoderOnlyEmbedderModel
    AbsEmbedderModel <|-- BiDecoderOnlyEmbedderICLModel
    
    class EncoderOnlyEmbedderM3Runner {
        +load_tokenizer_and_model()
        +load_trainer()
    }
    class DecoderOnlyEmbedderRunner {
        +load_tokenizer_and_model()
        +load_trainer()
        +run()
    }
    class DecoderOnlyEmbedderICLRunner {
        +load_tokenizer_and_model()
        +load_trainer()
        +load_train_dataset()
        +run()
    }
    
    AbsEmbedderRunner <|-- EncoderOnlyEmbedderM3Runner
    AbsEmbedderRunner <|-- DecoderOnlyEmbedderRunner
    AbsEmbedderRunner <|-- DecoderOnlyEmbedderICLRunner
```

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-108]()
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:15-161]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py:11-13]()
- [FlagEmbedding/finetune/embedder/decoder_only/icl/modeling.py:11-13]()

### Core Components

The fine-tuning process involves several core components:

1. **Runner Classes**: Orchestrate the entire fine-tuning process.
2. **Model Classes**: Implement model-specific behavior for different embedding model types.
3. **Dataset Classes**: Handle data loading and preprocessing.
4. **Trainer Classes**: Manage the training loop and model optimization.

The runner classes (`AbsEmbedderRunner` and its subclasses) serve as the entry point for fine-tuning. They handle:
- Loading the pre-trained model and tokenizer via `load_tokenizer_and_model()` [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:105-161]().
- Setting up the training dataset via `load_train_dataset()`.
- Configuring the trainer via `load_trainer()` [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:163-181]().
- Running the training loop via `run()`.

Sources:
- [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:22-181]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py:17-135]()
- [FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py:18-160]()

## Encoder-Only Model Fine-tuning

Encoder-only models include BGE Base models (v1, v1.5) and BGE-M3 models. The fine-tuning process is implemented in the `EncoderOnlyEmbedderM3Runner` for M3 models and `EncoderOnlyEmbedderRunner` for base models.

### Base Models (BGE v1, v1.5)

Base encoder models generate a single embedding vector per text input. The fine-tuning process for these models:

1. Loads the pre-trained model and tokenizer [FlagEmbedding/finetune/embedder/encoder_only/base/runner.py:19-31]().
2. Sets up the training data with queries and passages.
3. Trains using contrastive learning with in-batch or cross-device negatives [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py:49-60]().
4. Supports different pooling methods (CLS, mean, last token) [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py:108-142]().

Sources:
- [FlagEmbedding/finetune/embedder/encoder_only/base/runner.py:15-88]()
- [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py:12-167]()
- [examples/finetune/embedder/encoder_only/base.sh]()

### M3 Models

BGE-M3 models support multiple embedding types (dense, sparse, and ColBERT vectors) and can be fine-tuned in a unified manner. The `EncoderOnlyEmbedderM3Model` class implements:

1. Dense embedding generation using various pooling methods [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:81-114]().
2. Sparse embedding generation for lexical matching [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:116-157]().
3. ColBERT vector generation for token-level matching [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:159-178]().

Fine-tuning M3 models can involve training all three embedding types simultaneously with a combined loss function, or focusing on specific embedding types via `unified_finetuning` [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:64-73]().

Sources:
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:15-516]()
- [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:22-170]()
- [examples/finetune/embedder/encoder_only/m3.sh:35-57]()

## Decoder-Only Model Fine-tuning

Decoder-only models include base LLM embedders and ICL (In-Context Learning) embedders. These models typically use LoRA fine-tuning to efficiently adapt large language models.

### Base Decoder Models

Base decoder models are fine-tuned using the `DecoderOnlyEmbedderRunner` class. Key aspects include:

1. Support for LoRA (Low-Rank Adaptation) fine-tuning [FlagEmbedding/finetune/embedder/decoder_only/base/load_model.py:107-119]().
2. Special handling for tokenizer padding (left-side) and position [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py:52-58]().
3. Support for last token pooling, which is common for decoder models [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py]().

Sources:
- [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py:17-135]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/load_model.py:38-120]()
- [examples/finetune/embedder/decoder_only/base.sh:20-29]()

### In-Context Learning (ICL) Models

ICL models support in-context learning with examples. The `DecoderOnlyEmbedderICLRunner` class implements:

1. Special dataset handling for in-context examples via `DecoderOnlyEmbedderICLSameDatasetTrainDataset` [FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py:122-144]().
2. Formatting of queries with examples and special tokens [FlagEmbedding/finetune/embedder/decoder_only/icl/dataset.py:17-198]().
3. Support for different ICL configurations through `DecoderOnlyEmbedderICLDataArguments` [FlagEmbedding/finetune/embedder/decoder_only/icl/arguments.py]().

Sources:
- [FlagEmbedding/finetune/embedder/decoder_only/icl/runner.py:18-160]()
- [FlagEmbedding/finetune/embedder/decoder_only/icl/dataset.py:17-198]()
- [examples/finetune/embedder/decoder_only/icl_same_dataset.sh]()

## Fine-tuning Process

The fine-tuning process flow is similar across all embedder types, with model-specific differences in implementation:

```mermaid
flowchart LR
    subgraph "Fine-tuning Process"
        direction TB
        Start["Start Fine-tuning"] --> LoadModel["Load Pre-trained Model"]
        LoadModel --> LoadData["Load Training Data"]
        LoadData --> Setup["Setup Trainer"]
        Setup --> Train["Train Model"]
        Train --> Save["Save Fine-tuned Model"]
        
        subgraph "Training Loop Details"
            TrainStep["Training Step"] --> BatchGen["Generate Batch"]
            BatchGen --> Forward["Forward Pass"]
            Forward --> ComputeLoss["Compute Loss"]
            ComputeLoss --> Backward["Backward Pass"]
            Backward --> UpdateModel["Update Model"]
            UpdateModel --> TrainStep
        end
        
        Train -.-> TrainStep
    end
```

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:140-232]()
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:368-471]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/runner.py:121-135]()

### Key Fine-tuning Parameters

The fine-tuning process is controlled by various parameters defined in `AbsEmbedderTrainingArguments` [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:134-144]():

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `temperature` | Scaling factor for similarity scores | 0.02 | Controls the scale of scores [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:136]() |
| `negatives_cross_device` | Use negatives from all devices in distributed training | False | Increases effective batch size [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:135]() |
| `sentence_pooling_method` | Method to derive sentence embedding | 'cls' | Options: 'cls', 'mean', 'last_token' [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:138]() |
| `normalize_embeddings` | Whether to normalize embeddings | True | Ensures cosine similarity computation [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:139]() |
| `train_group_size` | Number of passages per query in training | 8 | Includes 1 positive and N-1 negatives [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:57]() |
| `use_mrl` | Whether to use Matryoshka Representation Learning | False | [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:142]() |
| `mrl_dims` | Dimensions for MRL layers | [] | [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:143]() |

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:44-144]()
- [FlagEmbedding/finetune/embedder/encoder_only/m3/runner.py:129-143]()

## Loss Functions and Training Objectives

Embedder models use contrastive learning objectives during fine-tuning. The core loss computation is handled by methods in `AbsEmbedderModel`:

1. **In-batch Negatives**: Handled by `_compute_in_batch_neg_loss` [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:171-197]().
2. **Cross-device Negatives**: Handled by `_compute_cross_device_neg_loss` [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:199-232]().
3. **Knowledge Distillation**: Uses scores from a teacher model via `distill_loss` [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:159-164]().

For M3 models, the unified training approach combines dense, sparse, and ColBERT losses [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:405-464](). If self-distillation is enabled, it computes additional distillation losses between the ensemble and individual retrieval methods [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:441-458]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:140-232]()
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:405-464]()

## Matryoshka Representation Learning (MRL)

FlagEmbedding supports Matryoshka Representation Learning, allowing a single model to produce embeddings of multiple dimensions.

1. **Implementation**: The `encode` method in `BiEncoderOnlyEmbedderModel` checks for `use_mrl` and returns a list of embeddings for each dimension in `mrl_dims` [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py:91-102]().
2. **Loss Calculation**: The `forward` pass iterates through each MRL dimension, computing the loss and aggregating it [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:249-265]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:249-265]()
- [FlagEmbedding/finetune/embedder/encoder_only/base/modeling.py:91-102]()

## Saving and Loading Fine-tuned Models

After fine-tuning, models are saved to the specified `output_dir`. The saving process differs by model type:

- **Encoder-only models**: The model and configuration are saved directly via `save_pretrained`.
- **M3 models**: The base model, ColBERT linear layer, and sparse linear layer are saved separately [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:496-516]().
- **Decoder models with LoRA**: LoRA weights are saved, and the toolkit provides `save_merged_model` to merge LoRA weights into the base model [FlagEmbedding/finetune/embedder/decoder_only/base/load_model.py:123-186]().

Sources:
- [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:496-516]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/load_model.py:123-186]()
- [FlagEmbedding/finetune/embedder/decoder_only/icl/load_model.py:123-184]()

---

# Page: Reranker Fine-tuning

# Reranker Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/finetune/reranker/AbsArguments.py](FlagEmbedding/abc/finetune/reranker/AbsArguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/__main__.py](FlagEmbedding/finetune/embedder/decoder_only/base/__main__.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/__init__.py](FlagEmbedding/finetune/embedder/decoder_only/icl/__init__.py)
- [FlagEmbedding/finetune/embedder/decoder_only/icl/__main__.py](FlagEmbedding/finetune/embedder/decoder_only/icl/__main__.py)
- [FlagEmbedding/finetune/embedder/encoder_only/base/__main__.py](FlagEmbedding/finetune/embedder/encoder_only/base/__main__.py)
- [FlagEmbedding/finetune/embedder/encoder_only/m3/__main__.py](FlagEmbedding/finetune/embedder/encoder_only/m3/__main__.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/__init__.py](FlagEmbedding/finetune/reranker/decoder_only/base/__init__.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/__main__.py](FlagEmbedding/finetune/reranker/decoder_only/base/__main__.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/arguments.py](FlagEmbedding/finetune/reranker/decoder_only/base/arguments.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/modeling.py](FlagEmbedding/finetune/reranker/decoder_only/base/modeling.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/runner.py](FlagEmbedding/finetune/reranker/decoder_only/base/runner.py)
- [FlagEmbedding/finetune/reranker/decoder_only/base/trainer.py](FlagEmbedding/finetune/reranker/decoder_only/base/trainer.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/__init__.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/__init__.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/__main__.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/__main__.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/arguments.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/arguments.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/runner.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/runner.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/trainer.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/trainer.py)
- [FlagEmbedding/finetune/reranker/encoder_only/base/__main__.py](FlagEmbedding/finetune/reranker/encoder_only/base/__main__.py)
- [FlagEmbedding/finetune/reranker/encoder_only/base/modeling.py](FlagEmbedding/finetune/reranker/encoder_only/base/modeling.py)
- [FlagEmbedding/finetune/reranker/encoder_only/base/runner.py](FlagEmbedding/finetune/reranker/encoder_only/base/runner.py)
- [examples/finetune/reranker/decoder_only/base.sh](examples/finetune/reranker/decoder_only/base.sh)
- [examples/finetune/reranker/decoder_only/layerwise.sh](examples/finetune/reranker/decoder_only/layerwise.sh)
- [examples/finetune/reranker/encoder_only/base.sh](examples/finetune/reranker/encoder_only/base.sh)
- [examples/finetune/reranker/example_data/normal/examples.jsonl](examples/finetune/reranker/example_data/normal/examples.jsonl)
- [imgs/projects.png](imgs/projects.png)

</details>



This page provides detailed documentation on how to fine-tune reranker models in the FlagEmbedding toolkit. Reranker models are used to refine search results by reordering a list of candidate passages based on their relevance to a query. Unlike embedding models that encode query and passage separately, rerankers process query-passage pairs directly as cross-encoders to produce relevance scores.

## Overview of Reranker Fine-tuning

Reranker fine-tuning adapts pre-trained models to perform more accurate passage ranking for specific domains or tasks. The FlagEmbedding toolkit supports fine-tuning different types of rerankers, from encoder-only models like BGE-reranker-large to decoder-only LLM-based models like BGE-reranker-v2-gemma.

```mermaid
flowchart TD
    subgraph "Reranker Fine-tuning Subsystems"
        direction TB
        DR["AbsRerankerRunner"] -- "instantiates" --> DT["AbsRerankerTrainer"]
        DR -- "prepares" --> DS["AbsRerankerTrainDataset"]
        DR -- "configures" --> DA["AbsRerankerModelArguments"]
    end

    subgraph "Model Implementations"
        direction LR
        CE["CrossEncoderModel (Encoder-only)"]
        CD["CrossDecoderModel (Decoder-only)"]
        LW["CrossDecoderModel (Layerwise)"]
    end

    DR --> CE
    DR --> CD
    DR --> LW
```
Sources: [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:9-50](), [FlagEmbedding/finetune/reranker/encoder_only/base/runner.py:15-77](), [FlagEmbedding/finetune/reranker/decoder_only/base/runner.py:19-109]()

## Data Preparation

### Data Format

Training data for reranker fine-tuning is expected in JSONL format. Each line contains a dictionary representing a training instance.

- `query`: The query text (string).
- `pos`: List of positive (relevant) passages.
- `neg`: List of negative (irrelevant) passages.
- `pos_scores`: (Optional) List of scores for positive passages for knowledge distillation.
- `neg_scores`: (Optional) List of scores for negative passages for knowledge distillation.

The `AbsRerankerDataArguments` class handles these configurations, including `query_instruction_for_rerank` and `passage_instruction_for_rerank` for prompt-based models [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:52-125]().

### Hard Negative Mining

Hard negative mining improves reranker performance by providing challenging examples that are lexically or semantically similar to the query but irrelevant. This is typically done using an embedding model to retrieve top-k results and filtering out known positives.

### Knowledge Distillation

Knowledge distillation can be enabled by setting `knowledge_distillation=True` in `AbsRerankerDataArguments` [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:106-109](). In this mode, the trainer uses pre-computed teacher scores (from the `pos_scores` and `neg_scores` fields) to guide the student model's learning.

## Reranker Architecture and Model Types

The toolkit categorizes rerankers into three primary types based on their underlying architecture and how they compute scores.

### 1. Encoder-Only Rerankers (Standard)
These models use an encoder (like BERT or RoBERTa) and a classification head. The query and passage are concatenated and passed through the model.
- **Implementation**: `CrossEncoderModel` [FlagEmbedding/finetune/reranker/encoder_only/base/modeling.py:12-110]().
- **Runner**: `EncoderOnlyRerankerRunner` [FlagEmbedding/finetune/reranker/encoder_only/base/runner.py:15-77]().

### 2. Decoder-Only Rerankers (LLM-based)
These models use an LLM (like Gemma or Mistral). They are often fine-tuned using LoRA to reduce memory requirements.
- **Implementation**: `CrossDecoderModel` [FlagEmbedding/finetune/reranker/decoder_only/base/modeling.py:12-132]().
- **Runner**: `DecoderOnlyRerankerRunner` [FlagEmbedding/finetune/reranker/decoder_only/base/runner.py:19-109]().

### 3. Layerwise Rerankers
A specialized decoder-only architecture where relevance scores can be extracted from multiple intermediate layers, not just the final layer. This allows for flexible inference-time speed/quality trade-offs.
- **Implementation**: `CrossDecoderModel` with `start_layer` support [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling.py:13-167]().
- **Runner**: `DecoderOnlyRerankerRunner` [FlagEmbedding/finetune/reranker/decoder_only/layerwise/runner.py:18-110]().

## Fine-tuning Implementation Detail

The fine-tuning process is orchestrated by the `AbsRerankerRunner`, which bridges the natural language data and the model's code entities.

```mermaid
sequenceDiagram
    participant R as Runner (e.g. DecoderOnlyRerankerRunner)
    participant M as Model (e.g. CrossDecoderModel)
    participant T as Trainer (e.g. DecoderOnlyRerankerTrainer)
    
    R->>R: load_tokenizer_and_model()
    R->>M: get_model() / instantiate CrossDecoderModel
    R->>R: load_train_dataset()
    R->>T: instantiate DecoderOnlyRerankerTrainer
    R->>T: train()
    T->>M: forward(query, passage)
    M->>T: compute_loss(scores, labels)
    T->>T: _save()
    R->>R: save_merged_model() (if LoRA)
```
Sources: [FlagEmbedding/finetune/reranker/decoder_only/base/runner.py:36-109](), [FlagEmbedding/finetune/reranker/decoder_only/base/trainer.py:13-53](), [FlagEmbedding/finetune/reranker/decoder_only/layerwise/load_model.py:15-115]()

### Trainer and Loss Computation
The `AbsRerankerTrainer` (inheriting from `transformers.Trainer`) handles the training loop. For standard fine-tuning, it computes a cross-entropy loss over the scores of positive and negative passages. If `knowledge_distillation` is active, it computes a loss (typically KL-Divergence or MSE) between the student's predicted scores and the teacher's provided scores.

## Configuration and Examples

### Encoder-Only Fine-tuning Example
Used for models like `bge-reranker-large`.
```bash
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.reranker.encoder_only.base \
    --model_name_or_path BAAI/bge-reranker-large \
    --train_data ../example_data/normal/examples.jsonl \
    --learning_rate 6e-5 \
    --num_train_epochs 2
```
Sources: [examples/finetune/reranker/encoder_only/base.sh:1-59]()

### Decoder-Only (LLM) Fine-tuning Example
Supports LoRA and Flash Attention for efficiency.
```bash
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.reranker.decoder_only.base \
    --model_name_or_path BAAI/bge-reranker-v2-gemma \
    --use_lora True \
    --lora_rank 32 \
    --target_modules q_proj k_proj v_proj o_proj \
    --model_type decoder \
    --knowledge_distillation True
```
Sources: [examples/finetune/reranker/decoder_only/base.sh:1-70]()

### Layerwise Fine-tuning Example
Specific parameters like `start_layer` and `head_multi` are used for layerwise architectures.
```bash
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.reranker.decoder_only.layerwise \
    --model_name_or_path BAAI/bge-reranker-v2-minicpm-layerwise \
    --start_layer 8 \
    --head_multi True \
    --head_type simple
```
Sources: [examples/finetune/reranker/decoder_only/layerwise.sh:1-76]()

## Key Arguments Summary

| Argument | Class | Description |
| :--- | :--- | :--- |
| `model_name_or_path` | `AbsRerankerModelArguments` | Path to pretrained model or checkpoint [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:14]() |
| `train_group_size` | `AbsRerankerDataArguments` | Number of passages (1 pos + N neg) per query [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:65]() |
| `query_max_len` | `AbsRerankerDataArguments` | Max tokens for query [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:67]() |
| `passage_max_len` | `AbsRerankerDataArguments` | Max tokens for passage [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:74]() |
| `knowledge_distillation`| `AbsRerankerDataArguments` | Enable teacher-score based training [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:106]() |
| `start_layer` | `RerankerModelArguments` | Layer index to begin scoring (Layerwise only) [FlagEmbedding/finetune/reranker/decoder_only/layerwise/arguments.py:14]() |

Sources: [FlagEmbedding/abc/finetune/reranker/AbsArguments.py:8-142](), [FlagEmbedding/finetune/reranker/decoder_only/layerwise/arguments.py:9-35]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [examples/README.md](examples/README.md)
- [examples/evaluation/README.md](examples/evaluation/README.md)
- [examples/finetune/embedder/README.md](examples/finetune/embedder/README.md)
- [examples/finetune/reranker/README.md](examples/finetune/reranker/README.md)
- [examples/inference/embedder/README.md](examples/inference/embedder/README.md)
- [examples/inference/reranker/README.md](examples/inference/reranker/README.md)

</details>



The Evaluation module in FlagEmbedding provides a comprehensive framework for assessing the performance of embedding and reranking models across various benchmarks. This system enables users to evaluate models on standard datasets such as MTEB, BEIR, MSMARCO, and others, as well as on custom datasets. For information about fine-tuning models, see [Fine-tuning](#5).

## Architecture Overview

The evaluation system follows a modular architecture with several key components working together to provide a flexible and extensible evaluation framework. It bridges the gap between raw model inference and benchmark-specific data formats.

### Evaluation Framework Logic
This diagram illustrates how core abstract classes like `AbsEvalRunner` coordinate the interaction between inference models (via `FlagAutoModel`) and evaluation datasets.

```mermaid
flowchart TD
    subgraph "Evaluation Framework Core"
        AbsEvalRunner["AbsEvalRunner"] --> |"creates"| AbsEvaluator["AbsEvaluator"]
        AbsEvalRunner --> |"loads"| AbsEvalDataLoader["AbsEvalDataLoader"]
        AbsEvalRunner --> |"creates"| EvalRetriever["EvalRetriever\nEvalDenseRetriever"]
        AbsEvalRunner --> |"creates"| EvalReranker["EvalReranker"]
        
        AbsEvaluator --> |"uses"| EvalRetriever
        AbsEvaluator --> |"uses"| EvalReranker
        AbsEvaluator --> |"uses"| AbsEvalDataLoader
        
        AbsEvalArgs["AbsEvalArgs"] --> |"configures"| AbsEvalRunner
        AbsEvalModelArgs["AbsEvalModelArgs"] --> |"configures"| AbsEvalRunner
    end
    
    subgraph "Benchmark-Specific Implementations"
        MTEBRunner["MTEBEvalRunner"] -.-> AbsEvalRunner
        BEIRRunner["BEIREvalRunner"] -.-> AbsEvalRunner
        MSMARCORunner["MSMARCOEvalRunner"] -.-> AbsEvalRunner
        CustomRunner["CustomEvalRunner"] -.-> AbsEvalRunner
        
        MTEBDataLoader["MTEBEvalDataLoader"] -.-> AbsEvalDataLoader
        BEIRDataLoader["BEIRDataLoader"] -.-> AbsEvalDataLoader
        CustomDataLoader["CustomEvalDataLoader"] -.-> AbsEvalDataLoader
    end
    
    subgraph "Model Integration"
        FlagAutoModel["FlagAutoModel"] --> |"provides"| AbsEmbedder["AbsEmbedder"]
        FlagAutoReranker["FlagAutoReranker"] --> |"provides"| AbsReranker["AbsReranker"]
        
        AbsEmbedder --> |"wrapped by"| EvalRetriever
        AbsReranker --> |"wrapped by"| EvalReranker
    end
    
    subgraph "Evaluation Output"
        AbsEvaluator --> |"generates"| Metrics["Evaluation Metrics\nNDCG, MAP, Recall, Precision, MRR"]
        Metrics --> |"saved as"| JSON["JSON Results"]
        Metrics --> |"saved as"| Markdown["Markdown Results"]
    end
```
Sources: 
- [FlagEmbedding/abc/evaluation/runner.py:16-35]()
- [FlagEmbedding/abc/evaluation/evaluator.py:18-35]()
- [FlagEmbedding/abc/evaluation/searcher.py:18-25]()
- [FlagEmbedding/abc/evaluation/arguments.py:9-13]()

## Core Components

### Evaluation Runner
The `AbsEvalRunner` is the central component that orchestrates the evaluation process. It handles the instantiation of models via `FlagAutoModel` [FlagEmbedding/abc/evaluation/runner.py:47-66]() and `FlagAutoReranker` [FlagEmbedding/abc/evaluation/runner.py:70-92](). For details, see [Evaluation Framework](#6.1).

### Evaluator
The `AbsEvaluator` handles the execution logic, including checking data validity [FlagEmbedding/abc/evaluation/evaluator.py:37-44]() and managing the retrieval and reranking loop. It saves search results in JSON format and computes metrics using `pytrec_eval` [FlagEmbedding/abc/evaluation/utils.py:122-125](). For details, see [Evaluation Framework](#6.1).

### Retriever and Reranker
The `EvalRetriever` and `EvalReranker` classes wrap standard inference models for the evaluation pipeline. `EvalDenseRetriever` specifically utilizes `faiss` for efficient vector search [FlagEmbedding/abc/evaluation/searcher.py:145-146](). For details, see [Evaluation Framework](#6.1).

### Data Loader
The `AbsEvalDataLoader` manages dataset loading, supporting local paths or remote downloads [FlagEmbedding/abc/evaluation/arguments.py:18-25](). It is responsible for providing the corpus, queries, and qrels (ground truth) [FlagEmbedding/abc/evaluation/evaluator.py:161-166](). For details, see [Evaluation Framework](#6.1).

### Evaluation Arguments
Configuration is handled by two main dataclasses:
- `AbsEvalArgs`: Controls task-level settings like `search_top_k`, `rerank_top_k`, and `eval_metrics` [FlagEmbedding/abc/evaluation/arguments.py:9-78]().
- `AbsEvalModelArgs`: Controls model-level settings like `embedder_name_or_path`, `pooling_method`, and `use_fp16` [FlagEmbedding/abc/evaluation/arguments.py:81-151]().

## Evaluation Process

The evaluation process is a sequential pipeline starting from embedding generation to metric calculation.

```mermaid
sequenceDiagram
    participant User
    participant Runner as AbsEvalRunner
    participant Evaluator as AbsEvaluator
    participant Retriever as EvalDenseRetriever
    participant Reranker as EvalReranker
    
    User->>Runner: Initialize with AbsEvalArgs & AbsEvalModelArgs
    Runner->>Runner: load_retriever_and_reranker()
    Runner->>Evaluator: __call__(splits, retriever, reranker)
    
    Evaluator->>Retriever: __call__(corpus, queries)
    Retriever->>Retriever: index(corpus_embeddings)
    Retriever->>Retriever: search(query_embeddings)
    Retriever-->>Evaluator: return search_results
    
    alt reranker is not None
        Evaluator->>Reranker: __call__(corpus, queries, search_results)
        Reranker-->>Evaluator: return reranked_results
    end
    
    Evaluator->>Evaluator: evaluate_metrics(qrels, results)
    Evaluator-->>User: output results (JSON/Markdown)
```
Sources:
- [FlagEmbedding/abc/evaluation/runner.py:95-110]()
- [FlagEmbedding/abc/evaluation/evaluator.py:102-178]()
- [FlagEmbedding/abc/evaluation/searcher.py:75-157]()
- [FlagEmbedding/abc/evaluation/utils.py:150-188]()

## Supported Benchmarks

FlagEmbedding supports a wide range of standard benchmarks. Each benchmark can be evaluated using provided scripts in the `examples/evaluation/` directory. For details, see [Benchmarks](#6.2).

| Benchmark | Description | Key Metric |
|-----------|-------------|------------|
| **MTEB** | Massive Text Embedding Benchmark | NDCG@10 |
| **BEIR** | Heterogeneous retrieval benchmark | NDCG@10 |
| **MSMARCO** | Large-scale passage/document retrieval | MRR@10 |
| **MIRACL** | Multilingual retrieval across 18 languages | nDCG@10 |
| **AIR-Bench** | Automated IR Benchmark | Various |
| **BRIGHT** | Reasoning-intensive retrieval benchmark | NDCG@10 |

Sources:
- [examples/evaluation/README.md:3-24]()
- [FlagEmbedding/evaluation/air_bench/arguments.py:7-107]()

## Custom Evaluation

Users can evaluate on their own data by providing files in the standard JSONL format: `corpus.jsonl`, `queries.jsonl`, and `qrels.jsonl`. For details, see [Custom Evaluation](#6.3).

**Requirements for Custom Data:**
- `corpus.jsonl`: `{"id": "...", "text": "..."}` [examples/evaluation/README.md:34-38]()
- `queries.jsonl`: `{"id": "...", "text": "..."}`
- `qrels.jsonl`: `{"qid": "...", "docid": "...", "relevance": 1}`

## Evaluation Metrics

The framework calculates multiple IR metrics via `pytrec_eval` [FlagEmbedding/abc/evaluation/utils.py:122-125]():
- **NDCG@K**: Normalized Discounted Cumulative Gain [FlagEmbedding/abc/evaluation/utils.py:129]().
- **MAP@K**: Mean Average Precision [FlagEmbedding/abc/evaluation/utils.py:130]().
- **Recall@K**: Fraction of relevant documents retrieved [FlagEmbedding/abc/evaluation/utils.py:131]().
- **MRR@K**: Mean Reciprocal Rank [FlagEmbedding/abc/evaluation/utils.py:14-52]().

Sources:
- [FlagEmbedding/abc/evaluation/utils.py:14-147]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/__init__.py](FlagEmbedding/abc/__init__.py)
- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/data_loader.py](FlagEmbedding/abc/evaluation/data_loader.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/abc/finetune/__init__.py](FlagEmbedding/abc/finetune/__init__.py)
- [FlagEmbedding/evaluation/__init__.py](FlagEmbedding/evaluation/__init__.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [FlagEmbedding/evaluation/miracl/data_loader.py](FlagEmbedding/evaluation/miracl/data_loader.py)
- [FlagEmbedding/evaluation/msmarco/__init__.py](FlagEmbedding/evaluation/msmarco/__init__.py)
- [FlagEmbedding/evaluation/msmarco/data_loader.py](FlagEmbedding/evaluation/msmarco/data_loader.py)
- [FlagEmbedding/evaluation/msmarco/runner.py](FlagEmbedding/evaluation/msmarco/runner.py)
- [FlagEmbedding/finetune/__init__.py](FlagEmbedding/finetune/__init__.py)
- [FlagEmbedding/finetune/embedder/__init__.py](FlagEmbedding/finetune/embedder/__init__.py)
- [FlagEmbedding/finetune/embedder/decoder_only/__init__.py](FlagEmbedding/finetune/embedder/decoder_only/__init__.py)
- [FlagEmbedding/finetune/embedder/encoder_only/__init__.py](FlagEmbedding/finetune/embedder/encoder_only/__init__.py)
- [FlagEmbedding/finetune/reranker/__init__.py](FlagEmbedding/finetune/reranker/__init__.py)
- [FlagEmbedding/finetune/reranker/decoder_only/__init__.py](FlagEmbedding/finetune/reranker/decoder_only/__init__.py)
- [FlagEmbedding/finetune/reranker/encoder_only/__init__.py](FlagEmbedding/finetune/reranker/encoder_only/__init__.py)

</details>



The Evaluation Framework in FlagEmbedding provides a comprehensive system for assessing the performance of embedding and reranking models on information retrieval tasks. It includes standardized interfaces for benchmark datasets, evaluation metrics, and configurable evaluation pipelines. This framework enables consistent performance measurement across various datasets like BEIR, MSMARCO, MIRACL, and AIR-Bench.

For information about specific benchmark datasets, see [Benchmarks](#6.2). For creating custom evaluations, see [Custom Evaluation](#6.3).

## Architecture Overview

The evaluation framework is built around several key abstractions that work together to provide a flexible and extensible evaluation system.

```mermaid
classDiagram
    class "AbsEvalRunner" {
        +eval_args: AbsEvalArgs
        +model_args: AbsEvalModelArgs
        +retriever: EvalDenseRetriever
        +reranker: EvalReranker
        +data_loader: AbsEvalDataLoader
        +evaluator: AbsEvaluator
        +load_retriever_and_reranker()
        +load_data_loader()
        +load_evaluator()
    }
    
    class "AbsEvaluator" {
        +eval_name: str
        +data_loader: AbsEvalDataLoader
        +overwrite: bool
        +__call__(splits, retriever, reranker, ...)
        +check_data_info()
        +get_corpus_embd_save_dir()
    }
    
    class "AbsEvalDataLoader" {
        +eval_name: str
        +dataset_dir: str
        +cache_dir: str
        +load_corpus()
        +load_queries()
        +load_qrels()
    }
    
    class "EvalRetriever" {
        <<abstract>>
        +embedder: AbsEmbedder
        +search_top_k: int
        +__call__(corpus, queries, ...)
    }

    class "EvalDenseRetriever" {
        +__call__(corpus, queries, ...)
    }
    
    class "EvalReranker" {
        +reranker: AbsReranker
        +rerank_top_k: int
        +__call__(corpus, queries, search_results, ...)
    }
    
    "AbsEvalRunner" --> "AbsEvaluator" : uses
    "AbsEvalRunner" --> "AbsEvalDataLoader" : uses
    "AbsEvalRunner" --> "EvalDenseRetriever" : uses
    "AbsEvalRunner" --> "EvalReranker" : uses
    "AbsEvaluator" --> "AbsEvalDataLoader" : uses
    "AbsEvaluator" ..> "EvalRetriever" : calls
    "AbsEvaluator" ..> "EvalReranker" : calls
    "EvalRetriever" <|-- "EvalDenseRetriever" : implements
```

Sources:
- [FlagEmbedding/abc/evaluation/runner.py:16-35]()
- [FlagEmbedding/abc/evaluation/evaluator.py:18-35]()
- [FlagEmbedding/abc/evaluation/data_loader.py:14-41]()
- [FlagEmbedding/abc/evaluation/searcher.py:18-25]()
- [FlagEmbedding/abc/evaluation/searcher.py:71-74]()
- [FlagEmbedding/abc/evaluation/searcher.py:160-166]()

## Evaluation Process Flow

The evaluation framework follows a structured workflow from initialization to metric calculation, bridging Natural Language Space to Code Entity Space.

```mermaid
flowchart TB
    subgraph "Initialization Space"
        A["AbsEvalArgs & AbsEvalModelArgs"] -- "Configures" --> B["AbsEvalRunner"]
        B -- "Calls FlagAutoModel" --> C["AbsEmbedder"]
        B -- "Calls FlagAutoReranker" --> D["AbsReranker"]
    end
    
    subgraph "Data Space"
        E["AbsEvalDataLoader"] -- "load_corpus()" --> F["corpus.jsonl"]
        E -- "load_queries()" --> G["queries.jsonl"]
        E -- "load_qrels()" --> H["qrels.jsonl"]
    end
    
    subgraph "Execution Space"
        I["EvalDenseRetriever"] -- "encode_corpus()" --> J["faiss.index_factory()"]
        I -- "encode_queries()" --> K["faiss_index.search()"]
        K -- "top_k results" --> L["EvalReranker"]
        L -- "reranker.compute_score()" --> M["Final Ranking"]
    end
    
    subgraph "Metric Space"
        M --> N["pytrec_eval.RelevanceEvaluator"]
        H --> N
        N -- "evaluate_metrics()" --> O["NDCG, MAP, Recall, P"]
        N -- "evaluate_mrr()" --> P["MRR"]
    end

    B --> E
    B --> I
    B --> L
```

Sources:
- [FlagEmbedding/abc/evaluation/runner.py:32-34]()
- [FlagEmbedding/abc/evaluation/runner.py:47-93]()
- [FlagEmbedding/abc/evaluation/searcher.py:125-146]()
- [FlagEmbedding/abc/evaluation/utils.py:122-125]()
- [FlagEmbedding/abc/evaluation/utils.py:14-52]()
- [FlagEmbedding/abc/evaluation/utils.py:95-147]()

## Core Components

### Evaluation Arguments

Two base classes define the configuration for evaluation:

1. `AbsEvalArgs`: Task-level parameters.
   - `eval_name`: Task name (e.g., "msmarco") [FlagEmbedding/abc/evaluation/arguments.py:14-17]().
   - `dataset_dir`: Path to local dataset files [FlagEmbedding/abc/evaluation/arguments.py:18-25]().
   - `search_top_k`: Retrieval depth [FlagEmbedding/abc/evaluation/arguments.py:46-48]().
   - `eval_metrics`: Metrics to compute [FlagEmbedding/abc/evaluation/arguments.py:75-78]().

2. `AbsEvalModelArgs`: Model-specific parameters.
   - `embedder_name_or_path`: Path to embedder [FlagEmbedding/abc/evaluation/arguments.py:86-88]().
   - `embedder_model_class`: Type of embedder [FlagEmbedding/abc/evaluation/arguments.py:89-91]().
   - `reranker_name_or_path`: Path to reranker [FlagEmbedding/abc/evaluation/arguments.py:119-121]().

Sources:
- [FlagEmbedding/abc/evaluation/arguments.py:9-189]()

### Evaluation Runner

The `AbsEvalRunner` class orchestrates the entire evaluation process. It uses `FlagAutoModel` and `FlagAutoReranker` to instantiate the underlying models [FlagEmbedding/abc/evaluation/runner.py:47-93]().

```python
# Initialization of models within the runner
embedder, reranker = self.get_models(self.model_args)
retriever = EvalDenseRetriever(
    embedder,
    search_top_k=self.eval_args.search_top_k,
    overwrite=self.eval_args.overwrite
)
```

Sources:
- [FlagEmbedding/abc/evaluation/runner.py:102-110]()

### Data Loader

The `AbsEvalDataLoader` class provides methods for loading evaluation datasets. It supports both local files (via `_load_local_corpus`, etc.) and remote HuggingFace datasets (via `_load_remote_corpus`, etc.) [FlagEmbedding/abc/evaluation/data_loader.py:106-169](). Concrete implementations like `MSMARCOEvalDataLoader` or `MIRACLEvalDataLoader` specify the exact dataset names and splits available [FlagEmbedding/evaluation/msmarco/data_loader.py:13-37](), [FlagEmbedding/evaluation/miracl/data_loader.py:13-40]().

Sources:
- [FlagEmbedding/abc/evaluation/data_loader.py:14-170]()

### Retriever and Reranker

`EvalDenseRetriever` implements the retrieval logic:
1. Encodes the corpus using `embedder.encode_corpus()` [FlagEmbedding/abc/evaluation/searcher.py:125-127]().
2. Encodes queries using `embedder.encode_queries()` [FlagEmbedding/abc/evaluation/searcher.py:129]().
3. Indexes corpus embeddings using `faiss` [FlagEmbedding/abc/evaluation/searcher.py:145]().
4. Searches for top-k documents per query [FlagEmbedding/abc/evaluation/searcher.py:146]().

`EvalReranker` takes the output of the retriever and refines the ranking using a cross-encoder model via `reranker.compute_score()` [FlagEmbedding/abc/evaluation/searcher.py:218-223]().

Sources:
- [FlagEmbedding/abc/evaluation/searcher.py:71-157]()
- [FlagEmbedding/abc/evaluation/searcher.py:160-248]()

### Evaluator

The `AbsEvaluator` class manages the high-level evaluation logic. It checks for existing search results to avoid redundant computation [FlagEmbedding/abc/evaluation/evaluator.py:151-158]() and calls the retriever and reranker in sequence [FlagEmbedding/abc/evaluation/evaluator.py:172-230]().

Sources:
- [FlagEmbedding/abc/evaluation/evaluator.py:18-143]()

## Evaluation Metrics

The framework utilizes `pytrec_eval` for core metric computation and custom logic for MRR and Capped Recall.

| Metric | Code Entity | Description |
|--------|-------------|-------------|
| NDCG@k | `evaluate_metrics` | Normalized Discounted Cumulative Gain [FlagEmbedding/abc/evaluation/utils.py:129]() |
| MAP@k | `evaluate_metrics` | Mean Average Precision [FlagEmbedding/abc/evaluation/utils.py:130]() |
| Recall@k | `evaluate_metrics` | Recall at k [FlagEmbedding/abc/evaluation/utils.py:131]() |
| MRR@k | `evaluate_mrr` | Mean Reciprocal Rank [FlagEmbedding/abc/evaluation/utils.py:14-52]() |
| R_cap@k | `evaluate_recall_cap` | Capped Recall [FlagEmbedding/abc/evaluation/utils.py:56-91]() |

Sources:
- [FlagEmbedding/abc/evaluation/utils.py:14-147]()

## Faiss Indexing

The indexing system uses `faiss.index_factory` to create efficient search structures. It defaults to an "Inner Product" metric and supports GPU acceleration if available [FlagEmbedding/abc/evaluation/utils.py:173-182]().

```python
# Internal Faiss indexing logic
faiss_index = faiss.index_factory(corpus_embeddings.shape[-1], index_factory, faiss.METRIC_INNER_PRODUCT)
faiss_index.train(corpus_embeddings)
faiss_index.add(corpus_embeddings)
```

Sources:
- [FlagEmbedding/abc/evaluation/utils.py:150-189]()

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/evaluation/air_bench/__main__.py](FlagEmbedding/evaluation/air_bench/__main__.py)
- [FlagEmbedding/evaluation/air_bench/runner.py](FlagEmbedding/evaluation/air_bench/runner.py)
- [FlagEmbedding/evaluation/beir/__main__.py](FlagEmbedding/evaluation/beir/__main__.py)
- [FlagEmbedding/evaluation/beir/arguments.py](FlagEmbedding/evaluation/beir/arguments.py)
- [FlagEmbedding/evaluation/beir/data_loader.py](FlagEmbedding/evaluation/beir/data_loader.py)
- [FlagEmbedding/evaluation/beir/runner.py](FlagEmbedding/evaluation/beir/runner.py)
- [FlagEmbedding/evaluation/bright/__init__.py](FlagEmbedding/evaluation/bright/__init__.py)
- [FlagEmbedding/evaluation/bright/__main__.py](FlagEmbedding/evaluation/bright/__main__.py)
- [FlagEmbedding/evaluation/bright/arguments.py](FlagEmbedding/evaluation/bright/arguments.py)
- [FlagEmbedding/evaluation/bright/data_loader.py](FlagEmbedding/evaluation/bright/data_loader.py)
- [FlagEmbedding/evaluation/bright/prompts.py](FlagEmbedding/evaluation/bright/prompts.py)
- [FlagEmbedding/evaluation/bright/runner.py](FlagEmbedding/evaluation/bright/runner.py)
- [FlagEmbedding/evaluation/bright/searcher.py](FlagEmbedding/evaluation/bright/searcher.py)
- [FlagEmbedding/evaluation/custom/__main__.py](FlagEmbedding/evaluation/custom/__main__.py)
- [FlagEmbedding/evaluation/miracl/__init__.py](FlagEmbedding/evaluation/miracl/__init__.py)
- [FlagEmbedding/evaluation/miracl/__main__.py](FlagEmbedding/evaluation/miracl/__main__.py)
- [FlagEmbedding/evaluation/miracl/runner.py](FlagEmbedding/evaluation/miracl/runner.py)
- [FlagEmbedding/evaluation/mkqa/__init__.py](FlagEmbedding/evaluation/mkqa/__init__.py)
- [FlagEmbedding/evaluation/mkqa/__main__.py](FlagEmbedding/evaluation/mkqa/__main__.py)
- [FlagEmbedding/evaluation/mkqa/data_loader.py](FlagEmbedding/evaluation/mkqa/data_loader.py)
- [FlagEmbedding/evaluation/mkqa/evaluator.py](FlagEmbedding/evaluation/mkqa/evaluator.py)
- [FlagEmbedding/evaluation/mkqa/runner.py](FlagEmbedding/evaluation/mkqa/runner.py)
- [FlagEmbedding/evaluation/mldr/__init__.py](FlagEmbedding/evaluation/mldr/__init__.py)
- [FlagEmbedding/evaluation/mldr/__main__.py](FlagEmbedding/evaluation/mldr/__main__.py)
- [FlagEmbedding/evaluation/mldr/data_loader.py](FlagEmbedding/evaluation/mldr/data_loader.py)
- [FlagEmbedding/evaluation/mldr/runner.py](FlagEmbedding/evaluation/mldr/runner.py)
- [FlagEmbedding/evaluation/msmarco/__main__.py](FlagEmbedding/evaluation/msmarco/__main__.py)
- [FlagEmbedding/evaluation/mteb/__main__.py](FlagEmbedding/evaluation/mteb/__main__.py)
- [FlagEmbedding/evaluation/mteb/arguments.py](FlagEmbedding/evaluation/mteb/arguments.py)
- [FlagEmbedding/evaluation/mteb/runner.py](FlagEmbedding/evaluation/mteb/runner.py)
- [FlagEmbedding/evaluation/mteb/searcher.py](FlagEmbedding/evaluation/mteb/searcher.py)
- [docs/source/API/evaluation/miracl.rst](docs/source/API/evaluation/miracl.rst)
- [docs/source/API/evaluation/miracl/data_loader.rst](docs/source/API/evaluation/miracl/data_loader.rst)
- [docs/source/API/evaluation/miracl/runner.rst](docs/source/API/evaluation/miracl/runner.rst)
- [examples/evaluation/air_bench/eval_air_bench.sh](examples/evaluation/air_bench/eval_air_bench.sh)
- [examples/evaluation/beir/eval_beir.sh](examples/evaluation/beir/eval_beir.sh)
- [examples/evaluation/bright/eval_bright_short.sh](examples/evaluation/bright/eval_bright_short.sh)
- [examples/evaluation/miracl/eval_miracl.sh](examples/evaluation/miracl/eval_miracl.sh)
- [examples/evaluation/mkqa/eval_mkqa.sh](examples/evaluation/mkqa/eval_mkqa.sh)
- [examples/evaluation/mldr/eval_mldr.sh](examples/evaluation/mldr/eval_mldr.sh)
- [examples/evaluation/msmarco/eval_msmarco.sh](examples/evaluation/msmarco/eval_msmarco.sh)
- [examples/evaluation/mteb/eval_mteb.sh](examples/evaluation/mteb/eval_mteb.sh)
- [imgs/bge_logo.jpg](imgs/bge_logo.jpg)

</details>



## Purpose

This document details the benchmark datasets available in the FlagEmbedding toolkit and explains how to evaluate embedding and reranking models against these benchmarks. The evaluation framework supports a wide range of datasets to measure retrieval performance, multilingual capabilities, and task-specific effectiveness. For information about the evaluation framework architecture itself, see [Evaluation Framework](6.1).

## Overview of Available Benchmarks

FlagEmbedding provides a comprehensive set of benchmark datasets to thoroughly evaluate embedding and reranking models:

| Benchmark | Description | Languages | Key Metrics |
|-----------|-------------|-----------|------------|
| MTEB | Massive Text Embedding Benchmark with diverse tasks | Multiple | Task-specific |
| BEIR | Benchmark for Information Retrieval | English | nDCG@10, Recall@100 |
| MSMARCO | Microsoft Machine Reading Comprehension | English | nDCG@10, Recall@100 |
| MIRACL | Multilingual Information Retrieval | 18 languages | nDCG@10, Recall@100 |
| MLDR | Multilingual Document Retrieval | 13 languages | nDCG@10 |
| MKQA | Multilingual Knowledge Q&A | 26 languages | QA-Recall@k |
| AIR-Bench | Advanced Information Retrieval Benchmark | Multiple | Task-specific |
| BRIGHT | Benchmark for Reasoning-intensive Retrieval | English | nDCG@10 |
| Custom | User-provided evaluation datasets | Any | User-selected |

Sources: [FlagEmbedding/evaluation/mteb/runner.py:22-25](), [FlagEmbedding/evaluation/mkqa/data_loader.py:15-26](), [FlagEmbedding/evaluation/bright/runner.py:14-17]()

## Benchmark Ecosystem

### Benchmark System Overview

The benchmark system is built on abstract base classes that ensure a consistent interface across different datasets. Each benchmark implements a specific `AbsEvalRunner` and `AbsEvalDataLoader`.

```mermaid
flowchart TD
    subgraph "Evaluation Framework Components"
        AbsEvalRunner["AbsEvalRunner [FlagEmbedding/abc/evaluation.py]"] --> MTEBRunner["MTEBEvalRunner [FlagEmbedding/evaluation/mteb/runner.py]"]
        AbsEvalRunner --> BEIRRunner["BEIREvalRunner [FlagEmbedding/evaluation/beir/runner.py]"]
        AbsEvalRunner --> MSMARCORunner["MSMARCOEvalRunner [FlagEmbedding/evaluation/msmarco/runner.py]"]
        AbsEvalRunner --> MIRACLRunner["MIRACLEvalRunner [FlagEmbedding/evaluation/miracl/runner.py]"]
        AbsEvalRunner --> MKQARunner["MKQAEvalRunner [FlagEmbedding/evaluation/mkqa/runner.py]"]
        AbsEvalRunner --> MLDRRunner["MLDREvalRunner [FlagEmbedding/evaluation/mldr/runner.py]"]
        AbsEvalRunner --> AIRBenchRunner["AIRBenchEvalRunner [FlagEmbedding/evaluation/air_bench/runner.py]"]
        AbsEvalRunner --> BrightRunner["BrightEvalRunner [FlagEmbedding/evaluation/bright/runner.py]"]
        AbsEvalRunner --> CustomRunner["CustomEvalRunner [FlagEmbedding/evaluation/custom/runner.py]"]
        
        AbsEvalDataLoader["AbsEvalDataLoader [FlagEmbedding/abc/evaluation.py]"] --> MKQALoader["MKQAEvalDataLoader [FlagEmbedding/evaluation/mkqa/data_loader.py]"]
        AbsEvalDataLoader --> BrightLoader["BrightShortEvalDataLoader [FlagEmbedding/evaluation/bright/data_loader.py]"]
        AbsEvalDataLoader --> MLDREvalDataLoader["MLDREvalDataLoader [FlagEmbedding/evaluation/mldr/data_loader.py]"]
    end
```

Sources: [FlagEmbedding/evaluation/mteb/runner.py:22-30](), [FlagEmbedding/evaluation/mkqa/data_loader.py:15-18](), [FlagEmbedding/evaluation/bright/runner.py:14-22]()

### Evaluation Process Flow

The following diagram illustrates how natural language queries and documents are processed through the code entities of the evaluation runners.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Queries["'What is BGE?'"]
        Docs["'BGE stands for BAAI General Embedding...'"]
    end

    subgraph "Code Entity Space"
        Runner["MTEBEvalRunner.run() [FlagEmbedding/evaluation/mteb/runner.py:136]"]
        Retriever["MTEBEvalDenseRetriever [FlagEmbedding/evaluation/mteb/searcher.py:7]"]
        Embedder["embedder.encode_queries() [FlagEmbedding/evaluation/mteb/searcher.py:53]"]
        Reranker["MTEBEvalReranker [FlagEmbedding/evaluation/mteb/searcher.py:103]"]
        
        Runner --> Retriever
        Retriever --> Embedder
        Runner --> Reranker
    end

    Queries -.-> Embedder
    Docs -.-> Retriever
    Embedder -.-> Scores["Similarity Scores"]
    Scores -.-> Reranker
```

Sources: [FlagEmbedding/evaluation/mteb/runner.py:136-176](), [FlagEmbedding/evaluation/mteb/searcher.py:7-109]()

## Common Evaluation Arguments

Across all benchmarks, FlagEmbedding uses a consistent set of evaluation arguments divided into two categories:

### Evaluation Setup Arguments (EvalArgs)

These define the evaluation parameters and dataset configuration:

- `eval_name`: Name of the evaluation task (e.g., `msmarco`, `beir`, `miracl`).
- `dataset_dir`: Path to the dataset directory.
- `dataset_names`: List of dataset names to evaluate.
- `splits`: Dataset splits to evaluate (default: "test").
- `corpus_embd_save_dir`: Directory to save corpus embeddings.
- `output_dir`: Directory to save evaluation results.
- `search_top_k`: Top-K results for initial retrieval (default: 1000).
- `rerank_top_k`: Top-K results for reranking (default: 100).
- `k_values`: List of K values for evaluation metrics.
- `eval_metrics`: Metrics used for evaluation (e.g., `ndcg_at_10`, `recall_at_100`).

### Model Configuration Arguments (ModelArgs)

These configure the embedding and reranking models:

- `embedder_name_or_path`: Name or path to the embedding model.
- `reranker_name_or_path`: Name or path to the reranker model.
- `devices`: List of devices used for inference (e.g., `cuda:0 cuda:1`).
- `reranker_max_length`: Maximum length for reranker input.

Sources: [FlagEmbedding/evaluation/mteb/arguments.py](), [examples/evaluation/miracl/eval_miracl.sh:7-29]()

## Detailed Benchmark Descriptions

### MTEB (Massive Text Embedding Benchmark)

MTEB is a comprehensive benchmark for evaluating embedding models across diverse tasks. The `MTEBEvalRunner` handles task-specific configurations such as instructions and pooling strategies.

**Key Logic:**
- `MTEBEvalDenseRetriever.encode_queries`: Handles query embedding generation [FlagEmbedding/evaluation/mteb/searcher.py:53-65]().
- `MTEBEvalDenseRetriever.encode_corpus`: Concatenates title and text for document embedding [FlagEmbedding/evaluation/mteb/searcher.py:67-83]().
- `MTEBEvalRunner.read_results`: Aggregates results from MTEB JSON outputs [FlagEmbedding/evaluation/mteb/runner.py:52-95]().

### BRIGHT (Benchmark for Reasoning-intensive Retrieval)

BRIGHT is designed to evaluate models on retrieval tasks requiring complex reasoning.

**Special Logic:**
- `BrightEvalRunner` distinguishes between `short` and `long` task types [FlagEmbedding/evaluation/bright/runner.py:29-34]().
- It utilizes specialized instructions for different datasets defined in `BrightShortInstructions` and `BrightLongInstructions` [FlagEmbedding/evaluation/bright/runner.py:88-93]().

### MKQA (Multilingual Knowledge Questions and Answers)

MKQA focuses on cross-lingual retrieval where the answer might be in a different language than the query.

**Special Metric:**
- `MKQAEvaluator.compute_metrics`: Implements `qa_recall_at_k`, which checks if the retrieved document contains the gold answer string [FlagEmbedding/evaluation/mkqa/evaluator.py:87-116]().
- Uses `normalize_text` utility to ensure fair answer matching [FlagEmbedding/evaluation/mkqa/data_loader.py:110-120]().

**Supported Languages:**
- 26 languages including `en`, `ar`, `ja`, `ko`, `ru`, `es`, `zh_cn`, etc. [FlagEmbedding/evaluation/mkqa/data_loader.py:19-26]().

### MIRACL (Multilingual Information Retrieval)

MIRACL evaluates retrieval across 18 languages.

**Example Execution:**
```bash
python -m FlagEmbedding.evaluation.miracl \
    --eval_name miracl \
    --dataset_dir ./miracl/data \
    --dataset_names bn hi sw te th yo \
    --splits dev \
    --search_top_k 1000 --rerank_top_k 100 \
    --embedder_name_or_path BAAI/bge-m3 \
    --reranker_name_or_path BAAI/bge-reranker-v2-m3 \
    --devices cuda:0 cuda:1
```
Sources: [examples/evaluation/miracl/eval_miracl.sh:1-38]()

## Evaluation Implementation Details

### Retriever and Reranker Integration

The `AbsEvalRunner` uses `load_retriever_and_reranker` to initialize the search components.

```mermaid
sequenceDiagram
    participant R as Runner (e.g., MTEBEvalRunner)
    participant M as Model Loading (get_models)
    participant DR as Dense Retriever
    participant RR as Reranker

    R->>M: get_models(model_args)
    M-->>R: embedder, reranker
    R->>DR: Initialize(embedder, search_top_k)
    Note over DR: MTEBEvalDenseRetriever [searcher.py:7]
    alt Reranker Provided
        R->>RR: Initialize(reranker, rerank_top_k)
        Note over RR: MTEBEvalReranker [searcher.py:103]
    end
```

Sources: [FlagEmbedding/evaluation/mteb/runner.py:36-50](), [FlagEmbedding/evaluation/bright/runner.py:45-60]()

### Metric Computation

Metrics are computed using the `evaluate_metrics` method in the evaluator class, often leveraging `pytrec_eval` for standard IR metrics like nDCG and Recall, or custom logic for QA tasks.

- **Standard IR:** `ndcg_at_10`, `recall_at_100` [examples/evaluation/miracl/eval_miracl.sh:20]().
- **QA Tasks:** `qa_recall_at_k` [FlagEmbedding/evaluation/mkqa/evaluator.py:113-114]().

Sources: [FlagEmbedding/evaluation/mkqa/evaluator.py:87-116](), [FlagEmbedding/evaluation/bright/runner.py:113-119]()

---

# Page: Custom Evaluation

# Custom Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/evaluation/air_bench/__init__.py](FlagEmbedding/evaluation/air_bench/__init__.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [FlagEmbedding/evaluation/custom/__init__.py](FlagEmbedding/evaluation/custom/__init__.py)
- [FlagEmbedding/evaluation/custom/data_loader.py](FlagEmbedding/evaluation/custom/data_loader.py)
- [FlagEmbedding/evaluation/custom/runner.py](FlagEmbedding/evaluation/custom/runner.py)
- [examples/README.md](examples/README.md)
- [examples/evaluation/README.md](examples/evaluation/README.md)
- [examples/finetune/embedder/README.md](examples/finetune/embedder/README.md)
- [examples/finetune/reranker/README.md](examples/finetune/reranker/README.md)
- [examples/inference/embedder/README.md](examples/inference/embedder/README.md)
- [examples/inference/reranker/README.md](examples/inference/reranker/README.md)

</details>



This document provides a comprehensive guide to creating and running custom evaluations in the FlagEmbedding toolkit. While FlagEmbedding provides built-in support for standard benchmarks like MTEB, BEIR, and MSMARCO (see [Benchmarks](#6.2)), this guide focuses on how to evaluate embedding and reranking models on your own custom datasets using the provided data loading infrastructure.

## Overview of Custom Evaluation

Custom evaluation allows you to assess the performance of FlagEmbedding models on domain-specific or proprietary datasets. The evaluation system supports both dense retrieval (using embeddings) and reranking, providing a complete picture of model performance.

```mermaid
flowchart TB
    subgraph "Custom Evaluation Process"
        direction TB
        PrepareData["Prepare Custom Dataset"] --> SetupArgs["Configure Evaluation Args"]
        SetupArgs --> LoadModels["Load Models"]
        LoadModels --> RunEval["Run Evaluation"]
        RunEval --> AnalyzeResults["Analyze Results"]
    end

    subgraph "Dataset Structure"
        direction TB
        Corpus["corpus.jsonl"] --- Queries["split_queries.jsonl"]
        Queries --- Qrels["split_qrels.jsonl"]
    end

    PrepareData -.-> Corpus
    RunEval -.-> Metrics["Compute Metrics<br>NDCG, Recall, Precision, MRR"]
```

Sources: [examples/evaluation/README.md:3-24](). [FlagEmbedding/abc/evaluation/arguments.py:9-80](). [FlagEmbedding/abc/evaluation/runner.py:16-35]().

## Dataset Format

To evaluate models on your custom dataset, you must prepare three essential files in JSONL format within a single directory. The system uses a specific naming convention to identify splits (e.g., `test`, `dev`).

| File | Description | Example Format |
|------|-------------|----------------|
| `corpus.jsonl` | Contains documents for the search index | `{"id": "doc_id", "text": "document text", "title": "optional title"}` |
| `<split>_queries.jsonl` | Contains queries for evaluation | `{"id": "query_id", "text": "query text"}` |
| `<split>_qrels.jsonl` | Contains relevance judgments (ground truth) | `{"qid": "query_id", "docid": "doc_id", "relevance": score}` |

Sources: [examples/evaluation/README.md:32-38](). [FlagEmbedding/abc/evaluation/arguments.py:18-25]().

## Custom Evaluation Architecture

The custom evaluation system is built upon an extensible hierarchy of abstract classes defined in the `abc` (Abstract Base Class) module. This ensures that custom evaluations benefit from the same robust logic used for standard benchmarks.

```mermaid
classDiagram
    direction TB
    
    class AbsEvalArgs {
        +eval_name: str
        +dataset_dir: str
        +splits: str
        +search_top_k: int
        +rerank_top_k: int
    }
    
    class AbsEvalModelArgs {
        +embedder_name_or_path: str
        +embedder_model_class: str
        +reranker_name_or_path: str
        +reranker_model_class: str
        +devices: List[str]
    }
    
    class AbsEvalRunner {
        +eval_args: AbsEvalArgs
        +model_args: AbsEvalModelArgs
        +get_models()
        +load_retriever_and_reranker()
        +load_data_loader()
    }
    
    class AbsEvalDataLoader {
        +eval_name: str
        +dataset_dir: str
        +load_corpus()
        +load_queries()
    }
    
    class AbsEvaluator {
        +eval_name: str
        +data_loader: AbsEvalDataLoader
        +__call__()
    }
    
    AbsEvalRunner --> AbsEvalArgs
    AbsEvalRunner --> AbsEvalModelArgs
    AbsEvalRunner --> AbsEvalDataLoader
    AbsEvalRunner --> AbsEvaluator
```

Sources: [FlagEmbedding/abc/evaluation/arguments.py:9-148](). [FlagEmbedding/abc/evaluation/runner.py:16-35](). [FlagEmbedding/abc/evaluation/evaluator.py:18-36]().

## Evaluation Pipeline

The evaluation pipeline bridges the gap between the natural language data and the high-performance retrieval code. It manages model loading, embedding generation, and metric calculation.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        JSONL["corpus.jsonl / queries.jsonl"]
    end

    subgraph "Code Entity Space"
        Runner["AbsEvalRunner"]
        Retriever["EvalDenseRetriever"]
        Reranker["EvalReranker"]
        Loader["AbsEvalDataLoader"]
        Model["FlagAutoModel"]
    end

    JSONL --> Loader
    Loader --> Runner
    Runner --> Model
    Model --> Retriever
    Retriever --> Faiss["faiss.index_factory"]
```

Sources: [FlagEmbedding/abc/evaluation/runner.py:47-93](). [FlagEmbedding/abc/evaluation/searcher.py:71-157](). [FlagEmbedding/abc/evaluation/utils.py:150-188]().

## Running Custom Evaluation

Evaluation is triggered via the `FlagEmbedding.evaluation.custom` module. It requires specifying both evaluation environment parameters and model configurations.

### Configuration Arguments

Key arguments for the evaluation setup:

*   **`dataset_dir`**: Local path containing the JSONL files. [FlagEmbedding/abc/evaluation/arguments.py:18-25]().
*   **`embedder_model_class`**: Must be specified for custom models. Options include `encoder-only-base`, `encoder-only-m3`, `decoder-only-base`, `decoder-only-icl`. [FlagEmbedding/abc/evaluation/arguments.py:89-91]().
*   **`reranker_model_class`**: Options include `encoder-only-base`, `decoder-only-base`, `decoder-only-layerwise`, `decoder-only-lightweight`. [FlagEmbedding/abc/evaluation/arguments.py:122-124]().
*   **`search_top_k`**: Number of documents to retrieve in the initial dense search (default: 1000). [FlagEmbedding/abc/evaluation/arguments.py:46-48]().
*   **`rerank_top_k`**: Number of top documents to pass to the reranker (default: 100). [FlagEmbedding/abc/evaluation/arguments.py:49-49]().

### Example Execution

The following shell command demonstrates a typical custom evaluation run involving both an embedder and a reranker:

```bash
python -m FlagEmbedding.evaluation.custom \
    --eval_name custom_test \
    --dataset_dir ./data/custom_data \
    --splits test \
    --corpus_embd_save_dir ./data/custom_data/corpus_embd \
    --output_dir ./data/custom_data/results \
    --search_top_k 1000 \
    --rerank_top_k 100 \
    --embedder_name_or_path BAAI/bge-m3 \
    --embedder_model_class encoder-only-m3 \
    --reranker_name_or_path BAAI/bge-reranker-v2-m3 \
    --reranker_model_class encoder-only-base \
    --devices cuda:0
```

Sources: [examples/evaluation/README.md:358-379](). [FlagEmbedding/abc/evaluation/arguments.py:9-148]().

## Evaluation Process Internals

The internal flow is managed by the `AbsEvaluator` class, which coordinates retrieval and scoring.

```mermaid
sequenceDiagram
    participant R as AbsEvalRunner
    participant D as AbsEvalDataLoader
    participant RT as EvalDenseRetriever
    participant RR as EvalReranker
    participant U as utils.py

    R->>D: load_corpus()
    R->>D: load_queries(split)
    R->>RT: __call__(corpus, queries)
    RT->>U: index(corpus_embeddings)
    RT->>U: search(query_embeddings)
    RT-->>R: retrieval_results
    Note over R,RR: Optional Reranking Stage
    R->>RR: __call__(corpus, queries, retrieval_results)
    RR-->>R: reranked_results
    R->>U: evaluate_metrics(qrels, results)
```

Sources: [FlagEmbedding/abc/evaluation/evaluator.py:102-182](). [FlagEmbedding/abc/evaluation/searcher.py:75-157](). [FlagEmbedding/abc/evaluation/utils.py:95-147]().

## Metrics and Output

The system calculates standard IR metrics using `pytrec_eval` and custom implementations for MRR.

| Metric | Description | Code Reference |
|--------|-------------|----------------|
| **NDCG** | Normalized Discounted Cumulative Gain | [FlagEmbedding/abc/evaluation/utils.py:116-147]() |
| **MAP** | Mean Average Precision | [FlagEmbedding/abc/evaluation/utils.py:116-147]() |
| **Recall** | Standard and Capped Recall | [FlagEmbedding/abc/evaluation/utils.py:56-91]() |
| **MRR** | Mean Reciprocal Rank | [FlagEmbedding/abc/evaluation/utils.py:14-52]() |

Results can be outputted in either `json` or `markdown` format, controlled by the `eval_output_method` argument. [FlagEmbedding/abc/evaluation/arguments.py:68-71]().

Sources: [FlagEmbedding/abc/evaluation/utils.py:14-147](). [FlagEmbedding/abc/evaluation/arguments.py:63-78]().

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/utils/__init__.py](FlagEmbedding/utils/__init__.py)
- [scripts/README.md](scripts/README.md)
- [scripts/add_reranker_score.py](scripts/add_reranker_score.py)
- [scripts/hn_mine.py](scripts/hn_mine.py)
- [scripts/split_data_by_length.py](scripts/split_data_by_length.py)

</details>



This page documents the helper scripts and utilities available in the FlagEmbedding toolkit that support data preparation, model training, and optimization tasks. These utilities are designed to help users efficiently prepare data for fine-tuning embedding and reranker models.

## Overview of Utilities

FlagEmbedding provides several utility scripts to facilitate common tasks in the preparation of training data. These scripts are primarily located in the `scripts/` directory and handle tasks ranging from negative sampling to sequence length optimization.

```mermaid
graph TD
    subgraph "FlagEmbedding_Utility_Scripts"
        HN["hn_mine.py (Hard Negative Mining)"]
        KD["add_reranker_score.py (Teacher Scoring)"]
        DS["split_data_by_length.py (Length Splitting)"]
    end

    subgraph "Training_Pipeline"
        RAW["Raw Data (.jsonl)"] --> HN
        HN --> MINED["Data with Hard Negatives"]
        MINED --> KD
        KD --> SCORED["Data with Teacher Scores"]
        SCORED --> TRAIN["Fine-tuning Process"]
        RAW --> DS
        DS --> TRAIN
    end
```

Sources: [scripts/README.md:1-81](), [scripts/hn_mine.py:14-40](), [scripts/add_reranker_score.py:9-16]()

## Hard Negative Mining

Hard negative mining is a technique used to improve the quality of fine-tuned embedding models by identifying challenging negative examples. These "hard negatives" are semantically closer to the query than random negatives, providing better training signals for the model to learn fine-grained discriminability.

For details, see [Hard Negative Mining](#7.1).

### Logic Flow

The `hn_mine.py` script uses an embedder to create a vector index of potential candidates and then searches for the most similar items that are not labeled as positive.

```mermaid
sequenceDiagram
    participant D as DataArgs
    participant M as ModelArgs
    participant E as AbsEmbedder (FlagAutoModel)
    participant F as FAISS Index
    
    D->>E: Provide corpus and queries
    E->>E: encode() & encode_queries()
    E->>F: create_index(embeddings)
    F->>F: batch_search()
    F-->>D: Return Top-K indices
    D->>D: Filter out 'pos' & Sample 'negative_number'
    D->>D: Save to output_file
```

Sources: [scripts/hn_mine.py:102-126](), [scripts/hn_mine.py:138-194](), [scripts/README.md:14-26]()

### Usage Summary

| Parameter | Description |
|-----------|-------------|
| `input_file` | JSONL data with `query`, `pos`, and optionally `neg` [scripts/hn_mine.py:19-21]() |
| `range_for_sampling` | The range (e.g., "10-210") to sample negatives from the top-k results [scripts/hn_mine.py:28-30]() |
| `negative_number` | Number of negatives to include per query [scripts/hn_mine.py:31-33]() |
| `embedder_model_class` | Type of model: `encoder-only-base`, `encoder-only-m3`, `decoder-only-base`, `decoder-only-icl` [scripts/hn_mine.py:50-52]() |

Sources: [scripts/hn_mine.py:14-92](), [scripts/README.md:28-46]()

## Knowledge Distillation with Teacher Scores

Knowledge distillation allows a student model to learn from the soft labels (scores) of a more powerful teacher model (typically a cross-encoder reranker). The `add_reranker_score.py` script automates the generation of these scores.

For details, see [Knowledge Distillation](#7.2).

### Scoring Mechanism

The utility uses `FlagAutoReranker` to compute scores for every query-passage pair found in the input training data.

```mermaid
flowchart LR
    subgraph "add_reranker_score.py"
        direction TB
        RERANK["FlagAutoReranker.from_finetuned()"]
        LOAD["Load JSONL Data"]
        PAIR["Create (query, text) Pairs"]
        COMP["compute_score()"]
        SAVE["Write pos_scores & neg_scores"]

        LOAD --> PAIR
        PAIR --> COMP
        RERANK --> COMP
        COMP --> SAVE
    end
```

Sources: [scripts/add_reranker_score.py:85-106](), [scripts/add_reranker_score.py:108-133]()

### Usage Summary

| Parameter | Description |
|-----------|-------------|
| `reranker_name_or_path` | The teacher model (e.g., `BAAI/bge-reranker-v2-m3`) [scripts/add_reranker_score.py:30-32]() |
| `reranker_model_class` | Class type: `encoder-only-base`, `decoder-only-base`, `decoder-only-layerwise`, `decoder-only-lightweight` [scripts/add_reranker_score.py:33-35]() |
| `cutoff_layers` | Specific layers to use for layerwise or lightweight rerankers [scripts/add_reranker_score.py:73-75]() |

Sources: [scripts/add_reranker_score.py:9-81](), [scripts/README.md:61-80]()

## Data Splitting by Length

The `split_data_by_length.py` utility allows users to partition large training datasets into multiple files based on the token length of the sequences. This is critical for optimizing training speed and memory usage by grouping similar sequence lengths together, minimizing padding.

### Splitting Process

The `SplitByLengthHandler` uses a tokenizer to calculate the maximum length across the query, positive, and negative passages for each training example.

```mermaid
flowchart TD
    A["Input JSONL"] --> B["SplitByLengthHandler"]
    B --> C["AutoTokenizer.from_pretrained()"]
    C --> D["Calculate max_length for (query + pos + neg)"]
    D --> E{"Length in range?"}
    E -- "0-500" --> F["file_len-0-500.jsonl"]
    E -- "500-1000" --> G["file_len-500-1000.jsonl"]
    E -- "..." --> H["..."]
```

Sources: [scripts/split_data_by_length.py:38-49](), [scripts/split_data_by_length.py:53-73](), [scripts/split_data_by_length.py:134-149]()

### Important Parameters

| Parameter | Description |
|-----------|-------------|
| `length_list` | Thresholds for splitting (default: `0, 500, 1000, 2000, 3000, 4000, 5000, 6000, 7000`) [scripts/split_data_by_length.py:30]() |
| `model_name_or_path` | The model/tokenizer used to measure sequence length [scripts/split_data_by_length.py:31]() |
| `num_proc` | Number of processes for parallel tokenization [scripts/split_data_by_length.py:32]() |

Sources: [scripts/split_data_by_length.py:24-35](), [scripts/README.md:97-105]()

## Data Format for Fine-tuning

The utilities process and generate data in a consistent JSONL format. A standard training instance after passing through both hard negative mining and teacher scoring looks as follows:

```json
{
  "query": "What is the capital of France?",
  "pos": ["Paris is the capital of France."],
  "neg": ["Lyon is a major city in France.", "Berlin is the capital of Germany."],
  "pos_scores": [0.98],
  "neg_scores": [0.45, 0.12]
}
```

- `query`: The search query.
- `pos`: List of positive (relevant) documents.
- `neg`: List of negative (irrelevant) documents (often populated by `hn_mine.py`).
- `pos_scores` / `neg_scores`: Teacher scores (populated by `add_reranker_score.py`).

Sources: [scripts/add_reranker_score.py:121-129](), [scripts/hn_mine.py:181-192](), [scripts/README.md:28-29]()

---

# Page: Hard Negative Mining

# Hard Negative Mining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorials/7_Fine-tuning/7.2.1_Hard_Negative_Mining.ipynb](Tutorials/7_Fine-tuning/7.2.1_Hard_Negative_Mining.ipynb)
- [scripts/README.md](scripts/README.md)
- [scripts/add_reranker_score.py](scripts/add_reranker_score.py)
- [scripts/hn_mine.py](scripts/hn_mine.py)
- [scripts/split_data_by_length.py](scripts/split_data_by_length.py)

</details>



Hard negative mining is a technique used in embedding model training to improve the quality of sentence embeddings by identifying challenging negative examples. In the context of the FlagEmbedding toolkit, these "hard negatives" are semantically similar to query texts but do not satisfy the query's intent. Training on these difficult cases forces the model to learn more discriminative features and subtle differences between similar instances [Tutorials/7_Fine-tuning/7.2.1_Hard_Negative_Mining.ipynb:14-17]().

## Overview of Hard Negative Mining

The process involves using an existing embedding model to project a corpus into a vector space, then retrieving documents that are close to the query but are not labeled as positive. These documents are sampled to form a set of negatives that are more informative for training than random selections [scripts/README.md:28-31]().

### Data Flow and System Architecture

The following diagram bridges the natural language concepts to the specific code entities used in the mining process.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Q["Query Text"]
        P["Positive Documents"]
        C["Candidate Pool / Corpus"]
    end

    subgraph "Code Entity Space (scripts/hn_mine.py)"
        M["AbsEmbedder (FlagAutoModel)"]
        FAISS["faiss.IndexFlatIP"]
        DA["DataArgs"]
        MA["ModelArgs"]
    end

    Q -- "encode_queries()" --> M
    C -- "encode()" --> M
    M -- "create_index()" --> FAISS
    FAISS -- "batch_search()" --> TopK["Top-K Results"]
    TopK -- "find_knn_neg()" --> Filtered["Filtered Hard Negatives"]
    
    DA -. "input_file / output_file" .-> Filtered
    MA -. "embedder_name_or_path" .-> M
```
Sources: [scripts/hn_mine.py:10-11](), [scripts/hn_mine.py:102-126](), [scripts/hn_mine.py:138-193]()

## Implementation Details

The mining utility is primarily driven by the `scripts/hn_mine.py` script, which utilizes `faiss` for high-performance vector similarity search [scripts/hn_mine.py:8-10]().

### Configuration Classes

The script uses two main dataclasses to manage configuration:
*   **`DataArgs`**: Manages file paths, sampling ranges, and search settings [scripts/hn_mine.py:14-40]().
*   **`ModelArgs`**: Manages the embedding model configuration, including pooling methods and inference precision [scripts/hn_mine.py:42-93]().

### Core Mining Logic

The mining logic is encapsulated in the `find_knn_neg` function. It follows a specific sequence of operations:

1.  **Corpus Preparation**: It aggregates all unique positive and negative texts from the input file or a provided `candidate_pool` [scripts/hn_mine.py:150-164]().
2.  **Embedding Generation**: It uses `model.encode()` for the corpus and `model.encode_queries()` for the queries [scripts/hn_mine.py:166-168]().
3.  **Indexing**: A FAISS index (Inner Product) is created via `create_index()` [scripts/hn_mine.py:102-111]().
4.  **Negative Selection**: For each query, it retrieves the top-K documents and filters out any that are already labeled as positive for that query [scripts/hn_mine.py:181-188]().
5.  **Sampling**: It samples `negative_number` of texts from the specified `range_for_sampling` [scripts/hn_mine.py:190-192]().

```mermaid
sequenceDiagram
    participant Main as main()
    participant KNN as find_knn_neg()
    participant Model as AbsEmbedder
    participant Index as faiss.Index

    Main->>KNN: Calls with DataArgs & ModelArgs
    KNN->>Model: encode(corpus)
    KNN->>Model: encode_queries(queries)
    KNN->>Index: create_index(p_vecs)
    KNN->>Index: batch_search(q_vecs)
    Index-->>KNN: all_inxs (Top-K indices)
    loop For each query
        KNN->>KNN: Filter out positives
        KNN->>KNN: Sample from range_for_sampling
    end
    KNN-->>Main: Return updated train_data
```
Sources: [scripts/hn_mine.py:102-193](), [scripts/hn_mine.py:228-241]()

## Usage and Configuration

### Command-line Execution

The script is typically executed from the command line. Below is a standard configuration for mining negatives using a BGE base model:

```bash
python hn_mine.py \
--input_file toy_finetune_data.jsonl \
--output_file toy_finetune_data_minedHN.jsonl \
--range_for_sampling 2-200 \
--negative_number 15 \
--use_gpu_for_searching \
--embedder_name_or_path BAAI/bge-base-en-v1.5
```
Sources: [scripts/README.md:19-26]()

### Key Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `input_file` | `str` | Required | JSONL file containing `query`, `pos`, and optionally `neg` [scripts/hn_mine.py:19-21](). |
| `range_for_sampling` | `str` | `"10-210"` | The rank range from which to sample negatives. Larger values (e.g., `60-300`) reduce difficulty [scripts/hn_mine.py:28-30](), [scripts/README.md:31](). |
| `negative_number` | `int` | `15` | Number of negatives to sample per query [scripts/hn_mine.py:31-33](). |
| `candidate_pool` | `str` | `None` | JSONL file with a `'text'` key for each line to define a global search corpus [scripts/hn_mine.py:25-27](). |
| `embedder_model_class` | `str` | `None` | Options: `encoder-only-base`, `encoder-only-m3`, `decoder-only-base`, `decoder-only-icl` [scripts/hn_mine.py:50-52](). |

## Integration in the Pipeline

Hard negative mining is often followed by **Teacher Scoring** to facilitate knowledge distillation. Once `hn_mine.py` produces a file with hard negatives, `add_reranker_score.py` can be used to generate cross-encoder scores for those pairs [scripts/README.md:48-57]().

### Data Preprocessing Utilities

Before mining or training, large datasets can be split by sequence length to optimize batching and memory usage:

*   **`split_data_by_length.py`**: Uses a `SplitByLengthHandler` to categorize training pairs into bins based on token count (e.g., 0-500, 500-1000) [scripts/split_data_by_length.py:38-48]().
*   **Tokenization**: It uses `AutoTokenizer` from the `transformers` library to calculate `max_length` across the query, positive, and negative texts [scripts/split_data_by_length.py:45-67]().

Sources: [scripts/add_reranker_score.py:84-134](), [scripts/split_data_by_length.py:1-11]()

---

# Page: Knowledge Distillation

# Knowledge Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py](FlagEmbedding/abc/finetune/embedder/AbsArguments.py)
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py](FlagEmbedding/abc/finetune/embedder/AbsModeling.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py)
- [scripts/README.md](scripts/README.md)
- [scripts/add_reranker_score.py](scripts/add_reranker_score.py)
- [scripts/hn_mine.py](scripts/hn_mine.py)
- [scripts/split_data_by_length.py](scripts/split_data_by_length.py)

</details>



Knowledge distillation in FlagEmbedding is a technique for training student embedding models to mimic the behavior of larger, more powerful teacher models (typically rerankers). This process transfers the fine-grained ranking capabilities of cross-encoders into the efficient vector space of bi-encoders.

## Knowledge Distillation Pipeline

The distillation workflow transforms raw training data into a score-enriched dataset used for training with specialized loss functions.

```mermaid
graph TD
    subgraph "Data Preparation Space"
        Input["train_data.jsonl"]
        HN["hn_mine.py"]
        Scorer["add_reranker_score.py"]
    end

    subgraph "Code Entity Space"
        AutoReranker["FlagAutoReranker"]
        AbsModel["AbsEmbedderModel"]
        DistillLoss["distill_loss()"]
    end

    Input --> HN
    HN -->|"Data with Hard Negatives"| Scorer
    Scorer -->|"Uses"| AutoReranker
    Scorer -->|"Enriched JSONL"| AbsModel
    AbsModel -->|"Computes"| DistillLoss
```
Sources: [scripts/add_reranker_score.py:6-16](), [scripts/hn_mine.py:10-24](), [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-51]()

## Generating Teacher Scores

The utility script `add_reranker_score.py` is the primary tool for generating the soft targets required for distillation. It utilizes `FlagAutoReranker` to compute scores for every query-passage pair in the training set.

### Score Generation Flow
The script processes the input JSONL, flattens the positive and negative passages into pairs, and performs batch inference.

```mermaid
sequenceDiagram
    participant Script as add_reranker_score.py
    participant Auto as FlagAutoReranker
    participant Data as train_data.jsonl
    
    Script->>Auto: from_finetuned(reranker_name_or_path)
    Note over Script, Auto: Loads model class specified in ModelArgs
    Script->>Data: Read line (query, pos, neg)
    Script->>Auto: compute_score(pairs)
    Auto-->>Script: scores (List[float])
    Script->>Data: Append pos_scores, neg_scores
    Note over Script: Save to output_file
```
Sources: [scripts/add_reranker_score.py:84-134](), [scripts/README.md:48-80]()

### Execution Example
To generate scores using a BGE reranker:
```bash
python add_reranker_score.py \
--input_file toy_finetune_data_minedHN.jsonl \
--output_file toy_finetune_data_score.jsonl \
--reranker_name_or_path BAAI/bge-reranker-v2-m3 \
--reranker_batch_size 3000
```
Sources: [scripts/README.md:52-57](), [scripts/add_reranker_score.py:58-60]()

## Distillation Loss Implementation

Distillation logic is encapsulated in the `AbsEmbedderModel` class. When `knowledge_distillation` is enabled in `AbsEmbedderDataArguments`, the trainer expects `pos_scores` and `neg_scores` in the input features.

### Core Loss Function: `distill_loss`
The system supports different loss types to handle the distribution alignment between teacher and student.

| Loss Type | Description | File Reference |
| :--- | :--- | :--- |
| `kl_div` | Standard Kullback-Leibler divergence between the softmax of teacher scores and student scores. | [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:281-295]() |
| `m3_kd_loss` | A specialized weighted cross-entropy loss designed for multi-vector models like BGE-M3. | [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:297-318]() |

### Loss Computation Logic
The model handles distillation differently depending on whether in-batch negatives are used:

1.  **No In-Batch Negatives**: Uses `_compute_no_in_batch_neg_loss`. Distillation is computed only on the provided group (positives + mined negatives) [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:149-170]().
2.  **In-Batch Negatives**: Uses `_compute_in_batch_neg_loss`. The teacher targets are typically aligned with the local group size [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:171-204]().

Sources: [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:149-204](), [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:91-94]()

## Integration with Embedding Models

The distillation framework is compatible with multiple architectures via inheritance from `AbsEmbedderModel`.

### Decoder-Only Models
For models like `BiDecoderOnlyEmbedderModel`, distillation typically uses the `last_token` pooling method to generate representations before computing similarity scores against teacher targets.

```mermaid
graph TD
    subgraph "BiDecoderOnlyEmbedderModel"
        Forward["forward()"]
        Encode["encode()"]
        Pool["_sentence_embedding()"]
        Sim["compute_score()"]
    end

    Forward --> Encode
    Encode --> Pool
    Pool -->|"last_token/cls/mean"| Sim
    Sim -->|"Student Scores"| Distill["distill_loss()"]
    Teacher["Teacher Targets"] --> Distill
```
Sources: [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py:12-56](), [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py:109-142]()

### Parameter Configuration
Key arguments in `AbsEmbedderTrainingArguments` that control distillation behavior:
*   `kd_loss_type`: Choice between `kl_div` or `m3_kd_loss` [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:141]().
*   `temperature`: Controls the sharpness of the student score distribution [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:136]().

## Self-Distillation (BGE-M3)
The `EncoderOnlyEmbedderM3Model` implements a specialized form of distillation where the ensemble of dense, sparse, and ColBERT scores acts as a teacher for the individual retrieval heads.

*   **Logic**: If `use_self_distill` is active, the model detaches the ensemble scores to create `self_teacher_targets` and applies `kl_div` loss to each individual component [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:455-463]().

Sources: [FlagEmbedding/finetune/embedder/encoder_only/m3/modeling.py:455-470]()

## Summary of Data Flow
1.  **Input**: JSONL with `query`, `pos`, `neg`.
2.  **Scoring**: `add_reranker_score.py` adds `pos_scores` and `neg_scores`.
3.  **Loading**: `AbsEmbedderDataArguments` detects `knowledge_distillation=True`.
4.  **Training**: `AbsEmbedderModel` computes `distill_loss` using teacher targets.

Sources: [scripts/add_reranker_score.py:121-133](), [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:91-94](), [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:280-285]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [docs/README.md](docs/README.md)
- [docs/source/API/abc.rst](docs/source/API/abc.rst)
- [docs/source/API/evaluation.rst](docs/source/API/evaluation.rst)
- [docs/source/API/evaluation/beir.rst](docs/source/API/evaluation/beir.rst)
- [docs/source/API/inference.rst](docs/source/API/inference.rst)
- [docs/source/C-MTEB.rst](docs/source/C-MTEB.rst)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This document provides a technical reference for the key classes and methods in the FlagEmbedding library. It covers core abstract base classes, concrete implementations for embedders and rerankers, and the evaluation framework. For information about model specifics, see [Models Overview](#1.3); for usage examples, see [Examples & Tutorials](#9).

## Core Abstract Classes

FlagEmbedding is built on a foundation of abstract base classes that define the interfaces for embedding, reranking, and evaluation components. For detailed method signatures and implementation requirements, see [Core Abstract Classes](#8.1).

### AbsEmbedder and AbsReranker
These classes define the standard interface for model inference. Subclasses must implement device-specific logic for encoding and scoring.

- `AbsEmbedder`: Abstract base for all embedding models [FlagEmbedding/abc/inference/AbsEmbedder.py:24-444]().
- `AbsReranker`: Abstract base for all reranker models [FlagEmbedding/abc/inference/AbsReranker.py:23-361]().

### AbsEmbedderModel and AbsRerankerModel
These classes provide the structure for the underlying neural network models used during fine-tuning.

- `AbsEmbedderModel`: Base class for training embedding models [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:19-146]().
- `AbsRerankerModel`: Base class for training reranker models [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:20-132]().

## Model Classes

Concrete model classes implement specific architectures and features, such as multi-vector support in BGE-M3 or in-context learning in LLM-based embedders. For a full list of parameters and behaviors, see [Model Classes](#8.2).

### Embedder Implementations
- `FlagModel`: Standard encoder-only embedding model [FlagEmbedding/inference/embedder/encoder_only/base.py:11-303]().
- `BGEM3FlagModel`: Multi-functional model supporting dense, sparse, and ColBERT retrieval [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-778]().
- `FlagICLModel`: Decoder-only model supporting few-shot examples for in-context learning [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-556]().

### Reranker Implementations
- `FlagReranker`: Standard cross-encoder reranker [FlagEmbedding/inference/reranker/encoder_only/base.py:14-205]().
- `FlagLLMReranker`: Decoder-only reranker using LLM logits for scoring [FlagEmbedding/inference/reranker/decoder_only/base.py:171-421]().
- `LayerWiseFlagLLMReranker`: Optimized LLM reranker using specific hidden layers [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-599]().
- `LightWeightFlagLLMReranker`: Reranker utilizing layer compression for efficiency [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:91-724]().

## Evaluation Classes

The evaluation framework consists of runners that orchestrate data loading, retrieval, and metric calculation. For details on benchmarking and custom dataset evaluation, see [Evaluation Classes](#8.3).

### Key Evaluation Entities
- `AbsEvalRunner`: Coordinates the evaluation pipeline, including model loading and metric reporting [FlagEmbedding/abc/evaluation/runner.py:16-272]().
- `AbsEvaluator`: Base class for evaluating specific benchmarks like BEIR or MIRACL [FlagEmbedding/abc/evaluation/evaluator.py:18-431]().
- `EvalDenseRetriever`: Handles dense vector retrieval using Faiss indexing [FlagEmbedding/abc/evaluation/searcher.py:71-158]().
- `AbsEvalDataLoader`: Abstract base for loading evaluation datasets [FlagEmbedding/abc/evaluation/data_loader.py:14-244]().

## Code Architecture Diagrams

### System Entity Mapping
The following diagram bridges the natural language retrieval concepts to the specific code entities used in the evaluation and inference pipelines.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Query["User Query"]
        Corpus["Document Corpus"]
        Rel["Relevance Judgments"]
    end

    subgraph "Code Entity Space (Evaluation)"
        Runner["AbsEvalRunner"]
        Loader["AbsEvalDataLoader"]
        Retriever["EvalDenseRetriever"]
        Metrics["evaluate_metrics()"]
    end

    subgraph "Code Entity Space (Inference)"
        AutoModel["FlagAutoModel"]
        AbsEmb["AbsEmbedder"]
        AbsRer["AbsReranker"]
    end

    Runner --> Loader
    Loader -->|loads| Query
    Loader -->|loads| Corpus
    Loader -->|loads| Rel
    
    Runner --> Retriever
    Retriever -->|uses| AbsEmb
    AbsEmb -->|loaded by| AutoModel
    
    Runner --> Metrics
    Metrics -->|compares results with| Rel
```
Sources: [FlagEmbedding/abc/evaluation/runner.py:16-272](), [FlagEmbedding/abc/evaluation/searcher.py:71-158](), [FlagEmbedding/abc/evaluation/utils.py:95-147]()

### Model Hierarchy and Auto-Loading
This diagram shows the relationship between abstract definitions and the concrete classes instantiated via the auto-loading mechanism.

```mermaid
flowchart TD
    subgraph "Abstract Base Classes"
        AE["AbsEmbedder"]
        AR["AbsReranker"]
    end

    subgraph "Auto-Loading Registry"
        FAM["FlagAutoModel.from_finetuned()"]
        FAR["FlagAutoReranker.from_finetuned()"]
    end

    subgraph "Concrete Implementations"
        BM["FlagModel"]
        M3["BGEM3FlagModel"]
        ICL["FlagICLModel"]
        RR["FlagReranker"]
        LLRR["FlagLLMReranker"]
    end

    FAM -.->|maps to| BM
    FAM -.->|maps to| M3
    FAM -.->|maps to| ICL
    
    FAR -.->|maps to| RR
    FAR -.->|maps to| LLRR

    BM --|> AE
    M3 --|> AE
    ICL --|> AE
    RR --|> AR
    LLRR --|> AR
```
Sources: [FlagEmbedding/abc/evaluation/runner.py:37-93](), [FlagEmbedding/abc/inference/AbsEmbedder.py:24-50](), [FlagEmbedding/abc/inference/AbsReranker.py:23-50]()

## Configuration and Arguments

The library uses specialized dataclasses for handling arguments across different stages of the lifecycle.

- **Evaluation Arguments**: `AbsEvalArgs` for general task settings and `AbsEvalModelArgs` for model-specific inference parameters [FlagEmbedding/abc/evaluation/arguments.py:10-155]().
- **Fine-tuning Arguments**: `AbsEmbedderDataArguments` and `AbsRerankerDataArguments` define data paths and group sizes [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:18](), [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:18]().

| Argument Class | Purpose | Source |
| :--- | :--- | :--- |
| `AbsEvalArgs` | Task names, output directories, and metric choices. | [FlagEmbedding/abc/evaluation/arguments.py:10]() |
| `AbsEvalModelArgs` | Model paths, pooling methods, and device settings. | [FlagEmbedding/abc/evaluation/arguments.py:82]() |
| `AIRBenchEvalModelArgs` | Specialized arguments for AIR-Bench evaluation. | [FlagEmbedding/evaluation/air_bench/arguments.py:7]() |

Sources: [FlagEmbedding/abc/evaluation/arguments.py:1-155](), [FlagEmbedding/evaluation/air_bench/arguments.py:1-108]()

---

# Page: Core Abstract Classes

# Core Abstract Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py](FlagEmbedding/abc/finetune/embedder/AbsArguments.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py](FlagEmbedding/abc/finetune/embedder/AbsModeling.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)

</details>



This page documents the core abstract base classes that form the foundation of the FlagEmbedding framework. These classes define the interfaces and common functionality for embedding models, rerankers, evaluation components, and fine-tuning processes.

## Abstract Class Hierarchy Overview

FlagEmbedding is built around a set of abstract base classes that define the interfaces and common functionality across the system. Below is a diagram showing the key abstract classes and their relationships:

```mermaid
classDiagram
    class AbsEmbedder {
        <<abstract>>
        +model
        +tokenizer
        +encode_queries()
        +encode_corpus()
        +encode()
        +encode_single_device()
    }

    class AbsReranker {
        <<abstract>>
        +model
        +tokenizer
        +compute_score()
        +compute_score_single_gpu()
    }

    class AbsEmbedderModel {
        <<abstract>>
        +encode()*
        +compute_loss()*
        +compute_score()*
    }

    class AbsRerankerModel {
        <<abstract>>
        +forward()*
    }

    class AbsEmbedderRunner {
        <<abstract>>
        +load_tokenizer_and_model()
        +load_trainer()
    }

    class AbsRerankerRunner {
        <<abstract>>
        +load_tokenizer_and_model()
        +load_trainer()
    }

    AbsEmbedderRunner ..> AbsEmbedderModel : manages training of
    AbsRerankerRunner ..> AbsRerankerModel : manages training of
```

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:24-44]()
- [FlagEmbedding/abc/inference/AbsReranker.py:23-44]()
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-109]()
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:16-45]()
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-37]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-37]()

## Core Inference Abstract Classes

The inference system is built around two main abstract classes: `AbsEmbedder` and `AbsReranker`. These classes provide the interface for creating embedding vectors and computing relevance scores between text pairs.

### AbsEmbedder

`AbsEmbedder` is the abstract base class for all embedding models. It handles initialization, device management, and provides multi-process support for generating embeddings.

```mermaid
classDiagram
    class AbsEmbedder {
        <<abstract>>
        +model: Any
        +tokenizer: Any
        +target_devices: List[str]
        +batch_size: int
        +query_max_length: int
        +passage_max_length: int
        +encode_queries()
        +encode_corpus()
        +encode()
        +encode_single_device()*
        +get_target_devices()
    }

    class BaseEmbedder {
        +pooling_method: str
        +encode_single_device()
    }

    class M3Embedder {
        +pooling_method: str
        +encode_single_device()
        +compute_lexical_matching_score()
    }

    class BaseLLMEmbedder {
        +encode_single_device()
    }

    class ICLLLMEmbedder {
        +prefix: str
        +set_examples()
        +encode_single_device()
    }

    AbsEmbedder <|-- BaseEmbedder
    AbsEmbedder <|-- M3Embedder
    AbsEmbedder <|-- BaseLLMEmbedder
    AbsEmbedder <|-- ICLLLMEmbedder
```

Key implementations of `AbsEmbedder` include `BaseEmbedder` for encoder-only models [FlagEmbedding/inference/embedder/encoder_only/base.py:11-11](), `M3Embedder` for multi-functional M3 models [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-20](), and `BaseLLMEmbedder` for decoder-only architectures [FlagEmbedding/inference/embedder/decoder_only/base.py:32-32]().

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:24-90]()
- [FlagEmbedding/inference/embedder/encoder_only/base.py:11-89]()
- [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-109]()
- [FlagEmbedding/inference/embedder/decoder_only/base.py:32-108]()
- [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-128]()

### AbsReranker

`AbsReranker` is the abstract base class for reranking models. It defines the interface for computing scores between query-passage pairs, supporting both cross-encoders and LLM-based scoring.

```mermaid
classDiagram
    class AbsReranker {
        <<abstract>>
        +compute_score()
        +compute_score_single_gpu()*
        +get_detailed_inputs()
    }

    class BaseReranker {
        +compute_score_single_gpu()
    }

    class BaseLLMReranker {
        +compute_score_single_gpu()
    }

    class LayerWiseLLMReranker {
        +cutoff_layers: List[int]
        +compute_score_single_gpu()
    }

    class LightweightLLMReranker {
        +compress_layers: List[int]
        +compress_ratio: int
        +compute_score_single_gpu()
    }

    AbsReranker <|-- BaseReranker
    AbsReranker <|-- BaseLLMReranker
    AbsReranker <|-- LayerWiseLLMReranker
    AbsReranker <|-- LightweightLLMReranker
```

Concrete implementations handle the specifics of scoring: `BaseReranker` uses sequence classification [FlagEmbedding/inference/reranker/encoder_only/base.py:14-14](), while `BaseLLMReranker` and its variants (`LayerWiseLLMReranker`, `LightweightLLMReranker`) use causal language models with specific pooling strategies [FlagEmbedding/inference/reranker/decoder_only/base.py:171-171](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-38](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-90]().

Sources:
- [FlagEmbedding/abc/inference/AbsReranker.py:23-85]()
- [FlagEmbedding/inference/reranker/encoder_only/base.py:14-76]()
- [FlagEmbedding/inference/reranker/decoder_only/base.py:171-224]()
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-134]()
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Fine-tuning Abstract Classes

The fine-tuning framework uses abstract classes to standardize the training process across different model architectures.

### Modeling and Data

- **AbsEmbedderModel**: An abstract `nn.Module` for training embedders. It defines methods for `encode`, `compute_score`, and `compute_loss`. It supports advanced features like In-Batch Negatives, Cross-Device Negatives, and Matryoshka Representation Learning (MRL) [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-70]().
- **AbsRerankerModel**: An abstract class for training rerankers, requiring the implementation of a `forward` method that returns scores and loss [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:16-45]().
- **AbsEmbedderTrainDataset**: Standardizes the loading of training data from JSON/JSONL files, supporting hard negatives and knowledge distillation (teacher scores) [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:23-81]().

### Runners

The "Runner" classes orchestrate the training lifecycle:
- **AbsEmbedderRunner** / **AbsRerankerRunner**: Handle tokenizer/model loading, dataset preparation, trainer initialization, and the execution of the `train()` loop [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-37](), [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-37]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-109]()
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:16-45]()
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:23-151]()
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-154]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-153]()

## Key Shared Methods

### Device Management
The `get_target_devices` static method is used by both embedders and rerankers to resolve device strings into a list of available hardware identifiers (CUDA, NPU, MUSA, MPS, or CPU).

| Class | Method | File Reference |
| :--- | :--- | :--- |
| `AbsEmbedder` | `get_target_devices` | [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]() |
| `AbsReranker` | `get_target_devices` | [FlagEmbedding/abc/inference/AbsReranker.py:98-141]() |

### Instruction Formatting
The `get_detailed_instruct` method allows models to combine task-specific instructions with input text using a configurable format string.

| Class | Method | File Reference |
| :--- | :--- | :--- |
| `AbsEmbedder` | `get_detailed_instruct` | [FlagEmbedding/abc/inference/AbsEmbedder.py:156-172]() |
| `AbsReranker` | `get_detailed_instruct` | [FlagEmbedding/abc/inference/AbsReranker.py:142-155]() |

### Multi-Process Pooling
For high-throughput inference, these classes manage a process pool to distribute encoding or scoring tasks across multiple devices.
- `start_multi_process_pool` [FlagEmbedding/abc/inference/AbsEmbedder.py:306-342]()
- `stop_multi_process_pool` [FlagEmbedding/abc/inference/AbsEmbedder.py:368-388]()
- `encode_multi_process` [FlagEmbedding/abc/inference/AbsEmbedder.py:391-422]()

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:109-422]()
- [FlagEmbedding/abc/inference/AbsReranker.py:98-155]()

---

# Page: Model Classes

# Model Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py](FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)
- [FlagEmbedding/utils/transformers_compat.py](FlagEmbedding/utils/transformers_compat.py)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports_v5.py](tests/test_imports_v5.py)
- [tests/test_infer_embedder_basic.py](tests/test_infer_embedder_basic.py)
- [tests/test_infer_reranker_basic.py](tests/test_infer_reranker_basic.py)

</details>



This document details the concrete model implementation classes in the FlagEmbedding toolkit. These classes implement the abstract interfaces defined in the Core Abstract Classes ([8.1]()) and provide specific functionality for different types of embedding and reranking models.

## Class Hierarchy Overview

The FlagEmbedding toolkit organizes model classes into two primary categories: Embedder models (for generating text embeddings) and Reranker models (for scoring query-document relevance). Each category includes various implementations for different model architectures and use cases.

```mermaid
classDiagram
    direction TB
    
    class "AbsEmbedder" {
        <<abstract>>
        encode_queries()
        encode_corpus()
    }
    
    class "AbsReranker" {
        <<abstract>>
        rerank()
        compute_score()
    }
    
    class "BaseEmbedder" {
        +encode_queries()
        +encode_corpus()
    }
    
    class "M3Embedder" {
        +encode_queries()
        +encode_corpus()
        +compute_lexical_matching_score()
    }
    
    class "BaseLLMEmbedder" {
        +encode_queries()
        +encode_corpus()
    }
    
    class "ICLLLMEmbedder" {
        +encode_queries()
        +encode_corpus()
        +set_examples()
    }
    
    class "BaseReranker" {
        +compute_score_single_gpu()
    }
    
    class "BaseLLMReranker" {
        +compute_score_single_gpu()
    }
    
    class "LayerWiseLLMReranker" {
        +compute_score_single_gpu()
    }
    
    class "LightweightLLMReranker" {
        +compute_score_single_gpu()
    }
    
    AbsEmbedder <|-- BaseEmbedder
    AbsEmbedder <|-- M3Embedder
    AbsEmbedder <|-- BaseLLMEmbedder
    AbsEmbedder <|-- ICLLLMEmbedder
    
    AbsReranker <|-- BaseReranker
    AbsReranker <|-- BaseLLMReranker
    AbsReranker <|-- LayerWiseLLMReranker
    AbsReranker <|-- LightweightLLMReranker
```

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:24-65]()
- [FlagEmbedding/abc/inference/AbsReranker.py:23-62]()
- [FlagEmbedding/inference/embedder/encoder_only/base.py:11-60]()
- [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-73]()
- [FlagEmbedding/inference/embedder/decoder_only/base.py:32-77]()
- [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-88]()

## Auto Model Loading System

FlagEmbedding provides an automated model loading system that simplifies the instantiation of appropriate model classes. This system maps model names to their respective implementations, handling configuration details automatically.

```mermaid
flowchart TD
    subgraph "Auto-Loading System"
        direction LR
        FlagAutoModel["FlagAutoModel"]
        FlagAutoReranker["FlagAutoReranker"]
        
        AUTO_EMBEDDER_MAPPING["AUTO_EMBEDDER_MAPPING"]
        AUTO_RERANKER_MAPPING["AUTO_RERANKER_MAPPING"]
        
        EmbedderConfig["EmbedderConfig"]
        RerankerConfig["RerankerConfig"]
    end
    
    subgraph "Natural Language Space (Model Names)"
        M3_NAME["'bge-m3'"]
        BASE_NAME["'bge-large-en-v1.5'"]
        ICL_NAME["'bge-en-icl'"]
        RERANK_NAME["'bge-reranker-v2-gemma'"]
    end
    
    subgraph "Code Entity Space (Concrete Classes)"
        FlagModel["FlagModel"]
        BGEM3FlagModel["BGEM3FlagModel"]
        FlagLLMModel["FlagLLMModel"]
        FlagICLModel["FlagICLModel"]
        FlagReranker["FlagReranker"]
        FlagLLMReranker["FlagLLMReranker"]
    end
    
    FlagAutoModel -- "from_finetuned()" --> AUTO_EMBEDDER_MAPPING
    FlagAutoReranker -- "from_finetuned()" --> AUTO_RERANKER_MAPPING
    
    M3_NAME --> AUTO_EMBEDDER_MAPPING
    BASE_NAME --> AUTO_EMBEDDER_MAPPING
    ICL_NAME --> AUTO_EMBEDDER_MAPPING
    RERANK_NAME --> AUTO_RERANKER_MAPPING
    
    AUTO_EMBEDDER_MAPPING -- "lookup" --> EmbedderConfig
    AUTO_RERANKER_MAPPING -- "lookup" --> RerankerConfig
    
    EmbedderConfig -- "model_class" --> FlagModel
    EmbedderConfig -- "model_class" --> BGEM3FlagModel
    EmbedderConfig -- "model_class" --> FlagICLModel
    RerankerConfig -- "model_class" --> FlagLLMReranker
```

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-115]()
- [FlagEmbedding/inference/auto_reranker.py:14-81]()
- [FlagEmbedding/inference/embedder/model_mapping.py:10-246]()
- [FlagEmbedding/inference/reranker/model_mapping.py:10-75]()

## Embedder Model Classes

### FlagModel / BaseEmbedder

`BaseEmbedder` (often aliased as `FlagModel`) is the standard embedder implementation for encoder-only models like BERT-based architectures. It supports dense vector embedding generation with various pooling strategies.

Key features:
- **Architecture**: Supports encoder-only transformer architectures via `AutoModel` [FlagEmbedding/inference/embedder/encoder_only/base.py:83-88]().
- **Pooling**: Implements `cls` (default) or `mean` pooling [FlagEmbedding/inference/embedder/encoder_only/base.py:38-50]().
- **Usage**: Used for BGE Base models (v1, v1.5).

Sources:
- [FlagEmbedding/inference/embedder/encoder_only/base.py:11-60]()
- [FlagEmbedding/inference/embedder/model_mapping.py:19-19]()

### BGEM3FlagModel / M3Embedder

`M3Embedder` extends basic embedding capabilities with multi-vector representation, supporting dense, sparse, and ColBERT modes.

Key features:
- **Multi-Functionality**: Returns dense embeddings, lexical weights (sparse), and ColBERT vectors [FlagEmbedding/inference/embedder/encoder_only/m3.py:68-70]().
- **Lexical Matching**: Includes `compute_lexical_matching_score` for token-level matching [FlagEmbedding/inference/embedder/encoder_only/m3.py:134-153]().
- **Architecture**: Uses a specialized `EncoderOnlyEmbedderM3ModelForInference` [FlagEmbedding/inference/embedder/encoder_only/m3.py:98-109]().

Sources:
- [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-110]()
- [FlagEmbedding/inference/embedder/model_mapping.py:20-20]()

### FlagLLMModel / BaseLLMEmbedder

`BaseLLMEmbedder` implements embedding functionality for decoder-only language models (e.g., Gemma, Mistral).

Key features:
- **Architecture**: Uses decoder-only models via `AutoModel` [FlagEmbedding/inference/embedder/decoder_only/base.py:99-104]().
- **Pooling**: Exclusively uses `last_token_pool` [FlagEmbedding/inference/embedder/decoder_only/base.py:12-30]().
- **Instruction**: Supports query instruction formatting like `"Instruct: {}\nQuery: {}"` [FlagEmbedding/inference/embedder/decoder_only/base.py:65-65]().

Sources:
- [FlagEmbedding/inference/embedder/decoder_only/base.py:32-77]()
- [FlagEmbedding/inference/embedder/model_mapping.py:21-21]()

### FlagICLModel / ICLLLMEmbedder

`ICLLLMEmbedder` extends decoder-only embedders with support for In-Context Learning (ICL).

Key features:
- **Few-Shot**: Allows setting examples via `set_examples` to condition the embedding [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-153]().
- **Formatting**: Uses specialized formats for instructions and examples (e.g., `<instruct>{}\n<query>{}\n<response>{}`) [FlagEmbedding/inference/embedder/decoder_only/icl.py:73-78]().

Sources:
- [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-128]()
- [FlagEmbedding/inference/embedder/model_mapping.py:22-22]()

## Reranker Model Classes

### FlagReranker / BaseReranker

Standard implementation for encoder-only reranking models (Cross-Encoders).

Key features:
- **Architecture**: Uses `AutoModelForSequenceClassification` [FlagEmbedding/inference/reranker/encoder_only/base.py:71-75]().
- **Scoring**: Computes a single relevance score between query and passage pairs [FlagEmbedding/inference/reranker/encoder_only/base.py:78-100]().
- **Normalization**: Optional `sigmoid` normalization [FlagEmbedding/inference/reranker/encoder_only/base.py:10-11]().

Sources:
- [FlagEmbedding/inference/reranker/encoder_only/base.py:14-65]()

### FlagLLMReranker / BaseLLMReranker

Implements reranking for decoder-only language models.

Key features:
- **Yes/No Logic**: Often uses the logit of a specific token (like "Yes") to determine relevance [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32]().
- **Architecture**: Uses `AutoModelForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/base.py:183-188]().

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/base.py:171-200]()

### LayerWiseFlagLLMReranker / LayerWiseLLMReranker

A specialized reranker that extracts scores from multiple transformer layers.

Key features:
- **Multi-Layer Scoring**: Utilizes `cutoff_layers` to compute scores at intermediate steps [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:104-105]().
- **Architecture**: Specifically designed for models like `LayerWiseMiniCPMForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:118-123]().

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-134]()

### LightWeightFlagLLMReranker / LightweightLLMReranker

Optimized reranker implementation focusing on inference efficiency.

Key features:
- **Compression**: Supports `compress_layers` and `compress_ratio` to reduce model size/computation [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:137-138]().
- **Architecture**: Often used with `CostWiseGemmaForCausalLM` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:146-147]().

Sources:
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Data Flow: Text to Score

The following diagram illustrates the data flow within a Reranker model class, from natural language input to the final relevance score.

```mermaid
flowchart TD
    subgraph "Input Processing"
        QUERY["Query String"]
        PASSAGE["Passage String"]
        INSTR["Instruction"]
    end
    
    subgraph "Code Entity: BaseReranker / BaseLLMReranker"
        DET_INPUTS["get_detailed_inputs()"]
        TOKENIZER["tokenizer()"]
        MODEL["model.forward()"]
        POOLING["last_logit_pool() / sigmoid()"]
    end
    
    QUERY --> DET_INPUTS
    PASSAGE --> DET_INPUTS
    INSTR --> DET_INPUTS
    
    DET_INPUTS -- "sentence_pairs" --> TOKENIZER
    TOKENIZER -- "input_ids" --> MODEL
    MODEL -- "logits" --> POOLING
    POOLING -- "score" --> OUTPUT["Relevance Score"]
```

Sources:
- [FlagEmbedding/abc/inference/AbsReranker.py:157-170]()
- [FlagEmbedding/inference/reranker/encoder_only/base.py:130-154]()
- [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32]()
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:18-35]()

---

# Page: Evaluation Classes

# Evaluation Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/data_loader.py](FlagEmbedding/abc/evaluation/data_loader.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [FlagEmbedding/evaluation/miracl/data_loader.py](FlagEmbedding/evaluation/miracl/data_loader.py)
- [FlagEmbedding/evaluation/msmarco/__init__.py](FlagEmbedding/evaluation/msmarco/__init__.py)
- [FlagEmbedding/evaluation/msmarco/data_loader.py](FlagEmbedding/evaluation/msmarco/data_loader.py)
- [FlagEmbedding/evaluation/msmarco/runner.py](FlagEmbedding/evaluation/msmarco/runner.py)
- [docs/source/API/abc/evaluation.rst](docs/source/API/abc/evaluation.rst)
- [docs/source/API/abc/evaluation/arguments.rst](docs/source/API/abc/evaluation/arguments.rst)
- [docs/source/API/abc/evaluation/data_loader.rst](docs/source/API/abc/evaluation/data_loader.rst)
- [docs/source/API/abc/evaluation/evaluator.rst](docs/source/API/abc/evaluation/evaluator.rst)
- [docs/source/API/abc/evaluation/runner.rst](docs/source/API/abc/evaluation/runner.rst)
- [docs/source/API/abc/evaluation/searcher.rst](docs/source/API/abc/evaluation/searcher.rst)

</details>



This document provides detailed information about the evaluation classes in the FlagEmbedding repository. These classes form the backbone of the evaluation system used to measure the performance of embedding and reranking models on various benchmarks.

## Core Abstract Classes

The evaluation system is built on a set of abstract base classes that define the interfaces for the entire evaluation process. These classes are designed to be extended for specific benchmarks while providing a consistent interface.

Title: Evaluation Class Hierarchy
```mermaid
classDiagram
    class "AbsEvalArgs" {
        +eval_name: str
        +dataset_dir: str
        +splits: List[str]
        +k_values: List[int]
        +corpus_embd_save_dir: str
    }
    
    class "AbsEvalModelArgs" {
        +embedder_name_or_path: str
        +embedder_model_class: str
        +normalize_embeddings: bool
        +devices: List[str]
        +reranker_name_or_path: str
    }
    
    class "AbsEvalDataLoader" {
        +eval_name: str
        +dataset_dir: str
        +load_corpus()
        +load_queries()
        +load_qrels()
    }
    
    class "AbsEvaluator" {
        +eval_name: str
        +data_loader: AbsEvalDataLoader
        +__call__()
        +check_data_info()
    }
    
    class "AbsEvalRunner" {
        +eval_args: AbsEvalArgs
        +model_args: AbsEvalModelArgs
        +get_models()
        +load_retriever_and_reranker()
        +load_data_loader()
        +load_evaluator()
    }
    
    AbsEvalRunner --> "AbsEvalArgs"
    AbsEvalRunner --> "AbsEvalModelArgs"
    AbsEvalRunner --> "AbsEvalDataLoader"
    AbsEvalRunner --> "AbsEvaluator"
```

Sources: 
- [FlagEmbedding/abc/evaluation/arguments.py:9-152]()
- [FlagEmbedding/abc/evaluation/data_loader.py:14-170]()
- [FlagEmbedding/abc/evaluation/evaluator.py:18-125]()
- [FlagEmbedding/abc/evaluation/runner.py:16-138]()

### AbsEvalArgs and AbsEvalModelArgs

`AbsEvalArgs` and `AbsEvalModelArgs` are dataclasses that define the parameters for evaluation runs:

- `AbsEvalArgs`: Contains parameters for the evaluation process [FlagEmbedding/abc/evaluation/arguments.py:9-79]().
  - `eval_name`: Name of the evaluation task (e.g., msmarco, beir).
  - `dataset_dir`: Directory for local datasets or download location.
  - `splits`: Dataset splits to evaluate (default: "test").
  - `k_values`: K values for retrieval metrics (default: [1, 3, 5, 10, 100, 1000]).
  - `search_top_k`: Top k documents to retrieve during the first stage.
  - `rerank_top_k`: Top k documents to rerank during the second stage.

- `AbsEvalModelArgs`: Contains parameters for the models [FlagEmbedding/abc/evaluation/arguments.py:81-152]().
  - `embedder_name_or_path`: Path or HF ID for the embedding model.
  - `embedder_model_class`: Type of model (e.g., 'encoder-only-base', 'encoder-only-m3').
  - `reranker_name_or_path`: Path or HF ID for the reranker model.
  - `devices`: Target devices for inference (e.g., ["cuda:0"]).
  - `query_instruction_for_retrieval`: Instruction string for the embedder.

Sources:
- [FlagEmbedding/abc/evaluation/arguments.py:9-152]()

### AbsEvalDataLoader

`AbsEvalDataLoader` is an abstract base class for loading evaluation datasets [FlagEmbedding/abc/evaluation/data_loader.py:14-32]().

| Method | Description |
|--------|-------------|
| `available_dataset_names()` | Returns a list of supported dataset names [FlagEmbedding/abc/evaluation/data_loader.py:42-46](). |
| `available_splits()` | Returns a list of available splits for a dataset [FlagEmbedding/abc/evaluation/data_loader.py:48-53](). |
| `load_corpus()` | Loads the document corpus (local or remote) [FlagEmbedding/abc/evaluation/data_loader.py:97-113](). |
| `load_queries()` | Loads queries for a dataset and split [FlagEmbedding/abc/evaluation/data_loader.py:143-169](). |
| `load_qrels()` | Loads ground truth relevance judgments [FlagEmbedding/abc/evaluation/data_loader.py:115-141](). |

Sources:
- [FlagEmbedding/abc/evaluation/data_loader.py:14-170]()

### AbsEvaluator

`AbsEvaluator` is responsible for executing the evaluation process and handling result persistence [FlagEmbedding/abc/evaluation/evaluator.py:18-35]().

| Method | Description |
|--------|-------------|
| `__call__()` | Orchestrates the retrieval and reranking pipeline for specified splits [FlagEmbedding/abc/evaluation/evaluator.py:102-182](). |
| `check_data_info()` | Verifies that saved results match the current evaluation configuration [FlagEmbedding/abc/evaluation/evaluator.py:37-78](). |
| `get_corpus_embd_save_dir()` | Determines the directory for saving/loading Faiss index vectors [FlagEmbedding/abc/evaluation/evaluator.py:80-100](). |

Sources:
- [FlagEmbedding/abc/evaluation/evaluator.py:18-182]()

### AbsEvalRunner

`AbsEvalRunner` orchestrates the setup of models, data loaders, and evaluators [FlagEmbedding/abc/evaluation/runner.py:16-30]().

| Method | Description |
|--------|-------------|
| `get_models()` | Uses `FlagAutoModel` and `FlagAutoReranker` to instantiate the underlying models [FlagEmbedding/abc/evaluation/runner.py:37-93](). |
| `load_retriever_and_reranker()` | Wraps raw models into `EvalDenseRetriever` and `EvalReranker` [FlagEmbedding/abc/evaluation/runner.py:95-110](). |
| `evaluate_metrics()` | Static method to compute final metrics (NDCG, Recall) from saved results [FlagEmbedding/abc/evaluation/runner.py:141-165](). |

Sources:
- [FlagEmbedding/abc/evaluation/runner.py:16-165]()

## Retrieval and Reranking Classes

The retrieval and reranking functionality is provided by dedicated searcher classes that bridge the inference models to the evaluation metrics.

Title: Evaluation Searcher Architecture
```mermaid
classDiagram
    class "EvalRetriever" {
        <<Abstract>>
        +embedder: AbsEmbedder
        +search_top_k: int
        +__call__(corpus, queries)
    }
    
    class "EvalDenseRetriever" {
        +__call__(corpus, queries)
    }
    
    class "EvalReranker" {
        +reranker: AbsReranker
        +rerank_top_k: int
        +__call__(queries, results, corpus)
    }
    
    EvalDenseRetriever --|> EvalRetriever
    
    class "AbsEmbedder" {
        +encode_corpus()
        +encode_queries()
    }
    
    class "AbsReranker" {
        +compute_score()
    }
    
    EvalRetriever o-- "AbsEmbedder"
    EvalReranker o-- "AbsReranker"
```

Sources:
- [FlagEmbedding/abc/evaluation/searcher.py:18-166]()

### EvalDenseRetriever

`EvalDenseRetriever` handles first-stage dense retrieval [FlagEmbedding/abc/evaluation/searcher.py:71-74](). It uses an `AbsEmbedder` to generate vectors and performs similarity search via Faiss.

Key behavior:
- `encode_corpus()`: Encodes all documents in the corpus and optionally saves them as `doc.npy` [FlagEmbedding/abc/evaluation/searcher.py:121-128]().
- `index()`: Builds a Faiss index (Inner Product metric) from the corpus embeddings [FlagEmbedding/abc/evaluation/searcher.py:145]().
- `search()`: Performs the actual top-k retrieval for each query embedding [FlagEmbedding/abc/evaluation/searcher.py:146]().

Sources:
- [FlagEmbedding/abc/evaluation/searcher.py:71-157]()
- [FlagEmbedding/abc/evaluation/utils.py:150-188]()

### EvalReranker

`EvalReranker` handles second-stage scoring [FlagEmbedding/abc/evaluation/searcher.py:160-166](). It takes the top candidates from the retriever and re-scores them using a cross-encoder or LLM-based reranker.

Sources:
- [FlagEmbedding/abc/evaluation/searcher.py:160-166]()

## Evaluation Pipeline Data Flow

The following diagram illustrates the data flow from raw dataset files to the final metric computation.

Title: Evaluation Data Flow and Code Entity Association
```mermaid
flowchart TB
    subgraph "Natural Language / Data Space"
        Corpus["corpus.jsonl"]
        Queries["queries.jsonl"]
        Qrels["qrels.jsonl"]
    end

    subgraph "Code Entity Space: Data Loading"
        Loader["AbsEvalDataLoader"]
        CorpusDict["corpus_dict: Dict"]
        QueryDict["queries_dict: Dict"]
    end

    subgraph "Code Entity Space: Retrieval"
        Retriever["EvalDenseRetriever"]
        Embedder["AbsEmbedder"]
        FaissIdx["faiss_index: faiss.Index"]
        SearchResults["results: Dict[qid, Dict[docid, score]]"]
    end

    subgraph "Code Entity Space: Metrics"
        Utils["utils.py"]
        Pytrec["pytrec_eval"]
        Metrics["NDCG, Recall, MRR"]
    end

    Corpus --> Loader
    Queries --> Loader
    Qrels --> Utils
    
    Loader -- "load_corpus()" --> CorpusDict
    Loader -- "load_queries()" --> QueryDict
    
    CorpusDict --> Retriever
    QueryDict --> Retriever
    Retriever -- "embedder.encode_corpus()" --> Embedder
    Embedder --> FaissIdx
    FaissIdx -- "search()" --> SearchResults
    
    SearchResults --> Utils
    Utils -- "evaluate_metrics()" --> Pytrec
    Pytrec --> Metrics
```

Sources:
- [FlagEmbedding/abc/evaluation/data_loader.py:97-169]()
- [FlagEmbedding/abc/evaluation/searcher.py:75-157]()
- [FlagEmbedding/abc/evaluation/utils.py:95-147]()

## Dataset-Specific Implementations

The toolkit provides concrete implementations for major benchmarks, extending the base abstract classes.

### MSMARCO Implementation
- **Runner**: `MSMARCOEvalRunner` [FlagEmbedding/evaluation/msmarco/runner.py:6-24]().
- **DataLoader**: `MSMARCOEvalDataLoader` supports "passage" and "document" datasets [FlagEmbedding/evaluation/msmarco/data_loader.py:13-37]().
- **Remote Loading**: Downloads from `Tevatron/msmarco-passage-corpus` or `irds/msmarco-document` [FlagEmbedding/evaluation/msmarco/data_loader.py:52-67]().

### MIRACL Implementation
- **DataLoader**: `MIRACLEvalDataLoader` supports 18 languages (ar, bn, en, es, fa, fi, fr, hi, id, ja, ko, ru, sw, te, th, zh, de, yo) [FlagEmbedding/evaluation/miracl/data_loader.py:13-24]().
- **Remote Loading**: Fetches corpus from `miracl/miracl-corpus` and qrels/topics from HuggingFace datasets [FlagEmbedding/evaluation/miracl/data_loader.py:41-101]().

Sources:
- [FlagEmbedding/evaluation/msmarco/runner.py:6-24]()
- [FlagEmbedding/evaluation/msmarco/data_loader.py:13-102]()
- [FlagEmbedding/evaluation/miracl/data_loader.py:13-101]()

## Utility Functions

The `utils.py` file provides core logic for metric computation and indexing.

| Function | Metric / Task | Description |
|----------|---------------|-------------|
| `evaluate_mrr` | MRR | Computes Mean Reciprocal Rank at specified k [FlagEmbedding/abc/evaluation/utils.py:14-52](). |
| `evaluate_recall_cap` | R_cap | Computes capped recall (min of relevant docs and k) [FlagEmbedding/abc/evaluation/utils.py:56-91](). |
| `evaluate_metrics` | NDCG, MAP, Recall, P | Wrapper for `pytrec_eval` to compute standard IR metrics [FlagEmbedding/abc/evaluation/utils.py:95-147](). |
| `index` | Faiss | Creates a `faiss.index_factory` with `METRIC_INNER_PRODUCT` [FlagEmbedding/abc/evaluation/utils.py:150-188](). |

Sources:
- [FlagEmbedding/abc/evaluation/utils.py:14-188]()

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorials/1_Embedding/1.1_Intro&Inference.ipynb](Tutorials/1_Embedding/1.1_Intro&Inference.ipynb)
- [Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb](Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb)
- [docs/source/Introduction/retrieval_demo.ipynb](docs/source/Introduction/retrieval_demo.ipynb)
- [docs/source/_static/img/BGE_WeChat_Group.png](docs/source/_static/img/BGE_WeChat_Group.png)
- [docs/source/bge/bge_icl.rst](docs/source/bge/bge_icl.rst)
- [docs/source/bge/bge_reranker_v2.rst](docs/source/bge/bge_reranker_v2.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/README.md](examples/README.md)
- [examples/evaluation/README.md](examples/evaluation/README.md)
- [examples/finetune/embedder/README.md](examples/finetune/embedder/README.md)
- [examples/finetune/reranker/README.md](examples/finetune/reranker/README.md)
- [examples/inference/embedder/README.md](examples/inference/embedder/README.md)
- [examples/inference/reranker/README.md](examples/inference/reranker/README.md)

</details>



This page provides practical examples and step-by-step tutorials for using the FlagEmbedding toolkit, illustrating how to use pre-trained models, adapt them to custom tasks, and evaluate their performance. For API reference information, see [API Reference](#8). For detailed model specifications, see [Embedder Models](#2) and [Reranker Models](#3).

## Overview of FlagEmbedding Components

The following diagram shows the main components of FlagEmbedding and how they relate to common applications:

```mermaid
flowchart LR
    subgraph "FlagEmbedding Toolkit"
        subgraph "Embedder Models"
            FlagAutoModel["FlagAutoModel"]
            FlagModel["FlagModel"]
            BGEM3FlagModel["BGEM3FlagModel"]
            FlagLLMModel["FlagLLMModel"]
            FlagICLModel["FlagICLModel"]
        end
        
        subgraph "Reranker Models"
            FlagAutoReranker["FlagAutoReranker"]
            FlagReranker["FlagReranker"]
            FlagLLMReranker["FlagLLMReranker"]
            LayerWiseReranker["LayerWiseFlagLLMReranker"]
            LightWeightReranker["LightWeightFlagLLMReranker"]
        end
    end
    
    subgraph "Applications"
        RAG["Retrieval-Augmented Generation"]
        Search["Semantic Search"]
        Clustering["Text Clustering"]
    end
    
    FlagAutoModel --> FlagModel
    FlagAutoModel --> BGEM3FlagModel
    FlagAutoModel --> FlagLLMModel
    FlagAutoModel --> FlagICLModel
    
    FlagAutoReranker --> FlagReranker
    FlagAutoReranker --> FlagLLMReranker
    FlagAutoReranker --> LayerWiseReranker
    FlagAutoReranker --> LightWeightReranker
    
    FlagModel --> RAG
    BGEM3FlagModel --> RAG
    FlagLLMModel --> RAG
    FlagICLModel --> RAG
    
    FlagReranker --> RAG
    FlagLLMReranker --> RAG
    LayerWiseReranker --> RAG
    LightWeightReranker --> RAG
    
    FlagModel --> Search
    BGEM3FlagModel --> Search
    FlagReranker --> Search
    
    FlagModel --> Clustering
    BGEM3FlagModel --> Clustering
```

Sources:
- [examples/README.md:9-12]()
- [examples/inference/embedder/README.md:7-10]()
- [examples/inference/reranker/README.md:7-12]()

## Inference Examples

This section demonstrates how to use pre-trained models for generating embeddings and calculating relevance scores. FlagEmbedding provides specialized classes for different architectures, including `FlagModel` for standard encoders, `BGEM3FlagModel` for multi-functional models, and `FlagICLModel` for in-context learning.

For details, see [Inference Examples](#9.1).

### Embedder Models

FlagEmbedding provides several types of embedder models:

| Model Type | Class | Description | Example Models |
|------------|-------|-------------|----------------|
| Standard Encoder | `FlagModel` | Basic dense embedding models | bge-large-en-v1.5, bge-large-zh-v1.5 |
| Multi-functional (M3) | `BGEM3FlagModel` | Dense, sparse, and ColBERT embeddings | bge-m3 |
| LLM-based | `FlagLLMModel` | Decoder-only language models | bge-multilingual-gemma2 |
| In-Context Learning | `FlagICLModel` | Few-shot learning with examples | bge-en-icl |

All embedder models can be loaded through the unified `FlagAutoModel` interface [examples/inference/embedder/README.md:41-45]().

Sources:
- [examples/README.md:40-62]()
- [examples/inference/embedder/README.md:37-65]()
- [Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb:140-147]()

### Reranker Models

Rerankers directly score query-passage pairs without generating embeddings:

| Model Type | Class | Description | Example Models |
|------------|-------|-------------|----------------|
| Standard Encoder | `FlagReranker` | Cross-encoder models | bge-reranker-large, bge-reranker-v2-m3 |
| LLM-based | `FlagLLMReranker` | LLM models as rerankers | bge-reranker-v2-gemma |
| Layerwise | `LayerWiseFlagLLMReranker` | Layer-selective reranking | bge-reranker-v2-minicpm-layerwise |
| Lightweight | `LightWeightFlagLLMReranker` | Optimized for efficiency | bge-reranker-v2.5-gemma2-lightweight |

All reranker models can be loaded through the unified `FlagAutoReranker` interface [examples/inference/reranker/README.md:36-42]().

Sources:
- [examples/README.md:66-78]()
- [examples/inference/reranker/README.md:40-60]()
- [docs/source/bge/bge_reranker_v2.rst:37-40]()

## End-to-End RAG Pipeline

The following diagram illustrates a complete Retrieval-Augmented Generation (RAG) pipeline using FlagEmbedding components:

```mermaid
flowchart TD
    Query["User Query"] --> QueryEmb["Query Embedding\nFlagAutoModel.encode_queries()"]
    Corpus["Document Corpus"] --> CorpusEmb["Corpus Embeddings\nFlagAutoModel.encode_corpus()"]
    
    QueryEmb --> Similarity["Similarity Calculation\nmatrix multiplication"]
    CorpusEmb --> Similarity
    
    Similarity --> TopK["Top-K Retrieved Documents"]
    Query --> Reranking["Reranker\nFlagAutoReranker.compute_score()"]
    TopK --> Reranking
    
    Reranking --> RerankedResults["Reranked Results"]
    Query --> LLM["Large Language Model"]
    RerankedResults --> LLM
    LLM --> Answer["Generated Answer"]
    
    subgraph "Vector Types (BGE-M3 only)"
        DenseVectors["Dense Embeddings\n(standard embedding)"]
        SparseVectors["Sparse Embeddings\n(lexical matching)"]
        ColBERTVectors["ColBERT Vectors\n(token-level matching)"]
    end
    
    QueryEmb --> DenseVectors
    QueryEmb --> SparseVectors
    QueryEmb --> ColBERTVectors
```

Sources:
- [examples/README.md:36-78]()
- [Tutorials/1_Embedding/1.1_Intro&Inference.ipynb:14-16]()

## Fine-tuning Examples

This section demonstrates how to adapt models to your custom tasks and datasets. The toolkit supports standard fine-tuning, knowledge distillation using teacher scores, and hard negative mining to improve discriminability.

For details, see [Fine-tuning Examples](#9.2).

### Data Preparation

Fine-tuning data should be in JSON format [examples/finetune/embedder/README.md:39-43](). You can improve performance by mining hard negatives using `hn_mine.py` [examples/finetune/embedder/README.md:58-65]() and generating teacher scores using `add_reranker_score.py` [examples/finetune/reranker/README.md:84-92]().

Sources:
- [examples/finetune/embedder/README.md:39-46]()
- [examples/finetune/reranker/README.md:38-45]()
- [examples/finetune/embedder/README.md:49-74]()

### Fine-tuning Scripts

FlagEmbedding supports fine-tuning various types of models using `torchrun`. Key arguments include `model_name_or_path`, `train_data`, `learning_rate`, and `fp16`/`bf16` precision flags [examples/finetune/embedder/README.md:135-150]().

| Task | Script Module |
|------|---------------|
| Embedder | `FlagEmbedding.finetune.embedder.encoder_only.base` |
| M3 Model | `FlagEmbedding.finetune.embedder.encoder_only.m3` |
| Reranker | `FlagEmbedding.finetune.reranker.encoder_only.base` |
| LLM Reranker | `FlagEmbedding.finetune.reranker.decoder_only.base` |

Sources:
- [examples/README.md:93-122]()
- [examples/finetune/embedder/README.md:167-202]()
- [examples/finetune/reranker/README.md:146-174]()

## Evaluation Examples

This section demonstrates how to assess model performance on benchmark and custom datasets. The evaluation framework supports `MTEB`, `BEIR`, `MSMARCO`, and more [examples/evaluation/README.md:1-3]().

For details, see [Evaluation Examples](#9.3).

### Evaluation Workflow

The evaluation process typically involves configuring `EvalArgs` for task setup and `ModelArgs` for model configuration [examples/evaluation/README.md:28-71]().

```mermaid
flowchart LR
    Dataset["Dataset\n(corpus/queries/qrels)"] --> Runner["EvalRunner\n(e.g. msmarco.py)"]
    Model["Model\n(Embedder/Reranker)"] --> Runner
    Runner --> Retrieval["Dense Retrieval\n(Faiss)"]
    Retrieval --> Reranking["Reranking\n(Optional)"]
    Reranking --> Metrics["Metric Computation\n(pytrec_eval)"]
    Metrics --> Results["Results\n(JSON/Markdown)"]
```

Sources:
- [examples/evaluation/README.md:28-100]()
- [examples/README.md:164-178]()

### Custom Evaluation

To evaluate on your own datasets, prepare `corpus.jsonl`, `queries.jsonl`, and `qrels.jsonl` files in a local directory and use the `FlagEmbedding.evaluation.custom` module [examples/evaluation/README.md:323-329]().

Sources:
- [examples/evaluation/README.md:323-379]()
- [examples/README.md:157-158]()

---

# Page: Inference Examples

# Inference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/inference/embedder/decoder_only/auto_base_multi_devices.py](examples/inference/embedder/decoder_only/auto_base_multi_devices.py)
- [examples/inference/embedder/decoder_only/auto_base_single_device.py](examples/inference/embedder/decoder_only/auto_base_single_device.py)
- [examples/inference/embedder/decoder_only/auto_icl_multi_devices.py](examples/inference/embedder/decoder_only/auto_icl_multi_devices.py)
- [examples/inference/embedder/decoder_only/auto_icl_single_device.py](examples/inference/embedder/decoder_only/auto_icl_single_device.py)
- [examples/inference/embedder/decoder_only/auto_pseudo_moe_multi_devices.py](examples/inference/embedder/decoder_only/auto_pseudo_moe_multi_devices.py)
- [examples/inference/embedder/decoder_only/auto_pseudo_moe_single_device.py](examples/inference/embedder/decoder_only/auto_pseudo_moe_single_device.py)
- [examples/inference/embedder/decoder_only/base_multi_devices.py](examples/inference/embedder/decoder_only/base_multi_devices.py)
- [examples/inference/embedder/decoder_only/base_single_device.py](examples/inference/embedder/decoder_only/base_single_device.py)
- [examples/inference/embedder/decoder_only/icl_multi_devices.py](examples/inference/embedder/decoder_only/icl_multi_devices.py)
- [examples/inference/embedder/decoder_only/icl_single_device.py](examples/inference/embedder/decoder_only/icl_single_device.py)
- [examples/inference/embedder/decoder_only/pseudo_moe_multi_devices.py](examples/inference/embedder/decoder_only/pseudo_moe_multi_devices.py)
- [examples/inference/embedder/decoder_only/pseudo_moe_single_device.py](examples/inference/embedder/decoder_only/pseudo_moe_single_device.py)
- [examples/inference/embedder/encoder_only/auto_base_multi_devices.py](examples/inference/embedder/encoder_only/auto_base_multi_devices.py)
- [examples/inference/embedder/encoder_only/auto_m3_multi_devices.py](examples/inference/embedder/encoder_only/auto_m3_multi_devices.py)
- [examples/inference/embedder/encoder_only/auto_m3_single_device.py](examples/inference/embedder/encoder_only/auto_m3_single_device.py)
- [examples/inference/embedder/encoder_only/base_multi_devices.py](examples/inference/embedder/encoder_only/base_multi_devices.py)
- [examples/inference/embedder/encoder_only/m3_multi_devices.py](examples/inference/embedder/encoder_only/m3_multi_devices.py)
- [examples/inference/embedder/encoder_only/m3_multi_devices_compute_score.py](examples/inference/embedder/encoder_only/m3_multi_devices_compute_score.py)
- [examples/inference/embedder/encoder_only/m3_single_device.py](examples/inference/embedder/encoder_only/m3_single_device.py)
- [examples/inference/embedder/encoder_only/m3_single_device_compute_score.py](examples/inference/embedder/encoder_only/m3_single_device_compute_score.py)
- [examples/inference/reranker/decoder_only/auto_layerwise_multi_devices.py](examples/inference/reranker/decoder_only/auto_layerwise_multi_devices.py)
- [examples/inference/reranker/decoder_only/auto_layerwise_single_device.py](examples/inference/reranker/decoder_only/auto_layerwise_single_device.py)
- [examples/inference/reranker/decoder_only/auto_lightweight_multi_devices.py](examples/inference/reranker/decoder_only/auto_lightweight_multi_devices.py)
- [examples/inference/reranker/decoder_only/auto_lightweight_single_device.py](examples/inference/reranker/decoder_only/auto_lightweight_single_device.py)
- [examples/inference/reranker/decoder_only/layerwise_multi_devices.py](examples/inference/reranker/decoder_only/layerwise_multi_devices.py)
- [examples/inference/reranker/decoder_only/layerwise_single_device.py](examples/inference/reranker/decoder_only/layerwise_single_device.py)
- [examples/inference/reranker/decoder_only/lightweight_multi_devices.py](examples/inference/reranker/decoder_only/lightweight_multi_devices.py)
- [examples/inference/reranker/decoder_only/lightweight_single_device.py](examples/inference/reranker/decoder_only/lightweight_single_device.py)
- [research/BGE_Coder/evaluation/coir_eval/main.py](research/BGE_Coder/evaluation/coir_eval/main.py)

</details>



This page provides practical examples of how to use the FlagEmbedding toolkit for inference tasks. It demonstrates code patterns for using both embedder and reranker models across various deployment scenarios, including encoder-only, decoder-only, M3, ICL, and pseudo-MoE models on single and multiple devices.

## Overview of Inference in FlagEmbedding

The FlagEmbedding toolkit supports two primary types of models for inference:

1.  **Embedder Models** - Transform text into vector representations. These include:
    *   Standard embedders (BGE v1/v1.5) via `FlagModel` [research/BGE_Coder/evaluation/coir_eval/main.py:15-29]().
    *   Multi-functional embedders (BGE-M3) via `BGEM3FlagModel` [examples/inference/embedder/encoder_only/m3_single_device.py:6-11]().
    *   LLM-based embedders via `FlagLLMModel` [examples/inference/embedder/decoder_only/base_single_device.py:6-12]().
    *   In-context learning models via `FlagICLModel` [research/BGE_Coder/evaluation/coir_eval/main.py:31-47]().
    *   Pseudo-MoE models via `FlagPseudoMoEModel` [examples/inference/embedder/decoder_only/pseudo_moe_single_device.py:8-18]().

2.  **Reranker Models** - Score the relevance between query-passage pairs. These include:
    *   Standard rerankers via `FlagReranker`.
    *   LLM-based rerankers via `FlagLLMReranker`.
    *   Layerwise rerankers via `LayerWiseFlagLLMReranker`.
    *   Lightweight rerankers via `LightWeightFlagLLMReranker` [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:6-14]().

### Inference Architecture

The following diagram bridges the natural language concepts to the specific code entities used for model instantiation and inference.

```mermaid
graph TD
    subgraph "Model Loading (Code Entity Space)"
        AutoModel["FlagAutoModel.from_finetuned()"]
        AutoReranker["FlagAutoReranker.from_finetuned()"]
    end

    subgraph "Embedder Classes"
        FlagModel["FlagModel (Encoder-only)"]
        BGEM3["BGEM3FlagModel (Multi-mode)"]
        FlagLLM["FlagLLMModel (Decoder-only)"]
        FlagMoE["FlagPseudoMoEModel (Pseudo-MoE)"]
    end

    subgraph "Reranker Classes"
        FlagReranker["FlagReranker"]
        FlagLLMReranker["FlagLLMReranker"]
        LayerWise["LayerWiseFlagLLMReranker"]
        LightWeight["LightWeightFlagLLMReranker"]
    end

    AutoModel -->|"model_class='encoder-only-base'"| FlagModel
    AutoModel -->|"model_class='encoder-only-m3'"| BGEM3
    AutoModel -->|"model_class='decoder-only-base'"| FlagLLM
    AutoModel -->|"model_class='decoder-only-pseudo_moe'"| FlagMoE

    AutoReranker -->|"model_class='decoder-only-lightweight'"| LightWeight
    AutoReranker -->|"model_class='decoder-only-layerwise'"| LayerWise
```

**Sources:**
*   [research/BGE_Coder/evaluation/coir_eval/main.py:11-68]()
*   [examples/inference/reranker/decoder_only/auto_lightweight_multi_devices.py:6-14]()
*   [examples/inference/embedder/decoder_only/auto_pseudo_moe_single_device.py:8-18]()

---

## Embedder Models Inference Examples

### Multi-Functional Embedder (BGE-M3)

BGE-M3 supports dense retrieval, lexical matching (sparse), and multi-vector interaction (ColBERT).

#### Single and Multi-Device Usage
The `devices` parameter accepts a string (e.g., `"cuda:0"`) [examples/inference/embedder/encoder_only/m3_single_device.py:8]() or a list of strings for multi-GPU distribution [examples/inference/embedder/encoder_only/m3_multi_devices.py:8]().

```python
from FlagEmbedding import BGEM3FlagModel

model = BGEM3FlagModel('BAAI/bge-m3', devices=["cuda:0", "cuda:1"])

# Multi-mode encoding
queries_embeddings = model.encode_queries(
    queries,
    return_dense=True,
    return_sparse=True,
    return_colbert_vecs=False
)
```

#### Scoring Modes
You can compute scores manually using the returned vectors [examples/inference/embedder/encoder_only/m3_single_device.py:35-39]() or use the `compute_score` helper for paired inputs [examples/inference/embedder/encoder_only/m3_single_device_compute_score.py:23-26]().

**Sources:**
*   [examples/inference/embedder/encoder_only/m3_single_device.py:5-43]()
*   [examples/inference/embedder/encoder_only/m3_multi_devices.py:5-43]()
*   [examples/inference/embedder/encoder_only/m3_single_device_compute_score.py:23-26]()

### Decoder-Only (LLM) Embedders

LLM-based embedders like `bge-multilingual-gemma2` use the `FlagLLMModel` class. They often require specific instruction formats [examples/inference/embedder/decoder_only/base_single_device.py:8-9]().

```python
from FlagEmbedding import FlagLLMModel

model = FlagLLMModel(
    'BAAI/bge-multilingual-gemma2',
    query_instruction_for_retrieval="Given a question, retrieve passages that answer the question.",
    query_instruction_format="<instruct>{}\n<query>{}",
    devices="cuda:0"
)
```

**Sources:**
*   [examples/inference/embedder/decoder_only/base_single_device.py:5-27]()
*   [examples/inference/embedder/decoder_only/base_multi_devices.py:5-27]()

### Pseudo-MoE Models

`FlagPseudoMoEModel` is used for models that implement a Mixture-of-Experts approach, requiring a `domain_for_pseudo_moe` parameter [examples/inference/embedder/decoder_only/pseudo_moe_single_device.py:12]().

```python
from FlagEmbedding import FlagPseudoMoEModel

model = FlagPseudoMoEModel(
    "geevec-ai/geevec-embeddings-1.0-lite",
    domain_for_pseudo_moe="coding",
    use_bf16=True,
    devices="cuda:0"
)
```

**Sources:**
*   [examples/inference/embedder/decoder_only/pseudo_moe_single_device.py:5-33]()
*   [examples/inference/embedder/decoder_only/pseudo_moe_multi_devices.py:5-33]()

---

## Reranker Models Inference Examples

### Lightweight and Layerwise Rerankers

These models allow for optimized inference by cutting off computation at specific layers or using compression.

#### Lightweight Reranker
The `compute_score` method for `LightWeightFlagLLMReranker` supports `cutoff_layers`, `compress_ratio`, and `compress_layers` [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:23]().

```python
from FlagEmbedding import LightWeightFlagLLMReranker

model = LightWeightFlagLLMReranker('BAAI/bge-reranker-v2.5-gemma2-lightweight', devices=["cuda:3", "cuda:4"])

# Inference with layer cutoff and compression
scores = model.compute_score(
    pairs, 
    cutoff_layers=[28], 
    compress_ratio=2, 
    compress_layers=[24, 40]
)
```

### Data Flow: Query-Passage Reranking

The following diagram illustrates the data flow when using a reranker model to score document pairs.

```mermaid
sequenceDiagram
    participant User
    participant AutoReranker as FlagAutoReranker
    participant Model as LightWeightFlagLLMReranker
    participant GPU as CUDA Devices

    User->>AutoReranker: from_finetuned(model_name, devices=["cuda:3", "cuda:4"])
    AutoReranker->>Model: Instantiate with Config
    User->>Model: compute_score(pairs, cutoff_layers=[28])
    Model->>GPU: Parallel Tokenization & Forward Pass
    GPU-->>Model: Logits/Scores
    Model-->>User: List of Relevance Scores
```

**Sources:**
*   [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:5-25]()
*   [examples/inference/reranker/decoder_only/auto_lightweight_multi_devices.py:5-25]()

---

## Performance Optimization Summary

| Strategy | Implementation | Benefit |
| :--- | :--- | :--- |
| **Multi-Device** | Pass a list to `devices` (e.g., `["cuda:0", "cuda:1"]`) | Distributes batch processing across GPUs [examples/inference/embedder/encoder_only/m3_multi_devices.py:8](). |
| **Precision** | Set `use_fp16=True` or `use_bf16=True` | Reduces memory footprint and increases throughput [examples/inference/embedder/decoder_only/pseudo_moe_single_device.py:13-14](). |
| **Layer Cutoff** | Use `cutoff_layers` in `compute_score` | Stops LLM execution early for faster reranking [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:23](). |
| **Compression** | Use `compress_ratio` in lightweight models | Reduces KV cache or hidden state size [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:23](). |

**Sources:**
*   [examples/inference/embedder/encoder_only/m3_multi_devices.py:8]()
*   [examples/inference/embedder/decoder_only/pseudo_moe_single_device.py:13-14]()
*   [examples/inference/reranker/decoder_only/lightweight_multi_devices.py:23]()

---

# Page: Fine-tuning Examples

# Fine-tuning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorials/1_Embedding/1.2.5_BGE_EN_ICL.ipynb](Tutorials/1_Embedding/1.2.5_BGE_EN_ICL.ipynb)
- [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb](Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb)
- [Tutorials/7_Fine-tuning/7.1.2_Fine-tune.ipynb](Tutorials/7_Fine-tuning/7.1.2_Fine-tune.ipynb)
- [Tutorials/7_Fine-tuning/7.1.3_Eval_FT_Model.ipynb](Tutorials/7_Fine-tuning/7.1.3_Eval_FT_Model.ipynb)
- [Tutorials/7_Fine-tuning/config/ds_stage0.json](Tutorials/7_Fine-tuning/config/ds_stage0.json)
- [Tutorials/7_Fine-tuning/config/ds_stage1.json](Tutorials/7_Fine-tuning/config/ds_stage1.json)
- [docs/source/Introduction/overview.rst](docs/source/Introduction/overview.rst)
- [examples/finetune/ds_stage0.json](examples/finetune/ds_stage0.json)
- [examples/finetune/embedder/decoder_only/base.sh](examples/finetune/embedder/decoder_only/base.sh)
- [examples/finetune/embedder/decoder_only/base_same_dataset.sh](examples/finetune/embedder/decoder_only/base_same_dataset.sh)
- [examples/finetune/embedder/decoder_only/icl_same_dataset.sh](examples/finetune/embedder/decoder_only/icl_same_dataset.sh)
- [examples/finetune/embedder/encoder_only/base.sh](examples/finetune/embedder/encoder_only/base.sh)
- [examples/finetune/embedder/encoder_only/base_same_dataset.sh](examples/finetune/embedder/encoder_only/base_same_dataset.sh)
- [examples/finetune/embedder/encoder_only/m3.sh](examples/finetune/embedder/encoder_only/m3.sh)
- [examples/finetune/embedder/encoder_only/m3_same_dataset.sh](examples/finetune/embedder/encoder_only/m3_same_dataset.sh)
- [examples/finetune/reranker/decoder_only/base.sh](examples/finetune/reranker/decoder_only/base.sh)
- [examples/finetune/reranker/decoder_only/layerwise.sh](examples/finetune/reranker/decoder_only/layerwise.sh)
- [examples/finetune/reranker/encoder_only/base.sh](examples/finetune/reranker/encoder_only/base.sh)
- [examples/finetune/reranker/example_data/normal/examples.jsonl](examples/finetune/reranker/example_data/normal/examples.jsonl)
- [imgs/projects.png](imgs/projects.png)

</details>



This page provides step-by-step tutorials for fine-tuning models in the FlagEmbedding toolkit. Fine-tuning allows you to adapt pre-trained models to your specific domains and tasks, improving their performance for your specific use cases. For information about performing inference with already fine-tuned models, see the Inference Examples page.

## Overview of Fine-tuning in FlagEmbedding

The FlagEmbedding toolkit supports fine-tuning for two main model types:

1.  **Embedder Models**: Generate vector representations of text for retrieval, clustering, and similarity measurement.
2.  **Reranker Models**: Assess relevance between query-passage pairs to reorder retrieved results.

Each model type has multiple variants with different architectures and capabilities:

```mermaid
graph TD
    subgraph "Fine-tuning Options"
        FT["FlagEmbedding Fine-tuning"]
        EmbedderFT["Embedder Fine-tuning"]
        RerankerFT["Reranker Fine-tuning"]
        
        FT --> EmbedderFT
        FT --> RerankerFT
        
        EmbedderFT --> EncoderOnly["Encoder-only\n(BGE v1.5)"]
        EmbedderFT --> M3["BGE-M3\n(Multi-functional)"]
        EmbedderFT --> DecoderOnly["Decoder-only\n(BGE-multilingual-gemma2)"]
        EmbedderFT --> ICL["In-context Learning\n(BGE-en-icl)"]
        
        RerankerFT --> StandardReranker["Standard Reranker\n(BGE-reranker-base)"]
        RerankerFT --> GemmaReranker["Gemma-based Reranker\n(BGE-reranker-v2-gemma)"]
        RerankerFT --> LayerwiseReranker["Layerwise Reranker\n(BGE-reranker-v2-minicpm-layerwise)"]
    end
```

Sources: [examples/finetune/embedder/encoder_only/base.sh:58-61](), [examples/finetune/embedder/encoder_only/m3.sh:59-62](), [examples/finetune/embedder/decoder_only/base.sh:63-66](), [examples/finetune/reranker/encoder_only/base.sh:51-54](), [examples/finetune/reranker/decoder_only/base.sh:62-65]()

## Data Preparation

All fine-tuning methods require your data to be in a specific JSON format. This section explains the required format and shows how to prepare your data for optimal results.

### Data Format Requirements

Training data must be provided as a JSONL file where each line contains a dictionary with the following fields:

```python
{"query": str, "pos": List[str], "neg":List[str], "pos_scores": List[int], "neg_scores": List[int], "prompt": str, "type": str}
```

- `query`: The input query text. [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-97]()
- `pos`: A list of positive texts. [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-97]()
- `neg`: A list of negative texts. If no negative texts are available, you can random sample some from the corpus. [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-98]()
- `pos_scores`/`neg_scores`: (Optional) Lists of scores for knowledge distillation. [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-97]()
- `prompt`: (Optional) Instruction used for the query. [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-97]()
- `type`: Used specifically for `BGE-en-icl` (e.g., `normal`, `symmetric_class`, `symmetric_clustering`). [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-97]()

Sources: [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:88-90](), [Tutorials/7_Fine-tuning/7.1.1_Data_preparation.ipynb:97-98]()

### Training Execution Architecture

The following diagram bridges the high-level fine-tuning concepts to the specific shell scripts and Python modules used for execution.

```mermaid
graph LR
    subgraph "Execution Entry Points"
        ShellBase["examples/finetune/embedder/encoder_only/base.sh"]
        ShellM3["examples/finetune/embedder/encoder_only/m3.sh"]
        ShellDec["examples/finetune/embedder/decoder_only/base.sh"]
        ShellRerank["examples/finetune/reranker/encoder_only/base.sh"]
    end

    subgraph "Code Entity Space"
        M_Base["FlagEmbedding.finetune.embedder.encoder_only.base"]
        M_M3["FlagEmbedding.finetune.embedder.encoder_only.m3"]
        M_Dec["FlagEmbedding.finetune.embedder.decoder_only.base"]
        M_Rerank["FlagEmbedding.finetune.reranker.encoder_only.base"]
    end

    ShellBase -->|"torchrun -m"| M_Base
    ShellM3 -->|"torchrun -m"| M_M3
    ShellDec -->|"torchrun -m"| M_Dec
    ShellRerank -->|"torchrun -m"| M_Rerank
```

Sources: [examples/finetune/embedder/encoder_only/base.sh:57-62](), [examples/finetune/embedder/encoder_only/m3.sh:59-64](), [examples/finetune/embedder/decoder_only/base.sh:63-68](), [examples/finetune/reranker/encoder_only/base.sh:51-56]()

## Fine-tuning Embedder Models

### Standard (Encoder-only) Models
For standard encoder-only models like `BAAI/bge-large-en-v1.5`, use the `base` module.

```shell
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.embedder.encoder_only.base \
    --model_name_or_path BAAI/bge-large-en-v1.5 \
    --train_data ../example_data/retrieval \
    --learning_rate 1e-5 \
    --fp16 \
    --num_train_epochs 4 \
    --per_device_train_batch_size 2 \
    --deepspeed ../../ds_stage0.json \
    --sentence_pooling_method cls \
    --normalize_embeddings True \
    --kd_loss_type kl_div
```
Sources: [examples/finetune/embedder/encoder_only/base.sh:1-65]()

### BGE-M3 Models
BGE-M3 supports unified fine-tuning for multiple retrieval modes (dense, sparse, ColBERT) and self-distillation.

```shell
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.embedder.encoder_only.m3 \
    --model_name_or_path BAAI/bge-m3 \
    --train_data ../example_data/retrieval \
    --unified_finetuning True \
    --use_self_distill True \
    --kd_loss_type m3_kd_loss \
    --deepspeed ../../ds_stage0.json
```
Sources: [examples/finetune/embedder/encoder_only/m3.sh:1-67]()

### Decoder-only Models
For LLM-based embedders (e.g., Gemma-2), LoRA is typically employed.

```shell
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.embedder.decoder_only.base \
    --model_name_or_path BAAI/bge-multilingual-gemma2 \
    --use_lora True \
    --lora_rank 32 \
    --target_modules q_proj k_proj v_proj o_proj gate_proj down_proj up_proj \
    --sentence_pooling_method last_token \
    --deepspeed ../../ds_stage1.json
```
Sources: [examples/finetune/embedder/decoder_only/base.sh:1-71]()

### In-context Learning (ICL) Models
Fine-tuning for ICL involves managing example query and passage lengths.

```shell
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.embedder.decoder_only.icl \
    --model_name_or_path BAAI/bge-en-icl \
    --train_data ../example_data/retrieval \
    --example_query_max_len 256 \
    --example_passage_max_len 256 \
    --retrieval_use_examples True \
    --deepspeed ../../ds_stage1.json
```
Sources: [examples/finetune/embedder/decoder_only/icl_same_dataset.sh:1-78]()

## Fine-tuning Reranker Models

### Standard Rerankers (Encoder-only)
```shell
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.reranker.encoder_only.base \
    --model_name_or_path BAAI/bge-reranker-base \
    --train_data ../example_data/normal/examples.jsonl \
    --learning_rate 6e-5 \
    --deepspeed ../../ds_stage0.json
```
Sources: [examples/finetune/reranker/encoder_only/base.sh:1-59]()

### Layerwise Rerankers
Layerwise rerankers allow scoring from specific layers for efficiency.

```shell
torchrun --nproc_per_node 2 \
    -m FlagEmbedding.finetune.reranker.decoder_only.layerwise \
    --model_name_or_path BAAI/bge-reranker-v2-minicpm-layerwise \
    --start_layer 8 \
    --head_multi True \
    --head_type simple \
    --deepspeed ../../ds_stage0.json
```
Sources: [examples/finetune/reranker/decoder_only/layerwise.sh:1-75]()

## DeepSpeed Configurations

The toolkit provides standard DeepSpeed stage configurations to optimize memory and speed.

| Configuration File | Stage | Purpose |
| :--- | :--- | :--- |
| `ds_stage0.json` | Stage 0 | Basic data parallelism. [examples/finetune/embedder/encoder_only/base.sh:47-47]() |
| `ds_stage1.json` | Stage 1 | Optimizer state partitioning. [examples/finetune/embedder/decoder_only/base.sh:53-53]() |

Sources: [examples/finetune/embedder/encoder_only/base.sh:47-47](), [examples/finetune/embedder/decoder_only/base.sh:53-53]()

## Evaluation of Fine-tuned Models

After fine-tuning, models can be evaluated using `FlagModel` and standard metrics like NDCG and MRR.

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        ModelLoad["FlagModel(finetuned_path)"]
        DataLoad["load_dataset(ft_data)"]
        Embed["model.encode_queries() / model.encode_corpus()"]
        Index["faiss.index_factory(dim, 'Flat', METRIC_INNER_PRODUCT)"]
        Search["index.search(query_embedding, k=100)"]
        Metrics["evaluate_metrics(qrels_dict, results)"]
        
        ModelLoad --> Embed
        DataLoad --> Embed
        Embed --> Index
        Index --> Search
        Search --> Metrics
    end
```

Sources: [Tutorials/7_Fine-tuning/7.1.3_Eval_FT_Model.ipynb:101-137](), [Tutorials/7_Fine-tuning/7.1.3_Eval_FT_Model.ipynb:199-214]()

---

# Page: Evaluation Examples

# Evaluation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorials/2_Metrics/2.2_Eval_Metrics.ipynb](Tutorials/2_Metrics/2.2_Eval_Metrics.ipynb)
- [Tutorials/4_Evaluation/4.1.1_Evaluation_MSMARCO.ipynb](Tutorials/4_Evaluation/4.1.1_Evaluation_MSMARCO.ipynb)
- [Tutorials/4_Evaluation/4.2.1_MTEB_Intro.ipynb](Tutorials/4_Evaluation/4.2.1_MTEB_Intro.ipynb)
- [Tutorials/4_Evaluation/4.2.3_C-MTEB.ipynb](Tutorials/4_Evaluation/4.2.3_C-MTEB.ipynb)
- [Tutorials/4_Evaluation/4.3.1_Sentence_Transformers_Eval.ipynb](Tutorials/4_Evaluation/4.3.1_Sentence_Transformers_Eval.ipynb)
- [Tutorials/4_Evaluation/4.4.1_BEIR.ipynb](Tutorials/4_Evaluation/4.4.1_BEIR.ipynb)
- [Tutorials/4_Evaluation/4.5.1_MIRACL.ipynb](Tutorials/4_Evaluation/4.5.1_MIRACL.ipynb)
- [Tutorials/4_Evaluation/4.5.2_MLDR.ipynb](Tutorials/4_Evaluation/4.5.2_MLDR.ipynb)
- [Tutorials/4_Evaluation/utils/compute_metrics.py](Tutorials/4_Evaluation/utils/compute_metrics.py)
- [Tutorials/4_Evaluation/utils/normalize_text.py](Tutorials/4_Evaluation/utils/normalize_text.py)
- [docs/source/API/evaluation/mkqa.rst](docs/source/API/evaluation/mkqa.rst)
- [examples/evaluation/air_bench/eval_air_bench.sh](examples/evaluation/air_bench/eval_air_bench.sh)
- [examples/evaluation/beir/eval_beir.sh](examples/evaluation/beir/eval_beir.sh)
- [examples/evaluation/miracl/eval_miracl.sh](examples/evaluation/miracl/eval_miracl.sh)
- [examples/evaluation/mkqa/eval_mkqa.sh](examples/evaluation/mkqa/eval_mkqa.sh)
- [examples/evaluation/mldr/eval_mldr.sh](examples/evaluation/mldr/eval_mldr.sh)
- [examples/evaluation/msmarco/eval_msmarco.sh](examples/evaluation/msmarco/eval_msmarco.sh)
- [examples/evaluation/mteb/eval_mteb.sh](examples/evaluation/mteb/eval_mteb.sh)

</details>



This page provides practical examples and step-by-step guides for evaluating FlagEmbedding models on various benchmark datasets and custom datasets. It demonstrates how to use the evaluation framework to assess the performance of embedder and reranker models using shell scripts and Jupyter notebooks.

## Evaluation Framework Overview

The FlagEmbedding evaluation system allows you to assess model performance on various retrieval and reranking tasks. The framework supports multiple benchmark datasets and provides consistent interfaces for evaluating both embedder and reranker models.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual evaluation workflow with the specific code entities used in the `FlagEmbedding` library.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Input["User Configuration"]
        Process["Evaluation Pipeline"]
        Data["Dataset Source"]
    end

    subgraph "Code Entity Space"
        direction TB
        Args["AbsEvalArgs / AbsEvalModelArgs"]
        Runner["AbsEvalRunner"]
        Retriever["EvalDenseRetriever"]
        Reranker["EvalReranker"]
        Loader["AbsEvalDataLoader"]
        
        Input -.-> Args
        Args -.-> Runner
        Process -.-> Runner
        Runner --> Retriever
        Runner --> Reranker
        Runner --> Loader
        Data -.-> Loader
    end
```
Sources: [FlagEmbedding/evaluation/mteb/runner.py:22-180](), [examples/evaluation/README.md:25-96]()

## Common Evaluation Arguments

The evaluation system uses two main types of arguments: evaluation setup arguments and model configuration arguments.

### Evaluation Setup Arguments (`EvalArgs`)

These arguments control the general evaluation parameters:

| Argument | Description |
|----------|-------------|
| `--eval_name` | Name of the evaluation task (e.g., `msmarco`, `beir`, `miracl`). |
| `--dataset_dir` | Path to the local dataset directory. |
| `--dataset_names` | List of specific dataset subsets to evaluate (e.g., language codes like `en`, `zh_cn`). |
| `--splits` | Dataset splits to evaluate (e.g., `test`, `dev`). |
| `--corpus_embd_save_dir` | Directory to save computed corpus embeddings for reuse. |
| `--output_dir` | Directory to save search results and rankings. |
| `--search_top_k` | Top-K results for initial dense retrieval (default: 1000). |
| `--rerank_top_k` | Top-K results for reranking stage (default: 100). |
| `--k_values` | List of K values for computing metrics (e.g., `10 100`). |
| `--eval_metrics` | Specific metrics to compute (e.g., `ndcg_at_10`, `recall_at_100`). |

### Model Configuration Arguments (`ModelArgs`)

These arguments configure the embedder and reranker models:

| Argument | Description |
|----------|-------------|
| `--embedder_name_or_path` | Path or HuggingFace model ID for the embedder. |
| `--reranker_name_or_path` | Path or HuggingFace model ID for the reranker. |
| `--devices` | List of devices for inference (e.g., `cuda:0 cuda:1`). |
| `--embedder_batch_size` | Batch size for embedding generation. |
| `--reranker_max_length` | Maximum sequence length for the reranker (e.g., `1024` or `8192`). |

Sources: [examples/evaluation/miracl/eval_miracl.sh:7-29](), [examples/evaluation/mldr/eval_mldr.sh:7-30]()

## Evaluation Process and Data Flow

The typical evaluation workflow involves loading models, encoding the corpus, performing dense retrieval, and optionally reranking the results.

```mermaid
sequenceDiagram
    participant Script as "eval_*.sh"
    participant Runner as "AbsEvalRunner"
    participant Loader as "AbsEvalDataLoader"
    participant Searcher as "EvalDenseRetriever"
    participant Reranker as "EvalReranker"
    
    Script->>Runner: Execute __main__ with EvalArgs/ModelArgs
    Runner->>Loader: load_data_loader()
    Runner->>Searcher: Initialize with AbsEmbedder
    Runner->>Reranker: Initialize with AbsReranker
    
    Runner->>Searcher: encode_corpus()
    Searcher-->>Runner: Corpus Embeddings (saved to corpus_embd_save_dir)
    
    Runner->>Searcher: search(queries)
    Searcher-->>Runner: Top-K Search Results
    
    Note over Runner, Reranker: If reranker_name_or_path is provided
    Runner->>Reranker: rerank(search_results)
    Reranker-->>Runner: Reranked Results
    
    Runner->>Runner: Compute Metrics (pytrec_eval)
    Runner->>Script: Output results.md / results.json
```
Sources: [examples/evaluation/miracl/eval_miracl.sh:31-34](), [Tutorials/4_Evaluation/4.1.1_Evaluation_MSMARCO.ipynb:145-206]()

## Evaluation on Benchmark Datasets

### MTEB and BEIR Evaluation
The [MTEB (Massive Text Embedding Benchmark)](https://github.com/embeddings-benchmark/mteb) and [BEIR](https://github.com/beir-cellar/beir) benchmarks are standard for assessing embedding models.

```bash
# Example BEIR evaluation script
python -m FlagEmbedding.evaluation.beir \
    --eval_name beir \
    --dataset_dir ./beir/data \
    --dataset_names fiqa arguana cqadupstack \
    --splits test dev \
    --corpus_embd_save_dir ./beir/corpus_embd \
    --output_dir ./beir/search_results \
    --search_top_k 1000 --rerank_top_k 100 \
    --eval_metrics ndcg_at_10 recall_at_100 \
    --embedder_name_or_path BAAI/bge-large-en-v1.5 \
    --reranker_name_or_path BAAI/bge-reranker-v2-m3 \
    --devices cuda:0 cuda:1
```
Sources: [examples/evaluation/beir/eval_beir.sh:5-30](), [Tutorials/4_Evaluation/4.2.1_MTEB_Intro.ipynb:101-128]()

### Multilingual Evaluation (MIRACL, MLDR, MKQA)
FlagEmbedding provides specialized support for multilingual benchmarks using models like `BGE-M3`.

| Benchmark | Focus | Example Script |
|-----------|-------|----------------|
| **MIRACL** | Multilingual retrieval (18 languages) | `examples/evaluation/miracl/eval_miracl.sh` |
| **MLDR** | Multilingual Long-Document Retrieval | `examples/evaluation/mldr/eval_mldr.sh` |
| **MKQA** | Cross-lingual Question Answering | `examples/evaluation/mkqa/eval_mkqa.sh` |

**MLDR Long-Context Example:**
For long documents, it is crucial to set `embedder_passage_max_length` and `reranker_max_length` appropriately (e.g., `8192`).
Sources: [examples/evaluation/mldr/eval_mldr.sh:28-29](), [Tutorials/4_Evaluation/4.5.2_MLDR.ipynb:58-73]()

### MSMARCO Evaluation
MSMARCO is evaluated typically using NDCG@10 and Recall@100 on the `passage` or `document` splits.

```bash
python -m FlagEmbedding.evaluation.msmarco \
    --eval_name msmarco \
    --dataset_dir ./msmarco/data \
    --dataset_names passage \
    --splits dev \
    --search_top_k 1000 --rerank_top_k 100 \
    --embedder_name_or_path BAAI/bge-large-en-v1.5 \
    --devices cuda:0 cuda:1 cuda:2 cuda:3
```
Sources: [examples/evaluation/msmarco/eval_msmarco.sh:5-29](), [Tutorials/4_Evaluation/4.1.1_Evaluation_MSMARCO.ipynb:14-16]()

### AIR-Bench Evaluation
AIR-Bench focuses on various domains and task types like `qa` and `long-doc`.
Sources: [examples/evaluation/air_bench/eval_air_bench.sh:5-23]()

## Custom Dataset Evaluation

To evaluate on custom data, users must provide three JSONL files in a directory: `corpus.jsonl`, `queries.jsonl`, and `qrels.jsonl`.

### Data Format Requirements
1. **Corpus**: `{"id": "doc_1", "text": "content"}`
2. **Queries**: `{"id": "q_1", "text": "query content"}`
3. **Qrels**: `{"qid": "q_1", "docid": "doc_1", "relevance": 1}`

Sources: [docs/source/API/evaluation/mkqa.rst:11-47](), [Tutorials/4_Evaluation/4.5.2_MLDR.ipynb:110-114]()

## Metric Computation

The toolkit utilizes `pytrec_eval` for standard IR metrics. Common metrics include:
- **Recall@K**: Proportion of relevant documents retrieved.
- **MRR@K (Mean Reciprocal Rank)**: Rank of the first relevant document.
- **nDCG@K (Normalized Discounted Cumulative Gain)**: Ranking quality considering position and relevance.

Sources: [Tutorials/2_Metrics/2.2_Eval_Metrics.ipynb:142-256](), [Tutorials/4_Evaluation/utils/compute_metrics.py:1-10]()

---

# Page: Research Projects

# Research Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/BGE_Reasoner/README.md](research/BGE_Reasoner/README.md)
- [research/BGE_Reasoner/imgs/BGE-Reasoner-full-pipeline.png](research/BGE_Reasoner/imgs/BGE-Reasoner-full-pipeline.png)
- [research/BGE_Reasoner/imgs/embedder-0923_results.png](research/BGE_Reasoner/imgs/embedder-0923_results.png)
- [research/BGE_Reasoner/imgs/embedder-rewriter_results.png](research/BGE_Reasoner/imgs/embedder-rewriter_results.png)
- [research/BGE_Reasoner/imgs/full-pipeline_results.png](research/BGE_Reasoner/imgs/full-pipeline_results.png)
- [research/README.md](research/README.md)

</details>



The FlagEmbedding ecosystem extends beyond general-purpose embedding models to include specialized research initiatives aimed at pushing the boundaries of Information Retrieval (IR). These projects address complex challenges such as reasoning-intensive retrieval, multimodal data processing, long-context handling, and automated model optimization.

## BGE-Reasoner & Reinforced IR

The **BGE-Reasoner** project focuses on "reasoning-intensive" information retrieval, specifically targeting benchmarks like BRIGHT where standard retrieval methods often fail [research/BGE_Reasoner/README.md:7-10](). It introduces an end-to-end pipeline consisting of three specialized components:

*   **BGE-Reasoner-Rewriter**: Generates multiple reasoning-based queries to expand the search space [research/BGE_Reasoner/README.md:35-35]().
*   **BGE-Reasoner-Embed**: A dense retriever (e.g., `BGE-Reasoner-Embed-Qwen3-8B-0923`) fine-tuned to understand complex logical requirements [research/BGE_Reasoner/README.md:20-20]().
*   **BGE-Reasoner-Reranker**: A cross-encoder used to finalize the top-10 list by scoring the relationship between rewritten queries and documents [research/BGE_Reasoner/README.md:38-40]().

The **Reinforced IR** framework (documented in child pages) complements this by using Reinforcement Learning to optimize retrieval steps.

### Reasoning Retrieval Pipeline
The following diagram illustrates the flow from a natural language query to the final ranked list using BGE-Reasoner components.

```mermaid
graph TD
    Query["User Query"] --> Rewriter["BGE-Reasoner-Rewriter"]
    Rewriter --> Q1["Rewrite 1"]
    Rewriter --> Q2["Rewrite 2"]
    Q1 --> Embedder["BGE-Reasoner-Embed-Qwen3-8B"]
    Q2 --> Embedder
    Embedder --> Candidates["Top-2000 Candidates"]
    Candidates --> Reranker["BGE-Reasoner-Reranker"]
    Reranker --> FinalList["Final Top-10 Results"]
```
Sources: [research/BGE_Reasoner/README.md:30-41]()

For details, see [BGE-Reasoner & Reinforced IR](#10.1).

## Specialized BGE Models

FlagEmbedding hosts several models tailored for specific data modalities and architectural experiments:

*   **BGE-M3**: A unified model supporting **Dense**, **Sparse** (lexical), and **Multi-vector** (ColBERT-style) retrieval simultaneously [research/README.md:6-10]().
*   **Visualized-BGE**: Integrates image token embeddings into the BGE framework to enable hybrid modal retrieval (e.g., searching for images using text and image queries) [research/README.md:14-18]().
*   **BGE-Coder**: Specialized for code retrieval and cross-language programming tasks.
*   **Matryoshka Reranker**: Implements Matryoshka Representation Learning (MRL) concepts for reranking, allowing for flexible output dimensions.
*   **LLM Embedder**: Fine-tuned specifically for the needs of Large Language Models, such as tool retrieval and memory management [research/README.md:45-51]().

### Multimodal and Specialized Model Mapping
This diagram maps research project names to their functional implementations within the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        M3["Multi-Functionality Retrieval"]
        Visual["Multimodal Knowledge Retrieval"]
        LLM_Task["LLM Tool/Memory Retrieval"]
    end

    subgraph "Code Entity Space"
        M3 --> BGEM3FlagModel["BGEM3FlagModel Class"]
        Visual --> Visualized_BGE["Visualized-BGE Project"]
        LLM_Task --> LLMEmbedder["LLM Embedder Project"]
    end
```
Sources: [research/README.md:6-18](), [research/README.md:45-51]()

For details, see [Specialized BGE Models](#10.2).

## Long Context & Model Merging

Research into extending the utility of Large Language Models (LLMs) focuses on context window expansion and efficient model adaptation:

*   **Activation Beacon**: A method to condense raw LLM activations into compact forms, allowing models to perceive contexts much longer than their original training window [research/README.md:27-32]().
*   **LongLLM QLoRA**: An efficient fine-tuning approach (e.g., extending Llama-3 from 8K to 80K context) that preserves short-context performance while enabling long-range understanding [research/README.md:22-24]().
*   **LM-Cocktail**: A model merging technique that automatically calculates weights to combine fine-tuned models with base models. This improves performance in target domains without degrading general capabilities [research/README.md:35-41]().

### Research Project Summary

| Project | Primary Focus | Key Technology |
| :--- | :--- | :--- |
| **BGE-M3** | Versatility | Dense/Sparse/ColBERT Fusion |
| **Activation Beacon** | Long Context | Activation Condensation |
| **LM-Cocktail** | Model Merging | Automated Weight Merging |
| **Visualized-BGE** | Multimodal | Image Token Integration |
| **BGE-Reasoner** | Reasoning | Rewrite-Retrieve-Rerank |

Sources: [research/README.md:3-41](), [research/BGE_Reasoner/README.md:7-11]()

For details, see [Long Context & Model Merging](#10.3).

---

# Page: BGE-Reasoner & Reinforced IR

# BGE-Reasoner & Reinforced IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/BGE_Reasoner/README.md](research/BGE_Reasoner/README.md)
- [research/BGE_Reasoner/imgs/BGE-Reasoner-full-pipeline.png](research/BGE_Reasoner/imgs/BGE-Reasoner-full-pipeline.png)
- [research/BGE_Reasoner/imgs/embedder-0923_results.png](research/BGE_Reasoner/imgs/embedder-0923_results.png)
- [research/BGE_Reasoner/imgs/embedder-rewriter_results.png](research/BGE_Reasoner/imgs/embedder-rewriter_results.png)
- [research/BGE_Reasoner/imgs/full-pipeline_results.png](research/BGE_Reasoner/imgs/full-pipeline_results.png)
- [research/Reinforced_IR/README.md](research/Reinforced_IR/README.md)
- [research/Reinforced_IR/finetune/retriever/arguments.py](research/Reinforced_IR/finetune/retriever/arguments.py)
- [research/Reinforced_IR/finetune/retriever/modeling.py](research/Reinforced_IR/finetune/retriever/modeling.py)
- [research/Reinforced_IR/finetune/retriever/runner.py](research/Reinforced_IR/finetune/retriever/runner.py)

</details>



This page documents the BGE-Reasoner system, an end-to-end framework designed for reasoning-intensive information retrieval (IR), and the Reinforced IR framework, which utilizes reinforcement learning to adapt retrievers and generators to new domains.

## 1. BGE-Reasoner: End-to-End Reasoning Retrieval

BGE-Reasoner is a specialized retrieval pipeline optimized for tasks requiring complex reasoning, such as those found in the BRIGHT benchmark [research/BGE_Reasoner/README.md:7-11](). It replaces standard retrieval with a multi-stage "Rewrite-Retrieve-Rerank" flow [research/BGE_Reasoner/README.md:30-40]().

### 1.1. System Architecture

The BGE-Reasoner pipeline consists of three primary model components:
1.  **BGE-Reasoner-Rewriter**: Generates multiple reasoning-enhanced versions of the original query [research/BGE_Reasoner/README.md:9-9](), [research/BGE_Reasoner/README.md:35-35]().
2.  **BGE-Reasoner-Embed**: A dense retriever (e.g., based on Qwen3-8B) that encodes queries and documents into a shared vector space [research/BGE_Reasoner/README.md:9-9](), [research/BGE_Reasoner/README.md:20-20]().
3.  **BGE-Reasoner-Reranker**: A cross-encoder that performs fine-grained scoring of candidate documents [research/BGE_Reasoner/README.md:9-9](), [research/BGE_Reasoner/README.md:38-38]().

### 1.2. Pipeline Data Flow

The pipeline executes a sophisticated aggregation strategy to achieve state-of-the-art performance on reasoning benchmarks like BRIGHT [research/BGE_Reasoner/README.md:10-10]().

**BGE-Reasoner Pipeline Execution**

```mermaid
graph TD
    Query["Original Query"] --> Rewriter["BGE-Reasoner-Rewriter"]
    Rewriter --> R1["Rewrite 1"]
    Rewriter --> R2["Rewrite 2"]
    Rewriter --> R5["Rewrite 5"]
    
    subgraph "Retrieval Stage"
        R1 & R2 & R5 --> Embed["BGE-Reasoner-Embed"]
        R1 & R2 & R5 --> BM25["BM25 (Lexical)"]
        Embed --> EmbedPool["Top-2000 (Summed Scores)"]
        BM25 --> BM25Pool["Top-2000 (Summed Scores)"]
    end
    
    subgraph "Reranking Stage"
        EmbedPool --> Rerank8B["Reranker (8B)"]
        EmbedPool --> Rerank14B["Reranker (14B)"]
        EmbedPool --> Rerank32B["Reranker (32B)"]
        BM25Pool --> Rerank8B
        BM25Pool --> Rerank14B
        BM25Pool --> Rerank32B
    end
    
    subgraph "Fusion Stage"
        Rerank8B & Rerank14B & Rerank32B --> Top10Lists["6 x Top-10 Lists"]
        EmbedPool & BM25Pool --> Hybrid["Hybrid Fusion (0.75/0.25)"]
        Hybrid --> HybridTop10["1 x Top-10 List"]
        Top10Lists & HybridTop10 --> FinalResult["Final Top-10 Result"]
    end
```

**Sources:** [research/BGE_Reasoner/README.md:30-40]()

---

## 2. Reinforced IR Framework

Reinforced IR is a domain adaptation framework that jointly optimizes a retriever and an LLM-based generator using unlabeled corpora [research/Reinforced_IR/README.md:7-7](). It employs a self-boosting algorithm with two primary feedback loops.

### 2.1. Key RL Mechanisms

*   **RLRF (Reinforcement Learning with Retriever's Feedback)**: The generator is trained to produce query augmentations that maximize the retriever's ability to find relevant documents [research/Reinforced_IR/README.md:9-9]().
*   **RLGF (Reinforcement Learning with Generator's Feedback)**: The retriever is trained to align its document discrimination with the preferences of the LLM-based generator [research/Reinforced_IR/README.md:11-11]().

### 2.2. Implementation Details

The framework extends the core `FlagEmbedding` abstractions to support specialized training objectives, such as incorporating answer-based loss in retrieval [research/Reinforced_IR/finetune/retriever/arguments.py:11-15]().

**Code Entity Mapping: Reinforced IR Training**

```mermaid
graph LR
    subgraph "Configuration & Data"
        Args["IREmbedderTrainingArguments"] -- "training_type" --> Model["BiIREmbedderModel"]
        Data["IREmbedderTrainDataset"] -- "yields" --> Collator["IREmbedderCollator"]
    end

    subgraph "Execution Logic"
        Runner["IREmbedderRunner"] -- "load_trainer" --> Trainer["IREmbedderTrainer"]
        Trainer -- "trains" --> Model
    end

    subgraph "Model Logic"
        Model -- "forward()" --> LossCalc["_compute_in_batch_neg_loss"]
        Model -- "includes" --> AnswerLoss["Answer-based Loss (a_loss)"]
    end
```

### 2.3. Training Logic & Loss Functions

The `BiIREmbedderModel` in Reinforced IR supports multiple training modes controlled by the `training_type` parameter: `retrieval`, `answer`, and `passage` [research/Reinforced_IR/finetune/retriever/modeling.py:52-52]().

| Loss Component | Logic | Description |
| :--- | :--- | :--- |
| **Retrieval Loss** | `q_reps` vs `p_reps` | Standard query-passage contrastive loss [research/Reinforced_IR/finetune/retriever/modeling.py:127-129](). |
| **Answer Loss** | `q_reps` vs `a_reps` | Maximizes similarity between query and generated answer [research/Reinforced_IR/finetune/retriever/modeling.py:130-136](). |
| **Passage Loss** | `a_reps` vs `p_reps` | Maximizes similarity between answer and target passage [research/Reinforced_IR/finetune/retriever/modeling.py:143-145](). |

**Sources:** [research/Reinforced_IR/finetune/retriever/modeling.py:122-150](), [research/Reinforced_IR/finetune/retriever/runner.py:19-42](), [research/Reinforced_IR/finetune/retriever/arguments.py:10-18]()

---

## 3. Inference and Usage

### 3.1. Reinforced IR Inference
The `Reinforced_IR_Model` class provides a high-level interface for encoding queries and corpora, supporting both local LLMs and API-based generators (e.g., GPT-4o-mini) [research/Reinforced_IR/README.md:63-73]().

**Inference Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant Model [Reinforced_IR_Model]
    participant LLM [Generator/GPT]
    participant Embedder [BGE-Embedder]

    User->>Model: encode_queries(queries, task_instruction)
    Model->>LLM: Generate Query Augmentation
    LLM-->>Model: Augmented Queries
    Model->>Embedder: encode(Augmented Queries)
    Embedder-->>Model: Query Embeddings
    Model-->>User: Final Embeddings
```

**Sources:** [research/Reinforced_IR/README.md:58-93]()

### 3.2. BGE-Reasoner Performance
The BGE-Reasoner achieves state-of-the-art results on the BRIGHT benchmark, significantly outperforming previous methods through its reasoning-heavy pipeline [research/BGE_Reasoner/README.md:10-10]().

| Model | Avg - ALL (nDCG@10) | Avg - Coding | Avg - Theorem |
| :--- | :--- | :--- | :--- |
| Previous SOTA (DIVER) | 41.6 | 45.4 | 43.1 |
| **BGE-Reasoner (Full)** | **45.2** | **52.2** | **49.8** |
| BGE-Reasoner-Embed (0923) | 37.1 | 42.4 | 38.8 |

**Sources:** [research/BGE_Reasoner/README.md:10-10](), [research/BGE_Reasoner/README.md:43-51](), [research/BGE_Reasoner/README.md:71-80]()

---

# Page: Specialized BGE Models

# Specialized BGE Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/BGE_Coder/README.md](research/BGE_Coder/README.md)
- [research/BGE_Coder/evaluation/coderag_eval/eval.sh](research/BGE_Coder/evaluation/coderag_eval/eval.sh)
- [research/BGE_Coder/evaluation/coderag_eval/prepare_data.sh](research/BGE_Coder/evaluation/coderag_eval/prepare_data.sh)
- [research/BGE_Coder/evaluation/coderag_eval/test/arguments.py](research/BGE_Coder/evaluation/coderag_eval/test/arguments.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/code_search_net.py](research/BGE_Coder/evaluation/coderag_eval/test/create/code_search_net.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/ds1000.py](research/BGE_Coder/evaluation/coderag_eval/test/create/ds1000.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/general_programming.py](research/BGE_Coder/evaluation/coderag_eval/test/create/general_programming.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/humaneval.py](research/BGE_Coder/evaluation/coderag_eval/test/create/humaneval.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/live_code_bench.py](research/BGE_Coder/evaluation/coderag_eval/test/create/live_code_bench.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/mbpp.py](research/BGE_Coder/evaluation/coderag_eval/test/create/mbpp.py)
- [research/BGE_Coder/evaluation/coderag_eval/test/create/odex.py](research/BGE_Coder/evaluation/coderag_eval/test/create/odex.py)
- [research/BGE_VL_Screenshot/README.md](research/BGE_VL_Screenshot/README.md)
- [research/BGE_VL_Screenshot/assets/neg_1.jpeg](research/BGE_VL_Screenshot/assets/neg_1.jpeg)
- [research/BGE_VL_Screenshot/assets/neg_2.jpeg](research/BGE_VL_Screenshot/assets/neg_2.jpeg)
- [research/BGE_VL_Screenshot/assets/positive_1.jpeg](research/BGE_VL_Screenshot/assets/positive_1.jpeg)
- [research/BGE_VL_Screenshot/assets/positive_2.jpeg](research/BGE_VL_Screenshot/assets/positive_2.jpeg)
- [research/BGE_VL_Screenshot/assets/query_1.png](research/BGE_VL_Screenshot/assets/query_1.png)
- [research/BGE_VL_Screenshot/assets/query_2.png](research/BGE_VL_Screenshot/assets/query_2.png)
- [research/Matroyshka_reranker/README.md](research/Matroyshka_reranker/README.md)
- [research/Matroyshka_reranker/finetune/compensation/arguments.py](research/Matroyshka_reranker/finetune/compensation/arguments.py)
- [research/Matroyshka_reranker/finetune/compensation/data.py](research/Matroyshka_reranker/finetune/compensation/data.py)
- [research/Matroyshka_reranker/finetune/compensation/load_model.py](research/Matroyshka_reranker/finetune/compensation/load_model.py)
- [research/Matroyshka_reranker/finetune/compensation/mistral_config.py](research/Matroyshka_reranker/finetune/compensation/mistral_config.py)
- [research/Matroyshka_reranker/finetune/compensation/mistral_model.py](research/Matroyshka_reranker/finetune/compensation/mistral_model.py)
- [research/Matroyshka_reranker/finetune/compensation/modeling.py](research/Matroyshka_reranker/finetune/compensation/modeling.py)
- [research/Matroyshka_reranker/finetune/compensation/run.py](research/Matroyshka_reranker/finetune/compensation/run.py)
- [research/Matroyshka_reranker/finetune/compensation/stage1.json](research/Matroyshka_reranker/finetune/compensation/stage1.json)
- [research/Matroyshka_reranker/finetune/compensation/trainer.py](research/Matroyshka_reranker/finetune/compensation/trainer.py)
- [research/Matroyshka_reranker/finetune/self_distillation/__init__.py](research/Matroyshka_reranker/finetune/self_distillation/__init__.py)
- [research/visual_bge/README.md](research/visual_bge/README.md)

</details>



This page documents specialized research models developed within the FlagEmbedding ecosystem. These models extend the core BGE capabilities into specific domains including code retrieval, multimodal information retrieval, and highly flexible reranking.

## BGE-Coder (CodeR)

**BGE-Code-v1** (also known as CodeR) is an LLM-based code embedding model designed for generalist code retrieval tasks [research/BGE_Coder/README.md:1-17](). It supports natural language queries in English and Chinese across 20 programming languages [research/BGE_Coder/README.md:19-21]().

### Implementation Details
BGE-Coder utilizes a decoder-only LLM architecture and relies on `last_token_pool` to generate embeddings from the final hidden states [research/BGE_Coder/README.md:102-110](). It uses a specific instruction format to distinguish between queries and corpus items during retrieval [research/BGE_Coder/README.md:44-46]().

**Code Entity Space: BGE-Coder Inference Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Query Text"]
        B["Instruction Text"]
    end

    subgraph "FlagEmbedding / CodeR Logic"
        C["get_detailed_instruct()"]
        D["FlagLLMModel.encode_queries()"]
        E["last_token_pool()"]
    end

    subgraph "Code Entity Space"
        F["BAAI/bge-code-v1 (AutoModel)"]
        G["Code Embeddings"]
    end

    A & B --> C
    C --> D
    D --> F
    F --> E
    E --> G
```
Sources: [research/BGE_Coder/README.md:35-53](), [research/BGE_Coder/README.md:102-114]()

### Evaluation Pipelines
The BGE-Coder project includes extensive evaluation scripts for benchmarks like CodeRAG and CoIR [research/BGE_Coder/README.md:148-164]().
*   **Data Preparation**: Scripts like `humaneval.py` and `ds1000.py` convert raw datasets into `queries.jsonl` and `corpus.jsonl` formats [research/BGE_Coder/evaluation/coderag_eval/test/create/humaneval.py:32-36](), [research/BGE_Coder/evaluation/coderag_eval/test/create/ds1000.py:102-110]().
*   **Metric Calculation**: Retrieval performance is typically measured using standard IR metrics after computing the dot product between query and document embeddings [research/BGE_Coder/README.md:51-52]().

Sources: [research/BGE_Coder/evaluation/coderag_eval/test/create/humaneval.py:8-22](), [research/BGE_Coder/evaluation/coderag_eval/test/create/ds1000.py:65-92]()

---

## Visualized-BGE (VISTA)

**Visualized-BGE** incorporates image token embeddings into the BGE framework to enable universal multimodal retrieval [research/visual_bge/README.md:36-37](). It is designed for hybrid tasks where queries or candidates can be text, images, or image-text pairs [research/visual_bge/README.md:39-43]().

### Architecture and Usage
VISTA leverages the `Visualized_BGE` class to handle multi-modal inputs. It preserves the text embedding capabilities of the base BGE models while adding vision support via a visual encoder [research/visual_bge/README.md:37-50]().

| Model Name | Dimension | Base Text Model |
| :--- | :--- | :--- |
| `bge-visualized-base-en-v1.5` | 768 | `bge-base-en-v1.5` |
| `bge-visualized-m3` | 1024 | `bge-m3` |

Sources: [research/visual_bge/README.md:47-50](), [research/visual_bge/README.md:91-93]()

---

## BGE-VL-Screenshot (UniSE)

**UniSE** (Universal Screenshot Embeddings) introduces the concept of **VisIR** (Visualized Information Retrieval), where all information (text, tables, charts) is represented as a unified visual format: screenshots [research/BGE_VL_Screenshot/README.md:52-54]().

### UniSE-MLLM Data Flow
The `UniSE-MLLM` model uses a `processor` to handle interleaved text and image inputs [research/BGE_VL_Screenshot/README.md:66-69]().

**Code Entity Space: UniSE Processing**
```mermaid
graph TD
    subgraph "Input Modalities"
        IMG["Screenshots (.png/.jpeg)"]
        TXT["Instruction/Query Text"]
    end

    subgraph "UniSE-MLLM Implementation"
        PROC["model.data_process()"]
        MDL["UniSE-MLLM (AutoModel)"]
        EMB["model.forward()"]
    end

    IMG & TXT --> PROC
    PROC --> MDL
    MDL --> EMB
    EMB --> RES["Multimodal Embeddings"]
```
Sources: [research/BGE_VL_Screenshot/README.md:62-91]()

---

## Matryoshka Reranker

The **Matryoshka Reranker** is an LLM-based cross-encoder designed for runtime customization of model depth and width [research/Matroyshka_reranker/README.md:7-8](). It supports flexible configurations for layer-wise inference and token compression [research/Matroyshka_reranker/README.md:46-48]().

### Key Features
1.  **Cascaded Self-distillation**: Training the model to maintain performance across different depths [research/Matroyshka_reranker/README.md:11]().
2.  **Factorized Compensation**: Using PEFT (LoRA) to compensate for performance loss when layers or tokens are compressed [research/Matroyshka_reranker/README.md:12](), [research/Matroyshka_reranker/README.md:120-122]().

### Configuration Parameters
Users can configure the `MatroyshkaReranker` class with the following runtime arguments:

*   `compress_ratio`: Ratio for token compression [research/Matroyshka_reranker/README.md:46]().
*   `compress_layers`: Specific layers where token compression is applied [research/Matroyshka_reranker/README.md:47]().
*   `cutoff_layers`: The specific layers used to output the final relevance score [research/Matroyshka_reranker/README.md:48]().

### Training Methods
The training logic is split into self-distillation and compensation stages.
*   **Self-distillation**: Uses `distill_fix_layer_teacher` to train lower layers using deeper layers as teachers [research/Matroyshka_reranker/README.md:117-118]().
*   **Compensation**: Fine-tunes with `finetune_type` set to `layer` or `token` to adapt the model to specific compression configurations [research/Matroyshka_reranker/README.md:169-220]().

Sources: [research/Matroyshka_reranker/README.md:44-60](), [research/Matroyshka_reranker/README.md:71-118](), [research/Matroyshka_reranker/README.md:120-221]()

---

# Page: Long Context & Model Merging

# Long Context & Model Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/BGE_M3/README.md](research/BGE_M3/README.md)
- [research/C_MTEB/README.md](research/C_MTEB/README.md)
- [research/LM_Cocktail/README.md](research/LM_Cocktail/README.md)
- [research/Long_LLM/activation_beacon/README.md](research/Long_LLM/activation_beacon/README.md)
- [research/Long_LLM/activation_beacon/examples/evaluation.md](research/Long_LLM/activation_beacon/examples/evaluation.md)
- [research/Long_LLM/activation_beacon/examples/training.md](research/Long_LLM/activation_beacon/examples/training.md)
- [research/README.md](research/README.md)
- [research/baai_general_embedding/README.md](research/baai_general_embedding/README.md)
- [research/llm_reranker/README.md](research/llm_reranker/README.md)
- [research/reranker/README.md](research/reranker/README.md)

</details>



This section documents research initiatives within the FlagEmbedding ecosystem focused on overcoming the context length limitations of Large Language Models (LLMs) and strategies for merging models to preserve general capabilities while enhancing domain-specific expertise.

## Long Context Extension

The FlagEmbedding project includes two primary methods for extending LLM context: **Activation Beacon** and **LongLLM QLoRA**. These methods address the quadratic complexity of self-attention and the degradation of performance in long-sequence processing [research/README.md:22-32]().

### Activation Beacon

Activation Beacon is a plug-in module that condenses raw activations into compact forms, allowing models to perceive contexts significantly longer than their original window [research/README.md:27-32]().

*   **Mechanism**: It uses a "beacon" mechanism to compress context, making it effective, efficient, and compatible with various transformer-based LLMs [research/Long_LLM/activation_beacon/README.md:1-5]().
*   **Supported Models**: Mistral, Llama-3, and Qwen-2 [research/Long_LLM/activation_beacon/README.md:5-5]().
*   **Key Features**: Supports DeepSpeed Zero3 training, Flash-Attention-2, and chat templates [research/Long_LLM/activation_beacon/README.md:5-5]().

#### Data Flow: Activation Beacon Inference
The following diagram illustrates the data flow when using an Activation Beacon-enabled model for long context generation.

**Activation Beacon Inference Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Long Context Document"]
        Prompt["User Query"]
    end

    subgraph "Code Entity Space"
        Tokenizer["AutoTokenizer.from_pretrained"]
        Model["AutoModelForCausalLM (Beacon-enabled)"]
        Memory["model.memory.reset()"]
        Generate["model.generate"]
    end

    Input --> Tokenizer
    Prompt --> Tokenizer
    Tokenizer --> Memory
    Memory --> Model
    Model --> Generate
    Generate --> Output["Generated Response"]
```
Sources: [research/Long_LLM/activation_beacon/README.md:25-58]()

### LongLLM QLoRA

LongLLM QLoRA provides a highly efficient fine-tuning path to extend context windows. For example, it can extend Llama-3-8B-Instruct from 8K to 80K tokens in approximately 8 hours on a single 8xA800 GPU machine [research/README.md:22-24]().

*   **Efficiency**: Utilizes QLoRA (Quantized Low-Rank Adaptation) to minimize memory usage during training [research/README.md:22-24]().
*   **Performance**: Maintains original short-context capabilities while achieving superior performance on Needle-In-A-Haystack (NIHS) and long-document understanding tasks [research/README.md:24-24]().

---

## Model Merging with LM-Cocktail

LM-Cocktail is a strategy designed to merge fine-tuned models with base models or other specialized models. This approach mitigates "catastrophic forgetting" and allows for the creation of multi-task models without extensive joint training [research/LM_Cocktail/README.md:10-17]().

### Core Functionalities

LM-Cocktail provides two primary interfaces for merging:

1.  **`mix_models`**: Merges models based on user-defined static weights. This is typically used to blend a fine-tuned model (e.g., 0.3 weight) with a base model (e.g., 0.7 weight) to recover general reasoning capabilities [research/LM_Cocktail/README.md:62-76]().
2.  **`mix_models_with_data`**: Automatically calculates merging weights by evaluating the loss of candidate models on a small set (e.g., 5 examples) of target-domain data [research/LM_Cocktail/README.md:108-112]().

### Implementation Architecture

The merging process operates directly on the model weights, requiring that all participating models share the same architecture and initialization parameters [research/LM_Cocktail/README.md:18-20]().

**LM-Cocktail Merging Process**
```mermaid
graph LR
    subgraph "Input Models"
        Base["Base Model (e.g., BAAI/bge-base-en-v1.5)"]
        FT1["Fine-tuned Model A"]
        FT2["Fine-tuned Model B"]
    end

    subgraph "Weight Calculation"
        Data["Example Data (5-10 samples)"]
        LossCalc["mix_models_with_data"]
        Weights["Computed Weights (alpha_i)"]
    end

    subgraph "Merging Logic"
        MergeFunc["mix_models"]
        Result["Merged Model"]
    end

    Base --> LossCalc
    FT1 --> LossCalc
    FT2 --> LossCalc
    Data --> LossCalc
    LossCalc --> Weights
    Weights --> MergeFunc
    Base --> MergeFunc
    FT1 --> MergeFunc
    FT2 --> MergeFunc
    MergeFunc --> Result
```
Sources: [research/LM_Cocktail/README.md:68-104](), [research/LM_Cocktail/README.md:125-165]()

### Application Scenarios

| Scenario | Method | Objective |
| :--- | :--- | :--- |
| **Mitigate Forgetting** | `mix_models` | Blend FT model with Base model to maintain general performance [research/LM_Cocktail/README.md:22-26](). |
| **New Task (Zero-shot)** | `mix_models_with_data` | Merge multiple open-source models based on their performance on a few task examples [research/LM_Cocktail/README.md:33-39](). |
| **Multitask Approximation** | `mix_models` | Combine several task-specific models into a single unified model [research/LM_Cocktail/README.md:41-45](). |

### Data Format for Weight Calculation

When using `mix_models_with_data`, the `example_data` format varies by model type:

*   **Decoder (LLM)**: A list of dictionaries containing `"input"` and `"output"` strings. LM-Cocktail computes the cross-entropy loss of the output sequence [research/LM_Cocktail/README.md:116-121]().
*   **Encoder (Embedder)**: A list of dictionaries containing `"query"`, `"pos"` (positive), and `"neg"` (negative) strings. It computes the contrastive loss [research/LM_Cocktail/README.md:143-147]().

Sources: [research/README.md:22-41](), [research/LM_Cocktail/README.md:1-168](), [research/Long_LLM/activation_beacon/README.md:1-58]()

---

# Page: Testing & Development

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py](FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py)
- [FlagEmbedding/utils/__init__.py](FlagEmbedding/utils/__init__.py)
- [FlagEmbedding/utils/transformers_compat.py](FlagEmbedding/utils/transformers_compat.py)
- [docs/source/API/index.rst](docs/source/API/index.rst)
- [docs/source/Introduction/IR.rst](docs/source/Introduction/IR.rst)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/_static/img/RAG_pipeline.png](docs/source/_static/img/RAG_pipeline.png)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports_v5.py](tests/test_imports_v5.py)
- [tests/test_infer_embedder_basic.py](tests/test_infer_embedder_basic.py)
- [tests/test_infer_reranker_basic.py](tests/test_infer_reranker_basic.py)

</details>



This page provides a high-level overview of the testing infrastructure and development setup for the `FlagEmbedding` library. It focuses on ensuring model reliability, maintaining compatibility with modern dependencies like Transformers v5, and managing the documentation lifecycle.

## Development Infrastructure

The toolkit is designed to be extensible and robust across different versions of the HuggingFace Transformers library. Developers contributing to the codebase must ensure that core utilities remain functional across major dependency updates.

### Transformers v5 Compatibility
A critical part of the current development setup is the compatibility layer located in `FlagEmbedding/utils/transformers_compat.py`. This layer handles breaking changes introduced in Transformers v5, such as the removal of certain utility functions [FlagEmbedding/utils/transformers_compat.py:1-15](). For example, `is_torch_fx_available` is emulated via feature detection to support both v4 and v5 environments [FlagEmbedding/utils/transformers_compat.py:10-17]().

### Model Integration Mapping
The following diagram illustrates how high-level inference classes interact with the compatibility layer and specific model implementations to ensure cross-version stability.

**System Compatibility Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User_Query"["User Query/Input"]
    end

    subgraph "Code Entity Space"
        "FlagModel"["class FlagModel"]
        "FlagReranker"["class FlagReranker"]
        "Transformers_Compat"["FlagEmbedding.utils.transformers_compat"]
        "Modeling_MiniCPM"["modeling_minicpm_reranker.py"]
        
        "FlagModel" --> "Transformers_Compat"
        "FlagReranker" --> "Transformers_Compat"
        "Transformers_Compat" -->|"is_torch_fx_available()"| "Modeling_MiniCPM"
    end

    "User_Query" --> "FlagModel"
    "User_Query" --> "FlagReranker"
```
Sources: [FlagEmbedding/utils/transformers_compat.py:1-30](), [tests/test_imports_v5.py:1-15]()

---

## Test Infrastructure

The test suite is built using `pytest` and covers basic inference, batch processing, and import stability.

### Core Test Components
- **Embedder Tests**: Verifies that models like `BAAI/bge-base-en-v1.5` produce valid 1D vectors and reasonable cosine similarity scores [tests/test_infer_embedder_basic.py:16-43]().
- **Reranker Tests**: Validates that cross-encoders correctly rank relevant passages higher than irrelevant ones [tests/test_infer_reranker_basic.py:35-63]().
- **Import Stability**: Ensures that specific modules, such as the MiniCPM reranker, can be imported without errors in both inference and fine-tuning contexts [tests/test_imports_v5.py:21-37]().

### Test Execution Flow
The following diagram maps the test execution process to the specific code entities being validated.

**Test Validation Pipeline**
```mermaid
graph LR
    subgraph "Test Suite"
        "pytest"["pytest runner"]
        "conftest"["tests/conftest.py"]
        "test_embedder"["test_bge_embedder_basic"]
        "test_reranker"["test_reranker_basic"]
    end

    subgraph "Library Entities"
        "FlagModel_Class"["class FlagModel"]
        "FlagReranker_Class"["class FlagReranker"]
        "Compute_Score"["compute_score()"]
        "Encode"["encode()"]
    end

    "pytest" --> "conftest"
    "conftest" -->|"provides device fixture"| "test_embedder"
    "conftest" -->|"provides device fixture"| "test_reranker"
    
    "test_embedder" --> "FlagModel_Class"
    "FlagModel_Class" --> "Encode"
    "test_reranker" --> "FlagReranker_Class"
    "FlagReranker_Class" --> "Compute_Score"
```
Sources: [tests/conftest.py:1-26](), [tests/test_infer_embedder_basic.py:16-29](), [tests/test_infer_reranker_basic.py:14-27]()

For details on running specific tests and environment setup, see [Test Suite](#11.1).

---

## CI/CD & Documentation

The project uses GitHub Actions to automate documentation builds and deployments.

### Documentation Pipeline
The documentation is built using Sphinx and hosted on GitHub Pages. The workflow installs core dependencies (like `faiss-cpu`, `mteb`, and `air-benchmark`) to ensure that all API references and examples can be generated correctly [.github/workflows/documentation.yml:14-19]().

### Deployment
Upon pushing to the `master` branch, the workflow builds the documentation and deploys it to the `gh-pages` branch, making it accessible at `bge-model.com` [.github/workflows/documentation.yml:25-33]().

| Stage | Tool/Action | Purpose |
| :--- | :--- | :--- |
| **Environment** | `actions/setup-python@v5` | Initialize Python environment [.github/workflows/documentation.yml:13]() |
| **Build** | `sphinx-build` | Generate HTML from ReStructuredText/Markdown [.github/workflows/documentation.yml:22]() |
| **Deploy** | `peaceiris/actions-gh-pages` | Push build artifacts to the web [.github/workflows/documentation.yml:27]() |

For details on contributing to the documentation or modifying the CI/CD pipeline, see [CI/CD & Documentation Build](#11.2).

---

## Related Pages
- [Test Suite](#11.1) — Detailed breakdown of test files and execution commands.
- [CI/CD & Documentation Build](#11.2) — Technical details on the Sphinx configuration and GitHub Actions.

Sources: [.github/workflows/documentation.yml:1-34](), [tests/README.md:1-42](), [FlagEmbedding/utils/transformers_compat.py:1-30]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py](FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py)
- [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py](FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py)
- [FlagEmbedding/utils/__init__.py](FlagEmbedding/utils/__init__.py)
- [FlagEmbedding/utils/transformers_compat.py](FlagEmbedding/utils/transformers_compat.py)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_imports_v5.py](tests/test_imports_v5.py)
- [tests/test_infer_embedder_basic.py](tests/test_infer_embedder_basic.py)
- [tests/test_infer_reranker_basic.py](tests/test_infer_reranker_basic.py)

</details>



The `FlagEmbedding` test suite provides a comprehensive set of validation tools designed to ensure the functional integrity of embedding and reranking models. A primary focus of the current suite is maintaining compatibility with **Transformers v5**, specifically addressing breaking changes such as the removal of certain utility functions.

### Overview and Scope

The test suite is located in the `tests/` directory and covers three main areas:
1.  **Environment Compatibility**: Ensuring the library functions correctly across different `transformers` versions.
2.  **Embedder Functionality**: Validating embedding generation, vector shapes, and semantic sanity.
3.  **Reranker Functionality**: Validating cross-encoder scoring and ranking accuracy.

Sources: [tests/README.md:1-9](), [tests/conftest.py:1-13]()

---

### Test Components and Implementation

The test suite utilizes `pytest` fixtures to manage hardware acceleration and version detection.

#### Configuration and Fixtures
The `tests/conftest.py` file defines global fixtures used across the suite:
*   `device`: Automatically detects `cuda` availability or defaults to `cpu` [tests/conftest.py:17-19]().
*   `transformers_version`: Parses the installed `transformers` version to handle conditional logic for v5+ features [tests/conftest.py:12-13](), [tests/conftest.py:23-25]().

#### Data Flow: Embedder Validation
The embedder tests verify the flow from raw text to normalized vector representations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Strings (Queries/Passages)"]
    end

    subgraph "Code Entity Space"
        B["FlagModel (BAAI/bge-base-en-v1.5)"]
        C["model.encode()"]
        D["cosine_similarity()"]
    end

    subgraph "Validation Space"
        E["Assert ndarray shape"]
        F["Assert similarity > 0.5"]
    end

    A --> B
    B --> C
    C --> D
    D --> F
    C --> E
```
Sources: [tests/test_infer_embedder_basic.py:10-44]()

#### Data Flow: Reranker Validation
Reranker tests validate the scoring mechanism where pairs of text are processed to produce a relevance logit.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Query: 'What is the capital of France?'"]
        P["Passages: [Paris, Berlin, London]"]
    end

    subgraph "Code Entity Space"
        R["FlagReranker (BAAI/bge-reranker-base)"]
        S["model.compute_score(pairs)"]
    end

    subgraph "Validation Space"
        V1["Assert isinstance(score, float)"]
        V2["Assert Paris == max(scores)"]
    end

    Q & P --> R
    R --> S
    S --> V1
    S --> V2
```
Sources: [tests/test_infer_reranker_basic.py:11-63]()

---

### Detailed Test Coverage

#### 1. Compatibility Layer (`test_imports_v5.py`)
This file ensures that the library does not crash when `transformers` v5 is used. It specifically targets the `is_torch_fx_available` function, which was removed in v5.
*   **Mechanism**: It imports `is_torch_fx_available` from `FlagEmbedding.utils.transformers_compat` [tests/test_imports_v5.py:13]().
*   **Integration**: It verifies that critical models like `LayerWiseMiniCPMForCausalLM` can still be imported for both inference and fine-tuning [tests/test_imports_v5.py:21-37]().

#### 2. Basic Embedder Tests (`test_infer_embedder_basic.py`)
*   **Single Encoding**: Tests `model.encode(query)` for correct `np.ndarray` return types and 1D vector dimensionality [tests/test_infer_embedder_basic.py:27-34]().
*   **Batch Encoding**: Tests encoding a list of strings, ensuring the output is a 2D array of shape `(batch_size, embedding_dim)` [tests/test_infer_embedder_basic.py:58-63]().
*   **Semantic Sanity**: Uses a `cosine_similarity` helper to verify that a query and its correct answer have a similarity score > 0.5 [tests/test_infer_embedder_basic.py:41-43]().

#### 3. Basic Reranker Tests (`test_infer_reranker_basic.py`)
*   **Scoring**: Validates `model.compute_score(pair)` returns floating-point logits within a reasonable range [tests/test_infer_reranker_basic.py:26-32]().
*   **Ranking**: Passes a query and multiple passages (one correct, two incorrect) and asserts that the correct passage receives the highest score [tests/test_infer_reranker_basic.py:42-63]().

Sources: [tests/test_imports_v5.py:1-52](), [tests/test_infer_embedder_basic.py:1-66](), [tests/test_infer_reranker_basic.py:1-63]()

---

### Implementation Details: Transformers v5 Compatibility

The library uses a compatibility utility to bridge the gap between Transformers v4 and v5.

| Utility Function | Purpose | Implementation Strategy |
| :--- | :--- | :--- |
| `is_torch_fx_available` | Check for `torch.fx` support | Feature detection via `try-except import` [FlagEmbedding/utils/transformers_compat.py:10-16]() |
| `import_from_candidates` | Handle moved modules | Iterates through candidate paths, returning the first successful import [FlagEmbedding/utils/transformers_compat.py:22-29]() |

This utility is critical for models such as `MiniCPM`, which rely on `torch.fx` for attention mask tracing [FlagEmbedding/inference/reranker/decoder_only/models/modeling_minicpm_reranker.py:69-73](), [FlagEmbedding/finetune/reranker/decoder_only/layerwise/modeling_minicpm_reranker.py:66-70]().

Sources: [FlagEmbedding/utils/transformers_compat.py:1-30]()

---

### Execution Guide

To run the test suite, follow these steps:

1.  **Environment Setup**:
    ```bash
    python -m venv pytest_venv
    source pytest_venv/bin/activate
    pip install pytest
    pip install -e .
    ```
2.  **Run All Tests**:
    ```bash
    pytest tests/
    ```
3.  **Specific Version Testing (e.g., v5.0)**:
    ```bash
    pip install transformers==5.0.0
    pytest tests/test_imports_v5.py
    ```

Sources: [tests/README.md:11-42]()

---

# Page: CI/CD & Documentation Build

# CI/CD & Documentation Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.gitignore](.gitignore)
- [docs/README.md](docs/README.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/API/abc.rst](docs/source/API/abc.rst)
- [docs/source/API/evaluation.rst](docs/source/API/evaluation.rst)
- [docs/source/API/evaluation/beir.rst](docs/source/API/evaluation/beir.rst)
- [docs/source/API/index.rst](docs/source/API/index.rst)
- [docs/source/API/inference.rst](docs/source/API/inference.rst)
- [docs/source/C-MTEB.rst](docs/source/C-MTEB.rst)
- [docs/source/FAQ/index.rst](docs/source/FAQ/index.rst)
- [docs/source/Introduction/IR.rst](docs/source/Introduction/IR.rst)
- [docs/source/Introduction/embedder.rst](docs/source/Introduction/embedder.rst)
- [docs/source/Introduction/index.rst](docs/source/Introduction/index.rst)
- [docs/source/Introduction/installation.rst](docs/source/Introduction/installation.rst)
- [docs/source/Introduction/quick_start.rst](docs/source/Introduction/quick_start.rst)
- [docs/source/Introduction/reranker.rst](docs/source/Introduction/reranker.rst)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/_static/img/RAG_pipeline.png](docs/source/_static/img/RAG_pipeline.png)
- [docs/source/bge/bge_m3.rst](docs/source/bge/bge_m3.rst)
- [docs/source/bge/bge_reranker.rst](docs/source/bge/bge_reranker.rst)
- [docs/source/bge/bge_v1_v1.5.rst](docs/source/bge/bge_v1_v1.5.rst)
- [docs/source/community/index.rst](docs/source/community/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/tutorial/index.rst](docs/source/tutorial/index.rst)

</details>



The FlagEmbedding project utilizes a robust CI/CD pipeline and a Sphinx-based documentation framework to ensure code quality and provide a comprehensive technical resource for users. This page details the automated workflows, the structure of the documentation source, and the build process.

## GitHub Actions Workflow

The project uses GitHub Actions to automate the documentation build and deployment process. The workflow is defined in `.github/workflows/documentation.yml` and is triggered on `push`, `pull_request`, and `workflow_dispatch` events [`.github/workflows/workflows/documentation.yml:1-3`]().

### Build and Deployment Logic

The `docs` job runs on an `ubuntu-latest` runner and performs the following sequence:

1.  **Environment Setup**: It checks out the code and sets up Python 5 [`.github/workflows/documentation.yml:12-13`]().
2.  **Dependency Installation**:
    *   **Core Doc Tools**: Installs `sphinx`, `myst_parser`, `myst-nb`, `sphinx-design`, `pydata-sphinx-theme`, and `sphinxcontrib-googleanalytics` [`.github/workflows/documentation.yml:16-16`]().
    *   **Content Dependencies**: Installs domain-specific libraries required for generating dynamic content or API references, including `faiss-cpu`, `mteb`, `air-benchmark`, and `beir` [`.github/workflows/documentation.yml:19-19`]().
3.  **Sphinx Execution**: Executes `sphinx-build` to transform reStructuredText (`.rst`) and Markdown (`.md`) files from `docs/source` into static HTML in `docs/build` [`.github/workflows/documentation.yml:22-22`]().
4.  **Custom Configuration**: Adds a `CNAME` file with `bge-model.com` to the build directory for custom domain hosting [`.github/workflows/documentation.yml:25-25`]().
5.  **Automated Deployment**: If the trigger is a push to the `master` branch, the workflow uses `peaceiris/actions-gh-pages` to publish the contents of `docs/build/` to the `gh-pages` branch [`.github/workflows/documentation.yml:27-33`]().

### Workflow Data Flow

The following diagram illustrates the data flow from source code to the live documentation site.

**Documentation Pipeline Data Flow**

```mermaid
graph TD
    subgraph "Source Space"
        A[".github/workflows/documentation.yml"]
        B["docs/source/*.rst"]
        C["docs/source/*.md"]
        D["docs/requirements.txt"]
    end

    subgraph "Execution Space (GitHub Actions)"
        E["pip install ."]
        F["sphinx-build docs/source docs/build"]
        G["echo bge-model.com > docs/build/CNAME"]
    end

    subgraph "Deployment Space"
        H["gh-pages branch"]
        I["bge-model.com (Live Site)"]
    end

    A --> E
    D --> E
    B --> F
    C --> F
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [`.github/workflows/documentation.yml:1-34`](), [`docs/requirements.txt:1-6`]()

## Sphinx Documentation Structure

The documentation is organized into a hierarchical structure using Sphinx's `toctree` directive. The root file is `docs/source/index.rst`, which defines the primary navigation categories.

### Key Components

| Component | Directory / File | Description |
| :--- | :--- | :--- |
| **Introduction** | `docs/source/Introduction/` | Covers overview, installation, and basic IR concepts [`docs/source/Introduction/index.rst:1-31`](). |
| **BGE Models** | `docs/source/bge/` | Detailed technical specifications for BGE v1.5, M3, and Rerankers [`docs/source/index.rst:134-137`](). |
| **API Reference** | `docs/source/API/` | Automatically or manually generated documentation for classes like `FlagAutoModel` and `FlagAutoReranker` [`docs/source/API/inference.rst:4-8`()](). |
| **Evaluation** | `docs/source/API/evaluation.rst` | Specifics for benchmarking on MTEB, AIR-Bench, MS MARCO, etc [`docs/source/API/evaluation.rst:1-11`](). |
| **Static Assets** | `docs/source/_static/` | Contains images (e.g., `RAG_pipeline.png`) and custom CSS [`.gitignore:75-76`](). |

### Documentation Hierarchy Diagram

This diagram maps the logical documentation sections to their corresponding file entities in the repository.

**Documentation Entity Mapping**

```mermaid
graph TD
    subgraph "Logical Documentation Space"
        ROOT["Master Index"]
        INTRO["Introduction Section"]
        MODELS["BGE Model Details"]
        API["API Reference"]
        EVAL["Evaluation Suite"]
    end

    subgraph "Code Entity Space (Files)"
        F_INDEX["docs/source/index.rst"]
        F_INTRO["docs/source/Introduction/index.rst"]
        F_M3["docs/source/bge/bge_m3.rst"]
        F_INF["docs/source/API/inference.rst"]
        F_EVAL["docs/source/API/evaluation.rst"]
    end

    ROOT --- F_INDEX
    INTRO --- F_INTRO
    MODELS --- F_M3
    API --- F_INF
    EVAL --- F_EVAL

    F_INDEX -- "toctree" --> F_INTRO
    F_INDEX -- "toctree" --> F_M3
    F_INDEX -- "toctree" --> F_INF
```

Sources: [`docs/source/index.rst:117-164`](), [`docs/source/Introduction/index.rst:12-31`](), [`docs/source/API/evaluation.rst:1-11`]()

## Contribution and Local Build

To contribute to the documentation or verify changes locally, developers should follow the build process defined in the CI environment.

### Local Build Steps
1.  **Install Dependencies**: Use the requirements file and the package in editable mode.
    ```bash
    pip install -r docs/requirements.txt
    pip install -e .
    ```
    Sources: [`docs/requirements.txt:1-6`](), [`docs/source/Introduction/installation.rst:38-44`]()
2.  **Run Sphinx**:
    ```bash
    sphinx-build docs/source docs/build
    ```
    Sources: [`.github/workflows/documentation.yml:22-22`]()

### Documentation Best Practices
*   **Format**: Use `.rst` for complex structural pages and `.md` (via `myst_parser`) for simpler content [`.github/workflows/documentation.yml:16-16`]().
*   **Mathematical Notation**: Use LaTeX for model formulas (e.g., Dense Retrieval similarity scores) [`docs/source/bge/bge_m3.rst:48-54`]().
*   **Code Examples**: Include `.. code:: python` blocks to demonstrate class usage, such as initializing `BGEM3FlagModel` [`docs/source/bge/bge_m3.rst:109-119`() ]().

### Exclusions
The `.gitignore` file ensures that local build artifacts do not pollute the repository:
*   `../docs/_build/`
*   `../docs/build/`
*   `htmlcov/` (for coverage reports)

Sources: [`.gitignore:44-51`](), [`.gitignore:75-76`]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [Tutorials/README.md](Tutorials/README.md)
- [Tutorials/tutorial_map.png](Tutorials/tutorial_map.png)
- [setup.py](setup.py)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and architectural concepts used within the FlagEmbedding toolkit. It is designed to assist onboarding engineers in navigating the relationship between theoretical retrieval concepts and their implementation in the code.

## 1. Core Model Architectures

The toolkit categorizes models primarily by their transformer architecture (Encoder-only vs. Decoder-only) and their functional role (Embedder vs. Reranker).

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Encoder-only** | Models based on architectures like BERT/RoBERTa where all tokens can attend to each other. Typically used for standard BGE v1.5 models. | [FlagEmbedding/inference/embedder/encoder_only/base.py:11-36]() |
| **Decoder-only** | Models based on LLM architectures (e.g., Gemma, Llama). These use causal masking and are increasingly used for both embeddings and reranking. | [FlagEmbedding/inference/embedder/decoder_only/base.py:32-55]() |
| **Embedder** | A model that maps text to a dense (or sparse) vector space for efficient retrieval via similarity search. | [FlagEmbedding/abc/inference/AbsEmbedder.py:24-47]() |
| **Reranker** | A cross-encoder model that takes a query-passage pair and outputs a relevance score. More accurate but slower than embedders. | [FlagEmbedding/abc/inference/AbsReranker.py:23-45]() |

**Sources:** [FlagEmbedding/abc/inference/AbsEmbedder.py:24-47](), [FlagEmbedding/abc/inference/AbsReranker.py:23-45](), [FlagEmbedding/inference/embedder/encoder_only/base.py:11-36](), [FlagEmbedding/inference/embedder/decoder_only/base.py:32-55]()

---

## 2. Retrieval & Inference Concepts

### M3 (Multi-Functionality, Multi-Linguality, Multi-Granularity)
A specialized BGE model series supporting three retrieval modes: dense, sparse (lexical), and ColBERT (multi-vector). It supports over 100 languages and input lengths up to 8192 tokens.
*   **Implementation:** `M3Embedder` class in [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-48]().
*   **Lexical Weights:** M3 can output token-level importance weights for sparse retrieval [FlagEmbedding/inference/embedder/encoder_only/m3.py:134-154]().

### ICL (In-Context Learning) Embedder
A decoder-only embedding model that utilizes few-shot examples (query-response pairs) within the prompt to refine the semantic representation of a query.
*   **Implementation:** `ICLLLMEmbedder` [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-64]().
*   **Prefix Mechanism:** Examples are formatted and prepended to the current query to provide context [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-153]().

### Pooling Strategies
Methods to aggregate token-level hidden states into a single sentence embedding.
*   **CLS Pooling:** Uses the hidden state of the `[CLS]` token. Default for encoder-only models [FlagEmbedding/inference/embedder/encoder_only/base.py:38]().
*   **Last Token Pooling:** Uses the hidden state of the last non-padding token. Required for decoder-only/LLM models [FlagEmbedding/inference/embedder/decoder_only/base.py:12-30]().

### System Mapping: Inference Entities
The following diagram bridges the natural language concepts of different model types to their specific Python class implementations.

**Model Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dense Embedder"]
        B["BGE-M3"]
        C["ICL Embedder"]
        D["Cross-Encoder Reranker"]
    end

    subgraph "Code Entity Space"
        A --> E["BaseEmbedder"]
        B --> F["M3Embedder"]
        C --> G["ICLLLMEmbedder"]
        D --> H["AbsReranker"]
    end

    E -- "inherits" --> I["AbsEmbedder"]
    F -- "inherits" --> I
    G -- "inherits" --> I
    H -- "abstract" --> J["FlagEmbedding.abc.inference"]
```
**Sources:** [FlagEmbedding/inference/embedder/encoder_only/base.py:11-15](), [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-25](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-42](), [FlagEmbedding/abc/inference/AbsReranker.py:23-25]()

---

## 3. Fine-tuning & Data Jargon

### Hard Negative Mining
The process of identifying documents that are semantically similar to a query but not relevant. These are used during training to force the model to learn fine-grained distinctions.
*   **Code Pointer:** Handled via utilities like `hn_mine.py` (referenced in [README_zh.md:78]()).

### Knowledge Distillation
A training technique where a "student" model (usually an embedder) is trained to mimic the scores of a "teacher" model (usually a powerful reranker).
*   **Implementation:** Triggered by the `knowledge_distillation` flag in data arguments [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:73-81]().
*   **Teacher Scores:** The dataset must contain `pos_scores` and `neg_scores` provided by the teacher [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:133-141]().

### Training Group Size (`train_group_size`)
The total number of passages associated with a single query in a training batch, typically consisting of 1 positive and `train_group_size - 1` negatives.
*   **Logic:** [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:125-132]().

**Sources:** [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:73-81](), [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:125-132](), [README_zh.md:78]()

---

## 4. Evaluation Framework

### Retrieval Pipeline Data Flow
The evaluation system separates the retrieval of candidates from the scoring of those candidates.

| Class | Role | Code Pointer |
|:---|:---|:---|
| `AbsEvalDataLoader` | Loads corpus, queries, and ground truth (qrels). | [FlagEmbedding/abc/evaluation/evaluator.py:11]() |
| `EvalRetriever` | Performs the initial search (usually dense) to find Top-K candidates. | [FlagEmbedding/abc/evaluation/evaluator.py:106]() |
| `EvalReranker` | Optional second stage that re-scores the Top-K candidates. | [FlagEmbedding/abc/evaluation/evaluator.py:107]() |
| `AbsEvaluator` | Orchestrates the process and computes metrics like NDCG and Recall. | [FlagEmbedding/abc/evaluation/evaluator.py:18-35]() |

### Evaluation Architecture
The diagram below shows how evaluation arguments and classes interact to produce results.

**Evaluation System Logic**
```mermaid
graph TD
    subgraph "Configuration"
        ARGS["AbsEvalArgs"]
        MARGS["AbsEvalModelArgs"]
    end

    subgraph "Data Handling"
        DL["AbsEvalDataLoader"]
        CORPUS["corpus.jsonl"]
        QUERIES["queries.jsonl"]
    end

    subgraph "Execution"
        EV["AbsEvaluator"]
        RET["EvalRetriever"]
        RER["EvalReranker"]
    end

    ARGS --> EV
    MARGS --> RET
    MARGS --> RER
    DL -- "provides" --> CORPUS
    DL -- "provides" --> QUERIES
    EV -- "calls" --> RET
    RET -- "returns results to" --> EV
    EV -- "optionally calls" --> RER
    EV -- "computes" --> METRICS["NDCG, Recall, MRR"]
```
**Sources:** [FlagEmbedding/abc/evaluation/arguments.py:9-80](), [FlagEmbedding/abc/evaluation/evaluator.py:102-125](), [FlagEmbedding/abc/evaluation/evaluator.py:145-179]()

---

## 5. Domain-Specific Abbreviations

*   **MRL (Matryoshka Representation Learning):** A technique allowing embeddings to be truncated to smaller dimensions while retaining most of the performance. Controlled by `truncate_dim` [FlagEmbedding/abc/inference/AbsEmbedder.py:78]().
*   **FP16 / BF16:** Half-precision (16-bit) floating-point formats used to reduce memory usage and speed up inference [FlagEmbedding/abc/inference/AbsEmbedder.py:90-95]().
*   **Qrels:** "Query Relevance" files, a standard format in Information Retrieval for mapping queries to their relevant document IDs.
*   **JSONL:** JSON Lines format, the primary data format for training and evaluation in the toolkit [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:40-52]().

**Sources:** [FlagEmbedding/abc/inference/AbsEmbedder.py:78-95](), [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:40-52](), [FlagEmbedding/abc/evaluation/arguments.py:21-23]()