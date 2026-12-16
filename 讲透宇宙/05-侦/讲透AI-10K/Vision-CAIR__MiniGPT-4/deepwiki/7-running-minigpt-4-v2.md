<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 7 Running MiniGPT-4/v2 · fetched 2026-11-19 -->

# Running MiniGPT-4/v2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniGPT4_Train.md](MiniGPT4_Train.md)
- [README.md](README.md)
- [minigpt4/datasets/data_utils.py](minigpt4/datasets/data_utils.py)
- [minigpt4/runners/runner_base.py](minigpt4/runners/runner_base.py)
- [minigpt4/tasks/base_task.py](minigpt4/tasks/base_task.py)

</details>



This page provides practical guidance on running MiniGPT-4 and MiniGPT-v2 models for inference, training, and evaluation. For installation and setup instructions, see [Installation and Setup](#1.1). For detailed information about model architecture, see [Model Architecture](#2).

## Prerequisites

Before running MiniGPT-4/v2, ensure you have:

1. Completed the installation process from the repository
2. Downloaded appropriate LLM weights (Llama 2 Chat 7B, Vicuna V0 13B, or Vicuna V0 7B)
3. Downloaded the pretrained model checkpoints

## Running Inference with Pretrained Checkpoints

MiniGPT-4/v2 provides interactive demo interfaces for easy model inference using pretrained checkpoints. 

### Setting Up Model Checkpoints

1. Download the appropriate checkpoint for your desired model:

| Model | Checkpoint Link |
|-------|----------------|
| MiniGPT-v2 (Stage 2) | [Download](https://drive.google.com/file/d/1Vi_E7ZtZXRAQcyz4f8E6LtLh2UXABCmu/view?usp=sharing) |
| MiniGPT-v2 (Stage 3) | [Download](https://drive.google.com/file/d/1HkoUUrjzFGn33cSiUkI-KcT-zysCynAz/view?usp=sharing) |
| MiniGPT-v2 (Demo) | [Download](https://drive.google.com/file/d/1aVbfW7nkCSYx99_vCRyP1sOlQiWVSnAl/view?usp=sharing) |
| MiniGPT-4 (Vicuna 13B) | [Download](https://drive.google.com/file/d/1a4zLvaiDBr-36pasffmgpvH5P7CKmpze/view?usp=share_link) |
| MiniGPT-4 (Vicuna 7B) | [Download](https://drive.google.com/file/d/1RY9jV0dyqLX-o38LrumkKRh6Jtaop58R/view?usp=sharing) |
| MiniGPT-4 (LLaMA-2 7B) | [Download](https://drive.google.com/file/d/11nAPjEok8eAGGEG1N2vXo3kBLCg0WgUk/view?usp=sharing) |

2. Configure the model checkpoint path in the appropriate evaluation config file:
   - For MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:8]()
   - For MiniGPT-4 (Vicuna): [eval_configs/minigpt4_eval.yaml:8]()
   - For MiniGPT-4 (LLama2): [eval_configs/minigpt4_llama2_eval.yaml:8]()

### Launching Demo Interface

To start the interactive demo interface:

#### For MiniGPT-v2:
```bash
python demo_v2.py --cfg-path eval_configs/minigptv2_eval.yaml --gpu-id 0
```

#### For MiniGPT-4 (Vicuna version):
```bash
python demo.py --cfg-path eval_configs/minigpt4_eval.yaml --gpu-id 0
```

#### For MiniGPT-4 (Llama2 version):
```bash
python demo.py --cfg-path eval_configs/minigpt4_llama2_eval.yaml --gpu-id 0
```

### Memory Optimization

By default, the models load in 8-bit precision to save GPU memory:
- 13B LLM requires approximately 23GB GPU memory
- 7B LLM requires approximately 11.5GB GPU memory

For more powerful GPUs, you can run the model in 16-bit by setting `low_resource` to `False` in the relevant config file:
- MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:6]()
- MiniGPT-4 (Llama2): [eval_configs/minigpt4_llama2_eval.yaml:6]()
- MiniGPT-4 (Vicuna): [eval_configs/minigpt4_eval.yaml:6]()

Sources: [README.md:135-161]()

## Inference Processing Flow

The following diagram illustrates the inference flow when running the demo:

```mermaid
flowchart TD
    subgraph Input["Input Processing"]
        UserInput["User Input (Text)"]
        ImageUpload["Image Upload"]
        ImgProcess["Image Processing
        - Resize
        - Normalize"]
    end
    
    subgraph Model["Model Pipeline"]
        VisionEncoder["Vision Encoder
        (EVA-ViT)"]
        VisualFeatures["Visual Features"]
        Projection["Visual-Language Projection
        (Q-Former or Direct)"]
        LLM["Large Language Model
        (Vicuna/Llama2)"]
    end
    
    subgraph Output["Response Generation"]
        TextGen["Text Generation"]
        Visualization["Visual Grounding
        (MiniGPT-v2 only)"]
        Response["Final Response"]
    end
    
    UserInput --> LLM
    ImageUpload --> ImgProcess
    ImgProcess --> VisionEncoder
    VisionEncoder --> VisualFeatures
    VisualFeatures --> Projection
    Projection --> LLM
    LLM --> TextGen
    TextGen --> Response
    TextGen --> Visualization
    Visualization --> Response
```

Sources: [README.md:50-67]()

## Demo Architecture

The demo interface architecture shows how the different components interact:

```mermaid
flowchart TD
    subgraph UI["User Interface"]
        GradioInterface["Gradio Web Interface"]
        ImageUploader["Image Uploader"]
        ChatHistory["Chat History"]
    end
    
    subgraph Backend["Backend Processing"]
        ModelLoader["Model Loader
        - load_checkpoint()"]
        ChatProcessor["Chat Processor
        - ask()
        - answer()"]
        VisualProcessor["Visual Processor
        - encode_img()
        - visualize_bbox()"]
    end
    
    subgraph ModelComponents["Model Components"]
        ConfigManager["Config Manager
        (YAML files)"]
        ModelInstance["MiniGPT-4/v2 Model
        - generate()
        - prompt_wrap()"]
        Conversation["Conversation Manager
        - append_message()
        - get_prompt()"]
    end
    
    GradioInterface <--> ImageUploader
    GradioInterface <--> ChatHistory
    ImageUploader --> VisualProcessor
    ChatHistory <--> Conversation
    VisualProcessor --> ModelInstance
    ChatProcessor <--> ModelInstance
    ModelLoader --> ModelInstance
    ConfigManager --> ModelLoader
    Conversation --> ChatProcessor
```

Sources: [README.md:135-146]()

## Training MiniGPT-4/v2

MiniGPT-4 and MiniGPT-v2 require multi-stage training processes to achieve optimal performance.

### Training Stages for MiniGPT-4

MiniGPT-4 training involves two stages:

1. **Pretraining Stage (Stage 1)**: Aligns visual features with language models using large datasets (LAION and CC-SBU)
2. **Finetuning Stage (Stage 2)**: Further aligns the model using high-quality conversation data

#### Running Stage 1 Training

```bash
torchrun --nproc-per-node NUM_GPU train.py --cfg-path train_configs/minigpt4_stage1_pretrain.yaml
```

#### Running Stage 2 Training

```bash
torchrun --nproc-per-node NUM_GPU train.py --cfg-path train_configs/minigpt4_stage2_finetune.yaml
```

Before running Stage 2, make sure to update the checkpoint path in the configuration file to point to the Stage 1 checkpoint.

Sources: [MiniGPT4_Train.md:1-41]()

### Training Pipeline Architecture

The following diagram illustrates the training workflow:

```mermaid
flowchart TD
    subgraph Config["Configuration Setup"]
        TrainCfg["Training Config YAML"]
        ModelCfg["Model Config"]
        DatasetCfg["Dataset Config"]
    end
    
    subgraph Execution["Execution Flow"]
        TrainScript["train.py"]
        RunnerBase["RunnerBase Class
        - train()
        - train_epoch()
        - eval_epoch()"]
        Task["BaseTask
        - train_step()
        - valid_step()"]
    end
    
    subgraph Components["System Components"]
        Model["MiniGPT-4/v2 Model"]
        Optimizer["Optimizer"]
        LrScheduler["Learning Rate Scheduler"]
        DataLoader["Data Loaders"]
        Checkpoint["Checkpoint Management"]
    end
    
    TrainCfg --> TrainScript
    ModelCfg --> Model
    DatasetCfg --> DataLoader
    
    TrainScript --> RunnerBase
    RunnerBase --> Task
    Task --> Model
    
    RunnerBase --> Optimizer
    RunnerBase --> LrScheduler
    RunnerBase --> DataLoader
    RunnerBase --> Checkpoint
```

Sources: [minigpt4/runners/runner_base.py:37-48](), [minigpt4/tasks/base_task.py:19-36]()

### Important Training Parameters

Key training parameters for MiniGPT-4/v2 include:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `max_epoch` | Maximum number of training epochs | train_configs/*.yaml |
| `init_lr` | Initial learning rate | train_configs/*.yaml |
| `min_lr` | Minimum learning rate | train_configs/*.yaml |
| `weight_decay` | Weight decay parameter | train_configs/*.yaml |
| `batch_size` | Training batch size | train_configs/*.yaml |
| `accum_grad_iters` | Gradient accumulation steps | train_configs/*.yaml |

Sources: [minigpt4/runners/runner_base.py:276-299]()

## Evaluation

Evaluation of MiniGPT-4/v2 can be performed on various datasets to assess model performance.

### Running Evaluation

For MiniGPT-v2 evaluation:
```bash
# Refer to eval_scripts/EVAL_README.md for specific evaluation commands
```

The evaluation process is handled by the `eval_epoch` method in the `RunnerBase` class, which:
1. Loads the model checkpoint
2. Initializes evaluation datasets
3. Executes the evaluation loop
4. Calculates evaluation metrics

Sources: [minigpt4/runners/runner_base.py:449-482](), [README.md:171-173]()

### Evaluation Data Flow

```mermaid
flowchart TD
    subgraph Input["Evaluation Input"]
        EvalConfig["Evaluation Config"]
        ModelCheckpoint["Model Checkpoint"]
        EvalDatasets["Evaluation Datasets
        - VQA
        - RefCOCO
        - Others"]
    end
    
    subgraph Process["Evaluation Process"]
        ModelLoad["Load Model"]
        DataLoad["Load Evaluation Data"]
        Evaluate["Run Evaluation
        - eval_epoch()
        - task.evaluation()"]
    end
    
    subgraph Output["Evaluation Output"]
        Metrics["Compute Metrics"]
        Results["Save Results
        - JSON format"]
    end
    
    EvalConfig --> ModelLoad
    EvalConfig --> DataLoad
    ModelCheckpoint --> ModelLoad
    EvalDatasets --> DataLoad
    
    ModelLoad --> Evaluate
    DataLoad --> Evaluate
    Evaluate --> Metrics
    Metrics --> Results
```

Sources: [minigpt4/runners/runner_base.py:422-432]()

## Dataset Processing Pipeline

MiniGPT-4/v2 relies on a flexible dataset management system to handle different data sources:

```mermaid
flowchart TD
    subgraph Config["Dataset Configuration"]
        DatasetYAML["Dataset YAML Configs"]
        EnvVars["Environment Variables"]
    end
    
    subgraph Registry["Registry System"]
        BuilderRegistry["Dataset Builder Registry"]
        DatasetDict["Dataset Dictionary"]
    end
    
    subgraph Processing["Data Processing"]
        DataBuilder["Dataset Builder
        - build_datasets()"]
        Processors["Data Processors
        - vis_processor
        - text_processor"]
        Samplers["Data Samplers"]
        DataLoader["DataLoader Creation"]
    end
    
    DatasetYAML --> BuilderRegistry
    EnvVars --> DatasetYAML
    BuilderRegistry --> DataBuilder
    DataBuilder --> Processors
    DataBuilder --> DatasetDict
    DatasetDict --> DataLoader
    Samplers --> DataLoader
```

Sources: [minigpt4/datasets/data_utils.py:33-198]()

## Common Issues and Solutions

When running MiniGPT-4/v2, you might encounter these common issues:

1. **GPU Memory Issues**: 
   - Solution: Set `low_resource` to `True` in config files to use 8-bit quantization
   - For MiniGPT-v2: [eval_configs/minigptv2_eval.yaml:6]()
   - For MiniGPT-4: [eval_configs/minigpt4_eval.yaml:6]() or [eval_configs/minigpt4_llama2_eval.yaml:6]()

2. **Checkpoint Loading Failures**:
   - Solution: Ensure the checkpoint path is correctly specified in the evaluation config file
   - Check that the model architecture in the config matches the checkpoint

3. **Training Dataset Access Issues**:
   - Solution: Verify environment variables for dataset paths are correctly set
   - Refer to dataset preparation instructions in the repository

Sources: [README.md:152-160]()

## Conclusion

This guide covered how to run inference, training, and evaluation with MiniGPT-4/v2. For more detailed information about specific components, refer to the following wiki pages:

- [Model Architecture](#2) for details on model structure
- [Training Pipeline](#3) for in-depth information on training
- [Evaluation System](#5) for comprehensive evaluation details
- [Demo and Interactive Interface](#6) for more on the user interface

---

