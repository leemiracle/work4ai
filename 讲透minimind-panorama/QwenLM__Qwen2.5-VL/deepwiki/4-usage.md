<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 4 Usage · fetched 2026-11-26 -->

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This page provides an overview of how to use Qwen2.5-VL and Qwen3-VL, including model setup, inference methods, input handling, and deployment options. It covers the essential information needed to start working with the model for different visual-language tasks.

For information about the model architecture, see [Model Architecture](#2). For deployment details, see [Deployment](#5).

## Basic Setup

To use Qwen2.5-VL and Qwen3-VL, you need to install the required dependencies. The primary requirements include `transformers`, `accelerate`, and the dedicated utility package `qwen-vl-utils`.

```bash
pip install git+https://github.com/huggingface/transformers accelerate
pip install qwen-vl-utils[decord]  # [decord] recommended for faster video loading
```

The core components for using the models are:
1. The model itself (e.g., `Qwen2_5_VLForConditionalGeneration`) [README.md:143-146]()
2. The processor (`AutoProcessor`) [README.md:149-149]()
3. Vision processing utilities (`qwen-vl-utils`) [README.md:140-140]()

Sources: [README.md:133-154](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

## Inference Methods

### Local Inference

Local inference involves loading the model weights onto your hardware (typically NVIDIA GPUs) using the HuggingFace `transformers` library. This method offers the most control over model parameters and data privacy.

The standard pipeline follows these steps:
1. **Message Formatting**: Constructing a list of dictionaries containing text and media (image/video).
2. **Vision Processing**: Using `process_vision_info` to convert media into tensors.
3. **Template Application**: Using `processor.apply_chat_template` to format the prompt.
4. **Generation**: Calling `model.generate` with the prepared inputs.

For detailed code examples and configuration for images and video, see [Local Inference](#4.1).

Sources: [README.md:162-197](), [README.md:254-336]()

### API-based Inference

For users who prefer not to manage local hardware, Qwen models are available via cloud APIs.
*   **DashScope**: Alibaba Cloud's platform providing `qwen-vl-max`, `qwen-vl-plus`, and specific versioned models. [README.md:594-627]()
*   **OpenAI-Compatible Endpoints**: Local servers (like vLLM) or other providers that implement the OpenAI Chat Completions schema. [README.md:729-760]()

For details on API configuration and sampling parameters, see [API-based Inference](#4.2).

### Inference Pipeline Diagram

This diagram illustrates the flow from raw input to generated response, mapping the logical steps to the specific code entities used in the repository.

```mermaid
flowchart TD
    subgraph "Input Preparation"
        A["User Input (Images/Text)"] --> B["messages: list[dict]"]
        B --> C["processor.apply_chat_template()"]
        B --> D["qwen_vl_utils.process_vision_info()"]
    end
    
    subgraph "Tensor Processing"
        C --> E["AutoProcessor"]
        D --> E
        E --> F["inputs: dict[torch.Tensor]"]
        F --> G["inputs.to(model.device)"]
    end
    
    subgraph "Execution"
        G --> H["Qwen2_5_VLForConditionalGeneration.generate()"]
        H --> I["generated_ids: torch.Tensor"]
        I --> J["processor.batch_decode()"]
    end
    
    J --> K["Final Text Response"]
```

Sources: [README.md:162-197](), [README.md:377-401]()

## Input Handling

### Image and Video Formats

The models support a wide variety of input types via the `qwen-vl-utils` bridge:
*   **Images**: Local file paths (`file://`), web URLs (`http://`), and Base64 strings. [README.md:410-443]()
*   **Videos**: Local video files, URLs, or pre-extracted lists of image frames. [README.md:254-300]()

### Resolution and Token Control

One of the key features of the Qwen-VL series is the ability to control the visual token budget. Users can specify:
*   `min_pixels` and `max_pixels`: Defines the range for resizing images to balance detail vs. memory. [README.md:447-494]()
*   `fps` and `total_pixels`: Controls temporal and spatial sampling for video inputs. [README.md:302-336]()

### Input Processing Flow

```mermaid
flowchart LR
    subgraph "Media Sources"
        A["Local File Path"]
        B["URL (HTTP/HTTPS)"]
        C["Base64 Data"]
    end
    
    subgraph "qwen_vl_utils Logic"
        A --> D["fetch_image() / fetch_video()"]
        B --> D
        C --> D
        D --> E["smart_resize()"]
        D --> F["smart_nframes()"]
    end
    
    subgraph "Model Constraints"
        G["max_pixels"] -.-> E
        H["total_pixels"] -.-> F
    end
    
    E --> I["Visual Tensors (TCHW)"]
    F --> I
    I --> J["Model Vision Tower"]
```

Sources: [README.md:315-325](), [README.md:465-480]()

## Memory Requirements

The following table outlines the approximate VRAM required to load the models at different precisions. Note that actual usage during inference (especially with high-resolution images or long videos) will be higher.

| Precision | Qwen2.5-VL-3B | Qwen2.5-VL-7B | Qwen2.5-VL-72B |
|-----------|---------------|---------------|----------------|
| FP32      | 11.5 GB       | 26.34 GB      | 266.21 GB      |
| BF16      | 5.75 GB       | 13.17 GB      | 133.11 GB      |
| INT8      | 2.87 GB       | 6.59 GB       | 66.5 GB        |
| INT4      | 1.44 GB       | 3.29 GB       | 33.28 GB       |

Sources: [README.md:199-211]()

## Usage Patterns Summary

```mermaid
graph TD
    subgraph "Initialization Patterns"
        A["Standard Loading"] --> |"torch_dtype='auto'"| F
        B["Flash Attention 2"] --> |"attn_implementation='flash_attention_2'"| F
        C["Quantized Loading"] --> |"AWQ / GPTQ"| F
    end
    
    F["Model Instance"] --> H["Inference Pipeline"]
    
    subgraph "Interface Options"
        L["Local Python Script"] --> H
        M["vLLM Serving"] --> H
        N["Gradio Web Demo"] --> H
    end
    
    H --> O["Multimodal Output"]
```

Sources: [README.md:143-154](), [README.md:554-566](), [README.md:688-700]()

For more specialized usage such as fine-tuning or performance optimization, refer to the [Advanced Topics](#7) section.

---

