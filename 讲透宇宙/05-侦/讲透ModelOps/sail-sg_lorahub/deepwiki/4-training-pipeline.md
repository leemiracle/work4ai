<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/lorahub · page 4 Training Pipeline · fetched 2026-11-28 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download_flan.py](download_flan.py)
- [run.sh](run.sh)
- [train_model.py](train_model.py)

</details>



The LoRAHub training pipeline transforms raw FLAN datasets into task-specific LoRA modules that can be dynamically composed during inference. This pipeline consists of three main stages: data acquisition from FLAN datasets, individual LoRA module training, and batch orchestration across multiple tasks.

The training pipeline produces the LoRA modules referenced in `LORA_MODULE_NAMES` and used by the core learning algorithms. For information about how these trained modules are used during inference, see [Core Algorithm](#2). For deployment of trained models, see [Deployment](#5).

## Pipeline Architecture

The training pipeline follows a systematic approach to create a diverse pool of LoRA modules:

```mermaid
graph TD
    subgraph "Data Acquisition Stage"
        FLAN_SOURCE["FLAN Dataset Source<br/>conceptofmind/FLAN_2022<br/>or lorahub/flanv2"]
        DOWNLOAD["download_flan.py<br/>download_flan_v2()"]
        FILTER["Task Filtering<br/>template_type == zs_noopt"]
        SPLIT["Task-wise Splitting<br/>196+ individual tasks"]
        TASK_FILES["Individual Task Files<br/>flan_task/*.json"]
    end
    
    subgraph "Training Stage"
        TRAIN_SCRIPT["train_model.py<br/>Seq2SeqTrainer"]
        LORA_CONFIG["LoraConfig<br/>r=16, alpha=32"]
        BASE_MODEL["google/flan-t5-large<br/>Base Model"]
        TRAINED_MODULE["Trained LoRA Module<br/>checkpoints_flan_t5_large/"]
    end
    
    subgraph "Orchestration Stage"
        RUN_SCRIPT["run.sh<br/>Batch Processing"]
        ACCELERATE["accelerate launch<br/>Distributed Training"]
        MULTIPLE_MODULES["196+ LoRA Modules<br/>Task-specific Adapters"]
    end
    
    subgraph "Model Registry"
        HF_HUB["Hugging Face Hub<br/>lorahub/* namespace"]
        CONSTANT_PY["lorahub/constant.py<br/>LORA_MODULE_NAMES"]
    end
    
    FLAN_SOURCE --> DOWNLOAD
    DOWNLOAD --> FILTER
    FILTER --> SPLIT
    SPLIT --> TASK_FILES
    
    TASK_FILES --> TRAIN_SCRIPT
    BASE_MODEL --> TRAIN_SCRIPT
    LORA_CONFIG --> TRAIN_SCRIPT
    TRAIN_SCRIPT --> TRAINED_MODULE
    
    RUN_SCRIPT --> ACCELERATE
    ACCELERATE --> TRAIN_SCRIPT
    TRAINED_MODULE --> MULTIPLE_MODULES
    
    MULTIPLE_MODULES --> HF_HUB
    HF_HUB --> CONSTANT_PY
```

Sources: [download_flan.py:1-35](), [train_model.py:1-648](), [run.sh:1-47]()

## Data Processing Flow

The data acquisition stage transforms the monolithic FLAN dataset into task-specific training files:

```mermaid
graph LR
    subgraph "Raw Dataset"
        FLAN22["conceptofmind/FLAN_2022<br/>Raw FLAN Dataset"]
        FLANV2["lorahub/flanv2<br/>Preprocessed Alternative"]
    end
    
    subgraph "Processing Pipeline"
        LOAD["load_dataset()<br/>Load from Hub"]
        FILTER_TYPE["Filter by template_type<br/>zs_noopt only"]
        GROUP_TASKS["Group by task_name<br/>dataset.unique()"]
        SAMPLE_SIZE["Size Limiting<br/>max 10,000 examples"]
        SAVE_JSON["Save to JSON<br/>flan_task/*.json"]
    end
    
    subgraph "Output Structure"
        TASK1["task1.json<br/>inputs/targets"]
        TASK2["task2.json<br/>inputs/targets"] 
        TASKN["taskN.json<br/>196+ task files"]
    end
    
    FLAN22 --> LOAD
    FLANV2 --> LOAD
    LOAD --> FILTER_TYPE
    FILTER_TYPE --> GROUP_TASKS
    GROUP_TASKS --> SAMPLE_SIZE
    SAMPLE_SIZE --> SAVE_JSON
    
    SAVE_JSON --> TASK1
    SAVE_JSON --> TASK2
    SAVE_JSON --> TASKN
```

Sources: [download_flan.py:7-24](), [download_flan.py:25-29]()

## Training Configuration

The LoRA training process uses specific configurations optimized for seq2seq tasks:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `lora_r` | 16 | LoRA rank parameter |
| `lora_alpha` | 32 | LoRA scaling factor |
| `lora_dropout` | 0.1 | Dropout rate for LoRA layers |
| `task_type` | SEQ_2_SEQ_LM | PEFT task type |
| `base_model` | google/flan-t5-large | Foundation model |
| `batch_size` | 10 (train) / 48 (eval) | Training batch sizes |
| `learning_rate` | 2e-4 | Optimizer learning rate |
| `num_epochs` | 20 | Maximum training epochs |
| `max_seq_length` | 1024 | Input sequence limit |
| `max_answer_length` | 256 | Output sequence limit |

Sources: [train_model.py:389-395](), [run.sh:1-2](), [run.sh:23-44]()

## LoRA Module Training Process

The `train_model.py` script implements the core training logic using HuggingFace transformers and PEFT:

```mermaid
graph TD
    subgraph "Model Setup"
        ARGS["ModelArguments<br/>DataTrainingArguments<br/>Seq2SeqTrainingArguments"]
        CONFIG["AutoConfig.from_pretrained()<br/>google/flan-t5-large"]
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        BASE["AutoModelForSeq2SeqLM.from_pretrained()"]
        PEFT_CONFIG["LoraConfig<br/>SEQ_2_SEQ_LM task"]
        PEFT_MODEL["get_peft_model(model, peft_config)"]
    end
    
    subgraph "Data Processing"
        RAW_DATA["load_dataset('json')<br/>Task-specific file"]
        TRAIN_SPLIT["80% training split"]
        VAL_SPLIT["20% validation split"]
        PREPROCESS["preprocess_function()<br/>Tokenize inputs/targets"]
        DATA_COLLATOR["DataCollatorForSeq2Seq"]
    end
    
    subgraph "Training Loop"
        TRAINER["Seq2SeqTrainer<br/>HuggingFace trainer"]
        TRAIN["trainer.train()<br/>20 epochs max"]
        EVAL["trainer.evaluate()<br/>exact_match + BLEU"]
        SAVE["trainer.save_model()<br/>LoRA weights only"]
    end
    
    ARGS --> CONFIG
    CONFIG --> TOKENIZER
    CONFIG --> BASE
    BASE --> PEFT_CONFIG
    PEFT_CONFIG --> PEFT_MODEL
    
    RAW_DATA --> TRAIN_SPLIT
    RAW_DATA --> VAL_SPLIT
    TRAIN_SPLIT --> PREPROCESS
    VAL_SPLIT --> PREPROCESS
    PREPROCESS --> DATA_COLLATOR
    
    PEFT_MODEL --> TRAINER
    DATA_COLLATOR --> TRAINER
    TRAINER --> TRAIN
    TRAIN --> EVAL
    EVAL --> SAVE
```

Sources: [train_model.py:367-396](), [train_model.py:348-357](), [train_model.py:436-451](), [train_model.py:569-578](), [train_model.py:580-598]()

## Batch Orchestration

The `run.sh` script automates training across all task files in the `flan_task` directory:

```mermaid
graph TD
    subgraph "Environment Setup"
        ENV_VARS["export LORA_RANK=16<br/>export OUTPUT_PREFIX=checkpoints_flan_t5_large"]
    end
    
    subgraph "File Processing Loop"
        SCAN_DIR["for file in flan_task/*"]
        CHECK_FILE["if [ -f '$file' ]"]
        EXTRACT_NAME["basename + prefix extraction<br/>Handle colons in filenames"]
        CHECK_EXISTS["if [ ! -d '$OUTPUT_PREFIX/$prefix' ]"]
    end
    
    subgraph "Training Execution"
        ACCELERATE_CMD["accelerate launch train_model.py"]
        TRAIN_ARGS["--model_name_or_path google/flan-t5-large<br/>--dataset_name $file<br/>--lora_r $LORA_RANK<br/>--output_dir $OUTPUT_PREFIX/$prefix"]
    end
    
    subgraph "Output Organization"
        CHECKPOINT_DIR["checkpoints_flan_t5_large/<br/>task1/<br/>task2/<br/>...taskN/"]
    end
    
    ENV_VARS --> SCAN_DIR
    SCAN_DIR --> CHECK_FILE
    CHECK_FILE --> EXTRACT_NAME
    EXTRACT_NAME --> CHECK_EXISTS
    CHECK_EXISTS --> ACCELERATE_CMD
    ACCELERATE_CMD --> TRAIN_ARGS
    TRAIN_ARGS --> CHECKPOINT_DIR
```

Sources: [run.sh:1-2](), [run.sh:4-16](), [run.sh:17-44]()

## Training Metrics and Evaluation

The training process uses multiple evaluation metrics to assess LoRA module quality:

| Metric | Function | Implementation |
|--------|----------|----------------|
| Exact Match | `get_exact_match()` | Case-insensitive string comparison |
| BLEU Score | `bleu_eval.compute()` | HuggingFace evaluate library |
| Training Loss | Built-in | Seq2SeqTrainer cross-entropy |
| Validation Loss | Built-in | Held-out 20% validation set |

The `compute_metrics` function combines these metrics during evaluation:

```python
# Implemented in train_model.py:541-558
def compute_metrics(eval_preds):
    # Decode predictions and labels
    decoded_preds = tokenizer.batch_decode(preds, skip_special_tokens=True)
    decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)
    
    # Calculate exact match and BLEU
    result = get_exact_match(predictions=decoded_preds, references=decoded_labels)
    bleu_result = bleu_eval.compute(predictions=decoded_preds, references=decoded_labels)
    return {"exact_match": result, "bleu": bleu_result["bleu"]}
```

Sources: [train_model.py:530-539](), [train_model.py:541-558](), [train_model.py:57-58]()

## Output Structure and Model Registry

The training pipeline produces organized LoRA modules ready for composition:

```
checkpoints_flan_t5_large/
├── task1/
│   ├── adapter_config.json
│   ├── adapter_model.bin
│   └── training_args.bin
├── task2/
│   ├── adapter_config.json
│   ├── adapter_model.bin
│   └── training_args.bin
└── ...196+ task directories
```

These trained modules are then uploaded to HuggingFace Hub under the `lorahub/*` namespace and registered in `LORA_MODULE_NAMES` for use by the core learning algorithms.

Sources: [run.sh:43](), [train_model.py:631-639]()

---

