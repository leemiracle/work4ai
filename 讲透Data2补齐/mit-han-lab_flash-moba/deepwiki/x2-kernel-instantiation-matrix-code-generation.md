<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · extra page Kernel Instantiation Matrix & Code Generation · fetched 2026-11-22 -->

# Kernel Instantiation Matrix & Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)
- [csrc/flash_moba/src/flash_moba_bwd_hdim256_bf16_causal_sm80.cu](csrc/flash_moba/src/flash_moba_bwd_hdim256_bf16_causal_sm80.cu)
- [csrc/flash_moba/src/flash_moba_bwd_hdim32_fp16_sm80.cu](csrc/flash_moba/src/flash_moba_bwd_hdim32_fp16_sm80.cu)
- [csrc/flash_moba/src/flash_moba_fwd_hdim256_bf16_causal_sm80.cu](csrc/flash_moba/src/flash_moba_fwd_hdim256_bf16_causal_sm80.cu)
- [csrc/flash_moba/src/flash_moba_fwd_hdim32_fp16_sm80.cu](csrc/flash_moba/src/flash_moba_fwd_hdim32_fp16_sm80.cu)
- [csrc/flash_moba/src/flash_moba_static_switch.h](csrc/flash_moba/src/flash_moba_static_switch.h)
- [csrc/flash_moba/src/generate_kernels.py](csrc/flash_moba/src/generate_kernels.py)

</details>



This page describes the automated kernel generation system and the runtime dispatch mechanism used in FlashMoBA. To optimize compilation times and manage the complexity of CUDA template instantiations, FlashMoBA employs a code generation script that produces specific `.cu` files for different kernel configurations. At runtime, a specialized set of C++ macros selects the appropriate pre-compiled kernel based on input tensor properties.

## Kernel Generation Logic

FlashMoBA uses `generate_kernels.py` to produce a matrix of 96 CUDA source files (48 forward and 48 backward). This approach avoids the massive compilation overhead of including all template permutations in a single translation unit and allows for parallel compilation of the kernel matrix.

### The Instantiation Matrix
The generation script iterates through a product of architectural and algorithmic parameters to cover all supported use cases [csrc/flash_moba/src/generate_kernels.py:68-70]():

| Parameter | Supported Values |
| :--- | :--- |
| **Direction** | `fwd` (Forward), `bwd` (Backward) |
| **Head Dimension** | 32, 64, 96, 128, 192, 256 |
| **Data Type** | `fp16` (`cutlass::half_t`), `bf16` (`cutlass::bfloat16_t`) |
| **Causal Mask** | `true`, `false` |
| **GPU Arch** | `sm80` (Ampere and later) |

### Generation Workflow
The `Kernel` dataclass in `generate_kernels.py` defines the mapping between these parameters and the generated C++ code.

1.  **Template Filling**: The script uses `get_fwd_template` and `get_bwd_template` to create the boilerplate code that includes the necessary launch headers (`flash_fwd_launch_template.h` or `flash_bwd_launch_template.h`) [csrc/flash_moba/src/generate_kernels.py:17-40]().
2.  **Specialization**: It generates a template specialization for `run_moba_fwd_` or `run_moba_bwd_` with specific types and constants [csrc/flash_moba/src/generate_kernels.py:22-25]().
3.  **File Output**: Files are named using a standard convention, e.g., `flash_fwd_hdim128_bf16_causal_sm80.cu` [csrc/flash_moba/src/generate_kernels.py:64-65]().

**Sources:**
*   [csrc/flash_moba/src/generate_kernels.py:7-14]() (Definition of dimensions and types)
*   [csrc/flash_moba/src/generate_kernels.py:42-61]() (Kernel dataclass and template logic)
*   [csrc/flash_moba/src/flash_moba_fwd_hdim256_bf16_causal_sm80.cu:1-15]() (Example of generated output)

## Runtime Dispatch Mechanism

When a user calls the FlashMoBA API from Python, the C++ backend must bridge the gap between dynamic runtime values (like the `head_dim` of a tensor) and the static template parameters of the CUDA kernels.

### Static Switch Macros
The file `flash_moba_static_switch.h` defines a series of "switches" that use `if-else` chains to convert runtime variables into `constexpr` values. This allows the compiler to resolve template arguments at the point of call.

