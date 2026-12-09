<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [hqq/__init__.py](hqq/__init__.py)
- [setup.py](setup.py)

</details>



This page guides you through installing HQQ, understanding the basic concepts, and running your first model quantization. By the end of this guide, you will be able to quantize a neural network model and perform inference with it.

For detailed information on specific topics, see:
- Installation details and troubleshooting: [Installation](#2.1)
- Complete working examples: [Quick Start Guide](#2.2)
- Understanding quantization parameters: [Quantization Configuration](#3.2)
- Framework-specific integrations: [Framework Integration](#4)

---

## Prerequisites

HQQ requires the following environment:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.8+ | - |
| PyTorch | 2.0+ | Must match your CUDA version |
| CUDA | 11.0+ | Optional, but recommended for GPU acceleration |
| GPU | NVIDIA GPU | Optional, CPU-only mode available |

**Sources:** [Readme.md:39]()

---

## Installation Methods

### Standard Installation

The simplest installation method uses pip:

```bash
# Latest stable release
pip install hqq

# Latest development version (recommended)
pip install git+https://github.com/dropbox/hqq.git
```

This installation automatically compiles CUDA kernels for the ATEN backend during setup, providing optimized performance for `axis=0` quantization.

**Sources:** [Readme.md:41-51](), [setup.py:1-71]()

### Installation Without CUDA Kernels

If you do not have a CUDA-capable environment or do not need the ATEN backend, disable CUDA kernel compilation:

```bash
DISABLE_CUDA=1 pip install hqq
```

This environment variable prevents the build system from attempting to compile `hqq_aten_cuda_kernel.cu` and related C++ extensions.

**Sources:** [Readme.md:49-50](), [setup.py:17-19]()

### Installation from Source

For development or customization:

```bash
git clone https://github.com/dropbox/hqq.git
cd hqq
pip install .
```

**Sources:** [Readme.md:53]()

### Dependency Overview

The installation automatically includes these required packages:

```mermaid
graph LR
    HQQ["hqq package"]
    
    subgraph "Core Dependencies"
        NUMPY["numpy>=1.24.4"]
        TQDM["tqdm>=4.64.1"]
        EINOPS["einops"]
    end
    
    subgraph "Framework Integration"
        ACCEL["accelerate"]
        TRANS["transformers>=4.36.1"]
        HF["huggingface_hub"]
    end
    
    subgraph "Utilities"
        TERM["termcolor"]
    end
    
    HQQ --> NUMPY
    HQQ --> TQDM
    HQQ --> EINOPS
    HQQ --> ACCEL
    HQQ --> TRANS
    HQQ --> HF
    HQQ --> TERM
```

**Sources:** [setup.py:62-70]()

---

## CUDA Kernel Compilation Process

During installation, the setup process automatically compiles CUDA kernels for the ATEN backend:

```mermaid
flowchart TB
    START["pip install hqq"]
    
    CHECK{"DISABLE_CUDA<br/>environment<br/>variable set?"}
    
    SKIP["Skip CUDA compilation"]
    
    COMPILE["Execute setup_cuda.py<br/>in hqq/kernels/"]
    
    BUILD["Compile CUDA kernels:<br/>• hqq_aten_cuda_kernel.cu<br/>• C++ bindings"]
    
    INSTALL["Install compiled<br/>extensions"]
    
    COMPLETE["HQQBackend.ATEN<br/>available"]
    
    LIMITED["HQQBackend.ATEN<br/>unavailable"]
    
    START --> CHECK
    CHECK -->|Yes| SKIP
    CHECK -->|No| COMPILE
    COMPILE --> BUILD
    BUILD --> INSTALL
    INSTALL --> COMPLETE
    SKIP --> LIMITED
```

The compilation process is controlled by the `InstallCommand`, `DevelopCommand`, and `EgginfoCommand` classes in `setup.py`, which execute `run_setup_cuda()` during package installation.

**Sources:** [setup.py:10-41]()

---

## Verification

After installation, verify the package is working:

```python
import hqq
print(hqq.__version__)  # Should print version like "0.2.8.post1"

# Check CUDA kernel availability
from hqq.core.quantize import HQQLinear, HQQBackend
try:
    HQQLinear.set_backend(HQQBackend.ATEN)
    print("ATEN backend available")
except:
    print("ATEN backend not available (CUDA kernels not compiled)")
```

**Sources:** [hqq/__init__.py:1-3]()

---

## Basic Quantization Workflow

### Conceptual Overview

The HQQ quantization process follows this flow:

```mermaid
flowchart LR
    FP_MODEL["Full Precision Model<br/>torch.nn.Linear layers"]
    
    CONFIG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
    
    QUANTIZE["HQQLinear<br/>replaces nn.Linear"]
    
    QUANT_MODEL["Quantized Model<br/>reduced memory"]
    
    INFERENCE["Inference<br/>forward pass"]
    
    FP_MODEL --> QUANTIZE
    CONFIG --> QUANTIZE
    QUANTIZE --> QUANT_MODEL
    QUANT_MODEL --> INFERENCE
```

**Sources:** [Readme.md:56-74]()

### Code Entity Mapping

The following diagram maps high-level concepts to concrete code entities:

```mermaid
graph TB
    subgraph "User Code"
        USER_LINEAR["torch.nn.Linear<br/>your_linear_layer"]
        USER_CONFIG["quant_config<br/>BaseQuantizeConfig instance"]
    end
    
    subgraph "HQQ Core Classes"
        HQQLINEAR["HQQLinear<br/>hqq.core.quantize.HQQLinear"]
        BASECONFIG["BaseQuantizeConfig<br/>hqq.core.quantize.BaseQuantizeConfig"]
        QUANTIZER["Quantizer<br/>hqq.core.quantize.Quantizer"]
    end
    
    subgraph "Operations"
        DEQUANT["dequantize()<br/>HQQLinear method"]
        UNPACK["unpack()<br/>HQQLinear method"]
        FORWARD["forward()<br/>HQQLinear.__call__"]
    end
    
    USER_LINEAR -->|"replaced by"| HQQLINEAR
    USER_CONFIG -->|"instance of"| BASECONFIG
    HQQLINEAR -->|"uses"| QUANTIZER
    HQQLINEAR --> DEQUANT
    HQQLINEAR --> UNPACK
    HQQLINEAR --> FORWARD
```

**Sources:** [Readme.md:56-74]()

---

## Your First Quantization: Single Layer

The simplest quantization example replaces a single `torch.nn.Linear` layer:

```python
from hqq.core.quantize import HQQLinear, BaseQuantizeConfig
import torch

# Define quantization settings
quant_config = BaseQuantizeConfig(
    nbits=4,        # 4-bit quantization
    group_size=64   # Group weights in blocks of 64
)

# Create or load your linear layer
your_linear_layer = torch.nn.Linear(4096, 4096)

# Replace with quantized version
hqq_layer = HQQLinear(
    your_linear_layer,           # Original layer or None
    quant_config=quant_config,   # Quantization configuration
    compute_dtype=torch.float16, # Computation precision
    device='cuda',               # Device placement
    initialize=True,             # Quantize immediately
    del_orig=True                # Delete original layer to save memory
)

# Use the quantized layer
x = torch.randn(1, 4096, device='cuda', dtype=torch.float16)
output = hqq_layer(x)  # Forward pass performs dequantization internally
```

The `HQQLinear` class provides these key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `dequantize()` | Convert quantized weights to full precision | `torch.Tensor` |
| `unpack(dtype)` | Unpack bit-packed weights | `torch.Tensor` |
| `forward(x)` | Perform quantized linear operation | `torch.Tensor` |

**Sources:** [Readme.md:56-74]()

---

## Your First Quantization: Full Model

### Using HuggingFace Transformers Integration

The simplest approach for HuggingFace models uses `HqqConfig`:

```python
from transformers import AutoModelForCausalLM, HqqConfig
import torch

model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'

# Configure quantization
quant_config = HqqConfig(nbits=4, group_size=64)

# Load and quantize in one step
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cuda",
    quantization_config=quant_config
)

# Model is ready for inference
# All torch.nn.Linear layers are now HQQLinear
```

This approach automatically identifies and quantizes all linear layers during model loading.

**Sources:** [Readme.md:84-98]()

### Using HQQ Library Directly

For more control, use `AutoHQQHFModel`:

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
import torch

model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'
device = 'cuda:0'
compute_dtype = torch.float16

# Load model in full precision
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype
)

# Quantize the model
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=compute_dtype, 
    device=device
)

# Model is now quantized and on GPU
```

The `AutoHQQHFModel.quantize_model` method traverses the model, identifies linear layers using pattern matching, and replaces them with `HQQLinear` instances.

**Sources:** [Readme.md:102-112](), [examples/hqq_lib_demo.py:12-23]()

---

## Optimizing for Inference

After quantization, optimize the model for faster inference using `prepare_for_inference`:

```python
from hqq.utils.patching import prepare_for_inference

# Default: make compatible with torch.compile
prepare_for_inference(model)

# Or use optimized backend (requires specific configurations)
prepare_for_inference(model, backend="torchao_int4")  # 4-bit, axis=1, bfloat16
# prepare_for_inference(model, backend="gemlite")     # 1-8 bit, axis=1
# prepare_for_inference(model, backend="bitblas")     # 4/2-bit, axis=1
```

The backend selection process:

```mermaid
flowchart TB
    QUANTIZED["Quantized Model<br/>HQQLinear layers"]
    
    PREPARE["prepare_for_inference()<br/>hqq.utils.patching"]
    
    CHECK{"Backend specified<br/>and compatible?"}
    
    TORCHAO["patch_hqq_to_aoint4<br/>Use TorchAO kernels"]
    BITBLAS["patch_hqq_to_bitblas<br/>Use BitBlas kernels"]
    GEMLITE["patch_hqq_to_gemlite<br/>Use GemLite kernels"]
    DEFAULT["Keep native HQQLinear<br/>PyTorch/ATEN backend"]
    
    OPTIMIZED["Optimized Model<br/>Ready for inference"]
    
    QUANTIZED --> PREPARE
    PREPARE --> CHECK
    
    CHECK -->|"torchao_int4"| TORCHAO
    CHECK -->|"bitblas"| BITBLAS
    CHECK -->|"gemlite"| GEMLITE
    CHECK -->|"None or incompatible"| DEFAULT
    
    TORCHAO --> OPTIMIZED
    BITBLAS --> OPTIMIZED
    GEMLITE --> OPTIMIZED
    DEFAULT --> OPTIMIZED
```

**Sources:** [Readme.md:140-155](), [examples/hqq_lib_demo.py:29-31]()

---

## Running Inference

### Basic Inference with model.generate()

For standard HuggingFace generation:

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained(model_id)

prompt = "Write an essay about large language models."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(**inputs, max_new_tokens=512)
print(tokenizer.decode(outputs[0]))
```

**Sources:** [examples/hqq_lib_demo.py:55-58]()

### Optimized Inference with HFGenerator

For maximum performance with compilation and CUDA graphs:

```python
from hqq.utils.generation_hf import HFGenerator

gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial",  # Compile decode function only
    compile_options={"mode": "max-autotune-no-cudagraphs", "fullgraph": True}
).enable_cuda_graph()  # Use CUDA graphs for decode loop

# Generate text
output = gen.generate(
    "Write an essay about large language models.",
    print_tokens=False
)
```

The `HFGenerator` class provides:
- Compiled decode loops for faster token generation
- CUDA graph support to reduce kernel launch overhead
- Real-time token streaming
- Static KV cache for memory efficiency

Expected performance: ~158 tokens/second for Llama-8B 4-bit on RTX 4090.

**Sources:** [Readme.md:153](), [examples/hqq_lib_demo.py:34-47]()

---

## Complete Working Example

The following end-to-end example demonstrates the entire workflow:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference
from hqq.utils.generation_hf import HFGenerator

# Configuration
device = 'cuda:0'
compute_dtype = torch.bfloat16
model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'

# 1. Load model
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype, 
    attn_implementation="sdpa"
)

# 2. Quantize
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=compute_dtype, 
    device=device
)

