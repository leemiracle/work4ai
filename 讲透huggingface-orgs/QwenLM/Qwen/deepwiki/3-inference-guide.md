<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 3 Inference Guide · fetched 2026-11-18 -->

# Inference Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides a comprehensive overview of using Qwen models for text generation and chat completion. It covers various methods for loading models, conducting inference, optimizing performance, and deploying Qwen in different environments.

For information about fine-tuning Qwen models, see [Fine-tuning Guide](#4). For detailed explanations about advanced capabilities like tool usage and long context understanding, see [Advanced Features](#5).

## Model Loading and Basic Inference

Qwen offers two primary model types:
- **Base Models** (Qwen): For general text generation tasks
- **Chat Models** (Qwen-Chat): Fine-tuned for conversational interactions

These models are available in multiple sizes (1.8B, 7B, 14B, 72B) and precision formats (BF16, Int8, Int4).

### Using Hugging Face Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

# For Chat models
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True
).eval()

# Chat interface for conversation
response, history = model.chat(tokenizer, "Hello", history=None)
print(response)
# Next turn in conversation
response, history = model.chat(tokenizer, "Tell me about large language models", history=history)
print(response)

# For Base models
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-7B", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B",
    device_map="auto",
    trust_remote_code=True
).eval()

# Text generation
inputs = tokenizer('The capital of France is', return_tensors='pt')
inputs = inputs.to(model.device)
pred = model.generate(**inputs)
print(tokenizer.decode(pred.cpu()[0], skip_special_tokens=True))
```

Sources: [README.md:139-186](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:190-221](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Using ModelScope

```python
from modelscope import AutoModelForCausalLM, AutoTokenizer
from modelscope import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("qwen/Qwen-7B-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    "qwen/Qwen-7B-Chat", 
    device_map="auto", 
    trust_remote_code=True
).eval()
model.generation_config = GenerationConfig.from_pretrained("qwen/Qwen-7B-Chat", trust_remote_code=True)

response, history = model.chat(tokenizer, "Hello", history=None)
print(response)
```

Sources: [README.md:246-266](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Loading Models Locally

If you experience connectivity issues with Hugging Face, you can download the model from ModelScope first:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model to local directory
model_dir = snapshot_download('qwen/Qwen-7B-Chat')

# Load model from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:224-245](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Inference Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["User Input"] --> Tokenizer["Tokenizer\n(QWenTokenizer)"]
        Tokenizer --> InputIDs["Input IDs"]
    end
    
    subgraph "Model Inference" 
        InputIDs --> ModelForward["Forward Pass\n(AutoModelForCausalLM)"]
        ModelForward --> OutputIDs["Output IDs"]
    end
    
    subgraph "Output Processing"
        OutputIDs --> Detokenizer["Detokenizer\n(QWenTokenizer.decode)"]
        Detokenizer --> Output["Text Output"]
    end
    
    subgraph "Chat Interface"
        Output --> HistoryManager["History Manager\n(model.chat)"]
        HistoryManager --> FinalResponse["Final Response + History"]
    end
```

