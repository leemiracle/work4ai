<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 3 Model Capabilities · fetched 2026-12-14 -->

# Model Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/bench_12.png](figures/bench_12.png)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of MiniMax-M2.5's capabilities across coding, search and tool use, office work, and general agentic behaviors. It covers benchmark performance, specialized skills, and the model's reasoning characteristics that enable complex task completion.

For deployment options to access these capabilities, see [Getting Started](#2). For benchmark methodologies and detailed performance comparisons, see [Performance and Benchmarks](#9). For the Agent platform's interface to these capabilities, see [MiniMax Agent Platform](#4). For programmatic access patterns, see [API Platform](#5).

---

## Coding Performance

### Overview

MiniMax-M2.5 achieves state-of-the-art coding performance with **80.2% on SWE-Bench Verified** and **51.3% on Multi-SWE-Bench**. The model was trained on over 10 programming languages across more than 200,000 real-world environments, enabling reliable performance across the entire software development lifecycle.

**Sources:** [README.md:59-80]()

### Supported Languages and Environments

M2.5 supports multilingual development across:

| Language Category | Languages Supported |
|------------------|---------------------|
| Systems Programming | C, C++, Rust, Go |
| Object-Oriented | Java, Kotlin, Dart |
| Scripting | Python, JavaScript, TypeScript, PHP, Ruby, Lua |

The model handles full-stack projects spanning multiple platforms:

- **Web**: Server-side APIs, business logic, databases, frontend
- **Mobile**: Android, iOS native applications
- **Desktop**: Windows applications
- **Full-stack**: End-to-end system integration

**Sources:** [README.md:79-80]()

### Development Lifecycle Capabilities

```mermaid
graph LR
    subgraph "0-to-1: System Design"
        SpecWriting["Spec Writing<br/>Architecture planning"]
        EnvSetup["Environment Setup<br/>Toolchain configuration"]
    end
    
    subgraph "1-to-10: Initial Development"
        SystemDev["System Development<br/>Core implementation"]
        APIDesign["API Design<br/>Interface definition"]
        DatabaseDesign["Database Schema<br/>Data modeling"]
    end
    
    subgraph "10-to-90: Feature Iteration"
        FeatureImpl["Feature Implementation<br/>Incremental development"]
        BusinessLogic["Business Logic<br/>Domain functionality"]
    end
    
    subgraph "90-to-100: Quality Assurance"
        CodeReview["Code Review<br/>Quality assessment"]
        SystemTesting["System Testing<br/>Integration validation"]
    end
    
    SpecWriting --> EnvSetup
    EnvSetup --> SystemDev
    SystemDev --> APIDesign
    APIDesign --> DatabaseDesign
    DatabaseDesign --> FeatureImpl
    FeatureImpl --> BusinessLogic
    BusinessLogic --> CodeReview
    CodeReview --> SystemTesting
```

The model exhibits a **spec-writing tendency** where it actively decomposes and plans features, structure, and UI design from the perspective of an experienced software architect before writing any code.

**Sources:** [README.md:77-80]()

### Benchmark Performance

#### SWE-Bench Family

| Benchmark | M2.5 Score | Notes |
|-----------|-----------|-------|
| SWE-Bench Verified | 80.2% | SOTA performance |
| Multi-SWE-Bench | 51.3% | Multilingual evaluation |
| SWE-Bench Pro | [See page 9] | Extended complexity |

The model demonstrates strong generalization across different evaluation harnesses:
- **Droid harness**: 79.7% (M2.5) vs 78.9% (Claude Opus 4.6)
- **OpenCode harness**: 76.1% (M2.5) vs 75.9% (Claude Opus 4.6)

**Sources:** [README.md:65-94]()

#### VIBE-Pro Benchmark

VIBE-Pro is an internal benchmark that evaluates full-stack development capabilities with significantly increased task complexity. M2.5 performs on par with Claude Opus 4.5, validating its ability to handle complex, multi-component systems.

The benchmark uses `Claude Code` as the scaffolding to automatically verify interaction logic and visual effects. Scores are computed through a unified pipeline including requirements set, containerized deployment, and dynamic interaction environment.

**Sources:** [README.md:81-89](), [README.md:242]()

#### Terminal Bench 2

Terminal Bench 2 evaluates command-line interface interaction and system administration tasks. Evaluation uses `Claude Code 2.0.64` as scaffolding with standardized sandbox specifications (8-core CPU, 16 GB memory, 7,200 second timeout).

**Sources:** [README.md:241]()

---

## Search and Tool Use Capabilities

### Search Performance Architecture

```mermaid
graph TB
    subgraph "Search Task Types"
        SimpleSearch["Simple Search<br/>Single query resolution"]
        ComplexSearch["Complex Search<br/>Multi-step information retrieval"]
        DeepExploration["Deep Exploration<br/>Information-dense webpage analysis"]
    end
    
    subgraph "Benchmark Evaluations"
        BrowseComp["BrowseComp<br/>76.3% with context management"]
        WideSearch["Wide Search<br/>WebExplorer framework"]
        RISE["RISE<br/>Real-world professional tasks"]
    end
    
    subgraph "Model Capabilities"
        ContextMgmt["Context Management<br/>30% threshold discard policy"]
        TokenEfficiency["Token Efficiency<br/>~20% fewer rounds vs M2.1"]
        PrecisionSearch["Precision Search<br/>Optimal round selection"]
    end
    
    SimpleSearch --> BrowseComp
    ComplexSearch --> WideSearch
    DeepExploration --> RISE
    
    BrowseComp --> ContextMgmt
    WideSearch --> TokenEfficiency
    RISE --> PrecisionSearch
```

**Sources:** [README.md:95-110]()

### BrowseComp Performance

M2.5 achieves **76.3% on BrowseComp** with context management. The evaluation uses the `WebExplorer` agent framework with a policy that discards all history when token usage exceeds 30% of maximum context.

**Sources:** [README.md:59](), [README.md:243]()

### RISE: Realistic Interactive Search Evaluation

RISE is an internal benchmark measuring search capabilities on real-world professional tasks performed by human experts. The benchmark evaluates:

- Multi-step information retrieval
- Complex web interaction reasoning
- Deep exploration across information-dense webpages

The evaluation framework uses `Playwright`-based browser tool suite on top of the `WebExplorer` agent framework.

**Sources:** [README.md:107-108](), [README.md:245]()

### Efficiency Improvements in Agentic Search

M2.5 demonstrates better decision-making compared to predecessors:

| Metric | Improvement |
|--------|-------------|
| Search Rounds | ~20% fewer rounds vs M2.1 |
| Token Efficiency | Better results with less token usage |
| Context Management | Optimal discard strategies |

The model has learned to solve problems with more precise search rounds, indicating progression toward more efficient reasoning paths.

**Sources:** [README.md:109-110]()

### Wide Search Benchmark

Wide Search evaluates the model's ability to handle broad information retrieval tasks. Uses the same `WebExplorer` agent framework for consistent evaluation.

**Sources:** [README.md:244]()

---

## Office Work Capabilities

### Office Skills System

```mermaid
graph TB
    subgraph "Office Skills Layer"
        WordSkills["Word Skills<br/>Formatting & template generation"]
        PPTSkills["PowerPoint Skills<br/>Design & editing automation"]
        ExcelSkills["Excel Skills<br/>Calculations & modeling"]
    end
    
    subgraph "Domain Integration"
        FinanceExpert["Finance Expert<br/>Modeling standards + Excel"]
        ResearchExpert["Research Expert<br/>Framework SOP + Word"]
        CustomExperts["10,000+ Custom Experts<br/>User-created combinations"]
    end
    
    subgraph "Evaluation Framework"
        GDPvalMM["GDPval-MM<br/>Deliverable quality assessment"]
        TrajectoryEval["Trajectory Professionalism<br/>Pairwise comparison"]
        TokenCost["Token Cost Monitoring<br/>Productivity estimation"]
    end
    
    subgraph "Benchmark Results"
        WinRate["59.0% Average Win Rate<br/>vs mainstream models"]
        MEWC["MEWC Score<br/>Excel competition problems"]
        FinanceModeling["Finance Modeling<br/>Expert-designed rubrics"]
    end
    
    WordSkills --> ResearchExpert
    ExcelSkills --> FinanceExpert
    
    ResearchExpert --> GDPvalMM
    FinanceExpert --> GDPvalMM
    CustomExperts --> GDPvalMM
    
    GDPvalMM --> TrajectoryEval
    TrajectoryEval --> TokenCost
    TokenCost --> WinRate
    
    ExcelSkills --> MEWC
    ExcelSkills --> FinanceModeling
```

**Sources:** [README.md:112-122](), [README.md:169-176]()

### GDPval-MM Evaluation Framework

GDPval-MM is an internal cowork agent evaluation framework that assesses office work capabilities through multiple dimensions:

**Evaluation Components:**

1. **Deliverable Quality**: Assessment of final output correctness and completeness
2. **Trajectory Professionalism**: Evaluation of the agent's work process and decision-making
3. **Token Cost Monitoring**: Real-world productivity estimation across entire workflows

The framework uses pairwise comparison with LLM-as-a-judge to perform win/tie/loss judgments on complete trajectories. Average token cost per task is calculated based on vendor official API pricing (without caching).

**Performance:** M2.5 achieved **59.0% average win rate** in comparisons against other mainstream models.

**Sources:** [README.md:113](), [README.md:246]()

### Excel Capabilities

#### MEWC Benchmark

The Microsoft Excel World Championship (MEWC) benchmark comprises 179 problems from main and regional divisions of Excel esports competitions from 2021-2026. It evaluates:

- Understanding of competition Excel spreadsheets
- Excel tool usage for problem completion
- Calculation accuracy (cell-by-cell comparison)

**Sources:** [README.md:247]()

#### Finance Modeling Benchmark

The Finance Modeling benchmark contains financial modeling problems constructed by industry experts, involving:

- End-to-end research and analysis tasks
- Excel tool integration
- Expert-designed scoring rubrics
- Validation over 3 runs

**Sources:** [README.md:248]()

### Industry Collaboration

M2.5's office work training involved thorough collaboration with senior professionals in:

- **Finance**: Modeling standards, risk control logic
- **Law**: Document preparation, compliance
- **Social Sciences**: Research frameworks, analytical logic

These professionals:
- Designed requirements
- Provided feedback
- Participated in standard definition
- Directly contributed to data construction

This process brought tacit industry knowledge into the model's training pipeline.

**Sources:** [README.md:113]()

---

## Agentic Behaviors

### Task Decomposition and Planning

```mermaid
graph LR
    subgraph "Task Analysis Phase"
        TaskInput["Task Input<br/>User requirements"]
        Decomposition["Optimal Decomposition<br/>RL-incentivized planning"]
        SubtaskPlan["Subtask Planning<br/>Execution sequence"]
    end
    
    subgraph "Execution Phase"
        ToolSelection["Tool Selection<br/>Appropriate API choice"]
        ParallelCalling["Parallel Tool Calling<br/>Concurrent operations"]
        ContextMgmt["Context Management<br/>History optimization"]
    end
    
    subgraph "Efficiency Outcomes"
        TokenEfficiency["Token Efficiency<br/>3.52M avg vs 3.72M M2.1"]
        TimeEfficiency["Time Efficiency<br/>22.8 min vs 31.3 min"]
        CostEfficiency["Cost Efficiency<br/>10% of Claude Opus 4.6"]
    end
    
    TaskInput --> Decomposition
    Decomposition --> SubtaskPlan
    SubtaskPlan --> ToolSelection
    ToolSelection --> ParallelCalling
    ParallelCalling --> ContextMgmt
    
    Decomposition --> TokenEfficiency
    ParallelCalling --> TimeEfficiency
    TokenEfficiency --> CostEfficiency
    TimeEfficiency --> CostEfficiency
```

**Sources:** [README.md:123-128]()

### Efficient Reasoning

M2.5's reinforcement learning setup incentivizes efficient reasoning and optimal task decomposition. This results in practical performance improvements:

**SWE-Bench Verified Efficiency Metrics:**

| Metric | M2.5 | M2.1 | Improvement |
|--------|------|------|-------------|
| Avg Tokens/Task | 3.52M | 3.72M | More efficient |
| Avg Runtime | 22.8 min | 31.3 min | 37% faster |
| Runtime vs Opus 4.6 | 22.8 min | - | On par (22.9 min) |
| Cost vs Opus 4.6 | 10% | - | 10x cheaper |

**Sources:** [README.md:127-128]()

### Parallel Tool Calling

The model supports parallel tool calling, enabling concurrent operations that significantly reduce end-to-end task completion time. This capability emerged during training and contributes to the 37% speed improvement over M2.1.

**Sources:** [README.md:127]()

### Autonomous Task Completion

In production deployment at MiniMax:

- **30% of overall company tasks** autonomously completed by M2.5
- Functions covered: R&D, product, sales, HR, finance
- **80% of newly committed code** generated by M2.5 in coding scenarios

Over 10,000 custom Experts have been created by users on the MiniMax Agent platform, demonstrating the model's extensibility and real-world effectiveness.

**Sources:** [README.md:177-178](), [README.md:175]()

---

## General Reasoning and Performance

### Reasoning Benchmarks

M2.5's general reasoning capabilities are evaluated across multiple dimensions:

| Benchmark | M2.5 Score | Domain |
|-----------|-----------|--------|
| AIME25 | 86.3 | Mathematical reasoning |
| GPQA-D | 85.2 | Graduate-level science |
| HLE w/o tools | 19.4 | Higher-level reasoning |
| SciCode | 44.4 | Scientific code generation |
| IFBench | 70.0 | Instruction following |
| AA-LCR | 69.5 | Logic and common reasoning |

These scores are obtained through internal testing based on public evaluation sets covered by the Artificial Analysis Intelligence Index leaderboard.

**Sources:** [README.md:230-249]()

### Reasoning Characteristics

The model exhibits several reasoning patterns that differentiate it from previous generations:

**Architecture-Level Thinking:**
- Decomposes projects from software architect perspective
- Plans features, structure, and UI design before implementation
- Emerged organically during training (spec-writing tendency)

**Efficient Decision-Making:**
- Optimal path selection for problem resolution
- Reduced iteration rounds while maintaining accuracy
- Better token efficiency across all task types

**Generalization:**
- Stable performance across unfamiliar scaffolding environments
- Strong out-of-distribution harness performance
- Consistent behavior across different deployment contexts

**Sources:** [README.md:77-78](), [README.md:109-110]()

### Model Variants

Two model variants provide different speed-intelligence trade-offs:

| Variant | Throughput | Capabilities | Use Case |
|---------|-----------|--------------|----------|
| M2.5 | 50 TPS | Full capabilities | Cost-sensitive workloads |
| M2.5-Lightning | 100 TPS | Identical capabilities | Time-sensitive workloads |

Both variants support caching and deliver identical capability performance. The Lightning variant provides 2x throughput compared to other frontier models.

**Sources:** [README.md:131-133]()

### Training Foundation

M2.5's capabilities emerge from training in 200,000+ real-world environments spanning:

- Multiple programming languages and frameworks
- Professional workflows (finance, law, research)
- Search and information retrieval tasks
- Office automation scenarios
- Complex multi-turn agentic workflows

The Forge RL framework's agent-native design enables optimization for generalization across different scaffolds and tools. See [Training Architecture](#8) for detailed information on the training methodology.

**Sources:** [README.md:79](), [README.md:145-162]()

---

## Summary: Capability Integration

M2.5 integrates multiple specialized capabilities into a unified model that handles complex, multi-step workflows. The combination of:

1. **Strong coding fundamentals** (80.2% SWE-Bench Verified)
2. **Effective search and tool use** (76.3% BrowseComp)
3. **Professional office work** (59.0% win rate on GDPval-MM)
4. **Efficient agentic reasoning** (37% faster, 10% cost)

...enables deployment as a comprehensive agent capable of autonomous task completion across diverse professional domains.

For information on accessing these capabilities through cloud APIs, see [API Platform](#5). For deploying locally with full capability access, see [Local Deployment](#6). For tool calling integration patterns, see [Tool Calling](#7).

**Sources:** [README.md:57-178]()

---

