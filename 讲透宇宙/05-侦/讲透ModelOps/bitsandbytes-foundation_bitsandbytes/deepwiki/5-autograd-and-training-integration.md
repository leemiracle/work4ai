<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 5 Autograd and Training Integration · fetched 2026-11-28 -->

# Autograd and Training Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/autograd/_functions.py](bitsandbytes/autograd/_functions.py)

</details>



## Purpose and Scope

This parent page provides a high-level overview of how bitsandbytes integrates with PyTorch's autograd system to support training quantized models. It links to detailed child pages covering specific autograd functions [Autograd Functions](#5.1) and training workflows/FSDP support [Training Workflows and FSDP Support](#5.2).

For details on the underlying quantized modules, see [Neural Network Modules](#4). For optimizer updates, see [Optimizers](#6).

---

## Autograd Integration Architecture

Bitsandbytes bridges high-level quantized PyTorch modules (`Linear4bit`, `Linear8bitLt`) and low-level C++/CUDA operations via custom PyTorch autograd functions. These functions manage quantization metadata, dispatch to specialized hardware kernels, and implement custom backward passes for memory-efficient gradient computation.

**Autograd System Code Entities**

```mermaid
graph TB
    subgraph "User Code Space"
        User["Model Forward/Backward<br/>model.forward() / loss.backward()"]
    end

    subgraph "Module Layer (bitsandbytes.nn)"
        Linear8bitLt["Linear8bitLt<br/>[bitsandbytes/nn/modules.py:1027-1047]"]
        Linear4bit["Linear4bit<br/>[bitsandbytes/nn/modules.py:527-555]"]
    end

    subgraph "Autograd Function Layer (bitsandbytes.autograd._functions)"
        MatMul8bitLt["MatMul8bitLt<br/>[bitsandbytes/autograd/_functions.py:101-206]"]
        MatMul8bitFp["MatMul8bitFp<br/>[bitsandbytes/autograd/_functions.py:245-291]"]
        MatMul4Bit["MatMul4Bit<br/>[bitsandbytes/autograd/_functions.py:298-348]"]
        MatmulLtState["MatmulLtState<br/>[bitsandbytes/autograd/_functions.py:57-93]"]
        GlobalOutlierPooler["GlobalOutlierPooler<br/>[bitsandbytes/autograd/_functions.py:25-52]"]
    end

    subgraph "Functional Core (bitsandbytes.functional)"
        FunctionalOps["F.int8_double_quant<br/>F.int8_vectorwise_quant<br/>F.dequantize_4bit"]
    end

    User --> Linear8bitLt
    User --> Linear4bit
    Linear8bitLt --> MatMul8bitLt
    Linear4bit --> MatMul4Bit
    MatMul8bitLt --> MatmulLtState
    MatMul8bitLt --> GlobalOutlierPooler
    MatMul8bitLt --> FunctionalOps
    MatMul4Bit --> FunctionalOps
```

Sources: [bitsandbytes/autograd/_functions.py:25-206](), [bitsandbytes/nn/modules.py:527-555](), [bitsandbytes/nn/modules.py:1027-1047]()

---

## 5.1 Autograd Functions

Bitsandbytes implements specialized `torch.autograd.Function` subclasses that handle the forward and backward mechanics for 8-bit and 4-bit matrix multiplications. These include `MatMul8bitLt` for full `LLM.int8()` training and inference, `MatMul8bitFp` for simplified CPU/XPU training paths, and `MatMul4Bit` for QLoRA scenarios where base weights remain frozen.

For a comprehensive technical breakdown of these classes, their forward quantization passes, and custom backward gradient calculations, see [Autograd Functions](#5.1).

Sources: [bitsandbytes/autograd/_functions.py:101-348]()

---

## 5.2 Training Workflows and FSDP Support

Training quantized models at scale introduces challenges such as state loss under Fully Sharded Data Parallel (FSDP) sharding/unsharding, gradient accumulation consistency, and device-specific execution paths. Bitsandbytes incorporates state recovery utilities like `fix_4bit_weight_quant_state_from_module()` to restore lost quantization metadata during distributed training.

For detailed documentation on training patterns, FSDP+QLoRA integration, and state recovery mechanisms, see [Training Workflows and FSDP Support](#5.2).

Sources: [bitsandbytes/nn/modules.py:405-419]()

---

