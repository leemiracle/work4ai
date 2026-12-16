<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/sense2vec · page 6 Glossary · fetched 2026-11-19 -->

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