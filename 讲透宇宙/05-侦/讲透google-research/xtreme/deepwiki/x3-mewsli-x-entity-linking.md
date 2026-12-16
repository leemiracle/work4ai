<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · extra page Mewsli-X (Entity Linking) · fetched 2026-11-24 -->

# Mewsli-X (Entity Linking)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_mewslix.sh](scripts/run_eval_mewslix.sh)
- [scripts/train_mewslix.sh](scripts/train_mewslix.sh)
- [third_party/processors/mewslix.py](third_party/processors/mewslix.py)
- [third_party/run_retrieval_el.py](third_party/run_retrieval_el.py)
- [third_party/utils_mewslix.py](third_party/utils_mewslix.py)

</details>



## Purpose and Scope

This document covers the **Mewsli-X** entity linking task, which is one of the four retrieval tasks in the XTREME benchmark. Mewsli-X evaluates cross-lingual entity linking by training models to match entity mentions in context with entity descriptions from Wikipedia. The task uses a dual-encoder architecture to learn embeddings for both mentions-in-context and entity descriptions, then performs nearest-neighbor search to link mentions to entities.

For information about the unified retrieval evaluation system that processes Mewsli-X predictions, see [Retrieval Evaluation](#5.1). For other retrieval tasks (LAReQA, BUCC2018, Tatoeba), see [BUCC2018 and Tatoeba](#3.1.3) and [LAReQA](#3.1.1). For general retrieval task concepts, see [Retrieval Tasks](#3.1).

---

## Task Overview

Mewsli-X is a **cross-lingual entity linking** task that evaluates zero-shot transfer. Models are trained on English Wikipedia mention-entity pairs and evaluated on 11 languages: Arabic (ar), German (de), English (en), Spanish (es), Farsi (fa), Japanese (ja), Polish (pl), Romanian (ro), Tamil (ta), Turkish (tr), and Ukrainian (uk).

The task structure:
- **Training**: English Wikipedia mention-entity pairs in `wikipedia_pairs-train.jsonl`
- **Development**: English pairs in `wikipedia_pairs-dev.jsonl`
- **Evaluation**: Per-language test files with mentions in 11 languages
- **Metric**: Mean Reciprocal Rank at top-K predictions (MRR@20)

Sources: [scripts/train_mewslix.sh:1-86](), [third_party/utils_mewslix.py:28-33]()

---

## Data Schema and Structures

Mewsli-X defines a hierarchical data schema for entity linking, implemented as frozen dataclasses in `utils_mewslix.py`. The schema captures mentions in context, entity descriptions, and their relationships.

### Core Data Classes

```mermaid
graph TB
    subgraph "Input Data"
        MEP["MentionEntityPair"]
    end
    
    subgraph "Mention Side"
        CM["ContextualMention"]
        M["Mention"]
        CTX["Context"]
        MS["mention_span: TextSpan"]
        CTXT["text: str"]
        CTXS["sentence_spans: Tuple[Span]"]
    end
    
    subgraph "Entity Side"
        E["Entity"]
        ED["description: str"]
        ES["sentence_spans: Tuple[Span]"]
        ETITLE["title: str"]
        EID["entity_id: str"]
    end
    
    subgraph "Base Types"
        SPAN["Span<br/>start: int, end: int"]
        TSPAN["TextSpan<br/>extends Span<br/>+ text: str"]
    end
    
    MEP -->|"contextual_mention"| CM
    MEP -->|"entity"| E
    
    CM -->|"mention"| M
    CM -->|"context"| CTX
    
    M -->|"mention_span"| MS
    M -->|"entity_id"| EID
    
    CTX -->|"text"| CTXT
    CTX -->|"sentence_spans"| CTXS
    
    E -->|"description"| ED
    E -->|"sentence_spans"| ES
    E -->|"title"| ETITLE
    
    MS -.->|"is a"| TSPAN
    TSPAN -.->|"extends"| SPAN
```

**Diagram: Mewsli-X Data Schema Hierarchy**

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `MentionEntityPair` | Top-level training example | `contextual_mention`, `entity` |
| `ContextualMention` | Mention in document context | `mention`, `context` |
| `Mention` | Single entity mention | `example_id`, `mention_span`, `entity_id` |
| `Context` | Document text fragment | `text`, `sentence_spans`, `language`, `document_id` |
| `Entity` | Entity representation | `entity_id`, `title`, `description`, `sentence_spans` |
| `TextSpan` | Span with text | `start`, `end`, `text` |
| `Span` | Character offset range | `start`, `end` |

Sources: [third_party/utils_mewslix.py:45-513]()

### Example Data Structure

A typical training example in `wikipedia_pairs-train.jsonl` represents a mention-entity pair:

```
{
  "contextual_mention": {
    "context": {
      "document_title": "...",
      "text": "The verdict came back for Smith, who stepped down...",
      "sentence_spans": [{"start": 0, "end": 54}],
      "language": "en"
    },
    "mention": {
      "example_id": "mewsli-9_en_000123",
      "mention_span": {"start": 26, "end": 31, "text": "Smith"},
      "entity_id": "Q12345"
    }
  },
  "entity": {
    "entity_id": "Q12345",
    "title": "John Smith",
    "description": "John Smith (born 1960) is an American politician...",
    "sentence_spans": [{"start": 0, "end": 51}],
    "description_language": "en"
  }
}
```

Sources: [third_party/utils_mewslix.py:484-513]()

---

## Data Processing Pipeline

### WikiELProcessor

The `WikiELProcessor` class handles loading and processing Mewsli-X data files. It implements the standard processor interface used across XTREME tasks.

```mermaid
graph LR
    subgraph "Input Files"
        TRAIN["wikipedia_pairs-train.jsonl"]
        DEV["wikipedia_pairs-dev.jsonl"]
    end
    
    subgraph "WikiELProcessor"
        GET_TRAIN["get_train_examples()"]
        GET_DEV["get_dev_examples()"]
        LOAD["utils_mewslix.load_jsonl()"]
    end
    
    subgraph "Output"
        EXAMPLES["List[MentionEntityPair]"]
    end
    
    TRAIN --> GET_TRAIN
    DEV --> GET_DEV
    
    GET_TRAIN --> LOAD
    GET_DEV --> LOAD
    
    LOAD --> EXAMPLES
```

**Diagram: WikiELProcessor Data Loading Flow**

Sources: [third_party/processors/mewslix.py:197-240]()

### Feature Conversion

The `convert_wikipedia_examples_to_features()` function transforms `MentionEntityPair` examples into model-ready features using preprocessing and tokenization.

```mermaid
graph TB
    subgraph "Input"
        MEP["MentionEntityPair"]
    end
    
    subgraph "Preprocessing"
        PREP_M["preprocess_mention()"]
        PREP_E["preprocess_entity_description()"]
    end
    
    subgraph "Tokenization"
        TOK_Q["tokenizer.encode_plus()<br/>for mention"]
        TOK_A["tokenizer.encode_plus()<br/>for entity"]
    end
    
    subgraph "Output Features"
        RF["RetrievalSquadFeatures"]
        Q_IDS["q_input_ids"]
        Q_ATT["q_attention_mask"]
        Q_TYPE["q_token_type_ids"]
        A_IDS["a_input_ids"]
        A_ATT["a_attention_mask"]
        A_TYPE["a_token_type_ids"]
    end
    
    MEP -->|"contextual_mention"| PREP_M
    MEP -->|"entity"| PREP_E
    
    PREP_M --> TOK_Q
    PREP_E --> TOK_A
    
    TOK_Q --> Q_IDS
    TOK_Q --> Q_ATT
    TOK_Q --> Q_TYPE
    
    TOK_A --> A_IDS
    TOK_A --> A_ATT
    TOK_A --> A_TYPE
    
    Q_IDS --> RF
    Q_ATT --> RF
    Q_TYPE --> RF
    A_IDS --> RF
    A_ATT --> RF
    A_TYPE --> RF
```

**Diagram: Feature Conversion Pipeline**

Sources: [third_party/processors/mewslix.py:30-69](), [third_party/processors/mewslix.py:77-194]()

### Mention Preprocessing

The `preprocess_mention()` function creates a query string from a `ContextualMention` by:
1. Truncating context to the sentence containing the mention
2. Marking the mention span with delimiters `{ }` 
3. Prepending the mention text to prevent truncation
4. Normalizing whitespace

Example transformation:
```
Input: "The verdict came back for Smith, who stepped down..."
       with mention "Smith" at [26:31]

Output: "Smith: The verdict came back for { Smith }, who stepped down..."
```

Sources: [third_party/utils_mewslix.py:562-611]()

### Entity Description Preprocessing

The `preprocess_entity_description()` function extracts and normalizes the entity description by concatenating all sentences and normalizing whitespace.

Sources: [third_party/utils_mewslix.py:613-618]()

---

## Training Pipeline

### Training Script and Configuration

The `train_mewslix.sh` script configures and launches training with model-specific hyperparameters.

| Model | `MODEL_TYPE` | Learning Rate | Batch Size | Max Length | Epochs |
|-------|-------------|---------------|------------|------------|--------|
| `bert-base-multilingual-cased` | `bert-retrieval` | 2e-5 | 64 | 64 | 2 |
| `xlm-roberta-large` | `xlmr-retrieval` | 1e-5 | 8 | 64 | 2 |

Key configuration:
- **Training language**: English only (`--train_lang en`)
- **Evaluation language**: English only (`--eval_lang en`)
- **Training files**: `wikipedia_pairs-train.jsonl`, `wikipedia_pairs-dev.jsonl`
- **Zero warmup steps**: `--warmup_steps 0`
- **No weight decay**: `--weight_decay 0.0`

Sources: [scripts/train_mewslix.sh:26-82]()

### Training Flow in run_retrieval_el.py

```mermaid
graph TB
    subgraph "Initialization"
        ARGS["Parse Arguments"]
        MODEL_LOAD["Load Model & Tokenizer"]
        DATA_LOAD["load_and_cache_examples()"]
    end
    
    subgraph "Training Loop - train()"
        BATCH["Batch: tuple of 6 tensors"]
        INPUTS["Construct inputs dict"]
        FORWARD["model(**inputs)"]
        LOSS["loss, q_encodings, a_encodings"]
        BACKWARD["loss.backward()"]
        OPTIM["optimizer.step()"]
    end
    
    subgraph "Evaluation - evaluate()"
        EVAL_BATCH["Process batches"]
        EVAL_FORWARD["model(**inputs)"]
        EVAL_LOSS["Compute avg_loss"]
    end
    
    subgraph "Checkpointing"
        SAVE["Save model checkpoint"]
        SAVE_OPT["Save optimizer state"]
    end
    
    ARGS --> MODEL_LOAD
    MODEL_LOAD --> DATA_LOAD
    DATA_LOAD --> BATCH
    
    BATCH --> INPUTS
    INPUTS --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> OPTIM
    
    OPTIM -->|"every logging_steps"| EVAL_BATCH
    OPTIM -->|"every save_steps"| SAVE
    
    EVAL_BATCH --> EVAL_FORWARD
    EVAL_FORWARD --> EVAL_LOSS
    
    SAVE --> SAVE_OPT
```

**Diagram: Training Loop in run_retrieval_el.py**

Sources: [third_party/run_retrieval_el.py:77-261](), [third_party/run_retrieval_el.py:264-321]()

### Input Batch Structure

Each training batch contains 6 tensors (7 during evaluation):

| Index | Tensor | Description |
|-------|--------|-------------|
| 0 | `q_input_ids` | Tokenized mention query IDs |
| 1 | `q_attention_mask` | Attention mask for query |
| 2 | `q_token_type_ids` | Token type IDs for query (None for XLM-R) |
| 3 | `a_input_ids` | Tokenized entity description IDs |
| 4 | `a_attention_mask` | Attention mask for entity |
| 5 | `a_token_type_ids` | Token type IDs for entity (None for XLM-R) |
| 6 | `example_indices` | Example indices (evaluation only) |

Sources: [third_party/run_retrieval_el.py:185-192](), [third_party/run_retrieval_el.py:296-306]()

### Model Architecture: Dual-Encoder

The training script uses specialized retrieval models that implement a dual-encoder architecture:

```mermaid
graph TB
    subgraph "Inputs"
        Q_IN["Query Inputs<br/>q_input_ids<br/>q_attention_mask<br/>q_token_type_ids"]
        A_IN["Answer Inputs<br/>a_input_ids<br/>a_attention_mask<br/>a_token_type_ids"]
    end
    
    subgraph "BertForRetrieval / XLMRobertaForRetrieval"
        Q_ENC["Query Encoder<br/>BERT/XLM-R"]
        A_ENC["Answer Encoder<br/>BERT/XLM-R<br/>(shared weights)"]
        POOL["Pooling Layer<br/>(CLS token)"]
    end
    
    subgraph "Outputs"
        Q_EMB["q_encodings<br/>(query embeddings)"]
        A_EMB["a_encodings<br/>(answer embeddings)"]
        LOSS["Contrastive Loss"]
    end
    
    Q_IN --> Q_ENC
    A_IN --> A_ENC
    
    Q_ENC --> POOL
    A_ENC --> POOL
    
    POOL --> Q_EMB
    POOL --> A_EMB
    
    Q_EMB --> LOSS
    A_EMB --> LOSS
```

**Diagram: Dual-Encoder Architecture for Entity Linking**

The model classes are defined in:
- `BertForRetrieval`: Implements dual-encoder with BERT backbone
- `XLMRobertaForRetrieval`: Implements dual-encoder with XLM-RoBERTa backbone

Both use the same encoder with shared weights to embed both queries (mentions) and answers (entity descriptions) into a common embedding space. During training, the model learns to maximize similarity between correct mention-entity pairs through contrastive loss.

Sources: [third_party/run_retrieval_el.py:58-62](), [third_party/run_retrieval_el.py:194-196]()

### Model Classes Configuration

```mermaid
graph LR
    subgraph "MODEL_CLASSES Dict"
        KEY1["'bert-retrieval'"]
        KEY2["'xlmr-retrieval'"]
    end
    
    subgraph "BERT Components"
        BERT_CFG["BertConfig"]
        BERT_MODEL["BertForRetrieval"]
        BERT_TOK["BertTokenizer"]
    end
    
    subgraph "XLM-R Components"
        XLMR_CFG["XLMRobertaConfig"]
        XLMR_MODEL["XLMRobertaForRetrieval"]
        XLMR_TOK["XLMRobertaTokenizer"]
    end
    
    KEY1 --> BERT_CFG
    KEY1 --> BERT_MODEL
    KEY1 --> BERT_TOK
    
    KEY2 --> XLMR_CFG
    KEY2 --> XLMR_MODEL
    KEY2 --> XLMR_TOK
```

**Diagram: Model Classes Dictionary**

Sources: [third_party/run_retrieval_el.py:58-62]()

---

## Evaluation Pipeline

### Evaluation Script Configuration

The `run_eval_mewslix.sh` script performs evaluation by extracting embeddings and computing retrieval metrics.

```mermaid
graph TB
    subgraph "Input"
        MODEL["Model Directory<br/>or Pretrained Name"]
        DATA["Data Files"]
    end
    
    subgraph "Configuration"
        DETECT["Detect Model Type"]
        SET_DIM["Set Embedding Dimension"]
        SET_CASE["Set Casing Flag"]
    end
    
    subgraph "evaluate_retrieval.py"
        EXTRACT["Extract Embeddings"]
        SEARCH["FAISS Similarity Search"]
        COMPUTE["Compute MRR@K"]
    end
    
    subgraph "Output"
        RESULTS["Evaluation Results"]
        LOG["eval.log"]
    end
    
    MODEL --> DETECT
    DATA --> EXTRACT
    
    DETECT --> SET_DIM
    DETECT --> SET_CASE
    
    SET_DIM --> EXTRACT
    SET_CASE --> EXTRACT
    
    EXTRACT --> SEARCH
    SEARCH --> COMPUTE
    COMPUTE --> RESULTS
    RESULTS --> LOG
```

**Diagram: Evaluation Pipeline Flow**

| Model | `MODEL_TYPE` | `DIM` | `DO_LOWER_CASE` |
|-------|-------------|-------|-----------------|
| `bert-base-multilingual-cased*` | `bert-retrieval` | 768 | (empty) |
| `xlm-roberta-large*` | `xlmr-retrieval` | 1024 | `--do_lower_case` |

Sources: [scripts/run_eval_mewslix.sh:1-65]()

### Evaluation Process

The evaluation calls `evaluate_retrieval.py` with these key parameters:

```bash
python evaluate_retrieval.py \
  --model_type $MODEL_TYPE \
  --model_name_or_path $MODEL \
  --embed_size $DIM \
  --batch_size 100 \
  --task_name mewslix \
  --pool_type cls \
  --max_seq_length 64 \
  --dist cosine \
  $DO_LOWER_CASE
```

The evaluation script:
1. Loads test data for each language
2. Extracts embeddings for mentions and entities
3. Builds FAISS index for entity embeddings
4. Performs nearest-neighbor search
5. Computes MRR@20 for each language
6. Reports macro-averaged score

Sources: [scripts/run_eval_mewslix.sh:53-65]()

### MRR@K Metric

Mean Reciprocal Rank at K (MRR@K) measures how highly the correct entity is ranked in the top-K predictions.

**Formula:**
```
MRR@K = (1/N) × Σ (1 / rank_i)
```

where:
- N = number of test examples
- rank_i = position of the correct entity in predictions (1-indexed)
- If correct entity not in top-K, contribution is 0

The metric is computed per language, then macro-averaged across all 11 test languages.

```mermaid
graph LR
    subgraph "Per-Language Scores"
        AR["Arabic MRR"]
        DE["German MRR"]
        EN["English MRR"]
        ES["Spanish MRR"]
        FA["Farsi MRR"]
        JA["Japanese MRR"]
        PL["Polish MRR"]
        RO["Romanian MRR"]
        TA["Tamil MRR"]
        TR["Turkish MRR"]
        UK["Ukrainian MRR"]
    end
    
    subgraph "Aggregation"
        SUM["Sum all MRR scores"]
        AVG["Divide by 11"]
    end
    
    subgraph "Final Score"
        MACRO["Macro-Averaged MRR@20"]
    end
    
    AR --> SUM
    DE --> SUM
    EN --> SUM
    ES --> SUM
    FA --> SUM
    JA --> SUM
    PL --> SUM
    RO --> SUM
    TA --> SUM
    TR --> SUM
    UK --> SUM
    
    SUM --> AVG
    AVG --> MACRO
```

**Diagram: MRR@K Aggregation Across Languages**

Sources: [third_party/utils_mewslix.py:623-696](), [third_party/utils_mewslix.py:698-771]()

### Evaluation Functions

The evaluation functions in `utils_mewslix.py` provide the scoring implementation:

| Function | Purpose | Inputs | Output |
|----------|---------|--------|--------|
| `mean_reciprocal_rank()` | Compute MRR for single language | `golds`, `predictions` | float |
| `evaluate()` | Evaluate one set of predictions | `gold_data`, `predictions`, `k` | float (MRR@K) |
| `evaluate_all()` | Evaluate all languages | `gold_file_pattern`, `pred_file_pattern`, `k` | float (macro-avg) |

**Gold Data Format:** Dictionary mapping `example_id` → `[entity_id]` (singleton list)

**Prediction Format:** Dictionary mapping `example_id` → `[entity_id_1, entity_id_2, ..., entity_id_k]` (ranked list)

Sources: [third_party/utils_mewslix.py:623-650](), [third_party/utils_mewslix.py:652-696](), [third_party/utils_mewslix.py:698-771]()

---

## Integration with Retrieval Evaluation System

Mewsli-X integrates with the unified retrieval evaluation infrastructure described in [Retrieval Evaluation](#5.1). The `evaluate_retrieval.py` script handles:

1. **Embedding Extraction:** Uses the trained model to encode mentions and entities
2. **Index Building:** Creates FAISS index for efficient similarity search
3. **Retrieval:** Finds top-K nearest entity embeddings for each mention
4. **Scoring:** Calls `utils_mewslix.evaluate_all()` to compute MRR@20

The evaluation outputs per-language results and macro-averaged scores in the format expected by the benchmark evaluation system.

Sources: [scripts/run_eval_mewslix.sh:53-65]()

---

## File Structure Summary

```mermaid
graph TB
    subgraph "Training Scripts"
        TRAIN_SH["scripts/train_mewslix.sh"]
        TRAIN_PY["third_party/run_retrieval_el.py"]
    end
    
    subgraph "Evaluation Scripts"
        EVAL_SH["scripts/run_eval_mewslix.sh"]
        EVAL_PY["third_party/evaluate_retrieval.py"]
    end
    
    subgraph "Data Processing"
        PROC["processors/mewslix.py"]
        UTILS["utils_mewslix.py"]
    end
    
    subgraph "Model Code"
        BERT_RET["bert.py<br/>BertForRetrieval"]
        XLMR_RET["xlm_roberta.py<br/>XLMRobertaForRetrieval"]
    end
    
    subgraph "Data Files"
        TRAIN_DATA["download/mewslix/<br/>wikipedia_pairs-train.jsonl"]
        DEV_DATA["download/mewslix/<br/>wikipedia_pairs-dev.jsonl"]
        TEST_DATA["download/mewslix/<br/>test-{lang}.json"]
    end
    
    TRAIN_SH --> TRAIN_PY
    TRAIN_PY --> PROC
    TRAIN_PY --> UTILS
    TRAIN_PY --> BERT_RET
    TRAIN_PY --> XLMR_RET
    
    EVAL_SH --> EVAL_PY
    EVAL_PY --> UTILS
    
    PROC --> UTILS
    
    TRAIN_DATA --> PROC
    DEV_DATA --> PROC
    TEST_DATA --> EVAL_PY
```

**Diagram: Mewsli-X File Dependencies**

Sources: All files listed above

---

## Key Implementation Details

### Context Truncation

The `truncate()` method on `ContextualMention` and `Context` provides sentence-level context windowing. For Mewsli-X preprocessing, mentions are truncated to `window_size=0` (1 sentence only) to fit within the 64-token maximum sequence length.

Sources: [third_party/utils_mewslix.py:298-362](), [third_party/utils_mewslix.py:448-482](), [third_party/utils_mewslix.py:580-581]()

### Marker Escaping

The preprocessing handles pre-existing marker symbols `{` and `}` in text by escaping them to `(` and `)` using regex substitution to prevent conflicts with mention span markers.

Sources: [third_party/utils_mewslix.py:20-24](), [third_party/utils_mewslix.py:587-593]()

### Shared Encoder Weights

Both `BertForRetrieval` and `XLMRobertaForRetrieval` use a single encoder with shared weights to embed both queries and answers. This siamese architecture ensures the embeddings exist in a common space for similarity comparison.

Sources: [third_party/run_retrieval_el.py:58-62]()

### Caching

The training script implements feature caching to speed up repeated runs. Cached features are stored as:
```
cached_wikipedia_el_{train/dev}_{model}_{max_seq_length}_{language}
```

Sources: [third_party/run_retrieval_el.py:330-343]()

---

