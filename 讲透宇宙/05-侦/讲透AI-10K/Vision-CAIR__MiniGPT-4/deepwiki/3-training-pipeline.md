<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 3 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [train.py](train.py)
- [train_configs/minigpt4_llama2_stage1_pretrain.yaml](train_configs/minigpt4_llama2_stage1_pretrain.yaml)
- [train_configs/minigpt4_llama2_stage2_finetune.yaml](train_configs/minigpt4_llama2_stage2_finetune.yaml)
- [train_configs/minigpt4_stage1_pretrain.yaml](train_configs/minigpt4_stage1_pretrain.yaml)
- [train_configs/minigpt4_stage2_finetune.yaml](train_configs/minigpt4_stage2_finetune.yaml)
- [train_configs/minigptv2_finetune.yaml](train_configs/minigptv2_finetune.yaml)

</details>



The MiniGPT-4 training pipeline provides a structured framework for training vision-language models using a two-stage approach. This document explains the architecture, components, and workflow of the training process for both MiniGPT-4 and MiniGPT-v2 models. For information about the model architecture itself, see [Model Architecture](#2).

## Training Pipeline Architecture

The training pipeline consists of several interconnected components that handle different aspects of the training process. These components work together to initialize the model, prepare datasets, configure training parameters, and execute the training loop.

```mermaid
flowchart TD
    subgraph "Training Entry Point"
        train["train.py
        - Parse arguments
        - Initialize distributed training
        - Set up seeds and logging"]
    end

    subgraph "Configuration System"
        cfg["Config
        - Model configuration
        - Dataset configuration
        - Training parameters"]
        yaml["YAML Config Files
        - Stage 1: Pretrain
        - Stage 2: Finetune"]
    end

    subgraph "Task Initialization"
        task["Task Setup
        - build_datasets()
        - build_model()
        - get_optim_params()"]
    end

    subgraph "Model Construction"
        model["Model Initialization
        - Vision encoder
        - Q-Former (MiniGPT-4)
        - Projection (MiniGPT-v2)
        - LLM (Vicuna/Llama2)"]
    end

    subgraph "Dataset Preparation"
        datasets["Dataset Building
        - Pretraining datasets
        - Finetuning datasets"]
        processor["Data Processors
        - vis_processor
        - text_processor"]
    end

    subgraph "Training Loop"
        runner["Runner
        - train()
        - train_epoch()
        - eval_epoch()
        - save_checkpoint()"]
        optim["Optimization
        - Optimizer setup
        - LR scheduler
        - Gradient checkpointing"]
    end

    train --> cfg
    yaml --> cfg
    cfg --> task
    task --> model
    task --> datasets
    datasets --> processor
    model --> runner
    datasets --> runner
    cfg --> runner
    runner --> optim
```

Sources: [train.py:1-105](), [minigpt4/common/config.py]()

## Two-Stage Training Approach

Both MiniGPT-4 and MiniGPT-v2 utilize a multi-stage training approach to effectively align vision and language capabilities.

```mermaid
flowchart TD
    subgraph "Stage 1: Pretraining"
        s1_data["Large-scale Datasets
        - LAION (115:1 ratio)
        - CC-SBU (14:1 ratio)"]
        s1_goal["Goals
        - Align visual features
        - Connect vision encoder to LLM
        - Enable basic understanding"]
        s1_params["Parameters
        - Image size: 224x224
        - Higher learning rate
        - 4 epochs"]
    end

    subgraph "Stage 2: Finetuning"
        s2_data["High-quality Datasets
        - CC-SBU-Align (MiniGPT-4)
        - Conversation data (MiniGPT-v2)
        - Visual grounding data (MiniGPT-v2)"]
        s2_goal["Goals
        - Improve conversation ability
        - Enhance instruction following
        - Develop visual reasoning"]
        s2_params["Parameters
        - Lower learning rate
        - Conversational format
        - Specific prompt templates"]
    end

    s1_data --> s1_goal
    s1_params --> s1_goal
    s1_goal --> checkpoint["Pretrained Checkpoint"]
    checkpoint --> s2_goal
    s2_data --> s2_goal
    s2_params --> s2_goal
    s2_goal --> final["Final Model"]
```

Sources: [MiniGPT4_Train.md:1-42](), [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_stage2_finetune.yaml:1-52]()

### Stage 1: Pretraining

In the first stage, the model is trained on large-scale image-text pairs to establish a fundamental alignment between the vision encoder and language model:

- **Purpose**: Align visual features with the language model to enable the LLM to understand visual inputs
- **Datasets**: Uses LAION and CC-SBU datasets in specific sampling ratios (115:1 and 14:1 respectively)
- **Configuration**: Uses higher learning rates (1e-4 initial, 8e-5 minimum)
- **Image Size**: Smaller image size (224×224) during this stage
- **Process**: The vision encoder extracts features that are then projected into the language model's embedding space

#### Configuration Parameters for Stage 1

| Parameter | Value | Description |
|-----------|-------|-------------|
| Batch size | 64 | Batch size for training |
| Initial learning rate | 1e-4 | Starting learning rate |
| Minimum learning rate | 8e-5 | Ending learning rate after decay |
| Warmup steps | 5000 | Steps for learning rate warmup |
| Max epochs | 4 | Number of training epochs |
| Image size | 224 | Size of input images |
| LR scheduler | linear_warmup_cosine_lr | Learning rate schedule |

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_llama2_stage1_pretrain.yaml:1-58]()

