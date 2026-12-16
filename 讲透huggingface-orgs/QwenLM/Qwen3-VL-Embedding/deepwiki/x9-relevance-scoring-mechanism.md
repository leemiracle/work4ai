<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Relevance Scoring Mechanism · fetched 2026-11-18 -->

# Relevance Scoring Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This document describes how the Qwen3-VL-Reranker generates relevance scores for query-document pairs. The reranker uses a binary classification approach based on predicting probabilities for special tokens (`yes` and `no`) to determine relevance. For architectural details about the single-tower design that enables cross-attention between queries and documents, see [Single-Tower Architecture](#3.2.1). For information about the embedding model's dual-tower approach, see [Dual-Tower Architecture](#3.2.1).

## Binary Classification Paradigm

The Qwen3-VL-Reranker frames the reranking problem as a binary classification task. Instead of directly predicting a continuous relevance score, the model is prompted to answer whether a document meets the requirements of a query with only two possible answers: "yes" or "no". The relevance score is then derived from the probability distribution over these two tokens.

### Prompt Template Structure

The reranker uses a structured prompt template that frames the task as a binary judgment:

```jinja
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and the Instruct provided.
Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}
<Query>: {{ query_content }}
<Document>: {{ doc_content }}<|im_end|>
<|im_start|>assistant
```

The template accepts three inputs:
- **instruction**: Task-specific guidance (e.g., "Retrieve images or text relevant to the user's query")
- **query_content**: The user's query with optional multimodal content
- **doc_content**: The candidate document with optional multimodal content

**Sources:** [examples/reranker_template.jinja:1-7](), [README.md:84-88]()

## Score Computation Flow

The following diagram illustrates how the reranker transforms query-document pairs into relevance scores:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        QD["Query-Document Pair<br/>{query: {...}, documents: [...]}"]
        INST["Instruction<br/>(optional, default provided)"]
        TEMPLATE["reranker_template.jinja<br/>Prompt formatting"]
    end
    
    subgraph Encoding["Model Processing"]
        VISION["Vision Encoder<br/>Qwen3VLVisionModel<br/>Processes images/videos"]
        LANG["Language Model<br/>Qwen3VLModel<br/>28 or 36 layers"]
        ATTN["Cross-Attention<br/>Query-document interaction"]
        POOL["Last Token Pooling<br/>Extract [EOS] representation"]
    end
    
    subgraph Classification["Score Generation"]
        CLASSIFIER["Classification Head<br/>score_head layer"]
        LOGITS["Raw Logits<br/>[logit_no, logit_yes]"]
        SOFTMAX["Softmax<br/>Convert to probabilities"]
        PROBS["Token Probabilities<br/>[P(no), P(yes)]"]
        SCORE["Relevance Score<br/>= P(yes)"]
    end
    
    QD --> TEMPLATE
    INST --> TEMPLATE
    TEMPLATE --> VISION
    TEMPLATE --> LANG
    VISION --> ATTN
    LANG --> ATTN
    ATTN --> POOL
    POOL --> CLASSIFIER
    CLASSIFIER --> LOGITS
    LOGITS --> SOFTMAX
    SOFTMAX --> PROBS
    PROBS --> SCORE
```

**Scoring Formula:**

For a query-document pair, the model outputs logits for both "no" and "yes" tokens:

```
logits = [logit_no, logit_yes]
probabilities = softmax(logits)
relevance_score = P(yes) = probabilities[1]
```

The relevance score is a value between 0 and 1, where higher values indicate stronger relevance.

**Sources:** [README.md:84-88](), [examples/reranker_vllm.ipynb:133-137]()

## Transformers Interface Implementation

The standard Transformers interface uses the `Qwen3VLReranker` class, which wraps the base model with reranking-specific logic:

```mermaid
graph LR
    subgraph UserCode["User Code"]
        INPUT["inputs dict<br/>query, documents,<br/>instruction"]
    end
    
    subgraph Qwen3VLReranker["Qwen3VLReranker Class"]
        PROCESS["process() method<br/>Main entry point"]
        PREPARE["_prepare_inputs()<br/>Format prompts"]
        PROC["processor.apply_chat_template()<br/>Tokenization"]
        FORWARD["model.forward()<br/>Get logits"]
        EXTRACT["_extract_scores()<br/>softmax(logits)[:, 1]"]
    end
    
    subgraph Model["Model Components"]
        BASE["Qwen3VLForSequenceClassification<br/>Base model with score_head"]
        CONFIG["model.config<br/>classifier_from_token=['no','yes']"]
    end
    
    INPUT --> PROCESS
    PROCESS --> PREPARE
    PREPARE --> PROC
    PROC --> FORWARD
    FORWARD --> BASE
    BASE --> CONFIG
    CONFIG --> EXTRACT
    EXTRACT --> SCORES["scores list<br/>[float, ...]"]
