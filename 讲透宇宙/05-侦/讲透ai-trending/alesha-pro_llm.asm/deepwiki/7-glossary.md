<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 7 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/os_constants.inc](02-baremetal-os/os_constants.inc)
- [03-minigpt-train/train_constants.inc](03-minigpt-train/train_constants.inc)
- [README.md](README.md)
- [shared/constants.inc](shared/constants.inc)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for codebase-specific terms, architectural primitives, data structures, build flags, and protocol identifiers used across the three phases of `llm.asm`. Every term is mapped directly to its underlying x86-64 NASM implementation files, header constants, and data structures.

---

## 1. Model Formats & Build Flags

### `.asmbin` (v1 / v2)
The custom, zero-dependency model weight container format designed for `llm.asm`. It consists of a 128-byte header (`[shared/constants.inc:41-71]()`), followed by tokenizer metadata tables (`[shared/constants.inc:72-85]`), embedding weights, per-layer transformer weight blocks, and final normalization parameters. Version 2 (`ASMBIN_VERSION_V2`) introduces FP16 block scales (`HDR_FLAG_FP16_SCALES`) to reduce model footprint while maintaining high inference accuracy.
* **Sources:** `[shared/constants.inc:41-71]()`

### `FAST_Q8`
A conditional assembly toggle (`FAST_Q8=1` by default, or `0` for exact FP32 activations) that switches the quantization engine between standard row-split FP32 unpacking and optimized INT8xINT8 AVX2 dot-product instructions (`vpmaddubsw`, `vpmaddwd`) combined with F16C block scale hardware conversion (`vcvtph2ps`).
* **Sources:** `[README.md:12-32]()`

### `Q8_0`
An 8-bit integer quantization scheme where weight tensors are partitioned into blocks (typically 32 or 64 elements). Each block stores a scaling factor (FP32 in v1, FP16 in v2) alongside signed 8-bit quantized integers (`int8_t`), drastically reducing memory bandwidth requirements during matrix-vector multiplications (`GEMV`).
* **Sources:** `[README.md:18-32]()`

```mermaid
graph TD
    sub5["NL Space: .asmbin Container"] -->|Mapped To| code5["shared/constants.inc"]
    code5 -->|Defines| h5["HDR_MAGIC (0x4C4D5341)"]
    code5 -->|Defines| f5["HDR_FLAGS (FP16_SCALES)"]
    code5 -->|Defines| off5["HDR_OFF_LAYERS & HDR_LAYER_STRIDE"]
    
    sub6["NL Space: Runtime Context"] -->|Mapped To| code6["g_ctx Struct (.bss)"]
    code6 -->|Pointers| ptr6["CTX_MMAP_BASE, CTX_EMB_PTR, CTX_LAYERS_PTR"]
    code6 -->|Scratch| scr6["CTX_BUF_Q, CTX_BUF_K, CTX_BUF_V_CACHE"]
    
    style sub5 stroke:#000,stroke-width:2px
    style code5 stroke:#000,stroke-width:2px
    style sub6 stroke:#000,stroke-width:2px
    style code6 stroke:#000,stroke-width:2px
```

* **Sources:** `[shared/constants.inc:41-157]()`

---

## 2. Transformer Architecture Primitives

### `GQA` (Grouped-Query Attention)
An attention mechanism optimization where multiple query (`Q`) heads share a smaller number of key (`K`) and value (`V`) heads (`N_KV_HEADS < N_HEADS`), reducing KV-cache memory consumption and bandwidth during autoregressive decoding.
* **Sources:** `[README.md:12]()`, `[shared/constants.inc:112-122]()`

### `RoPE` (Rotary Position Embedding)
A positional encoding technique that applies a rotation matrix parameterized by precomputed inverse frequencies (`inv_freq`) to query and key vectors in complex space. Implemented via AVX2 vector rotation arithmetic.
* **Sources:** `[README.md:6]`, `[shared/constants.inc:132]`, `[shared/constants.inc:157]()`

### `RMSNorm` (Root Mean Square Normalization)
A normalization layer that scales activations by the root mean square of their components, omitting the mean-centering step used in standard LayerNorm for computational efficiency.
* **Sources:** `[README.md:6]`, `[shared/constants.inc:59]`

