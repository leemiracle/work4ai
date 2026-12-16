<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 4 Quantized Linear Layers · fetched 2026-11-17 -->

# Quantized Linear Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/nn_modules/qlinear/__init__.py](auto_gptq/nn_modules/qlinear/__init__.py)
- [auto_gptq/nn_modules/qlinear/qlinear_cuda.py](auto_gptq/nn_modules/qlinear/qlinear_cuda.py)
- [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py](auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py)
- [auto_gptq/nn_modules/qlinear/qlinear_triton.py](auto_gptq/nn_modules/qlinear/qlinear_triton.py)
- [auto_gptq/utils/import_utils.py](auto_gptq/utils/import_utils.py)

</details>



Quantized Linear Layers are the core computational components in AutoGPTQ that enable efficient low-bit inference for large language models. These layers replace standard floating-point `torch.nn.Linear` operations with optimized quantized implementations that use 2, 3, 4, or 8-bit precision instead of the usual 16 or 32-bit floating-point representations.

This document explains the architecture and implementation of various Quantized Linear Layer backends in the AutoGPTQ system, and how they interact with the rest of the system. For information about the overall quantization process, see [Quantization Process](#2.2).

## Selection System for Quantized Linear Implementations

AutoGPTQ supports multiple backend implementations for quantized matrix multiplication, each optimized for different hardware, bit-widths, or performance characteristics. The system dynamically selects the appropriate implementation based on parameters and available hardware.

```mermaid
flowchart TD
    start["dynamically_import_QuantLinear()"] --> hpu_check{"Check for HPU\n(Habana Hardware)"}
    hpu_check -- "Available" --> hpu["QuantLinear HPU"]
    hpu_check -- "Not Available" --> qigen_check{"use_qigen?"}
    
    qigen_check -- "True" --> qigen_avail{"QiGen Available?"}
    qigen_avail -- "Yes" --> qigen["QuantLinear QiGen"]
    qigen_avail -- "No" --> error["Raise Error"]
    
    qigen_check -- "False" --> triton_check{"use_triton or use_tritonv2?"}
    
    triton_check -- "True" --> triton_version{"use_tritonv2?"}
    triton_version -- "True" --> tritonv2["QuantLinear TritonV2"]
    triton_version -- "False" --> triton["QuantLinear Triton"]
    
    triton_check -- "False" --> marlin_check{"bits=4 and use_marlin?"}
    marlin_check -- "True" --> marlin["QuantLinear Marlin"]
    
    marlin_check -- "False" --> exllamav2_check{"bits=4 and\n!disable_exllamav2\nand available?"}
    exllamav2_check -- "True" --> exllamav2["QuantLinear ExllamaV2"]
    
    exllamav2_check -- "False" --> exllama_check{"bits=4 and\n!disable_exllama\nand available?"}
    exllama_check -- "True" --> exllama["QuantLinear Exllama"]
    
    exllama_check -- "False" --> desc_act_check{"desc_act and\ngroup_size != -1?"}
    desc_act_check -- "True" --> cuda["QuantLinear CUDA"]
    desc_act_check -- "False" --> cuda_old["QuantLinear CUDA Old"]
```

Sources: [auto_gptq/utils/import_utils.py:59-112]()

## Common Interface and Structure

All QuantLinear implementations share a common interface, making them interchangeable from the perspective of the larger system. Each implementation specializes in how it performs the underlying matrix multiplication.

```mermaid
classDiagram
    class QuantLinear {
        +infeatures: int
        +outfeatures: int
        +bits: int
        +group_size: int
        +maxq: int
        +qweight: Tensor
        +qzeros: Tensor
        +scales: Tensor
        +g_idx: Tensor
        +bias: Tensor~optional~
        +QUANT_TYPE: str
        +pack(linear, scales, zeros, g_idx)
        +forward(x)
        +post_init()
    }
    
    class GeneralQuantLinear {
        +wrap QuantLinear implementation
        +inject_to_model(model, target_module_type)
    }
    
    GeneralQuantLinear --> QuantLinear: wraps
```

Sources: [auto_gptq/nn_modules/qlinear/__init__.py:4-56](), [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:24-46](), [auto_gptq/nn_modules/qlinear/qlinear_triton.py:43-57]()

## Core Components of Quantized Linear Layers

Each quantized linear layer stores the following key components:

1. **qweight** - The quantized, bit-packed weights
2. **qzeros** - The quantized, bit-packed zero points
3. **scales** - The scaling factors for each quantization group
4. **g_idx** - The mapping from input features to quantization groups
5. **bias** (optional) - The bias vector

These components collectively enable memory-efficient storage while preserving the necessary information for accurate computation.

```mermaid
flowchart TD
    subgraph "QuantLinear Storage"
        qweight["qweight (int32)\nBit-packed weights"]
        qzeros["qzeros (int32)\nBit-packed zero points"]
        scales["scales (float16/32)\nScaling factors"]
        g_idx["g_idx (int32)\nGroup indices"]
        bias["bias (float16/32)\nOptional bias"]
    end
    
    subgraph "Memory Savings"
        fp["FP16/32 Weight\n32 or 16 bits per value"] --> quantized["Quantized Weight\n2-8 bits per value"]
        quantized --> packed["Bit-packed Weight\nMultiple values per int32"]
    end
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:46-79](), [auto_gptq/nn_modules/qlinear/qlinear_triton.py:52-86]()

## Weight Packing Process

The `pack` method is responsible for converting a standard linear layer's weights into the quantized format. This is a complex process involving several steps:

```mermaid
flowchart TD
    linear["Original Linear Layer"] --> fp_w["Floating-point weights"]
    scales["Quantization scales"] --> adjustment
    zeros["Quantization zeros"] --> adjustment
    
    fp_w --> adjustment["Apply scales and zeros"]
    adjustment --> ints["Integer weights"]
    ints --> reshape["Reshape for bit packing"]
    
    reshape --> bit_pack["Pack multiple integers\ninto single int32s"]
    bit_pack --> qweight["qweight tensor"]
    
    zeros --> zeros_adjust["Adjust zeros (zeros -= 1)"]
    zeros_adjust --> zeros_pack["Pack zeros bits"]
    zeros_pack --> qzeros["qzeros tensor"]
    
    scales --> store_scales["Store scales directly"]
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:108-203](), [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:110-200]()