```

### Key Implementation Details

The `Qwen3VLReranker` processes multiple query-document pairs in batch:

1. **Input Formatting**: Each document is paired with the query using the prompt template
2. **Tokenization**: The `processor.apply_chat_template()` method converts prompts to token IDs
3. **Forward Pass**: The model processes all pairs in parallel, outputting classification logits
4. **Score Extraction**: Softmax is applied to logits, and the probability of the "yes" token (index 1) is extracted

The model configuration specifies `classifier_from_token: ["no", "yes"]`, which defines the token vocabulary for classification and their order in the logits output.

**Sources:** [README.md:197-223](), [src/models/qwen3_vl_reranker.py]()

## vLLM Interface Implementation

The vLLM interface provides high-throughput inference using the `LLM.classify()` method:

```mermaid
graph TB
    subgraph Initialization["Model Initialization"]
        LLM_INIT["LLM() constructor"]
        RUNNER["runner='pooling'<br/>Enable pooling mode"]
        OVERRIDES["hf_overrides dict"]
        ARCH["architectures:<br/>Qwen3VLForSequenceClassification"]
        TOKENS["classifier_from_token:<br/>['no', 'yes']"]
        FLAG["is_original_qwen3_reranker:<br/>True"]
    end
    
    subgraph InputPrep["Input Preparation"]
        USER_INPUT["User inputs<br/>query + documents"]
        FORMAT["format_vllm_input()<br/>Combine multimodal data"]
        TEMPLATE_RENDER["Template.render()<br/>Apply prompt template"]
        PROMPTS["List of prompts<br/>+ multi_modal_data"]
    end
    
    subgraph Inference["Inference Engine"]
        CLASSIFY["llm.classify()<br/>Batch classification"]
        ENGINE["vLLM Engine<br/>PagedAttention, batching"]
        OUTPUT["ClassificationOutput<br/>per prompt"]
        PROBS["output.outputs.probs[0]<br/>Extract P(yes)"]
    end
    
    LLM_INIT --> RUNNER
    LLM_INIT --> OVERRIDES
    OVERRIDES --> ARCH
    OVERRIDES --> TOKENS
    OVERRIDES --> FLAG
    
    USER_INPUT --> FORMAT
    FORMAT --> TEMPLATE_RENDER
    TEMPLATE_RENDER --> PROMPTS
    PROMPTS --> CLASSIFY
    CLASSIFY --> ENGINE
    ENGINE --> OUTPUT
    OUTPUT --> PROBS
    PROBS --> SCORES["List of scores"]
```

### Configuration Requirements

The vLLM interface requires specific `hf_overrides` to enable classification mode:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `architectures` | `["Qwen3VLForSequenceClassification"]` | Load classification model variant |
| `classifier_from_token` | `["no", "yes"]` | Define classification token vocabulary |
| `is_original_qwen3_reranker` | `True` | Enable reranker-specific behavior |
| `runner` | `"pooling"` | Enable pooling mode for classification |

The `classifier_from_token` parameter is critical—it specifies which tokens are used for classification and their order in the output probability array. The score is always extracted from index 0 of `output.outputs.probs`, which corresponds to the probability of the "yes" token (the second element in the classifier vocabulary).

**Sources:** [examples/reranker_vllm.ipynb:769-782](), [examples/reranker_vllm.ipynb:133-137]()

## Multimodal Content Handling

The relevance scoring mechanism seamlessly handles multimodal query-document pairs. Both text and visual content are encoded using the vision encoder before being processed by the language model:

```mermaid
graph LR
    subgraph QueryDoc["Query-Document Pair"]
        Q_TEXT["Query text"]
        Q_IMAGE["Query image<br/>(optional)"]
        D_TEXT["Document text"]
        D_IMAGE["Document image<br/>(optional)"]
    end
    
    subgraph Encoding["Content Encoding"]
        PARSE["parse_input_dict()<br/>Extract text & image"]
        VISION_TOK["Vision tokens<br/>&lt;|vision_start|&gt;&lt;|image_pad|&gt;&lt;|vision_end|&gt;"]
        TEXT_TOK["Text tokens<br/>Standard tokenization"]
        COMBINE["Combined sequence<br/>vision + text tokens"]
    end
    
    subgraph Processing["Cross-Modal Processing"]
        VISION_ENC["Vision Encoder<br/>Process image patches"]
        LM["Language Model<br/>Attend over vision + text"]
        CROSS["Cross-Attention<br/>Query ↔ Document"]
    end
    
    Q_TEXT --> PARSE
    Q_IMAGE --> PARSE
    D_TEXT --> PARSE
    D_IMAGE --> PARSE
    
    PARSE --> VISION_TOK
    PARSE --> TEXT_TOK
    VISION_TOK --> COMBINE
    TEXT_TOK --> COMBINE
    
    COMBINE --> VISION_ENC
    COMBINE --> LM
    VISION_ENC --> CROSS
    LM --> CROSS
    CROSS --> SCORE["Relevance Score"]