### Stage 2: Finetuning

The second stage uses higher-quality data in a conversational format to improve the model's ability to generate coherent, helpful responses:

- **Purpose**: Refine the model's ability to follow instructions and generate user-friendly, coherent responses about images
- **Datasets**: Uses a curated high-quality dataset with conversational format
- **MiniGPT-4 Approach**: Uses a specific prompt template and alignment data
- **MiniGPT-v2 Approach**: Uses a more diverse set of finetuning data including visual grounding tasks
- **Process**: Takes the pretrained checkpoint from Stage 1 and further aligns it with instruction-following and conversational capabilities

#### Configuration Parameters for Stage 2 (MiniGPT-4)

| Parameter | Value | Description |
|-----------|-------|-------------|
| Batch size | 12 | Batch size for finetuning |
| Initial learning rate | 3e-5 | Starting learning rate (lower than Stage 1) |
| Minimum learning rate | 1e-5 | Ending learning rate after decay |
| Warmup steps | 200 | Steps for learning rate warmup |
| Max epochs | 5 | Number of training epochs |
| Image size | 224 | Size of input images |
| Max text length | 160 | Maximum text length for processing |
| Prompt template | `'###Human: {} ###Assistant: '` (Vicuna) | Template for conversation formatting |
| Prompt template | `'[INST] {} [/INST] '` (Llama2) | Template for conversation formatting |

Sources: [train_configs/minigpt4_stage2_finetune.yaml:1-52](), [train_configs/minigpt4_llama2_stage2_finetune.yaml:1-52]()

#### Configuration Parameters for MiniGPT-v2 Finetuning

MiniGPT-v2 uses a more sophisticated multi-task approach with various datasets for different capabilities:

| Dataset Type | Sample Ratio | Purpose |
|--------------|--------------|---------|
| multitask_conversation | 50 | General conversation ability |
| llava_conversation | 30 | Image-based conversation |
| unnatural_instruction | 10 | Instruction following |
| refvg | 40 | Visual grounding |
| refcoco/refcocop/refcocog | 25 each | Referring expression comprehension |
| invrefcoco/invrefcocop/invrefcocog | 10 each | Inverse referring expression |
| coco_caption | 10 | Image captioning |
| textcaps_caption | 30 | Text-in-image captioning |
| coco_vqa | 15 | Visual question answering |
| ok_vqa | 8 | Knowledge-based VQA |
| aok_vqa | 12 | A-OK VQA |
| gqa | 50 | Compositional question answering |
| ocrvqa | 30 | OCR-based VQA |

Sources: [train_configs/minigptv2_finetune.yaml:1-294]()

## Training Process Workflow

The actual training process follows a specific workflow that ties together all the components:

```mermaid
sequenceDiagram
    participant User
    participant train.py
    participant Config
    participant Task
    participant Model
    participant Datasets
    participant Runner
    participant Optimizer

    User->>train.py: Execute with config path
    train.py->>Config: Load and parse config
    train.py->>train.py: Set up distributed training
    train.py->>train.py: Set up seeds and logging
    train.py->>Task: Set up task
    Task->>Datasets: build_datasets()
    Task->>Model: build_model()
    train.py->>Runner: Initialize runner
    Runner->>Optimizer: Set up optimizer and LR scheduler
    loop For each epoch
        Runner->>Runner: train_epoch()
        loop For each batch
            Runner->>Datasets: Get batch data
            Runner->>Model: Forward pass
            Runner->>Runner: Compute loss
            Runner->>Optimizer: Backward pass and update
        end
        Runner->>Runner: Evaluate if needed
        Runner->>Runner: Save checkpoint
    end
    Runner->>User: Return trained model
```