## Forward Pass and Matrix Multiplication

The core operation of quantized linear layers is the optimized matrix multiplication between input activations and quantized weights. Implementations typically provide both an optimized path using specialized kernels and a fallback path.

```mermaid
flowchart TD
    input["Input Tensor"] --> reshape["Reshape for BatchMM"]
    reshape --> check{"Optimized Kernel\nAvailable?"}
    
    check -- "Yes" --> hw_check{"Hardware Check\n(CUDA, Triton, etc.)"}
    hw_check -- "Supported" --> kernel["Call Optimized Kernel"]
    hw_check -- "Not Supported" --> fallback
    
    check -- "No" --> fallback["Fallback Implementation"]
    
    fallback --> unpack["Unpack bits"]
    unpack --> apply_scale["Apply scales & zeros"]
    apply_scale --> matmul["torch.matmul"]
    
    kernel --> result["Result Tensor"]
    matmul --> result
    
    result --> reshape_out["Reshape to Output Shape"]
    reshape_out --> bias_add["Add Bias (if present)"]
    bias_add --> output["Final Output"]
```

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:205-317](), [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:202-355](), [auto_gptq/nn_modules/qlinear/qlinear_triton.py:152-166]()

## CUDA Backend Implementation

The CUDA backend is the primary implementation in AutoGPTQ, providing optimized kernels for efficient quantized matrix multiplication on NVIDIA GPUs.

### CUDA Implementation Details

There are two CUDA implementations:

1. **CUDA (Standard)** - Used when `desc_act=True` and `group_size != -1`
2. **CUDA Old** - Used when `desc_act=False` or `group_size = -1`

Both implementations have similar structures but differ in their handling of grouped quantization.

```mermaid
flowchart TD
    subgraph "CUDA Implementation Selection"
        check{"desc_act and\ngroup_size != -1?"}
        check -- "Yes" --> cuda["QuantLinear CUDA\n(Standard implementation)"]
        check -- "No" --> cuda_old["QuantLinear CUDA Old\n(Alternative implementation)"]
    end
    
    subgraph "CUDA Kernel Selection"
        bits["bits (2,3,4,8)"] --> kernel_select
        input_size["Input batch size"] --> kernel_select{"Select appropriate\nCUDA kernel"}
        kernel_select --> vecquant2["vecquant2matmul"]
        kernel_select --> vecquant3["vecquant3matmul"]
        kernel_select --> vecquant4["vecquant4matmul"]
        kernel_select --> vecquant8["vecquant8matmul"]
    end
```

Both implementations handle:
- Different bit widths (2, 3, 4, 8)
- Different batch sizes (with threshold-based switching)
- Fallback paths when CUDA kernels aren't available

