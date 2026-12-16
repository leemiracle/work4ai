<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · page 3 Training Framework · fetched 2026-11-18 -->

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/utils/checkpoint/activation_checkpointing.py](oslo/torch/utils/checkpoint/activation_checkpointing.py)
- [oslo/transformers/oslo_init.py](oslo/transformers/oslo_init.py)
- [oslo/transformers/profiler.py](oslo/transformers/profiler.py)
- [oslo/transformers/tasks/data_albert_pretraining.py](oslo/transformers/tasks/data_albert_pretraining.py)
- [oslo/transformers/tasks/data_bart_pretraining.py](oslo/transformers/tasks/data_bart_pretraining.py)
- [oslo/transformers/tasks/data_base.py](oslo/transformers/tasks/data_base.py)
- [oslo/transformers/tasks/data_bert_pretraining.py](oslo/transformers/tasks/data_bert_pretraining.py)
- [oslo/transformers/tasks/data_causal_lm.py](oslo/transformers/tasks/data_causal_lm.py)
- [oslo/transformers/tasks/data_masked_lm.py](oslo/transformers/tasks/data_masked_lm.py)
- [oslo/transformers/tasks/data_sequence_classification.py](oslo/transformers/tasks/data_sequence_classification.py)
- [oslo/transformers/tasks/data_summarization.py](oslo/transformers/tasks/data_summarization.py)
- [oslo/transformers/tasks/data_t5_pretraining.py](oslo/transformers/tasks/data_t5_pretraining.py)
- [oslo/transformers/tasks/data_token_classification.py](oslo/transformers/tasks/data_token_classification.py)
- [oslo/transformers/tasks/data_utils.py](oslo/transformers/tasks/data_utils.py)
- [oslo/transformers/trainer.py](oslo/transformers/trainer.py)
- [oslo/transformers/training_args.py](oslo/transformers/training_args.py)
- [tests_deprecated/transformers/trainer/test_trainer_basic.py](tests_deprecated/transformers/trainer/test_trainer_basic.py)
- [tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py](tests_deprecated/transformers/trainer/test_trainer_dp_zero1.py)
- [tests_deprecated/transformers/trainer/test_trainer_reload.py](tests_deprecated/transformers/trainer/test_trainer_reload.py)
- [tests_deprecated/transformers/trainer/test_trainer_tp_1d.py](tests_deprecated/transformers/trainer/test_trainer_tp_1d.py)

</details>



The Training Framework provides a comprehensive training infrastructure for distributed deep learning with automatic integration of OSLO's parallelization strategies. It orchestrates the entire training process from data loading and model initialization to distributed training and checkpointing.