Sources: [README.md:144-186](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Advanced Inference Techniques

### Batch Inference

For processing multiple inputs simultaneously:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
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

all_raw_text = ["Tell me a joke.", "What's the weather like today?", "How do I bake a cake?"]
batch_raw_text = []
for q in all_raw_text:
    raw_text, _ = make_context(
        tokenizer,
        q,
        system="You are a helpful assistant.",
        max_window_size=model.generation_config.max_window_size,
        chat_format=model.generation_config.chat_format,
    )
    batch_raw_text.append(raw_text)

batch_input_ids = tokenizer(batch_raw_text, padding='longest')
batch_input_ids = torch.LongTensor(batch_input_ids['input_ids']).to(model.device)
batch_out_ids = model.generate(
    batch_input_ids,
    return_dict_in_generate=False,
    generation_config=model.generation_config
)
padding_lens = [batch_input_ids[i].eq(tokenizer.pad_token_id).sum().item() for i in range(batch_input_ids.size(0))]

batch_response = [
    decode_tokens(
        batch_out_ids[i][padding_lens[i]:],
        tokenizer,
        raw_text_len=len(batch_raw_text[i]),
        context_length=(batch_input_ids[i].size(0)-padding_lens[i]),
        chat_format="chatml",
        verbose=False,
        errors='replace'
    ) for i in range(len(all_raw_text))
]
print(batch_response)
```

Sources: [README.md:267-336](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Controlling Generation Parameters

You can customize the generation process by specifying parameters like temperature, top_p, and max_length:

```python
from transformers import GenerationConfig

# Default config from the model
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-7B-Chat", trust_remote_code=True)

# Customizing generation parameters
custom_config = GenerationConfig(
    max_length=2048,
    top_p=0.8,
    temperature=0.7,
    do_sample=True,
    repetition_penalty=1.05
)
model.generation_config = custom_config

# Or modify specific parameters
model.generation_config.max_length = 4096
model.generation_config.temperature = 0.9
```

## Optimizing Inference

### Quantization

Qwen provides Int4 and Int8 quantized models that significantly reduce memory usage with minimal performance degradation:

```python
# Install required packages
# pip install auto-gptq optimum

# Using Int4 quantized model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int4",
    device_map="auto",
    trust_remote_code=True
).eval()

# Using Int8 quantized model
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat-Int8",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:414-442](https://github.com/QwenLM/Qwen/blob/main/README.md)

### KV Cache Quantization

KV cache quantization reduces memory usage during generation, especially for longer sequences:

```python
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True,
    use_cache_quantization=True,
    use_cache_kernel=True,
    use_flash_attn=False  # KV cache quantization is incompatible with flash attention
).eval()
```

Sources: [README.md:463-479](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Flash Attention

Flash Attention improves inference efficiency and reduces memory usage:

```bash
# Install Flash Attention
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention && pip install .
```

```python
# When loading the model with Flash Attention enabled
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat",
    device_map="auto",
    trust_remote_code=True,
    use_flash_attn=True  # Enable Flash Attention
).eval()
```

Sources: [README.md:127-139](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Optimization Techniques and Effects

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        direction LR
        FP16["FP16 Precision"] --> |"~2x reduction"| BF16["BF16 Precision (Base)"]
        BF16 --> |"~1.5x reduction"| Int8["Int8 Quantization"]
        Int8 --> |"~1.5x reduction"| Int4["Int4 Quantization"]
        
        FA["Flash Attention"] --> |"~20% reduction"| MemReduction["Memory Reduction"]
        KVCache["KV Cache Quantization"] --> |"~30% reduction for long sequences"| MemReduction
    end
    
    subgraph "Speed Optimization Techniques"
        direction LR
        BatchInf["Batch Inference"] --> |"~40% speedup"| SpeedUp["Speed Improvement"]
        FA2["Flash Attention"] --> |"~30% speedup"| SpeedUp
        Quant["Model Quantization"] --> |"~20-40% speedup"| SpeedUp
    end

    subgraph "Model Capabilities"
        BF16 --> |"100% capability"| Capability["Model Capability"]
        Int8 --> |"~99% capability"| Capability
        Int4 --> |"~98% capability"| Capability
    end
```

Sources: [README.md:532-615](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:445-462](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:463-521](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Inference Performance Comparison

Here's a comparison of inference speed and memory usage for different model sizes and quantization levels:

| Model Size | Quantization | Speed (Tokens/s) | GPU Memory Usage |
|------------|--------------|-----------------|------------------|
| 1.8B       | BF16         | 54.09           | 4.23GB           |
| 1.8B       | Int8         | 55.56           | 3.48GB           |
| 1.8B       | Int4         | 71.07           | 2.91GB           |
| 7B         | BF16         | 40.93           | 16.99GB          |
| 7B         | Int8         | 37.47           | 11.20GB          |
| 7B         | Int4         | 50.09           | 8.21GB           |
| 14B        | BF16         | 32.22           | 30.15GB          |
| 14B        | Int8         | 29.28           | 18.81GB          |
| 14B        | Int4         | 38.72           | 13.01GB          |
| 72B        | BF16         | 8.48            | 144.69GB (2xA100) |
| 72B        | Int8         | 9.05            | 81.27GB (2xA100)  |
| 72B        | Int4         | 11.32           | 48.86GB          |
| 72B + vLLM | BF16         | 17.60           | 2xA100           |

Sources: [README.md:532-615](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Deployment Options

### CPU Inference

For CPU-only environments, Qwen can be run directly or via qwen.cpp:

```python
# Direct CPU inference (not recommended for performance reasons)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-7B-Chat", 
    device_map="cpu", 
    trust_remote_code=True
).eval()
```

For better CPU performance, use [qwen.cpp](https://github.com/QwenLM/qwen.cpp), a pure C++ implementation.

Sources: [README.md:338-353](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Multi-GPU Inference

For models that don't fit on a single GPU:

```python
# Default loading method with automatic device mapping
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen-72B-Chat",
    device_map="auto",
    trust_remote_code=True
).eval()
```

Sources: [README.md:345-354](https://github.com/QwenLM/Qwen/blob/main/README.md)

### vLLM Deployment

For faster inference and better memory efficiency:

```bash
# Install vLLM
pip install vllm
```

```python
# Using vLLM wrapper
from vllm_wrapper import vLLMWrapper