# 3. Optimize for inference
prepare_for_inference(model, backend="torchao_int4", verbose=True)

# 4. Setup optimized generator
gen = HFGenerator(
    model, 
    tokenizer, 
    max_new_tokens=512, 
    do_sample=True, 
    compile="partial"
).enable_cuda_graph()

# 5. Generate
output = gen.generate("Explain quantum computing.", print_tokens=True)
```

This example demonstrates:
1. Loading a model from HuggingFace Hub
2. Quantizing with 4-bit precision and 64-element groups
3. Applying backend optimizations (TorchAO int4)
4. Using compiled generation with CUDA graphs
5. Generating text with real-time token streaming

**Sources:** [examples/hqq_lib_demo.py:1-62]()

---

## Key Parameters Reference

### BaseQuantizeConfig Parameters

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `nbits` | `int` | 1, 2, 3, 4, 8 | Bit precision for quantization |
| `group_size` | `int` | 32, 64, 128, etc. | Elements per quantization group |
| `axis` | `int` | 0 or 1 | Quantization axis (0=better quality, 1=faster inference) |
| `view_as_float` | `bool` | True/False | View quantized data as float vs int |

### HQQLinear Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `layer` | `torch.nn.Linear` or `None` | Original layer to quantize |
| `quant_config` | `BaseQuantizeConfig` | Quantization settings |
| `compute_dtype` | `torch.dtype` | Precision for computation (float16/bfloat16) |
| `device` | `str` | Device placement ('cuda', 'cpu') |
| `initialize` | `bool` | Quantize immediately (True) or later (False) |
| `del_orig` | `bool` | Delete original layer to save memory |

**Sources:** [Readme.md:76-80]()

---

## Next Steps

Now that you have completed your first quantization, explore:

- [Quantization Configuration](#3.2) - Understand all quantization parameters and their trade-offs
- [Backend Selection](#6.1) - Choose optimal backends for your hardware
- [HuggingFace Integration](#4.1) - Deep dive into HF transformers integration
- [PEFT and Fine-Tuning](#7) - Fine-tune quantized models with LoRA

For detailed examples, see the [Examples and Tutorials](#10) section.

---

