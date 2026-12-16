<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS · page 4 Deployment Guide · fetched 2026-11-19 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This guide provides detailed instructions for deploying MOSS language models in various environments. It covers hardware requirements, installation steps, deployment options, and available interfaces for interacting with MOSS. For information about model architecture and components, see [System Architecture](#2), and for usage examples, see [Usage and Interfaces](#3).

## Hardware Requirements

MOSS models have different hardware requirements depending on their precision and variant. The table below shows minimum GPU memory requirements for inference with batch size=1.

| Precision | Loading Model | Completing One-Turn Dialogue | Maximum Dialogue Length (2048 tokens) |
|-----------|---------------|------------------------------|--------------------------------------|
| FP16      | 31GB          | 42GB                         | 81GB                                 |
| Int8      | 16GB          | 24GB                         | 46GB                                 |
| Int4      | 7.8GB         | 12GB                         | 26GB                                 |

**Recommended Hardware Configurations:**
- **High-Performance Deployment**: Single A100/A800 GPU or two NVIDIA 3090 GPUs for FP16 precision
- **Memory-Constrained Deployment**: Single NVIDIA 3090 GPU with Int4/Int8 quantization
- **Note**: Quantized models currently don't support model parallelism

Sources: [README.md:114-123](), [README_en.md:111-119]()

## Installation Process

### 1. Clone Repository

```bash
git clone https://github.com/OpenMOSS/MOSS.git
cd MOSS
```

### 2. Create Conda Environment

```bash
conda create --name moss python=3.8
conda activate moss
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

For quantized models, `triton` is required (Linux-only):

```bash
pip install triton
```

**Important Notes:**
- Recommended minimum versions: torch=1.13.1, transformers=4.25.1
- Triton currently only supports Linux and WSL, not Windows or macOS

Sources: [README.md:125-149](), [README_en.md:121-150](), [requirements.txt:1-12]()

## Deployment Architecture

**Deployment Components Diagram**

```mermaid
graph TD
    subgraph "MOSS Deployment Flow"
        direction LR
        A["Model Selection"] --> B["Environment Setup"]
        B --> C["Model Loading"]
        C --> D["Inference Setup"]
        D --> E["Interface Selection"]
    end

    subgraph "Model Variants"
        M1["moss-moon-003-base"]
        M2["moss-moon-003-sft"]
        M3["moss-moon-003-sft-plugin"]
        M4["moss-moon-003-sft-int4"]
        M5["moss-moon-003-sft-int8"]
        M6["moss-moon-003-sft-plugin-int4"]
        M7["moss-moon-003-sft-plugin-int8"]
    end

    subgraph "Deployment Methods"
        D1["Single GPU (A100/A800)"]
        D2["Multi-GPU (2+ NVIDIA 3090s)"]
        D3["Quantized (single GPU)"]
    end

    subgraph "Interface Options"
        I1["CLI (moss_cli_demo.py)"]
        I2["Streamlit Web UI (moss_web_demo_streamlit.py)"]
        I3["Gradio Web UI (moss_web_demo_gradio.py)"]
        I4["REST API (moss_api_demo.py)"]
        I5["Jittor CLI (moss_cli_demo_jittor.py)"]
    end

    A --> M1
    A --> M2
    A --> M3
    A --> M4
    A --> M5
    A --> M6
    A --> M7

    C --> D1
    C --> D2
    C --> D3

    E --> I1
    E --> I2
    E --> I3
    E --> I4
    E --> I5

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:31-45](), [README_en.md:34-45]()

## Deployment Options

### 1. Single GPU Deployment (FP16)

For high-performance environments with an A100/A800 GPU:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("fnlp/moss-moon-003-sft", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("fnlp/moss-moon-003-sft", trust_remote_code=True).half().cuda()
model = model.eval()

# Meta instruction for model setup
meta_instruction = "You are an AI assistant whose name is MOSS.\n- MOSS is a conversational language model that is developed by Fudan University..."

# Example input
query = meta_instruction + "<|Human|>: Hello<eoh>\n<|MOSS|>:"
inputs = tokenizer(query, return_tensors="pt")
for k in inputs:
    inputs[k] = inputs[k].cuda()

# Generate response
outputs = model.generate(**inputs, do_sample=True, temperature=0.7, top_p=0.8, 
                       repetition_penalty=1.02, max_new_tokens=256)
response = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)
```

Sources: [README.md:156-185](), [README_en.md:158-187]()

### 2. Multi-GPU Deployment

For environments with multiple GPUs (e.g., two NVIDIA 3090 GPUs):

```python
import os
import torch
from huggingface_hub import snapshot_download
from transformers import AutoConfig, AutoTokenizer, AutoModelForCausalLM
from accelerate import init_empty_weights, load_checkpoint_and_dispatch