model = vLLMWrapper('Qwen/Qwen-7B-Chat', tensor_parallel_size=1)
# For Int4 models
# model = vLLMWrapper('Qwen/Qwen-7B-Chat-Int4', tensor_parallel_size=1, dtype="float16")

response, history = model.chat(query="Hello", history=None)
```

For multi-GPU inference with vLLM:

```bash
# Start a controller
python -m fastchat.serve.controller

# Start a model worker with tensor parallelism
python -m fastchat.serve.vllm_worker --model-path Qwen/Qwen-7B-Chat --trust-remote-code --tensor-parallel-size 4 --dtype bfloat16
```

Sources: [README.md:884-945](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Web UI and CLI Demo

For interactive demonstrations:

```bash
# Install requirements for Web UI
pip install -r requirements_web_demo.txt

# Launch Web UI
python web_demo.py

# Launch CLI demo
python cli_demo.py
```

Sources: [README.md:954-986](https://github.com/QwenLM/Qwen/blob/main/README.md)

### OpenAI-compatible API

To deploy a local API endpoint compatible with OpenAI's API format:

```bash
# Install required packages
pip install fastapi uvicorn "openai<1.0" pydantic sse_starlette

# Launch API server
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
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    stream=True
):
    if hasattr(chunk.choices[0].delta, "content"):
        print(chunk.choices[0].delta.content, end="", flush=True)