For details about specific parallelization strategies that integrate with the training framework, see [Parallelization Strategies](#2). For information about the underlying distributed operations, see [Distributed Operations](#6.1).

## Training Framework Architecture

The training framework consists of four main components that work together to orchestrate distributed training:

```mermaid
graph TB
    subgraph "Configuration Layer"
        TA["TrainingArguments<br/>Core training parameters"]
        OTC["OsloTrainerConfig<br/>Parallelization settings"]
        JSON["oslo_config.json<br/>Configuration files"]
    end
    
    subgraph "Training Orchestration"
        TRAINER["Trainer<br/>Main training loop"]
        PC["ParallelContext<br/>Distributed coordination"]
    end
    
    subgraph "Data Processing Pipeline"
        PROC["Task Processors<br/>ProcessorForCausalLM<br/>ProcessorForSequenceClassification<br/>ProcessorForT5Pretraining"]
        COLL["Data Collators<br/>DataCollatorForCausalLM<br/>DataCollatorForSequenceClassification"]
    end
    
    subgraph "Model Integration"
        MW["Model Wrappers<br/>TensorParallel<br/>PipelineParallel<br/>DistributedDataParallel"]
        AC["ActivationCheckpointing<br/>Memory optimization"]
    end
    
    JSON --> OTC
    OTC --> TA
    TA --> TRAINER
    
    TRAINER --> PC
    TRAINER --> PROC
    TRAINER --> MW
    TRAINER --> AC
    
    PROC --> COLL
    PC --> MW
    
    style TRAINER fill:#e1f5fe
    style TA fill:#f3e5f5
    style PC fill:#fff3e0
```

**Sources:** [oslo/transformers/trainer.py:91-216](), [oslo/transformers/training_args.py:20-461](), [oslo/transformers/oslo_init.py:129-446]()

## Core Training Components

### Trainer Class

The `Trainer` class serves as the central orchestrator for distributed training, managing the entire training lifecycle:

```mermaid
graph LR
    subgraph "Trainer Initialization"
        INIT["__init__()"]
        ARGS["TrainingArguments"]
        MODEL["PyTorch Model"]
        DATA["train_dataset<br/>eval_dataset"]
        COLLATOR["data_collator"]
    end
    
    subgraph "Training Loop Methods"
        TRAIN["train()"]
        STEP["training_step()"]
        EVAL["evaluate()"]
        SAVE["save_model()"]
    end
    
    subgraph "Internal State"
        STATE["TrainerState<br/>global_step, epoch"]
        CONTROL["TrainerControl<br/>should_save, should_log"]
        CALLBACK["CallbackHandler<br/>training callbacks"]
    end
    
    INIT --> TRAIN
    ARGS --> INIT
    MODEL --> INIT
    DATA --> INIT
    COLLATOR --> INIT
    
    TRAIN --> STEP
    TRAIN --> EVAL
    TRAIN --> SAVE
    
    TRAIN --> STATE
    TRAIN --> CONTROL
    TRAIN --> CALLBACK
    
    style TRAIN fill:#e1f5fe
    style INIT fill:#f3e5f5
```

**Sources:** [oslo/transformers/trainer.py:91-216](), [oslo/transformers/trainer.py:217-568]()

### TrainingArguments Configuration

The `TrainingArguments` dataclass centralizes all training configuration and automatically initializes OSLO features:

| Configuration Category | Key Parameters | Purpose |
|------------------------|----------------|---------|
| **Training Control** | `num_train_epochs`, `max_steps`, `gradient_accumulation_steps` | Control training duration and batch processing |
| **Optimization** | `learning_rate`, `weight_decay`, `optim`, `lr_scheduler_type` | Configure optimizer and learning rate scheduling |
| **Evaluation** | `evaluation_strategy`, `eval_steps`, `metric_for_best_model` | Control evaluation timing and metrics |
| **Mixed Precision** | `fp16`, `bf16` | Enable automatic mixed precision training |
| **OSLO Integration** | `oslo_config_path_or_dict` | Path to OSLO parallelization configuration |
| **Checkpointing** | `save_steps`, `save_strategy`, `load_best_model_at_end` | Control model saving and loading |

**Sources:** [oslo/transformers/training_args.py:157-353](), [oslo/transformers/training_args.py:430-436]()

## Configuration System Integration

The training framework automatically initializes OSLO's parallelization features through a hierarchical configuration system:

```mermaid
graph TD
    subgraph "Configuration Flow"
        JSON["oslo_config.json<br/>{parallelization configs}"]
        OTC["OsloTrainerConfig<br/>validate and parse config"]
        INIT["init_oslo_features()<br/>create ParallelContext"]
        TA["TrainingArguments<br/>integrate with training params"]
    end
    
    subgraph "Parallel Components Created"
        PC["ParallelContext<br/>process group coordination"]
        MW["model_wrappers[]<br/>TensorParallel<br/>PipelineParallel"]
        AC["ActivationCheckpointing<br/>memory optimization"]
    end
    
    JSON --> OTC
    OTC --> INIT
    INIT --> PC
    INIT --> MW
    TA --> PC
    TA --> MW
    TA --> AC
    
    style OTC fill:#e1f5fe
    style INIT fill:#f3e5f5
    style PC fill:#fff3e0
```

**Sources:** [oslo/transformers/oslo_init.py:348-445](), [oslo/transformers/training_args.py:430-436]()

## Data Processing Pipeline

The framework provides specialized processors and collators for different NLP tasks, each handling task-specific data transformations:

| Task Type | Processor Class | Collator Class | Purpose |
|-----------|----------------|----------------|---------|
| **Causal LM** | `ProcessorForCausalLM` | `DataCollatorForCausalLM` | GPT-style autoregressive language modeling |
| **Sequence Classification** | `ProcessorForSequenceClassification` | `DataCollatorForSequenceClassification` | BERT-style text classification |
| **Token Classification** | `ProcessorForTokenClassification` | `DataCollatorForTokenClassification` | Named entity recognition, POS tagging |
| **BART Pretraining** | `ProcessorForBartPretraining` | `DataCollatorForBartPretraining` | Text infilling and sentence permutation |
| **T5 Pretraining** | `ProcessorForT5Pretraining` | `DataCollatorForT5Pretraining` | Span corruption pretraining |

**Sources:** [oslo/transformers/tasks/data_causal_lm.py:14-89](), [oslo/transformers/tasks/data_sequence_classification.py:19-88](), [oslo/transformers/tasks/data_bart_pretraining.py:29-358]()

### Data Processing Flow

```mermaid
graph LR
    subgraph "Raw Data"
        TEXT["Raw text or<br/>structured data"]
    end
    
    subgraph "Processing Stage"
        PROC["Task-specific<br/>Processor<br/>tokenization, chunking"]
        BUFFER["Internal buffer<br/>for sequence assembly"]
    end
    
    subgraph "Batching Stage"
        COLL["Data Collator<br/>padding, masking,<br/>special token handling"]
        BATCH["Training batch<br/>ready for model"]
    end
    
    TEXT --> PROC
    PROC --> BUFFER
    BUFFER --> PROC
    PROC --> COLL
    COLL --> BATCH
    
    style PROC fill:#e1f5fe
    style COLL fill:#f3e5f5
```

**Sources:** [oslo/transformers/tasks/data_base.py:12-26](), [oslo/transformers/tasks/data_causal_lm.py:21-61]()

## Training Lifecycle and Integration

The training framework coordinates with OSLO's parallelization strategies throughout the training lifecycle:

```mermaid
graph TD
    subgraph "Initialization Phase"
        LOAD_ARGS["Load TrainingArguments<br/>oslo_config integration"]
        INIT_PARALLEL["Initialize ParallelContext<br/>setup process groups"]
        WRAP_MODEL["Apply model wrappers<br/>TensorParallel, PipelineParallel"]
    end
    
    subgraph "Training Loop"
        BATCH["Get training batch<br/>from DataLoader"]
        FORWARD["training_step()<br/>model forward pass"]
        BACKWARD["loss.backward()<br/>gradient computation"]
        STEP_OPT["optimizer.step()<br/>parameter updates"]
        CHECKPOINT["Conditional save<br/>_save_checkpoint()"]
    end
    
    subgraph "Distributed Coordination"
        SYNC["Gradient synchronization<br/>across parallel groups"]
        REDUCE["All-reduce operations<br/>for data parallel training"]
        PIPELINE["Pipeline communication<br/>for pipeline parallel"]
    end
    
    LOAD_ARGS --> INIT_PARALLEL
    INIT_PARALLEL --> WRAP_MODEL
    WRAP_MODEL --> BATCH
    
    BATCH --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> SYNC
    SYNC --> REDUCE
    REDUCE --> STEP_OPT
    STEP_OPT --> CHECKPOINT
    CHECKPOINT --> BATCH
    
    FORWARD -.-> PIPELINE
    PIPELINE -.-> BACKWARD
    
    style FORWARD fill:#e1f5fe
    style SYNC fill:#f3e5f5
    style WRAP_MODEL fill:#fff3e0
```

**Sources:** [oslo/transformers/trainer.py:217-294](), [oslo/transformers/trainer.py:570-611](), [oslo/transformers/trainer.py:739-843]()

### Checkpoint Management

The trainer handles distributed checkpointing with special consideration for different parallelization strategies:

```mermaid
graph LR
    subgraph "Save Operations"
        SAVE_MODEL["save_model()<br/>model state dict"]
        SAVE_OPT["Save optimizer<br/>with ZeRO consolidation"]
        SAVE_STATE["Save TrainerState<br/>global_step, metrics"]
        SAVE_RNG["Save RNG states<br/>for reproducibility"]
    end
    
    subgraph "Load Operations"
        LOAD_MODEL["_load_from_checkpoint()<br/>model weights"]
        LOAD_OPT["_load_optimizer_and_scheduler()<br/>optimizer state"]
        LOAD_STATE["Load TrainerState<br/>resume training"]
        LOAD_RNG["_load_rng_state()<br/>restore randomness"]
    end
    
    subgraph "Parallel Considerations"
        PARALLEL_SAVE["Parallel model saving<br/>from_parallelized()"]
        ZERO_CONSOL["ZeRO optimizer<br/>consolidate_state_dict()"]
        RANK_FILTER["Save only on<br/>should_save ranks"]
    end
    
    SAVE_MODEL --> PARALLEL_SAVE
    SAVE_OPT --> ZERO_CONSOL
    SAVE_STATE --> RANK_FILTER
    
    PARALLEL_SAVE --> LOAD_MODEL
    ZERO_CONSOL --> LOAD_OPT
    RANK_FILTER --> LOAD_STATE
    
    style PARALLEL_SAVE fill:#e1f5fe
    style ZERO_CONSOL fill:#f3e5f5
```

**Sources:** [oslo/transformers/trainer.py:739-818](), [oslo/transformers/trainer.py:844-883](), [oslo/transformers/trainer.py:613-667]()

## Performance Optimization Features

The training framework includes several performance optimization features that integrate with OSLO's parallel training:

| Feature | Implementation | Integration Point |
|---------|---------------|-------------------|
| **Gradient Checkpointing** | `ActivationCheckpointing` wrapper | Applied during model wrapping [trainer.py:269-274]() |
| **Mixed Precision** | Automatic via `fp16`/`bf16` flags | Integrated in training step [trainer.py:606-609]() |
| **FLOPS Profiling** | `FlopsProfiler` for performance analysis | Conditional profiling during training [trainer.py:420-520]() |
| **Memory Tracking** | `TrainerMemoryTracker` for monitoring | Continuous monitoring throughout training [trainer.py:123-125]() |
| **ZeRO Optimizer** | Integrated data parallel training | Automatic via OSLO configuration [trainer.py:748-753]() |

**Sources:** [oslo/transformers/trainer.py:268-275](), [oslo/transformers/trainer.py:420-520](), [oslo/transformers/profiler.py:25-539]()

---