# Configure visible GPUs
os.environ['CUDA_VISIBLE_DEVICES'] = "0,1"

# Download model if not available locally
model_path = "fnlp/moss-moon-003-sft"
if not os.path.exists(model_path):
    model_path = snapshot_download(model_path)

# Load model configuration and tokenizer
config = AutoConfig.from_pretrained("fnlp/moss-moon-003-sft", trust_remote_code=True)
tokenizer = AutoTokenizer.from_pretrained("fnlp/moss-moon-003-sft", trust_remote_code=True)

# Initialize model with empty weights and load checkpoint with automatic device mapping
with init_empty_weights():
    model = AutoModelForCausalLM.from_config(config, torch_dtype=torch.float16, trust_remote_code=True)
model.tie_weights()
model = load_checkpoint_and_dispatch(model, model_path, device_map="auto", 
                                    no_split_module_classes=["MossBlock"], dtype=torch.float16)
```

Sources: [README.md:187-224](), [README_en.md:190-231]()

### 3. Quantized Model Deployment

For memory-constrained environments, using 4-bit or 8-bit quantization:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Load quantized model (4-bit example)
tokenizer = AutoTokenizer.from_pretrained("fnlp/moss-moon-003-sft-int4", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("fnlp/moss-moon-003-sft-int4", 
                                           trust_remote_code=True).half().cuda()
```

**Note**: Quantized models currently don't support model parallelism and require the `triton` package on Linux.

Sources: [README.md:229-261](), [README_en.md:235-263]()

**Deployment Process Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Environment as "Python Environment"
    participant HF as "HuggingFace Hub"
    participant MOSS as "MOSS Model"
    participant GPU as "GPU(s)"
    
    User->>Environment: Initialize deployment
    Environment->>HF: Request model & tokenizer
    HF->>Environment: Download model & tokenizer
    Environment->>GPU: Allocate resources
    Environment->>MOSS: Load model to GPU(s)
    Note over MOSS,GPU: Model initialization complete
    
    User->>MOSS: Send input query
    MOSS->>GPU: Process inference
    GPU->>MOSS: Return computation
    MOSS->>User: Generate response
    
    alt Plugin-augmented model
        User->>MOSS: Send input query
        MOSS->>MOSS: Generate Inner Thoughts
        MOSS->>MOSS: Generate Commands
        MOSS->>User: Return plugin commands
        User->>MOSS: Send plugin results
        MOSS->>User: Generate final response
    end
```

Sources: [README.md:156-261](), [README_en.md:158-263]()

## Plugin-Augmented Deployment

To deploy MOSS with plugin capabilities (search engine, calculator, etc.):

1. Use `moss-moon-003-sft-plugin` or its quantized versions
2. Follow this interaction format:

```
<|Human|>: ...<eoh>
<|Inner Thoughts|>: ...<eot>
<|Commands|>: ...<eoc>
<|Results|>: ...<eor>
<|MOSS|>: ...<eom>
```

3. Configure plugins through meta instructions:

```
- Web search: enabled. API: Search(query)
- Calculator: enabled. API: Calculate(expression)
- Equation solver: disabled.
- Text-to-image: disabled.
```

4. Implementation requires two model calls per interaction:
   - First call: Generate up to `<eoc>` to determine plugin usage
   - Execute plugins and obtain results
   - Second call: Feed results to model and generate final response

Sources: [README.md:263-352](), [README_en.md:266-355]()

**Plugin Architecture Flow**

```mermaid
graph TD
    subgraph "Plugin Deployment Architecture"
        Input["User Input"]
        ModelFirst["First Model Call"]
        PluginExec["Plugin Execution"] 
        ModelSecond["Second Model Call"]
        Output["Final Response"]
        
        Input --> ModelFirst
        ModelFirst -- "Generate until <eoc>" --> PluginExec
        PluginExec -- "Results from plugin" --> ModelSecond
        ModelSecond -- "Generate until <eom>" --> Output
    end
    
    subgraph "Available Plugins"
        Plugin1["Search(query)"]
        Plugin2["Calculate(expression)"]
        Plugin3["Solve(equation)"]
        Plugin4["Text2Image(description)"]
    end
    
    PluginExec --- Plugin1
    PluginExec --- Plugin2
    PluginExec --- Plugin3
    PluginExec --- Plugin4
