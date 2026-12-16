# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/notebooks/distributed.md](docs/notebooks/distributed.md)
- [docs/src/_index.rst.unused](docs/src/_index.rst.unused)
- [docs/src/apiref.rst](docs/src/apiref.rst)
- [docs/src/conf.py](docs/src/conf.py)
- [docs/src/distributed.rst](docs/src/distributed.rst)
- [docs/src/gallery/core/run_corpora_and_vector_spaces.py](docs/src/gallery/core/run_corpora_and_vector_spaces.py)
- [docs/src/intro.rst](docs/src/intro.rst)
- [gensim/__init__.py](gensim/__init__.py)
- [gensim/matutils.py](gensim/matutils.py)
- [gensim/models/__init__.py](gensim/models/__init__.py)
- [gensim/models/hdpmodel.py](gensim/models/hdpmodel.py)
- [gensim/models/ldamodel.py](gensim/models/ldamodel.py)
- [gensim/models/lsimodel.py](gensim/models/lsimodel.py)
- [gensim/models/rpmodel.py](gensim/models/rpmodel.py)
- [gensim/nosy.py](gensim/nosy.py)
- [gensim/test/test_matutils.py](gensim/test/test_matutils.py)
- [gensim/utils.py](gensim/utils.py)
- [setup.py](setup.py)

</details>



Gensim is a Python library for topic modeling, document indexing, and similarity retrieval with large text corpora. It is designed to extract semantic meaning from documents through unsupervised machine learning algorithms.

## Purpose and Scope

Gensim enables developers and researchers to:

1.  **Vector Space Modeling**: Convert raw text documents into vector representations [README.md:17-20]().
2.  **Latent Semantic Analysis**: Discover hidden thematic structures in document collections using algorithms like LDA, LSI, and HDP [setup.py:189-192]().
3.  **Similarity Retrieval**: Compare documents for semantic similarity using efficient indexing [README.md:17-18]().
4.  **Large-Scale Processing**: Handle datasets larger than RAM through a streaming, memory-independent design [README.md:29-30]().

The target audience includes the Natural Language Processing (NLP) and Information Retrieval (IR) communities [README.md:18-20]().

Sources: [README.md:17-30](), [setup.py:177-192]()

## Core Architecture

Gensim's architecture is built on a transformation pipeline that converts raw text into increasingly abstract vector spaces.

### Data Flow Pipeline

The following diagram bridges the "Natural Language Space" (raw text) to the "Code Entity Space" (classes and functions), illustrating how data flows through the system:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Raw Text Documents"]
    end
    
    subgraph "Preprocessing & Vectorization"
        B["utils.tokenize"]
        C["corpora.dictionary.Dictionary"]
        D["Dictionary.doc2bow"]
    end
    
    subgraph "Transformation & Modeling"
        E["models.tfidfmodel.TfidfModel"]
        F["models.ldamodel.LdaModel"]
        G["models.word2vec.Word2Vec"]
    end
    
    subgraph "Application Space"
        H["similarities.docsim.MatrixSimilarity"]
        I["Semantic Search"]
    end
    
    A --> B
    B --> C
    C --> D
    D -- "Bag-of-Words" --> E
    D -- "Online Learning" --> F
    A -- "Sentence Streaming" --> G
    
    E --> H
    F --> H
    G --> H
    H --> I
```

Sources: [gensim/utils.py:226-235](), [gensim/models/ldamodel.py:39-47](), [gensim/models/__init__.py:7-26]()

## Design Philosophy

### Memory Independence
One of Gensim's core design goals is to be memory-independent with respect to corpus size [README.md:29-30](). It achieves this by utilizing Python's built-in generators and iterators to stream data from disk, rather than loading entire datasets into RAM [README.md:92-95]().

### Performance Optimization
While the top-level API is pure Python, Gensim executes highly optimized C, C++, and Fortran code under the hood [README.md:87-89](). It relies heavily on:
*   **NumPy/SciPy**: For large matrix operations [README.md:52-53]().
*   **BLAS/LAPACK**: For optimized linear algebra, providing performance gains of up to an order of magnitude [README.md:55-57]().
*   **Cython**: Critical paths in models like `Word2Vec`, `Doc2Vec`, and `FastText` are implemented in Cython extensions [setup.py:23-37]().

Sources: [README.md:29-30, 82-95](), [setup.py:23-37, 95-100]()

## Key Implementation Components

### Dictionary and Vector Space Models
The `Dictionary` class in `gensim.corpora.dictionary` is the primary tool for mapping between tokens (strings) and their integer IDs [gensim/models/ldamodel.py:43](). Once a dictionary is built, documents are typically converted to a Bag-of-Words (BoW) format using `doc2bow` [gensim/models/ldamodel.py:44]().

### Model Hierarchy
Gensim models follow a consistent interface, often inheriting from `interfaces.TransformationABC` or `basemodel.BaseTopicModel`.

```mermaid
classDiagram
    direction TB
    class "utils.SaveLoad" {
        +save(fname)
        +load(fname)
    }
    class "interfaces.TransformationABC" {
        <<interface>>
        +__getitem__(bow)
    }
    class "basemodel.BaseTopicModel" {
        +get_topics()
        +print_topics()
    }
    class "models.ldamodel.LdaModel" {
        +update(corpus)
        +get_document_topics(bow)
    }
    class "models.lsimodel.LsiModel" {
        +add_documents(corpus)
        +projection: Projection
    }
    class "models.word2vec.Word2Vec" {
        +train(corpus_iterable)
        +wv: KeyedVectors
    }

    "utils.SaveLoad" <|-- "interfaces.TransformationABC"
    "interfaces.TransformationABC" <|-- "basemodel.BaseTopicModel"
    "basemodel.BaseTopicModel" <|-- "models.ldamodel.LdaModel"
    "basemodel.BaseTopicModel" <|-- "models.lsimodel.LsiModel"
    "interfaces.TransformationABC" <|-- "models.word2vec.Word2Vec"
```

Sources: [gensim/models/ldamodel.py:154, 172](), [gensim/models/lsimodel.py:157, 49](), [gensim/models/__init__.py:31](), [gensim/utils.py:154]()

## Distributed Computing

Gensim provides capabilities to scale out computation for `LsiModel` and `LdaModel` across a cluster [setup.py:191-192]().

*   **Dispatcher**: Coordinates work and aggregates results (e.g., `LdaDispatcher`) [docs/src/apiref.rst:41-44]().
*   **Workers**: Perform the actual E-step or projection math (e.g., `LdaWorker`) [docs/src/apiref.rst:42-44]().
*   **State Management**: `LdaState` encapsulates sufficient statistics that are merged across nodes to achieve exact results as if computed on a single machine [gensim/models/ldamodel.py:154-158, 184-189]().

Sources: [gensim/models/ldamodel.py:154-199](), [setup.py:191-192](), [docs/src/apiref.rst:41-44]()

## Performance Layer (Cython/C++)

Gensim utilizes compiled extensions for performance-critical inner loops. These are defined in `setup.py` and linked during installation.

| Extension Module | Source File | Language | Purpose |
| :--- | :--- | :--- | :--- |
| `gensim.models.word2vec_inner` | `gensim/models/word2vec_inner.c` | C | Word2Vec training loops |
| `gensim.models.doc2vec_inner` | `gensim/models/doc2vec_inner.cpp` | C++ | Doc2Vec training loops |
| `gensim.models.fasttext_inner` | `gensim/models/fasttext_inner.c` | C | FastText n-gram handling |
| `gensim._matutils` | `gensim/_matutils.c` | C | Sparse matrix optimizations |

Sources: [setup.py:23-37](), [MANIFEST.in:6-36]()

## Navigation

This overview serves as section 1 of the documentation. For deeper exploration of specific subsystems, see:
*   **Core Components**: Transformation pipelines and architectural fit.
*   **Word Embeddings**: Deep dives into `Word2Vec`, `Doc2Vec`, and `FastText`.
*   **Topic Models**: Detailed coverage of `LDA`, `LSI`, and `HDP`.
*   **Similarity and Indexing**: Efficient retrieval and distance measures.
*   **Corpus Management**: I/O formats like `MmCorpus` and `WikiCorpus`.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/notebooks/distributed.md](docs/notebooks/distributed.md)
- [docs/src/_index.rst.unused](docs/src/_index.rst.unused)
- [docs/src/apiref.rst](docs/src/apiref.rst)
- [docs/src/conf.py](docs/src/conf.py)
- [docs/src/distributed.rst](docs/src/distributed.rst)
- [docs/src/gallery/core/run_corpora_and_vector_spaces.py](docs/src/gallery/core/run_corpora_and_vector_spaces.py)
- [docs/src/intro.rst](docs/src/intro.rst)
- [gensim/__init__.py](gensim/__init__.py)
- [gensim/matutils.py](gensim/matutils.py)
- [gensim/models/__init__.py](gensim/models/__init__.py)
- [gensim/models/hdpmodel.py](gensim/models/hdpmodel.py)
- [gensim/models/ldamodel.py](gensim/models/ldamodel.py)
- [gensim/models/lsimodel.py](gensim/models/lsimodel.py)
- [gensim/models/rpmodel.py](gensim/models/rpmodel.py)
- [gensim/nosy.py](gensim/nosy.py)
- [gensim/test/test_matutils.py](gensim/test/test_matutils.py)
- [gensim/utils.py](gensim/utils.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the main subsystems and architecture of Gensim. It explains how the core components fit together to enable efficient text processing, vector space modeling, and semantic analysis. For detailed information about specific implementations, please refer to the dedicated pages on [Word Embeddings](#2.1), [Topic Models](#2.2), [Similarity and Indexing](#2.3), [Corpus Management](#2.4), and [Dictionary and Vector Space Models](#2.5).

## Design Philosophy

Gensim's core components are built around three key principles:

1.  **Practicality** - Focus on proven algorithms that solve real industry problems.
2.  **Memory independence** - Process large corpora without loading everything into RAM simultaneously by using streaming algorithms. [README.md:29-30](), [gensim/models/ldamodel.py:27-28]()
3.  **Performance** - Optimize implementations using C, BLAS, and Cython. [README.md:52-59](), [setup.py:23-37]()

These principles influence the architecture and implementation of all core components, ensuring they are "memory-independent w.r.t. the corpus size". [README.md:29-30]()

Sources: [README.md:26-43](), [gensim/models/ldamodel.py:24-29](), [setup.py:177-193]()

## Architecture Overview

The following diagram illustrates the high-level architecture of Gensim's core components and their relationships:

```mermaid
graph TD
    subgraph "Core Foundation"
        Dict["Dictionary"]
        Corp["Corpus"]
        VSM["Vector Space Models"]
    end
    
    subgraph "Model Layer"
        TM["Topic Models<br>(LdaModel, LsiModel, HdpModel)"]
        WE["Word Embeddings<br>(Word2Vec, Doc2Vec, FastText)"]
        Trans["Transformations<br>(TfidfModel, NormModel)"]
    end
    
    subgraph "Similarity Layer"
        Sim["Similarity Interfaces<br>(MatrixSimilarity, Similarity)"]
    end
    
    subgraph "Optimization"
        Cython["Cython Implementations<br>(word2vec_inner, fasttext_inner)"]
        Dist["Distributed Computing<br>(LdaState, lsi_dispatcher)"]
    end
    
    Raw["Raw Text Documents"] --> Corp
    Corp --> Dict
    Dict --> VSM
    VSM --> TM
    VSM --> WE
    VSM --> Trans
    
    TM --> Sim
    WE --> Sim
    Trans --> Sim
    
    TM --> Dist
    WE --> Cython
```

Sources: [README.md:28-42](), [gensim/__init__.py:11-11](), [gensim/models/__init__.py:7-26]()

## Core Interfaces and Base Classes

Gensim's architecture is built around several abstract base classes defined in `gensim.interfaces` and `gensim.utils` that provide consistent APIs:

```mermaid
classDiagram
    class SaveLoad {
        <<utils.SaveLoad>>
        +save(fname)
        +load(fname)
    }
    
    class TransformationABC {
        <<interfaces.TransformationABC>>
        +__getitem__(bow)
    }
    
    class CorpusABC {
        <<interfaces.CorpusABC>>
        +__iter__()
        +__len__()
    }
    
    class SimilarityABC {
        <<interfaces.SimilarityABC>>
        +__getitem__(query)
    }
    
    SaveLoad <|-- TransformationABC
    SaveLoad <|-- CorpusABC
    SaveLoad <|-- SimilarityABC
    SaveLoad <|-- LdaState
    
    TransformationABC <|-- LdaModel
    TransformationABC <|-- TfidfModel
    TransformationABC <|-- Word2Vec
    TransformationABC <|-- VocabTransform
    
    CorpusABC <|-- TextCorpus
    CorpusABC <|-- IndexedCorpus
```

The core interfaces are:

1.  **`utils.SaveLoad`**: Base class for all persistable objects, providing serialization capabilities. [gensim/utils.py:417-417]() (implied by usage in [gensim/models/ldamodel.py:154-154]())
2.  **`interfaces.TransformationABC`**: Interface for vector transformations that implement `__getitem__` to convert vectors. [gensim/models/__init__.py:31-31]()
3.  **`interfaces.CorpusABC`**: Interface for document collections that implement `__iter__` for streaming access.
4.  **`interfaces.SimilarityABC`**: Interface for similarity queries.

Sources: [gensim/interfaces.py:1-100](), [gensim/models/__init__.py:31-65](), [gensim/models/ldamodel.py:154-154]()

## Dictionary and Vector Space Foundation

The `Dictionary` class (and `HashDictionary`) provides the foundation for all vector space operations by maintaining the mapping between tokens and their integer IDs. For details, see [Dictionary and Vector Space Models](#2.5).

Key functionality:
*   **`doc2bow`**: Converts a list of tokens into a sparse Bag-of-Words (BoW) format `(token_id, token_count)`. [gensim/models/ldamodel.py:44-44]()
*   **`filter_extremes`**: Prunes the vocabulary based on frequency.

Sources: [gensim/models/ldamodel.py:43-47](), [gensim/models/__init__.py:31-65]()

## Corpus Management

Corpus objects provide streaming access to document collections. Gensim supports various formats like `MmCorpus` (Market Matrix) and `TextCorpus`. For details, see [Corpus Management](#2.4).

Key features:
*   **Memory Efficiency**: Documents are streamed from disk, allowing processing of corpora larger than RAM. [README.md:82-95]()
*   **Interoperability**: Utilities like `matutils.corpus2csc` convert streamed corpora into sparse Scipy matrices for integration with the scientific stack. [gensim/matutils.py:85-119]()

Sources: [README.md:29-35](), [gensim/matutils.py:85-120]()

## Model Architecture

Gensim models are divided into two main categories:

### Topic Models
Algorithms like `LdaModel`, `LsiModel`, and `HdpModel` discover latent structures in text. They typically follow an "Online" learning pattern where they can be updated incrementally with new documents via the `update()` method. [gensim/models/ldamodel.py:77-81]()

For details, see [Topic Models](#2.2).

### Word Embeddings
Models like `Word2Vec`, `Doc2Vec`, and `FastText` produce dense vector representations. These models often utilize a `KeyedVectors` instance to store and manage the resulting embedding space. [gensim/models/__init__.py:15-23]()

For details, see [Word Embeddings](#2.1).

Sources: [gensim/models/ldamodel.py:7-29](), [gensim/models/lsimodel.py:8-24](), [gensim/models/hdpmodel.py:172-183]()

## Optimization and Performance

Gensim achieves high performance through a hybrid architecture of Python and compiled extensions:

```mermaid
graph TD
    subgraph "Code Entity Space"
        W2V["Word2Vec / FastText"]
        W2V_C["word2vec_inner.c<br>fasttext_inner.c"]
        MAT["matutils.py"]
        MAT_C["_matutils.c"]
        MM["MmCorpus"]
        MM_C["_mmreader.c"]
    end
    
    subgraph "Hardware / Library Space"
        NP["NumPy / SciPy"]
        BLAS["BLAS / LAPACK<br>(MKL, OpenBLAS, ATLAS)"]
    end
    
    W2V --> W2V_C
    MAT --> MAT_C
    MM --> MM_C
    
    W2V_C --> NP
    MAT_C --> NP
    NP --> BLAS
```

*   **Cython Extensions**: Performance-critical loops (e.g., training word vectors or reading Market Matrix files) are implemented in C/C++. [setup.py:23-37]()
*   **BLAS Integration**: Gensim leverages NumPy, which in turn uses high-performance BLAS libraries for matrix operations. [README.md:85-91](), [gensim/matutils.py:32-48]()
*   **Parallelism**: `LdaMulticore` and the `distributed` module allow training to scale across multiple CPU cores or a cluster of machines. [gensim/models/ldamodel.py:29-29](), [README.md:41-42]()

Sources: [setup.py:23-37](), [README.md:52-59](), [gensim/matutils.py:32-48](), [gensim/models/ldamodel.py:9-13]()

## Summary

Gensim's architecture is a pipeline that transforms raw text into semantic vectors. By strictly adhering to streaming interfaces (`CorpusABC`) and transformation protocols (`TransformationABC`), it allows developers to build complex NLP pipelines that remain efficient regardless of data size.

*   **For detail on vectorizing text**, see [Dictionary and Vector Space Models](#2.5).
*   **For detail on training embeddings**, see [Word Embeddings](#2.1).
*   **For detail on discovering topics**, see [Topic Models](#2.2).

---

# Page: Word Embeddings

# Word Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/notebooks/annoytutorial.ipynb](docs/notebooks/annoytutorial.ipynb)
- [docs/notebooks/doc2vec-IMDB.ipynb](docs/notebooks/doc2vec-IMDB.ipynb)
- [docs/notebooks/doc2vec-lee.ipynb](docs/notebooks/doc2vec-lee.ipynb)
- [docs/notebooks/index](docs/notebooks/index)
- [docs/notebooks/index.d](docs/notebooks/index.d)
- [docs/notebooks/online_w2v_tutorial.ipynb](docs/notebooks/online_w2v_tutorial.ipynb)
- [docs/notebooks/word2vec.ipynb](docs/notebooks/word2vec.ipynb)
- [gensim/_matutils.pyx](gensim/_matutils.pyx)
- [gensim/models/_fasttext_bin.py](gensim/models/_fasttext_bin.py)
- [gensim/models/doc2vec.py](gensim/models/doc2vec.py)
- [gensim/models/doc2vec_corpusfile.pyx](gensim/models/doc2vec_corpusfile.pyx)
- [gensim/models/doc2vec_inner.pxd](gensim/models/doc2vec_inner.pxd)
- [gensim/models/doc2vec_inner.pyx](gensim/models/doc2vec_inner.pyx)
- [gensim/models/fasttext.py](gensim/models/fasttext.py)
- [gensim/models/fasttext_corpusfile.pyx](gensim/models/fasttext_corpusfile.pyx)
- [gensim/models/fasttext_inner.pxd](gensim/models/fasttext_inner.pxd)
- [gensim/models/fasttext_inner.pyx](gensim/models/fasttext_inner.pyx)
- [gensim/models/keyedvectors.py](gensim/models/keyedvectors.py)
- [gensim/models/word2vec.py](gensim/models/word2vec.py)
- [gensim/models/word2vec_corpusfile.pxd](gensim/models/word2vec_corpusfile.pxd)
- [gensim/models/word2vec_corpusfile.pyx](gensim/models/word2vec_corpusfile.pyx)
- [gensim/models/word2vec_inner.pxd](gensim/models/word2vec_inner.pxd)
- [gensim/models/word2vec_inner.pyx](gensim/models/word2vec_inner.pyx)
- [gensim/test/test_data/reproduce.dat](gensim/test/test_data/reproduce.dat)
- [gensim/test/test_data/reproduce.dat.gz](gensim/test/test_data/reproduce.dat.gz)
- [gensim/test/test_doc2vec.py](gensim/test/test_doc2vec.py)
- [gensim/test/test_fasttext.py](gensim/test/test_fasttext.py)
- [gensim/test/test_keyedvectors.py](gensim/test/test_keyedvectors.py)
- [gensim/test/test_word2vec.py](gensim/test/test_word2vec.py)

</details>



## Purpose and Scope

This document explains word embedding models in Gensim, which transform words into dense vector representations that capture semantic relationships. Word embeddings are foundational for many NLP tasks, enabling operations like finding similar words, measuring word similarities, and solving word analogies.

The page covers the three main embedding models in Gensim:
- **Word2Vec** - Classic algorithm for learning word vectors via SG and CBOW. [gensim/models/word2vec.py:15-18]()
- **Doc2Vec** - Extension for learning paragraph and document-level embeddings. [gensim/models/doc2vec.py:12-14]()
- **FastText** - Enhancement that incorporates subword information to handle out-of-vocabulary words. [gensim/models/fasttext.py:11-15]()

## Core Architecture

Gensim's word embedding models share a common architectural foundation. All models store their trained vectors in a `KeyedVectors` instance, which can be persisted independently of the full model state. [gensim/models/word2vec.py:63-72]()

### System-to-Code Entity Mapping

The following diagram bridges the conceptual embedding models to their specific class implementations and internal vector storage.

```mermaid
classDiagram
    class Word2Vec {
        +wv KeyedVectors
        +syn1 ndarray
        +syn1neg ndarray
        +build_vocab()
        +train()
    }
    
    class Doc2Vec {
        +dv KeyedVectors
        +infer_vector()
        +train_document_dm()
        +train_document_dbow()
    }
    
    class FastText {
        +wv FastTextKeyedVectors
        +min_n int
        +max_n int
        +bucket int
    }
    
    class KeyedVectors {
        +vectors ndarray
        +key_to_index dict
        +index_to_key list
        +most_similar()
        +similarity()
    }

    class FastTextKeyedVectors {
        +vectors_ngrams ndarray
        +vectors_vocab ndarray
    }
    
    Word2Vec <|-- Doc2Vec : [gensim/models/doc2vec.py:158]()
    Word2Vec <|-- FastText : [gensim/models/fasttext.py:442]()
    Word2Vec *-- KeyedVectors : "contains as .wv"
    Doc2Vec *-- KeyedVectors : "contains as .dv"
    FastText *-- FastTextKeyedVectors : "contains as .wv"
    KeyedVectors <|-- FastTextKeyedVectors : [gensim/models/fasttext.py:1086]()
```
Sources: [gensim/models/word2vec.py:158-180](), [gensim/models/doc2vec.py:158-163](), [gensim/models/fasttext.py:442-450](), [gensim/models/keyedvectors.py:211-220]()

## Word2Vec Implementation

Word2Vec implements two training architectures: **Skip-gram (SG)** and **Continuous Bag of Words (CBOW)**. [gensim/models/word2vec.py:15-16](). Training is accelerated using a Cython layer that interfaces with BLAS routines for dot products and vector additions. [gensim/models/word2vec_inner.pyx:29-34]()

### Performance Layer: Cython & BLAS
The training logic is offloaded to `word2vec_inner.pyx` to achieve a ~70x speedup over pure NumPy. [gensim/models/doc2vec.py:26-27]()

```mermaid
graph TD
    subgraph "Python API (word2vec.py)"
        W2V["Word2Vec.train()"] --> Batch["_train_epoch()"]
    end
    
    subgraph "Cython Layer (word2vec_inner.pyx)"
        Batch --> SG_HS["w2v_fast_sentence_sg_hs"]
        Batch --> SG_NEG["w2v_fast_sentence_sg_neg"]
        Batch --> CBOW_HS["w2v_fast_sentence_cbow_hs"]
        Batch --> CBOW_NEG["w2v_fast_sentence_cbow_neg"]
    end

    subgraph "BLAS (Low-level C/Fortran)"
        SG_HS --> SDOT["sdot (dot product)"]
        SG_HS --> SAXPY["saxpy (vector addition)"]
    end
