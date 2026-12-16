<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/integration-guide.md](docs/integration-guide.md)
- [image/framework.png](image/framework.png)
- [image/framework_v2.png](image/framework_v2.png)
- [website/index.html](website/index.html)
- [website/style.css](website/style.css)

</details>



## Purpose and Scope

This document provides a comprehensive overview of **AutoResearchClaw**, a fully autonomous academic paper generation pipeline. It introduces the system's architecture, the 23-stage execution pipeline, major subsystems, and how they integrate to transform a research topic into a conference-ready paper.

For installation and setup instructions, see [Getting Started](). For detailed documentation of individual pipeline stages, see [The 23-Stage Pipeline](). For LLM configuration specifics, see [LLM Integration]().

**Sources:** [README.md:1-117](), [docs/README_CN.md:102-117](), [docs/integration-guide.md:1-25]()

---

## What is AutoResearchClaw

AutoResearchClaw is a fully autonomous research pipeline that generates complete academic papers from a single research topic input. The system performs literature discovery, hypothesis generation, experiment design and execution, result analysis, paper writing, and citation verification—all without human intervention except at optional quality gates. [README.md:83-116](), [docs/integration-guide.md:104-107]()

### Core Capabilities

| Capability | Implementation |
|-----------|----------------|
| **Autonomous Literature Discovery** | Real papers from arXiv, Semantic Scholar, and OpenAlex with relevance screening. [README.md:101-106](), [docs/integration-guide.md:76-76]() |
| **Hardware-Aware Experiments** | Auto-detects CUDA/MPS/CPU; generates environment-specific code. [README.md:101-106](), [docs/integration-guide.md:171-174]() |
| **Domain-Specialist Agents** | Specialized executors for High-Energy Physics (`ColliderAgent`), Biology (`BiologyAgent`), and Statistics. [README.md:71-71](), [docs/README_CN.md:72-72]() |
| **Self-Healing Execution** | AST validation and automatic code repair with LLM feedback in Stage 13. [README.md:74-75](), [docs/integration-guide.md:181-183]() |
| **Multi-Agent Reasoning** | Specialized agents for Benchmarking, Code Generation, and Figure creation. [README.md:82-82](), [docs/integration-guide.md:175-180]() |
| **Citation Verification** | 4-layer verification against arXiv, CrossRef, and LLM relevance. [README.md:101-106]() |
| **Conference-Ready Output** | LaTeX export targeting NeurIPS/ICLR/ICML templates with verified BibTeX. [README.md:108-112](), [docs/integration-guide.md:191-195]() |

### System Inputs and Outputs

**Input:**
- **Research Topic**: A natural language string describing the idea. [README.md:93-96](), [docs/integration-guide.md:154-155]()
- **Configuration**: A `config.yaml` file defining LLM settings, experiment modes, and export targets. [README.md:71-71](), [docs/integration-guide.md:110-113]()
- **LLM API**: Credentials for OpenAI-compatible providers or ACP-compatible agents (Claude Code, Codex CLI). [README.md:74-74](), [docs/integration-guide.md:121-130]()

**Output Artifacts:**
The system generates a structured directory containing:
- `deliverables/`: Final `paper.tex`, `references.bib`, and `verification_report.json`. [README.md:112-112]()
- `experiment runs/`: Generated code, sandbox results, and metrics. [README.md:108-108]()
- `charts/`: Auto-generated comparison charts with error bars. [README.md:109-109]()
- `evolution/`: Lessons extracted for cross-run learning via MetaClaw. [README.md:81-81]()

**Sources:** [README.md:70-117](), [docs/README_CN.md:71-84](), [docs/integration-guide.md:108-203]()

---

## Architecture Overview

The following diagram maps AutoResearchClaw's major components to their logical roles and code entities:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["researchclaw CLI<br/>(researchclaw run)"]
        OpenClaw["OpenClaw Bridge<br/>(Natural Language Interface)"]
    end
    
    subgraph "Orchestration Layer"
        Pipeline["23-Stage Pipeline<br/>(executor.py)"]
        Config["config.yaml<br/>(ConfigManager)"]
        HITL["Co-Pilot System<br/>(HITL_GUIDE.md)"]
    end
    
    subgraph "Execution Engines"
        Sandbox["Local Sandbox<br/>(ML01-ML25)"]
        Collider["ColliderAgent<br/>(Physics P01-P10)"]
        Biology["BiologyAgent<br/>(Biology B01-B07)"]
        Docker["Docker Mode<br/>(Network Policies)"]
    end
    
    subgraph "Multi-Agent Subsystems"
        CodeAgent["CodeAgent<br/>(Stage 10/13)"]
        BenchAgent["BenchmarkAgent<br/>(Surveyor/Selector)"]
        FigAgent["FigureAgent<br/>(Renderer/Critic)"]
    end
    
    subgraph "Knowledge & Learning"
        MetaClaw["MetaClaw Bridge<br/>(Cross-Run Learning)"]
        Skills["Skills Library<br/>(agentskills.io)"]
        ARCBench["ARC-Bench<br/>(55 Topics)"]
    end

    OpenClaw --> CLI
    CLI --> Pipeline
    Config --> Pipeline
    Pipeline --> HITL
    
    Pipeline --> CodeAgent
    Pipeline --> BenchAgent
    Pipeline --> FigAgent
    
    CodeAgent --> Sandbox
    CodeAgent --> Collider
    CodeAgent --> Biology
    CodeAgent --> Docker
    
    Pipeline --> MetaClaw
    MetaClaw --> Skills
    Pipeline --> ARCBench
