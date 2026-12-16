<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 1 Overview · fetched 2026-12-07 -->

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

