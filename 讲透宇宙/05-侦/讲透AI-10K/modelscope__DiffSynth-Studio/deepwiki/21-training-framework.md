<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 21 Training Framework · fetched 2026-11-19 -->

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/diffusion/parsers.py](diffsynth/diffusion/parsers.py)
- [diffsynth/diffusion/training_module.py](diffsynth/diffusion/training_module.py)
- [examples/ace_step/model_training/train.py](examples/ace_step/model_training/train.py)
- [examples/anima/model_training/train.py](examples/anima/model_training/train.py)
- [examples/ernie_image/model_training/train.py](examples/ernie_image/model_training/train.py)
- [examples/flux2/model_training/train.py](examples/flux2/model_training/train.py)
- [examples/hidream_o1_image/model_training/train.py](examples/hidream_o1_image/model_training/train.py)
- [examples/joyai_image/model_training/train.py](examples/joyai_image/model_training/train.py)
- [examples/ltx2/model_training/train.py](examples/ltx2/model_training/train.py)
- [examples/mova/model_training/train.py](examples/mova/model_training/train.py)

</details>



The Training Framework provides a unified infrastructure for fine-tuning diffusion models across all supported pipelines, including Qwen-Image, FLUX, Z-Image, LTX-2, WAN Video, MOVA, ACE-Step, ERNIE-Image, JoyAI-Image, HiDream-O1, Anima, and Krea-2. It abstracts common training operations into reusable components through the `DiffusionTrainingModule` base class while allowing model-specific customization through inheritance. The framework supports multiple training paradigms: full parameter fine-tuning, LoRA adaptation, differential LoRA, and specialized tasks like direct distillation.

