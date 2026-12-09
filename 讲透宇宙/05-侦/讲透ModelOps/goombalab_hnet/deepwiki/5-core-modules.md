<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 5 Core Modules · fetched 2026-11-28 -->

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/modules/__init__.py](hnet/modules/__init__.py)
- [hnet/modules/block.py](hnet/modules/block.py)

</details>



This page provides an overview of the modular building blocks that comprise H-Net's architecture. The core modules are located in the `hnet/modules/` directory and implement the fundamental components used throughout the H-Net system, including attention mechanisms, feed-forward networks, building blocks, and utility functions.

For detailed information about specific module types, see [Attention Mechanisms](#5.1), [Feed-Forward Networks](#5.2), [Building Blocks](#5.3), and [Utilities](#5.4). For the higher-level H-Net architecture that uses these modules, see [Architecture](#3).

## Module Organization

The H-Net modules are organized into a cohesive package structure that exports the essential building blocks used by the main H-Net model. The module exports are defined in the package's `__init__.py` file.

### Exported Components

| Component | Module | Purpose |
|-----------|--------|---------|
| `Block` | `block.py` | Fundamental building block combining mixer and MLP components |
| `CausalMHA` | `mha.py` | Causal multi-head attention implementation |
| `SwiGLU` | `mlp.py` | SwiGLU activation function for feed-forward networks |
| `get_seq_idx` | `utils.py` | Utility function for sequence indexing |

Sources: [hnet/modules/__init__.py:1-4]()

## Block Factory System

The core module architecture centers around a flexible block factory system that creates configurable processing units. The `create_block` function serves as the primary factory for instantiating different types of blocks based on architectural specifications.

### Block Architecture Types

```mermaid
graph TD
    create_block["create_block()"] --> arch_decision{"arch character"}
    
    arch_decision -->|"t"| CausalMHA_only["CausalMHA + Identity"]
    arch_decision -->|"T"| CausalMHA_full["CausalMHA + SwiGLU"]
    arch_decision -->|"m"| Mamba2_only["Mamba2Wrapper + Identity"]
    arch_decision -->|"M"| Mamba2_full["Mamba2Wrapper + SwiGLU"]
    
    CausalMHA_only --> Block_t["Block"]
    CausalMHA_full --> Block_T["Block"]
    Mamba2_only --> Block_m["Block"]
    Mamba2_full --> Block_M["Block"]
    
    Block_t --> RMSNorm["RMSNorm"]
    Block_T --> RMSNorm
    Block_m --> RMSNorm
    Block_M --> RMSNorm
```

Sources: [hnet/modules/block.py:35-83]()

### Component Selection Logic

The factory uses a character-based encoding system to determine component selection:

- **Mixer Selection**: `"t"/"T"` for transformer-style attention (`CausalMHA`), `"m"/"M"` for state space models (`Mamba2Wrapper`) [hnet/modules/block.py:50-57]().
- **MLP Selection**: Uppercase letters (`"T"`, `"M"`) include MLP components (`SwiGLU`), lowercase letters (`"t"`, `"m"`) use `nn.Identity` [hnet/modules/block.py:62-69]().
- **Normalization**: All blocks use `RMSNorm` from `flash_attn.ops.triton.layer_norm` with configurable `norm_epsilon` [hnet/modules/block.py:74-82]().

Sources: [hnet/modules/block.py:50-83]()

## Block Implementation

The `Block` class provides a standardized interface for combining mixer and MLP components with proper normalization and residual connections.

### Block Structure

```mermaid
graph LR
    input["hidden_states"] --> norm1["RMSNorm (norm1)"]
    norm1 --> mixer["mixer (CausalMHA/Mamba2Wrapper)"]
    mixer --> norm2["RMSNorm (norm2, optional)"]
    norm2 --> mlp["mlp (SwiGLU, optional)"]
    mlp --> output["Output Tensor"]
    
    input -.-> residual1["residual"]
    residual1 -.-> norm1
    mixer -.-> residual2["residual"]
    residual2 -.-> norm2
```

Sources: [hnet/modules/block.py:86-137]()

### Key Features

- **Pre-normalization**: Uses `RMSNorm` before mixer and MLP components via `prenorm=True` [hnet/modules/block.py:115-120]().
- **Residual Connections**: Supports optional residual connections in FP32 to maintain precision [hnet/modules/block.py:96-119]().
- **Conditional MLP**: The `self.mlp` and `self.norm2` layers are only instantiated if `mlp_cls` is not `nn.Identity` [hnet/modules/block.py:99-103]().
- **Inference Support**: Provides specialized `step()` method for autoregressive inference, managing KV caches and SSM states [hnet/modules/block.py:144-161]().

Sources: [hnet/modules/block.py:86-161]()

## State Space Model Integration

The `Mamba2Wrapper` class provides a unified interface for state space models that matches the attention mechanism interface used in H-Net.

### Mamba2Wrapper State Management

```mermaid
graph TB
    subgraph "Mamba2Wrapper.step()"
        inference_params["inference_params"]
        key_value_memory["key_value_memory_dict"]
    end
    
    subgraph "hnet/modules/block.py"
        conv_state["conv_state"]
        ssm_state["ssm_state"]
    end
    
    inference_params --> key_value_memory
    key_value_memory -->|"layer_idx"| conv_state
    key_value_memory -->|"layer_idx"| ssm_state
    
    conv_state -->|"super().step()"| update_conv["Update conv_state"]
    ssm_state -->|"super().step()"| update_ssm["Update ssm_state"]
    
    update_conv -->|"copy_"| key_value_memory
    update_ssm -->|"copy_"| key_value_memory
```

Sources: [hnet/modules/block.py:15-33]()

## Module Dependencies

The core modules have carefully managed dependencies to ensure efficient operation and maintain compatibility with high-performance kernels.

### Dependency Graph

```mermaid
graph TD
    subgraph "External"
        torch["torch.nn"]
        flash_attn["flash_attn.ops.triton.layer_norm"]
        mamba_ssm["mamba_ssm.modules.mamba2"]
    end
    
    subgraph "hnet/modules/"
        block_py["block.py"]
        mha_py["mha.py"]
        mlp_py["mlp.py"]
    end
    
    torch --> block_py
    flash_attn -->|"RMSNorm"| block_py
    mamba_ssm -->|"Mamba2"| block_py
    
    mha_py -->|"CausalMHA"| block_py
    mlp_py -->|"SwiGLU"| block_py
    
    block_py -->|"Block"| hnet_models["hnet/models/"]
```

Sources: [hnet/modules/block.py:1-13]()

## Module Integration Pattern

The core modules follow a consistent integration pattern that enables flexible composition while maintaining performance.

### Factory Pattern Implementation

The `create_block` function demonstrates the factory pattern used throughout H-Net's module system:

1. **Configuration-driven instantiation**: Components are created based on string-encoded architecture specifications (`t`, `T`, `m`, `M`) [hnet/modules/block.py:50-71]().
2. **Partial application**: Uses `functools.partial` to pre-configure components with common `factory_kwargs` (device, dtype) [hnet/modules/block.py:47-74]().
3. **Unified interfaces**: Both `CausalMHA` and `Mamba2Wrapper` expose `step()` and `forward()` methods with compatible signatures [hnet/modules/block.py:20-32]().
4. **Cache Management**: The `Block` class delegates inference cache allocation to the underlying mixer via `allocate_inference_cache` [hnet/modules/block.py:139-142]().

Sources: [hnet/modules/block.py:35-161]()

This modular design enables H-Net to support different architectural configurations (e.g., hybrid Transformer-SSM models) while maintaining code reusability and ensuring consistent behavior across component types.

---

