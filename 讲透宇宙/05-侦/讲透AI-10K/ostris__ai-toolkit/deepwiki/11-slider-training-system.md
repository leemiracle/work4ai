<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 11 Slider Training System · fetched 2026-11-19 -->

# Slider Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/VAE_test1.jpg](assets/VAE_test1.jpg)
- [config/examples/extract.example.yml](config/examples/extract.example.yml)
- [config/examples/train_slider.example.yml](config/examples/train_slider.example.yml)
- [jobs/process/TrainSliderProcess.py](jobs/process/TrainSliderProcess.py)
- [output/.gitkeep](output/.gitkeep)
- [toolkit/prompt_utils.py](toolkit/prompt_utils.py)
- [toolkit/train_tools.py](toolkit/train_tools.py)

</details>



This document describes the slider training methodology for creating bidirectional concept control LoRAs. Slider training enables a single LoRA to both enhance and erase concepts based on its multiplier value — positive weights strengthen a concept while negative weights suppress it.

Three process implementations exist:

| Process Class | File | Input Type | Config Class |
|---|---|---|---|
| `TrainSliderProcess` | [jobs/process/TrainSliderProcess.py:39-41]() | Text prompts (optionally + images) | `SliderConfig` |
| `ImageReferenceSliderTrainerProcess` | [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:34-39]() | Paired images only | `ReferenceSliderConfig` |
| `UltimateSliderTrainerProcess` | [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:52-57]() | Paired images + text prompts | `UltimateSliderConfig` |

For general training configuration and job execution, see page [3. Job Execution Framework](). For standard diffusion training without slider methodology, see page [3.3. SDTrainer Implementation](). For LoRA network architecture details, see page [9. LoRA and Low-Rank Networks]().

---

## Core Slider Training Concepts

Slider training operates on the principle of **differential offset loss**, where the model learns to adjust representations of concepts in opposite directions. Unlike standard diffusion training which teaches the model to predict noise, slider training teaches the model to shift concept representations along a positive-negative axis.

### Bidirectional Control Mechanism

The slider methodology creates four distinct training scenarios for each concept pair, enabling true bidirectional control:

1. **ERASE_NEGATIVE** with positive multiplier: Suppress negative concept, enhance positive
2. **ENHANCE_NEGATIVE** with positive multiplier: Suppress positive concept, enhance negative  
3. **ERASE_NEGATIVE** with negative multiplier: Inverse of scenario 1
4. **ENHANCE_NEGATIVE** with negative multiplier: Inverse of scenario 2

This creates a LoRA that can be applied with varying multiplier values (e.g., -3.0 to +3.0) to smoothly adjust concept representation in both directions.

**Action Types**

The system defines two fundamental action types in [toolkit/prompt_utils.py:18-21]():

| Action Type | Numeric Value | Effect |
|------------|---------------|---------|
| `ERASE_NEGATIVE` | 0 | Removes/suppresses the negative concept |
| `ENHANCE_NEGATIVE` | 1 | Amplifies/strengthens the negative concept |

