<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 8 Performance and Benchmarks · fetched 2026-11-26 -->

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [assets/minicpm3/code_interpreter.gif](assets/minicpm3/code_interpreter.gif)
- [assets/minicpm3/eval_needle.jpeg](assets/minicpm3/eval_needle.jpeg)
- [assets/minicpm3/function_call.gif](assets/minicpm3/function_call.gif)
- [assets/minicpm4/benchmark.png](assets/minicpm4/benchmark.png)
- [assets/minicpm4/benchmark4.1.png](assets/minicpm4/benchmark4.1.png)
- [assets/minicpm5/public_leaderboard.png](assets/minicpm5/public_leaderboard.png)
- [assets/minicpm5/public_leaderboard_cn.png](assets/minicpm5/public_leaderboard_cn.png)
- [assets/minicpm5/public_leaderboard_en.png](assets/minicpm5/public_leaderboard_en.png)
- [assets/minicpm5/public_leaderboard_radar_cn.png](assets/minicpm5/public_leaderboard_radar_cn.png)
- [assets/minicpm5/public_leaderboard_radar_en.png](assets/minicpm5/public_leaderboard_radar_en.png)
- [assets/minicpm5/rl_gains.png](assets/minicpm5/rl_gains.png)
- [assets/minicpm5/rl_overlong.png](assets/minicpm5/rl_overlong.png)

</details>



This document provides a high-level technical overview of the performance landscape for the MiniCPM model family. It details the evaluation methodologies, cross-generational performance trajectories, and efficiency metrics that define the project's focus on "Small Model, Big Wisdom."