```
Sources: [gensim/models/word2vec_inner.pyx:70-135](), [gensim/models/word2vec_inner.pyx:155-210](), [gensim/models/word2vec_inner.pyx:29-34]()

### Training Variants
| Variant | Parameter | Description |
| :--- | :--- | :--- |
| **Skip-gram** | `sg=1` | Predicts context words given a target word. [gensim/models/word2vec.py:15-18]() |
| **CBOW** | `sg=0` | Predicts a target word given context words. [gensim/models/word2vec.py:15-18]() |
| **Hierarchical Softmax** | `hs=1` | Uses a binary Huffman tree to optimize the output layer. [gensim/models/word2vec_inner.pyx:70-74]() |
| **Negative Sampling** | `negative > 0` | Samples noise words to simplify the objective function. [gensim/models/word2vec_inner.pyx:155-160]() |

## Doc2Vec: Paragraph Embeddings

Doc2Vec extends the Word2Vec architecture by introducing a "Document Vector" that is trained alongside word vectors. [gensim/models/doc2vec.py:12-14]()

### Training Models
1.  **Distributed Memory (PV-DM)**: Similar to CBOW, but includes the document tag in the context window. [gensim/models/doc2vec_inner.pyx:106-115]()
2.  **Distributed Bag of Words (PV-DBOW)**: Similar to Skip-gram, but predicts words from the document tag alone. [gensim/models/doc2vec_inner.pyx:38-42]()

### Inference
New documents can have their vectors computed without retraining the entire model using `infer_vector()`. [gensim/models/doc2vec.py:58-59]()

Sources: [gensim/models/doc2vec.py:159-165](), [gensim/models/doc2vec_inner.pyx:38-62](), [gensim/models/doc2vec_inner.pyx:106-127]()

## FastText: Subword Information

FastText represents each word as a bag of character n-grams. The vector for a word is the sum of its character n-gram vectors. [gensim/models/fasttext.py:11-12]()

### N-gram Hashing
To handle the massive number of possible n-grams, FastText uses a hashing trick to map n-grams into a fixed-size `bucket`. [gensim/models/fasttext.py:273-279]()

- **Parameters**: `min_n` and `max_n` control the n-gram lengths. [gensim/models/fasttext.py:274-275]()
- **Hashing**: The function `ft_hash_bytes` in `fasttext_inner.pyx` computes the bucket index for subwords. [gensim/test/test_fasttext.py:28-29]()

Sources: [gensim/models/fasttext.py:273-285](), [gensim/models/fasttext.py:1086-1100](), [gensim/test/test_fasttext.py:69-80]()

## KeyedVectors Interface

The `KeyedVectors` class is the primary interface for interacting with trained embeddings. It provides a memory-efficient way to perform similarity queries without keeping the full neural network weights in RAM. [gensim/models/keyedvectors.py:35-37]()

### Core Methods
- `most_similar(positive, negative, topn)`: Performs vector arithmetic (e.g., King - Man + Woman). [gensim/models/keyedvectors.py:104-107]()
- `similarity(w1, w2)`: Computes the cosine similarity between two keys. [gensim/models/keyedvectors.py:118-120]()
- `wmdistance(s1, s2)`: Computes the Word Mover's Distance between two sets of words. [gensim/models/keyedvectors.py:130-132]()

### Memory Mapping
`KeyedVectors` supports `mmap` for lightning-fast loading and sharing vectors across processes. [gensim/models/word2vec.py:74-89]()

Sources: [gensim/models/keyedvectors.py:8-25](), [gensim/models/keyedvectors.py:72-83](), [gensim/models/keyedvectors.py:104-132]()

## Performance and Cython

Gensim uses a "Performance Layer" consisting of Cython extensions and BLAS integration to ensure high-speed training.

| Component | File | Role |
| :--- | :--- | :--- |
| **Word2Vec Inner** | `word2vec_inner.pyx` | Optimized loops for SG and CBOW. [gensim/models/word2vec_inner.pyx:12]() |
| **Doc2Vec Inner** | `doc2vec_inner.pyx` | Optimized loops for PV-DM and PV-DBOW. [gensim/models/doc2vec_inner.pyx:12]() |
| **FastText Inner** | `fasttext_inner.pyx` | N-gram extraction and hashing logic. [gensim/test/test_fasttext.py:28]() |
| **CorpusFile** | `word2vec_corpusfile.pyx` | High-performance I/O for reading directly from disk. [gensim/models/doc2vec.py:85-90]() |

Sources: [gensim/models/word2vec_inner.pyx:1-12](), [gensim/models/doc2vec_inner.pyx:1-12](), [gensim/models/doc2vec.py:79-90]()

---

# Page: Topic Models

# Topic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/Dynamic Topic Model.png](docs/notebooks/Dynamic Topic Model.png)
- [docs/notebooks/Monkey Brains.png](docs/notebooks/Monkey Brains.png)
- [docs/notebooks/atmodel_prediction_tutorial.ipynb](docs/notebooks/atmodel_prediction_tutorial.ipynb)
- [docs/notebooks/ldaseqmodel.ipynb](docs/notebooks/ldaseqmodel.ipynb)
- [docs/notebooks/nmf_tutorial.ipynb](docs/notebooks/nmf_tutorial.ipynb)
- [docs/notebooks/topic_methods.ipynb](docs/notebooks/topic_methods.ipynb)
- [docs/src/models/atmodel.rst](docs/src/models/atmodel.rst)
- [docs/src/models/ldamulticore.rst](docs/src/models/ldamulticore.rst)
- [gensim/matutils.py](gensim/matutils.py)
- [gensim/models/atmodel.py](gensim/models/atmodel.py)
- [gensim/models/callbacks.py](gensim/models/callbacks.py)
- [gensim/models/ensemblelda.py](gensim/models/ensemblelda.py)
- [gensim/models/hdpmodel.py](gensim/models/hdpmodel.py)
- [gensim/models/ldamodel.py](gensim/models/ldamodel.py)
- [gensim/models/ldamulticore.py](gensim/models/ldamulticore.py)
- [gensim/models/ldaseqmodel.py](gensim/models/ldaseqmodel.py)
- [gensim/models/logentropy_model.py](gensim/models/logentropy_model.py)
- [gensim/models/lsimodel.py](gensim/models/lsimodel.py)
- [gensim/models/nmf.py](gensim/models/nmf.py)
- [gensim/models/nmf_pgd.pyx](gensim/models/nmf_pgd.pyx)
- [gensim/test/test_atmodel.py](gensim/test/test_atmodel.py)
- [gensim/test/test_data/DTM/sstats_test.txt](gensim/test/test_data/DTM/sstats_test.txt)
- [gensim/test/test_data/nmf_model](gensim/test/test_data/nmf_model)
- [gensim/test/test_hdpmodel.py](gensim/test/test_hdpmodel.py)
- [gensim/test/test_ldamodel.py](gensim/test/test_ldamodel.py)
- [gensim/test/test_ldaseqmodel.py](gensim/test/test_ldaseqmodel.py)
- [gensim/test/test_logentropy_model.py](gensim/test/test_logentropy_model.py)
- [gensim/test/test_lsimodel.py](gensim/test/test_lsimodel.py)
- [gensim/test/test_matutils.py](gensim/test/test_matutils.py)
- [gensim/test/test_nmf.py](gensim/test/test_nmf.py)
- [gensim/test/test_rpmodel.py](gensim/test/test_rpmodel.py)
- [gensim/utils.py](gensim/utils.py)
- [setup.cfg](setup.cfg)

</details>



This page covers Gensim's implementations of probabilistic and deterministic topic models—algorithms that discover abstract themes (topics) within a collection of documents. Gensim provides several state-of-the-art topic modeling approaches with a focus on efficiency, streaming, and scalability to large corpora.

## Overview of Topic Models

Topic modeling algorithms discover latent semantic structures within text collections by identifying groups of words that frequently co-occur. Gensim's design philosophy emphasizes memory independence, allowing models to process corpora larger than RAM using a streaming pipeline.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A1["Raw Text Docs"]
        A2["Semantic Themes"]
        A3["Term Clusters"]
    end

    subgraph "Code Entity Space"
        B1["gensim.corpora.dictionary.Dictionary"]
        B2["gensim.models.basemodel.BaseTopicModel"]
        B3["gensim.models.ldamodel.LdaState"]
        B4["gensim.matutils.corpus2csc"]
    end

    A1 -.->|"doc2bow"| B1
    B1 -->|"trains"| B2
    B2 -->|"maintains"| B3
    B4 -->|"matrix ops"| B2
```

Sources:
- [gensim/models/ldamodel.py:7-30]()
- [gensim/models/lsimodel.py:8-25]()
- [gensim/matutils.py:85-119]()

## Model Architecture

All topic models in Gensim inherit from a consistent interface hierarchy, ensuring they can be used interchangeably in transformation pipelines.

```mermaid
classDiagram
    class SaveLoad {
        +save(fname)
        +load(fname)
    }
    
    class TransformationABC {
        <<interface>>
        +__getitem__(bow)
    }
    
    class BaseTopicModel {
        +show_topics()
        +get_topics()
    }
    
    SaveLoad <|-- TransformationABC
    TransformationABC <|-- BaseTopicModel
    
    BaseTopicModel <|-- LdaModel
    BaseTopicModel <|-- LsiModel
    BaseTopicModel <|-- HdpModel
    BaseTopicModel <|-- Nmf
    
    LdaModel <|-- LdaMulticore
    LdaModel <|-- AuthorTopicModel
    
    class LdaModel {
        +update(corpus)
        +inference(chunk)
        +sync_state()
    }
    
    class LsiModel {
        +add_documents(corpus)
        +projection: Projection
    }
```

Sources:
- [gensim/models/ldamodel.py:316-320]()
- [gensim/models/lsimodel.py:332-340]()
- [gensim/models/hdpmodel.py:172-180]()
- [gensim/models/nmf.py:123-128]()

## LDA (Latent Dirichlet Allocation)

LDA represents documents as mixtures of topics and topics as distributions over words. Gensim implements **Online LDA**, based on Online Variational Bayes (VB) inference [gensim/models/ldamodel.py:15-22]().

### Online Learning Pipeline
The `LdaModel` maintains an `LdaState` object which encapsulates sufficient statistics (`sstats`) and hyper-parameters like `alpha` (document-topic prior) and `eta` (topic-word prior) [gensim/models/ldamodel.py:154-177]().

- **E-Step**: `inference()` calculates the variational document-topic distribution ($\gamma$) for a batch of documents [gensim/models/ldamodel.py:532-550]().
- **M-Step**: `update()` uses the sufficient statistics from the E-step to update the model's topic-word distributions [gensim/models/ldamodel.py:825-840]().

### Hyper-parameter Optimization
Gensim can automatically learn asymmetric priors from the data if `alpha='auto'` or `eta='auto'` is specified. This is implemented via Newton's method in `update_dir_prior()` [gensim/models/ldamodel.py:114-151]().

### Multicore LDA
`LdaMulticore` parallelizes the E-step (inference) across multiple CPU workers using the `multiprocessing` module [gensim/models/ldamulticore.py:8-13](). It uses a `Pool` of workers to process document chunks and a `Queue` to return updated sufficient statistics to the master process [gensim/models/ldamulticore.py:91-99]().

Sources:
- [gensim/models/ldamodel.py:154-200]()
- [gensim/models/ldamulticore.py:104-150]()
- [gensim/test/test_ldamodel.py:89-110]()

## LSI (Latent Semantic Indexing)

LSI (or LSA) uses Truncated Singular Value Decomposition (SVD). Gensim's implementation is unique because it allows for **incremental, online SVD** [gensim/models/lsimodel.py:11-13]().

### The Projection Object
The `Projection` class handles the core linear algebra. It stores:
- `u`: The left singular vectors (term-topic matrix) [gensim/models/lsimodel.py:214-215]().
- `s`: The singular values [gensim/models/lsimodel.py:216-217]().

Incremental updates are achieved by merging new document chunks into the existing projection using `Projection.merge()` [gensim/models/lsimodel.py:236-250]().

Sources:
- [gensim/models/lsimodel.py:157-197]()
- [gensim/models/lsimodel.py:236-271]()

## HDP (Hierarchical Dirichlet Process)

HDP is a non-parametric model that infers the number of topics from the data [gensim/models/hdpmodel.py:175-178](). It uses a **Stick-Breaking Construction** to model the infinite topic space [gensim/models/hdpmodel.py:185-190]().

- **Inference**: `lda_e_step()` performs variational inference on single documents [gensim/models/hdpmodel.py:97-118]().
- **State Management**: `SuffStats` stores the sufficient statistics for the current chunk, including `m_var_sticks_ss` and `m_var_beta_ss` [gensim/models/hdpmodel.py:143-165]().

Sources:
- [gensim/models/hdpmodel.py:72-94]()
- [gensim/models/hdpmodel.py:172-200]()

## NMF (Non-Negative Matrix Factorization)

Gensim provides an online implementation of NMF using coordinate gradient descent [gensim/models/nmf.py:1-5]().

### Algorithm Data Flow
1. **Infer `h`**: Coordinate gradient descent finds the topic-document matrix `h` that minimizes $\|v - Wh\|_2$ [gensim/models/nmf.py:22-25]().
2. **Update `A` and `B`**: Accumulate information from batches where $A = h \cdot h^T$ and $B = v \cdot h^T$ [gensim/models/nmf.py:27-29]().
3. **Update `W`**: Update the word-topic matrix `W` using gradient descent [gensim/models/nmf.py:31-32]().

Sources:
- [gensim/models/nmf.py:7-33]()
- [gensim/models/nmf.py:123-146]()

## Specialized Models

### Dynamic Topic Models (LdaSeqModel)
`LdaSeqModel` (DTM) tracks how topics evolve over time slices [gensim/models/ldaseqmodel.py:7-11]().
- **Time Slices**: The `time_slice` parameter defines document counts per interval [gensim/models/ldaseqmodel.py:84-87]().
- **Topic Chains**: Uses `Sslm` (State Space Language Model) to model the Gaussian evolution of topic-word distributions over time [gensim/models/ldaseqmodel.py:155-160]().

### Author-Topic Model
`AuthorTopicModel` correlates authorship information with topics [gensim/models/atmodel.py:22-24]().
- **Data Structure**: Requires `author2doc` or `doc2author` mappings [gensim/models/atmodel.py:179-183]().
- **Inference**: Overwrites `LdaModel.do_estep()` to incorporate author-topic priors [gensim/models/atmodel.py:58-61]().

Sources:
- [gensim/models/ldaseqmodel.py:69-124]()
- [gensim/models/atmodel.py:161-195]()

## Math Helper Utilities

The `matutils` module provides high-performance routines for topic model operations.

| Function | Purpose | File Pointer |
| :--- | :--- | :--- |
| `corpus2csc` | Converts streamed BoW to sparse CSC matrix | [gensim/matutils.py:85-119]() |
| `dirichlet_expectation` | Computes $E[\log(\theta)]$ for Dirichlet $\theta$ | [gensim/matutils.py:22]() |
| `blas` | Fetches optimized BLAS routines | [gensim/matutils.py:32-48]() |
| `argsort` | Efficiently finds top-N indices | [gensim/matutils.py:51-83]() |

Sources:
- [gensim/matutils.py:1-120]()

---

# Page: Similarity and Indexing

# Similarity and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/soft_cosine_tutorial.ipynb](docs/notebooks/soft_cosine_tutorial.ipynb)
- [docs/src/auto_examples/core/run_similarity_queries.ipynb](docs/src/auto_examples/core/run_similarity_queries.ipynb)
- [docs/src/auto_examples/core/run_similarity_queries.py](docs/src/auto_examples/core/run_similarity_queries.py)
- [docs/src/auto_examples/core/run_similarity_queries.py.md5](docs/src/auto_examples/core/run_similarity_queries.py.md5)
- [docs/src/auto_examples/core/run_similarity_queries.rst](docs/src/auto_examples/core/run_similarity_queries.rst)
- [docs/src/gallery/core/run_similarity_queries.py](docs/src/gallery/core/run_similarity_queries.py)
- [docs/src/gallery/other/README.txt](docs/src/gallery/other/README.txt)
- [docs/src/gallery/tutorials/run_wmd.py](docs/src/gallery/tutorials/run_wmd.py)
- [docs/src/gallery/tutorials/run_word2vec.py](docs/src/gallery/tutorials/run_word2vec.py)
- [docs/src/similarities/fastss.rst](docs/src/similarities/fastss.rst)
- [docs/src/similarities/levenshtein.rst](docs/src/similarities/levenshtein.rst)
- [gensim/interfaces.py](gensim/interfaces.py)
- [gensim/similarities/__init__.py](gensim/similarities/__init__.py)
- [gensim/similarities/annoy.py](gensim/similarities/annoy.py)
- [gensim/similarities/docsim.py](gensim/similarities/docsim.py)
- [gensim/similarities/fastss.pyx](gensim/similarities/fastss.pyx)
- [gensim/similarities/levenshtein.py](gensim/similarities/levenshtein.py)
- [gensim/similarities/nmslib.py](gensim/similarities/nmslib.py)
- [gensim/similarities/termsim.py](gensim/similarities/termsim.py)
- [gensim/test/test_similarities.py](gensim/test/test_similarities.py)

</details>



This page documents Gensim's similarity and indexing subsystem, which provides functionality for computing similarities between documents in the vector space model and efficiently retrieving similar documents. For document preparation and corpus management, see [Corpus Management](#2.4). For information about the underlying vector space models, see [Dictionary and Vector Space Models](#2.5).

## Overview

Gensim provides several similarity index implementations that allow efficient computation of how similar documents are to each other or to a query. These indices support different use cases, from full in-memory processing to disk-based sharded indices for large document collections.

```mermaid
flowchart TB
    subgraph "Indexing and Similarity Retrieval"
        direction TB
        DocVectors["Document Vectors"] --> |"build index"| SimilarityIndex
        SimilarityIndex --> |"query"| QueryResults["Similarity Scores"]
    end

    subgraph "Types of Similarity Indices"
        direction TB
        MatrixSim["MatrixSimilarity<br/>(dense vectors)"]
        SparseSim["SparseMatrixSimilarity<br/>(sparse vectors)"]
        SoftCosine["SoftCosineSimilarity<br/>(term relationships)"]
        ShardedSim["Similarity<br/>(disk-based sharding)"]
        LevenshteinSim["LevenshteinSimilarity<br/>(string fuzzy matching)"]
        WMDSim["WmdSimilarity<br/>(Word Mover's Distance)"]
    end

    SimilarityIndex --> MatrixSim
    SimilarityIndex --> SparseSim  
    SimilarityIndex --> SoftCosine
    SimilarityIndex --> ShardedSim
    SimilarityIndex --> LevenshteinSim
    SimilarityIndex --> WMDSim
```

Sources: [gensim/similarities/docsim.py:7-71](), [gensim/similarities/__init__.py:1-17]()

## Core Similarity Classes

Gensim implements the following similarity index classes, all inheriting from the abstract `SimilarityABC` interface defined in `gensim.interfaces`:

```mermaid
classDiagram
    direction TB
    
    class SimilarityABC {
        <<interface>>
        +__getitem__(query)
    }
    
    class MatrixSimilarity {
        +index: numpy.ndarray
        +__init__(corpus, num_features)
        +get_similarities(query)
    }
    
    class SparseMatrixSimilarity {
        +index: scipy.sparse.matrix
        +__init__(corpus, num_features)
        +get_similarities(query)
    }
    
    class Similarity {
        +shards: list
        +__init__(output_prefix, corpus, num_features)
        +add_documents(corpus)
        +close_shard()
    }
    
    class SoftCosineSimilarity {
        +index
        +similarity_matrix
        +__init__(corpus, similarity_matrix)
    }

    class WmdSimilarity {
        +corpus
        +w2v_model
        +__init__(corpus, w2v_model)
    }
    
    SimilarityABC <|-- MatrixSimilarity
    SimilarityABC <|-- SparseMatrixSimilarity
    SimilarityABC <|-- Similarity
    SimilarityABC <|-- SoftCosineSimilarity
    SimilarityABC <|-- WmdSimilarity
```

Sources: [gensim/similarities/docsim.py:84-213](), [gensim/similarities/docsim.py:260-612](), [gensim/similarities/docsim.py:761-880](), [gensim/similarities/docsim.py:883-1000](), [gensim/interfaces.py:214-239]()

### MatrixSimilarity

`MatrixSimilarity` stores the entire corpus as a dense matrix in memory [gensim/similarities/docsim.py:761-780](). It is suitable for smaller corpora where vector representations are dense (e.g., after LSI transformation) [docs/src/gallery/core/run_similarity_queries.py:113-116]().

It offers the fastest retrieval for dense vectors but is memory-intensive. Use this when your corpus fits in RAM and you need the highest possible retrieval speed [docs/src/gallery/core/run_similarity_queries.py:117-121]().

### SparseMatrixSimilarity

`SparseMatrixSimilarity` is optimized for sparse vectors, such as raw bag-of-words or TF-IDF representations [gensim/similarities/docsim.py:761-780](). It stores the corpus as a sparse matrix in memory, balancing memory efficiency with retrieval speed for high-dimensional sparse data.

### Similarity (Sharded)

The `Similarity` class is a scalable implementation that shards the index across multiple files on disk [gensim/similarities/docsim.py:19-25](). This allows it to handle corpora much larger than available RAM.

Key features:
- **Sharding**: Splits the index into smaller disk-based sub-indexes called `Shard` objects [gensim/similarities/docsim.py:95-101]().
- **Dynamic Updates**: Supports adding new documents to the index via `add_documents()` [gensim/similarities/docsim.py:367-375]().
- **Memory Efficiency**: Shards are memory-mapped (`mmap`) on request during queries [gensim/similarities/docsim.py:162-165]().

Sources: [gensim/similarities/docsim.py:260-612]()

### SoftCosineSimilarity and WMD

Gensim provides advanced similarity measures that account for semantic relationships between words:

1.  **SoftCosineSimilarity**: Computes similarity using the Soft Cosine Measure (SCM), which uses a `SparseTermSimilarityMatrix` to account for word-level similarities [gensim/similarities/docsim.py:883-910]().
2.  **WmdSimilarity**: Implements Word Mover's Distance (WMD), a measure of the "distance" between two documents as the minimum cost to transform one document's word embeddings into the other's [gensim/similarities/docsim.py:12](). Note that this requires the `POT` library [gensim/test/test_similarities.py:40-45]().

Sources: [docs/notebooks/soft_cosine_tutorial.ipynb:7-25]()

## Similarity Index Query Flow

The query flow demonstrates how a document or batch of documents is compared against the index.

```mermaid
sequenceDiagram
    participant User
    participant SimilarityIndex as "Similarity Index"
    participant Corpus as "Document Vectors"
    
    User->>SimilarityIndex: Create index with corpus
    SimilarityIndex->>Corpus: Process document vectors
    SimilarityIndex-->>User: Index ready
    
    User->>SimilarityIndex: Query with document vector [__getitem__]
    alt Full similarity vector
        SimilarityIndex->>SimilarityIndex: Compare query to all documents
        SimilarityIndex-->>User: Return all similarity scores
    else Top-N results (num_best set)
        SimilarityIndex->>SimilarityIndex: Find top N similar documents [_nlargest]
        SimilarityIndex-->>User: Return top N results
    end
    
    alt Batch query
        User->>SimilarityIndex: Query with multiple documents (corpus)
        SimilarityIndex->>SimilarityIndex: Process in chunks
        SimilarityIndex-->>User: Return batch results
    end
```

Sources: [gensim/similarities/docsim.py:35-57](), [gensim/similarities/docsim.py:504-582](), [gensim/similarities/docsim.py:37]()

## Term Similarity Components

The `SoftCosineSimilarity` measure relies on a hierarchy of term similarity classes:

