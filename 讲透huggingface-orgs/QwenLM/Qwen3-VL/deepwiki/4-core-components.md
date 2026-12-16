<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 4 Core Components · fetched 2026-11-18 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This document provides an overview of the fundamental building blocks of the Qwen3-VL system and how they interact to enable multimodal vision-language processing. It introduces the key classes, functions, and data structures that form the foundation of the system.

For detailed information about specific components, see the following subsections:
- Vision processing utilities: [Vision Processing Pipeline](#4.1)
- Model internals and architecture details: [Model Architecture](#4.2)
- Loading and running inference: [Model Loading and Inference](#4.3)
- Input message structure: [Message Formats and Multimodal Inputs](#4.4)
- Extending to longer contexts: [Context Length Extension](#4.5)

For practical usage examples, see [Quick Start Guide](#3). For deployment options, see [Deployment](#6).

## System Overview

The Qwen3-VL system consists of four primary components that work together in a pipeline:

```mermaid
graph LR
    Input["Raw Inputs<br/>(images, videos, text)"]
    VisionUtils["qwen-vl-utils<br/>process_vision_info"]
    Processor["AutoProcessor<br/>apply_chat_template"]
    Model["AutoModelForImageTextToText<br/>generate()"]
    Output["Generated Text<br/>Structured Output"]
    
    Input --> VisionUtils
    Input --> Processor
    VisionUtils --> Processor
    Processor --> Model
    Model --> Output
```

**Diagram: Core Component Pipeline**

Sources: [README.md:144-194](), [README.md:428-434]()

### Component Responsibilities

| Component | Primary Classes/Functions | Purpose |
|-----------|---------------------------|---------|
| **Vision Processing** | `process_vision_info()`, `fetch_image()`, `fetch_video()`, `smart_resize()` | Standardizes visual inputs, handles resizing, frame sampling |
| **Text Processing** | `AutoProcessor.apply_chat_template()`, `AutoProcessor.from_pretrained()` | Applies chat templates, tokenizes text, coordinates multimodal inputs |
| **Model** | `AutoModelForImageTextToText.from_pretrained()`, `model.generate()` | Encodes vision and text, performs multimodal reasoning, generates responses |
| **Message Format** | Dictionary structure with `role`, `content`, `type` keys | Standardizes input format across images, videos, and text |

Sources: [README.md:144-194](), [README.md:428-545](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:186-267]()

## Core Component Interactions

The following diagram shows how the main code entities interact during a typical inference workflow:

```mermaid
sequenceDiagram
    participant User
    participant Messages["messages<br/>(dict structure)"]
    participant QwenVLUtils["qwen_vl_utils<br/>process_vision_info()"]
    participant AutoProcessor["AutoProcessor<br/>apply_chat_template()"]
    participant Model["AutoModelForImageTextToText<br/>generate()"]
    
    User->>Messages: "Create message dict<br/>with image/video/text"
    User->>QwenVLUtils: "process_vision_info(messages)"
    QwenVLUtils-->>User: "images, videos, video_kwargs"
    User->>AutoProcessor: "apply_chat_template(messages)<br/>or processor(text, images, videos)"
    AutoProcessor-->>User: "inputs (input_ids, pixel_values)"
    User->>Model: "model.generate(**inputs)"
    Model-->>User: "generated_ids"
    User->>AutoProcessor: "processor.batch_decode(generated_ids)"
    AutoProcessor-->>User: "output_text"
```

**Diagram: Inference Sequence Flow**

Sources: [README.md:144-194](), [README.md:484-544](), [README.md:614-663]()

## Model Loading

The system uses Hugging Face Transformers' `AutoModelForImageTextToText` class to load Qwen3-VL models. The basic loading pattern is:

```python
from transformers import AutoModelForImageTextToText, AutoProcessor

# Load model with automatic device placement
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct", 
    dtype="auto", 
    device_map="auto"
)

# Load processor for text and vision preprocessing
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-235B-A22B-Instruct")
```

**Key Parameters:**
- `dtype`: Can be `"auto"`, `torch.bfloat16`, `torch.float16`, or other PyTorch dtypes
- `device_map`: Controls device placement. `"auto"` enables automatic multi-GPU distribution
- `attn_implementation`: Can be set to `"flash_attention_2"` for optimized attention (requires compatible hardware)

Sources: [README.md:144-160](), [README.md:752-761]()

## Message Format Structure

Qwen3-VL uses a structured message format that supports interleaved text, images, and videos:

```mermaid
graph TB
    Messages["messages<br/>(list of dicts)"]
    Message["message dict"]
    Role["'role': 'user'/'assistant'/'system'"]
    Content["'content': list"]
    
    ContentItem["content item (dict)"]
    TypeImage["'type': 'image'"]
    TypeVideo["'type': 'video'"]
    TypeText["'type': 'text'"]
    
    ImageData["'image': url/path/base64"]
    VideoData["'video': url/path/frames"]
    TextData["'text': string"]
    
    Metadata["Optional metadata:<br/>min_pixels, max_pixels<br/>fps, resized_height, etc."]
    
    Messages --> Message
    Message --> Role
    Message --> Content
    Content --> ContentItem
    ContentItem --> TypeImage
    ContentItem --> TypeVideo
    ContentItem --> TypeText
    
    TypeImage --> ImageData
    TypeVideo --> VideoData
    TypeText --> TextData
    
    ImageData --> Metadata
    VideoData --> Metadata
```

**Diagram: Message Format Structure**

Sources: [README.md:162-173](), [README.md:214-245](), [README.md:446-475](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-121]()

### Example Message Structures

**Single Image:**
```python
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "https://example.com/image.jpg"},
        {"type": "text", "text": "Describe this image."}
    ]
}]
```

**Multiple Images:**
```python
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "file:///path/to/image1.jpg"},
        {"type": "image", "image": "file:///path/to/image2.jpg"},
        {"type": "text", "text": "Compare these images."}
    ]
}]
```

**Video:**
```python
messages = [{
    "role": "user",
    "content": [
        {
            "type": "video",
            "video": "https://example.com/video.mp4",
            "min_pixels": 4 * 32 * 32,
            "max_pixels": 256 * 32 * 32
        },
        {"type": "text", "text": "Describe this video."}
    ]
}]
```

Sources: [README.md:162-173](), [README.md:252-265](), [README.md:591-606](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:168-185]()

## Processor Workflow

The `AutoProcessor` coordinates tokenization and vision processing through its `apply_chat_template()` method:

```mermaid
graph TB
    Messages["messages (list)"]
    ApplyTemplate["processor.apply_chat_template()"]
    
    ChatTemplate["Chat Template Application"]
    Tokenization["Text Tokenization"]
    ImageProcess["Image Processing<br/>image_processor"]
    VideoProcess["Video Processing<br/>video_processor"]
    
    InputIDs["input_ids"]
    AttentionMask["attention_mask"]
    PixelValues["pixel_values"]
    ImageGrid["image_grid_thw"]
    VideoGrid["video_grid_thw"]
    
    Inputs["inputs dict"]
    
    Messages --> ApplyTemplate
    ApplyTemplate --> ChatTemplate
    ChatTemplate --> Tokenization
    ChatTemplate --> ImageProcess
    ChatTemplate --> VideoProcess
    
    Tokenization --> InputIDs
    Tokenization --> AttentionMask
    ImageProcess --> PixelValues
    ImageProcess --> ImageGrid
    VideoProcess --> PixelValues
    VideoProcess --> VideoGrid
    
    InputIDs --> Inputs
    AttentionMask --> Inputs
    PixelValues --> Inputs
    ImageGrid --> Inputs
    VideoGrid --> Inputs
```

**Diagram: AutoProcessor Processing Flow**

Sources: [README.md:176-183](), [README.md:226-234](), [README.md:314-322]()

### Processor Configuration

The processor provides control over visual token budgets:

**Image Processor Configuration:**
```python
processor.image_processor.size = {
    "longest_edge": 1280*32*32,  # max_pixels for images
    "shortest_edge": 256*32*32   # min_pixels for images
}
```

**Video Processor Configuration:**
```python
processor.video_processor.size = {
    "longest_edge": 16384*32*32,  # max total pixels for video
    "shortest_edge": 256*32*32    # min total pixels for video
}
```

**Frame Sampling:**
```python
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt",
    fps=4  # Control video frame sampling rate
)
```

Sources: [README.md:337-409](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-35]()

## Vision Processing with qwen-vl-utils

The `qwen-vl-utils` package provides preprocessing functions that work alongside or independently of the processor:

```mermaid
graph TB
    Messages["messages"]
    ProcessVision["process_vision_info()"]
    
    FetchImage["fetch_image()"]
    FetchVideo["fetch_video()"]
    SmartResize["smart_resize()"]
    
    LoadImage["Load from<br/>URL/path/base64"]
    LoadVideo["Load video<br/>Sample frames"]
    ResizeLogic["Maintain aspect ratio<br/>Round to patch size"]
    
    ImageTensors["image tensors"]
    VideoTensors["video tensors<br/>+ video_metadata"]
    VideoKwargs["video_kwargs"]
    
    Messages --> ProcessVision
    ProcessVision --> FetchImage
    ProcessVision --> FetchVideo
    
    FetchImage --> LoadImage
    FetchImage --> SmartResize
    FetchVideo --> LoadVideo
    FetchVideo --> SmartResize
    
    LoadImage --> ResizeLogic
    LoadVideo --> ResizeLogic
    
    ResizeLogic --> ImageTensors
    ResizeLogic --> VideoTensors
    ProcessVision --> VideoKwargs
```

**Diagram: qwen-vl-utils Processing Pipeline**

### Key Functions

**`process_vision_info(messages, image_patch_size=16, return_video_kwargs=True, return_video_metadata=True)`**

Main entry point for vision processing. Returns:
- `images`: List of processed image tensors
- `videos`: List of tuples `(video_tensor, video_metadata)` for Qwen3-VL
- `video_kwargs`: Dictionary with video processing parameters

**Important Parameters:**
- `image_patch_size`: Set to `14` for Qwen2.5-VL, `16` for Qwen3-VL
- `return_video_metadata`: Must be `True` for Qwen3-VL to return video metadata

Sources: [README.md:412-434](), [README.md:484-544](), [README.md:614-663](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

### Usage Pattern with qwen-vl-utils

```python
from qwen_vl_utils import process_vision_info

# Process vision info from messages
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16,
    return_video_kwargs=True, 
    return_video_metadata=True
)

# Split videos and metadata for Qwen3-VL
if videos is not None:
    videos, video_metadatas = zip(*videos)
    videos, video_metadatas = list(videos), list(video_metadatas)
else:
    video_metadatas = None

# Pass to processor with do_resize=False (already resized by qwen-vl-utils)
inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    video_metadata=video_metadatas,
    do_resize=False,
    return_tensors="pt",
    **video_kwargs
)
```

Sources: [README.md:639-652]()

## Model Generation

The `generate()` method produces output from the model:

```python
# Prepare inputs
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(model.device)

# Generate response
generated_ids = model.generate(**inputs, max_new_tokens=128)

# Decode output (trim input tokens)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, 
    skip_special_tokens=True, 
    clean_up_tokenization_spaces=False
)
```

**Common Generation Parameters:**
- `max_new_tokens`: Maximum number of tokens to generate
- `temperature`: Controls randomness (0.0 = deterministic)
- `top_p`: Nucleus sampling threshold
- `top_k`: Top-k sampling parameter
- `repetition_penalty`: Penalizes repeated tokens

Sources: [README.md:185-193](), [README.md:400-408]()

## Model Variants

The repository supports multiple model architectures across different size scales:

| Model Series | Sizes Available | Editions | Key Features |
|--------------|-----------------|----------|--------------|
| **Qwen3-VL Dense** | 2B, 4B, 8B, 32B | Instruct, Thinking | Standard transformer architecture |
| **Qwen3-VL MoE** | 30B-A3B, 235B-A22B | Instruct, Thinking | Mixture-of-Experts for efficiency |
| **Qwen2.5-VL** | 3B, 7B, 32B, 72B | Instruct | Previous generation |
| **Qwen2-VL** | 2B, 7B, 72B | Instruct | Earlier generation |

**Naming Convention:**
- Format: `Qwen3-VL-{size}-{edition}`
- MoE models: `Qwen3-VL-{total_params}-A{active_params}-{edition}`
  - Example: `Qwen3-VL-235B-A22B-Instruct` has 235B total parameters, 22B active per token

**Editions:**
- **Instruct**: Optimized for following instructions and general use
- **Thinking**: Enhanced reasoning with chain-of-thought capabilities

Sources: [README.md:16-21](), [README.md:43-55](), [README.md:63-66]()

## Device Management

The system supports flexible device placement:

```mermaid
graph TB
    DeviceMap["device_map parameter"]
    
    Auto["'auto'<br/>Automatic distribution"]
    SingleGPU["'cuda:0'<br/>Single GPU"]
    CPUFallback["'cpu'<br/>CPU inference"]
    Custom["dict mapping<br/>Custom placement"]
    
    MultiGPU["Multi-GPU<br/>Model sharding"]
    SingleDevice["Single device<br/>Full model"]
    SlowInference["Slow inference<br/>No GPU acceleration"]
    ManualControl["Manual layer<br/>distribution"]
    
    DeviceMap --> Auto
    DeviceMap --> SingleGPU
    DeviceMap --> CPUFallback
    DeviceMap --> Custom
    
    Auto --> MultiGPU
    SingleGPU --> SingleDevice
    CPUFallback --> SlowInference
    Custom --> ManualControl
```

**Diagram: Device Placement Options**

**Example configurations:**

```python
# Automatic multi-GPU distribution
model = AutoModelForImageTextToText.from_pretrained(
    model_name, 
    device_map="auto"
)

# Single GPU
model = AutoModelForImageTextToText.from_pretrained(
    model_name, 
    device_map="cuda:0"
)

# Move inputs to model device
inputs = inputs.to(model.device)
```

Sources: [README.md:144-160](), [README.md:183-184]()

## Flash Attention Integration

Flash Attention 2 provides optimized attention computation:

```python
import torch
from transformers import AutoModelForImageTextToText

# Load with Flash Attention 2
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto"
)
```

**Requirements:**
- Flash Attention 2 library: `pip install -U flash-attn --no-build-isolation`
- Compatible hardware (see flash-attention documentation)
- Model dtype must be `torch.float16` or `torch.bfloat16`

**Benefits:**
- Reduced memory usage, especially with multiple images or videos
- Faster inference speed
- Better scaling for long sequences

Sources: [README.md:152-158](), [README.md:740-761]()

## Batch Processing

The system supports batch inference for processing multiple requests simultaneously:

```python
# Set padding side for batch generation
processor.tokenizer.padding_side = 'left'

# Multiple message conversations
messages1 = [{"role": "user", "content": [...]}]
messages2 = [{"role": "user", "content": [...]}]
messages = [messages1, messages2]

# Process batch with padding
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt",
    padding=True  # Required for batch processing
)
inputs = inputs.to(model.device)

# Batch generation
generated_ids = model.generate(**inputs, max_new_tokens=128)
```

**Key Considerations:**
- Set `padding_side='left'` for generation tasks
- Enable `padding=True` in processor
- All sequences padded to same length
- Batch processing improves throughput but requires more memory

Sources: [README.md:288-333]()

## Component Dependencies

```mermaid
graph TB
    subgraph "External Libraries"
        Transformers["transformers>=4.57.0"]
        PyTorch["torch"]
        PIL["Pillow"]
        QwenUtils["qwen-vl-utils"]
    end
    
    subgraph "Core Components"
        AutoModel["AutoModelForImageTextToText"]
        AutoProc["AutoProcessor"]
        ProcessVision["process_vision_info"]
    end
    
    subgraph "Optional Acceleration"
        FlashAttn["flash-attn"]
        Decord["decord"]
        TorchCodec["torchcodec"]
    end
    
    Transformers --> AutoModel
    Transformers --> AutoProc
    PyTorch --> AutoModel
    QwenUtils --> ProcessVision
    PIL --> ProcessVision
    
    FlashAttn -.->|"attn_implementation='flash_attention_2'"| AutoModel
    Decord -.->|"faster video loading"| ProcessVision
    TorchCodec -.->|"video backend"| ProcessVision
```

**Diagram: Component Dependencies**

**Required:**
- `transformers>=4.57.0`: Core model and processor classes
- `torch`: PyTorch framework
- `qwen-vl-utils`: Vision preprocessing utilities [qwen-vl-utils/pyproject.toml:2-13]()
- `Pillow`: Image loading and processing [qwen-vl-utils/pyproject.toml:10]()

**Optional but Recommended:**
- `flash-attn`: Optimized attention computation
- `decord` or `torchcodec`: Faster video decoding [qwen-vl-utils/pyproject.toml:36-38](), [docker/Dockerfile-qwen3vl-cu128:8]()
- `accelerate`: Multi-GPU distribution [docker/Dockerfile-qwen3vl-cu128:11]()

Sources: [README.md:133-135](), [README.md:416-419](), [README.md:667-685](), [docker/Dockerfile-qwen3vl-cu128:5-11](), [qwen-vl-utils/pyproject.toml:8-13]()

---

