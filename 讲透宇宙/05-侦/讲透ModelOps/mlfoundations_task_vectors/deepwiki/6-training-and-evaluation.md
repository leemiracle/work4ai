<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 6 Training and Evaluation · fetched 2026-11-28 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/eval.py](src/eval.py)
- [src/finetune.py](src/finetune.py)

</details>



## Purpose and Scope

This document provides an overview of the training and evaluation pipelines in the task_vectors repository. These pipelines serve two primary purposes: (1) fine-tuning pretrained models to create task-specific checkpoints that can be used to construct task vectors, and (2) evaluating model performance across multiple datasets to measure the effectiveness of task arithmetic operations.

The training pipeline is implemented in [src/finetune.py]() and handles the end-to-end process of fine-tuning vision models on specific tasks. The evaluation pipeline is implemented in [src/eval.py]() and provides standardized performance measurement across datasets.

For detailed information about the fine-tuning process, see [Fine-tuning Models](#6.1). For specifics on evaluation procedures and metrics, see [Evaluation Pipeline](#6.2). For information about how these pipelines integrate with task vector creation and manipulation, see [TaskVector Class Implementation](#3.2).

**Sources:** [src/finetune.py](), [src/eval.py]()

## Pipeline Architecture

The training and evaluation system consists of two primary modules that work together to support the task vector workflow. The fine-tuning pipeline creates the checkpoint pairs necessary for task vector construction, while the evaluation pipeline measures the effectiveness of both fine-tuned models and task vector operations.

### Training and Evaluation System Components

```mermaid
graph TB
    subgraph "Fine-tuning Pipeline [src/finetune.py]"
        FINETUNE["finetune(args)"]
        PRETRAINED["Pretrained Model<br/>(ImageEncoder)"]
        TRAIN_LOOP["Training Loop<br/>(epochs, batches)"]
        OPTIMIZER["Optimizer: AdamW<br/>Scheduler: cosine_lr"]
        ZS_CKPT["zeroshot.pt<br/>(checkpoint_0.pt)"]
        FT_CKPT["finetuned.pt<br/>(checkpoint_N.pt)"]
    end
    
    subgraph "Evaluation Pipeline [src/eval.py]"
        EVALUATE["evaluate(image_encoder, args)"]
        EVAL_SINGLE["eval_single_dataset<br/>(image_encoder, dataset_name, args)"]
        INFERENCE["Inference Loop<br/>(torch.no_grad)"]
        METRICS["Metrics Calculation<br/>(top1 accuracy)"]
        RESULTS_DB["Results Database<br/>(JSON file)"]
    end
    
    subgraph "Shared Components"
        DATASET_REG["get_dataset<br/>(registry.py)"]
        DATALOADER["get_dataloader<br/>(common.py)"]
        IMG_CLASSIFIER["ImageClassifier<br/>(modeling.py)"]
        CLASS_HEAD["get_classification_head<br/>(heads.py)"]
        ARGS["parse_arguments<br/>(args.py)"]
    end
    
    ARGS --> FINETUNE
    ARGS --> EVALUATE
    
    FINETUNE --> PRETRAINED
    PRETRAINED --> TRAIN_LOOP
    DATASET_REG --> TRAIN_LOOP
    DATALOADER --> TRAIN_LOOP
    CLASS_HEAD --> TRAIN_LOOP
    TRAIN_LOOP --> OPTIMIZER
    
    FINETUNE --> ZS_CKPT
    OPTIMIZER --> FT_CKPT
    
    FT_CKPT --> EVALUATE
    EVALUATE --> EVAL_SINGLE
    DATASET_REG --> EVAL_SINGLE
    DATALOADER --> EVAL_SINGLE
    CLASS_HEAD --> EVAL_SINGLE
    IMG_CLASSIFIER --> EVAL_SINGLE
    EVAL_SINGLE --> INFERENCE
    INFERENCE --> METRICS
    METRICS --> RESULTS_DB
```

**Sources:** [src/finetune.py:18-117](), [src/eval.py:16-80]()

## Core Pipeline Functions

### Fine-tuning Entry Point

The `finetune()` function in [src/finetune.py:18-117]() orchestrates the entire training process:

| Function | Location | Purpose |
|----------|----------|---------|
| `finetune(args)` | [src/finetune.py:18]() | Main entry point for fine-tuning a model on a training dataset |
| `parse_arguments()` | [src/args.py]() | Parses command-line arguments for training configuration |
| `ImageEncoder(args)` | [src/modeling.py]() | Creates the image encoder from pretrained OpenCLIP models |
| `get_classification_head()` | [src/heads.py]() | Builds dataset-specific classification head |
| `ImageClassifier()` | [src/modeling.py]() | Combines encoder and head into complete model |

The function performs these key operations:
1. Checks for existing checkpoints to avoid redundant training [src/finetune.py:23-27]()
2. Loads or creates an `ImageEncoder` [src/finetune.py:30-34]()
3. Constructs an `ImageClassifier` with a frozen classification head [src/finetune.py:36-40]()
4. Saves the zero-shot model as `zeroshot.pt` before training begins [src/finetune.py:67-71]()
5. Executes training loop with AdamW optimizer and cosine learning rate schedule [src/finetune.py:73-107]()
6. Saves the fine-tuned model as `finetuned.pt` [src/finetune.py:113-117]()

**Sources:** [src/finetune.py:18-117]()

### Evaluation Functions

The evaluation pipeline provides two main functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `eval_single_dataset(image_encoder, dataset_name, args)` | [src/eval.py:16]() | Evaluates a model on a single dataset |
| `evaluate(image_encoder, args)` | [src/eval.py:54]() | Evaluates a model across multiple datasets specified in args |

**Sources:** [src/eval.py:16-80]()

## Training and Evaluation Workflow

### Complete Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant finetune as "finetune()<br/>[finetune.py:18]"
    participant Registry as "get_dataset()<br/>[registry.py]"
    participant Model as "ImageClassifier<br/>[modeling.py]"
    participant Loop as "Training Loop<br/>[finetune.py:73-107]"
    participant Checkpoints as "Checkpoint Storage"
    participant evaluate as "evaluate()<br/>[eval.py:54]"
    participant eval_single as "eval_single_dataset()<br/>[eval.py:16]"
    participant DB as "results_db<br/>(JSON)"
    
    User->>finetune: "Run with args<br/>(train_dataset, epochs, lr)"
    
    finetune->>finetune: "Check existing checkpoints<br/>[finetune.py:23-27]"
    
    finetune->>Model: "Create ImageEncoder<br/>[finetune.py:31-34]"
    Model-->>finetune: "image_encoder"
    
    finetune->>Registry: "get_dataset(train_dataset)<br/>[finetune.py:45-50]"
    Registry-->>finetune: "dataset with train_loader"
    
    finetune->>Model: "ImageClassifier(encoder, head)<br/>[finetune.py:38]"
    Model-->>finetune: "model"
    
    finetune->>Checkpoints: "Save zeroshot.pt<br/>[finetune.py:70-71]"
    
    finetune->>Loop: "Train for epochs<br/>[finetune.py:73]"
    
    loop "For each epoch"
        Loop->>Loop: "Iterate batches<br/>[finetune.py:79-100]"
        Loop->>Loop: "Forward pass + loss.backward()"
        Loop->>Loop: "optimizer.step()"
    end
    
    Loop-->>finetune: "Trained model"
    
    finetune->>Checkpoints: "Save finetuned.pt<br/>[finetune.py:116]"
    
    finetune->>evaluate: "evaluate(image_encoder, args)<br/>[finetune.py:111]"
    
    loop "For each eval_dataset"
        evaluate->>eval_single: "eval_single_dataset()<br/>[eval.py:61]"
        eval_single->>Registry: "get_dataset(dataset_name)<br/>[eval.py:22-27]"
        Registry-->>eval_single: "validation dataset"
        
        eval_single->>eval_single: "Inference loop<br/>[eval.py:32-46]"
        eval_single->>eval_single: "Calculate top1 accuracy<br/>[eval.py:47]"
        eval_single-->>evaluate: "metrics dict"
        
        evaluate->>evaluate: "Print results<br/>[eval.py:64-68]"
    end
    
    evaluate->>DB: "Append results JSON<br/>[eval.py:74-75]"
    evaluate-->>User: "Return aggregated metrics"
```

**Sources:** [src/finetune.py:18-117](), [src/eval.py:16-80]()

## Checkpoint Management

The fine-tuning pipeline creates two critical checkpoints that enable task vector construction:

### Checkpoint Saving Strategy

```mermaid
graph LR
    subgraph "Before Training"
        PRETRAINED["Pretrained Model<br/>(from OpenCLIP)"]
        ZERO_SHOT["zeroshot.pt<br/>checkpoint_0.pt"]
    end
    
    subgraph "Training Process"
        INIT["Initialize from pretrained"]
        TRAIN["Training Loop"]
        OPTIMIZED["Optimized Weights"]
    end
    
    subgraph "After Training"
        FINETUNED["finetuned.pt<br/>checkpoint_N.pt"]
    end
    
    subgraph "Task Vector Creation"
        TASK_VEC["TaskVector = finetuned - zeroshot"]
    end
    
    PRETRAINED --> INIT
    INIT --> ZERO_SHOT
    INIT --> TRAIN
    TRAIN --> OPTIMIZED
    OPTIMIZED --> FINETUNED
    
    ZERO_SHOT --> TASK_VEC
    FINETUNED --> TASK_VEC
```

The checkpoint paths follow this structure:
- Zero-shot checkpoint: `{args.save}/{train_dataset}/zeroshot.pt` [src/finetune.py:70]()
- Fine-tuned checkpoint: `{args.save}/{train_dataset}/finetuned.pt` [src/finetune.py:115]()
- Alternative naming: `checkpoint_0.pt` and `checkpoint_{args.epochs}.pt` [src/finetune.py:23-24]()

The `finetune()` function checks for existing checkpoints and skips training if both already exist [src/finetune.py:25-27](), enabling efficient experimentation.

**Sources:** [src/finetune.py:23-27](), [src/finetune.py:67-71](), [src/finetune.py:113-117]()

## Training Configuration

### Key Hyperparameters

The training process is configured through command-line arguments parsed by [src/args.py](). Key parameters include:

| Parameter | Code Reference | Default/Example | Purpose |
|-----------|----------------|-----------------|---------|
| `--train_dataset` | [src/finetune.py:19]() | Required | Dataset to fine-tune on |
| `--epochs` | [src/finetune.py:73]() | Dataset-specific | Number of training epochs |
| `--lr` | [src/finetune.py:63]() | 1e-5 | Learning rate for AdamW optimizer |
| `--wd` | [src/finetune.py:63]() | - | Weight decay |
| `--batch_size` | [src/finetune.py:49]() | 128 | Training batch size |
| `--warmup_length` | [src/finetune.py:65]() | - | Warmup steps for learning rate schedule |
| `--ls` | [src/finetune.py:57-60]() | 0 | Label smoothing parameter |
| `--save` | [src/finetune.py:20]() | Required | Directory for saving checkpoints |

### Optimizer and Scheduler

The training loop uses:
- **Optimizer**: AdamW with configurable learning rate and weight decay [src/finetune.py:63]()
- **Scheduler**: Cosine learning rate schedule with warmup [src/finetune.py:65]()
- **Loss Function**: CrossEntropyLoss (or LabelSmoothing if `args.ls > 0`) [src/finetune.py:57-60]()
- **Gradient Clipping**: Clips gradients to norm of 1.0 [src/finetune.py:97]()

### Example Training Configuration

The file includes a reference implementation showing recommended epochs for different datasets [src/finetune.py:124-134]():

```python
epochs = {
    'Cars': 35,
    'DTD': 76,
    'EuroSAT': 12,
    'GTSRB': 11,
    'MNIST': 5,
    'RESISC45': 15,
    'SUN397': 14,
    'SVHN': 4,
    'ImageNet': 4
}
```

**Sources:** [src/finetune.py:57-65](), [src/finetune.py:124-134]()

## Evaluation System

### Single Dataset Evaluation

The `eval_single_dataset()` function [src/eval.py:16-52]() performs these steps:

```mermaid
graph TB
    START["eval_single_dataset<br/>(image_encoder, dataset_name, args)"]
    
    GET_HEAD["get_classification_head<br/>(args, dataset_name)<br/>[eval.py:17]"]
    
    BUILD_MODEL["ImageClassifier<br/>(image_encoder, classification_head)<br/>[eval.py:18]"]
    
    SET_EVAL["model.eval()<br/>[eval.py:20]"]
    
    GET_DATASET["get_dataset<br/>(dataset_name, preprocess)<br/>[eval.py:22-27]"]
    
    GET_LOADER["get_dataloader<br/>(dataset, is_train=False)<br/>[eval.py:28-29]"]
    
    INFERENCE["torch.no_grad() context<br/>[eval.py:32]"]
    
    LOOP["Iterate batches<br/>[eval.py:34-45]"]
    
    FORWARD["logits = get_logits(x, model)<br/>[eval.py:39]"]
    
    PREDICT["pred = logits.argmax(dim=1)<br/>[eval.py:41]"]
    
    ACCUMULATE["Accumulate correct predictions<br/>[eval.py:43-45]"]
    
    COMPUTE_ACC["top1 = correct / n<br/>[eval.py:47]"]
    
    RETURN["Return metrics dict<br/>[eval.py:49-52]"]
    
    START --> GET_HEAD
    GET_HEAD --> BUILD_MODEL
    BUILD_MODEL --> SET_EVAL
    SET_EVAL --> GET_DATASET
    GET_DATASET --> GET_LOADER
    GET_LOADER --> INFERENCE
    INFERENCE --> LOOP
    LOOP --> FORWARD
    FORWARD --> PREDICT
    PREDICT --> ACCUMULATE
    ACCUMULATE --> LOOP
    LOOP --> COMPUTE_ACC
    COMPUTE_ACC --> RETURN
```

The evaluation process:
1. Constructs an `ImageClassifier` with the provided encoder and dataset-specific head
2. Sets model to evaluation mode with `model.eval()`
3. Disables gradient computation using `torch.no_grad()` context
4. Iterates through validation data using `tqdm` for progress tracking
5. Computes predictions via `utils.get_logits()`
6. Accumulates correct predictions and computes top-1 accuracy

**Sources:** [src/eval.py:16-52]()

### Multi-Dataset Evaluation

The `evaluate()` function [src/eval.py:54-80]() orchestrates evaluation across multiple datasets:

1. Iterates through `args.eval_datasets` list [src/eval.py:58-61]()
2. Calls `eval_single_dataset()` for each dataset [src/eval.py:61]()
3. Prints results to console [src/eval.py:64-68]()
4. Aggregates results into an info dictionary [src/eval.py:57-68]()
5. Saves results to JSON file if `args.results_db` is specified [src/eval.py:70-76]()

### Results Storage Format

Results are saved as newline-delimited JSON in the file specified by `args.results_db` [src/eval.py:74-75](). Each line contains:
- All command-line arguments from `vars(args)`
- Per-dataset metrics with keys formatted as `{dataset_name}:{metric_name}`
- Top-1 accuracy and any additional metrics (F1, worst-case, etc.)

**Sources:** [src/eval.py:54-80]()

## Integration with Other Components

### Dataset Integration

Both pipelines integrate with the dataset management system through:

| Component | Usage in Training | Usage in Evaluation |
|-----------|-------------------|---------------------|
| `get_dataset()` | Loads training dataset [src/finetune.py:45]() | Loads validation dataset [src/eval.py:22]() |
| `get_dataloader()` | Creates training data loader [src/finetune.py:76]() | Creates evaluation data loader [src/eval.py:28]() |
| Preprocessing | Uses `model.train_preprocess` [src/finetune.py:42]() | Uses `model.val_preprocess` [src/eval.py:24]() |

For more details on the dataset system, see [Dataset Registry](#5.1) and [Supported Datasets](#5.3).

**Sources:** [src/finetune.py:45-50](), [src/eval.py:22-29]()

### Model Architecture Integration

The pipelines interact with model components:

```mermaid
graph LR
    subgraph "Training Pipeline"
        FT_ENCODER["ImageEncoder.load()<br/>or ImageEncoder(args)<br/>[finetune.py:31-34]"]
        FT_HEAD["get_classification_head()<br/>[finetune.py:36]"]
        FT_CLASSIFIER["ImageClassifier<br/>(encoder, head)<br/>[finetune.py:38]"]
    end
    
    subgraph "Evaluation Pipeline"
        EVAL_HEAD["get_classification_head()<br/>[eval.py:17]"]
        EVAL_CLASSIFIER["ImageClassifier<br/>(encoder, head)<br/>[eval.py:18]"]
    end
    
    subgraph "Model Components"
        ENCODER["ImageEncoder<br/>[modeling.py]"]
        HEAD["ClassificationHead<br/>[heads.py]"]
        CLASSIFIER["ImageClassifier<br/>[modeling.py]"]
    end
    
    FT_ENCODER --> ENCODER
    FT_HEAD --> HEAD
    FT_CLASSIFIER --> CLASSIFIER
    
    EVAL_HEAD --> HEAD
    EVAL_CLASSIFIER --> CLASSIFIER
```

For detailed information on these components, see:
- [ImageEncoder](#4.1)
- [Classification Heads](#4.2)
- [ImageClassifier and MultiHeadImageClassifier](#4.3)

**Sources:** [src/finetune.py:31-38](), [src/eval.py:16-18]()

### Task Vector Workflow Integration

The training pipeline produces the checkpoints required for task vector creation:

```mermaid
graph LR
    FINETUNE["finetune() produces<br/>zeroshot.pt + finetuned.pt"]
    TASKVECTOR["TaskVector<br/>(pretrained_checkpoint,<br/>finetuned_checkpoint)"]
    ARITHMETIC["Task Arithmetic<br/>(+, -, sum, analogy)"]
    APPLY["task_vector.apply_to<br/>(pretrained_model)"]
    EVALUATE["evaluate()<br/>measures performance"]
    
    FINETUNE --> TASKVECTOR
    TASKVECTOR --> ARITHMETIC
    ARITHMETIC --> APPLY
    APPLY --> EVALUATE
```

This workflow enables:
1. Fine-tuning multiple models on different tasks [src/finetune.py:18-117]()
2. Creating task vectors from checkpoint pairs (see [TaskVector Class Implementation](#3.2))
3. Performing arithmetic operations (see [Arithmetic Operations](#3.3))
4. Evaluating modified models [src/eval.py:54-80]()

**Sources:** [src/finetune.py:113-117](), [src/eval.py:54-80]()

## Distributed Training Support

The fine-tuning pipeline includes multi-GPU support via `torch.nn.DataParallel`:

```python
devices = list(range(torch.cuda.device_count()))
model = torch.nn.DataParallel(model, device_ids=devices)
```

- Automatically detects available GPUs [src/finetune.py:53-55]()
- Distributes batches across devices using `DataParallel`
- Saves checkpoints from the underlying module: `model.module.image_encoder.save()` [src/finetune.py:71]()

**Sources:** [src/finetune.py:53-55]()

## Command-Line Usage

### Running Fine-tuning

To fine-tune a model on a specific dataset:

```bash
python -m src.finetune \
    --model ViT-B-32 \
    --train_dataset Cars \
    --epochs 35 \
    --lr 1e-5 \
    --batch_size 128 \
    --data_location /path/to/data \
    --save checkpoints/ViT-B-32
```

This creates:
- `checkpoints/ViT-B-32/Cars/zeroshot.pt`
- `checkpoints/ViT-B-32/Cars/finetuned.pt`

### Running Evaluation

Evaluation is automatically triggered after fine-tuning [src/finetune.py:111](), or can be run independently through the evaluation module. To specify evaluation datasets, use the `--eval_datasets` argument with the evaluation system.

**Sources:** [src/finetune.py:120-149]()

## Performance Metrics

The evaluation system computes and reports:

| Metric | Calculation | Output |
|--------|-------------|--------|
| **Top-1 Accuracy** | `correct / total` [src/eval.py:47]() | Primary metric for classification |
| **Per-Dataset Metrics** | Stored with key `{dataset}:top1` [src/eval.py:68]() | Enables cross-dataset comparison |
| **Additional Metrics** | F1, worst-case, PM0 [src/eval.py:66-67]() | Dataset-specific performance indicators |

Results are:
- Printed to console during evaluation [src/eval.py:50](), [src/eval.py:64-67]()
- Aggregated into a dictionary [src/eval.py:57-68]()
- Saved to results database if specified [src/eval.py:74-75]()

**Sources:** [src/eval.py:47-80]()

---