```mermaid
classDiagram
    direction TB
    
    class TermSimilarityIndex {
        <<interface>>
        +most_similar(term, topn)
    }
    
    class WordEmbeddingSimilarityIndex {
        +keyedvectors
        +most_similar(term, topn)
    }
    
    class UniformTermSimilarityIndex {
        +dictionary
        +term_similarity
        +most_similar(term, topn)
    }
    
    class LevenshteinSimilarityIndex {
        +dictionary
        +max_distance
        +most_similar(term, topn)
    }
    
    class SparseTermSimilarityMatrix {
        +matrix: scipy.sparse.csc_matrix
        +inner_product(X, Y)
    }
    
    TermSimilarityIndex <|-- WordEmbeddingSimilarityIndex
    TermSimilarityIndex <|-- UniformTermSimilarityIndex
    TermSimilarityIndex <|-- LevenshteinSimilarityIndex
    
    SparseTermSimilarityMatrix --> TermSimilarityIndex: uses
```

Sources: [gensim/similarities/termsim.py:31-64](), [gensim/similarities/termsim.py:100-163](), [gensim/similarities/termsim.py:423-629](), [gensim/similarities/levenshtein.py:24-105]()

### LevenshteinSimilarityIndex and FastSS

Gensim includes a Cython-optimized implementation of the FastSS algorithm for fast fuzzy string matching based on Levenshtein distance [gensim/similarities/fastss.pyx:11-15]().

- **`FastSS`**: The core class that builds a dictionary of word variants (deletions) for $O(1)$ or $O(k)$ candidate lookup [gensim/similarities/fastss.pyx:142-167]().
- **`editdist`**: A Cython-optimized function `ceditdist` that calculates the Levenshtein distance between two strings with an optional `max_dist` early-exit optimization [gensim/similarities/fastss.pyx:21-82]().
- **`LevenshteinSimilarityIndex`**: Integrates `FastSS` into the Gensim term similarity framework, allowing Soft Cosine Measure to account for spelling variations [gensim/similarities/levenshtein.py:24-71]().

Sources: [gensim/similarities/levenshtein.py:73-105](), [gensim/similarities/fastss.pyx:188-211]()

## Approximate Nearest Neighbor (ANN) Integrations

For extremely large vector spaces where exact brute-force search is too slow, Gensim provides wrappers for specialized ANN libraries:

### Annoy Integration
`AnnoyIndexer` integrates Spotify's Annoy library [gensim/similarities/annoy.py:8-10](). It builds a forest of random projection trees to enable sub-linear time retrieval.
- **`_build_from_model`**: Extracts vectors from a Gensim model (Word2Vec, Doc2Vec, etc.) and populates the Annoy index [gensim/similarities/annoy.py:154-168]().
- **`most_similar`**: Performs the approximate search and converts angular distance back to cosine similarity [gensim/similarities/annoy.py:169-188]().

### NMSLIB Integration
`NmslibIndexer` integrates the Non-Metric Space Library (NMSLIB) [gensim/similarities/nmslib.py:8-11](). NMSLIB often provides better accuracy-performance trade-offs than Annoy through graph-based search (HNSW) [gensim/similarities/nmslib.py:72-76]().
- **`index_params`**: Allows fine-grained control over the HNSW graph construction (e.g., `M`, `efConstruction`) [gensim/similarities/nmslib.py:110-117]().

Sources: [gensim/similarities/annoy.py:38-46](), [gensim/similarities/nmslib.py:97-125]()

## Performance Considerations

| Component | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Batch Querying** | Uses `matutils.product_sparse_vector` for efficient sparse matrix multiplication. | [gensim/similarities/docsim.py:53-56]() |
| **Memory Mapping** | Shards in `Similarity` are loaded with `mmap='r'` to avoid RAM pressure. | [gensim/similarities/docsim.py:164-165]() |
| **Cython Layer** | `fastss.pyx` uses C-level unicode access (`PyUnicode_READ`) for distance calculations. | [gensim/similarities/fastss.pyx:50-77]() |
| **Parallelism** | `Similarity` can parallelize shard queries if `PARALLEL_SHARDS` is enabled. | [gensim/similarities/docsim.py:86-93]() |

Sources: [gensim/similarities/docsim.py:19-25](), [gensim/similarities/fastss.pyx:26-45]()

---

# Page: Corpus Management

# Corpus Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/Corpora_and_Vector_Spaces.ipynb](docs/notebooks/Corpora_and_Vector_Spaces.ipynb)
- [docs/notebooks/Similarity_Queries.ipynb](docs/notebooks/Similarity_Queries.ipynb)
- [docs/notebooks/Topics_and_Transformations.ipynb](docs/notebooks/Topics_and_Transformations.ipynb)
- [docs/notebooks/distance_metrics.ipynb](docs/notebooks/distance_metrics.ipynb)
- [docs/notebooks/gensim Quick Start.ipynb](docs/notebooks/gensim Quick Start.ipynb)
- [docs/notebooks/gensim_news_classification.ipynb](docs/notebooks/gensim_news_classification.ipynb)
- [docs/notebooks/lda_training_tips.ipynb](docs/notebooks/lda_training_tips.ipynb)
- [docs/src/scripts/segment_wiki.rst](docs/src/scripts/segment_wiki.rst)
- [gensim Quick Start.ipynb](gensim Quick Start.ipynb)
- [gensim/corpora/__init__.py](gensim/corpora/__init__.py)
- [gensim/corpora/_mmreader.pyx](gensim/corpora/_mmreader.pyx)
- [gensim/corpora/bleicorpus.py](gensim/corpora/bleicorpus.py)
- [gensim/corpora/csvcorpus.py](gensim/corpora/csvcorpus.py)
- [gensim/corpora/indexedcorpus.py](gensim/corpora/indexedcorpus.py)
- [gensim/corpora/lowcorpus.py](gensim/corpora/lowcorpus.py)
- [gensim/corpora/malletcorpus.py](gensim/corpora/malletcorpus.py)
- [gensim/corpora/mmcorpus.py](gensim/corpora/mmcorpus.py)
- [gensim/corpora/sharded_corpus.py](gensim/corpora/sharded_corpus.py)
- [gensim/corpora/svmlightcorpus.py](gensim/corpora/svmlightcorpus.py)
- [gensim/corpora/textcorpus.py](gensim/corpora/textcorpus.py)
- [gensim/corpora/ucicorpus.py](gensim/corpora/ucicorpus.py)
- [gensim/corpora/wikicorpus.py](gensim/corpora/wikicorpus.py)
- [gensim/models/poincare.py](gensim/models/poincare.py)
- [gensim/parsing/__init__.py](gensim/parsing/__init__.py)
- [gensim/parsing/porter.py](gensim/parsing/porter.py)
- [gensim/parsing/preprocessing.py](gensim/parsing/preprocessing.py)
- [gensim/scripts/make_wiki.py](gensim/scripts/make_wiki.py)
- [gensim/scripts/make_wiki_online.py](gensim/scripts/make_wiki_online.py)
- [gensim/scripts/make_wiki_online_nodebug.py](gensim/scripts/make_wiki_online_nodebug.py)
- [gensim/scripts/make_wikicorpus.py](gensim/scripts/make_wikicorpus.py)
- [gensim/scripts/segment_wiki.py](gensim/scripts/segment_wiki.py)
- [gensim/test/test_corpora.py](gensim/test/test_corpora.py)
- [gensim/test/test_data/poincare_test_3.4.0](gensim/test/test_data/poincare_test_3.4.0)
- [gensim/test/test_parsing.py](gensim/test/test_parsing.py)
- [gensim/test/test_poincare.py](gensim/test/test_poincare.py)
- [gensim/test/test_scripts.py](gensim/test/test_scripts.py)
- [gensim/test/test_sharded_corpus.py](gensim/test/test_sharded_corpus.py)

</details>



This page documents Gensim's infrastructure for handling collections of documents (corpora), covering loading, saving, and iterating through document collections. For information about creating dictionaries that map tokens to IDs, see [Dictionary and Vector Space Models](#2.5).

## Introduction

In Gensim, a corpus is an iterable that yields documents in bag-of-words (BoW) format, represented as lists of `(term_id, term_frequency)` tuples. Gensim provides a comprehensive set of tools to:

1. Create corpora from various input formats.
2. Transform corpora between different formats.
3. Efficiently store and load large document collections.
4. Preprocess text documents.
5. Stream documents from disk to avoid memory constraints.

The library includes optimized implementations for handling corpus formats commonly used in topic modeling and information retrieval.

Sources: [gensim/corpora/textcorpus.py:57-110](), [gensim/test/test_corpora.py:44-46]()

## Corpus Hierarchy and Key Abstractions

### Natural Language to Code Entity Mapping: Corpus Hierarchy
The following diagram maps the conceptual corpus types to their specific class implementations in the `gensim.corpora` and `gensim.interfaces` modules.

```mermaid
classDiagram
    direction TB
    
    class "interfaces.CorpusABC" as CorpusABC {
        +__iter__()
        +__len__()
        +save_corpus()
    }
    
    class "indexedcorpus.IndexedCorpus" as IndexedCorpus {
        +index: ndarray
        +__getitem__(docno)
        +docbyoffset(offset)
        +serialize(fname, corpus)
    }
    
    class "interfaces.TransformedCorpus" as TransformedCorpus {
        +obj
        +corpus
        +__iter__()
        +__getitem__(docno)
    }
    
    CorpusABC <|-- IndexedCorpus
    CorpusABC <|-- TransformedCorpus
    
    IndexedCorpus <|-- BleiCorpus
    IndexedCorpus <|-- MmCorpus
    IndexedCorpus <|-- SvmLightCorpus
    IndexedCorpus <|-- UciCorpus
    IndexedCorpus <|-- LowCorpus
    IndexedCorpus <|-- WikiCorpus
    IndexedCorpus <|-- ShardedCorpus
    
    LowCorpus <|-- MalletCorpus
    
    CorpusABC <|-- TextCorpus
    TextCorpus <|-- WikiCorpus
```

Sources: [gensim/corpora/indexedcorpus.py:19-189](), [gensim/corpora/textcorpus.py:57-110](), [gensim/corpora/sharded_corpus.py:43-148]()

## Core Components

### IndexedCorpus
Extends the base corpus interface to support random access to documents via indexing (`corpus[i]`). This is achieved by storing a `.index` file containing byte offsets for the beginning of each document [gensim/corpora/indexedcorpus.py:44-47]().

Key features:
- **Fancy Indexing**: Supports slices, lists, and numpy arrays in `__getitem__` via `utils.SlicedCorpus` [gensim/corpora/indexedcorpus.py:180-189]().
- **Serialization**: The `serialize` method saves both the corpus data and the offset index [gensim/corpora/indexedcorpus.py:72-135]().

Sources: [gensim/corpora/indexedcorpus.py:19-189]()

### TextCorpus
A helper class that simplifies the pipeline of converting plain text into BoW vectors. It automatically builds and updates a `Dictionary` during initialization unless one is provided [gensim/corpora/textcorpus.py:57-110]().

The processing pipeline in `get_texts` follows these steps:
1. Calls `getstream()` to get a generator over raw text documents [gensim/corpora/textcorpus.py:76-77]().
2. Calls `preprocess_text()` which applies `character_filters`, a `tokenizer`, and `token_filters` [gensim/corpora/textcorpus.py:78-88]().

Sources: [gensim/corpora/textcorpus.py:57-110](), [gensim/corpora/textcorpus.py:229-271]()

## Corpus Formats

Gensim supports a wide array of industry-standard and academic formats.

| Class | Format Description | Notable Files |
|-------|--------------------|---------------|
| `MmCorpus` | Matrix Market format, efficient for sparse matrices. | `.mm`, `.mm.index` |
| `BleiCorpus` | Blei's LDA-C format, used in original LDA implementations. | `.vocab` [gensim/corpora/bleicorpus.py:22-35]() |
| `LowCorpus` | GibbsLda++ format (List of Words). | [gensim/corpora/lowcorpus.py:19-39]() |
| `SvmLightCorpus` | Format used by SVMlight, supports labels. | [gensim/corpora/svmlightcorpus.py:22-30]() |
| `UciCorpus` | UCI Bag-of-Words format (docID wordID count). | [gensim/corpora/ucicorpus.py:24-42]() |
| `MalletCorpus` | Format used by the MALLET topic modeling toolkit. | [gensim/corpora/malletcorpus.py:19-32]() |
| `CsvCorpus` | Documents stored as rows in a CSV file. | [gensim/corpora/csvcorpus.py:18-24]() |

Sources: [gensim/corpora/bleicorpus.py:22-35](), [gensim/corpora/lowcorpus.py:19-39](), [gensim/test/test_corpora.py:23-24]()

## The Wikipedia Pipeline

The `WikiCorpus` class and associated scripts provide a high-performance pipeline for processing MediaWiki XML dumps.

### Data Flow: XML to Vector Space
This diagram shows the transformation of a raw Wikipedia dump into processed vectors using `WikiCorpus` and `make_wikicorpus.py`.

```mermaid
flowchart TD
    A["enwiki-latest-pages-articles.xml.bz2"] --> B["wikicorpus.extract_pages()"]
    B --> C["wikicorpus.filter_wiki()"]
    C --> D["wikicorpus.WikiCorpus"]
    D --> E["Dictionary.filter_extremes()"]
    E --> F["MmCorpus.serialize()"]
    F --> G1["wiki_bow.mm"]
    F --> G2["wiki_wordids.txt.bz2"]
    G1 --> H["TfidfModel"]
    H --> I["wiki_tfidf.mm"]
```

Sources: [gensim/corpora/wikicorpus.py:9-17](), [gensim/scripts/make_wikicorpus.py:9-34](), [gensim/scripts/segment_wiki.py:73-107]()

### Key Wikipedia Utilities
- **Parallel Processing**: `WikiCorpus` uses `multiprocessing` to parallelize XML parsing and tokenization [gensim/corpora/wikicorpus.py:11-17]().
- **Markup Removal**: `filter_wiki` uses a suite of regex patterns (`RE_P0` through `RE_P17`) to strip comments, templates, tables, and links [gensim/corpora/wikicorpus.py:44-83]().
- **Interlinks**: `find_interlinks` extracts structured links between Wikipedia articles [gensim/corpora/wikicorpus.py:153-181]().
- **Segmentation**: `segment_wiki.py` allows extracting plain text organized by article sections into JSON-line format [gensim/scripts/segment_wiki.py:7-16]().

Sources: [gensim/corpora/wikicorpus.py:44-181](), [gensim/scripts/segment_wiki.py:7-16]()

## ShardedCorpus

`ShardedCorpus` is designed for situations where datasets are too large for memory but require high-speed iterative processing (e.g., SGD training). It stores data in separate "shards" on disk and retrieves them as numpy arrays or scipy sparse matrices [gensim/corpora/sharded_corpus.py:9-18]().

Key Attributes:
- **Shard Management**: Automatically manages which shard is open in memory to minimize disk I/O [gensim/corpora/sharded_corpus.py:144-148]().
- **Format Flexibility**: Can retrieve data as dense numpy arrays, scipy CSR matrices, or standard Gensim BoW vectors via the `gensim` property [gensim/corpora/sharded_corpus.py:97-104]().

Sources: [gensim/corpora/sharded_corpus.py:9-148]()

## Preprocessing Utilities

Gensim provides a suite of functions in `gensim.parsing.preprocessing` used by `TextCorpus` and other components:

- **Filters**: `strip_punctuation`, `strip_tags`, `strip_numeric`, `remove_stopwords` [gensim/parsing/preprocessing.py:71-180]().
- **Normalization**: `lower_to_unicode`, `deaccent`, `strip_multiple_whitespaces` [gensim/parsing/preprocessing.py:180-250]().
- **Stemming**: Integration with `PorterStemmer` via `stem_text` [gensim/parsing/preprocessing.py:350-360]().

Sources: [gensim/parsing/preprocessing.py:71-360](), [gensim/corpora/textcorpus.py:101-109]()

---

# Page: Dictionary and Vector Space Models

# Dictionary and Vector Space Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/auto_examples/core/images/sphx_glr_run_topics_and_transformations_001.png](docs/src/auto_examples/core/images/sphx_glr_run_topics_and_transformations_001.png)
- [docs/src/auto_examples/core/images/thumb/sphx_glr_run_topics_and_transformations_thumb.png](docs/src/auto_examples/core/images/thumb/sphx_glr_run_topics_and_transformations_thumb.png)
- [docs/src/auto_examples/core/run_topics_and_transformations.ipynb](docs/src/auto_examples/core/run_topics_and_transformations.ipynb)
- [docs/src/auto_examples/core/run_topics_and_transformations.rst](docs/src/auto_examples/core/run_topics_and_transformations.rst)
- [docs/src/gallery/core/run_topics_and_transformations.py](docs/src/gallery/core/run_topics_and_transformations.py)
- [gensim/corpora/dictionary.py](gensim/corpora/dictionary.py)
- [gensim/corpora/hashdictionary.py](gensim/corpora/hashdictionary.py)
- [gensim/models/bm25model.py](gensim/models/bm25model.py)
- [gensim/models/tfidfmodel.py](gensim/models/tfidfmodel.py)
- [gensim/test/test_corpora_dictionary.py](gensim/test/test_corpora_dictionary.py)
- [gensim/test/test_corpora_hashdictionary.py](gensim/test/test_corpora_hashdictionary.py)
- [gensim/test/test_data/tfidf_model.tst](gensim/test/test_data/tfidf_model.tst)
- [gensim/test/test_data/tfidf_model.tst.bz2](gensim/test/test_data/tfidf_model.tst.bz2)
- [gensim/test/test_data/tfidf_model_3_2.tst](gensim/test/test_data/tfidf_model_3_2.tst)
- [gensim/test/test_tfidfmodel.py](gensim/test/test_tfidfmodel.py)

</details>



This page documents the foundational components in Gensim that handle the mapping between text documents and their vector representations. In particular, we cover the `Dictionary` class, the `HashDictionary` class, and the TF-IDF transformation that together create the vector space model foundation for Gensim's more advanced capabilities. We also introduce the BM25 model, a ranking function used for document retrieval.

## Core Concepts

Dictionary objects in Gensim provide the mapping between words (tokens) and their integer IDs, while vector space models like TF-IDF transform these integer-based representations into weighted vectors suitable for machine learning algorithms and similarity calculations.

### From Text to Vector Space
The following diagram illustrates how raw tokens are processed through code entities to reach a vector representation.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        tokens["Raw Tokens"]
    end
    
    subgraph "Code Entity Space"
        D["corpora.Dictionary\ncorpora.HashDictionary"]
        T["models.TfidfModel"]
        B["models.Bm25Model"]
    end
    
    subgraph "Vector Space"
        bow["Bag of Words\n(doc2bow)"]
        tfidf["TF-IDF Vector"]
        bm25["BM25 Score"]
    end
    
    tokens -->|"add_documents()"| D
    D -->|"doc2bow()"| bow
    bow -->|"TfidfModel[bow]"| tfidf
    bow -->|"Bm25Model[bow]"| bm25
```

Sources: [gensim/corpora/dictionary.py:21-42](), [gensim/models/tfidfmodel.py:241-251](), [gensim/models/bm25model.py:14-45]().

## Dictionary Class

The `Dictionary` class encapsulates the mapping between normalized words and their integer IDs [gensim/corpora/dictionary.py:21-22](). It tracks collection and document frequencies for each token, enabling statistical operations and filtering.

### Key Attributes
- `token2id`: Dictionary mapping words to their IDs [gensim/corpora/dictionary.py:28-29]().
- `cfs`: Collection frequencies (token_id -> total count in corpus) [gensim/corpora/dictionary.py:30-31]().
- `dfs`: Document frequencies (token_id -> number of documents containing token) [gensim/corpora/dictionary.py:32-33]().
- `num_docs`: Number of documents processed [gensim/corpora/dictionary.py:34-35]().
- `num_pos`: Total number of corpus positions (word count) [gensim/corpora/dictionary.py:36-37]().

### Document to Bag-of-Words Conversion
The `doc2bow()` method is the primary interface for converting a document (list of tokens) into a sparse vector representation [gensim/corpora/dictionary.py:208-210]().

```mermaid
flowchart TD
    doc["Input: document (list of str)"] --> update["Check allow_update"]
    update -->|"True"| add["Update token2id, dfs, cfs"]
    update -->|"False"| process["Process existing tokens"]
    add --> process
    process --> counter["Count term frequencies"]
    counter --> result["Output: list of (token_id, token_count)"]
```

Sources: [gensim/corpora/dictionary.py:208-272]().

### Vocabulary Pruning and Filtering
To maintain a manageable memory footprint, `Dictionary` provides several filtering mechanisms:
- `filter_extremes(no_below, no_above, keep_n)`: Removes tokens that are too rare (fewer than `no_below` docs) or too common (more than `no_above` fraction of docs) [gensim/corpora/dictionary.py:308-315]().
- `filter_n_most_frequent(remove_n)`: Removes the top `remove_n` most frequent tokens [gensim/corpora/dictionary.py:415-419]().
- `filter_tokens(bad_ids, good_ids)`: Explicitly removes or keeps specific token IDs [gensim/corpora/dictionary.py:381-385]().

Sources: [gensim/corpora/dictionary.py:308-457]().

## HashDictionary Class

`HashDictionary` implements the "hashing trick" [gensim/corpora/hashdictionary.py:7-9](). It maps words to integer IDs using a static hash function, typically `zlib.adler32` [gensim/corpora/hashdictionary.py:15-16]().

### Advantages and Disadvantages
| Feature | HashDictionary | Standard Dictionary |
| :--- | :--- | :--- |
| **Memory** | Constant (fixed `id_range`) [gensim/corpora/hashdictionary.py:13-14]() | Proportional to vocabulary size |
| **Passes** | Single pass; IDs are immediate [gensim/corpora/hashdictionary.py:19-20]() | Requires pass to build mapping |
| **Bijection** | No; collisions possible [gensim/corpora/hashdictionary.py:25-26]() | Yes; unique ID per token |
| **Storage** | Does not need to store all tokens [gensim/corpora/hashdictionary.py:13-14]() | Must store `token2id` map |

Sources: [gensim/corpora/hashdictionary.py:13-28]().

## TF-IDF Vector Space Model

The `TfidfModel` transforms bag-of-words vectors into real-valued weights based on term importance [gensim/models/tfidfmodel.py:8-11]().

### SMART Weighting Scheme
Gensim supports the SMART mnemonic scheme (`ddd`) for denoting weighting variants [gensim/models/tfidfmodel.py:31-35]().

| Letter | Term Frequency (Local) [gensim/models/tfidfmodel.py:43-50]() | Document Frequency (Global) [gensim/models/tfidfmodel.py:51-56]() | Normalization [gensim/models/tfidfmodel.py:57-62]() |
| :--- | :--- | :--- | :--- |
| **b** | Binary | - | Pivoted char length |
| **n/t** | Raw | None | None |
| **a** | Augmented | - | - |
| **l** | Logarithm | - | - |
| **f** | - | IDF | - |
| **p** | - | Probabilistic IDF | - |
| **c** | - | - | Cosine |

Sources: [gensim/models/tfidfmodel.py:26-102](), [gensim/models/tfidfmodel.py:153-208]().

### Implementation Logic
The transformation occurs in `TfidfModel.__getitem__`, which applies local weighting, global weighting (IDF), and normalization to the input BoW vector [gensim/models/tfidfmodel.py:355-410]().

```mermaid
sequenceDiagram
    participant C as Caller
    participant M as TfidfModel
    participant W as Weighting Functions
    
    C->>M: model[bow_vector]
    M->>W: smartirs_wlocal(tf, local_scheme)
    W-->>M: local_weights
    M->>M: apply precomputed idfs
    M->>W: smartirs_normalize(vector, norm_scheme)
    W-->>M: normalized_vector
    M-->>C: list of (id, weight)