For detailed results and granular data tables, refer to the child pages listed in the [Scoping](#scoping-this-page-has-child-pages) section.

## Benchmark Overview and Methodology

The MiniCPM family is evaluated using a multi-dimensional framework that spans general language understanding, specialized reasoning, tool-use proficiency, and long-context stability.

### Evaluation Framework Architecture

The following diagram illustrates how the evaluation logic bridges the gap between high-level benchmark categories and the underlying model entities and code-based parsers.

```mermaid
graph TB
    subgraph "Benchmark Categories"
        GENERAL["General Language<br/>MMLU, C-Eval, CMMLU"]
        REASONING["Reasoning & Code<br/>GSM8K, MathBench, LiveCodeBench"]
        LONGCTX["Long Context<br/>128K NIAH, InfiniteBench"]
        TOOL["Tool Use & Agents<br/>BFCL, MCP Tool Use"]
    end
    
    subgraph "Evaluation Logic & Parsers"
        BENCHMARK["benchmark.py<br/>Standard Evals"]
        TOOLPARSER["minicpm5xml_tool_parser.py<br/>XML-based Tool Call Eval"]
        LONG_ADAPT["InfLLM-V2 / SALA<br/>Sparse/Linear Logic"]
    end
    
    subgraph "Model Entities"
        CPM3["MiniCPM3-4B"]
        CPM4["MiniCPM4-8B"]
        CPM5["MiniCPM5-1B<br/>(Dense Flagship)"]
        SALA["MiniCPM-SALA<br/>(Hybrid Architecture)"]
    end
    
    GENERAL --> BENCHMARK
    REASONING --> BENCHMARK
    LONGCTX --> LONG_ADAPT
    TOOL --> TOOLPARSER
    
    BENCHMARK --> CPM3
    BENCHMARK --> CPM4
    BENCHMARK --> CPM5
    TOOLPARSER --> CPM5
    LONG_ADAPT --> SALA
```

Sources: [assets/minicpm5/public_leaderboard.png](), [assets/minicpm4/benchmark.png](), [assets/minicpm5/public_leaderboard_radar_en.png]()

## Cross-Generation Performance Analysis

### Model Evolution and Feature Mapping

Each generation of MiniCPM introduces specific architectural or training innovations that correspond to specific code implementations and capabilities.

```mermaid
graph TD
    subgraph "Natural Language Space (Model Versions)"
        V3["MiniCPM3-4B"]
        V4["MiniCPM4-8B"]
        V5["MiniCPM5-1B"]
        VSALA["MiniCPM-SALA"]
    end

    subgraph "Code Entity Space (Core Features)"
        V3_FEAT["LLMxMapReduce<br/>RAG-LoRA Implementation"]
        V4_FEAT["EAGLE3 Speculative Decoding<br/>Trainable Sparse Attention"]
        V5_FEAT["Hybrid Reasoning (enable_thinking)<br/>On-Policy Distillation (OPD)"]
        VSALA_FEAT["Lightning Attention<br/>InfLLM-V2 Sparse Attention"]
    end

    V3 --> V3_FEAT
    V4 --> V4_FEAT
    V5 --> V5_FEAT
    VSALA --> VSALA_FEAT
```

Sources: [assets/minicpm5/public_leaderboard_radar_en.png](), [assets/minicpm4/benchmark4.1.png](), [assets/minicpm3/code_interpreter.gif]()

### MiniCPM5-1B Performance Highlights
MiniCPM5-1B represents a significant leap in efficiency for 1B-parameter models. Its performance is characterized by:
*   **Public Leaderboard Standing**: Achieving an average score of 67.8 across English and Chinese benchmarks, rivaling 7B-8B class models.
*   **RL Training Gains**: A two-stage Reinforcement Learning process significantly boosted reasoning and tool-use capabilities compared to SFT baselines.
*   **Response Optimization**: Systematic reduction of "overlong" responses through RL, ensuring concise and accurate outputs.
*   **Hybrid Reasoning**: Implementation of `enable_thinking` allows the model to toggle between high-speed standard inference and deep-reasoning "think" modes.

For details, see [MiniCPM5 Benchmarks](#8.1).

Sources: [assets/minicpm5/rl_gains.png](), [assets/minicpm5/rl_overlong.png](), [assets/minicpm5/public_leaderboard_en.png](), [assets/minicpm5/public_leaderboard_cn.png]()

## Efficiency and Optimization Metrics

### Long Context and Speculative Speedups
*   **MiniCPM4.1**: Integrated speculative decoding (EAGLE3) and trainable sparse attention to maintain 128K context window performance with high accuracy (Needle-in-a-Haystack).
*   **MiniCPM-SALA**: A hybrid architecture (25% Sparse Attention, 75% Linear Attention) designed for million-token context modeling, delivering a 3.5× inference speedup over standard Transformer architectures.

For details, see [MiniCPM4 and SALA Benchmarks](#8.2).

Sources: [assets/minicpm4/benchmark4.1.png](), [assets/minicpm3/eval_needle.jpeg]()

### Inference Framework Throughput

The MiniCPM family leverages specialized kernels and frameworks to maximize hardware utilization:

| Framework | Primary Optimization | Primary Model Target | Typical Speedup |
| :--- | :--- | :--- | :--- |
| **vLLM** | PagedAttention / Tool Plugins | MiniCPM5-1B | ~4.0x vs HF |
| **CPM.cu** | Sparse Attention Kernels | MiniCPM4 | ~3.5x vs HF |
| **SGLang** | RadixAttention Prefix Caching | MiniCPM3 | ~3.0x vs HF |
| **llama.cpp** | GGUF Quantization (Q4_K_M) | All (Edge/CPU) | ~2.0x vs FP16 |

Sources: [assets/minicpm4/benchmark.png](), [assets/minicpm3/function_call.gif]()

## SCOPING: This page has child pages

This is a PARENT page. The following child pages provide granular technical data:
- [MiniCPM5 Benchmarks](#8.1) — Detailed benchmark results for MiniCPM5-1B on public leaderboards, reasoning tasks, code generation, and tool use. Covers RL training gains, overlong response reduction, and comparison with larger models.
- [MiniCPM4 and SALA Benchmarks](#8.2) — Performance analysis for MiniCPM4/4.1 (speculative decoding speed, 128K NIAH, efficiency) and MiniCPM-SALA (3.5× inference speedup, long-context evaluation, ultra-long text benchmarks).

---

