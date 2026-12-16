<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-01 · page 3 Deployment · fetched 2026-12-14 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/vllm_deployment_guild.md](docs/vllm_deployment_guild.md)
- [docs/vllm_deployment_guild_cn.md](docs/vllm_deployment_guild_cn.md)

</details>



This page provides an overview of deployment options and considerations for MiniMax models. It covers the main deployment methods, hardware requirements, and configuration settings to effectively deploy both MiniMax-Text-01 and MiniMax-VL-01 models.

For detailed step-by-step instructions on vLLM deployment, see [vLLM Deployment Guide](#3.1). For information on integrating the models with HuggingFace, see [HuggingFace Integration](#3.2).

## Deployment Options Overview

MiniMax models can be deployed using two main approaches:

1. **vLLM Deployment (Recommended for Production)**: Optimized for high throughput and efficient memory management, ideal for production environments
2. **HuggingFace Integration**: More flexible solution with lower setup complexity, suitable for experimentation and development

```mermaid
flowchart LR
    subgraph "Deployment Methods"
        vLLM["vLLM Deployment"]
        HF["HuggingFace Integration"]
    end
    
    subgraph "Models"
        Text01["MiniMax-Text-01\n456B parameters"]
        VL01["MiniMax-VL-01\nMultimodal model"]
    end
    
    subgraph "Use Cases"
        Production["Production Serving\n- High throughput\n- Memory efficiency"]
        Development["Development & Testing\n- Flexibility\n- Ease of use"]
    end
    
    Text01 --> vLLM
    Text01 --> HF
    VL01 --> HF
    
    vLLM --> Production
    HF --> Development
    HF -.-> Production
```

Sources: [README.md:344-354](), [docs/vllm_deployment_guild.md:1-13]()

## Hardware Requirements

Efficient deployment of MiniMax models requires specific hardware configurations depending on your context length requirements:

| Model | GPU Configuration | Maximum Context Length | Recommended For |
|-------|-------------------|------------------------|-----------------|
| MiniMax-Text-01 | 8x H800 GPUs | Up to 2 million tokens | High-performance production |
| MiniMax-Text-01 | 8x H20 GPUs | Up to 5 million tokens | Ultra-long context processing |
| MiniMax-VL-01 | 8x H800/H20 GPUs | Varies by configuration | Multimodal applications |

For all deployment options, you should ensure:
- Sufficient system memory (RAM)
- Fast storage for model weights
- High-bandwidth network for serving

Sources: [docs/vllm_deployment_guild.md:14-15](), [docs/vllm_deployment_guild_cn.md:12-13]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Model Acquisition"
        HF["HuggingFace Repository\nMiniMaxAI/MiniMax-Text-01\nMiniMaxAI/MiniMax-VL-01"]
    end
    
    subgraph "Deployment Infrastructure"
        subgraph "vLLM Deployment"
            vContainer["Docker Container\nvllm/vllm-openai:v0.7.1"]
            vServer["vLLM API Server\nvllm.entrypoints.api_server"]
            vConfig["Configuration\n- tensor-parallel-size: 8\n- quantization: experts_int8\n- dtype: bfloat16"]
        end
        
        subgraph "HuggingFace Deployment"
            hfTokenizer["AutoTokenizer/AutoProcessor"]
            hfModel["AutoModelForCausalLM"]
            hfConfig["Configuration\n- device_map\n- quantization_config\n- torch_dtype: bfloat16"]
        end
    end
    
    subgraph "Client Applications"
        API["REST API Clients"]
        Python["Python Applications"]
    end
    
    HF --> vContainer
    HF --> hfTokenizer
    
    vContainer --> vServer
    vServer --> vConfig
    
    hfTokenizer --> hfModel
    hfModel --> hfConfig
    
    vServer --> API
    hfModel --> Python
```

Sources: [docs/vllm_deployment_guild.md:40-89](), [README.md:189-255]()

## vLLM Deployment

vLLM is the recommended deployment option for production environments due to its:
- Outstanding service throughput performance
- Efficient and intelligent memory management
- Powerful batch request processing capability
- Deeply optimized underlying performance

### Deployment Process

1. **Obtain the model** from HuggingFace:
   ```bash
   pip install -U huggingface-hub
   huggingface-cli download MiniMaxAI/MiniMax-Text-01
   ```

2. **Choose a deployment method**:
   - **Docker deployment** (recommended):
     ```bash
     docker pull vllm/vllm-openai:v0.7.1
     ```
   - Direct installation:
     ```bash
     pip install vllm
     ```

3. **Launch the service**:
   ```bash
   export SAFETENSORS_FAST_GPU=1
   export VLLM_USE_V1=0

   python3 -m vllm.entrypoints.api_server \
   --model <model storage path> \
   --tensor-parallel-size 8 \
   --trust-remote-code \
   --quantization experts_int8 \
   --max_model_len 4096 \
   --dtype bfloat16
   ```

4. **Call the API**:
   ```bash
   curl -X POST http://localhost:8000/generate \
       -H "Content-Type: application/json" \
       -d '{
           "prompt": "Hello, world!",
           "temperature": 1,
           "top_p": 1e-05,
           "max_tokens": 100
       }'
   ```

Sources: [docs/vllm_deployment_guild.md:16-120](), [README.md:346-353]()

## HuggingFace Integration

HuggingFace integration provides a more flexible approach for development, testing, and smaller-scale deployments.

### MiniMax-Text-01 Integration

```mermaid
flowchart TD
    subgraph "MiniMax-Text-01 HuggingFace Deployment"
        Config["AutoConfig\nload and parse model config"]
        QuantConfig["QuantoConfig\nconfigure int8 quantization"]
        DeviceMap["Device Map\nspecify layer distribution"]
        Tokenizer["AutoTokenizer\ntext preprocessing"]
        Model["AutoModelForCausalLM\nload model with quantization"]
        Generate["model.generate\ngenerate text responses"]
    end
    
    Config --> QuantConfig
    Config --> DeviceMap
    QuantConfig --> Model
    DeviceMap --> Model
    Tokenizer --> Generate
    Model --> Generate
