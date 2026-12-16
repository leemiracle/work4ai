<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 9 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts used in the Qwen2.5-VL and Qwen3-VL repository.

## Core Architectural Terms

### DeepStack
A multi-level feature fusion mechanism introduced in the Qwen3-VL architecture. It fuses features from multiple levels of the Vision Transformer (ViT) backbone to capture both fine-grained details and high-level semantic information, improving image-text alignment [README.md:52-53]().

### Interleaved-MRoPE
An upgraded Multimodal Rotary Positional Embedding (mRoPE) system. It performs full-frequency allocation over three dimensions: time (T), width (W), and height (H). This robust positional embedding enhances reasoning for long-horizon videos [README.md:50-51]().

### TCHW
The standard tensor format used for vision inputs in the pipeline, representing **T**ime (frames), **C**hannels, **H**eight, and **W**idth [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-208]().

### Vision Merger
A component (often an MLP) that projects visual features from the ViT encoder into the language model's input space. In fine-tuning, this is referenced via `model.visual.merger` [qwen-vl-finetune/qwenvl/train/train_qwen.py:75-77]().

---

## Positional Encoding & Indexing

### mRoPE (Multimodal Rotary Positional Embedding)
A 3D positional encoding scheme that allows the model to understand the spatial and temporal relationships of visual tokens. Unlike standard 1D RoPE in LLMs, mRoPE processes three sets of position IDs (T, H, W) [qwen-vl-finetune/qwenvl/data/rope2d.py:133-147]().

### Grid THW
A representation of visual data dimensions after patching and spatial merging. 
*   **T**: Number of temporal patches (frames).
*   **H**: Number of vertical patches.
*   **W**: Number of horizontal patches.
These values are used to calculate the 3D rope indices in functions like `get_rope_index_25` [qwen-vl-finetune/qwenvl/data/rope2d.py:125-132]().

### Text-Timestamp Alignment
A Qwen3-VL specific enhancement that moves beyond T-RoPE (Temporal RoPE). It uses precise, timestamp-grounded event localization (e.g., `<t1>`, `<t2>` tokens) to improve temporal modeling in videos [README.md:54-55](), [qwen-vl-finetune/qwenvl/data/rope2d.py:14-15]().

### Diagram: Positional Indexing Data Flow
"Mapping Grid THW to Code Entities"
```mermaid
graph TD
    subgraph "Natural Language / Media Space"
        A["Input Video/Image"] --> B["Spatial/Temporal Dimensions"]
    end

    subgraph "Code Entity Space (rope2d.py)"
        B --> C["image_grid_thw / video_grid_thw"]
        C --> D["get_rope_index_3 (Qwen3)"]
        C --> E["get_rope_index_25 (Qwen2.5)"]
        
        D --> F["position_ids (3, Batch, Seq)"]
        E --> F
        
        F --> G["apply_rotary_pos_emb"]
    end
```
**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:5-12](), [qwen-vl-finetune/qwenvl/data/rope2d.py:125-132](), [qwen-vl-finetune/qwenvl/train/trainer.py:13-23]()

---

## Vision Preprocessing Concepts

### Smart Resize
A logic implemented in `smart_resize` that rescales images while maintaining aspect ratio and ensuring the total pixel count falls within a specific token budget (`min_pixels` to `max_pixels`). It also ensures dimensions are divisible by a specific `factor` (patch size * spatial merge size) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]().

### Smart Nframes
A utility to calculate the optimal number of frames to extract from a video based on target FPS or a fixed frame count, constrained by `min_frames` and `max_frames` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]().

### Spatial Merge Size
A factor (defaulting to 2) used to pool neighboring visual tokens, reducing the sequence length processed by the LLM backbone [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25]().

---

## Agent & Grounding Terms

### 2D Grounding
The model's ability to locate objects in an image and return coordinates. Qwen-VL uses a normalized coordinate system from `[0, 0]` to `[999, 999]` [cookbooks/mobile_agent.ipynb:35-37]().

### Bbox_2d
A specific JSON output format used for OCR and object detection, typically representing a bounding box as `[x1, y1, x2, y2]` in the normalized 1000-unit grid [cookbooks/ocr.ipynb:133-136]().

### Point_2d
A coordinate format used for "click" actions or pointing tasks, represented as `[x, y]` [cookbooks/spatial_understanding.ipynb:104-106]().

### Tool Call (XML Format)
The structured output generated by the model to interact with external tools (e.g., `mobile_use`). It uses `<tool_call>` tags containing a JSON object with `name` and `arguments` [cookbooks/mobile_agent.ipynb:75-79]().

### Diagram: Grounding and Tool Interaction
"From Visual Coordinate to Agent Action"
```mermaid
graph LR
    subgraph "Model Output Space"
        A["Generated Text"] --> B["&lt;tool_call&gt; XML"]
        B --> C["JSON: {'action': 'click', 'coordinate': [447, 81]}"]
    end

    subgraph "Processing Logic (mobile_agent.ipynb)"
        C --> D["rescale_coordinates function"]
        D --> E["Absolute Pixel (Width, Height)"]
    end

    subgraph "Environment Execution"
        E --> F["Mobile/PC GUI Interaction"]
    end
```
**Sources:** [cookbooks/mobile_agent.ipynb:35-37](), [cookbooks/mobile_agent.ipynb:75-79]()

---

## Training & Deployment Jargon

### Data Flattening / Packing
Techniques used during fine-tuning to optimize GPU utilization. **Packing** concatenates multiple short sequences into a single block, while **Flattening** involves specific attention mask adjustments handled by `replace_qwen2_vl_attention_class` [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]().

### Thinking Model
A reasoning-enhanced version of the model (e.g., `Qwen3-VL-32B-Thinking`) designed to perform complex logical analysis and evidence-based reasoning before providing a final answer [README.md:21](), [README.md:63]().

### FP8 Inference
A high-performance execution mode supported on modern hardware (H100/H200) using 8-bit floating-point precision, significantly reducing memory bandwidth requirements [README.md:65]().

---

## Important File Pointers

| Term | Relevant File | Key Code Entity |
| :--- | :--- | :--- |
| **mRoPE Indexing** | `qwenvl/data/rope2d.py` | `get_rope_index_3` |
| **Vision Resizing** | `vision_process.py` | `smart_resize` |
| **Video Decoding** | `vision_process.py` | `fetch_video_torchcodec` |
| **Fine-tuning Entry** | `train_qwen.py` | `train` |
| **Attention Patch** | `trainer.py` | `flash_attention_forward` |
| **Docker Config** | `docker/Dockerfile-qwen3vl-cu128` | `FROM vllm/vllm-openai` |

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-finetune/qwenvl/data/rope2d.py:5-12](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-98](), [qwen-vl-finetune/qwenvl/train/trainer.py:33-44](), [docker/Dockerfile-qwen3vl-cu128:2]()