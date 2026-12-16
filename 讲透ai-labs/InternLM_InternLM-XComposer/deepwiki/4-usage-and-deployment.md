<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-XComposer · page 4 Usage and Deployment · fetched 2026-11-19 -->

# Usage and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-Reward/README.md](InternLM-XComposer-2.5-Reward/README.md)
- [InternLM-XComposer-2.5-Reward/README_CN.md](InternLM-XComposer-2.5-Reward/README_CN.md)
- [InternLM-XComposer-2.5-Reward/assets/logo_cn.png](InternLM-XComposer-2.5-Reward/assets/logo_cn.png)
- [InternLM-XComposer-2.5-Reward/assets/logo_en.png](InternLM-XComposer-2.5-Reward/assets/logo_en.png)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [example_code/4bit/README.md](example_code/4bit/README.md)
- [example_code/4bit/lmdeploy_chat.py](example_code/4bit/lmdeploy_chat.py)
- [example_code/4bit/lmdeploy_chat_4bit.py](example_code/4bit/lmdeploy_chat_4bit.py)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



This page provides comprehensive guidance on how to use and deploy the InternLM-XComposer-2.5 (IXC-2.5) model. It covers installation requirements, basic and advanced usage patterns, deployment options including optimizations, and fine-tuning approaches. For information about the model architecture, refer to [Model Architecture](#2), and for specific projects built with IXC-2.5, see [Projects](#3).

## Installation and Environment Setup

Before using InternLM-XComposer-2.5, you need to set up the appropriate environment with all necessary dependencies.

### System Requirements

- Python 3.8 and above
- PyTorch 1.12 and above (PyTorch 2.0+ recommended)
- CUDA 11.4 and above (for GPU users)
- flash-attention2 (required for high-resolution image processing)

### Installation Steps

1. Create and activate a conda environment:

```bash
conda create -n intern_clean python=3.9 -y
conda activate intern_clean
```

2. Install PyTorch:

```bash
pip3 install torch torchvision torchaudio
# For specific version to replicate results:
# pip install torch==2.0.1+cu117 torchvision==0.15.2+cu117 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu117
```

3. Install required packages:

```bash
pip install transformers==4.33.2 timm==0.4.12 sentencepiece==0.1.99 gradio==4.13.0 markdown2==2.4.10 xlsxwriter==3.1.2 einops
```

4. Install flash-attention2 (strongly recommended for memory efficiency):
   Follow installation instructions at: https://github.com/Dao-AILab/flash-attention

Sources: [docs/install.md:1-31](), [README.md:176-182]()

## Basic Usage

InternLM-XComposer-2.5 offers a simple yet powerful interface through 🤗 Transformers for various multimodal tasks.

### Data Flow During Inference

```mermaid
flowchart TD
    A["User Input"] --> B["Text Query"]
    A --> C["Images/Videos"]
    
    B --> D["Tokenizer Processing"]
    C --> E["Visual Processing"]
    
    D --> F["Model Inference with torch.autocast"]
    E --> F
    
    F --> G["Response Generation"]
    
    class A,B,C,D,E,F,G highlight
```

Sources: [README.md:189-438]()

### Loading the Model

```python
import torch
from transformers import AutoModel, AutoTokenizer

# Initialize model and tokenizer
model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-7b', torch_dtype=torch.bfloat16, trust_remote_code=True).cuda().eval().half()
tokenizer = AutoTokenizer.from_pretrained('internlm/internlm-xcomposer2d5-7b', trust_remote_code=True)
model.tokenizer = tokenizer
```

Sources: [README.md:196-208](), [README.md:236-232]()

### Video Understanding

```python
query = 'Here are some frames of a video. Describe this video in detail'
image = ['./examples/liuxiang.mp4',]
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, history = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [README.md:210-214]()

### Multi-Image Multi-Turn Dialog

```python
# First turn with multiple images
query = 'Image1 <ImageHere>; Image2 <ImageHere>; Image3 <ImageHere>; I want to buy a car from the three given cars, analyze their advantages and weaknesses one by one'
image = [
    './examples/cars1.jpg',
    './examples/cars2.jpg',
    './examples/cars3.jpg',
]
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, history = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)

# Follow-up turn with additional image
query = 'Image4 <ImageHere>; How about the car in Image4'
image.append('./examples/cars4.jpg')        
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, history=history, use_meta=True)
```

Sources: [README.md:234-256]()

### High Resolution Image Understanding

```python
query = 'Analyze the given image in a detail manner'
image = ['./examples/dubai.png']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [README.md:276-281]()

## Advanced Usage

InternLM-XComposer-2.5 provides specialized capabilities beyond basic image and video understanding.

### Model APIs for Different Tasks

```mermaid
graph LR
    A["Model APIs"] --> B["model.chat()"]
    A --> C["model.write_webpage()"]
    A --> D["model.resume_2_webpage()"]
    A --> E["model.screen_2_webpage()"]
    A --> F["model.write_artical()"]
    
    B --> G["Video/Image Understanding"]
    B --> H["Multi-Image Dialog"]
    
    C --> I["Instruction-to-Webpage"]
    D --> J["Resume-to-Webpage"]
    E --> K["Screenshot-to-Webpage"]
    F --> L["Article Writing"]
    
    class A,B,C,D,E,F,G,H,I,J,K,L highlight
```

Sources: [README.md:305-437]()

### Webpage Generation

#### Instruction to Webpage

```python
query = 'A website for Research institutions. The name is Shanghai AI lab. Top Navigation Bar is blue. Below left, an image shows the logo of the lab. In the right, there is a passage of text below that describes the mission of the laboratory. There are several images to show the research projects of Shanghai AI lab.'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.write_webpage(query, seed=202, task='Instruction-aware Webpage Generation', repetition_penalty=3.0)
```

