<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 4 Fine-tuning with P-Tuning v2 · fetched 2026-11-19 -->

# Fine-tuning with P-Tuning v2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ptuning/README.md](ptuning/README.md)
- [ptuning/README_en.md](ptuning/README_en.md)
- [ptuning/main.py](ptuning/main.py)

</details>



This document covers the P-Tuning v2 fine-tuning system for ChatGLM-6B models, including training setup, execution, and deployment of fine-tuned models. P-Tuning v2 is a parameter-efficient fine-tuning approach that reduces trainable parameters to 0.1% of the original model while maintaining competitive performance.

For information about basic model deployment and inference, see [Model Deployment](#3). For details about the web interfaces that can load P-Tuning checkpoints, see [Deployment of Fine-tuned Models](#4.6).

## P-Tuning v2 Methodology Overview

P-Tuning v2 works by freezing the main ChatGLM-6B model parameters and only training a lightweight prefix encoder module. This approach significantly reduces memory requirements and training time while achieving performance comparable to full fine-tuning.

### Key Components and Benefits

| Component | Purpose | Memory Impact |
|-----------|---------|---------------|
| Frozen Base Model | Preserves original capabilities | Can be quantized (INT4/INT8) |
| Trainable PrefixEncoder | Task-specific adaptation | Only ~0.1% of total parameters |
| Gradient Checkpointing | Memory optimization | Reduces activation memory |
| Quantization Support | Further memory reduction | Down to 6.7GB GPU memory |

The system supports both P-Tuning v2 (prefix-only training) and traditional full fine-tuning approaches through the same training pipeline.

Sources: [ptuning/README.md:1-10](), [ptuning/README_en.md:1-5]()

## System Architecture

### Training Pipeline Architecture

```mermaid
graph TD
    subgraph "Data Processing"
        DATASET["Raw JSON Dataset<br/>train.json, dev.json"]
        PREPROCESS["preprocess_function_train()<br/>preprocess_function_eval()"]
        TOKENIZED["Tokenized Dataset<br/>input_ids, labels"]
    end
    
    subgraph "Model Loading"
        CONFIG["AutoConfig.from_pretrained()<br/>pre_seq_len, prefix_projection"]
        BASE_MODEL["AutoModel.from_pretrained()<br/>THUDM/chatglm-6b"]
        QUANTIZE["model.quantize()<br/>quantization_bit"]
    end
    
    subgraph "Training Components"
        TRAINER["Seq2SeqTrainer<br/>save_prefixencoder=True"]
        COLLATOR["DataCollatorForSeq2Seq"]
        METRICS["compute_metrics()<br/>Rouge, BLEU-4"]
    end
    
    subgraph "Training Modes"
        PTUNING["P-Tuning v2<br/>model.half(), prefix_encoder.float()"]
        FULL_TUNE["Full Fine-tuning<br/>model.float()"]
    end
    
    subgraph "Outputs"
        CHECKPOINTS["Model Checkpoints<br/>checkpoint-1000/"]
        PREFIX_WEIGHTS["PrefixEncoder Weights<br/>pytorch_model.bin"]
        PREDICTIONS["generated_predictions.txt"]
    end
    
    DATASET --> PREPROCESS
    PREPROCESS --> TOKENIZED
    
    CONFIG --> BASE_MODEL
    BASE_MODEL --> QUANTIZE
    
    TOKENIZED --> TRAINER
    QUANTIZE --> TRAINER
    COLLATOR --> TRAINER
    METRICS --> TRAINER
    
    TRAINER --> PTUNING
    TRAINER --> FULL_TUNE
    
    PTUNING --> PREFIX_WEIGHTS
    FULL_TUNE --> CHECKPOINTS
    TRAINER --> PREDICTIONS
```

Sources: [ptuning/main.py:49-431](), [ptuning/README.md:27-48]()

### Model Configuration and Loading Flow

```mermaid
graph LR
    subgraph "Configuration Setup"
        ARGS["ModelArguments<br/>pre_seq_len, quantization_bit"]
        CONFIG_OBJ["AutoConfig<br/>pre_seq_len, prefix_projection"]
    end
    
    subgraph "Model Initialization"
        BASE_LOAD["AutoModel.from_pretrained()<br/>model_name_or_path"]
        PTUNING_LOAD["prefix_state_dict.load()<br/>pytorch_model.bin"]
        QUANT_APPLY["model.quantize()<br/>quantization_bit"]
    end
    
    subgraph "Training Preparation"
        PRECISION["model.half()<br/>prefix_encoder.float()"]
        GRAD_CKPT["gradient_checkpointing_enable()"]
        INPUT_GRADS["enable_input_require_grads()"]
    end
    
    ARGS --> CONFIG_OBJ
    CONFIG_OBJ --> BASE_LOAD
    BASE_LOAD --> PTUNING_LOAD
    PTUNING_LOAD --> QUANT_APPLY
    QUANT_APPLY --> PRECISION
    PRECISION --> GRAD_CKPT
    GRAD_CKPT --> INPUT_GRADS
```

Sources: [ptuning/main.py:107-136](), [ptuning/main.py:367-368]()

## Training Data Processing

The training system supports multiple data formats and conversation contexts through flexible preprocessing functions.

### Data Format Support

| Format Type | Description | Key Requirements |
|-------------|-------------|------------------|
| Single-turn | Simple prompt-response pairs | `prompt_column`, `response_column` |
| Multi-turn | Conversation with history | Additional `history_column` |
| ADGEN | Advertisement generation task | Structured content → summary |

### Data Preprocessing Pipeline

The system uses two main preprocessing functions:

- **`preprocess_function_train`** [ptuning/main.py:187-232](): Creates training-optimized token sequences with proper masking
- **`preprocess_function_eval`** [ptuning/main.py:159-185](): Prepares evaluation data with separate input/target encoding

```mermaid
graph TD
    subgraph "Input Processing"
        RAW["Raw JSON Entry<br/>{prompt, response, history}"]
        HIST_CHECK["history_column check<br/>len(examples[history_column])"]
        CONTEXT_BUILD["Context Building<br/>[Round N] format"]
    end
    
    subgraph "Tokenization"
        ENCODE_A["tokenizer.encode(prompt)"]
        ENCODE_B["tokenizer.encode(answer)"]
        BUILD_INPUTS["build_inputs_with_special_tokens()"]
    end
    
    subgraph "Label Creation"
        CONTEXT_LEN["context_length = input_ids.index(bos_token_id)"]
        MASK_POS["mask_position = context_length - 1"]
        LABELS["labels = [-100] * context_length + input_ids[mask_position+1:]"]
    end
    
    RAW --> HIST_CHECK
    HIST_CHECK --> CONTEXT_BUILD
    CONTEXT_BUILD --> ENCODE_A
    CONTEXT_BUILD --> ENCODE_B
    ENCODE_A --> BUILD_INPUTS
    ENCODE_B --> BUILD_INPUTS
    BUILD_INPUTS --> CONTEXT_LEN
    CONTEXT_LEN --> MASK_POS
    MASK_POS --> LABELS
```

Sources: [ptuning/main.py:187-232](), [ptuning/main.py:159-185]()

## Training Execution and Memory Optimization

### Memory Optimization Strategies

The P-Tuning v2 system implements several memory optimization techniques:

| Technique | Implementation | Memory Savings |
|-----------|----------------|----------------|
| Model Quantization | `model.quantize(4)` | ~50% GPU memory |
| Mixed Precision | `model.half()`, `prefix_encoder.float()` | Maintains prefix precision |
| Gradient Checkpointing | `gradient_checkpointing_enable()` | Trades compute for memory |
| Batch Accumulation | `gradient_accumulation_steps` | Simulates larger batches |

### Training Mode Selection

```mermaid
graph TD
    subgraph "Training Mode Decision"
        PRE_SEQ_CHECK["pre_seq_len is not None?"]
        PTUNING_MODE["P-Tuning v2 Mode<br/>model.half()<br/>prefix_encoder.float()"]
        FINETUNE_MODE["Full Fine-tuning Mode<br/>model.float()"]
    end
    
    subgraph "Optimization Setup"
        QUANT_CHECK["quantization_bit is not None?"]
        APPLY_QUANT["model.quantize(quantization_bit)"]
        TRAINER_INIT["Seq2SeqTrainer<br/>save_prefixencoder=True"]
    end
    
    PRE_SEQ_CHECK -->|Yes| PTUNING_MODE
    PRE_SEQ_CHECK -->|No| FINETUNE_MODE
    
    PTUNING_MODE --> QUANT_CHECK
    FINETUNE_MODE --> QUANT_CHECK
    
    QUANT_CHECK -->|Yes| APPLY_QUANT
    QUANT_CHECK -->|No| TRAINER_INIT
    APPLY_QUANT --> TRAINER_INIT
```

Sources: [ptuning/main.py:126-136](), [ptuning/main.py:349-358]()

## Evaluation and Metrics

The training system includes comprehensive evaluation capabilities with Chinese text-specific metrics.

### Evaluation Metrics Implementation

```mermaid
graph LR
    subgraph "Metric Computation"
        DECODE["tokenizer.batch_decode()<br/>skip_special_tokens=True"]
        SEGMENT["jieba.cut()<br/>Chinese segmentation"]
        ROUGE_CALC["Rouge().get_scores()"]
        BLEU_CALC["sentence_bleu()<br/>SmoothingFunction"]
    end
    
    subgraph "Supported Metrics"
        ROUGE1["Rouge-1"]
        ROUGE2["Rouge-2"]
        ROUGEL["Rouge-L"]
        BLEU4["BLEU-4"]
    end
    
    DECODE --> SEGMENT
    SEGMENT --> ROUGE_CALC
    SEGMENT --> BLEU_CALC
    
    ROUGE_CALC --> ROUGE1
    ROUGE_CALC --> ROUGE2
    ROUGE_CALC --> ROUGEL
    BLEU_CALC --> BLEU4
```

Sources: [ptuning/main.py:307-337]()

## Model Deployment with P-Tuning Checkpoints

### Loading P-Tuning v2 Checkpoints

The deployment process differs depending on whether you're loading P-Tuning v2 checkpoints (prefix-only) or full model checkpoints.

#### New P-Tuning v2 Checkpoints (Prefix-only)

```python
# Configuration with P-Tuning parameters
config = AutoConfig.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True, pre_seq_len=128)
model = AutoModel.from_pretrained("THUDM/chatglm-6b", config=config, trust_remote_code=True)

# Load prefix encoder weights
prefix_state_dict = torch.load(os.path.join(CHECKPOINT_PATH, "pytorch_model.bin"))
new_prefix_state_dict = {}
for k, v in prefix_state_dict.items():
    if k.startswith("transformer.prefix_encoder."):
        new_prefix_state_dict[k[len("transformer.prefix_encoder."):]] = v
model.transformer.prefix_encoder.load_state_dict(new_prefix_state_dict)
```

#### Legacy Full Checkpoints

```python
# Direct checkpoint loading for full fine-tuning checkpoints
model = AutoModel.from_pretrained(CHECKPOINT_PATH, trust_remote_code=True)
```

### Deployment Configuration

```mermaid
graph TD
    subgraph "Checkpoint Detection"
        CKPT_PATH["CHECKPOINT_PATH"]
        CHECK_TYPE["Check checkpoint type<br/>prefix_encoder vs full"]
    end
    
    subgraph "Loading Strategy"
        PREFIX_LOAD["Load base model +<br/>prefix_encoder weights"]
        FULL_LOAD["Load complete checkpoint"]
    end
    
    subgraph "Post-processing"
        QUANTIZE_OPT["Optional: model.quantize(4)"]
        PRECISION_SET["model.half().cuda()<br/>prefix_encoder.float()"]
        EVAL_MODE["model.eval()"]
    end
    
    CKPT_PATH --> CHECK_TYPE
    CHECK_TYPE -->|Prefix-only| PREFIX_LOAD
    CHECK_TYPE -->|Full model| FULL_LOAD
    
    PREFIX_LOAD --> QUANTIZE_OPT
    FULL_LOAD --> QUANTIZE_OPT
    
    QUANTIZE_OPT --> PRECISION_SET
    PRECISION_SET --> EVAL_MODE
```

Sources: [ptuning/README.md:132-171](), [ptuning/main.py:113-125]()

### Integration with Demo Applications

P-Tuning v2 checkpoints can be loaded directly into the standard ChatGLM-6B demo applications by specifying the `ptuning_checkpoint` parameter. The system automatically handles the dual loading of base model and prefix encoder weights.

| Demo Type | Integration Method | Configuration |
|-----------|-------------------|---------------|
| CLI Demo | Command-line parameter | `--ptuning_checkpoint $CHECKPOINT_PATH` |
| Web Demo | Script modification | Update `web_demo.sh` paths |
| API Service | Model loading configuration | Set checkpoint paths in initialization |

Sources: [ptuning/README.md:173-177](), [ptuning/main.py:51-57]()

---

