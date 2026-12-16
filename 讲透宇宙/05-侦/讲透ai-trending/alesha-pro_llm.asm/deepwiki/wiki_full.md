# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/baremetal-vga.png](assets/baremetal-vga.png)

</details>



`llm.asm` is a collection of three complete LLM projects implemented entirely in pure x86-64 NASM assembly [README.md:1-7](). The repository contains zero C, C++, Rust, or runtime library dependencies, relying directly on `nasm` for assembly and `ld` for linking [README.md:1-7](). Every fundamental LLM primitive—including mathematical kernels (`expf`, `sincosf`, `RMSNorm`, `RoPE`, `SiLU`, `Softmax`), AVX2+FMA+F16C GEMM/GEMV engines, BPE tokenizers, `clone()`/`futex()` thread pools, bare-metal SMP kernels, analytical backward passes, AdamW optimizers, and live Unicode Braille TUI interfaces—is handcrafted [README.md:1-7]().

For details on prerequisites, compiler flags like `FAST_Q8`, and build targets, see [Getting Started & Build System](#1.1). For details on code organization and shared object dependencies, see [Repository Architecture](#1.2).

Sources: `README.md:1-7`

---

## The Asm-LLM Trilogy

The repository is structured into three distinct phases spanning inference, operating systems, and training:

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["LinuxInferenceEngine"]
    B["BareMetalOSKernel"]
    C["FromScratchTrainer"]
    end

    subgraph "Code Entity Space"
    D["01-qwen3-inference/src/main.asm"]
    E["02-baremetal-os/src/kernel.asm"]
    F["03-minigpt-train/src/main.asm"]
    end

    A --> D
    B --> E
    C --> F
```
*Figure 1: Natural Language to Code Entity Mapping across the Trilogy*

### Phase 1: Qwen3 Linux Inference Engine (`01-qwen3-inference/`)
A static Linux ELF binary (`build/asm-llm`) scaling up to 126.8 tokens/sec during decode [README.md:10-12](). It executes the `Qwen/Qwen3-0.6B` model using Q8_0 quantization, a built-in BPE tokenizer, group-query attention (GQA), QK-Normalization, Rotary Position Embeddings (RoPE), and SwiGLU activation [README.md:10-12](). It supports both single-shot generation and multi-turn chat sessions via an in-memory KV-cache REPL [README.md:10-12]().

### Phase 2: Bare-Metal OS (`02-baremetal-os/`)
A bootable operating system image (`build/asm-llm-os.elf`) running `Qwen3-0.6B` directly on bare metal without a host OS [README.md:13](). It transitions from Multiboot 1 to 64-bit Long Mode, enables AVX2/FMA/F16C features, discovers cores via ACPI MADT, launches application processors (APs) via SIPI sequences, and uses a lock-free thread pool to drive multi-turn chats over VGA, serial (COM1), and PS/2 keyboard inputs [README.md:13]().

### Phase 3: Mini-GPT Training Engine (`03-minigpt-train/`)
An FP32 Mini-GPT training and sampling engine (`build/asm-gpt-train`) implemented in 32 KB [README.md:14](). It features a register-blocked 6x16 AVX2+FMA SGEMM implementation, a complete analytical backward pass achieving bit-exact cosine similarity against PyTorch CPU, decoupled AdamW optimization, and a live 80x24 UTF-8 Braille text user interface (TUI) [README.md:14]().

Sources: `README.md:10-14`

---

## Shared Assembly Core & Architectural Layout

All three phases reuse a common set of foundational primitives located in the `shared/` directory [README.md:1-7](). 

```mermaid
graph TD
    subgraph "Consumer Projects"
    P1["01-qwen3-inference"]
    P2["02-baremetal-os"]
    P3["03-minigpt-train"]
    end

    subgraph "Shared Assembly Core"
    M["shared/math.asm"]
    MM["shared/matmul.asm"]
    T["shared/transformer.asm"]
    TOK["shared/tokenizer.asm"]
    TH["shared/threads.asm"]
    SYS["shared/syscalls.asm"]
    end

    P1 --> M
    P1 --> MM
    P1 --> T
    P1 --> TOK
    P1 --> TH
    P1 --> SYS

    P2 --> M
    P2 --> MM
    P2 --> T
    P2 --> TOK
    P2 --> TH

    P3 --> M
    P3 --> MM
    P3 --> TH
```
*Figure 2: Shared Core Reuse across the Trilogy*

The shared assembly core abstracts hardware instructions, mathematical activations, and tokenization logic so that both user-space Linux binaries and bare-metal kernel entry points share identical high-performance routines.

Sources: `README.md:1-7`

---

## Sub-Topics and Navigation

- **[Getting Started & Build System](#1.1)** — Prerequisites such as `nasm` and `binutils`, compilation targets (`inference`, `os`, `os-iso`, `train`, `check-all`), the `FAST_Q8` toggle, and build directory organization.
- **[Repository Architecture](#1.2)** — Detailed breakdown of how the `shared/` primitives are linked across the three phases, module/object dependency graphs, and include file hierarchies.

Sources: `README.md:10-85`

---

# Page: Getting Started & Build System

# Getting Started & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [scripts/mkiso.sh](scripts/mkiso.sh)

</details>



## Purpose and Scope

This page documents the build system, toolchain prerequisites, configuration toggles, and output directory layout for `llm.asm`. The build infrastructure is orchestrated entirely through a GNU `Makefile` and accompanying shell scripts, translating pure x86-64 NASM assembly source files into standalone Linux binaries, bootable bare-metal operating system images, and training engines without relying on external C/C++ runtimes or standard libraries.

Sources: [Makefile:1-180](), [scripts/mkiso.sh:1-173]()

---

## Toolchain Prerequisites

Building and running the various phases of the codebase requires a modern x86-64 Unix-like environment with the following toolchain components:

*   **`nasm`**: The Netwide Assembler (version 2.15 or newer recommended) supporting AVX2 extensions and ELF64 object output (`-f elf64`).
*   **GNU Binutils (`ld`, `objcopy`, `readelf`)**: Used for linking raw ELF64 objects with custom linker scripts and binary format translation.
*   **`qemu-system-x86_64`**: Required for executing and testing Phase 2 (Bare-Metal OS) with KVM hardware acceleration.
*   **GRUB Utilities & `xorriso`**: Required by [scripts/mkiso.sh]() to package the bare-metal kernel and model weights into a bootable ISO image (`grub-mkrescue`, `grub-mkstandalone`, `xorriso`).
*   **Python 3**: Used for offline weight conversion scripts, test validation harnesses, and the pure-Python FAT16 EFI partition generator embedded in [scripts/mkiso.sh:80-162]().

Sources: [Makefile:1-3](), [scripts/mkiso.sh:52-164]()

---

## Build Directory Layout

The build system isolates all intermediate compilation artifacts, object files, and final binaries within a dedicated `build/` directory structure. This structure separates the three distinct phases of the project:

```
build/
├── .fast_q8_1               # Compile-time stamp file for FAST_Q8 toggle
├── asm-llm                  # Phase 1: Linux Qwen3 Inference Binary
├── test_math                # Phase 1: Math Kernel Unit Test Binary
├── syscalls.o               # Shared object: Linux syscall wrappers
├── math.o                   # Shared object: SIMD math kernels
├── matmul.o                 # Shared object: Quantized matrix multiplication
├── threads.o                # Shared object: Thread pool & futex sync
├── tokenizer.o              # Shared object: BPE tokenizer
├── transformer.o            # Shared object: Transformer forward pass
├── main.o                   # Phase 1: CLI entry point object
├── test_math.o              # Phase 1: Math unit test entry point object
├── os/                      # Phase 2: Bare-Metal OS Build Artifacts
│   ├── boot.o               # Multiboot header & long mode entry
│   ├── drivers.o            # VGA, Serial, PIT, ACPI drivers
│   ├── runtime.o            # Physical memory allocator & arenas
│   ├── smp.o                # APIC MADT discovery & AP startup
│   ├── kernel.o             # Bare-metal kernel console loop
│   ├── math.o               # Copied SIMD math object
│   ├── matmul.o             # Copied matmul object
│   ├── tokenizer.o          # Copied tokenizer object
│   ├── transformer.o        # Copied transformer object
│   ├── asm-llm-os.elf64     # 64-bit ELF kernel
│   └── asm-llm-os.elf       # 32-bit Multiboot 1 ELF kernel
└── train/                   # Phase 3: Mini-GPT Training Engine Build
   ├── sgemm.o              # AVX2+FMA SGEMM tiles
   ├── kernels.o            # Training activation & norm kernels
   ├── model.o              # Llama-style forward/backward pass
   ├── tui.o                # Braille TUI rendering engine
   └── main.o               # Training CLI & optimization loop
```

Sources: [Makefile:6-78](), [.gitignore:1-15]()

---

## The `FAST_Q8` Toggle & Stamp Mechanism

Performance-critical matrix multiplication routines support an optional compile-time optimization flag, `FAST_Q8`. When enabled (`FAST_Q8=1`, the default), quantized inference routines utilize specialized INT8xINT8 AVX2 instructions (`vpmaddubsw`, `vpmaddwd`) rather than standard dequantize-then-FMA paths [Makefile:9]().

To prevent stale object files when toggling `FAST_Q8`, the `Makefile` implements a stamp file mechanism using `FAST_Q8_STAMP`:

```makefile
FAST_Q8 ?= 1
FAST_Q8_STAMP := $(BUILD)/.fast_q8_$(FAST_Q8)

$(FAST_Q8_STAMP): | $(BUILD)
	rm -f $(BUILD)/.fast_q8_* && touch $@

$(BUILD)/%.o: $(SHARED_DIR)/%.asm $(SHARED_DIR)/constants.inc $(FAST_Q8_STAMP) | $(BUILD)
	$(NASM) $(AFLAGS) $< -o $@
```

Whenever `FAST_Q8` changes on the command line (e.g., `make inference FAST_Q8=0`), the previous stamp file matching `$(BUILD)/.fast_q8_*` is deleted, forcing all objects dependent on `$(FAST_Q8_STAMP)` to be reassembled with the new preprocessor definition (`-DFAST_Q8=...`) [Makefile:16-18, Makefile:91-95]().

Sources: [Makefile:9-18](), [Makefile:91-95]()

---

## Make Targets & Compilation Workflows

The `Makefile` defines targets for building individual subsystems, running automated test suites, and packaging bootable ISO images.

| Make Target | Description | Output Artifact / Action |
| :--- | :--- | :--- |
| `all` | Builds Phase 1 inference, math tests, Phase 2 OS, and Phase 3 training [Makefile:81]() | `build/asm-llm`, `build/test_math`, `build/os/asm-llm-os.elf`, `build/asm-gpt-train` |
| `inference` | Builds Phase 1 Qwen3 Linux inference engine [Makefile:84]() | `build/asm-llm` |
| `test-math` | Builds Phase 1 mathematical kernel unit test harness [Makefile:86]() | `build/test_math` |
| `os` | Builds Phase 2 bare-metal Multiboot 1 kernel [Makefile:140]() | `build/os/asm-llm-os.elf` |
| `os-iso` | Packages kernel and model weights into a bootable ISO [Makefile:150]() | `build/asm-llm-os.iso` via [scripts/mkiso.sh]() |
| `os-run` | Boots the OS kernel inside QEMU with KVM and serial console [Makefile:153-156]() | QEMU virtual machine execution |
| `train` | Builds Phase 3 Mini-GPT training engine [Makefile:168]() | `build/asm-gpt-train` |
| `check-all` | Runs static checks, ELF header inspections, and symbol analysis across all phases [Makefile:177]() | Console diagnostic printouts |
| `clean` | Removes the entire build directory [Makefile:179-180]() | Deletes `build/` |

Sources: [Makefile:79-180]()

---

## Architecture to Code Entity Mapping

The following diagram illustrates the relationship between high-level build targets, build directories, and underlying NASM assembly source files across the repository.

```mermaid
graph TD
    sub5["Build Targets (Makefile)"]
    sub1["Phase 1: Linux Inference"]
    sub2["Phase 2: Bare-Metal OS"]
    sub3["Phase 3: Mini-GPT Training"]
    sub4["Shared Assembly Core"]

    target_inf[target: inference] --> build_bin[build/asm-llm]
    target_os[target: os] --> build_os[build/os/asm-llm-os.elf]
    target_train[target: train] --> build_train[build/asm-gpt-train]

    build_bin --> obj_main1[build/main.o]
    build_os --> obj_boot[build/os/boot.o]
    build_os --> obj_kernel[build/os/kernel.o]
    build_train --> obj_train_main[build/train/main.o]
    build_train --> obj_sgemm[build/train/sgemm.o]

    obj_main1 --> src_main1[01-qwen3-inference/main.asm]
    obj_boot --> src_boot[02-baremetal-os/boot.asm]
    obj_kernel --> src_kernel[02-baremetal-os/kernel.asm]
    obj_train_main --> src_train_main[03-minigpt-train/main.asm]
    obj_sgemm --> src_sgemm[03-minigpt-train/sgemm.asm]

    sub4 --> shared_math[shared/math.asm]
    sub4 --> shared_matmul[shared/matmul.asm]
    sub4 --> shared_transformer[shared/transformer.asm]

    build_bin --> shared_matmul
    build_os --> shared_matmul
    build_train --> shared_math
```

Sources: [Makefile:23-78](), [Makefile:84-168]()

---

## FAST_Q8 Compilation Flow

The following sequence diagram details how the `FAST_Q8` toggle and its associated stamp file govern object re-assembly during a build invocation.

```mermaid
sequenceDiagram
    participant User as Developer / CLI
    participant Make as GNU Makefile
    participant Stamp as .fast_q8_$(FAST_Q8)
    participant Nasm as NASM Assembler

    User->>Make: make inference FAST_Q8=1
    Make->>Stamp: Check existence of build/.fast_q8_1
    alt Stamp does not exist (Toggle changed)
        Stamp->>Stamp: rm -f build/.fast_q8_* && touch build/.fast_q8_1
        Make->>Nasm: nasm -f elf64 -DFAST_Q8=1 -Ishared/ shared/matmul.asm -o build/matmul.o
        Note over Nasm: Compiles INT8xINT8 AVX2 VPMADDubsW kernels
    else Stamp exists (No toggle change)
        Make->>Make: Skip reassembly if source is unchanged
    end
    Make->>User: Target build/asm-llm up to date
```

Sources: [Makefile:9-18](), [Makefile:91-95]()

---

# Page: Repository Architecture

# Repository Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [shared/constants.inc](shared/constants.inc)

</details>



## Purpose and Scope

This document details the architectural layout of `llm.asm`, explaining how the shared core primitives located in `shared/` are reused across the codebase's three distinct execution phases: the Linux inference engine (`01-qwen3-inference`), the bare-metal operating system kernel (`02-baremetal-os`), and the from-scratch training engine (`03-minigpt-train`). It outlines the module dependency map, object file linkage topologies, conditional compilation flags, and the global runtime context management structure (`g_ctx`) defined in `shared/constants.inc:103-157` [README.md:1-15]().

---

## Shared Core Reuse Strategy

The codebase achieves 100% code reuse for core mathematical routines, tokenizers, and transformer layers by treating `shared/` as a platform-agnostic assembly library. The build system orchestrates this by invoking `nasm` with phase-specific preprocessor definitions (`-DFAST_Q8=...`, `-DBARE_METAL`) and include paths (`-Ishared/`) [Makefile:9-21]().

```mermaid
graph TD
    sub5["Natural Language Space: Inference Engine"]
    sub6["Natural Language Space: Bare-Metal OS"]
    sub7["Natural Language Space: Training Engine"]

    sub5 -->|"-m asmbin inference"| C1["01-qwen3-inference/main.asm"]
    sub6 -->|"-kernel multiboot os"| C2["02-baremetal-os/kernel.asm"]
    sub7 -->|"-data tinyshakespeare.txt"| C3["03-minigpt-train/main.asm"]

    C1 --> O1["shared/matmul.asm"]
    C1 --> O2["shared/transformer.asm"]
    C1 --> O3["shared/tokenizer.asm"]

    C2 --> O1
    C2 --> O2
    C2 --> O3
    C2 --> O4["02-baremetal-os/drivers.asm"]
    C2 --> O5["02-baremetal-os/smp.asm"]

    C3 --> O6["03-minigpt-train/model.asm"]
    C3 --> O7["03-minigpt-train/sgemm.asm"]
    C3 --> O8["03-minigpt-train/kernels.asm"]

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
    style sub7 fill:none,stroke:none
```
*Figure 1: Natural Language Space to Code Entity Space: Cross-Phase Shared Core Architecture.*

Sources: `Makefile:20-78` [Makefile:20-78](), `README.md:1-15` [README.md:1-15]()

---

## Module Dependency and Build Topology

The build process is managed via a root `Makefile` that compiles pure NASM assembly files (`.asm`) into relocatable object files (`.o`) and links them statically using GNU `ld` [Makefile:1-180](). 

```mermaid
graph TD
    S_CONST["shared/constants.inc"] --> S_MATH["shared/math.asm"]
    S_CONST --> S_MATMUL["shared/matmul.asm"]
    S_CONST --> S_TRANS["shared/transformer.asm"]
    S_CONST --> S_TOK["shared/tokenizer.asm"]
    S_CONST --> S_SYS["shared/syscalls.asm"]

    S_MATH --> OBJ_MATH["build/math.o"]
    S_MATMUL --> OBJ_MAT["build/matmul.o"]
    S_TRANS --> OBJ_TRANS["build/transformer.o"]
    S_TOK --> OBJ_TOK["build/tokenizer.o"]
    S_SYS --> OBJ_SYS["build/syscalls.o"]

    OBJ_MATH --> T1["build/asm-llm"]
    OBJ_MAT --> T1
    OBJ_TRANS --> T1
    OBJ_TOK --> T1
    OBJ_SYS --> T1
    P1_MAIN["01-qwen3-inference/main.asm"] --> T1

    OS_CONST["02-baremetal-os/os_constants.inc"] --> OS_BOOT["02-baremetal-os/boot.asm"]
    OS_CONST --> OS_KERN["02-baremetal-os/kernel.asm"]
    OS_BOOT --> T2["build/asm-llm-os.elf"]
    OS_KERN --> T2

    TRAIN_CONST["03-minigpt-train/train_constants.inc"] --> TR_MOD["03-minigpt-train/model.asm"]
    TR_MOD --> T3["build/asm-gpt-train"]

    style T1 fill:none,stroke:none
    style T2 fill:none,stroke:none
    style T3 fill:none,stroke:none
```
*Figure 2: Module/Object Dependency Map and Build Topology.*

Sources: `Makefile:28-78` [Makefile:28-78](), `Makefile:94-176` [Makefile:94-176]()

---

## Runtime Context & Memory Layout (`g_ctx`)

To avoid dynamic memory allocators and `libc` heap management (`malloc`/`free`), the inference engine and operating system manage all tensor pointers, tokenizer state, model hyperparameters, and execution scratchpads inside a monolithic 384-byte context structure named `g_ctx`, located in the `.bss` section [shared/constants.inc:103-157]().

The context struct maps offsets for memory-mapped file regions, scratch buffers (`CTX_BUF_X`, `CTX_BUF_Q`, `CTX_BUF_K`, `CTX_BUF_V`), and transformer configuration constants [shared/constants.inc:134-157]():

```text
+--------------------------------------------------------------------------+
| g_ctx (384 bytes in .bss)                                                |
+--------------------------------+-----------------------------------------+
| CTX_MMABLE_BASE (0-31)         | mmap base pointer, file size, arena     |
+--------------------------------+-----------------------------------------+
| CTX_B2T_PTR (32-87)            | Tokenizer pointers (B2T, offsets, HT)   |
+--------------------------------+-----------------------------------------+
| CTX_EMB_PTR (88-135)           | Transformer hyperparameters (dim, n_layers)|
+--------------------------------+-----------------------------------------+
| CTX_BUF_X (136-207)            | Activation scratchpads & RMS / RoPE     |
+--------------------------------+-----------------------------------------+
| CTX_BUF_K_CACHE (208-383)      | KV-cache, logits, scales, and flags     |
+--------------------------------+-----------------------------------------+
```

Sources: `shared/constants.inc:103-157` [shared/constants.inc:103-157]()

---

## Include File Hierarchy

The repository relies on a strict header inclusion hierarchy to share definitions across modules without circular dependencies:

1. **`shared/constants.inc`**: Defines Linux x86-64 syscall numbers (`SYS_mmap`, `SYS_clone`, `SYS_futex`), `.asmbin` v1/v2 binary header offsets (`HDR_DIM`, `HDR_OFF_LAYERS`), merge hash table constants (`HT_KEY`, `HT_SHIFT`), special chat token IDs (`TOK_IM_START`, `TOK_IM_END`), and the global runtime `g_ctx` layout [shared/constants.inc:1-157]().
2. **`02-baremetal-os/os_constants.inc`**: Defines bare-metal specific physical memory layout, multiboot magic numbers, GDT/IDT segment selectors, and VGA color/cursor constants.
3. **`03-minigpt-train/train_constants.inc`**: Defines training hyperparameters, batch sizes, sequence lengths, optimizer states (AdamW first/second moments), and tensor dimensions for the Phase 3 Mini-GPT engine.

Sources: `shared/constants.inc:1-157` [shared/constants.inc:1-157](), `Makefile:50-68` [Makefile:50-68]()

---

# Page: Shared Assembly Core

# Shared Assembly Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shared/constants.inc](shared/constants.inc)
- [shared/transformer.asm](shared/transformer.asm)

</details>



The `shared/` directory contains the foundational, zero-dependency x86-64 NASM assembly primitives that power all three execution phases of `alesha-pro/llm.asm`: Phase 1 (Linux Inference), Phase 2 (Bare-Metal OS), and Phase 3 (Training Engine). By stripping out any reliance on standard libraries (`libc`) or external runtime environments, the core library directly manages memory mapping, hardware intrinsics, AVX2 vectorization, multi-threading synchronization, and tensor transformations.

The orchestration of these shared components is anchored by constants defined in `shared/constants.inc` [shared/constants.inc:1-157]() and the top-level transformer model initialization loop in `shared/transformer.asm` [shared/transformer.asm:69-222]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Constants & Layout"] --> B["Transformer Pipeline"]
        B --> C["SIMD Math Operations"]
        B --> D["Quantized Matrix Multiply"]
        B --> E["Multithreaded Execution"]
        F["Text Tokenization"] --> B
    end
    subgraph "Code Entity Space"
        G["shared/constants.inc"] --> H["shared/transformer.asm"]
        H --> I["shared/math.asm"]
        H --> J["shared/matmul.asm"]
        H --> K["shared/threads.asm"]
        H --> L["shared/tokenizer.asm"]
    end
```
Sources: `shared/constants.inc:1-158`, `shared/transformer.asm:1-222`

---

## 2.1 SIMD Math Kernels

The SIMD math layer provides optimized AVX2 routines for neural network activation functions, normalization, and sampling. Central routines include `fast_expf_avx2`, `fast_sincosf`, `init_rope_freqs`, `rmsnorm_avx2`, `silu_mul_avx2`, `softmax`, `argmax`, and top-p sampling. These kernels heavily leverage AVX2 256-bit registers (`ymm0`-`ymm15`) to process multiple single-precision floating-point values concurrently without scalar fallback overhead.

For full details on implementation, polynomial approximations for exponential and trigonometric functions, and vector strip-mining strategies, see [SIMD Math Kernels](#2.1).

Sources: `shared/transformer.asm:30-36`

---

## 2.2 Quantized Matmul Engine

Quantized matrix multiplication is the primary performance bottleneck during LLM inference. The engine defined in `shared/matmul.asm` implements the Q8_0 row-split layout, where weights are quantized to 8-bit integers alongside FP32 or FP16 block scales. When `FAST_Q8` is enabled, the engine executes high-throughput INT8xINT8 AVX2 dot products coupled with efficient scale handling (`matmul_set_fp16`), dequantization, and `saxpy` operations.

For details on the block layout, register blocking, and execution paths, see [Quantized Matmul Engine](#2.2).

Sources: `shared/constants.inc:41-47`, `shared/transformer.asm:38-46`

---

## 2.3 Transformer Forward Pass

The complete Qwen3-0.6B transformer forward pass and model loader are implemented in `shared/transformer.asm`. It handles file parsing, memory mapping of the `.asmbin` container, scale mode discovery (`model_init`), and the 28-layer execution loop. Each layer sequences RMSNorm, Q/K/V projections, QK-Norm, NeoX RoPE application, Grouped-Query Attention (GQA), O-projection, and SwiGLU MLP blocks with residual connections.

For detailed breakdown of tensor layouts, GQA head interleaving, and KV-cache management, see [Transformer Forward Pass](#2.3).

Sources: `shared/constants.inc:41-71`, `shared/transformer.asm:1-222`

---

## 2.4 Threading & Syscalls

To scale across multiple CPU cores without operating system abstractions (or via raw Linux interfaces), the core provides both a bare-metal and Linux-compatible primitives layer. `shared/threads.asm` implements a spin-then-futex thread pool using Linux `clone()` and `SYS_futex` primitives for work dispatch. `shared/syscalls.asm` provides raw Linux syscall wrappers and string formatting utilities.

For deeper coverage of thread pool worker loops, atomic task queues, and bare-metal SMP spin-barriers, see [Threading & Syscalls](#2.4).

Sources: `shared/constants.inc:6-36`, `shared/transformer.asm:21-29`

---

## 2.5 BPE Tokenizer

Text processing relies on a pure assembly Byte-Pair Encoding (BPE) tokenizer implemented in `shared/tokenizer.asm`. It maps raw character streams to token IDs via `byte_to_tok`, utilizing a custom Fibonacci-hashed merge table (`HT_KEY`, `HT_RANK`, `FIB_MULT_64`) for $O(1)$-like collision-resistant hash lookups. It also handles chat template formatting for special tokens like `<|im_start|>` and `<|im_end|>`.

For details on vocabulary lookup tables, merge table sizing, and chat template encoding, see [BPE Tokenizer](#2.5).

Sources: `shared/constants.inc:72-96`

---

```mermaid
graph TD
    subgraph "Execution Context & Lifecycle"
        T["transformer_forward"] --> M["model_init"]
        M --> C["g_ctx Struct"]
        C --> B1["CTX_MMAP_BASE"]
        C --> B2["CTX_BUF_K_CACHE"]
    end
    subgraph "Sub-Component Integration"
        T --> Math["rmsnorm_avx2 / silu_mul_avx2"]
        T --> Mat["tp_matmul_q8_0"]
        T --> Attn["tp_gqa_attn"]
        T --> Tok["Tokenizer Lookups"]
    end
```
Sources: `shared/constants.inc:103-157`, `shared/transformer.asm:51-56`

---

# Page: SIMD Math Kernels

# SIMD Math Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-qwen3-inference/test_math.asm](01-qwen3-inference/test_math.asm)
- [shared/math.asm](shared/math.asm)

</details>



## Purpose and Scope

The `shared/math.asm` module provides a zero-libc, highly optimized collection of pure AVX2, FMA, and SSE2 mathematical primitives [shared/math.asm:2-20](). Designed to support the Qwen3 inference engine, bare-metal OS, and Mini-GPT training pipeline, this module eliminates standard library dependencies (`libm`) by implementing direct hardware-accelerated floating-point routines. These include range-reduced exponential and trigonometric approximations, Rotary Position Embedding (RoPE) precomputation and application, Root Mean Square Normalization (`RMSNorm`), SiLU activation, Softmax, Argmax, and top-p (nucleus) sampling [shared/math.asm:4-20]().

Sources: `[shared/math.asm:1-20]()`

---

## Exponential and Trigonometric Kernels

### `fast_expf_avx2`
The `fast_expf_avx2` routine computes the base-$e$ exponential for 8 single-precision floating-point values packed in a 256-bit YMM register (`ymm0 -> ymm0`) [shared/math.asm:5](), [shared/math.asm:44](). It achieves a relative error of $\approx 2 \times 10^{-7}$ using Cody-Waite range reduction combined with a degree-6 Taylor polynomial [shared/math.asm:5](), [shared/math.asm:47]().

1. **Clamping**: Inputs are clamped to the safe finite domain $[ -87.33654, 88.37626 ]$ using `vcmpps`, `vmaxps`, and `vminps` instructions to prevent underflow or overflow `[shared/math.asm:50-54]()`.
2. **Range Reduction**: Computes $k = \text{round}(x \cdot \log_2 e)$ and reduces the range via Cody-Waite formulation: $r = (x - k \cdot \ln 2_{\text{hi}}) - k \cdot \ln 2_{\text{lo}}$ `[shared/math.asm:56-65]()`.
3. **Polynomial Evaluation**: Evaluates the degree-6 polynomial using FMA instructions (`vfmadd213ps`) `[shared/math.asm:67-79]()`.
4. **Exponent Reconstruction**: Shifts $k$ into the IEEE-754 exponent field and scales the polynomial result `[shared/math.asm:81-85]()`. Underflowed lanes are flushed to zero using mask register `ymm5` `[shared/math.asm:86]()`.

### `fast_sincos_f64` and `fast_sincosf`
Trigonometric operations rely on `fast_sincos_f64` (double precision) and `fast_sincosf` (single precision) [shared/math.asm:7-8](), [shared/math.asm:98](), [shared/math.asm:163](). 
- `fast_sincos_f64` performs Cody-Waite reduction by $\pi/2$ and evaluates degree-11/10 Taylor polynomials for sine and cosine, yielding an accuracy of $< 1 \times 10^{-13}$ across $[-10^7, +10^7]$ `[shared/math.asm:7](), [shared/math.asm:99-132]()`. Quadrant selection uses bitwise manipulation of `q & 3` to assign signs and swap sine/cosine components `[shared/math.asm:133-158]()`.

Sources: `[shared/math.asm:43-168]()`

---

## Rotary Position Embedding (RoPE) Kernels

RoPE vector transformations are split into frequency initialization, coefficient computation, and in-place application:
- `init_rope_freqs`: Computes inverse frequencies for multi-head self-attention given head dimension and $\theta$ (e.g., $10^6$) [shared/math.asm:11]().
- `compute_rope_cs`: Calculates cosine and sine coefficient pairs from inverse frequencies for a given sequence position `[shared/math.asm:12]()`.
- `rope_apply_avx2`: Applies rotational embeddings across query and key tensors in-place using AVX2 registers `[shared/math.asm:13]()`.

Sources: `[shared/math.asm:11-13]()`

---

## Normalization and Activation Kernels

- `rmsnorm_avx2`: Computes Root Mean Square Normalization over vector length $n$ with a given epsilon $\epsilon$ [shared/math.asm:14](). It accumulates squared elements using AVX2 vector reduction, computes reciprocal square root, and scales weights element-wise.
- `silu_mul_avx2`: Computes the SiLU (Swish) activation function on the gate projection tensor and performs an element-wise multiplication with the up-projection tensor (`gate = silu(gate) * up`) in place [shared/math.asm:16]().
- `softmax_avx2`: Executes numerical-stable softmax over a vector of length $n$ by finding the maximum element, exponentiating shifted values via `fast_expf_avx2`, accumulating the sum, and normalizing [shared/math.asm:15]().

Sources: `[shared/math.asm:14-16]()`

---

## Sampling and Reduction Kernels

- `argmax_f32`: Scans an array of $32$-bit floats of length $n$ and returns the index of the maximum value using parallel comparisons [shared/math.asm:18]().
- `sample_top_p`: Implements nucleus (top-$p$) sampling [shared/math.asm:19](). It takes logits, applies temperature scaling, computes probabilities via softmax, sorts or filters cumulative probabilities up threshold $p$, and draws a token index using an internal pseudo-random number generator state (`rng_state`) [shared/math.asm:19]().

Sources: `[shared/math.asm:18-19]()`

---

## Architectural Mapping

The following diagram illustrates how high-level architectural requirements map directly to assembly symbols implemented within `shared/math.asm`:

```mermaid
graph TD
    A["Inference_Engine"] --> B["shared/math.asm"]
    C["Bare_Metal_OS"] --> B
    D["Training_Engine"] --> B
    B --> E["fast_expf_avx2"]
    B --> F["fast_sincosf"]
    B --> G["rmsnorm_avx2"]
    B --> H["silu_mul_avx2"]
    B --> I["softmax_avx2"]
    B --> J["sample_top_p"]
    B --> K["rope_apply_avx2"]
```

Sources: `[shared/math.asm:27-41]()`

---

## Data Flow: Exponential Kernel Execution

The internal register data flow and reduction steps executed inside `fast_expf_avx2` are structured as follows:

```mermaid
graph TD
    A["ymm0_Input"] --> B["Clamp_Bounds"]
    B --> C["Multiply_Log2E"]
    C --> D["Round_Nearest_Even"]
    D --> E["Cody_Waite_Reduction"]
    E --> F["Horner_Degree6_Taylor"]
    F --> G["IEEE754_Bit_Shift"]
    G --> H["Mask_Underflows"]
    H --> I["ymm0_Output"]
```

Sources: `[shared/math.asm:49-87]()`

---

## Unit Testing & Verification Harness

To ensure strict numerical correctness without standard library support, the inference test suite includes `01-qwen3-inference/test_math.asm` [01-qwen3-inference/test_math.asm:2](). This zero-libc standalone binary reads raw float32/float64 test vectors from `stdin`, executes the assembly math primitives, and dumps the resulting outputs to `stdout` for comparison against NumPy reference values [01-qwen3-inference/test_math.asm:6-14]().

### Test Protocol Layout
- **Stdin stream**: 
  - 64 floats for exponential tests [01-qwen3-inference/test_math.asm:8]()
  - 64 floats for sincos tests [01-qwen3-inference/test_math.asm:8]()
  - 128 floats ($x$) + 128 floats ($w$) for RMSNorm [01-qwen3-inference/test_math.asm:8]()
  - 64 floats (gate) + 64 floats (up) for SiLU multiplication [01-qwen3-inference/test_math.asm:9]()
  - Quantized Q8_0 validation buffers [01-qwen3-inference/test_math.asm:10-11]()
- **Stdout stream**: 
  - Transformed outputs for exponential, sine, cosine, RoPE inverse frequencies ($512$ bytes), RMSNorm, SiLU, and Q8_0 range matmuls [01-qwen3-inference/test_math.asm:12-13]()

The test entry point configures alignment, loads buffers via `read_all`, exercises each kernel sequentially, and exits via a raw Linux system call (`SYS_exit_group`) [01-qwen3-inference/test_math.asm:69-195]().

Sources: `[01-qwen3-inference/test_math.asm:1-222]()`

---

# Page: Quantized Matmul Engine

# Quantized Matmul Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/export_weights.py](scripts/export_weights.py)
- [shared/matmul.asm](shared/matmul.asm)

</details>



## Purpose and Scope

Section 2.2 covers the core matrix multiplication and vector arithmetic engine implemented in `shared/matmul.asm` and prepared by `scripts/export_weights.py`. This engine provides high-throughput AVX2, FMA, and F16C primitives tailored for Q8_0 quantized models. Operating entirely in pure x86-64 assembly with zero `libc` dependencies, it supports both legacy FP32 block scales and modern FP16 block scales, activation quantization, high-performance INT8 $\times$ INT8 dot products (`FAST_Q8=1`), row dequantization, and utility vector kernels like `dot_f32_avx2` and `saxpy_f32_avx2`.

---

## 1. Q8_0 Row-Split Weight Layout & Scale Handling

Weights are stored using a per-row split Q8_0 quantization scheme where each row of $K$ elements ($K$ being a multiple of 32) is divided into blocks of 32 elements. Each element is represented as a symmetric 8-bit signed integer in $[-127, 127]$, accompanied by a block scaling factor.

The engine supports two scale formatting variants determined at runtime via `matmul_set_fp16`:
* **v2 Format (`--scale-dtype fp16`, default):** Uses IEEE-754 16-bit floating-point scales. The row stride is calculated as $K + \frac{K}{32} \times 2 = K + (K \gg 4)$ bytes [scripts/export_weights.py:6-9]().
* **v1 Format (`--scale-dtype fp32`, legacy):** Uses 32-bit floating-point scales. The row stride is calculated as $K + \frac{K}{32} \times 4 = K + (K \gg 3)$ bytes [scripts/export_weights.py:10-11]().

Every row stride is strictly aligned to a multiple of 64 bytes to guarantee 32-byte and 64-byte aligned AVX2 memory loads [scripts/export_weights.py:12]().

```mermaid
graph TD
    subgraph "Q8_0RowLayout"
        A["RowStart"] --> B["Int8WeightsKBytes"]
        B --> C["ScaleBlockBytes"]
        C --> D["RowEndAligned64B"]
    end
    
    subgraph "ScaleVariants"
        E["v1FP32Scale"] --> F["KOver32Times4Bytes"]
        G["v2FP16Scale"] --> H["KOver32Times2Bytes"]
    end

    Sources: scripts/export_weights.py:6-12, shared/matmul.asm:4-13
```

### Table of Weight Layout Properties

| Parameter | v1 Format (`fp32` scales) | v2 Format (`fp16` scales) |
| :--- | :--- | :--- |
| **Block Size** | 32 elements | 32 elements |
| **Quantized Weight Type** | `int8` (`[-127, 127]`) | `int8` (`[-127, 127]`) |
| **Scale Type** | `float32` (4 bytes) | `float16` (2 bytes) |
| **Bytes per Block of 32** | $32 + 4 = 36$ bytes | $32 + 2 = 34$ bytes |
| **Row Stride Formula** | $K + (K \gg 3)$ | $K + (K \gg 4)$ |

Sources: [scripts/export_weights.py:6-12](), [shared/matmul.asm:4-13]()

---

## 2. Activation Quantization (`quantize_x_q8_0`)

When `FAST_Q8=1`, input activation vectors $x$ (stored as `float32`) are quantized into Q8_0 blocks of 32 elements *once* prior to matrix multiplication dispatch [shared/matmul.asm:120-126](). 

The quantization pipeline executes the following sequence:
1. Loads 128-byte chunks (four 32-element vectors) of `float32` activations [shared/matmul.asm:147-150]().
2. Computes the absolute maximum value across each 32-element block using AVX2 horizontal maximums (`vandps`, `vmaxps`, `vextractf128`) [shared/matmul.asm:152-165]().
3. Computes the block scale factor: $\text{scale} = \frac{\text{max\_abs}}{127.0f}$ and stores it in `q8_xs` [shared/matmul.asm:167-168]().
4. Computes the inverse scale $\frac{127.0f}{\text{max\_abs}}$, multiplies the block floating-point values, and converts them to 32-bit signed integers via `vcvtps2dq` [shared/matmul.asm:171-185]().
5. Packs integers down to 16-bit (`vpackssdw`) and 8-bit (`vpacksswb`), restores linear byte order via `vpermd`, and clamps values to avoid overflow [shared/matmul.asm:187-193]().

```mermaid
graph TD
    A["Float32ActivationX"] --> B["quantize_x_q8_0"]
    B --> C["ComputeAbsMaxAVX2"]
    C --> D["ScaleFactorFP32q8_xs"]
    B --> E["ConvertAndPackINT8"]
    E --> F["AlignedINT8q8_xq"]

    Sources: shared/matmul.asm:120-196
```

Sources: [shared/matmul.asm:120-196]()

---

## 3. High-Throughput AVX2 INT8xINT8 Kernels (`FAST_Q8=1`)

The core execution path for matrix multiplication (`matmul_q8_0_range`) leverages INT8 $\times$ INT8 vector arithmetic instructions to maximize throughput on hardware lacking native VNNI (AVX-512), while remaining completely within AVX2 capabilities.

The inner loop executes a 1-row sequential 4-block (128-byte) unroll pattern:
* Uses `vpabsb` and `vpsignb` to manage signed arithmetic with unsigned multiplication instructions.
* Accumulates dot products using `vpmaddubsw` followed by `vpmaddwd` to widen intermediate products into 32-bit integers.
* Converts accumulated 32-bit integers to `float32` via `vcvtdq2ps`.
* Fuses weight scales and activation scales using `vfmadd231ps`.
* Employs software prefetching (`prefetcht0`) on subsequent rows to sustain maximum DRAM streaming bandwidth [shared/matmul.asm:14-18]().

```mermaid
graph TD
    A["matmul_q8_0_range"] --> B["Loadq8_xqAndq8_xs"]
    B --> C["AVX2vpabsbandvpsignb"]
    C --> D["vpmaddubswAndvpmaddwd"]
    D --> E["vcvtdq2psAccumulate"]
    E --> F["vfmadd231psScaleMultiply"]
    F --> G["NextRowPrefetcht0"]

    Sources: shared/matmul.asm:14-22, shared/matmul.asm:53
```

Sources: [shared/matmul.asm:14-22](), [shared/matmul.asm:53]()

---

## 4. Dequantization and Auxiliary Kernels

In addition to quantized matrix multiplication, `shared/matmul.asm` provides robust utility routines used across transformer layers and verification harnesses.

### `dequant_row_q8_0`
Dequantizes a single Q8_0 row back into `float32` arrays [shared/matmul.asm:69-72](). It inspects the global flag `g_fp16_scales` to dynamically parse either v1 (`float32`) or v2 (`float16`) scale blocks [shared/matmul.asm:77-91](). INT8 weights are sign-extended to 32-bit integers (`vpmovsxbd`), converted to floats (`vcvtdq2ps`), multiplied by the broadcasted block scale, and written out [shared/matmul.asm:97-112]().

### `dot_f32_avx2` and `saxpy_f32_avx2`
* **`dot_f32_avx2`**: Computes the inner product of two `float32` vectors using AVX2 FMA instructions, returning the scalar result in `xmm0` [shared/matmul.asm:29]().
* **`saxpy_f32_avx2`**: Performs the single-precision AXPY operation: $\text{dst}[i] = \text{alpha} \times \text{src}[i] + \text{dst}[i]$ optimized with vector registers [shared/matmul.asm:30]().

```mermaid
graph TD
    subgraph "AuxiliaryKernels"
        A["dequant_row_q8_0"] --> B["Detectv1orv2Scales"]
        B --> C["vpmovsxbdAndvcvtdq2ps"]
        C --> D["ScaleMultiplication"]
        
        E["dot_f32_avx2"] --> F["AVX2FMAInnerProduct"]
        G["saxpy_f32_avx2"] --> H["VectorAXPYOperation"]
    end

    Sources: shared/matmul.asm:23-31, shared/matmul.asm:69-117
```

Sources: [shared/matmul.asm:23-31](), [shared/matmul.asm:69-117]()

---

# Page: Transformer Forward Pass

# Transformer Forward Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/verify_ref.py](scripts/verify_ref.py)
- [shared/transformer.asm](shared/transformer.asm)

</details>



## Purpose and Scope

This page provides full technical documentation for the transformer forward pass and model loader engine implemented in `shared/transformer.asm` [shared/transformer.asm:1-9], along with its Python/NumPy reference implementation in `scripts/verify_ref.py` [scripts/verify_ref.py:1-69]. It details the exact Qwen3-0.6B architecture mechanics, including Q8_0 quantized tied embeddings, RMSNorm, grouped-query attention (GQA), split-half NeoX RoPE, QK-Norm, SwiGLU MLP, and pre-allocated KV-cache memory management.

Sources: [shared/transformer.asm:1-9](), [scripts/verify_ref.py:1-69]()

---

## Model Architecture & .asmbin Header Layout

The inference engine initializes by reading and validating the serialized `.asmbin` model file. The `model_init` function parses the binary header, extracts global dimensions (hidden dimension, layer count, head counts, and sequence lengths), validates version flags (`ASMBIN_VERSION` and `ASMBIN_VERSION_V2`), and maps pointers into the memory-mapped file region [shared/transformer.asm:69-211].

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ModelHeader["Model Binary Header"]
        EmbeddingLayer["Tied Embeddings & LM Head"]
        TransformerBlock["Transformer Layer (28x)"]
        KVCache["Key-Value Cache Storage"]
    end
    subgraph "Code_Entity_Space"
        HeaderStruct["HDR_* constants & offset table [shared/transformer.asm:115-211]"]
        EmbProj["emb_q / emb_s Q8_0 weights [scripts/verify_ref.py:108]()"]
        LayerLoop["transformer_forward layer loop [shared/transformer.asm:1-9]"]
        KVBuf["KV Cache Arena Allocation [shared/transformer.asm:212-222]"]
    end
    ModelHeader --> HeaderStruct
    EmbeddingLayer --> EmbProj
    TransformerBlock --> LayerLoop
    KVCache --> KVBuf
```
Sources: [shared/transformer.asm:115-222](), [scripts/verify_ref.py:108]()

---

## KV-Cache Layout & Activation Arena Allocation

The execution context (`g_ctx`) allocates a single contiguous anonymous mmap memory arena during initialization. This arena packs all temporary activation buffers (`x`, `xb`, `hb`, `q`, `k`, `v`) and the per-layer key-value cache (`key_cache`, `val_cache`) to maximize memory locality and cache efficiency [shared/transformer.asm:212-222].

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ActivationBuffers["Intermediate Activations"]
        KVCacheStorage["Key-Value Cache per Layer"]
    end
    subgraph "Code_Entity_Space"
        ActAlloc["ALLOC_BUF macro & arena [shared/transformer.asm:212-222]"]
        KVStore["CTX_KEY_CACHE_PTR & CTX_VAL_CACHE_PTR"]
    end
    ActivationBuffers --> ActAlloc
    KVCacheStorage --> KVStore
```
Sources: [shared/transformer.asm:212-222]()

---

## Transformer Forward Pass Data Flow & Sub-Layers

Each transformer layer executes a deterministic sequence of operations. AVX2 SIMD primitives and quantized matrix multiplication routines handle the heavy lifting:

1. **Input RMSNorm**: Normalizes the residual stream [shared/transformer.asm:33].
2. **Q, K, V Projections**: Quantizes activations on the fly and multiplies against Q8_0 weight matrices using `tp_matmul_q8_0` [shared/transformer.asm:43].
3. **QK-Norm & NeoX RoPE**: Applies per-head normalization to Q and K vectors, followed by split-half rotary positional embeddings (`rope_apply_avx2`) [shared/transformer.asm:32].
4. **GQA Attention**: Computes grouped-query attention scores (16 query heads to 8 KV heads) via `tp_gqa_attn` or `gqa_attn_range` [shared/transformer.asm:45-55].
5. **O-Projection & Residual**: Project attention outputs back to model dimension and add to the residual stream [shared/transformer.asm:36].
6. **Post-Attention RMSNorm & SwiGLU MLP**: Applies RMSNorm followed by gate, up, and down projections combined with SiLU activation (`silu_mul_avx2`) and residual addition [shared/transformer.asm:33-36].

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        InputNorm["Input RMSNorm"]
        QKVProj["Q, K, V Projections"]
        QKNorm["QK Normalization & RoPE"]
        Attention["GQA Attention Calculation"]
        OutputProj["O Projection & Residual"]
        PostNorm["Post-Attention RMSNorm"]
        MLP["SwiGLU MLP"]
    end
    subgraph "Code_Entity_Space"
        FnRMS["rmsnorm_avx2 [shared/transformer.asm:33]()"]
        FnMat["tp_matmul_q8_0 [shared/transformer.asm:43]()"]
        FnRoPE["rope_apply_avx2 [shared/transformer.asm:32]()"]
        FnAttn["gqa_attn_range [shared/transformer.asm:55]()"]
        FnSilu["silu_mul_avx2 [shared/transformer.asm:35]()"]
    end
    InputNorm --> FnRMS
    QKVProj --> FnMat
    QKNorm --> FnRoPE
    Attention --> FnAttn
    PostNorm --> FnRMS
    MLP --> FnSilu
```
Sources: [shared/transformer.asm:30-47]()

---

## Key Functions and Symbols

- `model_init`: Validates model magic numbers (`ASMBIN_MAGIC`), detects FP16 vs FP32 scaling modes (`ASMBIN_VERSION_V2`), configures quantization scale parameters, maps weight offsets, and carves out activation/KV-cache arenas [shared/transformer.asm:69-222].
- `transformer_forward`: Drives the complete multi-layer forward inference pass for a single token or prefill sequence, orchestrating embedding lookup, layer iterations, and final logits generation [shared/transformer.asm:1-9].
- `gqa_attn_range`: Implements parallelized grouped-query attention head computations across worker threads [shared/transformer.asm:55].

Sources: [shared/transformer.asm:1-222]()

---

# Page: Threading & Syscalls

# Threading & Syscalls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shared/syscalls.asm](shared/syscalls.asm)
- [shared/threads.asm](shared/threads.asm)

</details>



## Purpose and Scope
This page details the zero-libc threading primitives and raw Linux system call wrappers implemented in `shared/threads.asm` and `shared/syscalls.asm`. These modules provide the concurrency and operating system interface layers for Phase 1 (Linux inference engine), eliminating standard library dependencies and manual overhead through a hybrid spin-then-futex thread pool and optimized system call wrappers.

---

## 1. Zero-Libc Linux Thread Pool Architecture (`shared/threads.asm`)

The thread pool in `shared/threads.asm` is engineered for high-throughput, low-latency parallel matrix multiplication (`matmul_q8_0`) and Grouped-Query Attention (`gqa_attn`) across multi-core processors. It operates entirely without C library wrappers by interacting directly with the Linux kernel via raw `SYS_clone` and `SYS_futex` system calls.

### Core Architecture Features
* **Thread Spawning:** Spawns `n_threads - 1` worker threads via `SYS_clone` using thread-shared virtual memory and execution contexts (`CLONE_VM | CLONE_FS | CLONE_FILES | CLONE_SIGHAND | CLONE_THREAD`) with private anonymous memory-mapped stacks (`WORKER_STACK_SIZE`) [shared/threads.asm:5-6, 87-100]().
* **Cache-Line Isolation:** Eliminates cross-CCX atomic contention on large multi-core processors (such as AMD EPYC) by maintaining a lock-free completion array (`tp_done_arr`). Each worker signals completion using a plain TSO release store to its own dedicated 64-byte aligned cache line (`tp_done_arr[tid * 64]`) [shared/threads.asm:7-9]().
* **Hybrid Spin-Then-Futex Synchronization:** Workers spin up to `SPIN_LIMIT` (200,000 iterations) testing `tp_gen` before sleeping on a private futex (`FUTEX_WAIT_PRIVATE`). This yields zero kernel syscall overhead during active token generation, and zero idle CPU burn when paused [shared/threads.asm:10-11, 25, 126-147]().
* **Deterministic Partitioning:** Uses ceiling-balanced static partitioning to divide workload rows or attention heads evenly across threads (`1..64T`), ensuring bit-for-bit identical numerical outputs regardless of core count [shared/threads.asm:12-13, 161-180]().

```mermaid
graph TD
    sub5["Natural Language Space"] --> |"Thread Pool Initialization"| sub6["Code Entity Space"]
    sub6 --> A["tp_init(uint64 n_threads)"]
    A --> B["sys_mmap_anon()"]
    B --> C["SYS_clone(CLONE_THREAD_FLAGS)"]
    C --> D[".worker_entry"]
    D --> E["tp_gen Latching"]
    E --> F["tp_done_arr[tid * 64] Release Store"]

    sub 1 [Sources: shared/threads.asm:47-234]
```
> Diagram 1: Bridging Natural Language thread pool bootstrapping to code entities in `shared/threads.asm`.

Sources: `[shared/threads.asm:1-240]()`

---

## 2. Thread Pool API & Dispatch Flow

The thread pool exposes four primary global routines for initialization, shutdown, and parallel compute dispatch.

```mermaid
graph TD
    title "Worker Execution & Job Dispatch Flow"
    subgraph "Worker Loop"
        A["tp_worker_wait"] --> B{"spin_lp: tp_gen != my_gen?"}
        B -->|Yes| C[".got_job"]
        B -->|No| D{"Exceeded SPIN_LIMIT?"}
        D -->|No| E["pause instruction"] --> B
        D -->|Yes| F["SYS_futex FUTEX_WAIT_PRIVATE"] --> A
        C --> G["Calculate Balanced Row Slice [r0, r1)"]
        G --> H{"FAST_Q8 Attention or Matmul?"}
        H -->|Matmul| I["matmul_q8_0_range()"]
        H -->|Attention| J["gqa_attn_range()"]
        I --> K["Write TSO Release Store to tp_done_arr[tid * 64]"]
        J --> K
        K --> A
    end

    Sources: [shared/threads.asm:120-234]()
```
> Diagram 2: Worker thread execution state machine and job dispatch loop.

### Key Functions
* `tp_init`: Clamps requested thread counts to `[1, MAX_THREADS]`, initializes generation counters, clears `tp_done_arr` slots, and spawns worker threads with individual isolated stacks [shared/threads.asm:44-115]().
* `tp_shutdown`: Signals worker termination (`tp_stop`), wakes sleeping workers via futex, and cleans up resources [shared/threads.asm:242-280]().
* `tp_matmul_q8_0`: Dispatches parallel quantized matrix multiplication jobs by incrementing `tp_gen` and broadcasting work parameters (`tp_M`, `tp_K`, `tp_W`, `tp_x`, `tp_out`) [shared/threads.asm:281-340]().
* `tp_gqa_attn`: Dispatches parallel Grouped-Query Attention head computation ranges across workers [shared/threads.asm:341-439]().

Sources: `[shared/threads.asm:44-439]()`

---

## 3. Raw Linux Syscalls & String Formatting (`shared/syscalls.asm`)

`shared/syscalls.asm` implements direct system call wrappers and lightweight parsing/formatting utilities without standard C library dependencies [shared/syscalls.asm:1-4]().

### File & Memory Management Wrappers
* **`sys_openat_ro` / `sys_openat_wr`:** Wraps `SYS_openat` using `AT_FDCWD` for reading model `.asmbin` files or writing outputs [shared/syscalls.asm:31-55]().
* **`sys_mmap_file` / `sys_mmap_anon`:** Wraps `SYS_mmap` for mapping weight files (`MAP_PRIVATE`, `PROT_READ`) and allocating zeroed anonymous private memory arenas (`PROT_RW`, `MAP_PRIV_ANON`) [shared/syscalls.asm:74-102]().
* **`sys_write_all`:** Implements reliable buffered writing with partial-write and `EINTR` retry loops [shared/syscalls.asm:112-148]().
* **`sys_clock_ns`:** Queries `SYS_clock_gettime` with `CLOCK_MONOTONIC` to return high-resolution nanosecond timestamps for benchmarking [shared/syscalls.asm:150-164]().

```mermaid
graph TD
    sub7["Natural Language Space"] --> |"System Call & Formatting API"| sub8["Code Entity Space"]
    sub8 --> W1["sys_openat_ro / sys_openat_wr"]
    sub8 --> W2["sys_mmap_file / sys_mmap_anon"]
    sub8 --> W3["sys_write_all"]
    sub8 --> W4["sys_clock_ns"]
    sub8 --> W5["parse_u64 / parse_f32"]
    sub8 --> W6["write_u64 / write_f64_2dp"]

    Sources: [shared/syscalls.asm:13-30]()
```
> Diagram 3: Mapping operating system and formatting requirements to `shared/syscalls.asm` global routines.

### String & Parsing Helpers
* **String Operations:** `str_len` calculates null-terminated string lengths; `str_eq` compares two strings character-by-character [shared/syscalls.asm:174-206]().
* **Parsing Utilities:** `parse_u64` and `parse_f32` convert ASCII character streams into numerical representations [shared/syscalls.asm:211-224]().
* **Formatting Helpers:** `write_cstr`, `write_u64`, and `write_f64_2dp` format and output integers and floating-point numbers directly to file descriptors.

Sources: `[shared/syscalls.asm:1-371]()`

---

# Page: BPE Tokenizer

# BPE Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/export_weights.py](scripts/export_weights.py)
- [shared/tokenizer.asm](shared/tokenizer.asm)

</details>



## Purpose and Scope

This page documents the low-level byte-pair encoding (BPE) tokenizer implementation residing in `shared/tokenizer.asm`, alongside its corresponding weight export and serialization pipeline in `scripts/export_weights.py`. The tokenizer operates entirely in pure x86-64 assembly with zero heap allocations and zero libc dependencies, parsing pre-built Fibonacci-hashed merge tables directly from the mmap'd `.asmbin` model file.

Sources: [shared/tokenizer.asm:1-6](), [scripts/export_weights.py:1-13]()

---

## 1. Tokenizer Data Structures & Export Pipeline

During the model export phase, `scripts/export_weights.py` constructs a packed binary tokenizer blob embedded into the `.asmbin` header structure. This structure consists of three primary components:
1. **`byte_to_tok` Mapping Table**: An array of 256 `uint32` values mapping raw UTF-8 byte values (`0..255`) to their corresponding single-byte base token IDs [scripts/export_weights.py:132-133]().
2. **Raw Token Text Buffer**: Decoded UTF-8 byte strings for every token ID (`0..vocab_size-1`) addressed via a `tok_offsets` index table [scripts/export_weights.py:135-154]().
3. **Fibonacci-Hashed Merge Table**: An open-addressing hash table of size $2^{19}$ (`HT_SIZE = 524,288`) storing BPE merge rules [scripts/export_weights.py:30-34](). Each 16-byte entry contains a 64-bit key (`(token_a << 32) | token_b`), a 32-bit `merged_id`, and a 32-bit merge `rank` (with `0xFFFFFFFF` indicating an empty slot) [scripts/export_weights.py:156-160]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TXT["RawTextPrompt"]
    end
    subgraph "CodeEntitySpace"
        PY["scripts/export_weights.py:build_tokenizer_blob"]
        ASM["shared/tokenizer.asm:tok_encode_bpe"]
        BIN["AsmBinFile"]
        B2T["CTX_B2T_PTR"]
        HT["CTX_HT_PTR"]
    end
    TXT -->| "Input" | ASM
    PY -->| "Serializes" | BIN
    BIN -->| "mmap runtime" | B2T
    BIN -->| "mmap runtime" | HT
    B2T --> ASM
    HT --> ASM
```

Sources: [scripts/export_weights.py:121-191](), [shared/tokenizer.asm:42-46]()

---

## 2. BPE Encoding Algorithm (`tok_encode_bpe`)

The core encoding function `tok_encode_bpe` translates a raw text byte string into an array of token IDs [shared/tokenizer.asm:24-142](). It accepts input parameters via registers: `rdi` (`text`), `rsi` (`len`), `rdx` (`out_toks`), and `rcx` (`max_toks`), returning the total token count in `rax` [shared/tokenizer.asm:24-25]().

The algorithm proceeds in two phases:
1. **Base Token Mapping**: Iterates over each byte of the input text, fetching its single-byte base token ID from `byte_to_tok` and populating the output token buffer [shared/tokenizer.asm:49-58]().
2. **Greedy Merge Loop**: Iteratively scans adjacent token pairs, computes their Fibonacci hash key, probes the open-addressing merge table, identifies the pair with the lowest merge `rank`, applies the merge, and shifts the remaining sequence [shared/tokenizer.asm:60-127]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        START["shared/tokenizer.asm:tok_encode_bpe"]
        MAP["MapBytesToTokens: .map_lp"]
        LOOP["BPE Merge Loop: .bpe_loop"]
        HASH["Fibonacci Hash & Probe: .probe_lp"]
        MERGE["Apply Best Merge: .shift_lp"]
        RET["Return Token Count"]
    end
    START --> MAP
    MAP --> LOOP
    LOOP -->| "Scan pairs" | HASH
    HASH -->| "Lowest rank found" | MERGE
    MERGE --> LOOP
    LOOP -->| "No pairs left" | RET
```

Sources: [shared/tokenizer.asm:24-142]()

---

## 3. Chat Template Assembly (`tok_build_chat_prompt`)

To support structured conversational interactions (specifically for Qwen3 chat formats), `tok_build_chat_prompt` wraps raw prompt strings with special control tokens [shared/tokenizer.asm:143-216](). 

Depending on `raw_mode` and `think_mode` flags, it inserts:
- `<|im_start|>`, `user`, and newline tokens [shared/tokenizer.asm:177-180]()
- The encoded user message tokens [shared/tokenizer.asm:183-187]()
- `<|im_end|>`, `<|im_start|>`, `assistant`, and newline tokens [shared/tokenizer.asm:190-196]()
- Optional thinking tags (`\n\n`) if `think_mode` is disabled [shared/tokenizer.asm:198-205]()

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ENTRY["shared/tokenizer.asm:tok_build_chat_prompt"]
        RAW{"raw_mode != 0"}
        ENCREF["tok_encode_bpe"]
        CHAT["Insert IM_START / USER tags"]
        ASSIST["Insert IM_END / ASSISTANT tags"]
        THINK{"think_mode == 0"}
        ADDTHINK["Insert THINK tags"]
        DONE["Return Total Tokens"]
    end
    ENTRY --> RAW
    RAW -->| "Yes" | ENCREF
    RAW -->| "No" | CHAT
    CHAT --> ENCREF
    ENCREF --> ASSIST
    ASSIST --> THINK
    THINK -->| "Yes" | ADDTHINK
    THINK -->| "No" | DONE
    ADDTHINK --> DONE
    ENCREF --> DONE
```

Sources: [shared/tokenizer.asm:143-216]()

---

## 4. Token Decoding & Standard Output

Token string representations can be written directly to standard output via `tok_write_stdout`, which looks up a token ID in the mmap'd token offset table and invokes raw Linux system write calls [shared/tokenizer.asm:218-236]().

Sources: [shared/tokenizer.asm:218-236]()

---

# Page: Phase 1: Qwen3 Linux Inference Engine

# Phase 1: Qwen3 Linux Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-qwen3-inference/README.md](01-qwen3-inference/README.md)
- [01-qwen3-inference/main.asm](01-qwen3-inference/main.asm)

</details>



Phase 1 delivers a complete, high-performance inference engine for **Qwen/Qwen3-0.6B** written entirely in pure x86-64 NASM assembly for Linux [01-qwen3-inference/README.md:1-3] (`build/asm-llm`). Weighing only **14,712 bytes** as a stripped static ELF binary (`FAST_Q8=1`), the engine requires zero runtime dependencies—no `libc`, no `libm`, no dynamic linkers, and no shared libraries [01-qwen3-inference/README.md:5-6]. It implements the full Qwen3 architecture including Grouped-Query Attention (GQA), per-head QK-Norm, NeoX RoPE, SwiGLU MLP, an in-assembly BPE tokenizer, and a zero-libc thread pool [01-qwen3-inference/README.md:7-9].

```mermaid
graph TD
    A["User Command Line / CLI Flags"] --> B["_start (01-qwen3-inference/main.asm:41)"]
    B --> C["model_init (01-qwen3-inference/main.asm:33)"]
    B --> D["transformer_forward (01-qwen3-inference/main.asm:35)"]
    D --> E["argmax_f32 / sample_top_p (01-qwen3-inference/main.asm:27-28)"]
    E --> F["tok_write_stdout (01-qwen3-inference/main.asm:32)"]
```
Sources: [01-qwen3-inference/README.md:1-10](), [01-qwen3-inference/main.asm:27-41]()

---

## 3.1 CLI and Main Program Flow

The entrypoint `_start` parses command-line arguments directly from the Linux stack, allocating and configuring global options (`opt_model`, `opt_prompt`, `opt_max_tok`, `opt_threads`, `opt_ctx_len`, sampling flags) before initializing the execution environment [01-qwen3-inference/main.asm:41-270]. It memory-maps (`mmap()`) the `.asmbin` model weights, initializes the worker thread pool via `tp_init`, runs tokenization and prefill, and enters the token-by-token generation loop.

For comprehensive details on argument parsing logic, error checking, prefill/decode dispatch, logits dumping, and sampling flag handling, see [CLI and Main Program Flow](#3.1).

Sources: [01-qwen3-inference/README.md:109-128](), [01-qwen3-inference/main.asm:41-270]()

---

## 3.2 .asmbin Model Format & Weight Export

Model weights and tokenizer data are packaged into a custom `.asmbin` format designed for zero-copy `mmap()` operations with strict 64-byte alignment [01-qwen3-inference/README.md:44-48]. The file begins with a 128-byte header specifying dimensions, magic numbers, flags, and section offsets, followed by tokenizer lookup blobs, merge tables, and Q8_0 quantized weight tensors [01-qwen3-inference/README.md:131-137].

```mermaid
graph TD
    A["Hugging Face safetensors & tokenizer.json"] --> B["scripts/export_weights.py"]
    B --> C["128-byte Header & .asmbin Blob"]
    C --> D["mmap in inference engine"]
    D --> E["Q8_0 Quantized Tensors & Tokenizer Hash Table"]
```
Sources: [01-qwen3-inference/README.md:44-60](), [01-qwen3-inference/README.md:131-137]()

For full specifications of the header layout, v1/v2 scale formatting, and the offline Python conversion pipeline, see [.asmbin Model Format & Weight Export](#3.2).

Sources: [01-qwen3-inference/README.md:44-60](), [01-qwen3-inference/README.md:131-137]()

---

## 3.3 Chat Mode & KV-Cache Sessions

In interactive chat mode (`--chat`), the engine opens a persistent multi-turn REPL using raw Linux `read()` and `write()` syscalls [01-qwen3-inference/README.md:118]. It preserves the KV-cache across conversational turns, handles prompt templates, and supports runtime control commands such as `/clear`, `/think`, `/nothink`, and `/quit` while tracking token consumption (`ctx=X/2048`) [01-qwen3-inference/README.md:118].

For complete details on REPL command parsing, context window management, and Qwen3 reasoning mode handling, see [Chat Mode & KV-Cache Sessions](#3.3).

Sources: [01-qwen3-inference/README.md:118-119]()

---

# Page: CLI and Main Program Flow

# CLI and Main Program Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-qwen3-inference/README.md](01-qwen3-inference/README.md)
- [01-qwen3-inference/main.asm](01-qwen3-inference/main.asm)

</details>



## Overview and Scope

This page documents the command-line interface (CLI) argument parsing, initialization sequence, memory-mapping (`mmap`) of `.asmbin` model weights, and the core prefill/decode generation loop implemented in `01-qwen3-inference/main.asm`. The inference engine is written entirely in pure x86-64 NASM assembly for Linux, utilizing zero `libc`, `libm`, or dynamic linkers [01-qwen3-inference/README.md:1-6]().

Sources: `[01-qwen3-inference/README.md:1-6](), [01-qwen3-inference/main.asm:1-6]()`

---

## CLI Argument Parsing Architecture

The entry point `_start` inspects the initial Linux x86-64 stack layout where `[rsp]` holds `argc` and `[rsp+8]` points to `argv[0]` [01-qwen3-inference/main.asm:41-44](). The stack is 16-byte aligned before entering option parsing [01-qwen3-inference/main.asm:45]().

Default configuration values are initialized in registers and data segments before iterating through `argv[1]` to `argv[argc-1]` [01-qwen3-inference/main.asm:47-68](). String comparisons use `str_eq`, and numeric parameters are parsed using `parse_u64` or `parse_f32` [01-qwen3-inference/main.asm:19-22, 75-266]().

```mermaid
graph TD
    A["_start"] --> B["AlignStack opt_mask=-16"]
    B --> C["InitDefaults opt_max_tok=128 opt_threads=32 opt_ctx_len=2048"]
    C --> D["ParseArgLoop argv[rbx]"]
    D --> E{"Match Flag?"}
    E -->|"-m"| F["Set opt_model"]
    E -->|"-p"| G["Set opt_prompt, opt_has_prompt=1"]
    E -->|"-n"| H["ParseU64 opt_max_tok"]
    E -->|"-t"| I["ParseU64 opt_threads"]
    E -->|"-c"| J["ParseU64 opt_ctx_len"]
    E -->|"--chat"| K["Set opt_chat=1"]
    E -->|"--temp"| L["ParseF32 opt_temp"]
    E -->|"--dump-logits"| M["Set opt_dump_logits"]
    E -->|End| N["model_init()"]
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    K --> D
    L --> D
    M --> D
```
*Figure 1: CLI Argument Parsing and Initialization Flow*

Sources: `[01-qwen3-inference/main.asm:39-270]()`

### Supported CLI Flags

The parser handles the following options as defined in the runtime CLI reference:

| Flag | Default | Description |
|---|---:|---|
| `-m <path>` | *(required)* | Path to `.asmbin` weight file [01-qwen3-inference/README.md:113]() |
| `-p <text>` | built-in | User prompt (UTF-8) [01-qwen3-inference/README.md:114]() |
| `-n <int>` | `128` | Maximum generated tokens [01-qwen3-inference/README.md:115]() |
| `-t <int>` | `32` | Worker thread count (`clone()` + `futex()` pool) [01-qwen3-inference/README.md:116]() |
| `-c <int>` | `2048` | KV-cache context length [01-qwen3-inference/README.md:117]() |
| `--chat` | off | Interactive multi-turn chat REPL [01-qwen3-inference/README.md:118]() |
| `--think` | off | Enable Qwen3 reasoning mode [01-qwen3-inference/README.md:119]() |
| `--raw` | off | Skip chat template, encode raw bytes [01-qwen3-inference/README.md:120]() |
| `--tokens <csv>` | none | Feed comma-separated token IDs directly [01-qwen3-inference/README.md:121]() |
| `--temp <float>` | `0.0` | Sampling temperature (`0.0` = greedy argmax) [01-qwen3-inference/README.md:122]() |
| `--topp <float>` | `0.95` | Nucleus (top-p) sampling threshold [01-qwen3-inference/README.md:123]() |
| `--seed <uint>` | `42` | PRNG seed for sampling [01-qwen3-inference/README.md:124]() |
| `--dump-logits <path>` | none | Dump final prefill logits to file [01-qwen3-inference/README.md:125]() |

Sources: `[01-qwen3-inference/README.md:111-128](), [01-qwen3-inference/main.asm:75-266]()`

---

## Model Initialization and Memory Mapping (`mmap`)

Once arguments are validated, `model_init` is invoked to map the `.asmbin` file into memory [01-qwen3-inference/main.asm:33](). 

The engine expects a 64-byte aligned file layout featuring a 128-byte header (`HDR_VERSION`, model dimensions, and section offsets) followed by quantized weight tensors and tokenizer merge tables [01-qwen3-inference/README.md:133-136](). The binary format supports both legacy v1 FP32 scales and compact v2 IEEE-754 FP16 block scales, auto-detected via header flags [01-qwen3-inference/README.md:60, 131-135]().

Sources: `[01-qwen3-inference/README.md:60-136](), [01-qwen3-inference/main.asm:33]()`

---

## Prefill and Decode Generation Loop

After weight loading and prompt tokenization (via `tok_build_chat_prompt`) [01-qwen3-inference/main.asm:31](), the execution enters the prefill and token generation loop.

```mermaid
graph TD
    A["ModelInit & TokenizePrompt"] --> B["PrefillPass transformer_forward"]
    B --> C{"DumpLogits Specified?"}
    C -->|Yes| D["WriteLogitsToFile"]
    C -->|No| E["DecodeLoop"]
    D --> E
    E --> F["transformer_forward single token"]
    F --> G{"Temperature == 0.0?"}
    G -->|Yes| H["argmax_f32"]
    G -->|No| I["sample_top_p xorshift64*"]
    H --> J["tok_write_stdout / Check EOS"]
    I --> J
    J --> K{"Max Tokens Reached or EOS?"}
    K -->|No| E
    K -->|Yes| L["tp_shutdown & exit"]
```
*Figure 2: Prefill and Generation Execution Pipeline*

Sources: `[01-qwen3-inference/main.asm:27-36]()`

During prefill, the prompt tokens are processed in batch through `transformer_forward` [01-qwen3-inference/main.asm:35](). Subsequent iterations handle single token generation iteratively updating the KV-cache.

Sources: `[01-qwen3-inference/main.asm:35]()`

---

## Sampling Flags and Logits Dumping

Token selection logic branches based on the configured temperature (`opt_temp`) [01-qwen3-inference/main.asm:62, 175-187](). 
* If `opt_temp == 0.0`, the engine executes `argmax_f32` to select the highest probability token [01-qwen3-inference/main.asm:27, 62]().
* If `opt_temp > 0.0`, sampling relies on `sample_top_p` combined with an xorshift64* PRNG seeded via `opt_rng` [01-qwen3-inference/main.asm:28, 65, 189-219]().

If `--dump-logits <path>` is supplied, the final prefill logits vector (`[vocab_size]` FP32) is serialized directly to the target file before token generation begins [01-qwen3-inference/README.md:125(), 01-qwen3-inference/main.asm:221-232]().

Sources: `[01-qwen3-inference/README.md:125](), [01-qwen3-inference/main.asm:27-28, 62-65, 175-232]()`

---

# Page: .asmbin Model Format & Weight Export

# .asmbin Model Format & Weight Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/export_weights.py](scripts/export_weights.py)
- [shared/constants.inc](shared/constants.inc)

</details>



## Purpose & Scope

The `.asmbin` file format is a custom, zero-dependency binary model container designed to be directly mapped into memory via `mmap()` by the pure x86-64 `llm.asm` inference engine. By serializing weights into a pre-quantized, 64-byte aligned format with a fixed 128-byte header, the inference runtime eliminates the need for dynamic weight parsing, tensor dictionary lookups, or runtime dequantization overhead during startup. 

This page details the 128-byte header structure, section offsets, the v1 (FP32) versus v2 (FP16) scale formats for Q8_0 quantized matrices, the embedded tokenizer blob structure, and the Python-based export pipeline implemented in `scripts/export_weights.py`.

Sources: `scripts/export_weights.py:1-13`(), `shared/constants.inc:1-4`()

---

## 128-Byte Header Layout

The `.asmbin` file begins with a fixed 128-byte header (`HDR_MAGIC` through `HDR_FILE_SIZE`) that defines model hyperparameters, configuration flags, and absolute file offsets for the tokenizer, embedding weights, transformer layers, and final RMSNorm.

| Offset | Size (Bytes) | Constant Name | Field Description |
| :--- | :--- | :--- | :--- |
| `0` | 4 | `HDR_MAGIC` | Magic bytes: `0x4C4D5341` (`"ASML"`) |
| `4` | 4 | `HDR_VERSION` | Format version (`1` for v1, `2` for v2) |
| `8` | 4 | `HDR_DIM` | Transformer hidden dimension ($d_{model}$) |
| `12` | 4 | `HDR_HIDDEN_DIM` | MLP intermediate dimension |
| `16` | 4 | `HDR_N_LAYERS` | Number of transformer layers |
| `20` | 4 | `HDR_N_HEADS` | Number of query attention heads |
| `24` | 4 | `HDR_N_KV_HEADS` | Number of Key/Value attention heads (GQA) |
| `28` | 4 | `HDR_HEAD_DIM` | Dimension per attention head ($d_{head}$) |
| `32` | 4 | `HDR_VOCAB_SIZE` | Tokenizer vocabulary size |
| `36` | 4 | `HDR_MAX_SEQ_LEN` | Maximum sequence length (context window) |
| `40` | 4 | `HDR_RMS_EPS` | RMSNorm epsilon value (IEEE-754 float32) |
| `44` | 4 | `HDR_ROPE_THETA` | RoPE base frequency theta (IEEE-754 float32) |
| `48` | 4 | `HDR_EOS_1` | Primary End-Of-Sequence token ID |
| `52` | 4 | `HDR_EOS_2` | Secondary End-Of-Sequence token ID |
| `56` | 4 | `HDR_HT_MASK` | Tokenizer hash table bitmask (`HT_SIZE - 1`) |
| `60` | 4 | `HDR_FLAGS` | Bitfield flags (`HDR_FLAG_TIED_EMB`, `HDR_FLAG_QK_NORM`, `HDR_FLAG_FP16_SCALES`) |
| `64` | 8 | `HDR_OFF_TOKENIZER` | Byte offset to tokenizer blob |
| `72` | 8 | `HDR_OFF_EMBED` | Byte offset to token embedding table |
| `80` | 8 | `HDR_OFF_LAYERS` | Byte offset to the start of transformer layers array |
| `88` | 8 | `HDR_LAYER_STRIDE` | Byte stride between consecutive transformer layers |
| `96` | 8 | `HDR_OFF_FINAL_NORM` | Byte offset to final RMSNorm weights |
| `104` | 8 | `HDR_FILE_SIZE` | Total file size in bytes |
| `112` | 16 | — | Reserved padding (zero-filled to 128 bytes) |

Sources: `shared/constants.inc:41-71`()

---

## Q8_0 Per-Row Split Quantization & Scale Formats

All weight matrices (except norms and embeddings) are quantized using a per-row split Q8_0 format. For a matrix of shape $[M, K]$ where $K$ is a multiple of 32, each row is quantized independently into blocks of 32 elements. Symmetric int8 quantization maps float values into the range $[-127, 127]$.

Each row of $K$ elements is laid out contiguously as:
1. **Quantized Weights**: $K$ bytes of `int8` values.
2. **Scales**: $K / 32$ scale values, where scale precision depends on the format version:
   - **v1 (`--scale-dtype fp32`)**: $K / 32 \times 4$ bytes using IEEE-754 single-precision float (`fp32`).
   - **v2 (`--scale-dtype fp16`)**: $K / 32 \times 2$ bytes using half-precision float (`fp16`).

Every row's total byte stride is padded to be an exact multiple of 64 bytes to ensure strict 32-byte and 64-byte memory alignment for AVX2 load instructions (`vmovdqa`, `vmovdqu`).

Sources: `scripts/export_weights.py:6-13`(), `scripts/export_weights.py:91-119`()

---

## Tokenizer Blob Internal Structure

The tokenizer blob is stored at the absolute file offset specified by `HDR_OFF_TOKENIZER`. It contains four contiguous sub-sections aligned for direct pointer casting:

```
[ Byte-to-Token Map (1024 B) ] -> [ Offset Array ((vocab_size + 1) * 4 B) ] -> [ Raw Token Bytes ] -> [ Fibonacci Hash Merge Table ]
```

1. **Byte-to-Token Map (`TOKH_OFF_B2T`, 1024 bytes)**: An array of 256 `uint32` token IDs mapping raw UTF-8 byte values (`0..255`) to their corresponding single-byte token IDs.
2. **Token Offsets (`TOKH_OFF_OFFSETS`, `(vocab_size + 1) * 4` bytes)**: An array of `uint32` indices marking the start and end byte offsets of each token's raw string within the token bytes chunk.
3. **Token Byte Strings (`TOKH_OFF_BYTES`, variable length)**: A contiguous buffer containing the raw UTF-8 byte sequences for all vocabulary tokens concatenated together.
4. **Merge Hash Table (`TOKH_OFF_HT`, fixed size)**: An open-addressing hash table used for fast BPE merge lookup during tokenization. It contains `HT_SIZE` slots (`524,288` entries, where `HT_BITS = 19`). Each slot is a 16-byte record:
   - `uint64 key`: Packed merge pair `(id_a << 32) | id_b`.
   - `uint32 merged_id`: The resulting token ID of the merge.
   - `uint32 rank`: The BPE merge priority rank (`0xFFFFFFFF` indicates an empty slot).
   - Collision resolution uses linear probing hashed via Fibonacci multiplication (`FIB_MULT = 0x9E3779B97F4A7C15`).

Sources: `scripts/export_weights.py:30-33`(), `scripts/export_weights.py:121-191`(), `shared/constants.inc:72-84`()

---

## `scripts/export_weights.py` Pipeline

The export script transforms HuggingFace-compatible safetensors weights and HuggingFace `tokenizer.json` files into a single `.asmbin` container.

### Pipeline Data Flow

```mermaid
graph TD
    A["SafetensorsBF16Weights"] -->|load_safetensors_header| B["PyTorchTensorBuffers"]
    C["TokenizerJSON"] -->|build_tokenizer_blob| D["TokenizerBlobBytes"]
    B -->|quantize_matrix_q8_0_row_split| E["Q8_0RowSplitMatrices"]
    D --> F["BinaryPackaging"]
    E --> F
    F -->|write_128_byte_header| G["AsmBinModelFile"]

    sub:Sources["Sources: scripts/export_weights.py:64-191"]
```
Sources: `scripts/export_weights.py:64-191`()

### Code Entity Association Diagram

```mermaid
graph TD
    sub:PythonExporter["Python Exporter (scripts/export_weights.py)"] -->|parses| sub:Safetensors["load_safetensors_header() & read_tensor_f32()"]
    sub:PythonExporter -->|quantizes| sub:Quantizer["quantize_matrix_q8_0_row_split()"]
    sub:PythonExporter -->|serializes tokenizer| sub:TokenizerBuilder["build_tokenizer_blob()"]
    sub:AsmRuntime["Assembly Runtime (shared/constants.inc)"] -->|defines header layout| sub:HeaderConsts["HDR_MAGIC & HDR_OFF_TOKENIZER"]
    sub:AsmRuntime -->|defines context struct| sub:CtxStruct["g_ctx (CTX_MMAP_BASE & CTX_EMB_PTR)"]

    sub:Sources["Sources: scripts/export_weights.py:1-191, shared/constants.inc:41-157"]
```
Sources: `scripts/export_weights.py:1-191`(), `shared/constants.inc:41-157`()

---

## Key Functions & Classes in Export Script

- `load_safetensors_header(path: str)`: Parses the 8-byte little-endian JSON header length followed by the JSON metadata string from a `.safetensors` file [scripts/export_weights.py:64-69]().
- `read_tensor_f32(f, hdr, data_offset, name)`: Extracts a tensor by name, handling `BF16` (bit-shifting `uint16` to `float32`), `F32`, and `F16` dtypes into standard single-precision NumPy arrays [scripts/export_weights.py:72-89]().
- `quantize_matrix_q8_0_row_split(w, scale_dtype)`: Reshapes an `[M, K]` float32 matrix into blocks of 32, computes per-block absolute maxima, scales to `[-127, 127]`, converts scales to FP16 or FP32, and packs rows contiguously with 64-byte stride alignment [scripts/export_weights.py:91-119]().
- `build_tokenizer_blob(tok_json_path, vocab_size)`: Constructs the byte-to-token array, raw token text chunks, offset pointer arrays, and the Fibonacci-hashed BPE merge table [scripts/export_weights.py:121-191]().

Sources: `scripts/export_weights.py:64-191`()

---

# Page: Chat Mode & KV-Cache Sessions

# Chat Mode & KV-Cache Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-qwen3-inference/README.md](01-qwen3-inference/README.md)
- [01-qwen3-inference/main.asm](01-qwen3-inference/main.asm)

</details>



This page documents the multi-turn chat REPL implementation in Phase 1 (`01-qwen3-inference`), detailing interactive REPL control flow, command processing (`/clear`, `/think`, `/nothink`, `/quit`), KV-cache context accounting via `g_chat_pos`, and dynamic reasoning token management.

---

## 1. Interactive REPL Architecture & Syscall Loop

When `--chat` is enabled at startup (`[01-qwen3-inference/README.md:118]()`), the inference engine enters an interactive loop instead of performing a single-shot generation. Bypassing standard `libc` entirely, the REPL reads user prompts from standard input using raw Linux `read` syscalls (`sys_read`) and streams generated output directly to standard output via `sys_write_all` (`[01-qwen3-inference/README.md:9()`, `[01-qwen3-inference/main.asm:16]`).

The REPL maintains persistent KV-cache state across turns. Rather than resetting the sequence cache when a new prompt is submitted, the token offset tracker `g_chat_pos` retains the length of the conversation history. New user utterances are tokenized, formatted with the Qwen3 chat template, appended to the active token stream, and processed by the transformer forward pass using cached keys and values from prior turns.

```mermaid
graph TD
    A["_start"] --> B["model_init"]
    B --> C["tp_init"]
    C --> D["REPL_Prompt_Loop"]
    D --> E["Sys_Read_Stdin"]
    E --> F{"Check_REPL_Command"}
    F -- "/clear" --> G["Reset_g_chat_pos"]
    F -- "/think" --> H["Enable_Think_Mode"]
    F -- "/nothink" --> I["Disable_Think_Mode"]
    F -- "/quit" --> J["tp_shutdown & Exit"]
    F -- "User Text" --> K["tok_build_chat_prompt"]
    K --> L["transformer_forward"]
    L --> M["Sampling_Loop"]
    M --> N["Sys_Write_Stdout"]
    N --> D

    subclassDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Control flow graph of the interactive REPL and system call loop.*

Sources: [`01-qwen3-inference/README.md:118-118`]() [`01-qwen3-inference/main.asm:16-36`]()

---

## 2. Chat Commands & Prompt Templating

The REPL intercepts input strings before tokenization to evaluate interactive control commands. If an input line matches a designated command prefix, execution branches to the corresponding state modification routine:

*   `/clear`, `/new`, `/reset`: Resets `g_chat_pos` to `0`, effectively wiping the KV-cache history and starting a fresh conversation session (`[01-qwen3-inference/README.md:118]()`).
*   `/think`: Sets the active reasoning flag (`opt_think = 1`), causing the chat template builder to inject Qwen3 thinking tags (`` XML-style tags. The inference engine processes these reasoning tokens through the standard generation loop identically to standard output, relying on raw `write()` system calls to stream both internal reasoning steps and final responses to stdout without buffering (`[01-qwen3-inference/README.md:8()`).

Sources: [`01-qwen3-inference/README.md:8-119`]() [`01-qwen3-inference/main.asm:54-150`]()

---

# Page: Phase 2: Bare-Metal OS

# Phase 2: Bare-Metal OS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/README.md](02-baremetal-os/README.md)
- [02-baremetal-os/kernel.asm](02-baremetal-os/kernel.asm)

</details>



This page provides a high-level overview of Phase 2 of the `llm.asm` codebase: a standalone, bootable x86-64 Multiboot 1 operating system kernel occupying roughly 24 KB (`~24.252` bytes stripped) that executes **Qwen/Qwen3-0.6B** directly on hardware or KVM. This implementation requires no underlying OS, no C runtime, no Rust, and no `libc`, booting in under 100 ms to an interactive multi-turn chat REPL or batch prompt.

For detailed technical breakdowns, see the child pages:
- [Boot & Long Mode Entry](#4.1)
- [SMP & Lock-Free Thread Pool](#4.2)
- [Kernel Main & Runtime Memory](#4.3)
- [Device Drivers (VGA, Serial, Keyboard, ACPI)](#4.4)
- [Booting & ISO Packaging](#4.5)

---

## Architecture Overview

The bare-metal kernel is structured as a pipeline that transitions from a 32-bit Multiboot loader environment into a fully populated 64-bit multi-core SMP environment running vectorized neural network kernels directly against physical memory.

```mermaid
graph TD
    sub5["Hardware / QEMU KVM"] -->|Multiboot 1| boot["boot.asm"]
    boot -->|Long Mode 64-bit| kernel["kernel.asm"]
    kernel -->|MADT Discovery| smp["smp.asm"]
    kernel -->|Arena Allocation| runtime["runtime.asm"]
    kernel -->|VGA/COM1/PS2| drivers["drivers.asm"]
    smp -->|Spin-Barrier Work| tp["ThreadPool"]
    runtime -->|Zero-Copy .asmbin| model["Transformer Forward"]
```
*Sources: [02-baremetal-os/boot.asm:1-50](), [02-baremetal-os/kernel.asm:1-50](), [02-baremetal-os/smp.asm:1-40]()*

---

## 4.1. Boot & Long Mode Entry

The boot sequence begins in `02-baremetal-os/boot.asm`, which exposes a standard Multiboot 1 header recognized by bootloaders such as GRUB, QEMU `-kernel`, and ISO hybrid boot images. The entry stub builds temporary 4 KiB page tables mapping identity and higher-half regions with 2 MiB huge pages, enables PAE and Long Mode in `CR4` and `EFER`, and jumps into 64-bit code. It also sets up a temporary Interrupt Descriptor Table (IDT), configures control registers for AVX/AVX-512 extensions (`CR0.MP`, `CR4.OSFXSR`, `CR4.OSXMMEXCPT`), and loads a 64-bit Global Descriptor Table (GDT).

The linker script `02-baremetal-os/linker.ld` defines the precise memory layout, placing the Multiboot header at the start of the `.text` section, bundling read-only data into `.rodata`, and aligning uninitialized zero-fill structures into `.bss` (`NOBITS`), producing a compact ELF executable stripped of dynamic section headers.

For details, see [Boot & Long Mode Entry](#4.1).

Sources: `02-baremetal-os/boot.asm`, `02-baremetal-os/linker.ld`

---

## 4.2. SMP & Lock-Free Thread Pool

Symmetric Multiprocessing (SMP) initialization is orchestrated by `02-baremetal-os/smp.asm`. The kernel parses the ACPI Multiple APIC Description Table (MADT) to discover local APIC IDs for all available application processors (APs). It copies a 16-bit real-mode bootstrap trampoline to low memory (`0x8000`), broadcasts an INIT-SIPI-SIPI Inter-Processor Interrupt sequence, and synchronizes AP startup.

Once online, APs enter a lock-free spin-barrier loop waiting for work dispatch items. During transformer forward passes, matrix multiplication (`matmul`) and multi-head attention blocks distribute row chunks across all online cores (`g_smp_online_cpus`) using zero-overhead atomic primitives and spinlocks, maximizing AVX2/FMA execution efficiency across up to 32 vCPUs.

For details, see [SMP & Lock-Free Thread Pool](#4.2).

Sources: `02-baremetal-os/smp.asm`

---

## 4.3. Kernel Main & Runtime Memory

The primary control flow resides in `02-baremetal-os/kernel.asm`, which initializes hardware subsystems, validates Multiboot magic numbers, parses the kernel command line (`opt_prompt_buf`, `opt_max_tok`, `opt_ctx_len`), binds the `.asmbin` model file zero-copy from RAM, prints the color boot banner, and enters either batch prompt execution or the interactive REPL console.

Memory management is handled by `02-baremetal-os/runtime.asm` and constants defined in `02-baremetal-os/os_constants.inc`. It carves physical memory arenas using a bump allocator, reserving isolated regions for the model weights, KV-cache arena (`~449 MiB` for 2048 context), and temporary scratchpads while tracking usage via `g_arena_used_mb`.

For details, see [Kernel Main & Runtime Memory](#4.3).

Sources: `02-baremetal-os/kernel.asm`, `02-baremetal-os/runtime.asm`, `02-baremetal-os/os_constants.inc`

---

## 4.4. Device Drivers (VGA, Serial, Keyboard, ACPI)

Low-level hardware interaction is encapsulated in `02-baremetal-os/drivers.asm`. It implements an 80x25 color text-mode VGA driver with attribute manipulation, a 115200 8N1 COM1 serial port driver for headless terminal control (`-nographic`), a PS/2 keyboard polling driver for scancode-to-ASCII translation, a Programmable Interval Timer (PIT) and RDTSC frequency calibration module for sub-microsecond benchmarking, and an ACPI PM1a control register wrapper (`qemu_shutdown`) for clean power-off states.

For details, see [Device Drivers (VGA, Serial, Keyboard, ACPI)](#4.4).

Sources: `02-baremetal-os/drivers.asm`

---

## 4.5. Booting & ISO Packaging

Deployment and packaging workflows are managed through the project Makefile and helper scripts. Developers can execute instant QEMU/KVM testing targets (`make os-run`) passing custom kernel command lines like `CMDLINE='prompt="..." max_tokens=64 shutdown=1'`. 

For real-metal or diskless VM deployment (such as Proxmox VE), `scripts/mkiso.sh` bundles the 23 KB kernel, GRUB2 Multiboot configuration, and the ~649 MiB `.asmbin` model into a self-contained hybrid BIOS+UEFI bootable ISO (`build/asm-llm-os.iso`), allowing the entire environment to run entirely out of RAM on zero-disk virtual machines.

For details, see [Booting & ISO Packaging](#4.5).

Sources: `02-baremetal-os/README.md`, `Makefile`, `scripts/mkiso.sh`

---

# Page: Boot & Long Mode Entry

# Boot & Long Mode Entry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/boot.asm](02-baremetal-os/boot.asm)
- [02-baremetal-os/linker.ld](02-baremetal-os/linker.ld)

</details>



### Purpose and Scope
This page details the bare-metal boot sequence and transition from 32-bit Protected Mode to 64-bit Long Mode for the Phase 2 OS kernel (`02-baremetal-os/boot.asm`) [02-baremetal-os/boot.asm:1-13](). It covers Multiboot 1 compliance, 4-level paging setup with 2 MiB huge pages and uncacheable MMIO regions, GDT/IDT initialization, CPU feature validation (AVX2, FMA, XSAVE), and the physical memory layout defined by the linker script (`02-baremetal-os/linker.ld`) [02-baremetal-os/linker.ld:1-6]().

---

## 1. Multiboot 1 Header & Initial Bootstrap
The kernel begins with a Multiboot 1 header located within the first 8 KiB of the ELF file, satisfying multiboot loader specifications [02-baremetal-os/boot.asm:5-37](). 

When loaded by QEMU, GRUB, or a BIOS/UEFI multiboot bootloader, execution starts at `_start` in 32-bit protected mode (`bits 32`) with interrupts disabled (`cli`) and direction flag cleared (`cld`) [02-baremetal-os/boot.asm:46-52](). 

The bootstrap sequence performs the following steps:
1. **State Preservation**: EAX (Multiboot magic) and EBX (Multiboot info pointer) are saved into `esi` and `ebp` before clearing memory [02-baremetal-os/boot.asm:54-56]().
2. **BSS Zeroing**: The `.bss` section spanning `_bss_start` to `_bss_end` is explicitly zeroed using `rep stosd` to ensure clean static storage [02-baremetal-os/boot.asm:58-64]().
3. **Initial Stack & Timestamps**: A temporary stack is established at `bsp_stack_top`, Multiboot parameters are stored in `g_mb_magic` and `g_mb_info`, and the earliest CPU timestamp is captured via `rdtsc` into `g_boot_tsc` [02-baremetal-os/boot.asm:66-76]().

```mermaid
graph TD
    A["_start"] --> B["Save EAX/EBX to ESI/EBP"]
    B --> C["Zero .bss Section (_bss_start to _bss_end)"]
    C --> D["Set ESP to bsp_stack_top"]
    D --> E["Store Multiboot Magic & Info Pointers"]
    E --> F["Capture RDTSC into g_boot_tsc"]
    F --> G["Zero Page Tables (24 KiB)"]

    sub:Sources ["Sources: 02-baremetal-os/boot.asm:50-78"]
```
Sources: `02-baremetal-os/boot.asm:50-78`

---

## 2. 4-Level Paging & Memory Mapping
To enter 64-bit Long Mode, the kernel constructs a 4-level page table hierarchy identity-mapping the lower 4 GiB of physical memory using 2 MiB huge pages [02-baremetal-os/boot.asm:6-8](). 

Six contiguous pages (24 KiB total) starting at `pml4_table` are zeroed out [02-baremetal-os/boot.asm:78-82](). The tables are linked as follows:
* **PML4[0]** points to `pdpt_table` with Present and Writable flags (`0x03`) [02-baremetal-os/boot.asm:84-87]().
* **PDPT[0..3]`** points to four page directory tables (`pd_tables` through `pd_tables + 3*4096`) [02-baremetal-os/boot.asm:89-98]().
* **Page Directory Entries (PDEs)**: 2,048 entries mapping 0 to 4 GiB using 2 MiB huge pages (`PS` bit set) [02-baremetal-os/boot.asm:100-106]().
  * Entries `0..2031` (`0x00000000..0xFDFFFFFF`) use flags `0x83` (`Present | Writable | PageSize`) [02-baremetal-os/boot.asm:101-112]().
  * Entries `2032..2047` (`0xFE000000..0xFFFFFFFF`) use flags `0x9B` (`Present | Writable | PageWriteThrough | PageCacheDisable | PageSize`), establishing Strong Uncacheable (UC) memory for the Local APIC (`0xFEE00000`) and IOAPIC MMIO [02-baremetal-os/boot.asm:102-122]().

```mermaid
graph TD
    A["pml4_table"] -->|PML4[0] + 0x03| B["pdpt_table"]
    B -->|PDPT[0..3]| C["pd_tables (4 Pages)"]
    C -->|Entries 0..2031| D["Identity Map 0..4 GiB (Flags: 0x83)"]
    C -->|Entries 2032..2047| E["MMIO 0xFE000000..4GiB (Flags: 0x9B Uncacheable)"]

    sub:Sources ["Sources: 02-baremetal-os/boot.asm:78-122"]
```
Sources: `02-baremetal-os/boot.asm:78-122`

---

## 3. Long Mode Transition & GDT/IDT
With page tables populated, the CPU transitions into 64-bit Long Mode [02-baremetal-os/boot.asm:124-147]():
1. **CR3 Load**: `pml4_table` physical address is loaded into `cr3` [02-baremetal-os/boot.asm:125-126]().
2. **PAE Enable**: Physical Address Extension is enabled by setting bit 5 of `cr4` [02-baremetal-os/boot.asm:128-131]().
3. **EFER.LME**: Long Mode Enable bit (bit 8) is set in the `IA32_EFER` MSR (`0xC0000080`) [02-baremetal-os/boot.asm:133-137]().
4. **Paging Enable**: `CR0.PG` (bit 31) and `CR0.PE` (bit 0) are set, activating paging [02-baremetal-os/boot.asm:139-142]().
5. **GDT & Far Jump**: The 64-bit Global Descriptor Table is loaded via `lgdt [gdt64_ptr]`, followed by a far jump (`jmp 0x08:long_mode_start`) into 64-bit code [02-baremetal-os/boot.asm:144-146]().

Once in 64-bit mode (`bits 64`), segment registers (`ds`, `es`, `ss`, `fs`, `gs`) are zeroed or loaded with the data selector (`0x10`), the stack pointer is re-aligned to 16-byte boundaries, RFLAGS is cleared, and an exception IDT is installed [02-baremetal-os/boot.asm:151-171]().

```mermaid
graph TD
    A["Load CR3 with pml4_table"] --> B["Enable CR4.PAE (bit 5)"]
    B --> C["Set IA32_EFER.LME (MSR 0xC0000080)"]
    C --> D["Enable CR0.PG & CR0.PE (Paging + Protection)"]
    D --> E["Load GDT via lgdt [gdt64_ptr]"]
    E --> F["Far Jump 0x08:long_mode_start"]
    F --> G["64-bit long_mode_start: Setup Segments & IDT"]

    sub:Sources ["Sources: 02-baremetal-os/boot.asm:124-172"]
```
Sources: `02-baremetal-os/boot.asm:124-172`

---

## 4. CPU Feature Detection & AVX/FMA Enablement
Before executing neural network inference kernels, the bootstrap routine verifies that the host CPU supports required vector instruction sets [02-baremetal-os/boot.asm:173-179]().

* **`check_cpu_features`**: Queries `cpuid` (leaf 1) to verify FMA (bit 12), XSAVE (bit 26), AVX (bit 28), and F16C (bit 29) in `ecx`. It further verifies `cpuid` leaf 7 for AVX2 support (ebx bit 5) [02-baremetal-os/boot.asm:192-217](). Results are stored in `g_has_avx2_fma` [02-baremetal-os/boot.asm:175]().
* **`enable_avx_fpu`**: If supported, clears `CR0.EM`, sets `CR0.MP`, sets `CR4` flags (`OSFXSR`, `OSXMMEXCPT`, `OSXSAVE`), configures `XCR0 = 7` (enabling x87, SSE, and AVX state saving), and initializes `MXCSR` [02-baremetal-os/boot.asm:178, 224-226]().
* **Kernel Entry**: Calls `kernel_main` [02-baremetal-os/boot.asm:181-182](). If it ever returns, the core halts indefinitely in a loop (`cli; hlt`) [02-baremetal-os/boot.asm:184-187]().

```mermaid
graph TD
    A["long_mode_start"] --> B["check_cpu_features()"]
    B -->|CPUID Leaf 1 & 7| C{"AVX2 + FMA + XSAVE Supported?"}
    C -->|Yes| D["enable_avx_fpu() Set XCR0=7 & CR4.OSXSAVE"]
    C -->|No| E["Skip AVX Initialization"]
    D --> F["kernel_main()"]
    E --> F

    sub:Sources ["Sources: 02-baremetal-os/boot.asm:173-226"]
```
Sources: `02-baremetal-os/boot.asm:173-226`

---

## 5. Linker Layout (`linker.ld`)
The bare-metal kernel layout is governed by `os/linker.ld` [02-baremetal-os/linker.ld:1-6](). 

Key attributes of the linker configuration:
* **Base Address**: Linked at physical and virtual address `0x00100000` (1 MiB) [02-baremetal-os/linker.ld:4, 18]().
* **Alignment**: 4 KiB page alignment ensures the `.multiboot` section sits within the first 8 KiB of the output ELF image [02-baremetal-os/linker.ld:4-5, 21]().
* **Program Headers (`PHDRS`)**: Defines two loadable segments (`PT_LOAD`):
  * `text`: Read and Execute (`PF_R | PF_X`), containing `.text.boot`, `.text`, and `.rodata` [02-baremetal-os/linker.ld:10-12, 21-31]().
  * `data`: Read and Write (`PF_R | PF_W`), containing `.data` and `.bss` (with `_bss_start` and `_bss_end markers`) [02-baremetal-os/linker.ld:10-14, 33-45]().
* **Discarded Sections**: Strips out debugging comments, exception frames (`.eh_frame`), and notes to maintain a minimal binary footprint [02-baremetal-os/linker.ld:50-56]().

```mermaid
graph TD
    A["ELF Image Base: 0x00100000"] --> B[".multiboot Header"]
    B --> C[".text.boot (32-bit bootstrap)"]
    C --> D[".text & .text.* (64-bit kernel)"]
    D --> E[".rodata"]
    E --> F[".data"]
    F --> G[".bss (_bss_start to _bss_end)"]
    G --> H["_kernel_end Boundary"]

    sub:Sources ["Sources: 02-baremetal-os/linker.ld:1-58"]
```
Sources: `02-baremetal-os/linker.ld:1-58`

---

# Page: SMP & Lock-Free Thread Pool

# SMP & Lock-Free Thread Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/smp.asm](02-baremetal-os/smp.asm)

</details>



## Purpose and Scope
This page documents the bare-metal Symmetric Multiprocessing (SMP) engine implemented in `02-baremetal-os/smp.asm`. It covers ACPI MADT (Multiple APIC Description Table) CPU discovery, the real-mode-to-long-mode bootstrap trampoline (`0x8000`), the Intel MP specification INIT-SIPI-SIPI protocol, and the lock-free spin-barrier thread pool designed for high-performance parallel execution of quantized matrix multiplication (`matmul_q8_0_range`) and Grouped-Query Attention (`gqa_attn_range`) across up to 64 CPU cores without operating system primitives or futexes.

---

## 1. ACPI MADT Discovery & Local APIC Initialization

The SMP bootstrap sequence begins in `smp_init` [02-baremetal-os/smp.asm:52-117] on the Bootstrap Processor (BSP). It first inspects the `IA32_APIC_BASE` MSR (`0x1B`) to locate the physical base address of the Local APIC MMIO register space [02-baremetal-os/smp.asm:80-92]. If the MSR returns zero, it falls back to the default APIC physical address `0xFEE00000`.

The Local APIC is software-enabled by writing to the Spurious Interrupt Vector Register (SVR) at offset `0xF0`, setting both the enable bit and the spurious vector (`0x1FF`) [02-baremetal-os/smp.asm:93-96]. The BSP then reads its own Local APIC ID from offset `0x20`, marks its ID in the `ap_started` tracking array, and invokes `acpi_discover_madt` to parse the ACPI tables for Application Processor (AP) Local APIC IDs [02-baremetal-os/smp.asm:98-111].

```mermaid
graph TD
    A["smp_init"] --> B["Read IA32_APIC_BASE MSR 0x1B"]
    B --> C["Configure SVR APIC_REG_SVR 0x0F0"]
    C --> D["Read BSP Local APIC ID APIC_REG_ID 0x020"]
    D --> E["acpi_discover_madt"]
    E --> F{"MADT Found?"}
    F -->|Yes| G["Extract AP APIC IDs into ap_apic_ids"]
    F -->|No| H["Use Broadcast Fallback ICR 0x0C"]

    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: `02-baremetal-os/smp.asm`*

---

## 2. 16-bit to 32-bit to 64-bit Trampoline

Because Application Processors start execution in 16-bit Real Mode (responding to the SIPI vector pointing to a 4 KB page-aligned real-mode address), the kernel copies a multi-stage trampoline binary to physical address `0x8000` via `install_trampoline` [02-baremetal-os/smp.asm:120-121]. 

The trampoline performs the following transitions:
1. **Real Mode (`0x8000`)**: Loads a temporary 32-bit GDT, sets the protection enable bit in `CR0`, and far-jumps to the 32-bit protected mode entry point.
2. **Protected Mode (32-bit)**: Loads page tables (`pml4_table`), enables PAE and Long Mode in `CR4` and `IA32_EFER`, enables paging in `CR0`, and far-jumps to the 64-bit long mode entry point.
3. **Long Mode (64-bit)**: Reloads segment registers, sets up a unique per-core stack within the reserved core stack arena, enables AVX/FMA extensions via `enable_avx_fpu`, and atomically increments `g_smp_online_cpus` before entering the lock-free spin loop.

---

## 3. INIT-SIPI-SIPI Protocol & AP Startup

Once the trampoline is installed at `0x8000` (corresponding to vector `0x08`, since `0x8000 >> 12 = 8`), the BSP dispatches the Intel-specified initialization sequence to each discovered AP ID stored in `ap_apic_ids` [02-baremetal-os/smp.asm:144-208]:

1. **INIT IPI**: Sends an INIT inter-processor interrupt (`0x00004500`) to reset the target AP [02-baremetal-os/smp.asm:150-152].
2. **INIT Delay**: Waits 10 milliseconds using `pit_delay_us` [02-baremetal-os/smp.asm:158-159].
3. **First SIPI**: Sends a Startup IPI (`0x00004600 | TRAMP_VECTOR`) specifying vector `0x08` (`0x8000`) [02-baremetal-os/smp.asm:166-169].
4. **SIPI Delay**: Waits 200 microseconds [02-baremetal-os/smp.asm:175-176].
5. **Second SIPI Check**: Verifies the `ap_started` status of each core. If any target AP has not checked in, a second SIPI is re-sent [02-baremetal-os/smp.asm:178-192].
6. **Timeout Wait**: Polls `g_smp_online_cpus` with an aggressive 150 ms timeout deadline using `pause` instructions [02-baremetal-os/smp.asm:194-208].

```mermaid
sequenceDiagram
    participant BSP as "smp_init"
    participant LAPIC as "apic_send_ipi"
    participant AP as "AP Trampoline 0x8000"

    BSP->>LAPIC: "Send INIT IPI (Assert, Edge)"
    LAPIC->>AP: "Reset Core State"
    Note over BSP: "pit_delay_us (10ms)"
    BSP->>LAPIC: "Send SIPI (Vector 0x08 -> 0x8000)"
    LAPIC->>AP: "Start Real Mode execution"
    Note over BSP: "pit_delay_us (200us)"
    alt AP not started
        BSP->>LAPIC: "Resend 2nd SIPI"
    end
    AP->>BSP: "Atomically increment g_smp_online_cpus"
```
*Sources: `02-baremetal-os/smp.asm`*

---

## 4. Lock-Free Spin-Barrier Thread Pool & Work Dispatch

To distribute compute-heavy transformer operations across all online cores without operating system synchronization primitives, `smp.asm` implements a lock-free spin-barrier thread pool.

### Core Dispatch Functions
* `tp_matmul_q8_0`: Splits Q8_0 matrix rows across active worker threads, invoking `matmul_q8_0_range` in parallel.
* `tp_gqa_attn`: Distributes Grouped-Query Attention head ranges across cores via `gqa_attn_range`.

```mermaid
graph TD
    A["tp_matmul_q8_0"] --> B["Increment tp_gen Generation Counter"]
    B --> C["APs Detect New Generation via spin loop"]
    C --> D["Workers Compute Assigned Range: matmul_q8_0_range"]
    D --> E["Workers Set Completion Flag in tp_done_arr"]
    E --> F["BSP Spin-Waits until all threads complete generation"]

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: `02-baremetal-os/smp.asm`*

---

## Sources
- `02-baremetal-os/smp.asm`

---

# Page: Kernel Main & Runtime Memory

# Kernel Main & Runtime Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/kernel.asm](02-baremetal-os/kernel.asm)
- [02-baremetal-os/os_constants.inc](02-baremetal-os/os_constants.inc)
- [02-baremetal-os/runtime.asm](02-baremetal-os/runtime.asm)

</details>



This page documents the core operating system logic and runtime memory management layer for the `llm.asm` bare-metal inference engine. Specifically, it covers the initialization sequence, console loop, and command-line parser in `02-baremetal-os/kernel.asm`, the physical memory arena carving and bump allocator in `02-baremetal-os/runtime.asm`, and the hardware/Multiboot constants defined in `02-baremetal-os/os_constants.inc`. Together, these components allow the x86-64 binary to boot directly on bare hardware or via QEMU without an underlying operating system or C library.

---

## 1. Kernel Entry & Execution Flow

The kernel entry point `kernel_main` orchestrates the transition from protected/long mode bootloader handoff to a fully operational, multi-core AI inference environment [02-baremetal-os/kernel.asm:64-224](). 

### Initialization Phases

The initialization procedure follows a strict sequential pipeline:
1. **Hardware Setup**: Initializes the COM1 serial port (`serial_init`), clears the 80x25 color VGA text buffer (`vga_clear`), validates AVX2 and FMA feature flags (`g_has_avx2_fma`), initializes the PIT/RDTSC timer (`timer_init`), and queries the CPU brand string [02-baremetal-os/kernel.asm:74-85]().
2. **Multiboot Validation**: Verifies the Multiboot 1 bootloader magic number (`g_mb_magic`), extracts the Multiboot information structure pointer, and parses the kernel command line if provided (`parse_cmdline`) [02-baremetal-os/kernel.asm:87-130]().
3. **Module Resolution**: Locates the Qwen3 `.asmbin` model blob passed as a Multiboot module, validates its binary magic number (`ASMBIN_MAGIC`), and records its start, end, and size addresses (`g_mod_start`, `g_mod_end`, `g_mod_size`) [02-baremetal-os/kernel.asm:132-154]().
4. **Physical Memory Carving**: Invokes `mem_init` with the Multiboot info and module bounds to carve out a heap and KV-cache arena [02-baremetal-os/kernel.asm:155-161]().
5. **SMP Startup**: Boots all Symmetric Multiprocessing (SMP) Application Processors (APs) via Local APIC INIT-SIPI-SIPI sequences and a 16-bit real-mode trampoline [02-baremetal-os/kernel.asm:163-166]().
6. **Model Binding**: Binds the zero-copy Qwen3-0.6B weights and allocates the KV-cache scratch arena using `model_init` [02-baremetal-os/kernel.asm:168-175]().
7. **Boot Banner & REPL**: Displays an 80-column color boot banner and either executes a batch prompt (if `opt_has_prompt` is set) or enters the interactive REPL console loop supporting both serial and PS/2 keyboard inputs [02-baremetal-os/kernel.asm:176-224]().

```mermaid
graph TD
    Start["kernel_main"] --> InitHW["serial_init & vga_clear"]
    InitHW --> CheckAVX["g_has_avx2_fma check"]
    CheckAVX --> ParseMB["Validate Multiboot Info & Cmdline"]
    ParseMB --> LocateMod["Locate .asmbin Module"]
    LocateMod --> MemInit["mem_init() Physical Arena"]
    MemInit --> SmpInit["smp_init() APIC Startup"]
    SmpInit --> ModelInit["model_init() Qwen3 Binding"]
    ModelInit --> Banner["print_boot_banner()"]
    Banner --> CheckBatch{"opt_has_prompt?"}
    CheckBatch -- Yes --> RunBatch["Run Batch Prompt & Optional Shutdown"]
    CheckBatch -- No --> REPL["Interactive REPL Console Loop"]

    Sources: 02-baremetal-os/kernel.asm:64-224
```

Sources: `02-baremetal-os/kernel.asm:64-224`

---

## 2. Runtime Memory & Physical Arena Carving

The file `02-baremetal-os/runtime.asm` provides a bare-metal implementation of system services, acting as a drop-in replacement for Phase 1's Linux syscall interface [02-baremetal-os/runtime.asm:1-10]().

### Physical Memory Allocation (`mem_init`)

The function `mem_init` inspects the Multiboot 1 memory map to discover usable RAM regions below `0xF0000000` (3.75 GiB), strictly avoiding overlap with the kernel binary image (`[0, _kernel_end)`) and the loaded model module (`[mod_start, mod_end)`) [02-baremetal-os/runtime.asm:43-73]().

```mermaid
graph TD
    MemInit["mem_init()"] --> CheckMMap["Check Multiboot mmap Flags"]
    CheckMMap --> LoopMMap["Iterate Memory Map Entries"]
    LoopMMap --> FilterRAM{"Entry Type == 1 (Usable RAM)?"}
    FilterRAM -- Yes --> ClampRegion["Clamp to [min_floor, 0xF0000000)"]
    ClampRegion --> SubtractMod["Exclude [mod_start, mod_end)"]
    SubtractMod --> FindLargest["Track Largest Free Interval"]
    FindLargest --> SetHeap["Set g_heap_base and g_heap_end"]
    FilterRAM -- No --> NextEntry["Next MMap Entry"]
    NextEntry --> LoopMMap

    Sources: 02-baremetal-os/runtime.asm:43-232
```

Sources: `02-baremetal-os/runtime.asm:43-232`

### Bump Allocator (`sys_mmap_anon`)

Once `mem_init` configures the heap boundaries (`g_heap_base`, `g_heap_cur`, `g_heap_end`), anonymous memory mapping requests (`sys_mmap_anon`) are serviced via a fast, zero-copy bump allocator:
- Allocations are aligned to 64-byte or 4096-byte boundaries as requested.
- Memory regions are zero-initialized using AVX2 instructions to ensure deterministic tensor weights and KV-cache states.
- `sys_munmap` is implemented as a no-op since the bump allocator does not free individual allocations during inference.

Sources: `02-baremetal-os/runtime.asm:1-531`

---

## 3. Operating System Constants

The file `02-baremetal-os/os_constants.inc` defines hardware port mappings, Multiboot structure offsets, and system limits used across the bare-metal codebase [02-baremetal-os/os_constants.inc:1-82]().

| Constant Category | Symbol Name | Value / Address | Description |
|-------------------|-------------|-----------------|-------------|
| **Multiboot 1** | `MB_HEADER_MAGIC` | `0x1BADB002` | Multiboot header magic number |
| | `MB_BOOTLOADER_MAGIC` | `0x2BADB002` | Expected bootloader magic in `%eax` |
| **Serial COM1** | `COM1_PORT` | `0x3F8` | Base I/O port for COM1 serial driver |
| **VGA Text Mode** | `VGA_MEM` | `0x000B8000` | Physical memory address for 80x25 color text buffer |
| **Local APIC** | `APIC_DEFAULT_BASE` | `0xFEE00000` | Default MMIO base address for x86 Local APIC |
| **SMP Trampoline** | `TRAMP_BASE` | `0x00008000` | Low memory physical address for AP startup trampoline |
| **Stack Sizing** | `BSP_STACK_SIZE` | `65536` (64 KiB) | Bootstrap processor stack size |
| | `AP_STACK_SIZE` | `32768` (32 KiB) | Application processor stack size per core |

Sources: `02-baremetal-os/os_constants.inc:1-83`

---

# Page: Device Drivers (VGA, Serial, Keyboard, ACPI)

# Device Drivers (VGA, Serial, Keyboard, ACPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/README.md](02-baremetal-os/README.md)
- [02-baremetal-os/drivers.asm](02-baremetal-os/drivers.asm)

</details>



## Purpose and Scope
This page details the implementation of hardware drivers located in `02-baremetal-os/drivers.asm`. The driver layer operates directly on x86-64 I/O ports and memory-mapped input/output (MMIO) without relying on any external libraries, BIOS interrupts, or operating system abstractions. It provides foundational input/output primitives for the bare-metal Qwen3 LLM inference kernel, enabling interactive multi-turn chat and remote debugging over COM1 serial, a color VGA text console with UTF-8 decoding, PS/2 keyboard polling, precise microsecond delays via the PIT and RDTSC, and automated ACPI poweroff.

---

## 1. COM1 Serial UART Driver
The COM1 serial driver initializes the 16550-compatible UART at I/O port `0x3F8` to operate at `115200` baud, `8` data bits, no parity, and `1` stop bit (`8N1`) with hardware FIFO enabled `[02-baremetal-os/drivers.asm:40-69]()`. 

### Key Functions
- `serial_init`: Configures the Divisor Latch Access Bit (DLAB) to set the baud rate divisor to `1` (yielding `115200` baud), sets the Line Control Register (`0x3FB`) to `8N1`, enables and clears the 14-byte FIFO via the FIFO Control Register (`0x3FA`), and asserts DTR/RTS via the Modem Control Register (`0x3FC`) `[02-baremetal-os/drivers.asm:42-69]`.
- `serial_putc`: Polls the Line Status Register (`COM1_LSR`, port `0x3FD`) for the Transmit Holding Register Empty (`THRE`, bit 5) flag before writing the byte in `al` to `COM1_PORT` (`0x3F8`) `[02-baremetal-os/drivers.asm:74-84]()`.
- `serial_try_getc`: Checks the Data Ready (`DR`, bit 0) flag in `COM1_LSR`. If set, it reads a byte from `COM1_PORT` into `eax`; otherwise, it returns `-1` `[02-baremetal-os/drivers.asm:86-98]()`.

### Driver Initialization and Polling Flow
```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]

    sub5 -- "Initialize Serial Port" --> sub6
    sub6 --> A["serial_init"]
    A --> B["Disable Interrupts (out COM1_IER)"]
    B --> C["Set DLAB (out COM1_LCR)"]
    C --> D["Set Baud Divisor 1 (out COM1_PORT)"]
    D --> E["Configure 8N1 (out COM1_LCR)"]
    E --> F["Enable FIFO (out COM1_FCR)"]

    sub5 -- "Transmit Byte" --> sub6
    sub6 --> G["serial_putc"]
    G --> H["Poll LSR THRE bit (in COM1_LSR)"]
    H -- "Not Ready" --> H
    H -- "Ready" --> I["Write Byte (out COM1_PORT)"]

    sub5 -- "Receive Byte" --> sub6
    sub6 --> J["serial_try_getc"]
    J --> K["Poll LSR DR bit (in COM1_LSR)"]
    K -- "Empty" --> L["Return -1"]
    K -- "Data Ready" --> M["Read Byte (in COM1_PORT)"]
```
*Figure 1: COM1 Serial UART initialization and I/O data flow.*

Sources: `02-baremetal-os/drivers.asm`

---

## 2. VGA Text Mode Driver
The VGA text mode driver manages the standard `80x25` color text buffer located at physical memory address `0xB8000` `[02-baremetal-os/drivers.asm:5-6]`, handling text attribute colors, hardware cursor positioning, automatic scrolling, and UTF-8 decoding with Cyrillic transliteration support.

### Key Functions and Subroutines
- `vga_clear`: Resets the screen buffer by filling `80x25` cells with spaces and the attribute byte supplied in `dil`, resetting row/column coordinates to `(0, 0)`, and updating the hardware cursor `[02-baremetal-os/drivers.asm:104-122]()`.
- `vga_set_color`: Updates the global text attribute byte `vga_attr` `[02-baremetal-os/drivers.asm:124-127]()`.
- `vga_update_cursor`: Calculates the linear buffer offset from `vga_row` and `vga_col`, then communicates with the CRTC controller ports (`0x3D4` and `0x3D5`) to update the hardware cursor position `[02-baremetal-os/drivers.asm:130-149]()`.
- `vga_scroll`: Moves rows `1` through `24` up by copying memory via `rep movsd` and clears the bottom row with the active attribute `[02-baremetal-os/drivers.asm:151-174]()`.
- `vga_emit_ascii`: Interprets control characters (`\n`, `\r`, `\b`, `\タブ`) and prints printable ASCII characters (`0x20` to `0x7E`) directly into the VGA MMIO buffer at `VGA_MEM` `[02-baremetal-os/drivers.asm:177-241]()`.

### Console Output Architecture
```mermaid
graph TD
    sub1["Natural Language Space"]
    sub2["Code Entity Space"]

    sub1 -- "Write String/Char" --> sub2
    sub2 --> A["console_putc"]
    A --> B["vga_putc_utf8"]
    A --> C["serial_putc"]
    
    B --> D["UTF-8 State Machine"]
    D -- "Control Char" --> E["vga_emit_ascii"]
    D -- "Printable ASCII" --> E
    E --> F["Calculate Offset (row * 80 + col)"]
    F --> G["Write to VGA_MEM (0xB8000)"]
    G --> H["vga_update_cursor (CRTC 0x3D4/0x3D5)"]
    
    E -- "Newline Triggered" --> I["vga_scroll (if row >= 25)"]
```
*Figure 2: Console output data flow from high-level character emission down to VGA MMIO and CRTC cursor updates.*

Sources: `02-baremetal-os/drivers.asm`

---

## 3. PS/2 Keyboard Polling Driver
The PS/2 keyboard driver polls the 8042 keyboard controller for incoming scancodes, translating scancode set 1 into ASCII characters for interactive shell input.

### Implementation Details
- `ps2_try_getc`: Queries the status register at port `0x64` for the Output Buffer Full (OBF, bit 0) flag. If data is available, it reads the scancode from port `0x60`, decodes the set 1 scancode table, handles shift/caps lock state, and returns the corresponding ASCII character or `-1` if no key event is pending `[02-baremetal-os/drivers.asm:29]`.
- Integrated directly into the main kernel console input loop (`console_readline`), allowing simultaneous non-blocking polling of both PS/2 keyboard input and COM1 serial input.

Sources: `02-baremetal-os/drivers.asm`, `02-baremetal-os/README.md`

---

## 4. PIT Timer & RDTSC Calibration
To enable accurate microsecond delays and benchmark timing without depending on OS kernel timers, the driver suite initializes Channel 2 of the Programmable Interval Timer (PIT) and calibrates the CPU Time Stamp Counter (`RDTSC`).

### Key Functions
- `timer_init`: Configures PIT Channel 2 to measure CPU frequency against known timer intervals, populating global variables `g_tsc_hz` (CPU cycles per second) and `g_tsc_mhz` (cycles per microsecond) `[02-baremetal-os/drivers.asm:31-35]`.
- `pit_delay_us`: Accepts a microsecond delay parameter in `rdi` and spins using `rdtsc` scaled by `g_tsc_mhz` to achieve precise busy-wait delays `[02-baremetal-os/drivers.asm:30]`.
- `timer_ns`: Returns elapsed nanoseconds since boot using `rdtsc` normalized by `g_tsc_hz` `[02-baremetal-os/drivers.asm:32]`.

Sources: `02-baremetal-os/drivers.asm`

---

## 5. ACPI S5 Poweroff
To allow automated test scripts and batch CLI invocations to terminate the virtual machine cleanly, the OS provides a hardware shutdown routine.

### Implementation
- `qemu_shutdown`: Writes shutdown magic values to standard ACPI power management registers and legacy QEMU/Bochs debug ports (such as `0xB004` with value `0x2000`, or standard PM1a control block) to trigger an immediate S5 soft-off state `[02-baremetal-os/drivers.asm:33]` `[02-baremetal-os/README.md:73-78]`.

Sources: `02-baremetal-os/drivers.asm`, `02-baremetal-os/README.md`

---

# Page: Booting & ISO Packaging

# Booting & ISO Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/README.md](02-baremetal-os/README.md)
- [assets/proxmox-vm250-vga.png](assets/proxmox-vm250-vga.png)
- [scripts/mkiso.sh](scripts/mkiso.sh)

</details>



## Purpose and Scope
This document details the boot mechanics, QEMU/KVM execution workflows, hybrid BIOS/UEFI ISO generation, bare-metal and Proxmox VE deployment strategies, and kernel command-line parameter interfaces for Phase 2 of the `llm.asm` project (`02-baremetal-os`). It bridges build artifacts with runtime invocation across virtualized and physical hardware targets.

---

## 1. QEMU/KVM Invocation & Execution Modes

The bare-metal kernel can be invoked directly under QEMU without packaging into an ISO by supplying the ELF kernel via `-kernel` and the quantized model binary (`.asmbin`) via `-initrd` [02-baremetal-os/README.md:60-65]().

### Serial Console Invocation
Running headless over COM1 serial (`-nographic`) bypasses VGA output and streams the REPL and logs directly to standard I/O:
```bash
qemu-system-x86_64 -enable-kvm -cpu host -m 2G -smp 16 \
  -kernel build/asm-llm-os.elf \
  -initrd models/qwen3-0.6b-q8_0.asmbin \
  -nographic
```
*Sources: [02-baremetal-os/README.md:56-66]()*

### Graphical VGA Window Invocation
To open a live `80x25` VGA text mode GUI window with simultaneous PS/2 keyboard input and serial logging:
```bash
qemu-system-x86_64 -enable-kvm -cpu host -m 2G -smp 16 \
  -kernel build/asm-llm-os.elf \
  -initrd models/qwen3-0.6b-q8_0.asmbin \
  -vga std -serial stdio
```
*Sources: [02-baremetal-os/README.md:80-88]()*

### Makefile Shortcuts & Batch Prompts
The project root Makefile provides convenience targets for launching QEMU with automatic parameter expansion. For interactive use or automated batch prompting with clean ACPI shutdown:
```bash
make os-run MODEL=models/qwen3-0.6b-q8_0.asmbin SMP=16 \
  CMDLINE='prompt="Explain how a CPU cache works in 3 concise sentences." max_tokens=64 think=0 shutdown=1'
```
*Sources: [02-baremetal-os/README.md:67-79]()*

```mermaid
graph TD
    A["User Input / Makefile Target"] --> B["QEMU KVM Launcher"]
    B --> C["Kernel ELF: build/asm-llm-os.elf"]
    B --> D["Initrd Model: models/qwen3-0.6b-q8_0.asmbin"]
    C --> E["Multiboot Loader Boot"]
    D --> F["Physical Memory Arena Mapping"]
    E --> G{Execution Mode}
    G -->|"-nographic"| H["COM1 Serial Stream"]
    G -->|"-vga std"| I["VGA Text Console & PS/2 Keyboard"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [02-baremetal-os/README.md:54-88]()*

---

## 2. GRUB Hybrid ISO Packaging (`mkiso.sh`)

To deploy on bare metal or modern hypervisors without manual `-kernel`/`-initrd` flags, `scripts/mkiso.sh` bundles the kernel, the GRUB2 Multiboot configuration, and the model into a single bootable hybrid ISO (`build/asm-llm-os.iso`) [02-baremetal-os/README.md:89-95]().

### Packaging Paths in `mkiso.sh`
The packaging script checks host tool availability and branches into two distinct strategies:
1. **Path A (BIOS + UEFI Hybrid via `grub-mkrescue`)**: Executed if `/usr/lib/grub/i386-pc` is present and `grub-mkrescue` is available [scripts/mkiso.sh:52-59](). It creates an ISO that boots on legacy BIOS systems as well as UEFI systems via a hybrid GPT/MBR layout.
2. **Path B (Pure UEFI Multiboot via `grub-mkstandalone` + Python FAT16 Generator)**: Executed if legacy PC BIOS modules are missing. It builds a standalone UEFI executable (`BOOTX64.EFI`), programmatically generates a minimal FAT16 EFI System Partition (`efiboot.img`), and packages it using `xorriso` [scripts/mkiso.sh:61-173]().

### GRUB Configuration (`grub.cfg`)
The generated ISO embeds `boot/grub/grub.cfg`, configuring serial redirection and Multiboot loading [scripts/mkiso.sh:37-49]():
```cfg
serial --unit=0 --speed=115200 --word=8 --parity=no --stop=1
terminal_input console serial
terminal_output console serial
set timeout=0
set default=0

menuentry "asm-llm OS v2.0 (Bare-Metal Qwen3-0.6B in Pure x86-64 Assembly)" {
    multiboot /boot/asm-llm-os.elf ${CMDLINE}
    module /boot/model.asmbin
    boot
}
```
*Sources: [scripts/mkiso.sh:1-173]()*

```mermaid
graph TD
    sub5["Code Entity Space: mkiso.sh Pipeline"]
    A["mkiso.sh KERNEL_ELF MODEL_BIN OUT_ISO"] --> B{Host Environment Check}
    B -->|"/usr/lib/grub/i386-pc exists"| C["grub-mkrescue Path A"]
    B -->|\"UEFI-only fallback\"| D["grub-mkstandalone Path B"]
    
    C --> E["Hybrid BIOS+UEFI ISO Output"]
    D --> F["embed.cfg Setup"]
    F --> G["BOOTX64.EFI Generation"]
    G --> H["Python FAT16 EFI Image (efiboot.img)"]
    H --> I["xorriso -as mkisofs"]
    I --> J["Pure UEFI Multiboot ISO Output"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [scripts/mkiso.sh:1-173]()*

---

## 3. Bare-Metal & Proxmox VE Deployment

Because the entire kernel, runtime memory arenas, and model payload fit entirely within RAM and are loaded directly from the ISO initrd or multiboot module, VMs require **zero hard disk storage** (`0 GB` disk) [02-baremetal-os/README.md:110-112]().

### Proxmox VE VM Configuration via CLI
To provision a diskless VM running on a Proxmox node:
```bash
qm create 250 \
  --name asm-llm-os \
  --machine pc \
  --bios seabios \
  --cpu host \
  --cores 12 \
  --memory 2048 \
  --balloon 0 \
  --vga std \
  --serial0 socket \
  --ide2 local:iso/asm-llm-os.iso,media=cdrom \
  --boot order=ide2

qm start 250
```
* `--cpu host` exposes AVX2, FMA, and F16C CPU flags required by the SIMD math kernels [02-baremetal-os/README.md:20, 140]().
* `--balloon 0` disables memory ballooning to guarantee a fixed 2 GiB contiguous physical address space for the model weights and KV-cache arena [02-baremetal-os/README.md:140]().

### Interacting with Proxmox Deployments
Access the console via the web interface (noVNC VGA output with PS/2 keyboard) or connect directly to the virtual serial interface:
```bash
qm terminal 250
```
*Sources: [02-baremetal-os/README.md:110-141]()*

---

## 4. Kernel Command-Line Parameters & Interactive REPL

### Multiboot Command-Line Options
Parameters passed through GRUB or QEMU `-append` modify startup execution behavior:

| Option | Default | Description |
|---|---:|---|
| `prompt="..."` | *(none)* | Run an immediate batch prompt after boot (preserved in KV-cache if `shutdown=0`) [02-baremetal-os/README.md:167](). |
| `max_tokens=N` | `128` | Maximum token generation limit per response turn [02-baremetal-os/README.md:168](). |
| `ctx=N` | `2048` | KV-cache maximum context window size [02-baremetal-os/README.md:169](). |

*Sources: [02-baremetal-os/README.md:161-169]()*

### Interactive REPL Console Commands
Once booted, the console displays the `asm-llm>` prompt, polling both PS/2 keyboard and COM1 serial ports simultaneously [02-baremetal-os/README.md:144-150]().

| Command | Action |
|---|---|
| `/clear`, `/new`, `/reset` | Clear conversation state (`g_chat_pos = 0`, resets context counter) [02-baremetal-os/README.md:154](). |
| `/think` | Enable Qwen3 `` internal reasoning mode [02-baremetal-os/README.md:155](). |
| `/nothink` | Disable reasoning mode for direct responses (default) [02-baremetal-os/README.md:156](). |
| `/bench` | Reset KV-cache and run built-in latency/throughput benchmark [02-baremetal-os/README.md:157](). |
| `/halt` or `/quit` | Trigger clean ACPI S5 hardware power-off sequence [02-baremetal-os/README.md:158](). |
| `/help` | Print available console commands to output streams [02-baremetal-os/README.md:159](). |

*Sources: [02-baremetal-os/README.md:144-160]()*

---
Sources:
- `02-baremetal-os/README.md`
- `scripts/mkiso.sh`

---

# Page: Phase 3: Mini-GPT Training Engine

# Phase 3: Mini-GPT Training Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-minigpt-train/README.md](03-minigpt-train/README.md)
- [03-minigpt-train/main.asm](03-minigpt-train/main.asm)

</details>



## Purpose and Scope

Phase 3 introduces `asm-gpt-train`, a complete Transformer training and autoregressive inference engine written entirely in pure x86-64 NASM assembly (`03-minigpt-train/README.md:1-3`()). Fitting into just `32.7 KiB` for a stripped static Linux ELF executable, it requires zero external libraries, Python runtimes, C compilers, or linkers to train a modern Llama-style Transformer from scratch and generate text from its checkpoints (`03-minigpt-train/README.md:3-6`()).

This is a parent wiki page providing a high-level architectural overview of the training engine. For granular implementation details, consult the dedicated child pages linked throughout this document.

```mermaid
graph TD
    sub-topic1["Training CLI & Main Loop"] --> code1["03-minigpt-train/main.asm"]
    sub-topic2["Transformer Model & Backprop"] --> code2["03-minigpt-train/model.asm"]
    sub-topic3["SGEMM & Activation Kernels"] --> code3["03-minigpt-train/sgemm.asm"]
    sub-topic4["Braille TUI Renderer"] --> code4["03-minigpt-train/tui.asm"]
    
    code1 --> code2
    code2 --> code3
    code1 --> code4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [03-minigpt-train/README.md:1-11](), [03-minigpt-train/main.asm:1-12]()*

---

## 5.1 Training CLI & Loop

The training command-line interface and execution loop orchestrate corpus loading, auto-discovered character vocabulary construction, validation dataset splitting, and epoch coordination. The program parses command-line arguments (such as learning rate, batch size, sequence length, and thread counts), initializes the zero-libc thread pool via `clone()` and `futex()` primitives, and executes the training cadence. It handles periodic evaluation passes, sample text generation, and binary checkpoint serialization (`.gptckpt`) (`03-minigpt-train/main.asm:1-12`()).

For detailed information on argument parsing, data streaming, learning rate schedules, and checkpoint formats, see [Training CLI & Loop](#5.1).

*Sources: [03-minigpt-train/README.md:55-104](), [03-minigpt-train/main.asm:1-56]*

---

## 5.2 Model: Forward & Backward Pass

The model architecture defined in `model.asm` implements a modern Llama/GPT-style transformer with pre-norm RMSNorm, split-half Rotary Position Embeddings (RoPE) utilizing precomputed FP64 trigonometric tables, causal multi-head self-attention, SwiGLU activation MLPs, untied token embeddings and language model heads, and numerically stable cross-entropy loss (`03-minigpt-train/README.md:5-8`()). Across its parameter tensors, it computes an analytical backward pass coupled with decoupled AdamW optimization and global L2 gradient clipping (`03-minigpt-train/README.md:8`()).

For a complete breakdown of tensor layout, the 21 parameter matrices, analytical backpropagation rules, and gradient updates, see [Model: Forward & Backward Pass](#5.2).

*Sources: [03-minigpt-train/README.md:5-8]()*

---

## 5.3 SGEMM and Training Kernels

High-performance matrix multiplication is driven by a hand-written `6x16` AVX2+FMA FP32 SGEMM kernel (`03-minigpt-train/README.md:7`()). Featuring 12 YMM accumulators and zero stack traffic in the inner execution loop, it supports `NN`, `TN`, and `NT` layouts with disjoint tile parallelism across worker threads. Auxiliary routines in `kernels.asm` execute vector activations, layer normalizations, and softmax passes efficiently over activation tensors (`03-minigpt-train/README.md:7`()).

For tile geometry, threading synchronization, and inner-loop assembly patterns, see [SGEMM and Training Kernels](#5.3).

*Sources: [03-minigpt-train/README.md:7]()*

---

## 5.4 Braille TUI

To monitor training progress without external UI frameworks, `tui.asm` implements a flicker-free, pure-assembly terminal user interface (`03-minigpt-train/README.md:9`()). By performing raw `ioctl` queries on file descriptor 1 to detect terminal geometry, it renders a sub-pixel UTF-8 Braille loss curve, a progress bar, live metrics, and sample generation text boxes in a single buffered `write()` syscall per update iteration (`03-minigpt-train/README.md:9`()).

For rendering algorithms, ANSI escape sequences, and TTY coordinate mapping, see [Braille TUI](#5.4).

*Sources: [03-minigpt-train/README.md:9](), [03-minigpt-train/main.asm:48-55]*

---

# Page: Training CLI & Loop

# Training CLI & Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-minigpt-train/main.asm](03-minigpt-train/main.asm)
- [03-minigpt-train/train_constants.inc](03-minigpt-train/train_constants.inc)

</details>



## Purpose and Scope
This page documents Section 5.1 of the `llm.asm` Phase 3 training engine (`03-minigpt-train/main.asm` and `03-minigpt-train/train_constants.inc`). It covers the zero-libc x86-64 entrypoint, command-line argument parsing, hyperparameter initialization into the global training structure (`g_trn`), dataset loading with automatic character-level vocabulary discovery, train/validation splitting, the warmup-plus-cosine learning rate schedule, training loop execution cadences (evaluation, logging, sampling), and binary `.gptckpt` checkpoint serialization.

---

## 1. CLI Argument Parsing & Configuration (`g_trn`)

The training binary begins execution at the `_start` label (`[03-minigpt-train/main.asm:59-64]()`). It extracts `argc` and `argv` from the initial stack layout, aligns the stack to 16 bytes, and initializes default hyperparameters into the global context struct `g_trn` residing in `.bss` (`[03-minigpt-train/main.asm:65-112]()`).

The configuration options are parsed iteratively using dedicated macro helpers (`MATCH_VAL_STR`, `MATCH_VAL_U64`, and `MATCH_VAL_F32`) that match command-line flags against string tokens and parse respective numeric values (`[03-minigpt-train/main.asm:113-194]`).

### Global Training Context (`g_trn`) Structure
The global context struct `g_trn` defines all operational parameters, dimension sizes, memory arenas, and optimizer state pointers (`[03-minigpt-train/train_constants.inc:37-135]()`). Key fields include:

| Offset | Constant Name | Type | Description |
| :--- | :--- | :--- | :--- |
| `0` | `TRN_VOCAB` | `u64` | Vocabulary size (e.g., 256 for byte-level) |
| `8` | `TRN_DIM` | `u64` | Residual stream dimension ($D$) |
| `16` | `TRN_LAYERS` | `u64` | Transformer layer count ($L$) |
| `24` | `TRN_HEADS` | `u64` | Number of query attention heads |
| `40` | `TRN_HIDDEN` | `u64` | SwiGLU feed-forward hidden dimension |
| `48` | `TRN_SEQ` | `u64` | Sequence length context window ($T$) |
| `56` | `TRN_BATCH` | `u64` | Mini-batch size ($B$) |
| `112` | `TRN_STEPS` | `u64` | Total training iterations |
| `144` | `TRN_PARAM_ARENA` | `void*` | Base pointer for model parameter mmap block |
| `160` | `TRN_PARAMS` | `float*` | Model weights pointer |
| `168` | `TRN_GRADS` | `float*` | Parameter gradients pointer |

```mermaid
graph TD
    sub51_cli["CLI Arguments (argv)"] -->|"_start"| sub51_parse["Macro Matchers (MATCH_VAL_*)"]
    sub51_parse -->|"(parse_u64 / parse_f32_sci)"| sub51_g_trn["Global Struct (g_trn)"]
    sub51_g_trn -->|TRN_DIM / TRN_LAYERS| sub51_init["gpt_init_layout & gpt_init_weights"]
    sub51_g_trn -->|TRN_PARAM_ARENA| sub51_mmap["sys_mmap_anon / sys_mmap_file"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Title: CLI Argument Flow to Global State*
Sources: `03-minigpt-train/main.asm:59-194](), `03-minigpt-train/train_constants.inc:37-144]()

---

## 2. Data Loading & Vocabulary Discovery

The training engine operates without external tokenizers by performing automatic character-level vocabulary discovery over the training corpus:
1. Files specified via `--data` (`[03-minigpt-train/main.asm:167]()`) are mapped into memory using `sys_openat_ro` and `sys_mmap_file`.
2. The engine scans the input stream to build unique byte mappings (`id_to_byte` and `byte_to_id`).
3. The dataset is split deterministically into a 90% training partition and a 10% validation partition.
4. Mini-batch token indices (`TRN_BUF_BATCH_X` and `TRN_BUF_BATCH_Y`) are populated dynamically for each step (`[03-minigpt-train/train_constants.inc:158]()`).

Sources: `03-minigpt-train/main.asm:167-188](), `03-minigpt-train/train_constants.inc:480-488]()

---

## 3. Warmup & Cosine Learning Rate Schedule

The learning rate follows a linear warmup phase followed by a cosine decay schedule down to a minimum threshold. The active learning rate for step $t$ is computed via `compute_lr` (`[03-minigpt-train/main.asm:40]()`):

- **Warmup**: For steps $t < \text{warmup}$, $\eta_t = \eta_{\max} \cdot \frac{t}{\text{warmup}}$.
- **Cosine Decay**: For warmup $\le t \le \text{steps}$, the learning rate decays smoothly following a cosine curve from $\eta_{\max}$ to its floor value.

Sources: `03-minigpt-train/main.asm:40]()`, `03-minigpt-train/train_constants.inc:104-120]()

---

## 4. Training Loop & Execution Cadence

The primary training loop orchestrates forward propagation, backward propagation, gradient clipping, optimizer updates, evaluation, logging, and periodic sampling.

```mermaid
graph TD
    sub51_loop["Training Loop Step"] -->|gpt_forward| sub51_fwd["Forward Pass (Logits & Loss)"]
    sub51_fwd -->|gpt_backward| sub51_bwd["Backward Pass & Grad Clip"]
    sub51_bwd -->|gpt_adamw_step| sub51_opt["AdamW Optimizer Step"]
    sub51_opt -->|Step % eval_every == 0| sub51_eval["Validation Eval"]
    sub51_opt -->|Step % sample_every == 0| sub51_sample["Text Generation Sample"]
    sub51_opt -->|Step % log_every == 0| sub51_tui["TUI / Console Render"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Title: Main Training Loop Cadence and Execution Flow*
Sources: `03-minigpt-train/main.asm:44-54]()

---

## 5. Binary Checkpoint Format (`.gptckpt`)

Model weights, optimizer states, and metadata can be saved and loaded via binary checkpoint files (`.gptckpt`). The format utilizes a 64-byte header prefixed by the 4-byte magic signature `"AGPT"` (`0x54504741`) and version `1` (`[03-minigpt-train/train_constants.inc:16-35]`).

### Checkpoint Header Layout (`CHDR_*`)

| Offset | Constant Name | Size | Description |
| :--- | :--- | :--- | :--- |
| `0` | `CHDR_MAGIC` | `u32` | Magic bytes: `0x54504741` ("AGPT") |
| `4` | `CHDR_VERSION` | `u32` | Format version (currently `1`) |
| `8` | `CHDR_VOCAB` | `u32` | Vocabulary size |
| `12` | `CHDR_DIM` | `u32` | Residual stream dimension ($D$) |
| `16` | `CHDR_LAYERS` | `u32` | Layer count ($L$) |
| `20` | `CHDR_HEADS` | `u32` | Attention head count |
| `24` | `CHDR_HIDDEN` | `u32` | Feed-forward hidden dimension |
| `28` | `CHDR_SEQ` | `u32` | Sequence context length ($T$) |
| `32` | `CHDR_STEP` | `u64` | Current training step index |
| `40` | `CHDR_N_PARAMS` | `u64` | Total parameter count |
| `48` | `CHDR_RMS_EPS` | `f32` | RMSNorm epsilon value |
| `52` | `CHDR_ROPE_THETA` | `f32` | RoPE frequency base theta |

Following the 64-byte header, the file stores the 512-byte vocabulary mapping table (`CKPT_VOCAB_SIZE_B`) followed by raw IEEE 754 FP32 parameter tensors (`TRN_PARAMS`).

Sources: `03-minigpt-train/train_constants.inc:16-35]()

---

## Sources
- `03-minigpt-train/main.asm`
- `03-minigpt-train/train_constants.inc`

---

# Page: Model: Forward & Backward Pass

# Model: Forward & Backward Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-minigpt-train/kernels.asm](03-minigpt-train/kernels.asm)
- [03-minigpt-train/model.asm](03-minigpt-train/model.asm)

</details>



### Purpose and Scope

This page details the implementation of the Mini-GPT training engine's neural network model defined in `[03-minigpt-train/model.asm]()` and supported by primitives in `[03-minigpt-train/kernels.asm]()`. It covers the FP32 Llama-style transformer architecture, the layout and allocation of the 21 parameter tensors, the complete analytical forward and backward passes, cross-entropy loss computation, gradient clipping, and the AdamW optimizer step.

Sources: `[03-minigpt-train/model.asm:1-20](), [03-minigpt-train/kernels.asm:1-40]()`

---

### Transformer Architecture & Tensor Layout

The model implements a modern Llama-style transformer architecture featuring pre-normalization with `RMSNorm`, split-half Rotary Position Embeddings (RoPE), Multi-Head Attention (MHA) with Grouped-Query Attention capabilities, and a SwiGLU feed-forward network. 

To achieve exact parity with reference frameworks like PyTorch, all parameters are stored in a contiguous, flat parameter array order:
1. Token Embeddings: `[V, D]`
2. $L$ Transformer Layers, each containing 9 distinct tensors:
   - `ln1` ($D$), `wq` ($D \times D$), `wk` ($D \times D$), `wv` ($D \times D$), `wo` ($D \times D$)
   - `ln2` ($D$), `wgate` ($FF \times D$), `wup` ($FF \times D$), `wdown` ($D \times FF$)
3. Final RMSNorm: `[D]`
4. Untied LM Head: `[V, D]`

Layout computation and arena allocation are managed by `gpt_init_layout`, which computes parameter sub-offsets, allocates memory for parameters, gradients, and AdamW optimizer states (`opt_m` and `opt_v`), and precomputes RoPE frequency tables.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Token Embeddings"] --> B["Transformer Layer l"]
        B --> C["Final RMSNorm"]
        C --> D["LM Head & Cross-Entropy"]
    end
    subgraph "Code Entity Space"
        E["gpt_init_layout"] --> F["TRN_PARAMS (V*D)"]
        E --> G["TRN_LAYER_PARAMS (9 Tensors)"]
        E --> H["TRN_OPT_M / TRN_OPT_V"]
    end
    B --> G
    A --> F
    D --> H
```
*Diagram 1: Natural Language Transformer Components Mapped to Code Layout Entities*

Sources: `[03-minigpt-train/model.asm:5-19](), [03-minigpt-train/model.asm:74-175]()`

---

### Forward Pass Execution Flow

The forward pass (`gpt_forward`) processes input token indices through the embedding layer, sequentially updates activations through all $L$ transformer layers, applies final layer normalization, projects through the untied language model head, and computes cross-entropy loss.

| Stage | Operation | Code Entity / Function |
| :--- | :--- | :--- |
| **Embedding** | Index-based embedding lookup | `gpt_forward` (token embedding gather) |
| **Attention Block** | RMSNorm $\rightarrow$ QKV Projection $\rightarrow$ RoPE $\rightarrow$ MHA $\rightarrow$ Residual | `tp_rmsnorm_fwd`, `tp_rope_batch`, `tp_mha_fwd` |
| **MLP Block** | RMSNorm $\rightarrow$ SwiGLU (Gate/Up/Down) $\rightarrow$ Residual | `tp_rmsnorm_fwd`, `tp_swiglu_fwd` |
| **Output Head** | RMSNorm $\rightarrow$ Linear LM Head $\rightarrow$ Softmax/Cross-Entropy | `tp_rmsnorm_fwd`, `tp_cross_entropy_fwd_bwd` |

```mermaid
graph TD
    subgraph "Natural Language Space"
        TN["Token Indices"] --> EMB["Embedding Lookup"]
        EMB --> LNRM["RMSNorm & Attention"]
        LNRM --> MLP["SwiGLU MLP"]
        MLP --> LOSS["Cross-Entropy Loss"]
    end
    subgraph "Code Entity Space"
        TN --> GW["gpt_forward"]
        GW --> RN["tp_rmsnorm_fwd"]
        RN --> RP["tp_rope_batch"]
        RP --> MHA["tp_mha_fwd"]
        MHA --> SGL["tp_swiglu_fwd"]
        SGL --> CE["tp_cross_entropy_fwd_bwd"]
    end
```
*Diagram 2: Forward Pass Execution Flow and Associated Kernel Functions*

Sources: `[03-minigpt-train/model.asm:63](), [03-minigpt-train/kernels.asm:25-32]()`

---

### Backward Pass & Analytical Backprop

The backward pass (`gpt_backward`) traverses the model graph in reverse order to compute exact analytical gradients for all parameter tensors and intermediate activations.

1. **Loss & LM Head Backward**: Computes initial softmax cross-entropy gradients with respect to logits, then accumulates gradients for the untied LM head weights and hidden states using matrix multiplication helpers (`tp_sgemm`, `tp_sgemm_nt`).
2. **Final RMSNorm Backward**: Backpropagates through the final normalization layer using `tp_rmsnorm_bwd`.
3. **Layer Backward Iteration**: For each layer in reverse order ($L-1 \downarrow 0$):
   - Backpropagates through the MLP block (`tp_swiglu_bwd`, `tp_rmsnorm_bwd`).
   - Backpropagates through the attention block (`tp_mha_bwd`, `tp_rope_batch`, `tp_rmsnorm_bwd`).
4. **Embedding Gradients**: Accumulates gradient contributions back into the token embedding tensor.

Sources: `[03-minigpt-train/model.asm:64](), [03-minigpt-train/kernels.asm:26-32]()`

---

### Gradient Clipping & AdamW Optimizer

Once gradients are computed across all tensors, the optimizer step updates weights using decoupled weight decay (AdamW) combined with global gradient norm clipping.

- **Gradient Norm Calculation**: `tp_grad_norm` computes the global $\ell_2$ norm across all model parameter gradients.
- **Gradient Clipping**: If the global norm exceeds the configured threshold, all gradients are scaled down uniformly via `tp_vec_scale`.
- **AdamW Parameter Update**: `gpt_adamw_step` iterates over all parameter tensors, updating first ($m_t$) and second ($v_t$) moment estimates and applying bias correction and weight decay according to the AdamW update rule:
  $$\theta_{t+1} = \theta_t - \eta \left( \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon} + \lambda \theta_t \right)$$

Sources: `[03-minigpt-train/model.asm:65](), [03-minigpt-train/kernels.asm:33-35]()`

---

# Page: SGEMM and Training Kernels

# SGEMM and Training Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-minigpt-train/kernels.asm](03-minigpt-train/kernels.asm)
- [03-minigpt-train/sgemm.asm](03-minigpt-train/sgemm.asm)

</details>



## Purpose and Scope

This page documents the low-level numerical and parallel execution primitives implemented in `03-minigpt-train/sgemm.asm` and `03-minigpt-train/kernels.asm` for the Mini-GPT training engine (`asm-gpt-train`). These modules provide zero-libc, highly optimized AVX2+FMA matrix multiplication (SGEMM), a custom thread pool built directly on raw Linux `clone()` and `futex()` system calls, and parallelized neural network layers (RMSNorm, SwiGLU, Multi-Head Attention, RoPE, and Cross-Entropy loss) required for training FP32 Llama-style architectures from scratch.

Sources: [03-minigpt-train/sgemm.asm:1-24](), [03-minigpt-train/kernels.asm:1-5]()

---

## 1. Generic Zero-Libc Thread Pool Architecture

The training engine implements a lightweight thread pool entirely in assembly without any C library runtime dependency. The pool uses a spin-then-futex synchronization model combined with cache-line-isolated completion slots to eliminate atomic contention across CPU complexes (CCXs).

### Thread Management and Synchronization

- **Initialization (`tp_init`)**: Validates and bounds the requested thread count against `MAX_THREADS` [03-minigpt-train/sgemm.asm:56-63](). It allocates private memory arenas via `sys_mmap_anon` for worker stacks and spawns worker threads using the raw Linux `SYS_clone` system call with `CLONE_THREAD` flags [03-minigpt-train/sgemm.asm:90-104]().
- **Job Dispatch (`tp_run`)**: Atomically increments a generation counter (`tp_gen`) using `lock xadd` and wakes sleeping workers using `SYS_futex` with `FUTEX_WAKE_PRIVATE` if threads are waiting [03-minigpt-train/sgemm.asm:225-238]().
- **Worker Loop**: Workers spin up to `SPIN_LIMIT` iterations checking `tp_gen`. If a job is not found, they execute a `SYS_futex` `FUTEX_WAIT_PRIVATE` syscall on `tp_gen` [03-minigpt-train/sgemm.asm:126-148](). Upon receiving a job, workers execute the callback function `tp_fn(tid, n_threads, tp_arg)` and record their completion in `tp_done_arr` using 64-byte cache-line separation [03-minigpt-train/sgemm.asm:158-170]().
- **Shutdown (`tp_shutdown`)**: Sets the `tp_stop` flag, bumps the generation counter, and wakes all workers to trigger a clean `SYS_exit` [03-minigpt-train/sgemm.asm:181-194]().

```mermaid
graph TD
    A["tp_run"] -->|"lock xadd tp_gen"| B["tp_gen"]
    B -->|"Wake via SYS_futex"| C["WorkerThreadEntry"]
    C -->|"Spin or Wait"| D["WorkerSpinLoop"]
    D -->|"Invoke Callback"| E["tp_fn"]
    E -->|"Write Completion"| F["tp_done_arr"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    end
```
Sources: [03-minigpt-train/sgemm.asm:45-238]()

---

## 2. High-Throughput FP32 SGEMM Engine

The `sgemm.asm` module provides high-performance matrix multiplication routines (`tp_sgemm` and `tp_sgemm_nt`) optimized for AVX2 and FMA instructions.

### 6x16 Register Blocking and Micro-Kernel
- **Micro-Kernel Design**: Processes a 6x16 output tile using 12 YMM accumulators, achieving zero stack traffic within the inner $k$-loop.
- **Supported Layouts**: Supports standard non-transposed matrix multiplication (NN: $A[M,K] \times B[K,N]$) and transposed-normal variants (TN: $A[K,M]^T \times B[K,N]$) [03-minigpt-train/sgemm.asm:18-20]().
- **Disjoint Tile Parallelism**: Work is partitioned strictly over disjoint 6x16 output tiles of matrix $C$. This guarantees 100% bit-for-bit deterministic execution regardless of thread counts (ranging from 1T to 64T) [03-minigpt-train/sgemm.asm:21-23]().
- **Edge Dimensions**: Handles arbitrary dimensions (such as vocab sizes like $65$) cleanly via boundary masking and scalar fallback loops.

```mermaid
graph TD
    A["tp_sgemm"] -->|"Partition M x N Matrix"| B["DisjointTileWorker"]
    B -->|"Load 6x16 Blocks"| C["MicroKernel_6x16"]
    C -->|"FMA Accumulation"| D["YMM0_to_YMM11_Accumulators"]
    D -->|"Store Output Tile C"| E["MemoryC"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    end
```
Sources: [03-minigpt-train/sgemm.asm:10-23]()

---

## 3. Neural Network Kernels & Activations

The `kernels.asm` module implements the parallelized layers and backward gradient computations required for training, leveraging the thread pool runner `tp_run` [03-minigpt-train/kernels.asm:1-4]().

### Vector Helpers and Activation Kernels
- **Vector Utilities**: Provides AVX2-accelerated zero-initialization (`zero_f32_avx2`), vector addition (`vec_add_f32_avx2`), and ternary addition (`vec_add3_f32_avx2`) across arbitrary dimension sizes $n$ [03-minigpt-train/kernels.asm:45-124]().
- **RMSNorm Forward & Backward (`tp_rmsnorm_fwd`, `tp_rmsnorm_bwd`)**: Computes root mean square normalization across token rows in parallel, storing inverse root mean square values (`inv_rms`) for backward pass reuse [03-minigpt-train/kernels.asm:167-183]().
- **Rotary Position Embedding (`tp_rope_batch`)**: Applies multi-head Rotary Position Embeddings (RoPE) across batched query and key tensors.
- **SwiGLU MLP Forward & Backward (`tp_swiglu_fwd`, `tp_swiglu_bwd`)**: Executes the SiLU-gated linear unit activation function and its analytical derivative during backpropagation.
- **Cross-Entropy Loss & Softmax (`tp_cross_entropy_fwd_bwd`)**: Combines numerical stability techniques with parallel reduction to compute logits, softmax probabilities, and cross-entropy gradients simultaneously.
- **Optimizer Updates (`tp_adamw_range`)**: Implements AdamW weight decay, first and second moment tracking, and learning rate scheduling (`compute_lr`) entirely in assembly.

Sources: [03-minigpt-train/kernels.asm:1-40], [03-minigpt-train/kernels.asm:167-183]()

---

## Summary of External Dependencies & Interfaces

| Symbol / Function | Source File | Role / Description |
| :--- | :--- | :--- |
| `tp_init` / `tp_run` | `03-minigpt-train/sgemm.asm` | Thread pool lifecycle and worker dispatch |
| `tp_sgemm` / `tp_sgemm_nt` | `03-minigpt-train/sgemm.asm` | High-throughput AVX2/FMA matrix multiplication |
| `tp_rmsnorm_fwd` | `03-minigpt-train/kernels.asm` | Parallel RMSNorm forward pass |
| `tp_swiglu_fwd` | `03-minigpt-train/kernels.asm` | SwiGLU activation forward pass |
| `tp_cross_entropy_fwd_bwd` | `03-minigpt-train/kernels.asm` | Combined loss, softmax, and gradient pass |

Sources: [03-minigpt-train/sgemm.asm:1-43], [03-minigpt-train/kernels.asm:20-40]()

---

# Page: Braille TUI

# Braille TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-minigpt-train/README.md](03-minigpt-train/README.md)
- [03-minigpt-train/tui.asm](03-minigpt-train/tui.asm)

</details>



## Purpose and Scope

This page covers the technical implementation of `03-minigpt-train/tui.asm`, the pure x86-64 NASM user interface module for Phase 3 (`asm-gpt-train`) [03-minigpt-train/tui.asm:1-12](). It provides a flicker-free, 80x24 terminal dashboard featuring a high-resolution sub-pixel UTF-8 Braille loss curve, progress tracking, live metrics, and a Shakespeare sample preview window without relying on any external C libraries (zero libc, zero ncurses) [03-minigpt-train/README.md:9]().

---

## TTY Detection and Initialization

Before launching the TUI dashboard, `asm-gpt-train` queries the output stream to determine if standard output is an interactive terminal. This is accomplished in `tui_isatty_stdout` by executing a raw Linux `ioctl` system call with the `TCGETS` control request (`0x5401`) on file descriptor `1` (stdout) [03-minigpt-train/tui.asm:47-62]().

```
+--------------------------+       +------------------------+       +---------------------------+
| tui_isatty_stdout()      | ----> | SYS_ioctl (1, TCGETS)  | ----> | struct termios populated? |
+--------------------------+       +------------------------+       +---------------------------+
                                                                                 |
                                                                     +-----------+-----------+
                                                                     |                       |
                                                                  (Success)               (Failure)
                                                                     v                       v
                                                                 Return 1                 Return 0
```

Once a TTY is verified, `tui_init` resets internal buffers, initializes tracking variables (such as `tui_best_val` to `999.0f`), and emits the initial ANSI escape sequence (`\x1b[?25l\x1b[2J\x1b[H`) to hide the cursor, clear the screen, and home the cursor [03-minigpt-train/tui.asm:68-92]().

Sources:
- `03-minigpt-train/tui.asm` (lines 47–92)

---

## Metric Recording and State Tracking

The TUI maintains circular histories and rolling states for training loss, validation loss, gradient norms (`gnorm`), learning rates (`lr`), and timing statistics.

- `tui_record_train`: Stores training loss in `tui_train_hist` up to `MAX_TRAIN_HIST` (`16384`) entries, and updates running counters for training steps, execution time per step, and total elapsed time [03-minigpt-train/tui.asm:98-114]().
- `tui_record_val`: Records validation loss points in `tui_val_hist` and `tui_val_step`, checking against `tui_best_val` to keep track of the minimum validation loss observed during training [03-minigpt-train/tui.asm:120-138]().

```
+------------------------------------+       +------------------------------------+
| tui_record_train()                 |       | tui_record_val()                   |
| - Updates tui_last_loss, gnorm, lr |       | - Updates tui_last_val             |
| - Appends to tui_train_hist        |       | - Compares/updates tui_best_val    |
+------------------------------------+       +------------------------------------+
```

Sources:
- `03-minigpt-train/tui.asm` (lines 98–138)

---

## Shakespeare Sample Capture API

When the training engine generates text samples during periodic evaluation (`gpt_sample`), the TUI intercepts the output byte stream via capture hooks. This enables the live sample box to display generated text inside the 80x24 layout without writing directly to stdout mid-frame.

- `tui_sample_begin`: Sets `g_sample_capture` to `1` and resets the sample buffer length [03-minigpt-train/tui.asm:143-147]().
- `tui_sample_push_byte`: Pushes incoming generated characters into `tui_sample_buf` up to `MAX_SAMPLE_CAP` (`1024`) bytes [03-minigpt-train/tui.asm:149-160]().
- `tui_sample_end`: Terminates the buffer with a null byte and clears `g_sample_capture` [03-minigpt-train/tui.asm:161-166]().

Sources:
- `03-minigpt-train/tui.asm` (lines 143–166)

---

## Braille Sub-Pixel Plotting and Render Engine

The core visualization feature is the loss curve renderer, which maps the recorded training history onto a high-resolution UTF-8 Braille grid. 

- **Grid Dimensions**: The plot spans `PLOT_COLS = 70` character columns and `PLOT_ROWS = 9` character rows, mapping to `PLOT_PX_W = 140` horizontal sub-pixels and `PLOT_PX_H = 36` vertical sub-pixels [03-minigpt-train/tui.asm:22-25]().
- **Character Mapping**: Each Braille character represents a 2x4 sub-pixel matrix where bits are set based on normalized loss coordinates.
- **Buffer Assembly & Write**: `tui_render` constructs the complete 80x24 text frame in an internal memory buffer, prepends the cursor-home ANSI sequence (`\x1b[H`), and flushes the entire frame with a single `write()` system call to avoid flicker [03-minigpt-train/tui.asm:6-8, 173-177]().
- **Tear-down**: `tui_finish` invokes a final render pass and writes `ansi_leave` (`\x1b[?25h`) to restore the cursor visibility and terminal state [03-minigpt-train/tui.asm:169-178]().

```
+--------------------------+       +-------------------------+       +------------------------+
| tui_render()             | ----> | Build 80x24 Frame Buffer| ----> | sys_write_all()        |
| - Plots Braille loss curve|       | - Formats metrics table |       | - Single write() syscall|
| - Draws progress bar     |       | - Appends sample box    |       |                         |
+--------------------------+       +-------------------------+       +------------------------+
```

Sources:
- `03-minigpt-train/tui.asm` (lines 22–28, 169–178)

---

# Page: Testing & Verification

# Testing & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test_math.py](scripts/test_math.py)
- [scripts/verify_ref.py](scripts/verify_ref.py)

</details>



The testing and verification framework in `llm.asm` ensures the mathematical, functional, and performance correctness of pure x86-64 NASM implementations across all three project phases. Because the codebase implements everything from low-level SIMD math and quantized matrix multiplication [scripts/test_math.py:2]() to a full Large Language Model inference engine [scripts/verify_ref.py:1](), bare-metal OS, and a from-scratch training engine, rigorous cross-validation against NumPy and PyTorch references is essential.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MathKernelVerification"]
        B["InferenceAndOSParity"]
        C["GradientVerification"]
    end

    subgraph "CodeEntitySpace"
        D["scripts/test_math.py"]
        E["scripts/verify_ref.py"]
        F["scripts/verify_os.py"]
        G["scripts/verify_train_ref.py"]
    end

    A --> D
    B --> E
    B --> F
    C --> G
```
Sources: [scripts/test_math.py:1](), [scripts/verify_ref.py:1]()

## 6.1 Math Kernel Unit Tests

Mathematical primitives—including `fast_expf_avx2`, `fast_sincosf`, `rmsnorm_avx2`, `silu_mul_avx2`, and quantized Q8_0 matrix multiplication [scripts/test_math.py:2]()—are thoroughly tested by streaming binary test vectors through `test_math.asm` and comparing outputs against NumPy [scripts/test_math.py:8](). The verification script `scripts/test_math.py` passes float32 arrays covering extreme inputs, edge cases, and large ranges over standard input, reads back raw stdout buffers [scripts/test_math.py:62](), and enforces strict relative and absolute error thresholds (e.g., `< 1e-6` for exponential and normalization routines, `< 1e-12` for RoPE frequency initializations) [scripts/test_math.py:128-141]().

For details, see [Math Kernel Unit Tests](#6.1).

Sources: [scripts/test_math.py:1-143]()

## 6.2 Inference & OS Parity Checks

To verify that the Phase 1 inference binary (`asm-llm`) and Phase 2 bare-metal OS produce identical token outputs and logits compared to modern frameworks, the verification harness `scripts/verify_ref.py` implements an independent Python/NumPy reference model (`AsmBinModel`) that directly parses `.asmbin` model weight files [scripts/verify_ref.py:3](). It evaluates tokenization, BPE merge hash table lookups [scripts/verify_ref.py:145](), and forward-pass logits against PyTorch BF16/FP32 reference executions and assembly runtimes [scripts/verify_ref.py:5](). Additionally, automated QEMU harness scripts (`verify_os.py`) validate bare-metal console output and state transitions.

For details, see [Inference & OS Parity Checks](#6.2).

Sources: [scripts/verify_ref.py:1-177]()

## 6.3 Gradient Verification

Phase 3 introduces a from-scratch FP32 training engine (`asm-gpt-train`), which requires exacting verification of backpropagation, tensor gradients, and optimizer updates. The script `scripts/verify_train_ref.py` compares per-tensor gradients, activation derivatives, and AdamW weight updates directly against PyTorch CPU reference modules to ensure numerical alignment throughout training loops and parameter updates.

For details, see [Gradient Verification](#6.3).

Sources: [scripts/test_math.py:2](), [scripts/verify_ref.py:5]()

---

# Page: Math Kernel Unit Tests

# Math Kernel Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-qwen3-inference/test_math.asm](01-qwen3-inference/test_math.asm)
- [scripts/test_math.py](scripts/test_math.py)

</details>



This page documents the Math Kernel Unit Tests implemented by `test_math.asm` and orchestrated by `scripts/test_math.py`. These harnesses provide zero-libc, standalone validation of pure assembly SIMD math primitives and quantized matrix multiplication engines against high-precision Python/NumPy reference computations.

Sources: `01-qwen3-inference/test_math.asm:1-14`, `scripts/test_math.py:1-3`

---

## 1. Binary Architecture & Stdin/Stdout Protocol

The test harness executable `test_math` runs in a strictly controlled bare-metal-like environment (zero-libc) where inputs are read from standard input (`stdin`) in a single contiguous binary block and outputs are written back to standard output (`stdout`).

The total input payload size is defined by `IN_TOTAL_BYTES` (`2304 + 576 + 544` bytes), structured to supply test vectors for exponential functions, trigonometric functions, Root Mean Square normalization, SwiGLU activation components, and Q8_0 quantized matrix multiplication (`v1` FP32 scales and `v2` FP16 scales).

```mermaid
graph TD
    subgraph PythonDriver ["scripts/test_math.py"]
        A["main()"] -->|Generates NumPy Arrays| B["payload Bytes"]
        B -->|subprocess.run stdin| C["01-qwen3-inference/test_math"]
    end
    subgraph AsmBinary ["01-qwen3-inference/test_math.asm"]
        C -->|read_all()| D["_start()"]
        D --> E["fast_expf_avx2()"]
        D --> F["fast_sincosf()"]
        D --> G["init_rope_freqs()"]
        D --> H["rmsnorm_avx2()"]
        D --> I["silu_mul_avx2()"]
        D --> J["matmul_q8_0_range()"]
        E & F & G & H & I & J --> K["sys_write_all() Stdout"]
    end
    K -->|Captured Stdout| A
    A --> L["NumPy Reference Comparison & Assertions"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `01-qwen3-inference/test_math.asm:1-39`, `scripts/test_math.py:10-63`

### Input and Output Layouts

The binary input stream consumed by `read_all` contains the following contiguous buffers:
1. `in_exp`: 64 `float32` values (256 bytes) for exponential testing.
2. `in_sc`: 64 `float32` values (256 bytes) for sine/cosine testing.
3. `in_rms_x`: 128 `float32` input vector (512 bytes) for RMSNorm.
4. `in_rms_w`: 128 `float32` weight vector (512 bytes) for RMSNorm.
5. `in_gate`: 64 `float32` values (256 bytes) for SiLU gate.
6. `in_up`: 64 `float32` values (256 bytes) for SiLU up projection.
7. `in_mm_x`: 64 `float32` values (256 bytes) for matmul input vector.
8. `in_mm_w`: 8 rows of Q8_0 with `v1` FP32 scales (`8 * 72 = 576` bytes).
9. `in_mm_w16`: 8 rows of Q8_0 with `v2` FP16 scales (`8 * 68 = 544` bytes).

Sources: `01-qwen3-inference/test_math.asm:6-14`, `01-qwen3-inference/test_math.asm:204-214`

---

## 2. Kernel Execution Flow in `test_math.asm`

Upon process entry (`_start`), the binary aligns the stack and reads the entire input buffer using a robust `read_all` loop that handles interrupted system calls (`SYS_read`).

```mermaid
graph LR
    subgraph ExecutionFlow ["01-qwen3-inference/test_math.asm"]
        S1["_start()"] --> S2["read_all()"]
        S2 --> S3["fast_expf_avx2() loop"]
        S3 --> S4["fast_sincosf() loop"]
        S4 --> S5["init_rope_freqs()"]
        S5 --> S6["rmsnorm_avx2()"]
        S6 --> S7["silu_mul_avx2()"]
        S7 --> S8["matmul_set_fp16(0) & matmul_q8_0_range()"]
        S8 --> S9["matmul_set_fp16(1) & matmul_q8_0_range()"]
        S9 --> S10["sys_write_all() Stdout Dump"]
        S10 --> S11["sys_exit_group()"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `01-qwen3-inference/test_math.asm:43-195`

The execution sequence invokes the following assembly routines:
* **`fast_expf_avx2`**: Processes 64 floats across 8 iterations of 8-wide AVX2 vector registers (`ymm0`) [01-qwen3-inference/test_math.asm:77-88]().
* **`fast_sincosf`**: Computes sine and cosine for 64 scalar float values [01-qwen3-inference/test_math.asm:91-104]().
* **`init_rope_freqs`**: Initialises 64 `float64` RoPE inverse frequencies with θ = 1,000,000.0 [01-qwen3-inference/test_math.asm:106-111]().
* **`rmsnorm_avx2`**: Performs Root Mean Square normalization on a 128-element vector with `eps = 1e-6` [01-qwen3-inference/test_math.asm:113-119]().
* **`silu_mul_avx2`**: Evaluates SwiGLU element-wise multiplication on 64 gate/up pairs [01-qwen3-inference/test_math.asm:121-125]().
* **`matmul_q8_0_range`**: Executes Q8_0 matrix-vector multiplication over 8 rows and 64 columns for both `v1` (FP32 scales) and `v2` (FP16 scales) weight layouts [01-qwen3-inference/test_math.asm:127-152]().

Sources: `01-qwen3-inference/test_math.asm:77-152`

---

## 3. NumPy Reference Comparison & Error Thresholds

The Python orchestration script `scripts/test_math.py` spawns the test binary, feeds the packed binary test vectors, parses the binary stdout stream, and validates each primitive against NumPy reference calculations.

```mermaid
graph TD
    subgraph PythonValidation ["scripts/test_math.py Verification"]
        P1["numpy.random.default_rng()"] --> P2["Generate Reference Arrays"]
        P2 --> P3["Compute Math References (math.exp, math.sin, einsum)"]
        P4["Parse Binary stdout Bytes"] --> P5["Calculate Absolute & Relative Errors"]
        P3 & P5 --> P6["Assert Error < Thresholds"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `scripts/test_math.py:10-143`

### Error Thresholds and Validation Criteria

The script enforces strict numerical tolerances across all tested primitives:

| Kernel / Primitive | Comparison Metric | Target Threshold | Source Reference Line |
| :--- | :--- | :--- | :--- |
| `fast_expf_avx2` | Maximum Relative Error | `< 1.0e-6` | `scripts/test_math.py:137` |
| `fast_sincosf` (sin) | Maximum Absolute Error | `< 1.0e-6` | `scripts/test_math.py:138` |
| `fast_sincosf` (cos) | Maximum Absolute Error | `< 1.0e-6` | `scripts/test_math.py:139` |
| `init_rope_freqs` | Maximum Absolute Error | `< 1.0e-12` | `scripts/test_math.py:140` |
| `rmsnorm_avx2` | Maximum Absolute Error | `< 1.0e-6` | `scripts/test_math.py:141` |
| `silu_mul_avx2` | Maximum Relative Error | `< 1.0e-6` | `scripts/test_math.py:142` |
| `matmul_q8_0` (v1/v2) | Maximum Absolute Error | `< 1.0e-5` | `scripts/test_math.py:143` |

Sources: `scripts/test_math.py:128-143`

---

# Page: Inference & OS Parity Checks

# Inference & OS Parity Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/verify_os.py](scripts/verify_os.py)
- [scripts/verify_ref.py](scripts/verify_ref.py)

</details>



## Purpose and Scope
This section covers the correctness, numerical parity, and integration verification harnesses implemented in `scripts/verify_ref.py` and `scripts/verify_os.py`. These scripts validate that the pure x86-64 assembly inference engine (`asm-llm`) and the bare-metal OS kernel (`asm-llm-os.elf`) match independent reference implementations (such as NumPy models and PyTorch BF16/FP32 pipelines) in logits, greedy token generation, prefill throughput, decode speed, and multi-turn REPL behavior.

---

## 1. Inference Parity and NumPy Reference Harness (`verify_ref.py`)

The script `scripts/verify_ref.py` provides an independent Python/NumPy reference implementation for `.asmbin` Qwen3-0.6B models (`Q8_0` quantization format) and executes verification comparisons against both original PyTorch models and the compiled assembly binary `asm-llm`.

### AsmBinModel Architecture
The core parsing and inference logic is encapsulated in the `AsmBinModel` class [scripts/verify_ref.py:28-78](). It maps the `.asmbin` file into memory using standard memory mapping (`mmap.mmap`) [scripts/verify_ref.py:31-33]() and unpacks the 128-byte binary header [scripts/verify_ref.py:35-61]().

```python
# Header format unpacking pattern in AsmBinModel.__init__
hdr = struct.unpack_from("<4sIIIIIIIIIffIIIIQQQQQQ", self.buf, 0)
```
*Citation: [scripts/verify_ref.py:35-36]()*

The model handles quantization scale factors dynamically based on header flags (`self.flags & 4` or `self.version >= 2`), supporting both FP16 (`<f2`) and FP32 (`<f4`) scale formats via `_view_q8_0` [scripts/verify_ref.py:63-64,94-105](). BPE tokenization is supported through a Fibonacci-hashed merge table lookup (`ht_lookup`) and byte-to-token mapping tables [scripts/verify_ref.py:79-93,145-175]().

### Verification Modes
`verify_ref.py` supports multiple verification targets:
1. **NumPy Reference vs. PyTorch (`--compare-pt`)**: Loads the reference weights in PyTorch and compares intermediate activations and final logits.
2. **NumPy Reference vs. Assembly Binary (`--compare-asm`)**: Executes `./build/asm-llm` as a subprocess, dumping generated token IDs and logits to compare greedy output trajectories.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["UserPromptText"]
    end
    subgraph "CodeEntitySpace"
        RefScript["scripts/verify_ref.py"] --> ModelClass["AsmBinModel"]
        ModelClass --> MMap["mmap.mmap()"]
        ModelClass --> ViewQ8["_view_q8_0()"]
        ModelClass --> BPE["encode_bpe()"]
        ModelClass --> CompareAsm["subprocess: ./build/asm-llm"]
        ModelClass --> ComparePT["PyTorch BF16/FP32 Reference"]
    end
    Prompt --> RefScript
    RefScript --> CompareAsm
    RefScript --> ComparePT
```
*Diagram 1: Parity Verification Bridge between User Prompts and Reference Execution Code Entities.*

Sources: `scripts/verify_ref.py` [scripts/verify_ref.py:1-177]()

---

## 2. Bare-Metal OS Validation Suite (`verify_os.py`)

The script `scripts/verify_os.py` automates the execution and verification of Phase 2 bare-metal OS kernels (`asm-llm-os.elf`) inside QEMU [scripts/verify_os.py:1-13,89-109](). It verifies SMP core initialization, boot latencies, prefill/decode token throughput, interactive REPL sessions, and multi-turn chat correctness.

### Key Automation Functions
* `run_phase1(...)`: Executes the Phase 1 Linux binary (`./build/asm-llm`) with specified thread counts and prompts to establish baseline generation metrics [scripts/verify_os.py:20-41]().
* `parse_os_output(...)`: Parses raw serial output bytes from QEMU to extract metrics using regular expressions [scripts/verify_os.py:44-86](). It captures SMP online core counts, boot-to-first-token latency, prefill tok/s, decode tok/s, and active context limits [scripts/verify_os.py:47-85]().
* `run_os_batch(...)`: Spawns `qemu-system-x86_64` with KVM acceleration enabled (`-enable-kvm -cpu host`), passing the OS ELF kernel, the `.asmbin` model as an initrd, and boot command-line arguments via `-append` [scripts/verify_os.py:89-109]().
* `test_repl(...)`: Establishes a subprocess pipeline with interactive stdin/stdout redirection to test the OS terminal REPL, feeding multi-turn prompts and expecting shell prompts like `asm-llm> ` [scripts/verify_os.py:112-177]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        OSExec["QEMU Bare-Metal Execution"]
    end
    subgraph "CodeEntitySpace"
        VerifyOS["scripts/verify_os.py"] --> RunBatch["run_os_batch()"]
        RunBatch --> QEMUProc["qemu-system-x86_64 Process"]
        QEMUProc --> KernelELF["build/asm-llm-os.elf"]
        QEMUProc --> InitrdModel["models/qwen3-0.6b-q8_0.asmbin"]
        VerifyOS --> ParseOutput["parse_os_output()"]
        VerifyOS --> TestREPL["test_repl()"]
        TestREPL --> SubprocessREPL["subprocess.Popen(stdin/stdout)"]
    end
    OSExec --> VerifyOS
```
*Diagram 2: QEMU OS Validation Pipeline Mapping Natural Language Commands to QEMU Subprocess Entities.*

### Captured QEMU Metrics
The regex extraction patterns inside `parse_os_output` target specific serial log signatures generated by `asm-llm-os.elf`:
* **SMP Core Status**: `SMP : 16/16 x86-64 cores online` [scripts/verify_os.py:47]()
* **Boot Ready Latency**: `[asm-llm-os] boot : ready 12.4 ms | boot->1st-tok 45.2 ms` [scripts/verify_os.py:48]()
* **Prefill Performance**: `[asm-llm-os] prefill: 32 tok in 14.1 ms (2269.5 tok/s)` [scripts/verify_os.py:49]()
* **Decode Performance**: `[asm-llm-os] decode : 64 tok in 112.5 ms (568.9 tok/s, cores=16) ctx=96/2048` [scripts/verify_os.py:50]()

Sources: `scripts/verify_os.py` [scripts/verify_os.py:1-189]()

---

# Page: Gradient Verification

# Gradient Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-minigpt-train/model.asm](03-minigpt-train/model.asm)
- [scripts/verify_train_ref.py](scripts/verify_train_ref.py)

</details>



## Purpose and Scope

This page details the implementation and execution architecture of Phase 3 gradient verification via `scripts/verify_train_ref.py`, which rigorously compares `build/asm-gpt-train` against an independent PyTorch FP32 CPU reference implementation [scripts/verify_train_ref.py:1-16](). The verification harness enforces strict single-threaded or multi-threaded CPU execution (`CUDA_VISIBLE_DEVICES=""`) to validate cross-entropy loss parity, per-tensor analytical backward gradients, multi-step AdamW optimization trajectories, learning rate schedules, and thread determinism [scripts/verify_train_ref.py:3-16]().

Sources: [scripts/verify_train_ref.py:1-16]()

---

## 1. Parameter Layout and Model Equivalence

To ensure bit-for-bit or high-precision numerical parity between the pure x86-64 assembly trainer (`03-minigpt-train/model.asm`) and the reference PyTorch implementation (`scripts/verify_train_ref.py`), both architectures enforce an identical contiguous flat parameter array order [03-minigpt-train/model.asm:12-18](), [scripts/verify_train_ref.py:133-152]().

The parameter array sequence mapped by `MiniGPT.named_flat_params()` matches the assembly layout computed in `gpt_init_layout`:
1. Token Embedding tensor: `tok_emb` of size `[V, D]` [03-minigpt-train/model.asm:13](), [scripts/verify_train_ref.py:135]()
2. Per-layer transformer blocks (`l` from `0` to `L-1`):
   - Layer normalization 1 weight: `ln1` `[D]` [03-minigpt-train/model.asm:15](), [scripts/verify_train_ref.py:139]()
   - Query projection weight: `wq` `[D, D]` [03-minigpt-train/model.asm:15](), [scripts/verify_train_ref.py:140]()
   - Key projection weight: `wk` `[D, D]` [03-minigpt-train/model.asm:15](), [scripts/verify_train_ref.py:141]()
   - Value projection weight: `wv` `[D, D]` [03-minigpt-train/model.asm:15](), [scripts/verify_train_ref.py:142]()
   - Output projection weight: `wo` `[D, D]` [03-minigpt-train/model.asm:15](), [scripts/verify_train_ref.py:143]()
   - Layer normalization 2 weight: `ln2` `[D]` [03-minigpt-train/model.asm:16](), [scripts/verify_train_ref.py:144]()
   - SwiGLU gate projection: `wgate` `[FF, D]` [03-minigpt-train/model.asm:16](), [scripts/verify_train_ref.py:145]()
   - SwiGLU up projection: `wup` `[FF, D]` [03-minigpt-train/model.asm:16](), [scripts/verify_train_ref.py:146]()
   - SwiGLU down projection: `wdown` `[D, FF]` [03-minigpt-train/model.asm:16](), [scripts/verify_train_ref.py:147]()
3. Final layer normalization weight: `final_ln` `[D]` [03-minigpt-train/model.asm:17](), [scripts/verify_train_ref.py:150]()
4. Untied language modeling head: `lm_head` `[V, D]` [03-minigpt-train/model.asm:18](), [scripts/verify_train_ref.py:151]()

```mermaid
graph TD
    sub5["Natural Language Space: Parameter Array Mapping"]
    A["PyTorch MiniGPT named_flat_params"] -->|Dump Weights| B["Flat NumPy Array ndarray"]
    B -->|load_flat_weights| C["Assembly Param Arena model.asm"]
    C -->|gpt_forward & gpt_backward| D["Per-Tensor Gradients grads"]
    D -->|verify_train_ref.py comparison| E["Cosine Similarity & Max Abs Diff Check"]
```
Sources: [03-minigpt-train/model.asm:12-18](), [scripts/verify_train_ref.py:133-166]()

---

## 2. Verification Protocol and Test Suite

The verification harness `scripts/verify_train_ref.py` executes four distinct validation phases to guarantee correctness of the assembly engine:

1. **Forward Cross-Entropy Loss Parity**: Compares the scalar loss produced by `gpt_forward` against PyTorch's `F.cross_entropy`, ensuring absolute difference remains below `1e-5` [scripts/verify_train_ref.py:6]().
2. **Per-Tensor Analytical Backward Gradient Check**: Validates the analytical gradients across every individual parameter tensor (`tok_emb`, all layer norms, Q/K/V/O projections, SwiGLU gates, final norm, and LM head) against PyTorch autograd gradients [scripts/verify_train_ref.py:7-10](). The test enforces:
   - Cosine similarity > `0.99999` [scripts/verify_train_ref.py:9]()
   - Maximum absolute difference < `1e-4` [scripts/verify_train_ref.py:10]()
3. **10-Step Consecutive AdamW Trajectory**: Executes 10 training steps incorporating warmup/cosine learning rate scheduling and global gradient clipping, verifying that losses match within `1e-4` and final updated weights match within `1e-4` [scripts/verify_train_ref.py:11-13]() across both engines.
4. **Multi-Thread Determinism**: Runs the assembly engine with varying thread counts (`-t 1` vs `-t 8` vs `-t 16`) to confirm that losses, step-zero gradients, and final weights match deterministically [scripts/verify_train_ref.py:14-15]().

```mermaid
graph TD
    sub6["Code Entity Space: Verification Execution Flow"]
    F["verify_train_ref.py"] -->|Spawn Process| G["build/asm-gpt-train"]
    G -->|Compute Forward/Backward| H["Per-Tensor Gradients"]
    H -->|Compare Tensors| I["Cosine Similarity & Abs Diff Validation"]
    I -->|AdamW Optimization Steps| J["10-Step Trajectory Check"]
```
Sources: [scripts/verify_train_ref.py:3-16]()

---

## 3. Data Flow and Synchronization

During verification, weight states and gradient buffers are synchronized via binary serialization over temporary dump files or pipes. The PyTorch reference initializes identical pseudo-random weights, exports them via `dump_flat_weights()` [scripts/verify_train_ref.py:163-166](), and loads them into the assembly runtime. Gradients computed by `tp_mha_bwd`, `tp_swiglu_bwd`, and `tp_rmsnorm_bwd` [03-minigpt-train/model.asm:41-48]() are extracted and evaluated element-wise against PyTorch reference tensors.

Sources: [03-minigpt-train/model.asm:41-48](), [scripts/verify_train_ref.py:163-166]()

---

# Page: Glossary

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