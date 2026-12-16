<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 3 Phase 1: Qwen3 Linux Inference Engine · fetched 2026-12-07 -->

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

