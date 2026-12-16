<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides an architectural overview of InternAgent, describing its high-level organization, core components, and execution model. InternAgent is a closed-loop autonomous research system that automates the complete scientific research workflow—from idea generation through methodology construction to experimental execution.

This page covers:
- System-level architecture and component organization
- Overview of the three core capabilities
- Multi-agent orchestration framework
- Closed-loop feedback mechanisms
- System entry points and execution flow

For detailed information about specific subsystems:
- For in-depth coverage of the three core capabilities, see [Core Capabilities](#3.1)
- For agent implementation details, see [Multi-Agent Orchestration](#3.2)
- For feedback mechanisms and iterative refinement, see [The Closed-Loop Cycle](#3.3)
- For task-specific implementations, see [Research Tasks](#4) and [AutoTSF](#5)

**Sources:** [README.md:1-71]()

---

## System Overview

InternAgent is a unified, closed-loop multi-agent system designed to automate and accelerate innovative research across scientific domains. The system supports **12 distinct research tasks** spanning AI and scientific domains, including:

| Domain | Tasks |
|--------|-------|
| **Scientific Research** | Suzuki Yield Prediction, Molecular Dynamics, Power Flow Estimation, Time Series Forecasting, Transcription Prediction, Enhancer Activity Prediction |
| **AI Research** | Sentiment Classification, 2D Image Classification, 3D Point Classification, 2D Semantic Segmentation, 3D Autonomous Driving, VLM Fine-tuning |

The system achieves end-to-end automation through intelligent agent collaboration, coordinating specialized agents to execute the complete research pipeline from hypothesis generation to experimental validation.

**Sources:** [README.md:20-71]()

---

## High-Level Architecture

The following diagram illustrates InternAgent's system architecture, showing the main components, execution entry points, and data flow between subsystems:

```mermaid
graph TB
    subgraph "Entry Points"
        RunPipeline["scripts/run_pipeline.sh<br/>Full Research Pipeline"]
        RunSkipIdea["scripts/run_skip-idea.sh<br/>Direct Execution Mode"]
        ConfigYAML["configs/config.yaml<br/>Task Configuration"]
        EnvFile[".env<br/>API Keys"]
    end
    
    subgraph "Core System"
        OrchestratorLayer["Orchestration Layer<br/>Task Scheduler<br/>Data Flow Manager<br/>Human Interaction Handler"]
        
        subgraph "Phase 1: Idea Generation"
            IdeaGen["Self-Evolving Idea Generation<br/>with Human-Interactive Feedback"]
            SurveyAgent["Survey Agent<br/>Literature Review"]
            IdeaInnovAgent["Idea Innovation Agent<br/>Generate & Evolve Ideas"]
        end
        
        subgraph "Phase 2: Methodology Construction"
            MethodConstruct["Idea-to-Methodology<br/>Construction"]
            MethodFramework["Methodological Framework<br/>Generation"]
        end
        
        subgraph "Phase 3: Experimental Execution"
            ExpExec["Evolutionary Experimental<br/>Planning & Execution"]
            CodingAgent["Coding Agent<br/>Implementation & Debugging"]
            AssessmentAgent["Assessment Agent<br/>Evaluate Outcomes"]
        end
        
        subgraph "Advanced Agents"
            FlowSearch["FlowSearch<br/>Deep Research<br/>GAIA: 76.96%<br/>GPQA: 87.37%"]
            AutoMLGen["AutoMLGen<br/>ML Coding<br/>MLE-Bench: 36.44%"]
        end
    end
    
    subgraph "Research Tasks"
        TasksDir["tasks/<br/>AutoTSF, AutoRYP, AutoMD,<br/>AutoPower, AutoTPPR, AutoEAP,<br/>AutoSenCls, Auto2DCls, Auto3DCls,<br/>Auto2DSeg, AutoPCDet, AutoVLM"]
    end
    
    subgraph "Knowledge Resources"
        Literature["Literature Database<br/>Papers & Code"]
        Domain["Domain Knowledge<br/>Expert Insights"]
        Baseline["Baseline Code<br/>Reference Implementations"]
    end
    
    subgraph "Output Artifacts"
        Results["results/<br/>Predictions & Visualizations"]
        Logs["logs/<br/>Execution Logs"]
        VisTree["internagent/vis_tree.py<br/>Idea Evolution Visualization"]
    end
    
    RunPipeline --> OrchestratorLayer
    RunSkipIdea --> OrchestratorLayer
    ConfigYAML --> OrchestratorLayer
    EnvFile --> OrchestratorLayer
    
    OrchestratorLayer --> IdeaGen
    OrchestratorLayer --> MethodConstruct
    OrchestratorLayer --> ExpExec
    
    IdeaGen --> SurveyAgent
    IdeaGen --> IdeaInnovAgent
    SurveyAgent --> Literature
    SurveyAgent --> Domain
    
    MethodConstruct --> MethodFramework
    MethodFramework --> Baseline
    
    ExpExec --> CodingAgent
    ExpExec --> AssessmentAgent
    CodingAgent --> FlowSearch
    CodingAgent --> AutoMLGen
    
    OrchestratorLayer --> TasksDir
    TasksDir --> Results
    TasksDir --> Logs
    
    AssessmentAgent -.->|"Feedback Loop"| IdeaInnovAgent
    AssessmentAgent -.->|"Feedback Loop"| MethodFramework
    AssessmentAgent -.->|"Feedback Loop"| CodingAgent
    
    Results --> VisTree
```

**Sources:** [README.md:27-52](), [README.md:146-179]()

---

## Three Core Capabilities

InternAgent's functionality is organized around three interdependent capabilities that form a complete research automation pipeline. Each capability represents a distinct phase in the scientific method:

### 1. Self-Evolving Idea Generation with Human-Interactive Feedback

This capability autonomously generates, selects, and evolves innovative research ideas through multi-agent collaboration. Key features include:

- **Autonomous Idea Generation**: Survey Agent gathers literature, code, and domain knowledge to inspire diverse innovation pathways
- **Interactive Human Feedback**: Supports continuous refinement of ideas with expert insights through a human interaction handler
- **Evolutionary Selection**: Idea Innovation Agent iteratively evolves ideas based on assessment feedback and domain constraints

The system can skip this phase using `scripts/run_skip-idea.sh` when starting with predefined research ideas.

### 2. Idea-to-Methodology Construction

This capability systematically transforms creative ideas into actionable and verifiable research methodologies:

- **Methodological Framework Generation**: Automatically generates comprehensive methodological specifications from abstract ideas
- **Baseline Integration**: Incorporates existing baseline code and literature to ground methodologies in established practices
- **Research Traceability**: Maintains clear connections between ideas, methodologies, and implementations for reproducibility

For task-specific methodology examples, see the `prompt.json` files in each task directory (e.g., [tasks/AutoTSF/prompt.json]()).

### 3. Evolutionary Experimental Planning and Execution

This capability automates complex experimental workflows with adaptive debugging and optimization:

- **Code Implementation**: Coding Agent translates methodologies into executable code using advanced agents (FlowSearch, AutoMLGen)
- **Exception-Guided Debugging**: Automatically identifies and resolves code issues through iterative refinement
- **Adaptive Optimization**: Assessment Agent evaluates experimental outcomes and triggers appropriate feedback loops

Execution results are stored in `results/` with detailed logs in `logs/`.

For detailed documentation of each capability, see [Core Capabilities](#3.1).

**Sources:** [README.md:33-46]()

---

## Multi-Agent Orchestration

InternAgent coordinates multiple specialized agents through an orchestration layer that manages task scheduling, data flow, and human interaction:

| Agent Type | Responsibility | Key Functions |
|------------|----------------|---------------|
| **Survey Agent** | Literature review and information gathering | Retrieves papers, code, and domain knowledge; synthesizes research context |
| **Idea Innovation Agent** | Research idea generation and evolution | Generates novel ideas; incorporates feedback; maintains idea lineage |
| **Coding Agent** | Implementation and debugging | Translates methodologies to code; handles exceptions; manages dependencies |
| **Assessment Agent** | Research outcome evaluation | Validates ideas; evaluates implementations; determines feedback type |
| **FlowSearch** | Deep research tasks (advanced) | Achieves SOTA on GAIA (76.96%), GPQA (87.37%), HLE (30.80%) |
| **AutoMLGen** | ML coding tasks (advanced) | Achieves #1 ranking on MLE-Bench (36.44% medal rate) in 12 hours |

The orchestration layer includes three core components:

1. **Task Scheduler**: Coordinates agent execution order and dependencies
2. **Data Flow Manager**: Manages information exchange between agents with bidirectional communication
3. **Human Interaction Handler**: Facilitates human-in-the-loop feedback at critical decision points

For implementation details and agent collaboration patterns, see [Multi-Agent Orchestration](#3.2).

**Sources:** [README.md:48-51](), [README.md:114-149]()

---

## Closed-Loop Research Cycle

InternAgent implements a closed-loop architecture where assessment feedback can trigger refinement at multiple levels:

```mermaid
graph TB
    Start["Research Project Initiated"] --> Config["Load Configuration<br/>configs/config.yaml"]
    Config --> Phase1
    
    subgraph Phase1["Phase 1: Idea Generation"]
        SurveyExec["Survey Agent:<br/>Literature Review"]
        IdeaGenExec["Idea Innovation Agent:<br/>Generate Ideas"]
        HumanFB["Human Feedback<br/>Interaction Handler"]
    end
    
    subgraph Phase2["Phase 2: Methodology Construction"]
        MethodGen["Generate Methodological<br/>Framework"]
        IntegrateBaseline["Integrate Baseline Code<br/>& Expert Knowledge"]
        Traceability["Maintain Research<br/>Traceability"]
    end
    
    subgraph Phase3["Phase 3: Experimental Execution"]
        CodeImpl["Coding Agent:<br/>Implementation"]
        Execute["Execute Experiments<br/>tasks/{task_name}/"]
        Debug["Exception-Guided<br/>Debugging"]
        Optimize["Adaptive Plan<br/>Optimization"]
    end
    
    Phase1 --> SurveyExec
    SurveyExec --> IdeaGenExec
    IdeaGenExec --> HumanFB
    HumanFB -.->|"Iterate"| IdeaGenExec
    
    HumanFB --> Phase2
    Phase2 --> MethodGen
    MethodGen --> IntegrateBaseline
    IntegrateBaseline --> Traceability
    
    Traceability --> Phase3
    Phase3 --> CodeImpl
    CodeImpl --> Execute
    Execute --> Debug
    Debug -.->|"Fix Issues"| CodeImpl
    Execute --> Optimize
    
    Optimize --> Assessment{"Assessment Agent:<br/>Performance<br/>Satisfactory?"}
    
    Assessment -->|"No - Fundamental Issue"| IdeaGenExec
    Assessment -->|"No - Method Issue"| MethodGen
    Assessment -->|"No - Implementation Issue"| Optimize
    Assessment -->|"Yes"| Output
    
    Output["Save Artifacts:<br/>results/, logs/,<br/>checkpoints/"]
    Output --> Visualize["Optional:<br/>internagent/vis_tree.py"]
    Visualize --> End["Research Completed"]
```

The closed-loop design enables **self-improving behavior** through three feedback mechanisms:

1. **Idea-Level Feedback**: Fundamental performance issues trigger new idea generation (returns to Phase 1)
2. **Methodology-Level Feedback**: Implementation limitations trigger methodological adjustments (returns to Phase 2)
3. **Execution-Level Feedback**: Tactical issues trigger experimental optimization (remains in Phase 3)

This multi-level feedback creates a sophisticated adaptation mechanism that goes beyond simple parameter tuning, enabling the system to rethink fundamental assumptions when necessary.

For detailed explanation of feedback mechanisms and iteration strategies, see [The Closed-Loop Cycle](#3.3).

**Sources:** [README.md:27-52](), [README.md:172-179]()

---

## System Entry Points and Execution

InternAgent provides two primary execution modes with configurable parameters:

### Execution Scripts

| Script | Mode | Use Case |
|--------|------|----------|
| `scripts/run_pipeline.sh` | Full Research Pipeline | Complete end-to-end automation from idea generation to execution |
| `scripts/run_skip-idea.sh` | Direct Execution | Start with predefined ideas, skip Phase 1 |

### Configuration Management

```mermaid
graph LR
    ConfigYAML["configs/config.yaml<br/>Task-specific settings"]
    EnvFile[".env<br/>API keys & credentials"]
    CLIArgs["Command-line Arguments<br/>Runtime overrides"]
    
    TaskConfig["Task Configuration<br/>Merged Settings"]
    
    ConfigYAML --> TaskConfig
    EnvFile --> TaskConfig
    CLIArgs --> TaskConfig
    
    TaskConfig --> Orchestrator["Orchestration Layer"]
    Orchestrator --> TaskExecution["tasks/{task_name}/<br/>Task Execution"]
```

**Configuration Priority**: Command-line arguments override `config.yaml`, which overrides default values.

### Output Artifacts

The system generates multiple output types organized by purpose:

| Directory/File | Contents | Purpose |
|----------------|----------|---------|
| `results/` | Predictions, visualizations, metrics | Primary experimental outcomes |
| `logs/` | Execution logs, training history | Debugging and monitoring |
| `checkpoints/` | Model states, intermediate results | Resumption and analysis |
| `final_info.json` | Aggregated metrics across runs | Performance summary |

### Visualization Tools

The system includes `internagent/vis_tree.py` for visualizing the idea evolution process, which traces how ideas are generated, refined, and selected through the research cycle.

**Sources:** [README.md:146-179]()

---

## Research Task Integration

InternAgent supports 12 research tasks through a unified interface where each task implements the standard execution pattern:

1. **Task Directory**: `tasks/{TaskName}/` contains all task-specific code
2. **Methodology Specification**: `prompt.json` defines the research methodology
3. **Entry Point**: Task-specific launcher script (e.g., `launcher.sh`, `experiment.py`)
4. **Data Pipeline**: Dataset loading and preprocessing
5. **Model Implementation**: Core algorithm/architecture
6. **Experiment Management**: Training, evaluation, and result aggregation

The AutoTSF task (see [AutoTSF](#5)) serves as a comprehensive reference implementation demonstrating this pattern.

**Performance Summary** (Maximum achieved across all runs):

| Task Category | Example Tasks | Best Metrics |
|---------------|---------------|--------------|
| Scientific Research | AutoRYP, AutoMD, AutoPower, AutoTSF | Up to +7.8 R² improvement |
| AI Research | AutoSenCls, Auto2DCls, Auto3DCls | Up to +4.5 OA improvement |
| Advanced Vision | Auto2DSeg, AutoPCDet, AutoVLM | Up to +2.2 mIoU improvement |

For complete benchmark results and task-specific details, see [Performance and Benchmarks](#6) and [Research Tasks](#4).

**Sources:** [README.md:57-112]()

---

## Summary

InternAgent's architecture implements a **closed-loop autonomous research system** through:

1. **Modular Capabilities**: Three interdependent phases (idea generation, methodology construction, experimental execution)
2. **Multi-Agent Coordination**: Specialized agents orchestrated through centralized scheduling and data flow management
3. **Adaptive Feedback**: Multi-level feedback mechanisms enabling continuous refinement at idea, methodology, or execution levels
4. **Unified Task Interface**: Standardized integration pattern supporting 12 diverse research tasks
5. **Human-in-the-Loop**: Optional human feedback at critical decision points for expert guidance

The system achieves state-of-the-art results across multiple domains while maintaining a clean separation between research ideas (methodology specifications), implementations (task-specific code), and orchestration logic (multi-agent coordination).

**Sources:** [README.md:1-71]()

---