```

Sources: [gensim/models/tfidfmodel.py:153-208](), [gensim/models/tfidfmodel.py:355-410]().

## BM25 Model

The `Bm25Model` implements the Best Matching 25 ranking function, widely used in information retrieval [gensim/models/bm25model.py:14-16](). It ranks a set of documents based on the query terms appearing in each document, regardless of their proximity within the document.

### Parameters
- `k1`: Controls term frequency saturation.
- `b`: Controls the degree to which document length impacts the score.

Sources: [gensim/models/bm25model.py:14-45]().

## Performance and Persistence

### Serialization
Both `Dictionary` and `TfidfModel` inherit from `utils.SaveLoad`, allowing them to be saved to and loaded from disk using efficient pickle-based serialization [gensim/corpora/dictionary.py:21](), [gensim/models/tfidfmodel.py:241]().

### Large Corpus Handling
Gensim's design philosophy emphasizes streaming. `Dictionary.add_documents` processes documents one-by-one to avoid loading the entire corpus into RAM [gensim/corpora/dictionary.py:196-201](). Similarly, `TfidfModel` can be trained on a corpus stream [gensim/models/tfidfmodel.py:262-265]().

Sources: [gensim/corpora/dictionary.py:196-206](), [gensim/models/tfidfmodel.py:262-314]().

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/WMD_tutorial.ipynb](docs/notebooks/WMD_tutorial.ipynb)
- [docs/notebooks/Word2Vec_FastText_Comparison.ipynb](docs/notebooks/Word2Vec_FastText_Comparison.ipynb)
- [docs/notebooks/Wordrank_comparisons.ipynb](docs/notebooks/Wordrank_comparisons.ipynb)
- [docs/notebooks/downloader_api_tutorial.ipynb](docs/notebooks/downloader_api_tutorial.ipynb)
- [docs/notebooks/nmslibtutorial.ipynb](docs/notebooks/nmslibtutorial.ipynb)
- [docs/notebooks/wikinews-bigram-en.ipynb](docs/notebooks/wikinews-bigram-en.ipynb)
- [docs/src/auto_examples/howtos/run_downloader_api.rst](docs/src/auto_examples/howtos/run_downloader_api.rst)
- [docs/src/downloader.rst](docs/src/downloader.rst)
- [gensim/downloader.py](gensim/downloader.py)
- [gensim/models/basemodel.py](gensim/models/basemodel.py)
- [gensim/models/coherencemodel.py](gensim/models/coherencemodel.py)
- [gensim/models/phrases.py](gensim/models/phrases.py)
- [gensim/scripts/benchmark.py](gensim/scripts/benchmark.py)
- [gensim/test/test_api.py](gensim/test/test_api.py)
- [gensim/test/test_coherencemodel.py](gensim/test/test_coherencemodel.py)
- [gensim/test/test_data/phraser-3.6.0.model](gensim/test/test_data/phraser-3.6.0.model)
- [gensim/test/test_data/phrases-3.6.0.model](gensim/test/test_data/phrases-3.6.0.model)
- [gensim/test/test_direct_confirmation.py](gensim/test/test_direct_confirmation.py)
- [gensim/test/test_indirect_confirmation.py](gensim/test/test_indirect_confirmation.py)
- [gensim/test/test_phrases.py](gensim/test/test_phrases.py)
- [gensim/test/test_probability_estimation.py](gensim/test/test_probability_estimation.py)
- [gensim/test/test_segmentation.py](gensim/test/test_segmentation.py)
- [gensim/test/test_text_analysis.py](gensim/test/test_text_analysis.py)
- [gensim/test/test_utils.py](gensim/test/test_utils.py)
- [gensim/topic_coherence/aggregation.py](gensim/topic_coherence/aggregation.py)
- [gensim/topic_coherence/direct_confirmation_measure.py](gensim/topic_coherence/direct_confirmation_measure.py)
- [gensim/topic_coherence/indirect_confirmation_measure.py](gensim/topic_coherence/indirect_confirmation_measure.py)
- [gensim/topic_coherence/probability_estimation.py](gensim/topic_coherence/probability_estimation.py)
- [gensim/topic_coherence/segmentation.py](gensim/topic_coherence/segmentation.py)
- [gensim/topic_coherence/text_analysis.py](gensim/topic_coherence/text_analysis.py)

</details>



This page provides an overview of specialized capabilities in Gensim beyond the core functionality. These advanced features extend Gensim's basic capabilities with sophisticated tools for phrase detection, topic evaluation, hierarchical embeddings, and cross-lingual mapping.

## Phrase Detection

Gensim offers powerful collocation detection through the `Phrases` module, which automatically identifies multi-word expressions (MWEs) from a stream of sentences [gensim/models/phrases.py:6-9](). This allows for the transformation of text where common bigrams like "new" and "york" are joined into a single token "new_york" [gensim/models/phrases.py:33-41]().

### Phrase Detection Architecture

The following diagram maps the phrase detection workflow to specific code entities:

```mermaid
flowchart TD
    subgraph "Phrase Detection Logic"
        S["Sentences (Iterable)"] --> P["Phrases Class"]
        P -->|"score_candidate()"| SC["Scoring Functions"]
        SC --- OS["original_scorer"]
        SC --- NS["npmi_scorer"]
    end

    subgraph "Transformation Pipeline"
        P -->|"add_vocab()"| V["Vocabulary Update"]
        P -->|"freeze()"| FP["FrozenPhrases Class"]
        FP -->|"__getitem__"| TS["Transformed Sentences"]
    end

    subgraph "Configuration"
        CW["ENGLISH_CONNECTOR_WORDS"] -.-> P
        T["threshold"] -.-> P
        MC["min_count"] -.-> P
    end
```

Key components include:
*   **Phrases Class**: The primary interface for training and updating phrase models [gensim/models/phrases.py:328]().
*   **FrozenPhrases**: An exported, read-only version of the model that uses less RAM and offers faster processing [gensim/models/phrases.py:50-51]().
*   **Scoring Methods**: Includes `original_scorer` based on Mikolov et al. [gensim/models/phrases.py:89-91]() and `npmi_scorer` based on Normalized Pointwise Mutual Information [gensim/models/phrases.py:124-126]().
*   **Connector Words**: The `ENGLISH_CONNECTOR_WORDS` set allows phrases to include (but not start or end with) common articles and prepositions [gensim/models/phrases.py:78-86]().

For details, see [Phrase Detection](#3.1).

Sources: [gensim/models/phrases.py:6-168](), [gensim/test/test_phrases.py:15-35]()

## Topic Coherence

Topic coherence provides a qualitative measure of semantic similarity between high-scoring words in a topic. Gensim implements the four-stage topic coherence pipeline: Segmentation, Probability Estimation, Confirmation Measure, and Aggregation [gensim/models/coherencemodel.py:7-17]().

### Coherence Pipeline Mapping

The diagram below bridges the mathematical pipeline stages to the internal system modules:

```mermaid
flowchart LR
    subgraph "CoherenceModel Pipeline"
        direction TB
        SEG["Segmentation"] --> PROB["Probability Estimation"]
        PROB --> CONF["Confirmation Measure"]
        CONF --> AGGR["Aggregation"]
    end

    subgraph "Code Entity Space"
        direction TB
        SEG --- SMOD["gensim.topic_coherence.segmentation"]
        PROB --- PMOD["gensim.topic_coherence.probability_estimation"]
        CONF --- CMOD["gensim.topic_coherence.direct_confirmation_measure"]
        AGGR --- AMOD["gensim.topic_coherence.aggregation"]
    end

    CM["CoherenceModel Class"] --> SEG
```

Gensim supports several standard coherence measures:
*   **u_mass**: An intrinsic measure that uses document co-occurrence [gensim/models/coherencemodel.py:51-56]().
*   **c_v**: A measure based on a sliding window and indirect cosine similarity [gensim/models/coherencemodel.py:57-62]().
*   **c_uci** and **c_npmi**: Measures based on Pointwise Mutual Information variants [gensim/models/coherencemodel.py:69-80]().

For details, see [Topic Coherence](#3.2).

Sources: [gensim/models/coherencemodel.py:7-81](), [gensim/topic_coherence/text_analysis.py:70-148](), [gensim/topic_coherence/direct_confirmation_measure.py:19-29]()

## Poincaré Embeddings and Translation Matrix

Gensim provides specialized vector space models for hierarchical data and cross-lingual mapping.

### Poincaré Embeddings
Poincaré embeddings learn hierarchical representations of symbolic data by embedding them into hyperbolic space (the Poincaré ball) [gensim/models/poincare.py](). This geometry is naturally suited for trees and taxonomies, as the distance grows exponentially toward the boundary of the ball.

### Translation Matrix
The `TranslationMatrix` model allows for mapping between two different word vector spaces (e.g., English to Italian) using a small bilingual dictionary to learn a transformation matrix [gensim/models/translation_matrix.py]().

For details, see [Poincaré Embeddings and Translation Matrix](#3.3).

Sources: Repository TOC and module purpose descriptions.

## Data Downloader API

The `gensim.downloader` module provides a centralized API for accessing pre-trained models (like GloVe or Word2Vec) and public datasets (like Wikipedia or Text8) [gensim/downloader.py:1-5]().

| Function | Purpose |
| :--- | :--- |
| `api.info()` | Returns a dictionary with metadata about available models/datasets [gensim/downloader.py:13](). |
| `api.load(name)` | Downloads and loads a specific model or dataset as an iterable [gensim/downloader.py:23-34](). |
| `GENSIM_DATA_DIR` | Environment variable to override the default storage location (`~/gensim-data`) [gensim/downloader.py:77-82](). |

Sources: [gensim/downloader.py:1-82]()

## Conclusion

These advanced features represent Gensim's ability to handle the nuances of natural language (Phrases), provide rigorous evaluation metrics (Coherence), and utilize non-Euclidean geometries (Poincaré). 

For further reading:
*   [Phrase Detection](#3.1)
*   [Topic Coherence](#3.2)
*   [Poincaré Embeddings and Translation Matrix](#3.3)
*   [Integration and Extensions](#4) (for downloader details)

---

# Page: Phrase Detection

# Phrase Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/wikinews-bigram-en.ipynb](docs/notebooks/wikinews-bigram-en.ipynb)
- [gensim/models/phrases.py](gensim/models/phrases.py)
- [gensim/test/test_data/phraser-3.6.0.model](gensim/test/test_data/phraser-3.6.0.model)
- [gensim/test/test_data/phrases-3.6.0.model](gensim/test/test_data/phrases-3.6.0.model)
- [gensim/test/test_phrases.py](gensim/test/test_phrases.py)

</details>



## Overview

Phrase Detection in Gensim refers to the automatic identification and extraction of multi-word expressions (phrases or n-grams) from a stream of sentences. The module implements collocation detection, allowing meaningful word combinations like "new_york" or "financial_crisis" to be treated as single tokens. This is inspired by Mikolov's work on distributed representations and Bouma's research on Normalized Pointwise Mutual Information (NPMI).

The system identifies these collocations by analyzing the statistical co-occurrence of words relative to their individual frequencies. This process can be applied recursively to detect increasingly longer n-grams (e.g., bigrams to trigrams).

Sources: [gensim/models/phrases.py:6-15](), [gensim/models/phrases.py:33-41]()

## Key Components

The phrase detection architecture is divided into classes for learning statistics (`Phrases`) and optimized classes for applying transformations (`FrozenPhrases`).

### System Architecture: Code Entity Space

The following diagram maps the natural language processing concepts to the specific classes and methods implemented in `gensim/models/phrases.py`.

```mermaid
classDiagram
    class "_PhrasesTransformation" {
        <<abstract>>
        +analyze_sentence(sentence)
        +score_candidate(word_a, word_b, in_between)
        +__getitem__(obj)
    }
    
    class "Phrases" {
        +vocab: defaultdict
        +min_count: int
        +threshold: float
        +scoring: function
        +add_vocab(sentences)
        +freeze()
        +export_phrases(sentences)
    }
    
    class "FrozenPhrases" {
        +phrasegrams: dict
        +threshold: float
        +scoring: function
        +connector_words: frozenset
    }
    
    "_PhrasesTransformation" <|-- "Phrases"
    "_PhrasesTransformation" <|-- "FrozenPhrases"
    
    note for "Phrases" "Main class for training\nStores full word/bigram counts"
    note for "FrozenPhrases" "Optimized for inference\nStores only phrase scores"
```

Sources: [gensim/models/phrases.py:206-214](), [gensim/models/phrases.py:422-519](), [gensim/models/phrases.py:729-752]()

### Phrases Class
The `Phrases` class is used to build the phrase vocabulary. It maintains a `vocab` attribute, which is a `defaultdict` storing counts for individual tokens and adjacent token pairs. It supports online updates via the `add_vocab` method, allowing the model to learn from new sentences without retraining from scratch.

Sources: [gensim/models/phrases.py:423-455](), [gensim/models/phrases.py:613-625]()

### FrozenPhrases Class
The `FrozenPhrases` class (formerly `Phraser`) is an exported, read-only version of the `Phrases` model. It is significantly smaller in memory because it discards the full vocabulary and only retains the scores for detected bigrams. It is created by calling `Phrases.freeze()`.

Sources: [gensim/models/phrases.py:693-707](), [gensim/models/phrases.py:729-747]()

## Scoring Mechanisms

Gensim determines if a bigram is a phrase by applying a scoring function to the co-occurrence statistics.

| Scorer | Implementation | Logic / Formula |
| :--- | :--- | :--- |
| **Original** | `original_scorer` | $\frac{(bigram\_count - min\_count) \times len\_vocab}{worda\_count \times wordb\_count}$ |
| **NPMI** | `npmi_scorer` | $\frac{ln(p(a,b) / (p(a) \times p(b)))}{-ln(p(a,b))}$ |

- **Original Scorer**: Based on Mikolov et al. It uses the total vocabulary size and a `min_count` discount to penalize rare bigrams.
- **NPMI Scorer**: Ranges from -1 to 1. A score of 1 indicates perfect co-occurrence, while 0 indicates independence.

Sources: [gensim/models/phrases.py:89-122](), [gensim/models/phrases.py:124-167]()

## Data Flow and Transformation

The transformation of a sentence (a list of strings) into a phrasified version (where phrases are joined by a delimiter) occurs in the `_PhrasesTransformation` base class.

### Transformation Logic: Natural Language to Code

The diagram below illustrates how a raw sequence of tokens is processed by the `analyze_sentence` method to produce phrase-joined output.

```mermaid
flowchart TD
    subgraph "Natural Language Input"
        In["['new', 'york', 'city']"]
    end

    subgraph "Code Processing Logic (_PhrasesTransformation)"
        Step1["analyze_sentence() iterates tokens"]
        Step2{"score_candidate()"}
        Step3["Compare against threshold"]
        Step4["Join with delimiter ('_')"]
    end

    subgraph "Output Space"
        Out["['new_york', 'city']"]
    end

    In --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 -->|Score > T| Step4
    Step4 --> Out
    Step3 -->|Score < T| Out
```

Sources: [gensim/models/phrases.py:226-275](), [gensim/models/phrases.py:348-360]()

### Connector Words
Connector words (e.g., "of", "the", "and") are tokens that can appear inside a phrase but cannot start or end one. For example, with `ENGLISH_CONNECTOR_WORDS`, the system can detect "bank_of_america" as a single phrase even if "of" is very frequent.

Sources: [gensim/models/phrases.py:78-86](), [gensim/models/phrases.py:231-240]()

## Vocabulary Pruning

To prevent the vocabulary from growing indefinitely, `Phrases` implements a pruning mechanism. If the `vocab` size exceeds `max_vocab_size`, the `prune_vocab` method is called.

1. **Mechanism**: It reduces the counts of all items in the vocabulary by `min_reduce`.
2. **Pruning**: Any items whose counts drop to zero or below are removed from the `vocab` dictionary.
3. **Adaptive Threshold**: The `min_reduce` value increments as pruning occurs to ensure the vocabulary size stays manageable.

Sources: [gensim/models/phrases.py:578-611]()

## Backward Compatibility and Persistence

Gensim ensures that models trained in older versions (e.g., 3.6.0) can still be loaded. The `Phrases.load` method includes logic to handle legacy attributes and internal structures.

- **Serialization**: Models are typically saved using the standard Gensim `save` and `load` methods, which utilize pickle internally with optimizations for large arrays.
- **Legacy Support**: The `Phraser` class is an alias for `FrozenPhrases` to maintain compatibility with older codebases.

Sources: [gensim/models/phrases.py:521-550](), [gensim/models/phrases.py:801-802](), [gensim/test/test_data/phrases-3.6.0.model:1-17]()

## Usage Example

```python
from gensim.models.phrases import Phrases, ENGLISH_CONNECTOR_WORDS

# Training
sentences = [["human", "interface", "computer"], ["survey", "user", "computer", "system", "response", "time"]]
phrase_model = Phrases(sentences, min_count=1, threshold=1, connector_words=ENGLISH_CONNECTOR_WORDS)

# Transformation
sentence = ["human", "interface", "computer"]
phrasified = phrase_model[sentence] 
# Result: ["human_interface", "computer"]

# Exporting for efficiency
frozen_model = phrase_model.freeze()
```

Sources: [gensim/models/phrases.py:24-54]()

---

# Page: Topic Coherence

# Topic Coherence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/datasets/mycorpus.txt](docs/notebooks/datasets/mycorpus.txt)
- [docs/notebooks/dtm_example.ipynb](docs/notebooks/dtm_example.ipynb)
- [docs/notebooks/test_notebooks.py](docs/notebooks/test_notebooks.py)
- [docs/notebooks/topic_coherence-movies.ipynb](docs/notebooks/topic_coherence-movies.ipynb)
- [docs/notebooks/topic_coherence_model_selection.ipynb](docs/notebooks/topic_coherence_model_selection.ipynb)
- [docs/notebooks/topic_coherence_tutorial.ipynb](docs/notebooks/topic_coherence_tutorial.ipynb)
- [docs/src/models/coherencemodel.rst](docs/src/models/coherencemodel.rst)
- [docs/src/topic_coherence/aggregation.rst](docs/src/topic_coherence/aggregation.rst)
- [docs/src/topic_coherence/direct_confirmation_measure.rst](docs/src/topic_coherence/direct_confirmation_measure.rst)
- [docs/src/topic_coherence/indirect_confirmation_measure.rst](docs/src/topic_coherence/indirect_confirmation_measure.rst)
- [docs/src/topic_coherence/probability_estimation.rst](docs/src/topic_coherence/probability_estimation.rst)
- [docs/src/topic_coherence/segmentation.rst](docs/src/topic_coherence/segmentation.rst)
- [gensim/models/basemodel.py](gensim/models/basemodel.py)
- [gensim/models/coherencemodel.py](gensim/models/coherencemodel.py)
- [gensim/test/test_coherencemodel.py](gensim/test/test_coherencemodel.py)
- [gensim/test/test_direct_confirmation.py](gensim/test/test_direct_confirmation.py)
- [gensim/test/test_indirect_confirmation.py](gensim/test/test_indirect_confirmation.py)
- [gensim/test/test_probability_estimation.py](gensim/test/test_probability_estimation.py)
- [gensim/test/test_segmentation.py](gensim/test/test_segmentation.py)
- [gensim/test/test_text_analysis.py](gensim/test/test_text_analysis.py)
- [gensim/test/test_utils.py](gensim/test/test_utils.py)
- [gensim/topic_coherence/aggregation.py](gensim/topic_coherence/aggregation.py)
- [gensim/topic_coherence/direct_confirmation_measure.py](gensim/topic_coherence/direct_confirmation_measure.py)
- [gensim/topic_coherence/indirect_confirmation_measure.py](gensim/topic_coherence/indirect_confirmation_measure.py)
- [gensim/topic_coherence/probability_estimation.py](gensim/topic_coherence/probability_estimation.py)
- [gensim/topic_coherence/segmentation.py](gensim/topic_coherence/segmentation.py)
- [gensim/topic_coherence/text_analysis.py](gensim/topic_coherence/text_analysis.py)

</details>



## Purpose and Scope

This document describes Gensim's topic coherence implementation, a framework for evaluating the quality of topics generated by topic models. Topic coherence measures the degree of semantic similarity between high-scoring words in a topic, helping to differentiate between topics that are interpretable to humans and those that are not. This page covers the coherence pipeline, available coherence measures, and how to use these tools to evaluate topic models. For information about topic models themselves, see [Topic Models](#2.2).

## Introduction to Topic Coherence

Topic coherence is an approach to evaluating topic models based on how semantically coherent or interpretable the topics are. A coherent topic is one where the top words are related to each other in a meaningful way, making the topic easy to understand.

Gensim implements the four-stage topic coherence pipeline from the paper "Exploring the space of topic coherence measures" by Michael Roeder, Andreas Both, and Alexander Hinneburg [gensim/models/coherencemodel.py:7-17](). This approach allows for the creation of various coherence measures by choosing different methods at each stage of the pipeline [gensim/models/coherencemodel.py:19-21]().

### Four-Stage Topic Coherence Pipeline
```mermaid
flowchart TD
    subgraph "Four-Stage Topic Coherence Pipeline"
        direction LR
        A["Topics (List of Words)"] --> B["Segmentation"]
        B --> C["Probability Estimation"]
        C --> D["Confirmation Measure"]
        D --> E["Aggregation"]
        E --> F["Coherence Score (Scalar)"]
    end
```
Sources: [gensim/models/coherencemodel.py:7-26]()

## Coherence Pipeline Stages

The topic coherence pipeline consists of four main stages, each with multiple implementation options:

### 1. Segmentation
Segmentation divides topics into pairs or sets of words for comparison.
- **s_one_pre**: Pairs each word with all preceding words in the topic [gensim/models/coherencemodel.py:52]().
- **s_one_one**: Pairs each word with every other word in the topic [gensim/models/coherencemodel.py:69]().
- **s_one_set**: Pairs each word with the entire set of words in the topic [gensim/models/coherencemodel.py:58]().

### 2. Probability Estimation
Probability estimation calculates word occurrence and co-occurrence statistics from a reference corpus or text collection.
- **p_boolean_document**: Estimates probability based on the number of documents in which a word occurs [gensim/topic_coherence/probability_estimation.py:19-22]().
- **p_boolean_sliding_window**: Uses a sliding window over texts to define "virtual documents" for counting [gensim/topic_coherence/probability_estimation.py:78-100]().
- **p_word2vec**: Uses word embeddings to capture semantic relationships [gensim/topic_coherence/probability_estimation.py:159-182]().

### 3. Confirmation Measure
Confirmation measures calculate how strongly related words in a segment are.
- **Direct Measures**:
    - `log_conditional_probability`: Calculates $log \frac{P(W', W^{*}) + \epsilon}{P(W^{*})}$ (used by `u_mass`) [gensim/topic_coherence/direct_confirmation_measure.py:19-21]().
    - `log_ratio_measure`: Calculates Pointwise Mutual Information (PMI) or Normalized PMI (NPMI) [gensim/topic_coherence/direct_confirmation_measure.py:128-156]().
- **Indirect Measures**:
    - `cosine_similarity`: Compares context vectors of words [gensim/topic_coherence/indirect_confirmation_measure.py:118-120]().
    - `word2vec_similarity`: Computes average cosine similarity using word vectors [gensim/topic_coherence/indirect_confirmation_measure.py:44-47]().

### 4. Aggregation
Aggregation combines segment scores into a single coherence value.
- **arithmetic_mean**: Calculates the average of all segment scores [gensim/models/coherencemodel.py:55]().

## Coherence Measures

Gensim provides several predefined coherence measures [gensim/models/coherencemodel.py:50-81]():

| Coherence Measure | Segmentation | Probability Estimation | Confirmation Measure | Aggregation |
| :--- | :--- | :--- | :--- | :--- |
| `u_mass` | `s_one_pre` | `p_boolean_document` | `log_conditional_probability` | `arithmetic_mean` |
| `c_v` | `s_one_set` | `p_boolean_sliding_window` | `cosine_similarity` | `arithmetic_mean` |
| `c_uci` | `s_one_one` | `p_boolean_sliding_window` | `log_ratio_measure` | `arithmetic_mean` |
| `c_npmi` | `s_one_one` | `p_boolean_sliding_window` | `log_ratio_measure` (norm) | `arithmetic_mean` |
| `c_w2v` | `s_one_set` | `p_word2vec` | `word2vec_similarity` | `arithmetic_mean` |

Sources: [gensim/models/coherencemodel.py:50-81]()

## Implementation Architecture

The core implementation of topic coherence in Gensim is organized around the `CoherenceModel` class and supporting accumulators.

### System to Code Entity Mapping: Data Flow
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        DOCS["Raw Texts / Corpus"]
        TOPICS["Topic Words (e.g., 'human', 'system')"]
    end

    subgraph "Code Entity Space: gensim.topic_coherence"
        CM["CoherenceModel (gensim.models.coherencemodel)"]
        ACC["BaseAnalyzer (text_analysis.py)"]
        PA["ParallelWordOccurrenceAccumulator"]
        WV["WordVectorsAccumulator"]
        
        CM -- "accumulate()" --> ACC
        ACC -- "uses" --> PA
        ACC -- "uses" --> WV
    end

    DOCS --> CM
    TOPICS --> CM
    PA -- "get_co_occurrences()" --> CM
    WV -- "ids_similarity()" --> CM
```
Sources: [gensim/models/coherencemodel.py:92-127](), [gensim/topic_coherence/text_analysis.py:70-148](), [gensim/topic_coherence/text_analysis.py:548-550]()

