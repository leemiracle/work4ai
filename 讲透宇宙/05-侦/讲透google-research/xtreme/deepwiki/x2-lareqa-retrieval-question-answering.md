<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · extra page LAReQA (Retrieval Question Answering) · fetched 2026-11-24 -->

# LAReQA (Retrieval Question Answering)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_lareqa.sh](scripts/run_eval_lareqa.sh)
- [scripts/train_lareqa.sh](scripts/train_lareqa.sh)
- [third_party/processors/lareqa.py](third_party/processors/lareqa.py)
- [third_party/processors/sb_sed.py](third_party/processors/sb_sed.py)
- [third_party/run_retrieval_qa.py](third_party/run_retrieval_qa.py)
- [third_party/utils_lareqa.py](third_party/utils_lareqa.py)

</details>



## Purpose and Scope

LAReQA is a cross-lingual retrieval-based question answering task within the XTREME benchmark. This page documents the data format, dual-encoder architecture, training pipeline, and mAP@20 evaluation methodology specific to LAReQA.

For other retrieval tasks (Mewsli-X entity linking), see [3.1.2](#3.1.2). For bitext mining and sentence retrieval tasks (BUCC2018, Tatoeba), see [3.1.3](#3.1.3). For the unified retrieval evaluation infrastructure used across all retrieval tasks, see [5.1](#5.1).

## Overview

LAReQA adapts the SQuAD question-answering dataset into a retrieval task where the model must retrieve the correct answer sentence from a pool of candidate sentences. The system:

- Trains a dual-encoder model on English SQuAD v1.1 data
- Encodes questions and answer candidates separately
- Retrieves answers using cosine similarity between embeddings
- Evaluates cross-lingually on multiple language-specific SQuAD variants
- Uses mean Average Precision at 20 (mAP@20) as the primary metric

**Sources:** [third_party/run_retrieval_qa.py:1-20](), [scripts/train_lareqa.sh:15-16](), [scripts/run_eval_lareqa.sh:16-18]()

## Data Format and Structure

### SQuAD-Based Format

LAReQA uses SQuAD v1.1 JSON format with additional sentence-level annotations. Each data file contains passages with questions and answers:

| Field | Type | Description |
|-------|------|-------------|
| `data` | List[Passage] | Top-level list of passages |
| `paragraphs` | List[Paragraph] | Paragraphs within each passage |
| `context` | String | Full paragraph text |
| `sentence_breaks` | List[Tuple[int, int]] | (start, end) positions of sentences |
| `qas` | List[QA] | Question-answer pairs for the paragraph |
| `id` | String | Unique question ID (xling_id across languages) |
| `question` | String | Question text |
| `answers` | List[Answer] | Answer annotations (only first used) |
| `answer_start` | Integer | Character offset of answer in context |

**Sources:** [third_party/processors/lareqa.py:215-240](), [third_party/utils_lareqa.py:250-280]()

### Sentence Breaking

The system uses `infer_sentence_breaks` to split paragraphs into sentence-level candidates:

```mermaid
graph LR
    A["Paragraph Text"] --> B["sb_sed.infer_sentence_breaks()"]
    B --> C["Sentence Breaks<br/>(start, end) tuples"]
    C --> D["Extract Answer Sentence"]
    C --> E["Extract All Candidates"]
    D --> F["RetrievalSquadExample"]
    E --> F
```

The sentence breaker handles special cases including abbreviations (Dr., Mrs., etc.), initials, and Wikipedia-specific patterns to achieve ~99.6% F1.

**Sources:** [third_party/processors/sb_sed.py:26-149](), [third_party/processors/lareqa.py:249]()

## Data Structures

### Question and Candidate Classes

```mermaid
classDiagram
    class Question {
        +String question
        +String xling_id
        +String uid
        +String language
        +np.array encoding
        +__init__(question, xling_id, lang)
        +__hash__()
        +__eq__()
    }
    
    class Candidate {
        +String uid
        +String sentence
        +String context
        +String language
        +np.array encoding
        +__init__(sentence, context, lang, context_id, sent_pos)
        +__hash__()
        +__eq__()
    }
    
    class QuestionSet {
        +OrderedDict by_uid
        +Dict by_xling_id
        +Dict by_lang
        +Dict pos
        +add(question)
        +as_list()
        +filter_by_langs(langs)
        +get_encodings()
    }
    
    class CandidateSet {
        +OrderedDict by_uid
        +Dict by_xling_id
        +Dict by_lang
        +Dict pos
        +add_or_retrieve_candidate(candidate)
        +update_xling_id(candidate, xling_id)
        +filter_by_langs(langs)
        +get_encodings()
        +by_xling_id_get_langs(xling_id, langs)
    }
    
    QuestionSet "1" --> "*" Question : contains
    CandidateSet "1" --> "*" Candidate : contains
```

**Key Design:**
- `xling_id` links the same QA pair across languages for cross-lingual evaluation
- `uid` uniquely identifies each question/candidate instance
- `pos` dictionary maps objects to positions in the ordered dictionary for efficient indexing
- Both sets support filtering by language and retrieving encodings as numpy arrays

**Sources:** [third_party/utils_lareqa.py:5-187]()

## Data Processing Pipeline

### From SQuAD JSON to Model Features

```mermaid
graph TB
    subgraph Input["SQuAD JSON Input"]
        JSON["squad/train-v1.1.json<br/>squad/dev-v1.1.json"]
    end
    
    subgraph Processor["RetrievalSquadProcessor"]
        LOAD["get_train_examples()<br/>get_dev_examples()"]
        CREATE["_create_examples()"]
    end
    
    subgraph Examples["RetrievalSquadExample"]
        EX["qas_id<br/>question_text<br/>answer_text<br/>sentence_text<br/>paragraph_text<br/>paragraph_id"]
    end
    
    subgraph Conversion["Feature Conversion"]
        CONV["retrieval_squad_convert_examples_to_features()"]
        TOK["tokenizer.encode_plus()<br/>for question and answer"]
    end
    
    subgraph Features["RetrievalSquadFeatures"]
        FEAT["q_input_ids, q_attention_mask, q_token_type_ids<br/>a_input_ids, a_attention_mask, a_token_type_ids<br/>qas_id, example_index, unique_id"]
    end
    
    subgraph Dataset["PyTorch TensorDataset"]
        TENSORS["6 or 7 tensors<br/>(+example_index for eval)"]
    end
    
    JSON --> LOAD
    LOAD --> CREATE
    CREATE --> EX
    EX --> CONV
    CONV --> TOK
    TOK --> FEAT
    FEAT --> TENSORS
```

**Sources:** [third_party/processors/lareqa.py:191-311](), [third_party/processors/lareqa.py:32-69](), [third_party/processors/lareqa.py:77-187]()

### Processing Steps

1. **Load Examples** ([lareqa.py:199-240]()):
   - `RetrievalSquadProcessor.get_train_examples()` or `get_dev_examples()`
   - Reads JSON and calls `_create_examples()`

2. **Extract Sentences** ([lareqa.py:242-310]()):
   - For each paragraph, use `infer_sentence_breaks()` to identify sentence boundaries
   - For each question-answer pair, find the sentence containing the answer
   - Create `RetrievalSquadExample` with question, answer sentence, and full paragraph context

3. **Convert to Features** ([lareqa.py:32-69]()):
   - `retrieval_squad_convert_example_to_features()` tokenizes separately:
     - **Question**: `tokenizer.encode_plus(question_text, max_length=max_query_length)`
     - **Answer**: `tokenizer.encode_plus(sentence_text + paragraph_text, max_length=max_answer_length)`
   - Note: answer includes both sentence and paragraph for context

4. **Build Dataset** ([lareqa.py:152-184]()):
   - Convert to PyTorch tensors
   - Training dataset: 6 tensors (q_input_ids, q_attention_mask, q_token_type_ids, a_input_ids, a_attention_mask, a_token_type_ids)
   - Evaluation dataset: 7 tensors (adds example_index for result tracking)

**Sources:** [third_party/processors/lareqa.py:32-311]()

## Model Architecture

### Dual-Encoder Design

LAReQA uses specialized retrieval models that encode questions and answers into a shared embedding space:

```mermaid
graph TB
    subgraph Input["Input Batch"]
        Q["Question Tokens<br/>q_input_ids<br/>q_attention_mask<br/>q_token_type_ids"]
        A["Answer Tokens<br/>a_input_ids<br/>a_attention_mask<br/>a_token_type_ids"]
    end
    
    subgraph Encoders["Dual Encoders (Shared Weights)"]
        QENC["Question Encoder<br/>BertModel / XLMRobertaModel"]
        AENC["Answer Encoder<br/>BertModel / XLMRobertaModel"]
    end
    
    subgraph Pooling["CLS Token Pooling"]
        QPOOL["Question CLS Token<br/>[batch, hidden_size]"]
        APOOL["Answer CLS Token<br/>[batch, hidden_size]"]
    end
    
    subgraph Loss["Contrastive Loss"]
        SIM["Compute Similarity Matrix<br/>q_encodings @ a_encodings.T"]
        LABELS["Positive pairs on diagonal"]
        CE["Cross-Entropy Loss"]
    end
    
    Q --> QENC
    A --> AENC
    QENC --> QPOOL
    AENC --> APOOL
    QPOOL --> SIM
    APOOL --> SIM
    SIM --> LABELS
    LABELS --> CE
```

**Sources:** [third_party/bert.py]() (referenced in run_retrieval_qa.py:39), [third_party/xlm_roberta.py]() (referenced in run_retrieval_qa.py:41)

### Model Classes

| Model Type | Config Class | Model Class | Tokenizer Class | Embedding Dimension |
|------------|-------------|-------------|-----------------|---------------------|
| `bert-retrieval` | `BertConfig` | `BertForRetrieval` | `BertTokenizer` | 768 |
| `xlmr-retrieval` | `XLMRobertaConfig` | `XLMRobertaForRetrieval` | `XLMRobertaTokenizer` | 1024 (large) |

**Key Characteristics:**
- Both encoders share the same underlying transformer weights
- CLS token pooling extracts fixed-size representations
- Cosine distance used for retrieval (specified via `--dist cosine` in evaluation)
- XLM-RoBERTa variant requires `--do_lower_case` flag

**Sources:** [third_party/run_retrieval_qa.py:52-62](), [scripts/train_lareqa.sh:36-42](), [scripts/run_eval_lareqa.sh:37-45]()

## Training Pipeline

### Training Script Workflow

```mermaid
graph TB
    subgraph Setup["Initialization"]
        ARGS["Parse Arguments<br/>Model, data paths, hyperparams"]
        DEVICE["Setup CUDA/Distributed Training"]
        MODEL["Load Pretrained Model<br/>BertForRetrieval / XLMRobertaForRetrieval"]
        TOK["Load Tokenizer"]
    end
    
    subgraph Data["Data Loading"]
        LOAD["load_and_cache_examples()"]
        CACHE["Check cached features"]
        PROC["RetrievalSquadProcessor"]
        CONVERT["retrieval_squad_convert_examples_to_features()"]
        DATASET["TensorDataset"]
    end
    
    subgraph Training["Training Loop"]
        SAMPLER["RandomSampler / DistributedSampler"]
        DATALOADER["DataLoader"]
        OPTIM["AdamW Optimizer"]
        SCHED["Linear Warmup Scheduler"]
        EPOCH["For each epoch"]
        BATCH["For each batch"]
        FORWARD["model(q_*, a_*) → loss"]
        BACKWARD["loss.backward()"]
        STEP["optimizer.step()"]
        CKPT["Save checkpoints every save_steps"]
    end
    
    subgraph Evaluation["Optional Evaluation"]
        EVAL["evaluate() during training"]
        LOSS["Compute avg_loss on dev set"]
    end
    
    ARGS --> DEVICE
    DEVICE --> MODEL
    MODEL --> TOK
    TOK --> LOAD
    LOAD --> CACHE
    CACHE -->|Miss| PROC
    PROC --> CONVERT
    CONVERT --> DATASET
    CACHE -->|Hit| DATASET
    DATASET --> SAMPLER
    SAMPLER --> DATALOADER
    DATALOADER --> OPTIM
    OPTIM --> SCHED
    SCHED --> EPOCH
    EPOCH --> BATCH
    BATCH --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> STEP
    STEP --> CKPT
    STEP --> EVAL
```

**Sources:** [third_party/run_retrieval_qa.py:391-717]()

### Key Training Parameters

The training script `train_lareqa.sh` uses the following default hyperparameters:

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `MAX_SEQ_LEN` | 352 | Total sequence length (query + answer) |
| `MAX_QUERY_LEN` | 96 | Maximum question length in tokens |
| `MAX_ANSWER_LEN` | 256 | Maximum answer+context length in tokens |
| `NUM_EPOCHS` | 3.0 | Number of training epochs |
| `LR` | 2e-5 | Learning rate |
| `PER_GPU_BATCH_SIZE` | 4 | Batch size per GPU |
| `GRAD_ACC_STEPS` | 4 | Gradient accumulation steps |
| `--warmup_steps` | 0 | No warmup by default |
| `--weight_decay` | 0.0 | No weight decay |
| `--logging_steps` | 1000 | Log metrics every 1000 steps |
| `--save_steps` | 1000 | Save checkpoint every 1000 steps |

**Effective batch size:** `PER_GPU_BATCH_SIZE × GRAD_ACC_STEPS × NUM_GPUS = 4 × 4 × 1 = 16` (single GPU)

**Sources:** [scripts/train_lareqa.sh:26-73]()

### Training Data

```python
# Training file: English SQuAD v1.1
--train_file $DATA_DIR/squad/train-v1.1.json
--predict_file $DATA_DIR/squad/dev-v1.1.json
--train_lang en
--eval_lang en
```

The model is trained exclusively on English data, enabling zero-shot cross-lingual transfer during evaluation.

**Sources:** [scripts/train_lareqa.sh:55-72]()

### Training Function Details

The `train()` function ([run_retrieval_qa.py:77-259]()) implements the training loop:

1. **Setup** ([run_retrieval_qa.py:79-104]()):
   - Initialize TensorBoard writer
   - Create data loader with appropriate sampler
   - Calculate total training steps
   - Setup AdamW optimizer with linear warmup scheduler

2. **FP16 Support** ([run_retrieval_qa.py:114-120]()):
   - Optional NVIDIA Apex mixed precision training
   - Controlled via `--fp16` and `--fp16_opt_level` flags

3. **Distributed Training** ([run_retrieval_qa.py:122-130]()):
   - Multi-GPU with `torch.nn.DataParallel`
   - Distributed with `torch.nn.parallel.DistributedDataParallel`

4. **Batch Processing** ([run_retrieval_qa.py:175-219]()):
   - Extract question and answer features from batch
   - Forward pass through model: `outputs = model(**inputs)`
   - Loss is first element of outputs: `loss = outputs[0]`
   - Backward pass with gradient accumulation

5. **Checkpointing** ([run_retrieval_qa.py:232-247]()):
   - Save model, tokenizer, optimizer, and scheduler states
   - Checkpoint naming: `checkpoint-{global_step}`

**Sources:** [third_party/run_retrieval_qa.py:77-259]()

## Evaluation Process

### Evaluation Script Workflow

```mermaid
graph TB
    subgraph Load["Model Loading"]
        CKPT["Load Fine-tuned Checkpoint<br/>e.g., checkpoint-9000"]
        MODEL["BertForRetrieval / XLMRobertaForRetrieval"]
    end
    
    subgraph Extract["Embedding Extraction"]
        SCRIPT["evaluate_retrieval.py --extract_embeds"]
        QSET["Load QuestionSet from data"]
        CSET["Load CandidateSet from data"]
        QENC["Encode all questions → question_encodings.npy"]
        CENC["Encode all candidates → candidate_encodings.npy"]
    end
    
    subgraph Retrieval["Similarity Search"]
        SIM["Compute cosine similarity<br/>questions @ candidates.T"]
        RANK["Rank candidates per question"]
        TOP20["Retrieve top-20 candidates"]
    end
    
    subgraph Metrics["Metric Computation"]
        GOLD["Identify gold candidates<br/>by xling_id"]
        AP["Compute AP@20 per question"]
        MAP["Mean AP@20 across questions"]
    end
    
    CKPT --> MODEL
    MODEL --> SCRIPT
    SCRIPT --> QSET
    SCRIPT --> CSET
    QSET --> QENC
    CSET --> CENC
    QENC --> SIM
    CENC --> SIM
    SIM --> RANK
    RANK --> TOP20
    TOP20 --> GOLD
    GOLD --> AP
    AP --> MAP
```

**Sources:** [scripts/run_eval_lareqa.sh:1-69](), [third_party/utils_lareqa.py:348-383]()

### Evaluation Steps

1. **Checkpoint Selection** ([run_eval_lareqa.sh:24-26]()):
   - Default checkpoints based on validation performance
   - mBERT: `checkpoint-9000`
   - XLM-R: `checkpoint-10000`

2. **Embedding Extraction** ([run_eval_lareqa.sh:54-68]()):
   ```bash
   python evaluate_retrieval.py \
     --model_type $MODEL_TYPE \
     --model_name_or_path $MODEL_PATH \
     --embed_size $DIM \
     --task_name lareqa \
     --pool_type cls \
     --extract_embeds \
     --dist cosine
   ```

3. **Data Loading** ([utils_lareqa.py:219-247]()):
   - `load_data()` reads SQuAD JSON files per language
   - Creates `QuestionSet` and `CandidateSet` with cross-lingual IDs
   - Each candidate corresponds to one sentence from the corpus

4. **Encoding** ([utils_lareqa.py:189-217]()):
   - `set_encodings()` populates encoding fields in Question/Candidate objects
   - Questions encoded in chunks of 100
   - Candidates encoded in chunks of 50

5. **mAP@20 Calculation** ([utils_lareqa.py:362-383]()):
   ```python
   def mean_avg_prec_at_k(question_set, candidate_set, k=20):
       # For each question:
       # 1. Compute similarity with all candidates
       # 2. Rank candidates by similarity
       # 3. Identify gold candidates via xling_id
       # 4. Compute AP@20
       # Return mean across all questions
   ```

**Sources:** [scripts/run_eval_lareqa.sh:54-68](), [third_party/utils_lareqa.py:189-383]()

### Average Precision at K

The AP@k metric ([utils_lareqa.py:348-359]()) measures ranking quality:

```python
def average_precision_at_k(targets, ranked_predictions, k=20):
    """
    For each relevant item in top-k:
    - Compute precision at that position
    - Average precisions weighted by number of relevant items
    """
    score = 0.0
    hits = 0.0
    for i, pred in enumerate(ranked_predictions[:k]):
        if pred in targets and pred not in ranked_predictions[:i]:
            hits += 1.0
            score += hits / (i + 1.0)
    return score / min(len(targets), k)
```

**mAP@20** averages AP@20 across all questions in the evaluation set.

**Sources:** [third_party/utils_lareqa.py:348-359]()

## Cross-Lingual Evaluation

LAReQA supports zero-shot cross-lingual evaluation through its xling_id system:

| Language Code | Evaluation Data |
|--------------|-----------------|
| `en` | English SQuAD |
| `es` | Spanish SQuAD |
| `de` | German SQuAD |
| `ar` | Arabic SQuAD |
| `hi` | Hindi SQuAD |
| `vi` | Vietnamese SQuAD |
| `zh` | Chinese SQuAD |

**Cross-lingual Setup:**
- Questions and candidates can be from different languages
- `xling_id` links equivalent QA pairs across languages
- Enables evaluation of question translation (e.g., English question → German answer)
- Filters applied via `QuestionSet.filter_by_langs()` and `CandidateSet.filter_by_langs()`

**Sources:** [third_party/utils_lareqa.py:96-101](), [third_party/utils_lareqa.py:148-160](), [third_party/utils_lareqa.py:166-186]()

## File Organization

| File Path | Purpose |
|-----------|---------|
| [third_party/run_retrieval_qa.py]() | Main training script with model loading, training loop, evaluation |
| [third_party/processors/lareqa.py]() | Data processor, example/feature classes, feature conversion |
| [third_party/utils_lareqa.py]() | Question/Candidate data structures, encoding utilities, mAP metric |
| [third_party/processors/sb_sed.py]() | Sentence breaking utility for extracting answer sentences |
| [scripts/train_lareqa.sh]() | Shell script to launch training with default hyperparameters |
| [scripts/run_eval_lareqa.sh]() | Shell script to run evaluation on trained checkpoint |
| [third_party/bert.py]() | `BertForRetrieval` model implementation (referenced) |
| [third_party/xlm_roberta.py]() | `XLMRobertaForRetrieval` model implementation (referenced) |

**Sources:** File paths listed in table above

---

