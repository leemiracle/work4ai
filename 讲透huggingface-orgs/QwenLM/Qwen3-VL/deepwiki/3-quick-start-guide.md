<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 3 Quick Start Guide · fetched 2026-11-18 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page provides immediately runnable code examples for common use cases with Qwen3-VL models. It demonstrates how to load models, perform basic inference with images and videos, use the processor, and generate responses. For detailed installation instructions and environment setup, see [Installation and Setup](). For comprehensive documentation of the underlying components, see [Core Components]().

The examples below use the Hugging Face Transformers library with models hosted on [Hugging Face Hub](https://huggingface.co/collections/Qwen/qwen3-vl-68d2a7c1b8a8afce4ebd2dbe). Alternative deployment methods are covered in [Deployment]().

## Prerequisites

Ensure you have installed the required dependencies:

```bash
# Qwen3-VL requires transformers >= 4.57.0
pip install "transformers>=4.57.0"

# Optional but recommended for performance
pip install flash-attn --no-build-isolation
pip install qwen-vl-utils==0.0.14
```

**Sources:** [README.md:133-135]()

## Basic Model Loading and Single Image Inference

The minimal workflow involves three steps: loading the model, loading the processor, and performing inference with a properly formatted message structure.

### Loading Model and Processor

```python
from transformers import AutoModelForImageTextToText, AutoProcessor

# Load model with automatic device placement
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-32B-Instruct",
    dtype="auto",
    device_map="auto"
)

# Load corresponding processor
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-32B-Instruct")
```

The `AutoModelForImageTextToText` class automatically selects the appropriate model architecture. The `device_map="auto"` parameter enables automatic multi-GPU distribution for large models.

**Sources:** [README.md:145-160]()

### Single Image Inference

```python
# Construct message with image and text
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg",
            },
            {"type": "text", "text": "Describe this image."},
        ],
    }
]

# Apply chat template and tokenize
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
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, 
    skip_special_tokens=True, 
    clean_up_tokenization_spaces=False
)
print(output_text)
```

**Sources:** [README.md:162-194]()

### Inference Flow Diagram

This diagram bridges the conceptual "Natural Language Space" (User Input) to the "Code Entity Space" (Classes and Methods).

```mermaid
graph TB
    User["User Input<br/>(Image + Text Query)"]
    Messages["messages list<br/>[{'role': 'user', 'content': [...]}]"]
    Processor["AutoProcessor<br/>.apply_chat_template()"]
    ChatTemplate["Chat Template<br/>with vision tokens"]
    Tokenization["Tokenization<br/>+ Vision Processing"]
    ModelInputs["Model Inputs<br/>{input_ids, pixel_values, image_grid_thw}"]
    Model["AutoModelForImageTextToText<br/>.generate()"]
    GeneratedIDs["generated_ids<br/>(token sequences)"]
    Decode["processor.batch_decode()"]
    Output["Generated Text Output"]
    
    User --> Messages
    Messages --> Processor
    Processor --> ChatTemplate
    ChatTemplate --> Tokenization
    Tokenization --> ModelInputs
    ModelInputs --> Model
    Model --> GeneratedIDs
    GeneratedIDs --> Decode
    Decode --> Output
```

**Sources:** [README.md:144-194](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## Working with Different Input Types

The message format supports multiple input types through a standardized content structure. Each message contains a `role` field and a `content` array with typed elements.

### Supported Image Formats

| Format | Example | Use Case |
|--------|---------|----------|
| **Local File** | `"file:///path/to/image.jpg"` | Local development, offline processing |
| **HTTP/HTTPS URL** | `"http://example.com/image.jpg"` | Remote resources, web-hosted images |
| **Base64 Encoded** | `"data:image;base64,/9j/..."` | Embedded images, API payloads |
| **PIL Image Object** | `PIL.Image.open(...)` | In-memory image processing pipelines |

**Sources:** [README.md:441-475](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:101-117]()

### Video Inference

Videos are processed similarly to images but require specifying the video type. Qwen3-VL introduces enhanced temporal modeling via `Text–Timestamp Alignment` [README.md:54-55]().

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "video": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-VL/space_woaudio.mp4",
            },
            {"type": "text", "text": "Describe this video."},
        ],
    }
]

# Processing is identical to image inference
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(model.device)