### Accumulator Hierarchy
The `BaseAnalyzer` and its subclasses handle the statistical analysis of texts.

```mermaid
classDiagram
    class BaseAnalyzer {
        +relevant_ids : dict
        +get_occurrences(word_id)
        +get_co_occurrences(w1, w2)
    }
    class UsesDictionary {
        +dictionary : Dictionary
        +relevant_words : set
    }
    class InvertedIndexBased {
        #_inverted_index : dict
    }
    class WordOccurrenceAccumulator {
        +accumulate(texts, window_size)
    }
    class ParallelWordOccurrenceAccumulator {
        +processes : int
    }
    class WordVectorsAccumulator {
        +model : Word2Vec
        +ids_similarity(w1, w2)
    }

    BaseAnalyzer <|-- UsesDictionary
    UsesDictionary <|-- InvertedIndexBased
    InvertedIndexBased <|-- WordOccurrenceAccumulator
    WordOccurrenceAccumulator <|-- ParallelWordOccurrenceAccumulator
    UsesDictionary <|-- WordVectorsAccumulator
```
Sources: [gensim/topic_coherence/text_analysis.py:70-214](), [gensim/topic_coherence/text_analysis.py:410-415](), [gensim/topic_coherence/text_analysis.py:548-555]()

## Using the CoherenceModel

The `CoherenceModel` class [gensim/models/coherencemodel.py:92]() provides the main interface for computing coherence.

### Basic Usage with a Topic Model
```python
from gensim.models.coherencemodel import CoherenceModel
# model is a trained LdaModel
cm = CoherenceModel(model=model, corpus=common_corpus, coherence='u_mass')
coherence = cm.get_coherence()
```
Sources: [gensim/models/coherencemodel.py:102-109]()

### Usage with Tokenized Topics
```python
topics = [['human', 'computer', 'system'], ['graph', 'trees']]
cm = CoherenceModel(topics=topics, texts=common_texts, dictionary=common_dictionary, coherence='c_v')
coherence = cm.get_coherence()
```
Sources: [gensim/models/coherencemodel.py:116-125]()

## Performance Considerations

### Sliding Window and Multiprocessing
Measures like `c_v`, `c_uci`, and `c_npmi` use sliding windows over raw text. This is computationally intensive. Gensim uses `ParallelWordOccurrenceAccumulator` to distribute this work across multiple CPU cores [gensim/topic_coherence/text_analysis.py:501-505]().

The `processes` parameter in `CoherenceModel` controls parallelism:
- `processes=-1` (default): Uses `num_cpus - 1` [gensim/models/coherencemodel.py:160-161]().
- `processes=1`: Runs in serial mode using `WordOccurrenceAccumulator` [gensim/topic_coherence/probability_estimation.py:151-152]().

### Memory Efficiency
`CorpusAccumulator` is used for `u_mass` and operates directly on a BoW corpus, which is generally more memory-efficient than storing raw text strings for sliding windows [gensim/topic_coherence/probability_estimation.py:75]().

## Advanced Features

### Per-Topic Coherence
Users can retrieve the coherence score for each individual topic using `get_coherence_per_topic()` [gensim/models/coherencemodel.py:550]().

### Standard Deviation and Support
Confirmation measures can return standard deviation and support (number of pairwise comparisons) by setting `with_std=True` and `with_support=True` [gensim/topic_coherence/direct_confirmation_measure.py:30-35]().

### Indirect Confirmation Advantage
Indirect measures (like `c_v`) can capture semantic support even if words are seldom mentioned together, by correlating their relationships with other words in the vocabulary [gensim/topic_coherence/indirect_confirmation_measure.py:11-16]().

Sources:
- [gensim/models/coherencemodel.py]()
- [gensim/topic_coherence/text_analysis.py]()
- [gensim/topic_coherence/probability_estimation.py]()
- [gensim/topic_coherence/direct_confirmation_measure.py]()
- [gensim/topic_coherence/indirect_confirmation_measure.py]()

---

# Page: Poincaré Embeddings and Translation Matrix

# Poincaré Embeddings and Translation Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/Poincare Evaluation.ipynb](docs/notebooks/Poincare Evaluation.ipynb)
- [docs/notebooks/Poincare Tutorial.ipynb](docs/notebooks/Poincare Tutorial.ipynb)
- [docs/notebooks/Tensorboard_visualizations.ipynb](docs/notebooks/Tensorboard_visualizations.ipynb)
- [docs/notebooks/poincare/data/wordnet_mammal_hypernyms.tsv](docs/notebooks/poincare/data/wordnet_mammal_hypernyms.tsv)
- [docs/notebooks/poincare/poincare_burn_in_eps.patch](docs/notebooks/poincare/poincare_burn_in_eps.patch)
- [docs/notebooks/poincare/poincare_numpy.patch](docs/notebooks/poincare/poincare_numpy.patch)
- [docs/notebooks/translation_matrix.ipynb](docs/notebooks/translation_matrix.ipynb)
- [gensim/corpora/__init__.py](gensim/corpora/__init__.py)
- [gensim/corpora/sharded_corpus.py](gensim/corpora/sharded_corpus.py)
- [gensim/models/poincare.py](gensim/models/poincare.py)
- [gensim/models/translation_matrix.py](gensim/models/translation_matrix.py)
- [gensim/parsing/__init__.py](gensim/parsing/__init__.py)
- [gensim/parsing/porter.py](gensim/parsing/porter.py)
- [gensim/parsing/preprocessing.py](gensim/parsing/preprocessing.py)
- [gensim/test/test_data/EN.1-10.cbow1_wind5_hs0_neg10_size300_smpl1e-05.txt](gensim/test/test_data/EN.1-10.cbow1_wind5_hs0_neg10_size300_smpl1e-05.txt)
- [gensim/test/test_data/IT.1-10.cbow1_wind5_hs0_neg10_size300_smpl1e-05.txt](gensim/test/test_data/IT.1-10.cbow1_wind5_hs0_neg10_size300_smpl1e-05.txt)
- [gensim/test/test_data/OPUS_en_it_europarl_train_one2ten.txt](gensim/test/test_data/OPUS_en_it_europarl_train_one2ten.txt)
- [gensim/test/test_data/alldata-id-10.txt](gensim/test/test_data/alldata-id-10.txt)
- [gensim/test/test_data/large_tag_doc_10_iter50](gensim/test/test_data/large_tag_doc_10_iter50)
- [gensim/test/test_data/poincare_test_3.4.0](gensim/test/test_data/poincare_test_3.4.0)
- [gensim/test/test_data/small_tag_doc_5_iter50](gensim/test/test_data/small_tag_doc_5_iter50)
- [gensim/test/test_parsing.py](gensim/test/test_parsing.py)
- [gensim/test/test_poincare.py](gensim/test/test_poincare.py)
- [gensim/test/test_sharded_corpus.py](gensim/test/test_sharded_corpus.py)
- [gensim/test/test_translation_matrix.py](gensim/test/test_translation_matrix.py)

</details>



This section covers advanced vector space models in Gensim designed for specialized data structures and cross-lingual applications. It focuses on the `PoincareModel` for learning hierarchical representations and the `TranslationMatrix` for mapping between different embedding spaces.

## Poincaré Embeddings

Poincaré embeddings are a method for learning hierarchical representations of symbolic data in hyperbolic space. Unlike traditional Euclidean embeddings (like Word2Vec), hyperbolic space can efficiently represent tree-like structures with low dimensionality because the distance in the Poincaré disk grows exponentially toward the boundary [gensim/models/poincare.py:8-12]().

### Implementation Detail

The `PoincareModel` uses the Poincaré ball model to represent nodes. It is primarily used for Directed Acyclic Graphs (DAGs) and transitive closures of relations [gensim/models/poincare.py:14-16]().

**Key Classes and Functions:**
*   `PoincareModel`: The main class for training and using embeddings [gensim/models/poincare.py:69-91]().
*   `PoincareKeyedVectors`: A specialized container for Poincaré vectors, providing distance and similarity measures specific to hyperbolic space [gensim/models/poincare.py:85-88]().
*   `PoincareRelations`: A utility to stream relations from a file (e.g., CSV or TSV) [gensim/models/poincare.py:137-143]().

### Training Workflow

Training involves optimizing the distance between connected nodes while pushing apart negatively sampled nodes.

1.  **Vocabulary Building**: The model identifies unique nodes from the `train_data` and tracks node relations in `self.node_relations` [gensim/models/poincare.py:151-152]().
2.  **Burn-in Phase**: Initial training with a lower learning rate (`burn_in_alpha`) to stabilize the vectors before full training [gensim/models/poincare.py:115-118]().
3.  **Optimization**: Uses Riemannian Stochastic Gradient Descent (RSGD) to update vectors while ensuring they remain within the Poincaré unit ball (norm < 1) [gensim/models/poincare.py:92-112]().

### System Architecture: Poincaré Model

The following diagram illustrates the flow from raw hierarchical relations to the trained hyperbolic vector space.

**Poincaré Training Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PoincareRelations (File/Iterable)"] --> B["Relation Pairs (u, v)"]
    end

    subgraph "Code Entity Space"
        B --> C["PoincareModel.build_vocab()"]
        C --> D["PoincareKeyedVectors (kv)"]
        D --> E["PoincareModel.train()"]
        E --> F["NegativesBuffer"]
        F --> E
        E --> G["Riemannian SGD Update"]
        G --> D
    end

    subgraph "Output"
        D --> H["Hyperbolic Distances / Similarities"]
    end
```
**Sources:** [gensim/models/poincare.py:69-165](), [gensim/models/poincare.py:149-154]()

---

## Translation Matrix

The `TranslationMatrix` model produces a mapping between two different vector spaces (e.g., English word vectors to Italian word vectors). This is achieved by learning a transformation matrix $W$ such that $Wx \approx z$, where $x$ is a source vector and $z$ is its corresponding target vector [gensim/models/translation_matrix.py:4-9]().

### Core Components

*   **`Space`**: An auxiliary class that stores word vectors and their corresponding labels for a specific language [gensim/models/translation_matrix.py:108-128]().
*   **`TranslationMatrix`**: Learns the mapping between a source `Space` and a target `Space` using a set of provided word pairs [gensim/models/translation_matrix.py:168-176]().
*   **`BackMappingTranslationMatrix`**: A specialized version used for mapping between `Doc2Vec` models or mapping target vectors back to a source space [gensim/models/translation_matrix.py:61-81]().

### Cross-Lingual Mapping Process

1.  **Input**: Two sets of pre-trained `KeyedVectors` and a "seed" lexicon of word pairs [gensim/models/translation_matrix.py:21-36]().
2.  **Training**: The model solves a least-squares problem to find the matrix $W$ that minimizes the distance between the transformed source vectors and the target vectors [docs/notebooks/translation_matrix.ipynb:21-23]().
3.  **Translation**: For a new source word, the model computes the product $Wx$. It then performs a nearest-neighbor search in the target `KeyedVectors` to find the most similar translated terms [gensim/models/translation_matrix.py:172-173]().

### Data Flow: Vector Space Translation

This diagram shows how the `TranslationMatrix` bridges two distinct `KeyedVectors` instances.

**Translation Matrix Data Flow**
```mermaid
graph LR
    subgraph "Source Space"
        S_KV["KeyedVectors (Source)"] --> S_SP["Space.build()"]
    end

    subgraph "Translation Engine"
        S_SP --> TM["TranslationMatrix.train()"]
        LEX["Seed Lexicon (Word Pairs)"] --> TM
        TM --> W["Translation Matrix (W)"]
    end

    subgraph "Target Space"
        T_KV["KeyedVectors (Target)"] --> T_SP["Space.build()"]
        T_SP --> TM
    end

    subgraph "Inference"
        W --> TRANS["TranslationMatrix.translate()"]
        NEW_V["New Source Vector (x)"] --> TRANS
        TRANS --> RES["Target Neighbors (z ≈ Wx)"]
    end
```
**Sources:** [gensim/models/translation_matrix.py:129-161](), [gensim/models/translation_matrix.py:168-198](), [gensim/test/test_translation_matrix.py:36-40]()

---

## Evaluation and Utilities

### Poincaré Evaluation
Gensim provides specific metrics for evaluating the quality of hierarchical embeddings:
*   **Reconstruction**: Measures how well the hierarchy can be reconstructed from the embeddings [docs/notebooks/Poincare Evaluation.ipynb:21]().
*   **Link Prediction**: Evaluates the model's ability to predict missing relations in the graph [docs/notebooks/Poincare Evaluation.ipynb:22]().
*   **Lexical Entailment**: Uses datasets like HyperLex to test if the embeddings capture "is-a" relationships [docs/notebooks/Poincare Evaluation.ipynb:24]().

### Sharded Corpus for Large Scale Data
For training models on datasets that do not fit in memory, Gensim utilizes `ShardedCorpus`. This class stores data in separate files (shards) on disk and reads them on demand, which is particularly useful for iterative SGD training [gensim/corpora/sharded_corpus.py:9-18]().

**Key Features of `ShardedCorpus`:**
*   Supports both dense (NumPy ndarray) and sparse (SciPy CSR) serialization [gensim/corpora/sharded_corpus.py:116-123]().
*   Implements `__getitem__` to transparently handle shard swapping during retrieval [gensim/corpora/sharded_corpus.py:144-148]().
*   Allows retrieving data as standard Python lists or Gensim-style sparse vectors [gensim/corpora/sharded_corpus.py:97-104]().

**Sources:** [gensim/corpora/sharded_corpus.py:43-148](), [docs/notebooks/Poincare Evaluation.ipynb:10-26]()

---

# Page: Integration and Extensions

# Integration and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/notebooks/distributed.md](docs/notebooks/distributed.md)
- [docs/src/_index.rst.unused](docs/src/_index.rst.unused)
- [docs/src/distributed.rst](docs/src/distributed.rst)
- [docs/src/gallery/core/run_corpora_and_vector_spaces.py](docs/src/gallery/core/run_corpora_and_vector_spaces.py)
- [docs/src/intro.rst](docs/src/intro.rst)
- [gensim/models/lda_dispatcher.py](gensim/models/lda_dispatcher.py)
- [gensim/models/lda_worker.py](gensim/models/lda_worker.py)
- [gensim/models/lsi_dispatcher.py](gensim/models/lsi_dispatcher.py)
- [gensim/models/lsi_worker.py](gensim/models/lsi_worker.py)
- [gensim/nosy.py](gensim/nosy.py)

</details>



This page documents the various integration points and extensions that Gensim provides to connect with other libraries, frameworks, and external tools. Understanding these integration capabilities allows you to leverage Gensim's vector space models and topic modeling functionality within broader machine learning pipelines and distributed computing environments.

## Overview of Integration Capabilities

Gensim offers three main types of integration capabilities:

1.  **scikit-learn API compatibility** - Allows Gensim models to be used within scikit-learn pipelines.
2.  **External tool wrappers** - Provides interfaces to use external NLP tools (like Mallet or FastText) within Gensim.
3.  **Distributed computing** - Supports parallel processing for computationally intensive tasks via a Pyro4-based architecture.
4.  **Data Downloader API** - Facilitates easy access to pre-trained models and corpora.

```mermaid
flowchart TD
    subgraph "Core Gensim"
        [gensim.models.word2vec.Word2Vec] --> [gensim.models.keyedvectors.KeyedVectors]
        [gensim.corpora.dictionary.Dictionary] --> [gensim.interfaces.CorpusABC]
    end
    
    subgraph "Integration Layer"
        [gensim.sklearn_api.ldamodel.LdaTransformer] --> ScikitLearn["scikit-learn Pipelines"]
        [gensim.models.fasttext.FastText] --> Wrappers["External Tool Wrappers"]
        [gensim.models.lda_dispatcher.Dispatcher] --> Distributed["Distributed Computing"]
    end
    
    subgraph "External Ecosystem"
        ScikitLearn --> "GridSearchCV / Pipeline"
        Wrappers --> "Facebook FastText / Mallet / VowpalWabbit"
        Distributed --> "Pyro4 Cluster"
    end
```

Sources: [README.md:26-42](), [docs/src/intro.rst:16-24]()

## scikit-learn Integration

Gensim provides scikit-learn API compatibility through wrapper classes in the `gensim.sklearn_api` module. These wrappers implement the standard `fit` and `transform` methods, allowing Gensim's topic models and transformations to be embedded directly into `sklearn.pipeline.Pipeline` objects.

For details, see [scikit-learn Integration](#4.1).

### Key Features
*   **Pipeline Compatibility**: Use `LdaTransformer`, `LsiTransformer`, or `W2VTransformer` as steps in a scikit-learn pipeline.
*   **Hyperparameter Tuning**: Optimize Gensim model parameters (like the number of topics or window size) using `GridSearchCV`.
*   **Format Conversion**: Utilities like `glove2word2vec` allow importing external formats into Gensim's native `KeyedVectors` structure.

Sources: [README.md:31-35](), [docs/src/intro.rst:37-40]()

## External Tool Wrappers

Gensim acts as a bridge to several industry-standard NLP tools. These wrappers allow users to benefit from the performance of specialized C++ or Java implementations while maintaining the flexibility of the Gensim Python API.

For details, see [External Tool Wrappers](#4.2).

### FastText Integration
Gensim provides both a native implementation of FastText and a wrapper for the original Facebook C++ executable. FastText is unique in its ability to handle Out-of-Vocabulary (OOV) words by representing words as bags of character n-grams.

### Mallet and VowpalWabbit
*   **MALLET**: A Java-based package for statistical natural language processing. Gensim's `LdaMallet` wrapper (now in maintenance) historically provided a high-performance alternative to the native variational Bayes LDA.
*   **VowpalWabbit**: A fast out-of-core learning system. Gensim provides scripts to convert corpora into the VW format.

### Data Downloader API
Gensim includes a `gensim.downloader` module that provides a simple API to download and load pre-trained models (like GloVe or Word2Vec) and corpora (like Wikipedia or Common Crawl).

Sources: [docs/src/intro.rst:16-21](), [README.md:126-136]()

## Distributed Computing

For very large corpora, Gensim supports distributed computing to accelerate Latent Semantic Analysis (LSA/LSI) and Latent Dirichlet Allocation (LDA). This is achieved through a dispatcher-worker architecture using the `Pyro4` library.

For details, see [Distributed Computing](#4.3).

### Distributed Architecture
The system relies on three main components:
1.  **Nameserver**: A `Pyro4` nameserver that tracks available objects.
2.  **Workers**: Processes (`lsi_worker.py`, `lda_worker.py`) that perform the actual E-step (inference) on chunks of data.
3.  **Dispatcher**: A central process (`lsi_dispatcher.py`, `lda_dispatcher.py`) that manages the job queue and merges partial results (M-step).

```mermaid
flowchart LR
    subgraph "Master Node"
        [gensim.models.lda_dispatcher.Dispatcher] -- "distributes jobs" --> Queue["Pyro4 Job Queue"]
    end
    
    subgraph "Worker Nodes"
        Queue -- "fetch" --> [gensim.models.lda_worker.Worker_1]
        Queue -- "fetch" --> [gensim.models.lda_worker.Worker_2]
        Queue -- "fetch" --> [gensim.models.lda_worker.Worker_N]
    end
    
    [gensim.models.lda_worker.Worker_1] -- "returns state" --> [gensim.models.lda_dispatcher.Dispatcher]
```

### Shared-Memory Parallelism
In addition to cluster-based distribution, Gensim provides `LdaMulticore`, which uses Python's `multiprocessing` to parallelize LDA training across all cores of a single machine without requiring `Pyro4`.

Sources: [gensim/models/lsi_dispatcher.py:7-55](), [gensim/models/lda_dispatcher.py:7-57](), [gensim/models/lda_worker.py:7-54](), [docs/src/distributed.rst:52-85]()

## Summary of Integration Points

| Feature | Code Location | Dependency |
| :--- | :--- | :--- |
| **Scikit-learn API** | `gensim/sklearn_api/` | `scikit-learn` |
| **Distributed LSI** | `gensim/models/lsi_dispatcher.py` | `Pyro4` |
| **Distributed LDA** | `gensim/models/lda_dispatcher.py` | `Pyro4` |
| **FastText** | `gensim/models/fasttext.py` | `Cython` |
| **Data Downloader** | `gensim/downloader.py` | `requests` |

Sources: [gensim/models/lsi_dispatcher.py:19-22](), [gensim/models/lda_dispatcher.py:20-22](), [README.md:36-42]()

---

# Page: scikit-learn Integration

# scikit-learn Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/auto_examples/core/images/sphx_glr_run_topics_and_transformations_001.png](docs/src/auto_examples/core/images/sphx_glr_run_topics_and_transformations_001.png)
- [docs/src/auto_examples/core/images/thumb/sphx_glr_run_topics_and_transformations_thumb.png](docs/src/auto_examples/core/images/thumb/sphx_glr_run_topics_and_transformations_thumb.png)
- [docs/src/auto_examples/core/run_topics_and_transformations.ipynb](docs/src/auto_examples/core/run_topics_and_transformations.ipynb)
- [docs/src/auto_examples/core/run_topics_and_transformations.rst](docs/src/auto_examples/core/run_topics_and_transformations.rst)
- [docs/src/gallery/core/run_topics_and_transformations.py](docs/src/gallery/core/run_topics_and_transformations.py)
- [gensim/models/bm25model.py](gensim/models/bm25model.py)
- [gensim/scripts/glove2word2vec.py](gensim/scripts/glove2word2vec.py)
- [gensim/scripts/word2vec2tensor.py](gensim/scripts/word2vec2tensor.py)
- [gensim/test/test_data/test_glove.txt](gensim/test/test_data/test_glove.txt)
- [gensim/test/test_glove2word2vec.py](gensim/test/test_glove2word2vec.py)

</details>



## Purpose and Scope

This document describes the scikit-learn integration in Gensim, which provides a compatibility layer allowing Gensim models to be used within scikit-learn workflows. This integration enables the use of Gensim models in scikit-learn `Pipeline` objects, `GridSearchCV` for hyperparameter tuning, and cross-validation routines. Additionally, this page covers utility scripts for converting between various vector formats, such as GloVe, Word2Vec, and TensorBoard-compatible TSV files.

## Overview

The scikit-learn integration module implements wrapper classes that adapt Gensim models to conform to scikit-learn's estimator and transformer interfaces. These wrappers follow scikit-learn's API conventions, implementing methods like `fit()`, `transform()`, and `fit_transform()`.

### Integration Architecture

The following diagram illustrates how Gensim models are wrapped to interact with the scikit-learn ecosystem.

```mermaid
graph LR
    subgraph "Gensim Models"
        GM1["Word2Vec"]
        GM2["Doc2Vec"]
        GM3["LdaModel"]
        GM4["LsiModel"]
        GM5["TfidfModel"]
    end
    
    subgraph "Sklearn API Wrappers (gensim.sklearn_api)"
        W1["W2VTransformer"]
        W2["D2VTransformer"]
        W3["LdaTransformer"]
        W4["LsiTransformer"]
        W5["TfidfTransformer"]
    end
    
    subgraph "Scikit-learn Ecosystem"
        SKL1["sklearn.pipeline.Pipeline"]
        SKL2["sklearn.model_selection.GridSearchCV"]
        SKL3["Classifiers (SVM, RandomForest)"]
    end
    
    GM1 --> W1
    GM2 --> W2
    GM3 --> W3
    GM4 --> W4
    GM5 --> W5
    
    W1 --> SKL1
    W2 --> SKL1
    W3 --> SKL1
    W4 --> SKL1
    W5 --> SKL1
    
    SKL1 --> SKL2
    SKL1 --> SKL3
