<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 1 Introduction to Mamba · fetched 2026-11-19 -->

# Introduction to Mamba

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mamba_ssm/__init__.py](mamba_ssm/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Mamba state-space model architecture, its key features, architectural components, and relationship to traditional Transformer models. It introduces the conceptual foundations and maps them to the concrete implementation in the `mamba_ssm` Python package.

For detailed installation instructions and dependency management, see [Installation & Setup](#1.1). For information about the internal project organization, see [Project Structure](#1.2). For details on model architecture, see [Core Model Architecture](#2).

**Sources:** [README.md:1-25](), [mamba_ssm/__init__.py:1-8]()

---

## What is Mamba?

Mamba is a state-space model (SSM) architecture designed for efficient sequence modeling with **linear-time complexity** in sequence length. Unlike Transformer models which have quadratic attention complexity, Mamba achieves strong performance on information-dense tasks like language modeling while maintaining subquadratic computational cost.

The architecture has evolved through three primary research iterations:

1.  **Mamba: Linear-Time Sequence Modeling with Selective State Spaces** (Gu & Dao, 2023) - Introduces the original selective SSM mechanism [README.md:4-6]().
2.  **Transformers are SSMs: Generalized Models and Efficient Algorithms Through Structured State Space Duality** (Dao & Gu, 2024) - Introduces Mamba-2 with the SSD (State Space Dual) formulation [README.md:9-12]().
3.  **Mamba-3: Improved Sequence Modeling using State Space Principles** (Lahoti et al., 2025) - Introduces an inference-first architecture with improved scaling and RoPE integration [README.md:14-18]().

The key innovation is the **selective mechanism** that allows the SSM to dynamically adjust its recurrence based on input content, enabling it to filter information and focus on relevant context similarly to attention mechanisms, but with linear complexity.

**Sources:** [README.md:1-18]()

---

## Architecture Overview

The Mamba architecture consists of three primary abstraction levels:

```mermaid
graph TB
    subgraph "High-Level Models"
        LM["MambaLMHeadModel<br/>(Complete Language Model)"]
    end
    
    subgraph "Building Blocks"
        M1["Mamba Block<br/>(Original SSM)"]
        M2["Mamba2 Block<br/>(SSD-based)"]
        M3["Mamba3 Block<br/>(Inference-first)"]
    end
    
    subgraph "Core Operations"
        SCAN["selective_scan_fn<br/>(Selective Scan Primitive)"]
        INNER["mamba_inner_fn<br/>(Fused Block Operation)"]
        SSD["mamba_chunk_scan_combined<br/>(SSD Operation)"]
    end
    
    LM -->|"uses"| M1
    LM -->|"or uses"| M2
    LM -->|"or uses"| M3
    M1 -->|"calls"| SCAN
    M1 -->|"or calls"| INNER
    M2 -->|"calls"| SSD
    M3 -->|"calls"| SSD
    
    style LM stroke-dasharray: 5 5
    style M1 stroke-dasharray: 5 5
    style M2 stroke-dasharray: 5 5
    style M3 stroke-dasharray: 5 5
```

**Abstraction Levels:**

1.  **Complete Models**: `MambaLMHeadModel` [mamba_ssm/models/mixer_seq_simple.py:1-20]() provides full language models with embedding layers, stacked Mamba blocks, and language modeling heads for text generation tasks.
2.  **Building Blocks**: `Mamba` [mamba_ssm/modules/mamba_simple.py:1-20](), `Mamba2` [mamba_ssm/modules/mamba2.py:1-20](), and `Mamba3` [mamba_ssm/modules/mamba3.py:1-20]() classes implement individual SSM blocks that can be composed into custom architectures.
3.  **Core Operations**: `selective_scan_fn` and `mamba_inner_fn` [mamba_ssm/ops/selective_scan_interface.py:1-10]() expose the fundamental SSM computations for users building custom operations.

**Sources:** [README.md:47-109](), [mamba_ssm/__init__.py:3-7]()

---

## Public API Surface

The `mamba_ssm` package exposes its functionality through a clean public API defined in `mamba_ssm/__init__.py`. The following diagram maps user-facing concepts to specific code entities:

```mermaid
graph LR
    subgraph "Public Exports"
        direction TB
        
        MODELS["Model Classes"]
        OPS["Core Operations"]
        VERSION["Package Version"]
        
        MODELS --> LM["MambaLMHeadModel"]
        MODELS --> M1["Mamba"]
        MODELS --> M2["Mamba2"]
        MODELS --> M3["Mamba3"]
        
        OPS --> SCAN["selective_scan_fn"]
        OPS --> INNER["mamba_inner_fn"]
        
        VERSION --> VER["__version__ = '2.3.1'"]
    end
    
    subgraph "Source Modules"
        direction TB
        
        LM_SRC["models/mixer_seq_simple.py"]
        M1_SRC["modules/mamba_simple.py"]
        M2_SRC["modules/mamba2.py"]
        M3_SRC["modules/mamba3.py"]
        OPS_SRC["ops/selective_scan_interface.py"]
    end
    
    LM -.imported_from.-> LM_SRC
    M1 -.imported_from.-> M1_SRC
    M2 -.imported_from.-> M2_SRC
    M3 -.imported_from.-> M3_SRC
    SCAN -.imported_from.-> OPS_SRC
    INNER -.imported_from.-> OPS_SRC
```

### API Components

| Component | Type | Source File | Purpose |
| :--- | :--- | :--- | :--- |
| `MambaLMHeadModel` | Class | `models/mixer_seq_simple.py` | Complete language model with generation capabilities |
| `Mamba` | Class | `modules/mamba_simple.py` | Original Mamba SSM block |
| `Mamba2` | Class | `modules/mamba2.py` | Mamba-2 block with SSD formulation |
| `Mamba3` | Class | `modules/mamba3.py` | Mamba-3 inference-first architecture |
| `selective_scan_fn` | Function | `ops/selective_scan_interface.py` | Core selective scan operation (Algorithm 2 from paper) |
| `mamba_inner_fn` | Function | `ops/selective_scan_interface.py` | Fused operation combining convolution, projection, and scan |

**Sources:** [mamba_ssm/__init__.py:1-8]()

---

## Key Features

### Linear-Time Complexity
Mamba processes sequences in **O(N)** time with respect to sequence length N, compared to the **O(N²)** complexity of self-attention in Transformers. This is achieved through the recurrent formulation of state-space models.

### Selective Mechanism
The selective mechanism allows the model to:
*   **Filter irrelevant information** by adjusting the state transition dynamics based on input content.
*   **Focus on relevant context** without explicit attention patterns.
*   **Control information flow** through input-dependent parameters (delta, B, C matrices).

### Hardware-Aware Implementation
The implementation prioritizes GPU efficiency through:
*   **CUDA kernels** for core operations.
*   **Triton kernels** for flexible, auto-tuned GPU code.
*   **TileLang kernels** for high-performance training backends (Mamba3).
*   **Kernel fusion** to minimize memory bandwidth usage.

### Pretrained Models
The repository provides pretrained models on Hugging Face spanning 130M to 2.8B parameters, trained on 300B tokens from the Pile dataset.

| Parameters | Layers | Model Dimension | Models Available |
| :--- | :--- | :--- | :--- |
| 130M | 24 | 768 | mamba-130m, mamba2-130m |
| 370M | 48 | 1024 | mamba-370m, mamba2-370m |
| 790M | 48 | 1536 | mamba-790m, mamba2-780m |
| 1.4B | 48 | 2048 | mamba-1.4b, mamba2-1.3b |
| 2.8B | 64 | 2560 | mamba-2.8b, mamba2-2.7b |

**Sources:** [README.md:112-133](), [README.md:22-25]()

---

## Evolution of Mamba

### Mamba (Original)
**Implementation:** `Mamba` class in [mamba_ssm/modules/mamba_simple.py:1-20]()
Key characteristics: Original selective SSM, uses `selective_scan_fn`, typically uses a state dimension (`d_state`) of 16.

### Mamba2 (SSD)
**Implementation:** `Mamba2` class in [mamba_ssm/modules/mamba2.py:1-20]()
Key characteristics: Based on State Space Duality (SSD), uses larger state dimensions (64-128), and introduces chunk-based processing for improved training efficiency.

### Mamba3 (Inference-First)
**Implementation:** `Mamba3` class in [mamba_ssm/modules/mamba3.py:1-20]()
Key characteristics: Optimized for inference, supports SISO (Single-Input Single-Output) and MIMO (Multi-Input Multi-Output) modes, and integrates RoPE (Rotary Position Embeddings) via angle states.

**Sources:** [README.md:47-100](), [mamba_ssm/__init__.py:4-6]()

---

## Next Steps

For hands-on usage:
*   **Installation**: See [Installation & Setup](#1.1) for detailed installation instructions.
*   **Project Organization**: See [Project Structure](#1.2) to understand the codebase layout.
*   **Model Details**: See [Core Model Architecture](#2) for architectural details.
*   **Operations**: See [Selective State Space Operations](#3) for computational primitives.
*   **Performance**: See [GPU Acceleration](#4) for optimization details.
*   **Generation**: See [Text Generation](#5) for inference and sampling.

**Sources:** [README.md:1-244]()

---

