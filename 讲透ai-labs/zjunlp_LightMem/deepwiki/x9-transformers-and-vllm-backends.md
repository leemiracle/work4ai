<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Transformers and vLLM Backends · fetched 2026-11-19 -->

# Transformers and vLLM Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/run_lightmem_transformers.py](examples/run_lightmem_transformers.py)
- [experiments/offline_update.py](experiments/offline_update.py)
- [experiments/run_lightmem_gpt.py](experiments/run_lightmem_gpt.py)
- [experiments/run_lightmem_qwen.py](experiments/run_lightmem_qwen.py)
- [src/lightmem/configs/memory_manager/base.py](src/lightmem/configs/memory_manager/base.py)
- [src/lightmem/factory/memory_manager/transformers.py](src/lightmem/factory/memory_manager/transformers.py)
- [src/lightmem/factory/memory_manager/vllm.py](src/lightmem/factory/memory_manager/vllm.py)
- [src/lightmem/factory/memory_manager/vllm_offline.py](src/lightmem/factory/memory_manager/vllm_offline.py)
- [src/lightmem/factory/pre_compressor/factory.py](src/lightmem/factory/pre_compressor/factory.py)
- [src/lightmem/factory/retriever/contextretriever/factory.py](src/lightmem/factory/retriever/contextretriever/factory.py)

</details>



This page documents the configuration and implementation of local model backends for memory management: the **Transformers** backend (using HuggingFace's `transformers` library) and two **vLLM** deployment modes (offline library and API server). These backends enable LightMemory to run entirely locally or with self-hosted infrastructure, avoiding external API dependencies.

For cloud-based backends (OpenAI, DeepSeek), see [OpenAI Backend](#4.4.1) and [DeepSeek Backend](#4.4.4). For local deployment with Ollama, see [Ollama Backend](#4.4.3).

## Backend Overview

LightMemory supports three local model deployment strategies for memory extraction and updates:

| Backend | Deployment Mode | Use Case | GPU Management |
|---------|----------------|----------|----------------|
| `transformers` | Direct library | Single model, flexible control | Manual device mapping |
| `vllm_offline` | Direct library | High-throughput batch inference | Tensor parallelism |
| `vllm` | API server client | Shared model server, multiple clients | Server-managed |

**Sources:** [src/lightmem/configs/memory_manager/base.py:9-16]()

## Backend Selection Architecture

```mermaid
graph TB
    Config["MemoryManagerConfig<br/>model_name: str"]
    Factory["MemoryManagerFactory"]
    
    subgraph "Local Backends"
        Trans["TransformersManager<br/>transformers.py"]
        VllmOff["VllmOfflineManager<br/>vllm_offline.py"]
        VllmAPI["VllmManager<br/>vllm.py"]
    end
    
    subgraph "Model Loading"
        HF["AutoModelForCausalLM<br/>HuggingFace Hub"]
        VllmLib["LLM<br/>vllm.LLM"]
        VllmServer["OpenAI Client<br/>to vLLM server"]
    end
    
    Config -->|"model_name='transformers'"| Factory
    Config -->|"model_name='vllm_offline'"| Factory
    Config -->|"model_name='vllm'"| Factory
    
    Factory -->|instantiate| Trans
    Factory -->|instantiate| VllmOff
    Factory -->|instantiate| VllmAPI
    
    Trans -->|loads| HF
    VllmOff -->|loads| VllmLib
    VllmAPI -->|connects| VllmServer
    
    HF -->|"device_map"| GPU1["GPU Allocation"]
    VllmLib -->|"tensor_parallel_size"| GPU2["Multi-GPU"]
    VllmServer -->|"server manages"| GPU3["Server GPUs"]
```

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:12-37](), [src/lightmem/factory/memory_manager/vllm_offline.py:24-48](), [src/lightmem/factory/memory_manager/vllm.py:19-37]()

## Transformers Backend Configuration

The `TransformersManager` class provides direct integration with HuggingFace Transformers models.

### Basic Configuration

```python
"memory_manager": {
    "model_name": "transformers",
    "configs": {
        "model": "Qwen/Qwen3-30B-A3B-Instruct-2507",  # HuggingFace model identifier
        "num_gpu": -1,        # -1 = use all available GPUs
        "main_gpu": 0,        # Primary GPU for single-GPU mode
        "do_sample": False,   # Greedy decoding vs sampling
        "temperature": 0.7,
        "max_tokens": 8192,
        "top_k": 50,
        "top_p": 0.8
    }
}
```

### GPU Management Strategy

The Transformers backend implements a multi-level GPU allocation strategy:

```mermaid
graph TD
    Init["TransformersManager.__init__"]
    CheckCUDA{"CUDA available?<br/>num_gpu == 0?"}
    CheckNumGPU{"num_gpu value?"}
    
    Init --> CheckCUDA
    CheckCUDA -->|"No CUDA or num_gpu=0"| CPU["device = 'cpu'"]
    CheckCUDA -->|"CUDA available"| CheckNumGPU
    
    CheckNumGPU -->|"-1"| Auto["device = 'auto'<br/>Transformers auto-distributes"]
    CheckNumGPU -->|"1"| Single["device = {'': f'cuda:{main_gpu}'}"]
    CheckNumGPU -->|"> 1"| Multi["device = 'auto'<br/>Multi-GPU distribution"]
    
    CPU --> Load["AutoModelForCausalLM.from_pretrained"]
    Auto --> Load
    Single --> Load
    Multi --> Load
```

**Implementation Details:**

- **CPU Mode** (`num_gpu=0` or no CUDA): Forces CPU inference [src/lightmem/factory/memory_manager/transformers.py:19-20]()
- **Auto Mode** (`num_gpu=-1`): Lets Transformers automatically distribute across all GPUs [src/lightmem/factory/memory_manager/transformers.py:21-22]()
- **Single GPU** (`num_gpu=1`): Uses `main_gpu` parameter for device placement [src/lightmem/factory/memory_manager/transformers.py:23-24]()
- **Multi-GPU** (`num_gpu>1`): Defaults to auto distribution [src/lightmem/factory/memory_manager/transformers.py:25-26]()

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:16-26]()

