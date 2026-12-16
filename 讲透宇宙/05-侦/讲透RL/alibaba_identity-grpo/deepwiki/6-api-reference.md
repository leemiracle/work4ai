<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 6 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides a comprehensive overview of the Identity-GRPO API structure and its main components. It serves as a navigation guide to the detailed API documentation organized in the subsections below.

For configuration parameters and settings, see [Configuration Reference](#5). For practical usage examples, see [User Guides](#4). For training and inference scripts, see [Running Inference](#4.1) and [Training Your Own Model](#4.2).

## API Overview

The Identity-GRPO API is organized into four major categories:

1. **Reward Model APIs** - Classes for evaluating video identity consistency
2. **Data Processing APIs** - Functions and classes for preparing training/inference data
3. **Model Architecture APIs** - Core reward model implementation classes
4. **Scoring APIs** - High-level interfaces for video evaluation

Each category is documented in detail in the subsections of this page:

| Page | Component | Purpose |
|------|-----------|---------|
| [6.1](#6.1) | `VideoVLMRewardInference` | Main reward inference interface for evaluating videos |
| [6.2](#6.2) | `QwenVLScorer` | QwenVL-based video scoring implementation |
| [6.3](#6.3) | `Qwen2VLRewardModel` | Reward model architecture extending Qwen2.5-VL |
| [6.4](#6.4) | Data Processing APIs | Dataset configuration, collators, and conversion utilities |

Sources: [README.md:1-135](), [vace_reward/inference.py:1-238]()

## API Architecture

The following diagram shows how the main API components relate to each other and their dependencies:

```mermaid
graph TB
    subgraph User_Entry_Points["User Entry Points"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Training Script)"]
        TEST_SCRIPT["test_wan2_1_vace.py<br/>(Inference Script)"]
        REWARD_INFERENCE["VideoVLMRewardInference<br/>(Standalone Reward API)"]
    end
    
    subgraph Config_APIs["Configuration APIs"]
        DATA_CONFIG["DataConfig<br/>(vace_reward/data.py)"]
        MODEL_CONFIG["ModelConfig<br/>(vace_reward/utils.py)"]
        PEFT_CONFIG["PEFTLoraConfig<br/>(vace_reward/utils.py)"]
        TRAINING_CONFIG["TrainingConfig<br/>(vace_reward/utils.py)"]
    end
    
    subgraph Core_Model_APIs["Core Model APIs"]
        REWARD_MODEL["Qwen2VLRewardModel<br/>(flow_grpo/Qwen2VLRewardModel.py)"]
        QWEN_SCORER["QwenVLScorer<br/>(flow_grpo/qwenvl.py)"]
        CREATE_MODEL["create_model_and_processor()<br/>(vace_reward/train_reward.py)"]
        LOAD_MODEL["load_model_from_checkpoint()<br/>(vace_reward/utils.py)"]
    end
    
    subgraph Data_Processing_APIs["Data Processing APIs"]
        COLLATOR["QWen2VLDataCollator<br/>(vace_reward/data.py)"]
        CONVERT_CSV["convert_GSB_csv_to_reward_data()<br/>(vace_reward/data.py)"]
        PROCESS_VISION["process_vision_info()<br/>(vace_reward/vision_process.py)"]
        BUILD_PROMPT["build_prompt()<br/>(vace_reward/prompt_template.py)"]
    end
    
    subgraph Inference_Methods["VideoVLMRewardInference Methods"]
        PREPARE_BATCH["prepare_batch()"]
        CALL_METHOD["__call__()"]
        PREPARE_INPUTS["_prepare_inputs()"]
    end
    
    TRAIN_SCRIPT --> DATA_CONFIG
    TRAIN_SCRIPT --> QWEN_SCORER
    TEST_SCRIPT --> DATA_CONFIG
    TEST_SCRIPT --> REWARD_INFERENCE
    
    REWARD_INFERENCE --> DATA_CONFIG
    REWARD_INFERENCE --> MODEL_CONFIG
    REWARD_INFERENCE --> PEFT_CONFIG
    REWARD_INFERENCE --> CREATE_MODEL
    REWARD_INFERENCE --> LOAD_MODEL
    REWARD_INFERENCE --> PREPARE_BATCH
    REWARD_INFERENCE --> CALL_METHOD
    
    PREPARE_BATCH --> PROCESS_VISION
    PREPARE_BATCH --> BUILD_PROMPT
    PREPARE_BATCH --> PREPARE_INPUTS
    
    CREATE_MODEL --> REWARD_MODEL
    QWEN_SCORER --> REWARD_MODEL
    
    COLLATOR --> DATA_CONFIG
    CONVERT_CSV --> DATA_CONFIG
    
    style User_Entry_Points fill:#f0f0f0
    style Config_APIs fill:#f0f0f0
    style Core_Model_APIs fill:#f0f0f0
    style Data_Processing_APIs fill:#f0f0f0
    style Inference_Methods fill:#f0f0f0
```

This diagram illustrates the dependency relationships between API components. Training and inference scripts use configuration APIs to initialize models, which in turn depend on core model APIs and data processing utilities.

Sources: [vace_reward/inference.py:30-206](), [README.md:89-91]()

## Core API Entry Points

The Identity-GRPO system provides three primary entry points for different use cases:

### Training Entry Point

**Script**: `train_wan2_1_vace.py`

Used for GRPO training with reward model feedback. This script:
- Loads configuration from `config/base.py` and `config/dgx.py`
- Initializes the video generation model (VACE) with LoRA
- Integrates `QwenVLScorer` for reward computation during training
- Saves checkpoints to `outputs/identity_grpo/ckpt/vace/lora/`

**Launch Command**:
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 train_wan2_1_vace.py --config config/dgx.py:vace
```

### Inference Entry Point

**Script**: `test_wan2_1_vace.py`

Used for generating videos with trained LoRA weights. This script:
- Loads trained LoRA weights from configured path
- Generates videos from test dataset (`test.csv`)
- Saves outputs to `outputs/identity_grpo/save_video_test/vace/`

**Launch Command**:
```bash
accelerate launch --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 test_wan2_1_vace.py --config config/dgx.py:vace
```

### Standalone Reward Inference

**Class**: `VideoVLMRewardInference`

Located at [vace_reward/inference.py:30-206](), this class provides standalone reward model inference without the full training/generation pipeline. Primary use case is evaluating existing videos for identity consistency.

**Usage Pattern**:
```python
from vace_reward.inference import VideoVLMRewardInference

# Initialize
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

# Evaluate videos
rewards = inferencer(
    ref_paths=[["ref_img001.jpg", "ref_img002.jpg"]],
    video_paths=["generated_video.mp4"],
    prompts=["A man and woman walking together"]
)
```

Sources: [README.md:74-100](), [vace_reward/inference.py:30-206]()

## API Module Structure

The following diagram maps the Python module structure to API components:

```mermaid
graph TB
    subgraph vace_reward_module["vace_reward/ Package"]
        INFERENCE_PY["inference.py"]
        DATA_PY["data.py"]
        UTILS_PY["utils.py"]
        TRAIN_REWARD_PY["train_reward.py"]
        VISION_PROCESS_PY["vision_process.py"]
        PROMPT_TEMPLATE_PY["prompt_template.py"]
    end
    
    subgraph flow_grpo_module["flow_grpo/ Package"]
        QWENVL_PY["qwenvl.py"]
        REWARD_MODEL_PY["Qwen2VLRewardModel.py"]
        DATA_GRPO_PY["data.py"]
        PROMPTS_PY["prompts.py"]
        EMA_PY["ema.py"]
    end
    
    subgraph root_scripts["Root Scripts"]
        TRAIN_WAN["train_wan2_1_vace.py"]
        TEST_WAN["test_wan2_1_vace.py"]
    end
    
    subgraph config_module["config/ Package"]
        BASE_PY["base.py"]
        DGX_PY["dgx.py"]
    end
    
    INFERENCE_PY -->|"VideoVLMRewardInference"| CLASS1["Main Inference API<br/>(Page 6.1)"]
    QWENVL_PY -->|"QwenVLScorer"| CLASS2["Scorer API<br/>(Page 6.2)"]
    REWARD_MODEL_PY -->|"Qwen2VLRewardModel"| CLASS3["Model Architecture<br/>(Page 6.3)"]
    DATA_PY -->|"DataConfig, Collator"| CLASS4["Data APIs<br/>(Page 6.4)"]
    DATA_GRPO_PY -->|"convert_GSB_csv"| CLASS4
    
    TRAIN_WAN --> BASE_PY
    TRAIN_WAN --> DGX_PY
    TRAIN_WAN --> QWENVL_PY
    TEST_WAN --> BASE_PY
    TEST_WAN --> DGX_PY
    TEST_WAN --> INFERENCE_PY
    
    style vace_reward_module fill:#f0f0f0
    style flow_grpo_module fill:#f0f0f0
    style root_scripts fill:#f0f0f0
    style config_module fill:#f0f0f0
```

Sources: [vace_reward/inference.py:1-17]()

## Quick Reference Tables

### Main Classes

| Class | Module | Purpose | Detailed Docs |
|-------|--------|---------|---------------|
| `VideoVLMRewardInference` | `vace_reward.inference` | Standalone reward model inference for video evaluation | [Page 6.1](#6.1) |
| `QwenVLScorer` | `flow_grpo.qwenvl` | Reward scorer used during GRPO training | [Page 6.2](#6.2) |
| `Qwen2VLRewardModel` | `flow_grpo.Qwen2VLRewardModel` | Reward model architecture extending Qwen2.5-VL | [Page 6.3](#6.3) |
| `DataConfig` | `vace_reward.data` | Configuration for data processing parameters | [Page 6.4](#6.4) |
| `QWen2VLDataCollator` | `vace_reward.data` | Batch collator for training data | [Page 6.4](#6.4) |

### Key Functions

| Function | Module | Purpose | Detailed Docs |
|----------|--------|---------|---------------|
| `create_model_and_processor()` | `vace_reward.train_reward` | Initialize reward model and processor | [Page 6.1](#6.1) |
| `load_model_from_checkpoint()` | `vace_reward.utils` | Load trained model weights | [Page 6.1](#6.1) |
| `process_vision_info()` | `vace_reward.vision_process` | Process image/video inputs for model | [Page 6.4](#6.4) |
| `build_prompt()` | `vace_reward.prompt_template` | Build evaluation prompts from templates | [Page 6.4](#6.4) |
| `convert_GSB_csv_to_reward_data()` | `flow_grpo.data` | Convert CSV dataset to reward training format | [Page 6.4](#6.4) |

### Configuration Classes

| Class | Module | Purpose | Config Docs |
|-------|--------|---------|-------------|
| `DataConfig` | `vace_reward.data` | Data processing configuration (fps, frames, pixels) | [Page 5.3](#5.3) |
| `ModelConfig` | `vace_reward.utils` | Model architecture configuration | [Page 5.3](#5.3) |
| `PEFTLoraConfig` | `vace_reward.utils` | LoRA fine-tuning configuration | [Page 5.1](#5.1) |
| `TrainingConfig` | `vace_reward.utils` | Training hyperparameters | [Page 5.1](#5.1) |

Sources: [vace_reward/inference.py:1-238]()

## Common Usage Patterns

### Pattern 1: Standalone Reward Evaluation

Evaluate existing videos without running training or generation:

```python
# Initialize inferencer
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    device="cuda:0",
    dtype=torch.bfloat16
)

# Prepare inputs
ref_paths = [["person1_ref.jpg", "person2_ref.jpg"]]
video_paths = ["generated_video.mp4"]
prompts = ["Two people walking in a park"]

# Get identity consistency scores
with torch.no_grad():
    rewards = inferencer(ref_paths, video_paths, prompts)
    print(f"Identity consistency score: {rewards[0]}")
```

See [Page 6.1](#6.1) for detailed `VideoVLMRewardInference` API documentation.

### Pattern 2: Batch Reward Evaluation

Process multiple videos efficiently:

```python
# Batch inputs
ref_paths = [
    ["ref1_person1.jpg", "ref1_person2.jpg"],
    ["ref2_person1.jpg", "ref2_person2.jpg"],
    ["ref3_person1.jpg", "ref3_person2.jpg"]
]
video_paths = ["video1.mp4", "video2.mp4", "video3.mp4"]
prompts = ["prompt1", "prompt2", "prompt3"]

# Evaluate batch
rewards = inferencer(ref_paths, video_paths, prompts)
for i, reward in enumerate(rewards):
    print(f"Video {i+1} score: {reward}")
```

### Pattern 3: Custom Sampling Parameters

Override default sampling parameters for evaluation:

```python
# Use custom FPS and frame count
rewards = inferencer(
    ref_paths=ref_paths,
    video_paths=video_paths,
    prompts=prompts,
    fps=8.0,              # Custom sampling rate
    num_frames=49,        # Custom frame count
    max_pixels=602112     # Custom resolution limit
)
```

See [Page 6.1](#6.1) for parameter details.

Sources: [vace_reward/inference.py:183-206](), [README.md:89-91]()

## Data Flow in API Calls

The following diagram traces the data flow through a typical `VideoVLMRewardInference.__call__()` invocation:

```mermaid
graph LR
    subgraph Input["User Inputs"]
        REF_PATHS["ref_paths<br/>List[List[str]]"]
        VIDEO_PATHS["video_paths<br/>List[str]"]
        PROMPTS["prompts<br/>List[str]"]
    end
    
    subgraph PrepBatch["prepare_batch()"]
        GET_REF["get_ref_imgs_convs()"]
        BUILD_CHAT["Build chat_data<br/>(multimodal messages)"]
        PROCESS_VIS["process_vision_info()"]
        PROCESSOR["processor()<br/>(tokenization)"]
    end
    
    subgraph Inference["Model Inference"]
        PREPARE_IN["_prepare_inputs()<br/>(move to device)"]
        MODEL_FWD["model.forward()<br/>(reward prediction)"]
    end
    
    subgraph Output["Return Values"]
        REWARDS["rewards<br/>List[float]"]
    end
    
    REF_PATHS --> GET_REF
    VIDEO_PATHS --> BUILD_CHAT
    PROMPTS --> BUILD_CHAT
    
    GET_REF --> BUILD_CHAT
    BUILD_CHAT --> PROCESS_VIS
    PROCESS_VIS --> PROCESSOR
    PROCESSOR --> PREPARE_IN
    
    PREPARE_IN --> MODEL_FWD
    MODEL_FWD --> REWARDS
    
    style Input fill:#f0f0f0
    style PrepBatch fill:#f0f0f0
    style Inference fill:#f0f0f0
    style Output fill:#f0f0f0
```

This diagram shows how user inputs are transformed through preprocessing stages before model inference. The `prepare_batch()` method handles multimodal data assembly, while `_prepare_inputs()` manages device placement.

Sources: [vace_reward/inference.py:117-206]()

## Type Signatures

### Input Types

The API uses the following type conventions:

**Reference Images**:
- Type: `List[List[str]]`
- Format: Batch of reference image path lists (one list per video)
- Example: `[["person1.jpg", "person2.jpg"], ["person3.jpg", "person4.jpg"]]`

**Video Paths**:
- Type: `List[str]`
- Format: List of video file paths
- Example: `["video1.mp4", "video2.mp4"]`

**Prompts**:
- Type: `List[str]` or `str`
- Format: Text descriptions of video content
- Example: `["Two people walking", "A couple eating dinner"]`

**Sampling Parameters**:
- `fps`: `Optional[float]` - Video sampling rate (default from config)
- `num_frames`: `Optional[int]` - Number of frames to sample (default from config)
- `max_pixels`: `Optional[int]` - Maximum pixel count per frame (default from config)

### Output Types

**Rewards**:
- Type: `List[float]`
- Format: Identity consistency scores, one per video
- Range: Higher values indicate better identity preservation

**Model Outputs**:
- Type: `dict` with key `"logits"`
- Format: Raw model outputs before conversion to scores

Sources: [vace_reward/inference.py:183-206]()

## Error Handling

The API implements several validation checks:

1. **Mutual Exclusivity**: Cannot specify both `fps` and `num_frames` simultaneously
   - Assertion at [vace_reward/inference.py:196]()
   
2. **Empty Input Check**: Validates non-empty inputs in `_prepare_inputs()`
   - Check at [vace_reward/inference.py:113-115]()

3. **Padding Side Validation**: Ensures valid padding direction in `_pad_sequence()`
   - Assertion at [vace_reward/inference.py:75]()

## Performance Considerations

### Device Management

Models are automatically moved to the specified device during initialization:
- Set via `device` parameter in `VideoVLMRewardInference.__init__()`
- Default: `"cuda"`
- Inputs automatically moved to device via `_prepare_inputs()`

### Precision Control

Support for mixed precision inference:
- `dtype=torch.bfloat16` (default, recommended)
- `dtype=torch.float16` (alternative)
- `dtype=torch.float32` (full precision)

Configured in initialization at [vace_reward/inference.py:31]().

### Batch Processing

The API supports batch inference:
- All list inputs must have matching lengths
- Batch size limited by GPU memory
- Larger batches improve throughput but increase memory usage

Sources: [vace_reward/inference.py:30-66]()

## Integration Points

### Training Integration

During GRPO training, the reward API is integrated via `QwenVLScorer`:
- Called in training loop to score generated videos
- Scores used to compute advantages for policy gradients
- See [Page 6.2](#6.2) for `QwenVLScorer` details

### Inference Integration

For video generation, reward scoring is optional:
- Can evaluate generated videos post-hoc
- Used for quality assessment and validation
- See [Running Inference](#4.1) for integration examples

### Custom Pipelines

The API can be integrated into custom workflows:
- Import `VideoVLMRewardInference` directly
- Initialize with custom configuration
- Call with any video/reference image pairs

Sources: [README.md:89-100]()

## Next Steps

For detailed documentation of specific API components:

- **[VideoVLMRewardInference](#6.1)** - Complete API reference for the main inference class
- **[QwenVLScorer](#6.2)** - API documentation for the training-time scorer
- **[Qwen2VLRewardModel](#6.3)** - Model architecture details and extension points
- **[Data Processing APIs](#6.4)** - Dataset configuration and processing utilities

For configuration options:
- **[Configuration Reference](#5)** - All configuration parameters and settings

For usage examples:
- **[Running Inference](#4.1)** - Practical guide to using the inference API
- **[Reward Model Inference](#4.4)** - Standalone reward evaluation guide

---

