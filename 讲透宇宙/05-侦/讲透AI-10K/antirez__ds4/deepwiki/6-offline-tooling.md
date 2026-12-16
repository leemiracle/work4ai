<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 6 Offline Tooling · fetched 2026-11-19 -->

# Offline Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gguf-tools/README.md](gguf-tools/README.md)
- [gguf-tools/deepseek41_quantize.py](gguf-tools/deepseek41_quantize.py)
- [gguf-tools/deepseek41_validate_gguf.py](gguf-tools/deepseek41_validate_gguf.py)

</details>



The `ds4` repository provides a comprehensive suite of offline utilities designed to bridge the gap between raw model weights (Hugging Face `safetensors`) and a production-ready inference environment. These tools facilitate quantization, importance matrix (`imatrix`) generation, performance profiling, capability evaluation, and runtime behavior modification through activation steering.

While the core inference engine is optimized for high-performance execution, these offline tools prioritize model quality, mathematical validation, and hardware-specific benchmarking.

## 1. GGUF Quantization Tools (`gguf-tools/`)

The quantization pipeline converts high-precision weights into memory-efficient formats such as `Q8_0`, `Q4_K`, `Q2_K`, `IQ2_XXS`, and `MXFP4`. This process is critical for running the DeepSeek-V4 and subsequent model families on consumer and edge hardware.

### Quantization Pipeline
The primary tool, `deepseek4-quantize.c`, is a standalone C application that maps Hugging Face `safetensors` to GGUF structures [gguf-tools/README.md:8](). It handles safetensors index/header loading, FP8 E4M3 + E8M0 dequantization for dense tensors, packed FP4 + E8M0 dequantization for routed experts, and local quantization types [gguf-tools/README.md:9-11](). The `quants.c/h` library provides the underlying quantization implementations, defining block sizes and traits for various GGUF types [gguf-tools/README.md:9-11]().
*   **Imatrix Integration**: The quantizer uses activation statistics from a calibration corpus to weight quantization error [gguf-tools/README.md:117-138](). The calibration scripts generate realistic chat and tool-use prompts to ensure low-bit routed MoE experts are calibrated against representative workloads [gguf-tools/README.md:117-121]().
*   **Model-Specific Pipelines**: Includes scripts such as `glm53_quantize.py` for GLM 5.3 manifests, `deepseek41_quantize.py` for DeepSeek V4.1 Flash [gguf-tools/deepseek41_quantize.py:1-7](), and specific packer scripts for Qwen4 n-grams and shards like `qwen4_iq2.py` for mixed IQ2_XXS/MXFP4 weights and `qwen4_native_ngrams.py` for appending BF16 n-gram shards [gguf-tools/README.md:18-20, 86-92]().
*   **Expert Splicing**: Utilities like mixed-expert layer splicers allow for creating mixed-precision GGUFs by combining layers from different quantization runs.