### Model Loading and Inference

The backend loads models using standard HuggingFace APIs:

```mermaid
graph LR
    Tokenizer["AutoTokenizer.from_pretrained<br/>use_fast=True"]
    Model["AutoModelForCausalLM.from_pretrained<br/>torch_dtype=float16<br/>device_map=device"]
    Template["tokenizer.apply_chat_template"]
    Generate["client.generate"]
    Decode["tokenizer.decode"]
    
    Tokenizer --> Template
    Model --> Generate
    Template --> Generate
    Generate --> Decode
```

**Key Implementation Points:**

1. **Model Initialization** [src/lightmem/factory/memory_manager/transformers.py:28-37]():
   - Uses `torch.float16` for memory efficiency
   - `device_map` parameter controls GPU placement
   - Fast tokenizer enabled by default

2. **Generation Pipeline** [src/lightmem/factory/memory_manager/transformers.py:89-107]():
   - Applies chat template to format messages
   - Moves inputs to model device
   - Returns only newly generated tokens (excludes prompt)

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:28-107]()

### Configuration Example from Production

```python
# From experiments/run_lightmem_transformers.py
"memory_manager": {
    "model_name": "transformers",
    "configs": {
        "model": your_model_path_or_name,
        "num_gpu": -1,      # Use all available GPUs
        "max_tokens": 8192  # Match model's context window
    }
}
```

**Sources:** [examples/run_lightmem_transformers.py:154-161]()

## vLLM Offline Backend Configuration

The `VllmOfflineManager` provides direct library access to vLLM's offline inference engine, enabling high-throughput batch processing.

### Requirements and Setup

```python
# Requires vLLM >= 0.9.0 (recommended: 0.11.0)
# Import check at module load
from vllm import LLM, SamplingParams
```

**Sources:** [src/lightmem/factory/memory_manager/vllm_offline.py:4-16]()

### Configuration Structure

```python
"memory_manager": {
    "model_name": "vllm_offline",
    "configs": {
        "model": "Qwen/Qwen3-30B-A3B-Instruct-2507",
        "trust_remote_code": True,
        "num_gpu": -1,                     # -1 = use all GPUs
        "gpu_memory_utilization": 0.9,    # GPU memory fraction
        "seed": 42,
        "temperature": 0.7,
        "top_p": 0.8,
        "top_k": 50,
        "max_tokens": 8192,
        "stop": ["<|endoftext|>"]
    }
}
```

