<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VL · page 3 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [TUTORIAL.md](TUTORIAL.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)

</details>



This guide provides a comprehensive introduction to setting up and using the Qwen-VL vision-language models. This page covers environment setup, installation, basic usage, and advanced features. For information about fine-tuning models, see [Fine-tuning](#5), for evaluating model performance, see [Evaluation](#4), and for deployment options, see [Deployment](#6).

## System Requirements

Before using Qwen-VL, ensure your system meets the following requirements:

| Requirement | Version |
|-------------|---------|
| Python      | 3.8 and above |
| PyTorch     | 1.12 and above (2.0+ recommended) |
| CUDA        | 11.4 and above (for GPU users) |

Sources: [README.md:650-655]()

## Installation

To set up the environment and install the required packages, run the following command:

```bash
pip install -r requirements.txt
```

This will install all the necessary dependencies for using Qwen-VL and Qwen-VL-Chat.

Sources: [README.md:663-664]()

## Qwen-VL Inference Pipeline

The diagram below illustrates how data flows through the Qwen-VL system during inference:

```mermaid
graph TD
    UserInput["User Input (Text + Images)"] --> Tokenizer["tokenizer.from_list_format()"]
    Tokenizer --> FormattedInput["Formatted Input"]
    FormattedInput --> Model["model.chat() / model.generate()"]
    Model --> Response["Text Response"]
    Response --> BBoxOutput["tokenizer.draw_bbox_on_latest_picture()"]
    BBoxOutput --> VisualOutput["Visual Output with Bounding Boxes"]
```

Sources: [README.md:670-672]()

## Model Architecture

Qwen-VL's architecture combines vision and language processing capabilities:

```mermaid
graph LR
    subgraph "QwenVLModel"
        QwenLLM["Qwen-7B LLM"] --> CrossAttn["Cross-Attention Layer"]
        VitBigG["OpenClip ViT-bigG"] --> CrossAttn
        CrossAttn --> OutputLayer["Output Layer"]
    end
    
    ImageInput["Image Input"] --> VisualEncoder["Visual Encoder"]
    TextInput["Text Input"] --> TextEncoder["Text Encoder"]
    
    VisualEncoder --> VitBigG
    TextEncoder --> QwenLLM
    
    OutputLayer --> Response["Response Text/Bounding Boxes"]
```

Sources: [README.md:169-170]()

## Basic Usage

### Model Initialization

#### Using Hugging Face Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig
import torch

# Optional: set seed for reproducibility
torch.manual_seed(1234)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL-Chat", trust_remote_code=True)

# Initialize model (GPU)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat", 
    device_map="cuda", 
    trust_remote_code=True
).eval()

# Set generation config
model.generation_config = GenerationConfig.from_pretrained(
    "Qwen/Qwen-VL-Chat", 
    trust_remote_code=True
)
```

#### Using ModelScope

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

model_id = 'qwen/Qwen-VL-Chat'
revision = 'v1.0.0'

# Download model
model_dir = snapshot_download(model_id, revision=revision)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir

# Initialize model
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:673-785](), [TUTORIAL.md:7-19]()

### Single-Image Query

To process a single image with a text query:

```python
# Prepare input with image and text
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},  # Local path or URL
    {'text': 'What is in this image?'},
])

# Get response from model
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [README.md:694-702](), [TUTORIAL.md:31-39]()

### Using Base Model (Qwen-VL)

If you want to use the base Qwen-VL model instead of the chat model:

```python
# Initialize base model
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-VL", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL", 
    device_map="cuda", 
    trust_remote_code=True
).eval()

# Prepare input
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'Generate the caption in English with grounding:'},
])

# Generate response
inputs = tokenizer(query, return_tensors='pt')
inputs = inputs.to(model.device)
pred = model.generate(**inputs)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False)
print(response)
```

Sources: [README.md:723-757]()

## Advanced Usage

### Multi-round Conversation

For multi-turn dialogues, pass the conversation history to subsequent calls:

```python
# First round
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'What is in this image?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)

# Second round - follow-up question
query = "Can you describe it in more detail?"
response, history = model.chat(tokenizer, query=query, history=history)
print(response)
```

Sources: [TUTORIAL.md:49-62]()

### Multi-image Input

Qwen-VL-Chat supports multiple images in a single query:

```python
query = tokenizer.from_list_format([
    {'image': 'path/to/image1.jpg'},
    {'image': 'path/to/image2.jpg'},
    {'text': 'What are the differences between these two images?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:129-136](), [README.md:156-158]()

### Object Grounding with Bounding Boxes

Qwen-VL can identify and locate objects in images with bounding boxes:

```python
# Ask model to identify objects
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'Locate the main objects in this image.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)

# Visualize the bounding boxes
image = tokenizer.draw_bbox_on_latest_picture(response, history)
if image:
    image.save('output.jpg')
```

The response will contain bounding box annotations in XML-like format:
```
<ref>object_name</ref><box>(x1,y1),(x2,y2)</box>
```

Sources: [README.md:703-711](), [TUTORIAL.md:166-192]()

### Using Int4 Quantized Model

For improved inference speed and reduced memory usage, you can use the Int4 quantized version:

```python
# Load Int4 quantized model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-VL-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()

# Use the model as usual
query = tokenizer.from_list_format([
    {'image': 'path/to/image.jpg'},
    {'text': 'What is in this image?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Performance comparison between BF16 and Int4 models:

| Model Version | GPU Memory (2048 tokens) | Speed (tokens/s) |
|---------------|--------------------------|------------------|
| BF16          | 22.60GB                  | 28.87            |
| Int4          | 11.82GB                  | 37.79            |

Sources: [README.md:850-898]()

## Special Tokens and Input Format

When preparing inputs for Qwen-VL models, use these special tokens:

| Token      | Description                       |
|------------|-----------------------------------|
| `<img>`    | Start of an image path or URL     |
| `</img>`   | End of an image path or URL       |
| `<ref>`    | Start of a referenced object name |
| `</ref>`   | End of a referenced object name   |
| `<box>`    | Start of bounding box coordinates |
| `</box>`   | End of bounding box coordinates   |

For multi-image inputs, use the format:
```
Picture id: <img>img_path</img>\n{your prompt}
```
where `id` indicates the position of the image in the conversation (starting from 1).

For bounding boxes, coordinates are expressed as:
```
<box>(x1,y1),(x2,y2)</box>
```
where coordinates are normalized to the range [0, 1000).

Sources: [README.md:965-966](), [README.md:952-954]()

## Common Use Cases

Qwen-VL-Chat excels at various vision-language tasks:

1. **Visual Question Answering**: Ask questions about image content
2. **Text Understanding**: Extract and understand text from images
3. **Mathematical Reasoning**: Solve problems using visual information
4. **Multi-Figure Analysis**: Compare and contrast multiple images
5. **Object Detection**: Locate and identify objects with bounding boxes
6. **Multilingual Support**: Process text in multiple languages including English and Chinese

Sources: [TUTORIAL.md:23-94](), [TUTORIAL.md:99-120](), [TUTORIAL.md:123-144](), [TUTORIAL.md:146-194]()

## Troubleshooting

If you encounter issues loading models from Hugging Face, try downloading from ModelScope first:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model to local directory
model_dir = snapshot_download('qwen/Qwen-VL-Chat')

# Load from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="cuda",
    trust_remote_code=True
).eval()
```

For other common issues, see [Troubleshooting and FAQ](#7).

Sources: [README.md:767-785]()

---

