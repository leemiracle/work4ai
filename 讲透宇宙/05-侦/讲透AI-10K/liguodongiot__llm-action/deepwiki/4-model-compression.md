<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 4 Model Compression · fetched 2026-11-19 -->

# Model Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)

</details>



## Purpose and Scope

Model compression is a critical component in the LLM deployment lifecycle, focused on reducing model size and improving inference efficiency without significant degradation in model quality. This page provides an overview of model compression techniques applicable to large language models (LLMs), their implementations, and integration with inference systems.

For specific quantization implementation details, see [Quantization Techniques](#4.1).
For details on sparsity and teacher-student frameworks, see [Pruning and Distillation](#4.2).

Sources: [README.md:31-35]()

## Overview of Model Compression Techniques

Model compression primarily aims to make large language models more deployable in resource-constrained environments by reducing their memory footprint and computational requirements. The repository categorizes these into several core methodologies:

1.  **Quantization**: Reducing the precision of model weights and/or activations (e.g., to INT8, INT4, or FP8).
2.  **Pruning**: Removing unnecessary connections or neurons from the model to create sparsity.
3.  **Knowledge Distillation**: Training a smaller "student" model to mimic the behavior of a larger "teacher" model.
4.  **Low-Rank Decomposition**: Approximating weight matrices with lower-rank representations to save space.

### Compression Landscape

```mermaid
graph TB
    subgraph "Model Compression Techniques"
        Compression["Model Compression"]
        Quantization["LLM Quantization"]
        Pruning["LLM Pruning"]
        KD["Knowledge Distillation"]
        LRD["Low-Rank Decomposition"]
        
        Compression --> Quantization
        Compression --> Pruning
        Compression --> KD
        Compression --> LRD
    end
    
    subgraph "Quantization Categories"
        Quantization --> PTQ["Post-Training Quantization (PTQ)"]
        Quantization --> QAT["Quantization-Aware Training (QAT)"]
        PTQ --> GPTQ["GPTQ"]
        PTQ --> AWQ["AWQ"]
    end
    
    subgraph "Pruning & Sparsity"
        Pruning --> Structured["Structured Pruning"]
        Pruning --> Unstructured["Unstructured Pruning"]
        Structured --> LLMPruner["LLM-Pruner"]
        Unstructured --> SparseGPT["SparseGPT"]
    end
    
    subgraph "Knowledge Distillation"
        KD --> GKD["GKD"]
        KD --> MINILLM["MINILLM"]
        KD --> SCOTT["SCOTT"]
    end
```

Sources: [README.md:31-35](), [README.md:273-326]()

## Compression in the LLM Lifecycle

Model compression bridges the gap between training and production inference. It is often performed after a model has been fine-tuned but before it is loaded into an inference engine like `vLLM` or `MindIE`.

```mermaid
flowchart LR
    subgraph "Training Space"
        SFT["Supervised Fine-Tuning"]
        PEFT["PEFT (LoRA/QLoRA)"]
    end

    subgraph "Compression Space"
        direction TB
        Quant["MsModelSlim / bitsandbytes"]
        Prune["Wanda / SparseGPT"]
        Distill["MINILLM"]
    end

    subgraph "Inference Space"
        vLLM["vLLM Engine"]
        MindIE["MindIE-LLM"]
        TRT["TensorRT-LLM"]
    end

    SFT --> Quant
    PEFT --> Quant
    Quant --> vLLM
    Quant --> MindIE
    Prune --> TRT
    Distill --> vLLM
```

Sources: [README.md:19-35](), [llm-localization/ascend/firefly-ascend.md:21-28]()

## Quantization

Quantization reduces the bit-width of model parameters. The repository provides extensive support for both NVIDIA and Huawei Ascend platforms.

### Quantization Formats and Tools
- **PTQ (Post-Training Quantization)**: Methods like GPTQ and AWQ are used to quantize weights after training.
- **QAT (Quantization-Aware Training)**: Techniques like QLoRA integrate quantization into the fine-tuning process.
- **Tools**: Includes `bitsandbytes` for 4-bit/8-bit loading and `MsModelSlim` for Ascend-based quantization.

### Ascend Implementation Examples
On Huawei Ascend hardware, quantization is often handled via `MsModelSlim`. For example, the repository includes configurations for different bit-widths:

**Qwen1.5-72B W8A16 Configuration:**
```python
quant_config = QuantConfig(
    w_bit=8,                        # Weight bits
    a_bit=16,                       # Activation bits
    disable_names=disable_names,    
    dev_type='cpu',
    pr=1.0,                         
    w_sym=True,                     # Symmetric weight quantization
    mm_tensor=False                 
)
```
[llm-localization/ascend/msmodelslim/llm_quant/qwen1.5-72b-w8a16.py:29-37]()

**Baichuan2 W8A8 (Weight and Activation) Configuration:**
```python
anti_config = AntiOutlierConfig(
    w_bit=8, 
    a_bit=8, 
    anti_method="m2",
    dev_type="npu", 
    dev_id=0
)
```
[llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py:84-91]()

Sources: [README.md:221-235](), [llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py:84-115]()

## Pruning and Sparsity

Pruning identifies and removes redundant parameters. This is categorized into:
- **Structured Pruning**: Removes entire components like attention heads or layers (e.g., `LLM-Pruner`, `LLM-Shearing`).
- **Unstructured Pruning**: Removes individual weights based on magnitude or importance (e.g., `SparseGPT`, `Wanda`).

For details, see [Pruning and Distillation](#4.2).

Sources: [README.md:273-288]()

## Knowledge Distillation

Knowledge distillation transfers the "dark knowledge" of a large teacher model to a student model. This repository covers:
- **Standard KD**: General knowledge transfer (e.g., `MINILLM`, `GKD`).
- **Reasoning Distillation**: Transferring Chain-of-Thought (CoT) abilities (e.g., `SCOTT`, `Fine-tune-CoT`).

For details, see [Pruning and Distillation](#4.2).

Sources: [README.md:292-318]()

## Hardware-Specific Adaptation

Compression strategies vary significantly by hardware target:

| Platform | Key Tools | Preferred Techniques |
| :--- | :--- | :--- |
| **NVIDIA GPU** | `bitsandbytes`, `AutoFP8` | FP8, INT4 (GPTQ/AWQ) |
| **Huawei Ascend** | `MsModelSlim`, `MindIE` | W8A8, W8A16 |

Sources: [README.md:44-47](), [llm-localization/ascend/firefly-ascend.md:7-18]()

---

