<!-- source: DeepWiki mcp.deepwiki.com · repo jzhang38/TinyLlama · page 5 Usage and Applications · fetched 2026-11-26 -->

# Usage and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft/simple_inference.py](sft/simple_inference.py)
- [sft/simple_inference2.py](sft/simple_inference2.py)

</details>



This document provides a comprehensive guide on how to use TinyLlama models for various applications. It covers the different ways to load and run inference with TinyLlama models, demonstrates practical examples, and explains specialized application scenarios. For information about the model architecture, see [Model Architecture](#2), and for the fine-tuning process, see [Supervised Fine-Tuning](#3.3).

## Overview of TinyLlama Models

TinyLlama offers several model variants that can be used for different applications, divided into two main categories: base models and chat models.

### Base Models

Base models are the foundation models trained on the complete dataset without specific fine-tuning for conversations. These models are suitable for general-purpose text generation and as building blocks for further fine-tuning.

| Model | Tokens | Checkpoint Link |
|-------|--------|----------------|
| TinyLlama-1.1B (105B tokens) | 105B | PY007/TinyLlama-1.1B-step-50K-105b |
| TinyLlama-1.1B (503B tokens) | 503B | PY007/TinyLlama-1.1B-intermediate-step-240k-503b |
| TinyLlama-1.1B (1T tokens) | 1T | PY007/TinyLlama-1.1B-intermediate-step-480k-1T |
| TinyLlama-1.1B (1.5T tokens) | 1.5T | PY007/TinyLlama-1.1B-intermediate-step-715k-1.5T |
| TinyLlama-1.1B (2T tokens) | 2T | TinyLlama/TinyLlama-1.1B-intermediate-step-955k-token-2T |
| TinyLlama-1.1B (2.5T tokens) | 2.5T | TinyLlama/TinyLlama-1.1B-intermediate-step-1195k-token-2.5T |
| TinyLlama-1.1B (3T tokens) | 3T | TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T |

### Chat Models

Chat models are fine-tuned versions of the base models, specifically optimized for conversation scenarios.

| Model | Base | Checkpoint Link |
|-------|------|----------------|
| TinyLlama-1.1B-Chat-V0.1 | 503B tokens | PY007/TinyLlama-1.1B-Chat-v0.1 |
| TinyLlama-1.1B-Chat-V0.3 | 1T tokens | PY007/TinyLlama-1.1B-Chat-v0.3 |
| TinyLlama-1.1B-Chat-V0.4 | 1.5T tokens | TinyLlama/TinyLlama-1.1B-Chat-v0.4 |

Sources: [README.md:33-52]()

## Inference Methods

There are several ways to run inference with TinyLlama models, each with different performance characteristics and deployment requirements.

### Model Loading and Inference Flow

**Diagram: TinyLlama Inference Methods**
```mermaid
flowchart TD
    subgraph "Model Selection"
        BASEM["Base Models"]
        CHATM["Chat Models"]
    end

    subgraph "Framework Choice"
        HF["HuggingFace Transformers"]
        VLLM["vLLM"]
        CPP["llama.cpp"]
    end

    subgraph "Inference Configuration"
        TOK["Tokenization"]
        GEN["Generation Parameters"]
        DTY["Data Type (FP16/INT8/INT4)"]
    end

    subgraph "Output Processing"
        DETOK["Detokenization"]
        PP["Post-processing"]
    end

    BASEM --> HF & VLLM & CPP
    CHATM --> HF & VLLM & CPP
    
    HF & VLLM & CPP --> TOK
    TOK --> GEN
    GEN --> DTY
    DTY --> DETOK
    DETOK --> PP
```

Sources: [README.md:114-120]()

### Using HuggingFace Transformers

The most straightforward way to use TinyLlama is through the HuggingFace Transformers library:

```python
from transformers import AutoTokenizer
import transformers 
import torch

# Load model and tokenizer
model_name = "PY007/TinyLlama-1.1B-Chat-v0.1"
tokenizer = AutoTokenizer.from_pretrained(model_name)
pipeline = transformers.pipeline(
    "text-generation",
    model=model_name,
    torch_dtype=torch.float16,
    device_map="auto",
)

# Format prompt
prompt = "Give me detailed info about Joe Biden."
formatted_prompt = f"### Human: {prompt} ### Assistant:"

# Generate response
sequences = pipeline(
    formatted_prompt,
    do_sample=True,
    top_k=50,
    top_p=0.9,
    num_return_sequences=1,
    repetition_penalty=1.1,
    max_new_tokens=1024,
)

# Print result
for seq in sequences:
    print(f"Result: {seq['generated_text']}")
```

Sources: [sft/simple_inference.py:1-29]()

### Using vLLM

vLLM provides significantly faster inference, especially for batch processing and serving:

**Diagram: vLLM Inference Pipeline**
```mermaid
flowchart LR
    subgraph "vLLM Framework"
        LOAD["Load TinyLlama Model"]
        CACHE["KV Cache Management"]
        PAGEA["Paged Attention"]
        BATCH["Continuous Batching"]
    end

    subgraph "Performance"
        THRU["7094.5 tokens/sec\non A40 GPU"]
    end

    LOAD --> CACHE --> PAGEA --> BATCH --> THRU
```

Example of using vLLM with TinyLlama:

```python
from vllm import LLM, SamplingParams

# Initialize the model
model = LLM(model="PY007/TinyLlama-1.1B-Chat-v0.1", dtype="half")

# Set sampling parameters
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.9,
    max_tokens=1024,
)

# Format prompt
prompt = "### Human: Explain quantum computing in simple terms. ### Assistant:"

# Generate completion
outputs = model.generate([prompt], sampling_params)

# Print result
print(outputs[0].outputs[0].text)
```

Sources: [README.md:118-119]()

### Using llama.cpp

For deployment on edge devices or CPU-only environments, llama.cpp provides efficient inference:

**Diagram: llama.cpp Deployment Flow**
```mermaid
flowchart TD
    subgraph "Model Conversion"
        HF["HuggingFace Model"]
        GGUF["GGUF Format"]
    end

    subgraph "Quantization"
        Q4["4-bit Quantization"]
        Q5["5-bit Quantization"]
        Q8["8-bit Quantization"]
    end

    subgraph "Deployment"
        CPU["CPU Inference"]
        EDGE["Edge Devices"]
        MOB["Mobile Deployment"]
    end

    HF --> GGUF
    GGUF --> Q4 & Q5 & Q8
    Q4 & Q5 & Q8 --> CPU & EDGE & MOB
```

Example command for using llama.cpp:

```bash
# Convert model to GGUF format (if needed)
python3 convert.py /path/to/TinyLlama-1.1B-Chat-v0.1

# Quantize and run inference
./quantize /path/to/gguf-model.bin q4_0
./main -m /path/to/gguf-model-q4_0.bin -n 1024 -p "### Human: Tell me about climate change. ### Assistant:"
```

Sources: [README.md:117-118]()

## Application Scenarios

TinyLlama can be used in a variety of application scenarios due to its small size and efficient inference.

### Speculative Decoding Assistant

One of the key applications of TinyLlama is to serve as a speculative decoding assistant for larger models, improving their inference speed.

**Diagram: Speculative Decoding with TinyLlama**
```mermaid
sequenceDiagram
    participant User
    participant "TinyLlama-1.1B" as Small
    participant "LargeModel (7B+)" as Large

    User->>Small: Input prompt
    Small->>Small: Generate candidate tokens quickly
    Small->>Large: Send prompt + candidate tokens
    Large->>Large: Verify candidates (parallel)
    Large->>User: Return verified response
    
    Note over Small,Large: TinyLlama generates candidate tokens<br>that the larger model verifies in parallel,<br>significantly accelerating inference
```

Sources: [README.md:59-61](), [README.md:19]()

### Edge Computing Applications

TinyLlama's compact size makes it suitable for deployment on devices with limited resources:

**Diagram: TinyLlama in Edge Computing**
```mermaid
flowchart TD
    subgraph "TinyLlama Model"
        QM["Quantized Model\n(~637MB at 4-bit)"]
    end

    subgraph "Edge Devices"
        PHONE["Smartphones"]
        EMB["Embedded Systems"]
        IOT["IoT Devices"]
        RASP["Raspberry Pi"]
    end

    subgraph "Applications"
        OFFT["Offline Translation"]
        ASST["Local Assistant"]
        ANAL["On-device Analysis"]
    end

    QM --> PHONE & EMB & IOT & RASP
    PHONE & EMB & IOT & RASP --> OFFT & ASST & ANAL
```

Sources: [README.md:61-62]()

### Real-time Applications

The small size and fast inference speed make TinyLlama suitable for real-time applications:

**Diagram: Real-time Application Architecture**
```mermaid
flowchart LR
    subgraph "Game Engine"
        INP["Player Input"]
        GAME["Game State"]
        RESP["NPC Response"]
    end

    subgraph "TinyLlama Integration"
        CONT["Context Builder"]
        MODEL["TinyLlama-1.1B"]
        PARSE["Response Parser"]
    end

    INP --> GAME
    GAME --> CONT
    CONT --> MODEL
    MODEL --> PARSE
    PARSE --> RESP
    RESP --> GAME
```

Sources: [README.md:62]()

## Inference Performance

TinyLlama offers impressive inference performance across different deployment options:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------|----------|-------------------------|
| llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

This performance enables various real-time applications and efficient processing even on consumer hardware.

Sources: [README.md:114-120]()

## Example Usage Patterns

### Base Model Inference

For generic text generation with a base model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "PY007/TinyLlama-1.1B-intermediate-step-1431k-3T"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    torch_dtype=torch.float16, 
    device_map="auto"
)

