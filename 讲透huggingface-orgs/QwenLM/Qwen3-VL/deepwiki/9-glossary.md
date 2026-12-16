<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 9 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [evaluation/VideoMME/README.md](evaluation/VideoMME/README.md)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page defines codebase-specific terms, architectural concepts, and domain jargon used throughout the Qwen3-VL repository. It serves as a technical reference for engineers onboarding to the codebase.

## Architectural Terms

### DeepStack
DeepStack is a core architectural update in Qwen3-VL that fuses multi-level features from the Vision Transformer (ViT) [README.md:52-53](). By capturing fine-grained details through these stacked layers, the model achieves sharper image-text alignment and superior visual perception compared to previous generations [README.md:19-19]().

### Interleaved-MRoPE
**Multimodal Rotary Position Embedding (MRoPE)** is a robust positional embedding scheme that allocates frequencies over time, width, and height [README.md:50-51](). In Qwen3-VL, this is implemented as `apply_rotary_pos_emb` [qwen-vl-finetune/qwenvl/train/trainer.py:22-22](). It enables the model to process 3D structures (like video frames or multi-image inputs) by calculating separate indices for temporal, height, and width dimensions [qwen-vl-finetune/qwenvl/data/rope2d.py:134-144]().

### ViT (Vision Transformer)
The visual backbone of the model. The codebase supports multiple versions of the vision encoder, including `Qwen2VisionTransformerPretrainedModel`, `Qwen2_5_VisionTransformerPretrainedModel`, and the latest `Qwen3VLVisionModel` [qwen-vl-finetune/qwenvl/train/trainer.py:10-27]().

## Model Variants

| Variant | Description | Code Pointer |
| :--- | :--- | :--- |
| **Dense** | Standard transformer architecture with fixed parameters per token. | `Qwen3VLForConditionalGeneration` [qwen-vl-finetune/qwenvl/train/train_qwen.py:33-33]() |
| **MoE** | Mixture-of-Experts architecture for scaling parameters efficiently. | `Qwen3VLMoeForConditionalGeneration` [qwen-vl-finetune/qwenvl/train/train_qwen.py:34-34]() |
| **Instruct** | Models fine-tuned for following human instructions and chat. | [README.md:63-64]() |
| **Thinking** | Reasoning-enhanced editions that output internal reasoning steps within `<think>` tags. | [README.md:21-21](), [evaluation/mmmu/README.md:230-230]() |

## Processing Concepts

### smart_resize
A utility function that rescales images while maintaining aspect ratio and ensuring dimensions are divisible by a specific factor (e.g., for patch alignment) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-63](). It constrains the total pixel count within `min_pixels` and `max_pixels` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:64-65]().

### grid_thw
A tensor representing the **Temporal (T), Height (H), and Width (W)** grid dimensions of a visual input after patchification. It is used to calculate 3D RoPE indices [qwen-vl-finetune/qwenvl/data/rope2d.py:8-9]().
*   **image_grid_thw**: Used for static images (T is usually 1).
*   **video_grid_thw**: Used for video sequences.

### SPATIAL_MERGE_SIZE
A constant (defaulting to 2) that defines the pooling factor for visual tokens [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-25](). It is used to calculate the `patch_factor` for resizing [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:100-100]() and to adjust grid indices during RoPE calculation [qwen-vl-finetune/qwenvl/data/rope2d.py:78-79]().

### Text-Timestamp Alignment
A mechanism for precise event localization in videos. Instead of using absolute time position IDs, Qwen3-VL uses timestamps to separate video segments (e.g., `<t1> <vision_start> ... <t2>`) [README.md:54-55](), [qwen-vl-finetune/qwenvl/data/rope2d.py:14-15]().

## Training & Fine-tuning Terms

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning method. The implementation targets attention linear layers like `q_proj`, `k_proj`, `v_proj`, and `o_proj` [qwen-vl-finetune/qwenvl/train/train_qwen.py:174-174]().

### Data Packing
A technique to improve training efficiency by concatenating multiple short sequences into a single block. This requires a custom attention implementation to prevent cross-contamination between sequences, handled by `replace_qwen2_vl_attention_class()` [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]().

### ZeRO (Zero Redundancy Optimizer)
Used via DeepSpeed to partition model states across GPUs, enabling the training of large models (like the 32B or MoE variants) [qwen-vl-finetune/qwenvl/train/train_qwen.py:55-58]().

## Evaluation Benchmarks

| Benchmark | Focus | Implementation |
| :--- | :--- | :--- |
| **MMMU** | Massive Multi-discipline Multimodal Understanding (STEM, Arts, etc.) | [evaluation/mmmu/run_mmmu.py]() |
| **VideoMME** | Video Multi-Modal Evaluation across various durations (short to long). | [evaluation/VideoMME/run_videomme.py]() |
| **MathVision** | Mathematical reasoning and problem-solving with visual context. | [README.md:34-34]() |
| **ODinW-13** | Object Detection in the Wild; evaluates grounding and localization. | [README.md:30-30]() |
| **RealWorldQA** | Real-world spatial reasoning and physical understanding. | [README.md:30-30]() |

## Technical Diagrams

### Visual Processing Data Flow
This diagram maps the high-level concept of "Image Processing" to the specific utility functions and constants in the `qwen-vl-utils` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Image Input" --> "Vision Processing"
    end

    subgraph "Code Entity Space"
        "Vision Processing" --> "fetch_image()"
        "fetch_image()" --> "to_rgb()"
        "fetch_image()" --> "smart_resize()"
        "smart_resize()" --> "round_by_factor()"
        "smart_resize()" --> "SPATIAL_MERGE_SIZE"
        "smart_resize()" --> "IMAGE_MAX_TOKEN_NUM"
    end
```
**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

### Model Architecture & Training Interface
This diagram bridges the architectural variants to their corresponding classes in the fine-tuning module.

```mermaid
graph LR
    subgraph "Architectural Concept"
        "Dense Model"
        "MoE Model"
        "Vision Backbone"
    end

    subgraph "Code Implementation"
        "Dense Model" --- "Qwen3VLForConditionalGeneration"
        "MoE Model" --- "Qwen3VLMoeForConditionalGeneration"
        "Vision Backbone" --- "Qwen3VLVisionModel"
        "Qwen3VLForConditionalGeneration" --> "Trainer"
        "Qwen3VLMoeForConditionalGeneration" --> "Trainer"
        "Trainer" --> "make_supervised_data_module()"
    end
```
**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:30-42](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-118](), [qwen-vl-finetune/qwenvl/train/trainer.py:19-27]()