### GPU Initialization Logic

```mermaid
graph TD
    Init["VllmOfflineManager.__init__"]
    CheckNumGPU{"num_gpu value?"}
    CheckCUDA{"CUDA available?"}
    
    Init --> CheckNumGPU
    CheckNumGPU -->|"None"| SetOne["num_gpu = 1"]
    CheckNumGPU -->|"-1"| CheckCUDA
    CheckNumGPU -->|"specific value"| UseValue["Use configured value"]
    
    CheckCUDA -->|"Yes"| Count["num_gpu = torch.cuda.device_count()"]
    CheckCUDA -->|"No"| Warn["Warning: CUDA not available<br/>num_gpu = 0"]
    
    SetOne --> CreateLLM["vllm.LLM initialization"]
    Count --> CreateLLM
    UseValue --> CreateLLM
    Warn --> CreateLLM
    
    CreateLLM --> TensorParallel["tensor_parallel_size<br/>= max(1, num_gpu)"]
```

**Key Differences from Transformers:**

1. **Automatic GPU Detection** [src/lightmem/factory/memory_manager/vllm_offline.py:31-38]():
   - When `num_gpu=-1`, automatically detects all GPUs via `torch.cuda.device_count()`
   - Falls back to CPU mode with warning if CUDA unavailable

2. **Tensor Parallelism** [src/lightmem/factory/memory_manager/vllm_offline.py:42-48]():
   - `tensor_parallel_size` distributes model layers across GPUs
   - More efficient than Transformers' device_map for large models

3. **Memory Management** [src/lightmem/factory/memory_manager/vllm_offline.py:40-46]():
   - `gpu_memory_utilization` (default: 0.9) controls GPU memory allocation
   - `max_model_len` set to 128000 tokens by default

**Sources:** [src/lightmem/factory/memory_manager/vllm_offline.py:25-48]()

### Inference Parameters

vLLM uses `SamplingParams` for generation control:

```python
params = SamplingParams(
    seed=self.config.seed,
    temperature=self.config.temperature,
    top_p=self.config.top_p,
    top_k=self.config.top_k,
    max_tokens=self.config.max_tokens,
    stop=self.config.stop,
)

outputs = self.client.chat(
    [messages], 
    params,
    chat_template_kwargs={"enable_thinking": think},
)
```

**Sources:** [src/lightmem/factory/memory_manager/vllm_offline.py:98-116]()

## vLLM API Server Backend Configuration

The `VllmManager` connects to a running vLLM API server, enabling shared model access across multiple clients.

### Server Deployment

Start vLLM server before using this backend:

```bash
vllm serve Qwen/Qwen3-30B-A3B-Instruct-2507 --port 8000 --tensor-parallel-size 2
```

### Configuration Structure

```python
"memory_manager": {
    "model_name": "vllm",
    "configs": {
        "model": "Qwen/Qwen3-30B-A3B-Instruct-2507",  # Must match server model
        "api_key": "your_key",                         # Optional, if server requires
        "vllm_base_url": "http://localhost:8000",      # Server endpoint
        "temperature": 0.7,
        "max_tokens": 8192
    }
}
```

### Client Initialization

```mermaid
graph TD
    Init["VllmManager.__init__"]
    CheckKey{"api_key provided?"}
    CheckURL["vllm_base_url<br/>default: http://localhost:8000"]
    
    Init --> CheckKey
    CheckKey -->|"Yes"| CreateAuthClient["OpenAI(api_key=key, base_url=url)"]
    CheckKey -->|"No"| CreateClient["OpenAI(base_url=url)"]
    
    CheckURL --> CreateAuthClient
    CheckURL --> CreateClient
    
    CreateAuthClient --> Client["self.client<br/>OpenAI-compatible interface"]
    CreateClient --> Client
```

**Implementation Notes:**

1. **OpenAI Compatibility** [src/lightmem/factory/memory_manager/vllm.py:32-37]():
   - Uses OpenAI Python client to communicate with vLLM server
   - vLLM server provides OpenAI-compatible API endpoints

2. **Authentication** [src/lightmem/factory/memory_manager/vllm.py:26-30]():
   - Optional API key support if server configured with authentication
   - Falls back to environment variable `VLLM_API_KEY`

**Sources:** [src/lightmem/factory/memory_manager/vllm.py:20-37]()

## Backend Comparison