# Generate text
input_text = "The key to solving climate change is"
input_ids = tokenizer(input_text, return_tensors="pt").input_ids.to(model.device)

outputs = model.generate(
    input_ids,
    max_new_tokens=100,
    do_sample=True,
    top_p=0.95,
    top_k=50,
    temperature=0.8,
)

generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

### Chat Model Inference

For conversational applications with a chat model:

```python
from transformers import AutoTokenizer
import transformers
import torch

# Load model and tokenizer
model_name = "TinyLlama/TinyLlama-1.1B-Chat-v0.4"
tokenizer = AutoTokenizer.from_pretrained(model_name)
pipeline = transformers.pipeline(
    "text-generation",
    model=model_name,
    torch_dtype=torch.float16,
    device_map="auto",
)

# Format prompt
prompt = "How to get into a good university?"
formatted_prompt = f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"

# Generate response
sequences = pipeline(
    formatted_prompt,
    do_sample=True,
    top_k=50,
    top_p=0.9,
    num_return_sequences=1,
    repetition_penalty=1.1,
    max_new_tokens=1024,
)

# Print result
for seq in sequences:
    print(f"Result: {seq['generated_text']}")
```

Sources: [sft/simple_inference2.py:1-31]()

## Multi-turn Conversation Example

For multi-turn conversations with a chat model:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
model_name = "TinyLlama/TinyLlama-1.1B-Chat-v0.4"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16,
    device_map="auto"
)

