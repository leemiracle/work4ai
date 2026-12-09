<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 7 Evaluation and Inference · fetched 2026-11-28 -->

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/eleuther_evaluation.yaml](recipes/configs/eleuther_evaluation.yaml)
- [recipes/configs/generation.yaml](recipes/configs/generation.yaml)
- [recipes/configs/llama3_1/8B_qat_full.yaml](recipes/configs/llama3_1/8B_qat_full.yaml)
- [recipes/configs/llama3_2/3B_qat_full.yaml](recipes/configs/llama3_2/3B_qat_full.yaml)
- [recipes/configs/quantization.yaml](recipes/configs/quantization.yaml)
- [recipes/eleuther_eval.py](recipes/eleuther_eval.py)
- [recipes/generate.py](recipes/generate.py)
- [recipes/quantize.py](recipes/quantize.py)
- [torchtune/models/llama3/__init__.py](torchtune/models/llama3/__init__.py)

</details>



This page documents how to evaluate trained models and perform inference in TorchTune. After fine-tuning a model using one of the training recipes (see [Training Recipes](#4)), you can assess its performance using structured benchmarks, generate text, and optimize it for faster inference through quantization.

**Related Pages:**
- For training models, see [Training Recipes](#4)
- For checkpoint management, see [Checkpointing System](#6)
- For working with datasets during training, see [Data and Datasets](#8)

**Scope:** This page covers the three main post-training workflows: (1) evaluating models on benchmark tasks via EleutherAI's evaluation harness, (2) generating text with trained models, and (3) quantizing models to reduce memory and increase inference speed.

---

## System Architecture

TorchTune provides three dedicated recipes for post-training workflows, each designed to work with checkpoints from any training recipe.

```mermaid
graph TB
    subgraph "Training Output"
        CKPT["Trained Checkpoint<br/>(HF/Meta/TorchTune format)"]
    end
    
    subgraph "Post-Training Recipes"
        EVAL["EleutherEvalRecipe<br/>recipes/eleuther_eval.py"]
        GEN["InferenceRecipe<br/>recipes/generate.py"]
        QUANT["QuantizationRecipe<br/>recipes/quantize.py"]
    end
    
    subgraph "Evaluation Harness"
        WRAPPER_LLM["_LLMEvalWrapper<br/>Adapts TransformerDecoder"]
        WRAPPER_VLM["_VLMEvalWrapper<br/>Adapts DeepFusionModel"]
        HARNESS["lm_eval.evaluator.evaluate<br/>EleutherAI harness"]
    end
    
    subgraph "Generation System"
        CONVERT["convert_prompt_to_tokens<br/>Message formatting"]
        CACHE["local_kv_cache<br/>Setup KV cache"]
        GENERATE["generation.generate<br/>Autoregressive sampling"]
    end
    
    subgraph "Quantization System"
        PTQ["Post-Training Quantization<br/>Int8DynActInt4WeightQuantizer"]
        QAT_CONVERT["QAT Conversion<br/>Int8DynActInt4WeightQATQuantizer"]
        SAVE["Save quantized checkpoint<br/>FullModelTorchTuneCheckpointer"]
    end
    
    subgraph "Output"
        METRICS["Evaluation Metrics<br/>make_table results"]
        TEXT["Generated Text<br/>Decoded tokens"]
        QUANT_MODEL["Quantized Checkpoint<br/>.ckpt file"]
    end
    
    CKPT --> EVAL
    CKPT --> GEN
    CKPT --> QUANT
    
    EVAL --> WRAPPER_LLM
    EVAL --> WRAPPER_VLM
    WRAPPER_LLM --> HARNESS
    WRAPPER_VLM --> HARNESS
    HARNESS --> METRICS
    
    GEN --> CONVERT
    CONVERT --> CACHE
    CACHE --> GENERATE
    GENERATE --> TEXT
    
    QUANT --> PTQ
    QUANT --> QAT_CONVERT
    PTQ --> SAVE
    QAT_CONVERT --> SAVE
    SAVE --> QUANT_MODEL
```

**Diagram: Post-Training Recipe Architecture**

Each recipe follows a common pattern:
1. Load checkpoint using a `Checkpointer` (see [Checkpointing System](#6))
2. Instantiate the model with appropriate dtype
3. Execute the specific workflow (evaluate, generate, or quantize)
4. Output results or save artifacts

**Sources:** [recipes/eleuther_eval.py:445-593](), [recipes/generate.py:22-209](), [recipes/quantize.py:22-132]()

---

## Model Evaluation

The `EleutherEvalRecipe` integrates TorchTune models with the [EleutherAI evaluation harness](https://github.com/EleutherAI/lm-evaluation-harness) to run standardized benchmark tasks. For deep details on evaluation tasks and interpreting results, see [Model Evaluation](#7.1).

### Recipe Structure

```mermaid
graph LR
    subgraph "EleutherEvalRecipe"
        INIT["__init__<br/>Setup device, dtype, seed"]
        SETUP["setup<br/>Load model and tokenizer"]
        EVALUATE["evaluate<br/>Run harness tasks"]
    end
    
    subgraph "Model Loading"
        CKPTR["config.instantiate(cfg.checkpointer)"]
        MODEL["config.instantiate(cfg.model)"]
        QUANTIZE{"quantization_mode?"}
        LOAD["load_state_dict"]
    end
    
    subgraph "Evaluation Execution"
        WRAPPER{"Model type?"}
        LLM["_LLMEvalWrapper"]
        VLM["_VLMEvalWrapper"]
        TASKS["get_task_dict<br/>TaskManager"]
        RUN["lm_eval.evaluator.evaluate"]
        TABLE["make_table<br/>Format results"]
    end
    
    INIT --> SETUP
    SETUP --> CKPTR
    CKPTR --> MODEL
    MODEL --> QUANTIZE
    QUANTIZE -->|"Yes"| LOAD
    QUANTIZE -->|"No"| LOAD
    SETUP --> EVALUATE
    
    EVALUATE --> WRAPPER
    WRAPPER -->|"TransformerDecoder"| LLM
    WRAPPER -->|"DeepFusionModel"| VLM
    LLM --> TASKS
    VLM --> TASKS
    TASKS --> RUN
    RUN --> TABLE
```

**Diagram: EleutherEvalRecipe Workflow**

**Sources:** [recipes/eleuther_eval.py:445-593]()

### Wrapper Classes

TorchTune provides two wrapper classes to adapt its models to the EleutherAI harness interface:

#### _LLMEvalWrapper
Adapts text-only `TransformerDecoder` models for evaluation. It implements the `HFLM` interface required by the harness, handling tokenization via `tok_encode` [recipes/eleuther_eval.py:353-363]() and batching with left padding [recipes/eleuther_eval.py:365-382]().

#### _VLMEvalWrapper
Adapts vision-language `DeepFusionModel` models for multimodal evaluation. It handles RGB conversion [recipes/eleuther_eval.py:170-174](), multimodal message construction using `format_content_with_images` [recipes/eleuther_eval.py:178-181](), and specialized generation with encoder masks [recipes/eleuther_eval.py:208-281]().

**Sources:** [recipes/eleuther_eval.py:43-282](), [recipes/eleuther_eval.py:284-443]()

---

## Text Generation

The `InferenceRecipe` handles autoregressive text generation from trained models. For details on prompt formatting, KV-cache usage, and sampling parameters, see [Text Generation](#7.2).

### Key Components

- **Prompt Formatting:** The `convert_prompt_to_tokens` method [recipes/generate.py:102-120]() transforms dictionary-based prompts into tokenized sequences using `Message` objects.
- **KV Cache:** Efficient generation is enabled via `model.setup_caches` [recipes/generate.py:134-138](), which initializes the cache on the target device with a size based on `max_new_tokens`.
- **Optimization:** For quantized models, the recipe utilizes `torch.compile` on the `generate_next_token` function [recipes/generate.py:144-146]() to improve performance.

**Sources:** [recipes/generate.py:102-120](), [recipes/generate.py:132-138](), [recipes/generate.py:142-159]()

---

## Quantization

The `QuantizationRecipe` applies post-training quantization (PTQ) or converts QAT checkpoints to reduce model size. For details on `Int8DynActInt4WeightQuantizer` and the 8da4w mode, see [Quantization](#7.3).

### Quantization Modes

- **Post-Training Quantization (PTQ):** Uses `Int8DynActInt4WeightQuantizer` [recipes/quantize.py:29-30]() with a configurable `groupsize` to quantize weights to 4 bits and activations to 8 bits.
- **QAT Conversion:** Uses `Int8DynActInt4WeightQATQuantizer` [recipes/quantize.py:38-39]() to convert checkpoints trained with quantization-aware training. This involves a `prepare()` step before loading weights [recipes/quantize.py:78]() and a `convert()` step after [recipes/quantize.py:92]().

**Sources:** [recipes/quantize.py:22-46](), [recipes/quantize.py:77-95]()

### Configuration Example

A typical quantization config specifies the model, checkpointer, and the `quantizer` component:

```yaml
# recipes/configs/quantization.yaml
quantizer:
  _component_: torchtune.training.quantization.Int8DynActInt4WeightQuantizer
  groupsize: 256
```

**Sources:** [recipes/configs/quantization.yaml:28-31]()

---

## Integration with Training

These recipes integrate seamlessly with the training workflow by consuming the checkpoints produced by training recipes.

```mermaid
graph LR
    subgraph "Training Phase"
        TRAIN["Training Recipe<br/>full_finetune_*<br/>lora_finetune_*<br/>qat_*"]
        TRAIN_OUT["Checkpoint<br/>epoch_N/"]
    end
    
    subgraph "Post-Training Phase"
        EVAL["EleutherEvalRecipe<br/>Benchmark performance"]
        GEN["InferenceRecipe<br/>Interactive testing"]
        QUANT["QuantizationRecipe<br/>Compress model"]
    end
    
    TRAIN --> TRAIN_OUT
    TRAIN_OUT --> EVAL
    TRAIN_OUT --> GEN
    TRAIN_OUT --> QUANT
```

**Diagram: Post-Training Integration**

**Sources:** [recipes/configs/eleuther_evaluation.yaml:12-21](), [recipes/configs/generation.yaml:17-25](), [recipes/configs/quantization.yaml:13-22]()

---

## Best Practices

### Evaluation
- **Task Selection:** Choose tasks like `truthfulqa_mc2` or `hellaswag` for general LLM benchmarks [recipes/configs/eleuther_evaluation.yaml:35]().
- **KV Cache:** Always enable `enable_kv_cache: True` for efficient evaluation generation [recipes/configs/eleuther_evaluation.yaml:39]().

### Generation
- **Sampling:** Adjust `temperature` (e.g., 0.6) and `top_k` (e.g., 300) to balance creativity and coherence [recipes/configs/generation.yaml:44-45]().
- **Quantized Inference:** Use `torch.compile` via the `InferenceRecipe` to recover speed lost during quantization [recipes/generate.py:144-146]().

### Quantization
- **Group Size:** A smaller `groupsize` (e.g., 32) provides higher accuracy but higher memory overhead compared to larger sizes like 256 [recipes/quantize.py:34-35]().
- **Checkpointers:** Quantization currently requires `FullModelTorchTuneCheckpointer` for saving and loading quantized states [recipes/generate.py:51-56]().

**Sources:** [recipes/configs/eleuther_evaluation.yaml:35-39](), [recipes/configs/generation.yaml:44-45](), [recipes/quantize.py:32-35](), [recipes/generate.py:51-56]()

---