### Memory Extraction Interface

All three backends implement the same `meta_text_extract` method signature:

```python
def meta_text_extract(
    self,
    system_prompt: str,
    extract_list: List[List[List[Dict]]],
    messages_use: Literal["user_only", "assistant_only", "hybrid"] = "user_only"
) -> List[Optional[Dict]]:
```

This method processes multiple conversation segments in parallel with configurable role filtering.

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:113-118](), [src/lightmem/factory/memory_manager/vllm_offline.py:122-127](), [src/lightmem/factory/memory_manager/vllm.py:111-116]()

### Parallel Processing Strategy

```mermaid
graph TD
    ExtractList["extract_list<br/>List[List[List[Dict]]]"]
    ThreadPool["ThreadPoolExecutor<br/>max_workers=min(len, 5)"]
    
    subgraph "Processing Pipeline"
        Concat["concatenate_messages<br/>Filter by role"]
        Format["Format with Topic markers<br/>'--- Topic N ---'"]
        Prompt["Build system + user messages"]
        Generate["generate_response"]
        Clean["clean_response<br/>Extract JSON"]
    end
    
    ExtractList --> ThreadPool
    ThreadPool --> Concat
    Concat --> Format
    Format --> Prompt
    Prompt --> Generate
    Generate --> Clean
    Clean --> Results["List[Dict]<br/>input/output/cleaned"]
```

**Common Implementation Details:**

1. **Role Filtering** [src/lightmem/factory/memory_manager/transformers.py:136-155]():
   - `user_only`: Only user messages
   - `assistant_only`: Only assistant messages
   - `hybrid`: Both user and assistant messages

2. **Parallel Execution** [src/lightmem/factory/memory_manager/transformers.py:157-198]():
   - Maximum 5 concurrent workers
   - Graceful error handling per segment
   - Returns empty structure on failure

3. **Message Formatting** [src/lightmem/factory/memory_manager/transformers.py:162-172]():
   - Each segment prefixed with `--- Topic N ---`
   - Messages include sequence numbers: `{seq}.{role}: {content}`

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:134-200](), [src/lightmem/factory/memory_manager/vllm_offline.py:142-206](), [src/lightmem/factory/memory_manager/vllm.py:131-195]()

### Performance Characteristics

| Feature | Transformers | vLLM Offline | vLLM API Server |
|---------|-------------|--------------|-----------------|
| **Throughput** | Standard | High (batch optimized) | High (shared server) |
| **Latency** | Medium | Low (PagedAttention) | Low + network |
| **Memory Efficiency** | Standard | High (KV cache sharing) | Server-managed |
| **Multi-client** | No | No | Yes |
| **Setup Complexity** | Low | Medium | High |
| **Dependencies** | `transformers`, `torch` | `vllm>=0.9.0` | vLLM server |

## Configuration Parameters Reference

### BaseMemoryManagerConfig Common Fields

All backends inherit from `BaseMemoryManagerConfig`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `None` | Model identifier (HF path or server model) |
| `temperature` | `float` | `0.7` | Sampling temperature (0.0 = greedy) |
| `max_tokens` | `int` | `2048` | Maximum tokens to generate |
| `top_p` | `float` | `0.8` | Nucleus sampling threshold |
| `top_k` | `int` | `50` | Top-k sampling parameter |

**Sources:** [src/lightmem/configs/memory_manager/base_config.py]()

### Transformers-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_gpu` | `int` | `None` | GPU count: -1=all, 0=CPU, 1+=specific |
| `main_gpu` | `int` | `0` | Primary GPU for single-GPU mode |
| `do_sample` | `bool` | `True` | Enable sampling vs greedy decoding |

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:14-26]()

### vLLM Offline-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_gpu` | `int` | `1` | GPU count for tensor parallelism |
| `trust_remote_code` | `bool` | `False` | Allow custom model code execution |
| `gpu_memory_utilization` | `float` | `0.9` | GPU memory fraction (0.0-1.0) |
| `seed` | `int` | `None` | Random seed for reproducibility |
| `stop` | `List[str]` | `None` | Stop sequences for generation |

**Sources:** [src/lightmem/factory/memory_manager/vllm_offline.py:26-48]()

### vLLM API Server-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | `str` | `None` | Server authentication key |
| `vllm_base_url` | `str` | `"http://localhost:8000"` | Server endpoint URL |

