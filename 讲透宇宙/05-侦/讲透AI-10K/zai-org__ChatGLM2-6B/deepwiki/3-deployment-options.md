<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 3 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of deployment methods for ChatGLM2-6B, covering interface options, hardware configurations, and quantization strategies. It serves as a navigation guide to help you select the appropriate deployment approach based on your use case and available resources.

**Related Pages:**
- For basic model loading and inference code, see [Basic Usage & Model Loading](#2.2)
- For detailed implementation of specific interfaces, see child pages:
  - [Web Demonstrations](#3.1)
  - [Command Line Interface](#3.2)
  - [API Deployment](#3.3)
  - [Hardware Deployment Configurations](#3.4)

---

## Deployment Architecture Overview

ChatGLM2-6B provides multiple deployment paths that can be categorized into two dimensions: **interface type** (how users interact) and **hardware configuration** (where the model runs). The following diagram maps these deployment options to their concrete implementations in the codebase.

```mermaid
graph TB
    subgraph "User Interface Layer"
        GradioDemo["web_demo.py<br/>Gradio Interface"]
        StreamlitDemo["web_demo2.py<br/>Streamlit Interface"]
        CLIDemo["cli_demo.py<br/>Command Line"]
        FastAPIServer["api.py<br/>FastAPI Server"]
        OpenAIAPI["openai_api.py<br/>OpenAI-compatible API"]
    end
    
    subgraph "Model Loading Layer"
        GradioDemo --> AutoModel["AutoModel.from_pretrained()"]
        StreamlitDemo --> AutoModel
        CLIDemo --> AutoModel
        FastAPIServer --> AutoModel
        OpenAIAPI --> AutoModel
        
        AutoModel --> DeviceMap["Device Placement"]
    end
    
    subgraph "Hardware Execution Backends"
        DeviceMap --> CUDA["device='cuda'<br/>GPU Deployment"]
        DeviceMap --> CPU["float()<br/>CPU Deployment"]
        DeviceMap --> MPS["to('mps')<br/>Mac MPS Backend"]
        DeviceMap --> MultiGPU["load_model_on_gpus()<br/>utils.py"]
    end
    
    subgraph "Quantization Options"
        CUDA --> FP16Quant["Default FP16/BF16<br/>13.1 GB VRAM"]
        CUDA --> INT8Quant["quantize(8)<br/>8.2 GB VRAM"]
        CUDA --> INT4Quant["quantize(4)<br/>5.5 GB VRAM"]
        CPU --> CPUFloat["32 GB RAM"]
        CPU --> CPUINT4["INT4 Quantized<br/>16 GB RAM"]
        MPS --> MPSDefault["13 GB Memory"]
        MultiGPU --> DistributedLoad["accelerate library<br/>Splits across GPUs"]
    end
    
    subgraph "Response Generation"
        FP16Quant --> ChatMethod["model.chat(tokenizer, prompt, history)"]
        INT8Quant --> ChatMethod
        INT4Quant --> ChatMethod
        CPUFloat --> ChatMethod
        CPUINT4 --> ChatMethod
        MPSDefault --> ChatMethod
        DistributedLoad --> ChatMethod
        
        ChatMethod --> StreamChat["model.stream_chat()<br/>Streaming responses"]
    end
```

**Sources:** [README.md:174-348](), [README_EN.md:156-268]()

---

## Interface Options Summary

ChatGLM2-6B provides five distinct interface implementations, each optimized for different use cases:

| Interface | File | Use Case | Key Features |
|-----------|------|----------|--------------|
| **Gradio Web** | `web_demo.py` | Quick interactive testing, demos | Browser-based, markdown rendering via `mdtex2html`, supports multi-turn dialogue |
| **Streamlit Web** | `web_demo2.py` | Streamlined UI, parameter tuning | Session state management, adjustable parameters (max_length, top_p, temperature) |
| **CLI** | `cli_demo.py` | Terminal-based interaction, debugging | Real-time streaming, history management, signal handling (Ctrl+C graceful exit) |
| **FastAPI** | `api.py` | Basic HTTP API integration | JSON request/response, `torch_gc()` memory cleanup |
| **OpenAI-compatible** | `openai_api.py` | Drop-in ChatGPT replacement | `/v1/chat/completions` endpoint, SSE streaming, compatible with ChatGPT-Next-Web |

**Sources:** [README.md:233-300](), [README_EN.md:194-237]()

---

## Hardware Configuration Matrix

The following diagram illustrates how different hardware configurations interact with quantization levels and maps them to specific code patterns in the deployment scripts:

```mermaid
graph LR
    subgraph "Quantization Methods"
        DefaultLoad["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b<br/>trust_remote_code=True"]
        QuantLoad["AutoModel.from_pretrained<br/>THUDM/chatglm2-6b-int4<br/>trust_remote_code=True"]
        RuntimeQuant["model.quantize(4 or 8)"]
    end
    
    subgraph "Device Placement Patterns"
        DefaultLoad --> GPUPlace["device='cuda'<br/>or .cuda()"]
        DefaultLoad --> CPUPlace["float()"]
        DefaultLoad --> MACPlace["to('mps')"]
        DefaultLoad --> MultiPlace["load_model_on_gpus<br/>num_gpus=N"]
        
        QuantLoad --> GPUPlace
        QuantLoad --> CPUPlace
        
        RuntimeQuant --> GPUPlace
    end
    
    subgraph "Memory Requirements"
        GPUPlace --> FP16Mem["FP16: 13.1 GB"]
        GPUPlace --> INT8Mem["INT8: 8.2 GB"]
        GPUPlace --> INT4Mem["INT4: 5.5 GB"]
        
        CPUPlace --> CPUFullMem["FP32: ~32 GB RAM"]
        CPUPlace --> CPUINT4Mem["INT4: ~16 GB RAM<br/>requires gcc + openmp"]
        
        MACPlace --> MACMem["13 GB unified memory<br/>PyTorch-Nightly required"]
        
        MultiPlace --> DistMem["Split across GPUs<br/>via accelerate"]
    end
```

**Sources:** [README.md:303-348](), [README_EN.md:238-268]()

---

## Quantization Levels and Performance Trade-offs

ChatGLM2-6B supports multiple quantization levels, each with specific memory requirements and performance characteristics. The model leverages PyTorch 2.0's `torch.nn.functional.scaled_dot_product_attention` for efficient computation.

### Memory Requirements by Quantization Level

| Quantization | Encoding 2048 Tokens | Decoding 8192 Tokens | Loading Method |
|--------------|---------------------|----------------------|----------------|
| **FP16/BF16** | 13.1 GB | 12.8 GB | Default `from_pretrained()` |
| **INT8** | 8.2 GB | 8.1 GB | `model.quantize(8)` or load `chatglm2-6b-int8` |
| **INT4** | 5.5 GB | 5.1 GB | `model.quantize(4)` or load `chatglm2-6b-int4` |

**Note:** Memory usage assumes PyTorch 2.0+. Older PyTorch versions fall back to naive attention implementation with higher memory consumption.

**Sources:** [README.md:135-142](), [README_EN.md:118-124]()

### Quantization Impact on Accuracy

Quantization introduces minimal performance degradation:

| Quantization | MMLU Accuracy | C-Eval dev Accuracy | Quality Loss |
|--------------|---------------|---------------------|--------------|
| **BF16** (baseline) | 45.47 | 53.57 | 0% (reference) |
| **INT4** | 43.13 | 50.30 | ~5% relative |

The INT4 quantization maintains acceptable performance for most production use cases while reducing VRAM requirements by ~58% (13.1GB → 5.5GB).

**Sources:** [README.md:143-148]()

---

## Deployment Decision Flow

This diagram helps you select the appropriate deployment configuration based on your hardware constraints and performance requirements:

```mermaid
graph TD
    Start["Deployment Planning"]
    
    Start --> HasGPU{"GPU Available?"}
    
    HasGPU -->|Yes| CheckVRAM{"VRAM Capacity?"}
    HasGPU -->|No| CheckRAM{"RAM Available?"}
    
    CheckVRAM -->|">13 GB"| UseFP16["Use FP16<br/>AutoModel.from_pretrained<br/>device='cuda'"]
    CheckVRAM -->|"8-13 GB"| UseINT8["Use INT8<br/>model.quantize(8)<br/>8.2 GB VRAM"]
    CheckVRAM -->|"6-8 GB"| UseINT4["Use INT4<br/>chatglm2-6b-int4<br/>5.5 GB VRAM"]
    CheckVRAM -->|"<6 GB"| MultiGPUOption{"Multiple GPUs?"}
    
    MultiGPUOption -->|Yes| UseMultiGPU["Multi-GPU Split<br/>from utils import load_model_on_gpus<br/>model = load_model_on_gpus"]
    MultiGPUOption -->|No| FallbackCPU["Fallback to CPU<br/>or use Community Accelerators"]
    
    CheckRAM -->|">32 GB"| UseCPUFull["CPU Full Precision<br/>model.float()"]
    CheckRAM -->|"16-32 GB"| UseCPUINT4["CPU INT4<br/>chatglm2-6b-int4<br/>Install gcc + openmp"]
    CheckRAM -->|"<16 GB"| NotSupported["Not Supported<br/>Consider cloud deployment"]
    
    HasGPU -->|Mac with Apple Silicon| UseMPS["Mac MPS Backend<br/>model.to('mps')<br/>Install PyTorch-Nightly"]
```

**Sources:** [README.md:303-348](), [README_EN.md:238-268]()

---

## Interface-Specific Deployment Patterns

### Web Demo Deployment Pattern

Both Gradio and Streamlit demos follow a similar initialization pattern but differ in UI rendering:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "web_demo.py or web_demo2.py"
    participant AutoModel as "AutoModel.from_pretrained()"
    participant Model as "model.chat() or stream_chat()"
    
    User->>Interface: python web_demo.py
    Interface->>AutoModel: Load model + tokenizer
    AutoModel-->>Interface: model, tokenizer instances
    Interface->>Interface: Launch UI server (Gradio/Streamlit)
    Interface-->>User: URL (e.g., http://localhost:7860)
    
    User->>Interface: Submit prompt via browser
    Interface->>Model: model.stream_chat(tokenizer, prompt, history)
    Model-->>Interface: Yield response chunks
    Interface-->>User: Display streaming response
    Interface->>Interface: Update history
```

**Key Code Symbols:**
- **Gradio:** Uses `mdtex2html.convert()` for markdown rendering [web_demo.py]()
- **Streamlit:** Uses `st.session_state` for history management [web_demo2.py]()
- Both call `model.stream_chat()` for real-time response generation

**Sources:** [README.md:233-247](), [README_EN.md:194-204]()

### CLI Deployment Pattern

The command-line interface provides the most direct access to the model with minimal overhead:

```python
# Pattern from cli_demo.py
from transformers import AutoTokenizer, AutoModel
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).cuda()
model = model.eval()

# Interactive loop with streaming
for response, history in model.stream_chat(tokenizer, query, history=history):
    # Display response in real-time
```

**Sources:** [README.md:249-259](), [README_EN.md:206-216]()

### API Server Deployment Patterns

ChatGLM2-6B provides two API implementations with different compatibility targets:

| API Type | File | Endpoint | Response Format | Streaming Support |
|----------|------|----------|-----------------|-------------------|
| **FastAPI Basic** | `api.py` | `POST /` | JSON | No |
| **OpenAI-compatible** | `openai_api.py` | `POST /v1/chat/completions` | JSON or SSE | Yes (via `stream=True`) |

**FastAPI Server Pattern:**
```python
# From api.py
@app.post("/")
async def create_item(request: Request):
    json_post_raw = await request.json()
    response, history = model.chat(tokenizer, 
                                   json_post_raw.get('prompt'),
                                   history=json_post_raw.get('history'))
    torch_gc()  # GPU memory cleanup
    return {"response": response, "history": history, ...}
```

**OpenAI-compatible API Pattern:**
```python
# From openai_api.py
@app.post("/v1/chat/completions")
async def create_chat_completion(request: ChatCompletionRequest):
    if request.stream:
        # Return Server-Sent Events (SSE)
        return EventSourceResponse(predict(...))
    else:
        # Return standard JSON response
```

The OpenAI-compatible API enables drop-in replacement for applications built on the ChatGPT API, such as ChatGPT-Next-Web.

**Sources:** [README.md:261-300](), [README_EN.md:218-237]()

---

## Multi-GPU Deployment Implementation

For models that exceed single GPU capacity or to distribute load across multiple GPUs, use the `load_model_on_gpus()` utility function:

```python
# From README.md code example
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)
```

This function leverages the `accelerate` library to automatically split the model across GPUs. You can also specify a custom `device_map` for manual layer distribution.

**Sources:** [README.md:342-348](), [utils.py]()

---

## CPU Deployment Considerations

CPU deployment requires specific configurations depending on quantization level:

### Full Precision CPU Deployment
```python
# Requires ~32GB RAM
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).float()
```

### INT4 Quantized CPU Deployment
```python
# Requires ~16GB RAM + gcc + openmp
model = AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).float()
```

**Platform-specific Requirements:**
- **Linux:** Most distributions ship with `gcc` and `openmp` pre-installed
- **Windows:** Install TDM-GCC with openmp option enabled (tested with TDM-GCC 10.3.0)
- **macOS:** Requires manual OpenMP installation (see [macOS OpenMP Issues](#7.1))

**Sources:** [README.md:315-325](), [README_EN.md:251-257]()

---

## Mac Deployment with MPS Backend

For Apple Silicon or AMD GPU-equipped Macs, use the Metal Performance Shaders (MPS) backend:

**Prerequisites:**
- Install PyTorch-Nightly (version format: `2.x.x.dev2023xxxx`)
- Load model from local path (HuggingFace Hub direct loading not supported on macOS)

**Deployment Pattern:**
```python
# Must load from local path
model = AutoModel.from_pretrained("your_local_path", trust_remote_code=True).to('mps')
```

**Memory Considerations:**
- FP16 model requires ~13GB unified memory
- Machines with <16GB will use virtual memory (swap), significantly degrading performance
- INT4 quantization on MPS uses CPU backend (CUDA kernels unavailable)

**Sources:** [README.md:327-340](), [README_EN.md:258-268]()

---

## Community Accelerator Integration

Several community projects provide optimized inference for specific hardware platforms:

| Accelerator | Repository | Target Platform | Performance |
|-------------|-----------|-----------------|-------------|
| **fastllm** | [ztxz16/fastllm](https://github.com/ztxz16/fastllm/) | Multi-platform | 10,000+ tokens/s batch inference (single GPU)<br/>4-5 tokens/s on mobile (Snapdragon 865) |
| **chatglm.cpp** | [li-plus/chatglm.cpp](https://github.com/li-plus/chatglm.cpp) | CPU (Mac/Linux) | Real-time dialogue on MacBook |
| **ChatGLM2-TPU** | [sophgo/ChatGLM2-TPU](https://github.com/sophgo/ChatGLM2-TPU) | BM1684X TPU | ~5 tokens/s on edge chip (16T@FP16, 16GB DDR) |

These accelerators implement custom kernels and optimizations beyond the official implementation, targeting edge devices and specialized hardware.

**Sources:** [README.md:57-60](), [README_EN.md:51-55]()

---

## Summary: Deployment Selection Guide

**Choose Based on Your Scenario:**

1. **Quick Testing/Demo:** Use Gradio web demo (`python web_demo.py`)
2. **Development/Debugging:** Use CLI demo (`python cli_demo.py`)
3. **Production API:** Use OpenAI-compatible API (`python openai_api.py`) for ChatGPT compatibility
4. **Custom Integration:** Use FastAPI server (`python api.py`) for simple JSON API

**Hardware Selection:**
- **High-end GPU (>13GB VRAM):** FP16 for best quality
- **Mid-range GPU (8-13GB VRAM):** INT8 quantization
- **Consumer GPU (6-8GB VRAM):** INT4 quantization
- **Multiple GPUs:** `load_model_on_gpus()` with `accelerate`
- **CPU-only:** INT4 with gcc/openmp (slower but functional)
- **Mac:** MPS backend with PyTorch-Nightly

For detailed implementation of each deployment method, refer to the child pages listed at the beginning of this document.

**Sources:** [README.md:174-348](), [README_EN.md:156-268]()

---