**Sub-pages**:
- [Training Infrastructure](#21.1) — Document training module architecture: `DiffusionTrainingModule` base class, model wrapping, Accelerate integration, and distributed training.
- [Training Modes](#21.2) — Cover full parameter training, LoRA training, differential LoRA, split training, FP8 training, and DeepSpeed ZeRO-3.
- [LoRA System](#21.3) — Detail LoRA implementation: loading (hotload vs fuse), `GeneralLoRALoader`, state dict conversion, and `positive_only_lora` in CFG.
- [Dataset System](#21.4) — Document `UnifiedDataset`: metadata CSV structure, data operators (`LoadImage`, `ImageCropAndResize`), key parsing, and data preparation.
- [Loss Functions and Tasks](#21.5) — Cover task-based training: `FlowMatchSFTLoss`, `DirectDistillLoss`, `task_to_loss` mapping, and data processing modes.

## Architecture Overview

The training framework follows a hierarchical design where model-specific training modules (e.g., `LTX2TrainingModule`, `AceStepTrainingModule`, `Flux2ImageTrainingModule`) inherit from `DiffusionTrainingModule` [diffsynth/diffusion/training_module.py:72](). These modules encapsulate a pipeline and manage the transition from inference-oriented components to trainable parameters.

**Training Framework Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        TrainScript["Training Script<br/>train.py"]
        CLIArgs["argparse.ArgumentParser<br/>ltx2_parser() / ace_step_parser()"]
        ShellScript["Shell Scripts<br/>*.sh"]
    end
    
    subgraph "Model-Specific Training Modules"
        LTX2Training["LTX2TrainingModule<br/>examples/ltx2/model_training/train.py"]
        AceStepTraining["AceStepTrainingModule<br/>examples/ace_step/model_training/train.py"]
        Flux2Training["Flux2ImageTrainingModule<br/>examples/flux2/model_training/train.py"]
    end
    
    subgraph "Base Training Infrastructure"
        DiffusionModule["DiffusionTrainingModule<br/>diffsynth/diffusion/training_module.py"]
        ModelLogger["ModelLogger<br/>diffsynth/diffusion/logger.py"]
        Runner["launch_training_task<br/>diffsynth/diffusion/runner.py"]
    end
    
    subgraph "Pipeline Integration"
        LTX2Pipe["LTX2AudioVideoPipeline<br/>units[]<br/>unit_runner"]
        AceStepPipe["AceStepPipeline"]
    end
    
    subgraph "Dataset Layer"
        UnifiedDataset["UnifiedDataset<br/>diffsynth/core/data/datasets.py"]
    end
    
    subgraph "External Dependencies"
        Accelerate["HF Accelerate<br/>distributed training"]
        PEFT["PEFT Library<br/>inject_adapter_in_model"]
    end
    
    ShellScript --> TrainScript
    TrainScript --> CLIArgs
    CLIArgs --> LTX2Training
    CLIArgs --> AceStepTraining
    
    LTX2Training --"inherits"--> DiffusionModule
    AceStepTraining --"inherits"--> DiffusionModule
    
    LTX2Training --> LTX2Pipe
    LTX2Training --> UnifiedDataset
    
    DiffusionModule --> PEFT
    Runner --> Accelerate
    Runner --> ModelLogger
```

**Sources**: [diffsynth/diffusion/training_module.py:72-150](), [examples/ltx2/model_training/train.py:9-104](), [examples/ace_step/model_training/train.py:13-89](), [examples/flux2/model_training/train.py:8-87]()

## Training Execution Workflow

Training execution follows a consistent workflow: initialization via `argparse` using standardized parsers [diffsynth/diffusion/parsers.py:84-90](), model preparation via the `TrainingModule`, and the main loop managed by `accelerate`.

**Training Execution Flow**

```mermaid
graph TB
    Start["Shell script invokes<br/>accelerate launch train.py"]
    
    subgraph "Phase 1: Initialization"
        ParseArgs["parser.parse_args()<br/>--model_id_with_origin_paths<br/>--trainable_models"]
        CreateAccel["accelerate.Accelerator()<br/>gradient_accumulation_steps"]
        CreateDataset["UnifiedDataset()<br/>metadata_path<br/>data_operators"]
    end
    
    subgraph "Phase 2: Model Configuration"
        InitModule["TrainingModule.__init__()"]
        ParseConfigs["parse_model_configs()<br/>ModelConfig objects"]
        LoadPipeline["Pipeline.from_pretrained()<br/>model_configs"]
        SplitUnits["split_pipeline_units()<br/>Optimizes training units"]
        SwitchMode["switch_pipe_to_training_mode()<br/>add_lora_to_model()"]
    end
    
    subgraph "Phase 3: Training Loop"
        Prepare["accelerator.prepare()<br/>model, optimizer, dataloader"]
        Forward["TrainingModule.forward(batch)<br/>→ pipeline.unit_runner<br/>→ task_to_loss[task]()"]
        Backward["accelerator.backward(loss)"]
        OptimStep["optimizer.step()"]
    end
    
    subgraph "Phase 4: Checkpoint Export"
        ExtractTrainable["export_trainable_state_dict()<br/>remove_prefix_in_ckpt"]
        Save["accelerator.save()<br/>*.safetensors"]
    end
    
    Start --> ParseArgs
    ParseArgs --> CreateAccel
    CreateAccel --> CreateDataset
    CreateDataset --> InitModule
    
    InitModule --> ParseConfigs
    ParseConfigs --> LoadPipeline
    LoadPipeline --> SplitUnits
    SplitUnits --> SwitchMode
    
    SwitchMode --> Prepare
    Prepare --> Forward
    Forward --> Backward
    Backward --> OptimStep
    OptimStep --> ExtractTrainable
    ExtractTrainable --> Save
```

**Sources**: [examples/ltx2/model_training/train.py:119-150](), [examples/ace_step/model_training/train.py:104-137](), [diffsynth/diffusion/training_module.py:72-131](), [diffsynth/diffusion/parsers.py:25-42]()

## Key Components

### DiffusionTrainingModule
The core base class [diffsynth/diffusion/training_module.py:72-150]() provides utilities for:
- **Model Loading**: `parse_model_configs` handles multi-model loading with FP8 and offloading support [diffsynth/diffusion/training_module.py:152-167]().
- **LoRA Integration**: `add_lora_to_model` uses the PEFT library to inject adapters into target modules like `q,k,v,o` [diffsynth/diffusion/training_module.py:94-106]().
- **Gradient Checkpointing**: Automatically enabled in training modules to prevent OOM [examples/ltx2/model_training/train.py:28-30]().
- **Data Handling**: `transfer_data_to_device` for recursive movement of tensors to the pipeline device [diffsynth/diffusion/training_module.py:132-150]().

### Task-Based Loss System
Training modules map high-level tasks to specific loss computations. This allows the same script to handle standard fine-tuning and distillation.

| Task | Loss Function | Description |
| :--- | :--- | :--- |
| `sft` | `FlowMatchSFTLoss` | Standard Supervised Fine-Tuning using Flow Matching [examples/flux2/model_training/train.py:54-55](). |
| `direct_distill` | `DirectDistillLoss` | Direct distillation from a teacher model [examples/flux2/model_training/train.py:56-57](). |
| `data_process` | N/A | Pre-computes and caches latents/embeddings to speed up subsequent training [examples/ltx2/model_training/train.py:58](). |

**Sources**: [examples/ltx2/model_training/train.py:57-61](), [examples/ace_step/model_training/train.py:55-59](), [examples/flux2/model_training/train.py:51-58](), [examples/hidream_o1_image/model_training/train.py:53-57]()

## Training Configuration Parameters

Training scripts utilize standardized `argparse` configurations [diffsynth/diffusion/parsers.py:1-87]():

- **Dataset**: `--dataset_base_path`, `--dataset_metadata_path`, `--data_file_keys` [diffsynth/diffusion/parsers.py:4-10]().
- **Model**: `--model_id_with_origin_paths` for loading multiple components and `--fp8_models` for precision control [diffsynth/diffusion/parsers.py:25-32]().
- **Trainable Targets**: `--trainable_models` (e.g., "dit", "vae") and `--remove_prefix_in_ckpt` for clean state dict export [diffsynth/diffusion/parsers.py:34-48]().
- **LoRA Config**: `--lora_base_model`, `--lora_target_modules`, and `--lora_rank` [diffsynth/diffusion/parsers.py:50-57]().
- **VRAM/Speed**: `--use_gradient_checkpointing`, `--use_gradient_checkpointing_offload`, and `--enable_model_cpu_offload` [diffsynth/diffusion/parsers.py:59-74]().

For details on infrastructure and Accelerate integration, see [Training Infrastructure](#21.1). For dataset preparation, see [Dataset System](#21.4).

**Sources**: [diffsynth/diffusion/parsers.py:1-87](), [examples/ltx2/model_training/train.py:106-113](), [examples/ace_step/model_training/train.py:91-98]()

---