```

**Diagram Title: Integration Flow from Gensim Models to Scikit-learn Ecosystem**

Sources: `docs/src/gallery/core/run_topics_and_transformations.py`, `gensim/models/bm25model.py:26-31`

## Wrapper Classes and Implementation

The scikit-learn integration is primarily implemented through transformer classes that inherit from scikit-learn base classes (typically via a `BaseSklearnWrapper`). These classes manage the lifecycle of an underlying Gensim model while exposing the standard `fit`/`transform` API.

### Class Hierarchy

```mermaid
classDiagram
    class TransformationABC {
        <<interface>>
        +__getitem__(bow)
    }
    class BM25ABC {
        <<abstract>>
        +avgdl
        +idfs
        +precompute_idfs()
    }
    class OkapiBM25Model {
        +k1
        +b
        +epsilon
        +fit(corpus)
    }
    
    TransformationABC <|-- BM25ABC
    BM25ABC <|-- OkapiBM25Model
```

**Diagram Title: Transformation Interface Hierarchy in Gensim**

Sources: `gensim/models/bm25model.py:26-31`(), `gensim/models/bm25model.py:143-166`()

### Key Implementation Details

1.  **Transformation Interface**: Most Gensim models implement `interfaces.TransformationABC` [gensim/models/bm25model.py:26-31](), which defines the `__getitem__` method [gensim/models/bm25model.py:119-141](). This method allows models to be applied to a single document or an entire corpus.
2.  **On-the-fly Conversion**: When a model is applied to a corpus via `model[corpus]`, Gensim creates a wrapper around the document stream. Conversions are performed on-the-fly during iteration to maintain memory independence [docs/src/gallery/core/run_topics_and_transformations.py:118-125]().
3.  **Model Persistence**: Wrapper classes support `save()` and `load()` methods for serialization [docs/src/gallery/core/run_topics_and_transformations.py:154-161]().

## Format Conversion Utilities

Gensim provides several scripts to bridge the gap between different vector space model formats, facilitating interoperability with external tools like GloVe and TensorFlow.

### GloVe to Word2Vec Conversion

The `glove2word2vec` script converts Stanford GloVe text files into the standard Word2Vec format. The primary difference is that Word2Vec files include a header line indicating the number of vectors and their dimensionality [gensim/scripts/glove2word2vec.py:9-12]().

*   **Function**: `glove2word2vec(glove_input_file, word2vec_output_file)` [gensim/scripts/glove2word2vec.py:93-114]()
*   **Mechanism**: It utilizes `KeyedVectors.load_word2vec_format` with `no_header=True` to ingest GloVe data and then saves it using `save_word2vec_format` [gensim/scripts/glove2word2vec.py:109-113]().

### Word2Vec to TensorBoard Conversion

The `word2vec2tensor` script converts word vectors into TSV files compatible with the TensorFlow Embedding Projector [gensim/scripts/word2vec2tensor.py:10-12]().

*   **Function**: `word2vec2tensor(word2vec_model_path, tensor_filename, binary=False)` [gensim/scripts/word2vec2tensor.py:53-80]()
*   **Outputs**:
    *   `_tensor.tsv`: Contains the raw vector weights [gensim/scripts/word2vec2tensor.py:69-76]().
    *   `_metadata.tsv`: Contains the corresponding words/labels [gensim/scripts/word2vec2tensor.py:70-74]().

### Conversion Workflow

```mermaid
flowchart TD
    subgraph "External Formats"
        Glove["GloVe Text File"]
        TF["TensorBoard Projector"]
    end

    subgraph "Gensim Internal / Word2Vec"
        W2V["Word2Vec Format (KeyedVectors)"]
    end

    Glove -- "glove2word2vec.py" --> W2V
    W2V -- "word2vec2tensor.py" --> TF
    
    W2V -- "KeyedVectors.load_word2vec_format" --> KV["Gensim KeyedVectors Object"]
```

**Diagram Title: Vector Format Conversion Pipeline**

Sources: `gensim/scripts/glove2word2vec.py:93-114`(), `gensim/scripts/word2vec2tensor.py:53-80`()

## Technical Considerations

### Memory and Streaming
Gensim is designed for memory independence, meaning it processes corpora as streams [docs/src/gallery/core/run_topics_and_transformations.py:118-125](). However, scikit-learn's `fit` and `transform` methods often expect `numpy` arrays or lists, which may require loading data into memory. Users should be cautious when using the scikit-learn wrappers with very large datasets that exceed RAM.

### Chaining Transformations
Transformations can be chained (e.g., Bag-of-Words -> TF-IDF -> LSI). In Gensim, this is achieved by passing the output of one model as the input to the next [docs/src/gallery/core/run_topics_and_transformations.py:127-131](). When using the scikit-learn integration, this is handled naturally by the `sklearn.pipeline.Pipeline` [docs/src/gallery/core/run_topics_and_transformations.py:127-131]().

### Statistics Precomputation
Models like `OkapiBM25Model` precompute corpus-wide statistics such as Inverse Document Frequency (IDF) and Average Document Length (`avgdl`) during the initialization or `fit` phase [gensim/models/bm25model.py:32-56]().

Sources:
- `gensim/scripts/word2vec2tensor.py:10-80`
- `gensim/scripts/glove2word2vec.py:9-114`
- `gensim/models/bm25model.py:26-141`
- `docs/src/gallery/core/run_topics_and_transformations.py:70-161`

---

# Page: External Tool Wrappers

# External Tool Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/WMD_tutorial.ipynb](docs/notebooks/WMD_tutorial.ipynb)
- [docs/notebooks/Word2Vec_FastText_Comparison.ipynb](docs/notebooks/Word2Vec_FastText_Comparison.ipynb)
- [docs/notebooks/Wordrank_comparisons.ipynb](docs/notebooks/Wordrank_comparisons.ipynb)
- [docs/notebooks/downloader_api_tutorial.ipynb](docs/notebooks/downloader_api_tutorial.ipynb)
- [docs/notebooks/nmslibtutorial.ipynb](docs/notebooks/nmslibtutorial.ipynb)
- [docs/src/auto_examples/howtos/run_downloader_api.rst](docs/src/auto_examples/howtos/run_downloader_api.rst)
- [docs/src/downloader.rst](docs/src/downloader.rst)
- [docs/src/scripts/segment_wiki.rst](docs/src/scripts/segment_wiki.rst)
- [gensim/corpora/wikicorpus.py](gensim/corpora/wikicorpus.py)
- [gensim/downloader.py](gensim/downloader.py)
- [gensim/scripts/benchmark.py](gensim/scripts/benchmark.py)
- [gensim/scripts/make_wiki.py](gensim/scripts/make_wiki.py)
- [gensim/scripts/make_wiki_online.py](gensim/scripts/make_wiki_online.py)
- [gensim/scripts/make_wiki_online_nodebug.py](gensim/scripts/make_wiki_online_nodebug.py)
- [gensim/scripts/make_wikicorpus.py](gensim/scripts/make_wikicorpus.py)
- [gensim/scripts/segment_wiki.py](gensim/scripts/segment_wiki.py)
- [gensim/scripts/word2vec_standalone.py](gensim/scripts/word2vec_standalone.py)
- [gensim/test/test_api.py](gensim/test/test_api.py)
- [gensim/test/test_scripts.py](gensim/test/test_scripts.py)

</details>



This page describes Gensim's integration with external third-party tools and the specialized scripts provided for large-scale corpus processing, specifically for Wikipedia. It covers the architectural approach for wrapping external executables, the data downloader API for pre-trained models, and the automated pipeline for constructing corpora from MediaWiki dumps.

## Overview

Gensim provides wrappers for external tools like Mallet, FastText, and VowpalWabbit to leverage their specific algorithmic strengths while maintaining the standard Gensim API. Additionally, the library includes a sophisticated pipeline for processing Wikipedia dumps and a downloader utility for accessing public datasets and models.

```mermaid
graph TD
    subgraph "Gensim External Integration"
        API["gensim.downloader"]
        Scripts["gensim.scripts"]
        Wrappers["External Wrappers"]
    end

    subgraph "Data Sources & Tools"
        WikiDump["Wikipedia XML Dump"]
        GensimData["gensim-data (GitHub)"]
        ExtExe["External Executables (Mallet, FastText)"]
    end

    API -- "Downloads" --> GensimData
    Scripts -- "Processes" --> WikiDump
    Wrappers -- "Interfaces" --> ExtExe

    subgraph "Core Entity Mapping"
        WikiCorpus["gensim.corpora.wikicorpus.WikiCorpus"]
        Downloader["gensim.downloader.load"]
        SegmentWiki["gensim.scripts.segment_wiki"]
    end

    Scripts -.-> WikiCorpus
    Scripts -.-> SegmentWiki
    API -.-> Downloader
```

Sources: [gensim/downloader.py:1-52](), [gensim/corpora/wikicorpus.py:9-17](), [gensim/scripts/segment_wiki.py:7-15]()

## Data Downloader API

The `gensim.downloader` module provides a programmatic and CLI-based interface to the [gensim-data](https://github.com/RaRe-Technologies/gensim-data) repository. It handles discovery, downloading, checksum verification, and loading of pre-trained models and datasets.

### Implementation and Data Flow

1.  **Metadata Retrieval**: The API fetches `information.json` from the `DATA_LIST_URL` [gensim/downloader.py:91-91]().
2.  **Storage**: Data is stored by default in `~/gensim-data`, which can be overridden via the `GENSIM_DATA_DIR` environment variable [gensim/downloader.py:76-77]().
3.  **Integrity**: Downloads are verified using MD5 checksums [gensim/downloader.py:168-186]().
4.  **Loading**: The `load()` function returns either a path to the file or an instantiated Gensim object (e.g., `KeyedVectors` for models or an iterable for datasets) [gensim/downloader.py:23-36]().

### Key Functions

| Function | Role |
| :--- | :--- |
| `info(name)` | Returns dictionary of available models/datasets or specific info for `name` [gensim/downloader.py:11-14](). |
| `load(name)` | Downloads (if missing) and returns the requested model/dataset [gensim/downloader.py:21-25](). |
| `_calculate_md5_checksum(fname)` | Internal utility to ensure data integrity [gensim/downloader.py:168-171](). |

Sources: [gensim/downloader.py:1-186](), [gensim/test/test_api.py:13-77]()

## Wikipedia Corpus Pipeline

Gensim provides a robust pipeline for converting raw Wikipedia XML dumps into vector space models. This involves multi-threaded extraction, markup filtering, and dictionary construction.

### Data Extraction Flow

The extraction process is parallelized using `multiprocessing` to handle the high volume of XML data efficiently [gensim/corpora/wikicorpus.py:11-11]().

```mermaid
sequenceDiagram
    participant XML as "Wikipedia XML Dump"
    participant WC as "WikiCorpus (wikicorpus.py)"
    participant Filter as "filter_wiki (Regex Engine)"
    participant Dict as "Dictionary (corpora.dictionary)"

    WC->>XML: iterparse (stream elements)
    XML-->>WC: Raw XML page
    WC->>Filter: filter_wiki(raw_text)
    Note over Filter: Strips templates, tables, <br/>and MediaWiki markup
    Filter-->>WC: Plain Text Tokens
    WC->>Dict: add_documents(tokens)
    Note over Dict: Build token-to-ID mapping
```

### Key Classes and Scripts

*   **`WikiCorpus`**: The primary class for iterating over Wikipedia articles. It uses `extract_pages` and `process_article` internally to yield tokenized documents [gensim/corpora/wikicorpus.py:101-102]().
*   **`filter_wiki`**: Uses a series of regular expressions (`RE_P0` to `RE_P17`) to remove comments, math, tables, and internal MediaWiki links while preserving the descriptive text [gensim/corpora/wikicorpus.py:44-83](), [gensim/corpora/wikicorpus.py:184-201]().
*   **`make_wikicorpus.py`**: A command-line script that automates the creation of a `Dictionary`, `MmCorpus` (Bag-of-Words), and `TfidfModel` from a dump [gensim/scripts/make_wikicorpus.py:10-34]().
*   **`segment_wiki.py`**: Specifically designed to extract plain text and section headers into a JSON-lines format for downstream tasks [gensim/scripts/segment_wiki.py:7-15]().

Sources: [gensim/corpora/wikicorpus.py:37-201](), [gensim/scripts/make_wikicorpus.py:51-109](), [gensim/scripts/segment_wiki.py:73-106]()

## External Tool Interfacing

Gensim provides wrappers that bridge the gap between Python and external binaries.

### FastText and Word2Vec Standalone

While Gensim has native FastText and Word2Vec implementations, it provides scripts and wrappers to interface with the original C/C++ implementations for benchmarking and compatibility.

*   **`word2vec_standalone.py`**: Reproduces the behavior of the original Google C tool, allowing training of Skip-gram and CBOW models directly from the command line [gensim/scripts/word2vec_standalone.py:8-51]().
*   **FastText Integration**: Wrappers allow training using the `fastText` binary and loading the resulting `.vec` or `.bin` files into `KeyedVectors` [docs/notebooks/Word2Vec_FastText_Comparison.ipynb:165-181]().

### Benchmark and Evaluation Scripts

Gensim includes utility scripts to compare the performance of native implementations against external tools:

*   **`benchmark.py`**: A template script for timing training iterations and measuring peak RAM usage across different models like `FastText`, `Word2Vec`, and `Doc2Vec` [gensim/scripts/benchmark.py:6-36]().
*   **Evaluation Notebooks**: Detailed comparisons (e.g., `Wordrank_comparisons.ipynb`) demonstrate how to evaluate Gensim-trained models against external embeddings using analogical reasoning and similarity tasks [docs/notebooks/Wordrank_comparisons.ipynb:7-13]().

Sources: [gensim/scripts/word2vec_standalone.py:65-143](), [gensim/scripts/benchmark.py:23-36](), [docs/notebooks/Word2Vec_FastText_Comparison.ipynb:149-181]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/atmodel_prediction_tutorial.ipynb](docs/notebooks/atmodel_prediction_tutorial.ipynb)
- [docs/src/dist_lsi.rst](docs/src/dist_lsi.rst)
- [docs/src/models/atmodel.rst](docs/src/models/atmodel.rst)
- [docs/src/models/lda_dispatcher.rst](docs/src/models/lda_dispatcher.rst)
- [docs/src/models/lda_worker.rst](docs/src/models/lda_worker.rst)
- [docs/src/models/ldamulticore.rst](docs/src/models/ldamulticore.rst)
- [docs/src/models/lsi_dispatcher.rst](docs/src/models/lsi_dispatcher.rst)
- [docs/src/models/lsi_worker.rst](docs/src/models/lsi_worker.rst)
- [docs/src/wiki.rst](docs/src/wiki.rst)
- [gensim/models/atmodel.py](gensim/models/atmodel.py)
- [gensim/models/lda_dispatcher.py](gensim/models/lda_dispatcher.py)
- [gensim/models/lda_worker.py](gensim/models/lda_worker.py)
- [gensim/models/ldamulticore.py](gensim/models/ldamulticore.py)
- [gensim/models/lsi_dispatcher.py](gensim/models/lsi_dispatcher.py)
- [gensim/models/lsi_worker.py](gensim/models/lsi_worker.py)
- [gensim/test/test_atmodel.py](gensim/test/test_atmodel.py)

</details>



This page explains Gensim's distributed computing capabilities, which allow computationally intensive models to be trained across multiple machines or cores. Distributed computing in Gensim is primarily implemented for two model types: Latent Dirichlet Allocation (LDA) and Latent Semantic Indexing (LSI). Additionally, Gensim provides `LdaMulticore` for shared-memory parallelism on a single machine.

## Overview

Gensim's distributed computing framework follows a master-worker architecture for cluster-wide scaling, primarily using the Pyro4 (Python Remote Objects) library for network communication. For single-machine scaling, it uses a process-pool approach.

```mermaid
flowchart TD
    subgraph "Distributed Computing Architecture (Pyro4)"
        NS["Pyro4 Nameserver"]
        
        subgraph "Dispatcher (Master Node)"
            DISP["Dispatcher Class"]
            JQ["Queue.Queue (MAX_JOBS_QUEUE)"]
        end
        
        subgraph "Worker Node A"
            W1["lda_worker.Worker"]
            W2["lda_worker.Worker"]
        end
        
        subgraph "Worker Node B"
            W3["lsi_worker.Worker"]
        end
        
        C["Corpus Iterator"] --> DISP
        DISP <--> NS
        W1 <--> NS
        W2 <--> NS
        W3 <--> NS
        
        DISP --> JQ
        JQ --> W1
        JQ --> W2
        JQ --> W3
        
        W1 -- "LdaState" --> DISP
        W2 -- "LdaState" --> DISP
        W3 -- "Projection" --> DISP
    end
```
Sources: [gensim/models/lda_dispatcher.py:7-48](), [gensim/models/lsi_dispatcher.py:7-47](), [gensim/models/lda_dispatcher.py:76-81]()

## Shared-Memory Parallelism: LdaMulticore

For users on a single multi-core machine, `LdaMulticore` provides a more straightforward alternative to the Pyro4 cluster setup. It utilizes the `multiprocessing` module to parallelize the Expectation-Maximization (EM) steps of the LDA algorithm.

### Key Features
* **Streamed Processing**: Training documents are processed sequentially without requiring random access [gensim/models/ldamulticore.py:16-17]().
* **Constant Memory**: Memory footprint remains independent of the corpus size [gensim/models/ldamulticore.py:17-18]().
* **Worker Optimization**: Optimal performance is typically achieved with `workers` set to the number of physical cores minus one [gensim/models/ldamulticore.py:34-35]().

### Implementation and Data Flow
`LdaMulticore` overrides the `update` method of `LdaModel`. It uses a `multiprocessing.Pool` to distribute chunks of documents to worker processes. Each worker computes "sufficient statistics" (the E-step) for its chunk, which are then merged by the master process to update the model (the M-step).

```mermaid
flowchart LR
    subgraph "LdaMulticore Space"
        CORP["Input Corpus"] --> MASTER["LdaMulticore Instance"]
        MASTER --> POOL["multiprocessing.Pool"]
        POOL --> W1["Worker Process 1"]
        POOL --> W2["Worker Process 2"]
        W1 -- "Sufficient Stats" --> MASTER
        W2 -- "Sufficient Stats" --> MASTER
        MASTER --> STATE["LdaState.sstats"]
    end
```
Sources: [gensim/models/ldamulticore.py:104-113](), [gensim/models/ldamulticore.py:91-93]()

## Cluster Computing Components

Gensim's cluster-based distributed system consists of several specialized scripts and classes:

| Component | Description | Code Entity |
|-----------|-------------|----------------|
| **Dispatcher** | Orchestrates computation by distributing jobs and merging results | `gensim.models.lda_dispatcher.Dispatcher` [gensim/models/lda_dispatcher.py:90-97](), `gensim.models.lsi_dispatcher.Dispatcher` [gensim/models/lsi_dispatcher.py:84-91]() |
| **Worker** | Processes corpus chunks and updates local model parameters | `gensim.models.lda_worker.Worker` [gensim/models/lda_worker.py:81-86](), `gensim.models.lsi_worker.Worker` [gensim/models/lsi_worker.py:76-80]() |
| **State Objects** | Encapsulate model data for transfer and merging | `gensim.models.ldamodel.LdaState` [gensim/models/lda_worker.py:179-180](), `gensim.models.lsimodel.Projection` [gensim/models/lsi_worker.py:165-167]() |

### Dispatcher Logic
The dispatcher manages a `Queue` of jobs. It is initialized with `model_params` which it propagates to all discovered workers via `worker.initialize` [gensim/models/lda_dispatcher.py:120-150]().

* **`putjob(job)`**: Adds a corpus chunk to the queue [gensim/models/lda_dispatcher.py:190-201]().
* **`getstate()`**: This is a blocking call that waits for all workers to finish (`_jobsdone == _jobsreceived`), then requests and merges states from every registered worker [gensim/models/lda_dispatcher.py:204-230]().

### Worker Logic
Workers run in a perpetual loop, requesting jobs from the dispatcher.
* **`requestjob()`**: Calls `dispatcher.getjob()` to retrieve a chunk [gensim/models/lda_worker.py:117-143]().
* **`processjob(job)`**: Performs the heavy lifting. For LDA, this calls `self.model.do_estep(job)` [gensim/models/lda_worker.py:145-160](). For LSI, it calls `self.model.add_documents(job)` [gensim/models/lsi_worker.py:138-152]().

## Configuration and Job Flow

### Network Setup
Distributed mode requires a running Pyro4 nameserver. Discovery is handled by looking for objects with specific prefixes:
* `gensim.lda_worker` [gensim/models/lda_worker.py:78]()
* `gensim.lda_dispatcher` [gensim/models/lda_dispatcher.py:87]()

### Serialization
Gensim relies on the `pickle` serializer for transmitting large NumPy arrays and model states. This must be explicitly enabled:
```bash
export PYRO_SERIALIZERS_ACCEPTED=pickle
export PYRO_SERIALIZER=pickle
```
Sources: [gensim/models/lda_dispatcher.py:24-27](), [gensim/models/lsi_dispatcher.py:23-26]()

### Job Flow Sequence

```mermaid
sequenceDiagram
    participant C as "Client (LdaModel)"
    participant D as "lda_dispatcher.Dispatcher"
    participant W as "lda_worker.Worker"
    
    C->>D: initialize(**model_params)
    D->>W: initialize(id, dispatcher, **model_params)
    loop Document Streaming
        C->>D: putjob(chunk)
    end
    W->>D: getjob(worker_id)
    D-->>W: returns chunk
    W->>W: processjob(chunk) [do_estep]
    W->>D: jobdone(worker_id)
    C->>D: getstate()
    D->>W: getstate()
    W-->>D: returns LdaState
    D->>D: merge states
    D-->>C: final LdaState