generated_ids = model.generate(**inputs, max_new_tokens=128)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, 
    skip_special_tokens=True, 
    clean_up_tokenization_spaces=False
)
print(output_text)
```

Video inputs can also be specified as:
- Local file path: `"file:///path/to/video.mp4"`
- List of frame images: `["file:///frame1.jpg", "file:///frame2.jpg", ...]`

**Sources:** [README.md:248-286](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()

### Message Structure Diagram

```mermaid
graph LR
    subgraph MessageFormat["Message Format Structure"]
        Message["message dict"]
        Role["'role': str<br/>user/assistant/system"]
        Content["'content': list"]
        
        Message --> Role
        Message --> Content
        
        subgraph ContentTypes["Content Element Types"]
            TextElement["{'type': 'text',<br/>'text': str}"]
            ImageElement["{'type': 'image',<br/>'image': str/PIL}"]
            VideoElement["{'type': 'video',<br/>'video': str/list}"]
        end
        
        Content --> TextElement
        Content --> ImageElement
        Content --> VideoElement
    end
    
    subgraph ImageSources["Image Source Formats"]
        LocalFile["file:///path/to/file"]
        URL["http(s)://url"]
        Base64["data:image;base64,..."]
        PILImage["PIL.Image.Image object"]
    end
    
    ImageElement --> LocalFile
    ImageElement --> URL
    ImageElement --> Base64
    ImageElement --> PILImage
    
    subgraph VideoSources["Video Source Formats"]
        VideoFile["file:///path/to/video.mp4"]
        VideoURL["http(s)://video_url"]
        FrameList["list of image paths"]
    end
    
    VideoElement --> VideoFile
    VideoElement --> VideoURL
    VideoElement --> VideoFrame["FrameList"]
```

**Sources:** [README.md:162-173](), [README.md:214-224](), [README.md:252-264](), [README.md:441-475](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## Controlling Visual Resolution

The resolution of images and videos directly impacts the number of visual tokens consumed. Qwen3-VL uses `SPATIAL_MERGE_SIZE = 2` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25]().

### Method 1: Processor Configuration

Configure pixel budgets globally through the processor:

```python
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-32B-Instruct")

# Image processor budget
# factor = patch_size * SPATIAL_MERGE_SIZE
processor.image_processor.size = {
    "longest_edge": 1280 * 32 * 32,  # max_pixels
    "shortest_edge": 256 * 32 * 32   # min_pixels
}
```

**Sources:** [README.md:336-410](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-34]()

### Method 2: Per-Input Control with qwen-vl-utils

The `qwen-vl-utils` package provides `smart_resize` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]() and `process_vision_info` for granular control.

```python
from qwen_vl_utils import process_vision_info

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://example.com/image.jpg",
                "min_pixels": 50176,
                "max_pixels": 50176,
            },
            {"type": "text", "text": "Describe this image."},
        ],
    }
]

# Process with qwen-vl-utils
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos = process_vision_info(messages, image_patch_size=16)

# Important: Set do_resize=False
inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    do_resize=False,
    return_tensors="pt"
)
```

For videos, Qwen3-VL requires handling `video_metadata` [README.md:546-554]().

```python
# Process with metadata for Qwen3-VL
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16,
    return_video_kwargs=True,
    return_video_metadata=True
)

if videos is not None:
    videos, video_metadatas = zip(*videos)
    videos, video_metadatas = list(videos), list(video_metadatas)
else:
    video_metadatas = None

inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    video_metadata=video_metadatas,
    return_tensors="pt", 
    do_resize=False,
    **video_kwargs
)
```

**Sources:** [README.md:412-665](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-180]()

## Data Flow Diagram: Vision Processing

This diagram maps the `qwen-vl-utils` logic to the model input preparation.

```mermaid
graph TD
    subgraph VisionProcess["vision_process.py"]
        Fetch["fetch_image() / fetch_video()"]
        SmartResize["smart_resize()"]
        SmartNframes["smart_nframes()"]
        ToRGB["to_rgb()"]
    end
    
    subgraph ProcessorEntity["AutoProcessor"]
        ApplyChat[".apply_chat_template()"]
        Tokenize["Tokenizer"]
    end

    Input["User Message"] --> Fetch
    Fetch --> ToRGB
    ToRGB --> SmartResize
    Fetch --> SmartNframes
    
    SmartResize --> ProcessorCall["processor(..., do_resize=False)"]
    SmartNframes --> ProcessorCall
    Input --> ApplyChat
    ApplyChat --> ProcessorCall
    
    ProcessorCall --> FinalInputs["{pixel_values, video_metadata, ...}"]
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-180](), [README.md:546-560]()

## Performance Optimization

### Flash Attention 2

Flash Attention 2 is highly recommended for handling the native 256K context length [README.md:32]().

```python
import torch
from transformers import AutoModelForImageTextToText

model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-32B-Instruct",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto"
)
```

**Sources:** [README.md:740-762]()

### Model Variants (Dense vs MoE)

Qwen3-VL offers both Dense and MoE architectures [README.md:21](). When using MoE variants (e.g., `Qwen3-VL-30B-A3B`), ensure your environment supports Mixture-of-Experts execution.

**Sources:** [README.md:21-22](), [README.md:65-66]()

---

