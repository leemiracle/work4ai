<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongWriter · page 5 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trans_web_demo.py](trans_web_demo.py)
- [vllm_inference.py](vllm_inference.py)

</details>



This page describes the various methods for deploying LongWriter models in practical applications. LongWriter supports three main deployment options, each with different trade-offs in terms of simplicity, performance, and interactivity. For information about the models themselves, see [LongWriter Models](#2).

## Overview of Deployment Methods

LongWriter models can be deployed using three different approaches:

1. **Standard Deployment**: Using the Transformers library for straightforward implementation
2. **High-Performance Deployment**: Using vLLM for significantly faster inference
3. **Interactive Web Demo**: Using Gradio to create a user-friendly chat interface

The diagram below shows the overall deployment architecture:

```mermaid
flowchart LR
    A["LongWriter Models"] --> B{"Deployment Method"}
    
    B -->|"Transformers Library"| C["Standard Deployment"]
    C -->|"model.chat()"| D["Text Generation"]
    
    B -->|"vLLM Library"| E["Fast Deployment"]
    E -->|"model.generate()"| F["10,000+ words in one minute"]
    
    B -->|"Gradio Library"| G["Interactive Web Demo"]
    G -->|"Streaming Generation"| H["User Interface"]
```

Sources: [README.md:28-49](), [vllm_inference.py](), [trans_web_demo.py]()

## Deployment Prerequisites

Before deploying LongWriter models, ensure you have the necessary dependencies installed:

```
transformers>=4.43.0
torch
```

For vLLM deployment, you'll also need:
```
vllm
```

For the web demo, additional requirements include:
```
gradio
```

Sources: [README.md:31-32]()

## Standard Deployment with Transformers

The standard deployment method uses Hugging Face's Transformers library to load and run LongWriter models. This is the simplest deployment option and requires minimal setup.

### Code Implementation

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                            torch_dtype=torch.bfloat16, 
                                            trust_remote_code=True, 
                                            device_map="auto")
model = model.eval()

query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
print(response)
```

### Technical Workflow

The diagram below illustrates the standard deployment workflow:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant Chat as "model.chat()"
    
    User->>Tokenizer: "from_pretrained(model_path)"
    User->>Model: "from_pretrained(model_path)"
    User->>Chat: "Send query and parameters"
    Chat->>Tokenizer: "Process input"
    Tokenizer->>Chat: "Return tokenized input"
    Chat->>Model: "Generate with max_new_tokens"
    Model->>Chat: "Return generated text"
    Chat->>User: "Return response and history"
```

### Key Parameters

- `model_path`: Path to the model (e.g., "THUDM/LongWriter-glm4-9b" or "THUDM/LongWriter-llama3.1-8b")
- `trust_remote_code`: Must be set to `True` for proper model loading
- `torch_dtype`: Setting to `torch.bfloat16` enables efficient memory usage
- `device_map`: "auto" for automatic GPU allocation
- `max_new_tokens`: Controls the maximum length of generated text (up to 32768)
- `temperature`: Controls randomness in generation (lower values = more deterministic output)

Sources: [README.md:35-44]()

## High-Performance Deployment with vLLM

For applications requiring faster inference, LongWriter models can be deployed using the vLLM library. This deployment method enables generating 10,000+ words in just one minute, making it ideal for production environments with high throughput requirements.

### Code Implementation

```python
from vllm import LLM, SamplingParams

model = LLM(
    model="THUDM/LongWriter-glm4-9b",
    dtype="auto",
    trust_remote_code=True,
    tensor_parallel_size=1,
    max_model_len=32768,
    gpu_memory_utilization=1,
)
tokenizer = model.get_tokenizer()

stop_token_ids = [tokenizer.eos_token_id, tokenizer.get_command("<|user|>"), 
                 tokenizer.get_command("<|observation|>")]
generation_params = SamplingParams(
    temperature=0.5,
    top_p=0.8,
    top_k=50,
    max_tokens=32768,
    repetition_penalty=1,
    stop_token_ids=stop_token_ids
)

query = "Write a 10000-word China travel guide"
input_ids = tokenizer.build_chat_input(query, history=[], role='user').input_ids[0].tolist()
outputs = model.generate(
    sampling_params=generation_params,
    prompt_token_ids=[input_ids],
)
output = outputs[0]
print(output.outputs[0].text)
```

### Technical Workflow

The diagram below illustrates the vLLM deployment workflow:

```mermaid
sequenceDiagram
    participant User
    participant LLM as "vLLM.LLM"
    participant Tokenizer as "model.get_tokenizer()"
    participant Params as "SamplingParams"
    participant Generator as "model.generate()"
    
    User->>LLM: "Initialize with model path"
    User->>Tokenizer: "Get tokenizer from LLM"
    User->>Params: "Configure generation parameters"
    User->>Tokenizer: "build_chat_input(query, history, role)"
    Tokenizer->>User: "Return input_ids"
    User->>Generator: "Call with params and input_ids"
    Generator->>User: "Return generated text"
```

