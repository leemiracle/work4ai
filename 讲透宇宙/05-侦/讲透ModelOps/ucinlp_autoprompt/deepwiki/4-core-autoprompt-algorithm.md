<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 4 Core AutoPrompt Algorithm · fetched 2026-11-28 -->

# Core AutoPrompt Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoprompt/create_trigger.py](autoprompt/create_trigger.py)

</details>



This document covers the core gradient-based trigger optimization algorithm implemented in AutoPrompt. This is the central component that automatically discovers optimal trigger tokens for prompt-based language model tasks through iterative gradient-guided search.

For information about the command-line interface and usage examples, see [Command-Line Interface](#4.2). For template processing and data preparation, see [Template System](#3.1). For label token discovery, see [Label Search](#5.1).

## Algorithm Overview

The AutoPrompt algorithm uses a gradient-based search to find optimal trigger tokens that maximize task performance. The process involves iteratively replacing trigger tokens based on gradients computed from the model's embedding layer, using a technique called HotFlip attack to generate candidate replacements.

```mermaid
graph TD
    subgraph "Initialization Phase"
        LoadModel["load_pretrained()"]
        SetupTemplate["TriggerTemplatizer"]
        InitTriggers["Initialize trigger_ids"]
        SetupEval["AccuracyFn / evaluation_fn"]
    end
    
    subgraph "Main Optimization Loop"
        AccumGrad["Accumulate Gradients"]
        HotFlip["hotflip_attack()"]
        EvalCand["Evaluate Candidates"]
        UpdateTrigger["Update Best Trigger"]
        EvalDev["Evaluate on Dev Set"]
    end
    
    subgraph "Core Components"
        GradStore["GradientStorage"]
        PredWrap["PredictWrapper"]
        EmbedLayer["Embedding Layer"]
    end
    
    LoadModel --> SetupTemplate
    SetupTemplate --> InitTriggers
    InitTriggers --> SetupEval
    SetupEval --> AccumGrad
    
    AccumGrad --> GradStore
    GradStore --> EmbedLayer
    AccumGrad --> HotFlip
    HotFlip --> EvalCand
    EvalCand --> PredWrap
    EvalCand --> UpdateTrigger
    UpdateTrigger --> EvalDev
    EvalDev --> AccumGrad
    
    UpdateTrigger --> InitTriggers
```

**Algorithm Flow:**
The `run_model` function orchestrates the complete optimization process, iterating through gradient accumulation, candidate generation, and evaluation phases until convergence or maximum iterations.

Sources: [autoprompt/create_trigger.py:194-523](), [README.md:39-105]()

## Core Components

The algorithm consists of several key classes that handle different aspects of the optimization process:

### GradientStorage Class

The `GradientStorage` class captures intermediate gradients from the model's embedding layer that would otherwise be discarded.

```mermaid
classDiagram
    class GradientStorage {
        -_stored_gradient: Tensor
        +__init__(module)
        +hook(module, grad_in, grad_out)
        +get() Tensor
    }
    
    class PredictWrapper {
        -_model: Model
        +__call__(model_inputs, trigger_ids) Tensor
    }
    
    class AccuracyFn {
        -_all_label_ids: List[Tensor]
        -_pred_to_label: List[str]
        +__init__(tokenizer, label_map, device, tokenize_labels)
        +__call__(predict_logits, gold_label_ids) Tensor
        +predict(predict_logits) List[str]
    }
    
    GradientStorage --> "registers hook on" EmbeddingLayer
    PredictWrapper --> "wraps" LanguageModel
    AccuracyFn --> "evaluates" PredictWrapper
```

**Key Responsibilities:**
- `GradientStorage`: Hooks into embedding layer to capture gradients during backpropagation
- `PredictWrapper`: Handles trigger token replacement and model forward passes
- `AccuracyFn`: Computes accuracy metrics by comparing predictions across all possible labels

Sources: [autoprompt/create_trigger.py:22-104]()

### Model Integration

The algorithm integrates with HuggingFace transformers through several key functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `load_pretrained` | Load model, config, tokenizer | `model_name` |
| `get_embeddings` | Extract embedding layer | `model`, `config` |
| `replace_trigger_tokens` | Insert optimized triggers | `model_inputs`, `trigger_ids`, `trigger_mask` |

Sources: [autoprompt/create_trigger.py:106-165]()

## Optimization Process

The core optimization loop runs for a specified number of iterations, with each iteration consisting of gradient accumulation, candidate generation, and evaluation phases.

```mermaid
graph TD
    subgraph "Iteration i"
        StartIter["Start Iteration i"]
        ZeroGrad["model.zero_grad()"]
        
        subgraph "Gradient Accumulation"
            LoadBatch["Load Training Batch"]
            Forward["predictor(model_inputs, trigger_ids)"]
            ComputeLoss["get_loss(predict_logits, labels)"]
            Backward["loss.backward()"]
            ExtractGrad["embedding_gradient.get()"]
            AccumGrad["averaged_grad += grad"]
        end
        
        subgraph "Candidate Generation"
            SelectToken["token_to_flip = random.randrange()"]
            GenerateCand["candidates = hotflip_attack()"]
        end
        
        subgraph "Evaluation Phase"
            EvalLoop["For each candidate"]
            TempTrigger["temp_trigger = trigger_ids.clone()"]
            TestCand["predictor(model_inputs, temp_trigger)"]
            ScoreCand["candidate_scores[i] += eval_metric"]
        end
        
        BestCand["Select best candidate"]
        UpdateTrig["trigger_ids[:, token_to_flip] = best_candidate"]
        DevEval["Evaluate on dev set"]
    end
    
    StartIter --> ZeroGrad
    ZeroGrad --> LoadBatch
    LoadBatch --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> ExtractGrad
    ExtractGrad --> AccumGrad
    AccumGrad --> LoadBatch
    AccumGrad --> SelectToken
    SelectToken --> GenerateCand
    GenerateCand --> EvalLoop
    EvalLoop --> TempTrigger
    TempTrigger --> TestCand
    TestCand --> ScoreCand
    ScoreCand --> BestCand
    BestCand --> UpdateTrig
    UpdateTrig --> DevEval
```

**Accumulation Strategy:**
The algorithm uses gradient accumulation across multiple batches to get stable gradient estimates before generating candidates. The `accumulation_steps` parameter controls how many batches to accumulate over.

Sources: [autoprompt/create_trigger.py:299-432]()

## Gradient Computation and HotFlip Attack

The HotFlip attack is the core mechanism for generating candidate trigger tokens based on gradient information.

### Gradient Extraction Process

```mermaid
sequenceDiagram
    participant Model as "Language Model"
    participant Embed as "Embedding Layer"
    participant GradStore as "GradientStorage"
    participant Optimizer as "Optimization Loop"
    
    Model->>Embed: Forward pass
    Embed->>Model: Embeddings
    Model->>Model: Compute loss
    Model->>Embed: Backward pass
    Embed->>GradStore: hook(grad_out[0])
    GradStore->>Optimizer: get() gradients
    Optimizer->>Optimizer: Process gradients
```

### HotFlip Implementation

The `hotflip_attack` function computes the dot product between gradients and the full embedding matrix to identify tokens that would most improve (or worsen) the loss:

**Algorithm Steps:**
1. Compute `gradient_dot_embedding_matrix = torch.matmul(embedding_matrix, averaged_grad)`
2. Apply filtering to exclude unwanted tokens
3. Select top-k candidates based on gradient scores
4. Return candidate token IDs for evaluation

```mermaid
graph LR
    subgraph "HotFlip Process"
        Grad["averaged_grad[token_to_flip]"]
        EmbedMatrix["embeddings.weight"]
        DotProduct["torch.matmul()"]
        Filter["Apply filter"]
        TopK["topk(num_candidates)"]
        Candidates["candidate_ids"]
    end
    
    Grad --> DotProduct
    EmbedMatrix --> DotProduct
    DotProduct --> Filter
    Filter --> TopK
    TopK --> Candidates
```

**Parameters:**
- `increase_loss`: Whether to find tokens that increase or decrease loss
- `num_candidates`: Number of candidate tokens to return
- `filter`: Tensor to exclude special tokens and unwanted words

Sources: [autoprompt/create_trigger.py:134-151](), [autoprompt/create_trigger.py:328-348]()

## Evaluation and Selection

The algorithm evaluates candidates using either accuracy-based or loss-based metrics, depending on whether a label map is provided.

### Accuracy Computation

For tasks with fixed label sets, the `AccuracyFn` class implements a sophisticated accuracy computation that handles multi-token labels:

**Multi-token Label Handling:**
1. Compute log-probability for the gold label: `gold_logp = get_loss(predict_logits, gold_label_ids)`
2. Compute log-probabilities for all possible labels
3. Predict the label with highest log-probability
4. Count predictions where gold label probability is higher than all but one other label

### Loss Computation

The `get_loss` function computes negative log-likelihood with masking support:

```python
# Simplified loss computation flow
predict_logp = F.log_softmax(predict_logits, dim=-1)
target_logp = predict_logp.gather(-1, label_ids)
target_logp = target_logp - 1e32 * label_ids.eq(0)  # Apply mask
target_logp = torch.logsumexp(target_logp, dim=-1)
return -target_logp
```

**Filtering Strategy:**
The algorithm can filter out unwanted tokens during candidate generation:
- Special tokens (CLS, SEP, etc.)
- Label tokens (to prevent cheating)  
- Capitalized tokens (to avoid proper nouns)

Sources: [autoprompt/create_trigger.py:57-104](), [autoprompt/create_trigger.py:167-192](), [autoprompt/create_trigger.py:258-281]()

## Implementation Details

### Memory and Performance Optimizations

The algorithm includes several optimizations for efficiency:

| Optimization | Implementation | Location |
|-------------|----------------|----------|
| Gradient accumulation | Batch processing over multiple steps | Lines 306-337 |
| Candidate batching | Evaluate multiple candidates per batch | Lines 353-387 |
| Token filtering | Pre-compute filter tensor | Lines 258-280 |
| Random token selection | Only flip one token per iteration | Line 343 |

### LAMA Integration

For knowledge probing tasks, the algorithm includes special handling to generate templates compatible with the LAMA evaluation framework:

**LAMA Output Format:**
- Replace subject with `[X]` placeholder
- Replace object with `[Y]` placeholder  
- Generate JSON template for relation extraction

Sources: [autoprompt/create_trigger.py:436-471]()

---