Sources: [auto_gptq/nn_modules/qlinear/qlinear_cuda.py:24-317](), [auto_gptq/nn_modules/qlinear/qlinear_cuda_old.py:23-356]()

## Triton Backend Implementation

The Triton backend leverages the Triton language for GPU programming, which enables dynamic compilation and optimization of kernels.

```mermaid
flowchart TD
    subgraph "Triton Implementation"
        init["Initialize QuantLinear"] --> import_check{"Import Triton\nkernels"}
        import_check -- "Success" --> normal["QuantLinear Triton"]
        import_check -- "Failure" --> error["Error Handler"]
        
        normal --> forward{"trainable?"}
        forward -- "Yes" --> qlf["QuantLinearFunction"]
        forward -- "No" --> qliof["QuantLinearInferenceOnlyFunction"]
    end
    
    subgraph "Triton Warmup"
        warmup["warmup() method"] --> find["Find unique KN values"]
        find --> tune["Autotune for different sizes"]
        tune --> cache["Cache kernels"]
    end
```

The Triton implementation includes a unique `warmup` method that pre-tunes the kernel for different batch sizes, improving performance for subsequent operations.

Sources: [auto_gptq/nn_modules/qlinear/qlinear_triton.py:43-216]()

## Alternative Backend Implementations

### Exllama and ExllamaV2

These backends provide highly optimized implementations specifically designed for 4-bit quantization. They are particularly effective for certain model architectures:

- Better performance for models with specific dimensions
- Specialized for 4-bit weights only
- Optimized memory access patterns for GPU

### Marlin

The Marlin backend is specialized for FP16xINT4 matrix multiplication:

- Implements the Marlin algorithm for quantized matrix multiplication
- Offers improved performance for 4-bit quantization
- Optimized for specific hardware configurations

### QiGen and HPU

- **QiGen**: An alternative quantization approach with its own optimization strategy
- **HPU**: Specialized for Habana Gaudi processors, enabling quantized inference on this AI accelerator hardware

## Backend Selection Recommendations

The choice of backend depends on several factors:

| Backend    | Bits Supported | Best Used When                                  | Limitations                         |
|------------|----------------|------------------------------------------------|-------------------------------------|
| CUDA       | 2, 3, 4, 8     | General use on NVIDIA GPUs                     | Requires CUDA-compatible GPU        |
| Triton     | 2, 4, 8        | When dynamic compilation benefits performance   | Feature dimensions must be divisible by 32 |
| Exllama    | 4              | For 4-bit inference of LLaMA-like models       | Only supports 4-bit quantization    |
| ExllamaV2  | 4              | Improved version of Exllama                    | Only supports 4-bit quantization    |
| Marlin     | 4              | For enhanced 4-bit performance                 | Only supports 4-bit quantization    |
| QiGen      | 4              | Alternative 4-bit optimization                 | Requires QiGen compilation          |
| HPU        | *              | When using Habana Gaudi hardware               | Requires Habana hardware            |

## Integration with the Larger System

Quantized linear layers integrate with the broader AutoGPTQ system through the `BaseGPTQForCausalLM` class, which replaces standard linear layers with quantized equivalents during the quantization process.

```mermaid
flowchart TD
    subgraph "System Integration"
        bgl["BaseGPTQForCausalLM"] --> |"quantize()"| find["Find linear layers"]
        find --> quant["Apply GPTQ algorithm"]
        quant --> replace["Replace with QuantLinear"]
        replace --> |"selects via"| dynamic["dynamically_import_QuantLinear"]
        dynamic --> ql["Appropriate QuantLinear implementation"]
    end
    
    subgraph "Runtime Usage"
        fw["forward() pass"] --> |"activations"| ql_fw["QuantLinear.forward()"]
        ql_fw --> |"output"| next["Next layer"]
    end
```

The integration process ensures that:
1. The right implementation is selected based on model and hardware characteristics
2. Performance is optimized for the specific configuration
3. Memory usage is minimized through bit-width reduction

Sources: [auto_gptq/utils/import_utils.py:59-112]()

## Conclusion

Quantized Linear Layers form the computational foundation of AutoGPTQ, enabling efficient inference of large language models through bit-width reduction and optimized matrix multiplication. The system's flexible architecture allows it to adapt to different hardware capabilities and quantization requirements, making it suitable for a wide range of deployment scenarios.

The variety of backend implementations ensures that AutoGPTQ can leverage hardware-specific optimizations while maintaining a consistent interface for the rest of the system.

---