Sources: [train.py:72-100]()

## Configuration System

The training pipeline uses a comprehensive YAML-based configuration system to specify all aspects of the training process:

- **Model Configuration**: Architecture type, checkpoint paths, model-specific parameters
- **Dataset Configuration**: Dataset types, batch sizes, processors, sampling ratios
- **Training Parameters**: Learning rates, epochs, optimization settings, distributed training setup

### Example Configuration Structure

```
model:
  arch: [model architecture]
  model_type: [model type]
  [model-specific parameters]

datasets:
  [dataset_name]:
    batch_size: [batch size]
    vis_processor:
      train:
        name: [vision processor name]
        image_size: [image size]
    text_processor:
      train:
        name: [text processor name]
    sample_ratio: [sampling ratio]
  [additional datasets]

run:
  task: [task name]
  lr_sched: [learning rate scheduler]
  init_lr: [initial learning rate]
  min_lr: [minimum learning rate]
  warmup_lr: [warmup learning rate]
  weight_decay: [weight decay value]
  max_epoch: [maximum epochs]
  [additional training parameters]
```

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:1-58](), [train_configs/minigpt4_stage2_finetune.yaml:1-52](), [train_configs/minigptv2_finetune.yaml:1-294]()

## Training Script Usage

The training process is initiated using the `train.py` script with a specific configuration file:

```bash
torchrun --nproc-per-node NUM_GPU train.py --cfg-path [configuration file path]
```

The script handles:
- Parsing of configuration and arguments
- Setting up distributed training environment
- Initializing random seeds
- Loading and constructing the model
- Building datasets
- Setting up the training runner
- Launching the training process

Sources: [train.py:1-105](), [MiniGPT4_Train.md:12-18](), [MiniGPT4_Train.md:37-39]()

## Runner and Optimization

The runner is responsible for executing the training loop and handles:

- Epoch-based training iterations
- Gradient computation and optimization steps
- Learning rate scheduling
- Checkpoint saving and loading
- Evaluation when specified
- Logging and metrics tracking

The optimization process utilizes:
- Cosine learning rate scheduling with linear warmup
- Gradient checkpointing for memory efficiency (in MiniGPT-v2)
- Weight decay for regularization
- Mixed precision training (AMP) for efficiency

Sources: [train_configs/minigpt4_stage1_pretrain.yaml:29-58](), [train_configs/minigpt4_stage2_finetune.yaml:23-52](), [train_configs/minigptv2_finetune.yaml:265-294]()

## Practical Training Examples

### MiniGPT-4 Stage 1 Training

```bash
# Run on 4 GPUs for MiniGPT-4 Stage 1
torchrun --nproc-per-node 4 train.py --cfg-path train_configs/minigpt4_stage1_pretrain.yaml
```

### MiniGPT-4 Stage 2 Finetuning

```bash
# Run on 1 GPU for MiniGPT-4 Stage 2
torchrun --nproc-per-node 1 train.py --cfg-path train_configs/minigpt4_stage2_finetune.yaml
```

### MiniGPT-v2 Finetuning

```bash
# Run MiniGPT-v2 finetuning
torchrun --nproc-per-node NUM_GPU train.py --cfg-path train_configs/minigptv2_finetune.yaml
```

Sources: [MiniGPT4_Train.md:12-18](), [MiniGPT4_Train.md:37-39]()

## Key Differences Between MiniGPT-4 and MiniGPT-v2 Training

| Aspect | MiniGPT-4 | MiniGPT-v2 |
|--------|-----------|------------|
| Training Stages | Two-stage (pretrain + finetune) | Three-stage approach |
| Vision-Language Connection | Q-Former for feature alignment | Direct projection approach |
| Finetuning Data | Single-task conversation data | Multi-task data (detection, VQA, etc.) |
| Visual Capabilities | Basic visual understanding | Advanced visual grounding |
| Image Size | 224px in training | 448px in training |
| LoRA Usage | Not used in original model | Uses LoRA for efficient finetuning |
| End Symbol | "###" for Vicuna, "</s>" for Llama2 | "</s>" token |

Sources: [train_configs/minigpt4_stage2_finetune.yaml:1-52](), [train_configs/minigptv2_finetune.yaml:1-294](), [README.md:114-116]()

---

