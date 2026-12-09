<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 5 Command Line Interface · fetched 2026-11-28 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/cli/main.py](auto_round/cli/main.py)
- [auto_round/cli/parser.py](auto_round/cli/parser.py)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)
- [test/unit/common/models/test_audio_model.py](test/unit/common/models/test_audio_model.py)
- [test/unit/common/utils/test_cli_usage.py](test/unit/common/utils/test_cli_usage.py)
- [test/unit/test_cuda/algorithms/test_alg_ext.py](test/unit/test_cuda/algorithms/test_alg_ext.py)

</details>



This page provides a high-level overview of the AutoRound Command Line Interface (CLI). The CLI serves as the primary entry point for users to quantize, export, and evaluate models directly from the terminal without writing custom Python scripts. 

For deep technical details, see the child pages:
- **[CLI Architecture](#5.1)** — Detailed breakdown of subcommand routing, argument parsing, and entry point registration.
- **[CLI Argument Reference](#5.2)** — Comprehensive reference for all CLI flags, scheme/format settings, and environment variables.

---

## Overview of CLI Entry Points

AutoRound exposes several console script entry points defined in package configuration (`__main__.py` and `setup.py`), which all route through the central runner logic in `auto_round/cli/main.py` [auto_round/__main__.py:15-20](). These entry points map directly to different quantization recipes and trade-offs between accuracy, speed, and memory consumption.

```mermaid
flowchart TD
    subgraph "Console Scripts [auto_round/__main__.py]"
        AR["auto-round"]
        ARB["auto-round-best"]
        ARL["auto-round-light"]
        ARR["auto-round-rtn"]
        ARE["auto-round-eval"]
    end

    subgraph "CLI Main Dispatch [auto_round/cli/main.py]"
        Run["run()"]
        RunBest["run_best()"]
        RunLight["run_light()"]
        RunRTN["run_rtn()"]
        RunEval["run_eval()"]
    end

    AR --> Run
    ARB --> RunBest
    ARL --> RunLight
    ARR --> RunRTN
    ARE --> RunEval
```
Sources: [auto_round/__main__.py:15-20](), [auto_round/cli/main.py:1-20]()

---

## Command Variants and Recipes

The CLI utilizes preset "recipes" that automatically configure optimization parameters such as the number of calibration samples (`nsamples`), training iterations (`iters`), and sequence lengths (`seqlen`) [auto_round/cli/main.py:132-156]().

| Command | Entry Function | Default Iterations | Default Samples | Purpose / Target Scenario |
| :--- | :--- | :--- | :--- | :--- |
| `auto-round` | `run()` [auto_round/__main__.py:17]() | 200 [auto_round/cli/main.py:135]() | 128 [auto_round/cli/main.py:137]() | Standard balanced quantization for most LLMs. |
| `auto-round-best` | `run_best()` [auto_round/__main__.py:17]() | 1000 [auto_round/cli/main.py:142]() | 512 [auto_round/cli/main.py:144]() | Maximized accuracy at the cost of longer tuning time. |
| `auto-round-light` | `run_light()` [auto_round/__main__.py:17]() | 50 [auto_round/cli/main.py:149]() | 128 [auto_round/cli/main.py:151]() | Fast exploratory tuning using SignSGD. |
| `auto-round-rtn` | `run_rtn()` [auto_round/__main__.py:17]() | 0 [auto_round/cli/main.py:154]() | 1 [auto_round/cli/main.py:154]() | Zero-shot Round-to-Nearest (fast baseline). |

Sources: [auto_round/__main__.py:15-20](), [auto_round/cli/main.py:132-156]()

---

## CLI Architecture & Internals

The CLI internals manage command parsing via `argparse`, subcommand dispatching, and dynamic algorithm flag resolution [auto_round/cli/main.py:4-11](). Parsed arguments are mapped into standard AutoRound configuration structures (`QuantizationConfig`, `TuningExtraConfig`, etc.).

For a complete breakdown of subcommand routing, parser groups in `auto_round/cli/parser.py`, and how setup scripts register console scripts, see **[CLI Architecture](#5.1)**.

Sources: [auto_round/cli/main.py:1-20](), [auto_round/cli/parser.py:1-15]()

---

## CLI Argument Reference

AutoRound supports a broad range of configuration options covering runtime hardware targets, quantization schemes (such as `W4A16`, `MXFP4`, `GGUF`), mixed-precision AutoScheme allocations, and evaluation harnesses.

For a full parameter dictionary, default values, and environment variable overrides (e.g., `AR_AUTO_SCHEME_NSAMPLES`), see **[CLI Argument Reference](#5.2)**.

Sources: [auto_round/cli/parser.py:56-123](), [auto_round/eval/eval_cli.py:33-128]()

---