```

Sources: [README.md:263-352](), [README_en.md:266-355]()

## Interface Options

MOSS provides multiple interface options for interaction:

### 1. Command Line Interface

Run the CLI demo for basic interaction:

```bash
python moss_cli_demo.py [--model_name <model_path>] [--gpu <gpu_ids>]
```

For Jittor-based CLI (useful for memory swapping with insufficient GPU memory):
```bash
pip install jittor
pip install cupy-cu114  # Based on your CUDA version
python moss_cli_demo_jittor.py [--model_name <model_path>] [--gpu]
```

Sources: [README.md:417-433](), [README_en.md:413-434]()

### 2. Web Interfaces

**Streamlit Web Demo**:
```bash
streamlit run moss_web_demo_streamlit.py --server.port 8888 -- --model_name fnlp/moss-moon-003-sft --gpu 0,1
```

**Gradio Web Demo**:
```bash
python moss_web_demo_gradio.py
```

Sources: [README.md:357-383](), [README_en.md:360-377]()

### 3. REST API

Run the API server for programmatic access:
```bash
python moss_api_demo.py
```

Example API usage:
```bash
# First interaction (returns a UID)
curl -X POST "http://localhost:19324" \
     -H 'Content-Type: application/json' \
     -d '{"prompt": "Hello"}'

# Multi-turn interaction (using the returned UID)
curl -X POST "http://localhost:19324" \
     -H 'Content-Type: application/json' \
     -d '{"prompt": "Who are you?", "uid":"10973cfc-85d4-4b7b-a56a-238f98689d47"}'
```

Sources: [README.md:385-414](), [README_en.md:379-409]()

**Interface Components**

```mermaid
graph TD
    subgraph "Interface Components"
        CLI["Command Line Interface<br>moss_cli_demo.py"]
        CliJittor["Jittor CLI<br>moss_cli_demo_jittor.py"]
        Streamlit["Streamlit Web Demo<br>moss_web_demo_streamlit.py"]
        Gradio["Gradio Web Demo<br>moss_web_demo_gradio.py"]
        API["REST API<br>moss_api_demo.py"]
    end
    
    subgraph "Core Model Interface"
        Tokenizer["MossTokenizer"]
        Model["MossForCausalLM"]
        Generator["generate() Method"]
    end
    
    CLI --> Tokenizer
    CLI --> Model
    CLI --> Generator
    
    CliJittor --> Tokenizer
    CliJittor --> Model
    CliJittor --> Generator
    
    Streamlit --> Tokenizer
    Streamlit --> Model
    Streamlit --> Generator
    
    Gradio --> Tokenizer
    Gradio --> Model
    Gradio --> Generator
    
    API --> Tokenizer
    API --> Model
    API --> Generator
```

Sources: [README.md:354-416](), [README_en.md:359-409]()

## Production Deployment Solutions

For production deployment, MOSS provides several engineering solutions:

1. **MOSS Vortex**: Optimized deployment and inference solution
   - Repository: https://github.com/OpenLMLab/MOSS_Vortex

2. **MOSS WebSearchTool**: Implementation of search plugin functionality
   - Repository: https://github.com/OpenLMLab/MOSS_WebSearchTool

3. **MOSS Frontend**: Flutter-based UI for end-user interaction
   - Repository: https://github.com/singularity-s0/MOSS_frontend

4. **MOSS Backend**: Go-based server implementation
   - Repository: https://github.com/JingYiJun/MOSS_backend

These solutions provide production-ready components for building complete MOSS-based applications.

Sources: [README.md:56-59](), [README_en.md:56-59]()

## Commercial Deployment Considerations

For commercial use or public deployment:

1. MOSS code is licensed under Apache 2.0
2. Data is licensed under CC BY-NC 4.0
3. Model weights are licensed under GNU AGPL 3.0

Commercial deployments require signing an agreement and filling out a form:
- Agreement: https://github.com/OpenLMLab/MOSS/blob/main/agreements/MOSS_agreement.pdf
- Form: https://a1jkiq3cpx.feishu.cn/share/base/form/shrcn80vIDuXWOOEGrHpvARaBPe

**Note**: The service provider is responsible for any misleading or harmful content generated by MOSS or its derivatives.

Sources: [README.md:528-529](), [README_en.md:513-514]()

---