### `SwiGLU` (Swish Gated Linear Unit)
An activation function used in the Multilayer Perceptron (MLP) blocks, defined as $\text{SwiGLU}(x) = (\text{SiLU}(x W_{\text{gate}}) \odot (x W_{\text{up}})) W_{\text{down}}$, implemented using custom AVX2 SiLU-multiply kernels.
* **Sources:** `[README.md:6]`, `[shared/constants.inc:157]()`

* **Sources:** `[shared/constants.inc:112-143]()`, `[README.md:6-12]()`

---

## 3. Bare-Metal OS & Multiprocessing

### `BSP/AP` (Boot Strap Processor / Application Processor)
In symmetric multiprocessing (`SMP`), the BSP is the primary CPU core initialized by firmware/bootloader that boots the kernel and brings up the remaining Application Processors (`APs`) via inter-processor interrupts.
* **Sources:** `[02-baremetal-os/os_constants.inc:71-80]()`

### `MADT` (Multiple APIC Description Table)
An ACPI table parsed by the bare-metal kernel (`smp.asm`) to discover all physical CPU cores, their Local APIC IDs, and interrupt controller topology in the system.
* **Sources:** `[README.md:13]`, `[02-baremetal-os/os_constants.inc:64-70]`

### `SIPI` (Start-Up Inter-Processor Interrupt)
An APIC inter-processor interrupt sequence (`INIT-SIPI-SIPI`) sent by the BSP to wake up dormant AP cores and point them to the low-memory AP trampoline (`TRAMP_BASE`).
* **Sources:** `[02-baremetal-os/os_constants.inc:71-76]()`

### `Multiboot` (1)
A standardized boot loader specification (`Multiboot 1`) used by the bare-metal OS phase to transition from 32-bit protected mode into 64-bit long mode with identity-paged memory and AVX2 hardware enabled.
* **Sources:** `[README.md:13]`, `[02-baremetal-os/os_constants.inc:6-26]()`

```mermaid
graph TD
    sub7["NL Space: Multiprocessor Boot"] -->|Mapped To| code7["smp.asm & os_constants.inc"]
    code7 -->|Defines| bsp7["BSP (Boot Strap Processor)"]
    code7 -->|Defines| ap7["AP (Application Processor) via MADT & SIPI"]
    code7 -->|Trampoline| tramp7["TRAMP_BASE (0x8000) -> 64-bit Long Mode"]
    
    sub8["NL Space: Boot Protocol"] -->|Mapped To| code8["Multiboot Header"]
    code8 -->|Constants| mb8["MB_HEADER_MAGIC (0x1BADB002)"]
    
    style sub7 stroke:#000,stroke-width:2px
    style code7 stroke:#000,stroke-width:2px
    style sub8 stroke:#000,stroke-width:2px
    style code8 stroke:#000,stroke-width:2px
```

* **Sources:** `[02-baremetal-os/os_constants.inc:6-76]()`

---

## 4. Runtime, Training & User Interfaces

### `futex pool`
A lock-free thread synchronization and task dispatch mechanism built directly on top of Linux raw system calls (`SYS_clone` with `CLONE_THREAD_FLAGS` and `SYS_futex` with `FUTEX_WAIT_PRIVATE` / `FUTEX_WAKE_PRIVATE`), providing spin-then-sleep thread pooling for parallel matrix operations.
* **Sources:** `[README.md:6]`, `[shared/constants.inc:13-18]`, `[shared/constants.inc:31-36]`

### `SGEMM` (Single-Precision General Matrix Multiply)
A high-performance, register-blocked `6x16` AVX2+FMA matrix multiplication routine with disjoint tile parallelism, powering the analytical backward pass and weight updates in the training phase (`asm-gpt-train`).
* **Sources:** `[README.md:14]`, `[03-minigpt-train/train_constants.inc:11-15]`

### `TUI` (Text User Interface)
A pure assembly, live UTF-8 Braille terminal user interface (`tui.asm`) that renders real-time training loss curves, progress bars, hyperparameters, and live token generation samples directly in standard output without external curses libraries.
* **Sources:** `[README.md:6]`, `[README.md:46-73]()`, `[03-minigpt-train/train_constants.inc:37-135]`

* **Sources:** `[shared/constants.inc:13-36]()`, `[03-minigpt-train/train_constants.inc:11-135]()`, `[README.md:6-14]()`