# Non-streaming response
response = openai.ChatCompletion.create(
    model="Qwen",
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    stream=False,
    stop=[]  # Custom stop words
)
print(response.choices[0].message.content)
```

Sources: [README.md:989-1042](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Deployment Architecture

```mermaid
flowchart TD
    User["User"] --> |"Input Query"| DeploymentOptions["Deployment Options"]
    
    DeploymentOptions --> |"Interactive Use"| DirectAPI["Direct API\n(HF/ModelScope)"]
    DeploymentOptions --> |"Web Interface"| WebUI["Web UI\n(web_demo.py)"]
    DeploymentOptions --> |"Terminal"| CLI["CLI Demo\n(cli_demo.py)"]
    DeploymentOptions --> |"API Service"| OpenAIAPI["OpenAI API\n(openai_api.py)"]
    DeploymentOptions --> |"High Performance\nServing"| VLLM["vLLM + FastChat"]
    DeploymentOptions --> |"Cloud Service"| DashScope["DashScope API"]
    DeploymentOptions --> |"Containerized"| Docker["Docker Container"]
    
    DirectAPI --> ModelOptions["Model Options"]
    WebUI --> ModelOptions
    CLI --> ModelOptions
    OpenAIAPI --> ModelOptions
    VLLM --> ModelOptions
    Docker --> ModelOptions
    
    subgraph "Model Options"
        BaseModels["Base Models\n(Qwen-*B)"]
        ChatModels["Chat Models\n(Qwen-*B-Chat)"]
        QuantModels["Quantized Models\n(Int4/Int8)"]
    end
    
    subgraph "Performance Optimizations"
        FlashAttn["Flash Attention"]
        KVCache["KV Cache Quantization"]
        Quantization["Model Quantization"]
        BatchInference["Batch Inference"]
    end
    
    ModelOptions --> Performance["Inference Performance"]
    Performance --> |"Affects"| Response["Response Generation"]
    
    Performance --> PerformanceOptimizations["Performance Optimizations"]
    PerformanceOptimizations --> FlashAttn
    PerformanceOptimizations --> KVCache
    PerformanceOptimizations --> Quantization
    PerformanceOptimizations --> BatchInference
    
    Response --> User
```

Sources: [README.md:116-521](https://github.com/QwenLM/Qwen/blob/main/README.md), [README.md:884-1042](https://github.com/QwenLM/Qwen/blob/main/README.md)

## DashScope API (Cloud Service)

For easy API access to Qwen models, you can use the DashScope API service:

```bash
# Set API key
export DASHSCOPE_API_KEY="YOUR_DASHSCOPE_API_KEY"

# Install DashScope
pip install dashscope
```

```python
import random
from http import HTTPStatus
from dashscope import Generation

def call_with_messages():
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'What is a large language model?'}
    ]
    gen = Generation()
    response = gen.call(
        Generation.Models.qwen_turbo,
        messages=messages,
        seed=random.randint(1, 10000),
        result_format='message',
    )
    return response

response = call_with_messages()
if response.status_code == HTTPStatus.OK:
    print(response)
else:
    print(f'Request id: {response.request_id}, Status code: {response.status_code}, error code: {response.code}, error message: {response.message}')
```

Sources: [README.md:360-407](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Docker Deployment

Qwen provides pre-built Docker images to simplify the deployment process:

```bash
# Set configurations
IMAGE_NAME=qwenllm/qwen:cu117
PORT=8901
CHECKPOINT_PATH=/path/to/Qwen-7B-Chat   # Local model path

# Deploy OpenAI API
bash docker/docker_openai_api.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# Deploy Web UI
bash docker/docker_web_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH} --port ${PORT}

# Deploy CLI Demo
bash docker/docker_cli_demo.sh -i ${IMAGE_NAME} -c ${CHECKPOINT_PATH}
```

Sources: [README.md:1045-1113](https://github.com/QwenLM/Qwen/blob/main/README.md)

## Additional Considerations

### Long Context Understanding

Qwen models support context lengths from 8K to 32K tokens depending on the model variant:

| Model     | Maximum Context Length |
|-----------|------------------------|
| Qwen-1.8B | 32K                    |
| Qwen-7B   | 32K                    |
| Qwen-14B  | 8K                     |
| Qwen-72B  | 32K                    |

For optimal performance with long contexts, make sure to use the appropriate techniques when initializing the model.

Sources: [README.md:1292-1350](https://github.com/QwenLM/Qwen/blob/main/README.md)

### Function Calling

When using the OpenAI-compatible API, function calling is supported with the `stream=False` option:

```python
# See examples/function_call_examples.py for detailed usage
```

Sources: [README.md:1042](https://github.com/QwenLM/Qwen/blob/main/README.md)

This guide covers the essential aspects of running inference with Qwen models. For more detailed information, refer to the Qwen repository documentation or the specific documentation for each deployment method.

---

