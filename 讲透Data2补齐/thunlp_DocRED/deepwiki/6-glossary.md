<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/DocRED · page 6 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/config/Config.py](code/config/Config.py)
- [code/config/EviConfig.py](code/config/EviConfig.py)
- [code/evaluation.py](code/evaluation.py)
- [code/gen_data.py](code/gen_data.py)
- [code/models/BiLSTM.py](code/models/BiLSTM.py)
- [code/models/ContextAware.py](code/models/ContextAware.py)
- [code/models/LSTM_SP.py](code/models/LSTM_SP.py)
- [data/README.md](data/README.md)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and domain concepts used in the DocRED repository. It serves as a reference for engineers to understand the data structures and implementation details of the document-level relation extraction and evidence extraction pipelines.

## Data Structure Terms

### vertexSet
A `vertexSet` is the core representation of entities within a document. Unlike sentence-level RE, where an entity is a single span, DocRED groups all mentions of the same entity across the entire document into a single vertex [data/README.md:16-25]().

| Attribute | Description | Code Pointer |
| :--- | :--- | :--- |
| `name` | The text string of the mention. | [data/README.md:18]() |
| `sent_id` | The 0-indexed ID of the sentence containing the mention. | [data/README.md:19]() |
| `pos` | The start and end offsets of the mention. | [data/README.md:20]() |
| `type` | The Named Entity Recognition (NER) category. | [data/README.md:21]() |

### labels
The `labels` field contains the ground-truth relation triples and their supporting evidence.
*   **h**: The index of the head entity in the `vertexSet` [data/README.md:28]().
*   **t**: The index of the tail entity in the `vertexSet` [data/README.md:29]().
*   **r**: The relation ID (e.g., P17) [data/README.md:30]().
*   **evidence**: A list of sentence indices that justify the relation [data/README.md:31]().

### na_triple
"Not Applicable" triples. These are entity pairs `(j, k)` within a document that do not have any annotated relation in the `labels` set [code/gen_data.py:102-109](). During training, these are used as negative samples.

**Sources:** [data/README.md:8-35](), [code/gen_data.py:58-112]()

---

## Model Architecture Components

### Mapping Tensors (`h_mapping`, `t_mapping`)
These tensors are used to aggregate word-level hidden states into entity-level representations. Since an entity can have multiple mentions, the mapping acts as a selection matrix.

*   **h_mapping**: A tensor of shape `(batch_size, limit, max_length)` used to extract the hidden states of head entities [code/config/Config.py:192]().
*   **t_mapping**: A similar tensor for tail entities [code/config/Config.py:193]().
*   **Implementation**: The models perform a matrix multiplication between the mapping and the `context_output` (RNN hidden states) to obtain the entity representation [code/models/BiLSTM.py:77-78]().

### Supporting Proof (SP) Extraction
The task of identifying which sentences in a document provide evidence for a relation.
*   **sent_h_mapping / sent_t_mapping**: Specialized mappings used in `LSTM_SP` that aggregate entity mentions specifically within the context of individual sentences [code/config/EviConfig.py:222-223]().
*   **relation_embed**: In `LSTM_SP`, the relation itself is treated as an input feature via an embedding layer [code/models/LSTM_SP.py:40]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how raw text entities and relations are transformed into the tensor representations used by the `BiLSTM` and `ContextAware` models.

**Entity Representation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Document Text"]
        B["Entity Mentions (vertexSet)"]
    end

    subgraph "Code Entity Space"
        C["word_emb (nn.Embedding)"]
        D["ner_emb (nn.Embedding)"]
        E["entity_embed (nn.Embedding)"]
        F["EncoderLSTM (rnn)"]
        G["h_mapping (Tensor)"]
        H["t_mapping (Tensor)"]
        I["predict_re (Bilinear)"]
    end

    A --> C
    B --> D
    B --> E
    C & D & E --> F
    F --> G
    F --> H
    G & H --> I
```
**Sources:** [code/models/BiLSTM.py:14-88](), [code/config/Config.py:190-205]()

---

## Preprocessing & Evaluation Concepts

### Distance Indexing (`dis2idx`)
DocRED models use relative distance between entities as a feature. The `dis2idx` array maps raw token distances into buckets to reduce sparsity.
*   Distances are bucketed into 10 categories (e.g., 1, 2, 4, 8, 16...) [code/config/Config.py:82-91]().
*   These indices are then passed to a `dis_embed` layer [code/models/BiLSTM.py:53]().

### Ignore Metrics
Due to the overlap between the training set and dev/test sets in DocRED (entities appearing in both), evaluation provides "ignore" metrics to measure true generalization.
*   **RE_ignore_annotated_F1**: F1 score calculated by excluding facts already present in the human-annotated training set [code/evaluation.py:158]().
*   **RE_ignore_distant_F1**: F1 score calculated by excluding facts present in the distantly supervised training set [code/evaluation.py:159]().

**Evidence Extraction Logic**
```mermaid
graph LR
    subgraph "Input Data"
        J["relation_label"]
        K["sent_h_mapping"]
        L["sent_t_mapping"]
    end

    subgraph "LSTM_SP Model"
        M["relation_embed"]
        N["EncoderLSTM"]
        O["linear_re"]
        P["predict_sent (Scalar Score)"]
    end

    J --> M
    K & L --> N
    N & M --> O
    O --> P
```
**Sources:** [code/models/LSTM_SP.py:14-69](), [code/evaluation.py:141-165]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Definition |
| :--- | :--- | :--- |
| **RE** | Relation Extraction | The task of identifying semantic relations between entity pairs. |
| **Evi** | Evidence | Sentences that support the existence of a relation. |
| **NA** | Not Applicable | A pair of entities with no defined relation [code/config/Config.py:44](). |
| **coref** | Coreference | The resolution of different mentions to the same entity [code/config/Config.py:56](). |
| **AUC** | Area Under Curve | Metric used to evaluate the Precision-Recall trade-off [code/config/Config.py:277](). |
| **BCE** | Binary Cross Entropy | The loss function used for multi-label relation classification [code/config/Config.py:255](). |

**Sources:** [code/config/Config.py:44-277](), [code/evaluation.py:156-165]()