*   **`HEADDIM_SWITCH(HEADDIM, ...)`**: Maps the runtime head dimension to the nearest supported static constant (32, 64, 96, 128, 192, 256) [csrc/flash_moba/src/flash_moba_static_switch.h:92-113]().
*   **`FP16_SWITCH(COND, ...)`**: Selects between `cutlass::half_t` and `cutlass::bfloat16_t` based on the tensor's dtype [csrc/flash_moba/src/flash_moba_static_switch.h:81-90]().
*   **`BOOL_SWITCH(COND, CONST_NAME, ...)`**: A generic macro that creates a `constexpr static bool` from a runtime boolean [csrc/flash_moba/src/flash_moba_static_switch.h:20-29]().
*   **Feature Switches**: Macros like `DROPOUT_SWITCH`, `ALIBI_SWITCH`, and `SOFTCAP_SWITCH` can be globally disabled via preprocessor flags (e.g., `FLASHMOBA_DISABLE_DROPOUT`) to reduce binary size [csrc/flash_moba/src/flash_moba_static_switch.h:31-79]().

### API Selection Logic
The entry points in `flash_moba_api.cpp` (such as `moba_fwd`) use these macros in a nested fashion to find the correct kernel instantiation.

#### Forward Dispatch Flow
Title: Forward Kernel Dispatch Path
```mermaid
graph TD
    A["moba_fwd(q, k, v, ...)"] --> B["set_params_moba_fprop(...)"]
    B --> C["FP16_SWITCH(q.dtype())"]
    C --> D["HEADDIM_SWITCH(d)"]
    D --> E["BOOL_SWITCH(is_causal)"]
    E --> F["run_moba_fwd_<elem_type, kHeadDim, kIsCausal>(params, stream)"]
    F --> G["Specialized Kernel in .cu file"]
```

**Sources:**
*   [csrc/flash_moba/src/flash_moba_static_switch.h:20-113]() (Implementation of all switch macros)
*   [csrc/flash_moba/flash_moba_api.cpp:28-62]() (Parameter setup in `set_params_moba_fprop`)

## Data Flow: From Python to GPU

The following diagram illustrates how a Python call is translated through the dispatch layer into a specific generated kernel execution.

Title: FlashMoBA Code Entity Mapping
```mermaid
graph LR
    subgraph "Python Space"
        P1["flash_moba_attn_varlen_func"]
    end

    subgraph "C++ Dispatch Layer (flash_moba_api.cpp)"
        D1["moba_fwd"]
        D2["HEADDIM_SWITCH"]
        D3["FP16_SWITCH"]
    end

    subgraph "Generated Kernel Space (.cu files)"
        K1["flash_fwd_hdim128_fp16_sm80.cu"]
        K2["flash_fwd_hdim128_bf16_sm80.cu"]
        K3["run_moba_fwd_"]
    end

    P1 -- "calls via pybind11" --> D1
    D1 -- "uses" --> D2
    D1 -- "uses" --> D3
    D2 -- "instantiates" --> K3
    D3 -- "instantiates" --> K3
    K3 -- "implemented in" --> K1
    K3 -- "implemented in" --> K2
```

### Parameter Structs
The dispatch system populates specific parameter structs defined in `flash.h`:
*   **`Flash_moba_fwd_params`**: Contains pointers to Q, K, V tensors, MoBA sparse pattern indices (`indices_ptr`), block dimensions (`m_lg_block_dim`), and scaling factors [csrc/flash_moba/flash_moba_api.cpp:28-62]().
*   **`Flash_moba_bwd_params`**: Extends the forward parameters with gradient pointers (dQ, dK, dV) and auxiliary buffers like the Softmax LSE [csrc/flash_moba/flash_moba_api.cpp:174-180]().

**Sources:**
*   [csrc/flash_moba/flash_moba_api.cpp:65-115]() (Populating `Flash_moba_fwd_params` pointers and strides)
*   [csrc/flash_moba/flash_moba_api.cpp:139-155]() (Scaling and dropout parameter calculation)
*   [csrc/flash_moba/src/flash_moba_fwd_hdim32_fp16_sm80.cu:10-13]() (Instantiation of the specialized forward runner)

---

