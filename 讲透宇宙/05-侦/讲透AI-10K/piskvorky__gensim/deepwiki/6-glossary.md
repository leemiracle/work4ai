<!-- source: DeepWiki mcp.deepwiki.com · repo piskvorky/gensim · page 6 Glossary · fetched 2026-11-19 -->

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