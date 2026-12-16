<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 3 Vision Processing Utilities · fetched 2026-11-26 -->

# Vision Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-utils/.python-version](qwen-vl-utils/.python-version)
- [qwen-vl-utils/README.md](qwen-vl-utils/README.md)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py](qwen-vl-utils/src/qwen_vl_utils/__init__.py)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



## Purpose and Scope

The Vision Processing Utilities component consists of a specialized package called `qwen-vl-utils` that serves as the critical bridge between raw visual inputs and the Qwen2.5-VL/Qwen3-VL models. This package provides essential functions to process images and videos from various sources and transform them into the appropriate format required by the model. It abstracts away the complexity of vision processing, letting developers focus on building applications rather than handling the intricacies of visual data preparation.

For information about how these utilities are used in the inference pipeline, see [Usage](#4). For details about the model architecture that processes these visual inputs, see [Model Architecture](#2).

## Package Overview

```mermaid
graph TD
    [qwen_vl_utils_Package] --> [Vision_Processing_Functions]
    [Vision_Processing_Functions] --> [fetch_image]
    [Vision_Processing_Functions] --> [fetch_video]
    [Vision_Processing_Functions] --> [process_vision_info]
    [Vision_Processing_Functions] --> [smart_resize]
    [Vision_Processing_Functions] --> [extract_vision_info]
    
    [Input_Sources] --> [Vision_Processing_Functions]
    [Input_Sources] --> [Local_Files]
    [Input_Sources] --> [URLs]
    [Input_Sources] --> [Base64_encoded]
    [Input_Sources] --> [PIL_Image_Objects]
    
    [Output_Formats] --> [Processed_Images]
    [Output_Formats] --> [Processed_Videos]
    [Output_Formats] --> [Video_Parameters]
```

The `qwen-vl-utils` package provides a concise set of functions that handle different types of visual inputs, process them according to model requirements, and convert them into formats suitable for the Qwen-VL series.

Sources:
- [qwen-vl-utils/README.md:1-4]()
- [qwen-vl-utils/pyproject.toml:1-15]()
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py:1-7]()

## Core Functions

The package centers around several key functions that work together to process visual information:

| Function | Purpose |
|----------|---------|
| `process_vision_info()` | Main function that extracts and processes visual content from messages [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-285]() |
| `fetch_image()` | Retrieves and processes images from various sources, including resizing [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]() |
| `fetch_video()` | Retrieves and processes videos from files or frame collections [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:182-205]() |
| `smart_resize()` | Intelligently resizes visual content to optimal dimensions based on token limits [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]() |
| `extract_vision_info()` | Low-level utility to parse media URLs and types from message lists [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:287-313]() |

### Processing Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PVI as "process_vision_info()"
    participant FI as "fetch_image()"
    participant FV as "fetch_video()"
    participant SR as "smart_resize()"
    participant Proc as "AutoProcessor"
    participant Model as "Qwen2_5_VLForConditionalGeneration"
    
    App->>PVI: messages
    PVI->>FI: Extract image references
    FI->>SR: Raw images
    SR->>FI: Resized dimensions
    FI->>PVI: Processed PIL.Image
    
    PVI->>FV: Extract video references
    FV->>SR: Video frames
    SR->>FV: Resized dimensions
    FV->>PVI: Processed TCHW Tensors
    
    PVI->>App: images, videos, video_kwargs
    App->>Proc: text, images, videos, video_kwargs
    Proc->>Model: model inputs
    Model->>App: generated response
```

This diagram illustrates how the functions in `qwen-vl-utils` work together to process visual content before it's passed to the model. For Qwen2.5-VL and Qwen3-VL, `process_vision_info` returns additional `video_kwargs` such as `video_grid_thw` for temporal grounding [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:277-284]().

Sources:
- [qwen-vl-utils/README.md:16-50]()
- [qwen-vl-utils/README.md:86-94]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-285]()

## Supported Input Formats

The package is designed to handle visual inputs from a variety of sources:

### Image Inputs
- Local file paths (`file:///path/to/your/image.jpg`)
- URLs (`http://path/to/your/image.jpg`)
- Base64-encoded images (`data:image;base64,/9j/...`)
- PIL Image objects (`PIL.Image.Image`)
- Custom dimensions via parameters (`resized_height`, `resized_width`)