**Sources:** [src/lightmem/factory/memory_manager/vllm.py:26-32]()

## Usage Examples

### Transformers with Multiple GPUs

```python
from lightmem.memory.lightmem import LightMemory

config = {
    "memory_manager": {
        "model_name": "transformers",
        "configs": {
            "model": "meta-llama/Llama-3.1-8B-Instruct",
            "num_gpu": -1,           # Use all available GPUs
            "max_tokens": 8192,
            "do_sample": False       # Greedy decoding for consistency
        }
    },
    # ... other configuration
}

lightmem = LightMemory.from_config(config)
```

**Sources:** [examples/run_lightmem_transformers.py:154-161]()

### vLLM Offline for High Throughput

```python
config = {
    "memory_manager": {
        "model_name": "vllm_offline",
        "configs": {
            "model": "Qwen/Qwen3-30B-A3B-Instruct-2507",
            "trust_remote_code": True,
            "num_gpu": 2,                      # 2-way tensor parallelism
            "gpu_memory_utilization": 0.9,
            "max_tokens": 16000,
            "temperature": 0.0                  # Deterministic extraction
        }
    },
    # ... other configuration
}
```

### vLLM API Server for Shared Infrastructure

```bash
# Terminal 1: Start vLLM server
vllm serve Qwen/Qwen3-30B-A3B-Instruct-2507 \
    --port 8000 \
    --tensor-parallel-size 4 \
    --gpu-memory-utilization 0.95
```

```python
# Python: Configure LightMemory client
config = {
    "memory_manager": {
        "model_name": "vllm",
        "configs": {
            "model": "Qwen/Qwen3-30B-A3B-Instruct-2507",
            "vllm_base_url": "http://localhost:8000",
            "max_tokens": 16000
        }
    },
    # ... other configuration
}
```

**Sources:** [experiments/run_lightmem_qwen.py:119-127]()

## Response Parsing and Tool Handling

All three backends implement `_parse_response` to standardize output format:

```mermaid
graph TD
    Response["Raw model response"]
    CheckTools{"tools parameter<br/>provided?"}
    
    Response --> CheckTools
    
    CheckTools -->|"No"| Text["Return text string"]
    CheckTools -->|"Yes"| Structured["Return dict:<br/>{<br/>  'content': text,<br/>  'tool_calls': []<br/>}"]
    
    Text --> Output["Uniform output format"]
    Structured --> Output
```

**Implementation Notes:**

- **Transformers** [src/lightmem/factory/memory_manager/transformers.py:39-62](): Returns content only, tool calls not supported
- **vLLM Offline** [src/lightmem/factory/memory_manager/vllm_offline.py:50-73](): Returns content only, tool calls not supported  
- **vLLM API Server** [src/lightmem/factory/memory_manager/vllm.py:39-71](): Supports tool calls via OpenAI-compatible API

**Sources:** [src/lightmem/factory/memory_manager/transformers.py:39-62](), [src/lightmem/factory/memory_manager/vllm_offline.py:50-73](), [src/lightmem/factory/memory_manager/vllm.py:39-71]()

## Integration with LightMemory Pipeline

These backends integrate into the memory extraction pipeline through the factory pattern:

```mermaid
graph LR
    Config["BaseMemoryConfigs<br/>memory_manager.model_name"]
    Factory["MemoryManagerFactory"]
    
    subgraph "Backend Selection"
        TF["'transformers'"]
        VO["'vllm_offline'"]
        V["'vllm'"]
    end
    
    subgraph "Memory Operations"
        Extract["meta_text_extract<br/>Extract memories from conversations"]
        Update["Memory consolidation<br/>via generate_response"]
    end
    
    Config --> Factory
    Factory --> TF
    Factory --> VO
    Factory --> V
    
    TF --> Extract
    VO --> Extract
    V --> Extract
    
    TF --> Update
    VO --> Update
    V --> Update
```

**Pipeline Integration Points:**

1. **Initialization** [src/lightmem/configs/memory_manager/base.py:20-38](): Factory validates `model_name` against supported list
2. **Memory Extraction**: `meta_text_extract` called during `add_memory` operations
3. **Memory Updates**: `generate_response` used for offline consolidation

**Sources:** [src/lightmem/configs/memory_manager/base.py:6-38]()

---

