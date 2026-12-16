<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/DocRED · page 2 Data Format and Preprocessing · fetched 2026-11-22 -->

# Data Format and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/gen_data.py](code/gen_data.py)
- [data/README.md](data/README.md)

</details>



This section provides an overview of the data lifecycle in the DocRED codebase, from the raw JSON structures to the vectorized tensors consumed by the neural models. The system handles document-level relation extraction, which necessitates complex data structures to manage multiple sentences, entity mentions, and overlapping relation triples.

### Overview of Data Transformation

The transition from raw data to model input involves mapping natural language tokens and entity annotations into a "Code Entity Space" where they are represented as numerical indices and multi-dimensional arrays.

**Natural Language Space to Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Raw JSON)"
        A["'sents': [[word1, word2], ...]"]
        B["'vertexSet': [[mentions], ...]"]
        C["'labels': [{'h', 't', 'r', 'evidence'}]"]
    end

    subgraph "Preprocessing Logic (gen_data.py)"
        D["init() Function"]
        E["Coordinate Transformation (Sentence to Doc Offset)"]
        F["Negative Sampling (na_triple)"]
    end

    subgraph "Code Entity Space (Tensors/Numpy)"
        G["sen_word.npy (Word IDs)"]
        H["sen_pos.npy (Entity Indices)"]
        I["sen_ner.npy (NER Type IDs)"]
        J["sen_char.npy (Character Tensors)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> G
    E --> H
    E --> I
    E --> J
    D --> F
```
Sources: [code/gen_data.py:27-112](), [data/README.md:9-35]()

---

### JSON Data Schema
The raw data is stored in JSON files (e.g., `train_annotated.json`, `dev.json`) [code/gen_data.py:16-19](). Each document is represented as a dictionary containing:
*   **`sents`**: A list of sentences, where each sentence is a list of word tokens [data/README.md:12-15]().
*   **`vertexSet`**: A list of entities, where each entity is a list of mentions. Each mention includes its sentence ID, position offsets, and NER type [data/README.md:16-25]().
*   **`labels`**: Relation triples connecting entities in the `vertexSet`, including indices for the head (`h`), tail (`t`), and relation (`r`), along with supporting evidence sentences [data/README.md:26-33]().

For a detailed specification of these fields and their constraints, see [JSON Data Schema](#2.1).

Sources: [data/README.md:9-35](), [code/gen_data.py:16-19]()

---

### Preprocessing Pipeline
The transformation of raw JSON into model-ready features is handled by `code/gen_data.py`. This script performs several critical operations:

1.  **Coordinate Transformation**: It converts sentence-level mention offsets into document-level offsets by calculating cumulative sentence lengths (`Ls`) [code/gen_data.py:37-54]().
2.  **Vocabulary Mapping**: It maps tokens, characters, and relations to their respective integer IDs using predefined mapping files like `word2id.json` and `rel2id.json` [code/gen_data.py:156-171]().
3.  **Negative Sampling**: It identifies entity pairs that do not have a defined relation in the ground truth and labels them as `na_triple` for negative training examples [code/gen_data.py:102-109]().
4.  **Tensor Construction**: It generates four primary `.npy` files for each data split:
    *   `sen_word`: Token indices [code/gen_data.py:145]().
    *   `sen_pos`: Entity index for each token position [code/gen_data.py:146]().
    *   `sen_ner`: NER type IDs for each token position [code/gen_data.py:147]().
    *   `sen_char`: Character-level tensors for each token [code/gen_data.py:148]().

**Data Flow in gen_data.py**
```mermaid
graph LR
    subgraph "Input Assets"
        JSON["Raw JSON Splits"]
        MAPS["rel2id / word2id / ner2id"]
    end

    subgraph "Processing (gen_data.py)"
        INIT["init()"]
        FEAT["Feature Extraction"]
    end

    subgraph "Output Tensors"
        WORD["sen_word.npy"]
        POS["sen_pos.npy"]
        NER["sen_ner.npy"]
        CHAR["sen_char.npy"]
    end

    JSON --> INIT
    MAPS --> INIT
    INIT --> FEAT
    FEAT --> WORD
    FEAT --> POS
    FEAT --> NER
    FEAT --> CHAR
```
Sources: [code/gen_data.py:27-185]()

For an in-depth walkthrough of the CLI arguments and internal logic of the preprocessing script, see [Preprocessing Pipeline (gen_data.py)](#2.2).

---

