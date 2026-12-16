<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 5 Fine-tuning System · fetched 2026-11-19 -->

# Fine-tuning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_tasks/config_blocklm_10B.json](config_tasks/config_blocklm_10B.json)
- [scripts/ds_finetune_seq2seq.sh](scripts/ds_finetune_seq2seq.sh)
- [scripts/ds_finetune_superglue.sh](scripts/ds_finetune_superglue.sh)
- [scripts/ds_finetune_superglue_prompt.sh](scripts/ds_finetune_superglue_prompt.sh)
- [scripts/finetune_superglue.sh](scripts/finetune_superglue.sh)
- [scripts/finetune_superglue_grid.sh](scripts/finetune_superglue_grid.sh)
- [tasks/eval_utils.py](tasks/eval_utils.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This document details the fine-tuning system for the GLM (General Language Model) framework. It covers the components, workflows, and configurations required to fine-tune pre-trained GLM models on downstream tasks. This system supports various fine-tuning approaches including task-specific fine-tuning for classification, sequence-to-sequence tasks, and prompt-based tuning methods.

For information about pre-training the models, see [Training System](#4). For details on text generation with fine-tuned models, see [Generation System](#6).

## System Overview

The fine-tuning system enables adaptation of pre-trained GLM models to specific downstream tasks by updating model parameters on task-specific datasets. It supports distributed training, checkpoint management, and various optimization techniques.

```mermaid
graph TD
    PreTrainedModel["Pre-trained GLM Model"] --> |"Load Checkpoint"| FinetuneSystem
    
    subgraph FinetuneSystem["Fine-tuning System"]
        direction TB
        TaskData["Task Dataset"] --> DataLoader["Data Loading & Processing"]
        DataLoader --> TrainingLoop["Training Loop"]
        ModelConfig["Model Configuration"] --> TrainingLoop
        TaskConfig["Task Configuration"] --> TrainingLoop
        TrainingLoop --> Evaluation["Evaluation"]
        TrainingLoop --> CheckpointSaving["Checkpoint Saving"]
    end
    
    FinetuneSystem --> |"Save Fine-tuned Model"| FineTunedModel["Fine-tuned Model Checkpoint"]
    FineTunedModel --> Generation["Text Generation"]
```

Sources: [scripts/finetune_superglue.sh](), [scripts/ds_finetune_superglue.sh](), [utils.py:214-276]()

## Supported Fine-tuning Tasks

The GLM fine-tuning system supports multiple task types through specialized workflows:

### SuperGLUE Tasks

Fine-tuning for natural language understanding benchmarks like BoolQ, CB, COPA, RTE, WIC, and others. These tasks primarily use cloze-style evaluation and pattern-verbalizer pairs to convert classification tasks into text generation tasks.

### Sequence-to-Sequence Tasks

Fine-tuning for generation tasks like summarization, translation, and question answering where both input and output are text sequences.

### Prompt-based Fine-tuning

Fine-tuning with continuous prompt tokens that can be optimized during training, useful for few-shot learning scenarios.

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        NLI["Natural Language Inference"]
        WiC["Word-in-Context"]
        WSC["Winograd Schema Challenge"]
        QA["Question Answering"]
        Summarization["Summarization"]
        PromptTuning["Prompt Tuning"]
    end
    
    subgraph "GLM Fine-tuning System"
        ClozeEval["cloze_eval Mode"]
        Seq2SeqFT["Sequence-to-Sequence Fine-tuning"]
        ContPrompt["continuous_prompt Mode"]
    end
    
    NLI --> ClozeEval
    WiC --> ClozeEval
    WSC --> ClozeEval
    QA --> Seq2SeqFT
    Summarization --> Seq2SeqFT
    PromptTuning --> ContPrompt
```

Sources: [scripts/finetune_superglue.sh:20-25](), [scripts/ds_finetune_seq2seq.sh:20-25](), [scripts/ds_finetune_superglue_prompt.sh:19-43]()

## Fine-tuning Workflow

The fine-tuning process follows a standard workflow with components specific to GLM:

### 1. Data Processing

Task-specific data is loaded and processed into appropriate formats. For cloze-style tasks, data is formatted with specific patterns that include masked tokens to be predicted.

### 2. Model Initialization

A pre-trained GLM model is loaded, usually from a checkpoint. The model architecture is determined by configuration arguments.

### 3. Training Loop

The model is fine-tuned with a training loop that processes batches, computes loss, and updates model parameters. The system supports various optimization techniques including mixed-precision training and gradient accumulation.

### 4. Evaluation

The model is periodically evaluated on validation data to track performance using task-specific metrics.

### 5. Checkpoint Management

Fine-tuned models are saved as checkpoints that can be later loaded for inference or further fine-tuning.

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        DataLoading["tasks/data_utils.py:build_data_loader()"]
        ModelLoading["utils.py:load_checkpoint()"]
        ProcessBatch["finetune_glm.py:process_batch()"]
        ForwardPass["model.py:forward()"]
        EvalFunc["tasks/eval_utils.py:multichoice_evaluate()"]
        SaveCheckpoint["utils.py:save_checkpoint()"]
    end
    
    Start["Start Fine-tuning"] --> DataLoading
    DataLoading --> ModelLoading
    ModelLoading --> TrainingLoop
    
    subgraph TrainingLoop["Training Loop"]
        ProcessBatch --> ForwardPass
        ForwardPass --> Loss["Loss Calculation"]
        Loss --> Backward["Backward Pass"]
        Backward --> OptimizerStep["Optimizer Step"]
    end
    
    TrainingLoop --> |"Every eval_interval"| EvalFunc
    EvalFunc --> |"Better performance"| SaveCheckpoint
    TrainingLoop --> |"Every save_interval"| SaveCheckpoint
    SaveCheckpoint --> |"Continue training"| TrainingLoop
    SaveCheckpoint --> |"End of training"| Finish["Fine-tuned Model"]
```

Sources: [tasks/eval_utils.py:54-114](), [utils.py:224-276](), [utils.py:327-411]()

## Configuration Options

The fine-tuning system provides numerous configuration options through command-line arguments:

### Model Configuration
- Model size and architecture parameters
- Loading from pre-trained checkpoints
- Model parallelism options

### Training Configuration
- Batch size and learning rate
- Number of training epochs
- Optimization parameters (FP16, gradient accumulation)
- DeepSpeed configuration for distributed training

### Task-specific Configuration
- Task name and dataset paths
- Maximum sequence length
- Special task arguments like pattern IDs for SuperGLUE tasks
- Prompt-tuning configurations

| Configuration Category | Key Parameters | Description |
|------------------------|----------------|-------------|
| Model | `--load`, `--model-parallel-size` | Path to pre-trained model, degree of model parallelism |
| Training | `--batch-size`, `--lr`, `--epochs` | Training batch size, learning rate, number of epochs |
| Optimization | `--fp16`, `--checkpoint-activations` | Enable mixed precision, gradient checkpointing |
| Task | `--task`, `--data-dir`, `--cloze-eval` | Task name, data directory, enable cloze-style evaluation |
| DeepSpeed | `--deepspeed`, `--deepspeed_config` | Enable DeepSpeed, path to DeepSpeed config |
| Prompt-tuning | `--continuous-prompt`, `--num-prompt-tokens` | Enable continuous prompt tuning, number of prompt tokens |

Sources: [scripts/finetune_superglue.sh:20-39](), [scripts/ds_finetune_superglue.sh:19-43](), [config_tasks/config_blocklm_10B.json]()

## Fine-tuning Scripts

The repository provides several scripts for different fine-tuning scenarios:

### Basic SuperGLUE Fine-tuning

`finetune_superglue.sh` - Standard fine-tuning script for SuperGLUE tasks without DeepSpeed.

### DeepSpeed-enabled Fine-tuning

`ds_finetune_superglue.sh` - Fine-tuning SuperGLUE tasks with DeepSpeed for large models.
`ds_finetune_seq2seq.sh` - Fine-tuning sequence-to-sequence tasks with DeepSpeed.

### Hyperparameter Search

`finetune_superglue_grid.sh` - Performs grid search over hyperparameters like learning rate and random seeds.

### Prompt-based Fine-tuning

`ds_finetune_superglue_prompt.sh` - Fine-tuning with continuous prompt tokens.

```mermaid
graph TD
    source_bash["Source Task & Model Config Files"]
    setup_env["Setup Environment Variables"]
    launch_distributed["Launch Distributed Training"]
    finetune_process["Execute finetune_glm.py"]
    
    source_bash --> setup_env
    setup_env --> launch_distributed
    launch_distributed --> finetune_process
    
    subgraph "Script Structure"
        source_bash
        setup_env
        launch_distributed
        finetune_process
    end
    
    subgraph "Script Variants"
        standard["finetune_superglue.sh<br>Standard Fine-tuning"]
        deepspeed["ds_finetune_superglue.sh<br>DeepSpeed Fine-tuning"]
        seq2seq["ds_finetune_seq2seq.sh<br>Seq2Seq Fine-tuning"]
        grid["finetune_superglue_grid.sh<br>Hyperparameter Search"]
        prompt["ds_finetune_superglue_prompt.sh<br>Prompt Tuning"]
    end
```

Sources: [scripts/finetune_superglue.sh](), [scripts/ds_finetune_superglue.sh](), [scripts/finetune_superglue_grid.sh](), [scripts/ds_finetune_seq2seq.sh](), [scripts/ds_finetune_superglue_prompt.sh]()

## Evaluation Metrics and Monitoring

The fine-tuning system includes robust evaluation capabilities:

### Metrics

- Accuracy for classification tasks
- F1 score (regular and macro)
- Task-specific metrics based on the dataset

### Evaluation Process

1. The evaluation function runs the model on validation/test data
2. Predictions are collected and compared to ground truth
3. Metrics are calculated and reported
4. Results are optionally saved to files

### Monitoring

- TensorBoard integration for tracking metrics during training
- Logging of evaluation results to console and files
- Checkpoint saving based on performance metrics

```mermaid
flowchart TD
    model["GLM Model"] --> eval_func["accuracy_func_provider()"]
    
    subgraph "Evaluation Component"
        eval_func --> metrics_func["metrics_func()"]
        metrics_func --> task_eval["multichoice_evaluate()"]
        task_eval --> calculate_metrics["Calculate Metrics<br>(accuracy_metric, f1_metric)"]
    end
    
    calculate_metrics --> |"Log Results"| output_results["Console & File Output"]
    calculate_metrics --> |"Optional"| tensorboard["TensorBoard Writer"]
    
    subgraph "Decision Process"
        calculate_metrics --> |"Compare with Best"| checkpoint_decision{"Better than previous?"}
        checkpoint_decision --> |"Yes"| save_checkpoint["Save Checkpoint"]
        checkpoint_decision --> |"No"| continue_training["Continue Training"]
    end
```

Sources: [tasks/eval_utils.py:16-207](), [utils.py:33-49]()

## Advanced Features

### DeepSpeed Integration

The fine-tuning system integrates with DeepSpeed to enable efficient training of large models through:
- ZeRO optimizer for memory optimization
- Mixed precision training
- CPU offloading
- Gradient accumulation

### Checkpoint Management

The system provides comprehensive checkpoint handling:
- Loading pre-trained models for fine-tuning
- Saving fine-tuned models at regular intervals
- Tracking best-performing checkpoints
- Resuming training from saved checkpoints

### Distributed Training

Support for distributed training across multiple GPUs:
- Data parallelism
- Model parallelism for large models
- Mixed parallelism strategies

Sources: [utils.py:224-276](), [utils.py:327-411](), [config_tasks/config_blocklm_10B.json]()

## Using the Fine-tuning System

To fine-tune a GLM model:

1. Choose the appropriate script based on task type and model size:
   - `finetune_superglue.sh` for smaller models on classification tasks
   - `ds_finetune_seq2seq.sh` for sequence-to-sequence tasks
   - `ds_finetune_superglue_prompt.sh` for prompt-tuning

2. Prepare task-specific configuration files:
   - Model configuration (e.g., model size, architecture)
   - Task configuration (e.g., task name, dataset paths)

3. Launch the fine-tuning script:
   ```bash
   bash scripts/finetune_superglue.sh config_tasks/model_conf.sh config_tasks/task_conf.sh
   ```

4. Monitor training progress through logs and TensorBoard.

5. Evaluate the fine-tuned model on test data using evaluation scripts.

Sources: [scripts/finetune_superglue.sh](), [scripts/ds_finetune_superglue.sh](), [scripts/ds_finetune_seq2seq.sh]()

---

