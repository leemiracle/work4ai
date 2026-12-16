<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 5 Phase 3: Mini-GPT Training Engine · fetched 2026-12-07 -->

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

