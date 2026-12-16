<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 9 Performance and Benchmarks · fetched 2026-12-14 -->

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/bench_12.png](figures/bench_12.png)

</details>



## Purpose and Scope

This page documents the comprehensive performance metrics and benchmark results for MiniMax-M2.5 and M2.5-Lightning models. It covers quantitative performance across coding tasks, search and tool use, agent-based office work, and efficiency characteristics including token consumption and execution time.

For detailed breakdowns of specific benchmark categories, see:
- Coding benchmarks (SWE-Bench variants, VIBE-Pro): [Coding Benchmarks](#9.1)
- Search and tool use (BrowseComp, RISE): [Search and Tool Use Benchmarks](#9.2)
- Office work and agent evaluation (GDPval-MM): [Agent and Office Work Benchmarks](#9.3)
- Token efficiency and cost analysis: [Efficiency and Cost Analysis](#9.4)

For information about the training methodology that produced these results, see [Training Architecture](#8).

## Performance Overview

MiniMax-M2.5 achieves state-of-the-art performance across economically valuable tasks, with particular strength in coding, agentic tool use, and office work scenarios. The model demonstrates significant improvements in both capability and efficiency compared to previous generations.

### Key Performance Metrics

| Category | Benchmark | Score | Comparison |
|----------|-----------|-------|------------|
| **Coding** | SWE-Bench Verified | 80.2% | SOTA |
| | Multi-SWE-Bench | 51.3% | SOTA multilingual |
| | VIBE-Pro | On par with Opus 4.5 | Internal benchmark |
| **Search & Tools** | BrowseComp (with context mgmt) | 76.3% | Industry-leading |
| | RISE | Expert-level | Internal real-world tasks |
| **Office Work** | GDPval-MM | 59.0% win rate | vs mainstream models |
| **Efficiency** | Token consumption (SWE-Bench) | 3.52M avg | 5.4% reduction vs M2.1 |
| | Execution time (SWE-Bench) | 22.8 min avg | 37% faster than M2.1 |
| | Speed comparison | Matches Opus 4.6 | 22.9 min |

**Sources:** [README.md:57-63](), [README.md:127-128]()

## Model Variants and Serving Characteristics

M2.5 is available in two variants with identical capabilities but different throughput characteristics:

| Model | Throughput | Input Price | Output Price | Use Case |
|-------|------------|-------------|--------------|----------|
| **M2.5-Lightning** | 100 TPS | $0.3/M tokens | $2.4/M tokens | Speed-critical applications |
| **M2.5** | 50 TPS | $0.15/M tokens | $1.2/M tokens | Cost-optimized deployments |

Both variants support caching. At 100 TPS, continuous operation costs $1/hour. At 50 TPS, the cost drops to $0.3/hour, enabling four M2.5 instances to run continuously for a full year at $10,000.

**Sources:** [README.md:129-133]()

## Benchmark Evaluation Architecture

The following diagram illustrates how different benchmark categories map to model capabilities and evaluation infrastructure:

```mermaid
graph TB
    subgraph "Model Capabilities"
        M25["MiniMax-M2.5<br/>220GB model"]
        M25L["M2.5-Lightning<br/>100 TPS variant"]
    end
    
    subgraph "Coding Evaluation Suite"
        SWEBench["SWE-Bench Verified<br/>80.2%"]
        MultiSWE["Multi-SWE-Bench<br/>51.3%<br/>10+ languages"]
        VIBEPro["VIBE-Pro<br/>Internal benchmark"]
        TerminalBench["Terminal Bench 2"]
    end
    
    subgraph "Search & Tool Evaluation"
        BrowseComp["BrowseComp<br/>76.3%<br/>w/ context mgmt"]
        WideSearch["Wide Search"]
        RISE["RISE<br/>Expert-level tasks"]
    end
    
    subgraph "Office Work Evaluation"
        GDPval["GDPval-MM<br/>59.0% win rate"]
        MEWC["MEWC<br/>Excel competitions"]
        FinanceModel["Finance Modeling<br/>Expert-designed rubrics"]
    end
    
    subgraph "Academic Benchmarks"
        AIME["AIME25: 86.3%"]
        GPQA["GPQA-D: 85.2%"]
        SciCode["SciCode: 44.4%"]
        IFBench["IFBench: 70.0%"]
    end
    
    subgraph "Evaluation Infrastructure"
        ClaudeCode["Claude Code scaffolding"]
        WebExplorer["WebExplorer framework"]
        Playwright["Playwright browser tools"]
        Docker["Dockerized environments"]
    end
    
    M25 --> SWEBench
    M25 --> MultiSWE
    M25 --> VIBEPro
    M25 --> TerminalBench
    
    M25 --> BrowseComp
    M25 --> WideSearch
    M25 --> RISE
    
    M25 --> GDPval
    M25 --> MEWC
    M25 --> FinanceModel
    
    M25 --> AIME
    M25 --> GPQA
    M25 --> SciCode
    M25 --> IFBench
    
    M25L --> SWEBench
    M25L --> BrowseComp
    
    ClaudeCode -.->|executes| SWEBench
    ClaudeCode -.->|executes| MultiSWE
    ClaudeCode -.->|executes| VIBEPro
    ClaudeCode -.->|modified Dockerfiles| TerminalBench
    
    WebExplorer -.->|agent framework| BrowseComp
    WebExplorer -.->|agent framework| WideSearch
    WebExplorer -.->|+ Playwright| RISE
    
    Docker -.->|containerized<br/>deployment| VIBEPro
    Docker -.->|8-core 16GB<br/>sandbox| TerminalBench
    
    style M25 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SWEBench fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BrowseComp fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GDPval fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Sources:** [README.md:240-249]()

## Performance Evolution and Improvement Rate

M2.5 represents the third major release in 3.5 months (late October to early February), demonstrating rapid capability advancement. The improvement rate in SWE-Bench Verified significantly exceeds peer model families.

### SWE-Bench Verified Progress

| Model | Score | Release Timeframe |
|-------|-------|-------------------|
| M2.0 | ~60% | Late October |
| M2.1 | ~70% | December |
| M2.5 | 80.2% | February |

The M2-series progression outpaces Claude, GPT, and Gemini model families on this benchmark, as illustrated in [README.md:140]() (bench_10.png figure).

**Sources:** [README.md:136-141]()

## Cross-Harness Generalization

M2.5 demonstrates strong generalization across different coding agent harnesses, a key indicator of robustness:

| Harness | M2.5 Score | Claude Opus 4.6 Score |
|---------|------------|----------------------|
| Droid | 79.7% | 78.9% |
| OpenCode | 76.1% | 75.9% |
| Claude Code (default) | 80.2% | - |

This cross-harness consistency indicates the model performs well regardless of scaffolding environment, reducing dependency on specific agent frameworks.

**Sources:** [README.md:91-93]()

## Evaluation Pipeline and Methodology

The following diagram shows the technical pipeline for benchmark evaluation, connecting infrastructure components to specific benchmarks:

```mermaid
graph LR
    subgraph "Test Data Sources"
        SWEData["SWE-Bench dataset<br/>Verified & Multilingual"]
        VIBEData["VIBE-Pro requirements<br/>+ visual verification"]
        BrowseData["BrowseComp tasks"]
        RISEData["RISE expert questions"]
        GDPData["GDPval-MM test set"]
    end
    
    subgraph "Evaluation Framework"
        ClaudeCodeScaffold["Claude Code 2.0.64<br/>Python scaffolding"]
        WebExpAgent["WebExplorer agent<br/>Liu et al. 2025"]
        PlaywrightTools["Playwright tools<br/>browser automation"]
        LLMJudge["LLM-as-a-judge<br/>pairwise comparison"]
    end
    
    subgraph "Runtime Environment"
        DockerEnv["Docker containers<br/>8-core 16GB"]
        ContextMgmt["Context management<br/>30% threshold"]
        TimeoutMech["Timeout handling<br/>7200s + retries"]
    end
    
    subgraph "Output Processing"
        AutoVerify["Automated verification<br/>interaction + visual"]
        ExcelCompare["Cell-by-cell comparison"]
        TrajectoryEval["Trajectory evaluation<br/>+ token cost"]
    end
    
    subgraph "Results"
        ScoreAvg["Average over 3-4 runs"]
        TokenCost["Token cost calculation<br/>vendor API pricing"]
        WinRate["Win/tie/loss rates"]
    end
    
    SWEData --> ClaudeCodeScaffold
    VIBEData --> ClaudeCodeScaffold
    BrowseData --> WebExpAgent
    RISEData --> WebExpAgent
    GDPData --> LLMJudge
    
    ClaudeCodeScaffold --> DockerEnv
    WebExpAgent --> ContextMgmt
    WebExpAgent --> PlaywrightTools
    
    DockerEnv --> TimeoutMech
    
    ClaudeCodeScaffold --> AutoVerify
    VIBEData --> AutoVerify
    GDPData --> TrajectoryEval
    
    AutoVerify --> ScoreAvg
    ExcelCompare --> ScoreAvg
    TrajectoryEval --> WinRate
    TrajectoryEval --> TokenCost
    
    style ClaudeCodeScaffold fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WebExpAgent fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LLMJudge fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:239-249]()

## Additional Academic Benchmarks

In addition to domain-specific evaluations, M2.5 was tested on standard academic benchmarks using methods from the Artificial Analysis Intelligence Index leaderboard:

| Benchmark | M2.5 | M2.1 | Sonnet 4.5 | Opus 4.5 | Opus 4.6 | Gemini 3 Pro | GPT-5.2 |
|-----------|------|------|------------|----------|----------|--------------|---------|
| **AIME25** | 86.3 | 83.0 | 88.0 | 91.0 | 95.6 | 96.0 | 98.0 |
| **GPQA-D** | 85.2 | 83.0 | 83.0 | 87.0 | 90.0 | 91.0 | 90.0 |
| **HLE w/o tools** | 19.4 | 22.2 | 17.3 | 28.4 | 30.7 | 37.2 | 31.4 |
| **SciCode** | 44.4 | 41.0 | 45.0 | 50.0 | 52.0 | 56.0 | 52.0 |
| **IFBench** | 70.0 | 70.0 | 57.0 | 58.0 | 53.0 | 70.0 | 75.0 |
| **AA-LCR** | 69.5 | 62.0 | 66.0 | 74.0 | 71.0 | 71.0 | 73.0 |

These benchmarks evaluate mathematical reasoning (AIME25), scientific knowledge (GPQA-D, SciCode), instruction following (IFBench), and long-context reasoning (AA-LCR).

**Sources:** [README.md:230-237](), [README.md:249]()

## Detailed Evaluation Methodologies

### SWE-Bench Evaluation Protocol

The SWE-Bench suite (Verified, Multilingual, Pro, Multi-SWE-Bench) uses the following standardized approach:

1. **Infrastructure**: Internal evaluation infrastructure using Claude Code as scaffolding
2. **Prompt Override**: Default system prompt is overridden (see [README.md:211-215]() for recommended prompt)
3. **Averaging**: Results averaged over 4 runs for statistical reliability
4. **Cross-validation**: SWE-Bench Verified additionally tested on Droid and OpenCode scaffoldings with default prompts

**Sources:** [README.md:240]()

### Terminal Bench 2 Configuration

Terminal Bench 2 evaluation uses modified specifications:

- **Scaffolding**: Claude Code 2.0.64
- **Docker Modifications**: Modified Dockerfiles to ensure problem correctness
- **Resources**: 8-core CPU, 16 GB memory (expanded from defaults)
- **Timeout**: 7,200 seconds uniformly applied
- **Toolset**: Basic tools (ps, curl, git) equipped per problem
- **Retry Logic**: Detection mechanism for empty scaffolding responses with retries; no timeout retries
- **Averaging**: Results averaged over 4 runs

**Sources:** [README.md:241]()

### VIBE-Pro Evaluation Pipeline

VIBE-Pro (internal benchmark) evaluates full-stack development capabilities:

- **Scaffolding**: Claude Code for automated verification
- **Verification Scope**: Interaction logic and visual effects of programs
- **Deployment**: Containerized deployment with dynamic interaction environment
- **Requirements**: Unified requirements set across all tests
- **Averaging**: Results averaged over 3 runs

**Sources:** [README.md:242]()

### Search Benchmark Framework

BrowseComp, Wide Search, and RISE use WebExplorer-based evaluation:

- **Agent Framework**: WebExplorer (Liu et al., 2025)
- **Context Management**: BrowseComp discards all history when token usage exceeds 30% of maximum context
- **RISE Extensions**: Playwright-based browser tool suite added to WebExplorer framework for complex web interactions
- **Task Scope**: RISE contains real questions from human experts evaluating multi-step information retrieval

**Sources:** [README.md:243-245]()

### Office Work Evaluation (GDPval-MM)

GDPval-MM framework assesses office task performance:

- **Base Dataset**: Built on open-source GDPval test set
- **Evaluation Method**: LLM-as-a-judge with pairwise win/tie/loss judgments
- **Scope**: Complete trajectory evaluation (not just final output)
- **Metrics**: Deliverable quality, trajectory professionalism, token cost per task
- **Cost Calculation**: Based on vendor official API pricing without caching
- **Excel Benchmarks**: 
  - MEWC: 179 problems from Excel esports competitions (2021-2026), cell-by-cell output comparison
  - Finance Modeling: Expert-designed rubrics, averaged over 3 runs

**Sources:** [README.md:246-248]()

## Performance Characteristics Across Deployment Options

M2.5's benchmark performance remains consistent across deployment methods:

| Deployment Type | Performance Impact | Notes |
|-----------------|-------------------|-------|
| **MiniMax API** | Full performance | Served at 100 TPS (Lightning) or 50 TPS (standard) |
| **SGLang Local** | Full performance | Built-in parser support, recommended |
| **vLLM Local** | Full performance | Built-in parser support, recommended |
| **Transformers Local** | Full performance | Manual tool call parsing required |
| **KTransformers** | Full performance | Alternative local deployment option |

All deployment options support the same generation parameters (`temperature=1.0`, `top_p=0.95`, `top_k=40`) that were used during benchmark evaluation.

For deployment-specific setup, see [Local Deployment](#6) and its subsections.

**Sources:** [README.md:189-215]()

## Efficiency Gains from RL Training

The Forge RL framework (see [Training Architecture](#8)) optimizes not just for accuracy but also for token efficiency and task decomposition:

### Token Efficiency Improvements

- **M2.5 average**: 3.52M tokens per SWE-Bench Verified task
- **M2.1 average**: 3.72M tokens per SWE-Bench Verified task
- **Reduction**: 5.4% fewer tokens for equivalent or better results

### Round Reduction in Agentic Tasks

Across BrowseComp, Wide Search, and RISE benchmarks, M2.5 achieves better results with approximately 20% fewer search rounds compared to M2.1, indicating more efficient reasoning paths.

**Sources:** [README.md:109-110](), [README.md:127]()

## Architectural Reasoning Improvements

M2.5 exhibits emergent "spec-writing tendency" during coding tasks:

1. **Planning Phase**: Before writing code, M2.5 decomposes and plans features, structure, and UI design
2. **Architectural Thinking**: Approaches problems from the perspective of an experienced software architect
3. **Lifecycle Coverage**: Reliable performance across entire development lifecycle:
   - 0-to-1: System design and environment setup
   - 1-to-10: System development
   - 10-to-90: Feature iteration
   - 90-to-100: Code review and system testing

4. **Platform Span**: Covers Web, Android, iOS, Windows including server-side APIs, business logic, databases (not just frontend demos)

**Sources:** [README.md:77-79]()

## Training Data and Environment Coverage

M2.5's benchmark performance is supported by extensive training coverage:

- **Languages**: 10+ programming languages including Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby
- **Environments**: 200,000+ real-world training environments
- **Tasks**: Beyond bug-fixing, covering full development lifecycle
- **RL Scaling**: Hundreds of thousands of training environments derived from MiniMax's internal workflows

**Sources:** [README.md:79](), [README.md:145]()

## Benchmark Figures Reference

The README includes 12 benchmark figures visualizing performance:

| Figure | Content | Lines |
|--------|---------|-------|
| bench_1/bench_2 | Coding benchmark comparison | 70-74 |
| bench_3/bench_4 | VIBE-Pro results | 83-88 |
| bench_5/bench_6 | Search and tool calling performance | 97-102 |
| bench_7/bench_8 | Office work and GDPval-MM results | 115-120 |
| bench_10 | Improvement rate vs peer models | 140 |
| bench_11/bench_12 | Overall performance summary (README header) | 50-54 |

These figures provide visual comparison with Claude Sonnet 4.5, Claude Opus 4.5/4.6, Gemini 3 Pro, and GPT-5.2 models.

**Sources:** [README.md:50-54](), [README.md:70-140]()

## Production Deployment Validation

M2.5's performance has been validated in production use at MiniMax:

- **Company-wide adoption**: 30% of overall tasks autonomously completed by M2.5
- **Departments**: R&D, product, sales, HR, finance
- **Coding penetration**: 80% of newly committed code generated by M2.5
- **User-created Experts**: 10,000+ custom Experts built on MiniMax Agent platform

This production usage provides real-world validation of benchmark performance across diverse task types.

**Sources:** [README.md:177-178]()

---

For detailed analysis of specific benchmark categories, see the following subsections:
- [Coding Benchmarks](#9.1) - SWE-Bench variants, VIBE-Pro, Terminal Bench
- [Search and Tool Use Benchmarks](#9.2) - BrowseComp, RISE, Wide Search
- [Agent and Office Work Benchmarks](#9.3) - GDPval-MM, MEWC, Finance Modeling
- [Efficiency and Cost Analysis](#9.4) - Token consumption, execution time, pricing comparison

---

