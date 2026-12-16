<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 3 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)

</details>



## Purpose and Scope

This page documents the complete training lifecycle from configuration loading through model persistence. The training pipeline orchestrates configuration validation, environment setup, dataset preparation, model loading, trainer construction, training execution, and checkpoint management.

As a parent page, this section provides a high-level overview of the end-to-end execution flow. For detailed technical implementations, refer to the child pages covering each major stage:
- Training orchestration and execution: [Training Orchestration](#3.1)
- Model loading, device mapping, and patching: [Model Loading & Patching](#3.2)
- Dataset preprocessing, tokenization, and caching: [Dataset Preparation](#3.3)
- Trainer setup and builder design patterns: [Trainer Setup & Builders](#3.4)
- LoRA, QLoRA, and PEFT fine-tuning strategies: [PEFT & LoRA Fine-tuning](#3.5)
- Preference learning and RLHF methods: [RLHF & Preference Training](#3.6)
- Periodic merging and optimizer resets: [ReLoRA Training](#3.7)
- Vision-Language and Multimodal support: [Multimodal & Vision-Language Models](#3.8)
- Energy-Based Fine-Tuning and advanced RL: [EBFT & Advanced RL Training](#3.9)
- Diffusion Language Model workflows: [Diffusion Language Models](#3.10)

Sources: [src/axolotl/train.py:1-124](), [src/axolotl/cli/train.py:1-90]()

---

## High-Level Training Flow

The training pipeline executes coordinated phases managed by `do_train` in `src/axolotl/cli/train.py` and `train()` in [src/axolotl/train.py](). 

**Training Pipeline Phases**

```mermaid
graph TD
    subgraph "Phase 1: Configuration"
    [CLI_ENTRY] --> [LOAD_CFG]
    [LOAD_CFG] --> [NORMALIZE_CFG]
    end

    subgraph "Phase 2: Environment"
    [NORMALIZE_CFG] --> [PREP_ENV]
    [PREP_ENV] --> [INIT_DIST]
    end
    
    subgraph "Phase 3: Data"
    [INIT_DIST] --> [LOAD_DS]
    [LOAD_DS] --> [PREP_DS]
    end
    
    subgraph "Phase 4: Model"
    [PREP_DS] --> [SETUP_MODEL]
    [SETUP_MODEL] --> [PATCH_MANAGER]
    end
    
    subgraph "Phase 5: Orchestration"
    [PATCH_MANAGER] --> [SETUP_TRAINER]
    [SETUP_TRAINER] --> [REGISTER_CALLBACKS]
    end
    
    subgraph "Phase 6: Execution"
    [REGISTER_CALLBACKS] --> [EXECUTE_TRAINING]
    [EXECUTE_TRAINING] --> [SAVE_MODEL]
    end

    [CLI_ENTRY]["axolotl train config.yml"]
    [LOAD_CFG]["load_cfg()"]
    [NORMALIZE_CFG]["normalize_config()<br/>src/axolotl/utils/config/__init__.py"]
    [PREP_ENV]["prepare_optim_env()<br/>src/axolotl/utils/trainer.py"]
    [INIT_DIST]["init_distributed_state()"]
    [LOAD_DS]["load_datasets() / load_preference_datasets()"]
    [PREP_DS]["prepare_datasets()"]
    [SETUP_MODEL]["setup_model_and_tokenizer()<br/>src/axolotl/train.py"]
    [PATCH_MANAGER]["PatchManager.apply_patches()<br/>src/axolotl/loaders/patch_manager.py"]
    [SETUP_TRAINER]["setup_trainer()<br/>src/axolotl/utils/trainer.py"]
    [REGISTER_CALLBACKS]["get_callbacks()"]
    [EXECUTE_TRAINING]["execute_training()<br/>trainer.train()"]
    [SAVE_MODEL]["save_trained_model()"]
```

Sources: [src/axolotl/train.py:54-121](), [src/axolotl/utils/config/__init__.py:198-238](), [src/axolotl/utils/trainer.py:23-25](), [src/axolotl/cli/train.py:37-90]()

**Phase Responsibilities**

| Phase | Entry Function | Output | Key Operations |
|-------|---------------|--------|----------------|
| Configuration | `load_cfg()` | `DictDefault` | Parse YAML, apply CLI overrides, validate schema via `AxolotlInputConfig` |
| Environment Setup | `prepare_optim_env()` | Env Vars | Set FSDP/DeepSpeed/parallelism environment variables |
| Dataset Loading | `load_datasets()` | `TrainDatasetMeta` | Load from sources, tokenize, filter, pack, cache |
| Model Loading | `setup_model_and_tokenizer()` | `PreTrainedModel` | Load model via `ModelLoader`, apply patches, load adapters |
| Trainer Building | `setup_trainer()` | `AxolotlTrainer` | Construct trainer, configure optimizer, register callbacks |
| Training | `execute_training()` | Trained model | Execute training loop, save checkpoints, run evaluation |

Sources: [src/axolotl/train.py:54-121](), [src/axolotl/utils/config/__init__.py:198-238](), [src/axolotl/utils/trainer.py:23-25](), [src/axolotl/cli/train.py:37-90]()

---

## Configuration to Code Entities

The pipeline bridges user-facing configuration YAML files and command-line overrides into strongly typed internal structures and execution routines.

**CLI Configuration Space to Code Entity Space**

```mermaid
graph LR
    subgraph "Natural Language / CLI Space"
    [YAML_FILE]
    [CLI_OVERRIDE]
    end

    subgraph "Code Entity Space"
    [DICT_DEFAULT]
    [INPUT_CONFIG]
    [NORM_FUNC]
    end

    [YAML_FILE]["config.yml"] --> [DICT_DEFAULT]
    [CLI_OVERRIDE]["--learning_rate 2e-5"] --> [DICT_DEFAULT]
    [DICT_DEFAULT]["DictDefault<br/>(Raw Dictionary)"] --> [INPUT_CONFIG]
    [INPUT_CONFIG]["AxolotlInputConfig<br/>(src/axolotl/utils/schemas/config.py)"] --> [NORM_FUNC]
    [NORM_FUNC]["normalize_config()<br/>(src/axolotl/utils/config/__init__.py)"]
```

Sources: [src/axolotl/cli/__init__.py:1-11](), [src/axolotl/utils/config/__init__.py:198-238](), [src/axolotl/utils/schemas/config.py:188-208]()

---

## Training Pipeline Stages & Child Page Mapping

Each stage of the training pipeline delegates to specialized modules and builders. Below is an overview of the component areas, linking directly to their respective child documentation.

### 3.1 Training Orchestration
Coordinates the high-level loop (`do_train`), environment configuration, signal handling (`SIGINT` graceful saves), execution hooks, checkpoint persistence, and post-training quantization conversion.
- For details, see [Training Orchestration](#3.1).

Sources: [src/axolotl/train.py:157-216](), [src/axolotl/cli/train.py:37-90]()

### 3.2 Model Loading & Patching
Managed via `ModelLoader` and `PatchManager`, this stage handles pre/post model load monkeypatches, attention mechanism swapping (FlashAttention, xFormers, SDP), device map resolution, quantized weight loading (bitsandbytes, torchao), and PEFT adapter injection.
- For details, see [Model Loading & Patching](#3.2).

Sources: [src/axolotl/loaders/model.py:72-201](), [src/axolotl/loaders/patch_manager.py:46-160]()

### 3.3 Dataset Preparation
Processes raw data sources through tokenization, prompt formatting, length filtering (`filter_sequences_by_length()`), masking (`IGNORE_TOKEN_ID`), and batch/sample packing (`MultipackBatchSampler`) with `FileLockLoader` ensuring distributed safety.
- For details, see [Dataset Preparation](#3.3).

Sources: [src/axolotl/utils/trainer.py:101-215](), [src/axolotl/core/trainers/base.py:168-202]()

### 3.4 Trainer Setup & Builders
Constructs trainers using `TrainerBuilderBase`, `HFCausalTrainerBuilder`, and `HFRLTrainerBuilder`. Handles data collator selection, custom optimizer configuration, loss scaling (`weighted_cross_entropy()`), and callback aggregation.
- For details, see [Trainer Setup & Builders](#3.4).

Sources: [src/axolotl/core/builders/base.py:56-184](), [src/axolotl/core/trainers/base.py:101-167]()

### 3.5 PEFT & LoRA Fine-tuning
Configures Parameter-Efficient Fine-Tuning parameters (`LoraConfig`), adapter loading, LoRA optimizations (DoRA, rsLoRA, LoRA+), MixLoRA router integration, and the `merge-lora` workflow.
- For details, see [PEFT & LoRA Fine-tuning](#3.5).

Sources: [src/axolotl/loaders/adapter.py:1-60](), [src/axolotl/utils/schemas/peft.py:1-40]()

### 3.6 RLHF & Preference Training
Integrates TRL for preference optimization methods including DPO, IPO, KTO, ORPO, GRPO, and SIMPO. Configures reward modelling, vLLM acceleration for GRPO rollouts, and preference chat template strategies.
- For details, see [RLHF & Preference Training](#3.6).

Sources: [src/axolotl/train.py:126-164](), [src/axolotl/core/trainers/grpo/trainer.py:1-50]()

### 3.7 ReLoRA Training
Implements the ReLoRA training procedure via `ReLoRACallback`, managing periodic adapter merging, base weight updates, and optimizer state resets.
- For details, see [ReLoRA Training](#3.7).

Sources: [src/axolotl/monkeypatch/relora.py:1-50]()

### 3.8 Multimodal & Vision-Language Models
Handles multimodal processor loading (`load_processor()`), support for diverse VLM architectures (Image-Text-To-Text), and specialized vision-language data collators and assistant-only loss masking.
- For details, see [Multimodal & Vision-Language Models](#3.8).

Sources: [src/axolotl/train.py:75-79](), [src/axolotl/loaders/processor.py:1-40]()

### 3.9 EBFT & Advanced RL Training
Supports Energy-Based Fine-Tuning (`EBFTConfig`), asynchronous GRPO trainers (`AsyncGRPOTrainer`), NeMo Gym integration for reinforcement learning environments, and remote training APIs.
- For details, see [EBFT & Advanced RL Training](#3.9).

Sources: [src/axolotl/utils/schemas/config.py:83-195](), [src/axolotl/core/trainers/ebft/trainer.py:1-40]()

### 3.10 Diffusion Language Models
Enables diffusion-based language model training via the diffusion plugin, `diffusion_decision` dataset readers, sequence grouping, prepared caches, and dedicated diffusion examples.
- For details, see [Diffusion Language Models](#3.10).

Sources: [src/axolotl/utils/schemas/diffusion.py:1-30]()

---

## Task to Trainer Builder Mapping

Different training tasks and objectives instantiate distinct trainer builder classes to assemble the underlying `AxolotlTrainer` or TRL trainer instance.

**Training Task to Builder Mapping**

```mermaid
graph TD
    subgraph "Task Space"
    [SFT_TASK]
    [RL_TASK]
    [EBFT_TASK]
    end

    subgraph "Builder Entity Space"
    [CAUSAL_BUILDER]
    [RL_BUILDER]
    [TRAINER_INSTANCE]
    end

    [SFT_TASK]["Supervised Fine-Tuning (SFT)"] --> [CAUSAL_BUILDER]
    [RL_TASK]["Preference Learning (DPO/GRPO)"] --> [RL_BUILDER]
    [EBFT_TASK]["Energy-Based FT (EBFT)"] --> [RL_BUILDER]
    
    [CAUSAL_BUILDER]["HFCausalTrainerBuilder<br/>(src/axolotl/core/builders/causal.py)"] --> [TRAINER_INSTANCE]
    [RL_BUILDER]["HFRLTrainerBuilder<br/>(src/axolotl/core/builders/rl.py)"] --> [TRAINER_INSTANCE]
    [TRAINER_INSTANCE]["AxolotlTrainer<br/>(src/axolotl/core/trainers/base.py)"]
```

Sources: [src/axolotl/core/builders/base.py:56-112](), [src/axolotl/train.py:46-48]()

---