```

Key implementation steps:
1. Load configuration and create quantization config 
2. Set up device mapping for multi-GPU distribution
3. Initialize the tokenizer and model
4. Generate responses

Sources: [README.md:190-255]()

### MiniMax-VL-01 Integration

For the multimodal model, the integration is similar but includes additional components for processing images:

1. Load configuration with visual components
2. Set up quantization config excluding vision components
3. Create device map including vision tower components
4. Use AutoProcessor instead of AutoTokenizer
5. Process both text and images

The processor handles both text tokenization and image preprocessing, making it easier to work with multimodal inputs.

Sources: [README.md:258-342]()

## Performance Optimization

### Quantization

Both deployment methods support quantization to reduce memory usage and improve inference speed:

```python
# Recommended quantization config
quantization_config = QuantoConfig(
    weights="int8",
    modules_to_not_convert=[
        "lm_head",
        "embed_tokens",
    ] + [f"model.layers.{i}.coefficient" for i in range(num_hidden_layers)]
    + [f"model.layers.{i}.block_sparse_moe.gate" for i in range(num_hidden_layers)]
)
```

### Tensor Parallelism

For efficient multi-GPU deployment, tensor parallelism is used:
- vLLM: `--tensor-parallel-size 8`
- HuggingFace: Custom device map distributing layers across GPUs

### Memory Management

To optimize memory usage:
- Use BFloat16 precision (`dtype="bfloat16"`)
- Enable buffer offloading (`offload_buffers=True`)
- Apply expert-specific int8 quantization (`--quantization experts_int8`)

Sources: [README.md:196-216](), [README.md:270-290](), [docs/vllm_deployment_guild.md:92-105]()

## Common Issues and Troubleshooting

### Module Loading Problems

If encountering errors like:
```
import vllm._C  # noqa
ModuleNotFoundError: No module named 'vllm._C'
```

Or:
```
MiniMax-Text-01 model is not currently supported
```

Solutions:
1. **Copy dependency files**:
   ```bash
   cd <working directory>
   git clone https://github.com/vllm-project/vllm.git
   cd vllm
   cp /usr/local/lib/python3.12/dist-packages/vllm/*.so vllm 
   cp -r /usr/local/lib/python3.12/dist-packages/vllm/vllm_flash_attn/* vllm/vllm_flash_attn
   ```

2. **Install from source**:
   ```bash
   cd <working directory>
   git clone https://github.com/vllm-project/vllm.git
   cd vllm/
   pip install -e .
   ```

### Version Compatibility

- MiniMax-Text-01 requires vLLM version 0.8.3 or later for full support
- If using Docker with vLLM < 0.8.3, update to the latest vLLM code and compile from source

Sources: [docs/vllm_deployment_guild.md:122-153](), [docs/vllm_deployment_guild.md:42-49]()

## Deployment Comparison

| Feature | vLLM Deployment | HuggingFace Integration |
|---------|-----------------|-------------------------|
| Setup Complexity | Medium (Docker recommended) | Low |
| Memory Efficiency | High | Medium |
| Throughput | Very High | Moderate |
| Serving Interface | REST API | Python API |
| Multi-GPU Support | Tensor Parallelism | Custom Device Mapping |
| Quantization | experts_int8 | int8 via QuantoConfig |
| Maximum Context | Up to 5M tokens (H20) | Model dependent |
| Best Use Case | Production environment | Development, experimentation |

Sources: [docs/vllm_deployment_guild.md:6-13](), [README.md:189-342]()

---