For details, see [GGUF Quantization Tools (gguf-tools/)](#6.1).

**Sources:** [gguf-tools/README.md:8-11, 18-20, 86-92, 117-138](), [gguf-tools/deepseek41_quantize.py:1-7]()

---

## 2. Quality Testing and Scoring

To ensure quantization does not degrade model intelligence, the `gguf-tools/quality-testing/` suite calculates the Negative Log-Likelihood (NLL) and top-logprob agreement of local GGUF files against hosted reference manifests.

### Evaluation Workflow
*   **Data Collection**: `collect_official.py` fetches deterministic continuations from reference APIs or open endpoints. Curated fixture sets compare local GGUF variants [gguf-tools/README.md:14-15]().
*   **Scoring & Validation**: The `score_official.c` utility computes metrics including target-token logprobs and matches against reference API outputs. Scripts like `compare_scores`, `validate_scores`, and `compare_frontier_logits` track regression across model checkpoints.

For details, see [Quality Testing and Scoring](#6.2).

**Sources:** [gguf-tools/README.md:14-15]()

---

## 3. Speed Benchmarking (`ds4-bench` / `speed-bench/`)

The `ds4-bench` binary and accompanying scripts provide a standardized methodology for measuring inference performance across varying context lengths and concurrent workloads.

### Methodology: Frontier Sweep
Instead of single-point measurements, benchmarking utilities perform a "frontier sweep" to observe performance degradation as the KV cache grows:
*   **Parameters**: Uses flags like `--ctx-start`, `--ctx-max`, `--step-incr`, and `--gen-tokens` to define sweep boundaries.
*   **Metrics**: Measures prefill and generation throughput (TPS) using standard benchmark corpora (e.g., `promessi_sposi.txt`).
*   **Visualization**: Results are output in CSV format and can be converted into SVG graphs via `plot_speed.py`.
*   **Concurrency & Special Benches**: Measures multi-session behavior through `session_concurrency_bench.c` and `serve_concurrency_bench.py`, alongside Metal decode-schedule and prefill-variant A/B harnesses.

For details, see [Speed Benchmarking (ds4-bench / speed-bench/)](#6.3).

**Sources:** No new information.

---

## 4. Capability Evaluation (`ds4-eval`)

`ds4-eval` is a specialized binary for testing model reasoning capabilities using embedded subsets of academic benchmarks.

### Embedded Datasets and Logic
The utility includes curated questions from benchmarks such as GPQA Diamond, SuperGPQA, AIME 2025, COMPSEC, and custom hard suites within `ds4_eval_cases.c`.

The tool features a two-pane ANSI TUI with a Think Mode budget controller to enforce token limits during evaluation. It implements model grading logic to parse answers, handle context auto-sizing, and log performance results while adhering to licensing specified in `EVAL_DATA.md`.

For details, see [Capability Evaluation (ds4-eval)](#6.4).

**Sources:** No new information.

---

## 5. Directional Steering (`dir-steering/`)

Directional steering is a runtime activation-editing subsystem that allows users to modify model behavior (such as succinctness vs. verbosity) without fine-tuning.

### Steering Mechanism
The tool applies a low-rank edit to activations at specific model layers using a pre-calculated direction vector:
```text
y = y - scale * direction[layer] * dot(direction[layer], y)
```
Positive scales suppress the represented direction, while negative scales amplify it.

### Workflow
1.  **Extraction**: `build_direction.py` compares paired prompt files (`good-file` vs `bad-file`) to extract per-layer normalized `f32` vectors.
2.  **Inference**: The `--dir-steering-file`, `--dir-steering-ffn`, and `--dir-steering-attn` flags in the `ds4` CLI apply the steering during runtime.
3.  **Evaluation**: `run_sweep.py` evaluates different scaling strengths across a fixed prompt set.

For details, see [Directional Steering (dir-steering/)](#6.5).

**Sources:** No new information.

---

## Tooling System Map

The following diagram illustrates how offline tools interact with model weights and the runtime engine.

### Tooling Workflow Diagram
```mermaid
graph TD
    subgraph "External Resources"
        HF[""HF safetensors""]
        API[""Reference API / OpenRouter""]
        CORPUS[""Benchmark Corpus""]
    end

    subgraph "Offline Tooling"
        QTOOL_C[""deepseek4-quantize.c""]
        QTOOL_PY_DS41[""deepseek41_quantize.py""]
        QTOOL_PY_QWEN[""qwen4_iq2.py / qwen4_native_ngrams.py""]
        SFIX[""score_official.c""]
        DBENCH[""ds4-bench""]
        DEVAL[""ds4-eval""]
        STEER_BUILD[""build_direction.py""]
    end

    subgraph "Runtime Engine"
        DS4_CLI[""ds4 CLI""]
        GGUF[""Model GGUF File""]
    end

    HF --> QTOOL_C
    HF --> QTOOL_PY_DS41
    HF --> QTOOL_PY_QWEN
    QTOOL_C -- "Quantized GGUF" --> GGUF
    QTOOL_PY_DS41 -- "Quantized GGUF" --> GGUF
    QTOOL_PY_QWEN -- "Quantized GGUF" --> GGUF
    API -- "Reference Data" --> SFIX
    GGUF --> SFIX
    GGUF --> DBENCH
    CORPUS -- "Input" --> DBENCH
    GGUF --> DEVAL
    GGUF --> DS4_CLI
    STEER_BUILD -- "direction.f32" --> DS4_CLI
```
**Sources:** [gguf-tools/README.md:8, 18-20, 86-92](), [gguf-tools/deepseek41_quantize.py:1-7]()

### Data Flow: Evaluation and Scoring
This diagram tracks how raw data is transformed into quality metrics using offline scoring entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PROMPT_NL[""Prompt Sets""]
        TARGET_NL[""Reference Continuations""]
    end

    subgraph "Code Entity Space"
        COLLECT[""collect_official.py""]
        SCORE[""score_official.c""]
        MANIFEST[""manifest.tsv""]
        GGUF_FILE[""ds4flash.gguf""]
    end

    PROMPT_NL --> COLLECT
    TARGET_NL --> COLLECT
    COLLECT -- "Generates" --> MANIFEST
    MANIFEST --> SCORE
    GGUF_FILE --> SCORE
    SCORE -- "NLL / Top-Logprob" --> METRICS[""Quality Metrics""]
```
**Sources:** [gguf-tools/README.md:14-15]()

---