#### Resume to Webpage

```python
# Input should be a resume in markdown format
query = './examples/resume.md'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.resume_2_webpage(query, seed=202, repetition_penalty=3.0)
```

#### Screenshot to Webpage

```python
query = 'Generate the HTML code of this web image with Tailwind CSS.'
image = ['./examples/screenshot.jpg']
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.screen_2_webpage(query, image, seed=202, repetition_penalty=3.0)
```

Sources: [README.md:305-366]()

### Article Writing

```python
query = 'Please write a blog based on the title: French Pastries: A Sweet Indulgence'
with torch.autocast(device_type='cuda', dtype=torch.float16):
    response = model.write_artical(query, seed=8192)
```

Sources: [README.md:417-421]()

## Deployment Options

InternLM-XComposer-2.5 offers several deployment options to match various hardware configurations and performance requirements.

### Deployment Strategies Overview

```mermaid
graph TD
    A["InternLM-XComposer-2.5 Deployment"] --> B["Standard Inference"]
    A --> C["Multi-GPU Inference"]
    A --> D["LMDeploy Optimization"]
    
    B --> B1["Single GPU with torch.autocast"]
    
    C --> C1["Accelerate Library"]
    C --> C2["example_chat.py --num_gpus 2"]
    
    D --> D1["Full Precision Pipeline"]
    D --> D2["4-bit Quantization"]
    
    D1 --> D1a["31.81GB GPU Memory"]
    D2 --> D2a["23.21GB GPU Memory"]
    
    class A,B,C,D,B1,C1,C2,D1,D2,D1a,D2a highlight
```

Sources: [README.md:439-480](), [example_code/4bit/README.md:1-9]()

### Standard Inference

The default mode is using the model with a single GPU through the Transformers API as shown in the basic usage section.

### Multi-GPU Inference

For systems with multiple GPUs where the memory of a single GPU is insufficient:

1. Install accelerate package: `pip install accelerate`
2. Run the multi-GPU inference script:

```
python example_code/example_chat.py --num_gpus 2
```

Sources: [README.md:439-447]()

### Inference Acceleration with LMDeploy

LMDeploy provides optimized inference for InternLM-XComposer-2.5, particularly useful for memory-constrained systems.

#### Full Precision Inference

```python
from lmdeploy import pipeline
from lmdeploy.vl import load_image

pipe = pipeline('internlm/internlm-xcomposer2d5-7b')
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
print(response.text)
```

#### 4-Bit Quantized Inference

```python
from lmdeploy import TurbomindEngineConfig, pipeline
from lmdeploy.vl import load_image

engine_config = TurbomindEngineConfig(model_format='awq')
pipe = pipeline('internlm/internlm-xcomposer2d5-7b-4bit', backend_config=engine_config)
image = load_image('examples/dubai.png')
response = pipe(('describe this image', image))
print(response.text)
```

### Memory Usage Comparison

| Model Configuration | GPU Memory (GB) |
|---------------------|-----------------|
| LMDeploy Standard   | 31.81           |
| LMDeploy 4-bit      | 23.21           |

Sources: [README.md:448-480](), [example_code/4bit/README.md:1-9](), [example_code/4bit/lmdeploy_chat.py:1-19](), [example_code/4bit/lmdeploy_chat_4bit.py:1-19]()

## Fine-tuning

InternLM-XComposer-2.5 supports both full parameter fine-tuning and LoRA (Low-Rank Adaptation) fine-tuning approaches.

### Fine-tuning Process Overview

```mermaid
graph TD
    A["Training Data (JSON + Images)"] --> B["data_mix.py (Mix_dataset)"]
    
    subgraph "Fine-tuning Options"
        C["Full Parameter (finetune.sh)"]
        D["LoRA (finetune_lora.sh)"]
    end
    
    B --> C
    B --> D
    
    E["Pretrained Model (internlm-xcomposer2d5-7b)"] --> C
    E --> D
    
    C --> F["Finetuned Full Model"]
    
    D --> G["LoRA Adapter"]
    G --> H["merge_peft_adapter.py"]
    E --> H
    H --> I["Merged Model"]
    
    class A,B,C,D,E,F,G,H,I highlight
```

### Requirements for Fine-tuning

Fine-tuning requires additional dependencies:
```bash
# Install DeepSpeed
pip install deepspeed==0.12.3

# For LoRA fine-tuning, install PEFT
pip install peft==0.8.2
```

### Fine-tuning Approaches

1. **Full Parameter Fine-tuning**: Uses `finetune.sh` script to update all model parameters. Requires more GPU memory but can achieve better results for substantial task adaptations.

2. **LoRA Fine-tuning**: Uses `finetune_lora.sh` script with the PEFT library to fine-tune only a small set of additional adapter parameters while keeping the base model frozen. More memory-efficient and faster.

The fine-tuning scripts use DeepSpeed for distributed training with Zero-2 optimization, as configured in `ds_config_zero2.json`.

Sources: [docs/install.md:37-47](), [README.md:481-484](), [finetune/ds_config_zero2.json:1-34]()

## Troubleshooting

Common issues and their solutions:

1. **Memory Errors**: If encountering CUDA out of memory errors, consider:
   - Using the 4-bit quantized model
   - Enabling multi-GPU inference
   - Reducing batch size or image resolution

2. **Performance Issues**: For slow inference:
   - Ensure you're using flash-attention2
   - Use LMDeploy for optimized inference
   - Consider using GPU with higher CUDA compute capability

3. **Installation Problems**:
   - Ensure Python and CUDA versions match requirements
   - For flash-attention2 issues, consult the project's installation guide 

Sources: [README.md:176-182](), [docs/install.md:26-31](), [README.md:448-480]()

---