# Function to generate responses
def chat(message, history=[]):
    # Format conversation history
    formatted_prompt = ""
    for h in history:
        formatted_prompt += f"<|im_start|>user\n{h['user']}<|im_end|>\n<|im_start|>assistant\n{h['assistant']}<|im_end|>\n"
    
    # Add current message
    formatted_prompt += f"<|im_start|>user\n{message}<|im_end|>\n<|im_start|>assistant\n"
    
    # Generate response
    input_ids = tokenizer(formatted_prompt, return_tensors="pt").input_ids.to(model.device)
    output = model.generate(
        input_ids,
        max_new_tokens=512,
        do_sample=True,
        top_p=0.9,
        temperature=0.7,
        repetition_penalty=1.1,
    )
    
    # Decode and extract response
    response = tokenizer.decode(output[0][input_ids.shape[1]:], skip_special_tokens=False)
    response = response.split("<|im_end|>")[0].strip()
    
    # Update history
    history.append({"user": message, "assistant": response})
    return response, history

# Example usage
response, history = chat("Tell me about the solar system")
print(f"Assistant: {response}\n")

response, history = chat("What's the largest planet?", history)
print(f"Assistant: {response}\n")
```

## Summary

TinyLlama offers a versatile, efficient language model that can be deployed across various platforms and application scenarios. Its small size (1.1B parameters) and optimization for inference speed make it particularly suitable for resource-constrained environments, real-time applications, and as a speculative decoding assistant for larger models.

Whether deployed via HuggingFace Transformers, vLLM, or llama.cpp, TinyLlama provides a balance of performance and efficiency that enables many practical applications that would be challenging with larger models.

For more specific usage scenarios, refer to:
- [Chat Interface](#5.1) for details on using the Gradio-based chat interface
- [Inference Examples](#5.2) for more detailed inference examples
- [Speculative Decoding](#5.3) for implementation details of speculative decoding
- [Deployment Options](#5.4) for more information on deployment configurations

---

