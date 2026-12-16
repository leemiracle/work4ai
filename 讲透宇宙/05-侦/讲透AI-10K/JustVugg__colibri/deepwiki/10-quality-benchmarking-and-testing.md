<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 10 Quality Benchmarking and Testing · fetched 2026-11-19 -->

# Quality Benchmarking and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [c/tests/README_efficiency.md](c/tests/README_efficiency.md)
- [c/tests/test_efficiency_report.py](c/tests/test_efficiency_report.py)
- [c/tests/test_inefficiency.py](c/tests/test_inefficiency.py)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tools/efficiency.py](c/tools/efficiency.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)

</details>



This page provides an overview of the evaluation and testing infrastructure for the colibrì project. The system is designed to ensure that the 4-bit quantized streaming MoE engines (such as GLM-5.2) maintain high quality relative to published FP8/BF16 baselines while remaining performant and stable across different hardware configurations.

For detailed documentation on specific components, see:
- [Evaluation Harness and Benchmarks](#10.1)
- [Test Infrastructure](#10.2)

## Quality Assurance Overview

The colibrì quality stack bridges the gap between raw C implementation and high-level LLM performance metrics. It consists of three primary layers:
1.  **Unit and Regression Testing**: C-level kernels and Python-level API stability tests [c/tests/test_inefficiency.py:1-16]().
2.  **Teacher-Forcing Validation**: Comparing engine outputs against reference tensors (e.g., `ref.json`) or tiny random-init oracles [CONTRIBUTING.md:7-17]().
3.  **Benchmark Evaluation**: Measuring zero-shot accuracy on standard datasets (MMLU, HellaSwag, etc.) using log-likelihood scoring [c/tools/eval_glm.py:1-7]().

### From Code to Evaluation Space

The following diagram illustrates how internal C engine components are mapped to evaluation tasks and benchmark utilities.

**System to Code Mapping: Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [HellaSwag/MMLU/ARC] --> |"JSONL Tasks"| D1["eval_glm.py"]
        [User Prompts] --> |"Chat/Serve"| D2["openai_server.py"]
    end

    subgraph "Code Entity Space"
        D1 --> |"run_score mode"| E1["colibri.c"]
        D2 --> |"Subprocess"| E1
        
        E1 --> |"Log-Likelihood"| K1["sample.h"]
        E1 --> |"Tokenization"| K2["tok.h"]
        E1 --> |"Weight Access"| K3["st.h"]
        
        K1 --> |"LogProb calculation"| E1
    end

    subgraph "Data & Tensors"
        K3 --> |"O_DIRECT Load"| T1["*.safetensors"]
        K2 --> |"Regex Split"| T2["tokenizer.json"]
    end
```
Sources: [c/tools/eval_glm.py:1-24](), [c/tests/test_inkling_prefix_serve.py:49-64](), [c/tests/test_inefficiency.py:29-36]()

## Evaluation Harness and Benchmarks (#10.1)

The evaluation harness, `eval_glm.py`, implements an EleutherAI-style log-likelihood evaluation. Instead of generating text (which is slow and non-deterministic), the engine calculates the log-probability of specific multiple-choice completions [c/tools/eval_glm.py:3-7]().

### Key Features
*   **Log-Likelihood Scoring**: Uses the engine's `run_score` mode to evaluate completion options in a single forward pass [c/tools/eval_glm.py:4-5]().
*   **Benchmark Support**: Evaluates common datasets including HellaSwag, ARC-Challenge, MMLU, Winogrande, PIQA, and OpenBookQA [c/tools/eval_glm.py:15-16]().
*   **Prefix Handling**: Automatically prepends GLM-specific control tokens like `[gMASK]<sop>` to maintain distribution alignment [c/tools/eval_glm.py:51-62]().
*   **Accuracy Reporting**: Generates both raw accuracy (`acc`) and length-normalized accuracy (`acc_norm`) per task [c/tools/eval_glm.py:83-98]().
*   **Expert Affinity**: Tools like `expert_atlas analyze.py` cluster topic-affinity to visualize MoE routing patterns.

For details, see [Evaluation Harness and Benchmarks](#10.1).

Sources: [c/tools/eval_glm.py:1-118]()

## Test Infrastructure (#10.2)

The test infrastructure ensures the reliability of the core C engine and its Python wrappers. It spans from SIMD kernel verification to end-to-end API testing and efficiency regression guards.

### Test Categories
| Category | Scope | Key Components |
| :--- | :--- | :--- |
| **Kernels** | Low-level math | `test_idot`, `test_i4_grouped`, `test_e8_kernel` [c/tests/test_inefficiency.py:85-86]() |
| **I/O** | Safetensors & NVMe | `test_st`, `test_st_mirror`, `test_st_pread` [c/tests/test_inefficiency.py:70-71]() |
| **Codec** | Entropy coding | `test_rans`, `fuzz_rans` [.github/workflows/ci.yml:25-27]() |
| **API** | Server stability | `test_openai_server`, `test_anthropic_messages` |
| **Logic** | Decoding & Planning | `test_grammar`, `test_resource_plan`, `test_inkling_prefix_serve` [c/tests/test_inkling_prefix_serve.py:1-7]() |
| **Efficiency** | Performance Regression | `test_inefficiency.py`, `test_efficiency_report.py` [c/tests/test_inefficiency.py:1-16]() |

### Infrastructure Orchestration
The CI pipeline executes tests across Linux, macOS, and Windows (via MSYS2/UCRT64) [.github/workflows/ci.yml:58-74](). The `test_inefficiency.py` suite specifically gates CI by asserting throughput floors and ensuring a fully-resident tiny model is not I/O bound [c/tests/test_inefficiency.py:117-130]().

**System to Code Mapping: Testing Architecture**
```mermaid
graph LR
    subgraph "Orchestration"
        CI[".github/workflows/ci.yml"] --> |"make test-c"| TC["C Binaries"]
        CI --> |"pytest / unittest"| TP["Python Tests"]
    end

    subgraph "C Engine Tests"
        TC --> |"Kernel Validation"| Q["quant.h"]
        TC --> |"I/O Validation"| ST["st.h"]
        TC --> |"Token Validation"| TK["tok.h"]
    end

    subgraph "Regression & Efficiency"
        TP --> |"Telemetry Parse"| EFF["tools/efficiency.py"]
        EFF --> |"Assert Floors"| TIE["test_inefficiency.py"]
        TP --> |"Optimization Dossier"| TER["test_efficiency_report.py"]
    end
```
Sources: [.github/workflows/ci.yml:9-19](), [c/tests/test_inefficiency.py:17-36](), [c/tools/efficiency.py:1-21]()

For details, see [Test Infrastructure](#10.2).

## Hardware and Efficiency Dossier

Performance is monitored through a specialized "dossier" system (`test_efficiency_report.py`). Unlike pass/fail tests, this tool generates an exhaustive optimization report answering:
*   **Provenance**: What is running, on what hardware, with what effective config [c/tests/test_efficiency_report.py:114-129]().
*   **Throughput**: Measured `tok/s` and forward latency percentiles (p50/p90/p99) [c/tests/test_efficiency_report.py:131-148]().
*   **Bottlenecks**: Breakdown of time spent in expert-I/O, matmul, attention, and LM-head [c/tests/test_efficiency_report.py:150-165]().
*   **Verdicts**: Automated flagging of inefficiencies like low cache hit rates or high tail ratios [c/tests/test_efficiency_report.py:37-43]().

Sources: [c/tests/test_efficiency_report.py:1-26](), [c/tests/README_efficiency.md:7-11]()

---

