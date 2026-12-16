<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 3 Performance & Benchmarks · fetched 2026-12-14 -->

# Performance & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/Bench.png](figures/Bench.png)

</details>



## Purpose and Scope

This page presents MiniMax-M2's performance characteristics and benchmark results across coding, agentic, and general intelligence tasks. It documents the evaluation methodologies, comparative results against other frontier models, and explains how the model's Mixture-of-Experts architecture contributes to its performance profile.

For information about the underlying MoE architecture that enables these performance characteristics, see [Model Architecture](#2). For details on interleaved thinking and its impact on reasoning performance, see [Interleaved Thinking System](#2.2). For specific coding and agentic benchmark details, see [Coding & Agentic Benchmarks](#3.1). For intelligence benchmark details, see [Intelligence Benchmarks](#3.2).

---

## Performance Overview

MiniMax-M2 achieves frontier-level performance on coding and agentic tasks while maintaining a compact 10B active parameter footprint from its 230B total parameter MoE architecture. According to Artificial Analysis benchmarks, **MiniMax-M2 ranks #1 among open-source models globally** with a composite intelligence score of 61, surpassing GLM-4.6 (56), DeepSeek-V3.2 (57), and Claude Sonnet 4 (57).

### Key Performance Characteristics

| Characteristic | Value | Impact |
|---|---|---|
| Active Parameters | 10B | Lower latency per request |
| Total Parameters | 230B | Maintains frontier capability |
| Context Length (4-GPU) | 400K tokens | Long document processing |
| Context Length (8-GPU) | 3M tokens | Multi-file repository analysis |
| Throughput | Higher than dense models | More concurrent agent loops |
| Unit Economics | Lower cost per token | Better scaling for production |

**Sources:** [README.md:42-63](), [README.md:121-131]()

---

## Benchmark Category Taxonomy

The following diagram illustrates how MiniMax-M2's benchmarks are organized into evaluation domains:

```mermaid
graph TB
    subgraph "Benchmark Categories"
        CAT["Performance & Benchmarks<br/>(README.md:42-117)"]
    end
    
    subgraph "Coding & Agentic Domain"
        CODING["Coding & Agentic Benchmarks<br/>(README.md:66-95)"]
        SWE["SWE-bench Suite<br/>Verified, Multi, Multilingual"]
        TERMINAL["Terminal-Bench<br/>CLI execution tasks"]
        BROWSER["Browser Tasks<br/>BrowseComp, BrowseComp-zh"]
        AGENT["Agent Tasks<br/>GAIA, HLE, AgentCompany"]
        SPECIAL["Specialized Tasks<br/>ArtifactsBench, τ²-Bench, FinSearchComp"]
    end
    
    subgraph "Intelligence Domain"
        INTEL["Intelligence Benchmarks<br/>(README.md:99-117)"]
        MATH["Mathematics<br/>AIME25"]
        SCIENCE["Science & Reasoning<br/>MMLU-Pro, GPQA-Diamond"]
        CODING_INT["Coding Intelligence<br/>LiveCodeBench, SciCode"]
        INSTRUCTION["Instruction Following<br/>IFBench, AA-LCR"]
        HARD["Hard Variants<br/>Terminal-Bench-Hard, τ²-Bench-Telecom"]
    end
    
    subgraph "Composite Metrics"
        AA["AA Intelligence Score<br/>(README.md:115)"]
    end
    
    CAT --> CODING
    CAT --> INTEL
    
    CODING --> SWE
    CODING --> TERMINAL
    CODING --> BROWSER
    CODING --> AGENT
    CODING --> SPECIAL
    
    INTEL --> MATH
    INTEL --> SCIENCE
    INTEL --> CODING_INT
    INTEL --> INSTRUCTION
    INTEL --> HARD
    
    INTEL --> AA
```

**Sources:** [README.md:66-117]()

---

## Comprehensive Benchmark Results

### Coding & Agentic Benchmarks

MiniMax-M2 demonstrates strong performance across real-world end-to-end coding and agentic workflows, including repository editing, command execution, web browsing, and solution delivery.

| Benchmark | MiniMax-M2 | Claude Sonnet 4 | Claude Sonnet 4.5 | Gemini 2.5 Pro | GPT-5 (thinking) | GLM-4.6 | Kimi K2 0905 | DeepSeek-V3.2 |
|-----------|------------|-----------------|-------------------|----------------|------------------|---------|--------------|----------------|
| **SWE-bench Verified** | 69.4 | 72.7* | 77.2* | 63.8* | 74.9* | 68* | 69.2* | 67.8* |
| **Multi-SWE-Bench** | 36.2 | 35.7* | 44.3 | — | — | 30 | 33.5 | 30.6 |
| **SWE-bench Multilingual** | 56.5 | 56.9* | 68 | — | — | 53.8 | 55.9* | 57.9* |
| **Terminal-Bench** | 46.3 | 36.4* | 50* | 25.3* | 43.8* | 40.5* | 44.5* | 37.7* |
| **ArtifactsBench** | 66.8 | 57.3* | 61.5 | 57.7* | 73* | 59.8 | 54.2 | 55.8 |
| **BrowseComp** | 44 | 12.2 | 19.6 | 9.9 | 54.9* | 45.1* | 14.1 | 40.1* |
| **BrowseComp-zh** | 48.5 | 29.1 | 40.8 | 32.2 | 65 | 49.5 | 28.8 | 47.9* |
| **GAIA (text only)** | 75.7 | 68.3 | 71.2 | 60.2 | 76.4 | 71.9 | 60.2 | 63.5 |
| **xbench-DeepSearch** | 72 | 64.6 | 66 | 56 | 77.8 | 70 | 61 | 71 |
| **HLE (w/ tools)** | 31.8 | 20.3 | 24.5 | 28.4* | 35.2* | 30.4* | 26.9* | 27.2* |
| **τ²-Bench** | 77.2 | 65.5* | 84.7* | 59.2 | 80.1* | 75.9* | 70.3 | 66.7 |
| **FinSearchComp-global** | 65.5 | 42 | 60.8 | 42.6* | 63.9* | 29.2 | 29.5* | 26.2 |
| **AgentCompany** | 36 | 37 | 41 | 39.3* | — | 35 | 30 | 34 |

*Note: Asterisks (*) indicate data from official tech reports or blogs. All other metrics use standardized evaluation methods.*

**Sources:** [README.md:70-95]()

### Intelligence Benchmarks

MiniMax-M2 aligns with Artificial Analysis benchmarking methodology, which aggregates challenging benchmarks to reflect broader intelligence across mathematics, science, instruction following, coding, and tool use.

| Metric (AA) | MiniMax-M2 | Claude Sonnet 4 | Claude Sonnet 4.5 | Gemini 2.5 Pro | GPT-5 (thinking) | GLM-4.6 | Kimi K2 0905 | DeepSeek-V3.2 |
|-------------|------------|-----------------|-------------------|----------------|------------------|---------|--------------|----------------|
| **AIME25** | 78 | 74 | 88 | 88 | 94 | 86 | 57 | 88 |
| **MMLU-Pro** | 82 | 84 | 88 | 86 | 87 | 83 | 82 | 85 |
| **GPQA-Diamond** | 78 | 78 | 83 | 84 | 85 | 78 | 77 | 80 |
| **HLE (w/o tools)** | 12.5 | 9.6 | 17.3 | 21.1 | 26.5 | 13.3 | 6.3 | 13.8 |
| **LiveCodeBench** | 83 | 66 | 71 | 80 | 85 | 70 | 61 | 79 |
| **SciCode** | 36 | 40 | 45 | 43 | 43 | 38 | 31 | 38 |
| **IFBench** | 72 | 55 | 57 | 49 | 73 | 43 | 42 | 54 |
| **AA-LCR** | 61 | 65 | 66 | 66 | 76 | 54 | 52 | 69 |
| **τ²-Bench-Telecom** | 87 | 65 | 78 | 54 | 85 | 71 | 73 | 34 |
| **Terminal-Bench-Hard** | 24 | 30 | 33 | 25 | 31 | 23 | 23 | 29 |
| **AA Intelligence** | **61** | 57 | 63 | 60 | 69 | 56 | 50 | 57 |

**Sources:** [README.md:103-117]()

---

## Performance Architecture Relationship

The following diagram illustrates how MiniMax-M2's architectural decisions translate to performance characteristics:

```mermaid
graph LR
    subgraph "Architecture<br/>(Model Design)"
        MOE["MoE Architecture<br/>230B total / 10B active"]
        THINK["Interleaved Thinking<br/>&lt;think&gt; tags preserved"]
        TOOLS["Tool Calling System<br/>XML-based protocol"]
    end
    
    subgraph "Performance Metrics"
        LATENCY["Lower Latency<br/>10B activation size"]
        THROUGHPUT["Higher Throughput<br/>Smaller memory footprint"]
        COST["Better Economics<br/>Fewer FLOPs per token"]
        QUALITY["Frontier Quality<br/>230B capacity"]
    end
    
    subgraph "Use Case Impact<br/>(README.md:121-131)"
        COMPILE["Compile-Run-Test Loops<br/>Faster feedback cycles"]
        BROWSE["Browse-Retrieve-Cite<br/>More concurrent runs"]
        AGENT["Interactive Agent Loops<br/>Simpler capacity planning"]
    end
    
    MOE --> LATENCY
    MOE --> THROUGHPUT
    MOE --> COST
    MOE --> QUALITY
    
    THINK --> QUALITY
    TOOLS --> AGENT
    
    LATENCY --> COMPILE
    LATENCY --> BROWSE
    LATENCY --> AGENT
    
    THROUGHPUT --> COMPILE
    THROUGHPUT --> BROWSE
    THROUGHPUT --> AGENT
    
    COST --> COMPILE
    COST --> BROWSE
    COST --> AGENT
    
    QUALITY --> COMPILE
    QUALITY --> BROWSE
    QUALITY --> AGENT
```

**Sources:** [README.md:121-131](), [README.md:42-63]()

---

## Evaluation Methodologies

### SWE-bench Suite Evaluation

**SWE-bench Verified:** Uses the R2E-Gym scaffold on top of OpenHands framework with 128k context length, 100 max steps, no test-time scaling. All git-related content is removed to ensure the agent sees only the code at the issue point.

**Multi-SWE-Bench & SWE-bench Multilingual:** Evaluated using the `claude-code` CLI with 300 max steps. Scores are averaged across 8 runs to reduce variance.

**Sources:** [README.md:87-88]()

### Terminal and IDE Benchmarks

**Terminal-Bench:** Uses the official `claude-code` from the Terminal-Bench repository (commit `94bf692`). Scores are averaged over 8 runs to report mean pass rate.

**ArtifactsBench:** Computed by averaging three runs with the official ArtifactsBench implementation, using stable Gemini-2.5-Pro as the judge model.

**Sources:** [README.md:89-90]()

### Browser and Search Evaluation

**BrowseComp, BrowseComp-zh, GAIA, xbench-DeepSearch:** All use the WebExplorer agent framework with minor tool description adjustments. GAIA evaluation uses the 103-sample text-only validation subset.

**HLE (with tools):** Uses search tools with the WebExplorer agent framework and a Python tool running in a Jupyter environment. Evaluated on the text-only HLE subset.

**Sources:** [README.md:91-92]()

### Specialized Agent Benchmarks

**τ²-Bench:** Uses "extended thinking with tool use" mode and employs GPT-4.1 as the user simulator.

**FinSearchComp-global:** Evaluated using the open-source FinSearchComp framework with both search and Python tools, launched simultaneously for consistency.

**AgentCompany:** Uses OpenHands 0.42 agent framework.

**Sources:** [README.md:93-95]()

### Intelligence Benchmarks Methodology

All MiniMax-M2 intelligence scores align with Artificial Analysis Intelligence Benchmarking Methodology. Scores for other models are reported from Artificial Analysis or official sources.

**Sources:** [README.md:117]()

---

## Evaluation Framework Pipeline

The following diagram shows how benchmarks are evaluated using various frameworks:

```mermaid
graph TB
    subgraph "Model Layer"
        M2["MiniMax-M2<br/>HuggingFace Model"]
    end
    
    subgraph "Evaluation Frameworks"
        R2E["R2E-Gym + OpenHands<br/>(SWE-bench Verified)"]
        CLAUDE["claude-code CLI<br/>(Multi-SWE, Terminal-Bench)"]
        WEB["WebExplorer<br/>(BrowseComp, GAIA, HLE)"]
        ARTIFACTS["ArtifactsBench<br/>(w/ Gemini-2.5-Pro judge)"]
        TAU["τ²-Bench<br/>(w/ GPT-4.1 simulator)"]
        FIN["FinSearchComp<br/>(search + Python tools)"]
        AGENT["OpenHands 0.42<br/>(AgentCompany)"]
        AA["Artificial Analysis<br/>(Intelligence suite)"]
    end
    
    subgraph "Benchmark Results<br/>(README.md:66-117)"
        CODING["Coding & Agentic<br/>13 benchmarks"]
        INTEL["Intelligence<br/>10 benchmarks + AA score"]
    end
    
    subgraph "Configuration"
        PARAMS["Inference Parameters<br/>temp=1.0, top_p=0.95, top_k=40"]
        CONTEXT["Context Length<br/>128k-3M tokens"]
        THINK["Think Tag Preservation<br/>&lt;think&gt;...&lt;/think&gt; required"]
    end
    
    M2 --> R2E
    M2 --> CLAUDE
    M2 --> WEB
    M2 --> ARTIFACTS
    M2 --> TAU
    M2 --> FIN
    M2 --> AGENT
    M2 --> AA
    
    PARAMS --> M2
    CONTEXT --> M2
    THINK --> M2
    
    R2E --> CODING
    CLAUDE --> CODING
    WEB --> CODING
    ARTIFACTS --> CODING
    TAU --> CODING
    FIN --> CODING
    AGENT --> CODING
    
    AA --> INTEL
```

**Sources:** [README.md:87-95](), [README.md:117](), [README.md:160-162]()

---

## Performance Characteristics by Use Case

### Compile-Run-Test Loops

The 10B active parameter architecture enables **faster feedback cycles** critical for iterative development:

- **Terminal-Bench:** 46.3% pass rate demonstrates effective CLI command execution
- **SWE-bench Verified:** 69.4% resolution rate for test-validated repository fixes
- **Lower latency** per generation enables rapid iteration without sacrificing quality

### Browse-Retrieve-Cite Chains

Efficient activation size supports **more concurrent runs** for information-gathering tasks:

- **BrowseComp:** 44% success rate (English), 48.5% (Chinese)
- **GAIA (text only):** 75.7% accuracy on complex multi-step research questions
- **xbench-DeepSearch:** 72% success rate on deep search tasks
- **Higher throughput** enables parallel exploration of multiple information sources

### Interactive Agent Loops

Compact footprint provides **simpler capacity planning** for production agent deployments:

- **AgentCompany:** 36% task completion in enterprise scenarios
- **HLE (with tools):** 31.8% success rate on challenging task execution
- **Better unit economics** makes production scaling more feasible

**Sources:** [README.md:121-131](), [README.md:70-84]()

---

## Benchmark Score Distribution

```mermaid
graph TB
    subgraph "Top-Tier Performance<br/>(>70%)"
        TOP["• τ²-Bench: 77.2<br/>• GAIA: 75.7<br/>• xbench-DeepSearch: 72<br/>• AIME25: 78<br/>• τ²-Bench-Telecom: 87<br/>• LiveCodeBench: 83<br/>• MMLU-Pro: 82<br/>• GPQA-Diamond: 78<br/>• IFBench: 72"]
    end
    
    subgraph "Strong Performance<br/>(50-70%)"
        STRONG["• SWE-bench Verified: 69.4<br/>• SWE-bench Multilingual: 56.5<br/>• ArtifactsBench: 66.8<br/>• FinSearchComp: 65.5<br/>• AA Intelligence: 61<br/>• AA-LCR: 61"]
    end
    
    subgraph "Competitive Performance<br/>(30-50%)"
        COMP["• Terminal-Bench: 46.3<br/>• BrowseComp: 44<br/>• BrowseComp-zh: 48.5<br/>• Multi-SWE-Bench: 36.2<br/>• AgentCompany: 36<br/>• SciCode: 36<br/>• HLE w/ tools: 31.8"]
    end
    
    subgraph "Challenging Benchmarks<br/>(<30%)"
        HARD["• Terminal-Bench-Hard: 24<br/>• HLE w/o tools: 12.5"]
    end
    
    M2_PROFILE["MiniMax-M2 Performance Profile<br/>(README.md:70-115)"]
    
    M2_PROFILE --> TOP
    M2_PROFILE --> STRONG
    M2_PROFILE --> COMP
    M2_PROFILE --> HARD
```

**Sources:** [README.md:70-115]()

---

## Comparative Ranking Analysis

### Open-Source Model Rankings (AA Intelligence)

1. **MiniMax-M2:** 61 (#1 among open-source)
2. DeepSeek-V3.2: 57
3. GLM-4.6: 56
4. Kimi K2 0905: 50

### Closed-Source Model Rankings (AA Intelligence)

1. GPT-5 (thinking): 69
2. Claude Sonnet 4.5: 63
3. Gemini 2.5 Pro: 60
4. Claude Sonnet 4: 57

**Key Insight:** MiniMax-M2 outperforms all open-source models in the Artificial Analysis composite intelligence score while maintaining a 10B active parameter footprint that is 5-10× smaller than dense frontier models.

**Sources:** [README.md:115](), [README.md:56]()

---

## Recommended Inference Configuration

For optimal performance on all benchmarks, the following configuration is recommended:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | 1.0 | Maintains output diversity for creative tasks |
| `top_p` | 0.95 | Nucleus sampling for quality/diversity balance |
| `top_k` | 40 | Limits vocabulary for coherent generation |
| Think tag preservation | Required | Maintains reasoning chain in conversation history |
| Message history format | Preserve `` | Critical for model performance |

**Warning:** Removing `` tags from message history will negatively affect model performance across all benchmarks.

**Sources:** [README.md:160-162]()

---

## Benchmark Visualization

The comprehensive benchmark visualization is available in the repository:

![Benchmark Results](figures/Bench.png)

This figure presents MiniMax-M2's performance across all major evaluation categories compared to frontier models from Anthropic, Google, OpenAI, and other leading open-source providers.

**Sources:** [README.md:48-50]()

---

## Summary

MiniMax-M2 demonstrates:

- **#1 ranking among open-source models** in Artificial Analysis composite intelligence (61/100)
- **Strong coding performance** with 69.4% on SWE-bench Verified and 46.3% on Terminal-Bench
- **Leading browser agent performance** with 44% (English) and 48.5% (Chinese) on BrowseComp
- **Competitive general intelligence** with 78% on AIME25, 82% on MMLU-Pro, and 83% on LiveCodeBench
- **Efficient architecture** enabling faster feedback cycles, higher throughput, and better unit economics through 10B active parameters

For deployment guidance to leverage these performance characteristics, see [Getting Started](#4), [SGLang Deployment](#5), and [vLLM Deployment](#6). For tool calling capabilities that enhance agentic performance, see [Tool Calling System](#7).

**Sources:** [README.md:42-117]()

---

