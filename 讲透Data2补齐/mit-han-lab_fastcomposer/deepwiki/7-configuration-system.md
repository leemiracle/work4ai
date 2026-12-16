<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 7 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/utils.py](fastcomposer/utils.py)

</details>



## Purpose and Scope

The Configuration System in FastComposer provides centralized argument parsing and parameter management for all training, inference, and evaluation workflows. All configurable parameters are defined in a single location using Python's `argparse` module and accessed consistently across the codebase.

This page covers the overall architecture and usage patterns of the configuration system. For detailed documentation of specific parameter categories, see:
- [Model Configuration](#7.1) - model architecture, encoders, and LoRA settings
- [Data Configuration](#7.2) - dataset paths, preprocessing, and augmentation
- [Training & Inference Parameters](#7.3) - learning rates, batch sizes, and generation settings

## System Architecture

The configuration system is built around the `parse_args()` function in [fastcomposer/utils.py:12-680](), which defines all command-line arguments using Python's `argparse.ArgumentParser`. This centralized approach ensures consistent parameter handling across all entry points.

### Configuration Flow

```mermaid
graph TB
    subgraph "Configuration Definition"
        PA["parse_args()<br/>utils.py:12-680"]
        AP["ArgumentParser<br/>argparse module"]
        ENV["Environment Variables<br/>LOCAL_RANK"]
    end
    
    subgraph "Entry Points"
        TRAIN["train.py<br/>Training script"]
        INF["inference.py<br/>Inference script"]
        EVAL["single_object/run.py<br/>Evaluation script"]
        GRADIO["run_gradio.py<br/>Web interface"]
        COG["predict.py<br/>API interface"]
    end
    
    subgraph "Configuration Categories"
        MODEL["Model Config<br/>pretrained paths<br/>encoder types<br/>LoRA settings"]
        DATA["Data Config<br/>dataset paths<br/>resolutions<br/>augmentation"]
        TRAIN_PARAM["Training Params<br/>learning rates<br/>batch sizes<br/>optimization"]
        INF_PARAM["Inference Params<br/>guidance scale<br/>merge step<br/>num steps"]
    end
    
    subgraph "Component Usage"
        FCM["FastComposerModel<br/>model.py"]
        DS["FastComposerDataset<br/>data.py"]
        PIPE["Pipeline<br/>pipeline.py"]
        OPT["Optimizer<br/>AdamW/8-bit"]
    end
    
    PA --> AP
    ENV --> PA
    
    TRAIN --> PA
    INF --> PA
    EVAL --> PA
    GRADIO --> PA
    COG -.indirect.-> PA
    
    PA --> MODEL
    PA --> DATA
    PA --> TRAIN_PARAM
    PA --> INF_PARAM
    
    MODEL --> FCM
    DATA --> DS
    TRAIN_PARAM --> OPT
    INF_PARAM --> PIPE
    
    style PA fill:#f9f9f9,stroke:#333,stroke-width:3px
    style TRAIN fill:#fff4e1,stroke:#333,stroke-width:2px
    style INF fill:#e1ffe1,stroke:#333,stroke-width:2px
    style EVAL fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [fastcomposer/utils.py:1-681]()

### Entry Point Integration

Each major script imports and calls `parse_args()` to obtain configuration:

| Script | Purpose | Key Arguments Used |
|--------|---------|-------------------|
| `train.py` | Model training | `learning_rate`, `train_batch_size`, `output_dir`, `train_data_dir`, LoRA flags |
| `inference.py` | Batch inference | `finetuned_model_path`, `inference_steps`, `guidance_scale`, `start_merge_step` |
| `single_object/run.py` | Evaluation | `test_caption`, `test_reference_folder`, `evaluation_batch_size` |
| `run_gradio.py` | Web demo | Model paths, inference parameters |

**Sources:** [fastcomposer/utils.py:12-680]()

## Argument Parser Structure

The configuration system uses a standard Python `argparse.ArgumentParser` with over 150 arguments organized by functionality. Arguments are defined with:

- **Type specification**: `type=str`, `type=int`, `type=float`
- **Default values**: Sensible defaults for all parameters
- **Action flags**: `action="store_true"` for boolean switches
- **Choices**: `choices=["clip", "vae"]` for constrained options
- **Help text**: Documentation strings for each parameter

### Argument Definition Pattern

```mermaid
graph LR
    subgraph "Argument Components"
        NAME["--argument_name<br/>CLI flag"]
        TYPE["type=str/int/float<br/>Type specification"]
        DEFAULT["default=value<br/>Default value"]
        HELP["help='...'<br/>Documentation"]
        ACTION["action='store_true'<br/>Boolean flags"]
        CHOICES["choices=[...]<br/>Valid options"]
    end
    
    subgraph "Example: Image Encoder"
        IE_TYPE["--image_encoder_type<br/>Line 335-339"]
        IE_NAME["--image_encoder_name_or_path<br/>Line 342-345"]
        IE_TRAIN["--train_image_encoder<br/>Line 295-298"]
        IE_LORA["--image_encoder_use_lora<br/>Line 454-456"]
    end
    
    subgraph "Parsed Result"
        ARGS["args Namespace<br/>args.image_encoder_type<br/>args.train_image_encoder"]
    end
    
    NAME --> IE_TYPE
    TYPE --> IE_TYPE
    DEFAULT --> IE_TYPE
    CHOICES --> IE_TYPE
    
    ACTION --> IE_TRAIN
    
    IE_TYPE --> ARGS
    IE_NAME --> ARGS
    IE_TRAIN --> ARGS
    IE_LORA --> ARGS
    
    style ARGS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [fastcomposer/utils.py:335-480]()

## Configuration Categories

The arguments are organized into functional categories, each controlling different aspects of the system:

### Overview of Configuration Groups

```mermaid
graph TB
    subgraph "Model Architecture"
        PM["pretrained_model_name_or_path<br/>Line 15-19"]
        IE["image_encoder_type<br/>image_encoder_name_or_path<br/>Line 335-345"]
        TIL["text_image_linking<br/>Line 665-668"]
        TOKENS["num_image_tokens<br/>max_num_objects<br/>Line 348-357"]
    end
    
    subgraph "LoRA Configuration"
        TL["text_encoder_use_lora<br/>lora_text_encoder_r/alpha/dropout<br/>Line 425-451"]
        IL["image_encoder_use_lora<br/>lora_image_encoder_r/alpha/dropout<br/>Line 454-480"]
        UL["unet_use_lora<br/>unet_lora_alpha<br/>Line 483-491"]
    end
    
    subgraph "Training Control"
        TRAIN["train_text_encoder<br/>train_image_encoder<br/>Line 292-298"]
        FREEZE["freeze_unet<br/>freeze_postfuse_module<br/>Line 551-670"]
        LR["learning_rate<br/>unet_lr_scale<br/>Line 130-531"]
    end
    
    subgraph "Data Processing"
        DS["train_data_dir<br/>dataset_name<br/>Line 28-53"]
        RES["train_resolution<br/>object_resolution<br/>Line 360-375"]
        AUG["no_object_augmentation<br/>object_background_processor<br/>Line 396-519"]
        MULTI["use_multiple_datasets<br/>dataset_name1/2/3<br/>Line 556-640"]
    end
    
    subgraph "Training Hyperparameters"
        BS["train_batch_size<br/>gradient_accumulation_steps<br/>Line 106-123"]
        OPT["adam_beta1/beta2<br/>adam_weight_decay<br/>Line 191-210"]
        SCHED["lr_scheduler<br/>lr_warmup_steps<br/>Line 142-155"]
    end
    
    subgraph "Object Localization"
        LOC["object_localization<br/>localization_layers<br/>Line 525-530"]
        LOSS["object_localization_loss<br/>object_localization_weight<br/>Line 527-531"]
        MASK["mask_loss<br/>mask_loss_prob<br/>Line 540-548"]
    end
    
    subgraph "Inference Parameters"
        STEPS["inference_steps<br/>guidance_scale<br/>Line 312-313"]
        MERGE["start_merge_step<br/>Line 328-332"]
        GEN["generate_width<br/>generate_height<br/>Line 378-387"]
    end
    
    subgraph "Probabilistic Conditioning"
        UNCOND["uncondition_prob<br/>Line 413-416"]
        TONLY["text_only_prob<br/>Line 418-422"]
        APPEAR["object_appear_prob<br/>Line 390-393"]
    end
    
    MODEL_CAT["Model Configuration<br/>Page 7.1"]
    DATA_CAT["Data Configuration<br/>Page 7.2"]
    TRAIN_CAT["Training & Inference<br/>Page 7.3"]
    
    PM --> MODEL_CAT
    IE --> MODEL_CAT
    TL --> MODEL_CAT
    IL --> MODEL_CAT
    UL --> MODEL_CAT
    
    DS --> DATA_CAT
    RES --> DATA_CAT
    AUG --> DATA_CAT
    MULTI --> DATA_CAT
    
    BS --> TRAIN_CAT
    OPT --> TRAIN_CAT
    LR --> TRAIN_CAT
    STEPS --> TRAIN_CAT
    MERGE --> TRAIN_CAT
    
    style MODEL_CAT fill:#e1f5ff,stroke:#333,stroke-width:2px
    style DATA_CAT fill:#ffe1e1,stroke:#333,stroke-width:2px
    style TRAIN_CAT fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [fastcomposer/utils.py:12-680]()

## Default Values and Behavior

The `parse_args()` function provides two modes of operation controlled by the `default` parameter:

### Default Mode Selection

```python
def parse_args(default=False):
    parser = argparse.ArgumentParser(...)
    # ... argument definitions ...
    
    if default:
        return parser.parse_args([])  # Returns all defaults
    
    args = parser.parse_args()  # Parses command line
```

**Sources:** [fastcomposer/utils.py:12-680]()

### Key Default Values

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `pretrained_model_name_or_path` | `"runwayml/stable-diffusion-v1-5"` | Base Stable Diffusion model |
| `image_encoder_name_or_path` | `"openai/clip-vit-large-patch14"` | CLIP image encoder |
| `learning_rate` | `1e-4` | Initial learning rate |
| `train_batch_size` | `16` | Per-device batch size |
| `train_resolution` | `256` | Training image resolution |
| `object_resolution` | `256` | Object crop resolution |
| `test_resolution` | `512` | Inference resolution |
| `inference_steps` | `50` | Number of denoising steps |
| `guidance_scale` | `5` | Classifier-free guidance scale |
| `start_merge_step` | `0` | Delayed conditioning merge step |

**Sources:** [fastcomposer/utils.py:15-332]()

## Environment Variable Integration

The configuration system integrates with the distributed training environment by checking the `LOCAL_RANK` environment variable:

```python
args = parser.parse_args()
env_local_rank = int(os.environ.get("LOCAL_RANK", -1))
if env_local_rank != -1 and env_local_rank != args.local_rank:
    args.local_rank = env_local_rank
```

This ensures compatibility with frameworks like `accelerate` that set `LOCAL_RANK` for distributed training processes.

**Sources:** [fastcomposer/utils.py:676-678]()

## Usage Patterns

### Basic Training Configuration

```bash
python fastcomposer/train.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --train_data_dir data/ffhq_wild_files \
    --output_dir models/fastcomposer \
    --train_batch_size 2 \
    --learning_rate 2e-5 \
    --max_train_steps 30000
```

### Advanced Training with LoRA

```bash
python fastcomposer/train.py \
    --text_encoder_use_lora \
    --lora_text_encoder_r 16 \
    --lora_text_encoder_alpha 16 \
    --image_encoder_use_lora \
    --lora_image_encoder_r 16 \
    --object_localization \
    --object_localization_weight 0.01
```

### Inference Configuration

```bash
python fastcomposer/inference.py \
    --finetuned_model_path models/fastcomposer/pytorch_model.bin \
    --test_caption "a <|image|> and a <|image|> sitting on a couch" \
    --test_reference_folder examples/references \
    --inference_steps 50 \
    --guidance_scale 5 \
    --start_merge_step 10
```

**Sources:** [fastcomposer/utils.py:12-680]()

## Configuration to Component Mapping

The following diagram shows how configuration arguments flow to specific model components:

```mermaid
graph TB
    subgraph "Arguments"
        ARG_TE["train_text_encoder<br/>text_encoder_use_lora<br/>lora_text_encoder_r"]
        ARG_IE["train_image_encoder<br/>image_encoder_use_lora<br/>lora_image_encoder_r"]
        ARG_UN["freeze_unet<br/>unet_use_lora<br/>unet_lr_scale"]
        ARG_PF["freeze_postfuse_module"]
        ARG_LOC["object_localization<br/>localization_layers<br/>object_localization_weight"]
        ARG_DATA["train_data_dir<br/>train_resolution<br/>object_resolution"]
    end
    
    subgraph "Model Components"
        TE["FastComposerTextEncoder<br/>CLIP text encoder<br/>+ object fusion"]
        IE["FastComposerCLIPImageEncoder<br/>CLIP ViT-L/14"]
        PF["FastComposerPostfuseModule<br/>MLP fusion layers"]
        UN["UNet2DConditionModel<br/>Cross-attention denoising"]
        LOC_MOD["Localization Loss<br/>BalancedL1Loss"]
    end
    
    subgraph "Data Pipeline"
        DS["FastComposerDataset<br/>data.py"]
        TRANS["Image Transforms<br/>PadToSquare, Resize"]
        OBJ["Object Processor<br/>Background handling"]
    end
    
    ARG_TE --> TE
    ARG_IE --> IE
    ARG_UN --> UN
    ARG_PF --> PF
    ARG_LOC --> LOC_MOD
    ARG_DATA --> DS
    
    TE --> FCM["FastComposerModel"]
    IE --> FCM
    PF --> FCM
    UN --> FCM
    LOC_MOD --> FCM
    
    DS --> TRANS
    DS --> OBJ
    
    style FCM fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Sources:** [fastcomposer/utils.py:292-670]()

## Argument Validation and Constraints

Several arguments have built-in validation through `choices` constraints:

| Argument | Valid Choices | Purpose |
|----------|---------------|---------|
| `image_encoder_type` | `["clip", "vae"]` | Type of image encoder |
| `mixed_precision` | `["no", "fp16", "bf16"]` | Precision mode |
| `lr_scheduler` | `["linear", "cosine", "constant", ...]` | Learning rate schedule |
| `dataset_type` | `["original", "retrieval"]` | Dataset format |
| `text_image_linking` | `["postfuse"]` | Fusion method |
| `object_background_processor` | `["random"]` | Background handling |
| `object_localization_loss` | `["balanced_l1"]` | Loss function type |

**Sources:** [fastcomposer/utils.py:335-668]()

## Configuration Persistence

While the configuration system primarily handles command-line arguments, trained models save relevant configuration in their checkpoints. The key parameters that affect model architecture (encoder types, LoRA settings, token counts) must match between training and inference.

**Sources:** [fastcomposer/utils.py:12-680]()

---

