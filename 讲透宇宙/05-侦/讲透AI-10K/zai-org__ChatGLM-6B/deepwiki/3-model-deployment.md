<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 3 Model Deployment · fetched 2026-11-19 -->

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils.py](utils.py)
- [web_demo2.py](web_demo2.py)

</details>



This document provides a comprehensive guide to deploying ChatGLM-6B across different hardware configurations and optimization strategies. It covers model loading approaches, hardware requirements, memory optimization techniques, and deployment targets ranging from single GPU systems to multi-GPU distributed setups and CPU-only environments.

For specific implementation details of single GPU deployment, see [Single GPU Deployment](#3.1). For multi-GPU and distributed deployment configurations, see [Multi-GPU and Distributed Deployment](#3.2). For CPU and alternative hardware deployment, see [CPU and Alternative Hardware](#3.3).

## Hardware Requirements and Memory Optimization

ChatGLM-6B supports multiple quantization levels that directly impact memory requirements and deployment feasibility across different hardware configurations.

| Quantization Level | Minimum GPU Memory (Inference) | Minimum GPU Memory (Fine-tuning) |
|-------------------|--------------------------------|----------------------------------|
| FP16 (No Quantization) | 13 GB | 14 GB |
| INT8 | 8 GB | 9 GB |
| INT4 | 6 GB | 7 GB |

### Memory Optimization Architecture

```mermaid
graph TB
    subgraph "Model_Sources"
        HF_BASE["THUDM/chatglm-6b"]
        HF_INT8["THUDM/chatglm-6b-int8"] 
        HF_INT4["THUDM/chatglm-6b-int4"]
        LOCAL["Local Model Path"]
    end
    
    subgraph "Loading_Methods"
        STANDARD["AutoModel.from_pretrained()"]
        QUANTIZE["model.quantize(8/4)"]
        DIRECT_QUANT["Pre-quantized Loading"]
    end
    
    subgraph "Precision_Targets"
        FP16["half() - 13GB GPU"]
        INT8["quantize(8) - 8GB GPU"]
        INT4["quantize(4) - 6GB GPU"]
        FLOAT["float() - 32GB CPU"]
    end
    
    subgraph "Device_Targets"
        CUDA["cuda() - NVIDIA GPU"]
        MPS["to('mps') - Apple Silicon"]
        CPU_TARGET["CPU Inference"]
        MULTI_GPU["Multi-GPU via accelerate"]
    end
    
    HF_BASE --> STANDARD
    HF_INT8 --> DIRECT_QUANT
    HF_INT4 --> DIRECT_QUANT
    LOCAL --> STANDARD
    
    STANDARD --> QUANTIZE
    STANDARD --> FP16
    DIRECT_QUANT --> INT8
    DIRECT_QUANT --> INT4
    QUANTIZE --> INT8
    QUANTIZE --> INT4
    
    FP16 --> CUDA
    FP16 --> MPS
    INT8 --> CUDA
    INT4 --> CUDA
    FLOAT --> CPU_TARGET
    FLOAT --> MPS
    
    CUDA --> MULTI_GPU
```

Sources: [README.md:124-131](), [README.md:243-259](), [README.md:262-272]()

## Model Loading Pipeline

The deployment process follows a consistent pattern from model source to target device, with different optimization strategies available at each stage.

### Core Loading Architecture

```mermaid
graph LR
    subgraph "Model_Initialization"
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        MODEL_LOAD["AutoModel.from_pretrained()"]
    end
    
    subgraph "Precision_Configuration"
        HALF_PRECISION["model.half()"]
        QUANTIZATION["model.quantize(bits)"]
        FLOAT_PRECISION["model.float()"]
    end
    
    subgraph "Device_Assignment"
        CUDA_SINGLE["model.cuda()"]
        MPS_DEVICE["model.to('mps')"]
        CPU_DEVICE["CPU inference"]
        MULTI_GPU_LOAD["load_model_on_gpus()"]
    end
    
    subgraph "Model_Evaluation"
        EVAL_MODE["model.eval()"]
        CHAT_READY["model.chat() / model.stream_chat()"]
    end
    
    TOKENIZER --> MODEL_LOAD
    MODEL_LOAD --> HALF_PRECISION
    MODEL_LOAD --> QUANTIZATION
    MODEL_LOAD --> FLOAT_PRECISION
    
    HALF_PRECISION --> CUDA_SINGLE
    HALF_PRECISION --> MPS_DEVICE
    QUANTIZATION --> CUDA_SINGLE
    FLOAT_PRECISION --> CPU_DEVICE
    FLOAT_PRECISION --> MPS_DEVICE
    
    MODEL_LOAD --> MULTI_GPU_LOAD
    
    CUDA_SINGLE --> EVAL_MODE
    MPS_DEVICE --> EVAL_MODE
    CPU_DEVICE --> EVAL_MODE
    MULTI_GPU_LOAD --> EVAL_MODE
    
    EVAL_MODE --> CHAT_READY
```

Sources: [README.md:141-148](), [web_demo2.py:13-17](), [utils.py:38-52]()

## Deployment Strategies by Hardware Configuration

### Single GPU Deployment

Standard single GPU deployment uses the `AutoModel.from_pretrained()` method with precision and device configuration:

```python
# FP16 precision - requires 13GB GPU memory
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).half().cuda()

# INT4 quantization - requires 6GB GPU memory  
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).quantize(4).half().cuda()

# Pre-quantized model loading
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).half().cuda()
```

Sources: [README.md:144](), [README.md:247](), [README.md:257]()

### Multi-GPU Distribution

The `utils.py` module provides specialized functions for multi-GPU deployment using the `accelerate` library:

```mermaid
graph TB
    subgraph "Multi_GPU_Utils"
        AUTO_CONFIG["auto_configure_device_map(num_gpus)"]
        LOAD_MULTI["load_model_on_gpus(checkpoint_path, num_gpus)"]
    end
    
    subgraph "Device_Mapping"
        WORD_EMBED["transformer.word_embeddings -> GPU 0"]
        FINAL_NORM["transformer.final_layernorm -> GPU 0"] 
        LM_HEAD["lm_head -> GPU 0"]
        LAYERS["transformer.layers.{i} -> GPU distribution"]
    end
    
    subgraph "Accelerate_Integration"
        DISPATCH["dispatch_model(model, device_map)"]
        DEVICE_MAP["Custom device_map Dict"]
    end
    
    AUTO_CONFIG --> WORD_EMBED
    AUTO_CONFIG --> FINAL_NORM
    AUTO_CONFIG --> LM_HEAD
    AUTO_CONFIG --> LAYERS
    
    LOAD_MULTI --> AUTO_CONFIG
    LOAD_MULTI --> DISPATCH
    
    DEVICE_MAP --> DISPATCH
    
    WORD_EMBED --> DISPATCH
    FINAL_NORM --> DISPATCH
    LM_HEAD --> DISPATCH
    LAYERS --> DISPATCH
```

The `auto_configure_device_map()` function distributes 30 total layers (28 transformer layers + 2 additional layers) across multiple GPUs, ensuring critical components remain on GPU 0 to avoid device mismatch issues.

Sources: [utils.py:8-35](), [utils.py:38-52](), [README.md:291-296]()

### CPU and Alternative Hardware

CPU deployment requires different precision handling and memory considerations:

```python
# CPU deployment - requires 32GB system memory
model = AutoModel.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True).float()

# Apple Silicon with MPS backend
model = AutoModel.from_pretrained("your local path", trust_remote_code=True).half().to('mps')

# CPU with pre-quantized model - reduced memory requirements
model = AutoModel.from_pretrained("THUDM/chatglm-6b-int4", trust_remote_code=True).float()
```

Sources: [README.md:264](), [README.md:280](), [README.md:286]()

## Integration with User Interfaces

Deployment configurations integrate seamlessly with various user interface implementations:

### Interface Integration Patterns

```mermaid
graph LR
    subgraph "Deployment_Config"
        MODEL_LOAD["Model Loading Strategy"]
        DEVICE_CONFIG["Device Configuration"]
        MEMORY_OPT["Memory Optimization"]
    end
    
    subgraph "Interface_Implementations"
        CLI_DEMO["cli_demo.py"]
        WEB_GRADIO["web_demo.py"]
        WEB_STREAMLIT["web_demo2.py"]
        API_SERVICE["api.py"]
        VISION_CLI["cli_demo_vision.py"]
        VISION_WEB["web_demo_vision.py"]
    end
    
    subgraph "Common_Methods"
        MODEL_CHAT["model.chat()"]
        STREAM_CHAT["model.stream_chat()"]
        TOKENIZER_USAGE["tokenizer processing"]
    end
    
    MODEL_LOAD --> CLI_DEMO
    MODEL_LOAD --> WEB_GRADIO
    MODEL_LOAD --> WEB_STREAMLIT
    MODEL_LOAD --> API_SERVICE
    MODEL_LOAD --> VISION_CLI
    MODEL_LOAD --> VISION_WEB
    
    DEVICE_CONFIG --> MODEL_LOAD
    MEMORY_OPT --> MODEL_LOAD
    
    CLI_DEMO --> MODEL_CHAT
    WEB_GRADIO --> STREAM_CHAT
    WEB_STREAMLIT --> STREAM_CHAT
    API_SERVICE --> MODEL_CHAT
    VISION_CLI --> MODEL_CHAT
    VISION_WEB --> STREAM_CHAT
    
    MODEL_CHAT --> TOKENIZER_USAGE
    STREAM_CHAT --> TOKENIZER_USAGE
```

Sources: [web_demo2.py:13-17](), [web_demo2.py:40-43](), [README.md:212-216]()

## Performance and Optimization Considerations

### Quantization Trade-offs

Model quantization significantly reduces memory requirements but introduces performance trade-offs:

- **FP16**: Baseline performance, 13GB GPU memory requirement
- **INT8**: Minimal performance loss, 8GB GPU memory requirement  
- **INT4**: Noticeable but acceptable performance degradation, 6GB GPU memory requirement

The quantization process initially requires loading the full FP16 model in memory (13GB) before compression, unless using pre-quantized model variants.

### Context Length Scaling

ChatGLM-6B uses relative position encoding supporting theoretically unlimited context length, but performance degrades beyond the 2048 token training length. Memory consumption scales with conversation history length across all deployment configurations.

Sources: [README.md:250-252](), [README.md:254-255]()

---

