<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page Multi-GPU Setup · fetched 2026-11-19 -->

# Multi-GPU Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils.py](utils.py)
- [web_demo.py](web_demo.py)

</details>



## Purpose and Scope

This document describes how to deploy ChatGLM2-6B across multiple GPUs when a single GPU lacks sufficient VRAM to hold the complete model. The multi-GPU setup enables inference on consumer-grade hardware by splitting the model's 30 layers across available GPUs. This is distinct from data parallelism or distributed training; it implements **model parallelism** for inference only.

For fine-tuning with DeepSpeed across multiple GPUs, see [Full Fine-Tuning with DeepSpeed](#4.2). For single-GPU deployment with quantization options, see [GPU Deployment & Quantization](#3.4.1).

---

## When to Use Multi-GPU Setup

Multi-GPU deployment is appropriate when:

- **Insufficient Single-GPU VRAM**: Each GPU has less than the required VRAM for the model precision you want to use (13.1GB for FP16/BF16, 8.2GB for INT8, 5.5GB for INT4)
- **Multiple GPUs Available**: You have 2+ GPUs accessible on the same machine
- **Inference Workloads**: You are running inference, not training (training uses DeepSpeed)

**Trade-offs**:
- **Advantage**: Enables running larger precision models (e.g., FP16) when individual GPUs lack sufficient VRAM
- **Disadvantage**: Introduces inter-GPU communication overhead during inference
- **Alternative**: If total VRAM across GPUs is limited, consider using quantization (INT8/INT4) on a single GPU instead

---

## Core Implementation Architecture

### System Overview

```mermaid
graph TB
    User["User Code"]
    LoadFunc["load_model_on_gpus()<br/>utils.py:45-59"]
    AutoConfig["auto_configure_device_map()<br/>utils.py:8-42"]
    
    User -->|"num_gpus=2"| LoadFunc
    LoadFunc -->|"device_map=None"| AutoConfig
    
    AutoConfig -->|"returns device_map"| DeviceMap["Device Map Dict<br/>{layer_name: gpu_id}"]
    
    LoadFunc -->|"loads model"| AutoModel["AutoModel.from_pretrained()<br/>transformers"]
    AutoModel --> ModelHalf["model.half()"]
    
    DeviceMap --> DispatchModel["dispatch_model()<br/>accelerate library"]
    ModelHalf --> DispatchModel
    
    DispatchModel --> DistributedModel["Distributed Model<br/>Layers split across GPUs"]
    
    subgraph "Device Map Structure"
        DeviceMap --> Embedding["'transformer.embedding.word_embeddings': 0"]
        DeviceMap --> Layers["'transformer.encoder.layers.{i}': 0-N"]
        DeviceMap --> Output["'transformer.output_layer': 0"]
    end
```

**Sources**: [utils.py:45-59](), [README.md:342-348]()

---

## Layer Distribution Strategy

### Model Architecture Layers

ChatGLM2-6B consists of **30 logical layers** distributed as follows:

| Component | Layer Count | Description |
|-----------|-------------|-------------|
| `transformer.embedding.word_embeddings` | 1 | Token embedding layer |
| `transformer.encoder.layers.{0..27}` | 28 | Transformer encoder layers |
| `transformer.encoder.final_layernorm` | 1 | Final layer normalization |
| `transformer.output_layer` | 1 | Output projection (lm_head) |
| `transformer.rotary_pos_emb` | - | Rotary position embeddings (pinned to GPU 0) |

**Total**: 30 layers + auxiliary components

**Sources**: [utils.py:9-13]()

### Auto-Configured Distribution

```mermaid
graph LR
    subgraph "GPU 0"
        WE["word_embeddings<br/>(1 layer)"]
        FLN["final_layernorm<br/>(1 layer)"]
        OUT["output_layer<br/>(1 layer)"]
        RPE["rotary_pos_emb"]
        L0["layers.0"]
        L1["layers.1"]
        Ldots0["..."]
    end
    
    subgraph "GPU 1"
        L14["layers.14"]
        L15["layers.15"]
        Ldots1["..."]
    end
    
    subgraph "GPU N-1"
        L26["layers.26"]
        L27["layers.27"]
    end
    
    WE -.->|"used=2"| L0
    L0 -.->|"per_gpu_layers=15"| L1
    L1 -.-> Ldots0
    Ldots0 -.->|"switch GPU"| L14
    L14 -.-> L15
    L15 -.-> Ldots1
    Ldots1 -.->|"switch GPU"| L26
    L26 -.-> L27
```

**Distribution Formula**:
```
per_gpu_layers = 30 / num_gpus
```

For `num_gpus=2`: 15 layers per GPU

**Sources**: [utils.py:13-14]()

---

## Implementation Details

### The `load_model_on_gpus` Function

**Location**: [utils.py:45-59]()

**Signature**:
```python
def load_model_on_gpus(
    checkpoint_path: Union[str, os.PathLike], 
    num_gpus: int = 2,
    device_map: Optional[Dict[str, int]] = None, 
    **kwargs
) -> Module
```

**Parameters**:
- `checkpoint_path`: Model path (local or HuggingFace Hub ID)
- `num_gpus`: Number of GPUs to use (default: 2)
- `device_map`: Custom layer-to-GPU mapping (optional)
- `**kwargs`: Additional arguments passed to `AutoModel.from_pretrained()`

**Behavior**:
1. If `num_gpus < 2` and `device_map` is None: Falls back to single-GPU deployment (`model.half().cuda()`)
2. Otherwise: Uses `accelerate.dispatch_model()` to split the model across GPUs

**Example Usage**:
```python
from utils import load_model_on_gpus

# Auto-distribute across 2 GPUs
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)

# Auto-distribute across 4 GPUs
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=4)
```

**Sources**: [utils.py:45-59](), [README.md:343-348]()

### The `auto_configure_device_map` Function

**Location**: [utils.py:8-42]()

**Purpose**: Generates a `device_map` dictionary that assigns each model layer to a specific GPU ID.

**Key Design Decision** (Linux Compatibility Fix):

The function places `word_embeddings`, `final_layernorm`, and `output_layer` all on **GPU 0** to avoid a platform-specific bug:

- **Linux**: `model.device` is set to `lm_head.device`
- **Windows**: `model.device` is set to `transformer.word_embeddings.device`

During inference, `input_ids` are moved to `model.device`. If `word_embeddings` and `model.device` are on different GPUs, this causes a `RuntimeError` when the embedding layer tries to access inputs on a different device.

**Sources**: [utils.py:16-22]()

### Device Map Construction Logic

```mermaid
flowchart TD
    Start["Start auto_configure_device_map(num_gpus)"]
    Init["Initialize device_map<br/>Pin 5 components to GPU 0:<br/>• word_embeddings<br/>• final_layernorm<br/>• output_layer<br/>• rotary_pos_emb<br/>• lm_head"]
    
    Start --> Init
    Init --> SetVars["used = 2<br/>gpu_target = 0<br/>per_gpu_layers = 30 / num_gpus"]
    
    SetVars --> LoopStart["for i in range(28):"]
    LoopStart --> CheckUsed{"used >= per_gpu_layers?"}
    
    CheckUsed -->|Yes| IncrGPU["gpu_target += 1<br/>used = 0"]
    CheckUsed -->|No| AssignLayer
    
    IncrGPU --> AssertGPU["assert gpu_target < num_gpus"]
    AssertGPU --> AssignLayer["device_map[f'transformer.encoder.layers.{i}'] = gpu_target"]
    
    AssignLayer --> IncrUsed["used += 1"]
    IncrUsed --> LoopEnd{"i < 27?"}
    
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| Return["return device_map"]
```

**Sources**: [utils.py:24-42]()

---

## Usage Examples

### Example 1: Web Demo with Multi-GPU

**Location**: [web_demo.py:8-10]()

The Gradio web demo includes commented-out code demonstrating multi-GPU usage:

```python
# Single GPU (default)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).cuda()

# Multi-GPU alternative (replace above line with these two)
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)
```

**Sources**: [web_demo.py:7-10]()

### Example 2: Custom Device Map

For fine-grained control, you can specify a custom `device_map`:

```python
from utils import load_model_on_gpus

# Custom distribution: More layers on GPU 1
custom_map = {
    'transformer.embedding.word_embeddings': 0,
    'transformer.encoder.final_layernorm': 0,
    'transformer.output_layer': 0,
    'transformer.rotary_pos_emb': 0,
    'lm_head': 0,
    # Assign first 10 layers to GPU 0
    **{f'transformer.encoder.layers.{i}': 0 for i in range(10)},
    # Assign remaining 18 layers to GPU 1
    **{f'transformer.encoder.layers.{i}': 1 for i in range(10, 28)},
}

model = load_model_on_gpus(
    "THUDM/chatglm2-6b", 
    num_gpus=2,
    device_map=custom_map
)
```

**When to Use Custom Maps**:
- **Unbalanced GPU Memory**: GPUs have different VRAM capacities
- **Hotspot Optimization**: Certain layers consume more memory during inference
- **Memory Profiling**: After profiling, you identify specific layers causing OOM errors

**Sources**: [utils.py:46-47](), [utils.py:54-57]()

### Example 3: Loading from Local Path

```python
from utils import load_model_on_gpus

# Load locally downloaded model across 3 GPUs
model = load_model_on_gpus(
    "/path/to/local/chatglm2-6b",
    num_gpus=3
)
```

**Sources**: [utils.py:45-59]()

---

## Integration with Accelerate Library

### Dispatch Model Mechanism

```mermaid
graph TB
    ModelLoaded["AutoModel.from_pretrained()<br/>Model loaded in CPU/GPU 0"]
    Half["model.half()<br/>Convert to FP16"]
    DeviceMap["device_map<br/>Dict[str, int]"]
    
    ModelLoaded --> Half
    Half --> DispatchModel["dispatch_model(model, device_map)<br/>accelerate.dispatch_model()"]
    DeviceMap --> DispatchModel
    
    DispatchModel --> Hook1["Install forward hooks<br/>on each layer"]
    Hook1 --> Hook2["Hooks move tensors<br/>to target GPU before layer execution"]
    Hook2 --> Hook3["Hooks move output tensors<br/>to next layer's GPU"]
    
    Hook3 --> Result["Distributed Model<br/>Automatic tensor movement"]
    
    subgraph "During Inference"
        Input["Input on GPU 0"]
        Input --> Layer0["Layer 0 (GPU 0)<br/>Hook moves input if needed"]
        Layer0 --> Layer14["Layer 14 (GPU 1)<br/>Hook moves from GPU 0 → 1"]
        Layer14 --> Output["Output (GPU 0)<br/>Hook moves from GPU 1 → 0"]
    end
```

**Key Points**:
- `dispatch_model()` from `accelerate` library installs forward hooks on each module
- Hooks automatically move tensors between GPUs during the forward pass
- No manual `.to(device)` calls needed in inference code
- Inference code remains identical to single-GPU usage

**Sources**: [utils.py:50-57]()

---

## Technical Constraints and Considerations

### Memory Requirements

**Minimum VRAM per GPU** (for `num_gpus=2`):

| Precision | Per-GPU VRAM | Total VRAM | Notes |
|-----------|--------------|------------|-------|
| FP16/BF16 | ~7GB | ~14GB | Slightly more than 13.1GB / 2 due to overhead |
| INT8 | ~4.5GB | ~9GB | Not commonly used with multi-GPU |
| INT4 | ~3GB | ~6GB | Not commonly used with multi-GPU |

**Why Multi-GPU is Rarely Used with Quantization**:
- INT4/INT8 models already fit on single consumer GPUs (6GB/8GB VRAM)
- Inter-GPU communication overhead outweighs memory savings
- Simpler deployment with single GPU

**Sources**: [README.md:135-149]()

### Platform-Specific Behavior

**Linux**: Requires all embedding/output components on GPU 0 to avoid `RuntimeError` in `torch.embedding`

**Windows**: More lenient, but the same device map works correctly

**Bug Context**: [utils.py:16-22]()

**Sources**: [utils.py:16-23]()

### Performance Implications

**Inter-GPU Communication Overhead**:
- Each layer transition between GPUs requires PCIe data transfer
- Impacts inference latency (not throughput for batch inference)
- Overhead is proportional to the number of GPU boundaries crossed

**Optimal GPU Count**:
- **2 GPUs**: Best balance for most users (minimal communication overhead)
- **3-4 GPUs**: Acceptable if individual GPU VRAM is very limited
- **>4 GPUs**: Diminishing returns; consider using a smaller quantized model instead

**Sources**: [utils.py:8-42]()

---

## Complete Example: Full Deployment Script

```python
from transformers import AutoTokenizer
from utils import load_model_on_gpus

# Load tokenizer (on CPU)
tokenizer = AutoTokenizer.from_pretrained(
    "THUDM/chatglm2-6b", 
    trust_remote_code=True
)

# Load model across 2 GPUs
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)
model = model.eval()

# Inference (identical to single-GPU usage)
response, history = model.chat(
    tokenizer, 
    "你好", 
    history=[]
)
print(response)

# Streaming inference
for response, history in model.stream_chat(
    tokenizer, 
    "晚上睡不着应该怎么办", 
    history=history
):
    print(response, end='', flush=True)
```

**Key Observation**: Once `load_model_on_gpus()` returns the model, all subsequent inference code is **identical** to single-GPU deployment. The `accelerate` library handles tensor movement transparently.

**Sources**: [README.md:190-212](), [utils.py:45-59]()

---

## Troubleshooting

### Common Issues

**Issue 1: RuntimeError - tensors on different devices**

**Symptom**:
```
RuntimeError: Expected all tensors to be on the same device, but found at least two devices, cuda:0 and cuda:1!
```

**Solution**: Ensure you're using `load_model_on_gpus()` instead of manually loading the model. The function properly configures the device map to avoid this issue.

**Issue 2: Out of Memory on GPU 0**

**Symptom**: GPU 0 runs out of memory while other GPUs have free VRAM.

**Root Cause**: Auto-configuration places embedding, output, and some encoder layers on GPU 0 (2 + `per_gpu_layers * fraction` of 28 layers).

**Solution**: Use a custom `device_map` to move more encoder layers to other GPUs:
```python
from utils import auto_configure_device_map, load_model_on_gpus

# Generate base device map
base_map = auto_configure_device_map(num_gpus=2)

# Manually adjust: move layers 0-9 to GPU 1
for i in range(10):
    base_map[f'transformer.encoder.layers.{i}'] = 1

model = load_model_on_gpus(
    "THUDM/chatglm2-6b",
    num_gpus=2,
    device_map=base_map
)
```

**Issue 3: `accelerate` library not installed**

**Symptom**:
```
ModuleNotFoundError: No module named 'accelerate'
```

**Solution**:
```bash
pip install accelerate
```

**Sources**: [README.md:343](), [utils.py:50]()

---

## Summary

The multi-GPU setup in ChatGLM2-6B provides a **model parallelism** solution for inference when single-GPU VRAM is insufficient:

- **Entry Point**: `load_model_on_gpus()` in [utils.py:45-59]()
- **Auto-Configuration**: `auto_configure_device_map()` in [utils.py:8-42]()
- **Layer Distribution**: 30 layers split evenly, with embeddings/output pinned to GPU 0
- **Transparent Inference**: `accelerate.dispatch_model()` handles tensor movement automatically
- **Custom Control**: Optional `device_map` parameter for fine-grained layer placement

For most users with 2 GPUs lacking sufficient individual VRAM for FP16 models, the default configuration (`num_gpus=2`) provides optimal performance. Users with more complex requirements can leverage custom device maps for precise control over layer distribution.

**Sources**: [utils.py:1-60](), [README.md:342-348](), [web_demo.py:8-10]()

---

