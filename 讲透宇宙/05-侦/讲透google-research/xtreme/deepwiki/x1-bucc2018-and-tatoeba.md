<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · extra page BUCC2018 and Tatoeba · fetched 2026-11-24 -->

# BUCC2018 and Tatoeba

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_bucc2018.sh](scripts/run_bucc2018.sh)
- [third_party/evaluate_retrieval.py](third_party/evaluate_retrieval.py)
- [third_party/processors/pawsx.py](third_party/processors/pawsx.py)
- [third_party/utils_retrieve.py](third_party/utils_retrieve.py)

</details>



## Purpose and Scope

This document describes the BUCC2018 bitext mining task and the Tatoeba sentence retrieval task, two of the four retrieval tasks in the XTREME benchmark. Both tasks evaluate cross-lingual sentence representations by extracting embeddings from multilingual models and performing similarity-based retrieval without task-specific fine-tuning.

For information about the other retrieval tasks (LAReQA and Mewsli-X) which use specialized dual-encoder architectures, see [LAReQA](#3.1.1) and [Mewsli-X](#3.1.2). For general retrieval evaluation infrastructure, see [Retrieval Evaluation](#5.1). For shared retrieval utilities, see [Retrieval Utilities](#6.1).

## Task Overview

Both BUCC2018 and Tatoeba are evaluated using the same entry point in [third_party/evaluate_retrieval.py]() but with different evaluation methodologies:

| Aspect | BUCC2018 | Tatoeba |
|--------|----------|---------|
| **Task Type** | Bitext mining | Sentence retrieval |
| **Objective** | Find parallel sentence pairs in two languages | Find closest English translation for each source sentence |
| **Evaluation** | F1 score with threshold optimization | Accuracy (exact match) |
| **Search Direction** | Bidirectional (forward + backward) | Unidirectional (source → target) |
| **Data Splits** | dev, test | test only |
| **Languages** | 4 pairs: {de,fr,ru,zh}-en | 36 languages paired with en |
| **Metric** | F1 (precision/recall trade-off) | Accuracy |
| **Threshold** | Optimized on dev set | Not used |

Sources: [third_party/evaluate_retrieval.py:476-507](), [third_party/evaluate_retrieval.py:780-812]()

## BUCC2018 Bitext Mining

### Task Description

BUCC2018 (Building and Using Comparable Corpora) evaluates the ability to mine parallel sentences from comparable corpora. Given two sets of sentences in different languages, the task is to identify which sentences are translations of each other. This is a crucial capability for building parallel corpora from web data.

### Data Format

BUCC2018 data consists of files with ID-sentence pairs:

```
<id>\t<sentence>
```

For each language pair (e.g., de-en), there are four files per split:
- `{src}-{tgt}.{split}.{src}.txt` - Source language sentences (extracted from column 2)
- `{src}-{tgt}.{split}.{tgt}.txt` - Target language sentences (extracted from column 2)  
- `{src}-{tgt}.{split}.{src}.id` - Source language IDs (extracted from column 1)
- `{src}-{tgt}.{split}.{tgt}.id` - Target language IDs (extracted from column 1)
- `{src}-{tgt}.{split}.gold` - Gold alignments (format: `{src_id}\t{tgt_id}`)

Sources: [scripts/run_bucc2018.sh:49-55]()

### Workflow Diagram

```mermaid
flowchart TB
    subgraph Input["Input Data"]
        SRC_FILE["source.txt<br/>(sentences)"]
        TGT_FILE["target.txt<br/>(sentences)"]
        SRC_ID["source.id<br/>(IDs)"]
        TGT_ID["target.id<br/>(IDs)"]
        GOLD["gold file<br/>(alignments)"]
    end
    
    subgraph EmbeddingExtraction["Embedding Extraction"]
        TOKENIZE["tokenize_text()<br/>Tokenize sentences"]
        EXTRACT["extract_embeddings()<br/>Extract multi-layer embeddings"]
        SRC_EMB["src.emb_{0..11}.npy"]
        TGT_EMB["tgt.emb_{0..11}.npy"]
    end
    
    subgraph Mining["Bitext Mining"]
        LOAD["load_embeddings()<br/>Load specific layer"]
        UNIFY["unique_embeddings()<br/>Deduplicate"]
        NORMALIZE["faiss.normalize_L2()<br/>Normalize if cosine"]
        KNN_FWD["knn(x, y)<br/>Forward search"]
        KNN_BWD["knn(y, x)<br/>Backward search"]
        SCORE["score_candidates()<br/>Compute scores"]
        MINE["mine_bitext()<br/>Extract candidates"]
        CAND_FILE["candidates_N.tsv<br/>(score, src, tgt)"]
    end
    
    subgraph Evaluation["Evaluation"]
        READ_CAND["read_candidate2score()<br/>Parse candidates"]
        OPTIMIZE["bucc_optimize()<br/>Find best threshold"]
        EXTRACT_BT["bucc_extract()<br/>Extract pairs > threshold"]
        COMPUTE["Compute P/R/F1"]
        RESULTS["Results:<br/>threshold, precision, recall, F1"]
    end
    
    SRC_FILE --> TOKENIZE
    TGT_FILE --> TOKENIZE
    TOKENIZE --> EXTRACT
    EXTRACT --> SRC_EMB
    EXTRACT --> TGT_EMB
    
    SRC_EMB --> LOAD
    TGT_EMB --> LOAD
    LOAD --> UNIFY
    UNIFY --> NORMALIZE
    NORMALIZE --> KNN_FWD
    NORMALIZE --> KNN_BWD
    KNN_FWD --> SCORE
    KNN_BWD --> SCORE
    SCORE --> MINE
    MINE --> CAND_FILE
    
    CAND_FILE --> READ_CAND
    SRC_ID --> READ_CAND
    TGT_ID --> READ_CAND
    READ_CAND --> OPTIMIZE
    GOLD --> OPTIMIZE
    OPTIMIZE --> EXTRACT_BT
    EXTRACT_BT --> COMPUTE
    COMPUTE --> RESULTS
```

Sources: [third_party/evaluate_retrieval.py:476-507](), [third_party/utils_retrieve.py:131-229]()

### Embedding Extraction

BUCC2018 uses the `extract_embeddings` function which outputs embeddings from multiple transformer layers:

```mermaid
flowchart LR
    subgraph Process["extract_embeddings()"]
        TOKENIZE["tokenize_text()<br/>Tokenize with model tokenizer"]
        BATCH["prepare_batch()<br/>Create input tensors"]
        MODEL["model(**batch)<br/>Forward pass"]
        POOL["mean_pool_embedding()<br/>or cls_pool_embedding()"]
        SAVE["Save to .npy files"]
    end
    
    TEXT["text_file"] --> TOKENIZE
    TOKENIZE --> BATCH
    BATCH --> MODEL
    MODEL --> POOL
    POOL --> SAVE
    SAVE --> EMB["emb_0.npy ... emb_11.npy"]
    
    CONFIG["Config:<br/>--num_layers<br/>--pool_type<br/>--embed_size"] -.-> POOL
```

Key parameters:
- `--num_layers`: Number of layers to extract (default: 12)
- `--pool_type`: Pooling strategy ("mean" or "cls")
- `--specific_layer`: Which layer to use for mining (default: 7 for BERT)

The function extracts embeddings from the last N layers of the model and saves each layer separately. For BUCC2018, typically layer 7 is used as it has been found to perform best for sentence similarity tasks.

Sources: [third_party/evaluate_retrieval.py:167-224](), [third_party/evaluate_retrieval.py:279-299]()

### Bitext Mining Algorithm

The `mine_bitext` function implements the core mining algorithm:

1. **Deduplicate sentences**: Uses `unique_embeddings` to handle repeated sentences
2. **Normalize embeddings**: Applies L2 normalization for cosine distance
3. **Bidirectional KNN search**:
   - Forward: For each source sentence, find K nearest target sentences
   - Backward: For each target sentence, find K nearest source sentences
4. **Score candidates**: Compute similarity scores with margin function
5. **Extract pairs**: Use retrieval strategy to select final candidates

The retrieval strategy (`--retrieval` parameter) can be:
- `max`: Take union of forward and backward, sort by score (default)
- `intersect`: Only pairs where both directions agree
- `fwd`: Forward direction only
- `bwd`: Backward direction only

Sources: [third_party/utils_retrieve.py:131-229]()

### Margin Functions

Three margin functions are supported for scoring:

| Margin Type | Formula | Purpose |
|-------------|---------|---------|
| `ratio` | similarity / mean_neighborhood | Relative to average (default) |
| `distance` | similarity - mean_neighborhood | Absolute difference |
| `absolute` | similarity | Raw similarity only |

The `ratio` margin normalizes the score by the average similarity of the neighborhood, making it more robust to varying embedding distributions.

Sources: [third_party/utils_retrieve.py:167-172]()

### KNN Search Implementation

Two implementations are provided based on hardware availability:

```mermaid
flowchart TB
    KNN["knn(x, y, k, use_gpu, dist)"]
    
    KNN --> GPU{"use_gpu?"}
    GPU -->|true| KNNGPU["knnGPU(x, y, k)<br/>Batch processing<br/>Multi-GPU support"]
    GPU -->|false| KNNCPU["knnCPU(x, y, k, dist)<br/>Single FAISS index"]
    
    KNNGPU --> FAISS_GPU["faiss.index_cpu_to_all_gpus()<br/>faiss.IndexFlatIP"]
    KNNCPU --> FAISS_CPU{"dist == 'cosine'?"}
    FAISS_CPU -->|true| IP["faiss.IndexFlatIP<br/>(inner product)"]
    FAISS_CPU -->|false| L2["faiss.IndexFlatL2<br/>(L2 distance)"]
    
    IP --> SEARCH["idx.search(x, k)"]
    L2 --> SEARCH
    FAISS_GPU --> SEARCH
    
    SEARCH --> RESULT["similarities, indices"]
```

Sources: [third_party/utils_retrieve.py:27-71]()

### Threshold Optimization and Evaluation

The `bucc_eval` function performs evaluation with threshold optimization:

1. **Read candidates**: Parse the mined candidate file into `(src_id, tgt_id) -> score` mapping
2. **Optimize threshold** (on dev set):
   - Sort candidates by score descending
   - For each threshold, extract pairs above threshold
   - Compute precision, recall, F1
   - Select threshold that maximizes F1
3. **Extract final predictions**: Apply optimized threshold
4. **Compute metrics**: Calculate precision, recall, F1 on test set

```mermaid
flowchart LR
    subgraph Input
        CAND["candidates.tsv<br/>(score, src, tgt)"]
        GOLD["gold alignments<br/>(src_id, tgt_id)"]
        ID_FILES["sentence ID files"]
    end
    
    subgraph Optimization["bucc_optimize()"]
        SORT["Sort by score descending"]
        SWEEP["Sweep thresholds<br/>Compute P/R/F1 at each"]
        BEST["Select threshold<br/>with max F1"]
    end
    
    subgraph Extraction["bucc_extract()"]
        FILTER["Filter pairs > threshold"]
        OUTPUT["Output predictions"]
    end
    
    CAND --> READ["read_candidate2score()"]
    ID_FILES --> READ
    READ --> SORT
    SORT --> SWEEP
    GOLD --> SWEEP
    SWEEP --> BEST
    BEST --> FILTER
    FILTER --> OUTPUT
    OUTPUT --> METRICS["Precision, Recall, F1"]
```

Sources: [third_party/utils_retrieve.py:232-328](), [third_party/evaluate_retrieval.py:502-507]()

### Running BUCC2018

The evaluation script handles both embedding extraction and bitext mining:

```bash
python evaluate_retrieval.py \
  --model_type bert \
  --model_name_or_path bert-base-multilingual-cased \
  --task_name bucc2018 \
  --src_language de \
  --tgt_language en \
  --data_dir download/bucc2018/ \
  --output_dir outputs/bucc2018/ \
  --extract_embeds \
  --mine_bitext \
  --specific_layer 7 \
  --pool_type cls \
  --dist cosine
```

The script processes both dev and test splits automatically. For each split and layer:
1. Extracts embeddings if `--extract_embeds` is set
2. Mines bitext if `--mine_bitext` is set
3. Optimizes threshold on dev set
4. Evaluates on test set with optimized threshold

Sources: [scripts/run_bucc2018.sh:58-77](), [third_party/evaluate_retrieval.py:476-507]()

## Tatoeba Sentence Retrieval

### Task Description

Tatoeba evaluates the ability to retrieve English translations for sentences in 36 diverse languages. Given a sentence in a source language, the model must rank English sentences by similarity and identify the correct translation as the top result.

Unlike BUCC2018, Tatoeba:
- Uses only a single test split (no dev set)
- Performs unidirectional retrieval (source → English)
- Evaluates with accuracy rather than F1
- Does not use threshold optimization

### Data Format

Tatoeba files follow the pattern:
- `tatoeba.{src}-eng.{src}` - Source language sentences
- `tatoeba.{src}-eng.eng` - Corresponding English translations

Each file contains parallel sentences, one per line, where line N in the source file is the translation of line N in the English file.

Sources: [third_party/evaluate_retrieval.py:794-795]()

### Workflow Diagram

```mermaid
flowchart TB
    subgraph Input["Input Data"]
        SRC_TXT["tatoeba.{lang}-eng.{lang}"]
        TGT_TXT["tatoeba.{lang}-eng.eng"]
    end
    
    subgraph Extraction["Embedding Extraction"]
        TOK_SRC["tokenize_text()<br/>Source language"]
        TOK_TGT["tokenize_text()<br/>English"]
        EXTRACT_SRC["extract_embeddings()<br/>Multi-layer"]
        EXTRACT_TGT["extract_embeddings()<br/>Multi-layer"]
        SRC_EMB["Source embeddings<br/>[N, embed_size]"]
        TGT_EMB["Target embeddings<br/>[N, embed_size]"]
    end
    
    subgraph Retrieval["Similarity Search"]
        SELECT["Select specific layer"]
        NORM["Optional: normalize_L2()<br/>if cosine distance"]
        SEARCH["similarity_search(x, y)<br/>FAISS nearest neighbor"]
        PRED["predictions array<br/>[N] indices"]
    end
    
    subgraph Evaluation["Evaluation"]
        COMPARE["Compare predictions<br/>to reference indices"]
        ACC["Compute accuracy<br/>correct / total"]
    end
    
    SRC_TXT --> TOK_SRC
    TGT_TXT --> TOK_TGT
    TOK_SRC --> EXTRACT_SRC
    TOK_TGT --> EXTRACT_TGT
    EXTRACT_SRC --> SRC_EMB
    EXTRACT_TGT --> TGT_EMB
    
    SRC_EMB --> SELECT
    TGT_EMB --> SELECT
    SELECT --> NORM
    NORM --> SEARCH
    SEARCH --> PRED
    
    PRED --> COMPARE
    COMPARE --> ACC
```

Sources: [third_party/evaluate_retrieval.py:780-812]()

### Language Code Mapping

Tatoeba uses ISO 639-3 three-letter codes in filenames, but the model may use ISO 639-1 two-letter codes. The script includes a mapping dictionary:

```python
lang3_dict = {'ara':'ar', 'heb':'he', 'vie':'vi', 'ind':'id', ...}
lang2_dict = {l2: l3 for l3, l2 in lang3_dict.items()}
```

This allows the script to correctly identify languages for models like XLM that require specific language IDs.

Sources: [third_party/evaluate_retrieval.py:781-790]()

### Similarity Search Implementation

The `similarity_search` function performs simple nearest-neighbor retrieval:

```python
def similarity_search(x, y, dim, normalize=False):
    num = x.shape[0]
    idx = faiss.IndexFlatL2(dim)
    if normalize:
        faiss.normalize_L2(x)
        faiss.normalize_L2(y)
    idx.add(x)
    scores, prediction = idx.search(y, 1)
    return prediction
```

Key differences from BUCC mining:
- Uses L2 distance with optional normalization (equivalent to cosine when normalized)
- Searches for only k=1 (the single nearest neighbor)
- No bidirectional search
- No scoring or threshold optimization

Sources: [third_party/utils_retrieve.py:331-339]()

### Evaluation Process

1. **Extract embeddings**: For both source and target languages across all layers
2. **Select layer**: Use `--specific_layer` to choose which layer to evaluate
3. **Perform search**: For each source embedding, find the nearest target embedding
4. **Save predictions**: Write prediction indices to file
5. **Compute accuracy**: Compare predicted indices to ground truth (identity mapping)

The ground truth for Tatoeba is an identity mapping: sentence i in the source language should match sentence i in the target language, since the data files are parallel.

Sources: [third_party/evaluate_retrieval.py:799-811]()

## Shared Components

### Model Support

Both tasks use the same model loading infrastructure and support the same model types:

| Model Type | Class | Tokenizer | Special Handling |
|------------|-------|-----------|------------------|
| `bert` | BertModel | BertTokenizer | Uses token_type_ids |
| `xlm` | XLMModel | XLMTokenizer | Uses lang_ids |
| `xlmr` | XLMRobertaModel | XLMRobertaTokenizer | Requires do_lower_case |

**Note**: BUCC and Tatoeba use base model classes (`BertModel`, `XLMRobertaModel`), not the specialized retrieval variants (`BertForRetrieval`, `XLMRobertaForRetrieval`) used by LAReQA and Mewsli-X.

Sources: [third_party/evaluate_retrieval.py:55-62](), [third_party/evaluate_retrieval.py:149-164]()

### Embedding Extraction Process

```mermaid
flowchart TB
    subgraph Tokenization["tokenize_text()"]
        READ["Read text file"]
        TOK["Tokenize each line"]
        CACHE["Cache to .tok file"]
    end
    
    subgraph Batching["prepare_batch()"]
        TOKS["Token sequences"]
        ADD_SPECIAL["Add [CLS], [SEP]"]
        PAD["Pad to max_length"]
        TENSOR["Convert to tensors"]
        MASK["Create attention mask"]
    end
    
    subgraph Inference["Model Forward Pass"]
        FORWARD["model(**batch)"]
        HIDDEN["Get all hidden states"]
        POOL{"Pool type?"}
        POOL -->|mean| MEAN["mean_pool_embedding()<br/>Average over tokens"]
        POOL -->|cls| CLS["cls_pool_embedding()<br/>Take [CLS] token"]
    end
    
    subgraph Output["Save Embeddings"]
        LAYERS["For each layer"]
        SAVE["Save to .npy file"]
    end
    
    READ --> TOK
    TOK --> CACHE
    CACHE --> TOKS
    TOKS --> ADD_SPECIAL
    ADD_SPECIAL --> PAD
    PAD --> TENSOR
    TENSOR --> MASK
    MASK --> FORWARD
    FORWARD --> HIDDEN
    HIDDEN --> POOL
    MEAN --> LAYERS
    CLS --> LAYERS
    LAYERS --> SAVE
```

Sources: [third_party/evaluate_retrieval.py:124-146](), [third_party/evaluate_retrieval.py:71-122](), [third_party/evaluate_retrieval.py:167-224]()

### Pooling Strategies

Two pooling strategies are available via the `--pool_type` parameter:

1. **Mean pooling** (`mean`):
   - Averages embeddings across all tokens (excluding padding)
   - Formula: `sum(embeddings * mask) / sum(mask)`
   - Generally performs better for sentence similarity tasks

2. **CLS pooling** (`cls`):
   - Uses only the [CLS] token embedding
   - Simpler but may lose information
   - Common for BERT-style models

The `--pool_skip_special_token` flag controls whether to include [CLS] and [SEP] tokens in mean pooling.

Sources: [third_party/evaluate_retrieval.py:279-299]()

### Layer Selection

Both tasks support extracting embeddings from multiple layers and evaluating each:

- `--num_layers`: Number of layers to extract (default: 12)
- `--specific_layer`: Which layer to use for evaluation (default: 7)

Research has shown that intermediate layers (especially layer 7 for BERT) often perform better for sentence similarity than the final layer, as they capture semantic information before task-specific fine-tuning effects.

Sources: [scripts/run_bucc2018.sh:75](), [third_party/evaluate_retrieval.py:806]()

## Code Entity Reference

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `extract_embeddings()` | evaluate_retrieval.py:167-224 | Extract multi-layer embeddings |
| `tokenize_text()` | evaluate_retrieval.py:124-146 | Tokenize and cache text |
| `prepare_batch()` | evaluate_retrieval.py:71-122 | Create model input tensors |
| `mine_bitext()` | utils_retrieve.py:131-229 | Perform bitext mining |
| `bucc_eval()` | utils_retrieve.py:304-328 | Evaluate BUCC with optimization |
| `bucc_optimize()` | utils_retrieve.py:232-249 | Find optimal threshold |
| `similarity_search()` | utils_retrieve.py:331-339 | Simple nearest neighbor search |
| `knn()` | utils_retrieve.py:27-28 | KNN dispatcher |
| `knnGPU()` | utils_retrieve.py:31-56 | GPU-accelerated KNN |
| `knnCPU()` | utils_retrieve.py:59-71 | CPU FAISS KNN |
| `score_candidates()` | utils_retrieve.py:83-90 | Score candidate pairs |
| `unique_embeddings()` | utils_retrieve.py:117-120 | Deduplicate embeddings |

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--task_name` | Required | "bucc2018" or "tatoeba" |
| `--model_type` | Required | "bert", "xlm", or "xlmr" |
| `--pool_type` | "mean" | "mean" or "cls" pooling |
| `--dist` | "cosine" | Distance metric: "cosine" or "l2" |
| `--specific_layer` | 7 | Layer index to use |
| `--num_layers` | 12 | Number of layers to extract |
| `--embed_size` | 768 | Embedding dimension |
| `--max_seq_length` | 128 | Maximum sequence length |
| `--extract_embeds` | Flag | Whether to extract embeddings |
| `--mine_bitext` | Flag | Whether to mine bitext (BUCC only) |

Sources: [third_party/evaluate_retrieval.py:319-454]()

## Comparison Summary

```mermaid
flowchart TB
    subgraph Common["Common Pipeline"]
        MODEL["Load pretrained model<br/>(BERT, XLM, XLM-R)"]
        EXTRACT["Extract embeddings<br/>(multi-layer, pooled)"]
    end
    
    subgraph BUCC["BUCC2018 Path"]
        B_KNN["Bidirectional KNN<br/>Forward + Backward"]
        B_SCORE["Score with margin<br/>Ratio/Distance/Absolute"]
        B_MINE["mine_bitext()<br/>Extract candidates"]
        B_OPT["Optimize threshold<br/>on dev set"]
        B_EVAL["Evaluate F1<br/>Precision + Recall"]
    end
    
    subgraph TAT["Tatoeba Path"]
        T_KNN["Unidirectional search<br/>k=1 nearest neighbor"]
        T_PRED["Get predictions<br/>(single index per query)"]
        T_ACC["Compute accuracy<br/>Exact match"]
    end
    
    MODEL --> EXTRACT
    EXTRACT --> B_KNN
    EXTRACT --> T_KNN
    
    B_KNN --> B_SCORE
    B_SCORE --> B_MINE
    B_MINE --> B_OPT
    B_OPT --> B_EVAL
    
    T_KNN --> T_PRED
    T_PRED --> T_ACC
```

Sources: [third_party/evaluate_retrieval.py:476-507](), [third_party/evaluate_retrieval.py:780-812]()

---

