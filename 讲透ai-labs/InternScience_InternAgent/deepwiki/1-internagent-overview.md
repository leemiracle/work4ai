<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · page 1 InternAgent Overview · fetched 2026-11-19 -->

# InternAgent Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level introduction to the InternAgent system, covering its design philosophy, architecture, core capabilities, and supported research tasks. InternAgent is a closed-loop autonomous research platform that automates the complete scientific research cycle from hypothesis generation to experimental validation.

For detailed installation instructions and environment setup, see [Getting Started](#2). For in-depth architectural documentation, see [System Architecture](#3). For a comprehensive example of a research task implementation, see [AutoTSF: Time Series Forecasting](#5).

**Sources:** [README.md:1-211]()

---

## What is InternAgent?

InternAgent is a unified, closed-loop multi-agent system designed to automate and accelerate innovative research across scientific domains. The system enables **end-to-end automation** from idea generation and methodology construction to experimental execution, covering the complete research lifecycle that traditionally requires extensive manual effort from human researchers.

The platform currently supports **12 distinct research tasks** spanning both AI and scientific domains, including:

| Domain | Tasks |
|--------|-------|
| **Scientific Research** | Suzuki Yield Prediction, Molecular Dynamics Simulation, Power Flow Estimation, Time Series Forecasting, Transcription Prediction, Enhancer Activity Prediction |
| **AI Research** | Semantic Segmentation, Image Classification, Sentiment Analysis, Point Cloud Classification, Autonomous Driving, VLM & LLM Fine-tuning |

InternAgent delivers "end-to-end algorithmic innovation," empowering researchers to rapidly complete the full research loop—from idea to methodology to experimental validation—accelerating scientific discovery and breakthroughs.

**Sources:** [README.md:19-71]()

---

## Design Philosophy: The Closed-Loop Research Cycle

InternAgent implements a **closed-loop** architecture where the system continuously refines research through three interconnected phases with multiple feedback mechanisms:

```mermaid
graph TB
    subgraph Phase1["Phase 1: Self-Evolving Idea Generation"]
        IdeaGen["Idea Generation<br/>& Evolution"]
        Literature["Literature<br/>Integration"]
        Human["Human Feedback<br/>& Refinement"]
    end
    
    subgraph Phase2["Phase 2: Idea-to-Methodology Construction"]
        Methodology["Methodology<br/>Construction"]
        BaselineInt["Baseline Code<br/>Integration"]
        Framework["Methodological<br/>Framework"]
    end
    
    subgraph Phase3["Phase 3: Evolutionary Experimental Execution"]
        Planning["Experimental<br/>Planning"]
        CodeImpl["Code<br/>Implementation"]
        Debug["Exception-Guided<br/>Debugging"]
        Execute["Experiment<br/>Execution"]
    end
    
    Start["Research Project"] --> IdeaGen
    IdeaGen --> Literature
    Literature --> Human
    Human --> Methodology
    
    Methodology --> BaselineInt
    BaselineInt --> Framework
    Framework --> Planning
    
    Planning --> CodeImpl
    CodeImpl --> Debug
    Debug --> Execute
    
    Execute --> Assessment{"Performance<br/>Assessment"}
    
    Assessment -->|"Refine Idea"| IdeaGen
    Assessment -->|"Adjust Method"| Methodology
    Assessment -->|"Optimize Experiment"| Planning
    Assessment -->|"Success"| Results["Results<br/>& Logs"]
```

**Diagram: InternAgent Closed-Loop Research Cycle**

The closed-loop design enables **multi-level refinement**:
- **Fundamental rethinking**: Poor results can trigger new idea generation
- **Methodological adjustments**: Refine the approach while keeping the core idea
- **Experimental optimization**: Fine-tune parameters and execution strategies

This feedback architecture distinguishes InternAgent from linear research automation tools by enabling true autonomous evolution and self-improvement.

**Sources:** [README.md:29-46]()

---

## Repository Structure and Entry Points

InternAgent's codebase is organized to support modular research task implementations with centralized orchestration:

```mermaid
graph TB
    subgraph Repo["InternAgent Repository Root"]
        Scripts["scripts/<br/>run_pipeline.sh<br/>run_skip-idea.sh"]
        Configs["configs/<br/>config.yaml"]
        InternAgent["internagent/<br/>Core Agent System<br/>vis_tree.py"]
        Tasks["tasks/<br/>AutoTSF/<br/>AutoRYP/<br/>AutoMD/<br/>...12 tasks"]
        Results["results/<br/>Experimental Outputs"]
        Logs["logs/<br/>Execution Logs"]
        Env[".env<br/>API Keys"]
        Reqs["requirements.txt<br/>Dependencies"]
    end
    
    subgraph EntryPoints["System Entry Points"]
        Pipeline["run_pipeline.sh<br/>Full Research Pipeline<br/>(Idea → Method → Execution)"]
        SkipIdea["run_skip-idea.sh<br/>Direct Execution<br/>(Skip Idea Generation)"]
    end
    
    subgraph TaskExample["Example Task Structure"]
        TaskDir["tasks/AutoTSF/"]
        TaskLauncher["launcher.sh"]
        TaskExp["experiment.py"]
        TaskData["data_provider/"]
        TaskModel["models/"]
        TaskPrompt["prompt.json"]
    end
    
    Scripts --> Pipeline
    Scripts --> SkipIdea
    
    Pipeline --> Configs
    SkipIdea --> Configs
    
    Configs --> InternAgent
    InternAgent --> Tasks
    
    Tasks --> TaskDir
    TaskDir --> TaskLauncher
    TaskDir --> TaskExp
    TaskDir --> TaskData
    TaskDir --> TaskModel
    TaskDir --> TaskPrompt
    
    InternAgent --> Results
    InternAgent --> Logs
    
    Env --> InternAgent
    Reqs --> InternAgent
```

**Diagram: InternAgent Repository Structure and Entry Points**

### Key Components

| Component | Path | Purpose |
|-----------|------|---------|
| **Pipeline Runner** | `scripts/run_pipeline.sh` | Executes full research cycle (idea generation → methodology → execution) |
| **Direct Execution** | `scripts/run_skip-idea.sh` | Bypasses idea generation for predefined methodologies |
| **Configuration** | `configs/config.yaml` | Task-specific settings and parameters |
| **Core System** | `internagent/` | Multi-agent orchestration and coordination logic |
| **Tree Visualization** | `internagent/vis_tree.py` | Visualizes idea evolution process |
| **Research Tasks** | `tasks/` | Individual task implementations (12 supported tasks) |
| **API Keys** | `.env` | Authentication credentials for LLM APIs |
| **Results** | `results/` | Experimental predictions and visualizations |
| **Logs** | `logs/` | Training logs and execution traces |

**Sources:** [README.md:151-183]()

---

## Three Core Capabilities

InternAgent's architecture is built on three fundamental capabilities that work in concert to automate the research process:

### 1. Self-Evolving Idea Generation with Human-Interactive Feedback

- Autonomous generation, selection, and evolution of innovative research ideas through multi-agent collaboration
- Supports interactive human feedback, enabling continuous refinement of ideas with expert insights
- Dynamically integrates literature, code, and domain knowledge to inspire diverse innovation pathways

### 2. Idea-to-Methodology Construction

- Systematically transforms creative ideas into actionable and verifiable research methodologies
- Integrates baseline code, literature, and expert knowledge to automatically generate comprehensive methodological frameworks
- Supports iterative refinement and traceability of research methods
- **Example**: The `prompt.json` file in each task directory specifies the methodology (e.g., Patching + Channel-Independence for AutoTSF)

### 3. Evolutionary Experimental Planning and Execution

- Automates complex experimental workflow planning, code implementation, and debugging
- Employs exception-guided intelligent debugging to automatically identify and resolve code issues
- Enables adaptive evolution and continuous optimization of experimental plans
- **Example**: The `experiment.py` and `launcher.sh` scripts orchestrate multi-horizon evaluation and training loops

**Sources:** [README.md:33-46]()

---

## Multi-Agent Orchestration System

InternAgent coordinates specialized agents to execute the research workflow. The system includes both primary agents for core research tasks and advanced agents for specialized capabilities:

```mermaid
graph TB
    subgraph Orchestration["Orchestration Layer"]
        Scheduler["Task Scheduler"]
        DataFlow["Data Flow Manager"]
        HumanInt["Human Interaction Handler"]
    end
    
    subgraph Primary["Primary Specialized Agents"]
        Survey["Survey Agent<br/>Literature Review<br/>Information Gathering"]
        IdeaInnovation["Idea Innovation Agent<br/>Generate & Evolve<br/>Research Ideas"]
        Coding["Coding Agent<br/>Implementation<br/>& Debugging"]
        Assessment["Assessment Agent<br/>Evaluate Research<br/>Outcomes"]
    end
    
    subgraph Advanced["Advanced Specialized Agents"]
        FlowSearch["FlowSearch<br/>Deep Research Tasks<br/><br/>GAIA: 76.96%<br/>GPQA: 87.37%<br/>HLE: 30.80%"]
        AutoMLGen["AutoMLGen<br/>ML Coding Tasks<br/><br/>MLE-Bench: 36.44%<br/>#1 Ranking"]
    end
    
    subgraph Resources["Knowledge Resources"]
        Literature["Literature<br/>Papers & Code"]
        Domain["Domain<br/>Knowledge"]
        Baseline["Baseline<br/>Code"]
    end
    
    Scheduler --> Survey
    Scheduler --> IdeaInnovation
    Scheduler --> Coding
    Scheduler --> Assessment
    
    DataFlow --> Survey
    DataFlow --> IdeaInnovation
    DataFlow --> Coding
    DataFlow --> Assessment
    
    HumanInt --> IdeaInnovation
    HumanInt --> Assessment
    
    Literature --> Survey
    Domain --> Survey
    Baseline --> Coding
    
    Survey --> IdeaInnovation
    IdeaInnovation --> Assessment
    Assessment --> Coding
    Coding --> Assessment
    
    Coding --> FlowSearch
    Coding --> AutoMLGen
```

**Diagram: Multi-Agent Collaboration Architecture**

### Primary Agents

| Agent | Responsibility | Integration Points |
|-------|----------------|-------------------|
| **Survey Agent** | Literature review and information gathering | Accesses literature databases and code repositories |
| **Idea Innovation Agent** | Generates and evolves research ideas | Receives literature data, incorporates human feedback |
| **Coding Agent** | Implements methodologies, handles debugging | Integrates baseline code, uses advanced agents |
| **Assessment Agent** | Evaluates research outcomes and validates ideas | Provides feedback to all phases |

### Advanced Agents

| Agent | Specialization | Performance |
|-------|----------------|-------------|
| **FlowSearch** | Deep research tasks (GAIA, GPQA, HLE benchmarks) | GAIA: 76.96%, GPQA: 87.37%, HLE: 30.80% |
| **AutoMLGen** | ML coding tasks (MLE-Bench) | 36.44% medal rate, #1 ranking, 12-hour runtime |

The multi-agent system implements a **producer-consumer chain** (Survey → IdeaInnovation → Assessment → Coding → Assessment) with bidirectional data flow, enabling iterative refinement and mirroring the scientific method.

**Sources:** [README.md:48-51](), [README.md:114-149]()

---

## Supported Research Tasks

InternAgent currently supports 12 research tasks across AI and scientific domains. Each task follows a consistent implementation pattern with task-specific data pipelines, model architectures, and evaluation metrics:

| Task Code | Full Name | Domain | Metric | Baseline | InternAgent Max |
|-----------|-----------|--------|--------|----------|-----------------|
| **AutoRYP** | Suzuki Yield Prediction | Chemistry | R² ↑ | 27.6 | **35.4 (+7.8)** |
| **AutoMD** | Molecular Dynamics | Physics | Forces-MAE ↓ | 0.158 | **0.148** |
| **AutoPower** | Power Flow Estimation | Engineering | RMSE ↓ | 0.00473 | **0.00426** |
| **AutoTSF** | Time Series Forecasting | Data Science | MAE ↓ | 0.4382 | **0.4331** |
| **AutoTPPR** | Transcription Prediction | Biology | MSE ↓ | 0.197 | **0.146** |
| **AutoEAP** | Enhancer Activity Prediction | Biology | HK-PCC ↑ | 0.65 | **0.79** |
| **AutoSenCls** | Sentiment Classification | NLP | Acc ↑ | 91.0 | **93.5 (+2.5)** |
| **Auto2DCls** | 2D Image Classification | Computer Vision | Top-1 Acc ↑ | 81.2 | **83.3 (+2.1)** |
| **Auto3DCls** | 3D Point Classification | Computer Vision | OA ↑ | 91.0 | **95.5 (+4.5)** |
| **Auto2DSeg** | 2D Semantic Segmentation | Computer Vision | mIoU ↑ | 78.8 | **81.0 (+2.2)** |
| **AutoPCDet** | Point Cloud Detection | Autonomous Driving | mAP ↑ | 65.0 | **65.9 (+0.9)** |
| **AutoVLM** | VLM Fine-tuning | Multimodal AI | QA ↑ | 67.1 | **67.6 (+0.5)** |

Each task is implemented as a separate module in the `tasks/` directory, containing:
- `prompt.json`: Methodology specification
- `experiment.py`: Task orchestration and evaluation
- `data_provider/`: Dataset loading and preprocessing
- `models/`: Model architecture implementations
- `launcher.sh`: Execution entry point

**Sources:** [README.md:57-111]()

---

## System Workflow

The following diagram shows how components interact during a typical InternAgent research execution:

```mermaid
graph LR
    subgraph User["User Interaction"]
        Start["Researcher<br/>Initiates Project"]
        Config["Modify<br/>config.yaml"]
        Review["Review Results<br/>& Logs"]
    end
    
    subgraph Execution["Execution Flow"]
        Script["run_pipeline.sh<br/>or<br/>run_skip-idea.sh"]
        Agents["internagent/<br/>Agent Orchestration"]
        Task["tasks/{TaskName}/<br/>experiment.py"]
        Train["Training Loop<br/>Model Execution"]
    end
    
    subgraph Outputs["Outputs"]
        ResultsDir["results/<br/>Predictions<br/>Visualizations"]
        LogsDir["logs/<br/>Training Logs<br/>Execution Traces"]
        Metrics["final_info.json<br/>Aggregated Metrics"]
    end
    
    Start --> Config
    Config --> Script
    Script --> Agents
    Agents --> Task
    Task --> Train
    Train --> ResultsDir
    Train --> LogsDir
    Train --> Metrics
    ResultsDir --> Review
    LogsDir --> Review
    Metrics --> Review
```

**Diagram: System Workflow from User Input to Results**

### Execution Steps

1. **Configuration**: User modifies `configs/config.yaml` to specify task parameters
2. **Launch**: Execute `run_pipeline.sh` (full cycle) or `run_skip-idea.sh` (direct execution)
3. **Agent Orchestration**: Core system in `internagent/` coordinates specialized agents
4. **Task Execution**: Task-specific `experiment.py` orchestrates training and evaluation
5. **Output Generation**: Results saved to `results/`, logs to `logs/`, metrics to `final_info.json`
6. **Review**: User examines outputs, visualizations, and performance metrics

The system maintains **full traceability** throughout the research process, enabling users to understand decisions made at each phase of the closed-loop cycle.

**Sources:** [README.md:151-183]()

---

## Performance Highlights

InternAgent demonstrates consistent performance improvements across all 12 supported research tasks, outperforming baseline implementations and competing systems:

### Research Task Performance

InternAgent achieves an average improvement of **+2.5%** (mean) to **+4.1%** (max) across all tasks compared to baselines. Notable achievements include:

- **AutoRYP**: +7.8 R² improvement (28% relative gain)
- **Auto3DCls**: +4.5 OA improvement (5% relative gain)
- **AutoTPPR**: -0.051 MSE reduction (26% relative improvement)

### Agent Benchmark Performance

| Agent | Benchmark | Metric | Performance | Rank |
|-------|-----------|--------|-------------|------|
| **AutoMLGen** | MLE-Bench | Medal Rate | 36.44% | #1 |
| **FlowSearch** | GAIA | Accuracy | 76.96% | Top-tier |
| **FlowSearch** | GPQA | Accuracy | 87.37% | Top-tier |
| **FlowSearch** | HLE | Accuracy | 30.80% | Competitive |

The AutoMLGen agent achieved the **#1 ranking** on MLE-Bench in just **12 hours** of runtime, demonstrating exceptional efficiency compared to competitors requiring 24-36 hours.

**Sources:** [README.md:73-149]()

---

## Getting Started

To begin using InternAgent:

1. **Install dependencies**: `pip install -r requirements.txt` and aider-chat
2. **Configure API keys**: Rename `.env.example` to `.env` and add your API keys
3. **Launch research**: Execute `./scripts/run_pipeline.sh`
4. **Monitor progress**: Check `logs/` for execution traces
5. **Review results**: Examine `results/` for outputs and `final_info.json` for metrics

For detailed installation and configuration instructions, see [Getting Started](#2). For understanding the system architecture in depth, see [System Architecture](#3). For a comprehensive walkthrough of a research task implementation, see [AutoTSF: Time Series Forecasting](#5).

**Sources:** [README.md:151-183]()

---

