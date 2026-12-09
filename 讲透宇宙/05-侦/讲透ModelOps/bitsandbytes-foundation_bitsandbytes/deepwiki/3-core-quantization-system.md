<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 3 Core Quantization System · fetched 2026-11-28 -->

# Core Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [tests/test_functional.py](tests/test_functional.py)

</details>



## Purpose and Scope

The Core Quantization System provides the functional foundation of bitsandbytes, exposing low-level quantization primitives, state containers, specialized matrix multiplication routines, and optimizer update functions. This system bridges full-precision PyTorch tensors and memory-efficient quantized representations across supported compute backends.

Since this is a parent page, it provides a high-level architectural overview. Detailed explanations of specific operations, state management, matrix math, and optimizer routines are covered in the child pages below:
- **Quantization and Dequantization Operations** ([Quantization and Dequantization Operations](#3.1)): Primary quantization/dequantization functions including blockwise, 4-bit (NF4/FP4), and 8-bit variants.
- **QuantState and State Management** ([QuantState and State Management](#3.2)): Encapsulation of quantization metadata, device placement, and serialization/deserialization.
- **Matrix Operations with Quantized Data** ([Matrix Operations with Quantized Data](#3.3)): Specialized matrix multiplication functions including `gemv_4bit`, `igemm`, and sparse routines.
- **Optimizer Update Functions** ([Optimizer Update Functions](#3.4)): Low-level optimizer update routines for 32-bit and 8-bit optimizer states.

```mermaid
graph TB
    subgraph "Core Quantization System"
        A["Input Tensors"] --> B["Quantization & Dequantization Operations (3.1)"]
        B --> C["QuantState & State Management (3.2)"]
        C --> D["Matrix Operations (3.3)"]
        C --> E["Optimizer Update Functions (3.4)"]
    end
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```
**Core Quantization System Overview**

Sources: [bitsandbytes/functional.py:1-20]()

## 3.1 Quantization and Dequantization Operations

The quantization core implements algorithms for converting high-precision floating-point tensors (`torch.float32`, `torch.float16`, `torch.bfloat16`) into compact quantized representations (`torch.int8`, `torch.uint8`, or packed 4-bit formats). Key schemes include blockwise quantization, 4-bit NormalFloat (`nf4`), and 4-bit Float (`fp4`), alongside custom dynamic and linear quantization maps.

These operations utilize specialized lookup tables and scaling factors computed per block to minimize quantization error. For comprehensive documentation on blockwise routines, 4-bit variants, and dequantization pathways, see [Quantization and Dequantization Operations](#3.1).

Sources: [bitsandbytes/functional.py:150-185](), [tests/test_functional.py:130-170]()

## 3.2 QuantState and State Management

Quantization metadata—such as absolute maximum values (`absmax`), block sizes, quantization maps, and nested quantization states—is managed via the `QuantState` class. `QuantState` serves as the container that travels alongside quantized tensors to enable accurate dequantization and matmul operations.

The state management system supports recursive nesting (double quantization) to compress statistics further, as well as serialization to dictionaries and device transfer routines. For details on `QuantState` attributes, device placement, and serialization helpers, see [QuantState and State Management](#3.2).

Sources: [bitsandbytes/functional.py:460-550]()

## 3.3 Matrix Operations with Quantized Data

To accelerate neural network inference and training without full dequantization, bitsandbytes provides specialized low-level matrix multiplication primitives. These include 4-bit matrix-vector products (`gemv_4bit`), integer matrix multiplication (`igemm`), and dequantization-integrated matmul operations.

These functions interact directly with native compute kernels or through dispatch mechanisms to execute high-performance linear algebra on compressed data. For detailed documentation on 4-bit and 8-bit matmul functions, see [Matrix Operations with Quantized Data](#3.3).

Sources: [bitsandbytes/functional.py:1619-1673]()

## 3.4 Optimizer Update Functions

Memory-efficient training in bitsandbytes relies on low-level C++/CUDA kernels that perform optimizer updates directly on 8-bit quantized optimizer states (such as Adam, Lion, and RMSprop) combined with 32-bit master weights or gradients. 

These routines minimize memory overhead by storing optimizer states in 8-bit format while maintaining numerical stability through blockwise quantization and paged memory allocation. For details on the low-level update routines and paged optimizer primitives, see [Optimizer Update Functions](#3.4).

Sources: [bitsandbytes/functional.py:25-47]()

---