```
Sources: [gensim/models/lda_worker.py:117-143](), [gensim/models/lda_dispatcher.py:204-230]()

## Performance Considerations

* **Communication Overhead**: Distributed computing is most effective when the computation time for a `chunksize` of documents significantly exceeds the time to transmit that chunk over the network [gensim/models/lsi_dispatcher.py:72-76]().
* **Memory Management**: In `LdaMulticore`, memory is constant relative to the number of documents, but linear relative to the number of topics and vocabulary size [gensim/models/ldamulticore.py:17-18]().
* **Worker Scaling**: For Wikipedia-scale corpora (e.g., 3.5M documents), using `LdaMulticore` can reduce training time from ~3.5 hours to ~1 hour on a 4-core machine [gensim/models/ldamulticore.py:20-35]().

Sources: [gensim/models/ldamulticore.py:20-35](), [docs/src/wiki.rst:83-89]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/build-wheels.yml](.github/workflows/build-wheels.yml)
- [.github/workflows/installwheel.py](.github/workflows/installwheel.py)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/test_wheel.py](.github/workflows/test_wheel.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [HACKTOBERFEST.md](HACKTOBERFEST.md)
- [ISSUE_TEMPLATE.md](ISSUE_TEMPLATE.md)
- [MANIFEST.in](MANIFEST.in)
- [config.sh](config.sh)
- [continuous_integration/upgrade_pip_py310.py](continuous_integration/upgrade_pip_py310.py)
- [docs/notebooks/Any2Vec_Filebased.ipynb](docs/notebooks/Any2Vec_Filebased.ipynb)
- [docs/src/apiref.rst](docs/src/apiref.rst)
- [docs/src/conf.py](docs/src/conf.py)
- [docs/src/sphinx_rtd_theme/layouthome.html](docs/src/sphinx_rtd_theme/layouthome.html)
- [docs/src/support.rst](docs/src/support.rst)
- [gensim/__init__.py](gensim/__init__.py)
- [gensim/models/__init__.py](gensim/models/__init__.py)
- [gensim/models/rpmodel.py](gensim/models/rpmodel.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides comprehensive information for developers who want to contribute to Gensim. It covers the build system, testing framework, continuous integration pipeline, and guidelines for contributing to the project. For specific details about the inner workings of core components like Word Embeddings or Topic Models, see [Core Components](#2).

## Setting Up Development Environment

To set up a local development environment for Gensim:

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/YOUR-USERNAME/gensim.git
   cd gensim
   ```
   [CONTRIBUTING.md:11-13]()

2. **Install development dependencies**:
   Gensim uses different test extras depending on the operating system.
   ```bash
   pip install -e .[test]      # On Linux/macOS
   pip install -e .[test-win]  # On Windows
   ```
   [CONTRIBUTING.md:18-20](), [setup.py:272-293]()

3. **Install documentation dependencies** (optional):
   ```bash
   pip install -e .[docs]
   ```
   [setup.py:263-270]()

Sources: [CONTRIBUTING.md:11-20](), [setup.py:263-293]()

## Build System Architecture

Gensim's build system is designed to compile high-performance Cython extensions while maintaining compatibility across platforms and Python versions.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build Process"
        setup["setup.py"]
        pyproject["pyproject.toml"]
        manifest["MANIFEST.in"]
        
        cython_check["need_cython()"]
        make_ext["make_c_ext() / make_cpp_ext()"]
        build_ext["CustomBuildExt class"]
        numpy_include["numpy.get_include()"]
        cythonize["Cython.Build.cythonize()"]
    end

    subgraph "Native Extensions"
        c_ext["C Extensions (c_extensions)"]
        cpp_ext["C++ Extensions (cpp_extensions)"]
    end

    setup --> cython_check
    pyproject --> build_ext
    cython_check --> make_ext
    make_ext --> build_ext
    build_ext --> numpy_include
    numpy_include --> cythonize
    cythonize --> c_ext
    cythonize --> cpp_ext
    manifest --> setup
```

The build system revolves around `setup.py`, which defines C and C++ extensions. The `CustomBuildExt` class handles bootstrapping, ensuring `numpy` and `Cython` are available and correctly configured before compilation.

Sources: [setup.py:23-37](), [setup.py:95-125](), [pyproject.toml:1-12](), [MANIFEST.in:1-37]()

### Cython Extensions

Gensim uses Cython to optimize performance-critical code. The extensions are defined in `setup.py`:

| Extension Type | Module Name | Source Path |
| :--- | :--- | :--- |
| **C** | `gensim.models.word2vec_inner` | `gensim/models/word2vec_inner.c` |
| **C** | `gensim.corpora._mmreader` | `gensim/corpora/_mmreader.c` |
| **C** | `gensim.models.fasttext_inner` | `gensim/models/fasttext_inner.c` |
| **C** | `gensim._matutils` | `gensim/_matutils.c` |
| **C** | `gensim.models.nmf_pgd` | `gensim/models/nmf_pgd.c` |
| **C** | `gensim.similarities.fastss` | `gensim/similarities/fastss.c` |
| **C++** | `gensim.models.doc2vec_inner` | `gensim/models/doc2vec_inner.cpp` |
| **C++** | `gensim.models.word2vec_corpusfile` | `gensim/models/word2vec_corpusfile.cpp` |

For details, see [Build System](#5.1).

Sources: [setup.py:23-37]()

## Testing Framework

Gensim has a comprehensive testing infrastructure to ensure code quality across platforms.

### Test Structure

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        pytest["pytest runner"]
        test_dir["gensim/test/"]
        test_data["gensim/test/test_data/"]
    end
    
    subgraph "Base Classes & Utils"
        corpus_case["CorpusTestCase"]
        sim_abc["_TestSimilarityABC"]
        nosy["nosy.py (File Watcher)"]
    end
    
    test_dir --> test_data
    pytest --> test_dir
    test_dir --> corpus_case
    test_dir --> sim_abc
```

The testing framework uses `pytest` to run tests. CI workflows execute tests on Ubuntu, Windows, and macOS for Python versions 3.9 through 3.13.

For details, see [Testing Framework](#5.3).

Sources: [.github/workflows/tests.yml:55-80](), [.github/workflows/build-wheels.yml:57-81](), [MANIFEST.in:1]()

## CI/CD Pipeline

Gensim uses GitHub Actions for continuous integration, linting, and automated wheel distribution.

### CI/CD Workflow

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        push["Push/PR to develop"]
        linters["linters.yml"]
        tests["tests.yml"]
        build_wheels["build-wheels.yml"]
        build_docs["build-docs.yml"]
    end
    
    subgraph "Deployment"
        s3["s3://gensim-wheels/"]
        pypi["PyPI (Release)"]
    end
    
    push --> linters
    linters --> tests
    linters --> build_wheels
    build_wheels --> s3
    build_docs --> build_wheels
```

The pipeline includes:
1. **Linting**: Code style checks using `flake8`. [CONTRIBUTING.md:23]()
2. **Testing**: Matrix testing across OS and Python versions. [.github/workflows/tests.yml:62-77]()
3. **Wheel Building**: Using `cibuildwheel` for multiple architectures (x86_64, aarch64, arm64). [.github/workflows/build-wheels.yml:38-48]()
4. **Documentation**: Automated Sphinx builds. [.github/workflows/build-docs.yml:42-45]()

For details, see [CI/CD Pipeline](#5.2).

Sources: [.github/workflows/tests.yml:1-11](), [.github/workflows/build-wheels.yml:1-56](), [.github/workflows/build-docs.yml:9-10]()

## Documentation System

Gensim uses Sphinx to generate documentation from RST files and Python docstrings.

- **Configuration**: Managed in `docs/src/conf.py`. [docs/src/conf.py:1-21]()
- **Theme**: Uses `sphinx_rtd_theme`. [docs/src/conf.py:24]()
- **Extensions**: Includes `autodoc`, `napoleon`, and `sphinx_gallery`. [docs/src/conf.py:28-34]()

To build documentation locally:
```bash
python setup.py build_ext --inplace
make -C docs/src clean html
```
[CONTRIBUTING.md:24](), [.github/workflows/tests.yml:52-53]()

Sources: [docs/src/conf.py:24-34](), [CONTRIBUTING.md:24]()

## Contribution Guidelines

### Development Workflow
1. Fork the repository and create a branch from `develop`. [CONTRIBUTING.md:11-13]()
2. Implement changes and add unit tests in `gensim/test/`. [CONTRIBUTING.md:21-25]()
3. Verify PEP8 compliance: `flake8 --ignore E12,W503 --max-line-length 120 --show-source gensim`. [CONTRIBUTING.md:23]()
4. Submit a Pull Request with a clear description and reference to any fixed issues. [CONTRIBUTING.md:27-30]()

### Versioning
The project version is maintained in `gensim/__init__.py`.
- **Current Version**: 4.4.0 [gensim/__init__.py:7]()

Sources: [CONTRIBUTING.md:11-30](), [gensim/__init__.py:7]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/src/apiref.rst](docs/src/apiref.rst)
- [docs/src/conf.py](docs/src/conf.py)
- [gensim/__init__.py](gensim/__init__.py)
- [gensim/_matutils.pyx](gensim/_matutils.pyx)
- [gensim/models/__init__.py](gensim/models/__init__.py)
- [gensim/models/doc2vec_corpusfile.pyx](gensim/models/doc2vec_corpusfile.pyx)
- [gensim/models/doc2vec_inner.pxd](gensim/models/doc2vec_inner.pxd)
- [gensim/models/doc2vec_inner.pyx](gensim/models/doc2vec_inner.pyx)
- [gensim/models/fasttext_corpusfile.pyx](gensim/models/fasttext_corpusfile.pyx)
- [gensim/models/fasttext_inner.pxd](gensim/models/fasttext_inner.pxd)
- [gensim/models/fasttext_inner.pyx](gensim/models/fasttext_inner.pyx)
- [gensim/models/rpmodel.py](gensim/models/rpmodel.py)
- [gensim/models/word2vec_corpusfile.pxd](gensim/models/word2vec_corpusfile.pxd)
- [gensim/models/word2vec_corpusfile.pyx](gensim/models/word2vec_corpusfile.pyx)
- [gensim/models/word2vec_inner.pxd](gensim/models/word2vec_inner.pxd)
- [setup.py](setup.py)

</details>



The Gensim build system manages the compilation and packaging of the library, with a focus on optimizing performance-critical code through Cython extensions. This document explains how the build system works, including the compilation of Cython code, management of binary extensions, and the distribution process.

For information about the continuous integration and delivery pipeline, see [CI/CD Pipeline]().

## Architecture Overview

The build system is centered around `setup.py`, which orchestrates the entire build process. It manages the translation of Cython (`.pyx`) files to C/C++ code, which is then compiled into binary extensions. These extensions provide significant performance improvements for computationally intensive operations in Gensim, such as the inner loops of Word2Vec and FastText training.

### High-Level Build Architecture

```mermaid
graph TD
    subgraph "Source Code"
        Python["Python Files (.py)"]
        Cython["Cython Files (.pyx)"]
        Headers["Header Files (.h/.pxd)"]
    end
    
    subgraph "Build System Components"
        SetupPy["setup.py"]
        CustomBuildExt["CustomBuildExt"]
        CythonProc["Cython Processor"]
    end
    
    subgraph "Generated Code"
        CFiles["C Files (.c)"]
        CppFiles["C++ Files (.cpp)"]
    end
    
    subgraph "Compiled Extensions"
        SoFiles["Shared Objects (.so/.pyd)"]
    end
    
    subgraph "Distribution"
        Wheel["Wheel Packages"]
        Sdist["Source Distribution"]
    end
    
    Python --> SetupPy
    Cython --> SetupPy
    SetupPy --> CustomBuildExt
    CustomBuildExt --> CythonProc
    Headers --> CustomBuildExt
    CythonProc --> CFiles
    CythonProc --> CppFiles
    CFiles --> CustomBuildExt
    CppFiles --> CustomBuildExt
    CustomBuildExt --> SoFiles
    SoFiles --> Wheel
    Python --> Sdist
    Cython --> Sdist
    Headers --> Sdist
    SetupPy --> Wheel
    SetupPy --> Sdist
```

Sources: [setup.py:1-400](), [MANIFEST.in:1-37]()

## C/C++ Extensions

Gensim uses several C/C++ extensions to optimize performance-critical parts of the codebase. These extensions are defined in `setup.py` and are compiled during the build process.

### Extension Registry

The C and C++ extensions are defined in `setup.py` as `OrderedDict` objects mapping the module name to its source file:

```python
c_extensions = OrderedDict([
    ('gensim.models.word2vec_inner', 'gensim/models/word2vec_inner.c'),
    ('gensim.corpora._mmreader', 'gensim/corpora/_mmreader.c'),
    ('gensim.models.fasttext_inner', 'gensim/models/fasttext_inner.c'),
    ('gensim._matutils', 'gensim/_matutils.c'),
    ('gensim.models.nmf_pgd', 'gensim/models/nmf_pgd.c'),
    ('gensim.similarities.fastss', 'gensim/similarities/fastss.c'),
])

cpp_extensions = OrderedDict([
    ('gensim.models.doc2vec_inner', 'gensim/models/doc2vec_inner.cpp'),
    ('gensim.models.word2vec_corpusfile', 'gensim/models/word2vec_corpusfile.cpp'),
    ('gensim.models.fasttext_corpusfile', 'gensim/models/fasttext_corpusfile.cpp'),
    ('gensim.models.doc2vec_corpusfile', 'gensim/models/doc2vec_corpusfile.cpp'),
])
```

Sources: [setup.py:23-37]()

### Extension Purposes

| Extension | Type | Purpose |
|-----------|------|---------|
| `word2vec_inner` | C | Core Word2Vec algorithms (Skip-gram, CBOW) with BLAS support [gensim/models/word2vec_inner.pxd:96-124]() |
| `_mmreader` | C | Fast Matrix Market format reader for large sparse matrices [setup.py:25-25]() |
| `fasttext_inner` | C | Subword-based word embedding training loops [gensim/models/fasttext_inner.pyx:75-217]() |
| `_matutils` | C | Optimized matrix operations and BLAS wrappers [setup.py:27-27]() |
| `nmf_pgd` | C | Non-negative Matrix Factorization inner iterations [setup.py:28-28]() |
| `fastss` | C | Fast similarity calculations [setup.py:29-29]() |
| `doc2vec_inner` | C++ | Core Doc2Vec (PV-DM, PV-DBOW) algorithms [gensim/models/doc2vec_inner.pyx:38-163]() |
| `word2vec_corpusfile` | C++ | Multithreaded training directly from disk using `FastLineSentence` [gensim/models/word2vec_corpusfile.pyx:81-183]() |
| `fasttext_corpusfile` | C++ | Disk-based training for FastText [setup.py:35-35]() |
| `doc2vec_corpusfile` | C++ | Disk-based training for Doc2Vec [gensim/models/doc2vec_corpusfile.pyx:102-180]() |

Sources: [setup.py:23-37](), [MANIFEST.in:6-37](), [gensim/models/word2vec_inner.pxd:1-128]()

## Cython Integration

Gensim uses Cython to generate optimized C/C++ code. The build system includes a mechanism to check if Cython is required or if the package can be built from pre-generated C/C++ files.

### Cython to C/C++ Compilation Flow

```mermaid
graph TD
    subgraph "Cython Source Files"
        W2VPyx["word2vec_inner.pyx"]
        D2VPyx["doc2vec_inner.pyx"]
        FTPyx["fasttext_inner.pyx"]
        W2VCPyx["word2vec_corpusfile.pyx"]
    end
    
    subgraph "Generated C/C++ Files"
        W2VC["word2vec_inner.c"]
        D2VCpp["doc2vec_inner.cpp"]
        FTC["fasttext_inner.c"]
        W2VCCpp["word2vec_corpusfile.cpp"]
    end
    
    subgraph "Compiled Extensions"
        W2VSo["gensim.models.word2vec_inner"]
        D2VSo["gensim.models.doc2vec_inner"]
        FTSo["gensim.models.fasttext_inner"]
        W2VCSo["gensim.models.word2vec_corpusfile"]
    end
    
    W2VPyx -- "Cythonize" --> W2VC
    D2VPyx -- "Cythonize" --> D2VCpp
    FTPyx -- "Cythonize" --> FTC
    W2VCPyx -- "Cythonize" --> W2VCCpp
    
    W2VC -- "Compile" --> W2VSo
    D2VCpp -- "Compile" --> D2VSo
    FTC -- "Compile" --> FTSo
    W2VCCpp -- "Compile" --> W2VCSo
```

Sources: [setup.py:40-48](), [setup.py:121-124]()

### Cython Detection

The function `need_cython()` determines if Cython is required by checking for the existence of the expected C/C++ source files [setup.py:40-48](). If any source file is missing, the build system triggers the `Cython.Build.cythonize` process [setup.py:121-124]().

## Build Process

The build process is managed by `CustomBuildExt`, a subclass of `setuptools.command.build_ext.build_ext`.

### CustomBuildExt Bootstrapping

The `CustomBuildExt` class performs several critical tasks during the initialization of the build process [setup.py:95-125]():
1. **NumPy Integration**: It imports `numpy` inside `finalize_options` to avoid top-level import dependencies and adds the NumPy include directory via `numpy.get_include()` [setup.py:105-119]().
2. **Bootstrapping**: It uses the `__NUMPY_SETUP__ = False` hack for older versions to ensure NumPy is fully functional during the build [setup.py:114-117]().
3. **On-demand Cythonization**: If `need_cython()` returns true, it imports `Cython.Build` and compiles the `.pyx` files into C/C++ with `language_level=3` [setup.py:121-124]().

### Platform-Specific Configuration

The `make_cpp_ext` function adjusts compiler and linker arguments based on the operating system [setup.py:65-83]():
- **Linux**: Adds `-std=c++11` [setup.py:70-70]().
- **Darwin (macOS)**: Adds `-stdlib=libc++` and `-std=c++11` [setup.py:72-72]().

### CleanExt Command

A custom `CleanExt` command is provided to remove all generated C/C++ sources and compiled binary extensions [setup.py:127-151](). It recursively walks the `gensim` directory and unlinks files with `.c`, `.cpp`, or `.so` extensions [setup.py:138-146]().

## Performance Optimization

The inner modules (`word2vec_inner`, `doc2vec_inner`, etc.) use several techniques for maximum throughput:
- **BLAS Integration**: The system detects and uses BLAS (Basic Linear Algebra Subprograms) for dot products (`our_dot`) and vector additions (`our_saxpy`) [gensim/models/word2vec_inner.pxd:45-49]().
- **GIL Management**: Training loops are typically executed within `with nogil` blocks to allow true multi-core parallelism [gensim/models/doc2vec_corpusfile.pyx:179-181]().
- **Precalculated Tables**: Sigmoid values are precalculated in `EXP_TABLE` to avoid expensive `exp()` calls during training [gensim/models/word2vec_inner.pxd:38-40]().

Sources: [gensim/models/word2vec_inner.pxd:1-128](), [gensim/models/doc2vec_inner.pyx:38-163]()

## Package Distribution

The distribution is configured via `setup.py` and `MANIFEST.in`.

### MANIFEST.in

The `MANIFEST.in` file ensures that both the generated C/C++ files and the original Cython `.pyx` and `.pxd` files are included in the source distribution [MANIFEST.in:10-36](). It also includes necessary C++ headers like `voidptr.h` and `fast_line_sentence.h` [MANIFEST.in:6-8]().

### Documentation Build

The documentation is built using Sphinx, configured in `docs/src/conf.py`. It uses extensions like `autodoc`, `napoleon`, and `sphinx_gallery` to generate the API reference and tutorials [docs/src/conf.py:28-34](). The versioning in the documentation is synced with the library version [docs/src/conf.py:64-66]().

Sources: [docs/src/conf.py:1-301](), [setup.py:161-180]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/build-wheels.yml](.github/workflows/build-wheels.yml)
- [.github/workflows/installwheel.py](.github/workflows/installwheel.py)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/test_wheel.py](.github/workflows/test_wheel.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/update_index.py](.github/workflows/update_index.py)
- [config.sh](config.sh)
- [continuous_integration/upgrade_pip_py310.py](continuous_integration/upgrade_pip_py310.py)
- [pyproject.toml](pyproject.toml)
- [release/README.md](release/README.md)
- [release/generate_changelog.py](release/generate_changelog.py)
- [release/merge.sh](release/merge.sh)
- [release/prepare.sh](release/prepare.sh)
- [release/push.sh](release/push.sh)
- [release/update_changelog.py](release/update_changelog.py)

</details>



This document describes the Continuous Integration and Continuous Delivery (CI/CD) pipeline for the Gensim project. It outlines how automated testing, building, and distribution processes are implemented using GitHub Actions and release scripts. For information about the build system and Cython extensions, see [Build System](5.1).

## Overview

Gensim uses GitHub Actions to automate testing, build wheels (distribution packages) for multiple platforms and Python versions, and deliver these packages to storage services. The CI/CD pipeline ensures that code changes are automatically tested before merging and that distribution packages are regularly built and made available via S3.

## Workflow Files Structure

The CI/CD pipeline consists of several GitHub Actions workflow files that handle different aspects of the process:

```mermaid
flowchart TD
    subgraph "GitHub Workflow Files"
        linters_yml[".github/workflows/linters.yml"]
        tests_yml[".github/workflows/tests.yml"]
        wheels_yml[".github/workflows/build-wheels.yml"]
        docs_yml[".github/workflows/build-docs.yml"]
    end
    
    subgraph "CI/CD Functions"
        code_quality["Code Quality Checks (flake8)"]
        testing["Automated Testing (pytest)"]
        docs_building["Documentation Building (Sphinx)"]
        wheel_building["Build Distribution Packages (cibuildwheel)"]
        wheel_testing["Test Distribution Packages (installwheel.py)"]
        distribution["S3 Distribution (update_index.py)"]
    end
    
    linters_yml --> code_quality
    tests_yml --> testing
    tests_yml --> docs_building
    wheels_yml --> wheel_building
    wheels_yml --> wheel_testing
    wheels_yml --> distribution
    docs_yml --> docs_building
```

Sources: [.github/workflows/linters.yml](), [.github/workflows/tests.yml](), [.github/workflows/build-wheels.yml](), [.github/workflows/build-docs.yml]()

## CI Pipeline

The Continuous Integration pipeline verifies that code changes maintain quality and do not break functionality.

### Triggers
The CI pipeline runs on:
- Push to the `develop` branch [[.github/workflows/tests.yml:4]]().
- Pull requests targeting the `develop` branch [[.github/workflows/tests.yml:6]]().

### Components
1.  **Linters**: Checks code quality using `flake8` and `flake8-rst`. It enforces a maximum line length of 120 [[.github/workflows/linters.yml:23-26]]().
2.  **Tests**: Runs the test suite using `pytest` [[.github/workflows/tests.yml:156-160]]().
3.  **Documentation Building**: Validates that documentation can be generated using `Sphinx` and `LaTeX` for math rendering [[.github/workflows/tests.yml:41-53]]().

### Testing Matrix
Tests run on a variety of OS and Python combinations:
- **Ubuntu 24.04**: Python 3.9, 3.10, 3.11, 3.12, 3.13 [[.github/workflows/tests.yml:66-70]]().
- **Windows 2025**: Python 3.9, 3.10, 3.11, 3.12, 3.13 [[.github/workflows/tests.yml:72-76]]().

## CD Pipeline

The Continuous Delivery pipeline builds binary wheels and hosts them on Amazon S3.

### Triggers
- Push/PR to `develop` [[.github/workflows/build-wheels.yml:4-7]]().
- Scheduled runs: Sundays and Wednesdays at midnight [[.github/workflows/build-wheels.yml:9]]().

### Wheel Building Process
Gensim uses `cibuildwheel` to produce binary distributions [[.github/workflows/build-wheels.yml:39]]().

| Operating System | Architectures | Python Versions |
|------------------|---------------|-----------------|
| Linux (Ubuntu)   | x86_64, aarch64 | 3.9 - 3.13 |
| Windows          | AMD64, x86    | 3.9 - 3.13 |
| macOS            | x86_64, arm64 | 3.9 - 3.13 |

Sources: [.github/workflows/build-wheels.yml:26](), [.github/workflows/build-wheels.yml:41-44](), [.github/workflows/build-wheels.yml:64-80]()

### Wheel Testing and Verification
After building, wheels are verified by:
1.  Installing `oldest-supported-numpy` to ensure backward compatibility [[.github/workflows/build-wheels.yml:98]]().
2.  Using `installwheel.py` to select and install the correct `.whl` file for the current environment [[.github/workflows/build-wheels.yml:120]](), [[.github/workflows/installwheel.py:8-41]]().
3.  Verifying the `FAST_VERSION` attribute to ensure Cython extensions are active [[.github/workflows/tests.yml:149]]().

### S3 Hosting
Successfully built wheels are uploaded to `s3://gensim-wheels` [[.github/workflows/build-wheels.yml:165]]().
- **Index Generation**: `update_index.py` uses `boto3` to list S3 objects and generate a PEP 503 compliant `index.html` [[.github/workflows/update_index.py:13-31]]().

## Release Management

Gensim includes a set of scripts in the `release/` directory to automate the versioning and changelog process.

### Release Workflow Data Flow

```mermaid
flowchart LR
    prepare["release/prepare.sh"] -- calls --> bump["release/bump_version.py"]
    prepare -- calls --> changelog_gen["release/generate_changelog.py"]
    changelog_gen -- API --> github["GitHub API"]
    prepare -- updates --> files["setup.py, __init__.py, docs/conf.py"]
    
    merge["release/merge.sh"] -- tags --> git["Git Tags"]
    push["release/push.sh"] -- pushes --> upstream["Upstream Repository"]
```

Sources: [release/prepare.sh](), [release/generate_changelog.py](), [release/push.sh]()

### Key Release Scripts
- **`release/prepare.sh`**: Initiates a release by creating a `release-VERSION` branch and bumping version numbers across the codebase [[release/prepare.sh:6-43]]().
- **`release/generate_changelog.py`**: Queries the GitHub API to find all PRs and issues closed since the last release timestamp to populate `CHANGELOG.md` [[release/generate_changelog.py:39-117]]().
- **`release/push.sh`**: Pushes the finalized tags and branches to the upstream repository [[release/push.sh:9-11]]().

## Environment Special Handling

- **NumPy Compatibility**: The pipeline specifically handles a known issue where Windows Python 3.10 wheels require newer NumPy versions than the standard "oldest-supported" baseline [[.github/workflows/build-wheels.yml:107-112]]().
- **Build Dependencies**: `pyproject.toml` defines the minimum build requirements, including `Cython>=3.1.3` and `numpy>=1.18.5` [[pyproject.toml:1-12]]().
- **Debugging**: On Ubuntu failures, the pipeline attempts to collect core dumps and analyze them using `gdb` and a custom `continuous_integration/debug.gdb` script [[.github/workflows/tests.yml:170-175]]().

Sources: [.github/workflows/build-wheels.yml](), [.github/workflows/tests.yml](), [pyproject.toml]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notebooks/topic_methods.ipynb](docs/notebooks/topic_methods.ipynb)
- [docs/src/test/utils.rst](docs/src/test/utils.rst)
- [gensim/models/logentropy_model.py](gensim/models/logentropy_model.py)
- [gensim/test/simspeed.py](gensim/test/simspeed.py)
- [gensim/test/simspeed2.py](gensim/test/simspeed2.py)
- [gensim/test/test_big.py](gensim/test/test_big.py)
- [gensim/test/test_data/phraser-no-common-terms.pkl](gensim/test/test_data/phraser-no-common-terms.pkl)
- [gensim/test/test_data/phraser-no-scoring.pkl](gensim/test/test_data/phraser-no-scoring.pkl)
- [gensim/test/test_data/phraser-scoring-str.pkl](gensim/test/test_data/phraser-scoring-str.pkl)
- [gensim/test/test_data/phrases-no-common-terms.pkl](gensim/test/test_data/phrases-no-common-terms.pkl)
- [gensim/test/test_data/phrases-no-scoring.pkl](gensim/test/test_data/phrases-no-scoring.pkl)
- [gensim/test/test_data/phrases-scoring-str.pkl](gensim/test/test_data/phrases-scoring-str.pkl)
- [gensim/test/test_hdpmodel.py](gensim/test/test_hdpmodel.py)
- [gensim/test/test_ldamodel.py](gensim/test/test_ldamodel.py)
- [gensim/test/test_logentropy_model.py](gensim/test/test_logentropy_model.py)
- [gensim/test/test_lsimodel.py](gensim/test/test_lsimodel.py)
- [gensim/test/test_miislita.py](gensim/test/test_miislita.py)
- [gensim/test/test_rpmodel.py](gensim/test/test_rpmodel.py)
- [gensim/test/utils.py](gensim/test/utils.py)
- [setup.cfg](setup.cfg)

