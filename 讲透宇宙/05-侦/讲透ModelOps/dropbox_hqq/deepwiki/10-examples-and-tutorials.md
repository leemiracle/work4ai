<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 10 Examples and Tutorials · fetched 2026-11-28 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [examples/vllm.py](examples/vllm.py)

</details>



## Purpose and Scope

This page provides complete working examples demonstrating common HQQ workflows and use cases. Each example shows end-to-end implementation with actual code paths, parameter configurations, and expected outputs. These tutorials are designed to help you quickly understand how to apply HQQ in real-world scenarios.

For detailed documentation on specific components:
- Core quantization concepts and configuration: see [Core Quantization System](#3)
- HuggingFace integration details: see [HuggingFace Transformers](#4.1)
- vLLM integration specifics: see [vLLM Integration](#4.2)
- Backend optimization techniques: see [Backend Selection with prepare_for_inference](#6.1)
- Fine-tuning workflows: see [PEFT and Fine-Tuning](#7)

The examples directory contains production-ready code that demonstrates:
- Basic model quantization and inference workflows
- Integration with vLLM for high-throughput deployment
- Parameter-efficient fine-tuning with LoRA adapters

---

## Example Files Overview

The HQQ repository provides two primary example scripts demonstrating different integration approaches:

| Example File | Primary Use Case | Key APIs Used | Target Audience |
|--------------|------------------|---------------|-----------------|
| `examples/hqq_lib_demo.py` | Direct HQQ library usage with maximum control | `AutoHQQHFModel`, `HFGenerator`, `prepare_for_inference` | Users needing fine-grained control over quantization |
| `examples/vllm.py` | Production inference with vLLM engine | `set_vllm_onthefly_hqq_quant`, `vllm.LLM` | Production deployments requiring high throughput |

```mermaid
graph TB
    subgraph "Example Scripts"
        HQQ_LIB["examples/hqq_lib_demo.py<br/>Direct Library Usage"]
        VLLM_EX["examples/vllm.py<br/>vLLM Integration"]
    end
    
    subgraph "Core HQQ APIs"
        AUTO_HQQ["AutoHQQHFModel<br/>quantize_model()<br/>save_quantized()"]
        BASE_CONFIG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
        PREPARE["prepare_for_inference()<br/>Backend selection"]
        GENERATOR["HFGenerator<br/>Optimized generation"]
    end
    
    subgraph "vLLM APIs"
        SET_VLLM["set_vllm_onthefly_hqq_quant()<br/>Configuration"]
        VLLM_LLM["vllm.LLM<br/>On-the-fly quantization"]
    end
    
    subgraph "Common Dependencies"
        TRANSFORMERS["transformers<br/>AutoModelForCausalLM<br/>AutoTokenizer"]
        TORCH["PyTorch<br/>torch.bfloat16/float16"]
    end
    
    HQQ_LIB --> AUTO_HQQ
    HQQ_LIB --> BASE_CONFIG
    HQQ_LIB --> PREPARE
    HQQ_LIB --> GENERATOR
    HQQ_LIB --> TRANSFORMERS
    HQQ_LIB --> TORCH
    
    VLLM_EX --> SET_VLLM
    VLLM_EX --> VLLM_LLM
    VLLM_EX --> TORCH
    
    AUTO_HQQ -.->|uses| BASE_CONFIG
    GENERATOR -.->|requires| PREPARE
```

**Example Selection Matrix:**

Sources: [examples/hqq_lib_demo.py:1-62](), [examples/vllm.py:1-21]()

---

## Basic Quantization Workflow

### Complete Execution Flow

The `examples/hqq_lib_demo.py` script demonstrates the canonical HQQ quantization workflow, covering model loading, quantization, backend optimization, and inference.

```mermaid
flowchart TB
    START["Script Start<br/>examples/hqq_lib_demo.py"]
    
    subgraph "Configuration Phase"
        CONFIG["Set Parameters<br/>device = 'cuda:0'<br/>backend = 'torchao_int4'<br/>compute_dtype = torch.bfloat16<br/>model_id"]
    end
    
    subgraph "Model Loading Phase"
        LOAD_TOK["Load Tokenizer<br/>AutoTokenizer.from_pretrained()"]
        LOAD_MODEL["Load Model<br/>AutoModelForCausalLM.from_pretrained()<br/>torch_dtype=compute_dtype<br/>attn_implementation='sdpa'"]
    end
    
    subgraph "Quantization Phase"
        QUANT_CFG["Create Quantization Config<br/>BaseQuantizeConfig<br/>nbits=4, group_size=64, axis=1"]
        QUANTIZE["Quantize Model<br/>AutoHQQHFModel.quantize_model()<br/>In-place modification"]
    end
    
    subgraph "Optimization Phase"
        PREPARE_INF["Backend Optimization<br/>prepare_for_inference()<br/>backend='torchao_int4'<br/>Patches layers"]
    end
    
    subgraph "Inference Phase - Option 1"
        CREATE_GEN["Create HFGenerator<br/>max_new_tokens=512<br/>compile='partial'<br/>enable_cuda_graph()"]
        GENERATE["Generate Text<br/>gen.generate()<br/>print_tokens=False"]
    end
    
    subgraph "Inference Phase - Option 2"
        PATCH_RT["Patch for Runtime<br/>patch_model_for_compiled_runtime()<br/>Separates prefill/decode"]
        MODEL_GEN["Standard Generate<br/>model.generate()<br/>cache_implementation='static'"]
    end
    
    START --> CONFIG
    CONFIG --> LOAD_TOK
    CONFIG --> LOAD_MODEL
    LOAD_TOK --> QUANT_CFG
    LOAD_MODEL --> QUANT_CFG
    QUANT_CFG --> QUANTIZE
    QUANTIZE --> PREPARE_INF
    
    PREPARE_INF --> CREATE_GEN
    CREATE_GEN --> GENERATE
    
    PREPARE_INF -.->|alternative| PATCH_RT
    PATCH_RT -.-> MODEL_GEN
```

**Code Entity Mapping:**

Sources: [examples/hqq_lib_demo.py:1-62]()

### Configuration Parameters

The example demonstrates critical configuration choices:

**Device and Compute Settings** [examples/hqq_lib_demo.py:6-9]():
- `device = 'cuda:0'`: Target GPU device
- `backend = "torchao_int4"`: Backend selection (alternatives: `"bitblas"`, `"gemlite"`)
- `compute_dtype = torch.bfloat16`: Computation precision (bfloat16 for torchao_int4, float16 for others)
- `cache_dir = None`: Optional model cache directory

**Quantization Configuration** [examples/hqq_lib_demo.py:22]():
- `BaseQuantizeConfig(nbits=4, group_size=64, axis=1)`: 4-bit quantization with 64-element groups along axis=1

**Backend Selection Logic:**

| Backend | Compute Dtype | Supported Bits | Axis Requirements | Hardware |
|---------|--------------|----------------|-------------------|----------|
| `torchao_int4` | `torch.bfloat16` | 4-bit only | axis=1 | Ada GPUs (RTX 4090) |
| `bitblas` | `torch.float16` | 4-bit, 2-bit | axis=1 | RTX 3090/4090 |
| `gemlite` | `torch.float16` | 1-8 bit | axis=1 | Modern GPUs |

Sources: [examples/hqq_lib_demo.py:6-11]()

### Model Loading and Quantization

**Loading Phase** [examples/hqq_lib_demo.py:18-19]():
```python
# Tokenizer loading
AutoTokenizer.from_pretrained(model_id, cache_dir=cache_dir)

# Model loading with specific configurations
AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype,      # Match backend requirements
    attn_implementation="sdpa",     # Use scaled dot-product attention
    cache_dir=cache_dir
)
```

**Quantization Execution** [examples/hqq_lib_demo.py:22-23]():
```python
# In-place quantization
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config,
    compute_dtype=compute_dtype, 
    device=device
)
```

This operation:
1. Identifies all `nn.Linear` layers in the model
2. Converts each to `HQQLinear` with quantized weights
3. Stores quantization metadata (scale, zero-point)
4. Moves quantized model to specified device

Sources: [examples/hqq_lib_demo.py:18-23]()

### Backend Optimization

**Optimization Call** [examples/hqq_lib_demo.py:30-31]():
```python
prepare_for_inference(model, backend=backend, verbose=True)
```

This function:
- Validates backend compatibility with quantization config
- Patches `HQQLinear` layers to use optimized kernels
- For `torchao_int4`: calls `patch_hqq_to_aoint4()`
- For `bitblas`: calls `patch_hqq_to_bitblas()`
- For `gemlite`: calls `patch_hqq_to_gemlite()`
- Falls back to native PyTorch backend if constraints not met

**Backend Constraint Validation:**

```mermaid
graph TB
    PREPARE["prepare_for_inference()<br/>backend parameter"]
    
    CHECK{"Validate<br/>Configuration"}
    
    CHECK -->|"backend='torchao_int4'<br/>nbits=4, axis=1, bfloat16"| PATCH_AO["patch_hqq_to_aoint4()<br/>Use torch.ops.aten<br/>_weight_int4pack_mm"]
    
    CHECK -->|"backend='bitblas'<br/>nbits=4/2, axis=1, float16"| PATCH_BB["patch_hqq_to_bitblas()<br/>Use BitBlas kernels"]
    
    CHECK -->|"backend='gemlite'<br/>nbits=1-8, axis=1"| PATCH_GL["patch_hqq_to_gemlite()<br/>Use Triton kernels"]
    
    CHECK -->|"invalid config"| FALLBACK["Fallback to Native<br/>PyTorch/ATEN backend<br/>Print warning"]
    
    PATCH_AO --> DONE["Optimized Model"]
    PATCH_BB --> DONE
    PATCH_GL --> DONE
    FALLBACK --> DONE
```

Sources: [examples/hqq_lib_demo.py:30-31]()

### Inference with HFGenerator

**HFGenerator Configuration** [examples/hqq_lib_demo.py:38-45]():
```python
gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial",                                           # Compile decode_one_token only
    compile_options={"mode": "max-autotune-no-cudagraphs",      # Aggressive optimization
                     "fullgraph": True}                          # Compile entire function
).enable_cuda_graph()                                           # Use CUDA graphs for decode
```

**HFGenerator Features:**
- `compile="partial"`: Compiles only `decode_one_token()` function for faster iteration
- `compile="full"`: Compiles entire `model.forward()`
- `compile="runtime"`: Dynamic dispatch between compiled prefill/decode
- `enable_cuda_graph()`: Captures decode loop as CUDA graph to eliminate kernel launch overhead

**Generation Execution** [examples/hqq_lib_demo.py:47]():
```python
out = gen.generate("Write an essay about large language models.", print_tokens=False)
```

The `print_tokens=False` parameter controls real-time token streaming output.

Sources: [examples/hqq_lib_demo.py:35-48]()

### Alternative: Standard model.generate()

**Runtime Patching Approach** [examples/hqq_lib_demo.py:51-58]():
```python
# Patch for optimized runtime
patch_model_for_compiled_runtime(model, tokenizer)

# Apply chat template
inputs = tokenizer.apply_chat_template(
    [{"role": "user", "content": prompt}],
    tokenize=True,
    add_generation_prompt=True,
    return_tensors="pt",
    return_dict=True
)

# Generate with static cache
outputs = model.generate(
    **inputs.to(model.device),
    max_new_tokens=1000,
    cache_implementation="static",  # Pre-allocated KV cache
    pad_token_id=tokenizer.pad_token_id
)
```

This approach:
- Uses standard HuggingFace `generate()` API
- Applies `patch_model_for_compiled_runtime()` for optimization
- Requires `cache_implementation="static"` for torch.compile compatibility

Sources: [examples/hqq_lib_demo.py:51-58]()

---

## vLLM Integration Example

### vLLM On-The-Fly Quantization Flow

The `examples/vllm.py` script demonstrates vLLM integration with on-the-fly quantization, where models are quantized during loading rather than pre-quantized.

```mermaid
flowchart TB
    START["Script Start<br/>examples/vllm.py"]
    
    subgraph "Import Phase"
        IMPORT_TORCH["import torch"]
        IMPORT_VLLM["from vllm import LLM, SamplingParams"]
        IMPORT_HQQ["from hqq.utils.vllm<br/>import set_vllm_onthefly_hqq_quant"]
    end
    
    subgraph "Configuration Phase"
        SET_QUANT["set_vllm_onthefly_hqq_quant()<br/>weight_bits=4<br/>group_size=128<br/>quant_mode='static'<br/>skip_modules=['lm_head']"]
        
        ALT_INT8["Alternative: dynamic_int8<br/>weight_bits=8, group_size=None"]
        ALT_FP8["Alternative: dynamic_fp8<br/>weight_bits=8, group_size=None"]
    end
    
    subgraph "Model Loading Phase"
        CREATE_LLM["vllm.LLM()<br/>model=model_id<br/>max_model_len=4096<br/>gpu_memory_utilization=0.80<br/>dtype=torch.float16"]
        
        QUANT_HOOK["Quantization Hook Active<br/>Intercepts model loading<br/>Quantizes layers on-the-fly"]
    end
    
    subgraph "Inference Phase"
        SAMPLING["SamplingParams<br/>temperature=0.8<br/>top_p=0.95<br/>max_tokens=1024"]
        GENERATE["llm.generate()<br/>prompt list<br/>sampling_params"]
        OUTPUT["Extract Output<br/>outputs[0].outputs[0].text"]
    end
    
    START --> IMPORT_TORCH
    IMPORT_TORCH --> IMPORT_VLLM
    IMPORT_VLLM --> IMPORT_HQQ
    
    IMPORT_HQQ --> SET_QUANT
    SET_QUANT -.->|alternative| ALT_INT8
    SET_QUANT -.->|alternative| ALT_FP8
    
    SET_QUANT --> CREATE_LLM
    CREATE_LLM --> QUANT_HOOK
    QUANT_HOOK --> SAMPLING
    SAMPLING --> GENERATE
    GENERATE --> OUTPUT
```

Sources: [examples/vllm.py:1-21]()

### vLLM Configuration Options

**Quantization Mode Configuration** [examples/vllm.py:11]():

| Configuration | Weight Bits | Group Size | Quant Mode | Use Case |
|---------------|-------------|------------|------------|----------|
| A16W4 (4-bit) | 4 | 128 | `'static'` | Standard 4-bit quantization |
| A8W8 (int8) | 8 | `None` | `'dynamic_int8'` | Dynamic int8 activation + weight |
| A8W8 (fp8) | 8 | `None` | `'dynamic_fp8'` | Dynamic fp8 activation + weight |

**Function Call Syntax:**
```python
set_vllm_onthefly_hqq_quant(
    weight_bits=4,              # Quantization bit-width
    group_size=128,             # Quantization group size
    quant_mode='static',        # Quantization mode
    skip_modules=['lm_head']    # Modules to skip (keep in full precision)
)
```

**Key Parameters:**
- `weight_bits`: Controls weight quantization precision (1-8 bits)
- `group_size`: Number of elements per quantization group (smaller = finer granularity)
- `quant_mode`: Quantization strategy (`'static'`, `'dynamic_int8'`, `'dynamic_fp8'`, `'mxfp8'`)
- `skip_modules`: Layer names to exclude from quantization (typically output projection layers)

Sources: [examples/vllm.py:10-13]()

### vLLM Model Initialization

**LLM Object Creation** [examples/vllm.py:17]():
```python
llm = LLM(
    model=model_id,                    # HuggingFace model identifier
    max_model_len=4096,                # Maximum sequence length
    gpu_memory_utilization=0.80,       # GPU memory allocation (80%)
    dtype=torch.float16                # Computation dtype
)
```

**Execution Sequence:**
1. `set_vllm_onthefly_hqq_quant()` installs quantization hook in vLLM's model loading pipeline
2. `vllm.LLM()` constructor triggers model loading
3. Quantization hook intercepts each layer during loading
4. Layers are quantized according to configured parameters
5. Quantized model is ready for inference immediately

**Memory Management:**
- `gpu_memory_utilization=0.80`: Reserves 80% of GPU memory for model and KV cache
- Remaining 20% available for CUDA operations and overhead
- vLLM automatically manages KV cache allocation within reserved memory

Sources: [examples/vllm.py:15-17]()

### Inference and Sampling

**Sampling Configuration** [examples/vllm.py:18]():
```python
sampling_params = SamplingParams(
    temperature=0.8,        # Sampling temperature (higher = more random)
    top_p=0.95,            # Nucleus sampling threshold
    max_tokens=1024        # Maximum tokens to generate
)
```

**Generation Call** [examples/vllm.py:19-20]():
```python
outputs = llm.generate(
    ["What is the capital of Germany?"],  # List of prompts (batch processing)
    sampling_params                        # Sampling configuration
)

# Extract generated text
print(outputs[0].outputs[0].text)
```

**Output Structure:**
- `outputs[i]`: Result for i-th prompt in batch
- `outputs[i].outputs[j]`: j-th generation (if multiple generations requested)
- `outputs[i].outputs[j].text`: Generated text string

Sources: [examples/vllm.py:18-20]()

---

## Environment Setup and Dependencies

### Installation Commands

Both examples require specific installation steps to set up dependencies:

**For HQQ Library Demo** [examples/hqq_lib_demo.py:1-3]():
```bash
pip install git+https://github.com/mobiusml/hqq.git
pip install git+https://github.com/mobiusml/gemlite.git  # Optional: for gemlite backend
```

**Runtime Environment Variables:**
```bash
OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=0 ipython3
```
- `OMP_NUM_THREADS=8`: Limits CPU parallelism to prevent oversubscription
- `CUDA_VISIBLE_DEVICES=0`: Selects specific GPU device

**For vLLM Demo** [examples/vllm.py:1-3]():
```bash
DISABLE_CUDA=1 pip install git+https://github.com/mobiusml/hqq
pip install git+https://github.com/mobiusml/gemlite
VLLM_USE_V1=0 TRITON_PRINT_AUTOTUNING=1 ipython3
```
- `DISABLE_CUDA=1`: Disables CUDA kernel compilation during HQQ installation (vLLM handles CUDA separately)
- `VLLM_USE_V1=0`: Uses vLLM legacy runtime (v0)
- `TRITON_PRINT_AUTOTUNING=1`: Enables Triton kernel autotuning output for debugging

Sources: [examples/hqq_lib_demo.py:1-3](), [examples/vllm.py:1-3]()

### Python Package Dependencies

**Required Imports for HQQ Library Usage:**
```python
import torch                                          # PyTorch framework
from transformers import AutoModelForCausalLM         # HF model loading
from transformers import AutoTokenizer                # HF tokenizer
from hqq.models.hf.base import AutoHQQHFModel        # HQQ model utilities
from hqq.core.quantize import BaseQuantizeConfig     # Quantization configuration
from hqq.utils.patching import prepare_for_inference # Backend optimization
from hqq.utils.generation_hf import HFGenerator      # Optimized generation
```

**Required Imports for vLLM Usage:**
```python
import torch                                         # PyTorch framework
from vllm import LLM                                # vLLM inference engine
from vllm.sampling_params import SamplingParams     # Sampling configuration
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant  # vLLM quantization hook
```

Sources: [examples/hqq_lib_demo.py:5-15](), [examples/vllm.py:5-10]()

---

## Comparison: HQQ Library vs. vLLM Integration

### Workflow Comparison

```mermaid
graph TB
    subgraph "HQQ Library Workflow"
        HQQ1["Load Full Model<br/>AutoModelForCausalLM"]
        HQQ2["Quantize Model<br/>AutoHQQHFModel.quantize_model()"]
        HQQ3["Optimize Backend<br/>prepare_for_inference()"]
        HQQ4["Generate<br/>HFGenerator or model.generate()"]
        
        HQQ1 --> HQQ2
        HQQ2 --> HQQ3
        HQQ3 --> HQQ4
    end
    
    subgraph "vLLM Workflow"
        VLLM1["Configure Quantization<br/>set_vllm_onthefly_hqq_quant()"]
        VLLM2["Load Model<br/>vllm.LLM()<br/>Quantizes during loading"]
        VLLM3["Generate<br/>llm.generate()"]
        
        VLLM1 --> VLLM2
        VLLM2 --> VLLM3
    end
```

### Feature Comparison Matrix

| Feature | HQQ Library (`hqq_lib_demo.py`) | vLLM Integration (`vllm.py`) |
|---------|--------------------------------|------------------------------|
| **Quantization Timing** | Post-loading (explicit call) | On-the-fly (during loading) |
| **Backend Selection** | Manual via `prepare_for_inference()` | Automatic (vLLM managed) |
| **Supported Backends** | torchao_int4, bitblas, gemlite, marlin | vLLM-compatible backends |
| **Configuration Flexibility** | High (per-layer configs possible) | Medium (model-level configs) |
| **Compilation Options** | `torch.compile`, CUDA graphs via `HFGenerator` | vLLM internal optimizations |
| **Memory Management** | Manual device placement | Automatic via `gpu_memory_utilization` |
| **Batch Inference** | Limited (standard HF batching) | Optimized (continuous batching) |
| **Serving/Production** | Manual setup required | Production-ready out of box |
| **Model Saving** | `save_quantized()`, `save_to_safetensors()` | Not applicable (on-the-fly) |
| **Fine-tuning Support** | Yes (via `PeftUtils`) | No (inference only) |
| **Best Use Case** | Development, experimentation, fine-tuning | Production inference, serving |

Sources: [examples/hqq_lib_demo.py:1-62](), [examples/vllm.py:1-21]()

---

## Running the Examples

### Executing HQQ Library Demo

**Step 1: Install dependencies**
```bash
pip install git+https://github.com/mobiusml/hqq.git
pip install git+https://github.com/mobiusml/gemlite.git  # Optional for gemlite backend
```

**Step 2: Run script**
```bash
OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=0 python examples/hqq_lib_demo.py
```

**Expected Output:**
1. Model loading progress (downloading from HuggingFace Hub if not cached)
2. Quantization progress with layer information
3. Backend optimization messages (if `verbose=True`)
4. Generated text output

**Customization Options:**
- Modify `model_id` [examples/hqq_lib_demo.py:10]() to use different models
- Adjust `quant_config` parameters [examples/hqq_lib_demo.py:22]() for different quantization settings
- Change `backend` [examples/hqq_lib_demo.py:7]() to test different execution backends
- Modify generation parameters in `HFGenerator` [examples/hqq_lib_demo.py:38-45]()

Sources: [examples/hqq_lib_demo.py:1-62]()

### Executing vLLM Demo

**Step 1: Install dependencies**
```bash
DISABLE_CUDA=1 pip install git+https://github.com/mobiusml/hqq
pip install vllm
pip install git+https://github.com/mobiusml/gemlite  # Optional
```

**Step 2: Run script**
```bash
VLLM_USE_V1=0 python examples/vllm.py
```

**Expected Output:**
1. vLLM initialization logs
2. Model loading with on-the-fly quantization
3. Generated response to prompt
4. Token generation statistics (tokens/second)

**Customization Options:**
- Modify quantization parameters in `set_vllm_onthefly_hqq_quant()` [examples/vllm.py:11]()
- Adjust `max_model_len` and `gpu_memory_utilization` [examples/vllm.py:17]()
- Change `SamplingParams` [examples/vllm.py:18]() for different generation behavior
- Test different models by changing `model_id` [examples/vllm.py:15]()

Sources: [examples/vllm.py:1-21]()

---

## Common Patterns and Best Practices

### Model Loading Patterns

**Pattern 1: Load and Quantize Separately** (HQQ Library)
```
Load model → Quantize model → Optimize backend → Inference
```
- Use when: Need control over each step, want to save quantized model
- See: [examples/hqq_lib_demo.py:18-31]()

**Pattern 2: On-the-Fly Quantization** (vLLM)
```
Configure quantization → Load model (auto-quantizes) → Inference
```
- Use when: Production serving, don't need to save quantized model
- See: [examples/vllm.py:11-17]()

### Backend Selection Strategy

```mermaid
graph TB
    START{"Use Case?"}
    
    START -->|"Development<br/>Debugging"| DEV["Use PyTorch Backend<br/>No special setup<br/>Works everywhere"]
    
    START -->|"RTX 4090<br/>4-bit quantization"| ADA["Use torchao_int4<br/>~158 tok/s<br/>nbits=4, axis=1"]
    
    START -->|"RTX 3090/4090<br/>4-bit or 2-bit"| AMPERE["Use bitblas<br/>High performance<br/>nbits=4/2, axis=1"]
    
    START -->|"Flexible bits<br/>1-8 bit"| FLEX["Use gemlite<br/>Most flexible<br/>nbits=1-8, axis=1"]
    
    START -->|"Production serving<br/>High throughput"| PROD["Use vLLM<br/>Automatic backend<br/>Continuous batching"]
```

### Memory Optimization Tips

**For HQQ Library:**
- Use smaller `group_size` for better quality but higher memory usage
- Choose `axis=1` to enable optimized backends (axis=0 only works with native backends)
- Set `compute_dtype=torch.bfloat16` on newer GPUs for speed
- Enable CUDA graphs via `HFGenerator.enable_cuda_graph()` for decode optimization

**For vLLM:**
- Adjust `gpu_memory_utilization` based on model size and batch requirements
- Use `max_model_len` to limit sequence length and reduce memory
- Skip quantizing output layers with `skip_modules=['lm_head']` if needed
- Consider `quant_mode='dynamic_int8'` for mixed precision scenarios

Sources: [examples/hqq_lib_demo.py:6-11](), [examples/hqq_lib_demo.py:38-45](), [examples/vllm.py:11](), [examples/vllm.py:17]()

---

## Integration with Other Pages

These examples demonstrate concepts detailed in other documentation sections:

- **Quantization Configuration:** Examples use `BaseQuantizeConfig` - see [Quantization Configuration](#3.2) for parameter details
- **Backend Optimization:** Examples call `prepare_for_inference()` - see [Backend Selection with prepare_for_inference](#6.1) for backend comparison
- **HFGenerator Usage:** Examples show optimized generation - see [Text Generation with HFGenerator](#6.3) for advanced features
- **vLLM Integration:** Examples demonstrate on-the-fly quantization - see [vLLM Integration](#4.2) for full API reference
- **Model Saving:** HQQ library example mentions serialization - see [Saving and Loading](#5.2) for all serialization methods
- **Fine-tuning:** For LoRA examples - see [PEFT and Fine-Tuning](#7) and [Fine-Tuning with LoRA Example](#10.3)

Sources: [examples/hqq_lib_demo.py:1-62](), [examples/vllm.py:1-21]()

---