### Video Inputs
- Local video files (`file:///path/to/video1.mp4`)
- Collections of frame images (`["file:///path/to/frame1.jpg", "file:///path/to/frame2.jpg"]`)
- Customization options:
  - Frame rate (`fps`) or specific frame count (`nframes`) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()
  - Frame dimensions (`resized_height`, `resized_width`)
  - Maximum video tokens (configurable via `VIDEO_MAX_PIXELS` environment variable) [qwen-vl-utils/README.md:59-61]()

Sources:
- [qwen-vl-utils/README.md:20-40]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-120]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()

## Integration with the Model Pipeline

```mermaid
graph TD
    [User_Messages] --> [process_vision_info]
    [process_vision_info] --> [Processed_Images]
    [process_vision_info] --> [Processed_Videos]
    [process_vision_info] --> [video_kwargs]
    
    [Chat_Template] --> [Text_Input]
    
    [Processed_Images] --> [AutoProcessor]
    [Processed_Videos] --> [AutoProcessor]
    [video_kwargs] --> [AutoProcessor]
    [Text_Input] --> [AutoProcessor]
    
    [AutoProcessor] --> [Model_Inputs]
    [Model_Inputs] --> [Qwen2_5_VLForConditionalGeneration]
    [Qwen2_5_VLForConditionalGeneration] --> [Generated_Response]
```

The `process_vision_info()` function extracts and processes visual information from the user's messages, while the processor's `apply_chat_template()` method prepares the text. The processed visual and textual information is then combined by the `AutoProcessor` to create the inputs for the model.

Sources:
- [qwen-vl-utils/README.md:86-94]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-285]()

## Dependencies

The package maintains minimal core dependencies to ensure lightweight integration:

| Dependency | Purpose |
|------------|---------|
| `requests` | Fetching images and videos from URLs |
| `pillow` | Image processing and manipulation |
| `av` | Audio/video processing library |
| `packaging` | Package version and metadata handling |
| `decord` (optional) | Enhanced video processing capabilities [qwen-vl-utils/pyproject.toml:35-38]() |

Development dependencies managed via `rye` include `torch` and `torchvision` for tensor operations [qwen-vl-utils/pyproject.toml:44-49]().

Sources:
- [qwen-vl-utils/pyproject.toml:8-13]()
- [qwen-vl-utils/pyproject.toml:44-49]()

## Installation

The package can be installed via pip:

```bash
pip install qwen-vl-utils
```

It requires Python 3.8 or higher [qwen-vl-utils/pyproject.toml:15]() and is currently in Beta development status (version 0.0.14) [qwen-vl-utils/pyproject.toml:3]().

Sources:
- [qwen-vl-utils/README.md:5-9]()
- [qwen-vl-utils/pyproject.toml:2-3]()
- [qwen-vl-utils/pyproject.toml:15]()

## Position in System Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        [Web_Demo]
        [API_Service]
        [Cookbooks]
    end
    
    subgraph "Processing_Layer_qwen_vl_utils"
        [fetch_image]
        [fetch_video] 
        [process_vision_info]
        [smart_resize]
    end
    
    subgraph "Model Layer"
        [AutoProcessor]
        [Qwen_VL_Model]
    end
    
    [Web_Demo] --> [process_vision_info]
    [API_Service] --> [process_vision_info]
    [Cookbooks] --> [process_vision_info]
    
    [process_vision_info] --> [AutoProcessor]
    [AutoProcessor] --> [Qwen_VL_Model]
```

The Vision Processing Utilities serve as a critical middleware component. All user interfaces rely on these utilities to prepare visual inputs (like resizing via `smart_resize` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]()) before they reach the model layer.

Sources:
- [qwen-vl-utils/README.md:1-125]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:1-313]()

## Further Information

For more detailed information about specific aspects of the Vision Processing Utilities, refer to:

- [Image and Video Processing](#3.1) — Detailed explanation of image and video processing functions, including `smart_resize` and `smart_nframes`.
- [Vision Information Extraction](#3.2) — How to extract and process vision information from conversations using `process_vision_info`.
- [Package Dependencies](#3.3) — Comprehensive list of dependencies, optional backends, and environment management.

---