```

When images or videos are present, they are converted to vision tokens that are interleaved with text tokens. The vision encoder processes image patches, and the language model attends over both modalities to compute the final relevance score.

**Sources:** [examples/reranker_vllm.ipynb:46-81](), [README.md:232-248]()

## Evaluation Usage

The reranker evaluation pipeline demonstrates the scoring mechanism at scale:

```mermaid
graph TB
    subgraph Input["Evaluation Input"]
        EMB_OUTPUT["Embedding Output<br/>encode_embeddings.pkl<br/>Top-K candidates"]
        CONFIG["Dataset Config<br/>image_retrieval.yaml"]
    end
    
    subgraph Reranking["Reranking Process"]
        LOAD["Load candidates<br/>Load top-K per query"]
        BATCH["Batch Processing<br/>per_device_eval_batch_size"]
        RERANK["Qwen3VLReranker.process()<br/>Score all pairs"]
        SCORES_OUT["Reranked scores<br/>[score1, score2, ...]"]
        SORT["Sort by score<br/>Descending order"]
    end
    
    subgraph Output["Output Files"]
        RERANK_PKL["reranked_results.pkl<br/>indices + scores"]
        METRICS["Evaluation Metrics<br/>hit@k, ndcg@k"]
    end
    
    EMB_OUTPUT --> LOAD
    CONFIG --> LOAD
    LOAD --> BATCH
    BATCH --> RERANK
    RERANK --> SCORES_OUT
    SCORES_OUT --> SORT
    SORT --> RERANK_PKL
    RERANK_PKL --> METRICS
```

The evaluation script [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]() processes embeddings from the first-stage retrieval and reranks the top-K candidates. The script:

1. Loads embedding outputs from the first stage (typically top-100 candidates per query)
2. Batches query-candidate pairs for efficient processing
3. Computes relevance scores using the reranker
4. Sorts candidates by descending score
5. Saves reranked results and computes ranking metrics

**Example reranked output structure:**

| Field | Type | Description |
|-------|------|-------------|
| `reranked_indices` | `list[int]` | Original candidate indices sorted by relevance |
| `reranked_scores` | `list[float]` | Relevance scores in descending order |

**Sources:** [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157](), [examples/rerank_results/image_rerank_results.pkl](), [examples/rerank_results/text_rerank_results.pkl]()

## Token Probability Extraction Details

The relevance score is extracted from the model's output logits through the following process:

1. **Logit Generation**: The classification head produces raw logits for each token in `classifier_from_token`
2. **Softmax Normalization**: Logits are converted to probabilities that sum to 1.0
3. **Score Selection**: The probability of the "yes" token is selected as the relevance score

**Probability Interpretation:**

| Score Range | Interpretation |
|-------------|----------------|
| 0.9 - 1.0 | Very high relevance |
| 0.7 - 0.9 | High relevance |
| 0.5 - 0.7 | Moderate relevance |
| 0.3 - 0.5 | Low relevance |
| 0.0 - 0.3 | Very low relevance |

The binary framing with softmax ensures that scores are well-calibrated probabilities, making them directly comparable across different query-document pairs.

**Sources:** [examples/reranker_vllm.ipynb:136-137](), [README.md:87-88]()

---

