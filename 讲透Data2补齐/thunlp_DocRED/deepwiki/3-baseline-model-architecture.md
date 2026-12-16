<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/DocRED · page 3 Baseline Model Architecture · fetched 2026-11-22 -->

# Baseline Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/models/BiLSTM.py](code/models/BiLSTM.py)
- [code/models/CNN3.py](code/models/CNN3.py)
- [code/models/ContextAware.py](code/models/ContextAware.py)
- [code/models/LSTM.py](code/models/LSTM.py)
- [code/models/LSTM_SP.py](code/models/LSTM_SP.py)
- [code/models/__init__.py](code/models/__init__.py)

</details>



This page provides a high-level overview of the neural architectures implemented as baselines for the DocRED dataset. The repository includes two primary categories of models: those designed for **Relation Extraction (RE)** and those designed for **Evidence Extraction (Supporting Proof)**.

All models are implemented using PyTorch and follow a modular structure for document encoding, entity representation, and relation scoring.

### Shared Architectural Components

The baseline models share a common pipeline for transforming raw document tokens into structured representations:

1.  **Embedding Fusion**: Models combine pre-trained word embeddings with Named Entity Recognition (NER) type embeddings and coreference (entity ID) embeddings [code/models/BiLSTM.py:64-69]().
2.  **Document Encoding**: A sequence encoder (CNN, LSTM, or BiLSTM) processes the fused embeddings to generate context-aware hidden states for every token in the document [code/models/CNN3.py:57-72](), [code/models/BiLSTM.py:72-74]().
3.  **Entity Mapping**: The system uses `h_mapping` and `t_mapping` matrices to aggregate token-level hidden states into entity-level representations [code/models/BiLSTM.py:77-78]().
4.  **Distance Embeddings**: Relative distances between head and tail entities are embedded and concatenated to the entity representations [code/models/CNN3.py:76-77]().
5.  **Bilinear Scoring**: A bilinear layer computes the final score for each possible relation type between entity pairs [code/models/BiLSTM.py:84-86]().

### Relation Extraction Models

The relation extraction models focus on predicting the set of relations existing between all entity pairs within a document. The repository provides four distinct architectures for this task:

*   **CNN3**: A 3-layer convolutional neural network with max-pooling and ReLU activations [code/models/CNN3.py:35-39]().
*   **LSTM**: A unidirectional Long Short-Term Memory network [code/models/LSTM.py:38]().
*   **BiLSTM**: A bidirectional LSTM that captures context from both directions [code/models/BiLSTM.py:49]().
*   **ContextAware**: An extension of the BiLSTM that incorporates a self-attention mechanism to capture inter-dependencies between different relation triples in the same document [code/models/ContextAware.py:42]().

For detailed implementation specifics of these four architectures, see [Relation Extraction Models (CNN3, LSTM, BiLSTM, ContextAware)](#3.1).

#### RE Model Data Flow
The following diagram illustrates how the `BiLSTM` model bridges the gap between input tensors and the final relation prediction.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Document Tokens & Entity Mentions"]
    end

    subgraph "Code Entity Space: BiLSTM.forward()"
        WordEmb["word_emb (Embedding)"]
        NEREmb["ner_emb (Embedding)"]
        CorefEmb["entity_embed (Embedding)"]
        
        Concat["torch.cat()"]
        
        Encoder["EncoderLSTM (rnn)"]
        
        MapH["h_mapping (Matrix Mult)"]
        MapT["t_mapping (Matrix Mult)"]
        
        Dist["dis_embed (Embedding)"]
        
        Bili["Bilinear (bili)"]
    end

    Input --> WordEmb
    Input --> NEREmb
    Input --> CorefEmb
    
    WordEmb --> Concat
    NEREmb --> Concat
    CorefEmb --> Concat
    
    Concat --> Encoder
    Encoder --> MapH
    Encoder --> MapT
    
    MapH --> Bili
    MapT --> Bili
    Dist --> Bili
    
    Bili --> Output["predict_re (Relation Logits)"]
```
Sources: [code/models/BiLSTM.py:14-88](), [code/models/BiLSTM.py:168-204]()

---

### Evidence Extraction Model

The evidence extraction task requires identifying which specific sentences in the document serve as supporting evidence for a predicted relation. This is handled by the **LSTM_SP** model.

Unlike the RE models, `LSTM_SP` incorporates the predicted relation itself as an input feature via a `relation_embed` lookup [code/models/LSTM_SP.py:40](). It utilizes sentence-level mapping (`sent_h_mapping` and `sent_t_mapping`) to aggregate information at the sentence boundary rather than the document level [code/models/LSTM_SP.py:61-62]().

For details on the sentence-level aggregation and evidence scoring, see [Evidence Extraction Model (LSTM_SP)](#3.2).

#### Evidence Extraction Architecture
This diagram maps the `LSTM_SP` logic to the evidence prediction process.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document Sentences"]
        Rel["Predicted Relation Type"]
    end

    subgraph "Code Entity Space: LSTM_SP.forward()"
        WordEmb["word_emb"]
        RelEmb["relation_embed"]
        
        Encoder["EncoderLSTM (rnn)"]
        LinearT["linear_t (ReLU)"]
        
        SentH["sent_h_mapping"]
        SentT["sent_t_mapping"]
        
        FeatConcat["torch.cat([start, end, re_embed])"]
        
        Scorer["linear_re (Linear)"]
    end

    Doc --> WordEmb
    WordEmb --> Encoder
    Encoder --> LinearT
    
    LinearT --> SentH
    LinearT --> SentT
    
    Rel --> RelEmb
    
    SentH --> FeatConcat
    SentT --> FeatConcat
    RelEmb --> FeatConcat
    
    FeatConcat --> Scorer
    Scorer --> EviOutput["predict_sent (Evidence Scores)"]
```
Sources: [code/models/LSTM_SP.py:14-69](), [code/models/LSTM_SP.py:149-198]()

---

### Model Registry

The `models` package exposes these architectures through a unified interface in the initialization script, allowing the training pipeline to dispatch models based on string identifiers.

| Model Name | Class Name | File |
| :--- | :--- | :--- |
| `cnn3` | `CNN3` | [code/models/CNN3.py:8]() |
| `lstm` | `LSTM` | [code/models/LSTM.py:14]() |
| `bilstm` | `BiLSTM` | [code/models/BiLSTM.py:14]() |
| `context_aware` | `ContextAware` | [code/models/ContextAware.py:14]() |
| `lstm_sp` | `LSTM_SP` | [code/models/LSTM_SP.py:14]() |

Sources: [code/models/__init__.py:1-5]()

---