For details on the conceptual framework, see [Slider Training Concepts](#11.1).

Sources: [toolkit/prompt_utils.py:18-21](), [jobs/process/TrainSliderProcess.py:20-23]()

---

## Slider Training Architecture

**Slider System — Process, Config, and Data Class Relationships**

```mermaid
graph TB
    subgraph "Process_Entities"
        TSP["TrainSliderProcess"]
        IRSP["ImageReferenceSliderTrainerProcess"]
        USP["UltimateSliderTrainerProcess"]
    end

    subgraph "Configuration_Entities"
        SC["SliderConfig"]
        RSC["ReferenceSliderConfig"]
        USC["UltimateSliderConfig"]
        STC["SliderTargetConfig"]
        RDC["ReferenceDatasetConfig"]
        AC["AnchorConfig"]
    end

    subgraph "Utility_Entities"
        PEC["PromptEmbedsCache"]
        EPP["EncodedPromptPair"]
        EA["EncodedAnchor"]
        PE["PromptEmbeds"]
        ATS["ACTION_TYPES_SLIDER"]
        EPTC["encode_prompts_to_cache()"]
        BPPBFC["build_prompt_pair_batch_from_cache()"]
    end

    subgraph "Data_Entities"
        PID["PairedImageDataset"]
    end

    TSP --> SC
    IRSP --> RSC
    USP --> USC
    USC --> SC

    SC --> STC
    SC --> AC
    RSC --> RDC
    USC --> RDC

    TSP --> PEC
    TSP --> EPP
    USP --> PEC
    USP --> EPP

    EPTC --> PEC
    BPPBFC --> EPP
    EPP --> PE
    EA --> PE
    EPP --> ATS

    IRSP --> PID
    USP --> PID
```

Sources: [jobs/process/TrainSliderProcess.py:39-80](), [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:27-46](), [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:42-73](), [toolkit/prompt_utils.py:18-23]()

---

**Prompt-Based Slider Training Loop (TrainSliderProcess)**

```mermaid
graph TD
    subgraph "Configuration_Space"
        SLIDER_CONFIG["SliderConfig"]
        TARGETS["targets: List[SliderTargetConfig]"]
        ANCHORS["anchors: List[AnchorConfig]"]
        PROMPT_FILE["prompt_file: Optional[str]"]
        BATCH_FULL["batch_full_slide: bool"]

        SLIDER_CONFIG --> TARGETS
        SLIDER_CONFIG --> ANCHORS
        SLIDER_CONFIG --> PROMPT_FILE
        SLIDER_CONFIG --> BATCH_FULL
    end

    subgraph "Process_Space"
        TRAIN_SLIDER["TrainSliderProcess"]
        HOOK_BEFORE["hook_before_train_loop()"]
        HOOK_TRAIN["hook_train_loop()"]

        TRAIN_SLIDER --> HOOK_BEFORE
        TRAIN_SLIDER --> HOOK_TRAIN
    end

    subgraph "Encoding_Space"
        CACHE["PromptEmbedsCache"]
        ENCODE_FUNC["encode_prompts_to_cache()"]
        BUILD_PAIRS["build_prompt_pair_batch_from_cache()"]
        PROMPT_PAIRS["List[EncodedPromptPair]"]

        ENCODE_FUNC --> CACHE
        BUILD_PAIRS --> PROMPT_PAIRS
        CACHE --> BUILD_PAIRS
    end

    subgraph "Training_Loop_Space"
        GET_LATENTS["Calculate Reference Latents"]
        COMPUTE_OFFSET["Compute Differential Offset"]
        APPLY_NETWORK["Forward Pass with LoRA"]
        CALC_LOSS["MSE Loss + SNR Weighting"]

        GET_LATENTS --> COMPUTE_OFFSET
        COMPUTE_OFFSET --> APPLY_NETWORK
        APPLY_NETWORK --> CALC_LOSS
    end

    SLIDER_CONFIG --> TRAIN_SLIDER
    HOOK_BEFORE --> ENCODE_FUNC
    PROMPT_PAIRS --> HOOK_TRAIN
    HOOK_TRAIN --> GET_LATENTS
```

The slider training system consists of four logical layers: Configuration defines targets and prompts, the Process layer orchestrates training via `TrainSliderProcess`, the Encoding layer caches all prompt combinations, and the Training Loop computes differential offsets for concept adjustment. For loop details, see [Slider Training Loop](#11.4).

Sources: [jobs/process/TrainSliderProcess.py:39-80](), [toolkit/prompt_utils.py:408-419]()

---

## Prompt Data Structures

### PromptEmbeds

The `PromptEmbeds` class encapsulates text embeddings from the text encoder with support for multiple architectures.

**Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `text_embeds` | `torch.Tensor` or `List[torch.Tensor]` | Main text embeddings from encoder(s) |
| `pooled_embeds` | `Optional[torch.Tensor]` | Pooled embeddings (SDXL, SD3, etc.) |
| `attention_mask` | `Optional[torch.Tensor]` | Attention mask for variable-length sequences |

**Key Methods:**

- `to(*args, **kwargs)`: Move embeddings to device/dtype [toolkit/prompt_utils.py:40-52]()
- `detach()`: Detach from computation graph [toolkit/prompt_utils.py:54-67]()
- `clone()`: Deep copy embeddings [toolkit/prompt_utils.py:69-87]()
- `expand_to_batch(batch_size)`: Replicate to batch size [toolkit/prompt_utils.py:89-117]()
- `save(path)` / `load(path)`: Persist to safetensors [toolkit/prompt_utils.py:119-177]()

Sources: [toolkit/prompt_utils.py:23-177]()

### EncodedPromptPair

The `EncodedPromptPair` class contains all prompt embedding variations needed for a single slider training step. Each pair represents one complete slider concept with its positive, negative, neutral, and target class encodings. For caching details, see [Prompt Encoding and Caching](#11.3).

**Core Fields:**

```mermaid
graph LR
    EPP["EncodedPromptPair"]
    
    EPP --> TC["target_class"]
    EPP --> TCN["target_class_with_neutral"]
    EPP --> PT["positive_target"]
    EPP --> PTN["positive_target_with_neutral"]
    EPP --> NT["negative_target"]
    EPP --> NTN["negative_target_with_neutral"]
    EPP --> NEU["neutral"]
    EPP --> EMPTY["empty_prompt"]
    EPP --> BOTH["both_targets"]
    
    EPP --> ACTION["action_list: List[int]"]
    EPP --> MULT["multiplier_list: List[float]"]
    EPP --> WEIGHT["weight: float"]
```

Sources: [toolkit/prompt_utils.py:180-244]()

---

## Slider Configuration

Three config classes cover the three process types. All are defined in `toolkit/config_modules.py`. For field documentation, see [Slider Configuration](#11.2).

### SliderConfig

Used by `TrainSliderProcess`. Instantiated in [jobs/process/TrainSliderProcess.py:47]() as:

```python
self.slider_config = SliderConfig(**self.get_conf('slider', {}))
```

### ReferenceSliderConfig

Used by `ImageReferenceSliderTrainerProcess`. Defined in [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:27-32]():

```python
class ReferenceSliderConfig:
    def __init__(self, **kwargs):
        self.additional_losses: List[str] = kwargs.get('additional_losses', [])
        self.weight_jitter: float = kwargs.get('weight_jitter', 0.0)
        self.datasets: List[ReferenceDatasetConfig] = [...]
```

`weight_jitter` randomly perturbs the network weight applied during training to improve robustness [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:96-105]().

### UltimateSliderConfig

Used by `UltimateSliderTrainerProcess`. Extends `SliderConfig` [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:42-50]():

| Field | Type | Default | Description |
|---|---|---|---|
| `additional_losses` | `List[str]` | `[]` | Extra loss terms |
| `weight_jitter` | `float` | `0.0` | Random perturbation on network weight |
| `img_loss_weight` | `float` | `1.0` | Weight on reference image loss component |
| `cfg_loss_weight` | `float` | `1.0` | Weight on CFG-based prompt pair loss |
| `datasets` | `List[ReferenceDatasetConfig]` | `[]` | Paired image datasets |

Sources: [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:42-50]()

---

## Prompt Encoding and Caching

### Encoding Pipeline

```mermaid
flowchart TD
    START["hook_before_train_loop()"]
    
    LOAD_FILE{"prompt_file exists?"}
    READ_PROMPTS["Read prompts from file<br/>Clean empty lines"]
    SHUFFLE["Shuffle & trim to steps"]
    
    BUILD_CACHE["Build prompts_to_cache list"]
    
    subgraph "Combinations"
        GEN_COMBOS["Generate 9 prompt combinations"]
    end
    
    DEDUP["Remove duplicates"]
    
    ENCODE["encode_prompts_to_cache()"]
    CHECK_CACHE{"prompt_tensors file exists?"}
    LOAD_CACHE["Load from safetensors"]
    ENCODE_FRESH["Encode with sd.encode_prompt()"]
    SAVE_CACHE["Save to safetensors"]
    
    BUILD_PAIRS["build_prompt_pair_batch_from_cache()"]
    
    START --> LOAD_FILE
    LOAD_FILE -->|Yes| READ_PROMPTS
    LOAD_FILE -->|No| BUILD_CACHE
    READ_PROMPTS --> SHUFFLE
    SHUFFLE --> BUILD_CACHE
    BUILD_CACHE --> GEN_COMBOS
    GEN_COMBOS --> DEDUP
    DEDUP --> ENCODE
    
    ENCODE --> CHECK_CACHE
    CHECK_CACHE -->|Yes| LOAD_CACHE
    CHECK_CACHE -->|No| ENCODE_FRESH
    LOAD_CACHE --> BUILD_PAIRS
    ENCODE_FRESH --> SAVE_CACHE
    SAVE_CACHE --> BUILD_PAIRS
```

The encoding pipeline executes once before training begins in `hook_before_train_loop()` [jobs/process/TrainSliderProcess.py:84](). It generates all prompt combinations, caches embeddings (optionally to disk), and builds `EncodedPromptPair` objects for the training loop. For details, see [Prompt Encoding and Caching](#11.3).

Sources: [jobs/process/TrainSliderProcess.py:84-142](), [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:109-171]()

---

## Memory Optimization Strategies

### flush() and Garbage Collection

The system provides a `flush()` utility to clear CUDA caches and trigger garbage collection during memory-intensive encoding and training steps [jobs/process/TrainSliderProcess.py:29-32](). For advanced memory management, see [Slider Memory Optimization](#11.5).

Sources: [jobs/process/TrainSliderProcess.py:29-32](), [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:37-40]()

---

## Image Reference Slider Training

`ImageReferenceSliderTrainerProcess` is an extension-based process that trains sliders from **paired images** instead of prompt pairs. It uses `PairedImageDataset` to load source images from positive and negative folders [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:51-64]().

### Weight Jitter

When `weight_jitter > 0`, a uniform random offset is added to both weights and a `loss_jitter_multiplier` scales the loss down proportionally — higher jitter = lower loss weight [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:96-105]().

Sources: [extensions_built_in/image_reference_slider_trainer/ImageReferenceSliderTrainerProcess.py:96-105]()

---

## Ultimate Slider Training

`UltimateSliderTrainerProcess` combines both the image-reference approach and the prompt-based CFG approach in a single training step. It utilizes both `SliderConfig` targets and `ReferenceDatasetConfig` datasets [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:42-50](). For loop implementation, see [Slider Training Loop](#11.4).

Sources: [extensions_built_in/ultimate_slider_trainer/UltimateSliderTrainerProcess.py:52-533]()

---