```

**Sources:** [README.md:71-83](), [docs/README_CN.md:72-75](), [docs/integration-guide.md:162-186]()

---

## The 23-Stage Pipeline

AutoResearchClaw executes research through 23 sequential stages organized into 8 logical phases. Each stage transitions through artifacts and optional human-in-the-loop (HITL) gates. [README.md:83-83](), [docs/integration-guide.md:15-15]()

```mermaid
graph TD
    Start(["Topic Input"])
    
    subgraph PhaseAB["Phases A-B: Scoping & Discovery"]
        S1["1: Topic Init"]
        S2["2: Problem Decompose"]
        S3["3: Search Strategy"]
        S4["4: Literature Collect"]
        S5["5: Literature Screen<br/>🚪 GATE"]
        S6["6: Knowledge Extract"]
    end
    
    subgraph PhaseC["Phase C: Synthesis"]
        S7["7: Synthesis"]
        S8["8: Hypothesis Gen"]
    end
    
    subgraph PhaseDE["Phases D-E: Experimentation"]
        S9["9: Experiment Design<br/>🚪 GATE"]
        S10["10: Code Generation"]
        S11["11: Resource Planning"]
        S12["12: Experiment Run"]
        S13["13: Iterative Refine<br/>(Self-Healing)"]
    end
    
    subgraph PhaseFG["Phases F-G: Analysis & Writing"]
        S14["14: Result Analysis"]
        S15["15: Research Decision"]
        S16["16: Paper Outline"]
        S17["17: Paper Draft"]
        S18["18: Peer Review"]
        S19["19: Paper Revision"]
    end
    
    subgraph PhaseH["Phase H: Finalization"]
        S20["20: Quality Gate<br/>🚪 GATE"]
        S21["21: Knowledge Archive"]
        S22["22: Export LaTeX"]
        S23["23: Citation Verify"]
    end
    
    End(["Deliverables"])
    
    Start --> S1 --> S6
    S6 --> S7 --> S8 --> S9
    S9 --> S10 --> S13
    S13 --> S14 --> S15
    S15 -->|PROCEED| S16
    S15 -->|PIVOT| S8
    S16 --> S19 --> S20
    S20 --> S23 --> End
```

### Stage Control Mechanisms

| Category | Description | Implementation |
|----------|-------------|----------------|
| **Gate Stages** | Requires human approval unless `--auto-approve` is set. | Stages 5, 9, 20. [README.md:93-96](), [docs/integration-guide.md:61-61]() |
| **Iterative Refinement** | Self-healing loop for fixing code and converging on results. | Stage 13. [README.md:74-75](), [docs/integration-guide.md:168-168]() |
| **Multi-Agent Subsystems** | Delegation of complex tasks to specialized agent teams. | Stages 10, 17. [README.md:82-82](), [docs/integration-guide.md:175-180]() |
| **Research Decision** | Autonomous choice to proceed, pivot, or refine based on data. | Stage 15. [README.md:72-72]() |

**Sources:** [README.md:71-83](), [docs/README_CN.md:72-83](), [docs/integration-guide.md:15-15]()

---

## Key Subsystems

### Human-in-the-Loop (HITL) Co-Pilot
Introduced in v0.4.0, the Co-Pilot system allows for 6 intervention modes (e.g., `gate-only`, `co-pilot`, `step-by-step`). It enables researchers to guide hypothesis creation, review experiment designs, and collaborate on paper drafting via CLI commands like `attach`, `approve`, and `guide`. [README.md:72-72](), [docs/README_CN.md:73-73]()

### ARC-Bench Evaluation Framework
A self-contained **55-topic** benchmark spanning ML, high-energy physics, quantum, biology, and statistics. It includes manifests (research questions + metrics) and rubrics for graded scoring, used to evaluate AutoResearchClaw against baselines like AI-Scientist and AIDE. [README.md:71-71](), [docs/README_CN.md:72-72]()

### Multi-Domain Specialist Agents
- **ColliderAgent**: Handles High-Energy Physics experiments using Lagrangian → FeynRules → MadGraph5 → Delphes. [README.md:71-71](), [docs/README_CN.md:72-72]()
- **BiologyAgent**: Performs genome-scale metabolic modeling using COBRApy. [README.md:71-71](), [docs/README_CN.md:72-72]()
- **StatAgent**: Specialized for simulation-based statistical research. [README.md:71-71](), [docs/README_CN.md:72-72]()

### MetaClaw and Cross-Run Learning
AutoResearchClaw integrates with **MetaClaw** to enable self-evolution. When a pipeline fails or succeeds, it extracts structured lessons that are converted into reusable skills. These skills are injected into future runs to increase robustness (demonstrating a +18.3% improvement in experiments). [README.md:81-81](), [docs/integration-guide.md:20-20]()

**Sources:** [README.md:70-83](), [docs/README_CN.md:72-82](), [docs/integration-guide.md:1-20]()

---

