<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 4 Prompt Extension · fetched 2026-11-19 -->

# Prompt Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/prompt_extend.py](wan/utils/prompt_extend.py)

</details>



The Prompt Extension system in Wan2.1 provides automatic enhancement of user prompts to improve video generation quality. It transforms simple, brief prompts into detailed, expressive descriptions that produce better results from the video generation models. The system supports both cloud-based and local model implementations, with specialized handling for text-only and vision-language scenarios.

For information about the core generation models that use these enhanced prompts, see [Core Generation Models](#6). For details on command-line usage of prompt extension features, see [Command Line Interface](#3).

## System Overview

The prompt extension system consists of two primary implementations that share a common interface but use different underlying technologies for prompt enhancement.

### Architecture Diagram

```mermaid
graph TB
    subgraph "User Input"
        USER_PROMPT["User Prompt"]
        INPUT_IMAGES["Input Images (Optional)"]
        LANG_PREF["Language Preference"]
    end
    
    subgraph "PromptExpander Interface"
        BASE_EXPANDER["PromptExpander"]
        DECIDE_PROMPT["decide_system_prompt()"]
        CALL_METHOD["__call__()"]
    end
    
    subgraph "DashScope Implementation"
        DASHSCOPE_EXPANDER["DashScopePromptExpander"]
        DASHSCOPE_EXTEND["extend()"]
        DASHSCOPE_EXTEND_IMG["extend_with_img()"]
        DASHSCOPE_API["DashScope API"]
    end
    
    subgraph "Local Qwen Implementation"
        QWEN_EXPANDER["QwenPromptExpander"]
        QWEN_EXTEND["extend()"]
        QWEN_EXTEND_IMG["extend_with_img()"]
        QWEN_MODELS["Local Qwen Models"]
    end
    
    subgraph "System Prompts"
        LM_ZH_SYS["LM_ZH_SYS_PROMPT"]
        LM_EN_SYS["LM_EN_SYS_PROMPT"]
        VL_ZH_SYS["VL_ZH_SYS_PROMPT"]
        VL_EN_SYS["VL_EN_SYS_PROMPT"]
        VL_ZH_MULTI["VL_ZH_SYS_PROMPT_FOR_MULTI_IMAGES"]
        VL_EN_MULTI["VL_EN_SYS_PROMPT_FOR_MULTI_IMAGES"]
    end
    
    subgraph "Output"
        PROMPT_OUTPUT["PromptOutput"]
        ENHANCED_PROMPT["Enhanced Prompt"]
        STATUS["Status & Metadata"]
    end
    
    USER_PROMPT --> CALL_METHOD
    INPUT_IMAGES --> CALL_METHOD
    LANG_PREF --> DECIDE_PROMPT
    
    BASE_EXPANDER --> DASHSCOPE_EXPANDER
    BASE_EXPANDER --> QWEN_EXPANDER
    
    CALL_METHOD --> DASHSCOPE_EXTEND
    CALL_METHOD --> DASHSCOPE_EXTEND_IMG
    CALL_METHOD --> QWEN_EXTEND
    CALL_METHOD --> QWEN_EXTEND_IMG
    
    DASHSCOPE_EXTEND --> DASHSCOPE_API
    DASHSCOPE_EXTEND_IMG --> DASHSCOPE_API
    QWEN_EXTEND --> QWEN_MODELS
    QWEN_EXTEND_IMG --> QWEN_MODELS
    
    DECIDE_PROMPT --> LM_ZH_SYS
    DECIDE_PROMPT --> LM_EN_SYS
    DECIDE_PROMPT --> VL_ZH_SYS
    DECIDE_PROMPT --> VL_EN_SYS
    DECIDE_PROMPT --> VL_ZH_MULTI
    DECIDE_PROMPT --> VL_EN_MULTI
    
    DASHSCOPE_EXTEND --> PROMPT_OUTPUT
    DASHSCOPE_EXTEND_IMG --> PROMPT_OUTPUT
    QWEN_EXTEND --> PROMPT_OUTPUT
    QWEN_EXTEND_IMG --> PROMPT_OUTPUT
    
    PROMPT_OUTPUT --> ENHANCED_PROMPT
    PROMPT_OUTPUT --> STATUS
```

Sources: [wan/utils/prompt_extend.py:1-648]()

## Core Components

### Base Classes and Interfaces

The system is built around a common interface that handles different modes of prompt enhancement:

- `PromptExpander` - Base class defining the interface for prompt expansion
- `PromptOutput` - Data class containing enhancement results and metadata
- `decide_system_prompt()` - Method that selects appropriate system prompts based on language and vision requirements

### System Prompt Selection Logic

```mermaid
graph LR
    subgraph "Input Flags"
        ZH_FLAG["Chinese Language (zh)"]
        VL_FLAG["Vision-Language (is_vl)"]
        MULTI_FLAG["Multiple Images"]
    end
    
    subgraph "Binary Encoding"
        TASK_TYPE["task_type = zh + (is_vl << 1) + (multi_images << 2)"]
    end
    
    subgraph "SYSTEM_PROMPT_TYPES Mapping"
        TYPE_000["0 (000): LM_EN_SYS_PROMPT"]
        TYPE_001["1 (001): LM_ZH_SYS_PROMPT"]
        TYPE_010["2 (010): VL_EN_SYS_PROMPT"]
        TYPE_011["3 (011): VL_ZH_SYS_PROMPT"]
        TYPE_110["6 (110): VL_EN_SYS_PROMPT_FOR_MULTI_IMAGES"]
        TYPE_111["7 (111): VL_ZH_SYS_PROMPT_FOR_MULTI_IMAGES"]
    end
    
    ZH_FLAG --> TASK_TYPE
    VL_FLAG --> TASK_TYPE
    MULTI_FLAG --> TASK_TYPE
    
    TASK_TYPE --> TYPE_000
    TASK_TYPE --> TYPE_001
    TASK_TYPE --> TYPE_010
    TASK_TYPE --> TYPE_011
    TASK_TYPE --> TYPE_110
    TASK_TYPE --> TYPE_111
```

Sources: [wan/utils/prompt_extend.py:142-149](), [wan/utils/prompt_extend.py:183-187]()

### DashScope Implementation

The `DashScopePromptExpander` class provides cloud-based prompt enhancement using Alibaba's DashScope API:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `api_key` | Authentication for DashScope API | Set via parameter or `DASH_API_KEY` environment variable |
| `model_name` | Model selection | Default: `qwen-plus` (text), `qwen-vl-max` (vision) |
| `max_image_size` | Image processing limit | Default: 512×512 pixels |
| `retry_times` | Failure recovery | Default: 4 retry attempts |

**Key Methods:**
- `extend()` - Text-only prompt enhancement [wan/utils/prompt_extend.py:252-286]()
- `extend_with_img()` - Vision-language prompt enhancement [wan/utils/prompt_extend.py:288-361]()

### Local Qwen Implementation

The `QwenPromptExpander` class provides local model-based prompt enhancement:

| Model Name | Hugging Face Path | Purpose |
|------------|------------------|---------|
| `QwenVL2.5_3B` | `Qwen/Qwen2.5-VL-3B-Instruct` | Vision-language (lightweight) |
| `QwenVL2.5_7B` | `Qwen/Qwen2.5-VL-7B-Instruct` | Vision-language (balanced) |
| `Qwen2.5_3B` | `Qwen/Qwen2.5-3B-Instruct` | Text-only (lightweight) |
| `Qwen2.5_7B` | `Qwen/Qwen2.5-7B-Instruct` | Text-only (balanced) |
| `Qwen2.5_14B` | `Qwen/Qwen2.5-14B-Instruct` | Text-only (high-quality) |

**Key Methods:**
- `extend()` - Text-only enhancement using local models [wan/utils/prompt_extend.py:433-462]()
- `extend_with_img()` - Vision-language enhancement with image processing [wan/utils/prompt_extend.py:464-523]()

Sources: [wan/utils/prompt_extend.py:365-371](), [wan/utils/prompt_extend.py:373-431]()

## System Prompts

The system uses carefully crafted prompts to guide the enhancement process. Each prompt is designed for specific scenarios:

### Language Model Prompts

**Chinese System Prompt (`LM_ZH_SYS_PROMPT`):**
- Targets 80-100 character enhanced prompts
- Emphasizes natural motion and camera movements
- Preserves original meaning while adding visual details
- Includes style guidance for appropriate visual aesthetics

**English System Prompt (`LM_EN_SYS_PROMPT`):**
- Similar structure to Chinese version
- Adapted for English language output
- Maintains same enhancement principles

### Vision-Language Prompts

**Image-Enhanced Prompts (`VL_ZH_SYS_PROMPT`, `VL_EN_SYS_PROMPT`):**
- Analyzes input images for style and content
- Integrates image details with text prompts
- Emphasizes photo-specific elements (clothing, backgrounds, poses)

**Multi-Image Prompts (`VL_ZH_SYS_PROMPT_FOR_MULTI_IMAGES`, `VL_EN_SYS_PROMPT_FOR_MULTI_IMAGES`):**
- Handles first-frame and last-frame image pairs
- Emphasizes potential transitions and movements
- Includes camera movement descriptions

Sources: [wan/utils/prompt_extend.py:23-40](), [wan/utils/prompt_extend.py:41-56](), [wan/utils/prompt_extend.py:59-77](), [wan/utils/prompt_extend.py:79-97]()

## Usage Patterns

### Basic Text Enhancement

```python
# DashScope API usage
expander = DashScopePromptExpander(model_name="qwen-plus")
result = expander(prompt="A cat sitting", tar_lang="zh")

# Local Qwen model usage
expander = QwenPromptExpander(model_name="Qwen2.5_14B", device=0)
result = expander(prompt="A cat sitting", tar_lang="en")
```

### Vision-Language Enhancement

```python
# Single image enhancement
expander = DashScopePromptExpander(model_name="qwen-vl-max", is_vl=True)
result = expander(prompt="A person walking", image="path/to/image.jpg", tar_lang="zh")

# Multiple image enhancement (for frame interpolation)
images = ["first_frame.jpg", "last_frame.jpg"]
result = expander(prompt="Camera movement", image=images, tar_lang="zh")
```

### Data Flow for Enhancement Process

```mermaid
sequenceDiagram
    participant USER as "User"
    participant EXPANDER as "PromptExpander"
    participant PROCESSOR as "Image Processor"
    participant MODEL as "LLM/VLM"
    participant OUTPUT as "PromptOutput"
    
    USER->>EXPANDER: "prompt, image, tar_lang"
    EXPANDER->>EXPANDER: "decide_system_prompt()"
    
    alt Has Images
        EXPANDER->>PROCESSOR: "process images"
        PROCESSOR->>PROCESSOR: "resize, convert format"
        PROCESSOR-->>EXPANDER: "processed images"
        EXPANDER->>MODEL: "extend_with_img()"
    else Text Only
        EXPANDER->>MODEL: "extend()"
    end
    
    MODEL->>MODEL: "generate enhanced prompt"
    MODEL-->>EXPANDER: "enhanced text"
    EXPANDER->>OUTPUT: "create PromptOutput"
    OUTPUT-->>USER: "enhanced prompt + metadata"
```

Sources: [wan/utils/prompt_extend.py:189-210](), [wan/utils/prompt_extend.py:297-353]()

## Configuration and Environment

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `DASH_API_KEY` | DashScope API authentication | Required for DashScope usage |
| `DASH_API_URL` | DashScope API endpoint | `https://dashscope.aliyuncs.com/api/v1` |

### Model Configuration

**DashScope Models:**
- Text enhancement: `qwen-plus`
- Vision-language: `qwen-vl-max`

**Local Qwen Models:**
- Memory requirements vary by model size
- Support for AWQ quantized versions for reduced memory usage
- Flash Attention 2 support for improved performance

### Hardware Requirements

**Local Qwen Models (VRAM Requirements):**
- `Qwen2.5-3B-Instruct`: ~6GB VRAM
- `Qwen2.5-7B-Instruct`: ~14GB VRAM  
- `Qwen2.5-14B-Instruct`: ~29GB VRAM
- `Qwen2.5-VL-3B-Instruct`: ~9GB VRAM
- `Qwen2.5-VL-7B-Instruct`: ~15GB VRAM
- AWQ quantized versions: ~50% memory reduction

Sources: [wan/utils/prompt_extend.py:234-245](), [wan/utils/prompt_extend.py:534-535](), [wan/utils/prompt_extend.py:569-571]()

## Error Handling and Reliability

The system includes comprehensive error handling:

- **Retry Logic**: DashScope requests retry up to 4 times on failure
- **Fallback Behavior**: Returns original prompt with error status on complete failure
- **Device Management**: Automatic GPU/CPU memory management for local models
- **Image Processing**: Automatic image resizing and format conversion

The `PromptOutput` class provides detailed status information including success/failure status, original and enhanced prompts, seed values, and error messages for debugging.

Sources: [wan/utils/prompt_extend.py:152-162](), [wan/utils/prompt_extend.py:261-286](), [wan/utils/prompt_extend.py:336-361]()

---

