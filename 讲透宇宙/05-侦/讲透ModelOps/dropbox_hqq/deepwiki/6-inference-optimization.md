<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 6 Inference Optimization · fetched 2026-11-28 -->

# Inference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/utils/patching.py](hqq/utils/patching.py)

</details>



## Purpose and Scope

This page provides an overview of inference optimization techniques available in HQQ for improving the runtime performance of quantized models. After quantizing a model (see [Quantizing Models](#5.1)), HQQ offers a multi-stage optimization pipeline that transforms the quantized model into a production-ready inference engine.

The optimization pipeline consists of three main stages:
1. **Backend Selection**: Converting HQQLinear layers to use hardware-optimized kernels
2. **Compilation**: Applying `torch.compile` for graph-level optimizations
3. **Execution Optimization**: Enabling CUDA graphs and static caching to reduce overhead

For detailed information on specific optimization techniques:
- Backend selection and configuration: see [Backend Selection with prepare_for_inference](#6.1)
- Compilation and CUDA graphs: see [Compilation and CUDA Graphs](#6.2)
- Optimized text generation: see [Text Generation with HFGenerator](#6.3)
- Individual backend implementations: see [Backend Reference](#8)

## Optimization Pipeline Architecture

The inference optimization pipeline transforms a quantized model through multiple stages, each applying specific optimizations. The central function coordinating this process is `prepare_for_inference()`.

**Optimization Pipeline Flow**

```mermaid
flowchart TB
    QM["Quantized Model<br/>HQQLinear layers<br/>W_q + metadata"]
    
    PREP["prepare_for_inference()<br/>hqq/utils/patching.py"]
    
    subgraph Stage1["Stage 1: Layer Patching"]
        ADD_CFG["patch_add_quant_config<br/>Add quant_config attribute"]
        PATCH_HQQ["patch_hqq_inference<br/>Optimize HQQLinear.forward"]
        PATCH_LORA["patch_lora_inference<br/>Optimize LoRA forward"]
    end
    
    subgraph Stage2["Stage 2: Backend Selection"]
        CHECK{"backend<br/>parameter"}
        
        DEFAULT["default<br/>Keep native backend"]
        GEMLITE["gemlite<br/>patch_hqq_to_gemlite"]
        BITBLAS["bitblas<br/>patch_hqq_to_bitblas"]
        TORCHAO["torchao_int4<br/>patch_hqq_to_aoint4"]
    end
    
    subgraph Stage3["Stage 3: Post-Processing"]
        MERGE["patch_merge_zeros_with_lora<br/>Optional: merge zeros"]
        ADD_WEIGHT["patch_add_weight_param<br/>Add dummy weight"]
        INDUCTOR["recommended_inductor_config_setter<br/>Configure torch._inductor"]
    end
    
    OUTPUT["Optimized Model<br/>Ready for inference"]
    
    QM --> PREP
    PREP --> ADD_CFG
    ADD_CFG --> PATCH_HQQ
    PATCH_HQQ --> PATCH_LORA
    
    PATCH_LORA --> CHECK
    
    CHECK -->|"backend='default'"| DEFAULT
    CHECK -->|"backend='gemlite'"| GEMLITE
    CHECK -->|"backend='bitblas'"| BITBLAS
    CHECK -->|"backend='torchao_int4'"| TORCHAO
    
    DEFAULT --> MERGE
    GEMLITE --> MERGE
    BITBLAS --> MERGE
    TORCHAO --> MERGE
    
    MERGE --> ADD_WEIGHT
    ADD_WEIGHT --> INDUCTOR
    
    INDUCTOR --> OUTPUT
```

**Sources**: [hqq/utils/patching.py:129-178](), [Readme.md:139-153]()

## Core Optimization Functions

The optimization system is built around a set of patching functions that modify model layers to improve inference performance. These functions are applied through the `patch_linearlayers()` utility.

**Key Function Mapping**

```mermaid
graph TB
    subgraph Functions["Core Functions in hqq/utils/patching.py"]
        PREP["prepare_for_inference(model, allow_merge, backend, verbose)<br/>Lines 129-178<br/>Main entry point"]
        
        PATCH_LL["patch_linearlayers(model, fct, patch_param, verbose)<br/>Lines 26-35<br/>Traverses model and applies function"]
        
        ADD_QC["patch_add_quant_config(layer, patch_param)<br/>Lines 54-60<br/>Adds quant_config to layers"]
        
        PATCH_HQQ["patch_hqq_inference(layer, patch_param)<br/>Lines 81-97<br/>Optimizes HQQLinear forward pass"]
        
        PATCH_LORA["patch_lora_inference(layer, patch_param)<br/>Lines 101-108<br/>Optimizes LoRA forward pass"]
        
        MERGE_Z["patch_merge_zeros_with_lora(layer, patch_params)<br/>Lines 193-257<br/>Merges quantization zeros with LoRA"]
        
        ADD_W["patch_add_weight_param(layer, patch_param)<br/>Lines 63-77<br/>Adds dummy weight parameter"]
        
        IND_CFG["recommended_inductor_config_setter()<br/>Lines 111-126<br/>Sets inductor config"]
    end
    
    subgraph Targets["Target Layer Types"]
        HQQL["HQQLinear"]
        HQQLL["HQQLinearLoRA"]
    end
    
    PREP --> PATCH_LL
    PATCH_LL --> ADD_QC
    PATCH_LL --> PATCH_HQQ
    PATCH_LL --> PATCH_LORA
    PATCH_LL --> MERGE_Z
    PATCH_LL --> ADD_W
    
    PREP --> IND_CFG
    
    ADD_QC -.->|"applies to"| HQQL
    ADD_QC -.->|"applies to"| HQQLL
    PATCH_HQQ -.->|"applies to"| HQQL
    PATCH_HQQ -.->|"applies to"| HQQLL
    PATCH_LORA -.->|"applies to"| HQQLL
    MERGE_Z -.->|"applies to"| HQQLL
```

**Sources**: [hqq/utils/patching.py:26-35](), [hqq/utils/patching.py:54-60](), [hqq/utils/patching.py:81-97](), [hqq/utils/patching.py:101-108]()

## Backend Patching Mechanism

Backend patching converts `HQQLinear` layers to use optimized implementations. Each backend has specific requirements and constraints that are validated before patching.

**Backend Selection Logic**

| Backend Parameter | Target Function | Constraints | Source Lines |
|------------------|----------------|-------------|--------------|
| `"default"` | None (native backend) | Any configuration | N/A |
| `"gemlite"` | `patch_hqq_to_gemlite()` | nbits=1/2/4/8, axis=1 | [140-148]() |
| `"bitblas"` | `patch_hqq_to_bitblas()` | nbits=4/2/1, axis=1, float16 | [150-158]() |
| `"torchao_int4"` | `patch_hqq_to_aoint4()` | nbits=4, axis=1, bfloat16 | [160-162]() |

The backend selection process in `prepare_for_inference()`:

```mermaid
flowchart LR
    INPUT["Backend<br/>Parameter"]
    
    subgraph Validation["Backend Validation"]
        CHK_GL["Check GemLite<br/>availability"]
        CHK_BB["Check BitBlas<br/>availability"]
        CHK_AO["TorchAO<br/>always available"]
    end
    
    subgraph Patching["Apply Patches"]
        PATCH_GL["patch_linearlayers(model,<br/>patch_hqq_to_gemlite)"]
        PATCH_BB["patch_linearlayers(model,<br/>patch_hqq_to_bitblas)"]
        PATCH_AO["patch_linearlayers(model,<br/>patch_hqq_to_aoint4)"]
        SKIP["Keep native<br/>HQQLinear"]
    end
    
    subgraph Fallback["Fallback Behavior"]
        WARN["Print warning if<br/>constraints not met"]
        NATIVE["Revert to native<br/>backend for layer"]
    end
    
    INPUT -->|"gemlite"| CHK_GL
    INPUT -->|"bitblas"| CHK_BB
    INPUT -->|"torchao_int4"| CHK_AO
    INPUT -->|"default"| SKIP
    
    CHK_GL -->|"available"| PATCH_GL
    CHK_BB -->|"available"| PATCH_BB
    CHK_AO --> PATCH_AO
    
    PATCH_GL -.->|"invalid config"| WARN
    PATCH_BB -.->|"invalid config"| WARN
    PATCH_AO -.->|"invalid config"| WARN
    
    WARN --> NATIVE
```

**Sources**: [hqq/utils/patching.py:129-178](), [Readme.md:139-156]()

## Inductor Configuration

When using the `torchao_int4` backend, HQQ automatically configures PyTorch's inductor compiler for optimal performance with quantized operations. This is done through `recommended_inductor_config_setter()`.

**Inductor Settings Applied**

| Setting | Value | Purpose |
|---------|-------|---------|
| `coordinate_descent_tuning` | `True` | Enable coordinate descent tuning for better kernel selection |
| `coordinate_descent_check_all_directions` | `True` | Check all optimization directions |
| `force_fuse_int_mm_with_mul` | `True` | Fuse integer matrix multiply with scaling multiplication |
| `fx_graph_cache` | `True` | Cache FX graphs for faster recompilation |
| `triton.unique_kernel_names` | `True` | Generate unique kernel names for Triton |
| `float32_matmul_precision` | `"high"` | Use high precision for float32 matmul |

These settings are applied automatically when calling:
```python
prepare_for_inference(model, backend="torchao_int4")
```

**Sources**: [hqq/utils/patching.py:111-126](), [hqq/utils/patching.py:160-162]()

## Layer Forward Pass Optimization

The `patch_hqq_inference()` and `patch_lora_inference()` functions replace the standard forward pass implementations with optimized versions that reduce overhead.

**HQQLinear Forward Optimization**

The optimized forward pass ([hqq/utils/patching.py:82-86]()):
```python
def forward_hqq_inferece(self, x):
    out = torch.matmul(x.to(self.device), self.dequantize().T)
    if self.bias is not None:
        out += self.bias
    return out
```

This replaces the standard forward pass to:
- Directly call `dequantize()` without intermediate steps
- Perform transposed matrix multiplication in one operation
- Minimize function call overhead

**LoRA Forward Optimization**

For `HQQLinearLoRA` layers ([hqq/utils/patching.py:102-104]()):
```python
def forward_lora_inference(self, x):
    out = torch.matmul(torch.matmul(x, self.lora_A), self.lora_B) * self.scaling
    return out
```

This optimized version:
- Combines LoRA computation into a single expression
- Eliminates conditional checks present in training mode
- Pre-multiplies scaling factor

**Sources**: [hqq/utils/patching.py:81-97](), [hqq/utils/patching.py:101-108]()

## Zero-LoRA Merging Optimization

For specific quantization configurations (`axis=1`, `group_size=None`), HQQ can merge the quantization zero-point with LoRA weights to reduce computation during inference. This is enabled through `patch_merge_zeros_with_lora()`.

**Zero Merging Process**

```mermaid
flowchart TB
    CHECK{"Check config:<br/>axis=1?<br/>group_size=None?"}
    
    EXTRACT["Extract quantization<br/>parameters:<br/>scale, zero, shape"]
    
    COMPUTE["Compute shift vector:<br/>u = scale * (-zero + z_shift)"]
    
    DECIDE{"keep_lora=True?"}
    
    CONCAT["Concatenate to LoRA:<br/>A = [A | ones]<br/>B = [B | u]"]
    
    SEPARATE["Store u separately:<br/>self.u = u"]
    
    ZERO["Set meta['zero'] = 0"]
    
    PATCH_FWD["Patch forward pass:<br/>Use symmetric quantization"]
    
    CHECK -->|"Yes"| EXTRACT
    CHECK -->|"No"| SKIP["Skip merging"]
    
    EXTRACT --> COMPUTE
    COMPUTE --> DECIDE
    
    DECIDE -->|"False"| CONCAT
    DECIDE -->|"True"| SEPARATE
    
    CONCAT --> ZERO
    SEPARATE --> ZERO
    
    ZERO --> PATCH_FWD
```

The merged forward pass uses symmetric quantization ([hqq/utils/patching.py:233-242]()):
```python
W_r = Quantizer.unpack[meta["packing"]](W_q, dtype=compute_dtype).t()
scale = meta["scale"].t()
out = torch.matmul(x, (W_r - self.z_shift)) * scale  # Symmetric quant
```

**Sources**: [hqq/utils/patching.py:193-257]()

## Usage Examples

### Basic Inference Optimization

```python
from hqq.utils.patching import prepare_for_inference

# After quantizing your model
prepare_for_inference(model, backend="gemlite")
```

### TorchAO Backend with Inductor

```python
# TorchAO backend automatically configures inductor
prepare_for_inference(model, backend="torchao_int4")

# Now the model is optimized for torch.compile
compiled_model = torch.compile(model)
```

### With Zero-LoRA Merging

```python
# For models with LoRA adapters
# Requires: axis=1, group_size=None
prepare_for_inference(
    model, 
    backend="gemlite",
    allow_merge=True  # Enable zero-LoRA merging
)
```

**Sources**: [Readme.md:139-153]()

## Performance Characteristics

The optimization pipeline achieves significant performance improvements for inference workloads. Performance varies based on:

- **Backend selection**: Optimized backends (gemlite, bitblas, torchao) provide 2-4x speedup over native PyTorch
- **Compilation**: `torch.compile` adds 10-30% improvement on top of backend optimization
- **CUDA graphs**: Reduces kernel launch overhead by 5-15% for small batch sizes
- **Hardware**: Modern GPUs (RTX 3090/4090, Ada Lovelace) benefit most from optimized backends

**Benchmark Reference** (from README): Llama3-8B 4-bit quantized model on RTX 4090 achieves ~158 tokens/second with full optimization pipeline.

For detailed backend-specific performance characteristics, see:
- [Backend Reference](#8)
- [Compilation and CUDA Graphs](#6.2)
- [Text Generation with HFGenerator](#6.3)

**Sources**: [Readme.md:153](), [Readme.md:24-25]()

## Optimization Workflow Summary

**Complete Optimization Process**

```mermaid
flowchart TB
    START["Start: Quantized Model"]
    
    QUANT["Quantization Phase<br/>See page 5.1"]
    
    PREP["Call prepare_for_inference()<br/>Select backend parameter"]
    
    STAGE1["Stage 1: Patching<br/>- Add quant_config<br/>- Optimize forward passes"]
    
    STAGE2["Stage 2: Backend<br/>- Convert to optimized kernels<br/>- Validate constraints"]
    
    STAGE3["Stage 3: Post-process<br/>- Merge zeros (optional)<br/>- Add weight params<br/>- Configure inductor"]
    
    COMPILE["Optional: torch.compile<br/>See page 6.2"]
    
    CUDA["Optional: CUDA graphs<br/>See page 6.2"]
    
    GEN["Production Inference<br/>Use HFGenerator (page 6.3)<br/>or model.generate()"]
    
    START --> QUANT
    QUANT --> PREP
    PREP --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> COMPILE
    COMPILE --> CUDA
    CUDA --> GEN
```

**Sources**: [hqq/utils/patching.py:129-178](), [Readme.md:139-153]()

---