### Key Parameters

- `model`: Path to the model (e.g., "THUDM/LongWriter-glm4-9b")
- `dtype`: "auto" for automatic precision selection
- `trust_remote_code`: Must be set to `True` for proper model loading
- `tensor_parallel_size`: Number of GPUs for tensor parallelism
- `max_model_len`: Maximum sequence length (32768 for full context window)
- `gpu_memory_utilization`: Control GPU memory usage (1 = maximum utilization)
- `temperature`, `top_p`, `top_k`: Control generation diversity
- `max_tokens`: Maximum number of tokens to generate
- `stop_token_ids`: Tokens that signal the end of generation

Sources: [vllm_inference.py:1-30](), [README.md:18](), [README.md:49]()

## Interactive Web Demo Deployment

For interactive applications, LongWriter provides a web demo interface using Gradio. This creates a chat-like interface where users can interact with the model in real-time.

### Setup and Launch

To deploy the web demo:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

By default, this launches a local web server at `http://127.0.0.1:8008` and also creates a public sharable link.

### Web Demo Architecture

The diagram below illustrates the web demo architecture:

```mermaid
flowchart TD
    A["User"] -->|"Input Query"| B["Gradio Interface"]
    
    C["load_model_and_tokenizer()"] -->|"Initialize"| D["AutoModelForCausalLM"]
    C -->|"Initialize"| E["AutoTokenizer"]
    
    B -->|"Submit Query"| F["predict() Function"]
    
    F -->|"Process"| G["tokenizer.build_chat_input()"]
    G -->|"Provide"| H["model_inputs"]
    
    I["TextIteratorStreamer"] <-->|"Stream Tokens"| J["Thread(model.generate)"]
    
    H -->|"Input to"| J
    J -->|"Generate"| I
    I -->|"Stream to"| F
    F -->|"Update"| B
    B -->|"Display"| A
```

### Key Components

- `MODEL_PATH`: Environment variable for model path (defaults to "THUDM/LongWriter-glm4-9b")
- `load_model_and_tokenizer()`: Utility function to load model and tokenizer
- `StopOnTokens`: Custom stopping criteria for text generation
- `predict()`: Main function for generating text based on input
- `TextIteratorStreamer`: Enables token-by-token streaming for responsive UI
- `gr.Blocks()`: Gradio interface components

### UI Features

The web demo provides several interactive features:

- Chat history display
- Text input area
- System prompt configuration
- Clear history button
- Generation parameter controls:
  - Maximum length slider (up to 32768 tokens)
  - Top P slider (0-1)
  - Temperature slider (0.01-1)

Sources: [trans_web_demo.py:1-143](), [README.md:45-48]()

## Deployment Options Comparison

| Deployment Method | Implementation | Pros | Cons | Use Case |
|-------------------|----------------|------|------|----------|
| Transformers | Standard Python with `transformers` | Simple setup, official model support | Slower inference | Development, testing |
| vLLM | `vllm` library with optimized backend | 10,000+ words in one minute, efficient memory usage | More complex setup | Production, high-throughput |
| Web Demo | Gradio interface with streaming | Interactive UI, real-time response | Requires web server | Demonstrations, user testing |

## Technical Implementation Details

The following diagram shows how the three deployment options relate to the underlying LongWriter model architecture:

```mermaid
classDiagram
    class LongWriterModel {
        +THUDM/LongWriter-glm4-9b
        +THUDM/LongWriter-llama3.1-8b
    }
    
    class TransformersDeployment {
        +AutoModelForCausalLM
        +AutoTokenizer
        +model.chat()
        +torch_dtype
        +device_map
    }
    
    class vLLMDeployment {
        +vLLM.LLM
        +SamplingParams
        +model.generate()
        +tensor_parallel_size
        +gpu_memory_utilization
    }
    
    class WebDemoDeployment {
        +gr.Blocks()
        +TextIteratorStreamer
        +Thread(model.generate)
        +StopOnTokens
        +predict()
    }
    
    LongWriterModel <|-- TransformersDeployment
    LongWriterModel <|-- vLLMDeployment
    TransformersDeployment <|-- WebDemoDeployment
```

Each deployment method uses different techniques to optimize for specific use cases while accessing the same underlying LongWriter models.

Sources: [README.md:28-49](), [vllm_inference.py](), [trans_web_demo.py]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| ImportError | Missing dependencies | Ensure transformers>=4.43.0 is installed |
| CUDA out of memory | Model too large for GPU | Use torch_dtype=torch.bfloat16 or float16, reduce batch size |
| Generation stops early | Incorrect stopping criteria | Check stop_token_ids configuration |
| Web demo not accessible | Network configuration | Check server_name and server_port settings |
| Slow inference with transformers | Default implementation is not optimized | Switch to vLLM deployment for faster generation |

---

