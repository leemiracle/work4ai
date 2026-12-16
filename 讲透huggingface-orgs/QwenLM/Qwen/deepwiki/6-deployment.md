<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 6 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a comprehensive guide to the various deployment options for the Qwen model family. We cover methods ranging from simple local integration to scalable server deployment and containerization solutions. For fine-tuning options, see [Fine-tuning Guide](#4) and for inference-specific information, see [Inference Guide](#3).

## Deployment Options Overview

Qwen models can be deployed in various ways depending on your requirements for performance, scalability, and ease of use.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        direction TB
        A["Direct Integration"] --> A1["Python Application"]
        A --> A2["Hugging Face Pipeline"]
        
        B["Server Deployment"] --> B1["vLLM"]
        B --> B2["FastChat Server"]
        B --> B3["OpenAI-compatible API"]
        B1 --> B2
        
        C["Docker Containers"] --> C1["Web UI Container"]
        C --> C2["API Server Container"]
        C --> C3["CLI Demo Container"]
        
        D["CPU Deployment"] --> D1["qwen.cpp"]
        D --> D2["OpenVINO"]
        D --> D3["PyTorch CPU"]
        
        E["Cloud API"] --> E1["DashScope API"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:882-1007](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:882-1007](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Performance Comparison

The following table shows the inference performance across different deployment methods:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|------------------|------------------|
| 1.8B       | BF16         | 54.09            | 4.23GB           |
|            | Int8         | 55.56            | 3.48GB           |
|            | Int4         | 71.07            | 2.91GB           |
| 7B         | BF16         | 40.93            | 16.99GB          |
|            | Int8         | 37.47            | 11.20GB          |
|            | Int4         | 50.09            | 8.21GB           |
| 14B        | BF16         | 32.22            | 30.15GB          |
|            | Int8         | 29.28            | 18.81GB          |
|            | Int4         | 38.72            | 13.01GB          |
| 72B        | BF16         | 8.48             | 144.69GB (2xA100)|
|            | Int8         | 9.05             | 81.27GB (2xA100) |
|            | Int4         | 11.32            | 48.86GB          |
| 72B + vLLM | BF16         | 17.60            | 2xA100           |

The measurements were taken on A100-SXM4-80G GPUs with PyTorch 2.0.1, CUDA 11.8, and Flash-Attention 2 (72B + vLLM uses PyTorch 2.1.0).

Sources: [README.md:529-615](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:524-609](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Direct Integration

### Using Hugging Face Transformers

The simplest way to deploy Qwen models is through direct integration with Hugging Face Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True
).eval()

response, history = model.chat(tokenizer, "Hello", history=None)
print(response)
```

Precision can be controlled with parameters:
- BF16: `bf16=True` (recommended for A100, H100, RTX3060, RTX3070)
- FP16: `fp16=True` (recommended for V100, P100, T4)
- CPU: `device_map="cpu"`

Sources: [README.md:145-186](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:149-185](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Using ModelScope

ModelScope provides an alternative way to load and use Qwen models:

```python
from modelscope import AutoModelForCausalLM, AutoTokenizer
from modelscope import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("qwen/Qwen-7B-Chat", device_map="auto", trust_remote_code=True, fp16=True).eval()
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)

response, history = model.chat(tokenizer, "Hello", history=None)
```

Sources: [README.md:248-266](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:249-264](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Batch Inference

For higher throughput, you can use batch inference which can provide up to 40% speedup with flash attention enabled:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers import GenerationConfig
from qwen_generation_utils import make_context, decode_tokens

tokenizer = AutoTokenizer.from_pretrained(
    './',
    pad_token='<|extra_0|>',
    eos_token='<|endoftext|>',
    padding_side='left',
    trust_remote_code=True
)
model = AutoModelForCausalLM.from_pretrained(
    './',
    pad_token_id=tokenizer.pad_token_id,
    device_map="auto",
    trust_remote_code=True
).eval()
model.generation_config = GenerationConfig.from_pretrained('./', pad_token_id=tokenizer.pad_token_id)

# Process multiple queries in batch
all_raw_text = ["Query 1", "Query 2", "Query 3"]
# ... Batch processing code ...
```

Sources: [README.md:267-336](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:267-331](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Server Deployment

Server deployment options provide better performance and scalability for production environments.

```mermaid
flowchart LR
    subgraph "Server Deployment Architecture"
        direction LR
        
        Client1["Client 1"] --> API["API Gateway"]
        Client2["Client 2"] --> API
        Client3["Client 3"] --> API
        
        API --> FastChat["FastChat"]
        API --> DirectAPI["OpenAI API Server"]
        
        FastChat --> Controller["FastChat Controller"]
        Controller --> Worker1["vLLM Worker 1"]
        Controller --> Worker2["vLLM Worker 2"]
        
        DirectAPI --> ModelRunner["Model Loader"]
        
        ModelRunner --> Model["Qwen Model"]
        Worker1 --> ModelInstance1["Qwen Model Instance 1"]
        Worker2 --> ModelInstance2["Qwen Model Instance 2"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:882-953](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:882-950](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### vLLM Acceleration

vLLM provides significant performance improvements for inference by optimizing memory usage and employing tensor parallelism for multi-GPU deployments.

#### Installation

For CUDA 12.1 and PyTorch 2.1:
```bash
pip install vllm
```

For other environments, refer to the [vLLM installation documentation](https://docs.vllm.ai/en/latest/getting_started/installation.html).

#### Transformer-like Wrapper

```python
from vllm_wrapper import vLLMWrapper

model = vLLMWrapper('Qwen/Qwen-7B-Chat', tensor_parallel_size=1)
# For Int4 models:
# model = vLLMWrapper('Qwen/Qwen-7B-Chat-Int4', tensor_parallel_size=1, dtype="float16")

response, history = model.chat(query="Hello", history=None)
```

Sources: [README.md:889-919](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:889-910](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### FastChat Integration

FastChat provides a web interface and OpenAI-compatible API server for Qwen models.

#### Setup

```bash
pip install "fschat[model_worker,webui]"
```

#### Deployment

1. Start the controller:
```bash
python -m fastchat.serve.controller
```

2. Start the model worker:
```bash
# Single GPU
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --dtype bfloat16

# Multi-GPU with tensor parallelism
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

3. Start the interface:
```bash
# Web UI
python -m fastchat.serve.gradio_web_server

# OpenAI API
python -m fastchat.serve.openai_api_server --host localhost --port 8000
```

Sources: [README.md:920-954](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:912-951](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### OpenAI-compatible API

For a simpler API deployment without FastChat, you can use the provided OpenAI-compatible API server:

```bash
pip install fastapi uvicorn "openai<1.0" pydantic sse_starlette
python openai_api.py
```

Client usage:
```python
import openai
openai.api_base = "http://localhost:8000/v1"
openai.api_key = "none"

# Streaming response
for chunk in openai.ChatCompletion.create(
    model="Qwen",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True
):
    if hasattr(chunk.choices[0].delta, "content"):
        print(chunk.choices[0].delta.content, end="", flush=True)

# Non-streaming response
response = openai.ChatCompletion.create(
    model="Qwen",
    messages=[{"role": "user", "content": "Hello"}],
    stream=False,
    stop=[] # Optional custom stop words
)
print(response.choices[0].message.content)
```

The API also supports function calling (when `stream=False`).

Sources: [README.md:994-1048](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:992-1042](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Containerized Deployment

Docker containers provide an easy way to deploy Qwen with pre-configured environments.

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        direction TB
        DockerHub["DockerHub: qwenllm/qwen"] --> Images
        
        subgraph "Images"
            direction LR
            cu117["qwenllm/qwen:cu117<br>(CUDA 11.7)"]
            cu114["qwenllm/qwen:cu114<br>(CUDA 11.4)"]
            cu121["qwenllm/qwen:cu121<br>(CUDA 12.1)"]
            latest["qwenllm/qwen:latest<br>(same as cu117)"]
        end
        
        Images --> Scripts
        
        subgraph "Scripts"
            direction TB
            webDemo["docker_web_demo.sh<br>(Web UI)"]
            cliDemo["docker_cli_demo.sh<br>(CLI Demo)"]
            apiServer["docker_openai_api.sh<br>(OpenAI API)"]
        end
        
        Scripts --> Containers
        
        subgraph "Containers"
            direction TB
            webContainer["Web UI Container"]
            cliContainer["CLI Demo Container"]
            apiContainer["API Server Container"]
        end
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:1050-1117](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:1045-1113](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Setup Requirements

1. Install the Nvidia driver compatible with your selected image:
   - `qwenllm/qwen:cu117` (recommended): `>= 515.48.07`
   - `qwenllm/qwen:cu114` (w/o flash-attention): `>= 470.82.01`
   - `qwenllm/qwen:cu121`: `>= 530.30.02`

2. Install and configure Docker and NVIDIA Container Toolkit:
   ```bash
   # Configure Docker
   sudo systemctl start docker
   # Test Docker installation
   sudo docker run hello-world
   
   # Configure NVIDIA Container Toolkit
   sudo nvidia-ctk runtime configure --runtime=docker
   sudo systemctl restart docker
   # Test NVIDIA Container Toolkit
   sudo docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi
   ```

3. Download model checkpoints and code (see [Model Download](#DownloadModel))

Sources: [README.md:1055-1076](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:1051-1072](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Deployment Commands

Set up configuration:
```bash
IMAGE_NAME=qwenllm/qwen:cu117
PORT=8901
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat  # Path to downloaded model
```

Deploy using provided scripts:

```bash
# OpenAI API
bash docker/docker_openai_api.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# Web UI
bash docker/docker_web_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# CLI Demo
bash docker/docker_cli_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH}
```

Manage the container:
- Check logs: `docker logs qwen`
- Stop and remove container: `docker rm -f qwen`

Sources: [README.md:1080-1117](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:1076-1113](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## CPU and Edge Deployment

### qwen.cpp

For CPU deployment, the recommended approach is to use [qwen.cpp](https://github.com/QwenLM/qwen.cpp), a pure C++ implementation of Qwen and tiktoken designed for CPU inference.

Sources: [README.md:338-350](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:333-342](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Direct PyTorch CPU Inference

While not recommended for performance reasons, you can run the model directly on CPU:

```python
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-7B-Chat", 
                                             device_map="cpu", 
                                             trust_remote_code=True).eval()
```

Sources: [README.md:338-350](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:333-342](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### OpenVINO for x86 Platforms

For deployment on Intel Core™/Xeon® processors or with Arc™ GPU, [OpenVINO™ Toolkit](https://docs.openvino.ai/2023.3/gen_ai_guide.html) is recommended:

```bash
# Install OpenVINO
pip install openvino

# Use example notebook
# See: https://github.com/openvinotoolkit/openvino_notebooks/tree/main/notebooks/254-llm-chatbot
```

Sources: [README.md:356-358](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:352-353](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Model Quantization

Quantization reduces memory requirements and can improve inference speed.

```mermaid
flowchart LR
    subgraph "Quantization Options"
        direction TB
        
        BF16["Full Precision (BF16/FP16)"] --> GPTQ["GPTQ Quantization"]
        GPTQ --> Int8["Int8 Quantization"]
        GPTQ --> Int4["Int4 Quantization"]
        
        BF16 --> KV["KV Cache Quantization"]
        
        Int8 -.-> KV
        Int4 -.-> KV
        
        BF16 --> |"Fine-tuning"| FineTuned["Fine-tuned Model"]
        FineTuned --> |"run_gptq.py"| QuantizedFT["Quantized Fine-tuned Model"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:414-462](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:413-458](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### GPTQ Quantization

GPTQ quantization provides Int4/Int8 models with minimal performance degradation:

1. Install requirements:
```bash
pip install auto-gptq optimum
```

2. Load quantized models:
```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Note: The pre-compiled `auto-gptq` packages depend on specific torch and CUDA versions. Recommended versions:
- torch==2.1 auto-gptq>=0.5.1 transformers>=4.35.0 optimum>=1.14.0 peft>=0.6.1
- torch>=2.0,<2.1 auto-gptq<0.5.0 transformers<4.35.0 optimum<1.14.0 peft>=0.5.0,<0.6.0

Sources: [README.md:414-462](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:413-458](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### KV Cache Quantization

KV cache quantization compresses the attention key and value states to increase the number of stored sequences, improving batch processing efficiency:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
     device_map="auto",
     trust_remote_code=True,
     use_cache_quantization=True,
     use_cache_kernel=True,
     use_flash_attn=False
)
```

**Important**: KV cache quantization and flash attention cannot be used simultaneously. If both are enabled, `use_flash_attn` will be automatically disabled.

Memory usage comparison with KV cache quantization:

| Batch Size | Without KV Cache | With KV Cache |
|------------|------------------|---------------|
| 1          | 16.3GB           | 15.5GB        |
| 4          | 24.1GB           | 17.2GB        |
| 16         | 31.7GB           | 22.3GB        |
| 32         | 48.7GB           | 30.2GB        |
| 64         | OOM              | 48.2GB        |
| 100        | OOM              | 72.4GB        |

Sources: [README.md:463-521](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:463-521](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Quantizing Fine-tuned Models

To quantize a fine-tuned model:

1. Install requirements:
```bash
pip install auto-gptq optimum
```

2. Prepare calibration data (can reuse fine-tuning data).

3. Run the quantization script:
```bash
python run_gptq.py \
    --model_name_or_path $YOUR_LORA_MODEL_PATH \
    --data_path $DATA \
    --out_path $OUTPUT_PATH \
    --bits 4 # 4 for int4; 8 for int8
```

4. Copy necessary files:
   - Copy all `*.py`, `*.cu`, `*.cpp` files and `generation_config.json` to the output path
   - Copy the official quantized model's `config.json` to your output path
   - Rename `gptq.safetensors` to `model.safetensors`

Sources: [README.md:732-769](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:732-764](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Multi-GPU Deployment

For large models or high-throughput applications, multi-GPU deployment is recommended.

### Using Default Transformers Pipeline Parallelism

The default method with Transformers is simple but not optimal for performance:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-72B-Chat",
    device_map="auto",  # Automatically distributes across available GPUs
    trust_remote_code=True
).eval()
```

Sources: [README.md:345-354](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:345-349](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

### Using vLLM Tensor Parallelism

For better performance in multi-GPU setups, vLLM with tensor parallelism is recommended:

```bash
python -m fastchat.serve.vllm_worker --model-path $model_path --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

Sources: [README.md:932-934](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:932-934](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Cloud Deployment with DashScope

DashScope is Alibaba Cloud's API service for large language models, providing hosted Qwen model access.

### Setup

1. Create a DashScope account and obtain an API key from [DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)

2. Set your API key as an environment variable:
```bash
export DASHSCOPE_API_KEY="YOUR_DASHSCOPE_API_KEY"
```

3. Install the SDK:
```bash
pip install dashscope
```

### Usage

```python
import random
from http import HTTPStatus
from dashscope import Generation

def call_with_messages():
    messages = [{'role': 'system', 'content': 'You are a helpful assistant.'},
                {'role': 'user', 'content': 'How to make tomato and egg?'}]
    gen = Generation()
    response = gen.call(
        Generation.Models.qwen_turbo,
        messages=messages,
        seed=random.randint(1, 10000),
        result_format='message',
    )
    return response

if __name__ == '__main__':
    response = call_with_messages()
    if response.status_code == HTTPStatus.OK:
        print(response)
    else:
        print('Request id: %s, Status code: %s, error code: %s, error message: %s' % (
            response.request_id, response.status_code,
            response.code, response.message
        ))
```

Sources: [README.md:360-407](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:355-407](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Requirements

### Hardware Requirements

- **CPU-only**: 32GB+ RAM recommended
- **Single GPU**: CUDA 11.4+ and 8GB+ VRAM (model size dependent)
  - 1.8B: 3-5GB VRAM
  - 7B: 8-17GB VRAM
  - 14B: 13-31GB VRAM
  - 72B: 49-145GB VRAM (might require multiple GPUs)

### Software Requirements

- Python 3.8+
- PyTorch 1.12+ (2.0+ recommended)
- Transformers 4.32+
- CUDA 11.4+ (for GPU users)

Optional but recommended:
- flash-attention (for higher efficiency and lower memory usage)

Sources: [README.md:107-136](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:111-140](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

## Deployment Decision Guide

This flowchart helps you choose the appropriate deployment method based on your requirements:

```mermaid
flowchart TD
    Start["Deployment Decision"] --> Q1{"Access to GPU?"}
    
    Q1 -->|"No"| CPU["CPU Deployment"]
    CPU --> CPUOpt1["qwen.cpp<br>(Recommended)"]
    CPU --> CPUOpt2["OpenVINO<br>(Intel/Arc hardware)"]
    CPU --> CPUOpt3["DashScope API<br>(Cloud service)"]
    
    Q1 -->|"Yes"| Q2{"Memory constraints?"}
    
    Q2 -->|"Severe"| MemLow["Low Memory Options"]
    MemLow --> QInt4["Use Int4 quantized model"]
    MemLow --> KVCache["Enable KV Cache quantization"]
    MemLow --> vLLMOpt["Use vLLM (better memory efficiency)"]
    
    Q2 -->|"Moderate/None"| Q3{"Deployment scale?"}
    
    Q3 -->|"Production/Server"| Prod["Server Deployment"]
    Prod --> vLLMFast["vLLM + FastChat"]
    Prod --> DockerAPI["Docker + OpenAI API"]
    
    Q3 -->|"Development/Testing"| Dev["Development Deployment"]
    Dev --> Direct["Direct Python integration"]
    Dev --> WebDemo["Web Demo"]
    Dev --> CLIDemo["CLI Demo"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:107-136, 360-407, 414-462, 889-954](https://github.com/QwenLM/Qwen/blob/main/README.md), [README_CN.md:111-140, 355-407, 413-458, 889-951](https://github.com/QwenLM/Qwen/blob/main/README_CN.md)

---