</details>



## Purpose and Scope

This document describes the testing framework used in Gensim, how tests are organized, and how to write new tests. The testing framework is designed to verify the correctness of Gensim's implementation of various models and utilities, ensuring stability across releases. For information about the continuous integration pipeline that runs these tests, see [CI/CD Pipeline](#5.2).

## Testing Architecture

Gensim uses Python's standard `unittest` framework with extensions specific to Gensim's needs. The testing structure follows a hierarchical pattern with base test classes that define common tests for similar models, and specialized test classes for model-specific functionality.

### Testing Framework Architecture

```mermaid
classDiagram
    direction TB
    
    class "unittest.TestCase" {
        +setUp()
        +tearDown()
        +assertEqual()
        +assertTrue()
        +assertRaises()
    }
    
    class "basetmtests.TestBaseTopicModel" {
        +test_common_topic_methods()
    }
    
    class "TestLdaModel" {
        +setUp()
        +test_transform()
        +test_persistence()
        +test_get_topics()
    }
    
    class "TestLsiModel" {
        +setUp()
        +test_transform()
        +test_corpus_transform()
        +test_persistence()
    }
    
    class "TestHdpModel" {
        +setUp()
        +test_topic_values()
        +test_ldamodel()
    }
    
    "unittest.TestCase" <|-- "basetmtests.TestBaseTopicModel"
    "unittest.TestCase" <|-- "TestLdaModel"
    "basetmtests.TestBaseTopicModel" <|-- "TestLdaModel"
    "unittest.TestCase" <|-- "TestLsiModel"
    "basetmtests.TestBaseTopicModel" <|-- "TestLsiModel"
    "unittest.TestCase" <|-- "TestHdpModel"
    "basetmtests.TestBaseTopicModel" <|-- "TestHdpModel"
```

Sources: [gensim/test/test_ldamodel.py:39-44](), [gensim/test/test_lsimodel.py:25-29](), [gensim/test/test_hdpmodel.py:26-31]()

## Test Organization

### Directory Structure

Gensim organizes its tests in the `gensim/test` directory. The tests follow a standard naming pattern, with each test file named according to the module it tests.

```mermaid
graph TD
    subgraph "gensim/test"
        A["basetmtests.py"] --> B["test_ldamodel.py"]
        A --> C["test_lsimodel.py"]
        A --> D["test_hdpmodel.py"]
        E["utils.py"] --> B
        E --> C
        E --> D
        F["test_logentropy_model.py"]
        G["test_rpmodel.py"]
        H["simspeed.py"]
        I["simspeed2.py"]
        J["test_big.py"]
    end
    
    subgraph "Test Utilities"
        K["datapath()"]
        L["get_tmpfile()"]
        M["common_texts"]
        N["LeeCorpus"]
    end
    
    E --> K
    E --> L
    E --> M
    E --> N
```

Sources: [gensim/test/test_ldamodel.py:24-25](), [gensim/test/test_lsimodel.py:21-22](), [gensim/test/test_hdpmodel.py:17-18](), [gensim/test/test_logentropy_model.py:17-18](), [gensim/test/utils.py:1-218]()

### Test Case Structure

Each test file typically contains one or more test classes that inherit from `unittest.TestCase` and potentially from model-specific base test classes. The standard structure of a test class includes:

1. A `setUp` method that initializes test data and model instances.
2. Test methods that verify specific functionality (e.g., `test_transform`, `test_persistence`).
3. Integration tests using realistic datasets like `Miislita` or `LeeCorpus`.

Sources: [gensim/test/test_ldamodel.py:40-43](), [gensim/test/test_miislita.py:28-108](), [gensim/test/utils.py:211-218]()

## Base Test Classes and Similarity ABCs

Gensim provides base test classes for topic models and similarity indices to ensure consistency.

### TestBaseTopicModel
This base class, defined in `basetmtests.py`, implements common test methods that all topic models should pass, such as topic retrieval consistency and common interface checks. Model-specific test classes like `TestLdaModel` and `TestLsiModel` inherit from this.

Sources: [gensim/test/test_ldamodel.py:39-39](), [gensim/test/test_lsimodel.py:25-25]()

### Similarity ABCs
Similarity tests often involve verifying `MatrixSimilarity`, `SparseMatrixSimilarity`, and the sharded `Similarity` class against expected vector space model behaviors.

Sources: [gensim/test/test_miislita.py:84-103]()

## Test Utilities and Fixtures

Gensim provides several utilities in `gensim/test/utils.py` to simplify test writing and provide standard data fixtures.

### Key Utility Functions
| Function | Purpose |
| :--- | :--- |
| `datapath(fname)` | Returns full path for file in `gensim/test/test_data/`. |
| `get_tmpfile(suffix)` | Generates a unique path in a temporary folder for model persistence tests. |
| `temporary_file(name)` | Context manager that creates and cleans up a temporary directory/file. |

Sources: [gensim/test/utils.py:81-110](), [gensim/test/utils.py:113-145](), [gensim/test/utils.py:149-191]()

### Data Fixtures
- `common_texts`: A small toy dataset (9 documents) for quick algorithm verification.
- `common_dictionary`: A `Dictionary` instance fit on `common_texts`.
- `common_corpus`: A BoW representation of `common_texts`.
- `LeeCorpus`: A larger corpus based on the Lee background data for more robust testing.

Sources: [gensim/test/utils.py:195-208](), [gensim/test/utils.py:211-218]()

## Performance Benchmarks and Large Data

Gensim includes specialized scripts and tests for performance measurement and handling of large-scale data.

### Similarity Speed Tests
- `simspeed.py`: Benchmarks `MatrixSimilarity` and `SparseMatrixSimilarity` using dense and sparse corpora. It tests different `chunksize` parameters to optimize document throughput.
- `simspeed2.py`: Specifically benchmarks the sharded `Similarity` class, comparing performance between numpy array inputs and Gensim iterable corpora.

Sources: [gensim/test/simspeed.py:1-174](), [gensim/test/simspeed2.py:1-158]()

### Large Data Tests
The `test_big.py` file contains tests for processing large inputs. These tests are only executed if the `GENSIM_BIG` environment variable is set, as they require significant memory (~8GB).
- `BigCorpus`: A generator class that produces a large number of documents with a large vocabulary for stress testing.
- `TestLargeData`: Tests persistence and training for `Word2Vec`, `LsiModel`, and `LdaModel` at scale.

Sources: [gensim/test/test_big.py:22-40](), [gensim/test/test_big.py:42-69]()

## Common Test Patterns

### Model Transformation Tests
Verifies that a model correctly maps a document from one space (e.g., BoW) to another (e.g., LSI or LDA space).

```python
def test_transform(self):
    model = logentropy_model.LogEntropyModel(self.corpus_ok, normalize=False)
    doc = list(self.corpus_ok)[0]
    transformed = model[doc]
    # Assert result against expected weighted values
    self.assertTrue(np.allclose(transformed, expected))
```

Sources: [gensim/test/test_logentropy_model.py:40-53](), [gensim/test/test_lsimodel.py:30-46]()

### Persistence Tests
Ensures that models can be saved to disk and reloaded without loss of state or accuracy. This includes testing for compressed formats (`.gz`) and memory-mapped files (`mmap`).

Sources: [gensim/test/test_lsimodel.py:119-156](), [gensim/test/test_logentropy_model.py:55-71]()

### Parameter Validation
Gensim tests verify that models correctly handle various hyperparameter inputs (e.g., `alpha='auto'`, `eta='symmetric'`, or specific numpy arrays) and raise appropriate exceptions for invalid shapes.

Sources: [gensim/test/test_ldamodel.py:89-150]()

## Test Execution and Runner

### Local Execution
Tests can be run using standard Python discovery:
```bash
python -m unittest discover gensim.test
```

### File-Watching Test Runner
While not explicitly defined in the provided snippets, Gensim developers often use `nosy.py` (referenced in the purpose) as a file-watching test runner that automatically triggers test execution upon file changes.

### Environment-Specific Skips
Tests use environment variables to adapt to CI environments. For example, `GITHUB_ACTIONS_WINDOWS` is used to skip or adjust tests that have known issues on Windows runners.

Sources: [gensim/test/test_ldamodel.py:27-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/build-wheels.yml](.github/workflows/build-wheels.yml)
- [.github/workflows/installwheel.py](.github/workflows/installwheel.py)
- [.github/workflows/linters.yml](.github/workflows/linters.yml)
- [.github/workflows/test_wheel.py](.github/workflows/test_wheel.py)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [config.sh](config.sh)
- [continuous_integration/upgrade_pip_py310.py](continuous_integration/upgrade_pip_py310.py)
- [docs/notebooks/distributed.md](docs/notebooks/distributed.md)
- [docs/notebooks/wikinews-bigram-en.ipynb](docs/notebooks/wikinews-bigram-en.ipynb)
- [docs/src/_index.rst.unused](docs/src/_index.rst.unused)
- [docs/src/distributed.rst](docs/src/distributed.rst)
- [docs/src/gallery/core/run_corpora_and_vector_spaces.py](docs/src/gallery/core/run_corpora_and_vector_spaces.py)
- [docs/src/intro.rst](docs/src/intro.rst)
- [docs/src/similarities/fastss.rst](docs/src/similarities/fastss.rst)
- [docs/src/similarities/levenshtein.rst](docs/src/similarities/levenshtein.rst)
- [gensim/corpora/dictionary.py](gensim/corpora/dictionary.py)
- [gensim/corpora/hashdictionary.py](gensim/corpora/hashdictionary.py)
- [gensim/interfaces.py](gensim/interfaces.py)
- [gensim/matutils.py](gensim/matutils.py)
- [gensim/models/_fasttext_bin.py](gensim/models/_fasttext_bin.py)
- [gensim/models/doc2vec.py](gensim/models/doc2vec.py)
- [gensim/models/fasttext.py](gensim/models/fasttext.py)
- [gensim/models/hdpmodel.py](gensim/models/hdpmodel.py)
- [gensim/models/keyedvectors.py](gensim/models/keyedvectors.py)
- [gensim/models/ldamodel.py](gensim/models/ldamodel.py)
- [gensim/models/lsimodel.py](gensim/models/lsimodel.py)
- [gensim/models/phrases.py](gensim/models/phrases.py)
- [gensim/models/tfidfmodel.py](gensim/models/tfidfmodel.py)
- [gensim/models/word2vec.py](gensim/models/word2vec.py)
- [gensim/models/word2vec_inner.pyx](gensim/models/word2vec_inner.pyx)
- [gensim/nosy.py](gensim/nosy.py)
- [gensim/similarities/__init__.py](gensim/similarities/__init__.py)
- [gensim/similarities/docsim.py](gensim/similarities/docsim.py)
- [gensim/similarities/fastss.pyx](gensim/similarities/fastss.pyx)
- [gensim/similarities/levenshtein.py](gensim/similarities/levenshtein.py)
- [gensim/similarities/termsim.py](gensim/similarities/termsim.py)
- [gensim/test/test_corpora_dictionary.py](gensim/test/test_corpora_dictionary.py)
- [gensim/test/test_corpora_hashdictionary.py](gensim/test/test_corpora_hashdictionary.py)
- [gensim/test/test_data/phraser-3.6.0.model](gensim/test/test_data/phraser-3.6.0.model)
- [gensim/test/test_data/phrases-3.6.0.model](gensim/test/test_data/phrases-3.6.0.model)
- [gensim/test/test_data/reproduce.dat](gensim/test/test_data/reproduce.dat)
- [gensim/test/test_data/reproduce.dat.gz](gensim/test/test_data/reproduce.dat.gz)
- [gensim/test/test_doc2vec.py](gensim/test/test_doc2vec.py)
- [gensim/test/test_fasttext.py](gensim/test/test_fasttext.py)
- [gensim/test/test_keyedvectors.py](gensim/test/test_keyedvectors.py)
- [gensim/test/test_matutils.py](gensim/test/test_matutils.py)
- [gensim/test/test_phrases.py](gensim/test/test_phrases.py)
- [gensim/test/test_similarities.py](gensim/test/test_similarities.py)
- [gensim/test/test_word2vec.py](gensim/test/test_word2vec.py)
- [gensim/utils.py](gensim/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides definitions for codebase-specific terms, jargon, and mathematical concepts used within the Gensim library. It serves as a technical reference for onboarding engineers to understand the internal lexicon and how these terms map to specific code entities.

## Core NLP & Vector Space Terms

Gensim operates primarily on the **Vector Space Model**, where text documents are represented as vectors in a high-dimensional space.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Corpus** | A collection of digital documents. In Gensim, this is usually an iterable that yields documents in Bag-of-Words (BoW) format. | [gensim/interfaces.py:1-20]() |
| **Bag-of-Words (BoW)** | A sparse representation of a document as a list of `(token_id, token_count)` tuples. | [gensim/corpora/dictionary.py:208-210]() |
| **Token ID** | A unique integer identifier for a normalized word/token. | [gensim/corpora/dictionary.py:7-10]() |
| **Sparse Matrix** | A matrix where most elements are zero. Gensim often converts corpora to `scipy.sparse.csc_matrix` for efficient linear algebra. | [gensim/matutils.py:85-119]() |
| **Stopwords** | High-frequency words (like "the", "is") often filtered out because they carry little semantic weight. | [gensim/corpora/dictionary.py:535-550]() |

**Sources:** [gensim/interfaces.py:1-20](), [gensim/corpora/dictionary.py:7-210](), [gensim/matutils.py:85-119]()

## Gensim-Specific API Entities

The following classes and concepts are fundamental to the Gensim architecture.

### 1. Dictionary
The `Dictionary` class encapsulates the mapping between normalized words (strings) and their integer IDs. It tracks global statistics like `cfs` (collection frequencies) and `dfs` (document frequencies).
*   **Implementation:** [gensim/corpora/dictionary.py:21-42]()
*   **Key Function:** `doc2bow` converts a list of tokens into the sparse `(id, count)` format. [gensim/corpora/dictionary.py:208-230]()

### 2. KeyedVectors
A structure that stores vectors for entities (words, documents, etc.) indexed by keys. Unlike full models, `KeyedVectors` do not support further training; they are optimized for read-only similarity queries and memory-mapping.
*   **Implementation:** [gensim/models/keyedvectors.py:8-25]()
*   **Data Flow:** Accessed via the `.wv` attribute of Word2Vec/FastText models. [gensim/models/word2vec.py:63-72]()

### 3. Transformation (Model)
An object that transforms one document representation into another (e.g., BoW to TF-IDF, or BoW to LDA topic distribution).
*   **Base Class:** `gensim.interfaces.TransformationABC`
*   **Logic:** Models are applied using the `__getitem__` syntax: `model[corpus]`. [gensim/models/ldamodel.py:75-76]()

### 4. Sufficient Statistics (sstats)
In the context of distributed models (like LDA), `sstats` are partial results calculated during the E-step that are later merged to update the global model state.
*   **Implementation:** [gensim/models/ldamodel.py:154-178]()

---

### Data Flow: From Raw Text to Vector Space

The following diagram illustrates how raw text strings are transformed into internal Gensim entities.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Text Document"] -- "tokenize()" --> B["List of Strings (Tokens)"]
    end

    subgraph "Code Entity Space"
        B -- "Dictionary.doc2bow()" --> C["Sparse BoW (list of tuples)"]
        C -- "Model[doc]" --> D["Topic/Embedding Vector"]
        
        subgraph "gensim.corpora.dictionary"
            DICT["Dictionary Object"]
            DICT_MAP["token2id: {str: int}"]
        end
        
        subgraph "gensim.models.keyedvectors"
            KV["KeyedVectors Object"]
            KV_VEC["vectors: np.ndarray"]
        end
    end

    B -. "Lookup" .-> DICT_MAP
    D -. "Similarity" .-> KV
```
**Sources:** [gensim/utils.py:226-240](), [gensim/corpora/dictionary.py:21-42](), [gensim/models/keyedvectors.py:8-25]()

## Mathematical & Infrastructure Jargon

### Optimization & Performance
*   **BLAS (Basic Linear Algebra Subprograms):** Low-level Fortran/C routines (like MKL, OpenBLAS) that Gensim uses via NumPy/SciPy for matrix multiplications. [README.md:52-60]()
*   **Cython:** A superset of Python that compiles to C. Performance-critical loops in Word2Vec and Doc2Vec are implemented in `.pyx` files. [gensim/models/word2vec_inner.pyx:12-15]()
*   **mmap (Memory Mapping):** A technique to map a file on disk directly into virtual memory, allowing multiple processes to share the same RAM for large vectors. [gensim/models/word2vec.py:74-89]()

### Model Specifics
*   **Hierarchical Softmax (HS):** An approximation of the softmax function using a binary tree to speed up training in neural models. [gensim/models/word2vec_inner.pyx:70-80]()
*   **Negative Sampling (NEG):** An alternative to HS that updates only a small sample of "negative" (incorrect) weights for each training instance. [gensim/models/word2vec_inner.pyx:155-165]()
*   **Alpha / Rho:** Typically refer to the learning rate or its decay over time during stochastic gradient descent. [gensim/models/ldamodel.py:114-135]()

---

### Infrastructure: Model Training and State Management

This diagram shows the relationship between a trainable model and its static vector representation, specifically how the state is managed.

**Diagram: Model Lifecycle and Persistence**
```mermaid
graph LR
    subgraph "Training Phase"
        W2V["Word2Vec Model"]
        W2V_INNER["word2vec_inner.pyx"]
        CORPUS["Streaming Corpus"]
    end

    subgraph "Persistence"
        SAVE["model.save()"]
        LOAD["model.load()"]
    end

    subgraph "Inference Phase"
        WV["KeyedVectors (.wv)"]
        MMAP["mmap='r'"]
    end

    W2V -- "train()" --> W2V_INNER
    CORPUS -- "Iterate" --> W2V
    W2V -- "Extract" --> WV
    W2V -- "Pickle" --> SAVE
    SAVE -- "Unpickle" --> LOAD
    WV -- "Fast Load" --> MMAP
```
**Sources:** [gensim/models/word2vec.py:59-89](), [gensim/models/word2vec_inner.pyx:12-15](), [gensim/utils.py:42-47]()

## Abbreviations Reference

| Abbreviation | Full Term | Context |
|:---|:---|:---|
| **LSI / LSA** | Latent Semantic Indexing / Analysis | Topic modeling using Singular Value Decomposition (SVD). |
| **LDA** | Latent Dirichlet Allocation | Generative statistical model for topic discovery. |
| **CBOW** | Continuous Bag-of-Words | Word2Vec architecture predicting a target word from context. |
| **SG** | Skip-Gram | Word2Vec architecture predicting context from a target word. |
| **PV-DM** | Distributed Memory | Doc2Vec architecture (Paragraph Vector). |
| **PV-DBOW** | Distributed Bag-of-Words | Doc2Vec architecture (Paragraph Vector). |
| **CSC** | Compressed Sparse Column | Memory-efficient matrix format for column-wise access. |

**Sources:** [gensim/models/word2vec.py:15-18](), [gensim/models/doc2vec.py:12-21](), [gensim/models/ldamodel.py:7-15](), [gensim/matutils.py:85-119]()