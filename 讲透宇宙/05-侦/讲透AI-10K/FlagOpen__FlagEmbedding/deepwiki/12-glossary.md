<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 12 Glossary · fetched 2026-11-19 -->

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