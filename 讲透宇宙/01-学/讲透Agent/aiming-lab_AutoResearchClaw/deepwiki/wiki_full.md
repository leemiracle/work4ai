# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/health.py](researchclaw/health.py)
- [researchclaw/wizard/quickstart.py](researchclaw/wizard/quickstart.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)
- [tests/test_rc_health.py](tests/test_rc_health.py)

</details>



This page provides a high-level guide to installing AutoResearchClaw and running your first autonomous research pipeline. It covers the minimum setup required to execute a complete end-to-end run—from a research topic to a conference-ready LaTeX paper.

For detailed installation instructions, see [Installation](#2.1). For comprehensive configuration documentation, see [Configuration System](#2.2). For all CLI commands and options, see [Command-Line Interface](#2.3).

---

## Prerequisites

Before installing AutoResearchClaw, ensure your environment meets the following requirements:

| Requirement | Minimum | Recommended | Purpose |
|-------------|---------|-------------|---------|
| **Operating System** | macOS / Linux / WSL2 | Ubuntu 22.04+ | Pipeline execution environment |
| **Python** | 3.11+ | 3.11 or 3.12 | Core runtime [researchclaw/health.py:61-84]() |
| **Node.js/npm** | Optional | Required for OpenCode | Powers "Beast Mode" multi-file code generation [researchclaw/cli.py:45-47]() [researchclaw/cli.py:104-111]() |
| **Disk Space** | 500 MB | 2 GB+ | Repository + artifacts per run |
| **Memory** | 4 GB | 16 GB+ | LLM client and experiment execution [config.researchclaw.example.yaml:82-82]() |
| **Network** | Required | Stable connection | LLM API + literature APIs (arXiv, Semantic Scholar) |
| **LLM API Key** | **Required** | OpenAI/Anthropic | Pipeline uses LLM at all 23 stages [config.researchclaw.example.yaml:41-42]() |

**LLM Model Recommendations**: The pipeline quality depends heavily on the model used. GPT-4o or Claude 3.5 Sonnet are recommended as primary models [config.researchclaw.example.yaml:43-43]().

**Sources**: [researchclaw/health.py:61-84](), [researchclaw/cli.py:45-111](), [config.researchclaw.example.yaml:37-84]()

---

## Quick Start Workflow

The complete workflow from installation to final paper involves four main steps. The `QuickStartWizard` can automate the configuration generation process [researchclaw/wizard/quickstart.py:11-12]().

### Workflow Diagram: Installation to First Run

```mermaid
graph TB
    Start["User with research topic"]
    
    subgraph "Step 1: Installation"
        Clone["git clone repository"]
        Venv["python3 -m venv .venv"]
        Activate["source .venv/bin/activate"]
        Install["pip install -e ."]
        OpenCode["researchclaw setup (Optional: Install OpenCode)"]
    end
    
    subgraph "Step 2: Configuration"
        Init["researchclaw init (Creates config.arc.yaml)"]
        Wizard["QuickStartWizard (Interactive setup)"]
        EditLLM["Edit config.arc.yaml:<br/>provider, api_key, primary_model"]
        Validate["researchclaw validate"]
    end
    
    subgraph "Step 3: Execution"
        RunCmd["researchclaw run<br/>--topic 'Research idea'<br/>--auto-approve"]
        Pipeline["23-stage pipeline executes"]
        Stages["Stage 1 to 23"]
    end
    
    subgraph "Step 4: View Results"
        ArtifactDir["artifacts/rc-YYYYMMDD-HHMMSS/"]
        Deliverables["paper.tex, references.bib,<br/>code/, charts/"]
    end
    
    Start --> Clone
    Clone --> Venv
    Venv --> Activate
    Activate --> Install
    Install --> OpenCode
    
    OpenCode --> Init
    Init --> Wizard
    Wizard --> EditLLM
    EditLLM --> Validate
    
    Validate --> RunCmd
    RunCmd --> Pipeline
    Pipeline --> Stages
    Stages --> ArtifactDir
    
    ArtifactDir --> Deliverables
```

**Sources**: [researchclaw/cli.py:150-170](), [researchclaw/wizard/quickstart.py:14-99](), [README.md:91-97]()

---

## Installation

### Basic Installation Steps

```bash
# Clone the repository
git clone https://github.com/aiming-lab/AutoResearchClaw.git
cd AutoResearchClaw

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate       # macOS / Linux

# Install core dependencies
pip install -e .

# Optional: Install OpenCode for complex code generation
researchclaw setup
```

The `pip install -e .` command installs the package in development mode. The `setup` command assists in installing global Node.js tools like `opencode-ai` via `npm` [researchclaw/cli.py:59-64]().

For detailed installation instructions including optional dependencies for specialized domain agents (Biology, Physics, Statistics), see [Installation](#2.1).

**Sources**: [README.md:91-97](), [researchclaw/cli.py:50-77]()

---

## Configuration

### Configuration System Overview

AutoResearchClaw uses a hierarchical configuration system. The `RCConfig` class serves as the root container for specialized sub-configs [researchclaw/config.py:17-22]().

```mermaid
graph TB
    subgraph "Configuration Files"
        ExampleYAML["config.researchclaw.example.yaml"]
        ArcYAML["config.arc.yaml (Recommended)"]
        FallbackYAML["config.yaml (Fallback)"]
    end
    
    subgraph "Code Entities"
        RCConfig["RCConfig (Root)"]
        LlmConfig["LlmConfig (Provider/Model)"]
        ResearchConfig["ResearchConfig (Topic/Quality)"]
        ExperimentConfig["ExperimentConfig (Execution Mode)"]
    end
    
    subgraph "Execution Modes"
        Sandbox["Sandbox Mode (Local)"]
        Docker["Docker Mode (Isolated)"]
        SSH["SSH Remote (GPU Servers)"]
    end
    
    ExampleYAML -.->|"researchclaw init"| ArcYAML
    ArcYAML --> RCConfig
    FallbackYAML --> RCConfig
    
    RCConfig --> LlmConfig
    RCConfig --> ResearchConfig
    RCConfig --> ExperimentConfig
    
    ExperimentConfig --> Sandbox
    ExperimentConfig --> Docker
    ExperimentConfig --> SSH
```

### Minimal Configuration Example

The `llm` and `project` sections are the primary requirements. Use `researchclaw init` to create a local config from the template [researchclaw/cli.py:143-143]():

```yaml
# config.arc.yaml
project:
  name: "my-research"
  mode: "full-auto"

llm:
  provider: "openai-compatible"
  api_key_env: "OPENAI_API_KEY" 
  primary_model: "gpt-4o"
```

The configuration is validated using `researchclaw validate` to ensure all required fields are present [researchclaw/health.py:100-149]() [researchclaw/cli.py:193-193]().

For complete documentation on all configuration sections, see [Configuration System](#2.2).

**Sources**: [config.researchclaw.example.yaml:1-62](), [researchclaw/health.py:100-149](), [researchclaw/wizard/quickstart.py:23-85]()

---

## Running Your First Pipeline

### Basic Execution

To start a fully autonomous run, use the `run` command. By default, the system respects "Human-in-the-Loop" (HITL) gates at stages 5, 9, and 20 [config.researchclaw.example.yaml:64-64](). Use `--auto-approve` to bypass these for a zero-touch run [researchclaw/cli.py:165-165]().

```bash
# Start a new run
researchclaw run --topic "Impact of LLMs on Software Engineering" --auto-approve

# Run in Co-Pilot mode for interactive guidance
researchclaw run --topic "Your idea" --mode co-pilot
```

### CLI Commands

The `researchclaw` CLI provides several utilities for managing the research lifecycle [researchclaw/cli.py:1-24]():

| Command | Purpose |
|---------|---------|
| `run` | Execute the 23-stage research pipeline [researchclaw/cli.py:156-156]() |
| `validate` | Verify config structure and syntax [researchclaw/cli.py:185-185]() |
| `doctor` | Comprehensive environment check (Python, YAML, LLM connectivity) [researchclaw/cli.py:23-23]() |
| `init` | Initialize a local `config.arc.yaml` from the example template [researchclaw/cli.py:143-143]() |

For a full list of commands and flags, see [Command-Line Interface](#2.3).

**Sources**: [researchclaw/cli.py:156-209](), [config.researchclaw.example.yaml:64-67](), [README.md:91-97]()

---

## Viewing Results

### Output Artifacts

AutoResearchClaw generates a timestamped directory for every run (e.g., `rc-20260519-120000-abcd12`) [researchclaw/cli.py:150-153](). Key deliverables are consolidated in the output directory:

- `paper.tex`: Conference-ready LaTeX targeting formats like NeurIPS, ICLR, or ICML [config.researchclaw.example.yaml:82-85]().
- `references.bib`: BibTeX references collected during literature discovery.
- `code/`: The experiment code generated by `CodeAgent` or `OpenCode` [config.researchclaw.example.yaml:110-120]().
- `charts/`: Visualizations generated by the `figure_agent` [config.researchclaw.example.yaml:178-195]().

### Stage Execution Flow

The pipeline progresses through distinct phases, moving from ideation to final verification.

```mermaid
graph LR
    subgraph "Scoping & Discovery"
        S1["Stage 1: Topic Init"] --> S6["Stage 6: Knowledge Ext"]
    end
    subgraph "Synthesis & Design"
        S7["Stage 7: Synthesis"] --> S9["Stage 9: Design Gate"]
    end
    subgraph "Execution & Decision"
        S10["Stage 10: Code Gen"] --> S13["Stage 13: Refinement"]
        S13 --> S15["Stage 15: Decision"]
    end
    subgraph "Writing & Finalization"
        S16["Stage 16: Outline"] --> S23["Stage 23: Citation Verify"]
    end
    
    S6 --> S7
    S9 --> S10
    S15 --> S16
```

**Sources**: [researchclaw/cli.py:150-153](), [config.researchclaw.example.yaml:64-64](), [config.researchclaw.example.yaml:178-195]()

---

## Next Steps

1. **Detailed Installation**: Review [Installation](#2.1) for Docker and specialized domain agents.
2. **Configuration Deep Dive**: Customize your pipeline in the [Configuration System](#2.2).
3. **Command Reference**: Learn advanced flags in the [Command-Line Interface](#2.3).
4. **Understand the Pipeline**: See [The 23-Stage Pipeline](#3) to learn how the system handles literature, experiments, and writing.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/data/dataset_registry.yaml](researchclaw/data/dataset_registry.yaml)
- [researchclaw/docker/Dockerfile](researchclaw/docker/Dockerfile)
- [researchclaw/docker/entrypoint.sh](researchclaw/docker/entrypoint.sh)
- [researchclaw/health.py](researchclaw/health.py)
- [researchclaw/wizard/quickstart.py](researchclaw/wizard/quickstart.py)
- [tests/test_rc_health.py](tests/test_rc_health.py)

</details>



This page provides detailed instructions for installing AutoResearchClaw and its dependencies. The installation process includes cloning the repository, setting up a Python virtual environment, installing dependencies, and verifying the environment using built-in diagnostic tools.

For configuration after installation, see [Configuration System](2.2). For running your first pipeline, see [Command-Line Interface](2.3).

---

## System Requirements

AutoResearchClaw requires specific system resources and software dependencies to function correctly. The requirements vary based on the intended experiment execution mode (local, sandbox, docker, or remote).

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **Operating System** | macOS / Linux / WSL2 | Linux (Ubuntu 22.04+) | Windows requires WSL2 |
| **Python** | 3.11+ | 3.11 or 3.12 | [README.md:26-26](), [researchclaw/health.py:61-84]() |
| **Disk Space** | 100 MB | 5 GB+ | Includes repo + Docker images + artifacts |
| **RAM** | 8 GB | 16 GB+ | For experiment execution |
| **GPU** | Not required | NVIDIA GPU (8GB+ VRAM) | Required for CUDA-based experiments [researchclaw/docker/Dockerfile:3-3]() |
| **Network** | Required | Stable connection | For LLM API and literature search |

**Sources:** [README.md:26-26](), [researchclaw/health.py:61-84](), [researchclaw/docker/Dockerfile:3-26]()

---

## Installation Methods

AutoResearchClaw supports three installation methods: automated via OpenClaw, interactive via the QuickStart Wizard, and manual via CLI.

### Installation Data Flow

This diagram bridges the natural language installation request to the underlying code entities responsible for setup and verification.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserReq["'Research X' via OpenClaw"]
        ManualReq["'pip install -e .' via Terminal"]
        WizardReq["'researchclaw setup'"]
    end

    subgraph "CodeEntitySpaceSetup" ["Code Entity Space: Setup"]
        PyProj["pyproject.toml<br/>(Dependencies & Scripts)"]
        QuickStart["researchclaw.wizard.quickstart:QuickStartWizard<br/>(Interactive Config)"]
        CLI_Entry["researchclaw.cli:main<br/>(Entry Point)"]
    end

    subgraph "CodeEntitySpaceVerification" ["Code Entity Space: Verification"]
        HealthCheck["researchclaw.health:CheckResult<br/>(Diagnostic Logic)"]
        DocReport["researchclaw.health:DoctorReport<br/>(System Status)"]
    end

    UserReq -->|"triggers"| PyProj
    ManualReq -->|"executes"| PyProj
    WizardReq -->|"launches"| QuickStart
    PyProj -->|"registers"| CLI_Entry
    
    CLI_Entry -->|"calls 'doctor'"| HealthCheck
    HealthCheck -->|"aggregates to"| DocReport
```

**Sources:** [README.md:91-97](), [researchclaw/health.py:26-39](), [researchclaw/wizard/quickstart.py:11-16]()

---

## Method 1: Automated Installation via OpenClaw

If you use OpenClaw, you do not need to manually clone or install.

1. **Share the URL**: Provide `https://github.com/aiming-lab/AutoResearchClaw` to OpenClaw.
2. **Command**: Say *"Research the application of GNNs in drug discovery"*.
3. **Automation**: OpenClaw will clone the repository, create a venv, and run `pip install -e .` [README.md:10-10]().

---

## Method 2: Interactive QuickStart

For users who want a guided setup of their research project and environment.

```bash
pip install -e .
researchclaw setup
```

The `QuickStartWizard` [researchclaw/wizard/quickstart.py:11-12]() will guide you through:
- **Project naming**: Defaulting to `my-research` [researchclaw/wizard/quickstart.py:24-25]().
- **Domain Selection**: Choosing from `cv`, `nlp`, `rl`, `ml`, or `ai4science` [researchclaw/wizard/quickstart.py:35-38]().
- **Experiment Mode**: Selecting `simulated`, `docker`, or `sandbox` [researchclaw/wizard/quickstart.py:44-49]().
- **LLM Configuration**: Setting up `openai-compatible` or `acp` providers [researchclaw/wizard/quickstart.py:62-67]().

**Sources:** [researchclaw/wizard/quickstart.py:11-99]()

---

## Method 3: Manual Installation

### Step-by-Step Process

#### 1. Clone and Environment Setup
```bash
git clone https://github.com/aiming-lab/AutoResearchClaw.git
cd AutoResearchClaw

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate
```

#### 2. Install Package
```bash
# Core installation
pip install -e .
```

#### 3. Docker Environment (Optional but Recommended)
For secure and reproducible experiments, build the provided Docker image:
```bash
docker build -t researchclaw/experiment:latest researchclaw/docker/
```
The `Dockerfile` includes a full ML stack (PyTorch, Transformers, Datasets) [researchclaw/docker/Dockerfile:20-42]() and pre-caches standard datasets like CIFAR-10 and MNIST in `/opt/datasets` [researchclaw/docker/Dockerfile:45-52]().

**Sources:** [README.md:91-97](), [researchclaw/docker/Dockerfile:1-68]()

---

## Environment Verification

The installation includes a diagnostic suite to ensure the system is ready for autonomous research.

### The `doctor` Command
The `researchclaw doctor` command (mapped to `researchclaw.health:CheckResult`) validates the following:
1. **Python Version**: Ensures >= 3.11 [researchclaw/health.py:61-84]().
2. **Dependencies**: Verifies `PyYAML` and other critical imports [researchclaw/health.py:87-97]().
3. **Config Validity**: Validates the `config.yaml` structure [researchclaw/health.py:100-149]().
4. **LLM Connectivity**: Probes the configured `base_url` for reachability [researchclaw/health.py:164-185]().
5. **API Key/Models**: Verifies the API key and availability of the primary and fallback models [researchclaw/health.py:246-285]().

### LLM Health Check Logic
The health system ensures the LLM provider is compatible and reachable before the pipeline starts.

```mermaid
graph TD
    subgraph "ResearchClawHealth" ["researchclaw.health"]
        CheckLLM["check_llm_connectivity()"]
        CheckKey["check_api_key_valid()"]
        CheckModel["check_model_chain()"]
        
        CheckLLM -->|"Success"| CheckKey
        CheckKey -->|"Success"| CheckModel
        
        subgraph "ConnectivityFallback" ["Connectivity Fallback"]
            ProbeModels["HEAD /models"]
            ProbeChat["GET /chat/completions"]
            ProbeModels -->|"404/405"| ProbeChat
        end
    end

    CheckLLM --- ProbeModels
    CheckModel --> Result["DoctorReport"]
```

**Sources:** [researchclaw/health.py:164-217](), [researchclaw/health.py:246-310]()

---

## Troubleshooting

| Command | Purpose | Source |
|---------|---------|--------|
| `researchclaw validate` | Checks `config.yaml` for syntax and missing keys. | [researchclaw/health.py:100-149]() |
| `researchclaw doctor` | Checks Python, LLM connectivity, and model availability. | [researchclaw/health.py:35-58]() |

**Common Errors:**
- **Unsupported Python**: AutoResearchClaw requires Python 3.11 or newer. If `doctor` fails this check, update your environment [researchclaw/health.py:76-84]().
- **LLM 404/405**: Some providers do not support the `/models` endpoint; the system automatically attempts a fallback probe to `/chat/completions` [researchclaw/health.py:186-217]().
- **Docker Network Denied**: If using `setup_only` network policy, ensure the container has `NET_ADMIN` capabilities to allow `iptables` or `ip route` modifications [researchclaw/docker/entrypoint.sh:41-51]().

**Sources:** [researchclaw/health.py:61-84](), [researchclaw/health.py:186-217](), [researchclaw/docker/entrypoint.sh:41-51]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/config.py](researchclaw/config.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)

</details>



## Purpose and Scope

The Configuration System provides centralized control over all aspects of AutoResearchClaw's behavior through a structured YAML configuration file. This system defines how the 23-stage pipeline executes, which LLM providers to use, experiment execution modes, security policies, and output formatting. All configuration is loaded into the `RCConfig` dataclass hierarchy and validated before pipeline execution begins. [researchclaw/config.py:1-257](), [config.researchclaw.example.yaml:1-213]()

The system supports multiple execution environments (sandbox, docker, ssh_remote, colab_drive) and integrates with specialized multi-agent subsystems for code generation, benchmarking, and visualization. [researchclaw/config.py:98-108](), [config.researchclaw.example.yaml:68-186]()

---

## Configuration Sources and File Locations

The configuration system loads settings from two primary sources that are merged during initialization.

### Configuration File Discovery

```mermaid
graph TB
    subgraph "InputSources [Code Entity: researchclaw/cli.py]"
        CLI["researchclaw run --config PATH"]
        DefaultSearch["Default Search Order:<br/>1. config.arc.yaml<br/>2. config.yaml"]
        Example["Template:<br/>config.researchclaw.example.yaml"]
    end

    subgraph "Processing [Code Entity: researchclaw/config.py]"
        Resolve["resolve_config_path()"]
        LoadYAML["RCConfig.load(path)"]
        Parse["yaml.safe_load()"]
        Validate["validate_config()"]
        BuildConfig["RCConfig.from_dict()"]
    end
    
    CLI --> Resolve
    DefaultSearch --> Resolve
    Example -->|"researchclaw init"| Resolve
    
    Resolve --> LoadYAML
    LoadYAML --> Parse
    Parse --> Validate
    Validate --> BuildConfig
    
    EnvVars["Environment Variables<br/>e.g., OPENAI_API_KEY"] -.->|"Referenced via<br/>api_key_env"| BuildConfig
    
    BuildConfig --> FinalConfig["RCConfig instance"]
```

**Configuration File Loading Process**

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `resolve_config_path(explicit)` | Finds the first existing config file in the search order defined in `CONFIG_SEARCH_ORDER`. [researchclaw/config.py:16](), [researchclaw/config.py:68-77]() |
| 2 | `RCConfig.load(path)` | Entry point for loading configuration from a file, typically called by `cmd_run`. [researchclaw/cli.py:175-177](), [researchclaw/config.py:354-371]() |
| 3 | `validate_config(data)` | Validates required fields, enums, and directory structures. [researchclaw/config.py:373-441]() |
| 4 | `RCConfig.from_dict(data)` | Builds the typed `RCConfig` object hierarchy using helper `_get_by_path`. [researchclaw/config.py:272-352]() |

**Sources:** [researchclaw/config.py:14-17](), [researchclaw/config.py:68-77](), [researchclaw/config.py:272-441](), [researchclaw/cli.py:129-147]()

---

## RCConfig Structure and Dataclass Hierarchy

The configuration system uses frozen dataclasses for immutability and type safety. All configuration objects are organized hierarchically within the root `RCConfig` class.

### Core RCConfig Class Diagram

```mermaid
classDiagram
    class RCConfig {
        +ProjectConfig project
        +ResearchConfig research
        +RuntimeConfig runtime
        +NotificationsConfig notifications
        +KnowledgeBaseConfig knowledge_base
        +OpenClawBridgeConfig openclaw_bridge
        +LlmConfig llm
        +SecurityConfig security
        +ExperimentConfig experiment
        +PromptsConfig prompts
    }
    
    class ProjectConfig {
        +str name
        +str mode
        +str profile
    }
    
    class ResearchConfig {
        +str topic
        +tuple domains
        +int daily_paper_count
        +float quality_threshold
        +bool graceful_degradation
    }
    
    class LlmConfig {
        +str provider
        +str base_url
        +str api_key_env
        +str primary_model
        +AcpConfig acp
    }
    
    class ExperimentConfig {
        +str mode
        +int time_budget_sec
        +SandboxConfig sandbox
        +DockerSandboxConfig docker
        +SshRemoteConfig ssh_remote
        +ColabDriveConfig colab_drive
        +AgenticConfig opencode
        +FigureAgentConfig figure_agent
    }
    
    RCConfig --> ProjectConfig
    RCConfig --> ResearchConfig
    RCConfig --> LlmConfig
    RCConfig --> ExperimentConfig
```

**Core Configuration Classes**

| Class | Lines | Purpose |
|-------|-------|---------|
| `RCConfig` | [researchclaw/config.py:255-270]() | Root configuration container. |
| `ProjectConfig` | [researchclaw/config.py:133-137]() | Project identity, execution mode, and optional domain `profile` override. |
| `ResearchConfig` | [researchclaw/config.py:140-146]() | Research topic, domains, and `graceful_degradation` flag. |
| `LlmConfig` | [researchclaw/config.py:194-206]() | LLM provider settings including `AcpConfig` and `s2_api_key`. |
| `ExperimentConfig` | [researchclaw/config.py:271-285]() | Master experiment settings including `mode`, `time_budget_sec`, and `max_iterations`. |
| `SecurityConfig` | [researchclaw/config.py:209-213]() | Defines `hitl_required_stages` (default 5, 9, 20) and logging redaction. |

**Sources:** [researchclaw/config.py:133-285]()

---

## Configuration Sections

### Project Section
Controls project identity and automation level.
*   **Modes:** `docs-first` (default), `semi-auto`, `full-auto`. [researchclaw/config.py:96]()
*   **Profile:** A `profile` string can be used to force a specific domain adaptation profile (e.g., "ml", "physics"), bypassing auto-detection. [researchclaw/config.py:136](), [researchclaw/cli.py:182-187]()

### Research Section
Defines the core research goal and constraints.
*   **Topic:** The primary research idea. [researchclaw/config.py:141]()
*   **Graceful Degradation:** If `True`, the pipeline attempts to continue after non-critical stage failures. [researchclaw/config.py:145]()

### LLM Section
AutoResearchClaw supports various providers including `openai-compatible`, `anthropic`, and `minimax`. [config.researchclaw.example.yaml:38-52]()

```yaml
llm:
  provider: "openai-compatible"
  base_url: "https://api.openai.com/v1"
  wire_api: "chat_completions"
  api_key_env: "OPENAI_API_KEY"
  primary_model: "gpt-4o"
  fallback_models: ["gpt-4o-mini"]
  acp:
    agent: "claude"
    session_name: "researchclaw"
```

**ACP (Agent Client Protocol):**
Configures integration with external coding agents like Claude Code. Includes settings for `acpx_command`, `session_name`, and `timeout_sec`. [researchclaw/config.py:183-191]()

---

### Experiment Section
Determines how generated research code is executed.

| Mode | Description | Configuration Class |
|------|-------------|---------------------|
| `simulated` | No execution; uses formulas for fake data (debugging only). [config.researchclaw.example.yaml:72]() | N/A |
| `sandbox` | Local execution with AST import whitelisting and memory limits. [researchclaw/config.py:216-229]() | `SandboxConfig` |
| `docker` | Containerized execution with resource limits, GPU support, and network policies. [researchclaw/config.py:262-270]() | `DockerSandboxConfig` |
| `ssh_remote` | Execution on remote GPU servers via SSH, optionally within Docker. [researchclaw/config.py:232-249]() | `SshRemoteConfig` |
| `colab_drive` | Asynchronous execution via Google Drive polling for Colab environments. [researchclaw/config.py:252-259]() | `ColabDriveConfig` |
| `collider_agent` | Specialized physics experiment mode using Claude Code + Magnus. [researchclaw/config.py:105]() | N/A |

**Network Policies (Docker):**
Valid values are `none`, `setup_only`, `pip_only`, and `full`. The system defaults to `setup_only` to allow dependency installation while preventing data leakage during experiment runtime. [researchclaw/config.py:29-44](), [researchclaw/config.py:269]()

---

## Validation System

The `validate_config` function performs deep validation of the configuration dictionary before it is converted to dataclasses.

### Validation Logic Flow

```mermaid
graph TD
    Start["validate_config(data) [Code: researchclaw/config.py:373]"] --> Req["Check REQUIRED_FIELDS"]
    Req --> ProjectMode["Check project.mode in PROJECT_MODES"]
    ProjectMode --> KB["Check knowledge_base.backend in KB_BACKENDS"]
    KB --> HITL["Check security.hitl_required_stages (1-23)"]
    HITL --> ExpMode["Check experiment.mode in EXPERIMENT_MODES"]
    ExpMode --> NetPol["Check docker.network_policy in _VALID_NETWORK_POLICIES"]
    NetPol --> PathCheck["If check_paths: Verify KB_SUBDIRS exist"]
    PathCheck --> End["Return ValidationResult"]
```

**Key Validation Constraints:**
*   **Required Fields:** Includes `project.name`, `research.topic`, `llm.base_url`, and `knowledge_base.root`. [researchclaw/config.py:79-87]()
*   **HITL Stages:** Security stages (default: 5, 9, 20) must be valid integers within the 23-stage pipeline. [researchclaw/config.py:421-426]()
*   **KB Structure:** The system verifies the existence of subdirectories: `questions`, `literature`, `experiments`, `findings`, `decisions`, `reviews`. [researchclaw/config.py:88-95]()
*   **Floating Point Safety:** The system rejects `NaN` or `Inf` values produced by YAML parsing for metrics and thresholds via `_safe_float`. [researchclaw/config.py:47-62]()

**Sources:** [researchclaw/config.py:373-441](), [tests/test_rc_cli.py:83-102]()

---

## Data Flow: From YAML to Runtime

The configuration follows a strict transformation path to ensure runtime stability.

1.  **Resolution:** `resolve_config_path` locates `config.arc.yaml` or `config.yaml`. [researchclaw/config.py:68-77]()
2.  **Parsing:** `yaml.safe_load` converts the file to a Python dictionary. [researchclaw/config.py:359]()
3.  **Validation:** `validate_config` checks for missing fields or invalid enums. [researchclaw/config.py:373]()
4.  **Instantiation:** `RCConfig.from_dict` recursively builds the dataclass tree. [researchclaw/config.py:272-352]()
5.  **Access:** The resulting `RCConfig` object is used by `cmd_run` to initialize the LLM client, set domain profiles, and configure the pipeline execution context. [researchclaw/cli.py:175-204]()

**Sources:** [researchclaw/config.py:272-371](), [researchclaw/cli.py:156-204]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [researchclaw/cli.py](researchclaw/cli.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_opencode_bridge.py](tests/test_opencode_bridge.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)

</details>



## Purpose and Scope

This page documents the `researchclaw` command-line interface (CLI), which provides the primary user-facing interface for managing and executing the 23-stage autonomous research pipeline. The CLI handles environment setup, configuration validation, pipeline execution (including resume logic), interactive setup wizards, and system diagnostics.

The CLI is implemented as a modular command dispatcher in `researchclaw/cli.py` [researchclaw/cli.py:1-442](), leveraging `argparse` for argument parsing and `RCConfig` for configuration management [researchclaw/cli.py:175-177]().

---

## CLI Command Structure

The `researchclaw` CLI is organized into several subcommands, each mapping to specific backend logic.

### Command Overview

| Command | Purpose | Implementation Entity |
|---------|---------|-----------------------|
| `setup` | Installs external dependencies like OpenCode. | `_install_opencode` [researchclaw/cli.py:50-77]() |
| `init` | Bootstraps `config.yaml` using an interactive wizard. | `QuickStartWizard.run_interactive` [researchclaw/wizard/quickstart.py:14-99]() |
| `run` | Executes the research pipeline. | `cmd_run` [researchclaw/cli.py:156-234]() |
| `validate` | Checks configuration for schema and path errors. | `cmd_validate` [researchclaw/cli.py:318-341]() |
| `doctor` | Diagnoses environment and LLM health. | `run_doctor` [researchclaw/health.py:23-23]() |
| `report` | Generates summaries of previous research runs. | `cmd_report` [researchclaw/cli.py:355-362]() |

**Architecture Diagram: CLI Command Dispatch**

```mermaid
graph TB
    User["User Terminal"]
    Main["researchclaw.cli:main()"]
    ArgParse["argparse.ArgumentParser"]
    
    subgraph Commands ["CLI Commands"]
        CmdSetup["cmd_setup()"]
        CmdInit["cmd_init()"]
        CmdRun["cmd_run()"]
        CmdValidate["cmd_validate()"]
        CmdDoctor["cmd_doctor()"]
    end
    
    subgraph Backend ["Code Entities"]
        Sub_OpenCode["_install_opencode()"]
        Sub_Wizard["QuickStartWizard:run_interactive()"]
        Sub_RCConfig["RCConfig:load()"]
        Sub_Exec["pipeline.runner:execute_pipeline()"]
        Sub_Health["health:run_doctor()"]
    end
    
    User -->|"researchclaw [command]"| Main
    Main --> ArgParse
    ArgParse -->|"setup"| CmdSetup
    ArgParse -->|"init"| CmdInit
    ArgParse -->|"run"| CmdRun
    ArgParse -->|"validate"| CmdValidate
    ArgParse -->|"doctor"| CmdDoctor
    
    CmdSetup --> Sub_OpenCode
    CmdInit --> Sub_Wizard
    CmdRun --> Sub_RCConfig
    CmdRun --> Sub_Exec
    CmdDoctor --> Sub_Health
```

**Sources:** [researchclaw/cli.py:375-442](), [researchclaw/cli.py:156-234](), [researchclaw/wizard/quickstart.py:11-16]()

---

## The `run` Command

The `run` command is the primary entry point for research execution. It initializes the environment, performs preflight checks, and hands off control to the pipeline runner.

### Syntax
```bash
researchclaw run [OPTIONS]
```

### Key Options and Behavior

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--topic` | `str` | (config) | Overrides the research topic in `config.yaml`. [researchclaw/cli.py:161-161]() |
| `--mode` | `str` | `None` | Sets HITL mode (e.g., `co-pilot`, `full-auto`). [researchclaw/cli.py:171-171]() |
| `--auto-approve` | `bool` | `False` | Automatically passes gate stages (5, 9, 20). [researchclaw/cli.py:165-165]() |
| `--resume` | `bool` | `False` | Finds the latest run directory for the topic and resumes from checkpoint. [researchclaw/cli.py:168-168]() |
| `--from-stage` | `str` | `None` | Starts from a specific stage name (e.g., `PAPER_OUTLINE`). [researchclaw/cli.py:163-163]() |
| `--profile` | `str` | `None` | Overrides the domain profile (e.g., `physics`, `biology`). [researchclaw/cli.py:174-174]() |
| `--incremental-experiment` | `bool` | `False` | Forces incremental mode for the experiment agent. [researchclaw/cli.py:166-166]() |
| `--no-graceful-degradation` | `bool` | `False` | Disables fallback mechanisms on stage failure. [researchclaw/cli.py:170-170]() |

### Run ID and Directory Resolution
Every run generates a unique ID using the format: `rc-YYYYMMDD-HHMMSS-[topic_hash]` [researchclaw/cli.py:150-153]().
- **New Run**: Generates a fresh ID and creates a directory in the output path.
- **Resume Logic**: If `--resume` is active, the CLI attempts to load the state via `read_checkpoint` from the existing output directory [researchclaw/cli.py:213-214]().

**Data Flow: Run Initialization**

```mermaid
graph LR
    Input["CLI Args: --topic, --resume"]
    Resolve["_resolve_config_or_exit()"]
    Load["RCConfig:load()"]
    
    subgraph DirLogic ["Directory & ID Resolution"]
        GenID["_generate_run_id()"]
        CheckResume["resume flag set?"]
        LoadCP["pipeline.runner:read_checkpoint()"]
    end
    
    Runner["pipeline.runner:execute_pipeline()"]
    
    Input --> Resolve
    Resolve --> Load
    Load --> DirLogic
    DirLogic --> Runner
```

**Sources:** [researchclaw/cli.py:150-153](), [researchclaw/cli.py:156-234](), [tests/test_rc_cli.py:59-63]()

---

## The `setup` and `init` Commands

### Environment Setup (`setup`)
ResearchClaw supports "Beast Mode" for code generation via OpenCode. The `setup` command:
1. Checks for `npm` availability [researchclaw/cli.py:45-47]().
2. Attempts to install `opencode-ai` globally via `npm i -g` [researchclaw/cli.py:58-61]().
3. Validates the installation by running `opencode --version` [researchclaw/cli.py:30-42]().

### Project Initialization (`init`)
The `init` command triggers the `QuickStartWizard` [researchclaw/wizard/quickstart.py:11-12](). This interactive process guides the user through:
- **Project Metadata**: Name and research topic [researchclaw/wizard/quickstart.py:24-28]().
- **Domain Selection**: e.g., `cv`, `nlp`, `ai4science` [researchclaw/wizard/quickstart.py:35-41]().
- **Experiment Mode**: Choosing between `sandbox`, `docker`, or `simulated` [researchclaw/wizard/quickstart.py:44-49]().
- **LLM Configuration**: Provider, base URL, and model names [researchclaw/wizard/quickstart.py:61-77]().

**Sources:** [researchclaw/cli.py:50-127](), [researchclaw/wizard/quickstart.py:11-99]()

---

## Validation and Diagnostics

### `validate` Command
Ensures the configuration adheres to the system requirements before execution. It uses `RCConfig.load` with `check_paths=True` by default to verify that directories like the `knowledge_base.root` exist and are writable [researchclaw/cli.py:318-341]().

### `doctor` Command
The `doctor` system performs a comprehensive health check:
1. **Dependency Verification**: Checks for Python packages and external tools like `npm` or `docker` [researchclaw/cli.py:45-47]().
2. **LLM Connectivity**: Tests the primary and fallback models [researchclaw/health.py:23-23]().
3. **Environment Report**: Outputs a summary to the console and optionally writes a JSON report for debugging via `write_doctor_report` [researchclaw/cli.py:23-23]().

**Sources:** [researchclaw/cli.py:318-352](), [researchclaw/health.py:23-23]()

---

## Command-to-Code Mapping Summary

| User Intent | CLI Command | Primary Code Entity |
| :--- | :--- | :--- |
| Start research from scratch | `run --topic "..."` | `pipeline.runner:execute_pipeline` |
| Resume a paused/failed run | `run --resume` | `pipeline.runner:read_checkpoint` |
| Initialize new config | `init` | `wizard.quickstart:QuickStartWizard` |
| Install coding agents | `setup` | `cli:_install_opencode` |
| Verify configuration | `validate` | `config:RCConfig.load` |
| Fix environment issues | `doctor` | `health:run_doctor` |

**Sources:** [researchclaw/cli.py:156-352](), [researchclaw/wizard/quickstart.py:11-16](), [researchclaw/health.py:23-23]()

---

# Page: The 23-Stage Pipeline

# The 23-Stage Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/pipeline/stage_impls/_execution.py](researchclaw/pipeline/stage_impls/_execution.py)
- [researchclaw/pipeline/stage_impls/_review_publish.py](researchclaw/pipeline/stage_impls/_review_publish.py)
- [researchclaw/pipeline/stages.py](researchclaw/pipeline/stages.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_fabrication_guards.py](tests/test_fabrication_guards.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This document provides a comprehensive technical overview of AutoResearchClaw's core 23-stage pipeline architecture. The pipeline transforms a research topic into a complete academic paper through eight distinct phases, each containing multiple stages with defined inputs, outputs, and execution contracts.

For detailed implementation of individual stages within each phase, see child pages:
- [Phase A-B: Research Scoping and Literature Discovery](#3.1) — Detailed documentation of stages 1-6: topic initialization, problem decomposition, search strategy, literature collection, screening, and knowledge extraction.
- [Phase C: Knowledge Synthesis](#3.2) — Documentation of stages 7-8: synthesis and hypothesis generation with multi-agent debate.
- [Phase D: Experiment Design](#3.3) — Documentation of stages 9-11: experiment design gate, hardware-aware code generation, and resource planning.
- [Phase E: Experiment Execution](#3.4) — Documentation of stages 12-13: experiment execution in sandbox and iterative self-healing refinement loop.
- [Phase F: Analysis and Decision](#3.5) — Documentation of stages 14-15: multi-agent result analysis and autonomous research decision (PROCEED/PIVOT/REFINE).
- [Phase G: Paper Writing](#3.6) — Documentation of stages 16-19: paper outline, multi-section drafting, peer review, and revision.
- [Phase H: Finalization](#3.7) — Documentation of stages 20-23: quality gate, knowledge archive, LaTeX export, and citation verification.

For the underlying stage execution system and contracts, see [Stage Execution System](#4). For configuration of pipeline behavior, see [Configuration System](#2.2).

## Architecture Overview

The pipeline is implemented as a sequential execution state machine with conditional branching and loop-back capabilities. Each stage is represented by the `Stage` enum ([researchclaw/pipeline/stages.py:22-63]()) and executed by dedicated functions imported into the `executor.py` module ([researchclaw/pipeline/executor.py:103-192]()).

**Key Architectural Properties:**

| Property | Description |
|----------|-------------|
| **Total Stages** | 23 stages organized into 8 phases ([researchclaw/pipeline/stages.py:151-180]()) |
| **Gate Stages** | 3 human-in-the-loop checkpoints: Stages 5, 9, and 20 ([researchclaw/pipeline/stages.py:109-115]()) |
| **Decision Points** | 1 autonomous decision point (Stage 15) enabling PIVOT/REFINE/PROCEED ([researchclaw/pipeline/stages.py:129-132]()) |
| **Loop Mechanisms** | Iterative refinement (Stage 13), decision-driven rollbacks (Stage 15) |
| **Execution Model** | Sequential with state persistence via `checkpoint.json` ([researchclaw/pipeline/runner.py:78-108]()) |
| **Failure Handling** | Contract validation and non-critical stage skipping ([researchclaw/pipeline/stages.py:139-146]()) |

**Sources:** [researchclaw/pipeline/stages.py:22-180](), [researchclaw/pipeline/executor.py:103-192](), [researchclaw/pipeline/runner.py:78-108]()

---

## Pipeline Flow Diagram

This diagram illustrates the transition logic managed by `execute_pipeline` in `runner.py` and the specific stage implementations.

```mermaid
graph TB
    subgraph PhaseA["Phase A: Research Scoping"]
        S1["Stage 1: TOPIC_INIT<br/>_execute_topic_init()"]
        S2["Stage 2: PROBLEM_DECOMPOSE<br/>_execute_problem_decompose()"]
    end
    
    subgraph PhaseB["Phase B: Literature Discovery"]
        S3["Stage 3: SEARCH_STRATEGY<br/>_execute_search_strategy()"]
        S4["Stage 4: LITERATURE_COLLECT<br/>_execute_literature_collect()"]
        S5["Stage 5: LITERATURE_SCREEN<br/>_execute_literature_screen()<br/>🚪 GATE"]
        S6["Stage 6: KNOWLEDGE_EXTRACT<br/>_execute_knowledge_extract()"]
    end
    
    subgraph PhaseC["Phase C: Knowledge Synthesis"]
        S7["Stage 7: SYNTHESIS<br/>_execute_synthesis()"]
        S8["Stage 8: HYPOTHESIS_GEN<br/>_execute_hypothesis_gen()"]
    end
    
    subgraph PhaseD["Phase D: Experiment Design"]
        S9["Stage 9: EXPERIMENT_DESIGN<br/>_execute_experiment_design()<br/>🚪 GATE"]
        S10["Stage 10: CODE_GENERATION<br/>_execute_code_generation()"]
        S11["Stage 11: RESOURCE_PLANNING<br/>_execute_resource_planning()"]
    end
    
    subgraph PhaseE["Phase E: Experiment Execution"]
        S12["Stage 12: EXPERIMENT_RUN<br/>_execute_experiment_run()"]
        S13["Stage 13: ITERATIVE_REFINE<br/>_execute_iterative_refine()"]
    end
    
    subgraph PhaseF["Phase F: Analysis & Decision"]
        S14["Stage 14: RESULT_ANALYSIS<br/>_execute_result_analysis()"]
        S15["Stage 15: RESEARCH_DECISION<br/>_execute_research_decision()"]
    end
    
    subgraph PhaseG["Phase G: Paper Writing"]
        S16["Stage 16: PAPER_OUTLINE<br/>_execute_paper_outline()"]
        S17["Stage 17: PAPER_DRAFT<br/>_execute_paper_draft()"]
        S18["Stage 18: PEER_REVIEW<br/>_execute_peer_review()"]
        S19["Stage 19: PAPER_REVISION<br/>_execute_paper_revision()"]
    end
    
    subgraph PhaseH["Phase H: Finalization"]
        S20["Stage 20: QUALITY_GATE<br/>_execute_quality_gate()<br/>🚪 GATE"]
        S21["Stage 21: KNOWLEDGE_ARCHIVE<br/>_execute_knowledge_archive()"]
        S22["Stage 22: EXPORT_PUBLISH<br/>_execute_export_publish()"]
        S23["Stage 23: CITATION_VERIFY<br/>_execute_citation_verify()"]
    end
    
    Start(["Topic Input"]) --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 -->|Approve| S6
    S5 -->|Reject| S4
    S6 --> S7
    S7 --> S8
    S8 --> S9
    S9 -->|Approve| S10
    S9 -->|Reject| S8
    S10 --> S11
    S11 --> S12
    S12 --> S13
    S13 --> S14
    S14 --> S15
    S15 -->|PROCEED| S16
    S15 -->|PIVOT| S8
    S15 -->|REFINE| S13
    S16 --> S17
    S17 --> S18
    S18 --> S19
    S19 --> S20
    S20 -->|Approve| S21
    S20 -->|Reject| S16
    S21 --> S22
    S22 --> S23
    S23 --> End(["Deliverables"])
    
    classDef gateStyle stroke-width:3px
    class S5,S9,S20 gateStyle
```

**Sources:** [researchclaw/pipeline/stages.py:93-134](), [researchclaw/pipeline/executor.py:103-192](), [researchclaw/pipeline/runner.py:18-26]()

---

## Stage Execution Model

Each stage is executed by the `execute_stage` function in `executor.py`, which returns a `StageResult` dataclass.

### StageResult Data Structure

The `StageResult` is the primary communication vehicle between the `PipelineRunner` and individual executors.

```python
@dataclass(frozen=True)
class StageResult:
    stage: Stage              # Stage enum value
    status: StageStatus       # DONE, FAILED, BLOCKED_APPROVAL, etc.
    artifacts: tuple[str, ...] # Output filenames produced
    error: str | None = None   # Error message if FAILED
    decision: str = "proceed"  # Navigation instruction (proceed/pivot/refine)
    evidence_refs: tuple[str, ...] = () # Pointers to supporting data
```

**Sources:** [researchclaw/pipeline/_helpers.py:64-64](), [researchclaw/pipeline/executor.py:64-64]()

### Stage Implementation Pattern

Each stage function follows a standard pattern to allow the `executor.py` to dispatch calls dynamically. For example, Stage 18 (Peer Review) implementation:

```python
def _execute_peer_review(
    stage_dir: Path,      # Output directory for this specific stage
    run_dir: Path,        # Root directory containing all stages for this run
    config: RCConfig,     # Global configuration object
    adapters: AdapterBundle,  # Optional bridge adapters
    *,
    llm: LLMClient | None = None,  # LLM client instance
    prompts: PromptManager | None = None  # Prompt template registry
) -> StageResult:
    # 1. Read prior artifacts (e.g., paper_draft.md)
    # 2. Render prompt via PromptManager
    # 3. Call LLM via _chat_with_prompt
    # 4. Return StageResult
```

**Sources:** [researchclaw/pipeline/stage_impls/_review_publish.py:138-146](), [researchclaw/pipeline/executor.py:18-29]()

---

## Phase Breakdown

### Phase A: Research Scoping (Stages 1-2)
**Purpose:** Initialize research context and decompose the problem into structured sub-questions.
- **Stage 1: TOPIC_INIT** — Sets research goals and detects local hardware profiles ([researchclaw/pipeline/stage_impls/_topic.py:106-106]()).
- **Stage 2: PROBLEM_DECOMPOSE** — Breaks topic into specific sub-questions using LLM-based tree decomposition ([researchclaw/pipeline/stage_impls/_topic.py:107-107]()).

### Phase B: Literature Discovery (Stages 3-6)
**Purpose:** Search, collect, filter, and extract knowledge from academic literature.
- **Stage 3: SEARCH_STRATEGY** — Generates optimized search queries ([researchclaw/pipeline/stage_impls/_literature.py:114-114]()).
- **Stage 4: LITERATURE_COLLECT** — Fetches metadata using the `WebSearchAgent` ([researchclaw/web/agent.py:134-134]()).
- **Stage 5: LITERATURE_SCREEN (GATE)** — Filters papers based on relevance and quality. Requires approval ([researchclaw/pipeline/stages.py:111-111]()).
- **Stage 6: KNOWLEDGE_EXTRACT** — Extracts structured knowledge cards from shortlisted papers ([researchclaw/pipeline/stage_impls/_literature.py:117-117]()).

### Phase C: Knowledge Synthesis (Stages 7-8)
**Purpose:** Cluster findings and generate testable hypotheses via multi-agent debate.
- **Stage 7: SYNTHESIS** — Identifies gaps and clusters knowledge cards ([researchclaw/pipeline/stage_impls/_synthesis.py:125-125]()).
- **Stage 8: HYPOTHESIS_GEN** — Uses `_multi_perspective_generate()` ([researchclaw/pipeline/_helpers.py:88-88]()) to simulate debate between Innovator, Pragmatist, and Skeptic roles.

### Phase D: Experiment Design (Stages 9-11)
**Purpose:** Design experiments, generate hardware-aware code, and plan resource allocation.
- **Stage 9: EXPERIMENT_DESIGN (GATE)** — Produces the experimental plan. Rollback target for Stage 15 PIVOT ([researchclaw/pipeline/stages.py:120-120]()).
- **Stage 10: CODE_GENERATION** — Generates Python code using the `CodeAgent` architecture ([researchclaw/pipeline/stage_impls/_code_generation.py:140-140]()).
- **Stage 11: RESOURCE_PLANNING** — Maps tasks to available hardware resources ([researchclaw/pipeline/stage_impls/_execution.py:147-147]()).

### Phase E: Experiment Execution (Stages 12-13)
**Purpose:** Run experiments in sandbox and iteratively refine code via self-healing loop.
- **Stage 12: EXPERIMENT_RUN** — Executes code in the specified runtime mode ([researchclaw/pipeline/stage_impls/_execution.py:148-148]()). Includes hard guards to detect zero-metric failures or suspiciously fast completions ([tests/test_fabrication_guards.py:78-158]()).
- **Stage 13: ITERATIVE_REFINE** — Self-healing loop that uses `_detect_runtime_issues()` to fix code until metrics improve ([researchclaw/pipeline/stage_impls/_execution.py:149-149]()).

### Phase F: Analysis & Decision (Stages 14-15)
**Purpose:** Analyze results and make autonomous research decisions.
- **Stage 14: RESULT_ANALYSIS** — Aggregates metrics using `_collect_experiment_results()` ([researchclaw/pipeline/_helpers.py:71-71]()).
- **Stage 15: RESEARCH_DECISION** — Uses `_parse_decision()` to select PROCEED, PIVOT, or REFINE ([researchclaw/pipeline/stage_impls/_analysis.py:157-159]()).

### Phase G: Paper Writing (Stages 16-19)
**Purpose:** Generate conference-ready paper through outline → draft → review → revision cycle.
- **Stage 16: PAPER_OUTLINE** — Establishes the structure of the final paper ([researchclaw/pipeline/stage_impls/_paper_writing.py:165-165]()).
- **Stage 17: PAPER_DRAFT** — Multi-section drafting including figures and tables ([researchclaw/pipeline/stage_impls/_paper_writing.py:166-166]()).
- **Stage 18: PEER_REVIEW** — Evaluates the draft against conference rubrics ([researchclaw/pipeline/stage_impls/_review_publish.py:138-138]()).
- **Stage 19: PAPER_REVISION** — Final polish based on reviewer feedback ([researchclaw/pipeline/stage_impls/_review_publish.py:182-182]()).

### Phase H: Finalization (Stages 20-23)
**Purpose:** Quality gate, archival, LaTeX export, and citation verification.
- **Stage 20: QUALITY_GATE (GATE)** — Final check before export. This stage is now CRITICAL and cannot be skipped ([researchclaw/pipeline/stages.py:140-148]()). It blocks export if fabrication is detected ([tests/test_fabrication_guards.py:163-177]()).
- **Stage 21: KNOWLEDGE_ARCHIVE** — Writes results to the knowledge base ([researchclaw/pipeline/stage_impls/_review_publish.py:184-184]()).
- **Stage 22: EXPORT_PUBLISH** — Converts Markdown to LaTeX targeting conference templates ([researchclaw/pipeline/stage_impls/_review_publish.py:185-185]()).
- **Stage 23: CITATION_VERIFY** — Verification to eliminate hallucinations ([researchclaw/pipeline/stage_impls/_review_publish.py:186-186]()).

---

## State Management and Checkpoints

The pipeline is designed to be resilient. It writes a `checkpoint.json` after every stage completion ([researchclaw/pipeline/runner.py:78-108]()) and a `heartbeat.json` for monitoring ([researchclaw/pipeline/runner.py:110-124]()). Users can resume interrupted runs using the `resume_from_checkpoint()` utility ([researchclaw/pipeline/runner.py:146-151]()).

**Sources:** [researchclaw/pipeline/runner.py:78-151](), [researchclaw/pipeline/stages.py:204-211]()

---

# Page: Phase A-B: Research Scoping and Literature Discovery

# Phase A-B: Research Scoping and Literature Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/git_manager.py](researchclaw/experiment/git_manager.py)
- [researchclaw/hardware.py](researchclaw/hardware.py)
- [researchclaw/literature/arxiv_client.py](researchclaw/literature/arxiv_client.py)
- [researchclaw/literature/cache.py](researchclaw/literature/cache.py)
- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/semantic_scholar.py](researchclaw/literature/semantic_scholar.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/_domain.py](researchclaw/pipeline/_domain.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)
- [researchclaw/pipeline/stage_impls/_analysis.py](researchclaw/pipeline/stage_impls/_analysis.py)
- [researchclaw/pipeline/stage_impls/_experiment_design.py](researchclaw/pipeline/stage_impls/_experiment_design.py)
- [researchclaw/pipeline/stage_impls/_literature.py](researchclaw/pipeline/stage_impls/_literature.py)
- [researchclaw/pipeline/stage_impls/_topic.py](researchclaw/pipeline/stage_impls/_topic.py)
- [tests/test_rc_cache.py](tests/test_rc_cache.py)
- [tests/test_rc_e2e_regression.py](tests/test_rc_e2e_regression.py)
- [tests/test_rc_literature.py](tests/test_rc_literature.py)
- [tests/test_rc_prompts.py](tests/test_rc_prompts.py)

</details>



This page documents the first six stages of the AutoResearchClaw pipeline (Phases A and B), which transform a natural language research topic into a structured literature base and problem decomposition. These stages establish the foundation for all downstream hypothesis generation and experimentation.

**Coverage**: Stages 1–6 (TOPIC_INIT through KNOWLEDGE_EXTRACT).

---

## Overview: From Topic to Knowledge Base

Phase A-B converts a raw research topic string into:
1. **SMART research goal** with hardware constraints.
2. **Structured problem tree** with prioritized sub-questions.
3. **Search strategy** with expanded queries.
4. **Real paper collection** from arXiv, Semantic Scholar, and OpenAlex.
5. **Quality-filtered shortlist** via keyword pre-filter + LLM screening.
6. **Knowledge cards** extracting method/data/findings from each paper.

The pipeline prefers **real data** (actual API calls to academic databases) over LLM-generated placeholders. Literature collection uses a multi-source fallback chain with circuit breakers to handle rate limits gracefully.

---

## Phase A: Research Scoping

### Stage 1: TOPIC_INIT

**Purpose**: Formulate a SMART research goal and detect hardware capabilities.

**Implementation**: `_execute_topic_init` [researchclaw/pipeline/stage_impls/_topic.py:28-114]()

**Natural Language to Code Entity Space: Topic Initialization**
```mermaid
graph TD
    Input["config.research.topic<br/>(string)"]
    LLM["LLMClient.chat()<br/>with 'topic_init' prompt"]
    HW["detect_hardware()<br/>from researchclaw/hardware.py"]
    
    GoalMD["goal.md<br/>(SMART goal)"]
    HWProfile["hardware_profile.json<br/>(GPU tier, VRAM)"]
    Torch["ensure_torch_available()<br/>(sandbox mode)"]
    
    Input --> LLM
    Input --> HW
    LLM --> GoalMD
    HW --> HWProfile
    HWProfile --> Torch
    
    GoalMD --> Output["StageResult<br/>Stage.TOPIC_INIT"]
    HWProfile --> Output
```

**Outputs**:
- **`goal.md`**: SMART-formatted research goal (Specific, Measurable, Achievable, Relevant, Time-bound) [researchclaw/pipeline/stage_impls/_topic.py:58-84]().
- **`hardware_profile.json`**: Hardware detection results from `detect_hardware()` [researchclaw/pipeline/stage_impls/_topic.py:91-93]().

**Hardware Detection**: Uses `detect_hardware()` to probe CUDA, MPS, or CPU [researchclaw/hardware.py:44-95](). If a GPU is detected and the pipeline is in `sandbox` mode, it attempts `ensure_torch_available()` [researchclaw/pipeline/stage_impls/_topic.py:100-105]().

**Sources**: 
- [researchclaw/pipeline/stage_impls/_topic.py:28-114]()
- [researchclaw/hardware.py:1-95]()

---

### Stage 2: PROBLEM_DECOMPOSE

**Purpose**: Break the research topic into a prioritized tree of sub-questions.

**Implementation**: `_execute_problem_decompose` [researchclaw/pipeline/stage_impls/_topic.py:117-207]()

**Outputs**:
- **`problem_tree.md`**: Hierarchical decomposition including sub-questions, priority ranking, and risks [researchclaw/pipeline/stage_impls/_topic.py:142-167]().
- **`topic_evaluation.json`** (IMP-35): A novelty/specificity/feasibility assessment scored 1-10 by a domain-specific LLM persona [researchclaw/pipeline/stage_impls/_topic.py:171-203]().

**Topic Quality Check**: Uses `_detect_domain` to assign a senior researcher persona for the evaluation [researchclaw/pipeline/stage_impls/_topic.py:188-189]().

**Sources**:
- [researchclaw/pipeline/stage_impls/_topic.py:117-207]()
- [researchclaw/pipeline/_domain.py:1-45]()

---

## Phase B: Literature Discovery

### Stage 3: SEARCH_STRATEGY

**Purpose**: Generate search queries and plan multi-source literature collection.

**Implementation**: `_execute_search_strategy` [researchclaw/pipeline/stage_impls/_literature.py:86-248]()

**Natural Language to Code Entity Space: Search Planning**
```mermaid
graph TD
    ProblemTree["problem_tree.md"]
    Topic["config.research.topic"]
    
    LLM["LLM generates<br/>search_plan.yaml"]
    Expand["_expand_search_queries()<br/>(query expansion)"]
    
    SearchPlan["search_plan.yaml<br/>(strategies + filters)"]
    SourcesJSON["sources.json<br/>(API metadata)"]
    
    ProblemTree --> LLM
    Topic --> LLM
    LLM --> Expand
    Expand --> SearchPlan
    LLM --> SourcesJSON
    
    SearchPlan --> Output["StageResult<br/>Stage.SEARCH_STRATEGY"]
    SourcesJSON --> Output
```

**Query Expansion**: The `_expand_search_queries` helper generates additional queries by extracting key phrases from the topic and adding "survey", "benchmark", or "comparison" suffixes [researchclaw/pipeline/stage_impls/_literature.py:41-78]().

**Web Verification**: If `config.openclaw_bridge.use_web_fetch` is enabled, the `web_fetch` adapter verifies the reachability of academic API endpoints [researchclaw/pipeline/stage_impls/_literature.py:172-183]().

**Sources**:
- [researchclaw/pipeline/stage_impls/_literature.py:86-248]()
- [researchclaw/pipeline/stage_impls/_literature.py:41-78]()

---

### Stage 4: LITERATURE_COLLECT

**Purpose**: Collect real papers from academic APIs with multi-source fallback.

**Implementation**: `_execute_literature_collect` [researchclaw/pipeline/stage_impls/_literature.py:251-408]()

**Multi-Source Strategy**:
The system utilizes `search_papers` from `researchclaw.literature.search` which implements a waterfall priority: **OpenAlex** → **Semantic Scholar** → **arXiv** [researchclaw/literature/search.py:34-36]().

1. **Deduplication**: Results are merged and deduplicated by DOI, arXiv ID, or fuzzy title matching [researchclaw/literature/search.py:1-5]().
2. **OpenAlex Integration**: `search_openalex` is used as the primary source due to its generous 10,000/day rate limit [researchclaw/literature/openalex_client.py:9-15]().
3. **Circuit Breaker**: The arXiv client maintains a circuit breaker state (`_CB_OPEN`, `_CB_CLOSED`) to prevent hitting rate limits after consecutive 429 errors [researchclaw/literature/arxiv_client.py:38-51]().

**Outputs**:
- **`candidates.jsonl`**: The raw collection of papers.
- **`references.bib`**: BibTeX formatted entries generated for the project [researchclaw/pipeline/stage_impls/_literature.py:403-407]().

**Sources**:
- [researchclaw/pipeline/stage_impls/_literature.py:251-408]()
- [researchclaw/literature/search.py:104-230]()
- [researchclaw/literature/openalex_client.py:49-118]()
- [researchclaw/literature/arxiv_client.py:134-203]()

---

### Stage 5: LITERATURE_SCREEN (Gate)

**Purpose**: Filter papers by relevance and quality, with human approval checkpoint.

**Implementation**: `_execute_literature_screen` [researchclaw/pipeline/stage_impls/_literature.py:411-502]()

**Keyword Pre-Filter (P1-1)**:
Before LLM screening, the system extracts keywords from the topic and domains using `_extract_topic_keywords` [researchclaw/pipeline/stage_impls/_literature.py:433-434](). Papers with low keyword overlap are dropped to reduce LLM costs.

**Gate Behavior**:
This is a **Gate Stage**. If `config.security.hitl_enabled` is true, execution pauses for user approval of the `shortlist.jsonl`.

**Outputs**:
- **`shortlist.jsonl`**: Filtered papers (typically 6-60) with `relevance_score` and `keep_reason` [researchclaw/pipeline/stage_impls/_literature.py:488-491]().

**Sources**:
- [researchclaw/pipeline/stage_impls/_literature.py:411-502]()

---

### Stage 6: KNOWLEDGE_EXTRACT

**Purpose**: Extract structured knowledge cards from each paper in the shortlist.

**Implementation**: `_execute_knowledge_extract` [researchclaw/pipeline/stage_impls/_literature.py:505-571]()

**Knowledge Card Extraction**:
For each paper, the LLM extracts structured data including problem definition, methodology, key findings, and limitations [researchclaw/pipeline/stage_impls/_literature.py:530-550](). Cards are saved as individual Markdown files in the `cards/` directory [researchclaw/pipeline/stage_impls/_literature.py:555-561]().

**Sources**:
- [researchclaw/pipeline/stage_impls/_literature.py:505-571]()

---

## Data Flow and Artifact Chain

| Stage | Input Artifacts | Output Artifacts | Code Reference |
| :--- | :--- | :--- | :--- |
| **1. TOPIC_INIT** | `config.yaml` | `goal.md`, `hardware_profile.json` | `_execute_topic_init` [researchclaw/pipeline/stage_impls/_topic.py:28]() |
| **2. PROBLEM_DECOMPOSE** | `goal.md` | `problem_tree.md`, `topic_evaluation.json` | `_execute_problem_decompose` [researchclaw/pipeline/stage_impls/_topic.py:117]() |
| **3. SEARCH_STRATEGY** | `problem_tree.md` | `search_plan.yaml`, `sources.json` | `_execute_search_strategy` [researchclaw/pipeline/stage_impls/_literature.py:86]() |
| **4. LITERATURE_COLLECT** | `search_plan.yaml` | `candidates.jsonl`, `references.bib` | `_execute_literature_collect` [researchclaw/pipeline/stage_impls/_literature.py:251]() |
| **5. LITERATURE_SCREEN** | `candidates.jsonl` | `shortlist.jsonl` | `_execute_literature_screen` [researchclaw/pipeline/stage_impls/_literature.py:411]() |
| **6. KNOWLEDGE_EXTRACT** | `shortlist.jsonl` | `cards/*.md` | `_execute_knowledge_extract` [researchclaw/pipeline/stage_impls/_literature.py:505]() |

**Sources**:
- [researchclaw/pipeline/stage_impls/_topic.py:1-207]()
- [researchclaw/pipeline/stage_impls/_literature.py:1-571]()

---

# Page: Phase C: Knowledge Synthesis

# Phase C: Knowledge Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/pipeline/_domain.py](researchclaw/pipeline/_domain.py)
- [researchclaw/pipeline/stage_impls/_analysis.py](researchclaw/pipeline/stage_impls/_analysis.py)
- [researchclaw/pipeline/stage_impls/_experiment_design.py](researchclaw/pipeline/stage_impls/_experiment_design.py)
- [researchclaw/pipeline/stage_impls/_literature.py](researchclaw/pipeline/stage_impls/_literature.py)
- [researchclaw/pipeline/stage_impls/_synthesis.py](researchclaw/pipeline/stage_impls/_synthesis.py)
- [tests/test_rc_executor.py](tests/test_rc_executor.py)

</details>



## Purpose and Scope

Phase C encompasses **Stages 7-8** of the AutoResearchClaw pipeline, transforming extracted knowledge from literature into structured synthesis and testable hypotheses. This phase bridges literature analysis (Phase B) and experiment design (Phase D) by identifying research gaps and formulating falsifiable hypotheses through a multi-agent debate system.

For literature collection and extraction, see [Phase A-B: Research Scoping and Literature Discovery](). For experiment design based on hypotheses, see [Phase D: Experiment Design]().

---

## Architecture Overview

Phase C consists of two sequential stages that transform raw knowledge cards into research hypotheses. It also integrates Human-in-the-Loop (HITL) guidance and novelty verification.

```mermaid
graph TB
    subgraph "Stage_6_Output" [Stage 6 Output: Phase B]
        CardsDir["cards/<br/>Knowledge cards from<br/>shortlisted papers"]
    end
    
    subgraph "Stage_7_SYNTHESIS" [Stage 7: SYNTHESIS]
        SynthLLM["_execute_synthesis()"]
        SynthMD["synthesis.md<br/>- Cluster overview<br/>- Gaps 1-N<br/>- Opportunities"]
    end
    
    subgraph "Stage_8_HYPOTHESIS_GEN" [Stage 8: HYPOTHESIS_GEN]
        DebateSystem["_multi_perspective_generate()"]
        Innovator["Innovator/Theorist Role"]
        Pragmatist["Pragmatist/Phenomenologist Role"]
        Contrarian["Contrarian/Experimentalist Role"]
        SynthAgent["_synthesize_perspectives()"]
        
        HITL["HITL Guidance<br/>hitl_guidance.md"]
        IdeaWorkshop["IdeaWorkshop Persistence"]
        
        NoveltyCheck["check_novelty()<br/>Compare to existing<br/>literature"]
        
        HypMD["hypotheses.md<br/>H1-HN with<br/>testable predictions"]
        NoveltyJSON["novelty_report.json<br/>Score & assessment"]
    end
    
    CardsDir --> SynthLLM
    SynthLLM --> SynthMD
    
    SynthMD --> DebateSystem
    DebateSystem --> Innovator
    DebateSystem --> Pragmatist
    DebateSystem --> Contrarian
    Innovator --> SynthAgent
    Pragmatist --> SynthAgent
    Contrarian --> SynthAgent
    
    SynthAgent --> HITL
    HITL --> HypMD
    HypMD --> IdeaWorkshop
    
    HypMD --> NoveltyCheck
    NoveltyCheck --> NoveltyJSON
```

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:1-200](), [researchclaw/pipeline/stage_impls/_literature.py:1-35]()

---

## Stage 7: Synthesis

### Purpose

Stage 7 consolidates knowledge cards extracted from literature (Stage 6) into a structured synthesis document that identifies clusters of related findings and research gaps.

### Execution Flow

The `_execute_synthesis` function orchestrates this stage:

1.  **Context Assembly**: It calls `_read_prior_artifact(run_dir, "cards/")` to locate the extracted literature [researchclaw/pipeline/stage_impls/_synthesis.py:38](). It reads up to 24 `.md` files from this directory to form the `cards_context` [researchclaw/pipeline/stage_impls/_synthesis.py:41-44]().
2.  **Evolutionary Learning**: It retrieves an `evolution_overlay` using `_get_evolution_overlay(run_dir, "synthesis")` to incorporate lessons from previous pipeline attempts [researchclaw/pipeline/stage_impls/_synthesis.py:48]().
3.  **LLM Synthesis**: The `PromptManager` renders the `synthesis` stage prompt with the topic and cards context [researchclaw/pipeline/stage_impls/_synthesis.py:49-55]().
4.  **Persistence**: The resulting Markdown is written to `synthesis.md` [researchclaw/pipeline/stage_impls/_synthesis.py:83]().

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:29-89](), [researchclaw/pipeline/_helpers.py:24-24]()

---

## Stage 8: Hypothesis Generation

### Purpose

Stage 8 transforms the synthesis into **falsifiable, testable hypotheses** using a multi-agent debate system, followed by human refinement and novelty validation.

### Multi-Agent Debate Architecture

The debate system uses specialized roles defined by the active prompt bank (e.g., ML vs. HEP) to ensure diverse perspectives [researchclaw/pipeline/stage_impls/_synthesis.py:105-108]():

| Domain | Roles Used |
| :--- | :--- |
| **Machine Learning** | Innovator, Pragmatist, Contrarian |
| **High Energy Physics** | Theorist, Phenomenologist, Experimentalist |

The execution follows this logic:
- **Perspective Generation**: `_multi_perspective_generate` calls the LLM for each role, saving outputs to a `perspectives/` directory [researchclaw/pipeline/stage_impls/_synthesis.py:113-115]().
- **Synthesis**: `_synthesize_perspectives` merges these viewpoints into a cohesive set of hypotheses [researchclaw/pipeline/stage_impls/_synthesis.py:123-125]().
- **Fallback**: If all debate perspectives fail (BUG-S2), the system uses `_default_hypotheses` to prevent pipeline stall [researchclaw/pipeline/stage_impls/_synthesis.py:116-120]().

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:92-125](), [researchclaw/pipeline/_helpers.py:17-20]()

### Human-in-the-Loop (HITL) & Persistence

Stage 8 integrates two key refinement mechanisms:
1.  **HITL Guidance**: The stage checks for a `hitl_guidance.md` file. If present, it triggers an additional LLM call to refine the hypotheses based on human feedback [researchclaw/pipeline/stage_impls/_synthesis.py:129-144]().
2.  **Idea Workshop**: Generated hypotheses are registered with the `IdeaWorkshop` class for long-term data persistence and tracking [researchclaw/pipeline/stage_impls/_synthesis.py:150-162]().

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:128-164]()

### Novelty Verification

The system performs an automated novelty check using the `check_novelty` utility from the literature module [researchclaw/pipeline/stage_impls/_synthesis.py:169]():

```python
novelty_report = check_novelty(
    topic=config.research.topic,
    hypotheses_text=hypotheses_md,
    papers_already_seen=papers_seen,
    s2_api_key=getattr(config.llm, "s2_api_key", ""),
)
```

This check produces a `novelty_report.json` containing a `novelty_score`, `assessment`, and `recommendation` [researchclaw/pipeline/stage_impls/_synthesis.py:179-183]().

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:166-192]()

---

## Code Entity Mapping

This table bridges the logical synthesis steps to specific code implementations.

| Logic Step | Code Entity | File Path |
| :--- | :--- | :--- |
| **Stage 7 Entry** | `_execute_synthesis` | [researchclaw/pipeline/stage_impls/_synthesis.py:29-37]() |
| **Stage 8 Entry** | `_execute_hypothesis_gen` | [researchclaw/pipeline/stage_impls/_synthesis.py:92-100]() |
| **Debate Roles** | `_pm.debate_roles_hypothesis()` | [researchclaw/pipeline/stage_impls/_synthesis.py:108-108]() |
| **Perspective Generation** | `_multi_perspective_generate` | [researchclaw/pipeline/_helpers.py:17-17]() |
| **Perspective Merge** | `_synthesize_perspectives` | [researchclaw/pipeline/_helpers.py:20-20]() |
| **Novelty Analysis** | `check_novelty` | [researchclaw/pipeline/stage_impls/_synthesis.py:169-169]() |
| **HITL Persistence** | `IdeaWorkshop` | [researchclaw/pipeline/stage_impls/_synthesis.py:150-152]() |

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:1-200](), [researchclaw/pipeline/_helpers.py:15-30]()

---

## Data Flow and Stage Contracts

Phase C produces the critical `hypotheses.md` artifact which serves as the foundation for the subsequent Experiment Design phase.

| Stage | Input Artifacts | Output Artifacts |
| :--- | :--- | :--- |
| **7: SYNTHESIS** | `cards/` (from Stage 6) | `synthesis.md` |
| **8: HYPOTHESIS_GEN** | `synthesis.md`, `candidates.jsonl` | `hypotheses.md`, `novelty_report.json`, `perspectives/` |

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:84-88](), [researchclaw/pipeline/stage_impls/_synthesis.py:194-197]()

---

# Page: Phase D: Experiment Design

# Phase D: Experiment Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/git_manager.py](researchclaw/experiment/git_manager.py)
- [researchclaw/hardware.py](researchclaw/hardware.py)
- [researchclaw/pipeline/_domain.py](researchclaw/pipeline/_domain.py)
- [researchclaw/pipeline/stage_impls/_analysis.py](researchclaw/pipeline/stage_impls/_analysis.py)
- [researchclaw/pipeline/stage_impls/_experiment_design.py](researchclaw/pipeline/stage_impls/_experiment_design.py)
- [researchclaw/pipeline/stage_impls/_literature.py](researchclaw/pipeline/stage_impls/_literature.py)
- [researchclaw/pipeline/stage_impls/_topic.py](researchclaw/pipeline/stage_impls/_topic.py)
- [tests/test_rc_prompts.py](tests/test_rc_prompts.py)

</details>



**Purpose**: This document covers Phase D of the AutoResearchClaw pipeline (Stages 9-11), which transforms research hypotheses into executable experiment code. Phase D takes synthesized knowledge and hypotheses as input and produces validated, hardware-aware Python code ready for execution in sandbox or Docker environments.

**Scope**: This phase includes experiment plan design (Stage 9), code generation with validation (Stage 10), and resource planning (Stage 11). For execution of the generated code, see Phase E: Experiment Execution. For the hypothesis generation that precedes this phase, see Phase C: Knowledge Synthesis.

---

## Overview

Phase D bridges the gap between research ideas and executable experiments. It consists of three sequential stages:

| Stage | Name | Type | Primary Output |
|-------|------|------|----------------|
| 9 | `EXPERIMENT_DESIGN` | Gate | `exp_plan.yaml` |
| 10 | `CODE_GENERATION` | Executor | `experiment/main.py` |
| 11 | `RESOURCE_PLANNING` | Executor | `resource_plan.json` |

The phase implements several advanced features:
- **Domain-Aware Design**: Automatic detection of research domains (ML, Physics, Bio, etc.) to adapt experimental paradigms using `detect_domain_adv` [researchclaw/pipeline/stage_impls/_experiment_design.py:94-98]().
- **Hardware-aware generation**: Code adapts to GPU type (CUDA/MPS) and VRAM constraints detected by `detect_hardware` [researchclaw/hardware.py:44-95]().
- **OpenCode "Beast Mode"**: Optional routing of complex multi-file coding tasks to the external OpenCode agent based on a `ComplexityScore` [researchclaw/pipeline/opencode_bridge.py:110-215]().
- **CodeAgent**: Advanced generation with architecture planning, execution-in-loop fixing, tree search, and review cycles [researchclaw/pipeline/code_agent.py:5-21]().

**Sources**: [researchclaw/pipeline/stage_impls/_experiment_design.py:1-30](), [researchclaw/pipeline/stage_impls/_code_generation.py:1-35](), [researchclaw/hardware.py:44-95]()

---

## Stage 9: Experiment Design (Gate)

### Purpose

Stage 9 generates a structured experiment plan in YAML format. This is a **gate stage** requiring human approval unless `--auto-approve` is used. The plan specifies objectives, datasets, baselines, proposed methods, ablations, metrics, and risk mitigation strategies.

### Execution Flow

```mermaid
graph TB
    Input1["hypotheses.md<br/>(Stage 8)"]
    Input2["synthesis.md<br/>(Stage 7)"]
    
    Executor["_execute_experiment_design()"]
    
    DomainDetect["detect_domain_adv()<br/>DomainProfile: domain_id, paradigm"]
    
    LLM["LLM Chat<br/>system: experiment_design prompt<br/>user: preamble + hypotheses"]
    
    YAMLParse["_extract_yaml_block()<br/>yaml.safe_load()"]
    
    RL_Check{"_is_rl_topic?"}
    RL_Constrain["Inject RL Step Guidance<br/>+ Classic Control Constraints"]
    
    Output1["exp_plan.yaml"]
    Output2["domain_profile.json"]
    
    Gate{"Gate Stage 9<br/>approval?"}
    
    Input1 --> Executor
    Input2 --> Executor
    Executor --> DomainDetect
    DomainDetect --> RL_Check
    RL_Check -->|Yes| RL_Constrain
    RL_Constrain --> LLM
    RL_Check -->|No| LLM
    LLM --> YAMLParse
    YAMLParse --> Output1
    DomainDetect --> Output2
    
    Output1 --> Gate
```

**Diagram: Stage 9 Experiment Design Flow**

**Sources**: [researchclaw/pipeline/stage_impls/_experiment_design.py:74-180](), [researchclaw/pipeline/_helpers.py:70-75](), [researchclaw/pipeline/stage_impls/_experiment_design.py:157-178]()

### Domain and RL Adaptation

Stage 9 performs early domain detection via `detect_domain_adv` to influence the experimental setup [researchclaw/pipeline/stage_impls/_experiment_design.py:94-103](). If a Reinforcement Learning (RL) topic is detected and the time budget is low (≤ 3600s), the system injects mandatory constraints to use classic control environments (e.g., `CartPole-v1`) rather than heavy MuJoCo simulations to ensure feasibility within the allocated time [researchclaw/pipeline/stage_impls/_experiment_design.py:157-178]().

### Experiment Plan Normalization

The system uses `_normalize_plan_field` to ensure that varied LLM outputs (lists, dicts, or strings) for baselines, methods, and datasets are converted into a standard list of dictionaries containing at least a `name` key [researchclaw/pipeline/stage_impls/_experiment_design.py:33-60]().

**Sources**: [researchclaw/pipeline/stage_impls/_experiment_design.py:33-71](), [researchclaw/pipeline/stage_impls/_experiment_design.py:184-187]()

---

## Stage 10: Code Generation

### Purpose

Stage 10 transforms the experiment plan into executable Python code. It features hardware-aware generation, multi-layer validation, and optional advanced `CodeAgent` orchestration.

### Execution Paths

Stage 10 can utilize the **CodeAgent** for a multi-phase generation process or the **OpenCode Bridge** for high-complexity projects.

#### 1. CodeAgent Multi-Phase Process
The `CodeAgent` (defined in `researchclaw/pipeline/code_agent.py`) follows five distinct phases:
1.  **Blueprint Planning**: Deep implementation blueprint with per-file pseudocode [researchclaw/pipeline/code_agent.py:54-56]().
2.  **Sequential Generation**: Files are generated one-by-one following dependency order [researchclaw/pipeline/code_agent.py:57-59]().
3.  **Execution-in-the-Loop**: Runs code in a sandbox and feeds errors back for repair [researchclaw/pipeline/code_agent.py:65-68]().
4.  **Solution Tree Search**: Explores multiple candidate implementations [researchclaw/pipeline/code_agent.py:69-74]().
5.  **Multi-Agent Review**: Coder-reviewer dialog for final QA [researchclaw/pipeline/code_agent.py:75-76]().

#### 2. OpenCode "Beast Mode"
For highly complex architectures (e.g., MoE, Diffusion, Multi-modal), the system uses `score_complexity()` to decide if it should invoke the external `OpenCode` agent [researchclaw/pipeline/opencode_bridge.py:125-215]().

```mermaid
graph TD
    Plan["exp_plan.yaml"]
    Score["score_complexity()<br/>Signals: component_count, domain_complexity"]
    
    Choice{"Complexity >= 0.6?"}
    
    Beast["OpenCodeBridge.run_beast_mode()<br/>External Agent"]
    Agent["CodeAgent.generate()<br/>Internal Multi-Phase"]
    
    Output["experiment/main.py"]
    
    Plan --> Score
    Score --> Choice
    Choice -->|Yes| Beast
    Choice -->|No| Agent
    Beast --> Output
    Agent --> Output
```

**Diagram: Complexity-Based Generation Routing**

**Sources**: [researchclaw/pipeline/opencode_bridge.py:125-215](), [researchclaw/pipeline/code_agent.py:1-21]()

### Hardware-Aware Package Hints

Stage 10 loads the hardware profile via `_load_hardware_profile()` to provide the LLM with specific hints about the environment [researchclaw/pipeline/stage_impls/_code_generation.py:117-120](). For example, if a "limited" GPU is detected (VRAM < 8GB), it instructs the LLM to design lightweight experiments with smaller models or batch sizes [researchclaw/hardware.py:13-15](), [researchclaw/pipeline/stage_impls/_code_generation.py:121-127]().

### Validation and Repair

Generated code is validated using `validate_code()` which checks for syntax and import issues [researchclaw/experiment/validator.py:31-35](). Additionally, `_check_rl_compatibility()` specifically detects mismatches like using DQN with continuous-action environments [researchclaw/pipeline/stage_impls/_code_generation.py:46-64]().

**Sources**: [researchclaw/pipeline/stage_impls/_code_generation.py:67-145](), [researchclaw/experiment/validator.py:1-40](), [researchclaw/hardware.py:153-206]()

---

## Stage 11: Resource Planning

### Purpose

Stage 11 estimates resource requirements (GPU memory, CPU cores, time) for the generated experiment code. It analyzes the code produced in Stage 10 and the experiment plan from Stage 9 to ensure the planned execution fits within the user-defined `time_budget_sec`.

### Resource Manifest

The primary output is `resource_plan.json`, which guides the `TaskDispatcher` in Phase E to select appropriate compute nodes [researchclaw/pipeline/stage_impls/_execution.py:135-140]().

**Sources**: [researchclaw/pipeline/stage_impls/_execution.py:135-136](), [researchclaw/pipeline/contracts.py:30]()

---

## Data Flow and Artifacts

### Artifact Mapping

| Artifact | Source Code Entity | File Location |
| :--- | :--- | :--- |
| `exp_plan.yaml` | `_execute_experiment_design` | [researchclaw/pipeline/stage_impls/_experiment_design.py:184]() |
| `domain_profile.json` | `detect_domain_adv` | [researchclaw/pipeline/stage_impls/_experiment_design.py:94]() |
| `experiment/main.py` | `CodeAgentResult.files` | [researchclaw/pipeline/code_agent.py:104]() |
| `hardware_profile.json`| `detect_hardware` | [researchclaw/pipeline/stage_impls/_topic.py:91]() |

**Sources**: [researchclaw/pipeline/stage_impls/_experiment_design.py:74-188](), [researchclaw/pipeline/code_agent.py:104-115](), [researchclaw/pipeline/stage_impls/_topic.py:87-93]()

### Phase D Summary Table

| Feature | Implementation | Key Function/Class |
| :--- | :--- | :--- |
| **Complexity Analysis** | Keyword-based weighted scoring | `score_complexity()` [researchclaw/pipeline/opencode_bridge.py:125]() |
| **Multi-File Generation** | Sequential dependency-aware gen | `CodeAgent._phase2_sequential()` [researchclaw/pipeline/code_agent.py:57]() |
| **RL Safety Gate** | Discrete/Continuous space check | `_check_rl_compatibility()` [researchclaw/pipeline/stage_impls/_code_generation.py:46]() |
| **Hardware Detection** | SSH or Local NVIDIA/MPS check | `detect_hardware()` [researchclaw/hardware.py:44]() |

**Sources**: [researchclaw/pipeline/opencode_bridge.py:125-215](), [researchclaw/pipeline/code_agent.py:1-200](), [researchclaw/pipeline/stage_impls/_code_generation.py:39-127](), [researchclaw/hardware.py:44-95]()

---

# Page: Phase E: Experiment Execution

# Phase E: Experiment Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/factory.py](researchclaw/experiment/factory.py)
- [researchclaw/experiment/runner.py](researchclaw/experiment/runner.py)
- [researchclaw/pipeline/stage_impls/_execution.py](researchclaw/pipeline/stage_impls/_execution.py)
- [researchclaw/pipeline/stage_impls/_review_publish.py](researchclaw/pipeline/stage_impls/_review_publish.py)
- [researchclaw/pipeline/stages.py](researchclaw/pipeline/stages.py)
- [tests/test_fabrication_guards.py](tests/test_fabrication_guards.py)
- [tests/test_rc_executor.py](tests/test_rc_executor.py)

</details>



## Purpose and Scope

Phase E executes the generated experiment code and iteratively refines it to maximize result quality. This phase consists of two stages:

- **Stage 12 (EXPERIMENT_RUN)**: Executes experiment code in a controlled environment with runtime monitoring and rigorous fabrication guards.
- **Stage 13 (ITERATIVE_REFINE)**: Implements a hill-climbing optimization loop that iteratively improves code quality and performance metrics.

This phase bridges experiment design (see [Phase D: Experiment Design]()) and result analysis (see [Phase F: Analysis and Decision]()). The pipeline supports multiple execution modes, including local `sandbox`, containerized `docker`, `ssh_remote`, `colab_drive`, and domain-specific agents like `collider_agent` or `biology_agent`.

---

## Stage 12: Experiment Run

Stage 12 executes the experiment code generated in Stage 10, with adaptive handling for different execution environments and runtime failure modes.

### Execution Modes and Factory

The system selects an execution backend based on `config.experiment.mode`. The `create_sandbox` factory function instantiates the appropriate `SandboxProtocol` implementation.

| Mode | Class | GPU Support | Use Case |
|------|-------|-------------|----------|
| `sandbox` | `ExperimentSandbox` | Host Passthrough | Local development, CPU-only experiments [researchclaw/experiment/factory.py:103-108]() |
| `docker` | `DockerSandbox` | NVIDIA Container Toolkit | Production, GPU experiments with isolation [researchclaw/experiment/factory.py:24-45]() |
| `ssh_remote` | `SshRemoteSandbox` | Remote Cluster | Shared cluster access via SSH [researchclaw/experiment/factory.py:47-61]() |
| `colab_drive`| `ColabDriveSandbox` | Google Colab | Asynchronous execution via Google Drive [researchclaw/experiment/factory.py:63-83]() |
| `collider_agent`| `ColliderAgentSandbox` | Domain Specific | High Energy Physics simulation pipelines [researchclaw/experiment/factory.py:85-89]() |
| `biology_agent`| `BiologyAgentSandbox` | Domain Specific | Metabolic modeling and COBRApy tasks [researchclaw/experiment/factory.py:91-95]() |
| `stat_agent`| `StatAgentSandbox` | Domain Specific | Statistical research and R-based analysis [researchclaw/experiment/factory.py:97-101]() |

**Sources:** [researchclaw/experiment/factory.py:18-108](), [researchclaw/experiment/runner.py:112-116]()

### Execution Flow and Fabrication Guards

The `ExperimentRunner` orchestrates the execution and captures results into an `ExperimentResult` dataclass. To prevent the "fabrication cascade" (where failed experiments lead to hallucinated results), Stage 12 enforces hard guards:

1.  **Metric Requirement**: If an experiment produces zero real metrics, it is marked as `StageStatus.FAILED` [tests/test_fabrication_guards.py:100-113]().
2.  **Runtime Threshold**: Experiments that "complete" suspiciously fast (e.g., <30s) without metrics are flagged as misclassified failures [tests/test_fabrication_guards.py:115-129]().
3.  **Signal Detection**: Standard output is scanned for failure signals (e.g., "NaN/divergence") even if the return code is zero [tests/test_fabrication_guards.py:144-157]().

```mermaid
graph TD
    Start["ExperimentRunner.run_experiment()"] --> LoadCode["Load experiment code"]
    LoadCode --> SandboxRun["SandboxProtocol.run(code)"]
    
    subgraph "Sandbox Execution"
        SandboxRun --> Proc["Subprocess/Docker/SSH"]
        Proc --> Metrics["Capture results.json / Parse stdout"]
    end
    
    Metrics --> Eval["_is_improvement()"]
    Eval --> StatusCheck{"Fabrication Guards Check"}
    
    StatusCheck -->|"Metrics Found & Time OK"| Success["StageStatus.DONE"]
    StatusCheck -->|"Zero Metrics / Suspiciously Fast"| Fail["StageStatus.FAILED"]
    StatusCheck -->|"returncode != 0"| Fail
    
    Success --> Result["ExperimentResult"]
    Fail --> Result
    
    Result --> History["ExperimentHistory.add()"]
```

**Diagram: Stage 12 Execution Logic**

**Sources:** [researchclaw/experiment/runner.py:128-180](), [researchclaw/pipeline/stage_impls/_execution.py:132-160](), [tests/test_fabrication_guards.py:78-158]()

### Domain-Specific Execution

In specialized domains like Physics, the `ColliderAgentSandbox` handles incremental re-entry. It snapshots prior workspaces (e.g., `stage-12_v1`) to recover previous simulation events or models before initiating a new run [researchclaw/pipeline/stage_impls/_execution.py:186-210]().

**Sources:** [researchclaw/pipeline/stage_impls/_execution.py:163-210]()

---

## Stage 13: Iterative Refine

Stage 13 implements a self-healing refinement loop. It uses an LLM to analyze execution failures or sub-optimal metrics and regenerate improved code.

### Self-Healing Loop Architecture

The `ExperimentRunner.run_loop` method manages the iteration process, maintaining a `best_result` in `ExperimentHistory`.

```mermaid
graph TB
    Start["ExperimentRunner.run_loop()"] --> Baseline["Run Iteration 0 (Baseline)"]
    Baseline --> History["Update ExperimentHistory"]
    
    History --> Loop{"iteration < max_iterations?"}
    
    Loop -->|Yes| LLM["LLM: Analyze prior run + metrics"]
    LLM --> Fix["LLM: Generate improved code"]
    Fix --> Validate["validate_code() (AST/Imports)"]
    
    Validate --> Exec["run_experiment()"]
    Exec --> Compare{"Is Improved?"}
    
    Compare -->|Yes| Keep["kept=True, Update best_result"]
    Compare -->|No| Discard["kept=False"]
    
    Keep --> StreakCheck{"no_improve_streak >= 2?"}
    Discard --> StreakCheck
    
    StreakCheck -->|No| Next["iteration++"]
    Next --> Loop
    
    StreakCheck -->|Yes| End["Return ExperimentHistory"]
    Loop -->|No| End
```

**Diagram: Stage 13 Iterative Self-Healing Loop**

**Sources:** [researchclaw/experiment/runner.py:181-205](), [researchclaw/pipeline/stage_impls/_execution.py:1-40]()

### Refinement Logic and Persistence

- **Improvement Criteria**: A result is "kept" only if the improvement in the primary metric exceeds `config.keep_threshold` [researchclaw/experiment/runner.py:141-151]().
- **Git Integration**: If a `git_repo_dir` is provided, the runner creates a dedicated experiment branch and commits each "kept" improvement with its associated metrics [researchclaw/experiment/runner.py:118-126](), [researchclaw/experiment/runner.py:185-189]().
- **History Persistence**: The entire execution history, including baseline metrics and the best-performing code, is serialized via `ExperimentHistory.to_dict()` [researchclaw/experiment/runner.py:45-50]().

**Sources:** [researchclaw/experiment/runner.py:35-85](), [researchclaw/experiment/runner.py:141-151]()

---

## Data Structures

### ExperimentResult
The primary artifact for a single execution attempt, capturing code, metrics, and logs.
[researchclaw/experiment/runner.py:19-31]()
```python
@dataclass(frozen=True)
class ExperimentResult:
    run_id: str
    iteration: int
    code: str
    metrics: dict[str, object]
    primary_metric: float | None
    improved: bool
    kept: bool
    elapsed_sec: float
    stdout: str
    stderr: str
    error: str | None = None
```

### ExperimentHistory
Tracks the progression of the refinement loop and identifies the optimal version.
[researchclaw/experiment/runner.py:34-39]()
```python
@dataclass
class ExperimentHistory:
    results: list[ExperimentResult] = field(default_factory=list)
    best_result: ExperimentResult | None = None
    baseline_metric: float | None = None
```

**Sources:** [researchclaw/experiment/runner.py:19-50]()

---

## Artifacts and Outputs

| Stage | Artifact | Description |
|-------|----------|-------------|
| 11 | `schedule.json` | JSON task list with GPU budgets and priorities [researchclaw/pipeline/stage_impls/_execution.py:106-108]() |
| 12 | `runs/` | Directory containing individual run logs and `results.json` [researchclaw/pipeline/stage_impls/_execution.py:158-159]() |
| 12 | `stage-12_v{N}` | Incremental snapshots for long-running tasks (e.g., Physics) [researchclaw/pipeline/stage_impls/_execution.py:200-205]() |

**Sources:** [researchclaw/pipeline/stage_impls/_execution.py:106-114](), [researchclaw/pipeline/stage_impls/_execution.py:158-210]()

---

# Page: Phase F: Analysis and Decision

# Phase F: Analysis and Decision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



## Purpose and Scope

Phase F encompasses **Stages 14-15** of the AutoResearchClaw pipeline and represents the critical decision-making hub of the research workflow. After experiments have been executed and refined in Phase E, this phase evaluates the experimental results through multi-agent analysis and makes an autonomous decision on the project's trajectory. The decision can trigger pipeline loops back to earlier stages (**PIVOT** to Stage 8, **REFINE** to Stage 13) or advance to paper writing (**PROCEED** to Stage 16).

This page documents the analysis mechanisms, decision logic, and loop structures.

**Sources:** [researchclaw/pipeline/runner.py:19-26](), [researchclaw/pipeline/stage_impls/_analysis.py:1-28]()

---

## Architecture Overview

Phase F implements a two-stage evaluation process with autonomous decision-making capabilities:

```mermaid
graph TB
    subgraph "Phase E Outputs"
        ExpRuns["stage-12/runs/*.json<br/>(experiment results)"]
        ExpFinal["stage-13/experiment_final/<br/>(refined code)"]
        RefineLog["stage-13/refinement_log.json"]
    end
    
    subgraph "Stage 14: Result Analysis"
        CollectEvidence["_collect_experiment_results()<br/>_collect_json_context()"]
        MultiAgent["Multi-Perspective Debate<br/>optimist + skeptic + methodologist"]
        Synthesize["_synthesize_perspectives()"]
        AnalysisOut["analysis.md<br/>perspectives/*.md"]
        
        ExpRuns --> CollectEvidence
        ExpFinal --> CollectEvidence
        RefineLog --> CollectEvidence
        CollectEvidence --> MultiAgent
        MultiAgent --> Synthesize
        Synthesize --> AnalysisOut
    end
    
    subgraph "Stage 15: Research Decision"
        LoadAnalysis["Load analysis.md"]
        LLMDecision["LLM Decision Call"]
        ParseDecision["_parse_decision()<br/>extract PROCEED/PIVOT/REFINE"]
        StructuredOut["decision.md<br/>decision_structured.json"]
        
        AnalysisOut --> LoadAnalysis
        LoadAnalysis --> LLMDecision
        LLMDecision --> ParseDecision
        ParseDecision --> StructuredOut
    end
    
    subgraph "Pipeline Flow Control"
        CheckDecision{"decision type?"}
        ToPivot["→ Stage 8<br/>(new hypotheses)"]
        ToRefine["→ Stage 13<br/>(code refinement)"]
        ToProceed["→ Stage 16<br/>(paper writing)"]
        
        StructuredOut --> CheckDecision
        CheckDecision -->|"pivot"| ToPivot
        CheckDecision -->|"refine"| ToRefine
        CheckDecision -->|"proceed"| ToProceed
    end
```

**Diagram: Phase F Pipeline Flow**

**Sources:** [researchclaw/pipeline/stage_impls/_analysis.py:34-42](), [researchclaw/pipeline/runner.py:19-26]()

---

## Stage 14: Result Analysis

### Executor Function: `_execute_result_analysis()`

Stage 14 analyzes experiment results through multi-agent debate. The function is implemented at [researchclaw/pipeline/stage_impls/_analysis.py:34-165]().

**Input Requirements:**
- `stage-01/goal.md` — research goal
- `stage-08/hypotheses.md` — hypotheses to evaluate
- `stage-12/runs/*.json` — experiment execution logs
- `stage-13/refinement_log.json` — (Optional) refinement metrics

**Core Logic:**

```mermaid
graph TD
    Start["_execute_result_analysis()"]
    CollectExp["_collect_experiment_results()"]
    MergeRefine["Merge Stage 13 Refinement Data"]
    
    subgraph "Multi-Agent Path"
        LoadRoles["DEBATE_ROLES_ANALYSIS"]
        GenPerspectives["_multi_perspective_generate()"]
        Synthesize["_synthesize_perspectives()"]
    end
    
    WriteOutput["Write analysis.md<br/>Write perspectives/*.md"]
    Return["StageResult(DONE)"]
    
    Start --> CollectExp
    CollectExp --> MergeRefine
    MergeRefine --> LoadRoles
    LoadRoles --> GenPerspectives
    GenPerspectives --> Synthesize
    Synthesize --> WriteOutput
    WriteOutput --> Return
```

**Diagram: Stage 14 Execution Flow**

**Sources:** [researchclaw/pipeline/stage_impls/_analysis.py:34-165]()

### Evidence Collection and Refinement Merging

A critical part of Stage 14 is reconciling results from initial runs (Stage 12) and refined iterations (Stage 13). The system performs a comparative analysis between the best run found in the raw logs and the best version produced by the iterative refinement loop.

1. **Primary Metric Extraction:** It identifies the primary metric based on `config.experiment.metric_key` [researchclaw/pipeline/stage_impls/_analysis.py:97-100]().
2. **Comparison:** It compares the `mean` value of existing metrics against the refined version's metrics [researchclaw/pipeline/stage_impls/_analysis.py:138-141]().
3. **Data Enrichment:** If the refined version is superior (or if no prior data exists), the system rebuilds the `metrics_summary` using the refinement data [researchclaw/pipeline/stage_impls/_analysis.py:147-162]().

**Sources:** [researchclaw/pipeline/stage_impls/_analysis.py:57-162]()

### Multi-Agent Debate Roles

Stage 14 uses three specialized analysis perspectives defined in `DEBATE_ROLES_ANALYSIS` at [researchclaw/pipeline/stage_impls/_analysis.py:22-25]():

| Role | Focus |
|------|-------|
| **optimist** | Highlights positive results and strengths of the experimental outcomes. |
| **skeptic** | Critical evaluation of claims, validity, and statistical significance. |
| **methodologist** | Focuses on technical rigor, reproducibility, and experimental protocol quality. |

**Sources:** [researchclaw/pipeline/stage_impls/_analysis.py:22-25]()

---

## Stage 15: Research Decision

### Decision Parsing: `_parse_decision()`

Located at [researchclaw/pipeline/stage_impls/_analysis.py:241-263](), this function extracts the decision keyword from LLM response text using regex patterns.

**Implementation Rules:**
- **Keyword Priority:** It searches for `pivot`, `refine`, and `proceed` in that order [researchclaw/pipeline/stage_impls/_analysis.py:250-256]().
- **Default:** If no keyword is matched, it defaults to `proceed` [researchclaw/pipeline/stage_impls/_analysis.py:262]().

**Sources:** [researchclaw/pipeline/stage_impls/_analysis.py:241-263]()

### Decision Outcomes

The decision from Stage 15 is returned as a `StageResult` [researchclaw/pipeline/executor.py:18-26]() with a `decision` field that the `runner.py` uses to control the next stage.

| Decision | Action | Loop Target |
|----------|--------|-------------|
| **PROCEED** | Advance to paper writing | Stage 16 |
| **PIVOT** | Fundamental change in hypothesis | Stage 8 |
| **REFINE** | Additional code/parameter tuning | Stage 13 |

**Sources:** [researchclaw/pipeline/runner.py:19-26](), [researchclaw/pipeline/stage_impls/_analysis.py:218-238]()

---

## Experiment Diagnosis and Metrics

Following Stage 14, the system can trigger an automated diagnosis via `_run_experiment_diagnosis()` [researchclaw/pipeline/runner.py:209-232](). This function performs deep introspection of experiment logs to identify hidden failures or metric anomalies.

Furthermore, `_collect_content_metrics()` is used during pipeline summary generation to aggregate verification scores and citation statistics from across the run [researchclaw/pipeline/runner.py:154-203]().

**Outputs:**
- `experiment_diagnosis.json`: Structured quality assessment.
- `pipeline_summary.json`: Aggregated metrics including `citation_verify_score` [researchclaw/pipeline/runner.py:41-68]().

**Sources:** [researchclaw/pipeline/runner.py:41-68](), [researchclaw/pipeline/runner.py:154-232]()

---

## Testing and Validation

Phase F functionality is validated through unit tests focusing on decision parsing and artifact handling.

| Test Component | Purpose |
|----------------|---------|
| `test_valid_json_array` | Ensures the decision agent can parse JSON-formatted decision lists [tests/test_decision_agent.py:77-99](). |
| `test_heuristic_decide` | Validates rule-based fallback when LLM parsing fails [tests/test_decision_agent.py:158-189](). |
| `test_execute_pipeline_stops_on_failed_stage` | Verifies the runner correctly handles failure in analysis stages [tests/test_rc_runner.py:100-124](). |
| `test_execute_pipeline_stops_on_paused_stage` | Verifies checkpointing when a stage (like iterative refinement) pauses [tests/test_rc_runner.py:126-156](). |

**Sources:** [tests/test_decision_agent.py:77-189](), [tests/test_rc_runner.py:100-156]()

---

# Page: Phase G: Paper Writing

# Phase G: Paper Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)

</details>



## Purpose and Scope

Phase G (Paper Writing) transforms experimental results and analysis into a conference-ready academic paper through a four-stage process: outline generation, multi-section drafting, peer review, and revision. This phase covers **stages 16-19** of the 23-stage pipeline and produces markdown drafts that are later converted to LaTeX in Phase H.

The implementation is primarily contained within `researchclaw/pipeline/stage_impls/_paper_writing.py` [researchclaw/pipeline/stage_impls/_paper_writing.py:1-214]() (Stages 16-17) and `researchclaw/pipeline/stage_impls/_review_publish.py` [researchclaw/pipeline/stage_impls/_review_publish.py:1-285]() (Stages 18-19).

---

## Overview of Phase G

Phase G consists of four sequential stages that progressively build a complete academic paper. The phase relies heavily on the `PromptManager` to load stage-specific templates and the `ACPClient` to maintain context if a persistent agent session is active [researchclaw/llm/acp_client.py:61-67]().

### System Architecture and Data Flow

The following diagram maps the logical stages to the specific implementation functions and file entities.

Title: Phase G Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "Phase G: Paper Writing"
        S16["Stage 16: PAPER_OUTLINE<br/>_execute_paper_outline"]
        S17["Stage 17: PAPER_DRAFT<br/>_execute_paper_draft"]
        S18["Stage 18: PEER_REVIEW<br/>_execute_peer_review"]
        S19["Stage 19: PAPER_REVISION<br/>_execute_paper_revision"]
    end
    
    S16 -->|outline.md| S17
    S17 -->|paper_draft.md| S18
    S18 -->|reviews.md| S19
    S19 -->|paper_revised.md| Next["Stage 20: QUALITY_GATE"]
    
    subgraph "Implementation Entities"
        PW["researchclaw/pipeline/stage_impls/_paper_writing.py"]
        RP["researchclaw/pipeline/stage_impls/_review_publish.py"]
        H["researchclaw/pipeline/_helpers.py"]
    end
    
    S16 -.->|defined in| PW
    S17 -.->|defined in| PW
    S18 -.->|defined in| RP
    S19 -.->|defined in| RP
    
    S17 -.->|calls| CM["_collect_raw_experiment_metrics"]
    S18 -.->|calls| CE["_collect_experiment_evidence"]
```

**Sources:** [researchclaw/pipeline/stages.py:20-23](), [researchclaw/pipeline/stage_impls/_paper_writing.py:56-147](), [researchclaw/pipeline/stage_impls/_review_publish.py:138-185]()

---

## Stage 16: Paper Outline

Stage 16 generates a structured outline using `_execute_paper_outline`. It serves as a blueprint for the multi-section writing in Stage 17.

### Execution Flow

The function constructs a context preamble using `_build_context_preamble` which includes analysis from Stage 14 and decisions from Stage 15 [researchclaw/pipeline/stage_impls/_paper_writing.py:67-73]().

1. **Context Loading**: Reads the best analysis via `_read_best_analysis` and the `decision.md` file [researchclaw/pipeline/stage_impls/_paper_writing.py:65-66]().
2. **Iteration Feedback**: If the pipeline is in a multi-round refinement loop, it reads `iteration_context.json` to inject prior reviewer feedback into the outline prompt [researchclaw/pipeline/stage_impls/_paper_writing.py:77-92]().
3. **Style Injection**: Loads the `academic_style_guide` block from `PromptManager` [researchclaw/pipeline/stage_impls/_paper_writing.py:101-104]().
4. **LLM Generation**: Calls the LLM with the `paper_outline` stage prompt. If the LLM returns an empty string (common in reasoning models reaching token limits), it retries with 2x tokens [researchclaw/pipeline/stage_impls/_paper_writing.py:125-135]().

**Sources:** [researchclaw/pipeline/stage_impls/_paper_writing.py:56-147](), [researchclaw/pipeline/_helpers.py:34-44]()

---

## Stage 17: Paper Draft

Stage 17, implemented in `_execute_paper_draft`, converts the outline into a complete draft.

### Data Integrity Enforcement

Before writing, the system calls `_collect_raw_experiment_metrics` to ensure real data exists and to prevent hallucination [researchclaw/pipeline/stage_impls/_paper_writing.py:150-214]().

*   **Logic**: It scans `stage-*/runs/*.json` files for experiment outputs [researchclaw/pipeline/stage_impls/_paper_writing.py:161-162]().
*   **Simulation Guard**: It explicitly skips any run payload where `status == "simulated"` to ensure only real experiment results reach the paper [researchclaw/pipeline/stage_impls/_paper_writing.py:173-174]().
*   **Infrastructure Filter**: It filters out non-result infrastructure keys like `GPU_MEMORY`, `BATCH_SIZE`, or `SEED_COUNT` using the `_INFRA_KEYS` set to prevent reporting hardware specs as research findings [researchclaw/pipeline/stage_impls/_paper_writing.py:187-192]().

### Literature-First Mode

The system detects if a topic is a survey or review via `_topic_is_literature_first`. In these cases, it bypasses hard blocks regarding missing experiment metrics because these topics are grounded in existing work rather than novel experiments [researchclaw/pipeline/stage_impls/_paper_writing.py:40-53]().

**Sources:** [researchclaw/pipeline/stage_impls/_paper_writing.py:150-214](), [researchclaw/pipeline/stage_impls/_paper_writing.py:40-53]()

---

## Stage 18: Peer Review

Implemented in `_execute_peer_review`, this stage performs automated critique of the draft [researchclaw/pipeline/stage_impls/_review_publish.py:138-185]().

### Evidence-Based Critique

The reviewer is provided with "Actual Experiment Evidence" via `_collect_experiment_evidence` [researchclaw/pipeline/stage_impls/_review_publish.py:64-131](). This includes:
1.  **Code Audit**: The first 3000 characters of the experiment's `main.py` [researchclaw/pipeline/stage_impls/_review_publish.py:74]().
2.  **Runtime Logs**: Actual `metrics`, `elapsed_sec`, and `stderr` excerpts from sandbox runs [researchclaw/pipeline/stage_impls/_review_publish.py:77-92]().
3.  **Refinement History**: Iteration counts and convergence status from `refinement_log.json` [researchclaw/pipeline/stage_impls/_review_publish.py:95-107]().
4.  **Trial Count Verification**: The system counts actual JSON run files and warns the reviewer if the paper claims a different number of trials [researchclaw/pipeline/stage_impls/_review_publish.py:112-122]().

### Quality Issue Injection

If the drafting stage detected quality warnings (e.g., section imbalance), these are passed to the reviewer as `AUTOMATED QUALITY ISSUES` to ensure they are addressed in the critique [researchclaw/pipeline/stage_impls/_review_publish.py:152-164]().

**Sources:** [researchclaw/pipeline/stage_impls/_review_publish.py:64-185]()

---

## Stage 19: Paper Revision

Stage 19, `_execute_paper_revision`, uses the `reviews.md` to update `paper_draft.md`.

### Implementation Logic

Title: Paper Revision and Post-Processing Flow
```mermaid
graph LR
    subgraph "Stage 19: _execute_paper_revision"
        R1["Read Draft & Reviews"]
        R2["LLM Revision Call"]
        R3["Length Guard Enforcement"]
        R4["Disclaimer Stripping"]
    end
    
    R1 --> R2
    R2 --> R3
    R3 --> R4
    
    subgraph "Code Entities"
        LG["word_count > 8000"]
        DS["_sanitize_fabricated_data"]
    end
    
    R3 -.-> LG
    R4 -.-> DS
```

*   **Length Guard**: If the revised draft exceeds 8000 words, it is truncated to prevent LLM "runaway" verbosity [researchclaw/pipeline/stage_impls/_review_publish.py:243-252]().
*   **Fabrication Sanitization**: The system calls `_sanitize_fabricated_data` to remove placeholder or obviously fake data strings that LLMs sometimes insert during revision [researchclaw/pipeline/stage_impls/_review_publish.py:175]().

**Sources:** [researchclaw/pipeline/stage_impls/_review_publish.py:196-285](), [researchclaw/pipeline/stage_impls/_review_publish.py:175]()

---

## Key Utility Functions

### Data Collection Helpers

| Function | File | Purpose |
| :--- | :--- | :--- |
| `_collect_raw_experiment_metrics` | `_paper_writing.py` | Scans run JSONs for real numbers; filters infra logs [researchclaw/pipeline/stage_impls/_paper_writing.py:150-214](). |
| `_collect_experiment_evidence` | `_review_publish.py` | Aggregates code, logs, and trial counts for reviewers [researchclaw/pipeline/stage_impls/_review_publish.py:64-131](). |
| `_read_best_analysis` | `_helpers.py` | Retrieves the most successful analysis artifact from Phase F [researchclaw/pipeline/stage_impls/_paper_writing.py:65](). |

### Text Processing Helpers

| Function | File | Purpose |
| :--- | :--- | :--- |
| `_extract_paper_title` | `_helpers.py` | Uses regex to find the H1 title in markdown [researchclaw/pipeline/stage_impls/_paper_writing.py:24](). |
| `_topic_constraint_block` | `_helpers.py` | Injects "HARD TOPIC CONSTRAINT" text into prompts [researchclaw/pipeline/stage_impls/_paper_writing.py:31](). |

**Sources:** [researchclaw/pipeline/stage_impls/_paper_writing.py:150-214](), [researchclaw/pipeline/stage_impls/_review_publish.py:64-131](), [researchclaw/pipeline/stage_impls/_paper_writing.py:24-31]()

---

# Page: Phase H: Finalization

# Phase H: Finalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



## Purpose and Scope

Phase H: Finalization encompasses the final four stages (20-23) of the `AutoResearchClaw` pipeline, transforming the completed paper draft into publication-ready deliverables. This phase ensures quality control, archives research knowledge, generates conference-ready LaTeX output, and validates citation integrity before final delivery.

This document covers:
- **Stage 20: Quality Gate** — Automated review and scoring with rollback logic.
- **Stage 21: Knowledge Archive** — Long-term persistence and lesson extraction.
- **Stage 22: LaTeX Export** — Markdown-to-LaTeX conversion with conference templates.
- **Stage 23: Citation Verification** — Four-layer validation against real-world academic databases.

---

## Phase H Overview: The Finalization Pipeline

The pipeline transitions from a revised Markdown draft to a verified LaTeX package.

```mermaid
graph LR
    S19["Stage 19:<br/>PAPER_REVISION"] --> S20["Stage 20:<br/>QUALITY_GATE"]
    S20 -- "score < threshold" --> S16["Stage 16:<br/>PAPER_OUTLINE (Rollback)"]
    S20 -- "score >= threshold" --> S21["Stage 21:<br/>KNOWLEDGE_ARCHIVE"]
    S21 --> S22["Stage 22:<br/>EXPORT_PUBLISH"]
    S22 --> S23["Stage 23:<br/>CITATION_VERIFY"]
    S23 --> End(["Deliverables:<br/>paper.tex<br/>references_verified.bib"])
```

**Sources:** [researchclaw/pipeline/stages.py:19-26](), [researchclaw/pipeline/runner.py:19-26](), [researchclaw/pipeline/contracts.py:178-204]()

---

## Stage 20: Quality Gate

### Purpose
Stage 20 (`QUALITY_GATE`) acts as a terminal automated gate. It assesses the paper's readiness for publication using a multi-dimensional rubric. If the quality score falls below the threshold, the pipeline triggers a `DECISION_ROLLBACK` to Stage 16 [researchclaw/pipeline/stages.py:20-21]().

### Implementation and Scoring
The system evaluates the draft by calculating content authenticity and structural metrics.

- **Template Detection:** `_collect_content_metrics` imports `researchclaw.quality` to call `compute_template_ratio`, measuring the fraction of text matching standard academic templates to detect over-reliance on boilerplate [researchclaw/pipeline/runner.py:168-172]().
- **Rollback Logic:** The pipeline runner tracks the sequence of stages and handles transitions. If a gate fails, the `DECISION_ROLLBACK` constant defines the return point (Stage 16) to restart from the outlining phase [researchclaw/pipeline/stages.py:20-23]().
- **Contract:** Requires `paper_revised.md` and produces `quality_report.json`. The Definition of Done (DoD) requires the quality score to meet the threshold and receive approval [researchclaw/pipeline/contracts.py:179-186]().

**Sources:** [researchclaw/pipeline/runner.py:154-203](), [researchclaw/pipeline/contracts.py:179-186](), [researchclaw/pipeline/stages.py:19-26]()

---

## Stage 21: Knowledge Archive

### Purpose
Stage 21 (`KNOWLEDGE_ARCHIVE`) persists the research findings into the `knowledge_base` and extracts lessons for the `EvolutionStore`. This enables cross-run learning where future pipelines benefit from the successes or failures of the current run [researchclaw/pipeline/runner.py:16-17]().

### Data Flow
The `runner.py` utilizes `write_stage_to_kb` to commit artifacts to the configured backend. Simultaneously, `extract_lessons` parses the run's history to update the `EvolutionStore`.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        ArchiveFunc["runner.py:execute_pipeline()"]
        KBFunc["knowledge.base:write_stage_to_kb()"]
        EvoFunc["evolution:extract_lessons()"]
        EvoStore["evolution:EvolutionStore"]
    end

    Artifacts["Stage_Artifacts"] --> ArchiveFunc
    ArchiveFunc --> KBFunc
    ArchiveFunc --> EvoFunc
    EvoFunc --> EvoStore
    KBFunc --> Storage["KB_Backend"]
```

**Sources:** [researchclaw/pipeline/runner.py:16-17](), [researchclaw/pipeline/contracts.py:187-193](), [researchclaw/evolution.py:1-20]()

---

## Stage 22: Export & Publish

### Purpose
Stage 22 (`EXPORT_PUBLISH`) converts the internal Markdown representation into a complete LaTeX document using `ConferenceTemplate` definitions for venues like NeurIPS, ICLR, and ICML [researchclaw/templates/conference.py:1-9]().

### The Conversion Pipeline
The conversion process involves template rendering and automated repair:
1. **Template Rendering:** `ConferenceTemplate` in `researchclaw/templates/conference.py` renders the preamble, author blocks (handling venue-specific formats like ICML or RevTeX), and bibliography footers [researchclaw/templates/conference.py:37-124]().
2. **Author Formatting:** Handles specific requirements for `icmlauthorlist`, `affiliation`, and `emailAdd` based on the `author_format` field [researchclaw/templates/conference.py:140-160]().
3. **Automated Compilation and Repair:** The `compile_latex` utility in `researchclaw/templates/compiler.py` attempts to build the PDF using `pdflatex`. It includes a self-healing loop (up to 3 attempts) that:
    - Sanitizes `.bib` files (escaping bare `&`) [researchclaw/templates/compiler.py:89-94]().
    - Strips problematic Unicode (e.g., U+202F) from `.tex` [researchclaw/templates/compiler.py:96-100]().
    - Fixes escaped braces in `tabular` environments [researchclaw/templates/compiler.py:176-183]().
    - Applies Cyrillic-to-Latin transliteration for author names to prevent `pdflatex` encoding crashes [researchclaw/templates/compiler.py:26-39]().

**Sources:** [researchclaw/templates/conference.py:21-160](), [researchclaw/templates/compiler.py:54-161](), [researchclaw/templates/compiler.py:164-183]()

---

## Stage 23: Citation Verification

### Purpose
Stage 23 (`CITATION_VERIFY`) is the final safeguard against LLM hallucinations. It validates every entry in the bibliography against real-world academic metadata using a multi-layer strategy [researchclaw/literature/verify.py:1-18]().

### The Verification Engine
The system produces a `verification_report.json` which is consumed by the pipeline runner to generate final content authenticity metrics.
- **Verification Strategy:** The engine uses `verify_by_arxiv_id` (L1) and title similarity checks (L3) to classify citations as `VERIFIED`, `SUSPICIOUS`, or `HALLUCINATED` [researchclaw/literature/verify.py:43-49](), [researchclaw/literature/verify.py:183-216]().
- **Similarity Scoring:** `title_similarity` uses a word-overlap Jaccard-ish metric to compare the expected title against API results [researchclaw/literature/verify.py:158-172]().
- **Metric Collection:** `_collect_content_metrics` reads the `verification_report.json` from `stage-23` to calculate `total_citations`, `verified_citations`, and the `citation_verify_score` [researchclaw/pipeline/runner.py:183-201]().
- **Contract:** Requires `paper_revised.md` and produces `verification_report.json` and `references_verified.bib` [researchclaw/pipeline/contracts.py:194-204]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        Runner["runner.py:_collect_content_metrics()"]
        VerifyFunc["literature.verify:VerificationReport"]
        ArxivCheck["literature.verify:verify_by_arxiv_id()"]
        Contract["contracts.py:Stage.CITATION_VERIFY"]
    end

    VerifyFunc --> ReportFile["verification_report.json"]
    ReportFile --> Runner
    Runner --> Summary["pipeline_summary.json"]
    Contract --> ArxivCheck
    ArxivCheck --> VerifyFunc
```

**Sources:** [researchclaw/pipeline/runner.py:183-201](), [researchclaw/pipeline/contracts.py:194-204](), [researchclaw/literature/verify.py:43-116](), [researchclaw/literature/verify.py:183-216]()

---

## Summary of Finalization Artifacts

| Stage | Key Code Reference | Primary Artifact | Purpose |
|-------|--------------|------------------|---------|
| 20 | `Stage.QUALITY_GATE` | `quality_report.json` | Pass/Fail score for the research run. |
| 21 | `Stage.KNOWLEDGE_ARCHIVE` | `archive.md` | Retrospective + reproducibility bundle. |
| 22 | `Stage.EXPORT_PUBLISH` | `paper.tex` | Conference-ready LaTeX source code. |
| 23 | `Stage.CITATION_VERIFY` | `verification_report.json` | Integrity report of all used references. |

**Sources:** [researchclaw/pipeline/runner.py:41-68](), [researchclaw/pipeline/contracts.py:178-204]()

---

# Page: Stage Execution System

# Stage Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_executor.py](tests/test_rc_executor.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This document explains how individual pipeline stages are executed in AutoResearchClaw. It covers the core execution machinery, the `StageResult` data structure, contract validation, and error handling. For information about the overall 23-stage pipeline flow and phase transitions, see [The 23-Stage Pipeline](#3).

---

## Overview

The stage execution system is the runtime engine that orchestrates individual stage execution. Each stage in the pipeline is implemented as a Python function that accepts standardized inputs (stage directory, run directory, configuration, adapters, LLM client) and returns a `StageResult` object. The executor validates inputs before execution, runs the stage function, validates outputs against contracts, handles errors, and writes metadata.

**Sources:** [researchclaw/pipeline/executor.py:1-37](), [researchclaw/pipeline/executor.py:237-260]()

---

## Core Data Structures

### StageResult

The `StageResult` dataclass encapsulates the outcome of executing a single stage. It is a frozen (immutable) dataclass that serves as the return value from all stage executor functions.

```python
@dataclass(frozen=True)
class StageResult:
    stage: Stage                      # Which stage was executed
    status: StageStatus               # DONE, FAILED, BLOCKED_APPROVAL, PAUSED
    artifacts: tuple[str, ...]        # Output filenames (e.g. "goal.md")
    error: str | None = None          # Error message if failed
    decision: str = "proceed"         # Decision: proceed, pivot, refine, block, retry, resume
    evidence_refs: tuple[str, ...] = ()  # Full paths for evidence (e.g. "stage-01/goal.md")
```

| Field | Type | Description |
|-------|------|-------------|
| `stage` | `Stage` | The stage enum value (e.g., `Stage.TOPIC_INIT`) [researchclaw/pipeline/stages.py:22-63]() |
| `status` | `StageStatus` | Execution status: `DONE`, `FAILED`, `BLOCKED_APPROVAL`, `PAUSED` [researchclaw/pipeline/stages.py:65-74]() |
| `artifacts` | `tuple[str, ...]` | Relative output filenames (e.g., `("goal.md",)`) [researchclaw/pipeline/executor.py:64-64]() |
| `error` | `str \| None` | Human-readable error message if status is `FAILED` or `PAUSED` |
| `decision` | `str` | Pipeline decision: `"proceed"`, `"pivot"`, `"refine"`, `"block"`, `"retry"`, `"resume"` |

**Sources:** [researchclaw/pipeline/executor.py:64-64](), [researchclaw/pipeline/stages.py:65-74](), [tests/test_rc_executor.py:103-113]()

---

## Stage Executor Architecture

### Executor Map

All stage implementations are registered in a central mapping within the executor logic, which associates each `Stage` enum value with its corresponding implementation function. These functions are imported from specialized modules under `stage_impls/`.

**Code Entity Bridge: Stage Implementation Mapping**

| Stage Enum | Implementation Function | Source File |
|------------|-------------------------|-------------|
| `TOPIC_INIT` | `_execute_topic_init` | [researchclaw/pipeline/stage_impls/_topic.py:105-106]() |
| `SEARCH_STRATEGY` | `_execute_search_strategy` | [researchclaw/pipeline/stage_impls/_literature.py:113-114]() |
| `HYPOTHESIS_GEN` | `_execute_hypothesis_gen` | [researchclaw/pipeline/stage_impls/_synthesis.py:126-127]() |
| `EXPERIMENT_RUN` | `_execute_experiment_run` | [researchclaw/pipeline/stage_impls/_execution.py:148-148]() |
| `PEER_REVIEW` | `_execute_peer_review` | [researchclaw/pipeline/stage_impls/_review_publish.py:181-181]() |

**Sources:** [researchclaw/pipeline/executor.py:105-186](), [tests/test_rc_executor.py:93-101]()

---

## Execution Flow

### Main Entry Point: `execute_stage()`

The `execute_stage()` function is the primary entry point for running a single stage. It orchestrates the entire execution lifecycle, including directory creation, contract validation, and metadata persistence.

**Code Entity Bridge: Stage Execution Logic**

```mermaid
graph TD
    Start["execute_stage() in executor.py"] --> CreateDir["Create stage_dir via Path.mkdir()"]
    
    CreateDir --> CheckContract["Load StageContract from CONTRACTS[stage]"]
    CheckContract --> ValidateInputs["_read_prior_artifact() search loop"]
    
    ValidateInputs -->|Missing| ReturnFailed["StageResult(status=FAILED)"]
    ValidateInputs -->|OK| CreateLLM["create_llm_client() via LLMConfig"]
    
    CreateLLM --> RunExecutor["Call stage-specific executor function"]
    
    RunExecutor --> CatchExc["Try/Except Block"]
    CatchExc -->|Exception| LogError["StageResult(status=FAILED, decision='retry')"]
    CatchExc -->|Success| ValidateOutputs["Check artifacts exist in stage_dir"]
    
    ValidateOutputs -->|OK| CheckGate{"Is stage a gate? (5, 9, 20)"}
    
    CheckGate -->|Yes| GateLogic["Check --auto-approve flag or HITL session"]
    CheckGate -->|No| WriteMeta["_write_stage_meta() writes decision.json"]
    
    GateLogic --> WriteMeta
    WriteMeta --> Return["Return StageResult"]
```

**Sources:** [researchclaw/pipeline/executor.py:21-30](), [researchclaw/pipeline/executor.py:91-98](), [researchclaw/pipeline/stages.py:109-115](), [researchclaw/pipeline/runner.py:18-18]()

---

## Contract Validation System

### Stage Contracts and Artifacts

Each stage has a contract defined in the system that specifies required inputs and expected outputs. The system ensures that data flowing between stages is consistent and verified by searching for artifacts in prior stage directories using `_read_prior_artifact`. The `_select_output_files` helper adjusts expectations based on the experiment mode (e.g., `collider_agent`).

For details, see [Stage Contracts and Artifacts](#4.1).

**Sources:** [researchclaw/pipeline/contracts.py:30-30](), [researchclaw/pipeline/executor.py:40-49](), [researchclaw/pipeline/executor.py:91-91](), [tests/test_rc_executor.py:197-212]()

---

## Gate Stages and Human-in-the-Loop

### Gate Mechanism

The pipeline includes three synchronization points (Stages 5, 9, and 20) where execution halts for human review unless the `--auto-approve` flag is provided. This is managed via the `gate_required()` check and `TransitionOutcome` logic. The `_run_hitl_pre_stage` and `_run_hitl_post_stage` helpers manage interaction with the `HITLSession`.

For details, see [Gate Stages and Human-in-the-Loop](#4.2).

**Sources:** [researchclaw/pipeline/stages.py:109-122](), [researchclaw/pipeline/stages.py:213-217](), [researchclaw/pipeline/executor.py:200-202]()

---

## Iterative Refinement Loop

### Stage 13: Self-Healing

Stage 13 (`ITERATIVE_REFINE`) implements a specialized refinement loop that detects execution failures or poor experimental results and triggers iterative code repair or parameter tuning. It utilizes `_execute_iterative_refine` to manage the feedback loop between results and code adjustments.

For details, see [Iterative Refinement Loop](#4.3).

**Sources:** [researchclaw/pipeline/executor.py:149-149](), [researchclaw/pipeline/stages.py:46-46]()

---

## Stage Metadata and Health Tracking

### decision.json and Checkpoints

The system maintains state through `decision.json` files in each stage directory and a root `checkpoint.json` for the entire run. This allows the pipeline to resume from the last successful stage.

**Code Entity Bridge: Metadata Persistence**

| File | Entity | Purpose |
|------|--------|---------|
| `decision.json` | `_write_stage_meta()` | Records stage status, decision, and artifacts. [researchclaw/pipeline/executor.py:98-98]() |
| `checkpoint.json` | `_write_checkpoint()` | Atomic update of the last completed stage ID via temp file rename. [researchclaw/pipeline/runner.py:78-108]() |
| `heartbeat.json` | `_write_heartbeat()` | PID and timestamp for sentinel watchdog monitoring. [researchclaw/pipeline/runner.py:110-124]() |
| `pipeline_summary.json` | `_write_pipeline_summary()` | Final run statistics including content metrics and citation scores. [researchclaw/pipeline/runner.py:71-76]() |

**Sources:** [researchclaw/pipeline/executor.py:98-98](), [researchclaw/pipeline/runner.py:78-124](), [tests/test_rc_executor.py:115-119]()

---

## LLM Integration in Stages

### Prompt Rendering

Stages use the `PromptManager` to load and render templates. If an `evolution_overlay` is available from the `EvolutionStore`, it is injected into the prompt via `pm.for_stage()` to provide lessons from previous failed runs. The `_chat_with_prompt` helper handles the actual LLM interaction.

```python
# Example prompt rendering logic
sp = pm.for_stage(
    "peer_review",
    evolution_overlay=_get_evolution_overlay(run_dir),
    topic=config.research.topic,
    draft=draft,
    experiment_evidence=experiment_evidence,
)
```

**Sources:** [researchclaw/prompts.py:87-154](), [researchclaw/pipeline/executor.py:20-20](), [researchclaw/pipeline/executor.py:70-70](), [researchclaw/pipeline/executor.py:86-86]()

---

## Error Handling and Fallbacks

### Exception Handling

The executor wraps stage execution in try-except blocks. If a stage fails, it returns a `StageResult` with `status=StageStatus.FAILED`. Non-critical stages (defined in `NONCRITICAL_STAGES`) allow the pipeline to continue even if they fail.

### Decision-Based Rollbacks

Stage 15 (`RESEARCH_DECISION`) can return a decision of `pivot` or `refine`, which triggers a rollback to a previous stage (e.g., `HYPOTHESIS_GEN` or `ITERATIVE_REFINE`) based on the `DECISION_ROLLBACK` mapping.

**Sources:** [researchclaw/pipeline/executor.py:155-159](), [researchclaw/pipeline/stages.py:128-145](), [researchclaw/pipeline/runner.py:20-22]()

---

# Page: Stage Contracts and Artifacts

# Stage Contracts and Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)

</details>



This page documents the **stage contract system** that defines required inputs and outputs for each of the 23 pipeline stages, and explains how artifacts are organized in the run directory. Contracts enforce a data flow guarantee: each stage declares what files or directories it needs as input and what it will produce as output, enabling automatic validation and error detection.

For information about the broader stage execution system and how stages transition, see [Stage Execution System](). For details on gate stages and approval mechanisms, see [Gate Stages and Human-in-the-Loop](). For the iterative refinement loop's specific artifact handling, see [Iterative Refinement Loop]().

---

## Contract System Architecture

Each stage in the pipeline has an associated `StageContract` that specifies input/output requirements, a Definition of Done (DoD), and retry policies.

### Core Data Structures

The contract system uses two primary dataclasses:

**`StageContract`** [[researchclaw/pipeline/contracts.py:19-27]]():
- `stage: Stage` — The pipeline stage this contract applies to.
- `input_files: tuple[str, ...]` — Artifact names required from prior stages.
- `output_files: tuple[str, ...]` — Artifact names this stage must create.
- `dod: str` — Human-readable "Definition of Done" for validation.
- `error_code: str` — Unique diagnostic code (e.g., `E01_INVALID_GOAL`).
- `max_retries: int` — Maximum number of automated retry attempts (defaults to 1).
- `collider_output_files: tuple[str, ...]` — Alternative outputs used when running in `collider_agent` mode [[researchclaw/pipeline/executor.py:40-48]]().

**`StageResult`** [[researchclaw/pipeline/_helpers.py:64-64]]():
- A record of a stage execution attempt containing the status, produced artifacts, and any transition decisions (e.g., `proceed`, `pivot`).

**Sources:** [[researchclaw/pipeline/contracts.py:19-27]](), [[researchclaw/pipeline/executor.py:40-48]](), [[researchclaw/pipeline/_helpers.py:64-64]]()

---

## Artifact Naming Conventions

Artifacts follow consistent naming patterns to enable cross-stage references and automated discovery:

| Artifact Type | Naming Pattern | Example |
|---------------|----------------|---------|
| Markdown documents | `{name}.md` | `goal.md`, `hypotheses.md`, `synthesis.md` |
| JSON metadata | `{name}.json` | `decision.json`, `schedule.json`, `hardware_profile.json` |
| YAML configurations | `{name}.yaml` | `exp_plan.yaml`, `search_plan.yaml` |
| JSONL data | `{name}.jsonl` | `candidates.jsonl`, `shortlist.jsonl` |
| Directories | `{name}/` | `cards/`, `experiment/`, `runs/` |

**Directory artifacts** (ending with `/`) represent collections of related files. For example:
- `cards/` contains structured knowledge cards from literature [[researchclaw/pipeline/contracts.py:73-73]]().
- `experiment/` contains the generated multi-file Python project [[researchclaw/pipeline/contracts.py:104-104]]().
- `runs/` contains execution results from the sandbox or remote environment [[researchclaw/pipeline/contracts.py:121-121]]().

**Sources:** [[researchclaw/pipeline/contracts.py:31-205]](), [[researchclaw/pipeline/executor.py:80-92]]()

---

## Stage Directory Structure

### Directory Layout

Each pipeline run creates a timestamped run directory. Within it, each stage is isolated in its own folder (e.g., `stage-01`).

```
run-2024-01-15T10-30-45/
├── stage-01/
│   ├── goal.md
│   ├── hardware_profile.json
│   └── stage_meta.json
├── stage-04/
│   ├── candidates.jsonl
│   └── stage_meta.json
├── stage-10/
│   ├── experiment/
│   │   ├── main.py
│   │   └── model.py
│   ├── experiment_spec.md
│   └── stage_meta.json
└── stage-13/
    ├── experiment_final/
    ├── refinement_log.json
    └── stage_meta.json
```

### Metadata Files

Every stage directory contains a metadata file produced by `_write_stage_meta()` [[researchclaw/pipeline/_helpers.py:98-98]](). This file acts as the persistent record of the stage's outcome.

**Stage Metadata structure** (recorded in `stage_meta.json`):
- `status`: "done", "failed", or "paused" [[researchclaw/pipeline/stages.py:24-24]]().
- `decision`: The transition command (e.g., "proceed", "pivot", "refine").
- `output_artifacts`: List of files/folders created.
- `evidence_refs`: Relative paths to the actual artifact files for traceability.

**Sources:** [[researchclaw/pipeline/_helpers.py:98-98]](), [[researchclaw/pipeline/stages.py:24-24]]()

---

## Contract Validation Flow

### Validation Architecture

The execution system ensures that the "Code Entity Space" (Python functions) respects the "Natural Language Space" (Research requirements) defined in the contracts.

Title: Stage Execution and Contract Validation
```mermaid
graph TD
    subgraph "Stage Lifecycle [executor.py]"
        Start["execute_stage(stage)"]
        GetContract["CONTRACTS[stage]"]
        CheckInput["_read_prior_artifact()"]
        RunExec["_STAGE_EXECUTORS[stage]()"]
        CheckOutput["Validate Artifacts Exist"]
        WriteMeta["_write_stage_meta()"]
    end

    subgraph "Code Entities"
        ContractsPy["contracts.py: StageContract"]
        ExecutorPy["executor.py: execute_stage"]
        StageImpls["stage_impls/*.py: _execute_X"]
    end

    GetContract -.-> ContractsPy
    CheckInput -.-> ExecutorPy
    RunExec -.-> StageImpls
    WriteMeta -.-> ExecutorPy
```

**Sources:** [[researchclaw/pipeline/executor.py:21-35]](), [[researchclaw/pipeline/contracts.py:29-205]]()

### Input Discovery

Stages do not receive direct file paths; they declare dependencies. The system uses `_read_prior_artifact()` [[researchclaw/pipeline/_helpers.py:91-91]]() to scan previous stage directories in reverse order. This allows the pipeline to use the most recent version of an artifact (e.g., using `experiment_final/` from Stage 13 instead of the original `experiment/` from Stage 10).

### Output Enforcement

After a stage executor (like `_execute_code_generation` [[researchclaw/pipeline/executor.py:140-140]]()) returns, the system iterates through the `output_files` defined in `StageContract` [[researchclaw/pipeline/contracts.py:19-27]](). If a required file is missing or a directory is empty, the stage is marked as failed.

**Sources:** [[researchclaw/pipeline/executor.py:21-29]](), [[researchclaw/pipeline/contracts.py:19-27]](), [[researchclaw/pipeline/_helpers.py:91-91]]()

---

## Complete Contract Registry

The following table summarizes the mandatory contracts for the 8 phases of the pipeline.

| Phase | Stage | Input Artifacts | Output Artifacts | DoD (Definition of Done) |
|-------|-------|-----------------|------------------|--------------------------|
| **A** | 01: TOPIC_INIT | (None) | `goal.md`, `hardware_profile.json` | SMART goal statement with topic/scope [[researchclaw/pipeline/contracts.py:31-38]]() |
| **B** | 04: LIT_COLLECT | `search_plan.yaml` | `candidates.jsonl` | Papers collected from specified sources [[researchclaw/pipeline/contracts.py:54-61]]() |
| **C** | 08: HYPOTHESIS_GEN | `synthesis.md` | `hypotheses.md` | >=2 falsifiable research hypotheses [[researchclaw/pipeline/contracts.py:85-91]]() |
| **D** | 10: CODE_GEN | `exp_plan.yaml` | `experiment/`, `experiment_spec.md` | Multi-file project + spec document [[researchclaw/pipeline/contracts.py:101-109]]() |
| **E** | 13: ITERATIVE_REFINE | `runs/` | `refinement_log.json`, `experiment_final/` | Edit-run-eval loop converged [[researchclaw/pipeline/contracts.py:126-133]]() |
| **F** | 15: RESEARCH_DECISION | `analysis.md` | `decision.md` | PROCEED/PIVOT decision with evidence [[researchclaw/pipeline/contracts.py:142-148]]() |
| **G** | 17: PAPER_DRAFT | `outline.md` | `paper_draft.md` | Full paper draft with all sections [[researchclaw/pipeline/contracts.py:157-163]]() |
| **H** | 23: CITATION_VERIFY | `paper_revised.md` | `verification_report.json` | Citations verified against real-world APIs [[researchclaw/pipeline/contracts.py:201-206]]() |

**Sources:** [[researchclaw/pipeline/contracts.py:29-206]]()

---

## Artifact Flow Diagram

This diagram maps how specific code entities in the `stage_impls` package consume and produce artifacts defined in `contracts.py`.

Title: Cross-Stage Artifact Flow
```mermaid
graph LR
    subgraph "Phase D: Design"
        S9["_execute_experiment_design"] -- "exp_plan.yaml" --> S10["_execute_code_generation"]
    end

    subgraph "Phase E: Execution"
        S10 -- "experiment/" --> S12["_execute_experiment_run"]
        S12 -- "runs/" --> S13["_execute_iterative_refine"]
    end

    subgraph "Phase G: Writing"
        S13 -- "experiment_final/" --> S22["_execute_export_publish"]
        S16["_execute_paper_outline"] -- "outline.md" --> S17["_execute_paper_draft"]
    end

    S10_Contract["Stage.CODE_GENERATION Contract"] -.-> S10
    S13_Contract["Stage.ITERATIVE_REFINE Contract"] -.-> S13
```

**Sources:** [[researchclaw/pipeline/executor.py:133-149]](), [[researchclaw/pipeline/contracts.py:93-133]]()

---

## Special Artifact Handling

### The Experiment Bundle
Stage 10 produces a directory named `experiment/`. Unlike simple text files, this is a structured Python package. The `CodeAgent` ensures this directory contains a project structure defined in the `exp_plan.yaml` [[researchclaw/pipeline/contracts.py:101-109]]().

### LaTeX Templates and Compilation
Stage 22 (`EXPORT_PUBLISH`) consumes `paper_revised.md` and converts it into a conference-specific LaTeX format using the `markdown_to_latex` converter [[researchclaw/templates/converter.py:52-60]]() and `ConferenceTemplate` system [[researchclaw/templates/conference.py:21-35]](). The system also attempts to compile the resulting `.tex` file using `compile_latex()`, which applies automated repairs for common LaTeX errors [[researchclaw/templates/compiler.py:54-60]]().

### Novelty and Citation Verification
Stage 23 performs post-processing on the final paper. It produces `verification_report.json`, which tracks the authenticity of every cited work based on real-world API checks [[researchclaw/pipeline/contracts.py:201-206]](). Additionally, the `check_novelty` utility can be used during Phase C/D to ensure the proposed hypotheses do not overlap significantly with existing literature [[researchclaw/literature/novelty.py:185-193]]().

**Sources:** [[researchclaw/pipeline/contracts.py:101-206]](), [[researchclaw/templates/conference.py:21-35]](), [[researchclaw/templates/converter.py:52-60]](), [[researchclaw/templates/compiler.py:54-60]](), [[researchclaw/literature/novelty.py:185-193]]()

---

# Page: Gate Stages and Human-in-the-Loop

# Gate Stages and Human-in-the-Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/HITL_GUIDE.md](docs/HITL_GUIDE.md)
- [researchclaw/hitl/adapters/cli_adapter.py](researchclaw/hitl/adapters/cli_adapter.py)
- [researchclaw/hitl/adapters/scripted_adapter.py](researchclaw/hitl/adapters/scripted_adapter.py)
- [researchclaw/hitl/chat.py](researchclaw/hitl/chat.py)
- [researchclaw/hitl/collaboration.py](researchclaw/hitl/collaboration.py)
- [researchclaw/hitl/presets.py](researchclaw/hitl/presets.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_hitl_collaboration.py](tests/test_hitl_collaboration.py)
- [tests/test_hitl_scripted_adapter.py](tests/test_hitl_scripted_adapter.py)

</details>



**Purpose and Scope**: This document explains the gate stage mechanism and the Human-in-the-Loop (HITL) collaboration system in AutoResearchClaw. These features provide critical control points and deep co-creation capabilities, allowing researchers to review, edit, and chat with the AI at pivotal moments in the 23-stage pipeline.

---

## Overview

Gate stages are designated checkpoints where execution blocks until a human reviewer explicitly approves the output or the `--auto-approve` flag bypasses the requirement. AutoResearchClaw v0.4.0 expanded this into a full HITL suite, moving beyond simple binary approvals to include collaborative chat, shared artifact editing, and multi-turn intervention.

### Core Gate Stages
By default, three stages are configured as mandatory gates:
- **Stage 5 (LITERATURE_SCREEN)**: Guards literature quality before extraction. [researchclaw/hitl/presets.py:97-102]()
- **Stage 9 (EXPERIMENT_DESIGN)**: Guards the experiment plan before code generation. [researchclaw/hitl/presets.py:97-102]()
- **Stage 20 (QUALITY_GATE)**: Guards final paper quality before publication export. [researchclaw/hitl/presets.py:97-102]()

**Sources**: [researchclaw/hitl/presets.py:97-102](), [researchclaw/hitl/adapters/scripted_adapter.py:128-136]()

---

## HITL Execution Flow

The system manages HITL through a state machine that pauses execution when specific conditions (reasons) are met. The `CLIAdapter` or `ScriptedHITLAdapter` then resolves these pauses into `HumanAction` values.

### Logic Flow and State Transition
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        WS["WaitingState"]
        HI["HumanInput"]
        HA["HumanAction (Enum)"]
        CA["CLIAdapter"]
        SA["ScriptedHITLAdapter"]
    end

    Start["Pipeline Execution"] --> PauseCheck{"Check HITLConfig"}
    PauseCheck -- "Pause Triggered" --> WS
    WS --> UI["collect_input()"]
    
    UI -- "Terminal Input" --> CA
    UI -- "JSON Script" --> SA
    
    CA --> HI
    SA --> HI
    HI --> HA
    
    HA -- "APPROVE" --> Resume["Continue Pipeline"]
    HA -- "REJECT" --> Rollback["Rollback to Stage X"]
    HA -- "COLLABORATE" --> Chat["CollaborationSession"]
    HA -- "ABORT" --> Exit["Terminate Run"]
```

**Sources**: [researchclaw/hitl/intervention.py:19-24](), [researchclaw/hitl/adapters/cli_adapter.py:105-118](), [researchclaw/hitl/adapters/scripted_adapter.py:122-149]()

---

## Collaboration and Chat Systems

When a stage pauses, the researcher can enter a `CollaborationSession`. This system synchronizes state between the human, the AI, and the local filesystem, allowing for iterative refinement of artifacts.

### Key Components
- **`ChatSession`**: Manages multi-turn conversation. It injects stage-specific context (artifacts, topic, prior summaries) into the AI context window via `build_stage_context`. [researchclaw/hitl/chat.py:48-63](), [researchclaw/hitl/chat.py:178-189]()
- **`CollaborationSession`**: Extends chat with shared workspace capabilities. It tracks `revision_history` and allows the AI to propose file edits using structured tags like `<<<FILE: filename>>>`. [researchclaw/hitl/collaboration.py:23-41](), [researchclaw/hitl/collaboration.py:83-104]()
- **`ChatMessage`**: A dataclass representing individual turns with roles (`human`, `ai`, `system`) and timestamps. [researchclaw/hitl/chat.py:17-27]()

### Collaborative Data Flow
```mermaid
sequenceDiagram
    participant H as "Human (CLI/Web)"
    participant C as "CollaborationSession"
    participant CS as "ChatSession"
    participant L as "LLM (llm_client.chat)"
    participant F as "Filesystem (run_dir)"

    H->>C: human_says("Refine hypothesis 1")
    C->>CS: add_human_message()
    CS->>L: build_llm_messages()
    L-->>CS: "Updated hypothesis <<<FILE: hyp.md>>>...<<<END_FILE>>>"
    CS->>C: ai_responds()
    C->>F: ai_proposes_edit() -> writes to stage-XX/hyp.md
    C-->>H: Display AI message + edit confirmation
    H->>C: finalize()
    C->>F: Save chat_stage_XX.jsonl & revisions_stage_XX.json
```

**Sources**: [researchclaw/hitl/collaboration.py:83-104](), [researchclaw/hitl/collaboration.py:144-181](), [researchclaw/hitl/chat.py:116-137](), [researchclaw/hitl/chat.py:95-114]()

---

## Intervention Modes and Presets

The system supports various presets that dictate how frequently the pipeline pauses. These are defined in `presets.py` and mapped to `HITLConfig`.

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| **`full-auto`** | Bypasses all gates via `enabled=False`. [researchclaw/hitl/presets.py:89-94]() | Quick exploration. |
| **`gate-only`** | Pauses only at stages 5, 9, and 20. [researchclaw/hitl/presets.py:97-102]() | Minimal oversight. |
| **`co-pilot`** | Critical stages + smart triggers; 50 turn chat limit. [researchclaw/hitl/presets.py:12-34]() | **Recommended** for high-quality research. |
| **`step-by-step`** | Pauses after every single stage. [researchclaw/hitl/presets.py:105-110]() | Learning/debugging the pipeline. |
| **`express`** | Only 3 critical gates (8, 9, 20) with editing allowed. [researchclaw/hitl/presets.py:37-54]() | Experienced users. |

**Sources**: [researchclaw/hitl/presets.py:12-111](), [researchclaw/hitl/config.py:5-15]()

---

## Scripted vs. Interactive Adapters

AutoResearchClaw provides two primary ways to handle pauses:

1.  **`CLIAdapter`**: An interactive terminal interface using ANSI colors. It provides a menu for approving, rejecting, editing, or chatting. [researchclaw/hitl/adapters/cli_adapter.py:99-118]()
2.  **`ScriptedHITLAdapter`**: A non-interactive adapter that reads pre-defined interventions from a JSON file. It is used for reproducible ablation studies. [researchclaw/hitl/adapters/scripted_adapter.py:50-61]()

### Scripted Intervention Schema
Scripted interventions allow for automated testing of "expert" corrections.
```json
{
  "topic_id": "T01",
  "interventions": {
    "5": {"action": "inject", "message": "Fix literature", "guidance": "Include calibration papers."},
    "20": {"action": "reject", "message": "Quality gate failed"}
  }
}
```

**Sources**: [researchclaw/hitl/adapters/scripted_adapter.py:8-19](), [researchclaw/hitl/adapters/scripted_adapter.py:122-149]()

---

## Approval and Rollback Logic

If a human rejects a stage output, the pipeline triggers a rollback.

1.  **Rejection**: The user selects `HumanAction.REJECT` in the adapter. [researchclaw/hitl/intervention.py:20]()
2.  **State Tracking**: The `WaitingState` captures the `PauseReason` (e.g., `GATE_APPROVAL`, `QUALITY_BELOW_THRESHOLD`). [researchclaw/hitl/intervention.py:145-154]()
3.  **Persistence**: The `CollaborationSession` ensures all edits (human or AI) are flushed to the `run_dir` before the session ends, allowing the pipeline to resume from a consistent state. [researchclaw/hitl/collaboration.py:144-161]()

**Sources**: [researchclaw/hitl/intervention.py:19-24](), [researchclaw/hitl/collaboration.py:144-181](), [researchclaw/hitl/adapters/cli_adapter.py:146-154]()

---

# Page: Iterative Refinement Loop

# Iterative Refinement Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/experiment_repair.py](researchclaw/pipeline/experiment_repair.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_experiment_repair.py](tests/test_experiment_repair.py)
- [tests/test_rc_executor.py](tests/test_rc_executor.py)

</details>



This page documents **Stage 13: Iterative Refine** (`ITERATIVE_REFINE`), the self-healing optimization loop that automatically improves experiment code by iteratively running it, analyzing metrics, and generating improved versions. This stage acts as a hill-climbing optimizer that refines code quality and performance until convergence is detected.

For information about the experiment execution backends used during refinement, see [6. Experiment Execution Modes](). For details on the initial code generation in Stage 10, see [3.3. Phase D: Experiment Design]().

## Purpose and Scope

Stage 13 implements an **iterative code refinement system** that:

1. Loads baseline experiment results from Stage 12.
2. Diagnoses failures and deficiencies using structured analysis.
3. Iteratively improves the experiment code through LLM-guided modifications (self-healing).
4. Executes each code version in a sandbox or Docker container to measure improvement.
5. Tracks metrics and convergence criteria to decide when to stop.
6. Produces a final optimized code artifact and evidence for the paper.

The refinement loop is **optional** in simulated mode and **automatic** in sandbox/docker modes. It employs convergence detection to avoid unnecessary iterations and includes hardware-aware prompting to handle resource-constrained scenarios.

**Sources**: [researchclaw/pipeline/executor.py:149-150](), [researchclaw/pipeline/stage_impls/_execution.py:149-150](), [researchclaw/pipeline/experiment_repair.py:1-11]()

---

## Architecture Overview

The refinement process is orchestrated by `_execute_iterative_refine`, which coordinates the diagnosis of failures via `diagnose_experiment` and the generation of fixes via `run_repair_loop`. It relies on the `ExperimentHarness` injected into the execution environment to provide reliable telemetry.

### Refinement Flow

Title: Iterative Refinement Flow (Code Entity Space)
```mermaid
graph TD
    S12["Stage 12: _execute_experiment_run<br/>(baseline metrics)"]
    S13["Stage 13: _execute_iterative_refine<br/>(repair loop)"]
    S14["Stage 14: _execute_result_analysis"]
    
    S12 -->|"results.json<br/>stdout/stderr"| S13
    
    subgraph "Stage 13 Internal Flow"
        LoadBaseline["_read_prior_artifact<br/>(stage-12/results.json)"]
        
        subgraph "Repair Cycle (MAX_REPAIR_CYCLES)"
            Diagnose["diagnose_experiment<br/>(Deficiency Detection)"]
            BuildPrompt["build_repair_prompt<br/>(Scope/Dependency/Code)"]
            LLMCall["LLMClient.chat<br/>(OpenCode/LLM)"]
            Extract["_extract_code_blocks<br/>(Multi-file parsing)"]
            RunExp["_execute_experiment_run<br/>(sandbox/docker)"]
            Assess["assess_experiment_quality<br/>(Metric Validation)"]
        end
        
        ConvergeCheck{"Sufficient or<br/>Max Cycles?"}
        
        LoadBaseline --> Diagnose
        Diagnose --> BuildPrompt
        BuildPrompt --> LLMCall
        LLMCall --> Extract
        Extract --> RunExp
        RunExp --> Assess
        Assess --> ConvergeCheck
        
        ConvergeCheck -->|"Yes"| SelectBest["select_best_results"]
        ConvergeCheck -->|"No"| Diagnose
    end
    
    SelectBest --> S14
```

**Sources**: [researchclaw/pipeline/stage_impls/_execution.py:149-150](), [researchclaw/pipeline/experiment_repair.py:21-30](), [researchclaw/pipeline/experiment_repair.py:198-208]()

---

## Experiment Diagnosis and Deficiency Types

Before any repair can happen, the system parses stdout, stderr, and `results.json` to identify specific failure modes. This is handled by `diagnose_experiment` in `experiment_diagnosis.py`.

### Deficiency Classification

The system identifies several critical deficiency types to inform the LLM's repair strategy via the `DeficiencyType` enum:

| Category | Code Entity (`DeficiencyType`) | Detection Mechanism |
|----------|--------------------------------|---------------------|
| **Code Crash** | `RUNTIME_ERROR` | Traceback regex matching in `_detect_runtime_issues` |
| **Dependency Error** | `MISSING_DEPENDENCY` | `ModuleNotFoundError` or `ImportError` regex |
| **Resource Exhaustion** | `RESOURCE_EXHAUSTED` | `CUDA out of memory` or system OOM detection |
| **Metric Divergence** | `INVALID_METRICS` | `NaN` or `Inf` detection via `ExperimentHarness` |
| **Budget Timeout** | `TIME_GUARD_DOMINANT` | `should_stop` flag in `ExperimentHarness` |

**Sources**: [researchclaw/pipeline/experiment_diagnosis.py:12-25](), [researchclaw/pipeline/_helpers.py:76-76](), [researchclaw/experiment/harness_template.py:45-62]()

### The Experiment Harness Boundary

The `ExperimentHarness` class in `researchclaw/experiment/harness_template.py` serves as an immutable trust boundary. It is injected into the sandbox and cannot be modified by the LLM during refinement.

1. **Metric Reporting**: `report_metric(name, value)` ensures metrics are printed in a standard format `condition=... metric=...` for the `_parse_metrics_from_stdout` parser. [researchclaw/experiment/harness_template.py:64-81]()
2. **NaN Filtering**: It automatically rejects non-finite values and stops the experiment if too many are detected via `check_value`. [researchclaw/experiment/harness_template.py:45-62]()
3. **Time Management**: It provides `should_stop()` which returns `True` when 80% of the `time_budget` is consumed, triggering scope reduction. [researchclaw/experiment/harness_template.py:41-43]()

**Sources**: [researchclaw/experiment/harness_template.py:20-108](), [researchclaw/pipeline/_helpers.py:90-90]()

---

## The Repair Loop Logic

The refinement loop uses `build_repair_prompt` to generate structured instructions for the LLM.

### Repair Prompting and Scope Reduction

When a failure is detected, the repair prompt is rendered. It includes:
- **Diagnosis**: The structured output of `diagnosis.to_repair_prompt()`. [researchclaw/pipeline/experiment_repair.py:130-130]()
- **Scope Reduction**: If `TIME_GUARD_DOMINANT` is detected, the prompt explicitly instructs the LLM to reduce conditions, epochs, or seeds. [researchclaw/pipeline/experiment_repair.py:133-148]()
- **Dependency Fixes**: Instructions to update `requirements.txt` if `MISSING_DEPENDENCY` is flagged. [researchclaw/pipeline/experiment_repair.py:151-158]()
- **Current Code**: The existing source code (truncated if over 5000 characters). [researchclaw/pipeline/experiment_repair.py:160-165]()

### Multi-File Extraction

The system supports repairing multiple files simultaneously (e.g., `main.py` and `requirements.txt`). The `_extract_code_blocks` helper in `experiment_repair.py` uses regex to identify filenames within markdown code blocks.

```python
# Logic for extracting multiple files from LLM response
# [researchclaw/pipeline/experiment_repair.py:37-45]
_CODE_BLOCK_RE = re.compile(
    r"```(?:python)?\s*([\w./\\-]+\.(?:py|txt))\s*\n(.*?)```",
    re.DOTALL,
)
```

**Sources**: [researchclaw/pipeline/experiment_repair.py:37-45](), [researchclaw/pipeline/experiment_repair.py:156-173]()

---

## Convergence and Metric Tracking

The loop terminates when one of three conditions is met:
1. **Performance Target**: `assess_experiment_quality` determines the experiment is sufficient for a `FULL_PAPER` mode. [researchclaw/pipeline/experiment_repair.py:27-28]()
2. **Max Cycles**: The loop reaches `MAX_REPAIR_CYCLES` (default: 3). [researchclaw/pipeline/experiment_repair.py:34-34]()
3. **Stability**: No further repairs are applied or the LLM fails to provide code blocks. [researchclaw/pipeline/experiment_repair.py:49-58]()

### Quality Assessment

Title: Metric Convergence Logic (Code Entity Space)
```mermaid
stateDiagram-v2
    [*] --> ExecuteCycle
    ExecuteCycle --> ParseStdout: "_parse_metrics_from_stdout"
    ParseStdout --> AssessQuality: "assess_experiment_quality"
    AssessQuality --> Finalize: "ExperimentHarness.finalize()"
    Finalize --> SelectBest: "select_best_results"
    
    SelectBest --> Success: "PaperMode == FULL_PAPER"
    SelectBest --> MaxIter: "Cycle == MAX_REPAIR_CYCLES"
    SelectBest --> RepairNeeded: "Deficiencies Found"
    
    RepairNeeded --> ExecuteCycle: "build_repair_prompt"
    Success --> [*]
    MaxIter --> [*]
```

**Sources**: [researchclaw/pipeline/experiment_repair.py:23-30](), [researchclaw/pipeline/experiment_repair.py:34-34](), [researchclaw/experiment/harness_template.py:87-98]()

### Data Persistence

Every iteration's results are saved in the stage directory using `_write_jsonl` and `_write_stage_meta`. This allows Stage 14 (`RESULT_ANALYSIS`) to view the entire trajectory of the refinement loop, including `cycle_history` and `best_experiment_summary`.

**Sources**: [researchclaw/pipeline/_helpers.py:97-98](), [researchclaw/pipeline/experiment_repair.py:61-88](), [researchclaw/pipeline/stage_impls/_analysis.py:156-159]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/llm/__init__.py](researchclaw/llm/__init__.py)
- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/llm/client.py](researchclaw/llm/client.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)

</details>



This document provides an overview of how AutoResearchClaw integrates with Large Language Models (LLMs) to power the autonomous research pipeline. It covers the client architecture, provider options, and how LLM calls are dispatched throughout the 23-stage workflow.

For detailed configuration options and model fallback chains, see [LLM Client and Configuration](#5.1). For ACP protocol specifics and persistent session management, see [ACP Protocol Integration](#5.2). For multi-agent debate mechanics used in hypothesis generation and result analysis, see [Multi-Perspective Debate System](#5.3).

---

## Architecture Overview

AutoResearchClaw uses a **factory pattern** to abstract over different LLM integration approaches:

1.  **HTTP-based OpenAI-compatible API** — Stateless requests to any OpenAI-compatible endpoint (GPT-4, Azure OpenAI, DeepSeek, or local models).
2.  **Native Adapters** — Specialized translation layers for non-OpenAI APIs (Anthropic Messages API).
3.  **ACP (Agent Client Protocol)** — Stateful persistent sessions via the `acpx` binary for Claude Code and other ACP-compatible agents.

The factory function `create_llm_client()` examines `config.llm.provider` and returns either an `LLMClient` or an `ACPClient`, both of which implement a common `.chat()` interface.

**Factory Pattern with Concrete Client Types**

```mermaid
graph TB
    RCConfig["RCConfig<br/>(researchclaw/config.py)"]
    Factory["create_llm_client()<br/>[researchclaw/llm/__init__.py:44]()"]
    
    Factory --> Decision{"config.llm.provider<br/>== 'acp'?"}
    
    Decision -->|Yes| ACPPath["ACPClient.from_rc_config()<br/>[researchclaw/llm/acp_client.py:85]()"]
    Decision -->|No| LLMPath["LLMClient.from_rc_config()<br/>[researchclaw/llm/client.py:123]()"]
    
    ACPPath --> ACPClient["ACPClient<br/>Persistent Session"]
    LLMPath --> LLMClient["LLMClient<br/>HTTP Requests"]
    
    LLMClient --> Adapters{"Adapter Required?"}
    Adapters -->|Anthropic| Ant["AnthropicAdapter<br/>[researchclaw/llm/anthropic_adapter.py:31]()"]
    Adapters -->|Standard| HTTPInternals["urllib.request.urlopen()<br/>[researchclaw/llm/client.py:339]()"]
    
    ACPClient --> ACPInternals["acpx binary<br/>[researchclaw/llm/acp_client.py:47]()"]
    
    RCConfig --> Factory
    
    ACPClient --> CommonAPI["chat(messages, system)<br/>→ LLMResponse"]
    LLMClient --> CommonAPI
    
    CommonAPI --> Stages["Pipeline Stages<br/>1-23"]
```

**Sources:** [researchclaw/llm/__init__.py:44-69](), [researchclaw/llm/acp_client.py:61-94](), [researchclaw/llm/client.py:93-177]()

---

## Client Types and Key Differences

The client implementations have distinct operational characteristics:

| Aspect | `LLMClient` | `ACPClient` |
|--------|-------------|-------------|
| **Protocol** | HTTP POST (OpenAI/Anthropic) | `acpx` CLI → ACP-compatible agent |
| **Session State** | Stateless (no context between calls) | Persistent named session across all 23 stages |
| **Configuration** | `base_url`, `api_key`, `primary_model`, `fallback_models` | `agent`, `session_name`, `cwd`, `acpx_command` |
| **Model Selection** | Fallback chain with retry logic | Agent controls its own model |
| **Parameters** | `max_tokens`, `temperature`, `json_mode` honored | Parameters accepted but not forwarded |
| **Transport** | `urllib.request` or `httpx` (for Anthropic) | `subprocess.run()` to spawn `acpx` |
| **Context Preservation** | Manual via message history | Automatic via persistent session |

**Sources:** [researchclaw/llm/client.py:93-177](), [researchclaw/llm/acp_client.py:61-128](), [researchclaw/llm/anthropic_adapter.py:31-60]()

---

## Client Initialization Flow

The initialization sequence differs for each client type:

**LLMClient Initialization (HTTP-based)**

```mermaid
graph TB
    Start["RCConfig loaded"]
    
    Start --> Extract["Extract config.llm fields:<br/>provider, base_url, api_key<br/>[researchclaw/llm/client.py:126]()"]
    Extract --> Preset["Lookup PROVIDER_PRESETS<br/>[researchclaw/llm/__init__.py:13]()"]
    
    Preset --> APIKey{"api_key<br/>empty?"}
    APIKey -->|Yes| ReadEnv["Read from os.environ[api_key_env]<br/>[researchclaw/llm/client.py:131]()"]
    APIKey -->|No| UseInline["Use inline api_key"]
    
    ReadEnv --> Bridge{"MetaClaw Bridge<br/>Enabled?"}
    UseInline --> Bridge
    
    Bridge -->|Yes| Proxy["Point base_url to proxy_url<br/>[researchclaw/llm/client.py:151]()"]
    Bridge -->|No| Normal["Use direct base_url"]
    
    Proxy --> BuildConfig["LLMConfig dataclass<br/>[researchclaw/llm/client.py:157]()"]
    Normal --> BuildConfig
    
    BuildConfig --> CreateClient["LLMClient(config)<br/>[researchclaw/llm/client.py:167]()"]
    CreateClient --> DetectAdapter{"Provider in<br/>(anthropic, kimi-anthropic)?"}
    
    DetectAdapter -->|Yes| AttachAdapter["Initialize AnthropicAdapter<br/>[researchclaw/llm/client.py:174]()"]
    DetectAdapter -->|No| Ready["Client Ready"]
```

**Sources:** [researchclaw/llm/client.py:123-177](), [researchclaw/llm/__init__.py:13-41]()

**ACPClient Initialization (ACP Protocol)**

```mermaid
graph TB
    Start["RCConfig loaded"]
    
    Start --> Extract["Extract config.llm.acp:<br/>agent, cwd, session_name<br/>[researchclaw/llm/acp_client.py:87]()"]
    Extract --> CreateClient["ACPClient(ACPConfig)<br/>[researchclaw/llm/acp_client.py:73]()"]
    
    CreateClient --> Preflight["client.preflight()<br/>[researchclaw/llm/acp_client.py:129]()"]
    Preflight --> FindACPX["_find_acpx()<br/>Check PATH + ~/.openclaw/extensions/acpx<br/>[researchclaw/llm/acp_client.py:47]()"]
    
    FindACPX --> FoundACPX{"acpx found?"}
    FoundACPX -->|No| Fail["Return (False, 'acpx not found')"]
    FoundACPX -->|Yes| CheckAgent["shutil.which(agent)<br/>Verify agent on PATH<br/>[researchclaw/llm/acp_client.py:139]()"]
    
    CheckAgent --> FoundAgent{"Agent CLI<br/>found?"}
    FoundAgent -->|No| FailAgent["Return (False, 'agent not found')"]
    FoundAgent -->|Yes| CreateSession["_ensure_session()<br/>[researchclaw/llm/acp_client.py:200]()"]
    
    CreateSession --> Ensure["subprocess.run([acpx, agent, sessions, ensure])<br/>[researchclaw/llm/acp_client.py:210]()"]
    Ensure --> Ready["Session Ready<br/>_session_ready = True"]
```

**Sources:** [researchclaw/llm/acp_client.py:47-59](), [researchclaw/llm/acp_client.py:129-146](), [researchclaw/llm/acp_client.py:200-216]()

---

## Message Flow and Response Handling

Both clients implement `.chat(messages, system=None)` but handle the interaction differently:

**HTTP Client Message Flow (LLMClient)**

```mermaid
graph TB
    ChatCall["client.chat(messages, system)<br/>[researchclaw/llm/client.py:179]()"]
    
    ChatCall --> PrependSys{"system<br/>provided?"}
    PrependSys -->|Yes| InsertSys["Insert {'role': 'system', 'content': system}<br/>at messages[0]<br/>[researchclaw/llm/client.py:209]()"]
    PrependSys -->|No| UseMessages["Use messages as-is"]
    
    InsertSys --> AdapterCheck{"Adapter<br/>Exists?"}
    UseMessages --> AdapterCheck
    
    AdapterCheck -->|Yes| AdapterCall["adapter.chat_completion()<br/>[researchclaw/llm/anthropic_adapter.py:53]()"]
    AdapterCheck -->|No| TryPrimary["_call_with_retry(model_chain[i])<br/>[researchclaw/llm/client.py:221]()"]
    
    TryPrimary --> PrimaryOK{"Success?"}
    PrimaryOK -->|Yes| ParseResp["Parse JSON response<br/>[researchclaw/llm/client.py:321]()"]
    PrimaryOK -->|No| TryFallback["Iterate fallback chain<br/>[researchclaw/llm/client.py:211]()"]
    
    ParseResp --> BuildResponse["LLMResponse(<br/>content, model, tokens, finish_reason<br/>)<br/>[researchclaw/llm/client.py:56]()"]
    BuildResponse --> Return["Return LLMResponse"]
```

**Sources:** [researchclaw/llm/client.py:179-248](), [researchclaw/llm/client.py:285-350](), [researchclaw/llm/anthropic_adapter.py:53-65]()

---

## Native Adapters

AutoResearchClaw includes native adapters for major non-OpenAI providers to ensure high-quality research outputs without relying on third-party proxy stability.

### Anthropic Adapter
For `anthropic` or `kimi-anthropic` providers, the client uses an `AnthropicAdapter` to translate OpenAI-style requests to the Anthropic Messages API [researchclaw/llm/client.py:171-177]().
*   **Role Merging**: Anthropic requires strict user/assistant alternation; the adapter handles mapping the message structure [researchclaw/llm/anthropic_adapter.py:77-88]().
*   **Base URL Preservation**: The adapter uses the original provider URL even when the MetaClaw bridge is enabled to avoid proxy incompatibility [researchclaw/llm/client.py:137-141]().
*   **Thinking Models**: Claude 3.7+ models require specific temperature settings (1.0) which the adapter enforces [researchclaw/llm/anthropic_adapter.py:104-116]().

**Sources:** [researchclaw/llm/client.py:171-177](), [researchclaw/llm/anthropic_adapter.py:77-116](), [researchclaw/llm/client.py:137-141]()

---

## Reasoning Model Parameter Detection

`LLMClient` automatically detects models that require `max_completion_tokens` instead of the legacy `max_tokens` parameter.

```python
_NEW_PARAM_MODELS = frozenset(
    {
        "o3", "o3-mini", "o4-mini", "gpt-5", "gpt-5.1", "gpt-5.2", "gpt-5.3", "gpt-5.4",
    }
)
```

When calling these models, the request body is adjusted dynamically to use the correct parameter key [researchclaw/llm/client.py:26-37](), [researchclaw/llm/client.py:301-304](). It also detects models that do not support the `temperature` parameter [researchclaw/llm/client.py:39-45]().

**Sources:** [researchclaw/llm/client.py:26-45](), [researchclaw/llm/client.py:301-304]()

---

## Thinking Tags Stripping

The client supports a `strip_thinking` flag. When enabled (e.g., when generating paper artifacts in Stage 17), it removes `` tags from the LLM output [researchclaw/llm/client.py:188-203](). This ensures that the final research paper or script artifacts do not contain raw model reasoning, while preserving it for the internal pipeline logs.

**Sources:** [researchclaw/llm/client.py:188-203](), [researchclaw/llm/acp_client.py:120-122](), [researchclaw/pipeline/stage_impls/_paper_writing.py:117-124]()

---

# Page: LLM Client and Configuration

# LLM Client and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/experiment/agentic_sandbox.py](researchclaw/experiment/agentic_sandbox.py)
- [researchclaw/llm/__init__.py](researchclaw/llm/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/llm/client.py](researchclaw/llm/client.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [tests/test_minimax_provider.py](tests/test_minimax_provider.py)

</details>



This page documents the core LLM client architecture and configuration system that enables AutoResearchClaw to communicate with Large Language Models. It covers the `LLMClient` class, the `LLMConfig` dataclass, supported provider types, model fallback chains, and configuration patterns.

For information about the ACP Protocol integration for persistent sessions, see [5.2 ACP Protocol Integration](). For information about multi-agent debate systems, see [5.3 Multi-Perspective Debate System]().

---

## Overview

AutoResearchClaw uses a unified client abstraction for all LLM communication. The system supports two primary integration modes:

1.  **OpenAI-Compatible HTTP API** - Standard RESTful API calls using the OpenAI message format.
2.  **ACP Protocol** - Persistent agent sessions via the Agent Client Protocol.

The `create_llm_client()` factory function selects the appropriate client based on the `config.llm.provider` configuration field [researchclaw/llm/__init__.py:44-69]().

### Client Factory Pattern

The factory handles the instantiation of either a stateless HTTP client or a stateful ACP client.

Title: LLM Client Factory Logic
```mermaid
graph TB
    RCConfig["RCConfig<br/>(researchclaw/config.py)"]
    Factory["create_llm_client()<br/>researchclaw/llm/__init__.py:44"]
    
    LlmConfigField["config.llm<br/>(LLM section)"]
    ProviderCheck{"provider == 'acp'?"}
    
    LLMClient["LLMClient<br/>(researchclaw/llm/client.py)"]
    ACPClient["ACPClient<br/>(researchclaw/llm/acp_client.py)"]
    
    Pipeline["Pipeline Stages"]
    
    RCConfig --> LlmConfigField
    LlmConfigField --> Factory
    Factory --> ProviderCheck
    
    ProviderCheck -->|Yes| ACPClient
    ProviderCheck -->|No| LLMClient
    
    LLMClient --> Pipeline
    ACPClient --> Pipeline
    
    subgraph "Common Interface"
        ChatMethod["chat(messages, system=..., model=...)"]
        PreflightMethod["preflight() -> (bool, str)"]
    end
    
    LLMClient -.implements.-> ChatMethod
    ACPClient -.implements.-> ChatMethod
    LLMClient -.implements.-> PreflightMethod
    ACPClient -.implements.-> PreflightMethod
```

**Sources:** [researchclaw/llm/__init__.py:44-69](), [researchclaw/llm/client.py:93-117](), [researchclaw/llm/client.py:250-252]()

---

## LLMClient Class

The `LLMClient` class is a lightweight OpenAI-compatible chat completion client implemented using Python's standard library `urllib` to minimize external dependencies [researchclaw/llm/client.py:1-10](). It handles request construction, response parsing, model fallback, and retry logic.

### Key Methods

| Method | Signature | Purpose |
| :--- | :--- | :--- |
| `chat()` | `chat(messages, ...)` | Main entry point with retry and fallback [researchclaw/llm/client.py:179-207]() |
| `preflight()` | `preflight() -> tuple[bool, str]` | Verify API connectivity and authentication [researchclaw/llm/client.py:250-252]() |
| `_raw_call()` | `_raw_call(...)` | Low-level HTTP request using `urllib.request.urlopen` [researchclaw/llm/client.py:287-352]() |
| `_call_with_retry()` | `_call_with_retry(...)` | Wrapper with exponential backoff and jitter [researchclaw/llm/client.py:254-285]() |

### Request/Response Flow

The client automatically detects if a model requires newer parameters like `max_completion_tokens` (e.g., GPT-5 or O-series models) [researchclaw/llm/client.py:25-37]().

Title: LLM Request Processing Pipeline
```mermaid
graph TB
    Stage["Pipeline Stage"]
    ChatMethod["LLMClient.chat()<br/>researchclaw/llm/client.py:179"]
    
    SystemPrepend{"system parameter?"}
    ModelChain["_model_chain<br/>[primary, fallbacks]"]
    
    TryModel["Try next model<br/>in chain"]
    CallWithRetry["_call_with_retry()<br/>researchclaw/llm/client.py:254"]
    RawCall["_raw_call()<br/>researchclaw/llm/client.py:287"]
    
    BuildRequest["Build JSON body"]
    ParamCheck{"Model in<br/>_NEW_PARAM_MODELS?"}
    MaxCompTokens["Use max_completion_tokens<br/>(gpt-5, o3, etc.)"]
    MaxTokens["Use max_tokens<br/>(standard models)"]
    
    URLOpen["urllib.request.urlopen()"]
    ParseResponse["Parse JSON response"]
    
    LLMResponse["LLMResponse object<br/>researchclaw/llm/client.py:55"]
    
    ErrorRetry{"Exception?"}
    NextModel{"More models<br/>in chain?"}
    
    Stage --> ChatMethod
    ChatMethod --> SystemPrepend
    SystemPrepend -->|Yes| PrependSys["Prepend system message"]
    SystemPrepend -->|No| ModelChain
    PrependSys --> ModelChain
    
    ModelChain --> TryModel
    TryModel --> CallWithRetry
    CallWithRetry --> RawCall
    
    RawCall --> BuildRequest
    BuildRequest --> ParamCheck
    ParamCheck -->|Yes| MaxCompTokens
    ParamCheck -->|No| MaxTokens
    
    MaxCompTokens --> URLOpen
    MaxTokens --> URLOpen
    
    URLOpen --> ParseResponse
    ParseResponse --> ErrorRetry
    
    ErrorRetry -->|No| LLMResponse
    ErrorRetry -->|Yes| NextModel
    NextModel -->|Yes| TryModel
    NextModel -->|No| RaiseFail["Raise RuntimeError"]
    
    LLMResponse --> Stage
```

**Sources:** [researchclaw/llm/client.py:179-207](), [researchclaw/llm/client.py:287-352](), [researchclaw/llm/client.py:25-37]()

### LLMResponse Dataclass

The `LLMResponse` dataclass encapsulates the structured response from the LLM [researchclaw/llm/client.py:55-66]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `content` | `str` | The generated text content |
| `model` | `str` | The model that generated this response |
| `prompt_tokens` | `int` | Number of tokens in the input prompt |
| `completion_tokens` | `int` | Number of tokens in the generated completion |
| `total_tokens` | `int` | Total tokens consumed |
| `finish_reason` | `str` | Completion status (e.g., "stop", "length") |
| `truncated` | `bool` | True if completion was cut off |

---

## LLMConfig Configuration

The `LLMConfig` dataclass defines all configuration parameters for LLM providers [researchclaw/llm/client.py:69-91]().

### Configuration Structure

The configuration is typically loaded from `config.yaml`. The `from_rc_config` class method handles the mapping from the main configuration object to the specific `LLMConfig` instance [researchclaw/llm/client.py:123-177]().

Title: LLM Configuration Mapping
```mermaid
graph TB
    ConfigYAML["config.yaml<br/>(llm: section)"]
    
    subgraph "Configuration Entities"
        Provider["provider: str<br/>(openai, deepseek, anthropic, etc.)"]
        BaseURL["base_url: str<br/>(API endpoint)"]
        APIKey["api_key: str<br/>(inline key)"]
        APIKeyEnv["api_key_env: str<br/>(env var name)"]
        PrimaryModel["primary_model: str"]
        FallbackModels["fallback_models: list[str]"]
        
        Bridge["metaclaw_bridge: section<br/>(proxy_url, fallback_url)"]
    end
    
    LLMConfig["LLMConfig dataclass<br/>researchclaw/llm/client.py:69"]
    LLMClient["LLMClient instance"]
    
    ConfigYAML --> Provider
    ConfigYAML --> BaseURL
    ConfigYAML --> APIKey
    ConfigYAML --> APIKeyEnv
    ConfigYAML --> PrimaryModel
    ConfigYAML --> FallbackModels
    ConfigYAML --> Bridge
    
    Provider --> LLMConfig
    BaseURL --> LLMConfig
    APIKey --> LLMConfig
    APIKeyEnv --> LLMConfig
    PrimaryModel --> LLMConfig
    FallbackModels --> LLMConfig
    Bridge --> LLMConfig
    
    LLMConfig --> LLMClient
```

**Sources:** [researchclaw/llm/client.py:69-91](), [researchclaw/llm/client.py:123-177](), [tests/test_minimax_provider.py:79-95]()

### Provider Presets

AutoResearchClaw includes built-in presets for common LLM services in `PROVIDER_PRESETS` [researchclaw/llm/__init__.py:13-41]():

| Provider | Base URL |
| :--- | :--- |
| `openai` | `https://api.openai.com/v1` |
| `openrouter` | `https://openrouter.ai/api/v1` |
| `deepseek` | `https://api.deepseek.com/v1` |
| `anthropic` | `https://api.anthropic.com` |
| `kimi-anthropic` | `https://api.kimi.com/coding/` |
| `novita` | `https://api.novita.ai/openai` |
| `minimax` | `https://api.minimaxi.com/v1` |
| `ollama` | `http://localhost:11434/v1` |

**Sources:** [researchclaw/llm/__init__.py:13-41]()

---

## Model Fallback Chains

The `LLMClient` implements automatic fallback when a model request fails [researchclaw/llm/client.py:211-248](). The fallback chain is constructed from `primary_model` followed by all models in `fallback_models` [researchclaw/llm/client.py:98]().

### Fallback Logic

1.  **Primary Attempt**: The client first attempts the `primary_model`.
2.  **Retry Loop**: If a transient error occurs (e.g., HTTP 429 or 5xx), it retries up to `max_retries` times (default: 3) with exponential backoff [researchclaw/llm/client.py:254-285]().
3.  **Fallback Trigger**: If all retries for the primary model fail, it catches the exception and moves to the next model in the chain [researchclaw/llm/client.py:220-243]().
4.  **Chain Exhaustion**: If the entire chain fails, a `RuntimeError` is raised [researchclaw/llm/client.py:244-246]().

**Sources:** [researchclaw/llm/client.py:211-248](), [researchclaw/llm/client.py:254-285](), [researchclaw/llm/client.py:76-82]()

---

## Special Integrations

### MetaClaw Bridge

When `metaclaw_bridge` is enabled, the `LLMClient` routes requests through a proxy URL to enable skill injection and PRM quality gates [researchclaw/llm/client.py:148-157](). It maintains a `fallback_url` to bypass the proxy if it becomes unreachable [researchclaw/llm/client.py:89-91]().

### Anthropic Adapter

For Anthropic APIs, the client uses the `AnthropicAdapter` [researchclaw/llm/anthropic_adapter.py:31-115]():
*   **Message Formatting**: Automatically merges consecutive messages with the same role and ensures the sequence starts with a "user" message [researchclaw/llm/anthropic_adapter.py:79-95]().
*   **Thinking Models**: Automatically overrides temperature to `1.0` for Claude 3.7+ thinking models as required by the API [researchclaw/llm/anthropic_adapter.py:106-115]().
*   **JSON Mode**: Prepends specific instructions to the system message when `json_mode` is requested [researchclaw/llm/anthropic_adapter.py:97-102]().

### Thinking Tags Removal

The client supports a `strip_thinking` parameter in the `chat()` method [researchclaw/llm/client.py:188-189](). If enabled, it removes `` blocks from the response content, which is essential for generating clean paper or script artifacts without internal reasoning traces [researchclaw/llm/client.py:227-238]().

### PRM Quality Gate Integration

The `ResearchPRMGate` uses an LLM-as-judge approach to evaluate stage outputs [researchclaw/metaclaw_bridge/prm_gate.py:111-126](). It supports majority-vote scoring (default 3 votes) for critical stages such as literature screening (Stage 5) and experiment design (Stage 9) [researchclaw/metaclaw_bridge/prm_gate.py:21-48]().

**Sources:** [researchclaw/llm/client.py:148-157](), [researchclaw/llm/anthropic_adapter.py:31-115](), [researchclaw/llm/client.py:227-238](), [researchclaw/metaclaw_bridge/prm_gate.py:21-48]()

---

# Page: ACP Protocol Integration

# ACP Protocol Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)

</details>



This document describes the Agent Client Protocol (ACP) integration in AutoResearchClaw, which enables the pipeline to use ACP-compatible coding agents (Claude Code, Codex, Gemini CLI, etc.) as LLM backends. The key architectural innovation is **persistent session management** via the `acpx` bridge: a single named session is maintained across all 23 pipeline stages — the agent remembers everything [researchclaw/llm/acp_client.py:1-8]().

---

## Architecture Overview

The ACP integration provides an alternative to HTTP-based LLM providers by spawning a local agent process and communicating through the `acpx` binary [researchclaw/llm/acp_client.py:3-5](). This approach eliminates the need for managing API keys within the pipeline and leverages the agent's own authentication and tool-use capabilities.

**LLM Client Factory Architecture**

```mermaid
graph TB
    Pipeline["researchclaw.pipeline.executor"]
    Factory["create_llm_client(RCConfig)"]
    ProviderCheck{"RCConfig.llm.provider"}
    
    LLMClient["LLMClient<br/>(OpenAI-compatible HTTP)"]
    ACPClient["ACPClient<br/>(ACP agent via acpx)"]
    
    OpenAIAPI["OpenAI API"]
    AnthropicAdapter["AnthropicAdapter<br/>(researchclaw.llm.anthropic_adapter)"]
    GeminiAdapter["GeminiAdapter<br/>(researchclaw.llm.gemini_adapter)"]
    
    ACPXBinary["acpx binary"]
    ClaudeAgent["claude CLI"]
    GeminiAgent["gemini CLI"]
    
    Pipeline --> Factory
    Factory --> ProviderCheck
    
    ProviderCheck -->|"'acp'"| ACPClient
    ProviderCheck -->|"other"| LLMClient
    
    LLMClient --> OpenAIAPI
    LLMClient --> AnthropicAdapter
    LLMClient --> GeminiAdapter
    
    ACPClient --> ACPXBinary
    ACPXBinary --> ClaudeAgent
    ACPXBinary --> GeminiAgent
```

Sources: [researchclaw/llm/acp_client.py:61-67](), [researchclaw/llm/client.py:172-184]()

---

## Configuration

ACP mode is enabled by setting `provider: "acp"` in the `llm` section of the configuration. The `AcpConfig` dataclass within the configuration system defines the connection parameters [researchclaw/config.py:183-190]().

**ACP Configuration Schema**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `agent` | string | `"claude"` | Agent CLI command (e.g., `claude`, `codex`, `gemini`) |
| `cwd` | string | `"."` | Working directory for agent execution |
| `acpx_command` | string | `""` | Path to `acpx` binary (auto-detected if empty) |
| `session_name` | string | `"researchclaw"` | Named session identifier for persistence |
| `timeout_sec` | int | `1800` | Per-prompt timeout in seconds |

Sources: [researchclaw/config.py:183-190](), [researchclaw/llm/acp_client.py:36-45](), [researchclaw/llm/acp_client.py:84-94]()

---

## ACPClient Class Structure

The `ACPClient` class implements the standard chat interface. It tracks live instances using weak references to ensure `atexit` cleanup of zombie processes on interpreter shutdown [researchclaw/llm/acp_client.py:69-82]().

**ACPClient Code Entity Space**

```mermaid
classDiagram
    class ACPClient {
        +ACPConfig config
        -str|None _acpx
        -bool _session_ready
        +chat(messages, model, max_tokens, temperature, json_mode, system, strip_thinking) LLMResponse
        +preflight() tuple
        +close() void
        -_ensure_session() void
        -_send_prompt(prompt) str
        -_resolve_acpx() str
    }
    class ACPConfig {
        +str agent
        +str session_name
        +int timeout_sec
    }
    class LLMResponse {
        +str content
        +str model
        +str finish_reason
    }
    class StageResult {
        +Stage stage
        +StageStatus status
        +tuple artifacts
        +str decision
    }
    ACPClient *-- ACPConfig
    ACPClient ..> LLMResponse : produces
    StageResult ..> ACPClient : uses via LLMClient interface
```

Sources: [researchclaw/llm/acp_client.py:61-127](), [researchclaw/llm/acp_client.py:190-200](), [researchclaw/pipeline/_helpers.py:33-43]()

---

## Persistent Session Management

Unlike stateless HTTP API calls, `ACPClient` creates a single session at initialization and reuses it for all subsequent prompts. This allows the agent to "remember" the outcome of early stages (e.g., Topic Initialization) when it reaches later stages like Paper Drafting [researchclaw/llm/acp_client.py:6-8]().

**Session Lifecycle**

1.  **Initialization**: `_ensure_session()` is called during `preflight()` or the first `chat()` [researchclaw/llm/acp_client.py:129-146]().
2.  **Persistence**: It uses the `acpx` command with `sessions` arguments to ensure a named session exists [researchclaw/llm/acp_client.py:200-210]().
3.  **Warm-up**: After session creation, it sends a disposable warm-up prompt to clear cold-start greetings [researchclaw/llm/acp_client.py:203-207]().
4.  **Execution**: Every `chat()` call invokes `acpx` targeting the persistent session [researchclaw/llm/acp_client.py:118-119]().
5.  **Cleanup**: `close()` sends a `sessions close` command to the agent to free resources [researchclaw/llm/acp_client.py:148-165]().

Sources: [researchclaw/llm/acp_client.py:148-165](), [researchclaw/llm/acp_client.py:200-210]()

---

## Communication Protocol

The `ACPClient` translates the standard chat message list into a single flattened prompt for the ACP agent [researchclaw/llm/acp_client.py:118-119]().

**Output Filtering Logic**
The raw output from `acpx` contains metadata markers that must be filtered to isolate the agent's actual response content [researchclaw/llm/acp_client.py:29-33]().

| Marker | Regex Pattern | Purpose |
| :--- | :--- | :--- |
| `[done]` | `r"^\[done\]"` | Indicates completion of the agent's turn. |
| `[client]` | `r"^\[client\]"` | Logs from the acpx client itself. |
| `[acpx]` | `r"^\[acpx\]"` | Bridge-level metadata. |
| `[tool]` | `r"^\[tool\]"` | Indicates the agent is calling a local tool (e.g., `ls`, `read_file`). |

The `_send_prompt` method processes these lines, skipping metadata and handling tool-use blocks to return only the final text response [researchclaw/llm/acp_client.py:212-230]().

Sources: [researchclaw/llm/acp_client.py:29-33](), [researchclaw/llm/acp_client.py:212-230]()

---

## Agent and Binary Detection

`ACPClient` performs automated discovery of the required environment during `preflight()` [researchclaw/llm/acp_client.py:129-146]().

**Binary Resolution Flow**

```mermaid
graph TD
    Start["ACPClient.preflight()"]
    FindAcpx["_find_acpx()"]
    CheckPath["Check System PATH"]
    CheckOpenClaw["Check ~/.openclaw/extensions/acpx/..."]
    CheckAgent["shutil.which(config.agent)"]
    EnsureSession["_ensure_session()"]
    
    Start --> FindAcpx
    FindAcpx --> CheckPath
    CheckPath -- "Not Found" --> CheckOpenClaw
    FindAcpx -- "Found" --> CheckAgent
    CheckAgent -- "Exists" --> EnsureSession
    EnsureSession -- "Success" --> OK["Ready"]
```

Sources: [researchclaw/llm/acp_client.py:47-58](), [researchclaw/llm/acp_client.py:129-146]()

---

## Comparison with Standard Adapters

While standard adapters focus on mapping HTTP request/response formats, the `ACPClient` manages a stateful subprocess.

| Feature | `LLMClient` (Standard) | `ACPClient` |
| :--- | :--- | :--- |
| **Connection** | HTTP / API SDK | `subprocess.run` [researchclaw/llm/acp_client.py:156]() |
| **State** | Stateless | Persistent via named sessions [researchclaw/llm/acp_client.py:6-8]() |
| **Format** | JSON Native API | CLI text prompts |
| **Thinking** | Manual strip via `strip_thinking_tags` | Native support in `chat()` [researchclaw/llm/acp_client.py:120-122]() |

Sources: [researchclaw/llm/acp_client.py:120-122](), [researchclaw/llm/acp_client.py:156-162]()

---

# Page: Multi-Perspective Debate System

# Multi-Perspective Debate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)
- [researchclaw/pipeline/stage_impls/_synthesis.py](researchclaw/pipeline/stage_impls/_synthesis.py)
- [tests/test_rc_executor.py](tests/test_rc_executor.py)

</details>



The **Multi-Perspective Debate System** is a distributed cognition mechanism used in AutoResearchClaw to generate robust research outputs by simulating debate among agents with different perspectives. This system is employed at critical decision points in the pipeline—specifically during hypothesis generation and result analysis—to ensure diverse viewpoints are considered before arriving at a final conclusion.

For information about the overall LLM integration architecture, see [LLM Integration](5.1). For details on other multi-agent subsystems (BenchmarkAgent, CodeAgent, FigureAgent), see [Multi-Agent Subsystems](7).

---

## Overview and Purpose

The debate system addresses a fundamental challenge in autonomous research: avoiding confirmation bias and groupthink when a single LLM generates all outputs. By forcing the system to consider multiple competing perspectives before synthesis, the mechanism:

- **Increases hypothesis diversity** during research planning (Stage 8).
- **Balances optimism and skepticism** during result interpretation (Stage 14).
- **Prevents premature convergence** on flawed reasoning.
- **Produces more robust, defensible conclusions** through adversarial review.

The system is invoked automatically in the `researchclaw/pipeline/executor.py` workflow when an LLM client is available, falling back to simpler template-based generation when offline.

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:113-125](), [researchclaw/pipeline/stage_impls/_analysis.py:153-159](), [researchclaw/pipeline/_helpers.py:14-22]()

---

## System Architecture

The following diagram illustrates the flow from initial context to the final synthesized artifact, bridging the gap between high-level concepts and specific code functions.

**Debate Orchestration and Synthesis Flow**
```mermaid
graph TB
    subgraph "DebateOrchestration [_execute_hypothesis_gen]"
        Input["Input Context<br/>(topic, synthesis)"]
        Roles["_pm.debate_roles_hypothesis()"]
        Variables["Variables Dictionary<br/>{topic, synthesis}"]
    end
    
    subgraph "MultiPerspectiveGeneration [_multi_perspective_generate]"
        MPG["_multi_perspective_generate()"]
        LLM["LLMClient.chat()"]
        PerspDir["perspectives/<br/>directory"]
        
        Role1["innovator.md"]
        Role2["pragmatist.md"]
        Role3["contrarian.md"]
    end
    
    subgraph "Synthesis [_synthesize_perspectives]"
        Combine["Combine Perspectives<br/>(Markdown assembly)"]
        SynthPrompt["Synthesis Sub-Prompt<br/>(hypothesis_synthesize)"]
        SynthLLM["LLM Synthesis Call"]
        Output["Final Output<br/>(hypotheses.md)"]
    end
    
    Input --> Variables
    Roles --> Variables
    Variables --> MPG
    MPG --> LLM
    LLM --> Role1
    LLM --> Role2
    LLM --> Role3
    Role1 --> PerspDir
    Role2 --> PerspDir
    Role3 --> PerspDir
    
    Role1 --> Combine
    Role2 --> Combine
    Role3 --> Combine
    Combine --> SynthPrompt
    SynthPrompt --> SynthLLM
    SynthLLM --> Output
```

**Architecture Flow:**

1. **Role Definition**: Roles are retrieved from the `PromptManager` based on the active domain bank. For ML, these are innovator, pragmatist, and contrarian [researchclaw/pipeline/stage_impls/_synthesis.py:108]().
2. **Variable Binding**: Context variables (topic, synthesis, etc.) are rendered into prompts via `PromptManager` for each role [researchclaw/pipeline/stage_impls/_synthesis.py:112-115]().
3. **Parallel Generation**: `_multi_perspective_generate` triggers separate LLM calls for each role and saves them as markdown files in a `perspectives/` subdirectory [researchclaw/pipeline/stage_impls/_synthesis.py:113-115]().
4. **Artifact Persistence**: Each perspective is saved to the `perspectives/` subdirectory within the stage folder to maintain an audit trail.
5. **Synthesis**: `_synthesize_perspectives` combines the outputs and performs a final LLM call using a specialized synthesis sub-prompt to unify the findings [researchclaw/pipeline/stage_impls/_synthesis.py:123-125]().

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:101-125](), [researchclaw/pipeline/_helpers.py:14-22]()

---

## Domain-Specific Debate Roles

The debate system adapts its roles based on the research domain detected in the pipeline. This is managed by the `PromptManager`.

### Hypothesis Generation (Stage 8)

| Domain | Roles | Purpose |
|------|---------|---------------------------|
| **Machine Learning** | Innovator, Pragmatist, Contrarian | Balances SOTA novelty with implementation feasibility and critical skepticism. |
| **High Energy Physics** | Theorist, Phenomenologist, Experimentalist | Mimics the standard physics research cycle from theory to observable predictions. |

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:105-108](), [researchclaw/prompts.py:24-35]()

---

## Core Implementation

### Function: `_multi_perspective_generate()`

This internal helper orchestrates the generation of diverse viewpoints. It iterates through the provided roles and executes independent LLM requests.

**Process:**
1. Creates a `perspectives/` directory within the current stage directory.
2. For each role:
   - Renders the role-specific prompt using the provided variables.
   - Executes `llm.chat()` to get the perspective text.
   - Saves the response to a file named after the role (e.g., `innovator.md`).
3. Returns a dictionary mapping role names to their generated content strings.

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:113-115]()

---

### Function: `_synthesize_perspectives()`

This function unifies the divergent viewpoints into a single coherent document, such as a finalized hypothesis set or a result analysis report.

**Process:**
1. Assembles all perspectives into a single Markdown block with clear role headers.
2. Loads a synthesis sub-prompt (e.g., `hypothesis_synthesize`) from the `PromptManager`.
3. Makes a final LLM call to reconcile contradictions and select the strongest points from the debate.

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:123-125]()

---

## Code-to-Concept Mapping

This diagram maps the internal Python functions and prompt structures to the conceptual stages of the research pipeline.

**Entity Mapping**
```mermaid
graph LR
    subgraph "CodeEntities"
        _MPG["_helpers.py: _multi_perspective_generate()"]
        _SP["_helpers.py: _synthesize_perspectives()"]
        _EHG["_synthesis.py: _execute_hypothesis_gen()"]
        _ERA["_analysis.py: _execute_result_analysis()"]
        PM["prompts.py: PromptManager"]
        LLMC["llm/client.py: LLMClient"]
    end
    
    subgraph "ConceptualStages"
        Gen["Perspective Generation"]
        Synth["Perspective Synthesis"]
        H8["Stage 8: Hypothesis Gen"]
        A14["Stage 14: Result Analysis"]
    end
    
    _MPG --> Gen
    _SP --> Synth
    _EHG --> H8
    _ERA --> A14
    PM --> _EHG
    LLMC --> _MPG
    
    Gen --> H8
    Gen --> A14
    Synth --> H8
    Synth --> A14
```

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:92-125](), [researchclaw/pipeline/stage_impls/_analysis.py:153-159](), [researchclaw/llm/client.py:18-29]()

---

## Usage in Pipeline Stages

### Stage 8: Hypothesis Generation

In `_execute_hypothesis_gen`, the system reads the literature synthesis from Stage 7 and triggers the debate [researchclaw/pipeline/stage_impls/_synthesis.py:101-115](). 

**HITL Integration:** If Human-in-the-Loop (HITL) guidance is provided in `hitl_guidance.md`, the system performs an additional refinement step after the debate to incorporate human feedback into the final hypotheses [researchclaw/pipeline/stage_impls/_synthesis.py:129-144]().

**Artifacts produced:**
- `stage-08/perspectives/*.md` (Individual role outputs)
- `stage-08/hypotheses.md` (Synthesized result)
- `stage-08/novelty_report.json` (Post-debate novelty assessment) [researchclaw/pipeline/stage_impls/_synthesis.py:179-183]()

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:113-183]()

### Stage 14: Result Analysis

In `_execute_result_analysis`, the debate system interprets the experimental data collected in Stage 13 [researchclaw/pipeline/stage_impls/_analysis.py:153-156](). The debate here focuses on distinguishing between noise and significant findings, ensuring that the final `analysis.md` provides a balanced view of experimental success or failure.

**Sources:** [researchclaw/pipeline/stage_impls/_analysis.py:153-159]()

---

## Output Artifacts and Persistence

The debate system ensures transparency by saving intermediate thoughts.

| File Path | Content |
|-----------|---------|
| `stage-XX/perspectives/innovator.md` | The raw output of the Innovator agent (Stage 8). |
| `stage-XX/perspectives/contrarian.md` | The raw output of the Contrarian agent (Stage 8). |
| `stage-XX/hypotheses.md` | The final consolidated list of hypotheses. |
| `stage-XX/analysis.md` | The final consolidated analysis of results (Stage 14). |

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:113-164](), [researchclaw/pipeline/stage_impls/_analysis.py:153-159]()

---

## Error Handling and Fallbacks

The system is designed to be resilient against LLM failures and empty responses:

1. **Missing LLM**: If no `LLMClient` is provided, the system bypasses debate and uses `_default_hypotheses` or `_default_analysis` [researchclaw/pipeline/stage_impls/_synthesis.py:127]().
2. **Debate Failure**: If all debate perspectives fail (e.g., due to safety filters or timeouts), the system detects the empty perspective set and falls back to a default generation to prevent downstream hallucination from empty context [researchclaw/pipeline/stage_impls/_synthesis.py:118-120]().
3. **Empty Output Retry**: In writing-related stages, if the LLM returns an empty string, the system logs a warning and may retry with increased token limits [researchclaw/pipeline/stage_impls/_paper_writing.py:126-135]().

**Sources:** [researchclaw/pipeline/stage_impls/_synthesis.py:118-127](), [researchclaw/pipeline/stage_impls/_paper_writing.py:126-135]()

---

# Page: Experiment Execution Modes

# Experiment Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/experiment/colab_sandbox.py](researchclaw/experiment/colab_sandbox.py)
- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)
- [researchclaw/experiment/factory.py](researchclaw/experiment/factory.py)
- [researchclaw/experiment/runner.py](researchclaw/experiment/runner.py)
- [researchclaw/experiment/ssh_sandbox.py](researchclaw/experiment/ssh_sandbox.py)
- [sentinel.sh](sentinel.sh)
- [tests/test_ssh_and_colab_sandbox.py](tests/test_ssh_and_colab_sandbox.py)

</details>



## Purpose and Scope

This page provides an overview of the experiment execution modes supported by AutoResearchClaw and guidance on selecting the appropriate mode for your research needs. The execution engine is designed around an iterative "edit → run → eval → keep/discard" loop [[researchclaw/experiment/runner.py:1-1]]() that allows the system to autonomously improve experimental code through the `ExperimentRunner` [[researchclaw/experiment/runner.py:104-127]]().

For detailed implementation documentation of individual modes, see:
- **[Sandbox Mode](#6.1)** — Local subprocess execution with AST validation and import whitelisting.
- **[Docker Mode](#6.2)** — Containerized execution with a three-phase lifecycle (pip, setup, run) and network policies.
- **[Docker Image and Environment](#6.3)** — Specifications for the `researchclaw/experiment` image including pre-installed ML stacks.
- **[SSH Remote and Colab Execution](#6.4)** — Remote GPU execution via SSH and asynchronous Google Colab integration.
- **[Domain-Specific Agent Sandboxes](#6.5)** — Specialized sandboxes for non-ML domains like Biology (COBRApy), Physics (MadGraph5), and Statistics.

Sources: [[researchclaw/experiment/runner.py:1-15]](), [[researchclaw/config.py:98-108]]()

---

## The Execution Modes

AutoResearchClaw supports several distinct modes for executing experiments, configured via the `experiment.mode` field in `config.yaml` [[researchclaw/config.py:98-108]](). The `create_sandbox` factory initializes the appropriate backend based on this configuration [[researchclaw/experiment/factory.py:18-23]]().

### Mode Comparison Matrix

| Mode | Class / Entity | Execution Environment | Primary Use Case |
|------|----------------|-----------------------|------------------|
| `simulated` | N/A | No execution (LLM mock) | Prototyping pipeline flow |
| `sandbox` | `ExperimentSandbox` | Local Subprocess | Light CPU/GPU experiments |
| `docker` | `DockerSandbox` | Local Container | Isolated, reproducible DL |
| `ssh_remote` | `SshRemoteSandbox` | Remote Server (SSH) | Heavy GPU workloads |
| `colab_drive`| `ColabDriveSandbox`| Google Colab (Async) | Free cloud GPU access |
| `collider_agent` | `ColliderAgentSandbox` | Specialized Physics Env | HEP/MadGraph5 simulations |
| `biology_agent` | `BiologyAgentSandbox` | Specialized Biology Env | FBA/metabolic modeling |
| `stat_agent` | `StatAgentSandbox` | Specialized Stat Env | Statistical simulation studies |

### Code Entity Mapping

The following diagram bridges the configuration space to the internal class hierarchy that manages execution.

```mermaid
graph TD
    "ExperimentConfig"["ExperimentConfig (config.py)"]
    "create_sandbox"["create_sandbox (factory.py)"]
    "ExperimentRunner"["ExperimentRunner (runner.py)"]
    
    subgraph "Execution Backends"
        "ExperimentSandbox"["ExperimentSandbox (sandbox.py)"]
        "DockerSandbox"["DockerSandbox (docker_sandbox.py)"]
        "SshRemoteSandbox"["SshRemoteSandbox (ssh_sandbox.py)"]
        "ColabDriveSandbox"["ColabDriveSandbox (colab_sandbox.py)"]
        "DomainAgents"["DomainAgentSandboxes (biology_agent_sandbox.py, etc)"]
    end

    "ExperimentConfig" -->|"mode string"| "create_sandbox"
    "create_sandbox" -->|"returns"| "ExperimentSandbox"
    "create_sandbox" -->|"returns"| "DockerSandbox"
    "create_sandbox" -->|"returns"| "SshRemoteSandbox"
    "create_sandbox" -->|"returns"| "ColabDriveSandbox"
    "create_sandbox" -->|"returns"| "DomainAgents"
    
    "ExperimentRunner" -->|"calls .run()"| "ExperimentSandbox"
    "ExperimentRunner" -->|"calls .run()"| "DockerSandbox"
    "ExperimentRunner" -->|"calls .run()"| "SshRemoteSandbox"
```

**Diagram: Configuration to Code Entity Mapping**  
Sources: [[researchclaw/experiment/factory.py:18-108]](), [[researchclaw/experiment/runner.py:115-117]](), [[researchclaw/config.py:98-108]]()

---

## Mode Descriptions

### Sandbox Mode
The `ExperimentSandbox` executes Python code in a local subprocess [[researchclaw/experiment/factory.py:108-108]](). It uses a `SandboxConfig` that defines `allowed_imports` (e.g., `torch`, `numpy`, `sklearn`) [[researchclaw/config.py:216-227]](). Before execution, code is passed through `CodeValidation` which checks for `DANGEROUS_CALLS` (like `os.system`) and `BANNED_MODULES` (like `subprocess` or `socket`) using AST analysis [[researchclaw/experiment/validator.py:67-117]]().

### Docker Mode
The `DockerSandbox` provides high isolation using a three-phase model: Phase 0 (pip), Phase 1 (setup/datasets), and Phase 2 (experiment) [[researchclaw/experiment/docker_sandbox.py:3-11]](). It supports a `network_policy` (none, setup_only, pip_only, full) to prevent data leakage after the setup phase is complete [[researchclaw/config.py:29-44]](). The `DockerSandbox` class manages GPU passthrough if `gpu_enabled` is set in the configuration [[researchclaw/experiment/factory.py:42-43]]().

### SSH Remote Mode
The `SshRemoteSandbox` connects to a remote host to execute code [[researchclaw/experiment/factory.py:47-61]](). It manages file transfers via `scp` and executes commands via `ssh` [[researchclaw/experiment/ssh_sandbox.py:3-6]](). It can optionally wrap the remote execution inside a Docker container on the target machine if `use_docker` is enabled in `SshRemoteConfig` [[researchclaw/config.py:232-245]]().

### Colab Drive Mode
The `ColabDriveSandbox` enables asynchronous execution on Google Colab by using Google Drive as a communication bridge [[researchclaw/experiment/colab_sandbox.py:3-7]](). It writes tasks to a `pending/` directory and polls a `done/` directory for results [[researchclaw/experiment/colab_sandbox.py:120-136]](). This mode is particularly useful for leveraging free cloud GPUs without maintaining a persistent SSH tunnel [[researchclaw/experiment/colab_sandbox.py:9-12]]().

### Domain-Specific Agent Sandboxes
For specialized scientific fields, ResearchClaw provides dedicated sandboxes that interface with domain-specific tools [[researchclaw/experiment/factory.py:85-101]]():
- **`BiologyAgentSandbox`**: Optimized for metabolic modeling using COBRApy and BIGG database access [[researchclaw/config.py:106-106]]().
- **`ColliderAgentSandbox`**: Tailored for High Energy Physics using MadGraph5 and Magnus [[researchclaw/config.py:105-105]]().
- **`StatAgentSandbox`**: Designed for statistical research, focusing on simulation studies and CI coverage [[researchclaw/config.py:107-107]]().

---

## Execution Lifecycle

The `ExperimentRunner` manages the lifecycle of an experiment, including the iterative refinement loop and result persistence.

```mermaid
graph TD
    "run_loop"["ExperimentRunner.run_loop()"]
    "run_experiment"["ExperimentRunner.run_experiment()"]
    "SandboxProtocol"["SandboxProtocol.run()"]
    "ExperimentResult"["ExperimentResult (dataclass)"]
    "ExperimentHistory"["ExperimentHistory (dataclass)"]
    
    "run_loop" --> "run_experiment"
    "run_experiment" -->|"executes code"| "SandboxProtocol"
    "SandboxProtocol" -->|"returns metrics/logs"| "ExperimentResult"
    "ExperimentResult" -->|"stored in"| "ExperimentHistory"
    
    "ExperimentResult" -->|"improved=True?"| "Keep"["Keep & Update Best"]
    "ExperimentResult" -->|"improved=False?"| "Discard"["Discard/Refine"]
    
    "Keep" --> "Loop"{"More Iterations?"}
    "Discard" --> "Loop"
    "Loop" -->|"Yes"| "run_experiment"
```

**Diagram: Experiment Runner Lifecycle**  
Sources: [[researchclaw/experiment/runner.py:128-183]](), [[researchclaw/experiment/runner.py:19-50]](), [[researchclaw/experiment/runner.py:116-116]]()

### Iteration and Metrics
The runner tracks an `ExperimentHistory` which maintains the `best_result` and `baseline_metric` [[researchclaw/experiment/runner.py:35-50]](). For each run, it calculates if the `primary_metric` has improved compared to the current best [[researchclaw/experiment/runner.py:144-151]]().

- **Time Budget:** Enforced via `time_budget_sec` passed to the sandbox backend [[researchclaw/experiment/runner.py:131-131]]().
- **Git Integration:** If a `git_repo_dir` is provided, the `ExperimentGitManager` creates unique branches for experiments and commits successful iterations [[researchclaw/experiment/runner.py:119-126]](), [[researchclaw/experiment/runner.py:185-200]]().
- **Heartbeat and Sentinel:** The pipeline's health is monitored by `sentinel.sh`, which checks the `heartbeat.json` file and automatically restarts the process if it detects a crash [[sentinel.sh:2-16]]().

Sources: [[researchclaw/experiment/runner.py:19-50]](), [[researchclaw/experiment/runner.py:128-179]](), [[sentinel.sh:57-81]]()

---

## Configuration Reference

The following table maps configuration classes to their respective execution modes.

| Config Class | Mode | Key Fields |
|--------------|------|------------|
| `SandboxConfig` | `sandbox` | `python_path`, `allowed_imports`, `max_memory_mb` |
| `DockerSandboxConfig` | `docker` | `image`, `network_policy`, `gpu_enabled` |
| `SshRemoteConfig` | `ssh_remote` | `host`, `user`, `remote_workdir`, `use_docker` |
| `ColabDriveConfig` | `colab_drive` | `drive_root`, `poll_interval_sec` |

Sources: [[researchclaw/config.py:216-267]]()

---

# Page: Sandbox Mode

# Sandbox Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/agents/benchmark_agent/acquirer.py](researchclaw/agents/benchmark_agent/acquirer.py)
- [researchclaw/agents/benchmark_agent/selector.py](researchclaw/agents/benchmark_agent/selector.py)
- [researchclaw/agents/benchmark_agent/surveyor.py](researchclaw/agents/benchmark_agent/surveyor.py)
- [researchclaw/data/benchmark_knowledge.yaml](researchclaw/data/benchmark_knowledge.yaml)
- [researchclaw/experiment/harness_template.py](researchclaw/experiment/harness_template.py)
- [researchclaw/experiment/sandbox.py](researchclaw/experiment/sandbox.py)
- [researchclaw/experiment/validator.py](researchclaw/experiment/validator.py)
- [tests/test_entry_point_validation.py](tests/test_entry_point_validation.py)
- [tests/test_rc_docker_sandbox.py](tests/test_rc_docker_sandbox.py)

</details>



## Purpose and Scope

Sandbox Mode is the local execution backend for AutoResearchClaw experiments. It runs generated Python code in a controlled subprocess on the host machine, with multiple layers of validation and security controls. This mode is designed for development, testing, and experiments that do not require dedicated GPU resources or containerization.

For Docker-based execution with GPU support and network isolation, see [6.2 Docker Mode](). For remote GPU server execution, see [6.4 SSH Remote and Colab Execution]().

---

## Configuration

Sandbox mode is configured through the `experiment.sandbox` section in `config.yaml`. The configuration defines the Python interpreter, hardware requirements, and the security whitelist for imports.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `python_path` | string | `".venv/bin/python3"` | Path to Python interpreter for subprocess execution [researchclaw/config.py:134-134]() |
| `gpu_required` | boolean | `false` | Whether to enforce GPU availability [researchclaw/config.py:135-135]() |
| `allowed_imports` | list[string] | (Comprehensive) | Whitelist of permitted Python imports [researchclaw/config.py:136-143]() |
| `max_memory_mb` | integer | `4096` | Memory limit hint (not strictly enforced) [researchclaw/config.py:145-145]() |

**Sources:** [researchclaw/config.py:133-145](), [researchclaw/experiment/validator.py:120-201]()

---

## Architecture Overview

The Sandbox execution flow bridges the gap between LLM-generated code and local system execution through a series of validation and monitoring layers.

```mermaid
graph TB
    subgraph "Experiment_Executor_Space"
        [ModeCheck] -->|"experiment.mode == 'sandbox'"| [SandboxEntry]
        [SandboxEntry] -->|"ExperimentSandbox.run_project()"| [ASTVal]
    end
    
    subgraph "Validation_Pipeline_(validator.py)"
        [ASTVal] -->|"ast.parse()"| [SecurityVal]
        [SecurityVal] -->|"_SecurityVisitor"| [ImportVal]
        [ImportVal] -->|"BANNED_MODULES Check"| [HWDetect]
    end
    
    subgraph "Execution_Environment"
        [HWDetect] -->|"detect_hardware()"| [Harness]
        [Harness] -->|"_inject_harness()"| [SubProc]
        [SubProc] -->|"subprocess.run()"| [MetricParse]
    end
    
    subgraph "Output_Handling_(sandbox.py)"
        [MetricParse] -->|"parse_metrics()"| [NaNCheck]
        [NaNCheck] -->|"NaN/Inf Filtering"| [Finalize]
        [Finalize] -->|"SandboxResult"| [Done]
    end
```

**Diagram: Sandbox Execution Pipeline**

**Sources:** [researchclaw/experiment/validator.py:10-11](), [researchclaw/experiment/sandbox.py:119-152](), [researchclaw/experiment/factory.py:28-35]()

---

## Configuration Data Model

The following diagram maps the natural language configuration concepts to the specific Python classes and fields used in the codebase.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        [RCConfig] -->|"experiment"| [ExperimentConfig]
        [ExperimentConfig] -->|"sandbox"| [SandboxConfig]
    end
    
    subgraph "Configuration_Fields"
        [SandboxConfig] --> [PythonPath]
        [SandboxConfig] --> [GPUReq]
        [SandboxConfig] --> [AllowedImports]
        [SandboxConfig] --> [MaxMem]
    end
```

**Diagram: SandboxConfig Data Model Mapping**

**Sources:** [researchclaw/config.py:133-145](), [researchclaw/config.py:466-473]()

---

## Validation Layers

Sandbox mode implements **three validation layers** defined in `validator.py` before code execution to prevent malicious or malformed code from affecting the host.

### Layer 1: AST Validation
The system uses `ast.parse()` to ensure the generated code is syntactically correct. If parsing fails, a `ValidationIssue` with category `syntax` is generated [researchclaw/experiment/validator.py:21-27]().

### Layer 2: Security Scan
The `_SecurityVisitor` (an `ast.NodeVisitor`) walks the AST to detect dangerous patterns [researchclaw/experiment/validator.py:209-213]():
- **Dangerous Calls:** Blocks `os.system`, `subprocess.run`, `shutil.rmtree`, and other shell-escape vectors [researchclaw/experiment/validator.py:67-91]().
- **Dangerous Built-ins:** Blocks `eval`, `exec`, `compile`, and `__import__` [researchclaw/experiment/validator.py:94-101]().

### Layer 3: Import Whitelisting
The validator enforces a strict module policy during the AST walk:
- **Banned Modules:** Explicitly blocks modules like `socket`, `requests`, `http`, and `ctypes` to prevent unauthorized network or low-level system access [researchclaw/experiment/validator.py:104-117]().
- **Safe List:** Permits standard scientific libraries (`numpy`, `torch`, `pandas`) and a safe subset of the Python standard library [researchclaw/experiment/validator.py:120-201]().

**Sources:** [researchclaw/experiment/validator.py:67-255]()

---

## Hardware Detection

Sandbox mode automatically detects available compute resources via the `detect_hardware()` function [researchclaw/hardware.py:44-54](). This profile is used to adjust experiment parameters like batch size and model complexity.

| Hardware Type | Detection Method | Capability Tier |
|----------|-----------------|-----------------|
| **NVIDIA CUDA** | `nvidia-smi` query | `high` (if VRAM > 8GB) or `limited` [researchclaw/hardware.py:153-202]() |
| **Apple MPS** | `platform` + `sysctl` check | `limited` (Apple Silicon GPU) [researchclaw/hardware.py:207-228]() |
| **CPU Only** | Fallback | `cpu_only` [researchclaw/hardware.py:84-95]() |

**Sources:** [researchclaw/hardware.py:44-95](), [researchclaw/pipeline/stage_impls/_topic.py:90-93]()

---

## Execution Process

### Entry Point Validation
Before execution, the system validates the `entry_point` path to prevent path traversal attacks [researchclaw/experiment/sandbox.py:21-36]():
- Rejects absolute paths [researchclaw/experiment/sandbox.py:32-33]().
- Rejects paths containing `..` [researchclaw/experiment/sandbox.py:34-35]().
- Verifies that the resolved path remains within the staging directory [researchclaw/experiment/sandbox.py:46-49]().

### Experiment Harness Injection
An immutable `experiment_harness.py` is injected into the staging directory [researchclaw/experiment/sandbox.py:136-137](). Generated code should import and use this harness for standardized reporting [researchclaw/experiment/harness_template.py:1-12](). Key features include:
- **Time Budgeting:** Monitoring elapsed time against `time_budget_sec` via `should_stop()` [researchclaw/experiment/harness_template.py:41-43]().
- **Metric Reporting:** Standardizing output via `report_metric()` [researchclaw/experiment/harness_template.py:64-81]().
- **NaN/Inf Filtering:** Early termination if non-finite metrics are detected via `check_value()` [researchclaw/experiment/harness_template.py:45-62]().
- **Finalization:** Writing a structured `results.json` containing all metrics and metadata [researchclaw/experiment/harness_template.py:87-103]().

### Structured Output Parsing
The `parse_metrics()` function processes `stdout` using regex patterns to extract performance data [researchclaw/experiment/sandbox.py:89-91]():
- **Summary lines:** `SUMMARY condition=X metric=Y mean=M std=S` [researchclaw/experiment/sandbox.py:96-110]().
- **Ratio format:** `condition=X metric: N/M` [researchclaw/experiment/sandbox.py:113-130]().
- **Standard format:** `metric: value` or `condition=X metric: value` [researchclaw/experiment/sandbox.py:133-153]().

**Sources:** [researchclaw/experiment/sandbox.py:21-153](), [researchclaw/experiment/harness_template.py:1-103]()

---

## Git-Native Versioning

The `ExperimentGitManager` provides version control for experiment iterations [researchclaw/experiment/git_manager.py:14-19]().
- **Commit on Success:** Successful experiments are committed with metrics in the message [researchclaw/experiment/git_manager.py:35-55]().
- **Discard on Failure:** Failed experiments are discarded via `git reset --hard` [researchclaw/experiment/git_manager.py:57-63]().
- **Branching:** Each experiment run can be isolated in a dedicated branch [researchclaw/experiment/git_manager.py:26-33]().

**Sources:** [researchclaw/experiment/git_manager.py:14-63]()

---

## Security and Isolation Summary

| Mechanism | Protection Level | Implementation |
|-----------|-----------|----------------|
| **AST Security Scan** | High | Blocks shell execution and dynamic code evaluation [researchclaw/experiment/validator.py:209-239]() |
| **Import Whitelist** | Medium | Prevents network and low-level system access [researchclaw/experiment/validator.py:104-117]() |
| **Path Validation** | High | Prevents directory traversal and absolute path escapes [researchclaw/experiment/sandbox.py:21-48]() |
| **Timeout Enforcement** | Medium | Prevents infinite loops via `subprocess.run(timeout=...)` [researchclaw/experiment/sandbox.py:183-186]() |

**Sources:** [researchclaw/experiment/validator.py:67-117](), [researchclaw/experiment/sandbox.py:21-48]()

---

# Page: Docker Mode

# Docker Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)
- [researchclaw/experiment/sandbox.py](researchclaw/experiment/sandbox.py)
- [tests/test_entry_point_validation.py](tests/test_entry_point_validation.py)
- [tests/test_rc_docker_sandbox.py](tests/test_rc_docker_sandbox.py)

</details>



This page documents Docker-based experiment execution in AutoResearchClaw. Docker mode runs generated experiment code inside an isolated container with GPU passthrough, network controls, and dataset caching. It is the primary execution mode for reproducible, hardware-accelerated research.

**Sources:** [researchclaw/experiment/docker_sandbox.py:1-11]()

---

## Overview

The `DockerSandbox` class [researchclaw/experiment/docker_sandbox.py:93-518]() implements the experiment execution interface using Docker containers. It provides stronger isolation than the local [Sandbox Mode](6.1) by leveraging Linux namespaces and cgroups to constrain resources and network access.

### Key Features

| Feature | Description |
| :--- | :--- |
| **Three-phase execution** | Sequential phases for pip install, setup scripts, and the main experiment [researchclaw/experiment/docker_sandbox.py:3-6](). |
| **Network isolation** | Granular control over internet access (none, setup_only, full) [researchclaw/experiment/docker_sandbox.py:104-108](). |
| **GPU passthrough** | Native NVIDIA support via `--gpus` flag with specific device selection [researchclaw/experiment/docker_sandbox.py:413-418](). |
| **Dependency Auto-detection** | Scans code for imports and generates `requirements.txt` dynamically [researchclaw/experiment/docker_sandbox.py:426-473](). |
| **Harness Injection** | Automatically mounts `experiment_harness.py` into the container for metric recording [researchclaw/experiment/docker_sandbox.py:215-222](). |

**Sources:** [researchclaw/experiment/docker_sandbox.py:93-108](), [researchclaw/experiment/docker_sandbox.py:413-418]()

---

## Three-Phase Execution Model

Docker mode uses a single-container lifecycle that transitions through three logical phases defined in the container's entrypoint script. This ensures that setup tasks (like downloading weights) can have network access even if the experiment itself is isolated.

### Execution Phases

1.  **Phase 0 (Pip):** Runs `pip install -r requirements.txt` if the file exists in `/workspace` [researchclaw/experiment/docker_sandbox.py:4]().
2.  **Phase 1 (Setup):** Runs `python3 setup.py` for dataset downloads or preprocessing [researchclaw/experiment/docker_sandbox.py:5]().
3.  **Phase 2 (Experiment):** Runs the actual experiment script (e.g., `main.py`) [researchclaw/experiment/docker_sandbox.py:6]().

### Data Flow and Entity Mapping

The following diagram maps the Python classes and functions to the Docker execution lifecycle.

```mermaid
graph TD
    subgraph "Python Entity Space"
        DS["DockerSandbox (Class)"]
        RunProj["run_project()"]
        Exec["_execute()"]
        BuildCmd["_build_run_command()"]
        WriteReqs["_write_requirements_txt()"]
    end

    subgraph "Docker Container Space"
        Entry["entrypoint.sh"]
        P0["Phase 0: pip install"]
        P1["Phase 1: setup.py"]
        NetDrop["iptables DROP (if setup_only)"]
        P2["Phase 2: main.py"]
    end

    DS --> RunProj
    RunProj --> WriteReqs
    RunProj --> Exec
    Exec --> BuildCmd
    BuildCmd -->|"subprocess.run"| Entry
    Entry --> P0
    P0 --> P1
    P1 --> NetDrop
    NetDrop --> P2
```

**Diagram: Mapping Code Entities to Container Lifecycle**

**Sources:** [researchclaw/experiment/docker_sandbox.py:3-11](), [researchclaw/experiment/docker_sandbox.py:93-108](), [researchclaw/experiment/docker_sandbox.py:228-250]()

---

## Network Policies

The `network_policy` setting in `DockerSandboxConfig` [researchclaw/config.py:26]() (via `SandboxConfig` [researchclaw/config.py:15]()) controls connectivity. This is implemented by either passing Docker flags or using `iptables` inside the container if the `NET_ADMIN` capability is granted [researchclaw/experiment/docker_sandbox.py:343-357]().

| Policy | Implementation | Description |
| :--- | :--- | :--- |
| `none` | `--network none` | No network access at any phase [researchclaw/experiment/docker_sandbox.py:105](). |
| `setup_only` | `iptables` (Phase 2) | Network enabled for Phases 0 & 1, then disabled via `iptables` before the experiment runs [researchclaw/experiment/docker_sandbox.py:106](). |
| `pip_only` | `iptables` (Phase 1) | Legacy alias for `setup_only` [researchclaw/experiment/docker_sandbox.py:107](). |
| `full` | Default Network | Unrestricted network access throughout all phases [researchclaw/experiment/docker_sandbox.py:108](). |

**Sources:** [researchclaw/experiment/docker_sandbox.py:103-109](), [researchclaw/experiment/docker_sandbox.py:343-357](), [tests/test_rc_docker_sandbox.py:39-83]()

---

## GPU Passthrough and Resource Limits

`DockerSandbox` configures hardware access during the command construction phase in `_build_run_command()` [researchclaw/experiment/docker_sandbox.py:316-424]().

### GPU Configuration
- **Automatic:** If `gpu_enabled` is true and `gpu_device_ids` is empty, it uses `--gpus all` [researchclaw/experiment/docker_sandbox.py:417]().
- **Specific:** If `gpu_device_ids` contains specific integers (e.g., `[0, 2]`), it generates `--gpus "device=0,2"` [researchclaw/experiment/docker_sandbox.py:414-415]().

### Memory and SHM
- **RAM:** Limited via `--memory` (default 8GB) [researchclaw/experiment/docker_sandbox.py:333]().
- **Shared Memory:** Set via `--shm-size` (default 2GB) to prevent bus errors in PyTorch `DataLoader` multi-processing [researchclaw/experiment/docker_sandbox.py:334]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:330-334](), [researchclaw/experiment/docker_sandbox.py:413-418](), [tests/test_rc_docker_sandbox.py:101-123]()

---

## Dataset and Cache Management

To avoid redundant downloads and ensure security, `DockerSandbox` manages several volume mounts.

```mermaid
graph LR
    subgraph "Host System"
        Staging["Staging Dir (Workdir)"]
        OptData["/opt/datasets"]
        HF_Home["~/.cache/huggingface"]
    end

    subgraph "Container Space"
        Workspace["/workspace (RW)"]
        Data["/workspace/data (RO)"]
        HF_Cache["/home/researcher/.cache/huggingface (RW)"]
    end

    Staging --"Mount"--> Workspace
    OptData --"Mount"--> Data
    HF_Home --"Mount"--> HF_Cache
```

**Diagram: Volume Mounting Architecture**

**Sources:** [researchclaw/experiment/docker_sandbox.py:336-390]()

---

## Dependency Management

`DockerSandbox` uses a sophisticated auto-detection system to minimize `ModuleNotFound` errors in the container.

### The Detection Pipeline
1.  **Import Scanning:** `_detect_pip_packages()` scans all `.py` files in the project for `import` and `from ... import` statements [researchclaw/experiment/docker_sandbox.py:475-493]().
2.  **Filtering:** It ignores `_BUILTIN_PACKAGES` which are already in the base Docker image (e.g., `torch`, `transformers`, `numpy`) [researchclaw/experiment/docker_sandbox.py:48-71]().
3.  **Mapping:** It translates import names to PyPI names using `_IMPORT_TO_PIP` (e.g., `cv2` -> `opencv-python`, `PIL` -> `Pillow`) [researchclaw/experiment/docker_sandbox.py:74-90]().
4.  **Generation:** Writes a `requirements.txt` into the staging directory before execution [researchclaw/experiment/docker_sandbox.py:426-473]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:47-90](), [researchclaw/experiment/docker_sandbox.py:426-493]()

---

## Lifecycle and Cleanup

The container lifecycle is strictly managed to prevent resource leaks and ensure valid entry points.

1.  **Validation:** Before starting, `validate_entry_point` [researchclaw/experiment/sandbox.py:21-37]() and `validate_entry_point_resolved` [researchclaw/experiment/sandbox.py:39-50]() check for path traversal or escapes.
2.  **Naming:** Containers are named using `_next_container_name()` which includes a counter and the PID [researchclaw/experiment/docker_sandbox.py:40-44]().
3.  **Execution:** Run via `subprocess.run` with a timeout [researchclaw/experiment/docker_sandbox.py:250-258]().
4.  **Timeout Handling:** If `subprocess.TimeoutExpired` occurs, `_kill_container()` is called immediately [researchclaw/experiment/docker_sandbox.py:260-270]().
5.  **Cleanup:** Unless `keep_containers` is true in the config, `_remove_container()` deletes the container (including its anonymous volumes) after execution [researchclaw/experiment/docker_sandbox.py:283-285]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:39-44](), [researchclaw/experiment/docker_sandbox.py:250-285](), [researchclaw/experiment/sandbox.py:21-50](), [tests/test_entry_point_validation.py:22-105]()

---

# Page: Docker Image and Environment

# Docker Image and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/data/dataset_registry.yaml](researchclaw/data/dataset_registry.yaml)
- [researchclaw/docker/Dockerfile](researchclaw/docker/Dockerfile)
- [researchclaw/docker/entrypoint.sh](researchclaw/docker/entrypoint.sh)
- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)

</details>



This page documents the `researchclaw/experiment` Docker image, which provides a GPU-enabled, isolated execution environment for running experiment code. The image contains pre-installed ML/scientific Python packages, pre-cached standard datasets, and a three-phase entrypoint script for secure experiment execution.

For information about how this image is used during experiment execution, see [6.2 Docker Mode](). For details on network policies and isolation mechanisms, see [16.2 Network Policies and Isolation]().

---

## Image Overview

The Docker image is built from `nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04` and configured for GPU-accelerated machine learning research. It provides a comprehensive software stack while maintaining security through non-root user execution and network isolation capabilities.

**Image Identification**
- **Name**: `researchclaw/experiment:latest` [researchclaw/docker/Dockerfile:2-2]()
- **Base Image**: `nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04` [researchclaw/docker/Dockerfile:3-3]()
- **Python Version**: 3.11 [researchclaw/docker/Dockerfile:10-16]()
- **Build Context**: `researchclaw/docker/` [researchclaw/docker/Dockerfile:2-2]()

**Sources**: [researchclaw/docker/Dockerfile:1-18]()

---

## Build Architecture

The image is constructed in layers to optimize build time and ensure all necessary research tools are available offline.

**Docker Image Layers**
```mermaid
graph TD
    BaseImage["nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04"]
    
    BaseImage --> SystemPkgs["System Packages Layer"]
    SystemPkgs --> PyTorchLayer["PyTorch Ecosystem Layer"]
    PyTorchLayer --> ScientificLayer["Scientific Stack Layer"]
    ScientificLayer --> MLExtendedLayer["Extended ML Ecosystem Layer"]
    MLExtendedLayer --> TransformerLayer["HuggingFace/LLM Stack Layer"]
    TransformerLayer --> DatasetCache["Pre-cached Datasets Layer"]
    DatasetCache --> UserSetup["User Configuration Layer"]
    UserSetup --> EntrypointSetup["Entrypoint Script Layer"]
    
    EntrypointSetup --> FinalImage["researchclaw/experiment:latest"]
    
    SystemPkgs -.->|"python3.11, gcc, cmake, git"| SysPkgList["Build Tools"]
    PyTorchLayer -.->|"torch, torchvision, torchaudio"| PyTorchList["GPU-enabled PyTorch"]
    ScientificLayer -.->|"numpy, scipy, pandas, matplotlib"| ScientificList["Scientific Computing"]
    MLExtendedLayer -.->|"timm, einops, torchmetrics"| MLList["Vision & Metrics"]
    TransformerLayer -.->|"transformers, datasets, accelerate, peft"| TransList["LLM Training"]
    DatasetCache -.->|"CIFAR10/100, MNIST, FashionMNIST"| DatasetList["/opt/datasets"]
    UserSetup -.->|"researcher:researcher"| UserList["Non-root User"]
    EntrypointSetup -.->|"rc-entrypoint.sh"| EntryList["Three-Phase Execution"]
```

**Sources**: [researchclaw/docker/Dockerfile:1-68]()

---

## Pre-installed Software Stack

The image contains a comprehensive set of packages organized into functional layers. This design ensures experiments can run without network access by providing common dependencies.

### System Packages
The base system layer provides build tools and native dependencies required for compiling scientific Python packages.

| Category | Packages | Purpose |
|----------|----------|---------|
| Python Runtime | `python3.11`, `python3.11-dev` | Python 3.11 interpreter and headers [researchclaw/docker/Dockerfile:11-11]() |
| Build Tools | `gcc`, `g++`, `cmake`, `make` | Compilers for native extensions [researchclaw/docker/Dockerfile:12-12]() |
| Math Libraries | `libopenblas-dev`, `liblapack-dev` | BLAS/LAPACK for NumPy/SciPy [researchclaw/docker/Dockerfile:13-13]() |
| Utilities | `git`, `curl`, `ca-certificates` | Version control and network tools [researchclaw/docker/Dockerfile:14-14]() |
| Network Control | `iptables`, `iproute2` | Network isolation enforcement [researchclaw/docker/Dockerfile:15-15]() |

**Sources**: [researchclaw/docker/Dockerfile:9-18]()

### PyTorch and Scientific Stack
PyTorch is installed with CUDA 12.4 support, alongside the core scientific Python ecosystem.

- **PyTorch Ecosystem**: `torch`, `torchvision`, `torchaudio` (via `cu124` index) [researchclaw/docker/Dockerfile:21-22]().
- **Scientific Computing**: `numpy`, `scipy`, `scikit-learn`, `pandas`, `matplotlib`, `seaborn`, `tqdm`, `gymnasium`, `networkx`, `torchdiffeq`, `PyYAML` [researchclaw/docker/Dockerfile:23-25]().
- **RL Environments**: `gymnasium[mujoco]`, `gymnasium[box2d]`, `mujoco` [researchclaw/docker/Dockerfile:26-26]().
- **Extended ML**: `timm`, `einops`, `torchmetrics`, `Pillow`, `h5py`, `tensorboard`, `albumentations`, `kornia` [researchclaw/docker/Dockerfile:29-31]().

**Sources**: [researchclaw/docker/Dockerfile:20-31]()

### HuggingFace / LLM Training Stack
To support LLM fine-tuning tasks (LoRA, QLoRA), the image pre-installs the complete HuggingFace ecosystem.

| Package | Version | Role |
|---------|---------|------|
| `transformers` | `>=4.46.0` | Model architectures and weights [researchclaw/docker/Dockerfile:35-35]() |
| `datasets` | `>=3.0.0` | Data loading and streaming [researchclaw/docker/Dockerfile:36-36]() |
| `accelerate` | `>=1.0.0` | Multi-GPU and mixed-precision training [researchclaw/docker/Dockerfile:37-37]() |
| `peft` | `>=0.13.0` | Parameter-Efficient Fine-Tuning (LoRA) [researchclaw/docker/Dockerfile:38-38]() |
| `trl` | `>=0.12.0` | Transformer Reinforcement Learning [researchclaw/docker/Dockerfile:39-39]() |
| `bitsandbytes` | `>=0.44.0` | 8-bit and 4-bit quantization [researchclaw/docker/Dockerfile:40-40]() |
| `evaluate`, `rouge-score` | - | Evaluation metrics [researchclaw/docker/Dockerfile:42-42]() |

**Sources**: [researchclaw/docker/Dockerfile:33-42]()

---

## Pre-cached Datasets

The image includes pre-downloaded standard datasets in `/opt/datasets` to enable offline experiment execution. These are categorized into tiers within the system registry [researchclaw/data/dataset_registry.yaml:2-5]().

| Dataset | Tier | Split | Location | API Example |
|---------|------|-------|----------|-------------|
| CIFAR-10 | 1 | train, test | `/opt/datasets` | `torchvision.datasets.CIFAR10(root='/workspace/data', download=False)` [researchclaw/data/dataset_registry.yaml:14-14]() |
| CIFAR-100 | 1 | train, test | `/opt/datasets` | `torchvision.datasets.CIFAR100(root='/workspace/data', download=False)` [researchclaw/data/dataset_registry.yaml:22-22]() |
| FashionMNIST | 1 | train, test | `/opt/datasets` | `torchvision.datasets.FashionMNIST(root='/workspace/data', download=False)` [researchclaw/data/dataset_registry.yaml:38-38]() |
| MNIST | 1 | train, test | `/opt/datasets` | `torchvision.datasets.MNIST(root='/workspace/data', download=False)` [researchclaw/data/dataset_registry.yaml:30-30]() |
| STL-10 | 1 | train, test | `/opt/datasets` | `torchvision.datasets.STL10(root='/workspace/data', download=False)` [researchclaw/data/dataset_registry.yaml:46-46]() |
| SVHN | 1 | train, test | `/opt/datasets` | `torchvision.datasets.SVHN(root='/workspace/data', download=False)` [researchclaw/data/dataset_registry.yaml:54-54]() |

**Sources**: [researchclaw/docker/Dockerfile:44-52](), [researchclaw/data/dataset_registry.yaml:7-55]()

---

## Entrypoint Script and Three-Phase Execution

The image uses `rc-entrypoint.sh` to manage the lifecycle of an experiment. This script handles dependency installation and dataset preparation before executing the main research code [researchclaw/docker/entrypoint.sh:1-11]().

### Execution Flow
```mermaid
graph TB
    Start["Container Start"] --> Entrypoint["rc-entrypoint.sh"]
    
    subgraph "Phase 0: Dependencies"
        Entrypoint --> CheckReqs{"requirements.txt<br/>exists?"}
        CheckReqs -->|Yes| PipInstall["pip install -r requirements.txt"]
    end
    
    subgraph "Phase 1: Setup"
        PipInstall --> CheckSetup{"setup.py<br/>exists?"}
        CheckReqs -->|No| CheckSetup
        CheckSetup -->|Yes| RunSetup["python3 setup.py<br/>(Download Datasets)"]
    end
    
    subgraph "Phase 2: Experiment"
        RunSetup --> NetCheck{"RC_SETUP_ONLY_NETWORK<br/>== 1?"}
        CheckSetup -->|No| NetCheck
        NetCheck -->|Yes| DisableNet["iptables/ip route<br/>Disable Network"]
        DisableNet --> RunMain["exec python3 -u main.py"]
        NetCheck -->|No| RunMain
    end
    
    RunMain --> Exit["Container Exit"]
```

**Phase Descriptions**:
1.  **Phase 0 (Pip)**: Installs additional packages from `requirements.txt`. This allows the LLM to request libraries not in the base image [researchclaw/docker/entrypoint.sh:22-27]().
2.  **Phase 1 (Setup)**: Runs `setup.py` for downloading external datasets (Tier 2 datasets). This phase usually has network access even if the experiment doesn't [researchclaw/docker/entrypoint.sh:32-36]().
3.  **Phase 2 (Experiment)**: Executes the actual experiment script (default: `main.py`). If `RC_SETUP_ONLY_NETWORK` is set to `1`, network access is cut off before this phase starts using `iptables` or `ip route` [researchclaw/docker/entrypoint.sh:41-57]().

**Sources**: [researchclaw/docker/entrypoint.sh:1-58](), [researchclaw/docker/Dockerfile:59-67]()

---

## Security and Validation

### Sandbox Isolation
The container runs as a non-root user `researcher` [researchclaw/docker/Dockerfile:55-55](). The working directory `/workspace` is owned by this user [researchclaw/docker/Dockerfile:56-57]().

### Built-in Package Detection
The `DockerSandbox` class maintains a list of `_BUILTIN_PACKAGES` that are already present in the image. This prevents redundant installation attempts during the auto-detection phase [researchclaw/experiment/docker_sandbox.py:48-71]().

**Import Mapping**:
The system maps common Python import names to their corresponding pip package names via `_IMPORT_TO_PIP` to ensure correct installation of missing dependencies [researchclaw/experiment/docker_sandbox.py:74-90]().

| Import Name | Pip Package Name |
|-------------|------------------|
| `torchdiffeq` | `torchdiffeq` |
| `torch_geometric` | `torch-geometric` |
| `cv2` | `opencv-python` |
| `PIL` | `Pillow` |
| `sklearn` | `scikit-learn` |
| `yaml` | `PyYAML` |
| `gym` | `gymnasium` |

**Sources**: [researchclaw/experiment/docker_sandbox.py:48-90]()

---

## Environment Variables

The container behavior is controlled via specific environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PYTHONUNBUFFERED` | `1` | Ensures logs are streamed in real-time [researchclaw/docker/Dockerfile:6-6]() |
| `PIP_NO_CACHE_DIR` | `1` | Prevents bloating the container during Phase 0 [researchclaw/docker/Dockerfile:7-7]() |
| `RC_SETUP_ONLY_NETWORK` | `0` | If `1`, network is disabled after Phase 1 [researchclaw/docker/entrypoint.sh:9-9]() |
| `RC_ENTRY_POINT` | `main.py` | Overrides the script to run in Phase 2 [researchclaw/docker/entrypoint.sh:10-14]() |

**Sources**: [researchclaw/docker/Dockerfile:5-8](), [researchclaw/docker/entrypoint.sh:8-15]()

---

# Page: SSH Remote and Colab Execution

# SSH Remote and Colab Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/colab_sandbox.py](researchclaw/experiment/colab_sandbox.py)
- [researchclaw/experiment/ssh_sandbox.py](researchclaw/experiment/ssh_sandbox.py)
- [sentinel.sh](sentinel.sh)
- [tests/test_ssh_and_colab_sandbox.py](tests/test_ssh_and_colab_sandbox.py)

</details>



This page documents the high-performance remote execution backends for AutoResearchClaw experiments. These modes enable the autonomous pipeline to dispatch generated experiment code to remote GPU servers via SSH or to Google Colab instances via an asynchronous Google Drive bridge.

---

## 1. SSH Remote Sandbox (`ssh_remote`)

The `SshRemoteSandbox` class implements the remote execution logic. It follows a "stage-upload-execute-collect" lifecycle, allowing the local pipeline to treat a remote server as a transparent compute resource.

### Implementation Details
The sandbox uses standard system `ssh` and `scp` commands to interact with the remote host. It manages a unique run directory for every execution to prevent collisions between concurrent experiments or iterative refinement steps.

- **Class**: `SshRemoteSandbox` [researchclaw/experiment/ssh_sandbox.py:31-44]()
- **Key Methods**:
    - `run(code, timeout_sec)`: Executes a single Python string by writing to `main.py` and calling `_execute` [researchclaw/experiment/ssh_sandbox.py:56-67]().
    - `run_project(project_dir, entry_point)`: Validates paths, injects the harness, and uploads a multi-file directory for remote execution [researchclaw/experiment/ssh_sandbox.py:69-131]().
    - `_execute(...)`: The core internal driver that manages the remote lifecycle including directory creation, file upload, and metric collection [researchclaw/experiment/ssh_sandbox.py:169-187]().

### Remote Execution Flow
The following diagram maps the logical execution steps to the internal method calls and system commands within the `SshRemoteSandbox`.

```mermaid
graph TD
    subgraph "Local_Controller_[SshRemoteSandbox]"
        Start["run_project()"] --> Init["_run_counter++"]
        Init --> Staging["Create local staging dir"]
        Staging --> Inject["_inject_harness()"]
        Inject --> Execute["_execute()"]
    end

    subgraph "Remote_Server_[SSH/SCP]"
        Execute --> Mkdir["'mkdir -p' via _ssh_run()"]
        Mkdir --> Upload["_scp_upload()"]
        Upload --> Setup["Optional Setup Commands"]
        Setup --> RunCmd["_build_bare_exec_cmd() OR _build_docker_exec_cmd()"]
        RunCmd --> Proc["Subprocess execution"]
        Proc --> Parse["parse_metrics() from stdout"]
        Parse --> Cleanup["'rm -rf' via _ssh_run()"]
    end

    Execute -.->|"ssh command"| Mkdir
    Execute -.->|"scp -r"| Upload
    Execute -.->|"ssh python3"| RunCmd
```
**Diagram: SSH Remote Execution Logic**  
**Sources:** [researchclaw/experiment/ssh_sandbox.py:31-193](), [researchclaw/experiment/ssh_sandbox.py:206-218]()

---

## 2. Google Colab Execution (`colab_drive`)

The `ColabDriveSandbox` provides an asynchronous execution bridge. Unlike direct SSH tunnels to Colab (which are often unstable), this backend uses **Google Drive** as a persistent message bus.

### The Worker-Manager Model
1.  **Manager (Local)**: The `ColabDriveSandbox` writes experiment code to a `pending/` folder on a local Google Drive mount [researchclaw/experiment/colab_sandbox.py:133-136]().
2.  **Worker (Colab)**: A specialized notebook (using the `COLAB_WORKER_TEMPLATE`) polls the `pending/` folder, moves the task to `running/`, executes it, and writes results to `done/` [researchclaw/experiment/colab_sandbox.py:34-117]().
3.  **Synchronization**: The manager polls the `done/` folder until a `result.json` appears or a timeout is reached [researchclaw/experiment/colab_sandbox.py:210-230]().

### Colab Sandbox Entities
The interaction between the local `ColabDriveSandbox` and the remote `COLAB_WORKER_TEMPLATE` is mediated by the filesystem.

```mermaid
graph LR
    subgraph "Local_System_[ColabDriveSandbox]"
        CDS["ColabDriveSandbox"]
        GDriveLocal["Google Drive (Local Mount)"]
    end

    subgraph "Google_Colab_[Worker]"
        Worker["COLAB_WORKER_TEMPLATE"]
        GDriveCloud["Google Drive (Cloud)"]
    end

    CDS -->|"write main.py"| GDriveLocal
    GDriveLocal <==>|"Sync"| GDriveCloud
    GDriveCloud -->|"poll pending/"| Worker
    Worker -->|"write result.json"| GDriveCloud
    GDriveCloud <==>|"Sync"| GDriveLocal
    GDriveLocal -->|"read result"| CDS
```
**Diagram: Asynchronous Colab/Drive Bridge**  
**Sources:** [researchclaw/experiment/colab_sandbox.py:1-32](), [researchclaw/experiment/colab_sandbox.py:120-153]()

---

## 3. Security and Path Validation

Both remote backends implement strict path validation to prevent directory traversal attacks or unauthorized file access on the remote compute nodes.

### Validation Logic
- **Syntax Check**: `validate_entry_point(entry_point)` ensures the entry point is relative and does not contain `..` components [researchclaw/experiment/ssh_sandbox.py:86-87]().
- **Containment Check**: `validate_entry_point_resolved(staging, entry_point)` resolves the path to ensure it remains within the staging directory [researchclaw/experiment/ssh_sandbox.py:108-109]().

These checks are called in `run_project` before any files are uploaded to the remote server or Drive [researchclaw/experiment/ssh_sandbox.py:86-113](), [researchclaw/experiment/colab_sandbox.py:164-203]().

**Sources:** [researchclaw/experiment/ssh_sandbox.py:86-113](), [researchclaw/experiment/colab_sandbox.py:164-203](), [tests/test_ssh_and_colab_sandbox.py:172-201]()

---

## 4. Hardware and Environment Configuration

### GPU Visible Devices
The SSH backend allows explicit GPU targeting via the `gpu_ids` config in `SshRemoteConfig` [researchclaw/config.py:20]().
- For bare execution, `_build_bare_exec_cmd` sets `CUDA_VISIBLE_DEVICES` [tests/test_ssh_and_colab_sandbox.py:89-99]().
- For Docker-on-SSH execution, `_build_docker_exec_cmd` uses `--gpus "device=..."` [tests/test_ssh_and_colab_sandbox.py:120-138]().

### Network Isolation
To prevent experiments from making unauthorized network calls, the SSH backend supports network restriction:
- **Bare Execution**: Uses `unshare --net` to drop network capabilities [tests/test_ssh_and_colab_sandbox.py:99]().
- **Docker Execution**: Uses `--network none` (or other policies) to isolate the container [tests/test_ssh_and_colab_sandbox.py:134]().

### Remote Docker Mode
The `SshRemoteSandbox` can wrap remote execution in a Docker container if `use_docker` is enabled in the configuration [tests/test_ssh_and_colab_sandbox.py:120-140](). This combines remote hardware access with environment reproducibility.

**Sources:** [researchclaw/experiment/ssh_sandbox.py:236-267](), [tests/test_ssh_and_colab_sandbox.py:89-165]()

---

## 5. Reliability: The Sentinel Watchdog

For long-running remote experiments, the `sentinel.sh` script acts as a process supervisor. It monitors a `heartbeat.json` file produced by the pipeline [sentinel.sh:44-46]().

- **Stale Detection**: If the heartbeat is older than `SENTINEL_STALE_THRESHOLD` (default 300s) and the PID is dead, it triggers a restart [sentinel.sh:58-81]().
- **Auto-Resume**: It restarts the pipeline using the `researchclaw run --resume` command to pick up from the last successful stage [sentinel.sh:113-122]().

**Sources:** [sentinel.sh:1-167]()

---

# Page: Domain-Specific Agent Sandboxes

# Domain-Specific Agent Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/agents/benchmark_agent/acquirer.py](researchclaw/agents/benchmark_agent/acquirer.py)
- [researchclaw/agents/benchmark_agent/selector.py](researchclaw/agents/benchmark_agent/selector.py)
- [researchclaw/agents/benchmark_agent/surveyor.py](researchclaw/agents/benchmark_agent/surveyor.py)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/data/benchmark_knowledge.yaml](researchclaw/data/benchmark_knowledge.yaml)
- [researchclaw/experiment/agentic_sandbox.py](researchclaw/experiment/agentic_sandbox.py)
- [researchclaw/experiment/validator.py](researchclaw/experiment/validator.py)
- [tests/test_minimax_provider.py](tests/test_minimax_provider.py)

</details>



AutoResearchClaw extends its experimental capabilities beyond standard Machine Learning (ML) tasks through **Domain-Specific Agent Sandboxes**. While the default pipeline uses a local or Docker-based Python sandbox for ML research, specialized domains like High-Energy Physics (HEP), Biology, and Statistics require specific tooling, remote compute clusters, and domain-validated solvers.

These sandboxes are implemented as specialized execution modes that delegate experiment orchestration to external agents (e.g., via the Agent Client Protocol) or domain-specific libraries.

## Architecture and Layout

Domain-specific agents are located in the `external/agents` directory. Each agent follows a modular structure that allows the core pipeline to hand off a research hypothesis and receive canonical results.

### Directory Layout
The system expects specialized agents to be organized as follows:
- `external/agents/Biology-Agent/`: COBRApy-based metabolic modeling environment.
- `external/agents/ColliderAgent/`: MadGraph5 and HEP simulation stack.
- `external/agents/StatResearchAgent/`: Statistical simulation and coverage analysis tools.

### Natural Language to Code Entity Mapping
The following diagram illustrates how high-level domain concepts in the research topic are mapped to specific configuration keys and code entities.

**Domain Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Topic["Research Topic (Stage 1)"]
        Domain["Detected Domain Profile"]
    end

    subgraph "Code Entity Space (researchclaw/config.py)"
        Config["ProjectConfig"]
        Mode["EXPERIMENT_MODES"]
    end

    subgraph "Execution Space"
        Bio["BiologyAgentSandbox"]
        HEP["ColliderAgentSandbox"]
        Stat["StatAgentSandbox"]
    end

    Topic -->|"LLM Classification"| Domain
    Domain -->|"Sets profile"| Config
    Config -->|"Triggers Mode"| Mode

    Mode -->|"biology_agent"| Bio
    Mode -->|"collider_agent"| HEP
    Mode -->|"stat_agent"| Stat
```
Sources: [researchclaw/config.py:98-108](), [researchclaw/config.py:133-137]()

---

## Supported Domain Sandboxes

The system supports three primary domain-specific execution modes defined in the `EXPERIMENT_MODES` registry. These modes are often paired with the `AgenticSandbox` which can launch a coding agent inside a Docker container [researchclaw/experiment/agentic_sandbox.py:51-53]().

### 1. BiologyAgentSandbox (`biology_agent`)
Designed for genome-scale metabolic modeling. It utilizes the **COBRApy** library to perform Flux Balance Analysis (FBA), Parsimonious FBA (pFBA), and Flux Variability Analysis (FVA).

*   **Tooling:** COBRApy, BiGG Models integration.
*   **Capabilities:** Predicts growth rates, gene essentiality, and metabolic flux distributions.
*   **Workflow:** The agent receives a metabolic hypothesis, generates the simulation script, and executes it within a containerized environment.

### 2. ColliderAgentSandbox (`collider_agent`)
Targeted at High-Energy Physics (HEP). This sandbox manages a complex chain of physics simulation software.

*   **Tooling:** FeynRules → MadGraph5_aMC@NLO → Pythia8 → Delphes.
*   **Compute:** Often dispatches tasks to the **Magnus** cloud or remote high-performance compute (HPC) clusters via `SshRemoteConfig` [researchclaw/config.py:232-249]().
*   **Workflow:** The agent generates UFO models from Lagrangian descriptions and runs Monte Carlo simulations for particle collisions.

### 3. StatAgentSandbox (`stat_agent`)
Specialized for statistical research and simulation studies.

*   **Tooling:** R/Python stats stack (SciPy, Statsmodels).
*   **Capabilities:** Power analysis, Confidence Interval (CI) coverage testing, and MCMC simulation.
*   **Workflow:** Automates the "Simulation Study" paradigm, ensuring rigorous seed management and large-scale sampling.

Sources: [researchclaw/config.py:105-108](), [researchclaw/config.py:232-249](), [researchclaw/experiment/agentic_sandbox.py:51-82]()

---

## Agent Wiring and Configuration

Agents are wired into the pipeline via the `config.yaml` file. The `llm.acp` section defines how the pipeline communicates with these external agents using the Agent Client Protocol (ACP) [researchclaw/config.py:183-192]().

### Configuration Example
The following configuration snippet demonstrates how to enable the `collider_agent` for a physics project:

```yaml
project:
  name: "Higgs-Discovery-Simulation"
  profile: "physics"

experiment:
  mode: "collider_agent"
  timeout_sec: 3600

llm:
  acp:
    agent: "claude_code"
    session_name: "physics_research"
    timeout_sec: 1800
```

### Data Flow and Contract
The pipeline maintains a strict "canonical-results" contract. Regardless of the domain, the agent must return a structured artifact that the subsequent analysis stages can interpret.

**Experiment Execution Data Flow**
```mermaid
sequenceDiagram
    participant P as Pipeline (Stage 12)
    participant C as Config (config.py)
    participant S as Sandbox (AgenticSandbox)
    participant H as Harness (experiment_harness)

    P->>C: Check experiment_mode
    C-->>P: Return "biology_agent"
    P->>S: run_agent_session(prompt, workspace)
    Note over S: AgenticSandbox starts container
    S->>H: Execute via experiment_harness
    H-->>S: Raw Measurements (JSON/CSV)
    S->>P: Return AgenticResult -> SandboxResult
```
Sources: [researchclaw/config.py:183-192](), [researchclaw/experiment/agentic_sandbox.py:68-82](), [researchclaw/experiment/agentic_sandbox.py:165-174]()

---

## Canonical-Results Contract

To ensure that the multi-agent result analysis can process data from diverse fields, all domain-specific sandboxes must adhere to the following output contract, typically parsed by `parse_result_metrics` [researchclaw/experiment/agentic_sandbox.py:116-116]():

| Artifact Component | Description | Entity/Path |
| :--- | :--- | :--- |
| **Measurements** | Raw numerical data or simulation logs. | `results/measurements.json` |
| **Visualizations** | Domain-standard plots (e.g., Feynman diagrams, Flux maps). | `results/figures/` |
| **Code Metadata** | Exact version of the solver or parameters used. | `results/metadata.json` |
| **Validation Status** | Boolean indicating if the simulation converged. | `AgenticResult.returncode` |

Sources: [researchclaw/config.py:98-108](), [researchclaw/experiment/agentic_sandbox.py:37-49](), [researchclaw/experiment/agentic_sandbox.py:165-174]()

## Security and Validation

Before execution, code generated by domain agents or the coding agent inside the sandbox undergoes AST (Abstract Syntax Tree) validation [researchclaw/experiment/validator.py:1-6]().

*   **Import Whitelisting:** The `SAFE_STDLIB` and `COMMON_SCIENCE` sets define approved libraries [researchclaw/experiment/validator.py:119-201]().
*   **Dangerous Call Detection:** The `_SecurityVisitor` scans for calls like `os.system` or `subprocess.run` defined in `DANGEROUS_CALLS` [researchclaw/experiment/validator.py:67-91](), [researchclaw/experiment/validator.py:209-239]().
*   **Resource Limits:** Enforcement of `memory_limit_mb` and `timeout_sec` prevents runaway simulations [researchclaw/experiment/agentic_sandbox.py:178-186]().

Sources: [researchclaw/experiment/validator.py:67-91](), [researchclaw/experiment/validator.py:209-239](), [researchclaw/config.py:216-229](), [researchclaw/experiment/agentic_sandbox.py:178-186]()

---

# Page: Multi-Agent Subsystems

# Multi-Agent Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/agents/__init__.py](researchclaw/agents/__init__.py)
- [researchclaw/agents/base.py](researchclaw/agents/base.py)
- [researchclaw/agents/benchmark_agent/__init__.py](researchclaw/agents/benchmark_agent/__init__.py)
- [researchclaw/agents/benchmark_agent/orchestrator.py](researchclaw/agents/benchmark_agent/orchestrator.py)
- [researchclaw/agents/benchmark_agent/validator.py](researchclaw/agents/benchmark_agent/validator.py)
- [researchclaw/agents/figure_agent/codegen.py](researchclaw/agents/figure_agent/codegen.py)
- [researchclaw/agents/figure_agent/orchestrator.py](researchclaw/agents/figure_agent/orchestrator.py)
- [researchclaw/agents/figure_agent/renderer.py](researchclaw/agents/figure_agent/renderer.py)
- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)

</details>



## Purpose and Scope

This document provides an overview of the specialized multi-agent systems used in AutoResearchClaw. These subsystems implement distributed cognition patterns where multiple specialized agents collaborate to solve complex tasks that benefit from diverse perspectives or multi-phase workflows.

The pipeline employs four distinct multi-agent systems at strategic points in the research workflow:

- **BenchmarkAgent**: A four-agent system for dataset and baseline selection (Stage 10).
- **CodeAgent**: A multi-phase code generation system with architecture planning and execution-in-loop fixing (Stage 10).
- **FigureAgent**: A multi-agent visualization system for publication-quality charts (Stage 17).
- **CodeSearcher Agent**: A GitHub-based search agent that finds real-world implementation patterns to inform code generation.

For detailed documentation of each agent system, see:
- BenchmarkAgent architecture and workflow: [BenchmarkAgent](#7.1)
- CodeAgent phases and execution-in-loop: [CodeAgent](#7.2)
- FigureAgent rendering pipeline: [FigureAgent](#7.3)
- CodeSearcher implementation patterns: [CodeSearcher Agent](#7.4)

For multi-perspective debate used in hypothesis generation and result analysis, see [Multi-Perspective Debate System](#5.3).

**Sources:** [researchclaw/agents/__init__.py:1-1](); [researchclaw/agents/benchmark_agent/__init__.py:1-17]()

---

## Multi-Agent Systems in the Pipeline

The following diagram bridges the high-level research stages to the specific code entities that handle multi-agent collaboration.

### System-to-Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ["Stage 10: Experiment Design"]
        ["Stage 17: Paper Drafting"]
    end

    subgraph "CodeEntitySpace"
        [BenchmarkOrchestrator]
        [CodeAgent]
        [FigureOrchestrator]
        [CodeSearcher]
    end

    ["Stage 10: Experiment Design"] --> [BenchmarkOrchestrator]
    ["Stage 10: Experiment Design"] --> [CodeAgent]
    ["Stage 10: Experiment Design"] --> [CodeSearcher]
    ["Stage 17: Paper Drafting"] --> [FigureOrchestrator]

    [BenchmarkOrchestrator] -->|"Uses"| B_Agents["SurveyorAgent<br/>SelectorAgent<br/>AcquirerAgent<br/>ValidatorAgent"]
    [CodeAgent] -->|"Phases"| C_Phases["Blueprint Planning<br/>Sequential File Generation<br/>Exec-in-the-Loop<br/>Solution Tree Search<br/>Multi-Agent Review"]
    [FigureOrchestrator] -->|"Roles"| F_Roles["FigureDecisionAgent<br/>PlannerAgent<br/>CodeGenAgent<br/>RendererAgent<br/>CriticAgent"]
    [CodeSearcher] -->|"Tools"| GitHub["GitHub Search API"]
```

**Multi-agent activation points:**

| Stage | System | Purpose | Output Artifact |
|-------|--------|---------|----------------|
| 10 | `BenchmarkOrchestrator` | Dataset/baseline selection with feasibility analysis | `BenchmarkPlan` |
| 10 | `CodeAgent` | Hardware-aware code generation with validation | `CodeAgentResult` |
| 10 | `CodeSearcher` | Retrieval of real-world code patterns | `search_results.json` |
| 17 | `FigureOrchestrator` | Publication-quality figure generation | `FigurePlan` |

**Sources:** [researchclaw/agents/benchmark_agent/orchestrator.py:163-200](); [researchclaw/pipeline/code_agent.py:146-220](); [researchclaw/agents/figure_agent/orchestrator.py:126-180]()

---

## Configuration Architecture

All multi-agent systems are configured through the `experiment` section of `config.yaml`. These settings determine the intensity and depth of the agent collaborations.

```mermaid
graph TD
    subgraph "ConfigEntities"
        [ExperimentConfig]
        [BenchmarkAgentConfig]
        [CodeAgentConfig]
        [FigureAgentConfig]
    end

    [ExperimentConfig] --> [BenchmarkAgentConfig]
    [ExperimentConfig] --> [CodeAgentConfig]
    [ExperimentConfig] --> [FigureAgentConfig]

    [BenchmarkAgentConfig] -->|"Fields"| B_Params["enabled<br/>enable_hf_search<br/>tier_limit"]
    [CodeAgentConfig] -->|"Fields"| C_Params["architecture_planning<br/>exec_fix_max_iterations<br/>tree_search_enabled"]
    [FigureAgentConfig] -->|"Fields"| F_Params["min_figures<br/>max_figures<br/>strict_mode"]
```

**Configuration Reference:**
- **CodeAgent:** Configured via `CodeAgentConfig`. Controls `architecture_planning`, `sequential_generation`, and `tree_search_enabled` [researchclaw/pipeline/code_agent.py:42-77]().
- **BenchmarkAgent:** Configured via `BenchmarkAgentConfig`. Orchestrates the 4-agent pipeline with settings for `tier_limit` and `max_iterations` [researchclaw/agents/benchmark_agent/orchestrator.py:33-49]().
- **FigureAgent:** Configured via `FigureAgentConfig`. Manages the visualization pipeline including `max_figures` and `render_timeout_sec` [researchclaw/agents/figure_agent/orchestrator.py:39-61]().

**Sources:** [researchclaw/pipeline/code_agent.py:41-77](); [researchclaw/agents/benchmark_agent/orchestrator.py:32-49](); [researchclaw/agents/figure_agent/orchestrator.py:38-61]()

---

## BenchmarkAgent Overview

The `BenchmarkAgent` is a four-agent system coordinated by the `BenchmarkOrchestrator`. It automates the selection of datasets and baselines to ensure experiments are grounded in standard metrics.

### Agent Roles
1. **SurveyorAgent**: Searches HuggingFace Hub and local knowledge bases for domain-relevant candidates [researchclaw/agents/benchmark_agent/orchestrator.py:183-187]().
2. **SelectorAgent**: Filters candidates based on hardware constraints (GPU memory), time budgets, and network policies [researchclaw/agents/benchmark_agent/orchestrator.py:188-197]().
3. **AcquirerAgent**: Generates data-loading code snippets and `setup.py` download scripts [researchclaw/agents/benchmark_agent/orchestrator.py:198-198]().
4. **ValidatorAgent**: Performs syntax checks via `ast.parse()`, verifies imports against `_BUILTIN_MODULES`, and conducts an LLM review for common pitfalls [researchclaw/agents/benchmark_agent/validator.py:37-195]().

**Output:** A `BenchmarkPlan` containing validated code and requirements [researchclaw/agents/benchmark_agent/orchestrator.py:58-88]().

**Sources:** [researchclaw/agents/benchmark_agent/orchestrator.py:163-200](); [researchclaw/agents/benchmark_agent/validator.py:23-34]()

---

## CodeAgent Overview

The `CodeAgent` implements a five-phase code generation system designed to produce robust experiment code.

### Phases of Operation
1. **Blueprint Planning**: Produces a deep implementation blueprint with per-file pseudocode and tensor shapes [researchclaw/pipeline/code_agent.py:207-211]().
2. **Sequential File Generation**: Generates files one-by-one following the dependency order from the blueprint [researchclaw/pipeline/code_agent.py:218-225]().
3. **Execution-in-the-Loop**: Runs code in a sandbox and feeds errors back for repair up to `exec_fix_max_iterations` [researchclaw/pipeline/code_agent.py:65-68]().
4. **Solution Tree Search**: Explores multiple candidate implementations (represented by `SolutionNode`) and selects the best based on sandbox evaluation [researchclaw/pipeline/code_agent.py:70-74]().
5. **Multi-Agent Review**: A final coder-reviewer dialog for quality assurance [researchclaw/pipeline/code_agent.py:75-77]().

**Output:** A `CodeAgentResult` containing the final file dictionary and validation logs [researchclaw/pipeline/code_agent.py:104-115]().

**Sources:** [researchclaw/pipeline/code_agent.py:1-21](); [researchclaw/pipeline/code_agent.py:41-77](); [researchclaw/pipeline/code_agent.py:85-101]()

---

## FigureAgent Overview

The `FigureAgent` manages the generation of academic visualizations through a coordinated multi-agent workflow handled by the `FigureOrchestrator`.

### Workflow
1. **FigureDecisionAgent**: Analyzes the paper draft to decide what figures are needed [researchclaw/agents/figure_agent/orchestrator.py:143-147]().
2. **PlannerAgent**: Analyzes `experiment_results.json` to determine chart types (e.g., `bar_comparison`, `training_curve`) [researchclaw/agents/figure_agent/orchestrator.py:150-154]().
3. **CodeGenAgent**: Generates visualization code (Python/Matplotlib or LaTeX/TikZ) using built-in templates like `_TEMPLATE_TRAINING_CURVE` [researchclaw/agents/figure_agent/codegen.py:1-11](); [researchclaw/agents/figure_agent/codegen.py:163-197]().
4. **RendererAgent**: Executes the generated code within a secure sandbox or Docker container [researchclaw/agents/figure_agent/renderer.py:52-63]().
5. **CriticAgent**: Evaluates the rendered output for visual clarity and compliance [researchclaw/agents/figure_agent/orchestrator.py:166-169]().
6. **NanoBananaAgent**: Specialized agent for conceptual/architectural images using Gemini [researchclaw/agents/figure_agent/orchestrator.py:171-178]().

**Output:** A `FigurePlan` containing the figure manifest and markdown references [researchclaw/agents/figure_agent/orchestrator.py:70-95]().

**Sources:** [researchclaw/agents/figure_agent/orchestrator.py:1-10](); [researchclaw/agents/figure_agent/renderer.py:1-13](); [researchclaw/agents/figure_agent/codegen.py:87-126]()

---

## CodeSearcher Agent

The `CodeSearcher` is a specialized retrieval agent that bridges the gap between abstract experiment design and concrete implementation by finding real-world patterns.

- **Unified Search**: Combines results from `search_openalex`, `search_semantic_scholar`, and `search_arxiv` with deduplication logic [researchclaw/literature/search.py:104-134]().
- **OpenAlex Integration**: Primary search backend using `search_openalex` for generous rate limits [researchclaw/literature/openalex_client.py:49-73]().
- **Citation Verification**: Uses a three-layer strategy implemented in `verify.py` (`verify_by_arxiv_id`, `verify_by_doi`, `verify_by_title`) to ensure retrieved references are not hallucinated [researchclaw/literature/verify.py:1-18]().

**Sources:** [researchclaw/literature/search.py:1-14](); [researchclaw/literature/verify.py:1-18](); [researchclaw/literature/openalex_client.py:1-16]()

---

# Page: BenchmarkAgent

# BenchmarkAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/agents/__init__.py](researchclaw/agents/__init__.py)
- [researchclaw/agents/base.py](researchclaw/agents/base.py)
- [researchclaw/agents/benchmark_agent/__init__.py](researchclaw/agents/benchmark_agent/__init__.py)
- [researchclaw/agents/benchmark_agent/acquirer.py](researchclaw/agents/benchmark_agent/acquirer.py)
- [researchclaw/agents/benchmark_agent/orchestrator.py](researchclaw/agents/benchmark_agent/orchestrator.py)
- [researchclaw/agents/benchmark_agent/selector.py](researchclaw/agents/benchmark_agent/selector.py)
- [researchclaw/agents/benchmark_agent/surveyor.py](researchclaw/agents/benchmark_agent/surveyor.py)
- [researchclaw/agents/benchmark_agent/validator.py](researchclaw/agents/benchmark_agent/validator.py)
- [researchclaw/data/benchmark_knowledge.yaml](researchclaw/data/benchmark_knowledge.yaml)
- [researchclaw/experiment/validator.py](researchclaw/experiment/validator.py)
- [tests/test_benchmark_agent.py](tests/test_benchmark_agent.py)

</details>



The **BenchmarkAgent** is a multi-agent subsystem responsible for automated benchmark, dataset, and baseline selection during the Experiment Design phase (Stage 10). It analyzes the research hypothesis, searches for appropriate evaluation benchmarks and datasets, filters candidates based on hardware and time constraints, and generates all necessary code artifacts for data acquisition and baseline implementation. The system coordinates four specialized agents (**Surveyor**, **Selector**, **Acquirer**, **Validator**) to produce a structured `BenchmarkPlan` consumed by the downstream experiment code generation stages.

---

## Architecture Overview

The BenchmarkAgent implements a four-agent pipeline architecture where each agent has a distinct responsibility in the benchmark selection and artifact generation process. The system relies on a local knowledge base, `benchmark_knowledge.yaml`, which contains a domain-indexed registry of standard benchmarks and baselines.

### System Component Diagram

```mermaid
graph TB
    Input["Topic & Hypothesis<br/>Hardware Constraints<br/>Network Policy"]
    
    Orchestrator["BenchmarkOrchestrator"]
    
    subgraph "Four-Agent Pipeline"
        Surveyor["SurveyorAgent<br/>Discovery"]
        Selector["SelectorAgent<br/>Filtering & Ranking"]
        Acquirer["AcquirerAgent<br/>Code Generation"]
        Validator["ValidatorAgent<br/>Validation & Review"]
    end
    
    HFHub["HuggingFace Hub API"]
    KB["benchmark_knowledge.yaml"]
    
    Output["BenchmarkPlan<br/>data_loader_code<br/>baseline_code<br/>setup_code"]
    
    Input --> Orchestrator
    Orchestrator --> Surveyor
    
    Surveyor --> HFHub
    Surveyor --> KB
    
    Surveyor --> Selector
    Selector --> Acquirer
    Acquirer --> Validator
    Validator --> Output
    
    Validator -.->|"iteration if invalid"| Acquirer
```

**Sources:** [researchclaw/agents/benchmark_agent/__init__.py:1-17](), [researchclaw/agents/benchmark_agent/orchestrator.py:1-7](), [researchclaw/agents/benchmark_agent/orchestrator.py:163-200]()

---

## Agent Roles and Responsibilities

### Surveyor Agent

The `SurveyorAgent` searches for domain-relevant benchmarks and baselines using a tiered priority system.

1.  **Local Knowledge Base**: Consults `benchmark_knowledge.yaml` for canonical datasets and baselines mapped to domain keywords [researchclaw/agents/benchmark_agent/surveyor.py:65-88]().
2.  **HuggingFace Hub**: If enabled and available, uses `huggingface_hub.HfApi` to discover datasets by task category (e.g., `image-classification`) or keyword search [researchclaw/agents/benchmark_agent/surveyor.py:113-173]().
3.  **LLM Fallback**: If no candidates are found via APIs, the agent asks the LLM to suggest standard benchmarks based on the research topic [researchclaw/agents/benchmark_agent/surveyor.py:189-215]().

**Sources:** [researchclaw/agents/benchmark_agent/surveyor.py:48-64](), [researchclaw/agents/benchmark_agent/surveyor.py:113-120](), [researchclaw/data/benchmark_knowledge.yaml:1-16]()

---

### Selector Agent

The `SelectorAgent` filters the candidate list provided by the Surveyor to ensure compatibility with the execution environment.

*   **Network Policy Filtering**: Filters benchmarks based on `network_policy`. If policy is `none` or `pip_only`, only Tier 1 (pre-cached) datasets are allowed [researchclaw/agents/benchmark_agent/selector.py:21-27](), [researchclaw/agents/benchmark_agent/selector.py:58-83]().
*   **Ranking Logic**: Prioritizes Tier 1 over Tier 2, and `knowledge_base` origins over `huggingface_hub` or `llm_suggestion` [researchclaw/agents/benchmark_agent/selector.py:100-118]().
*   **LLM Final Selection**: An LLM expert selects the optimal primary benchmark, secondary benchmarks, and baselines from the filtered list, ensuring they are competing methods rather than simple optimizers [researchclaw/agents/benchmark_agent/selector.py:133-185]().

**Sources:** [researchclaw/agents/benchmark_agent/selector.py:30-55](), [researchclaw/agents/benchmark_agent/selector.py:100-130](), [researchclaw/agents/benchmark_agent/selector.py:151-175]()

---

### Acquirer Agent

The `AcquirerAgent` transforms the selected benchmarks into executable Python code snippets.

*   **`get_datasets()`**: Generates a robust data loading function that handles normalization, augmentation, and splits for both `torchvision` and HuggingFace `datasets` [researchclaw/agents/benchmark_agent/acquirer.py:24-61]().
*   **`get_baselines()`**: Generates code to instantiate baseline models (e.g., `nn.Module`), adapting final layers to match the target dataset's class count [researchclaw/agents/benchmark_agent/acquirer.py:63-104]().
*   **`setup.py` Addition**: Produces download scripts for Tier 2 datasets that run during the sandbox setup phase where network access is available [researchclaw/agents/benchmark_agent/acquirer.py:106-140]().

**Sources:** [researchclaw/agents/benchmark_agent/acquirer.py:19-22](), [researchclaw/agents/benchmark_agent/acquirer.py:41-55](), [researchclaw/agents/benchmark_agent/acquirer.py:118-170]()

---

### Validator Agent

The `ValidatorAgent` ensures the reliability of generated code before it enters the experiment pipeline.

1.  **Syntax Check**: Uses `ast.parse()` to verify Python code validity [researchclaw/agents/benchmark_agent/validator.py:42-50]().
2.  **Import Verification**: Checks if imported modules are part of the pre-built Docker image (`_BUILTIN_MODULES`) or declared in requirements [researchclaw/agents/benchmark_agent/validator.py:52-92]().
3.  **LLM Code Review**: A specialized review step checks for ML-specific pitfalls like incorrect data transforms, missing error handling, or dimension mismatches [researchclaw/agents/benchmark_agent/validator.py:94-137]().

**Sources:** [researchclaw/agents/benchmark_agent/validator.py:23-40](), [researchclaw/agents/benchmark_agent/validator.py:141-195](), [researchclaw/agents/benchmark_agent/validator.py:103-121]()

---

## Benchmark Knowledge Base

The system relies on `researchclaw/data/benchmark_knowledge.yaml` as a "source of truth" for high-quality, pre-verified benchmarks.

| Domain | Key Benchmarks | Tier | Metrics |
| :--- | :--- | :--- | :--- |
| **Image Classification** | CIFAR-10, CIFAR-100, FashionMNIST | 1 | accuracy, top1_accuracy |
| **Knowledge Distillation** | CIFAR-100, Tiny-ImageNet | 1-2 | accuracy, KL-divergence |
| **Continual Learning** | Split CIFAR-100, Permuted MNIST | 1 | forgetting_rate, backward_transfer |
| **Graph Learning** | Cora, Citeseer, PubMed | 1 | accuracy |

**Sources:** [researchclaw/data/benchmark_knowledge.yaml:16-197]()

---

## Data Flow and Code Entities

The following diagram bridges the logical agent roles to the specific code classes and data structures used in the system.

```mermaid
classDiagram
    class BenchmarkOrchestrator {
        +orchestrate(context) BenchmarkPlan
        -_surveyor: SurveyorAgent
        -_selector: SelectorAgent
        -_acquirer: AcquirerAgent
        -_validator: ValidatorAgent
    }
    class SurveyorAgent {
        +execute(context) AgentStepResult
        -_match_domains(topic)
        -_search_hf_datasets(topic, domains)
        -_load_knowledge()
    }
    class SelectorAgent {
        +execute(context) AgentStepResult
        -_filter_benchmarks(benchmarks)
        -_rank_benchmarks(benchmarks)
        -_select_with_llm(topic, benchmarks, baselines)
    }
    class AcquirerAgent {
        +execute(context) AgentStepResult
        -_generate_data_loader(benchmarks)
        -_generate_baseline_code(baselines)
        -_generate_setup_script(benchmarks, requirements)
    }
    class ValidatorAgent {
        +execute(context) AgentStepResult
        -_check_syntax(code, label)
        -_check_imports(code, label, requirements)
        -_llm_review(data_code, baseline_code)
    }
    class BenchmarkPlan {
        +selected_benchmarks: list[dict]
        +selected_baselines: list[dict]
        +data_loader_code: str
        +baseline_code: str
        +setup_code: str
        +requirements: str
        +to_prompt_block() str
    }

    BenchmarkOrchestrator --> SurveyorAgent : calls
    BenchmarkOrchestrator --> SelectorAgent : calls
    BenchmarkOrchestrator --> AcquirerAgent : calls
    BenchmarkOrchestrator --> ValidatorAgent : calls
    BenchmarkOrchestrator ..> BenchmarkPlan : produces
```

**Sources:** [researchclaw/agents/benchmark_agent/orchestrator.py:163-200](), [researchclaw/agents/benchmark_agent/orchestrator.py:57-88](), [researchclaw/agents/base.py:65-71](), [researchclaw/agents/base.py:189-195]()

---

## Pre-Execution Validation

Before experiment code is dispatched to the sandbox, the `researchclaw/experiment/validator.py` module provides a security and safety layer. This is distinct from the `ValidatorAgent`'s functional review.

*   **Dangerous Call Detection**: Identifies forbidden calls such as `os.system`, `subprocess.run`, or `shutil.rmtree` [researchclaw/experiment/validator.py:67-91]().
*   **Banned Modules**: Blocks imports of network-capable or process-manipulation modules like `socket`, `requests`, or `ctypes` [researchclaw/experiment/validator.py:104-117]().
*   **Safety Whitelist**: Explicitly allows standard scientific libraries (`numpy`, `torch`, `scipy`) and safe standard library modules [researchclaw/experiment/validator.py:120-201]().

**Sources:** [researchclaw/experiment/validator.py:1-48](), [researchclaw/experiment/validator.py:209-262]()

---

## BenchmarkPlan Output

The final output is a `BenchmarkPlan` object, which encapsulates all information needed by the CodeAgent to build the experiment.

| Field | Description |
| :--- | :--- |
| `selected_benchmarks` | The main and secondary datasets selected for evaluation. |
| `selected_baselines` | List of competing methods to implement. |
| `data_loader_code` | Python code for the `get_datasets()` function. |
| `baseline_code` | Python code for the `get_baselines()` function. |
| `setup_code` | Shell/Python script for environment and data setup. |
| `requirements` | List of additional pip packages required. |
| `rationale` | LLM-generated explanation for the benchmark choices. |

**Sources:** [researchclaw/agents/benchmark_agent/orchestrator.py:57-88](), [researchclaw/agents/benchmark_agent/orchestrator.py:108-156](), [researchclaw/agents/benchmark_agent/acquirer.py:3-7]()

---

# Page: CodeAgent

# CodeAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)
- [researchclaw/pipeline/opencode_bridge.py](researchclaw/pipeline/opencode_bridge.py)
- [scripts/test_code_agent_live.py](scripts/test_code_agent_live.py)
- [scripts/test_code_agent_sandbox.py](scripts/test_code_agent_sandbox.py)
- [tests/test_code_agent.py](tests/test_code_agent.py)
- [tests/test_domain_detector.py](tests/test_domain_detector.py)
- [tests/test_skills_library.py](tests/test_skills_library.py)

</details>



**Purpose**: CodeAgent is an advanced multi-phase code generation system that produces high-quality experiment scripts for Stage 10 (`CODE_GENERATION`). It orchestrates multiple specialized sub-agents through architecture planning, iterative execution-based fixing, optional tree search exploration, and multi-agent review to generate validated Python code that implements the experimental design specified in Stage 9.

For general code validation mechanisms, see [Stage Execution System](#4). For experiment execution after code generation, see [Phase F: Analysis and Decision](#3.5). For benchmark selection that feeds into CodeAgent, see [BenchmarkAgent](#7.1).

---

## System Overview

CodeAgent implements a five-phase pipeline that progressively refines experiment code from a high-level plan to validated, executable Python scripts. Unlike legacy single-shot code generation, CodeAgent uses iterative feedback loops and specialized agents at each phase to improve code quality and correctness.

**Five-Phase Architecture**:

```mermaid
graph TB
    Input["Input:<br/>experiment plan (YAML)<br/>topic + hypotheses<br/>hardware profile<br/>package constraints"]
    
    Phase1["Phase 1: Blueprint Planning<br/>architecture_planning: bool"]
    Phase2["Phase 2: Sequential Generation<br/>sequential_generation: bool"]
    Phase3["Phase 3: Exec-in-Loop Fixing<br/>exec_fix_max_iterations: int"]
    Phase4["Phase 4: Tree Search<br/>tree_search_enabled: bool"]
    Phase5["Phase 5: Multi-Agent Review<br/>review_max_rounds: int"]
    
    Output["Output:<br/>CodeAgentResult<br/>(files, validation_log, metrics)"]
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Decision{"tree_search_enabled?"}
    Decision -->|Yes| Phase4
    Decision -->|No| Phase5
    Phase4 --> Phase5
    Phase5 --> Output
    
    Phase1 -.->|"[Blueprint]"| Phase2
    Phase2 -.->|"[Initial Files]"| Phase3
    Phase3 -.->|"[Validated Files]"| Decision
```

**Sources**: [researchclaw/pipeline/code_agent.py:5-13](), [researchclaw/pipeline/code_agent.py:192-230]()

---

## Configuration

CodeAgent behavior is controlled by the `CodeAgentConfig` class. All phases are independently toggleable.

| Configuration Key | Type | Default | Description |
|------------------|------|---------|-------------|
| `enabled` | bool | `True` | Enable CodeAgent logic. |
| `architecture_planning` | bool | `True` | Phase 1: Generate deep implementation blueprint. |
| `sequential_generation` | bool | `True` | Phase 2: Generate files one-by-one with dependency tracking. |
| `hard_validation` | bool | `True` | Phase 2.5: AST-based repair gates for syntax errors. |
| `hard_validation_max_repairs` | int | `4` | Max attempts to fix AST/syntax errors. |
| `exec_fix_max_iterations` | int | `3` | Phase 3: Max attempts to fix execution errors in sandbox. |
| `tree_search_enabled` | bool | `False` | Phase 4: Explore multiple solution candidates (high cost). |
| `review_max_rounds` | int | `2` | Phase 5: Max review-revision dialog rounds. |

**Sources**: [researchclaw/pipeline/code_agent.py:42-78]()

---

## Phase 1: Blueprint Planning

The agent first produces a `blueprint` (implementation plan) before writing any code. This blueprint includes per-file pseudocode, tensor shapes, and generation ordering.

- **Implementation**: `_phase1_blueprint` [researchclaw/pipeline/code_agent.py:207-210]()
- **Data Flow**: Takes the `topic`, `exp_plan`, and `metric`. It returns an `arch_spec` (string) and a parsed `blueprint` (dict).
- **Validation**: If blueprint parsing fails, the system falls back to single-shot generation [researchclaw/pipeline/code_agent.py:218-228]().

**Sources**: [researchclaw/pipeline/code_agent.py:5-6](), [researchclaw/pipeline/code_agent.py:207-210]()

---

## Phase 2: Sequential File Generation

Instead of generating all files in one prompt, CodeAgent generates them one-by-one following the dependency order defined in the blueprint.

- **Implementation**: `_phase2_sequential_gen` [researchclaw/pipeline/code_agent.py:218-220]()
- **CodeMem**: The agent maintains a "Code Memory" summary of previously generated files to ensure cross-file consistency (e.g., matching function signatures and class names).
- **Hard Validation**: Each file is passed through an AST parser. If syntax errors are found, the `hard_validation` logic is triggered to repair the code [researchclaw/pipeline/code_agent.py:61-64]().

**Sources**: [researchclaw/pipeline/code_agent.py:7-9](), [researchclaw/pipeline/code_agent.py:61-64]()

---

## Phase 3: Execution-in-the-Loop (Exec-Fix)

The agent executes the generated code in a sandbox and feeds runtime errors back to the LLM for repair.

- **Implementation**: `_phase2_exec_fix` [researchclaw/pipeline/code_agent.py:228-230]()
- **Logic**: It enters a loop (up to `exec_fix_max_iterations`). If the sandbox reports a failure, it constructs a fix prompt containing the `stderr` and the current code [researchclaw/pipeline/code_agent.py:65-67]().
- **Sandbox Requirement**: This phase requires a `sandbox_factory` to be provided to the `CodeAgent` constructor [researchclaw/pipeline/code_agent.py:159-161]().

**Sources**: [researchclaw/pipeline/code_agent.py:10](), [researchclaw/pipeline/code_agent.py:65-67](), [researchclaw/pipeline/code_agent.py:159-161]()

---

## Phase 4: Solution Tree Search

When `tree_search_enabled` is true, the agent explores multiple candidate implementations using a `SolutionNode` tree structure.

- **Implementation**: `_phase3_tree_search` [researchclaw/pipeline/code_agent.py:214-217]()
- **Evaluation**: Each node in the tree is evaluated in the sandbox. The `score` is determined by execution success and the primary metric value [researchclaw/pipeline/code_agent.py:98-100]().
- **Data Structure**: Uses `SolutionNode` to track `node_id`, `parent_id`, `files`, and evaluation `metrics` [researchclaw/pipeline/code_agent.py:85-101]().

**Sources**: [researchclaw/pipeline/code_agent.py:11-12](), [researchclaw/pipeline/code_agent.py:85-101](), [researchclaw/pipeline/code_agent.py:214-217]()

---

## Phase 5: Multi-Agent Review

The final code is subjected to a "Coder-Reviewer" dialog. A reviewer agent identifies issues, and the coder agent revises the files.

- **Implementation**: `_phase4_review` [researchclaw/pipeline/code_agent.py:228-230]()
- **Verdict**: The reviewer provides a JSON response with a verdict and critical issues [researchclaw/pipeline/code_agent.py:75-77]().
- **Convergence**: The loop terminates if the reviewer approves or `review_max_rounds` is reached.

**Sources**: [researchclaw/pipeline/code_agent.py:13](), [researchclaw/pipeline/code_agent.py:75-77]()

---

## OpenCode "Beast Mode" Bridge

For extremely complex experiments, `CodeAgent` can be bypassed in favor of the `OpenCodeBridge` [researchclaw/pipeline/opencode_bridge.py:8-10](). This invokes the external `opencode` CLI (Beast Mode) for multi-file modular generation.

### Complexity Scoring
The `score_complexity` function analyzes the experiment plan to decide if "Beast Mode" is warranted. It calculates a weighted sum based on specific keyword hits [researchclaw/pipeline/opencode_bridge.py:125-185]():
- **Components (0.25)**: "encoder", "transformer", "vae", "attention" [researchclaw/pipeline/opencode_bridge.py:33-52]()
- **File Count Hints (0.20)**: "model.py", "trainer.py", "modular" [researchclaw/pipeline/opencode_bridge.py:55-65]()
- **Domain Complexity (0.20)**: "multi-modal", "diffusion", "mixture of experts" [researchclaw/pipeline/opencode_bridge.py:68-92]()
- **Dependency Depth (0.10)**: "custom layer", "callback", "scheduler" [researchclaw/pipeline/opencode_bridge.py:95-107]()

### Bridge Execution
If `final_score >= threshold` (default 0.6), the system recommends `beast_mode` [researchclaw/pipeline/opencode_bridge.py:196-205](). The `OpenCodeBridge` then:
1. Prepares a temporary workspace containing `EXPERIMENT_PLAN.yaml` and `GUIDANCE.md` [researchclaw/pipeline/opencode_bridge.py:233-245]().
2. Invokes `opencode run --format json` via `subprocess` [researchclaw/pipeline/opencode_bridge.py:20-21]().
3. Returns an `OpenCodeResult` with the generated file set [researchclaw/pipeline/opencode_bridge.py:223-231]().

**Sources**: [researchclaw/pipeline/opencode_bridge.py:1-10](), [researchclaw/pipeline/opencode_bridge.py:125-215](), [researchclaw/pipeline/opencode_bridge.py:223-245]()

---

## Data Structures and Entity Mapping

The following diagrams map the logical agent phases to the specific code entities and data structures used in the implementation.

### Code Entity Space: CodeAgent Internal Flow

```mermaid
graph LR
    subgraph "CodeAgent_Class" [CodeAgent Class]
        Generate["generate()"]
        P1["_phase1_blueprint()"]
        P2["_phase2_sequential_gen()"]
        P3["_phase2_exec_fix()"]
        P4["_phase3_tree_search()"]
        P5["_phase4_review()"]
    end

    subgraph "Data_Structures" [Data Structures]
        Config["CodeAgentConfig"]
        Result["CodeAgentResult"]
        Node["SolutionNode"]
    end

    subgraph "External_Dependencies" [External Dependencies]
        LLM["LLMClient.chat()"]
        SB["SandboxLike.run_project()"]
    end

    Generate --> Config
    Generate --> P1
    P1 --> LLM
    Generate --> P2
    P2 --> LLM
    Generate --> P3
    P3 --> SB
    Generate --> P4
    P4 --> Node
    Generate --> P5
    P5 --> LLM
    Generate --> Result
```

**Sources**: [researchclaw/pipeline/code_agent.py:42-115](), [researchclaw/pipeline/code_agent.py:146-230]()

### Natural Language to Code Entity Mapping

| Natural Language Concept | Code Entity / File Path |
|--------------------------|-------------------------|
| **Blueprint** | `arch_spec` (string) / `blueprint` (dict) [researchclaw/pipeline/code_agent.py:206-210]() |
| **Sequential Generation** | `sequential_generation` toggle [researchclaw/pipeline/code_agent.py:59]() |
| **Execution Fix** | `exec_fix_max_iterations` config [researchclaw/pipeline/code_agent.py:66]() |
| **Tree Search Node** | `SolutionNode` dataclass [researchclaw/pipeline/code_agent.py:85]() |
| **Beast Mode** | `OpenCodeBridge` class [researchclaw/pipeline/opencode_bridge.py:222]() |
| **Complexity Score** | `ComplexityScore` dataclass [researchclaw/pipeline/opencode_bridge.py:111]() |

**Sources**: [researchclaw/pipeline/code_agent.py:59-210](), [researchclaw/pipeline/opencode_bridge.py:111-222]()

---

# Page: FigureAgent

# FigureAgent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/agents/figure_agent/__init__.py](researchclaw/agents/figure_agent/__init__.py)
- [researchclaw/agents/figure_agent/codegen.py](researchclaw/agents/figure_agent/codegen.py)
- [researchclaw/agents/figure_agent/critic.py](researchclaw/agents/figure_agent/critic.py)
- [researchclaw/agents/figure_agent/decision.py](researchclaw/agents/figure_agent/decision.py)
- [researchclaw/agents/figure_agent/integrator.py](researchclaw/agents/figure_agent/integrator.py)
- [researchclaw/agents/figure_agent/nano_banana.py](researchclaw/agents/figure_agent/nano_banana.py)
- [researchclaw/agents/figure_agent/orchestrator.py](researchclaw/agents/figure_agent/orchestrator.py)
- [researchclaw/agents/figure_agent/planner.py](researchclaw/agents/figure_agent/planner.py)
- [researchclaw/agents/figure_agent/renderer.py](researchclaw/agents/figure_agent/renderer.py)
- [researchclaw/agents/figure_agent/style_config.py](researchclaw/agents/figure_agent/style_config.py)
- [researchclaw/utils/__init__.py](researchclaw/utils/__init__.py)
- [researchclaw/utils/sanitize.py](researchclaw/utils/sanitize.py)
- [tests/test_figure_agent.py](tests/test_figure_agent.py)
- [tests/test_rc_sentinel.py](tests/test_rc_sentinel.py)
- [tests/test_universal_codegen_integration.py](tests/test_universal_codegen_integration.py)

</details>



## Purpose and Scope

**FigureAgent** is a specialized multi-agent system responsible for generating publication-quality visualizations during the research pipeline (Stage 17). It follows the architecture of **Visual ChatGPT (Wu et al., 2023)**, where LLMs act as *controllers* calling deterministic render tools instead of generating pixels directly [[researchclaw/agents/figure_agent/codegen.py:8-11](), [researchclaw/agents/figure_agent/renderer.py:11-13]()].

The system handles two distinct types of figures:
1.  **Data-driven charts**: Bar plots, training curves, and heatmaps generated from experiment results using Python (Matplotlib/Seaborn) or LaTeX (TikZ/PGFPlots) [[researchclaw/agents/figure_agent/codegen.py:3-11](), [researchclaw/agents/figure_agent/planner.py:1-10]()].
2.  **Conceptual/Architectural images**: Model diagrams and flowcharts generated via Google's Gemini (Nano Banana) image generation [[researchclaw/agents/figure_agent/nano_banana.py:1-11]()].

Sources: [researchclaw/agents/figure_agent/orchestrator.py:1-10](), [researchclaw/agents/figure_agent/codegen.py:1-11](), [researchclaw/agents/figure_agent/nano_banana.py:1-11]()

---

## Architecture Overview

The `FigureOrchestrator` coordinates a pipeline of specialized agents to transform raw experiment data into a final `FigurePlan` [[researchclaw/agents/figure_agent/orchestrator.py:69-77](), [researchclaw/agents/figure_agent/orchestrator.py:126-127]()].

### Multi-Agent Roles

| Agent | Class Name | Responsibility |
| :--- | :--- | :--- |
| **Decision** | `FigureDecisionAgent` | Analyzes the paper draft to decide which figures are needed and which backend (`code` vs. `image`) to use [[researchclaw/agents/figure_agent/decision.py:95-104]()]. |
| **Planner** | `PlannerAgent` | Analyzes `results.json` to determine chart types, data mappings, and layouts for data-driven figures [[researchclaw/agents/figure_agent/planner.py:85-96]()]. |
| **CodeGen** | `CodeGenAgent` | Generates Python plotting scripts using academic style preambles (300 DPI, colorblind-safe) [[researchclaw/agents/figure_agent/codegen.py:1-11]()]. |
| **Renderer** | `RendererAgent` | Executes scripts in a **Docker sandbox** (preferred) or local subprocess to produce PNG files [[researchclaw/agents/figure_agent/renderer.py:52-63]()]. |
| **Nano Banana**| `NanoBananaAgent` | Generates non-data conceptual images (e.g., architecture diagrams) via Gemini API [[researchclaw/agents/figure_agent/nano_banana.py:61-66]()]. |
| **Critic** | `CriticAgent` | Performs tri-modal review: numerical accuracy, text correctness, and visual quality [[researchclaw/agents/figure_agent/critic.py:23-35]()]. |
| **Integrator** | `IntegratorAgent` | Maps figures to paper sections and generates a `figure_manifest.json` [[researchclaw/agents/figure_agent/integrator.py:35-41]()]. |

Sources: [researchclaw/agents/figure_agent/orchestrator.py:142-181](), [researchclaw/agents/figure_agent/critic.py:1-9](), [researchclaw/agents/figure_agent/decision.py:1-16]()

### System Data Flow

```mermaid
graph TD
    subgraph "Decision Phase"
        S17["Stage 17 Input"] --> DA["FigureDecisionAgent"]
    end

    subgraph "Data-Driven Branch (Code-to-Viz)"
        DA -->|"backend: code"| PA["PlannerAgent"]
        PA -->|"Figure Plan"| CGA["CodeGenAgent"]
        CGA -->|"Python Script"| RA["RendererAgent"]
        RA -->|"PNG Image"| CA["CriticAgent"]
        CA -->|"Feedback"| CGA
    end

    subgraph "Conceptual Branch"
        DA -->|"backend: image"| NBA["NanoBananaAgent (Gemini)"]
    end

    subgraph "Integration Phase"
        RA --> IA["IntegratorAgent"]
        NBA --> IA
        IA --> FP["FigurePlan (Manifest)"]
    end

    style DA fill:#f9f9f9
    style IA fill:#f9f9f9
```
**Diagram: FigureAgent Internal Workflow**

Sources: [researchclaw/agents/figure_agent/orchestrator.py:1-10](), [researchclaw/agents/figure_agent/orchestrator.py:197-206](), [researchclaw/agents/figure_agent/decision.py:41-42]()

---

## Implementation Details

### Data-Driven Visualization (CodeGen & Renderer)
The `CodeGenAgent` utilizes built-in templates for common academic charts, including `_TEMPLATE_BAR_COMPARISON`, `_TEMPLATE_TRAINING_CURVE`, and `_TEMPLATE_HEATMAP` [[researchclaw/agents/figure_agent/codegen.py:90-219]()]. It humanizes metric names (e.g., `primary_metric` → `Performance`) and applies a standard `STYLE_PREAMBLE` containing publication-ready Matplotlib configurations [[researchclaw/agents/figure_agent/codegen.py:56-83](), [researchclaw/agents/figure_agent/style_config.py:130-163]()].

The `RendererAgent` executes these scripts. For security, it defaults to a **Docker sandbox** (`researchclaw/experiment:latest`) with `--network none` to prevent remote code execution from LLM-generated scripts [[researchclaw/agents/figure_agent/renderer.py:7-9](), [researchclaw/agents/figure_agent/renderer.py:33-35]()]. It automatically rewrites absolute host paths to Docker-mapped paths (e.g., `/workspace/output`) to ensure files are saved correctly when running inside a container [[researchclaw/agents/figure_agent/renderer.py:190-194]()].

Sources: [researchclaw/agents/figure_agent/codegen.py:1-11](), [researchclaw/agents/figure_agent/renderer.py:1-13](), [researchclaw/agents/figure_agent/style_config.py:130-184]()

### Conceptual Figures (Nano Banana)
The `NanoBananaAgent` handles non-data figures. It uses a specialized `_ACADEMIC_STYLE_PROMPT` to ensure Gemini generates images suitable for top-tier venues (NeurIPS, ICML, ICLR), focusing on clean lines, vector-like illustrations, and legible text [[researchclaw/agents/figure_agent/nano_banana.py:51-58]()]. It supports models such as `gemini-2.5-flash-image` and `gemini-3-pro-image-preview` [[researchclaw/agents/figure_agent/nano_banana.py:44-49]()].

Sources: [researchclaw/agents/figure_agent/nano_banana.py:1-21](), [researchclaw/agents/figure_agent/nano_banana.py:44-58]()

### Domain-Aware Planning
The `PlannerAgent` uses a `_CHART_TYPE_MATRIX` to map research domains (detected via `_DOMAIN_KEYWORDS`) to appropriate visualization strategies [[researchclaw/agents/figure_agent/planner.py:26-82]()]:
*   **Reinforcement Learning**: Training curves with `mean±std` shading [[researchclaw/agents/figure_agent/planner.py:37]()].
*   **NLP**: Attention heatmaps and BLEU/ROUGE comparisons [[researchclaw/agents/figure_agent/planner.py:45-48]()].
*   **Classification**: Confusion matrices and accuracy bars [[researchclaw/agents/figure_agent/planner.py:27-31]()].

Sources: [researchclaw/agents/figure_agent/planner.py:22-82]()

---

## Code Entity Mapping

```mermaid
classDiagram
    class FigureOrchestrator {
        +orchestrate(context) FigurePlan
        -FigureDecisionAgent _decision
        -PlannerAgent _planner
        -CodeGenAgent _codegen
        -RendererAgent _renderer
        -CriticAgent _critic
        -NanoBananaAgent _nano_banana
    }
    class FigurePlan {
        +manifest: list[dict]
        +markdown_refs: str
        +figure_descriptions: str
        +to_dict() dict
    }
    class RendererAgent {
        +execute(context) AgentStepResult
        -_use_docker: bool
        -_render_one() dict
    }
    class CodeGenAgent {
        +execute(context) AgentStepResult
        -_TEMPLATE_BAR_COMPARISON: str
        -_TEMPLATE_TRAINING_CURVE: str
    }
    class CriticAgent {
        +execute(context) AgentStepResult
        -_review_figure() dict
        -_check_numerical_accuracy() list
    }
    class IntegratorAgent {
        +execute(context) AgentStepResult
        -_build_manifest() list
    }

    FigureOrchestrator --> FigurePlan : produces
    FigureOrchestrator --> CodeGenAgent : manages
    FigureOrchestrator --> RendererAgent : manages
    FigureOrchestrator --> CriticAgent : manages
    FigureOrchestrator --> IntegratorAgent : manages
```
**Diagram: FigureAgent Class Relationships**

Sources: [researchclaw/agents/figure_agent/orchestrator.py:69-126](), [researchclaw/agents/figure_agent/renderer.py:52-65](), [researchclaw/agents/figure_agent/critic.py:23-41](), [researchclaw/agents/figure_agent/integrator.py:35-41]()

---

## Configuration

The system is configured via `FigureAgentConfig` [[researchclaw/agents/figure_agent/orchestrator.py:39-61]()]:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `min_figures` | 3 | Minimum figures to generate [[researchclaw/agents/figure_agent/orchestrator.py:44]()]. |
| `max_figures` | 8 | Maximum figures to generate [[researchclaw/agents/figure_agent/orchestrator.py:45]()]. |
| `max_iterations` | 3 | Max retry loops for CodeGen→Renderer→Critic [[researchclaw/agents/figure_agent/orchestrator.py:47]()]. |
| `use_docker` | None | Auto-detects if Docker is available for sandboxing [[researchclaw/agents/figure_agent/orchestrator.py:50]()]. |
| `output_format` | "python" | Generates `python` scripts or `latex` TikZ code [[researchclaw/agents/figure_agent/orchestrator.py:53]()]. |
| `nano_banana_enabled` | True | Enables Gemini-based image generation [[researchclaw/agents/figure_agent/orchestrator.py:57]()]. |
| `strict_mode` | False | If `True`, any issue found by `CriticAgent` results in a failure [[researchclaw/agents/figure_agent/orchestrator.py:59]()]. |

Sources: [researchclaw/agents/figure_agent/orchestrator.py:38-61]()

---

## Output Artifacts

The system produces several final deliverables via the `FigurePlan` structure [[researchclaw/agents/figure_agent/orchestrator.py:69-77]()]:
*   **`charts/`**: Directory containing all `.png` files and their source `.py` scripts for reproducibility [[researchclaw/agents/figure_agent/renderer.py:113-116]()].
*   **`figure_manifest.json`**: A structured list of figures including `figure_id`, `file_path`, `caption`, and `paper_section` [[researchclaw/agents/figure_agent/integrator.py:79-84]()].
*   **Markdown References**: Ready-to-use `![Figure 1: Caption](charts/fig.png)` strings for paper drafting [[researchclaw/agents/figure_agent/integrator.py:174-188]()].
*   **Figure Descriptions**: Textual descriptions used to prompt the writing agent about available visuals [[researchclaw/agents/figure_agent/integrator.py:194-203]()].

Sources: [researchclaw/agents/figure_agent/orchestrator.py:69-110](), [researchclaw/agents/figure_agent/renderer.py:113-116](), [researchclaw/agents/figure_agent/integrator.py:70-98]()

---

# Page: CodeSearcher Agent

# CodeSearcher Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)
- [researchclaw/web/__init__.py](researchclaw/web/__init__.py)
- [researchclaw/web/_ssrf.py](researchclaw/web/_ssrf.py)
- [researchclaw/web/pdf_extractor.py](researchclaw/web/pdf_extractor.py)
- [researchclaw/web/scholar.py](researchclaw/web/scholar.py)
- [tests/test_web_crawler.py](tests/test_web_crawler.py)

</details>



The **CodeSearcher Agent** is a specialized subsystem within AutoResearchClaw designed to bridge the gap between abstract research hypotheses and concrete, runnable implementations. It autonomously searches GitHub and other open-source repositories to identify real-world implementation patterns, architectural templates, and baseline codebases. This intelligence is then injected into the code generation pipeline to ensure that generated experiments adhere to domain-specific best practices and utilize state-of-the-art libraries correctly.

### Overview and Purpose

The primary goal of the CodeSearcher Agent is to prevent "hallucinated" code architectures by grounding the `CodeAgent` in existing, proven implementations. It performs four key functions:
1.  **Query Generation**: Translates research topics and experiment plans into optimized search queries.
2.  **Pattern Extraction**: Analyzes retrieved code to identify common structural patterns (e.g., specific MoE routing logic or GNN layer definitions).
3.  **Complexity Analysis**: Uses a scoring heuristic to determine if a project requires "Beast Mode" (multi-file, complex orchestration) via the `OpenCodeBridge` [researchclaw/pipeline/opencode_bridge.py:6-10]().
4.  **Context Injection**: Provides the `CodeAgent` with `code_search_result` artifacts to guide sequential file generation [researchclaw/pipeline/code_agent.py:175-176]().

### System Architecture

The CodeSearcher functionality is integrated into the research pipeline through the `CodeAgent` and the `OpenCodeBridge`. While the `CodeAgent` handles the multi-phase generation [researchclaw/pipeline/code_agent.py:3-13](), the search logic informs the "Blueprint Planning" phase. The agent also utilizes the `WebSearchAgent` [researchclaw/web/agent.py:24-24]() and `WebCrawler` [researchclaw/web/crawler.py:10-10]() to fetch and parse repository content.

#### Data Flow: From Topic to Code Pattern
The following diagram illustrates how natural language research goals are transformed into technical implementation patterns used by the code generation entities.

**Figure 1: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Topic["Topic (str)"]
        Plan["Experiment_Plan (str)"]
        Guidance["Domain_Profile (dataclass)"]
    end

    subgraph "CodeSearcher_Logic"
        Complexity["score_complexity()"]
        Keywords["_COMPONENT_KEYWORDS"]
        Domain["_DOMAIN_COMPLEX_KEYWORDS"]
        SSRF["check_url_ssrf()"]
    end

    subgraph "Code_Entity_Space"
        Blueprint["_phase1_blueprint()"]
        Files["Sequential_File_Generation"]
        Bridge["OpenCodeBridge (Beast Mode)"]
        Crawler["WebCrawler (Crawl4AI)"]
    end

    Topic --> Complexity
    Plan --> Complexity
    Keywords -.-> Complexity
    Domain -.-> Complexity

    Complexity -- "URL Found" --> SSRF
    SSRF -- "Safe" --> Crawler
    Crawler -- "Markdown" --> Blueprint

    Complexity -- "score >= threshold" --> Bridge
    Complexity -- "score < threshold" --> Blueprint
    
    Blueprint --> Files
    Bridge --> Files
```
**Sources:** [researchclaw/pipeline/opencode_bridge.py:125-131](), [researchclaw/pipeline/code_agent.py:204-212](), [researchclaw/pipeline/code_agent.py:183-184](), [researchclaw/web/_ssrf.py:21-31](), [researchclaw/web/crawler.py:10-10]()

### Complexity Scoring & "Beast Mode"

Before searching or generating code, the system evaluates the complexity of the task using `score_complexity` [researchclaw/pipeline/opencode_bridge.py:125](). This function calculates a weighted sum (0.0 to 1.0) based on several signals:

| Signal | Weight | Indicators (Keywords) |
| :--- | :--- | :--- |
| **Component Count** | 0.25 | encoder, decoder, discriminator, transformer, attention [researchclaw/pipeline/opencode_bridge.py:33-52]() |
| **File Count Hint** | 0.20 | model.py, trainer.py, dataset.py, modular, multi-file [researchclaw/pipeline/opencode_bridge.py:55-65]() |
| **Domain Complexity** | 0.20 | gan, diffusion, moe, maml, pinn, gnn, reinforcement learning [researchclaw/pipeline/opencode_bridge.py:68-92]() |
| **Condition Count** | 0.15 | baseline, ablation, variant, experiment [researchclaw/pipeline/opencode_bridge.py:160-168]() |
| **Dependency Depth** | 0.10 | custom layer, registry, hook, callback, scheduler [researchclaw/pipeline/opencode_bridge.py:95-107]() |
| **Historical Failures** | 0.10 | Incremented if previous generation attempts in the sandbox failed [researchclaw/pipeline/opencode_bridge.py:169-170]() |

If the final score exceeds a configurable threshold (default 0.6), the system triggers **"Beast Mode"** via `OpenCodeBridge`, which routes the request to an external high-capability coding agent [researchclaw/pipeline/opencode_bridge.py:196-205]().

**Sources:** [researchclaw/pipeline/opencode_bridge.py:146-185](), [researchclaw/pipeline/opencode_bridge.py:207-215]()

### Implementation Detail: The Search-to-Generation Loop

The `CodeAgent` utilizes search results during its first two phases: **Blueprint Planning** and **Sequential File Generation**.

**Figure 2: CodeAgent Implementation Flow**
```mermaid
sequenceDiagram
    participant P as "Stage_10_Executor"
    participant CS as "score_complexity()"
    participant CA as "CodeAgent"
    participant SB as "_SandboxLike (Protocol)"
    participant WC as "WebCrawler"

    P->>CS: score_complexity(exp_plan, topic)
    CS-->>P: ComplexityScore (recommendation)
    
    alt recommendation == "code_agent"
        P->>CA: generate(topic, exp_plan, metric)
        Note over CA: Phase 1: _phase1_blueprint()
        CA->>WC: crawl(github_url)
        WC-->>CA: CrawlResult (markdown)
        CA->>CA: Produces architecture_spec
        Note over CA: Phase 2: Sequential Generation
        loop Each File in Blueprint
            CA->>CA: Generate with CodeMem summaries
        end
        Note over CA: Phase 3: Execution-in-the-Loop
        loop exec_fix_max_iterations
            CA->>SB: run_project(project_dir)
            SB-->>CA: _SandboxResult (stderr, returncode)
            CA->>CA: _repair_logic()
        end
    else recommendation == "beast_mode"
        P->>CA: OpenCodeBridge.run()
    end
    P-->>P: Return CodeAgentResult
```
**Sources:** [researchclaw/pipeline/code_agent.py:146-164](), [researchclaw/pipeline/code_agent.py:204-221](), [researchclaw/pipeline/code_agent.py:65-68](), [researchclaw/pipeline/code_agent.py:122-138](), [researchclaw/web/crawler.py:10-10]()

### Key Classes and Functions

#### `ComplexityScore` [researchclaw/pipeline/opencode_bridge.py:111-118]()
A dataclass that stores the result of the complexity analysis.
- `score`: Float (0.0-1.0).
- `recommendation`: Either `"beast_mode"`, `"code_agent"`, or `"legacy"`.
- `signals`: A dictionary of individual signal scores (e.g., `domain_complexity`).

#### `CodeAgent` [researchclaw/pipeline/code_agent.py:146]()
The main orchestrator for multi-phase generation. It optionally accepts `code_search_result` in its constructor [researchclaw/pipeline/code_agent.py:175]() to guide the generation process.
- `_phase1_blueprint`: Generates a per-file pseudocode and dependency order [researchclaw/pipeline/code_agent.py:208]().
- `_phase3_tree_search`: (Optional) Explores multiple candidate implementations using a tree search [researchclaw/pipeline/code_agent.py:215]().
- `exec_fix_max_iterations`: Controls the self-healing loop using sandbox feedback [researchclaw/pipeline/code_agent.py:66]().

#### `WebCrawler` [researchclaw/web/crawler.py:20-20]()
Handles the retrieval of code and documentation from URLs. It features an SSRF validation check [researchclaw/web/_ssrf.py:21-31]() and falls back to a standard `urllib` crawler [researchclaw/web/crawler.py:97-97]() if advanced headless browsers (Crawl4AI) are unavailable.

#### `OpenCodeBridge` [researchclaw/pipeline/opencode_bridge.py:222]()
Manages the invocation of the external OpenCode CLI when complexity is high. It handles workspace creation and `main.py` entry point enforcement [researchclaw/pipeline/opencode_bridge.py:241-243]().

### Integration with Literature Search
While the `CodeSearcher Agent` focuses on implementation patterns, it shares infrastructure with the literature search system [researchclaw/literature/search.py:1-14](). Specifically, it leverages the deduplication and caching strategies used for academic papers to manage retrieved code snippets and repository metadata.

The system utilizes a unified search interface that can be adapted for code:
- **Unified Search**: The `search_papers` function [researchclaw/literature/search.py:104]() demonstrates how the system combines multiple backends (OpenAlex [researchclaw/literature/openalex_client.py:49](), Semantic Scholar, arXiv) with deduplication logic [researchclaw/literature/search.py:205-240]().
- **Caching Mechanism**: Search results are persisted via `put_cache` and retrieved via `get_cached` [researchclaw/literature/search.py:43-45]() to minimize API overhead.
- **Verification Layer**: Similar to how citations are verified [researchclaw/literature/verify.py:3-15](), the code search results can be cross-referenced against known repositories to ensure implementation integrity.

**Sources:** [researchclaw/pipeline/opencode_bridge.py:1-21](), [researchclaw/pipeline/code_agent.py:1-21](), [researchclaw/literature/search.py:1-14](), [researchclaw/literature/search.py:104-143](), [researchclaw/literature/verify.py:1-15](), [researchclaw/literature/openalex_client.py:49-55]()

---

# Page: Paper Generation and Export

# Paper Generation and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This page provides an overview of how AutoResearchClaw converts research outputs (Markdown drafts, experimental results, citations) into conference-ready LaTeX papers. It covers the architecture of the paper generation pipeline, the template system, the Markdown-to-LaTeX conversion process, and citation verification mechanisms.

For detailed information about the paper writing stages (16-19), see [Phase G: Paper Writing](#3.6). For information about the quality gate that precedes export, see [Phase H: Finalization](#3.7). This page focuses specifically on the technical implementation of stages 22 (`EXPORT_PUBLISH`) and 23 (`CITATION_VERIFY`), plus the template and conversion infrastructure they depend on.

## Pipeline Context

Paper generation and export occur in **Phase H: Finalization** after the paper has been drafted, reviewed, and revised in Phase G. The process involves two primary stages defined in the pipeline contracts:

| Stage | Name | Purpose | Key Artifacts |
|-------|------|---------|---------------|
| 22 | `EXPORT_PUBLISH` | Convert Markdown draft to LaTeX using conference template | `paper.tex`, `paper.pdf` |
| 23 | `CITATION_VERIFY` | Validate all citations against academic databases | `verification_report.json` |
| — | Deliverables | Package all outputs into `deliverables/` directory | Comprehensive bundle |

The export system reads the `RCConfig` to determine the target conference, author information, and bibliography settings.

**Sources:** [researchclaw/pipeline/contracts.py:179-200](), [researchclaw/pipeline/executor.py:185-186](), [researchclaw/templates/converter.py:1-14]()

## Export Configuration

The export behavior is controlled by configuration settings. The system supports major AI conferences including NeurIPS, ICLR, and ICML through specialized `ConferenceTemplate` instances.

Configuration example (logic handled in `RCConfig`):
```yaml
export:
  target_conference: "neurips_2024"  # or "iclr_2025", "icml_2024"
  authors: "Anonymous"
  bib_file: "references"
```

The system automatically resolves these identifiers to `ConferenceTemplate` instances which manage specific LaTeX requirements like `author_format` (e.g., `icml` author lists) and `bib_style`.

**Sources:** [researchclaw/templates/conference.py:20-35](), [researchclaw/templates/conference.py:168-213](), [researchclaw/templates/converter.py:52-60]()

## System Architecture

The following diagram illustrates the flow from Markdown research artifacts to final LaTeX deliverables, bridging the "Natural Language Space" (Markdown) to "Code Entity Space" (Python classes and functions).

### Export and Verification Flow

```mermaid
graph TB
    subgraph "Natural Language Space (Artifacts)"
        DraftMD["paper_revised.md<br/>(Markdown)"]
        RefsBib["references.bib<br/>(BibTeX)"]
    end
    
    subgraph "Code Entity Space (researchclaw.templates)"
        Converter["markdown_to_latex()<br/>[converter.py]"]
        Template["ConferenceTemplate<br/>[conference.py]"]
        Compiler["compile_latex()<br/>[compiler.py]"]
    end
    
    subgraph "Code Entity Space (researchclaw.literature)"
        Novelty["check_novelty()<br/>[novelty.py]"]
        S2Search["search_papers_multi_query()<br/>[search.py]"]
    end
    
    DraftMD --> Converter
    Template --> Converter
    Converter --> PaperTex["paper.tex"]
    
    PaperTex --> Compiler
    Compiler --> PDF["paper.pdf"]
    
    RefsBib --> Novelty
    Novelty --> S2Search
    S2Search --> VerifiedBib["references_verified.bib"]
    
    subgraph "Deliverables Output"
        DelDir["deliverables/<br/>paper.tex<br/>paper.pdf<br/>references_verified.bib"]
    end
    
    PDF --> DelDir
    VerifiedBib --> DelDir
```

**Sources:** [researchclaw/templates/converter.py:52-127](), [researchclaw/templates/compiler.py:54-161](), [researchclaw/literature/novelty.py:185-250]()

## Conference Template System

The template system provides conference-specific formatting through the `ConferenceTemplate` dataclass.

### Template Registry

AutoResearchClaw maintains a registry of templates for major venues. Each template defines specific LaTeX environments and bibliography styles.

```mermaid
graph LR
    subgraph "ConferenceTemplate Entities [conference.py]"
        N24["NEURIPS_2024<br/>(1 column, plainnat)"]
        I25["ICLR_2025<br/>(1 column, iclr2025_conference)"]
        M24["ICML_2024<br/>(2 columns, icml2024)"]
    end
    
    subgraph "Rendering Logic"
        RP["render_preamble()"]
        RF["render_footer()"]
        GSF["get_style_files()"]
    end
    
    N24 --> RP
    I25 --> RP
    M24 --> RP
```

### Template Properties

Each `ConferenceTemplate` instance in `researchclaw/templates/conference.py` defines:

| Property | Purpose |
|----------|---------|
| `style_package` | The `.sty` file name (e.g., `neurips_2024`). |
| `author_format` | Switch for `icml` (authorlist) vs standard `neurips`/`iclr` (author block) [researchclaw/templates/conference.py:78-90](). |
| `columns` | Determines 1-column vs 2-column layout. |
| `bib_style` | The `.bst` style to use for the bibliography. |

**Sources:** [researchclaw/templates/conference.py:20-35](), [researchclaw/templates/conference.py:126-159](), [researchclaw/templates/conference.py:168-213]()

## Markdown-to-LaTeX Conversion

The `markdown_to_latex` function in `researchclaw/templates/converter.py` handles the conversion of AI-generated Markdown into syntactically correct LaTeX.

### Conversion Pipeline Logic

1.  **Preprocessing**: Handles duplicate tables via `_deduplicate_tables` [researchclaw/templates/converter.py:103]() and rounds raw metrics [researchclaw/templates/converter.py:89]().
2.  **Section Parsing**: Splits content into sections (Abstract, Introduction, etc.) using `_parse_sections` [researchclaw/templates/converter.py:90]().
3.  **Inline Conversion**: Translates formatting while preserving math blocks `\(...\)` and `\[...\]` [researchclaw/templates/converter.py:9]().
4.  **Sanitization**: A final pass `_sanitize_latex_output` [researchclaw/templates/converter.py:135]() fixes common LLM artifacts like unescaped HTML entities (`&nbsp;`) or broken citation markers (`:NOT_IN_BIB`) [researchclaw/templates/converter.py:161-162]().

**Sources:** [researchclaw/templates/converter.py:52-127](), [researchclaw/templates/converter.py:135-195]()

## Automated Compilation and Repair

The system attempts to verify `.tex` files compile using `compile_latex` in `researchclaw/templates/compiler.py`.

### Self-Healing Compilation

If `pdflatex` fails, the system enters a repair loop defined in `fix_common_latex_errors` [researchclaw/templates/compiler.py:164]():
- **Cyrillic Transliteration**: Automatically converts non-Latin author names that crash `pdflatex` using a mapping [researchclaw/templates/compiler.py:26-39]().
- **Table Repair**: Fixes escaped ampersands `\&` inside tabular environments where they should be raw `&` separators [researchclaw/templates/compiler.py:185-189]().
- **Unicode Sanitization**: Strips problematic invisible characters like `U+202F` (NARROW NO-BREAK SPACE) that crash subprocess text decoding [researchclaw/templates/compiler.py:96-100]().

**Sources:** [researchclaw/templates/compiler.py:54-161](), [researchclaw/templates/compiler.py:164-189]()

## Citation Verification and Novelty

Before final export, the system validates the bibliography and checks for research novelty.

### Novelty Checking (Stage 23)
The `check_novelty` function [researchclaw/literature/novelty.py:185]() uses Semantic Scholar and arXiv to:
1.  Extract keywords from the generated hypotheses [researchclaw/literature/novelty.py:218-219]().
2.  Search for existing papers using `search_papers_multi_query` [researchclaw/literature/novelty.py:232]().
3.  Compute a `novelty_score` using Jaccard similarity [researchclaw/literature/novelty.py:150-156]() and title comparison [researchclaw/literature/novelty.py:159-162]().

### Visual Quality and Figures
The export pipeline leverages `researchclaw/experiment/visualize.py` to generate publication-quality charts:
- **Style Injection**: `_setup_academic_style` [researchclaw/experiment/visualize.py:93]() sets LaTeX-compatible fonts (serif) and high DPI (300) [researchclaw/experiment/visualize.py:96-104]().
- **Color Palettes**: Uses Paul Tol colorblind-safe palettes like `_PAUL_TOL_BRIGHT` [researchclaw/experiment/visualize.py:38-46]().

**Sources:** [researchclaw/literature/novelty.py:185-250](), [researchclaw/experiment/visualize.py:93-114](), [researchclaw/pipeline/executor.py:186]()

## Deliverables and Export

For details on the specific conference templates and their requirements, see [Conference Templates](#8.1).
For technical details on the conversion logic, see [Markdown-to-LaTeX Conversion](#8.2).
For the mechanics of the citation validation, see [Citation Verification System](#8.3).

---

# Page: Conference Templates

# Conference Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/models.py](researchclaw/literature/models.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [researchclaw/templates/styles/iclr_2025/iclr2025_conference.bst](researchclaw/templates/styles/iclr_2025/iclr2025_conference.bst)
- [researchclaw/templates/styles/iclr_2026/iclr2026_conference.bst](researchclaw/templates/styles/iclr_2026/iclr2026_conference.bst)
- [researchclaw/templates/styles/icml_2025/icml2025.bst](researchclaw/templates/styles/icml_2025/icml2025.bst)
- [researchclaw/templates/styles/icml_2026/icml2026.bst](researchclaw/templates/styles/icml_2026/icml2026.bst)
- [tests/test_rc_citation_verify.py](tests/test_rc_citation_verify.py)
- [tests/test_rc_config.py](tests/test_rc_config.py)
- [tests/test_rc_llm.py](tests/test_rc_llm.py)
- [tests/test_rc_templates.py](tests/test_rc_templates.py)

</details>



This document describes the conference template system used in Phase H (Finalization) to convert research outputs into conference-ready LaTeX papers. Conference templates define the formatting requirements, document structure, and LaTeX preambles for target venues.

For information about the markdown-to-LaTeX conversion pipeline that uses these templates, see [8.2 Markdown-to-LaTeX Conversion](). For details on citation verification during export, see [8.3 Citation Verification System](). For the overall paper generation workflow, see [3.7 Phase H: Finalization]().

---

## Supported Conferences

AutoResearchClaw provides built-in support for major machine learning and physics conferences. Each template encapsulates venue-specific formatting requirements including document class, style packages, column layout, author formatting, and bibliography styles [researchclaw/templates/conference.py:1-9]().

| Conference | Canonical Name | Year | Columns | Style Package | Bibliography Style |
|------------|---------------|------|---------|---------------|-------------------|
| **NeurIPS** | `neurips_2024` | 2024 | 1 | `neurips_2024` | `plainnat` |
| **NeurIPS** | `neurips_2025` | 2025 | 1 | `neurips_2025` | `plainnat` |
| **ICLR** | `iclr_2025` | 2025 | 1 | `iclr2025_conference` | `iclr2025_conference` |
| **ICLR** | `iclr_2026` | 2026 | 1 | `iclr2026_conference` | `iclr2026_conference` |
| **ICML** | `icml_2025` | 2025 | 2 | `icml2025` | `icml2025` |
| **ICML** | `icml_2026` | 2026 | 2 | `icml2026` | `icml2026` |
| **JHEP** | `jhep` | 2024 | 1 | `jheppub` | `JHEP` |
| **PRD (RevTeX)**| `revtex_prd` | 2024 | 2 | None | `apsrev4-2` |

**Style Management**: Style files (`.sty`, `.bst`, `.cls`) are stored locally under `researchclaw/templates/styles/<name>/` [researchclaw/templates/conference.py:126-138](). While the system attempts to bundle these, the generated `.tex` includes the official download URL as a comment for user verification [researchclaw/templates/conference.py:67-71]().

**Sources:** [researchclaw/templates/conference.py:1-9](), [researchclaw/templates/conference.py:126-138](), [researchclaw/templates/conference.py:168-213]()

---

## ConferenceTemplate Architecture

### ConferenceTemplate Dataclass

The `ConferenceTemplate` dataclass [researchclaw/templates/conference.py:20-35]() is a frozen specification for a single venue's LaTeX requirements.

```python
@dataclass(frozen=True)
class ConferenceTemplate:
    name: str
    display_name: str
    year: int
    document_class: str
    style_package: str
    style_options: str
    extra_packages: tuple[str, ...]
    author_format: str  # "neurips" | "iclr" | "icml" | "revtex" | "jhep"
    bib_style: str
    columns: int  # 1 or 2
    style_download_url: str
    preamble_extra: str = ""
```

**Key Attributes**:
*   **author_format**: Controls the logic for rendering author blocks. For example, ICML requires an environment [researchclaw/templates/conference.py:141-147](), while RevTeX requires authors after the document start [researchclaw/templates/conference.py:81-88]().
*   **extra_packages**: A tuple of standard LaTeX packages (e.g., `amsmath`, `graphicx`, `booktabs`, `algorithm`) included in every draft [researchclaw/templates/conference.py:175-188]().
*   **preamble_extra**: Allows for venue-specific commands like `\icmltitlerunning{__TITLE__}` where `__TITLE__` is dynamically replaced [researchclaw/templates/conference.py:51-52]().

**Sources:** [researchclaw/templates/conference.py:20-35](), [researchclaw/templates/conference.py:51-52](), [researchclaw/templates/conference.py:140-159]()

---

### Template Registry and Data Flow

The system maps natural language conference names to specific code entities via a registry lookup.

**Diagram: Template Registry Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Request: 'ICML 2025'"]
        Alias["Short Alias: 'neurips'"]
        ConfigVal["config.yaml: export.target_conference"]
    end

    subgraph "Code Entity Space"
        Registry["CONFERENCE_REGISTRY: dict"]
        T_ICML25["ICML_2025: ConferenceTemplate"]
        T_NIPS24["NEURIPS_2024: ConferenceTemplate"]
        T_ICLR25["ICLR_2025: ConferenceTemplate"]
    end

    UserReq --> Registry
    Alias --> Registry
    ConfigVal --> Registry
    
    Registry --> T_ICML25
    Registry --> T_NIPS24
    Registry --> T_ICLR25

    T_ICML25 --> Render["render_preamble()"]
    T_ICML25 --> GetFiles["get_style_files()"]
```

**Sources:** [researchclaw/templates/conference.py:168-213](), [researchclaw/templates/conference.py:126-138]()

---

## LaTeX Document Generation

### Preamble Rendering Logic

The `render_preamble` method [researchclaw/templates/conference.py:37-116]() constructs the top of the `.tex` file. It handles architectural differences in how conferences handle the `\author` and `\title` commands.

**Diagram: Author Rendering Logic (BUG-51 Fix)**

```mermaid
graph TD
    subgraph "render_preamble() Logic"
        Start["Start Rendering"]
        CheckFormat{"self.author_format"}
        
        ICML_Logic["Place author block AFTER \\begin{document} via \\begin{icmlauthorlist}"]
        RevTeX_Logic["Place \\title and \\author AFTER \\begin{document}"]
        Std_Logic["Place author block in PREAMBLE via \\author{}"]
        
        Finalize["Combine with \\maketitle and Abstract"]
    end

    Start --> CheckFormat
    CheckFormat -- "icml" --> ICML_Logic
    CheckFormat -- "revtex" --> RevTeX_Logic
    CheckFormat -- "standard" --> Std_Logic
    
    ICML_Logic --> Finalize
    RevTeX_Logic --> Finalize
    Std_Logic --> Finalize
```

*   **ICML**: Authors are wrapped in an `icmlauthorlist` environment [researchclaw/templates/conference.py:141-147]() and placed after `\begin{document}` [researchclaw/templates/conference.py:78-80]().
*   **RevTeX**: Both `\title` and `\author` must appear after `\begin{document}` [researchclaw/templates/conference.py:83-88]().
*   **Standard (NeurIPS/ICLR)**: The standard `\author{...}` command is used in the preamble [researchclaw/templates/conference.py:90-91]().

**Sources:** [researchclaw/templates/conference.py:78-91](), [researchclaw/templates/conference.py:141-159]()

### Bibliography and Footer

The `render_footer` method [researchclaw/templates/conference.py:118-124]() completes the document by injecting the bibliography style defined in the template and closing the document environment.

```python
def render_footer(self, bib_file: str = "references") -> str:
    return (
        f"\n\\bibliographystyle{{{self.bib_style}}}\n"
        f"\\bibliography{{{bib_file}}}\n"
        f"\n"
        f"\\end{{document}}\n"
    )
```

**Sources:** [researchclaw/templates/conference.py:118-124]()

---

## Style File Management

The system maintains a directory of physical LaTeX style files to ensure the generated paper can be compiled. The `get_style_files` method [researchclaw/templates/conference.py:126-138]() retrieves these from the `styles/` subdirectory [researchclaw/templates/conference.py:17]().

| Conference | Bundled Files | Source Path |
|------------|---------------|-------------|
| ICML 2025 | `icml2025.bst` | `templates/styles/icml_2025/` |
| ICLR 2025 | `iclr2025_conference.bst` | `templates/styles/iclr_2025/` |
| ICLR 2026 | `iclr2026_conference.bst` | `templates/styles/iclr_2026/` |

**Sources:** [researchclaw/templates/conference.py:126-138](), [researchclaw/templates/styles/icml_2025/icml2025.bst:1-3](), [researchclaw/templates/styles/iclr_2026/iclr2026_conference.bst:1-4]()

---

## Automated Repair and Compilation

After template rendering, the system uses `compile_latex()` [researchclaw/templates/compiler.py:54-161]() to verify the output. This utility includes automated fixes for common template-related issues:
*   **Unicode Sanitization**: Strips problematic characters like `U+202F` that crash `pdflatex` [researchclaw/templates/compiler.py:96-100]().
*   **Cyrillic Transliteration**: Automatically converts Cyrillic author names to Latin to prevent font encoding errors [researchclaw/templates/compiler.py:24-39]().
*   **Table Fixes**: Repairs escaped ampersands (`\&`) inside tabular environments [researchclaw/templates/compiler.py:188-192]().

**Sources:** [researchclaw/templates/compiler.py:24-39](), [researchclaw/templates/compiler.py:96-100](), [researchclaw/templates/compiler.py:188-192]()

---

## Integration with Pipeline Contracts

The template system is primarily utilized by **Stage 22 (EXPORT_PUBLISH)**. According to the pipeline contracts [researchclaw/pipeline/contracts.py:192-198](), this stage transforms the revised paper draft into final artifacts.

| Stage | Input Files | Output Files | Contract |
|-------|-------------|--------------|----------|
| `Stage.EXPORT_PUBLISH` | `paper_revised.md` | `paper.tex`, `references.bib`, `.sty` files | Produces submission-ready LaTeX bundle |

**Sources:** [researchclaw/pipeline/contracts.py:192-198]()

---

# Page: Markdown-to-LaTeX Conversion

# Markdown-to-LaTeX Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)

</details>



## Purpose and Scope

The Markdown-to-LaTeX conversion system transforms the pipeline's Markdown-formatted research papers into conference-ready LaTeX documents. This system is invoked during **Stage 22: Export & Publish** as part of Phase H: Finalization [researchclaw/pipeline/executor.py:180-186](). It handles all aspects of Markdown-to-LaTeX transformation, including section parsing, inline formatting, professional table rendering via `booktabs`, and strict preservation of mathematical notation.

The converter is designed with zero external dependencies (using only standard library `re`, `threading`, and `textwrap`) to ensure portability across different execution environments [researchclaw/templates/converter.py:7-21]().

Sources: [researchclaw/pipeline/executor.py:180-186](), [researchclaw/templates/converter.py:1-21](), [researchclaw/templates/converter.py:52-60]()

---

## Conversion Pipeline Architecture

The conversion system is implemented in `researchclaw/templates/converter.py` and follows a multi-stage pipeline. It integrates data from the experiment runs and the `FigureAgent` to produce the final document.

### Logic Flow and Entity Mapping

This diagram maps the functional steps to the specific internal functions within the `converter.py` module, illustrating the transition from natural language markdown to structured LaTeX code.

```mermaid
graph TD
    Input["Markdown Input<br/>(paper_md)"]
    
    subgraph "Preprocessing & Parsing"
        PreProc["_preprocess_markdown()<br/>Normalize whitespace"]
        Round["_round_raw_metrics()<br/>Format floating points"]
        ParseSec["_parse_sections()<br/>Split by headings"]
    end

    subgraph "Extraction"
        ExtTitle["_extract_title()<br/>Detect H1 or # Title"]
        ExtAbs["_extract_abstract()<br/>Find 'Abstract' section"]
    end

    subgraph "Document Assembly"
        BuildBody["_build_body()<br/>Convert MD to LaTeX"]
        Dedup["_deduplicate_tables()<br/>IMP-30: Remove duplicates"]
        Template["ConferenceTemplate<br/>render_preamble() / render_footer()"]
    end

    subgraph "Post-processing & Sanitization"
        Sanitize["_sanitize_latex_output()<br/>Handle Unicode & Bib artifacts"]
        FinalTex["Final .tex File"]
    end

    Input --> PreProc
    PreProc --> Round
    Round --> ParseSec
    
    ParseSec --> ExtTitle
    ParseSec --> ExtAbs
    ParseSec --> BuildBody
    
    ExtTitle --> Template
    ExtAbs --> Template
    BuildBody --> Dedup
    Dedup --> Template
    
    Template --> Sanitize
    Sanitize --> FinalTex
```

Sources: [researchclaw/templates/converter.py:86-127](), [researchclaw/templates/converter.py:135-140]()

---

## Data Integration: Tables and Figures

A critical feature of the pipeline is the "Zero-Modification" rule for experimental data. The LLM is instructed not to generate numbers; instead, the system injects results directly into the document.

### Results Table Management
The results table builder ensures that experimental evidence is presented accurately.

- **Main Results**: Uses `\begin{table}` or `\begin{table*}` (for two-column formats like ICML) [researchclaw/templates/converter.py:13-14]().
- **Table Counters**: The converter maintains thread-local counters `_render_counters.table` and `_render_counters.figure` to ensure unique numbering during the conversion pass [researchclaw/templates/converter.py:25-46]().
- **Deduplication**: The `_deduplicate_tables` function identifies and removes redundant table environments that might have been generated by the LLM in multiple section drafts [researchclaw/templates/converter.py:102-103]().

### Figure and Visualization Styling
Figures generated during the experiment execution (Stage 13/14) are styled for publication.

- **Publication Standards**: The `visualize.py` module enforces academic-standard DPI (300) and uses the Paul Tol colorblind-safe palette for all charts [researchclaw/experiment/visualize.py:37-46](), [researchclaw/experiment/visualize.py:104-105]().
- **Academic Styling**: The `_setup_academic_style` function configures `matplotlib` with serif fonts and appropriate label sizes to match LaTeX document aesthetics [researchclaw/experiment/visualize.py:93-114]().

Sources: [researchclaw/templates/converter.py:25-46](), [researchclaw/templates/converter.py:102-103](), [researchclaw/experiment/visualize.py:37-46](), [researchclaw/experiment/visualize.py:93-114]()

---

## Math and Formatting Preservation

The system uses a protection mechanism to ensure that LaTeX math environments are not corrupted by Markdown escaping.

| Element | Markdown/Input | LaTeX Output | Preservation Logic |
| :--- | :--- | :--- | :--- |
| **Inline Math** | `\(x^2\)` or `$x^2$` | `\(x^2\)` | Extracted and restored verbatim [researchclaw/templates/converter.py:9]() |
| **Display Math** | `\[ E=mc^2 \]` | `\[ E=mc^2 \]` | Handled as block element [researchclaw/templates/converter.py:9]() |
| **Citations** | `\cite{key2024}` | `\cite{key2024}` | Regex-protected from escaping [researchclaw/templates/converter.py:11]() |
| **Bold/Italic** | `**text**` / `*text*` | `\textbf{text}` / `\textit{text}` | Converted via `_convert_inline` [researchclaw/templates/converter.py:10-11]() |

### Post-Processing Sanitization
The `_sanitize_latex_output` function acts as a safety net for artifacts [researchclaw/templates/converter.py:135-140]():
1. **Citation Recovery**: Converts any missed `[Author et al., 2024]` patterns back to `\cite{key}` using `bib_entries` and merges multi-citations (e.g., `[\cite{a}, \cite{b}]` → `\cite{a, b}`) [researchclaw/templates/converter.py:143-158]().
2. **Verbatim Protection**: The `_cite_outside_verbatim` helper ensures that citation regex replacements do not corrupt `verbatim`, `lstlisting`, or `minted` blocks [researchclaw/templates/converter.py:165-182]().
3. **Unicode Fixes**: Replaces Greek/Math Unicode characters (e.g., `α`, `∑`) with their LaTeX command equivalents to prevent `pdflatex` crashes [researchclaw/templates/converter.py:184-190]().
4. **Broken Citations**: Removes markers like `NOT_IN_BIB` that may result from failed citation lookups [researchclaw/templates/converter.py:161-162]().
5. **HTML Cleanup**: Replaces `&nbsp;` with `~` and `&amp;` with `\&` [researchclaw/templates/converter.py:192-193]().

Sources: [researchclaw/templates/converter.py:135-195](), [researchclaw/templates/converter.py:8-14]()

---

## Template Integration

The `markdown_to_latex` function accepts a `ConferenceTemplate` object which governs the document's preamble and footer [researchclaw/templates/converter.py:54]().

### Template System Entity Mapping

This diagram shows how the `ConferenceTemplate` class (Code Entity) manages the generation of specific LaTeX structures.

```mermaid
graph LR
    subgraph "ConferenceTemplate Entity"
        TPL["ConferenceTemplate Class"]
        RP["render_preamble()"]
        RF["render_footer()"]
    end

    subgraph "LaTeX Document Space"
        DocClass["\documentclass{...}"]
        Styles["\usepackage{...}"]
        Auth["\author{...}"]
        BibStyle["\bibliographystyle{...}"]
        BibFile["\bibliography{...}"]
    end

    TPL --> RP
    TPL --> RF
    RP --> DocClass
    RP --> Styles
    RP --> Auth
    RF --> BibStyle
    RF --> BibFile
```

### Supported Templates
The system includes built-in support for major conferences defined in `researchclaw/templates/conference.py`:
- **NeurIPS**: Single-column, `plainnat` bibliography style, uses `neurips_2024.sty` [researchclaw/templates/conference.py:168-194]().
- **ICLR**: Single-column, uses `iclr2025_conference.sty` [researchclaw/templates/conference.py:196-215]().
- **ICML**: Two-column structure with specific `icmlauthorlist` and `icmlaffiliation` requirements [researchclaw/templates/conference.py:78-80](), [researchclaw/templates/conference.py:141-147]().
- **Physical Review (RevTeX)**: Specific handling for `revtex4-2` where titles and authors appear after `\begin{document}` [researchclaw/templates/conference.py:81-88]().

Sources: [researchclaw/templates/converter.py:52-127](), [researchclaw/templates/conference.py:21-35](), [researchclaw/templates/conference.py:168-215]()

---

## Compilation and Error Repair

After conversion, the system attempts to compile the `.tex` file using `compile_latex` [researchclaw/templates/compiler.py:54](). This utility provides automated "self-healing" for common LaTeX errors:

1. **Multi-Pass Compilation**: Executes `pdflatex` → `bibtex` → `pdflatex` (x2) to resolve all cross-references [researchclaw/templates/compiler.py:105-124]().
2. **Error Repair**: If compilation fails, `fix_common_latex_errors` parses the log and applies fixes such as:
   - Fixing escaped ampersands (`\&` → `&`) inside tabular environments [researchclaw/templates/compiler.py:188-190]().
   - Repairing escaped braces in tabular column specifications [researchclaw/templates/compiler.py:177-183]().
   - Transliterating Cyrillic characters in author names to Latin to avoid `pdflatex` encoding errors [researchclaw/templates/compiler.py:26-39]().

Sources: [researchclaw/templates/compiler.py:54-161](), [researchclaw/templates/compiler.py:164-190]()

---

# Page: Citation Verification System

# Citation Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/literature/arxiv_client.py](researchclaw/literature/arxiv_client.py)
- [researchclaw/literature/cache.py](researchclaw/literature/cache.py)
- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/semantic_scholar.py](researchclaw/literature/semantic_scholar.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)
- [tests/test_rc_cache.py](tests/test_rc_cache.py)
- [tests/test_rc_e2e_regression.py](tests/test_rc_e2e_regression.py)
- [tests/test_rc_literature.py](tests/test_rc_literature.py)

</details>



## Purpose and Scope

The Citation Verification System implements a **4-layer citation integrity check** that validates every BibTeX reference against real academic databases to prevent hallucinated citations in generated papers. This system is the final quality control mechanism in the AutoResearchClaw pipeline (Stage 23), ensuring that only verified academic references appear in the final paper.

The system uses a combination of direct identifier lookups (arXiv ID, DOI), fuzzy title matching, and structured metadata comparison to classify citations as `VERIFIED`, `SUSPICIOUS`, or `HALLUCINATED`.

**Sources:** [researchclaw/literature/verify.py:1-18](), [researchclaw/literature/verify.py:43-50]()

---

## System Architecture

The citation verification system implements a **cascade verification strategy** with four sequential layers of increasing scope. If a high-confidence match is found in an earlier layer, subsequent layers are skipped for that entry.

### Verification Flow and Code Entities

The following diagram maps the conceptual verification layers to the specific functions and classes in the codebase.

Title: Citation Verification Logic Flow
```mermaid
graph TD
    subgraph "Input Processing"
        RawBib["BibTeX String"]
        Parser["parse_bibtex_entries()"]
    end

    subgraph "Verification Layers (researchclaw/literature/verify.py)"
        L1["verify_by_arxiv_id()"]
        L2["verify_by_doi()"]
        L3["verify_by_title_search()"]
        L4["LLM Relevance Check (relevance_score)"]
    end

    subgraph "Comparison Engine"
        Sim["title_similarity()"]
    end

    subgraph "Results & Artifacts"
        CRes["CitationResult"]
        VRep["VerificationReport"]
        Filter["filter_verified_bibtex()"]
    end

    RawBib --> Parser
    Parser --> L1
    L1 -- "None (No ID)" --> L2
    L1 -- "Found" --> Sim
    L2 -- "None (No DOI)" --> L3
    L2 -- "Found" --> Sim
    L3 -- "search_papers()" --> Sim
    Sim --> CRes
    CRes --> VRep
    VRep --> Filter
```
**Sources:** [researchclaw/literature/verify.py:3-15](), [researchclaw/literature/verify.py:134-150](), [researchclaw/literature/verify.py:330-370](), [researchclaw/literature/search.py:104-134]()

---

## Core Data Structures

### VerifyStatus Enum
The system classifies every citation into one of four states defined in `VerifyStatus`:

| Status | Value | Meaning |
| :--- | :--- | :--- |
| `VERIFIED` | `verified` | API confirms existence + title similarity ≥ 0.80. |
| `SUSPICIOUS` | `suspicious` | Found a paper but metadata diverges (0.50 ≤ sim < 0.80). |
| `HALLUCINATED` | `hallucinated` | Not found via any API or similarity < 0.50. |
| `SKIPPED` | `skipped` | Entry cannot be verified (e.g., missing title). |

**Sources:** [researchclaw/literature/verify.py:43-50]()

### CitationResult and VerificationReport
The `CitationResult` class [researchclaw/literature/verify.py:53-64]() stores the outcome for a single entry, including the `matched_paper` (a `Paper` object from `researchclaw/literature/models.py`) and a `relevance_score`. 

The `VerificationReport` [researchclaw/literature/verify.py:87-95]() aggregates these results and calculates an `integrity_score`, defined as the fraction of verifiable citations that are verified [researchclaw/literature/verify.py:98-103]().

---

## The Four-Layer Verification Strategy

### Layer 1: arXiv ID Lookup
**Function:** `verify_by_arxiv_id(arxiv_id, expected_title)`
This layer performs a direct `id_list` query to the arXiv API. It is the fastest and most reliable check for pre-prints.
- **Logic:** If the ID is valid, it compares the returned title with the expected title using `title_similarity()`.
- **Threshold:** A similarity ≥ 0.80 results in `VERIFIED` status.
- **API Endpoint:** `https://export.arxiv.org/api/query?id_list={arxiv_id}` [researchclaw/literature/verify.py:178-191]().

**Sources:** [researchclaw/literature/verify.py:183-220]()

### Layer 2: DOI Resolution
**Function:** `verify_by_doi(doi, expected_title)`
Resolves Digital Object Identifiers via the CrossRef API (`https://api.crossref.org/works/{doi}`).
- **Success (200 OK):** Extracts the title and performs similarity check.
- **Failure (404 Not Found):** Immediately marks the citation as `HALLUCINATED`.
- **Network Error:** Returns `None` to allow fallback to Layer 3.

**Sources:** [researchclaw/literature/verify.py:223-264]()

### Layer 3: Title Search
**Function:** `verify_by_title_search(title)`
If no unique identifier (arXiv/DOI) is provided, the system searches multiple academic sources by the paper's title.
- **Implementation:** Uses `search_papers()` from `researchclaw/literature/search.py` [researchclaw/literature/search.py:104-112]().
- **Source Priority:** OpenAlex (10K/day) → Semantic Scholar (1K/5min) → arXiv (1/3s) [researchclaw/literature/search.py:34-36]().
- **Logic:** It retrieves results and selects the one with the highest `title_similarity()`.

**Sources:** [researchclaw/literature/verify.py:267-327](), [researchclaw/literature/search.py:143-184]()

### Layer 4: LLM Relevance Scoring
The `CitationResult` includes a `relevance_score` field [researchclaw/literature/verify.py:63](). This score (0.0–1.0) is intended to be set by an LLM check to ensure that even if a paper exists, it is contextually relevant to the research topic.

**Sources:** [researchclaw/literature/verify.py:63-64](), [researchclaw/literature/verify.py:74-75]()

---

## Similarity and Parsing Logic

### Title Similarity Algorithm
The `title_similarity()` function [researchclaw/literature/verify.py:158-172]() uses a word-overlap Jaccard-like approach:
1. Strips non-alphanumeric characters and converts to lowercase via regex `[^a-z0-9\s]` [researchclaw/literature/verify.py:166]().
2. Tokenizes into sets of words.
3. Calculates `len(wa & wb) / max(len(wa), len(wb))`. Using the maximum length as the denominator prevents short titles from inflating the score.

### BibTeX Parsing
The `parse_bibtex_entries()` function [researchclaw/literature/verify.py:134-150]() uses regular expressions (`_ENTRY_RE` and `_FIELD_RE`) to transform raw BibTeX text into structured dictionaries. It specifically extracts `title`, `author`, `year`, `doi`, and `eprint` (for arXiv IDs).

**Sources:** [researchclaw/literature/verify.py:123-150]()

---

## Literature Search Backend Integration

The verification system relies on the unified `search_papers` interface which aggregates data from multiple clients and handles rate limiting via circuit breakers.

| Client | Code Entity | Key Feature |
| :--- | :--- | :--- |
| **OpenAlex** | `search_openalex` | Primary source. Most generous rate limits (10k/day). Reconstructs abstracts from inverted index [researchclaw/literature/openalex_client.py:9-15](). |
| **Semantic Scholar** | `search_semantic_scholar` | Secondary source. Uses 3-state circuit breaker (`CLOSED`, `OPEN`, `HALF_OPEN`) [researchclaw/literature/semantic_scholar.py:43-53](). |
| **arXiv** | `search_arxiv` | Tertiary source. Uses `arxiv` library with built-in rate limiting and a custom circuit breaker [researchclaw/literature/arxiv_client.py:1-14](). |

Title: Literature Search Multi-Source Data Flow
```mermaid
graph TD
    subgraph "Search Interface (researchclaw/literature/search.py)"
        SP["search_papers()"]
        Cache["researchclaw/literature/cache.py"]
        Dedup["_deduplicate()"]
    end

    subgraph "Clients"
        OA["openalex_client.py"]
        S2["semantic_scholar.py"]
        AR["arxiv_client.py"]
    end

    subgraph "Verification Context"
        VTS["verify_by_title_search()"]
    end

    VTS --> SP
    SP --> Cache
    Cache -- "Miss" --> OA
    OA -- "RateLimit/Fail" --> S2
    S2 -- "RateLimit/Fail" --> AR
    OA & S2 & AR --> Dedup
    Dedup --> SP
```

**Sources:** [researchclaw/literature/search.py:104-134](), [researchclaw/literature/openalex_client.py:49-55](), [researchclaw/literature/semantic_scholar.py:148-172](), [researchclaw/literature/arxiv_client.py:135-160](), [researchclaw/literature/cache.py:44-56]()

---

## Summary of Verification Rules

| Component | Mechanism | Failure Threshold | Outcome |
| :--- | :--- | :--- | :--- |
| **Citations** | arXiv/DOI/Search | Similarity < 0.50 | Mark `HALLUCINATED` [researchclaw/literature/verify.py:14]() |
| **Metadata Divergence** | Title Comparison | 0.50 ≤ Sim < 0.80 | Mark `SUSPICIOUS` [researchclaw/literature/verify.py:13]() |
| **Integrity Score** | `integrity_score` | N/A | Ratio of Verified/Verifiable [researchclaw/literature/verify.py:98-103]() |

**Sources:** [researchclaw/literature/verify.py:10-15](), [researchclaw/literature/verify.py:98-103]()

---

# Page: OpenClaw Integration

# OpenClaw Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/integration-guide.md](docs/integration-guide.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)

</details>



## Purpose and Scope

This document covers the integration between AutoResearchClaw and the **OpenClaw** AI assistant platform. It explains how OpenClaw can automatically discover, install, configure, and execute the entire 23-stage research pipeline using natural language commands. This includes the automated setup workflow, the **Agent Client Protocol (ACP)** for persistent sessions, and the typed bridge adapters that connect the pipeline to external capabilities like messaging and web browsing.

For detailed information about the six optional bridge adapters (cron, message, memory, sessions, web_fetch, browser), see [OpenClaw Bridge Adapters](#9.1). For the automated setup workflow specifics, see [Automated Setup Workflow](#9.2).

---

## Overview

OpenClaw integration enables users to launch autonomous research with a single natural language message: "Research [your topic]". OpenClaw reads the project's documentation files to understand its role as a research orchestrator, then automatically handles all setup and execution steps without human intervention [docs/integration-guide.md:3-10]().

The integration consists of three primary components:

1.  **Documentation-based discovery**: OpenClaw reads `RESEARCHCLAW_AGENTS.md` and `README.md` to understand the system architecture [docs/integration-guide.md:38-39]().
2.  **Automated Setup Workflow**: Automated git cloning, dependency installation via `pip install -e .`, and configuration bootstrapping [docs/integration-guide.md:44-51]().
3.  **Bridge Adapters**: A set of typed interfaces in `researchclaw/adapters.py` that allow the pipeline to call OpenClaw tools for web fetching, messaging, and task scheduling [researchclaw/adapters.py:22-45]().

**Sources:** [README.md:10-11](), [docs/integration-guide.md:1-52](), [researchclaw/adapters.py:1-45]()

---

## Integration Architecture

### High-Level Interaction Flow

```mermaid
graph TB
    User["User"]
    NaturalLanguage["Natural Language:<br/>'Research topic X'"]
    OpenClaw["OpenClaw AI Assistant"]
    
    subgraph "Discovery Phase"
        AgentsDef["RESEARCHCLAW_AGENTS.md<br/>(Local Agent Definition)"]
        README["README.md"]
        Skills[".claude/skills/"]
    end
    
    subgraph "Setup Phase"
        GitClone["git clone"]
        VenvCreate["python3 -m venv .venv"]
        PipInstall["pip install -e ."]
        ConfigGen["researchclaw setup / init"]
    end
    
    subgraph "Bridge Interface (researchclaw/adapters.py)"
        AdapterBundle["AdapterBundle"]
        WebFetch["WebFetchAdapter"]
        Message["MessageAdapter"]
        Browser["BrowserAdapter"]
    end
    
    subgraph "Execution Phase"
        Pipeline["23-Stage Pipeline"]
        ACP["ACP Protocol (Claude/Codex/Gemini)"]
    end
    
    User --> NaturalLanguage
    NaturalLanguage --> OpenClaw
    
    OpenClaw --> AgentsDef
    OpenClaw --> README
    OpenClaw --> Skills
    
    AgentsDef --> GitClone
    README --> GitClone
    
    GitClone --> VenvCreate
    VenvCreate --> PipInstall
    PipInstall --> ConfigGen
    
    ConfigGen --> AdapterBundle
    AdapterBundle --> WebFetch
    AdapterBundle --> Message
    AdapterBundle --> Browser
    
    AdapterBundle --> Pipeline
    Pipeline --> ACP
```

**Diagram: OpenClaw Integration Flow from Natural Language to Pipeline Execution**

This diagram illustrates how OpenClaw bootstraps the environment and how the `AdapterBundle` in `researchclaw/adapters.py` serves as the bridge between the pipeline logic and OpenClaw's external capabilities.

**Sources:** [docs/integration-guide.md:27-63](), [researchclaw/adapters.py:121-139](), [README.md:69-70]()

---

## Bridge Adapters and MCP Integration

AutoResearchClaw uses a modular adapter system defined in `researchclaw/adapters.py` to interact with OpenClaw. These adapters can be backed by local stubs or real Model Context Protocol (MCP) tool calls.

### Adapter Types

The system defines six core adapter protocols in the `openclaw_bridge` configuration section [config.researchclaw.example.yaml:29-35]():

| Protocol Class | Method | Purpose |
|----------------|--------|---------|
| `CronAdapter` | `schedule_resume` | Handles long-running task persistence [researchclaw/adapters.py:22-23]() |
| `MessageAdapter` | `notify` | Sends status updates to Discord/Telegram/Lark [researchclaw/adapters.py:26-27]() |
| `MemoryAdapter` | `append` | Persists research context across runs [researchclaw/adapters.py:30-31]() |
| `SessionsAdapter` | `spawn` | Manages parallel execution environments [researchclaw/adapters.py:34-35]() |
| `WebFetchAdapter` | `fetch` | Performs raw HTTP requests for literature [researchclaw/adapters.py:38-39]() |
| `BrowserAdapter` | `open` | Interacts with complex web pages [researchclaw/adapters.py:42-43]() |

### MCP Wiring

When MCP is enabled in the configuration, the `AdapterBundle` automatically wires specific adapters to MCP-backed implementations like `MCPMessageAdapter` and `MCPWebFetchAdapter` [researchclaw/adapters.py:131-139]().

```mermaid
classDiagram
    class AdapterBundle {
        +CronAdapter cron
        +MessageAdapter message
        +WebFetchAdapter web_fetch
        +from_config(config) AdapterBundle
    }
    class MCPMessageAdapter {
        +notify(channel, subject, body)
    }
    class MCPWebFetchAdapter {
        +fetch(url) FetchResponse
    }
    AdapterBundle o-- MCPMessageAdapter : wires if mcp.enabled
    AdapterBundle o-- MCPWebFetchAdapter : wires if mcp.enabled
```

**Diagram: Code Entity Mapping for Adapter Wiring**

**Sources:** [researchclaw/adapters.py:101-139](), [config.researchclaw.example.yaml:29-35]()

---

## Automated Setup Workflow

When OpenClaw receives a research request, it follows a deterministic setup sequence to prepare the `researchclaw` CLI environment [researchclaw/cli.py:1-20]():

1.  **Repository cloning**: `git clone https://github.com/aiming-lab/AutoResearchClaw.git` [docs/integration-guide.md:82]().
2.  **Virtual environment**: `python3 -m venv .venv && source .venv/bin/activate` [docs/integration-guide.md:86-87]().
3.  **Dependency installation**: `pip install -e .` [docs/integration-guide.md:91]().
4.  **Configuration generation**: `researchclaw setup` and `researchclaw init` [README.md:93]().
5.  **OpenCode Installation**: Automated check and installation of `opencode-ai` via `npm` if "Beast Mode" is required [researchclaw/cli.py:50-77]().
6.  **API key setup**: Prompt user or use environment variable (`OPENAI_API_KEY`) [docs/integration-guide.md:48]().
7.  **Pipeline execution**: `researchclaw run --topic "..." --auto-approve` [README.md:93]().

For details, see [Automated Setup Workflow](#9.2).

**Sources:** [README.md:83-97](), [docs/integration-guide.md:32-50](), [researchclaw/cli.py:50-128]()

---

## ACP (Agent Client Protocol) Integration

AutoResearchClaw can use any ACP-compatible coding agent as its LLM backend. This allows the pipeline to delegate complex tasks (like Stage 10 architecture planning or Stage 13 code repair) to external agents like Claude Code or OpenCode [README.md:74-75]().

### Supported ACP Agents
*   **Claude Code**: Optimized for general research orchestration [README.md:74]().
*   **OpenCode**: Used in "Beast Mode" for high-complexity code generation [README.md:79]().
*   **Codex/Gemini/Kimi CLI**: Supported via the universal ACP bridge [README.md:74]().

The `researchclaw run` command can detect these environments and adjust its execution strategy, such as enabling `opencode` for multi-file project generation [researchclaw/cli.py:91-128]().

**Sources:** [README.md:69-82](), [docs/integration-guide.md:184-186](), [researchclaw/cli.py:112-120]()

---

# Page: OpenClaw Bridge Adapters

# OpenClaw Bridge Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/adapters.py](researchclaw/adapters.py)

</details>



This page documents the **OpenClaw Bridge Adapter System**, a set of six optional integration adapters that activate when AutoResearchClaw is running within an OpenClaw environment or an MCP-compatible (Model Context Protocol) host. These adapters provide advanced capabilities such as scheduled execution, cross-session memory persistence, and live web search by consuming services provided by the host platform.

For information about the broader OpenClaw integration and automated setup workflow, see [Automated Setup Workflow](#9.2). For configuration details, see [Configuration System](#2.2).

---

## Overview and Purpose

The OpenClaw Bridge consists of six optional adapters that extend AutoResearchClaw's capabilities when running inside an OpenClaw-compatible environment. Each adapter is controlled by a boolean flag in the `OpenClawBridgeConfig` configuration section. When a flag is enabled and the corresponding service is available, the adapter consumes that service; otherwise, a recording stub captures all calls for debugging without side effects.

**Key Characteristics:**

- **Optional**: All adapters default to `false` and can be independently enabled.
- **Service-Based**: Adapters activate only when the host provides the corresponding service.
- **Graceful Degradation**: When services are unavailable, recording stubs prevent failures [researchclaw/adapters.py:46-98]().
- **Protocol-Driven**: Each adapter implements a specific `Protocol` interface [researchclaw/adapters.py:22-44]().
- **MCP Integration**: Specific adapters (Message, WebFetch) can be backed by MCP tool calls [researchclaw/adapters.py:101-119]().

Sources: `researchclaw/adapters.py:22-140`()

---

## Configuration Structure

The bridge configuration is mapped to the `OpenClawBridgeConfig` dataclass.

### Adapter Mapping Table

| Flag | Interface | Implementation Class | Primary Use Case |
|------|-----------|----------------------|------------------|
| `use_cron` | `CronAdapter` [researchclaw/adapters.py:22]() | `RecordingCronAdapter` [researchclaw/adapters.py:47]() | Scheduled pipeline resumption |
| `use_message` | `MessageAdapter` [researchclaw/adapters.py:26]() | `MCPMessageAdapter` [researchclaw/adapters.py:101]() | Progress notifications to chat platforms |
| `use_memory` | `MemoryAdapter` [researchclaw/adapters.py:30]() | `RecordingMemoryAdapter` [researchclaw/adapters.py:65]() | Cross-session knowledge persistence |
| `use_sessions_spawn` | `SessionsAdapter` [researchclaw/adapters.py:34]() | `RecordingSessionsAdapter` [researchclaw/adapters.py:74]() | Parallel sub-session execution |
| `use_web_fetch` | `WebFetchAdapter` [researchclaw/adapters.py:38]() | `MCPWebFetchAdapter` [researchclaw/adapters.py:111]() | Live web search during literature review |
| `use_browser` | `BrowserAdapter` [researchclaw/adapters.py:42]() | `RecordingBrowserAdapter` [researchclaw/adapters.py:92]() | Browser-based paper collection |

Sources: `researchclaw/adapters.py:22-128`()

---

## Adapter Architecture

### System Overview

The following diagram illustrates how the `AdapterBundle` in the code bridges internal pipeline logic with external host capabilities.

```mermaid
graph TB
    subgraph "Code Entity Space: AutoResearchClaw"
        Pipeline["Stage Execution System"]
        Bundle["AdapterBundle"]
        RCConfig["RCConfig"]
    end
    
    subgraph "Code Entity Space: Adapters"
        Cron["CronAdapter"]
        Msg["MessageAdapter"]
        Mem["MemoryAdapter"]
        Sess["SessionsAdapter"]
        Fetch["WebFetchAdapter"]
        Brows["BrowserAdapter"]
    end
    
    subgraph "External Host Services"
        MCP["MCP Server Toolset"]
        OpenClaw["OpenClaw Bridge Services"]
        Stubs["Recording Stubs"]
    end
    
    RCConfig -->|"from_config()"| Bundle
    Bundle --> Cron
    Bundle --> Msg
    Bundle --> Mem
    Bundle --> Sess
    Bundle --> Fetch
    Bundle --> Brows
    
    Msg -.->|"if MCP enabled"| MCP
    Fetch -.->|"if MCP enabled"| MCP
    
    Cron -.->|"if OpenClaw"| OpenClaw
    Mem -.->|"if OpenClaw"| OpenClaw
    
    Sess -.->|"fallback"| Stubs
    Brows -.->|"fallback"| Stubs
    
    Pipeline -->|"consumes"| Bundle
```

**Adapter Architecture: `AdapterBundle.from_config()` wires specific implementations based on `RCConfig` settings, defaulting to recording stubs for safety.**

Sources: `researchclaw/adapters.py:121-140`()

---

## The Six Adapters

### 1. CronAdapter
**Purpose**: Schedule pipeline resumption at future times, enabling periodic research runs or delayed execution continuation.
- **Method**: `schedule_resume(run_id, stage_id, reason)` [researchclaw/adapters.py:23]().
- **Default**: `RecordingCronAdapter` logs calls to a local list [researchclaw/adapters.py:47-53]().

### 2. MessageAdapter
**Purpose**: Send progress notifications to external chat platforms.
- **Method**: `notify(channel, subject, body)` [researchclaw/adapters.py:27]().
- **MCP Variant**: `MCPMessageAdapter` routes notifications through an MCP server URI [researchclaw/adapters.py:101-108]().

### 3. MemoryAdapter
**Purpose**: Persist knowledge across pipeline sessions.
- **Method**: `append(namespace, content)` [researchclaw/adapters.py:31]().
- **Implementation**: `RecordingMemoryAdapter` stores entries in an internal list for verification [researchclaw/adapters.py:65-71]().

### 4. SessionsAdapter
**Purpose**: Spawn parallel sub-sessions for concurrent execution of independent pipeline tasks.
- **Method**: `spawn(name, command)` [researchclaw/adapters.py:35]().
- **Implementation**: `RecordingSessionsAdapter` tracks command tuples for audit [researchclaw/adapters.py:74-80]().

### 5. WebFetchAdapter & 6. BrowserAdapter
**Purpose**: Fetch live web content or interact with web pages using a headless browser to supplement static API results.
- **Fetch Method**: `fetch(url)` returns a `FetchResponse` [researchclaw/adapters.py:39]().
- **Browser Method**: `open(url)` returns a `BrowserPage` [researchclaw/adapters.py:43]().
- **Data Structures**: `FetchResponse` [researchclaw/adapters.py:9-13]() and `BrowserPage` [researchclaw/adapters.py:16-20]() provide typed containers for web data.

---

## Data Flow: Web Layer Integration

The following diagram bridges the Natural Language request for a web resource to the internal code entities and their corresponding adapters.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Find the latest papers on GNNs'"]
    end

    subgraph "Code Entity Space: researchclaw.adapters"
        WF_Adapter["WebFetchAdapter"]
        B_Adapter["BrowserAdapter"]
        Bundle["AdapterBundle"]
    end

    subgraph "Data Structures"
        Resp["FetchResponse"]
        Page["BrowserPage"]
    end

    UserReq --> Bundle
    Bundle --> WF_Adapter
    Bundle --> B_Adapter
    
    WF_Adapter -->|"fetch(url)"| Resp
    B_Adapter -->|"open(url)"| Page
```

**Web Integration Flow: High-level search requests are dispatched through Bridge Adapters to return structured responses.**

Sources: `researchclaw/adapters.py:9-44`(), `researchclaw/adapters.py:121-128`()

---

## Service Detection and Fallback

The `AdapterBundle` follows a consistent initialization pattern:

1. **Config Check**: `AdapterBundle.from_config(config)` inspects the `mcp` settings [researchclaw/adapters.py:131-134]().
2. **MCP Wiring**: If `mcp.server_enabled` is `True`, `MCPMessageAdapter` and `MCPWebFetchAdapter` are instantiated using the configured `server_port` [researchclaw/adapters.py:135-138]().
3. **Default Fallback**: If no specialized host service is detected, `Recording` stubs are used to ensure the pipeline does not crash [researchclaw/adapters.py:122-127]().

This architecture allows AutoResearchClaw to remain "host-agnostic" while gaining "superpowers" when running inside advanced AI agent environments.

Sources: `researchclaw/adapters.py:121-140`()

---

# Page: Automated Setup Workflow

# Automated Setup Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)

</details>



## Purpose and Scope

This page documents how OpenClaw automatically sets up and executes AutoResearchClaw when a user provides a natural language research request. The automated setup workflow handles repository cloning, dependency installation, configuration generation, and pipeline execution without manual intervention.

For information about manual installation and configuration, see [2.1 Installation]() and [2.2 Configuration System](). For details on the OpenClaw bridge adapters, see [9.1 OpenClaw Bridge Adapters]().

---

## Overview

When a user provides AutoResearchClaw's GitHub repository URL to OpenClaw and says "Research [topic]", the system triggers an autonomous bootstrap sequence. OpenClaw acts as the orchestrator, reading the project's agent-specific documentation to understand how to build and run the environment [README.md:10-11]().

The automated workflow performs the following high-level actions:
1. **Discovery**: Reads the repository structure and documentation to understand the system architecture [README.md:103-106]().
2. **Environment Setup**: Clones the repository and installs dependencies via `pip install -e .` [README.md:93]().
3. **Configuration**: Generates `config.yaml` using the `researchclaw init` command [researchclaw/cli.py:143-145]().
4. **Execution**: Invokes the `researchclaw run` command with the `--auto-approve` flag for zero-touch operation [README.md:93](), [researchclaw/cli.py:165]().

**Sources:** [README.md:10-11](), [README.md:91-97](), [researchclaw/cli.py:141-146]()

---

## Step-by-Step Automated Setup Process

### Diagram: Automated Setup Flow

```mermaid
graph TB
    User["User: 'Research X'"]
    ShareURL["Share GitHub URL<br/>with OpenClaw"]
    
    ReadDocs["OpenClaw reads<br/>'README.md'"]
    
    Clone["'git clone'<br/>AutoResearchClaw"]
    
    Install["'pip install -e .'"]
    
    Setup["'researchclaw setup'<br/>(Installs OpenCode)"]
    
    Init["'researchclaw init'<br/>(Generates config.yaml)"]
    
    UpdateConfig["Update 'config.yaml':<br/>- 'llm.api_key'<br/>- 'research.topic'"]
    
    Validate["'researchclaw validate'<br/>--config 'config.yaml'"]
    
    Execute["'researchclaw run'<br/>--topic 'X'<br/>--auto-approve"]
    
    Monitor["Pipeline execution<br/>23 stages"]
    
    Deliverables["Return artifacts<br/>'paper.tex', 'code/', etc."]
    
    User --> ShareURL
    ShareURL --> ReadDocs
    ReadDocs --> Clone
    Clone --> Install
    Install --> Setup
    Setup --> Init
    Init --> UpdateConfig
    UpdateConfig --> Validate
    Validate --> Execute
    Execute --> Monitor
    Monitor --> Deliverables
```

**Sources:** [README.md:91-97](), [researchclaw/cli.py:50-77](), [researchclaw/cli.py:156-172](), [tests/test_rc_cli.py:94-103]()

---

## Automated Tooling Installation

A critical part of the automated workflow is the installation of "Beast Mode" components, specifically **OpenCode**. This is handled by the `researchclaw setup` command, which automates the detection and installation of global node dependencies required for complex experiment generation.

### Key Installation Functions
* `_is_opencode_installed()`: Checks if the `opencode` CLI is available on the system PATH [researchclaw/cli.py:30-42]().
* `_install_opencode()`: Uses `npm` to globally install `opencode-ai@latest` [researchclaw/cli.py:50-76]().
* `_prompt_opencode_install()`: An interactive helper that explains the benefits of Beast Mode and requests permission to install if not in a headless environment [researchclaw/cli.py:79-127]().

**Sources:** [researchclaw/cli.py:30-127](), [config.researchclaw.example.yaml:110-113]()

---

### Diagram: Documentation Reading and Context Loading

This diagram shows how the system bridges natural language requests to the execution of code entities via documentation parsing.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Research GNNs in drug discovery'"]
        AgentPrompt["'You are a research orchestrator...'"]
    end

    subgraph "Documentation Bridge"
        README["'README.md'"]
        ConfigEx["'config.researchclaw.example.yaml'"]
    end

    subgraph "Code Entity Space"
        CLI["'researchclaw' CLI<br/>(researchclaw.cli.cmd_run)"]
        Config["'RCConfig' class<br/>(researchclaw.config.RCConfig)"]
        Runner["'execute_pipeline' function"]
    end

    UserReq --> README
    README --> AgentPrompt
    ConfigEx --> AgentPrompt
    AgentPrompt --> CLI
    CLI --> Config
    CLI --> Runner
```

**Sources:** [README.md:103-113](), [researchclaw/cli.py:156-173](), [tests/test_rc_cli.py:114-133]()

---

## Configuration Generation Process

### Template to Working Configuration

OpenClaw automates the transition from a template to a functional system by modifying the `config.yaml`.

1. **Initialization**: The assistant executes `researchclaw init` which resolves the configuration search order [researchclaw/cli.py:139-146]().
2. **LLM Configuration**: It identifies the required LLM settings, such as `base_url`, `api_key_env`, and `primary_model` [config.researchclaw.example.yaml:37-43]().
3. **Research Scoping**: The user's natural language topic is injected into `research.topic` via CLI arguments [researchclaw/cli.py:161]().
4. **Execution Mode**: The assistant selects the execution mode (e.g., `sandbox`, `docker`, or `ssh_remote`) based on available hardware [config.researchclaw.example.yaml:68-73]().

### Minimum Required Configuration
A typical auto-generated `config.yaml` includes:
* `llm.primary_model`: Defaults to `gpt-4o` [config.researchclaw.example.yaml:43]().
* `experiment.mode`: Defaults to `sandbox` [config.researchclaw.example.yaml:73]().
* `project.mode`: Often set to `full-auto` for autonomous runs [config.researchclaw.example.yaml:3]().

**Sources:** [config.researchclaw.example.yaml:1-73](), [researchclaw/cli.py:156-177]()

---

## Integration with Pipeline Execution

### The Setup-to-Run Bridge

Once the environment is prepared, the assistant bridges the setup phase to the execution phase by invoking the CLI. This transition moves from shell commands to the internal Python logic of the pipeline runner.

```mermaid
graph TB
    subgraph "Setup Phase (Shell)"
        S1["'pip install -e .'"]
        S2["'researchclaw setup'"]
        S3["'researchclaw init'"]
    end

    subgraph "Bridge (CLI)"
        B1["'researchclaw run --auto-approve'"]
    end

    subgraph "Execution Phase (Python)"
        E1["'RCConfig.load()'"]
        E2["'cmd_run()' logic"]
        E3["'execute_pipeline()'"]
    end

    S1 --> S2
    S2 --> S3
    S3 --> B1
    B1 --> E1
    E1 --> E2
    E2 --> E3
```

**Sources:** [README.md:93](), [researchclaw/cli.py:156-204](), [tests/test_rc_cli.py:114-133]()

### Automated Approval and HITL Bypass
The use of the `--auto-approve` flag is central to the automated workflow. It allows the pipeline to bypass the human-in-the-loop gates defined in the security configuration (typically Stages 5, 9, and 20), enabling a fully autonomous "one-command" experience [researchclaw/cli.py:165](), [config.researchclaw.example.yaml:64]().

---

## Summary of Deliverables

Upon completion of the automated workflow, the system consolidates all outputs. These include:
* `paper_draft.md`: The complete academic paper in Markdown [README.md:109]().
* `paper.tex`: The final LaTeX source for conference templates [README.md:110]().
* `experiment_results/`: Raw data and plots from the sandbox execution [README.md:112]().
* `research_graph.json`: A knowledge graph of the explored literature [README.md:113]().

**Sources:** [README.md:108-113](), [researchclaw/cli.py:162]()

---

# Page: Output Artifacts and Deliverables

# Output Artifacts and Deliverables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RESEARCHCLAW_AGENTS.md](RESEARCHCLAW_AGENTS.md)
- [RESEARCHCLAW_CLAUDE.md](RESEARCHCLAW_CLAUDE.md)
- [researchclaw/evolution.py](researchclaw/evolution.py)
- [researchclaw/experiment/visualize.py](researchclaw/experiment/visualize.py)
- [researchclaw/literature/novelty.py](researchclaw/literature/novelty.py)
- [researchclaw/pipeline/contracts.py](researchclaw/pipeline/contracts.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/templates/compiler.py](researchclaw/templates/compiler.py)
- [researchclaw/templates/conference.py](researchclaw/templates/conference.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This page documents all files and directories produced by the AutoResearchClaw pipeline, their structure, formats, and organization. Each pipeline run creates a timestamped artifact directory containing stage-by-stage outputs and a final `deliverables/` package ready for publication.

---

## Run Directory Structure

Each pipeline execution creates a unique run directory under `artifacts/` (or `output/` as defined in `.gitignore`) with the naming pattern `rc-YYYYMMDD-HHMMSS-<hash>/`. The `researchclaw.pipeline.runner` handles the creation and management of these directories, ensuring metadata persistence across the 23 stages. [researchclaw/pipeline/runner.py:12-26](), [.gitignore:17-20]()

### Top-Level Directory Layout

| File/Directory | Purpose | Format |
| :--- | :--- | :--- |
| `config.yaml` | Resolved configuration for this specific run. | YAML |
| `pipeline_summary.json` | Execution summary with timings, status, and content metrics. | JSON |
| `checkpoint.json` | Atomic resumption data to prevent corruption. | JSON |
| `heartbeat.json` | Process ID and timestamp for sentinel watchdog monitoring. | JSON |
| `stage-1/` to `stage-23/` | Individual directories for each of the 23 pipeline stages. | Directory |
| `deliverables/` | Final publication package containing compiled LaTeX and verified BibTeX. | Directory |

The `pipeline_summary.json` is generated by `_build_pipeline_summary` and includes `content_metrics` such as `template_ratio` and `citation_verify_score`. [researchclaw/pipeline/runner.py:41-68](), [researchclaw/pipeline/runner.py:154-203]()

**Sources:** [researchclaw/pipeline/runner.py:41-124](), [researchclaw/pipeline/runner.py:154-203](), [.gitignore:17-37]()

---

## Stage Artifact Flow and Contracts

The pipeline follows a strict sequence defined in `STAGE_SEQUENCE`. Each stage must satisfy a `StageContract` before the runner proceeds. These contracts define the required `input_files` and the mandatory `output_files`. [researchclaw/pipeline/runner.py:19-26](), [researchclaw/pipeline/contracts.py:18-29]()

### Artifact Flow Diagram

```mermaid
graph TD
    subgraph "Phase A-B: Discovery"
        S1["stage-1/ (TOPIC_INIT)"] -- "goal.md" --> S2["stage-2/ (PROBLEM_DECOMPOSE)"]
        S2 -- "problem_tree.md" --> S3["stage-3/ (SEARCH_STRATEGY)"]
        S3 -- "search_plan.yaml" --> S4["stage-4/ (LITERATURE_COLLECT)"]
    end
    
    subgraph "Phase C-D: Design"
        S6["stage-6/ (KNOWLEDGE_EXTRACT)"] -- "cards/" --> S7["stage-7/ (SYNTHESIS)"]
        S8["stage-8/ (HYPOTHESIS_GEN)"] -- "hypotheses.md" --> S9["stage-9/ (EXPERIMENT_DESIGN)"]
        S9 -- "exp_plan.yaml" --> S10["stage-10/ (CODE_GENERATION)"]
    end
    
    subgraph "Phase E: Execution"
        S10 -- "experiment/" --> S12["stage-12/ (EXPERIMENT_RUN)"]
        S12 -- "runs/" --> S13["stage-13/ (ITERATIVE_REFINE)"]
        S13 -- "experiment_final/" --> S14["stage-14/ (RESULT_ANALYSIS)"]
    end
    
    subgraph "Phase G-H: Finalization"
        S17["stage-17/ (PAPER_DRAFT)"] -- "paper_draft.md" --> S18["stage-18/ (PEER_REVIEW)"]
        S19["stage-19/ (PAPER_REVISION)"] -- "paper_revised.md" --> S22["stage-22/ (EXPORT_PUBLISH)"]
        S23["stage-23/ (CITATION_VERIFY)"] -- "verification_report.json" --> DELIV["deliverables/"]
    end

    S22 -- "paper.pdf / paper.tex" --> DELIV

    style S9 stroke-width:2px
    style S13 stroke-width:2px
    style S22 stroke-width:2px
```

**Sources:** [researchclaw/pipeline/runner.py:19-26](), [researchclaw/pipeline/contracts.py:29-195]()

---

## The Deliverables Package

The `deliverables/` directory consolidates outputs from the finalization phase, including compiled LaTeX, figures, and verification reports.

### LaTeX Generation and Compilation

The system uses `ConferenceTemplate` to define the LaTeX preamble and document structure for venues like NeurIPS, ICLR, and ICML. [researchclaw/templates/conference.py:20-35]().

1.  **Rendering**: `render_preamble` and `render_footer` generate the document shell, handling venue-specific author blocks and bibliography styles. [researchclaw/templates/conference.py:37-124]()
2.  **Compilation**: The `compile_latex` utility attempts to produce a PDF using `pdflatex`. It includes a 3-pass compilation loop (pdflatex -> bibtex -> pdflatex x2) to resolve citations. [researchclaw/templates/compiler.py:54-124]()
3.  **Auto-Repair**: If compilation fails, `fix_common_latex_errors` applies automated fixes for escaped braces in tables, Cyrillic-to-Latin transliteration for authors, and problematic Unicode characters. [researchclaw/templates/compiler.py:164-190]()

### Scientific Visualization

Stage 22 (`EXPORT_PUBLISH`) utilizes `researchclaw.experiment.visualize` to generate publication-quality charts using the Paul Tol colorblind-safe palette. [researchclaw/experiment/visualize.py:37-53]()

| Deliverable Artifact | Description | Implementation |
| :--- | :--- | :--- |
| `condition_comparison.png` | Bar chart with 95% CI error bars. | `plot_condition_comparison` |
| `metric_heatmap.png` | Normalized performance matrix. | `plot_metric_heatmap` |
| `metric_trajectory.png` | Line chart of metrics over time/epochs. | `plot_metric_trajectory` |
| `ablation_delta.png` | Horizontal bars showing delta from baseline. | `plot_ablation_delta` |

**Sources:** [researchclaw/templates/conference.py:20-161](), [researchclaw/templates/compiler.py:54-190](), [researchclaw/experiment/visualize.py:121-211]()

---

## Verification and Quality Deliverables

### Citation Verification (verification_report.json)

Stage 23 produces a `verification_report.json`. The runner extracts metrics from this report to include in the final `pipeline_summary.json` via the `_collect_content_metrics` helper, calculating a `citation_verify_score`. [researchclaw/pipeline/runner.py:183-201]()

### Self-Evolution and Lessons

The pipeline records lessons from failures and pivots into the `EvolutionStore`. These are persisted as `LessonEntry` objects in a JSONL-backed store, allowing future runs to avoid past mistakes. [researchclaw/evolution.py:1-25](), [researchclaw/evolution.py:88-114]()

| Entity | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `LessonEntry` | Data structure for a single failure/pivot lesson. | `LessonEntry` |
| `extract_lessons` | Logic to parse `StageResult` for errors. | `extract_lessons` |
| `EvolutionStore` | Persistence layer for cross-run learning. | `EvolutionStore` |

**Sources:** [researchclaw/pipeline/runner.py:154-203](), [researchclaw/evolution.py:1-114]()

---

## Resumption and Integrity Artifacts

The pipeline uses atomic writes for its metadata to ensure that a crash doesn't leave the artifact directory in an unusable state.

1.  **Checkpointing**: `_write_checkpoint` uses `tempfile.mkstemp` and `Path.replace` for atomic updates, embedding HITL (Human-in-the-Loop) session data if available. [researchclaw/pipeline/runner.py:78-107]()
2.  **Heartbeat**: A `heartbeat.json` is maintained by `_write_heartbeat` to allow external watchdogs to monitor the process PID and last active stage. [researchclaw/pipeline/runner.py:110-124]()
3.  **Resumption Logic**: `read_checkpoint` and `resume_from_checkpoint` are used to resolve the next valid `Stage` to execute based on the `last_completed_stage` stored in `checkpoint.json`. [researchclaw/pipeline/runner.py:126-151]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        E1["executor.py: StageResult"]
        R1["runner.py: _write_checkpoint"]
        C1["compiler.py: compile_latex"]
        V1["visualize.py: plot_condition_comparison"]
        L1["evolution.py: LessonEntry"]
    end

    subgraph "Natural Language Space"
        A1["Stage Deliverable"]
        A2["Run Checkpoint"]
        A3["Final PDF Paper"]
        A4["Scientific Charts"]
        A5["Evolution Lessons"]
    end

    E1 -- "produces" --> A1
    R1 -- "persists" --> A2
    C1 -- "compiles" --> A3
    V1 -- "renders" --> A4
    L1 -- "archives" --> A5
```

**Sources:** [researchclaw/pipeline/runner.py:78-151](), [researchclaw/templates/compiler.py:54-82](), [researchclaw/experiment/visualize.py:121-131](), [researchclaw/evolution.py:88-102]()

---

## Related Pages

- For details on the LaTeX conversion logic, see **8.2. Markdown-to-LaTeX Conversion**.
- For the 4-layer verification process, see **8.3. Citation Verification System**.
- For resuming runs using `checkpoint.json`, see **16.1. Resuming Interrupted Runs**.
- For the individual stage implementations, see **3. The 23-Stage Pipeline**.

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTER_GUIDE.md](docs/TESTER_GUIDE.md)
- [docs/TESTER_GUIDE_CN.md](docs/TESTER_GUIDE_CN.md)
- [docs/TESTER_GUIDE_JA.md](docs/TESTER_GUIDE_JA.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_rc_checkpoint.py](tests/test_rc_checkpoint.py)

</details>



This page provides comprehensive guidance for testers evaluating the AutoResearchClaw pipeline. It covers environment setup, execution procedures, output evaluation criteria, and systematic quality assessment. For detailed instructions on submitting structured feedback reports, see [Feedback Reporting](#11.1). For benchmarking against standardized scientific topics, see [ARC-Bench Evaluation Framework](#11.2).

## Purpose and Scope

Testing AutoResearchClaw requires domain expertise to assess whether the automatically generated research outputs meet academic standards. Testers evaluate:

- **Scientific correctness**: Technical soundness of experiments, methods, and results.
- **Code quality**: Executability, use of real datasets, and implementation fidelity.
- **Writing quality**: Adherence to conference publication standards.
- **Pipeline robustness**: Success rate across the 23 stages for diverse topics.

Sources: [docs/TESTER_GUIDE.md:21-28]()

---

## Testing Prerequisites

### Hardware and Software Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| OS | macOS / Linux / WSL2 | Linux (Ubuntu 22.04+) |
| Python | 3.11+ | 3.11 or 3.12 |
| Disk | 500 MB | 2 GB+ |
| RAM | 8 GB | 16 GB+ |
| GPU | Not required (sandbox) | NVIDIA GPU + CUDA 12.x (docker) |
| LLM API | **Required** | OpenAI or Anthropic |

### LLM Model Selection

Pipeline quality is highly sensitive to the model used. [docs/TESTER_GUIDE.md:59-67]() strongly recommends top-tier models to avoid weak output in code generation and reasoning.

| Provider | Recommended Model | Fallback Models |
|----------|------------------|-----------------|
| **OpenAI** | **GPT-5.4** (best) | GPT-5.1, GPT-4.1 |
| **Anthropic** | **Claude Opus 4.6** (best) | Claude Sonnet 4.6 |

Sources: [docs/TESTER_GUIDE.md:43-67]()

---

## Installation and Configuration

### Manual Installation

```bash
git clone https://github.com/aiming-lab/AutoResearchClaw.git
cd AutoResearchClaw
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Configuration Setup

Testers must configure `config.arc.yaml` [docs/TESTER_GUIDE.md:137-179](). Key fields include:

- `project.mode`: Set to `"full-auto"` for autonomous runs.
- `research.topic`: A 1-2 sentence description of the idea.
- `llm.primary_model`: Specify the strongest available model (e.g., `gpt-5.4`).
- `experiment.mode`: Choose `sandbox` (local) or `docker` (isolated/GPU).

Sources: [docs/TESTER_GUIDE.md:112-179]()

---

## Running Test Pipelines

### Execution Commands

To run a test with automatic gate approval:
```bash
researchclaw run --config config.arc.yaml --auto-approve
```

To override the topic via CLI:
```bash
researchclaw run --config config.arc.yaml --topic "Your Topic Here" --auto-approve
```

### Checkpoint and Recovery
If a run is interrupted, use the `--resume` flag to continue from the last successful stage [docs/TESTER_GUIDE.md:244](). The system uses `read_checkpoint` and `resume_from_checkpoint` to determine the starting point [tests/test_rc_checkpoint.py:15-16]().

Sources: [docs/TESTER_GUIDE.md:198-246](), [tests/test_rc_checkpoint.py:15-16]()

---

## Testing Workflow

### High-Level Testing Process
The following diagram maps the logical testing steps to the CLI and artifact structure.

```mermaid
graph TB
    Setup["Setup: Clone & Install<br/>researchclaw CLI"]
    Config["Configure RCConfig<br/>Topic & LLM Settings"]
    Execute["Execute Pipeline<br/>researchclaw run --auto-approve"]
    Monitor["Monitor 23 Stages<br/>(30 min - 4 hours)"]
    Inspect["Inspect Deliverables<br/>artifacts/rc-*/deliverables/"]
    Assess["Quality Assessment<br/>Scientific & Technical Review"]
    Feedback["Submit Feedback<br/>(See Page 11.1)"]

    Setup --> Config
    Config --> Execute
    Execute --> Monitor
    Monitor --> Inspect
    Inspect --> Assess
    Assess --> Feedback
```

Sources: [docs/TESTER_GUIDE.md:198-246](), [docs/TESTER_GUIDE.md:306-310]()

---

## Output Inspection and Evaluation

### Deliverables Manifest
Final outputs are stored in the `deliverables/` subdirectory of the artifact folder [docs/TESTER_GUIDE_CN.md:251-264]().

| File | Content |
|------|---------|
| `paper_final.md` | Final Markdown paper (5k-6.5k words). |
| `paper.tex` | LaTeX source for conference submission. |
| `references.bib` | Verified BibTeX citations. |
| `code/main.py` | Auto-generated experiment code. |
| `charts/` | Visualization PNGs. |
| `manifest.json` | Metadata and file list. |

### Evaluation Criteria
Testers should verify the following [docs/TESTER_GUIDE_CN.md:266-291]():
1. **Consistency**: Does the paper describe the same method implemented in `code/main.py`?
2. **Data Integrity**: Does the code use real datasets or just `numpy.random`?
3. **Scientific Validity**: Are the results meaningful (not `NaN` or all zeros)?
4. **Citation Accuracy**: Are the papers in `references.bib` real and relevant?

Sources: [docs/TESTER_GUIDE_CN.md:251-291]()

---

## Automated Quality Assessment (Stage 20)

Stage 20 (`Stage.QUALITY_GATE`) generates an automated review [docs/TESTER_GUIDE_CN.md:294-302](). Testers should compare their manual review with the findings in `stage-20/quality_report.json`:

- `score_1_to_10`: Overall quality score.
- `verdict`: Recommendation (Accept/Reject).
- `strengths`/`weaknesses`: Specific technical points.

Sources: [docs/TESTER_GUIDE_CN.md:294-302](), [tests/test_rc_checkpoint.py:18-23]()

---

## Bug Categorization and Analysis

Testers are encouraged to categorize issues found during runs.

### Standard Bug Categories
- **🔴 CRITICAL**: Pipeline crashes, hallucinated hardware/results, or unrunnable code.
- **🟠 HIGH**: Contradictions between paper sections, missing numeric stability like `NaN/Inf`.
- **🟡 MEDIUM**: Formatting issues, missing citations, or UX friction.

### Bug Analysis Workflow
Analysts use the following logic to bridge reported issues with the internal codebase.

```mermaid
graph TD
    Issue["Detected Issue<br/>(Bug/Requirement/UX)"]
    Verify["Verify in Code<br/>researchclaw/pipeline/runner.py"]
    CheckVersion["Check Version<br/>(Is it already fixed in main?)"]
    RootCause["Identify Root Cause<br/>(e.g., stage sequence error)"]
    Report["Document in Feedback<br/>(See Page 11.1)"]

    Issue --> Verify
    Verify --> CheckVersion
    CheckVersion --> RootCause
    RootCause --> Report
```

**Note**: Testers often use older versions. Analysts must verify if a reported bug still exists in the current `main` branch by checking the `git log` [docs/TESTER_GUIDE.md:85-87]().

Sources: [docs/TESTER_GUIDE.md:85-87](), [researchclaw/pipeline/runner.py:11-17]()

---

## Testing Utilities

### Unit Tests
The codebase includes a suite of unit tests that testers can run to verify environment integrity:
- `tests/test_rc_checkpoint.py`: Validates the checkpointing system including `_write_checkpoint` and `_collect_content_metrics` [tests/test_rc_checkpoint.py:27-155]().
- `tests/conftest.py`: Contains shared pytest fixtures [tests/conftest.py:1-2]().

### Content Metrics
The pipeline automatically collects metrics to detect degradation, such as the `template_ratio` (to check for LLM boilerplate) and `citation_verify_score` [tests/test_rc_checkpoint.py:83-155]().

Sources: [tests/test_rc_checkpoint.py:27-155](), [tests/conftest.py:1-2]()

---

# Page: Feedback Reporting

# Feedback Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTER_GUIDE.md](docs/TESTER_GUIDE.md)
- [docs/TESTER_GUIDE_CN.md](docs/TESTER_GUIDE_CN.md)
- [docs/TESTER_GUIDE_JA.md](docs/TESTER_GUIDE_JA.md)
- [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md](researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md)

</details>



This page documents the structured feedback submission process for AutoResearchClaw testers. It covers the feedback template structure, required deliverables, quality assessment dimensions, bug categorization taxonomy, and submission channels.

For information about running the pipeline and inspecting outputs, see **11. Testing and Quality Assurance**. For details about the pipeline's quality control mechanisms, see **3.7. Phase H: Finalization** and **8.3. Citation Verification System**.

---

## Overview

AutoResearchClaw relies on structured community feedback to improve its 23-stage research pipeline. The feedback system uses a standardized template that captures four dimensions of assessment: quality evaluation, improvement suggestions, pipeline design analysis, and bug reports. All feedback must be submitted with complete pipeline outputs to enable reproducibility and issue diagnosis.

**Sources:** [docs/TESTER_GUIDE.md:21-27](), [docs/TESTER_GUIDE.md:307-314]()

---

## Required Deliverables

Testers must submit four items to ensure feedback can be properly evaluated and acted upon:

| Item | File Name Format | Purpose | Notes |
|------|------------------|---------|-------|
| **F1: Feedback Report** | `feedback_<name>.md` | Structured assessment using template | Markdown format, follows template sections |
| **F2: Output Directory** | `artifacts/rc-XXXXXX.zip` | Complete pipeline outputs | Full directory including all stage artifacts |
| **F3: Config File** | `config.yaml` | Reproduction configuration | **API keys must be removed** |
| **F4: Terminal Log** | `terminal_log.txt` | Runtime output capture | Optional but recommended for debugging |

### Feedback Submission Data Flow

Title: "Feedback Submission Data Flow"
```mermaid
graph TB
    Run["Pipeline Execution Completes"]
    Inspect["Inspect Deliverables"]
    Template["Copy Feedback Template"]
    
    subgraph "Fill Template Sections"
        Basic["Basic Information (version, model, runtime)"]
        Quality["Quality Assessment (scores, comparisons)"]
        Improve["Improvement Suggestions (top issues, code/writing)"]
        Pipeline["Pipeline Design (stage flow, LLM usage)"]
        Bugs["Bug Reports (4 categories)"]
    end
    
    subgraph "Prepare Deliverables"
        Zip["Zip artifacts/ directory"]
        CleanConfig["Remove API keys from config.yaml"]
        CopyLog["Save terminal output"]
    end
    
    subgraph "Submit via Channel"
        GitHub["GitHub Issue (label: feedback)"]
        PR["Pull Request (community-feedback/ dir)"]
        Email["Email to maintainers"]
    end
    
    Run --> Inspect
    Inspect --> Template
    
    Template --> Basic
    Basic --> Quality
    Quality --> Improve
    Improve --> Pipeline
    Pipeline --> Bugs
    
    Inspect --> Zip
    Inspect --> CleanConfig
    Inspect --> CopyLog
    
    Bugs --> GitHub
    Bugs --> PR
    Bugs --> Email
    
    Zip --> GitHub
    Zip --> PR
    Zip --> Email
    
    CleanConfig --> GitHub
    CleanConfig --> PR
    CleanConfig --> Email
```

**Sources:** [docs/TESTER_GUIDE.md:307-314]()

---

## The Four Dimensions of Feedback

The feedback template is structured around four complementary assessment dimensions that capture different aspects of pipeline performance.

### Dimension (a): Quality Assessment

Domain experts evaluate the paper output using a 1-10 scoring scale across multiple dimensions:

**Overall Scoring:**
- Publication tier assessment (top venue / mid-tier / workshop / unpublishable)
- Rationale for score assignment
- Comparison with human-written papers in the field

**Section-by-Section Evaluation:**

| Section | Assessment Criteria |
|---------|-------------------|
| Title | Relevance, clarity, specificity |
| Abstract | Problem statement, method summary, result clarity |
| Introduction | Motivation, context, contribution statement |
| Related Work | Citation completeness, key paper coverage |
| Method | Technical correctness, clarity, reproducibility |
| Experiment Design | Dataset selection, baseline choices, metric appropriateness |
| Results & Analysis | Result validity (not NaN/zeros), statistical significance |
| Conclusion | Consistency with findings, future work |
| References | Citation existence, relevance verification |
| Charts/Figures | Readability, axis labels, data-claim consistency |
| Code Quality | Executability, real dataset usage, method implementation |

**Sources:** [docs/TESTER_GUIDE.md:318-326](), [docs/TESTER_GUIDE.md:263-287]()

### Dimension (b): Improvement Suggestions

Testers identify weaknesses and propose specific actionable improvements:

**Top Issues (Priority-Ranked):**
- 3-5 most critical problems in priority order
- Stage-specific weaknesses (literature search / experiment design / code generation / paper writing)

**Code Issues:**
- Independent executability verification
- Real vs. synthetic dataset usage
- Specific implementation errors or poor design choices

**Writing Issues:**
- Paper structure reasonableness
- Technical description accuracy
- Grammar, coherence, and logical flow problems

**Sources:** [docs/TESTER_GUIDE.md:327-336]()

### Dimension (c): Pipeline Design Assessment

Evaluates the 23-stage architecture and LLM integration effectiveness:

**Pipeline Flow:**
- Stage sequence reasonableness (Are all 23 stages necessary?)
- Redundant or missing steps identification
- Phase transition logic evaluation

**Experiment Execution:**
- Dataset selection process quality
- Baseline comparison method appropriateness
- Iterative refinement effectiveness (Stage 13 convergence)

**LLM Usage:**
- Model performance at each stage
- Hallucination detection (fabricated references, unreasonable outputs)
- Prompt guidance appropriateness

**Sources:** [docs/TESTER_GUIDE.md:334-336]()

### Dimension (d): Bug Reports

Structured bug categorization across four subsystems:

Title: "Bug Categorization Taxonomy"
```mermaid
graph TB
    Bugs["Bug Categories"]
    
    Writing["Writing Bugs (W1, W2, ...)"]
    Code["Code Bugs (C1, C2, ...)"]
    Result["Result Bugs (R1, R2, ...)"]
    Pipeline["Pipeline Bugs (P1, P2, ...)"]
    
    Bugs --> Writing
    Bugs --> Code
    Bugs --> Result
    Bugs --> Pipeline
    
    Writing --> WEx1["grammar errors"]
    Writing --> WEx2["repeated paragraphs"]
    Writing --> WEx3["contradictions"]
    Writing --> WEx4["references to non-existent figures"]
    
    Code --> CEx1["runtime errors"]
    Code --> CEx2["logic errors"]
    Code --> CEx3["data handling issues"]
    Code --> CEx4["import failures"]
    
    Result --> REx1["all-zero results"]
    Result --> REx2["NaN values"]
    Result --> REx3["unreasonable metrics"]
    Result --> REx4["chart-data mismatch"]
    
    Pipeline --> PEx1["stages getting stuck"]
    Pipeline --> PEx2["unexpected crashes"]
    Pipeline --> PEx3["resource exhaustion"]
    Pipeline --> PEx4["checkpoint failures"]
```

Each bug report requires:
- **Location:** Section/paragraph (writing), file/line (code), stage number (pipeline)
- **Description:** Clear, specific problem statement
- **Severity:** High (blocks functionality) / Med (degrades quality) / Low (minor issue)

**Sources:** [docs/TESTER_GUIDE.md:339-346](), [docs/TESTER_GUIDE.md:439-461]()

---

## Internal Feedback Analysis Process

Maintainers use the `FEEDBACK_ANALYSIS_PROMPT.md` to process incoming reports. This process bridges the gap between natural language feedback and the codebase by instructing an AI agent (e.g., Claude Code) to verify reported issues against the latest source code.

### Analysis Logic Flow

Title: "Feedback Analysis and Code Mapping"
```mermaid
graph LR
    Inbox["feedback_inbox/"] --> Scanner["Claude Code Agent"]
    Scanner --> Read["Read feedback_*.md"]
    Scanner --> CheckCode["Verify against current code"]
    
    subgraph "Code Entity Verification"
        CheckCode --> Stages["researchclaw/pipeline/stages.py"]
        CheckCode --> Executor["researchclaw/pipeline/executor.py"]
        CheckCode --> Prompts["researchclaw/prompts.py"]
        CheckCode --> CodeAgent["researchclaw/pipeline/code_agent.py"]
        CheckCode --> Sandbox["researchclaw/experiment/docker_sandbox.py"]
    end
    
    CheckCode --> Doc["Generate docs/BUG_FIX_DOCUMENT.md"]
    Doc --> Commit["git commit & push"]
```

**Sources:** [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:12-35](), [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:80-95](), [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:130-136]()

### Bug Verification Principles

The analysis process follows strict rules to ensure reliability:
1. **Critical Thinking:** Testers often use older versions. The agent must verify if a bug still exists in the latest `main` branch before reporting it as a task [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:22-33]().
2. **Entity Mapping:** Issues must be traced to specific code entities like `LLMClient` in `researchclaw/llm/client.py` or the `Stage` definitions in `researchclaw/pipeline/stages.py` [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:82-93]().
3. **Actionable Fixes:** Each confirmed bug must include a root cause analysis specifying the file and function name, and a concrete modification plan [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:122-128]().

**Sources:** [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:22-35](), [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:82-93]()

---

## Feedback Template Structure

The standardized template is located in the community guides and contains the following sections:

### Template Organization

Title: "Feedback Template Organization"
```mermaid
graph LR
    Template["feedback_name.md"]
    
    subgraph "Section 1: Metadata"
        Basic["Basic Information (Tester, Domain, Version, Topic, LLM, Mode)"]
    end
    
    subgraph "Section 2: Quality"
        Score["1. Quality Assessment (Score, Section Table, Human Comparison)"]
    end
    
    subgraph "Section 3: Improvements"
        Suggest["2. Improvement Suggestions (Top Issues, Code, Writing)"]
    end
    
    subgraph "Section 4: Design"
        Design["3. Pipeline Design (Flow, Experiment, LLM Usage)"]
    end
    
    subgraph "Section 5: Bugs"
        BugTables["4. Bug Reports (Writing, Code, Result, Pipeline tables)"]
    end
    
    subgraph "Section 6: Freeform"
        Comments["5. Additional Comments"]
        Checklist["Attachments Checklist"]
    end
    
    Template --> Basic
    Template --> Score
    Template --> Suggest
    Template --> Design
    Template --> BugTables
    Template --> Comments
    Template --> Checklist
```

### Critical Metadata Fields

The **Basic Information** section must include:

```markdown
- **Tester Name:** [Your name]
- **Domain / Field:** (e.g., Computer Vision / NLP / RL / Bioinformatics)
- **Test Date:** YYYY-MM-DD
- **Code Version:** (output of `git log --oneline -1`)
- **Research Topic (English):** [Your test topic]
- **LLM Model Used:** (e.g., gpt-5.4 / claude-opus-4-6)
- **Experiment Mode:** sandbox / docker / ssh_remote
- **Total Runtime:** (~X minutes)
- **Completed All 23 Stages?:** Yes / No (if No, which stage failed?)
```

**Sources:** [docs/TESTER_GUIDE.md:356-367]()

---

## Deliverables to Inspect

Before filling the feedback template, testers must inspect all pipeline outputs located in `artifacts/rc-YYYYMMDD-HHMMSS-<hash>/deliverables/`.

### Artifact Directory Hierarchy

Title: "Artifact Directory Hierarchy"
```mermaid
graph TB
    Artifacts["artifacts/rc-YYYYMMDD-HHMMSS-HASH/"]
    
    Deliverables["deliverables/"]
    StageArtifacts["stage-01/ through stage-23/"]
    
    Paper["paper_final.md (Markdown)"]
    LaTeX["paper.tex (LaTeX)"]
    Bib["references.bib (BibTeX)"]
    Code["code/ (main.py, requirements.txt)"]
    Charts["charts/ (*.png)"]
    Verify["verification_report.json"]
    Manifest["manifest.json"]
    
    QualityReport["stage-20/quality_report.json"]
    
    Artifacts --> Deliverables
    Artifacts --> StageArtifacts
    
    Deliverables --> Paper
    Deliverables --> LaTeX
    Deliverables --> Bib
    Deliverables --> Code
    Deliverables --> Charts
    Deliverables --> Verify
    Deliverables --> Manifest
    
    StageArtifacts --> QualityReport
```

**Sources:** [docs/TESTER_GUIDE.md:249-261](), [docs/TESTER_GUIDE.md:289-299]()

---

## Submission Channels

Feedback can be submitted through three primary channels:

### Channel 1: GitHub Issues
- **Label:** `feedback`
- **Title:** "Feedback: [Your Domain] - [Brief Topic Description]"
- **Content:** Paste report and attach zip/tarball.

### Channel 2: Pull Request
- **Directory:** `community-feedback/`
- **Branch:** `feedback/<your-name>-<date>`

### Channel 3: Email
Contact project maintainers directly for sensitive feedback or data that cannot be shared publicly.

**Sources:** [docs/TESTER_GUIDE.md:552-557]()

---

## Security and Privacy

### API Key Removal
Before submitting `config.yaml`, all API keys must be removed. The `api_key_env` field in the configuration system is safe to include as it only references an environment variable name, not the key itself.

**Sources:** [docs/TESTER_GUIDE.md:192-194]()

### Log Redaction
Testers should review `terminal_log.txt` for:
- Partial API keys in error messages.
- System usernames in file paths.
- Sensitive research topic details.

**Sources:** [researchclaw/feedback/FEEDBACK_ANALYSIS_PROMPT.md:107-108]()

---

# Page: ARC-Bench Evaluation Framework

# ARC-Bench Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTER_GUIDE.md](docs/TESTER_GUIDE.md)
- [docs/TESTER_GUIDE_CN.md](docs/TESTER_GUIDE_CN.md)
- [docs/TESTER_GUIDE_JA.md](docs/TESTER_GUIDE_JA.md)
- [experiments/arc_bench/README.md](experiments/arc_bench/README.md)

</details>



The **ARC-Bench Evaluation Framework** is a self-contained, open-ended autonomous research benchmark designed to evaluate the end-to-end capabilities of AI research agents. It spans **55 topics** across five scientific domains and utilizes a rigorous dual-layer rubric system to assess code quality, experimental execution, and scientific contribution.

## Benchmark Overview

ARC-Bench provides a standardized environment to compare AutoResearchClaw against established baselines such as **AI-Scientist-v2**, **AIDE**, and **AgentLaboratory** [experiments/arc_bench/README.md:7-12](). Each topic in the benchmark includes a manifest that defines the research question, required datasets, and evaluation metrics.

### Domain Distribution
The 55 topics are distributed across specialized scientific fields, each requiring specific execution environments or agents:

| Domain | Topics | Execution Mode | Key Tools/Libraries |
| :--- | :--- | :--- | :--- |
| **Machine Learning** | 25 (ML01-ML25) | Native Sandbox | PyTorch, Scikit-learn |
| **High-Energy Physics** | 10 (P01-P10) | `ColliderAgent` | MadGraph5, Delphes, FeynRules |
| **Quantum Computing** | 10 (Q01-Q10) | Native Sandbox | Qiskit 2.x |
| **Biology** | 7 (B01-B07) | `BiologyAgent` | COBRApy (Metabolic modeling) |
| **Statistics** | 3 (S01-S03) | `StatAgent` | Simulation Study Agents |

Sources: [experiments/arc_bench/README.md:7-12](), [experiments/arc_bench/README.md:34-55]()

## Implementation Architecture

The framework is organized into a directory structure that separates configuration (inputs), baseline adapters, execution scripts, and result storage.

### Directory Structure and Data Flow
```mermaid
graph TD
    subgraph "ARC-Bench_Inputs"
        M["Topic Manifests (.yaml)"]
        R["Topic Rubrics (.json)"]
        MC["Meta-Rubric (.json)"]
    end

    subgraph "Execution_Layer"
        RB["run_baseline.py"]
        RBC["run_bench.py"]
        AD["Baseline Adapters"]
    end

    subgraph "Frameworks_under_Test"
        RC["AutoResearchClaw (rc_full/rc_copilot)"]
        AIS["AI-Scientist-v2"]
        AIDE["AIDE-ML"]
        AL["AgentLaboratory"]
    end

    subgraph "Evaluation_and_Scoring"
        J["judge.py (LLM-based)"]
        JM["judge_manual.py (Audit)"]
        EV["evaluate.py (Aggregator)"]
    end

    M --> RB
    M --> RBC
    RB --> AD
    AD --> AIS
    AD --> AIDE
    AD --> AL
    RBC --> RC
    
    RC --> RES["results/ directory"]
    AIS --> RES
    AIDE --> RES
    AL --> RES
    
    RES --> J
    RES --> JM
    R --> J
    MC --> JM
    J --> EV
    JM --> EV
    EV --> FINAL["UNIFIED_JUDGE.md"]
```
Sources: [experiments/arc_bench/README.md:21-102](), [experiments/arc_bench/README.md:153-172]()

## Dual-Layer Rubric System

ARC-Bench evaluates research outputs using two distinct scoring mechanisms to ensure both technical correctness and scientific depth.

### 1. Science Rubric (Topic-Specific)
Each topic (e.g., `ML01.json`) contains a rubric divided into "buckets" that assess the technical validity of the run:
*   **Code Bucket:** Evaluates the quality, modularity, and correctness of the generated research code [experiments/arc_bench/README.md:37-37]().
*   **Execution Bucket:** Checks if the experiments ran to completion without fatal errors in the sandbox [experiments/arc_bench/README.md:37-37]().
*   **Results Bucket:** Programmatic or LLM-based verification of the scientific claims against known benchmarks [experiments/arc_bench/README.md:81-81]().
*   **Reproduction Bucket:** (Physics/Bio/Stat only) Measures how closely the agent reproduced established baseline results [experiments/arc_bench/README.md:42-55]().

### 2. Meta-Rubric (Paper Quality)
The `_meta_paper_quality.json` is a shared rubric used for manual or high-level LLM audits of the final paper [experiments/arc_bench/README.md:30-33](). It focuses on:
*   **Content Accuracy:** Validity of scientific arguments.
*   **Code Orchestration:** How well the paper describes the actual experiments performed.
*   **Visual Layout:** Quality and relevance of generated figures and tables.
*   **Paper Content:** Adherence to academic writing standards.

Sources: [experiments/arc_bench/README.md:30-55](), [experiments/arc_bench/README.md:84-84]()

## Running the Benchmark

The benchmark provides entry points for running both AutoResearchClaw and external baselines.

### Execution Scripts
*   **`run_bench.py`**: The primary runner for AutoResearchClaw. Supports `--mode rc_full` (fully autonomous) and `--mode rc_copilot` (Human-in-the-Loop) [experiments/arc_bench/README.md:133-138]().
*   **`run_baseline.py`**: Uses adapters in `experiments/arc_bench/baseline/adapters/` to map ARC-Bench manifests to the input formats required by other agents [experiments/arc_bench/README.md:61-61](), [experiments/arc_bench/README.md:69-69]().
*   **Sweep Shell Scripts**: Utility scripts for batch processing (e.g., `run_aide.sh`, `run_rc_full.sh`) [experiments/arc_bench/README.md:71-75]().

### Baseline Integration Diagram
```mermaid
sequenceDiagram
    participant S as "run_baseline.py"
    participant A as "Baseline Adapter"
    participant F as "External Framework (e.g. AIDE)"
    participant M as "Topic Manifest (YAML)"

    S->>M: Load Research Question & Data
    S->>A: Initialize with Manifest
    A->>F: Translate to Framework Config
    F->>F: Execute Research Pipeline
    F->>A: Return Paper & Code
    A->>S: Standardize Output to results/
```
Sources: [experiments/arc_bench/README.md:61-75](), [experiments/arc_bench/README.md:125-130]()

## Scoring and Analysis

Once experiments are complete, the evaluation suite processes the artifacts in the `results/` directory.

1.  **Automated Judging**: `judge.py` performs an initial LLM-based assessment of the results [experiments/arc_bench/README.md:79-79]().
2.  **Manual Audit**: `judge_manual.py` dispatches specific audit tasks to a high-reasoning model (e.g., `gpt-5.3-codex`) to perform a "strict audit" based on the rubrics [experiments/arc_bench/README.md:80-80](), [experiments/arc_bench/README.md:111-111]().
3.  **Aggregation**: `evaluate.py` collects all `judge_result.json` files and generates the final performance metrics [experiments/arc_bench/README.md:82-82]().
4.  **Reporting**: The final source of truth is maintained in `analysis/UNIFIED_JUDGE.md` [experiments/arc_bench/README.md:87-87]().

Sources: [experiments/arc_bench/README.md:153-172]()

---

# Page: Domain Adaptation System

# Domain Adaptation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/domains/adapters/__init__.py](researchclaw/domains/adapters/__init__.py)
- [researchclaw/domains/adapters/robotics.py](researchclaw/domains/adapters/robotics.py)
- [researchclaw/domains/detector.py](researchclaw/domains/detector.py)
- [researchclaw/domains/prompt_adapter.py](researchclaw/domains/prompt_adapter.py)
- [researchclaw/pipeline/_domain.py](researchclaw/pipeline/_domain.py)
- [researchclaw/pipeline/stage_impls/_analysis.py](researchclaw/pipeline/stage_impls/_analysis.py)
- [researchclaw/pipeline/stage_impls/_experiment_design.py](researchclaw/pipeline/stage_impls/_experiment_design.py)
- [researchclaw/pipeline/stage_impls/_literature.py](researchclaw/pipeline/stage_impls/_literature.py)
- [tests/test_robotics_adapter.py](tests/test_robotics_adapter.py)

</details>



The **Domain Adaptation System** is a modular framework that allows AutoResearchClaw to transition from its native Machine Learning (ML) roots to diverse scientific fields such as Physics, Biology, Economics, and Robotics. It ensures that the autonomous pipeline respects the specific experiment paradigms, terminology, and coding conventions of each research domain without requiring changes to the core 23-stage engine.

The system is built on an **Adapter Pattern** [researchclaw/domains/prompt_adapter.py:1-12](), which dynamically injects domain-specific constraints and knowledge into the pipeline's prompts and execution environment.

### System Architecture: From Topic to Domain-Aware Execution

The following diagram illustrates how the system bridges the natural language research topic to the specific code entities that handle domain-specific logic.

**Domain Adaptation Flow**
```mermaid
graph TD
    Topic["Research Topic (NL)"] --> Detector["researchclaw.domains.detector.detect_domain"]
    
    subgraph "Domain Identification"
        Detector --> Keywords["_keyword_detect"]
        Detector --> LLM["LLM Classification"]
        Detector --> Profile["DomainProfile (Dataclass)"]
    end

    Profile --> Registry["researchclaw.domains.prompt_adapter.get_adapter"]
    
    subgraph "Code Entity Space (Adapters)"
        Registry --> ML["MLPromptAdapter"]
        Registry --> Robotics["RoboticsPromptAdapter"]
        Registry --> Neuro["NeurosciencePromptAdapter"]
        Registry --> Physics["PhysicsPromptAdapter"]
        Registry --> HEP["HEPPhPromptAdapter"]
        Registry --> Generic["GenericPromptAdapter"]
    end

    ML --> Blocks["PromptBlocks"]
    Robotics --> Blocks
    Neuro --> Blocks
    Physics --> Blocks
    HEP --> Blocks
    Generic --> Blocks

    Blocks --> Pipeline["23-Stage Pipeline Execution"]
```
**Sources:** [researchclaw/domains/detector.py:7-12](), [researchclaw/domains/prompt_adapter.py:1-21](), [researchclaw/domains/adapters/__init__.py:1-27](), [researchclaw/pipeline/_domain.py:137-150]()

---

### Domain Detection and Profiles

AutoResearchClaw uses a three-level strategy to identify the research domain of a given topic:
1.  **Keyword Matching**: Fast, deterministic mapping of specific terms (e.g., "MuJoCo" or "PyBullet" maps to `robotics_control`) [researchclaw/domains/detector.py:8](), [tests/test_robotics_adapter.py:58-68]().
2.  **LLM Classification**: Used for ambiguous or complex topics [researchclaw/domains/detector.py:9]().
3.  **Hybrid Resolution**: Handles cross-disciplinary topics like "Physics-informed Neural Networks" [researchclaw/domains/detector.py:10-11]().

Once detected, the system loads a `DomainProfile` [researchclaw/domains/detector.py:84-148](). This dataclass contains the "DNA" of the domain, including typical file structures, core libraries (e.g., `gymnasium` for robotics), and standard baselines (e.g., `PPO`, `SAC` for robotics) [researchclaw/domains/detector.py:107-118](), [tests/test_robotics_adapter.py:37-51](). The system also supports a forced profile override via `set_forced_profile` for explicit user control [researchclaw/domains/detector.py:40-47]().

For details on detection logic and the 24+ built-in YAML profiles, see **[Domain Detection and Profiles](#12.1)**.

---

### Domain-Specific Prompt Adapters

The `PromptAdapter` system [researchclaw/domains/prompt_adapter.py:52-62]() translates the raw data in a `DomainProfile` into actionable instructions for the LLM agents. Instead of rewriting the massive prompt bank, the system wraps existing prompt blocks with overrides via `PromptBlocks` [researchclaw/domains/prompt_adapter.py:26-50]().

Key adaptation areas include:
*   **Experiment Paradigms**: Switching between `COMPARISON` (ML, Robotics), `SIMULATION` (Physics), `CONVERGENCE`, or `PROGRESSIVE_SPEC` (Economics) [researchclaw/domains/detector.py:59-67]().
*   **Statistical Guidance**: Recommending `paired t-tests` across random seeds for robotics or specific significance tests for other fields [researchclaw/domains/adapters/robotics.py:64-71](), [researchclaw/domains/prompt_adapter.py:179-181]().
*   **Code Generation Hints**: Providing domain-specific templates, such as implementing RL agents via `stable-baselines3` or creating `Gymnasium` environments [researchclaw/domains/adapters/robotics.py:95-106]().

For details on how adapters customize the pipeline for fields like Robotics or Neuroscience, see **[Domain-Specific Prompt Adapters](#12.2)**.

---

### Entity Mapping: PromptBlocks to Pipeline Stages

This diagram shows how the `PromptBlocks` dataclass [researchclaw/domains/prompt_adapter.py:26-42]() maps domain-specific strings to the internal stages of the AutoResearchClaw pipeline.

**Prompt Block Injection Mapping**
```mermaid
classDiagram
    class PromptBlocks {
        +compute_budget
        +dataset_guidance
        +hp_reporting
        +code_generation_hints
        +result_analysis_hints
        +experiment_design_context
        +statistical_test_guidance
    }

    class PipelineStages {
        +Stage_9_Experiment_Design
        +Stage_10_Code_Generation
        +Stage_14_Result_Analysis
    }

    PromptBlocks --|> PipelineStages : Injected via Adapter
    
    note for PipelineStages "Stage 9 uses: experiment_design_context [researchclaw/pipeline/stage_impls/_experiment_design.py:128-131]"
    note for PipelineStages "Stage 10 uses: code_generation_hints, dataset_guidance"
    note for PipelineStages "Stage 14 uses: result_analysis_hints, statistical_test_guidance"
```
**Sources:** [researchclaw/domains/prompt_adapter.py:26-42](), [researchclaw/domains/prompt_adapter.py:68-81](), [researchclaw/pipeline/stage_impls/_experiment_design.py:124-145](), [researchclaw/domains/adapters/robotics.py:17-35]()

### Summary of Domain Capabilities

| Domain | Core Libraries | Paradigm | Key Metrics |
| :--- | :--- | :--- | :--- |
| **ML** | `torch`, `sklearn` | Comparison | Accuracy, F1, Loss |
| **Robotics** | `gymnasium`, `stable-baselines3` | Comparison | Episode Return, Success Rate |
| **Physics** | `scipy`, `numpy` | Simulation/Convergence | Error vs. Refinement, Energy |
| **Economics** | `statsmodels`, `pandas` | Progressive Spec | Coefficients, p-values, R-squared |
| **HEP** | `MadGraph5`, `ROOT` | Simulation | Cross-section, Significance |

**Sources:** [researchclaw/domains/detector.py:59-78](), [researchclaw/domains/adapters/robotics.py:17-50](), [researchclaw/domains/adapters/generic.py:145-160](), [researchclaw/pipeline/_domain.py:17-30](), [tests/test_robotics_adapter.py:37-51]()

---

# Page: Domain Detection and Profiles

# Domain Detection and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/domains/adapters/neuroscience.py](researchclaw/domains/adapters/neuroscience.py)
- [researchclaw/domains/detector.py](researchclaw/domains/detector.py)
- [researchclaw/domains/profiles/neuroscience_computational.yaml](researchclaw/domains/profiles/neuroscience_computational.yaml)
- [researchclaw/domains/profiles/neuroscience_imaging.yaml](researchclaw/domains/profiles/neuroscience_imaging.yaml)
- [researchclaw/pipeline/opencode_bridge.py](researchclaw/pipeline/opencode_bridge.py)
- [tests/test_domain_detector.py](tests/test_domain_detector.py)
- [tests/test_neuroscience_domain.py](tests/test_neuroscience_domain.py)
- [tests/test_skills_library.py](tests/test_skills_library.py)

</details>



AutoResearchClaw uses a sophisticated **Domain Adaptation System** to tailor its autonomous research pipeline to specific scientific fields. Rather than treating all research as a generic machine learning problem, the system identifies the research domain and applies specialized conventions for experiment design, code generation, and result analysis.

## Domain Detection Strategy

The system employs a three-level detection strategy to map a research topic or project context to a specific `DomainProfile` [researchclaw/domains/detector.py:3-12]().

1.  **Keyword Matching**: A fast, deterministic scan of the topic string against pre-defined regex patterns and keyword lists in `_keyword_detect()` [researchclaw/domains/detector.py:8, 226-235](). This covers 24 domains including ML, physics, biology, chemistry, economics, mathematics, security, and robotics [tests/test_domain_detector.py:102-139]().
2.  **LLM Classification**: For ambiguous or complex topics, the `_llm_detect()` function uses a language model to classify the research into the most appropriate domain [researchclaw/domains/detector.py:9, 238-265]().
3.  **Hybrid Resolution**: Handles multi-disciplinary topics (e.g., "Physics-informed Neural Networks") by identifying primary and secondary domains [researchclaw/domains/detector.py:10-11]().

Users can bypass detection by setting a forced profile via `set_forced_profile(profile_id)` or the `--profile` CLI flag, which populates the `_FORCED_PROFILE_ID` global variable [researchclaw/domains/detector.py:37-47]().

### Detection Data Flow

The following diagram illustrates how a raw research topic is transformed into a specialized `PromptAdapter` via the `detect_domain` workflow.

**Title: Domain Detection and Adapter Dispatch**
```mermaid
graph TD
    Topic["Research Topic (String)"] --> Detector["detect_domain() [researchclaw/domains/detector.py]"]
    
    subgraph "Detection Logic [researchclaw/domains/detector.py]"
        Detector --> Forced{"Is _FORCED_PROFILE_ID set?"}
        Forced -- "Yes" --> ProfileRegistry["get_profile()"]
        Forced -- "No" --> KW["_keyword_detect()"]
        KW -- "No Match" --> LLM["_llm_detect()"]
        KW -- "Match" --> ProfileRegistry
        LLM --> ProfileRegistry
    end

    ProfileRegistry --> Profile["DomainProfile (Dataclass)"]
    
    subgraph "Adapter Selection [researchclaw/domains/prompt_adapter.py]"
        Profile --> Dispatcher["get_adapter(profile)"]
        Dispatcher --> ML["MLPromptAdapter"]
        Dispatcher --> Neuro["NeurosciencePromptAdapter"]
        Dispatcher --> Generic["GenericPromptAdapter"]
    end

    ML --> Pipeline["Pipeline Stage Execution"]
    Neuro --> Pipeline
    Generic --> Pipeline
```
Sources: [researchclaw/domains/detector.py:4-12, 37-51, 191-223](), [researchclaw/domains/prompt_adapter.py:23-41]()

---

## The DomainProfile Dataclass

The `DomainProfile` is the central data structure defining the conventions of a research field. These profiles are typically loaded from YAML files located in `researchclaw/domains/profiles/` [researchclaw/domains/detector.py:27-28, 85-148]().

### Key Attributes
| Category | Attribute | Description |
| :--- | :--- | :--- |
| **Identity** | `domain_id` | Unique identifier (e.g., `neuroscience_computational`) [researchclaw/domains/detector.py:92]() |
| **Paradigm** | `experiment_paradigm` | High-level structure: `comparison`, `convergence`, `simulation`, etc. [researchclaw/domains/detector.py:97]() |
| **Environment** | `core_libraries` | Essential Python libraries (e.g., `brian2`, `nilearn`, `pyscf`) [researchclaw/domains/detector.py:111]() |
| **Environment** | `gpu_required` | Boolean flag for hardware provisioning [researchclaw/domains/detector.py:113]() |
| **Evaluation** | `standard_baselines` | List of models to compare against [researchclaw/domains/detector.py:118]() |
| **Evaluation** | `statistical_tests` | Preferred tests (e.g., `paired_t_test`, `ks_test`) [researchclaw/domains/detector.py:120]() |
| **Prompts** | `code_generation_hints` | Domain-specific instructions for the `CodeAgent` [researchclaw/domains/detector.py:134]() |

Sources: [researchclaw/domains/detector.py:84-148](), [researchclaw/domains/profiles/neuroscience_computational.yaml:1-58]()

---

## Complexity Scoring and "Beast Mode"

Before code generation, the system analyzes the experiment plan using `score_complexity()` to determine if standard code generation is sufficient or if the "OpenCode Beast Mode" bridge should be invoked [researchclaw/pipeline/opencode_bridge.py:6-10, 125-131]().

The `ComplexityScore` is calculated based on several weighted signals [researchclaw/pipeline/opencode_bridge.py:111-118, 177-184]():
*   **Component count** (0.25): Frequency of architectural keywords like `encoder`, `decoder`, `transformer` [researchclaw/pipeline/opencode_bridge.py:33-52, 147-149]().
*   **File count hints** (0.20): Mentions of modular structures like `model.py` or `trainer.py` [researchclaw/pipeline/opencode_bridge.py:55-65, 151-153]().
*   **Domain complexity** (0.20): Keywords like `diffusion`, `mixture of experts`, or `physics-informed` [researchclaw/pipeline/opencode_bridge.py:68-92, 155-157]().
*   **Condition count** (0.15): Number of ablations or variants planned [researchclaw/pipeline/opencode_bridge.py:158-167]().

If the `final_score` exceeds a threshold (default 0.6), the system recommends `beast_mode` [researchclaw/pipeline/opencode_bridge.py:196-205]().

Sources: [researchclaw/pipeline/opencode_bridge.py:32-118, 125-216]()

---

## Built-in Domain Profiles

The system includes 24 built-in YAML profiles.

### Computational Neuroscience
The `neuroscience_computational` profile shifts the pipeline from a standard ML "training" mindset to a "simulation" paradigm [researchclaw/domains/profiles/neuroscience_computational.yaml:5]().

*   **Paradigm**: `simulation` [researchclaw/domains/profiles/neuroscience_computational.yaml:5]()
*   **Core Libraries**: `numpy`, `scipy`, `brian2`, `neo` [researchclaw/domains/profiles/neuroscience_computational.yaml:23-27]()
*   **Terminology**: Uses "reference model" instead of "baseline" and "stimulus protocol" instead of "input" [researchclaw/domains/profiles/neuroscience_computational.yaml:7-10]()
*   **Metrics**: Focuses on `firing rate`, `spike correlation`, and `decoding accuracy` [researchclaw/domains/profiles/neuroscience_computational.yaml:11]()

### Brain Imaging Analysis
The `neuroscience_imaging` profile focuses on signal processing and classification of neural data [researchclaw/domains/profiles/neuroscience_imaging.yaml:1-3]().

*   **Paradigm**: `comparison` [researchclaw/domains/profiles/neuroscience_imaging.yaml:5]()
*   **Core Libraries**: `nilearn`, `mne`, `scikit-learn` [researchclaw/domains/profiles/neuroscience_imaging.yaml:25-27]()
*   **Dataset Guidance**: Explicitly instructs agents to generate synthetic fMRI/EEG signals rather than downloading large datasets [researchclaw/domains/profiles/neuroscience_imaging.yaml:89-96]()

Sources: [researchclaw/domains/profiles/neuroscience_computational.yaml:1-121](), [researchclaw/domains/profiles/neuroscience_imaging.yaml:1-114](), [tests/test_neuroscience_domain.py:32-122]()

---

## Prompt Adapters

The `PromptAdapter` system implements the **Adapter Pattern** to inject domain-specific knowledge into the pipeline's prompts [researchclaw/domains/prompt_adapter.py:12-21]().

**Title: Prompt Block Injection Logic**
```mermaid
graph LR
    subgraph "Core Pipeline [researchclaw/pipeline/]"
        Stage["Pipeline Stage"]
    end

    subgraph "Adapter Layer [researchclaw/domains/prompt_adapter.py]"
        Adapter["PromptAdapter"]
        Blocks["PromptBlocks"]
        Adapter -- "get_code_generation_blocks()" --> Blocks
    end

    subgraph "Specialized Adapters [researchclaw/domains/adapters/]"
        NeuroAdapter["NeurosciencePromptAdapter"]
        MLAdapter["MLPromptAdapter"]
        GenericAdapter["GenericPromptAdapter"]
    end

    Adapter <|-- NeuroAdapter
    Adapter <|-- MLAdapter
    Adapter <|-- GenericAdapter

    Blocks -- "Context Overrides" --> Stage
```

### Specialized Adapters
*   **`NeurosciencePromptAdapter`**: Provides instructions for biologically plausible parameters (e.g., `tau_m=20ms`, `V_thresh=-50mV`) and specific metrics like `van Rossum distance` [researchclaw/domains/adapters/neuroscience.py:45-52, 68-72, 103-104]().
*   **`MLPromptAdapter`**: Returns empty blocks to maintain original, optimized machine learning prompts [researchclaw/domains/prompt_adapter.py:97-110]().
*   **`GenericPromptAdapter`**: Constructs instructions dynamically using the guidance fields (e.g., `dataset_guidance`, `compute_budget_guidance`) defined in the YAML `DomainProfile` [researchclaw/domains/prompt_adapter.py:118-140]().

Sources: [researchclaw/domains/prompt_adapter.py:12-140](), [researchclaw/domains/adapters/neuroscience.py:15-118](), [tests/test_neuroscience_domain.py:128-185]()

---

# Page: Domain-Specific Prompt Adapters

# Domain-Specific Prompt Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts.default.yaml](prompts.default.yaml)
- [researchclaw/domains/adapters/__init__.py](researchclaw/domains/adapters/__init__.py)
- [researchclaw/domains/adapters/robotics.py](researchclaw/domains/adapters/robotics.py)
- [researchclaw/domains/prompt_adapter.py](researchclaw/domains/prompt_adapter.py)
- [researchclaw/pipeline/_domain.py](researchclaw/pipeline/_domain.py)
- [researchclaw/pipeline/stage_impls/_analysis.py](researchclaw/pipeline/stage_impls/_analysis.py)
- [researchclaw/pipeline/stage_impls/_experiment_design.py](researchclaw/pipeline/stage_impls/_experiment_design.py)
- [researchclaw/pipeline/stage_impls/_literature.py](researchclaw/pipeline/stage_impls/_literature.py)
- [researchclaw/prompts/ml.py](researchclaw/prompts/ml.py)
- [tests/test_robotics_adapter.py](tests/test_robotics_adapter.py)

</details>



The Domain-Specific Prompt Adapter system is a specialized layer in AutoResearchClaw designed to customize the autonomous research pipeline for diverse academic fields. Instead of using a one-size-fits-all approach, the system employs the **Adapter Pattern** to inject domain-specific constraints, terminology, experiment paradigms, and code templates into the core LLM prompts [researchclaw/domains/prompt_adapter.py:1-12]().

This architecture ensures that a robotics experiment follows reinforcement learning best practices (e.g., reporting mean return over multiple seeds), while a physics experiment focuses on theoretical convergence or physical consistency [researchclaw/domains/adapters/robotics.py:43-50](), [researchclaw/pipeline/stage_impls/_experiment_design.py:124-145]().

## System Architecture and Data Flow

The adapter system sits between the `DomainProfile` (which contains raw configuration data) and the `PromptManager` (which handles the active prompt bank). It translates static YAML configurations into dynamic `PromptBlocks` that the LLM uses during stage execution [researchclaw/domains/prompt_adapter.py:27-42]().

### Component Interaction Diagram
The following diagram illustrates how the `PromptAdapter` bridges the gap between high-level domain definitions and the executable code generation space.

**Diagram: Domain-to-Code Prompt Injection**
```mermaid
graph TD
    subgraph "Natural Language Space (Domain Profiles)"
        A["robotics_control.yaml"] --> B["DomainProfile"]
        C["physics_fluid_dynamics.yaml"] --> B
        D["biology_metabolic.yaml"] --> B
    end

    subgraph "Adapter Logic (Code Entity Space)"
        B --> E["get_adapter(profile)"]
        E --> F{"Adapter Type Dispatch"}
        F -- "Robotics" --> G["RoboticsPromptAdapter"]
        F -- "Physics" --> H["PhysicsPromptAdapter"]
        F -- "Biology" --> I["BiologyPromptAdapter"]
        F -- "Default" --> J["GenericPromptAdapter"]
    end

    subgraph "Pipeline Injection (Stage Execution)"
        G --> K["get_code_generation_blocks()"]
        H --> K
        K --> L["PromptBlocks"]
        L --> M["_execute_code_generation"]
        L --> N["_execute_result_analysis"]
    end

    subgraph "Code Output Space"
        M --> O["Gymnasium / stable-baselines3"]
        M --> P["COBRApy / FBA Modeling"]
    end
```
Sources: [researchclaw/domains/prompt_adapter.py:9-21](), [researchclaw/domains/adapters/__init__.py:7-15](), [researchclaw/pipeline/stage_impls/_experiment_design.py:126-130]()

## Implementation Details

### The PromptBlocks Container
The `PromptBlocks` class is the primary data structure for transporting domain-specific strings. It contains fields for various pipeline stages, allowing the system to override specific instructions without rewriting the entire prompt [researchclaw/domains/prompt_adapter.py:27-42]().

| Field | Purpose |
| :--- | :--- |
| `compute_budget` | Guidance on time limits, iteration counts, or sample sizes [researchclaw/domains/prompt_adapter.py:34](). |
| `dataset_guidance` | Instructions on synthetic data generation vs. loading [researchclaw/domains/prompt_adapter.py:35](). |
| `hp_reporting` | Domain-specific format for hyperparameters (e.g., learning rates vs. solver tolerances) [researchclaw/domains/prompt_adapter.py:36](). |
| `code_generation_hints` | Library-specific implementation patterns (e.g., `gym.make` or `cobra.io.read_sbml_model`) [researchclaw/domains/prompt_adapter.py:37](). |
| `statistical_test_guidance` | Preferred tests (e.g., paired t-test for RL, p-value correction for genomics) [researchclaw/domains/prompt_adapter.py:40](). |
| `preferred_template` | Suggested LaTeX template (e.g., `jhep`, `prd`) for the final paper [researchclaw/domains/prompt_adapter.py:47-49](). |

Sources: [researchclaw/domains/prompt_adapter.py:27-51](), [researchclaw/domains/adapters/robotics.py:25-35](), [researchclaw/pipeline/stage_impls/_experiment_design.py:131-141]()

### Adapter Hierarchy and Dispatch
The system uses an abstract base class `PromptAdapter` to define the interface for all research fields [researchclaw/domains/prompt_adapter.py:52-62]().

1.  **`MLPromptAdapter`**: The "Zero-Regression" adapter. It returns empty strings, forcing the system to use the original, battle-tested ML prompts in the `ml` prompt bank [researchclaw/domains/prompt_adapter.py:117-131](), [researchclaw/pipeline/_domain.py:141-160]().
2.  **`GenericPromptAdapter`**: A fallback that uses fields directly from the YAML `DomainProfile` to construct guidance [researchclaw/domains/prompt_adapter.py:138-160]().
3.  **Specialized Adapters**: Classes like `RoboticsPromptAdapter` or `HEPPhPromptAdapter` provide hardcoded expert heuristics alongside YAML-loaded data [researchclaw/domains/adapters/robotics.py:14-15](), [researchclaw/pipeline/_domain.py:137-140]().

**Diagram: Adapter Class Hierarchy**
```mermaid
classDiagram
    class PromptAdapter {
        <<abstract>>
        +DomainProfile domain
        +get_code_generation_blocks(context) PromptBlocks
        +get_experiment_design_blocks(context) PromptBlocks
        +get_blueprint_context() str
    }
    class MLPromptAdapter {
        +get_code_generation_blocks() PromptBlocks
    }
    class GenericPromptAdapter {
        +get_code_generation_blocks() PromptBlocks
    }
    class RoboticsPromptAdapter {
        +get_code_generation_blocks() PromptBlocks
        -_default_code_hints() str
    }
    class HEPPhPromptAdapter {
        +get_export_publish_blocks() PromptBlocks
    }

    PromptAdapter <|-- MLPromptAdapter
    PromptAdapter <|-- GenericPromptAdapter
    PromptAdapter <|-- RoboticsPromptAdapter
    PromptAdapter <|-- HEPPhPromptAdapter
```
Sources: [researchclaw/domains/prompt_adapter.py:52-131](), [researchclaw/domains/adapters/robotics.py:14-17](), [researchclaw/pipeline/_domain.py:137-140]()

## Domain-Specific Customizations

### Robotics & Control
The `RoboticsPromptAdapter` focuses on Reinforcement Learning (RL) and control theory. It enforces the use of standardized environments like **Gymnasium** and **MuJoCo** [researchclaw/domains/adapters/robotics.py:44-45](). It specifically instructs the LLM to:
*   Report mean ± std of episode returns over at least 5 random seeds [researchclaw/domains/adapters/robotics.py:46-48]().
*   Compare against standard baselines like PPO, SAC, and TD3 [researchclaw/domains/adapters/robotics.py:48]().
*   Output a structured `results.json` containing success rates and sample efficiency metrics [researchclaw/domains/adapters/robotics.py:136-141]().

### High Energy Physics (HEP-PH)
For physics, the system often switches the entire prompt bank from `ml` to `hep_ph` [researchclaw/pipeline/_domain.py:137-141]().
*   **Prompt Bank**: Uses a specialized bank for Dark Matter, Z-prime, and BSM physics [researchclaw/pipeline/_domain.py:141-150]().
*   **Export**: Recommends `jhep` or `prd` LaTeX templates [researchclaw/domains/prompt_adapter.py:47-49]().
*   **Validation**: Focuses on physical consistency and cross-section calculations rather than simple accuracy [researchclaw/pipeline/_domain.py:17-30]().

### Reinforcement Learning (RL) Specific Overlays
Even within ML, the system detects RL-specific keywords (e.g., PPO, SAC, MuJoCo) to inject additional guidance during experiment design [researchclaw/pipeline/stage_impls/_experiment_design.py:156-161]().
*   **Time Budget Constraints**: If the budget is low (≤ 3600s), the system forces the LLM to use classic control (CartPole, Pendulum) instead of heavy MuJoCo environments [researchclaw/pipeline/stage_impls/_experiment_design.py:167-175]().

Sources: [researchclaw/domains/adapters/robotics.py:40-71](), [researchclaw/pipeline/_domain.py:137-190](), [researchclaw/pipeline/stage_impls/_experiment_design.py:156-175]()

## Integration with Experiment Paradigms
The adapter system respects the `experiment_paradigm` field within the `DomainProfile` [researchclaw/pipeline/stage_impls/_experiment_design.py:110-113]().

| Paradigm | Target Domain | Effect on Prompt |
| :--- | :--- | :--- |
| `comparison` | ML, Robotics | Prompts focus on "Proposed vs. Baseline" performance [researchclaw/domains/adapters/robotics.py:40-42](). |
| `simulation` | Physics, Biology | Prompts focus on model dynamics and simulation parameters [researchclaw/domains/prompt_adapter.py:145-150](). |
| `statistical` | Economics, Stats | Prompts focus on significance testing and p-values [researchclaw/pipeline/stage_impls/_experiment_design.py:137-141](). |

Sources: [researchclaw/pipeline/stage_impls/_experiment_design.py:110-145](), [researchclaw/domains/adapters/robotics.py:40-50](), [researchclaw/domains/prompt_adapter.py:162-181]()

---

# Page: Memory, Skills, and Evolution

# Memory, Skills, and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RESEARCHCLAW_AGENTS.md](RESEARCHCLAW_AGENTS.md)
- [RESEARCHCLAW_CLAUDE.md](RESEARCHCLAW_CLAUDE.md)
- [researchclaw/evolution.py](researchclaw/evolution.py)
- [researchclaw/metaclaw_bridge/__init__.py](researchclaw/metaclaw_bridge/__init__.py)
- [researchclaw/metaclaw_bridge/config.py](researchclaw/metaclaw_bridge/config.py)
- [researchclaw/metaclaw_bridge/lesson_to_skill.py](researchclaw/metaclaw_bridge/lesson_to_skill.py)
- [researchclaw/metaclaw_bridge/session.py](researchclaw/metaclaw_bridge/session.py)
- [researchclaw/metaclaw_bridge/skill_feedback.py](researchclaw/metaclaw_bridge/skill_feedback.py)
- [researchclaw/metaclaw_bridge/stage_skill_map.py](researchclaw/metaclaw_bridge/stage_skill_map.py)

</details>



AutoResearchClaw is designed as a self-improving system that learns from every research run. It utilizes a multi-layered approach to persistence and evolution, ranging from short-term semantic memory to long-term skill acquisition via the MetaClaw integration. This architecture ensures that failures in one run become "lessons" that prevent similar mistakes in future iterations.

## Persistent Learning Architecture

The system bridges "Natural Language Space" (research ideas, peer reviews, failure post-mortems) and "Code Entity Space" (pipeline stages, skill files, and automated rewards) through three primary subsystems.

### System Interaction Overview

The following diagram illustrates how runtime results are transformed into persistent knowledge.

**Knowledge Evolution Flow**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        [execute_pipeline] -- "produces" --> [StageResult]
        [StageResult] -- "extracted_by" --> [extract_lessons]
        [extract_lessons] -- "saves_to" --> [EvolutionStore]
    end

    subgraph "Natural_Language_Space"
        [EvolutionStore] -- "provides" --> [build_overlay]
        [EvolutionStore] -- "analyzed_by" --> [convert_lessons_to_skills]
        [convert_lessons_to_skills] -- "generates" --> [SKILL_md_Files]
    end

    [build_overlay] -- "injects_into" --> [execute_stage]
    [SKILL_md_Files] -- "mapped_via" --> [STAGE_SKILL_MAP]
    [STAGE_SKILL_MAP] -- "guides" --> [execute_stage]
```
Sources: [researchclaw/evolution.py:7-25](), [researchclaw/evolution.py:173-188](), [researchclaw/metaclaw_bridge/lesson_to_skill.py:1-5]()

---

## Memory System

The Memory System provides semantic retrieval of past research experiences. It categorizes knowledge into three domains: **Ideation**, **Experimentation**, and **Writing**. 

Key features include:
*   **JSONL Persistence**: All memories and lessons are stored in append-only JSONL files within the `EvolutionStore` for transparency and recovery [researchclaw/evolution.py:11-13]().
*   **Vector Embeddings**: Uses semantic search to find relevant past experiments when starting new tasks.
*   **Time-Decay Weighting**: Prioritizes recent successful strategies while still retaining foundational "lessons" from older runs [researchclaw/evolution.py:4-5]().
*   **Pipeline Injection**: Memory is actively injected at critical decision points. The `build_overlay` function generates per-stage prompt text based on past `LessonEntry` data [researchclaw/evolution.py:13-14]().

For details, see [Memory System](#13.1).

---

## Skills Library

The Skills Library implements an `agentskills.io`-compatible system where specific "how-to" guides are maintained in Markdown format. Unlike general memory, skills are structured, curated instructions that the agent must follow. The system scans for `SKILL.md` files in `.claude/skills/` directories [researchclaw/evolution.py:40-43]().

| Component | Description | Code Entity |
|:---|:---|:---|
| **Skill Schema** | Metadata including name, category, and anti-patterns. | `SKILL.md` [researchclaw/metaclaw_bridge/lesson_to_skill.py:121-125]() |
| **Categories** | Writing, Domain, Experiment, Tooling. | `LESSON_CATEGORY_TO_SKILL_CATEGORY` [researchclaw/metaclaw_bridge/stage_skill_map.py:133-140]() |
| **SkillMatcher** | Logic to select skills based on current pipeline stage. | `STAGE_SKILL_MAP` [researchclaw/metaclaw_bridge/stage_skill_map.py:13-129]() |

For details, see [Skills Library](#13.2).

Sources: [researchclaw/metaclaw_bridge/stage_skill_map.py:131-140](), [researchclaw/metaclaw_bridge/lesson_to_skill.py:32-43](), [researchclaw/evolution.py:45-74]()

---

## MetaClaw Bridge and Cross-Run Learning

The MetaClaw Bridge is the primary engine for "Evolution." It manages the lifecycle of a research run as a continuous learning session, providing a feedback loop between pipeline outcomes and the skill library.

### Evolution and Feedback Loop
The `EvolutionStore` tracks `LessonEntry` objects which classify issues into categories like `SYSTEM`, `EXPERIMENT`, or `ANALYSIS` [researchclaw/evolution.py:77-86](). High-severity lessons (errors/critical) are automatically converted into new permanent skills via the `convert_lessons_to_skills` function [researchclaw/metaclaw_bridge/lesson_to_skill.py:137-156](). The `SkillFeedbackStore` correlates these skills with stage success to compute effectiveness stats [researchclaw/metaclaw_bridge/skill_feedback.py:71-95]().

### Process Reward Model (PRM) Gate
The `PRMConfig` defines settings for the "LLM-as-judge" quality controller. It supports majority-vote systems (configured via `votes`) and triggers at specific `gate_stages` such as 5, 9, 15, and 20 [researchclaw/metaclaw_bridge/config.py:9-19]().

**MetaClaw Integration Components**
```mermaid
graph LR
    subgraph "MetaClaw_Bridge"
        [MetaClawSession] -- "manages" --> [X-Session-Id]
        [PRMConfig] -- "configures" --> [Quality_Gate]
        [SkillFeedbackStore] -- "correlates" --> [SkillEffectivenessRecord]
    end

    subgraph "Evolution_Logic"
        [EvolutionStore] -- "stores" --> [LessonEntry]
        [convert_lessons_to_skills] -- "creates" --> [arc-skill-slug]
    end

    [X-Session-Id] --> [EvolutionStore]
    [SkillEffectivenessRecord] --> [SkillFeedbackStore]
```
Sources: [researchclaw/metaclaw_bridge/session.py:15-21](), [researchclaw/metaclaw_bridge/config.py:9-19](), [researchclaw/metaclaw_bridge/skill_feedback.py:18-27]()

For details, see [MetaClaw Bridge and Cross-Run Learning](#13.3).

---

## Subsystem Links

- **[Memory System](#13.1)**: Deep dive into the `EvolutionStore`, time-decay algorithms, and the three-category memory architecture.
- **[Skills Library](#13.2)**: Technical specification of the skill Markdown format, category taxonomy, and the `STAGE_SKILL_MAP` implementation.
- **[MetaClaw Bridge and Cross-Run Learning](#13.3)**: Details on the `MetaClawSession` lifecycle, the PRM majority-vote logic, and the automated `LessonToSkill` conversion pipeline.

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RESEARCHCLAW_AGENTS.md](RESEARCHCLAW_AGENTS.md)
- [RESEARCHCLAW_CLAUDE.md](RESEARCHCLAW_CLAUDE.md)
- [researchclaw/evolution.py](researchclaw/evolution.py)
- [researchclaw/metaclaw_bridge/__init__.py](researchclaw/metaclaw_bridge/__init__.py)
- [researchclaw/metaclaw_bridge/config.py](researchclaw/metaclaw_bridge/config.py)
- [researchclaw/metaclaw_bridge/lesson_to_skill.py](researchclaw/metaclaw_bridge/lesson_to_skill.py)
- [researchclaw/metaclaw_bridge/session.py](researchclaw/metaclaw_bridge/session.py)
- [researchclaw/metaclaw_bridge/skill_feedback.py](researchclaw/metaclaw_bridge/skill_feedback.py)
- [researchclaw/metaclaw_bridge/stage_skill_map.py](researchclaw/metaclaw_bridge/stage_skill_map.py)

</details>



The Memory System in AutoResearchClaw is a persistent learning and retrieval layer designed to bridge knowledge across the 23-stage pipeline and between independent research runs. It provides semantic retrieval of past experiences, failure lessons, and successful patterns to improve the autonomy and quality of the generated papers.

## 1. Architecture Overview

The system is built around three core components: a multi-category **Memory Store**, a JSONL-based **Persistence Layer**, and a **Semantic Retrieval** mechanism. It integrates closely with the `EvolutionStore` to record lessons from each pipeline run, such as failures, slow stages, or quality issues, and injects them into future runs as prompt overlays [researchclaw/evolution.py:1-6]().

### Memory Categories
The system categorizes all stored information into distinct functional areas to ensure relevant context injection. These categories are defined in the `LessonCategory` enum [researchclaw/evolution.py:77-86]():
1.  **SYSTEM**: Environment, network, and infrastructure issues (e.g., timeouts, OOM) [researchclaw/evolution.py:80]().
2.  **EXPERIMENT**: Code validation, sandbox timeouts, and execution bugs [researchclaw/evolution.py:81]().
3.  **WRITING**: Paper quality, LaTeX formatting, and drafting issues [researchclaw/evolution.py:82]().
4.  **ANALYSIS**: Weak statistical analysis or missing comparisons [researchclaw/evolution.py:83]().
5.  **LITERATURE**: Search strategy failures and citation verification issues [researchclaw/evolution.py:84]().
6.  **PIPELINE**: General orchestration and stage logic issues [researchclaw/evolution.py:85]().

### Data Flow and Code Entity Mapping
The following diagram illustrates how memory flows from stage execution into the persistent store and back into the LLM prompts via overlays.

**Title: Memory Data Flow (Stage to Store)**
```mermaid
graph TD
    subgraph "Stage Execution Space"
        S["StageResult"]
        E["extract_lessons()"]
    end

    subgraph "Persistence Layer"
        JSONL[("evolution.jsonl")]
        Store["EvolutionStore"]
    end

    subgraph "Context Injection"
        Overlay["build_overlay()"]
        LLM["LLMClient"]
    end

    S -->|contains error/status| E
    E -->|LessonEntry| Store
    Store -->|append_many()| JSONL
    JSONL -->|query| Store
    Store -->|time-decayed top-k| Overlay
    Overlay -->|Prompt Overlay Text| LLM
```
**Sources:** [researchclaw/evolution.py:19-25](), [researchclaw/evolution.py:173-188](), [researchclaw/llm/client.py:52-54]()

## 2. Implementation Details

### Lesson Classification and Severity
The system uses the `LessonEntry` dataclass to standardize memories [researchclaw/evolution.py:89-99](). Every memory is classified into one of several categories using keyword-based scoring in `_classify_error` [researchclaw/evolution.py:143-153]():
*   **Keywords**: `_CATEGORY_KEYWORDS` defines lists for each category, such as `timeout` for SYSTEM or `sandbox` for EXPERIMENT [researchclaw/evolution.py:120-140]().
*   **Severity Levels**: Lessons are tagged as "info", "warning", or "error" [researchclaw/evolution.py:95]().

### Persistence and Retrieval
The `EvolutionStore` manages the persistence of `LessonEntry` objects to a local JSONL file. It supports time-weighted retrieval to ensure the LLM is guided by the most relevant and recent experiences [researchclaw/evolution.py:1-6]().

| Feature | Implementation | Code Reference |
| :--- | :--- | :--- |
| **Persistence** | JSONL-backed store with append + query | [researchclaw/evolution.py:11](), [researchclaw/evolution.py:100-101]() |
| **Lesson Entry** | Dataclass including `stage_num`, `severity`, and `run_id` | [researchclaw/evolution.py:89-99]() |
| **Auto-Extraction** | `extract_lessons()` parses `StageResult` for errors and pivots | [researchclaw/evolution.py:173-186]() |
| **Skill Loading** | `_load_project_skills()` scans `.claude/skills/` for MD overlays | [researchclaw/evolution.py:45-53]() |

**Sources:** [researchclaw/evolution.py:40-153](), [researchclaw/evolution.py:173-188]()

## 3. Pipeline Integration (Injection Stages)

Memory is injected as a "Prompt Overlay" at critical stages to guide the agent. The system maps stage numbers to semantic names via `_STAGE_NAMES` to facilitate lookup [researchclaw/evolution.py:161-170]().

### Stage 1: Topic Initialization
*   **Role**: Injects "Ideation" and previous research scoping lessons.
*   **Purpose**: Refines the research question based on what worked or failed in previous runs [researchclaw/evolution.py:162]().

### Stage 9 & 10: Experiment Design and Code Generation
*   **Role**: Injects "EXPERIMENT" memory.
*   **Purpose**: Provides lessons on code validation, imports, and sandbox constraints to prevent repeated execution errors [researchclaw/evolution.py:125-128]().

### Stage 17: Paper Drafting
*   **Role**: Injects "WRITING" and "ANALYSIS" memory.
*   **Purpose**: Ensures the draft addresses previously identified gaps in statistical analysis or LaTeX formatting [researchclaw/evolution.py:129-135]().

**Title: Code Entity Space - Memory Injection**
```mermaid
sequenceDiagram
    participant P as "pipeline/executor.py"
    participant ES as "EvolutionStore"
    participant LLM as "LLMClient"

    P->>ES: build_overlay(stage_name, max_lessons=5)
    ES->>ES: load_lessons() from JSONL
    ES->>ES: filter_by_stage()
    ES-->>P: "### LESSONS FROM PAST RUNS..."
    P->>LLM: chat(messages + overlay)
```
**Sources:** [researchclaw/evolution.py:24-25](), [researchclaw/evolution.py:161-170](), [researchclaw/llm/client.py:52-54]()

## 4. MetaClaw Bridge and Evolution Loop

AutoResearchClaw features a sophisticated evolution loop via the `metaclaw_bridge`. This system converts high-severity failure lessons into permanent "Skills" that the agent can use in future runs.

### Lesson to Skill Conversion
The `convert_lessons_to_skills` function uses an LLM to analyze `LessonEntry` objects and generate reusable MetaClaw skill files [researchclaw/metaclaw_bridge/lesson_to_skill.py:137-144]().
*   **Filtering**: Only lessons meeting a `min_severity` (typically "warning" or "error") are considered [researchclaw/metaclaw_bridge/lesson_to_skill.py:142]().
*   **Mapping**: AutoRC categories are mapped to MetaClaw skill categories (e.g., "experiment" -> "experiment", "system" -> "tooling") [researchclaw/metaclaw_bridge/stage_skill_map.py:133-140]().
*   **Output**: Generates `SKILL.md` files containing numbered steps and anti-patterns [researchclaw/metaclaw_bridge/lesson_to_skill.py:32-37]().

### Skill Effectiveness Tracking
The `SkillFeedbackStore` records which skills were active during a stage and whether that stage succeeded [researchclaw/metaclaw_bridge/skill_feedback.py:29-35]().
*   **Stats**: `compute_skill_stats()` calculates the success rate per skill across all recorded runs [researchclaw/metaclaw_bridge/skill_feedback.py:71-76]().
*   **Persistence**: Records are stored in a JSONL format for long-term analysis [researchclaw/metaclaw_bridge/skill_feedback.py:37-38]().

**Sources:** [researchclaw/metaclaw_bridge/lesson_to_skill.py:1-43](), [researchclaw/metaclaw_bridge/stage_skill_map.py:131-140](), [researchclaw/metaclaw_bridge/skill_feedback.py:18-47]()

---

# Page: Skills Library

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/a-evolve/SKILL.md](.claude/skills/a-evolve/SKILL.md)
- [.claude/skills/biology-biopython/SKILL.md](.claude/skills/biology-biopython/SKILL.md)
- [.claude/skills/chemistry-rdkit/SKILL.md](.claude/skills/chemistry-rdkit/SKILL.md)
- [.claude/skills/hypothesis-formulation/SKILL.md](.claude/skills/hypothesis-formulation/SKILL.md)
- [.claude/skills/literature-search/SKILL.md](.claude/skills/literature-search/SKILL.md)
- [.claude/skills/researchclaw/SKILL.md](.claude/skills/researchclaw/SKILL.md)
- [.claude/skills/scientific-visualization/SKILL.md](.claude/skills/scientific-visualization/SKILL.md)
- [.claude/skills/scientific-writing/SKILL.md](.claude/skills/scientific-writing/SKILL.md)
- [.claude/skills/statistical-reporting/SKILL.md](.claude/skills/statistical-reporting/SKILL.md)
- [researchclaw/pipeline/opencode_bridge.py](researchclaw/pipeline/opencode_bridge.py)
- [tests/test_domain_detector.py](tests/test_domain_detector.py)
- [tests/test_skills_library.py](tests/test_skills_library.py)

</details>



The Skills Library in AutoResearchClaw is a persistent, agentskills.io-compatible system designed to inject specialized research expertise and procedural knowledge into the 23-stage pipeline. It operates as a bridge between high-level failure lessons and actionable agent guidance, allowing the system to "evolve" by converting past mistakes into reusable skills.

## Skill Schema and Architecture

Skills are stored as Markdown files with structured YAML frontmatter, following the [agentskills.io](https://agentskills.io) specification. This format ensures compatibility with the MetaClaw ecosystem while remaining human-readable for manual auditing.

### Skill Data Structure
The `Skill` dataclass defines the schema for all skills in the system [researchclaw/skills/schema.py:110-115](). Key attributes include:
*   **Name**: A unique identifier for the skill (e.g., `biology-biopython`) [.claude/skills/biology-biopython/SKILL.md:2]().
*   **Description**: A concise summary used by the `SkillMatcher` to determine relevance [.claude/skills/biology-biopython/SKILL.md:3]().
*   **Category**: Categorized as `domain`, `experiment`, `tooling`, or `writing` [.claude/skills/biology-biopython/SKILL.md:5]().
*   **Trigger Keywords**: A comma-separated list of terms that activate the skill (e.g., "SMILES", "FASTA", "hypothesis") [.claude/skills/chemistry-rdkit/SKILL.md:6]().
*   **Applicable Stages**: A list of pipeline stage numbers or names where the skill is valid (e.g., "9,10,12") [.claude/skills/hypothesis-formulation/SKILL.md:7]().
*   **Body**: The markdown content containing the actual instructions and best practices [researchclaw/skills/schema.py:44]().

### Skill Loading and Registry
The `SkillRegistry` manages the collection of available skills [researchclaw/skills/registry.py:27](). It supports loading from multiple sources:
1.  **Built-in Skills**: Located in `.claude/skills/` [.claude/skills/researchclaw/SKILL.md:1-4]().
2.  **External Directories**: Can be added via `registry.add_external_dir()`, simulating external agent directories like Collider-Agent [tests/test_skills_library.py:134-152]().
3.  **Legacy Formats**: Supports loading from older `.yaml` or `.json` skill definitions [tests/test_skills_library.py:209-220]().

Sources: [researchclaw/skills/schema.py:20-54](), [researchclaw/skills/loader.py:21-33](), [tests/test_skills_library.py:40-54](), [researchclaw/skills/registry.py:27]()

## Built-in Skill Categories

AutoResearchClaw includes a library of expert-level skills across four categories to guide the agents through the research process.

### Domain-Specific Skills
These skills provide technical depth for specialized scientific fields and are often triggered by the `DomainDetector` [tests/test_domain_detector.py:12-15]():
*   **`biology-biopython`**: Best practices for sequence manipulation, `SeqIO` parsing, and NCBI Entrez access [.claude/skills/biology-biopython/SKILL.md:14-66]().
*   **`chemistry-rdkit`**: Guidance on molecular descriptors, SMILES canonicalization, and fingerprint similarity [.claude/skills/chemistry-rdkit/SKILL.md:14-60]().

### Experiment and Methodology Skills
Procedural knowledge for the scientific method:
*   **`literature-search`**: Systematic review methodology using the PICO framework and PRISMA flow diagrams [.claude/skills/literature-search/SKILL.md:14-58]().
*   **`hypothesis-formulation`**: Structure for generating testable, falsifiable H0/H1 hypotheses [.claude/skills/hypothesis-formulation/SKILL.md:14-50]().

### Tooling and Writing Skills
*   **`scientific-visualization`**: Publication-ready figure design with `matplotlib` and `seaborn` [.claude/skills/scientific-visualization/SKILL.md:14-57]().
*   **`statistical-reporting`**: Statistical test selection and APA-formatted reporting guidelines [.claude/skills/statistical-reporting/SKILL.md:14-59]().
*   **`scientific-writing`**: Guidance on IMRAD structure and citation best practices [.claude/skills/scientific-writing/SKILL.md:14-57]().

### Meta-Skills
*   **`a-evolve`**: The core methodology for the "Solve → Observe → Evolve → Gate → Reload" loop [.claude/skills/a-evolve/SKILL.md:14-21]().
*   **`researchclaw`**: Operational guidance for running the pipeline and managing experiment modes [.claude/skills/researchclaw/SKILL.md:6-131]().

Sources: [.claude/skills/biology-biopython/SKILL.md:1-66](), [.claude/skills/hypothesis-formulation/SKILL.md:1-50](), [.claude/skills/a-evolve/SKILL.md:1-200](), [.claude/skills/scientific-visualization/SKILL.md:1-57]()

## Skill Matching and Prompt Injection

The `SkillMatcher` is responsible for selecting the most relevant skills for a given pipeline stage and research context.

### Matching Logic
The `match_skills` function performs a two-pass filter [researchclaw/skills/matcher.py:28-33]():
1.  **Stage Filter**: Only skills where the current stage is in `applicable-stages` are considered. The system uses `STAGE_NAME_TO_NUMBER` to resolve string-based stage names to integers [researchclaw/skills/schema.py:197-200]().
2.  **Contextual Match**: Skills are scored based on keyword overlaps between the `trigger-keywords` and the current research topic or experiment plan [researchclaw/skills/matcher.py:28-33]().

### Prompt Formatting
Once matched, skills are formatted into the LLM prompt using `format_skills_for_prompt` [researchclaw/skills/matcher.py:30](). This injects the skill content into the "System" or "User" message, providing the agent with immediate expert guidance relevant to its current task.

**Natural Language to Code Entity Mapping: Skill Selection**
```mermaid
graph TD
    subgraph "Natural Language Space (Context)"
        Topic["Research Topic (e.g. 'SMILES')"]
        StageName["Stage Name (e.g. 'experiment_design')"]
    end

    subgraph "Code Entity Space (Matching Logic)"
        Matcher["researchclaw/skills/matcher.py:match_skills()"]
        Registry["researchclaw/skills/registry.py:SkillRegistry"]
        Schema["researchclaw/skills/schema.py:Skill"]
        Map["researchclaw/skills/schema.py:STAGE_NAME_TO_NUMBER"]
    end

    Topic --> Matcher
    StageName --> Map
    Map -- "Stage 9" --> Matcher
    Registry -- "provides" --> Schema
    Schema -- "trigger-keywords" --> Matcher
    Matcher -- "returns" --> SelectedSkills["List[Skill]"]
```
Sources: [researchclaw/skills/matcher.py:28-33](), [researchclaw/skills/schema.py:197-200](), [tests/test_skills_library.py:28-33]()

## Evolution and Learning Loop

The Skills Library is the primary storage for the system's "Evolutionary Memory." When the `a-evolve` skill is triggered, it analyzes execution artifacts to generate new `SKILL.md` files.

### The Evolution Cycle
1.  **Observe**: Analyze `artifacts/rc-*/` for error patterns (e.g., recurring timeouts or API misuse) [.claude/skills/a-evolve/SKILL.md:39-63]().
2.  **Evolve**: Generate a new `SKILL.md` targeting the failure category (e.g., `api-pagination-handler`) [.claude/skills/a-evolve/SKILL.md:65-96]().
3.  **Gate**: Validate the new skill for specificity and consistency [.claude/skills/a-evolve/SKILL.md:126-140]().
4.  **Reload**: Place the evolved skill in `.claude/skills/evolved/` for use in future runs [.claude/skills/a-evolve/SKILL.md:141-156]().

### Complexity Scoring
To decide which "Code Skill" to apply (e.g., standard `CodeAgent` vs. `OpenCodeBridge` "Beast Mode"), the system uses `score_complexity` [researchclaw/pipeline/opencode_bridge.py:125-131](). It evaluates signals such as:
*   **Component Count**: Keywords like "encoder", "decoder", or "critic" [researchclaw/pipeline/opencode_bridge.py:33-52]().
*   **Domain Complexity**: Keywords like "diffusion" or "mixture of experts" [researchclaw/pipeline/opencode_bridge.py:68-92]().
*   **Historical Failures**: Weighting based on previous attempts [researchclaw/pipeline/opencode_bridge.py:169-171]().

**Natural Language to Code Entity Mapping: Complexity & Beast Mode**
```mermaid
graph TD
    subgraph "Natural Language Space (Experiment Plan)"
        Plan["Plan text: 'Implement a GAN with a custom critic...'"]
    end

    subgraph "Code Entity Space (Complexity Scoring)"
        Scorer["researchclaw/pipeline/opencode_bridge.py:score_complexity()"]
        CompKWs["researchclaw/pipeline/opencode_bridge.py:_COMPONENT_KEYWORDS"]
        DomainKWs["researchclaw/pipeline/opencode_bridge.py:_DOMAIN_COMPLEX_KEYWORDS"]
        Bridge["researchclaw/pipeline/opencode_bridge.py:OpenCodeBridge"]
    end

    Plan --> Scorer
    CompKWs -- "matches 'critic'" --> Scorer
    DomainKWs -- "matches 'GAN'" --> Scorer
    Scorer -- "score >= threshold" --> Recommendation["'beast_mode'"]
    Recommendation --> Bridge
```

Sources: [.claude/skills/a-evolve/SKILL.md:21-164](), [researchclaw/pipeline/opencode_bridge.py:33-215](), [researchclaw/skills/registry.py:27]()

---

# Page: MetaClaw Bridge and Cross-Run Learning

# MetaClaw Bridge and Cross-Run Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/__init__.py](researchclaw/metaclaw_bridge/__init__.py)
- [researchclaw/metaclaw_bridge/config.py](researchclaw/metaclaw_bridge/config.py)
- [researchclaw/metaclaw_bridge/lesson_to_skill.py](researchclaw/metaclaw_bridge/lesson_to_skill.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/metaclaw_bridge/session.py](researchclaw/metaclaw_bridge/session.py)
- [researchclaw/metaclaw_bridge/skill_feedback.py](researchclaw/metaclaw_bridge/skill_feedback.py)
- [researchclaw/metaclaw_bridge/stage_skill_map.py](researchclaw/metaclaw_bridge/stage_skill_map.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [scripts/metaclaw_start.sh](scripts/metaclaw_start.sh)
- [tests/test_metaclaw_bridge/__init__.py](tests/test_metaclaw_bridge/__init__.py)
- [tests/test_metaclaw_bridge/test_lesson_to_skill.py](tests/test_metaclaw_bridge/test_lesson_to_skill.py)
- [tests/test_metaclaw_bridge/test_prm_gate.py](tests/test_metaclaw_bridge/test_prm_gate.py)

</details>



The MetaClaw Bridge is a sophisticated integration layer that connects AutoResearchClaw's 23-stage pipeline with the MetaClaw evolution platform. It enables a continuous learning loop where failures in one research run are transformed into actionable "skills" that improve the performance of future runs. This system provides five levels of enhancement: proxy-based skill injection, stage-aware skill mapping, evolution bridging (lessons-to-skills), PRM quality gating, and Reinforcement Learning (RL) training data collection.

## System Architecture

The integration follows a proxy-based architecture where the `LLMClient` routes requests through a MetaClaw Proxy Server. This proxy intercepts LLM calls to inject relevant research skills into the system prompt based on the current pipeline stage.

### Integration Data Flow
"Code Entity Space" mapping of the bridge components and their interactions.

```mermaid
graph TD
    subgraph "AutoResearchClaw Pipeline [researchclaw/pipeline/runner.py]"
        A["StageExecutor"] -- "LLM Request" --> B["LLMClient"]
        B -- "Session Headers" --> C["MetaClawSession"]
    end

    subgraph "metaclaw_bridge Module [researchclaw/metaclaw_bridge/]"
        D["MetaClawBridgeConfig"]
        E["ResearchPRMGate"]
        F["lesson_to_skill.py"]
    end

    subgraph "MetaClaw Proxy (:30000)"
        G["SkillManager"]
        H["SkillEvolver"]
        I["PRMScorer"]
    end

    B -- "REST API" --> G
    G -- "Inject Skills" --> J["Upstream LLM API"]
    
    C -- "X-Session-Done" --> H
    H -- "New Skills" --> G
    
    E -- "Judge Call" --> I
```
Sources: [researchclaw/metaclaw_bridge/session.py:15-57](), [researchclaw/pipeline/runner.py:98-116](), [researchclaw/metaclaw_bridge/prm_gate.py:111-127]()

## EvolutionStore and Lesson-to-Skill Conversion

The core of the cross-run learning system is the conversion of `LessonEntry` objects from the `EvolutionStore` into permanent MetaClaw skills. When a pipeline run completes, the system analyzes failure lessons—specifically those with high severity (warning, error, or critical)—and uses an LLM to synthesize them into reusable skill guides [researchclaw/metaclaw_bridge/lesson_to_skill.py:1-5]().

### Evolution and Extraction
The `EvolutionStore` records lessons during the pipeline execution. Lessons are extracted from stage results to inform future iterations and cross-run learning.

### Conversion Logic
1.  **Filtering**: Lessons are filtered by a `min_severity` threshold (defaulting to "warning") in `convert_lessons_to_skills` [researchclaw/metaclaw_bridge/lesson_to_skill.py:142-164]().
2.  **Deduplication**: The system calls `_list_existing_skill_names` to ensure the LLM does not create redundant guides [researchclaw/metaclaw_bridge/lesson_to_skill.py:72-80]().
3.  **Synthesis**: An LLM (via `_CONVERSION_PROMPT_SYSTEM`) processes the lessons and generates a JSON array containing skill names (prefixed with `arc-`), descriptions, categories, and markdown content [researchclaw/metaclaw_bridge/lesson_to_skill.py:27-43]().
4.  **Persistence**: Skills are written to disk as `SKILL.md` files within the MetaClaw skills directory by `_write_skill` [researchclaw/metaclaw_bridge/lesson_to_skill.py:109-129]().

### Category Mapping
Lessons are mapped from AutoResearchClaw's internal categories to MetaClaw's taxonomy via `LESSON_CATEGORY_TO_SKILL_CATEGORY` [researchclaw/metaclaw_bridge/stage_skill_map.py:133-140]():
| AutoRC Lesson Category | MetaClaw Skill Category |
| :--- | :--- |
| `system`, `pipeline` | `tooling` |
| `experiment`, `analysis`, `literature` | `experiment` |
| `writing` | `writing` |

Sources: [researchclaw/metaclaw_bridge/lesson_to_skill.py:137-213](), [researchclaw/metaclaw_bridge/stage_skill_map.py:133-140]()

## Stage-Aware Skill Injection

The bridge uses a mapping system defined in `STAGE_SKILL_MAP` to determine which research-specific skills to inject at each of the 23 stages [researchclaw/metaclaw_bridge/stage_skill_map.py:13-129]().

### Key Stage Mappings
| Stage Name | MetaClaw Task Type | Target Research Skills |
| :--- | :--- | :--- |
| `literature_screen` | `research` | `paper-relevance-screening` |
| `experiment_design` | `research` | `experiment-design-rigor` |
| `code_generation` | `coding` | `hardware-aware-coding` |
| `iterative_refine` | `coding` | `experiment-debugging` |
| `result_analysis` | `data_analysis` | `statistical-analysis` |
| `peer_review` | `communication` | `peer-review-methodology` |

Sources: [researchclaw/metaclaw_bridge/stage_skill_map.py:13-129]()

## PRM Quality Gates

The `ResearchPRMGate` implements an "LLM-as-judge" mechanism, compatible with MetaClaw's `PRMScorer` (Process Reward Model) [researchclaw/metaclaw_bridge/prm_gate.py:1-5](). It performs majority-vote evaluation at critical pipeline junctures (Stages 5, 9, 15, and 20) [researchclaw/metaclaw_bridge/prm_gate.py:21-48]().

### Gating Mechanism
The `evaluate_stage` function performs parallel judge calls (default 3 votes) using a specialized `_JUDGE_SYSTEM` prompt [researchclaw/metaclaw_bridge/prm_gate.py:154-180](). Judges assign a score:
*   **+1**: Clearly meets quality standards and is ready to proceed [researchclaw/metaclaw_bridge/prm_gate.py:53]().
*   **-1**: Fails core requirements or has critical issues [researchclaw/metaclaw_bridge/prm_gate.py:54]().
*   **0**: Ambiguous or insufficient evidence to decide [researchclaw/metaclaw_bridge/prm_gate.py:55]().

The final decision is determined by the `statistics.mode` of the scores [researchclaw/metaclaw_bridge/prm_gate.py:200-205]().

Sources: [researchclaw/metaclaw_bridge/prm_gate.py:21-58](), [researchclaw/metaclaw_bridge/prm_gate.py:111-127](), [researchclaw/metaclaw_bridge/prm_gate.py:154-205]()

## Session and Feedback Management

To enable cross-run learning, the bridge manages the lifecycle of each research run through `MetaClawSession`.

### Session Lifecycle
1.  **Initialization**: A `run_id` is used to create a session ID (e.g., `arc-<uuid>`) [researchclaw/metaclaw_bridge/session.py:18-21]().
2.  **Request Tracking**: Every LLM call includes `X-Session-Id` and `X-AutoRC-Stage` headers, allowing MetaClaw to attribute outputs to specific research steps [researchclaw/metaclaw_bridge/session.py:32-38]().
3.  **Completion**: The `end()` method sends an `X-Session-Done` signal, triggering MetaClaw's internal post-processing and RL training data archival [researchclaw/metaclaw_bridge/session.py:40-52]().

### Effectiveness Feedback
The `SkillFeedbackStore` records `SkillEffectivenessRecord` entries, which track whether a stage succeeded or failed when specific skills were active [researchclaw/metaclaw_bridge/skill_feedback.py:18-32](). This data allows the system to compute a `success_rate` per skill, identifying which learned behaviors are actually improving research outcomes [researchclaw/metaclaw_bridge/skill_feedback.py:71-95]().

### Entity Association Diagram
Association between bridge configuration and implementation classes.

```mermaid
classDiagram
    class ResearchPRMGate {
        +evaluate_stage(stage_num, output_text)
        +should_gate(stage_num)
    }
    class MetaClawSession {
        +str session_id
        +get_headers(stage_name)
        +end()
    }
    class SkillFeedbackStore {
        +append(record)
        +compute_skill_stats()
    }
    class LessonToSkillConversion {
        +convert_lessons_to_skills()
    }
    
    ResearchPRMGate ..> MetaClawSession : uses session headers
    SkillFeedbackStore ..> MetaClawSession : tracks session_id
    LessonToSkillConversion ..> SkillFeedbackStore : informs effectiveness
```
Sources: [researchclaw/metaclaw_bridge/prm_gate.py:111-127](), [researchclaw/metaclaw_bridge/session.py:15-21](), [researchclaw/metaclaw_bridge/skill_feedback.py:29-35](), [researchclaw/metaclaw_bridge/lesson_to_skill.py:137-144]()

---

# Page: Web Server and Dashboard

# Web Server and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)

</details>



The AutoResearchClaw web server provides a high-level management interface and real-time monitoring system for the 23-stage research pipeline. Built on **FastAPI**, it serves as the central hub for multi-project orchestration, allowing users to initiate runs, monitor experiment logs via WebSockets, and interact with the system through a voice-enabled dashboard or external Model Context Protocol (MCP) tools.

### System Architecture Overview

The web infrastructure bridges the gap between low-level pipeline execution and the user interface. It manages project states, broadcasts real-time metrics, and handles asynchronous task dispatching to local or remote compute resources via the `TaskDispatcher` [researchclaw/servers/dispatcher.py:18-33]().

#### Code-to-System Mapping: Web Infrastructure
The following diagram illustrates how FastAPI routes and managers interact with the core pipeline entities and external protocols.

**Web Server Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        "Dashboard_UI"["Dashboard UI"]
        "Voice_Cmd"["Voice Commands"]
        "MCP_Client"["MCP Client (Claude/OpenClaw)"]
    end

    subgraph "Code Entity Space (FastAPI/MCP)"
        "APIRouter"["researchclaw.server.routes.pipeline.router"]
        "MCPServer"["researchclaw.mcp.server.ResearchClawMCPServer"]
        "ConnMgr"["ConnectionManager"]
    end

    subgraph "Pipeline Space"
        "Runner"["researchclaw.pipeline.runner.execute_pipeline"]
        "Artifacts"["/artifacts/{run_id}"]
        "Checkpoint"["checkpoint.json"]
    end

    "Dashboard_UI" <-- "WebSocket" --> "ConnMgr"
    "MCP_Client" -- "JSON-RPC" --> "MCPServer"
    "Voice_Cmd" --> "Voice_Interface"
    
    "APIRouter" -- "asyncio.create_task" --> "Runner"
    "MCPServer" -- "reads" --> "Checkpoint"
    "Runner" -- "writes" --> "Artifacts"
    "Runner" -- "updates" --> "Checkpoint"

    style "APIRouter" stroke-dasharray: 5 5
    style "MCPServer" stroke-dasharray: 5 5
```
**Sources:** [researchclaw/server/routes/pipeline.py:30-130](), [researchclaw/mcp/server.py:29-69](), [researchclaw/pipeline/__init__.py:1-2]()

---

### REST API and Routes
The web server exposes a comprehensive REST API for controlling the research lifecycle. Key functionalities include:
*   **Pipeline Control:** Endpoints like `/api/pipeline/start` [researchclaw/server/routes/pipeline.py:62-135]() and `/api/pipeline/stop` [researchclaw/server/routes/pipeline.py:138-148]() manage the background execution of the 23-stage process using `asyncio.create_task` [researchclaw/server/routes/pipeline.py:129]().
*   **Run History:** The `/api/runs` endpoint lists historical pipeline attempts by scanning the `artifacts/` directory and reading `checkpoint.json` files [researchclaw/server/routes/pipeline.py:175-193]().
*   **Status Tracking:** Real-time polling via `/api/pipeline/status` [researchclaw/server/routes/pipeline.py:151-157]() provides the current `run_id`, topic, and completion state.
*   **MCP Integration:** A `ResearchClawMCPServer` exposes pipeline operations as tools (e.g., `run_pipeline`, `get_pipeline_status`, `search_literature`) for external AI assistants via the `handle_tool_call` method [researchclaw/mcp/server.py:45-69]().

For details, see [REST API and Routes](#14.1).

**Sources:** [researchclaw/server/routes/pipeline.py:30-215](), [researchclaw/mcp/server.py:29-69]()

---

### Real-Time Dashboard and WebSocket Events
To provide live feedback during the often lengthy 23-stage process, the system utilizes a WebSocket-based event broadcaster.
*   **Live Metrics:** Real-time streaming of stage progress and experiment logs. The dashboard tracks the `checkpoint` data from the run directory [researchclaw/server/routes/pipeline.py:185-192]().
*   **Event Types:** Specialized events for stage starts, gate requirements (HITL), and terminal failures.
*   **Security:** Run ID validation ensures that directory access is restricted to the `artifacts/` root to prevent path traversal using `_validated_run_dir` [researchclaw/server/routes/pipeline.py:20-28](). Similar validation is performed in the MCP layer [researchclaw/mcp/server.py:18-26]().

For details, see [Real-Time Dashboard and WebSocket Events](#14.2).

**Sources:** [researchclaw/server/routes/pipeline.py:20-28](), [researchclaw/server/routes/pipeline.py:181-193](), [researchclaw/mcp/server.py:18-26]()

---

### Voice Interface
The dashboard includes an integrated voice interface designed for "hands-free" research monitoring and command execution.
*   **Multilingual Support:** Supports both English and Chinese command parsing for pipeline control.
*   **Workflow Integration:** Allows users to approve "Gate Stages" (Stages 5, 9, 20) via voice commands. The `auto_approve` flag in the `PipelineStartRequest` can be set to bypass these manual checks [researchclaw/server/routes/pipeline.py:33-39]().
*   **Feedback Loop:** Uses speech synthesis to announce critical pipeline milestones or errors detected during the background task execution [researchclaw/server/routes/pipeline.py:123-127]().

For details, see [Voice Interface](#14.3).

**Sources:** [researchclaw/server/routes/pipeline.py:33-39](), [researchclaw/server/routes/pipeline.py:123-127]()

---

### Dashboard Components and Visuals
The dashboard provides a visual command center for the researcher, mapping configuration settings to UI elements.

| Component | Description | Related Code/Config |
| :--- | :--- | :--- |
| **Pipeline Status** | Visual representation of the 23 stages [researchclaw/server/routes/pipeline.py:159-172](). | `Stage` Enum |
| **Log Streamer** | Real-time output from the experiment execution environment. | `execute_pipeline` |
| **Compute Monitor** | Tracks status of tasks dispatched via `TaskDispatcher` [researchclaw/servers/dispatcher.py:18-33](). | `TaskDispatcher` |
| **PRM Gate View** | Displays quality scores from the Process Reward Model judge for stages 5, 9, 15, and 20 [researchclaw/metaclaw_bridge/prm_gate.py:21-48](). | `ResearchPRMGate` |
| **Web Search Monitor** | Visualizes status of the `WebSearchAgent` as it crawls and extracts literature [researchclaw/web/agent.py:134-179](). | `WebSearchAgent` |

**Sources:** [researchclaw/server/routes/pipeline.py:159-172](), [researchclaw/servers/dispatcher.py:18-33](), [researchclaw/metaclaw_bridge/prm_gate.py:21-48](), [researchclaw/web/agent.py:134-179]()

#### Data Flow: WebSocket Broadcaster
This diagram shows how internal pipeline events and checkpoints are translated into UI updates.

**Event Propagation Diagram**
```mermaid
sequenceDiagram
    participant P as Pipeline Stage
    participant C as checkpoint.json
    participant W as WebSocket (FastAPI)
    participant D as Dashboard UI

    P->>C: update(stage=9, status="done")
    Note right of C: Persistence layer
    W->>C: poll/watch checkpoint
    C-->>W: {last_completed_stage: 9}
    W->>D: Broadcast (type: "STAGE_COMPLETE", stage: 9)
    D->>D: Highlight Stage 9 Green
    Note over P,D: Real-time progress visualization
```
**Sources:** [researchclaw/server/routes/pipeline.py:185-192](), [researchclaw/mcp/server.py:88-92]()

---

# Page: REST API and Routes

# REST API and Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)

</details>



This page documents the FastAPI-based web server architecture of AutoResearchClaw. The server provides a centralized control plane for managing research projects, executing the 23-stage pipeline, and facilitating real-time interaction through specialized endpoints.

## Server Architecture Overview

The web server is built using **FastAPI** and serves as the backend for the research dashboard. It integrates the core pipeline execution logic with a RESTful interface, allowing for remote management of autonomous research tasks.

### Core Components
*   **FastAPI App**: The main application instance (referenced in `researchclaw/server/app.py`) that handles routing and dependency injection.
*   **Pipeline Router**: Located in `researchclaw/server/routes/pipeline.py`, this module manages the lifecycle of the 23-stage process [researchclaw/server/routes/pipeline.py:30-30]().
*   **Task Dispatcher**: Routes experiment tasks to available compute resources (SSH or Slurm) via the `TaskDispatcher` [researchclaw/servers/dispatcher.py:18-19]().
*   **MCP Server**: An implementation of the Model Context Protocol that exposes pipeline capabilities as tools for external agents [researchclaw/mcp/server.py:29-34]().
*   **PRM Quality Gate**: An LLM-as-judge system (`ResearchPRMGate`) that evaluates pipeline outputs at key gate stages (5, 9, 15, 20) using majority-vote scoring [researchclaw/metaclaw_bridge/prm_gate.py:111-121]().
*   **Web Search Agent**: A unified interface for orchestrating Tavily, Google Scholar, and PDF extraction, often triggered via API-driven research tasks [researchclaw/web/agent.py:134-165]().

### Data Flow: Pipeline Execution
The following diagram illustrates the data flow from a REST API request to the background execution of an autonomous research pipeline.

**Pipeline Trigger Flow**
```mermaid
graph TD
    subgraph "Client Space"
        User["User/Dashboard"]
    end

    subgraph "FastAPI Server [researchclaw/server/routes/pipeline.py]"
        POST_Start["POST /api/pipeline/start"]
        Validator["_validated_run_dir"]
        State["_active_run (In-Memory)"]
    end

    subgraph "Code Entity Space"
        Runner["execute_pipeline [researchclaw/pipeline/runner.py]"]
        Config["RCConfig [researchclaw/config.py]"]
        Adapter["AdapterBundle [researchclaw/adapters/__init__.py]"]
        PRM["ResearchPRMGate [researchclaw/metaclaw_bridge/prm_gate.py]"]
    end

    User -->|PipelineStartRequest| POST_Start
    POST_Start --> Validator
    Validator -->|Create Directory| State
    POST_Start -->|asyncio.create_task| Runner
    Runner -->|Uses| Config
    Runner -->|Uses| Adapter
    Runner -->|Optional Gate| PRM
    State -.->|Poll Status| User
```
Sources: [researchclaw/server/routes/pipeline.py:62-135](), [researchclaw/server/routes/pipeline.py:20-28](), [researchclaw/server/routes/pipeline.py:94-129](), [researchclaw/metaclaw_bridge/prm_gate.py:154-170]()

---

## API Route Categories

### 1. Pipeline Control Endpoints
These endpoints allow users to start, stop, and monitor the 23-stage pipeline.

| Method | Route | Description | Key Code Entities |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/pipeline/start` | Initiates a new pipeline run for a specific topic. | `PipelineStartRequest`, `execute_pipeline` |
| `POST` | `/api/pipeline/stop` | Cancels the currently active background task. | `_run_task.cancel()` |
| `GET` | `/api/pipeline/status` | Returns the status (running/completed/failed) of the active run. | `_active_run` |
| `GET` | `/api/pipeline/stages` | Returns the definition of all 23 stages. | `researchclaw.pipeline.stages.Stage` |

Sources: [researchclaw/server/routes/pipeline.py:62-135](), [researchclaw/server/routes/pipeline.py:138-148](), [researchclaw/server/routes/pipeline.py:151-157](), [researchclaw/server/routes/pipeline.py:159-172]()

### 2. Run and Artifact Management
These routes provide access to historical runs and the artifacts they generated.

*   **List Runs**: Scans the `artifacts/` directory for folders matching the `rc-YYYYMMDD-HHMMSS-hash` pattern [researchclaw/server/routes/pipeline.py:175-193]().
*   **Get Run Details**: Retrieves checkpoint data and lists stage directories for a specific `run_id` [researchclaw/server/routes/pipeline.py:196-215]().
*   **Run ID Validation**: All routes use `_validated_run_dir` to prevent path traversal attacks by ensuring the resolved path is relative to the `artifacts/` directory [researchclaw/server/routes/pipeline.py:20-28]().

### 3. MCP Tool Integration
The `ResearchClawMCPServer` exposes the pipeline to external agents (like Claude or OpenClaw) via a tool-calling interface.

**MCP Tool Mapping**
```mermaid
graph LR
    subgraph "MCP Client"
        Agent["External AI Agent"]
    end

    subgraph "MCP Server [researchclaw/mcp/server.py]"
        Handler["handle_tool_call"]
        T_Run["_handle_run_pipeline"]
        T_Status["_handle_get_status"]
        T_Paper["_handle_get_paper"]
    end

    Agent -->|Invoke Tool| Handler
    Handler --> T_Run
    Handler --> T_Status
    Handler --> T_Paper
```
Sources: [researchclaw/mcp/server.py:45-69](), [researchclaw/mcp/server.py:121-132]()

---

## LLM Adapters and API Interaction

The server interacts with LLM providers through specialized adapters to ensure compatibility across different APIs.

### Anthropic Adapter
The `AnthropicAdapter` translates Anthropic Messages API responses into OpenAI-compatible formats. It handles:
*   **Role Merging**: Merges consecutive messages with the same role to satisfy Anthropic's strict alternation requirement [researchclaw/llm/anthropic_adapter.py:77-88]().
*   **Thinking Models**: Automatically overrides temperature to 1.0 for models like `claude-3-7` or `claude-4` as required by the API [researchclaw/llm/anthropic_adapter.py:104-115]().
*   **Error Handling**: Converts `httpx.HTTPStatusError` into `urllib.error.HTTPError` to maintain compatibility with upstream retry logic [researchclaw/llm/anthropic_adapter.py:140-156]().
*   **Connection Management**: Implements `close()` to prevent file descriptor leaks in the `httpx` connection pool [researchclaw/llm/anthropic_adapter.py:44-51]().

Sources: [researchclaw/llm/anthropic_adapter.py:31-60](), [researchclaw/llm/anthropic_adapter.py:104-115](), [researchclaw/llm/anthropic_adapter.py:44-51]()

---

## Task Dispatching and Remote Execution
For distributed setups, the `TaskDispatcher` manages the routing of experiment commands to specialized servers.

*   **Server Registry**: Maintains a list of available `SSH` or `Slurm` servers via `ServerRegistry` [researchclaw/servers/dispatcher.py:10-10]().
*   **Execution Strategy**: Uses `SlurmExecutor` for HPC environments and `SSHExecutor` for standard remote servers [researchclaw/servers/dispatcher.py:78-90]().
*   **Failover Logic**: If a task fails on one server, the dispatcher can automatically attempt execution on an alternative server if `failover` is enabled [researchclaw/servers/dispatcher.py:105-112]().
*   **Status Tracking**: Tasks are tracked through states: `queued`, `dispatched`, `running`, `completed`, or `failed` [researchclaw/servers/dispatcher.py:53-96]().

Sources: [researchclaw/servers/dispatcher.py:35-65](), [researchclaw/servers/dispatcher.py:67-128]()

## Quality Gating (PRM)
The system uses a Process Reward Model (PRM) gate to ensure output quality at critical stages.

*   **Evaluation Criteria**: Stages 5 (Literature), 9 (Design), 15 (Decision), and 20 (Paper) have specific evaluation instructions defined in `_GATE_INSTRUCTIONS` [researchclaw/metaclaw_bridge/prm_gate.py:21-48]().
*   **Majority Vote**: The `ResearchPRMGate` performs parallel judge calls (default 3 votes) using `ThreadPoolExecutor` and uses the `mode` of the scores to decide whether to proceed [researchclaw/metaclaw_bridge/prm_gate.py:177-201]().
*   **Scoring**: Judges return `+1` (Pass), `-1` (Fail), or `0` (Ambiguous) based on the `_JUDGE_SYSTEM` prompt [researchclaw/metaclaw_bridge/prm_gate.py:50-59]().

Sources: [researchclaw/metaclaw_bridge/prm_gate.py:111-121](), [researchclaw/metaclaw_bridge/prm_gate.py:154-170]()

---

# Page: Real-Time Dashboard and WebSocket Events

# Real-Time Dashboard and WebSocket Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)

</details>



The AutoResearchClaw real-time dashboard provides a live view into the 23-stage autonomous research pipeline. It utilizes a FastAPI-based WebSocket server to broadcast state changes, stage logs, and performance metrics from the backend to connected web clients. This system ensures that users can monitor long-running experiments and paper generation tasks without manual polling.

### WebSocket Infrastructure

The core of the real-time system is the `ConnectionManager`, which maintains active WebSocket connections and handles message broadcasting. While the primary pipeline logic is executed via `execute_pipeline` [researchclaw/server/routes/pipeline.py:107-116](), the server layer wraps this execution in an asynchronous background task to provide real-time updates through shared state.

#### The ConnectionManager Class
The `ConnectionManager` manages a set of active `fastapi.WebSocket` objects. It provides methods for connecting, disconnecting, and sending messages to either specific clients or all connected users.

- **`connect(websocket: WebSocket)`**: Accepts the connection and adds it to the internal `active_connections` list.
- **`disconnect(websocket: WebSocket)`**: Removes the connection from the list when a client leaves.
- **`broadcast(message: dict)`**: Iterates through all active connections and sends a JSON-encoded message.

#### Data Flow: Backend to Dashboard
The following diagram illustrates how pipeline events (e.g., stage start, log output, metric updates) flow from the execution engine to the web interface.

**Pipeline Event Propagation**
```mermaid
graph TD
    subgraph "Execution Engine [researchclaw/pipeline/runner.py]"
        A["execute_pipeline()"] -- "StageResult" --> B["Event Emitter"]
        C["StageExecutor"] -- "Log Lines" --> B
        D["TaskDispatcher [researchclaw/servers/dispatcher.py]"] -- "Server Metrics" --> B
    end

    subgraph "FastAPI Server [researchclaw/server/routes/pipeline.py]"
        B -- "JSON Payload" --> E["broadcast()"]
        E -- "WebSocket" --> F["ConnectionManager"]
        G["_active_run"] -- "Status State" --> E
    end

    subgraph "Frontend Dashboard"
        F -- "WSS Protocol" --> H["Web UI State Handler"]
        H --> I["Live Log Terminal"]
        H --> J["Stage Progress Bar"]
        H --> K["Metrics Charts"]
    end
```
Sources: [researchclaw/server/routes/pipeline.py:94-130](), [researchclaw/servers/dispatcher.py:67-98]()

---

### Event Types and Schema

The system broadcasts several types of events to keep the dashboard synchronized with the backend state. All events follow a standard JSON structure containing an `event_type` and a `data` payload.

| Event Type | Source Entity | Description |
|:---|:---|:---|
| `stage_start` | `execute_pipeline` | Triggered when a new stage (1-23) begins execution [researchclaw/server/routes/pipeline.py:117-122](). |
| `stage_success` | `StageResult` | Triggered when a stage completes successfully with status `done`. |
| `stage_failure` | `StageResult` | Triggered on stage error, includes error message and traceback [researchclaw/server/routes/pipeline.py:123-128](). |
| `log_update` | `SSHExecutor` | Real-time stdout/stderr capture from remote experiment servers [researchclaw/servers/dispatcher.py:90-95](). |
| `metric_update` | `ServerMonitor` | Live updates for GPU and memory usage on dispatch targets. |
| `gate_waiting` | `ResearchPRMGate` | Sent when the pipeline pauses for human or PRM approval at stages 5, 9, 15, or 20 [researchclaw/metaclaw_bridge/prm_gate.py:21-48](). |

Sources: [researchclaw/server/routes/pipeline.py:117-128](), [researchclaw/metaclaw_bridge/prm_gate.py:21-48](), [researchclaw/servers/dispatcher.py:67-98]()

---

### Dashboard Metrics Broadcaster

The metrics system aggregates data from the `TaskDispatcher`, the `LLMClient` adapters, and active research runs to provide a high-level overview of system health.

#### Key Metrics Tracked
1.  **Pipeline Progress**: Completion tracking based on `stages_done` vs total stages [researchclaw/server/routes/pipeline.py:121-122]().
2.  **LLM Resource Usage**: Monitored via provider-specific adapters. For example, the `AnthropicAdapter` tracks `usage` including `prompt_tokens` and `completion_tokens` for every chat completion [researchclaw/llm/anthropic_adapter.py:194-200]().
3.  **Experiment Status**: Tracked via `TaskDispatcher.get_task_status`, reporting `"queued"`, `"dispatched"`, `"running"`, or `"completed"` [researchclaw/servers/dispatcher.py:132-143]().
4.  **PRM Evaluation Scores**: Real-time quality scores from the `ResearchPRMGate` which uses a majority-vote LLM-as-judge scoring (-1.0 to 1.0) [researchclaw/metaclaw_bridge/prm_gate.py:154-170]().

**Natural Language to Code Entity Mapping: Dashboard Components**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["'Live Progress Bar'"]
        N2["'Real-time Logs'"]
        N3["'Quality Gate Score'"]
        N4["'Token Usage'"]
    end

    subgraph "Code Entities"
        C1["_active_run['stages_done'] [researchclaw/server/routes/pipeline.py]"]
        C2["SSHExecutor.run_experiment [researchclaw/servers/dispatcher.py]"]
        C3["ResearchPRMGate.evaluate_stage [researchclaw/metaclaw_bridge/prm_gate.py]"]
        C4["AnthropicAdapter.chat_completion [researchclaw/llm/anthropic_adapter.py]"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
    N4 --- C4
```
Sources: [researchclaw/server/routes/pipeline.py:121-122](), [researchclaw/servers/dispatcher.py:91-95](), [researchclaw/metaclaw_bridge/prm_gate.py:154-160](), [researchclaw/llm/anthropic_adapter.py:194-200]()

---

### Implementation Details

#### Pipeline Control API
The dashboard interacts with the backend through specialized routes in `researchclaw/server/routes/pipeline.py`.

- **Start Pipeline**: `POST /api/pipeline/start` initializes a `run_id` based on timestamp and topic hash, then starts `execute_pipeline` in an `asyncio.Task` [researchclaw/server/routes/pipeline.py:62-135]().
- **Status Polling**: `GET /api/pipeline/status` returns the current `_active_run` state for clients that just connected or lost WebSocket sync [researchclaw/server/routes/pipeline.py:151-157]().
- **Stop Pipeline**: `POST /api/pipeline/stop` cancels the `_run_task` to immediately halt the autonomous loop [researchclaw/server/routes/pipeline.py:138-148]().

#### Real-Time Log Streaming
For experiment execution (Phase E), the system uses the `TaskDispatcher` to route commands to `SSHExecutor` or `SlurmExecutor`.
1.  The `TaskDispatcher` assigns a unique `task_id` for tracking [researchclaw/servers/dispatcher.py:44]().
2.  The executor runs the command on the remote server and captures output [researchclaw/servers/dispatcher.py:91-95]().
3.  The `_active_run` object in the API layer is updated with the results (done/failed counts), which are then broadcasted to the WebSocket clients [researchclaw/server/routes/pipeline.py:119-122]().

#### MCP Integration
External agents can also monitor and control the pipeline via the Model Context Protocol (MCP) server. The `ResearchClawMCPServer` exposes `get_pipeline_status` and `get_experiment_results` tools which read directly from the `artifacts/` directory and `checkpoint.json` files [researchclaw/mcp/server.py:81-102]().

**MCP to Pipeline Bridge**
```mermaid
graph LR
    subgraph "MCP Client (Claude/OpenClaw)"
        M1["Call 'get_pipeline_status'"]
    end

    subgraph "ResearchClawMCPServer [researchclaw/mcp/server.py]"
        M2["_handle_get_status()"]
        M3["_validated_run_dir()"]
    end

    subgraph "FileSystem"
        M4["artifacts/{run_id}/checkpoint.json"]
    end

    M1 --> M2
    M2 --> M3
    M3 --> M4
```
Sources: [researchclaw/server/routes/pipeline.py:62-157](), [researchclaw/servers/dispatcher.py:35-143](), [researchclaw/mcp/server.py:81-102]()

---

# Page: Voice Interface

# Voice Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)

</details>



The Voice Interface in AutoResearchClaw provides a natural language bridge for controlling the 23-stage research pipeline through speech. It enables researchers to initiate projects, query status, and provide feedback using vocal commands in both English and Chinese. The system integrates speech-to-text (STT) transcription, intent parsing via LLM-based command mapping, and text-to-speech (TTS) synthesis for status updates and gate notifications.

## System Architecture

The voice interface operates as a subsystem of the FastAPI-based web server, utilizing WebSockets for real-time audio streaming and command execution. It bridges the gap between raw audio signals and the `ProjectManager` and `Pipeline` control logic. The interface is exposed through the `researchclaw.server.routes.pipeline` routes which manage the lifecycle of pipeline execution [researchclaw/server/routes/pipeline.py:62-135]().

### Voice-to-Command Data Flow

The following diagram illustrates the transformation from a user's vocal input to a concrete action within the `researchclaw` execution engine.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["User Voice Input (Mic)"] --> ["Transcription (Whisper/API)"]
        ["Transcription (Whisper/API)"] --> ["Intent Extraction (LLM)"]
    end

    subgraph "CodeEntitySpace"
        ["start_pipeline() [researchclaw/server/routes/pipeline.py]"]
        ["PipelineStartRequest [researchclaw/server/routes/pipeline.py]"]
        ["AnthropicAdapter/LLMClient [researchclaw/llm/anthropic_adapter.py]"]
        ["execute_pipeline() [researchclaw/server/routes/pipeline.py]"]
        ["ResearchPRMGate [researchclaw/metaclaw_bridge/prm_gate.py]"]
    end

    ["Intent Extraction (LLM)"] -->|Parsed JSON| ["PipelineStartRequest [researchclaw/server/routes/pipeline.py]"]
    ["PipelineStartRequest [researchclaw/server/routes/pipeline.py]"] -->|topic| ["start_pipeline() [researchclaw/server/routes/pipeline.py]"]
    ["start_pipeline() [researchclaw/server/routes/pipeline.py]"] -->|async_task| ["execute_pipeline() [researchclaw/server/routes/pipeline.py]"]
    ["execute_pipeline() [researchclaw/server/routes/pipeline.py]"] -->|Stage Output| ["ResearchPRMGate [researchclaw/metaclaw_bridge/prm_gate.py]"]
    ["ResearchPRMGate [researchclaw/metaclaw_bridge/prm_gate.py]"] -->|Judge Score| ["AnthropicAdapter/LLMClient [researchclaw/llm/anthropic_adapter.py]"]
```

Sources: [researchclaw/server/routes/pipeline.py:33-47](), [researchclaw/server/routes/pipeline.py:62-135](), [researchclaw/metaclaw_bridge/prm_gate.py:111-126](), [researchclaw/llm/anthropic_adapter.py:31-60]()

## Implementation Details

### Transcription and Synthesis
The system supports multi-language transcription (English/Chinese). The voice interface leverages LLM adapters to handle the semantic understanding of transcribed text.

*   **Speech-to-Text (STT):** Transcribes user prompts into a `topic` string used by `PipelineStartRequest` [researchclaw/server/routes/pipeline.py:33-39]().
*   **Command Parsing:** Uses the LLM provider, such as the `AnthropicAdapter`, to map natural language to structured pipeline actions. The adapter ensures strict message alternation and handles `json_mode` for reliable parsing [researchclaw/llm/anthropic_adapter.py:53-102]().
*   **Text-to-Speech (TTS):** Provides audible alerts for "Gate Required" events. These gates are managed by the `ResearchPRMGate`, which uses an LLM-as-judge approach to evaluate stage quality and determine if human intervention or a "PIVOT" is needed [researchclaw/metaclaw_bridge/prm_gate.py:21-48]().

### Integration with Pipeline Control
The voice interface interacts directly with the project management and execution layers. The `start_pipeline` route handles the background task creation and state tracking [researchclaw/server/routes/pipeline.py:94-129]().

| Component | Code Entity | Role in Voice Interface |
| :--- | :--- | :--- |
| **Pipeline Control** | `start_pipeline` | Entry point for initiating a run via voice-derived topics [researchclaw/server/routes/pipeline.py:62-63](). |
| **Request Schema** | `PipelineStartRequest` | Defines the `topic` and `auto_approve` parameters parsed from voice [researchclaw/server/routes/pipeline.py:33-39](). |
| **Quality Gate** | `ResearchPRMGate` | Evaluates stage outputs (e.g., stage 5, 9, 20) to trigger voice feedback or halts [researchclaw/metaclaw_bridge/prm_gate.py:154-170](). |
| **MCP Tooling** | `ResearchClawMCPServer` | Exposes `run_pipeline` and `get_pipeline_status` as tools for external voice-enabled agents [researchclaw/mcp/server.py:45-66](). |

Sources: [researchclaw/server/routes/pipeline.py:33-135](), [researchclaw/metaclaw_bridge/prm_gate.py:111-170](), [researchclaw/mcp/server.py:29-66]()

## Command Mapping and Intent Space

The interface maps vocal intents to specific pipeline states. The mapping is handled by the LLM client, which can be adapted for different providers using classes like `AnthropicAdapter` [researchclaw/llm/anthropic_adapter.py:31-34]().

**Entity Mapping: Vocal Intent to Execution Entity**

```mermaid
graph LR
    subgraph "VocalIntents"
        ["'Start project on LLM safety'"]
        ["'What is the status?'"]
        ["'Stop the current run'"]
    end

    subgraph "CodeEntities"
        ["start_pipeline() [researchclaw/server/routes/pipeline.py]"]
        ["pipeline_status() [researchclaw/server/routes/pipeline.py]"]
        ["stop_pipeline() [researchclaw/server/routes/pipeline.py]"]
    end

    ["'Start project on LLM safety'"] -.-> ["start_pipeline() [researchclaw/server/routes/pipeline.py]"]
    ["'What is the status?'"] -.-> ["pipeline_status() [researchclaw/server/routes/pipeline.py]"]
    ["'Stop the current run'"] -.-> ["stop_pipeline() [researchclaw/server/routes/pipeline.py]"]
```

### Key Functions and Classes
*   **`AnthropicAdapter`**: Handles the communication with high-reasoning models (like Claude 3.7) to interpret complex research intents and provide structured responses [researchclaw/llm/anthropic_adapter.py:53-65]().
*   **`ResearchPRMGate`**: Implements the `evaluate_stage` logic which acts as the "ears" of the quality control system, deciding if a stage meets standards [researchclaw/metaclaw_bridge/prm_gate.py:154-160]().
*   **`ResearchClawMCPServer`**: Provides a standard interface (`handle_tool_call`) for external voice agents to interact with the pipeline using the Model Context Protocol [researchclaw/mcp/server.py:45-50]().
*   **`TaskDispatcher`**: While primarily for compute, it receives commands from the pipeline runner which can be initiated by voice-triggered tasks [researchclaw/servers/dispatcher.py:35-43]().

Sources: [researchclaw/llm/anthropic_adapter.py:31-65](), [researchclaw/metaclaw_bridge/prm_gate.py:111-170](), [researchclaw/server/routes/pipeline.py:138-157](), [researchclaw/mcp/server.py:29-50]()

## Multi-Agent and Remote Integration
The voice interface is not limited to local execution; it can trigger remote experiments and interact with specialized agents.

*   **Remote Dispatch**: Voice-initiated pipelines can dispatch heavy compute tasks to SLURM or SSH servers via the `TaskDispatcher` [researchclaw/servers/dispatcher.py:78-95]().
*   **Agent Feedback**: Tools like `search_literature` and `review_paper` exposed via the MCP server allow voice agents to perform specific sub-tasks and report results back to the user [researchclaw/mcp/server.py:104-119]().
*   **Process Reward Models (PRM)**: The system uses `ResearchPRMGate` to provide "Process Reward" signals. If a voice command asks "Is this design good?", the PRM gate performs a majority-vote LLM evaluation to provide a structured score and justification [researchclaw/metaclaw_bridge/prm_gate.py:177-205]().

Sources: [researchclaw/servers/dispatcher.py:18-95](), [researchclaw/mcp/server.py:45-122](), [researchclaw/metaclaw_bridge/prm_gate.py:171-209]()

---

# Page: Multi-Project and Compute Management

# Multi-Project and Compute Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)

</details>



This section covers the architectural components responsible for managing concurrent research initiatives and the distributed execution of experiment code. AutoResearchClaw is designed to handle multiple independent research projects simultaneously, each with its own configuration, state, and compute requirements.

The system decouples the **Research Logic** (the 23-stage pipeline) from the **Execution Infrastructure** (local or remote servers). This allows researchers to scale from a single local experiment to a fleet of remote GPU servers or Slurm clusters without changing the research topic definitions.

### System Overview

The management layer consists of two primary subsystems:
1.  **Project Management**: Handles the lifecycle of research projects, including metadata persistence, directory structures, and "CoPilot" automation levels.
2.  **Compute Dispatch**: Manages a registry of available compute resources (local, SSH, Slurm, Docker, or Colab) and routes experiment tasks to them based on hardware requirements and availability.

### High-Level Management Architecture

The following diagram illustrates how the `ProjectConfig` and various execution implementations interact to move a project from definition to execution.

**Project and Execution Flow**
```mermaid
graph TD
    subgraph "ProjectSpace"
        PC["ProjectConfig [researchclaw/config.py]"]
        PM["ProjectManager (Logical Entity)"]
    end

    subgraph "ComputeDispatcher"
        TD["TaskDispatcher [researchclaw/servers/dispatcher.py]"]
        SR["ServerRegistry [researchclaw/servers/registry.py]"]
        EM["EXPERIMENT_MODES [researchclaw/config.py]"]
    end

    subgraph "ExecutionBackends"
        SB["SandboxConfig [researchclaw/config.py]"]
        DSB["DockerSandboxConfig [researchclaw/config.py]"]
        RSB["SshRemoteConfig [researchclaw/config.py]"]
        CSB["ColabDriveConfig [researchclaw/config.py]"]
    end

    PC --> PM
    PM --> TD
    TD --> SR
    SR --> EM
    EM --> SB
    EM --> DSB
    EM --> RSB
    EM --> CSB
```
**Sources:** [researchclaw/config.py:133-137](), [researchclaw/config.py:98-108](), [researchclaw/servers/dispatcher.py:18-33](), [researchclaw/servers/registry.py:10-15]()

---

## Project Manager

The Project Manager serves as the interface for research projects, maintaining a registry of all active and archived runs. It ensures that artifacts like literature collections, experiment results, and draft manuscripts are isolated within project-specific directories.

Key responsibilities include:
*   **Registry Persistence**: Tracking project metadata and current stage progress via `checkpoint.json` in the `artifacts/` directory [researchclaw/server/routes/pipeline.py:184-192]().
*   **Active Project Switching**: Allowing the CLI and Web Dashboard to toggle between different research contexts or resume interrupted runs [researchclaw/server/routes/pipeline.py:196-212]().
*   **CoPilot Controller Modes**: Implementing different levels of autonomy as defined in `PROJECT_MODES`: `docs-first`, `semi-auto`, and `full-auto` [researchclaw/config.py:96-96]().
*   **External Integration**: Exposing project control via the MCP server using `run_pipeline` and `get_pipeline_status` tools [researchclaw/mcp/server.py:53-56]().

For details, see [Project Manager](#15.1).

---

## Distributed Compute and Server Dispatch

The Compute Management system abstracts the hardware layer. When the pipeline reaches Stage 12 (Execution), the `TaskDispatcher` routes the task to the most appropriate resource in the `ServerRegistry` [researchclaw/servers/dispatcher.py:48-51]().

The system supports several `EXPERIMENT_MODES` [researchclaw/config.py:98-108](), including specialized domain agents for Physics, Biology, and Statistics [researchclaw/config.py:105-107]().

*   **Local Sandbox**: Execution on the host machine with AST-based safety whitelisting and memory limits [researchclaw/config.py:216-229]().
*   **Docker**: Containerized execution with configurable network policies (`none`, `setup_only`, `pip_only`, `full`) [researchclaw/config.py:262-270]().
*   **SSH Remote**: Dispatching tasks to remote GPU servers via `SSHExecutor` [researchclaw/servers/dispatcher.py:90-98]().
*   **Slurm**: Submitting jobs to HPC clusters via `SlurmExecutor` [researchclaw/servers/dispatcher.py:78-87]().
*   **Colab Drive**: An asynchronous execution model where tasks are synchronized via Google Drive [researchclaw/config.py:252-260]().

### Compute Entity Mapping

The following diagram maps the configuration entities to the specific code classes responsible for task execution and failover.

**Compute Resource Mapping**
```mermaid
graph LR
    subgraph "ConfigurationEntities"
        SRC["SshRemoteConfig [researchclaw/config.py]"]
        SLR["SlurmExecutor [researchclaw/servers/slurm_executor.py]"]
        DSC["DockerSandboxConfig [researchclaw/config.py]"]
    end

    subgraph "DispatchersAndExecutors"
        TD["TaskDispatcher [researchclaw/servers/dispatcher.py]"]
        SE["SSHExecutor [researchclaw/servers/ssh_executor.py]"]
    end

    SRC --> TD
    SLR --> TD
    DSC --> TD
    
    TD -- "dispatches to" --> SE
    TD -- "handles" --> FO["FailoverLogic [researchclaw/servers/dispatcher.py:105-127]"]
    SE -- "executes" --> SSH["RemoteShell"]
```
**Sources:** [researchclaw/config.py:232-249](), [researchclaw/servers/dispatcher.py:35-65](), [researchclaw/servers/dispatcher.py:105-127]()

For details, see [Distributed Compute and Server Dispatch](#15.2).

---

## Summary of Management Components

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **Project Configuration** | `ProjectConfig` [researchclaw/config.py:133-137]() | Defines project name and automation mode (`PROJECT_MODES`). |
| **Task Dispatcher** | `TaskDispatcher` [researchclaw/servers/dispatcher.py:18]() | Routes tasks to servers and handles execution failover. |
| **Server Registry** | `ServerRegistry` [researchclaw/servers/registry.py:10]() | Maintains a list of available compute nodes and their types. |
| **Runtime Limits** | `RuntimeConfig` [researchclaw/config.py:149-154]() | Controls parallel tasks, timeouts, and retry limits. |
| **Quality Gates** | `ResearchPRMGate` [researchclaw/metaclaw_bridge/prm_gate.py:111]() | Provides automated LLM-as-judge scoring for stage transitions. |
| **MCP Interface** | `ResearchClawMCPServer` [researchclaw/mcp/server.py:29]() | Exposes pipeline status and results to external MCP clients. |

**Sources:** [researchclaw/config.py:133-154](), [researchclaw/servers/dispatcher.py:18-33](), [researchclaw/metaclaw_bridge/prm_gate.py:111-127](), [researchclaw/mcp/server.py:29-43]()

---

# Page: Project Manager

# Project Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)

</details>



The Project Manager is the central CRUD (Create, Read, Update, Delete) and orchestration system within AutoResearchClaw designed to manage multiple independent research projects. It provides the infrastructure for registry persistence, active project switching, and status tracking, while interfacing with the CoPilot controller to determine the level of autonomy (zero-touch, auto-pilot, or co-pilot) applied to each project.

### System Overview and Project Registry

The system maintains a persistent registry of all research projects, allowing the `researchclaw` environment to handle concurrent or sequential research workflows without configuration collisions. Each project is defined by a unique name and a specific execution mode that dictates the human-in-the-loop (HITL) requirements.

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Project Registry** | Metadata and path management for research projects. | `ProjectConfig` [researchclaw/config.py:133-137]() |
| **Mode Controller** | Determines autonomy level (docs-first, semi-auto, full-auto). | `PROJECT_MODES` [researchclaw/config.py:96-96]() |
| **Persistence Layer** | Handles YAML-based configuration loading and validation. | `RCConfig` [researchclaw/config.py:313-363]() |
| **Setup Wizard** | Interactive CLI for project initialization. | `QuickStartWizard` [researchclaw/wizard/quickstart.py:11-12]() |

**Project State and Configuration Mapping**
This diagram maps natural language project states to the internal code structures and configuration flags used in the registry.

Title: Project State and Configuration Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["New Project Request"]
        B["Active Research"]
        C["Paused/Blocked"]
        D["Completed"]
    end

    subgraph "Code Entity Space (researchclaw/config.py)"
        direction TB
        E["ProjectConfig(name, mode)"]
        F["RCConfig.load()"]
        G["ValidationResult(ok, errors)"]
        H["REQUIRED_FIELDS"]
    end

    subgraph "Storage Entities"
        I["artifacts/rc-run-id/"]
        J["checkpoint.json"]
    end

    A --> E
    E --> F
    F --> G
    G -.->|"Checks"| H
    B -.->|"Stored in"| I
    C -.->|"State"| J
```
Sources: [researchclaw/config.py:79-87](), [researchclaw/config.py:126-137](), [researchclaw/config.py:313-313](), [researchclaw/server/routes/pipeline.py:175-185]()

---

### CoPilot Controller Modes

The Project Manager utilizes the `mode` field in `ProjectConfig` to set the operational boundaries of the research pipeline. This determines how the `StageRunner` handles "Gate Stages" (Stages 5, 9, and 20).

1.  **Zero-Touch (`full-auto`)**: The pipeline ignores all HITL requirements [researchclaw/config.py:96-96](). It is intended for high-throughput hypothesis testing where volume is prioritized.
2.  **Auto-Pilot (`semi-auto`)**: The system executes research autonomously but pauses at major architectural transitions to wait for approval.
3.  **Co-Pilot (`docs-first`)**: The default and most restrictive mode [researchclaw/config.py:135-135](). Every major stage requires manual verification of artifacts.

**Autonomy Level Logic Flow**
The following diagram illustrates how the `ProjectManager` settings influence the execution logic in the CLI and runner.

Title: Autonomy Level Logic Flow
```mermaid
flowchart LR
    subgraph "ProjectManager Settings"
        MODE["ProjectConfig.mode"]
        FLAG["CLI --auto-approve"]
    end

    subgraph "Runner Logic (researchclaw/cli.py)"
        EXEC["cmd_run()"]
        CHECK_MODE{"mode == 'full-auto'?"}
        SET_GATE["auto_approve = True/False"]
    end

    MODE --> EXEC
    FLAG --> EXEC
    EXEC --> CHECK_MODE
    CHECK_MODE -- "Yes" --> SET_GATE
    CHECK_MODE -- "No" --> SET_GATE
```
Sources: [researchclaw/config.py:96-96](), [researchclaw/cli.py:165-171](), [researchclaw/cli.py:182-187]()

---

### Persistence and Registry Management

Project persistence is managed through a hierarchical configuration system. The `ProjectManager` ensures that each project has its own `knowledge_base.root` and `run_dir`, preventing data leakage between research topics.

#### Key Functions and Classes
*   **`RCConfig`**: The primary container for project-specific settings, including `ProjectConfig`, `ResearchConfig`, and `KnowledgeBaseConfig` [researchclaw/config.py:313-363]().
*   **`resolve_config_path`**: Locates the active project configuration file, searching for `config.arc.yaml` or `config.yaml` [researchclaw/config.py:68-76]().
*   **`QuickStartWizard`**: Provides an interactive flow to generate these configurations, asking for project name, topic, and experiment mode [researchclaw/wizard/quickstart.py:23-49]().

#### Configuration Schema
The Project Manager tracks projects using the following schema:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | Required | Unique identifier for the project [researchclaw/config.py:134-134](). |
| `mode` | `str` | `docs-first` | One of `docs-first`, `semi-auto`, `full-auto` [researchclaw/config.py:135-135](). |
| `root` | `str` | Required | Path to the Knowledge Base [researchclaw/config.py:168-168](). |
| `hitl_required_stages` | `tuple[int, ...]` | `(5, 9, 20)` | Stages requiring manual approval [researchclaw/config.py:210-210](). |

Sources: [researchclaw/config.py:79-87](), [researchclaw/config.py:133-137](), [researchclaw/config.py:166-171](), [researchclaw/config.py:209-213](), [researchclaw/wizard/quickstart.py:23-49]()

---

### Status Tracking and Automated Gating

To manage long-running research projects, the Project Manager implements a checkpoint system and an optional PRM (Process Reward Model) quality gate.

*   **Run Identification**: Every run generates a unique `run_id` (e.g., `rc-20250406-030000-hash`) using a timestamp and a SHA256 hash of the research topic [researchclaw/server/routes/pipeline.py:81-83]().
*   **Checkpointing**: State is stored in `checkpoint.json` within the run directory to allow resuming interrupted pipelines [researchclaw/server/routes/pipeline.py:185-189]().
*   **PRM Quality Gate**: An automated "judge" can be configured to evaluate stage outputs at gates (Stages 5, 9, 15, 20) using a majority-vote LLM-as-judge approach [researchclaw/metaclaw_bridge/prm_gate.py:21-48]().

**Status Tracking and Gating Implementation**
| Component | File Path | Role |
| :--- | :--- | :--- |
| `start_pipeline` | [researchclaw/server/routes/pipeline.py:62]() | Creates a unique `run_id` and initializes the background execution task. |
| `ResearchPRMGate` | [researchclaw/metaclaw_bridge/prm_gate.py:111]() | Majority-vote judge for automated quality control at gate stages. |
| `_validated_run_dir` | [researchclaw/server/routes/pipeline.py:20]() | Validates run IDs and ensures paths remain within the `artifacts/` directory. |
| `list_runs` | [researchclaw/server/routes/pipeline.py:175]() | API route to retrieve historical runs and their checkpoint statuses. |

Sources: [researchclaw/server/routes/pipeline.py:62-135](), [researchclaw/metaclaw_bridge/prm_gate.py:111-127](), [researchclaw/server/routes/pipeline.py:175-193](), [researchclaw/config.py:210-210]()

---

# Page: Distributed Compute and Server Dispatch

# Distributed Compute and Server Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/experiment/colab_sandbox.py](researchclaw/experiment/colab_sandbox.py)
- [researchclaw/experiment/ssh_sandbox.py](researchclaw/experiment/ssh_sandbox.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [sentinel.sh](sentinel.sh)
- [tests/test_ssh_and_colab_sandbox.py](tests/test_ssh_and_colab_sandbox.py)

</details>



The Distributed Compute and Server Dispatch system provides the infrastructure for routing experiment tasks from the research pipeline to various compute backends. It abstracts the complexities of remote execution, environment setup, and result retrieval, allowing the pipeline to treat local sandboxes, remote SSH servers, Slurm clusters, and cloud-based environments (like Google Colab) as interchangeable execution targets.

## System Architecture

The dispatch system is built around a unified execution protocol. While the pipeline logic generates experiment code and project structures, the dispatchers and executors handle the physical movement of data, task prioritization, and the lifecycle of the execution environment.

### Compute Dispatch Flow
The `TaskDispatcher` acts as the central router, using a `ServerRegistry` to match task requirements against available hardware profiles.

**Diagram: Experiment Task Routing and Execution**
```mermaid
graph TD
    subgraph "Pipeline Space"
        STAGE_12["Stage 12: Experiment Execution"]
        CONFIG["researchclaw/config.py:EXPERIMENT_MODES"]
        DISPATCHER["researchclaw/servers/dispatcher.py:TaskDispatcher"]
    end

    subgraph "Code Entity Space (Executors/Sandboxes)"
        LOCAL["researchclaw/experiment/sandbox.py:ExperimentSandbox"]
        DOCKER["researchclaw/experiment/docker_sandbox.py:DockerSandbox"]
        SSH_SB["researchclaw/experiment/ssh_sandbox.py:SshRemoteSandbox"]
        SSH_EX["researchclaw/servers/ssh_executor.py:SSHExecutor"]
        SLURM["researchclaw/servers/slurm_executor.py:SlurmExecutor"]
        COLAB["researchclaw/experiment/colab_sandbox.py:ColabDriveSandbox"]
    end

    subgraph "Compute Resources"
        L_PROC["Local Process"]
        D_CONT["Docker Container"]
        R_SRV["Remote GPU Server (SSH)"]
        S_CLUS["Slurm Cluster"]
        G_DRIVE["Google Drive / Colab Worker"]
    end

    STAGE_12 -->|Lookup Mode| CONFIG
    CONFIG -->|dispatch| DISPATCHER
    
    DISPATCHER -->|type:ssh| SSH_EX
    DISPATCHER -->|type:slurm| SLURM
    
    CONFIG -->|sandbox| LOCAL
    CONFIG -->|docker| DOCKER
    CONFIG -->|ssh_remote| SSH_SB
    CONFIG -->|colab_drive| COLAB

    LOCAL --> L_PROC
    DOCKER --> D_CONT
    SSH_SB --> R_SRV
    SSH_EX --> R_SRV
    SLURM --> S_CLUS
    COLAB --> G_DRIVE
```
**Sources:** [researchclaw/servers/dispatcher.py:18-34](), [researchclaw/experiment/ssh_sandbox.py:31-44](), [researchclaw/experiment/colab_sandbox.py:120-124](), [researchclaw/servers/dispatcher.py:78-90]()

## Task Dispatcher and Failover

The `TaskDispatcher` manages the lifecycle of distributed tasks, providing a high-level API for routing and tracking.

### Key Dispatch Logic
- **Server Selection**: The `dispatch` method queries the `ServerRegistry` for the "best match" based on task requirements (e.g., GPU memory, CPU cores) [researchclaw/servers/registry.py:10-10](), [researchclaw/servers/dispatcher.py:48-51]().
- **Failover Support**: If an execution fails on one server, the dispatcher can automatically attempt a single failover to an alternative server that meets the same requirements [researchclaw/servers/dispatcher.py:105-114]().
- **Execution Strategy**: It selects between the `SSHExecutor` and `SlurmExecutor` based on the `server_type` defined in the `ServerEntry` [researchclaw/servers/dispatcher.py:78-90]().

**Sources:** [researchclaw/servers/dispatcher.py:35-65](), [researchclaw/servers/dispatcher.py:67-128](), [researchclaw/servers/dispatcher.py:105-114]()

## SSH Remote Sandbox

The `SshRemoteSandbox` enables execution on any SSH-accessible machine. It manages the entire lifecycle of a remote run, including directory creation, code synchronization via `scp`, and cleanup.

### Implementation Details
- **Execution Model**: The sandbox creates a unique run directory (prefixed with `rc-`) on the remote host [researchclaw/experiment/ssh_sandbox.py:189-191]().
- **Code Injection**: It automatically injects an `experiment_harness.py` into the remote staging area to ensure standardized metric collection [researchclaw/experiment/ssh_sandbox.py:157-164]().
- **Security Validation**: Before uploading, it validates that the `entry_point` does not contain path traversal sequences [researchclaw/experiment/ssh_sandbox.py:85-91]().

### Key Functions
| Function | Role |
| :--- | :--- |
| `check_ssh_available` | Validates connectivity and configuration before starting a run [researchclaw/experiment/ssh_sandbox.py:137-154](). |
| `run_project` | Handles multi-file uploads, syntax validation, and remote execution [researchclaw/experiment/ssh_sandbox.py:69-131](). |
| `_execute` | Orchestrates the core flow: directory creation, upload, setup, execution, parsing, and cleanup [researchclaw/experiment/ssh_sandbox.py:169-210](). |
| `_build_bare_exec_cmd` | Constructs the remote shell command, including GPU visibility and network unsharing [researchclaw/experiment/ssh_sandbox.py:228-261](). |

**Sources:** [researchclaw/experiment/ssh_sandbox.py:31-44](), [researchclaw/experiment/ssh_sandbox.py:137-154](), [researchclaw/experiment/ssh_sandbox.py:169-210](), [researchclaw/experiment/ssh_sandbox.py:228-261]()

## Google Colab Async Dispatch

The `ColabDriveSandbox` provides a robust alternative to SSH tunnels for Google Colab. It uses a file-based signaling mechanism via Google Drive to dispatch tasks to a Colab worker notebook.

### Data Flow and State Machine
The system relies on three specific directories within the Google Drive root: `pending/`, `running/`, and `done/` [researchclaw/experiment/colab_sandbox.py:45-48]().

**Diagram: Colab Drive Dispatch Protocol**
```mermaid
sequenceDiagram
    participant P as researchclaw/experiment/colab_sandbox.py:ColabDriveSandbox
    participant D as Google Drive (Shared Storage)
    participant W as Colab Worker (COLAB_WORKER_TEMPLATE)

    P->>D: Write experiment to pending/task_id/
    W->>D: Poll pending/, move task_id to running/
    W->>W: Execute python3 main.py
    W->>D: Write result.json, move task_id to done/
    loop Polling
        P->>D: Check for done/task_id/result.json
    end
    P->>P: Parse result and return SandboxResult
```
**Sources:** [researchclaw/experiment/colab_sandbox.py:1-17](), [researchclaw/experiment/colab_sandbox.py:34-117]()

### Failover and Robustness
- **Asynchronous Execution**: The pipeline can survive local network interruptions because the Colab worker continues execution independently [researchclaw/experiment/colab_sandbox.py:9-12]().
- **Timeout Management**: The Colab worker template includes a 30-minute hard timeout per experiment to prevent hanging [researchclaw/experiment/colab_sandbox.py:90-90]().
- **Path Validation**: The sandbox performs path traversal checks on the `entry_point` before submission [researchclaw/experiment/colab_sandbox.py:164-171]().

**Sources:** [researchclaw/experiment/colab_sandbox.py:164-171](), [researchclaw/experiment/colab_sandbox.py:90-90]()

## Pipeline Watchdog (Sentinel)

For long-running distributed experiments, the `sentinel.sh` script provides a watchdog mechanism to ensure pipeline continuity.

- **Heartbeat Monitoring**: It checks `heartbeat.json` in the run directory. If the heartbeat is stale (>5 min) and the PID is dead, it triggers a restart [sentinel.sh:10-15](), [sentinel.sh:58-81]().
- **Auto-Resume**: Restarts are invoked with the `--resume` flag to pick up from the last successful stage [sentinel.sh:116-118]().
- **Safety Checks**: Sentinel will not restart if it detects active child processes (e.g., a long-running remote experiment still in progress) [sentinel.sh:98-110](), [sentinel.sh:145-148]().

**Sources:** [sentinel.sh:1-167]()

## Quality Gating and PRM

Distributed compute results are often subjected to a Process Reward Model (PRM) quality gate at key pipeline stages (5, 9, 15, 20).

- **LLM-as-Judge**: The `ResearchPRMGate` uses a majority-vote approach with LLMs to evaluate if stage outputs (like literature screening, experiment designs, or result analyses) meet quality standards [researchclaw/metaclaw_bridge/prm_gate.py:111-126]().
- **Majority Vote**: It performs parallel judge calls (default 3) and returns the mode of the scores [researchclaw/metaclaw_bridge/prm_gate.py:176-204]().
- **Stage Instructions**: Specific evaluation criteria are defined for each gated stage, such as checking for novelty in contributions (Stage 20) or baseline adequacy in experiment designs (Stage 9) [researchclaw/metaclaw_bridge/prm_gate.py:21-48]().

**Sources:** [researchclaw/metaclaw_bridge/prm_gate.py:21-48](), [researchclaw/metaclaw_bridge/prm_gate.py:111-126](), [researchclaw/metaclaw_bridge/prm_gate.py:176-204]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/web/__init__.py](researchclaw/web/__init__.py)
- [researchclaw/web/_ssrf.py](researchclaw/web/_ssrf.py)
- [researchclaw/web/pdf_extractor.py](researchclaw/web/pdf_extractor.py)
- [researchclaw/web/scholar.py](researchclaw/web/scholar.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)
- [tests/test_web_crawler.py](tests/test_web_crawler.py)

</details>



This section covers advanced usage patterns, internal mechanisms, and customization options for power users and contributors. These topics go beyond basic pipeline execution and explain how AutoResearchClaw maintains quality, handles failures, and provides extensibility through external integrations.

For basic pipeline execution and configuration, see [Getting Started](#2). For deep dives into specific subsystems, see the dedicated child pages:

*   **[Resuming Interrupted Runs](#16.1)** — Documentation of the checkpoint system and `--resume` flag for recovering from interruptions. [researchclaw/pipeline/runner.py:126-152]()
*   **[Network Policies and Isolation](#16.2)** — Deep dive into Docker network policies (`none`, `setup_only`, `pip_only`, `full`) and security implications. [researchclaw/config.py:29-45]()
*   **[Data Integrity and Anti-Hallucination](#16.3)** — Explanation of mechanisms that prevent fabricated results: compute budgets, harness injection, NaN filtering, and citation verification. [researchclaw/config.py:47-62]()
*   **[Customizing Prompts](#16.4)** — Guide to using custom prompt files and understanding the prompt management system. [researchclaw/config.py:194-205]()
*   **[Overleaf Sync and Conference Calendar](#16.5)** — Documentation of the bidirectional Overleaf Git sync system and the submission planner.
*   **[Research Trends and Assessor](#16.6)** — Documentation of the `TrendAnalyzer` for identifying rising keywords, the `PaperScorer` multi-dimensional quality rubric, and the `VenueRecommender`.
*   **[MCP Server Integration](#16.7)** — Documentation of the Model Context Protocol (MCP) server that exposes ResearchClaw capabilities as tools for external MCP clients.
*   **[Knowledge Graph and Collaboration](#16.8)** — Documentation of the research knowledge graph system and cross-instance collaboration layer for sharing artifacts. [researchclaw/pipeline/runner.py:17-17]()

---

## System Internals and Entity Mapping

The following diagrams bridge the gap between high-level system concepts and the specific code entities that implement them.

### Code Execution and Validation Flow
This diagram maps the "Experiment Execution" concept to the specific functions and classes in the `CodeEntity` space, including web-based data acquisition.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Gen["Generate Code"]
        Val["Validate Syntax"]
        Fetch["Fetch Literature"]
        Run["Execute Experiment"]
    end

    subgraph "Code Entity Space"
        Gen --> Stage10["_execute_code_generation()<br/>researchclaw/pipeline/stage_impls/_code_generation.py"]
        Val --> VFunc["validate_code()<br/>researchclaw/experiment/validator.py"]
        Fetch --> WAgent["WebSearchAgent<br/>researchclaw/web/agent.py"]
        Run --> Stage12["_execute_experiment_run()<br/>researchclaw/pipeline/stage_impls/_execution.py"]
    end

    Stage10 --> VFunc
    WAgent --> PDF["PDFExtractor<br/>researchclaw/web/pdf_extractor.py"]
    VFunc --> Stage12
```
**Sources:** [researchclaw/pipeline/executor.py:125-138](), [researchclaw/web/agent.py:24-24](), [researchclaw/web/pdf_extractor.py:56-80](), [researchclaw/experiment/validator.py:31-35]()

### Pipeline Control and State Management
This diagram illustrates how the system manages run persistence and transitions between stages.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Checkpoint["Save Progress"]
        Resume["Resume Run"]
        Decide["Make Decision"]
    end

    subgraph "Code Entity Space"
        Checkpoint --> WCP["_write_checkpoint()<br/>researchclaw/pipeline/runner.py"]
        Resume --> RCP["read_checkpoint()<br/>researchclaw/pipeline/runner.py"]
        Decide --> RD["_execute_research_decision()<br/>researchclaw/pipeline/stage_impls/_analysis.py"]
    end

    WCP -.-> File["checkpoint.json"]
    File -.-> RCP
    RD --> Trans["TransitionOutcome<br/>researchclaw/pipeline/stages.py"]
```
**Sources:** [researchclaw/pipeline/runner.py:78-108](), [researchclaw/pipeline/runner.py:126-144](), [researchclaw/pipeline/stage_impls/_analysis.py:146-147]()

---

## Advanced Systems Overview

AutoResearchClaw implements several sophisticated mechanisms to ensure research quality and robustness:

| System | Purpose | Key Components |
| :--- | :--- | :--- |
| **Domain Adaptation** | Field-specific prompt/logic adaptation | `ResearchConfig.profile`, `_detect_domain` |
| **Figure Generation** | Automated plotting and diagrams | `FigureDecisionAgent`, `FigureAgent` |
| **Web Search & PDF** | Automated literature/data gathering | `WebSearchAgent`, `PDFExtractor`, `GoogleScholarClient` |
| **Security Sandbox** | Safe execution of LLM-generated code | `SandboxConfig`, `check_url_ssrf`, `DockerSandboxConfig` |
| **Citation Integrity** | Prevent hallucinated references | `_execute_citation_verify`, `_collect_content_metrics` |
| **Checkpoint & Resume** | Recover from interruptions | `_write_checkpoint`, `resume_from_checkpoint` |

**Sources:** [researchclaw/config.py:133-146](), [researchclaw/pipeline/runner.py:78-152](), [researchclaw/web/pdf_extractor.py:133-160](), [researchclaw/web/_ssrf.py:21-64]()

---

## Automated Figure Generation and Visualization

The `FigureAgent` subsystem manages the creation of scientific visualizations.

*   **Decision Logic:** The `FigureDecisionAgent` analyzes the paper draft to decide which sections need figures (e.g., architecture diagrams for Methods, bar charts for Results). [tests/test_decision_agent.py:77-98]()
*   **Heuristic Fallback:** If LLM-based decision fails, `_heuristic_decide` uses rule-based logic (e.g., adding ablation plots if conditions > 4). [tests/test_decision_agent.py:191-193]()
*   **Extraction:** Supports extracting sections and abstracts from PDFs to inform figure content. [researchclaw/web/pdf_extractor.py:166-194]()

**Sources:** [tests/test_decision_agent.py:1-150](), [researchclaw/web/pdf_extractor.py:166-194]()

---

## Web Acquisition and SSRF Protection

To gather real-world data and literature, the system employs a multi-layered web acquisition stack with strict security boundaries.

*   **Unified Access:** `WebSearchAgent` orchestrates `Tavily`, `GoogleScholarClient`, and `WebCrawler`. [researchclaw/web/__init__.py:1-24]()
*   **PDF Intelligence:** `PDFExtractor` uses `PyMuPDF` (fitz) for high-quality text extraction and section detection. [researchclaw/web/pdf_extractor.py:1-11]()
*   **SSRF Validation:** All URLs fetched by the web layer are validated by `check_url_ssrf` to block internal/private IP ranges (RFC 1918) and potential bypasses. [researchclaw/web/_ssrf.py:21-64]()

**Sources:** [researchclaw/web/__init__.py:1-34](), [researchclaw/web/_ssrf.py:1-65](), [researchclaw/web/pdf_extractor.py:133-160]()

---

## Checkpoint and Resume System

The `runner.py` provides robust mechanisms for recovering from interruptions, essential for long-running research pipelines.

*   **Atomic Checkpoints:** `_write_checkpoint` uses temporary files and atomic renames to prevent corruption. It embeds HITL (Human-in-the-Loop) session data if available. [researchclaw/pipeline/runner.py:78-108]()
*   **Sentinel Heartbeat:** `_write_heartbeat` provides a PID and timestamp for external watchdog monitoring. [researchclaw/pipeline/runner.py:110-123]()
*   **Resume Logic:** `resume_from_checkpoint` resolves the next stage to execute based on `checkpoint.json`. [researchclaw/pipeline/runner.py:146-152]()

**Sources:** [researchclaw/pipeline/runner.py:78-152](), [tests/test_rc_runner.py:126-155]()

---

# Page: Resuming Interrupted Runs

# Resuming Interrupted Runs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_checkpoint.py](tests/test_rc_checkpoint.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



## Purpose and Scope

This page documents AutoResearchClaw's checkpoint and resume system, which allows recovery from interrupted pipeline runs. When a run is interrupted due to system crashes, network failures, API rate limits, or user cancellation, the `--resume` flag enables the pipeline to continue from the last completed stage rather than starting over.

The system uses a combination of atomic JSON checkpoints and heartbeat sentinels to ensure data integrity and monitoring capability during long-running research tasks.

---

## Overview

The checkpoint system automatically saves progress after each stage completes successfully. This enables fault-tolerant execution across the full 23-stage pipeline, which can take significant time depending on experiment complexity and execution mode.

### Key Features

| Feature | Description |
|---------|-------------|
| **Atomic Checkpointing** | Progress saved via temp-file-and-rename to prevent corruption [researchclaw/pipeline/runner.py:82-107]() |
| **Heartbeat Monitoring** | Periodic `heartbeat.json` updates for sentinel watchdog processes [researchclaw/pipeline/runner.py:110-124]() |
| **Single-Command Resume** | `--resume` flag reads checkpoint and calculates the next stage [researchclaw/pipeline/runner.py:126-144]() |
| **HITL State Preservation** | Checkpoints can embed Human-in-the-Loop (HITL) session data [researchclaw/pipeline/runner.py:91-97]() |
| **CLI Dispatch** | The `cmd_run` function handles the `--resume` argument and passes it to the pipeline executor [researchclaw/cli.py:168, 209]() |

**Sources:** [researchclaw/pipeline/runner.py:82-144](), [researchclaw/cli.py:168, 209]()

---

## Checkpoint Storage Architecture

The following diagram illustrates the relationship between the `runner.py` functions and the physical file structure on disk.

### Data Flow: Checkpoint and Heartbeat

```mermaid
graph TB
    subgraph "researchclaw/pipeline/runner.py"
        WriteCP["_write_checkpoint()"]
        WriteHB["_write_heartbeat()"]
        ReadCP["read_checkpoint()"]
        ResumeFC["resume_from_checkpoint()"]
    end

    subgraph "Run Directory (Disk)"
        CP_FILE["checkpoint.json"]
        HB_FILE["heartbeat.json"]
        S_DIRS["stage-01/ ... stage-23/"]
    end

    WriteCP -->|"Atomic Replace"| CP_FILE
    WriteHB -->|"Overwrite"| HB_FILE
    ReadCP -->|"Read"| CP_FILE
    ResumeFC --> ReadCP
    
    CP_FILE -.->|"Contains"| CP_DATA["last_completed_stage<br/>run_id<br/>timestamp<br/>hitl (optional)"]
    HB_FILE -.->|"Contains"| HB_DATA["pid<br/>last_stage<br/>timestamp"]
```

**Implementation Detail:** `_write_checkpoint` uses `tempfile.mkstemp` and `Path.replace()` to ensure that even if a crash occurs during the write operation, the existing `checkpoint.json` remains valid [researchclaw/pipeline/runner.py:99-107]().

**Sources:** [researchclaw/pipeline/runner.py:78-124]()

---

## Using the Resume Feature

### CLI Integration

The resume logic is triggered by the `--resume` flag in the CLI. The `cmd_run` function in `researchclaw/cli.py` parses this flag and initiates the pipeline with the corresponding settings [researchclaw/cli.py:168-171]().

```mermaid
graph LR
    subgraph "CLI Entry Space (researchclaw/cli.py)"
        RUN_CMD["cmd_run()"]
        RESUME_FLAG["--resume"]
        FROM_FLAG["--from_stage"]
    end

    subgraph "Code Entity Space (researchclaw/pipeline/runner.py)"
        RE_RESUME["resume_from_checkpoint()"]
        RE_READ["read_checkpoint()"]
        ST_SEQ["STAGE_SEQUENCE"]
    end

    RUN_CMD --> RESUME_FLAG
    RUN_CMD --> FROM_FLAG
    RESUME_FLAG --> RE_RESUME
    FROM_FLAG --> RE_RESUME
    RE_RESUME --> RE_READ
    RE_READ -->|"Lookup Index"| ST_SEQ
    ST_SEQ -->|"Return i + 1"| NEXT_STAGE["Next Stage Object"]
```

**Logic for Next Stage:** `read_checkpoint` finds the index of the `last_completed_stage` within `STAGE_SEQUENCE` and returns the stage at the next index [researchclaw/pipeline/runner.py:136-141]().

**Sources:** [researchclaw/cli.py:156-171](), [researchclaw/pipeline/runner.py:126-152]()

---

## Checkpoint Data Structures

### checkpoint.json Structure
This file marks the "Safe Point" for resumption. It may include `hitl` data if the run was interrupted during a gate stage [researchclaw/pipeline/runner.py:83-97]().
```json
{
  "last_completed_stage": 8,
  "last_completed_name": "HYPOTHESIS_GEN",
  "run_id": "rc-20240101-123456-abcdef",
  "timestamp": "2024-01-01T12:40:00Z",
  "hitl": { "session_id": "..." }
}
```
**Sources:** [researchclaw/pipeline/runner.py:83-97]()

### heartbeat.json Structure
Used for external monitoring of the active process. Includes the process ID (PID) to allow watchdogs to verify if the process is still alive [researchclaw/pipeline/runner.py:114-120]().
```json
{
  "pid": 12345,
  "last_stage": 8,
  "last_stage_name": "HYPOTHESIS_GEN",
  "run_id": "rc-20240101-123456-abcdef",
  "timestamp": "2024-01-01T12:41:00Z"
}
```
**Sources:** [researchclaw/pipeline/runner.py:114-123]()

---

## Resume Behavior and Content Metrics

When a run is resumed, the pipeline summary must be reconstructed. The system performs a "Content Metrics Collection" by scanning existing stage directories for artifacts produced before the interruption [researchclaw/pipeline/runner.py:154-203]().

### Metrics Recovery Logic

| Artifact Path | Source Stage | Metric Collected |
|---------------|--------------|------------------|
| `stage-17/paper_draft.md` | Stage 17 | `template_ratio` via `quality.compute_template_ratio` [researchclaw/pipeline/runner.py:166-172]() |
| `stage-23/verification_report.json` | Stage 23 | `citation_verify_score`, `total_citations`, `verified_citations` [researchclaw/pipeline/runner.py:183-199]() |

**Sources:** [researchclaw/pipeline/runner.py:154-203]()

---

## Interaction with Stage Execution

The `execute_pipeline` function handles the sequential execution of stages. If a stage fails, the pipeline stops, but the checkpoint remains at the last *successful* stage.

```mermaid
stateDiagram-v2
    [*] --> Stage_N
    Stage_N --> Execute: execute_stage()
    Execute --> Success: StageStatus.DONE
    Execute --> Failure: StageStatus.FAILED
    Execute --> Pause: StageStatus.PAUSED
    
    Success --> WriteCP: _write_checkpoint(Stage_N)
    WriteCP --> Stage_N_plus_1: Next in STAGE_SEQUENCE
    
    Failure --> Stop: Pipeline terminates
    Pause --> Stop: Pipeline terminates (Wait for external fix)
    
    note right of Stop
        Checkpoint still points to Stage_N-1.
        Resume will restart Stage_N.
    end note
```

**Testing Verification:** Tests in `tests/test_rc_runner.py` confirm that `execute_pipeline` stops on failed stages [tests/test_rc_runner.py:100-124]() and correctly handles paused stages (e.g., ACP timeouts) by maintaining the previous checkpoint [tests/test_rc_runner.py:126-155](). Explicit unit tests for checkpointing logic are found in `tests/test_rc_checkpoint.py` [tests/test_rc_checkpoint.py:26-63]().

**Sources:** [tests/test_rc_runner.py:100-155](), [researchclaw/pipeline/runner.py:126-144](), [tests/test_rc_checkpoint.py:26-63]()

---

## Limitations and Considerations

1. **Atomic Writes:** The system uses a temp file + rename strategy to ensure that `checkpoint.json` is never partially written [researchclaw/pipeline/runner.py:99-107]().
2. **Sequential Nature:** Resumption always occurs at the boundary of a stage. If an LLM call fails mid-stage, the entire stage must be re-executed upon resume [researchclaw/pipeline/runner.py:136-141]().
3. **Missing Checkpoints:** If `checkpoint.json` is missing or corrupt, `resume_from_checkpoint` defaults to the provided default stage (usually `Stage.TOPIC_INIT`) [researchclaw/pipeline/runner.py:142-143, 147-151]().
4. **Run ID Generation:** New runs generate a unique ID based on topic and timestamp [researchclaw/cli.py:150-153](), which must be matched during resume operations.

**Sources:** [researchclaw/pipeline/runner.py:99-151](), [researchclaw/cli.py:150-153]()

---

# Page: Network Policies and Isolation

# Network Policies and Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)

</details>



## Purpose and Scope

This document explains Docker's network isolation policies in AutoResearchClaw's experiment execution system. Network policies control when and how containers can access external networks during the three-phase execution model: Phase 0 (pip install) → Phase 1 (setup.py) → Phase 2 (experiment execution) [researchclaw/experiment/docker_sandbox.py:1-11]().

Network isolation is a critical security mechanism that prevents untrusted LLM-generated code from exfiltrating data, downloading malicious payloads, or communicating with external services. The system provides four policies that balance security requirements against practical needs for package installation and dataset downloads [researchclaw/config.py:29-45]().

In addition to container-level isolation, the system implements **SSRF (Server-Side Request Forgery) protection** in the web layer to prevent autonomous agents from accessing internal infrastructure when crawling or fetching research materials [researchclaw/web/_ssrf.py:1-46]().

---

## The Four Network Policies

AutoResearchClaw provides four distinct network policies, configured via `experiment.docker.network_policy` in the configuration system [researchclaw/config.py:262-278]().

| Policy | Phase 0 (pip) | Phase 1 (setup) | Phase 2 (experiment) | Use Case |
|--------|---------------|-----------------|----------------------|----------|
| `none` | ❌ No network | ❌ No network | ❌ No network | Maximum security; all dependencies pre-installed |
| `setup_only` | ✅ Network | ✅ Network | ❌ No network | **Default**; allows setup, isolates experiment |
| `pip_only` | ✅ Network | ✅ Network | ❌ No network | Legacy alias for `setup_only` |
| `full` | ✅ Network | ✅ Network | ✅ Network | Development/debugging only |

**Sources:** [researchclaw/config.py:29-45](), [researchclaw/experiment/docker_sandbox.py:104-109]()

---

### Policy: `none` (Full Isolation)

The `none` policy enforces complete network isolation throughout all three execution phases. The container is started with Docker's `--network none` flag [researchclaw/experiment/docker_sandbox.py:343-346]().

When this policy is active, the system automatically runs the container as the current host user (`--user UID:GID`) to prevent privilege escalation, as root access for network manipulation is not required [researchclaw/experiment/docker_sandbox.py:346]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:343-346]()

---

### Policy: `setup_only` (Recommended)

The `setup_only` policy is the **default** configuration [researchclaw/config.py:32](). It provides network access during Phase 0 and Phase 1, then disables it before Phase 2 using `iptables` rules inside the container [researchclaw/experiment/docker_sandbox.py:10-11]().

**Implementation Details:**
1. The container starts with standard networking.
2. The environment variable `RC_SETUP_ONLY_NETWORK=1` is passed to the container [researchclaw/experiment/docker_sandbox.py:352]().
3. The `NET_ADMIN` capability is added to allow the entrypoint script to modify network rules [researchclaw/experiment/docker_sandbox.py:353]().
4. The container runs as **root** so that `iptables` can be executed [researchclaw/experiment/docker_sandbox.py:351]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:348-353]()

---

### Policy: `full` (Development Only)

The `full` policy provides unrestricted network access throughout all phases. This is intended for debugging workflows where experiment code must reach external APIs or distributed training nodes [researchclaw/experiment/docker_sandbox.py:108]().

**⚠️ Security Warning:** This policy allows LLM-generated code to exfiltrate data or download arbitrary payloads. Use only with trusted code or in strictly controlled environments [researchclaw/experiment/docker_sandbox.py:108-109]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:355-357]()

---

## Three-Phase Execution and Network Access

The `DockerSandbox` uses a single-container model where the network state transitions between phases [researchclaw/experiment/docker_sandbox.py:3-11]().

```mermaid
graph TB
    subgraph Container["Single Docker Container (researchclaw/experiment:latest)"]
        direction TB
        
        Phase0["Phase 0: pip install<br/>(docker_sandbox.py:100)"]
        Phase1["Phase 1: setup.py<br/>(docker_sandbox.py:101)"]
        Phase2["Phase 2: main.py<br/>(docker_sandbox.py:102)"]
        
        Phase0 --> Checkpoint1{"Network Policy Check"}
        Checkpoint1 -->|"setup_only"| IptablesDrop["iptables -P OUTPUT DROP<br/>iptables -A OUTPUT -o lo -j ACCEPT"]
        Checkpoint1 -->|"none/full"| Phase1
        IptablesDrop --> Phase1
        
        Phase1 --> Checkpoint2{"Network Policy Check"}
        Checkpoint2 --> Phase2
    end
    
    subgraph Policies["Network Access per Policy"]
        direction LR
        None["none: ❌❌❌"]
        SetupOnly["setup_only: ✅✅❌"]
        Full["full: ✅✅✅"]
    end
    
    Phase0 -.-> Policies
    Phase1 -.-> Policies
    Phase2 -.-> Policies
```

**Diagram: Network access control across three execution phases**
**Sources:** [researchclaw/experiment/docker_sandbox.py:1-11](), [researchclaw/experiment/docker_sandbox.py:99-109]()

---

## SSRF Validation in Web Layer

While Docker network policies isolate the *experiment* execution, the *web* layer (used for literature discovery and crawling) implements validation to prevent **Server-Side Request Forgery (SSRF)** [researchclaw/web/_ssrf.py:1-12]().

The function `check_url_ssrf` in `researchclaw/web/_ssrf.py` is used by components like `WebCrawler` and `PDFExtractor` to validate URLs before fetching content [researchclaw/web/_ssrf.py:14]().

### Validation Logic
1. **Scheme Check**: Only `http` and `https` are allowed [researchclaw/web/_ssrf.py:28-29]().
2. **Syntax Check**: Rejects URLs containing backslashes or userinfo (`@`) in the authority section to prevent bypass attempts [researchclaw/web/_ssrf.py:23-26]().
3. **IP Resolution**: Resolves hostnames to IP addresses using `socket.getaddrinfo` [researchclaw/web/_ssrf.py:39]().
4. **Private Range Filtering**: Blocks all RFC 1918, loopback, link-local, and reserved IP ranges using `ipaddress.is_private` [researchclaw/web/_ssrf.py:44-45]().

**Sources:** [researchclaw/web/_ssrf.py:14-46]()

---

## Implementation Architecture

### Docker Command Construction

The `DockerSandbox._build_run_command` method translates the high-level policy into low-level Docker flags [researchclaw/experiment/docker_sandbox.py:316]().

```mermaid
graph TB
    Build["DockerSandbox._build_run_command()"]
    
    Build --> PolicyCheck{"cfg.network_policy"}
    
    PolicyCheck -->|"none"| NoneImpl["Add: --network none<br/>Add: --user UID:GID"]
    PolicyCheck -->|"setup_only"| SetupImpl["Add: -e RC_SETUP_ONLY_NETWORK=1<br/>Add: --cap-add=NET_ADMIN<br/>(Run as root)"]
    PolicyCheck -->|"full"| FullImpl["Add: --user UID:GID<br/>(Standard bridge)"]
    
    NoneImpl --> CmdList["Final Command List"]
    SetupImpl --> CmdList
    FullImpl --> CmdList
    
    CmdList --> Exec["subprocess.run()"]
    
    subgraph CodeMapping["Code Entity Mapping"]
        Config["DockerSandboxConfig<br/>(config.py:262)"]
        Sandbox["DockerSandbox<br/>(docker_sandbox.py:93)"]
        BuildMethod["_build_run_command<br/>(docker_sandbox.py:316)"]
        SSRF["check_url_ssrf<br/>(web/_ssrf.py:14)"]
    end
    
    Config -.->|"network_policy"| PolicyCheck
    Sandbox -.->|"owns"| BuildMethod
    SSRF -.->|"protects"| WebLayer["WebSearchAgent"]
```

**Diagram: Mapping Network Policy and SSRF Protection to Code Entities**
**Sources:** [researchclaw/experiment/docker_sandbox.py:316-357](), [researchclaw/config.py:262-278](), [researchclaw/web/_ssrf.py:14-46]()

---

### Policy Logic Code

The implementation logic is centralized in the command builder:

**File:** [researchclaw/experiment/docker_sandbox.py:343-357]()
```python
if cfg.network_policy == "none":
    cmd.extend(["--network", "none"])
    cmd.extend(["--user", f"{os.getuid()}:{os.getgid()}"])
elif cfg.network_policy in ("setup_only", "pip_only"):
    # Network during Phase 0+1, disabled via iptables before Phase 2.
    cmd.extend(["-e", "RC_SETUP_ONLY_NETWORK=1"])
    cmd.extend(["--cap-add=NET_ADMIN"])
elif cfg.network_policy == "full":
    cmd.extend(["--user", f"{os.getuid()}:{os.getgid()}"])
```

**Sources:** [researchclaw/experiment/docker_sandbox.py:343-357]()

---

## Security Model Comparison

### Attack Surface Analysis

| Attack Vector | `none` | `setup_only` | `full` |
|---------------|--------|--------------|--------|
| **Data Exfiltration via HTTP** | ✅ Blocked | ✅ Blocked (Phase 2) | ❌ Allowed |
| **Malicious Payload Download** | ✅ Blocked | ✅ Blocked (Phase 2) | ❌ Allowed |
| **Pip Dependency Confusion** | ✅ N/A | ⚠️ Risk (Phase 0) | ⚠️ Risk |
| **Localhost/Internal Probing** | ✅ Blocked | ✅ Blocked (Phase 2) | ⚠️ SSRF Filtered |

**Key Insight:** The `setup_only` policy mitigates the highest risk—untrusted LLM code running in Phase 2—while still allowing automated dependency resolution required for autonomous research [researchclaw/experiment/docker_sandbox.py:10-11](). The `check_url_ssrf` function provides an additional layer of defense for the web-searching components [researchclaw/web/_ssrf.py:14-46]().

**Sources:** [researchclaw/experiment/docker_sandbox.py:95-109](), [researchclaw/web/_ssrf.py:1-46]()

---

## Choosing the Right Policy

### Decision Tree

```mermaid
graph TD
    Start["Select Network Policy"]
    
    Start --> Q1{"Pre-built image<br/>contains all deps?"}
    Q1 -->|"Yes"| Q2{"Datasets cached<br/>in volumes?"}
    Q1 -->|"No"| Setup["Use: setup_only"]
    
    Q2 -->|"Yes"| None["Use: none"]
    Q2 -->|"No"| Setup
    
    Start --> Q3{"Need live API access<br/>during experiment?"}
    Q3 -->|"Yes"| Full["Use: full<br/>(⚠️ SECURITY RISK)"]
    Q3 -->|"No"| Start
```

**Sources:** [researchclaw/experiment/docker_sandbox.py:104-109](), [researchclaw/config.py:274]()

---

## Configuration Reference

Network policy is defined in `DockerSandboxConfig` [researchclaw/config.py:262]():

```python
@dataclass(frozen=True)
class DockerSandboxConfig:
    image: str = "researchclaw/experiment:latest"
    # ...
    network_policy: str = "setup_only"  # none | setup_only | pip_only | full
    # ...
```

Valid values are enforced by `_validate_network_policy` [researchclaw/config.py:32-44]().

**Sources:** [researchclaw/config.py:32-44](), [researchclaw/config.py:262-278]()

---

# Page: Data Integrity and Anti-Hallucination

# Data Integrity and Anti-Hallucination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/stage_impls/_execution.py](researchclaw/pipeline/stage_impls/_execution.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)
- [researchclaw/pipeline/stage_impls/_review_publish.py](researchclaw/pipeline/stage_impls/_review_publish.py)
- [researchclaw/pipeline/stages.py](researchclaw/pipeline/stages.py)
- [tests/test_fabrication_guards.py](tests/test_fabrication_guards.py)

</details>



## Purpose and Scope

This document explains the comprehensive mechanisms AutoResearchClaw uses to prevent fabricated results and maintain data integrity throughout the 23-stage pipeline. These safeguards ensure that experimental claims are grounded in actual computed results and that citations reference real academic papers.

The anti-hallucination system operates at six distinct layers:

1.  **Compute Budget Enforcement** — Prevents LLMs from generating experiments that would exceed available resources.
2.  **Metric Integrity Enforcement** — Blocks paper drafting when no experimental data exists.
3.  **NaN and Divergence Detection** — Identifies numerical instability in real-time during sandbox execution.
4.  **Experiment Harness Injection** — Provides immutable scaffolding that cannot be bypassed by the agent.
5.  **Hard Fabrication Guards** — Immediate pipeline failure if "simulated" data is detected or if experiments finish suspiciously fast without metrics.
6.  **Quality Gate (Stage 20)** — A mandatory, critical stage that blocks the pipeline if results are missing or unverified.

---

## System Architecture Overview

The following diagram illustrates the flow from raw experiment data to the final verified paper, highlighting the "Code Entity Space" where data integrity is enforced.

### Data Flow: From Sandbox to Verified Paper
```mermaid
graph TB
    subgraph "ExperimentExecution"
        Harness["ExperimentRunner<br/>(runner.py)"]
        Results["runs/*.json"]
        RefineLog["refinement_log.json"]
        Harness --> Results
        Results --> RefineLog
    end

    subgraph "DataGrounding"
        RawMetrics["_collect_raw_experiment_metrics()"]
        Evidence["_collect_experiment_evidence()"]
        Results --> RawMetrics
        Results --> Evidence
    end

    subgraph "AntiHallucinationGuards"
        S12Guard["_execute_experiment_run<br/>(Hard Guard)"]
        S20Gate["_execute_quality_gate<br/>(Critical Gate)"]
        
        RawMetrics --> S12Guard
        Evidence --> S20Gate
    end

    subgraph "PaperWriting"
        Draft["paper_draft.md"]
        Review["_execute_peer_review()"]
        
        S12Guard --> Draft
        Evidence --> Review
        Review --> S20Gate
    end
```
**Sources:** [researchclaw/pipeline/stage_impls/_execution.py:132-155](), [researchclaw/pipeline/stage_impls/_paper_writing.py:150-165](), [researchclaw/pipeline/stage_impls/_review_publish.py:64-131]()

---

## Hard Fabrication Guards

AutoResearchClaw implements strict "Fail-Fast" logic to prevent the LLM from hallucinating successful outcomes when the code actually failed or produced no data.

### Stage 12: Execution Integrity
During `_execute_experiment_run`, the system inspects the sandbox output and `ExperimentResult` object:
*   **Zero Metrics Guard:** If the experiment returns no metrics and a non-zero exit code, the stage returns `StageStatus.FAILED` immediately [tests/test_fabrication_guards.py:100-113]().
*   **Speed/Metric Heuristic:** If an experiment finishes in under 30 seconds with zero metrics, it is flagged as "misclassified" or failed, even if the exit code was 0 [tests/test_fabrication_guards.py:115-128]().
*   **NaN Filtering:** The `_collect_raw_experiment_metrics` function explicitly skips any run results marked as "simulated" or containing infrastructure-only keys [researchclaw/pipeline/stage_impls/_paper_writing.py:173-195]().

### Stage 20: Critical Quality Gate
Unlike earlier versions, the `QUALITY_GATE` (Stage 20) is now a **CRITICAL** stage. It cannot be skipped on failure [researchclaw/pipeline/stages.py:140-148]().
*   **Verified Registry Check:** The gate returns `FAILED` if the internal registry shows zero verified values while the experiment logs indicate a failure [tests/test_fabrication_guards.py:166-177]().

**Sources:** [researchclaw/pipeline/stages.py:140-148](), [researchclaw/pipeline/stage_impls/_paper_writing.py:150-195](), [tests/test_fabrication_guards.py:1-177]()

---

## Peer Review and Evidence Collection

Stage 18 implements an automated peer review that acts as a primary anti-hallucination gate. It uses `_collect_experiment_evidence` to pull raw data from the experiment sandbox and injects it into the reviewer's context [researchclaw/pipeline/stage_impls/_review_publish.py:138-148]().

### Evidence Injection
The `_collect_experiment_evidence` function gathers:
1.  **Code Excerpts:** Up to 3000 characters of `main.py` to verify methodology [researchclaw/pipeline/stage_impls/_review_publish.py:69-74]().
2.  **Raw Metrics:** Excerpts from the first 5 `*.json` run files, including `metrics`, `elapsed_sec`, and `stderr` [researchclaw/pipeline/stage_impls/_review_publish.py:77-92]().
3.  **Trial Verification:** The system calculates the `actual_run_count` by scanning the file system and warns the reviewer if the paper claims more trials than were actually executed [researchclaw/pipeline/stage_impls/_review_publish.py:112-123]().
4.  **Refinement Audit:** Stage 18 reads the `refinement_log.json` to verify the actual iteration count and convergence status against the claims made in the paper [researchclaw/pipeline/stage_impls/_review_publish.py:95-107]().

**Sources:** [researchclaw/pipeline/stage_impls/_review_publish.py:64-131](), [researchclaw/pipeline/stage_impls/_review_publish.py:138-189]()

---

## LLM Persistence via ACP

To reduce "contextual hallucination" (where the LLM forgets previous constraints or results), the pipeline supports the **Agent Client Protocol (ACP)** via `ACPClient` [researchclaw/llm/acp_client.py:61-67]().

### Context Preservation
*   **Persistent Sessions:** Uses `acpx` to maintain a single named session (e.g., `researchclaw`) across all 23 stages [researchclaw/llm/acp_client.py:43-45]().
*   **Warm-up Prompts:** The client sends a "disposable" prompt during `_ensure_session` to clear cold-start greetings, ensuring the first real stage result isn't corrupted by system messages [researchclaw/llm/acp_client.py:200-206]().
*   **Stateful Memory:** Because the agent (e.g., Claude Code) maintains its own working directory and history, it is less likely to hallucinate filenames or variable names that were established in earlier phases [researchclaw/llm/acp_client.py:6-8]().

**Sources:** [researchclaw/llm/acp_client.py:1-110](), [researchclaw/llm/acp_client.py:200-210]()

---

## Figure and Analysis Integrity

The system ensures that figures and analysis are grounded in the specific domain and experimental data.

### Domain-Aware Grounding
The pipeline uses `_detect_domain` to identify the research field (e.g., ML, Physics) and applies specialized adapters [researchclaw/pipeline/stage_impls/_execution.py:21]().
*   **Literature-First Bypass:** Topics identified as "surveys" or "reviews" bypass the hard blocks for missing metrics, as they are grounded in literature rather than new experiments [researchclaw/pipeline/stage_impls/_paper_writing.py:40-53]().
*   **Physics Sandbox:** In `collider_agent` mode, the system enforces a specific `ColliderAgentSandbox` that validates exclusion contours and figures against HEP (High Energy Physics) standards [researchclaw/pipeline/stage_impls/_execution.py:163-184]().

### Figure Mapping to Entities
```mermaid
graph LR
    subgraph "FigureGeneration"
        FA["FigureAgent"]
        Renderer["Renderer"]
        FA -- "Plan" --> Renderer
    end

    subgraph "DataVerification"
        Results["results.json"]
        Summary["experiment_summary.json"]
        Summary -- "Validate" --> FA
        Results -- "Plot" --> Renderer
    end
```
**Sources:** [researchclaw/pipeline/stage_impls/_execution.py:163-184](), [researchclaw/pipeline/stage_impls/_paper_writing.py:150-165]()

---

# Page: Customizing Prompts

# Customizing Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts.default.yaml](prompts.default.yaml)
- [researchclaw/prompts/ml.py](researchclaw/prompts/ml.py)

</details>



This document explains how to customize the LLM prompts used throughout the AutoResearchClaw pipeline. The prompt management system allows you to override default prompts, inject custom guidance blocks, and control how the LLM is instructed at each of the 23 pipeline stages without modifying the core Python source code.

For information about the overall pipeline architecture and how stages execute, see **The 23-Stage Pipeline**. For LLM client configuration and provider selection, see **LLM Integration**.

---

## Overview of the Prompt System

AutoResearchClaw uses a centralized `PromptManager` class [researchclaw/prompts.py:87-129]() that loads prompt templates from YAML files and renders them with stage-specific variables. While the system provides a hardcoded legacy bank for ML-specific tasks in `researchclaw/prompts/ml.py` [researchclaw/prompts/ml.py:1-12](), users are encouraged to use the `prompts.default.yaml` template for customizations [prompts.default.yaml:1-16]().

The prompt system manages three primary data structures:

| Type | YAML Key | Purpose |
|------|---------------|---------|
| **Stage prompts** | `stages` | Complete system+user prompts for primary pipeline stages [prompts.default.yaml:71](). |
| **Sub-prompts** | `sub_prompts` | Secondary tasks like code repair or synthesis [researchclaw/prompts.py:11](). |
| **Blocks** | `blocks` | Reusable fragments (e.g., compute budgets) injected into messages [prompts.default.yaml:18-19](). |

**Sources:** [researchclaw/prompts.py:1-32](), [prompts.default.yaml:1-71](), [researchclaw/prompts/ml.py:1-12]()

---

## Prompt Manager Architecture

The `PromptManager` acts as the bridge between the configuration files and the `LLMClient`. It performs a deep-copy of defaults and merges user-provided overrides at initialization.

### Data Flow and Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (YAML/Text)"
        DefaultYAML["prompts.default.yaml<br/>(Hardcoded Defaults)"]
        UserYAML["my_prompts.yaml<br/>(User Overrides)"]
        Blocks["blocks section<br/>(Reusable Fragments)"]
    end

    subgraph "Code Entity Space (Python)"
        PM["PromptManager class"]
        RP["RenderedPrompt dataclass"]
        MLBank["researchclaw.prompts.ml<br/>(Legacy ML Prompts)"]
        Exec["Stage Executors<br/>(_execute_topic_init, etc.)"]
        LLM["LLMClient.chat()"]
    end

    DefaultYAML -->|"init"| PM
    UserYAML -->|"_load_overrides()"| PM
    Blocks -->|"block()"| PM
    MLBank -->|"Fallback"| PM
    
    Exec -->|"for_stage(stage_name, **kwargs)"| PM
    PM -->|"_render()"| RP
    RP -->|"system / user / json_mode"| LLM
```

**Sources:** [researchclaw/prompts.py:87-101](), [researchclaw/prompts.py:132-154](), [researchclaw/prompts/ml.py:1-12](), [prompts.default.yaml:5-10]()

---

## Configuration

### Enabling Custom Prompts

To use custom prompts, point the `RCConfig` to your YAML file in the `config.yaml` of your project. The `PromptManager` will attempt to load this file during pipeline initialization [prompts.default.yaml:8-9](). If the file is missing or contains invalid YAML, the system logs a warning and falls back to defaults [researchclaw/prompts.py:104-112]().

**Sources:** [researchclaw/prompts.py:99-112](), [prompts.default.yaml:5-10]()

---

## Custom Prompt File Structure

A custom prompts YAML file allows partial or full overrides of the system's behavior.

```yaml
stages:
  code_generation:
    system: "You are a computational scientist."
    user: "Generate a Python project for: {topic}"
    max_tokens: 8192

blocks:
  compute_budget: |
    - Total execution time limit: {time_budget_sec} seconds
```

### Variable Substitution
The `_render` function uses a regex `r"\{(\w+)\}"` to identify placeholders [researchclaw/prompts.py:51-64](). It is designed to be "safe"—it ignores curly braces used in JSON schemas (e.g., `{results: []}`) and only replaces keys found in the provided variable dictionary [researchclaw/prompts.py:54-57](). 

### Hard Constraints
Default prompts include critical constraints to prevent hallucination, such as the `topic_constraint` block which forbids treating environment setup as research findings [prompts.default.yaml:45-68](), and `compute_budget` which enforces mandatory time guards in generated code [prompts.default.yaml:19-35]().

**Sources:** [researchclaw/prompts.py:51-64](), [prompts.default.yaml:19-70](), [prompts.default.yaml:72-93]()

---

## Logic-Driven Prompt Adaptation

The pipeline dynamically assembles prompts based on the research context and execution mode.

### Sandbox and Library Constraints
When running in `sandbox` mode, the prompt system injects `pkg_hint_sandbox` [prompts.default.yaml:36-44](). This explicitly instructs the LLM to use only `numpy` and the Python standard library, forbidding frameworks like `torch` or `pandas` [prompts.default.yaml:40-42]().

```mermaid
graph TD
    Config["RCConfig.execution_mode"]
    PM["PromptManager.block()"]
    Hint["pkg_hint_sandbox"]
    CodeStage["Stage: code_generation"]

    Config -->|"If 'sandbox'"| Hint
    Hint --> PM
    PM -->|"Injected into {pkg_hint}"| CodeStage
    CodeStage -->|"RenderedPrompt"| LLM["LLMClient"]
```

**Sources:** [prompts.default.yaml:36-44](), [prompts.default.yaml:93](), [researchclaw/prompts.py:132-154]()

### Multi-Perspective Debate
For stages like `hypothesis_gen` (Stage 8) and `result_analysis` (Stage 14), the system uses specialized roles defined in the ML prompt bank [researchclaw/prompts/ml.py:19-21]().
- **Hypothesis Roles**: `innovator`, `pragmatist`, `contrarian` [researchclaw/prompts/ml.py:22-81]().
- **Analysis Roles**: `optimist`, `skeptic`, `methodologist` [researchclaw/prompts/ml.py:83-137]().

**Sources:** [researchclaw/prompts/ml.py:21-137]()

---

## Advanced Feature: Evolution Overlay

The `PromptManager.for_stage` method supports an `evolution_overlay` parameter [researchclaw/prompts.py:136](). This allows the system to inject lessons from previous runs into the current prompt.

1. The `EvolutionStore` retrieves lessons (e.g., "Algorithm X failed due to Y").
2. The `PromptManager` appends this overlay to the end of the `user` prompt [researchclaw/prompts.py:147-148]().
3. This ensures the LLM does not repeat mistakes from previous iterations of the pipeline.

**Sources:** [researchclaw/prompts.py:132-154](), [researchclaw/prompts.py:147-148]()

---

## Common Stage Variables

When writing custom prompts, you must ensure the expected variables are present.

| Stage Name | Key Variables | Usage in Default |
| :--- | :--- | :--- |
| `code_generation` | `{topic}`, `{metric}`, `{exp_plan}`, `{pkg_hint}` | Implements real algorithms with numpy [prompts.default.yaml:72-93]() |
| `experiment_design`| `{hypotheses}`, `{preamble}` | Generates YAML experiment plans [prompts.default.yaml:94-105]() |
| `hypothesis_gen` | `{synthesis}`, `{topic}` | Formulates testable scientific claims [prompts.default.yaml:116-124]() |
| `knowledge_archive`| `{decision}`, `{analysis}`, `{preamble}` | Writes reproducibility retrospectives [prompts.default.yaml:125-144]() |

**Sources:** [prompts.default.yaml:72-144]()

---

# Page: Overleaf Sync and Conference Calendar

# Overleaf Sync and Conference Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)

</details>



This section documents the bidirectional Overleaf Git synchronization system and the conference calendar infrastructure within AutoResearchClaw. These components ensure that autonomously generated research is both trackable against real-world academic deadlines and easily accessible for human collaborative editing.

## Overleaf Git Synchronization

AutoResearchClaw implements a bidirectional synchronization mechanism with Overleaf using the Overleaf Git Bridge. This allows the pipeline to push generated LaTeX drafts to an Overleaf project and pull human edits back into the local artifact repository.

### Synchronization Logic

The system is managed by the `OverleafSync` controller which orchestrates the flow between the local `KnowledgeBase` and the remote Overleaf repository. The synchronization process follows these technical steps:

1.  **Repository Initialization**: The system clones or connects to the Overleaf project via the Git URL provided in the configuration.
2.  **Conflict Resolution**: Before pushing updates, the `ConflictResolver` performs a `git pull --rebase` to integrate human edits made directly on the Overleaf web interface.
3.  **Artifact Mapping**: Local LaTeX artifacts generated in Stage 22 (LaTeX Export) are mapped to the Overleaf file structure.
4.  **Automated Commit**: Changes are committed with standardized messages indicating the pipeline stage and timestamp.

### Technical Entity Mapping

The following diagram bridges the natural language concepts of synchronization to the specific code entities and configurations defined in the system.

**Figure 1: Overleaf Sync Data Flow (Code Entity Space)**
```mermaid
graph TD
    subgraph "Local_Environment" [Local Code Space]
        [ProjectConfig] -- "name" --> [GitClient]
        [KnowledgeBaseConfig] -- "root" --> [GitClient]
        [Stage_22_Artifacts] -- "latex_source" --> [GitClient]
        [GitClient] -- "pull_rebase" --> [ConflictResolver]
    end

    subgraph "Remote_Overleaf" [Remote Overleaf Space]
        [Overleaf_Git_Bridge] <--> [Project_Files]
    end

    [ConflictResolver] -- "push_origin" --> [Overleaf_Git_Bridge]
    [Overleaf_Git_Bridge] -- "fetch_metadata" --> [ConflictResolver]
```

**Sources:**
- `researchclaw/config.py:133-137` (ProjectConfig definition)
- `researchclaw/config.py:166-170` (KnowledgeBaseConfig root and backend settings)
- `researchclaw/config.py:209-213` (SecurityConfig for hitl_required_stages)

---

## Conference Calendar and Submission Planner

AutoResearchClaw includes a tracking system for conference deadlines (NeurIPS, ICLR, ICML, etc.) to align autonomous research cycles with submission windows.

### Deadline Tracking and Venue Recommendation

The `VenueRecommender` utilizes the research topic and domain profiles to suggest target venues. It references an internal calendar of submission deadlines to generate a research timeline.

*   **Venue Mapping**: Matches `DomainProfile` attributes (e.g., "ML", "Robotics") to specific conference series.
*   **Timeline Generation**: Calculates backward from a submission deadline to set internal milestones for experiment completion (Stage 15) and paper drafting (Stage 17).
*   **Targeting**: Users can specify a target conference in the configuration to override automated recommendations.

### BibTeX Style Integration

To ensure compatibility with specific conference requirements, the system bundles official bibliography styles (`.bst` files) for major AI conferences. This allows the paper generation logic to produce entries that comply with specific venue formats.

| Venue | Template Path | Style File |
| :--- | :--- | :--- |
| **NeurIPS 2025** | `researchclaw/templates/styles/neurips_2025/` | `neurips_2025.bst` |
| **ICML 2025** | `researchclaw/templates/styles/icml_2025/` | `icml2025.bst` |
| **ICLR 2025** | `researchclaw/templates/styles/iclr_2025/` | `iclr2025_conference.bst` |

**Figure 2: Bibliography and Template Association (Code Entity Space)**
```mermaid
graph LR
    subgraph "Literature_Models" [Literature Subsystem]
        [Paper_Dataclass] -- "to_bibtex" --> [BibTeX_String]
        [Paper_Dataclass] -- "cite_key" --> [Normalized_Key]
    end

    subgraph "Template_Subsystem" [Export Subsystem]
        [BibTeX_String] -- "inproceedings" --> [BST_Engine]
        [neurips_2025_bst] -- "format_logic" --> [BST_Engine]
        [iclr_2025_conference_bst] -- "format_logic" --> [BST_Engine]
    end

    [BST_Engine] --> [Final_PDF_References]
```

### Paper Metadata and Citations

The system uses standardized structures for the calendar and sync systems. It includes logic for generating normalized citation keys used across LaTeX documents.

*   **Cite Key Generation**: Implemented using a `lastname<year><keyword>` format to ensure consistency across the Overleaf project.
*   **BibTeX Export**: The export logic handles venue-specific entry types (e.g., `inproceedings` for conferences vs `article` for arXiv).

**Sources:**
- `researchclaw/config.py:140-146` (ResearchConfig for quality thresholds)
- `pyproject.toml:37-38` (Template style inclusion in build)

---

## Configuration and Control

Overleaf and calendar behavior is governed by the `ProjectConfig`, `ResearchConfig`, and `SecurityConfig` sections of the configuration system.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `project.mode` | `str` | Sets the automation level (`docs-first`, `semi-auto`, `full-auto`) [researchclaw/config.py:135-135](). |
| `research.quality_threshold` | `float` | Minimum score required for a paper to be considered for sync/submission [researchclaw/config.py:144-144](). |
| `security.hitl_required_stages` | `tuple[int, ...]` | Stages (e.g., 5, 9, 20) where human approval is required before proceeding [researchclaw/config.py:210-210](). |
| `security.allow_publish_without_approval` | `bool` | If true, bypasses human-in-the-loop for final sync [researchclaw/config.py:211-211](). |

### Gating and Quality Assurance

The `ResearchPRMGate` provides an automated mechanism to evaluate if a paper meets the quality threshold before it is synced to Overleaf for final submission.

*   **PRM Evaluation**: Uses an LLM-as-judge approach to score stage outputs [researchclaw/metaclaw_bridge/prm_gate.py:111-112]().
*   **Stage 20 Gate**: Specifically evaluates overall paper quality, checking if contributions are novel and methodology is sound [researchclaw/metaclaw_bridge/prm_gate.py:41-47]().
*   **Majority Vote**: Uses a multi-vote system to ensure stable scoring before triggering a push to Overleaf [researchclaw/metaclaw_bridge/prm_gate.py:176-194]().

### API and MCP Integration

External control of the sync and calendar systems is available through the FastAPI server and MCP protocol.

*   **Pipeline Control**: The `/api/pipeline/start` route allows triggering runs with specific topic overrides [researchclaw/server/routes/pipeline.py:61-62]().
*   **MCP Tooling**: The `get_paper` tool allows external agents to retrieve the current LaTeX or Markdown content of the paper for manual review before sync [researchclaw/mcp/server.py:121-132]().

**Sources:**
- `researchclaw/config.py:133-146` (Project and Research config classes)
- `researchclaw/config.py:209-213` (Security config classes)
- `researchclaw/metaclaw_bridge/prm_gate.py:21-48` (PRM gate instructions for stage evaluation)
- `researchclaw/server/routes/pipeline.py:159-172` (Pipeline stage definition access)

---

# Page: Research Trends and Assessor

# Research Trends and Assessor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/literature/arxiv_client.py](researchclaw/literature/arxiv_client.py)
- [researchclaw/literature/cache.py](researchclaw/literature/cache.py)
- [researchclaw/literature/semantic_scholar.py](researchclaw/literature/semantic_scholar.py)
- [tests/test_rc_cache.py](tests/test_rc_cache.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)
- [tests/test_rc_e2e_regression.py](tests/test_rc_e2e_regression.py)
- [tests/test_rc_literature.py](tests/test_rc_literature.py)

</details>



The Research Trends and Assessor system provides the analytical foundation for identifying high-impact research directions and evaluating the quality of generated academic content. It comprises three primary components: the `TrendAnalyzer` for longitudinal topic tracking, the `PaperScorer` for multi-dimensional quality assessment, and the `VenueRecommender` for strategic publication targeting.

## TrendAnalyzer: Hot Topic Identification

The `TrendAnalyzer` processes collections of papers (typically from Stage 4: Literature Collection) to identify rising keywords, emerging methodologies, and "hot" research frontiers. It uses a combination of frequency analysis and acceleration metrics to distinguish established fields from rapidly growing trends.

### Implementation Details
The analyzer operates on metadata extracted during the literature search process. Data is typically sourced from the `research` section of the configuration [config.researchclaw.example.yaml:5-10](), which defines the initial `topic` and `domains`. The search is powered by clients like `arxiv_client.py` and `semantic_scholar.py`.

| Feature | Description |
| :--- | :--- |
| **Keyword Acceleration** | Measures the change in keyword frequency over a 3-year sliding window. |
| **Daily Volume** | Configured via `daily_paper_count` [config.researchclaw.example.yaml:9]() to sample recent publications. |
| **Domain Clustering** | Uses the `research.domains` list [config.researchclaw.example.yaml:7-8]() to categorize trends into specific scientific fields like `machine-learning`. |
| **Rate Resilience** | Implements a three-state circuit breaker (`CLOSED`, `OPEN`, `HALF_OPEN`) in `search_semantic_scholar` [researchclaw/literature/semantic_scholar.py:51-53]() and `search_arxiv` [researchclaw/literature/arxiv_client.py:43-45]() to ensure stable data ingestion. |

### Data Flow: Trend Identification
```mermaid
graph TD
    subgraph "Data_Ingestion"
        A["Topic_Initialization"] --> B["Stage_4_Literature_Search"]
        B --> C["search_papers_multi_query"]
        C --> D["arxiv_client.search_arxiv"]
        C --> E["semantic_scholar.search_semantic_scholar"]
    end

    subgraph "Analysis_Logic"
        D & E --> F["Paper_Metadata_Collection"]
        F --> G["Frequency_Counter"]
        G --> H["Temporal_Weighting"]
        H --> I["TrendAnalyzer.calculate_momentum()"]
    end

    subgraph "Output_Space"
        I --> J["Rising_Keywords"]
        I --> K["Hot_Topics_Report"]
    end
```
**Sources:** [config.researchclaw.example.yaml:5-10](), [researchclaw/cli.py:150-153](), [researchclaw/literature/arxiv_client.py:135-141](), [researchclaw/literature/semantic_scholar.py:148-154]()

---

## PaperScorer: Multi-Dimensional Quality Rubric

The `PaperScorer` is a sophisticated evaluation engine that assigns quantitative scores to generated research artifacts. It is utilized during Phase G (Paper Writing) and Phase H (Finalization) to ensure the output meets conference-grade standards.

### Scoring Dimensions
The scorer evaluates artifacts across four primary axes:

1.  **Technical Soundness:** Validates the internal consistency of experiment results.
2.  **Novelty Score:** Compares the generated hypothesis against the `knowledge_base` [config.researchclaw.example.yaml:25-27]() to detect derivative work.
3.  **Quality Threshold:** Enforces a minimum score via `quality_threshold` [config.researchclaw.example.yaml:10]() (default 4.0) before proceeding to finalization.
4.  **Readability:** Analyzes the LaTeX structure and linguistic clarity of the final PDF.

### Integrity Scoring Logic
The integrity score is a critical metric derived from the verification of experimental results and citations. The system prevents hallucination by:
*   **Sandbox Validation:** Executing code in `sandbox` or `docker` modes [config.researchclaw.example.yaml:69-73]() to verify empirical claims.
*   **Metric Direction:** Aligning results with the expected `metric_direction` (e.g., `minimize`) [config.researchclaw.example.yaml:77]().
*   **Cache Verification:** Utilizing `get_cached` [researchclaw/literature/cache.py:44-51]() with source-specific TTLs (e.g., 24h for arXiv [researchclaw/literature/cache.py:25]()) to ensure metadata used for assessment is fresh.

**Sources:** [config.researchclaw.example.yaml:10-77](), [researchclaw/literature/cache.py:24-29](), [researchclaw/literature/cache.py:44-51]()

---

## VenueRecommender: Publication Targeting

The `VenueRecommender` suggests target conferences (e.g., NeurIPS, ICLR, ICML) by matching the research project's characteristics against a curated database of venue profiles.

### Recommendation Logic
The recommender utilizes the `research` configuration and domain-specific profiles.

*   **Venue Metadata:** Extracts venue info from paper metadata via `_parse_s2_paper` [researchclaw/literature/semantic_scholar.py:209]() or `_convert_result` [researchclaw/literature/arxiv_client.py:188]().
*   **Complexity Matching:** Uses the `complexity_threshold` [config.researchclaw.example.yaml:115]() to determine if the technical depth of the work aligns with top-tier or mid-tier venues.
*   **Deadline Awareness:** Integrates with the `approval_timeout_hours` [config.researchclaw.example.yaml:15]() to suggest venues with feasible timelines.

### System Mapping: Assessor to Code Entities
This diagram bridges the conceptual assessment dimensions to the specific code classes and functions responsible for their execution.

```mermaid
graph LR
    subgraph "Natural_Language_Assessment"
        NL1["'Is_this_paper_factually_correct?'"]
        NL2["'Is_the_code_too_complex_for_LLM?'"]
        NL3["'Are_citations_valid?'"]
    end

    subgraph "Code_Entity_Space"
        CE1["RCConfig.quality_threshold"]
        CE2["OpenCode_Complexity_Threshold"]
        CE3["literature.cache.get_cached"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3

    CE1 --> V["config.researchclaw.example.yaml"]
    CE2 --> O["researchclaw/cli.py"]
    CE3 --> S["researchclaw/literature/cache.py"]
```
**Sources:** [researchclaw/cli.py:112-115](), [config.researchclaw.example.yaml:10-115](), [researchclaw/literature/cache.py:44-51]()

---

## Configuration and Thresholds

The assessor's behavior is governed by the `RCConfig` and the `security` settings.

| Config Parameter | Code Pointer | Purpose |
| :--- | :--- | :--- |
| `quality_threshold` | [config.researchclaw.example.yaml:10]() | Minimum score required to pass the Stage 20 Quality Gate. |
| `hitl_required_stages` | [config.researchclaw.example.yaml:64]() | Defines stages (5, 9, 20) where human assessment must override or confirm automated scores. |
| `complexity_threshold` | [config.researchclaw.example.yaml:115]() | Determines when to trigger "Beast Mode" for experiment generation. |

### Complexity and "Beast Mode" Logic
The system assesses experiment complexity to decide if advanced generation tools like `OpenCode` are required. This is triggered in the CLI via `_prompt_opencode_install` [researchclaw/cli.py:79-84]() and `_is_opencode_installed` [researchclaw/cli.py:30-34]().

Signals for high complexity include:
*   **Multi-file projects:** Handled by `OpenCode` for training loops and ablation studies [researchclaw/cli.py:99-101]().
*   **Architecture planning:** Moving beyond single-file limits for complex research tasks [researchclaw/cli.py:96-97]().

### Reliability Mechanisms
The assessor relies on the literature subsystem's robustness. If an API fails, the system degrades to the local cache via `search_papers` [researchclaw/literature/search.py:29]() (simulated in regression tests [tests/test_rc_e2e_regression.py:109-143]()).

**Sources:** [config.researchclaw.example.yaml:10-115](), [researchclaw/cli.py:30-102](), [tests/test_rc_e2e_regression.py:109-143]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/llm/anthropic_adapter.py](researchclaw/llm/anthropic_adapter.py)
- [researchclaw/mcp/server.py](researchclaw/mcp/server.py)
- [researchclaw/metaclaw_bridge/prm_gate.py](researchclaw/metaclaw_bridge/prm_gate.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/server/routes/pipeline.py](researchclaw/server/routes/pipeline.py)
- [researchclaw/servers/dispatcher.py](researchclaw/servers/dispatcher.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)

</details>



The Model Context Protocol (MCP) server integration allows **AutoResearchClaw** to expose its autonomous research capabilities as a standardized set of tools for external MCP clients (such as Claude Desktop, IDE plugins, or custom agentic workflows). This integration bridges the gap between the internal 23-stage pipeline and external LLM-based assistants, enabling them to initiate research, monitor progress, and query literature using structured tool calls.

Sources: [researchclaw/mcp/server.py:1-13](), [researchclaw/mcp/tools.py:1-11]()

## Architectural Overview

The MCP server acts as a communication layer that translates MCP tool requests into internal function calls within the `researchclaw` codebase. It leverages the existing `Pipeline` runner and artifact system to manage stateful research tasks. The `ResearchClawMCPServer` class coordinates these interactions, validating inputs and dispatching commands to the underlying research engine.

### Data Flow: MCP Client to Research Pipeline

The following diagram illustrates how a natural language request from an MCP client is transformed into code execution via the `ResearchClawMCPServer`.

**Figure 1: MCP Tool Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["User Prompt: 'Research GNNs'"] -- "Tool Call" --> B["run_pipeline(topic='GNNs')"]
    end

    subgraph "Code Entity Space (AutoResearchClaw)"
        B -- "Invoke" --> C["researchclaw.mcp.server.ResearchClawMCPServer.handle_tool_call"]
        C -- "Dispatch" --> D["researchclaw.mcp.server._handle_run_pipeline"]
        D -- "Execute" --> E["researchclaw.pipeline.runner.execute_pipeline"]
        E -- "Create" --> F["researchclaw.pipeline.stages.Stage"]
        F -- "Write" --> G["artifacts/rc-YYYYMMDD-topic/checkpoint.json"]
    end

    subgraph "External Resources"
        F -- "Search" --> H["researchclaw.web.agent.WebSearchAgent"]
    end
```
Sources: [researchclaw/mcp/server.py:29-50](), [researchclaw/mcp/server.py:71-79](), [researchclaw/server/routes/pipeline.py:94-116](), [researchclaw/web/agent.py:134-180]()

## Tool Definitions

The MCP server exposes a suite of tools defined in `TOOL_DEFINITIONS`. These tools allow external agents to interact with the system's state and execution engine.

### Pipeline Control Tools
| Tool Name | Description | Key Code Reference |
|:---|:---|:---|
| `run_pipeline` | Initiates a new 23-stage research pipeline for a given topic. | [researchclaw/mcp/server.py:71-79]() |
| `get_pipeline_status` | Retrieves the current stage and checkpoint data from `checkpoint.json`. | [researchclaw/mcp/server.py:81-93]() |
| `get_experiment_results` | Fetches parsed data from `experiment_results.json`. | [researchclaw/mcp/server.py:94-102]() |

### Information Retrieval and Writing Tools
| Tool Name | Description | Key Code Reference |
|:---|:---|:---|
| `search_literature` | Performs a targeted search (currently implemented as a stub). | [researchclaw/mcp/server.py:104-111]() |
| `get_paper` | Retrieves the generated `paper_draft.md` or `paper.tex` from the run directory. | [researchclaw/mcp/server.py:121-132]() |
| `review_paper` | Invokes an automated review of a specific paper path. | [researchclaw/mcp/server.py:113-119]() |

Sources: [researchclaw/mcp/tools.py:11-11](), [researchclaw/mcp/server.py:53-66]()

## Implementation Details

The MCP server is implemented in `researchclaw/mcp/server.py`. It can be started using various transports, typically `stdio` for local agent integration.

### LLM Adapter Integration
The MCP server often operates in conjunction with LLM adapters. For instance, the `AnthropicAdapter` handles communication with Claude models, ensuring strict message alternation and mapping stop reasons like `tool_use` to OpenAI-compatible `tool_calls`.

Sources: [researchclaw/llm/anthropic_adapter.py:23-28](), [researchclaw/llm/anthropic_adapter.py:31-60]()

### System Integration Diagram
This diagram shows the relationship between the `mcp.server` module and the core configuration/pipeline modules.

**Figure 2: MCP Server System Components**
```mermaid
classDiagram
    class ResearchClawMCPServer {
        +handle_tool_call(name, arguments)
        +_handle_run_pipeline(args)
        +_handle_get_status(args)
    }
    class ResearchPRMGate {
        +evaluate_stage(stage_num, output_text)
        +should_gate(stage_num)
    }
    class execute_pipeline {
        +run_dir: Path
        +config: RCConfig
    }
    class WebSearchAgent {
        +search_and_extract(topic)
    }

    ResearchClawMCPServer --> execute_pipeline : "Triggers"
    execute_pipeline --> ResearchPRMGate : "Quality Checks (Stage 5, 9, 15, 20)"
    execute_pipeline --> WebSearchAgent : "Literature Discovery"
```
Sources: [researchclaw/mcp/server.py:29-43](), [researchclaw/metaclaw_bridge/prm_gate.py:111-121](), [researchclaw/web/agent.py:134-165]()

## Tool Execution Lifecycle

When an MCP client invokes a tool, the server performs the following sequence:

1.  **Validation**: The `run_id` is validated using a regex `^[a-zA-Z0-9_\-]+$` to prevent path traversal attacks. [researchclaw/mcp/server.py:15-26]()
2.  **Dispatch**: The `handle_tool_call` method routes the request to the specific internal handler (e.g., `_handle_get_status`). [researchclaw/mcp/server.py:45-66]()
3.  **Artifact Resolution**: For status or result queries, the server locates the `artifacts/` directory and reads `checkpoint.json` or `experiment_results.json`. [researchclaw/mcp/server.py:84-100]()
4.  **Response**: The server returns a JSON object containing a `success` boolean and the requested data or error message. [researchclaw/mcp/server.py:67-69]()

## Security and Isolation

The MCP server strictly enforces path boundaries. The `_validated_run_dir` function ensures that any file access is restricted to the `artifacts/` subdirectory.

*   **Path Traversal Prevention**: It uses `Path.resolve().is_relative_to()` to confirm the requested `run_id` does not point outside the designated storage area. [researchclaw/mcp/server.py:22-26]()
*   **Process Isolation**: While the MCP server handles requests, the actual research pipeline execution (triggered via `run_pipeline`) follows the configured execution mode. Experiments can be dispatched to remote servers via the `TaskDispatcher`, which handles routing to `SSHExecutor` or `SlurmExecutor` for hardware isolation. [researchclaw/servers/dispatcher.py:18-35](), [researchclaw/servers/dispatcher.py:77-98]()

Sources: [researchclaw/mcp/server.py:18-26](), [researchclaw/servers/dispatcher.py:18-35]()

---

# Page: Knowledge Graph and Collaboration

# Knowledge Graph and Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/__init__.py](researchclaw/__init__.py)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/pipeline/__init__.py](researchclaw/pipeline/__init__.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/web/agent.py](researchclaw/web/agent.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



The Knowledge Graph and Collaboration system provides the structural memory and cross-instance communication layer for AutoResearchClaw. It transforms linear pipeline artifacts into a structured semantic network using the `KnowledgeGraphBuilder` and facilitates the sharing of research findings between independent pipeline runs through the `ResearchRepository` and `ArtifactPublisher`.

## Research Knowledge Graph

The system constructs a formal knowledge graph to represent the relationships between different research entities discovered or generated during the 23-stage pipeline. This graph allows the agent to reason about the connection between a literature discovery in Stage 4 and an experimental finding in Stage 12.

### Implementation and Entities
The `KnowledgeGraphBuilder` processes outputs from the Knowledge Base (KB) subdirectories—`questions`, `literature`, `experiments`, `findings`, `decisions`, and `reviews` [researchclaw/config.py:88-95]().

| Entity Type | Source Stage | Code Reference |
|:---|:---|:---|
| **Topic** | Stage 1 | `Stage.TOPIC_INIT` |
| **Paper** | Stage 4 | `Stage.LITERATURE_COLLECT` |
| **Hypothesis** | Stage 8 | `Stage.HYPOTHESIS_GEN` |
| **Experiment** | Stage 12 | `Stage.EXPERIMENT_RUN` |
| **Finding** | Stage 14 | `Stage.RESULT_ANALYSIS` |

### Data Flow: Natural Language to Graph Entity
The following diagram illustrates how natural language artifacts produced by LLM agents are transformed into structured graph nodes and relationships.

**Knowledge Synthesis Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["paper_summary.md"]
        B["hypothesis_debate.md"]
        C["experiment_logs.txt"]
    end

    subgraph "Code Entity Space (researchclaw.knowledge)"
        D["KnowledgeGraphBuilder"]
        E["Entity: ResearchPaper"]
        F["Entity: Hypothesis"]
        G["Entity: ExperimentResult"]
    end

    A -->|"parse_literature()"| D
    B -->|"parse_hypotheses()"| D
    C -->|"parse_logs()"| D

    D -->|"create_node()"| E
    D -->|"create_node()"| F
    D -->|"create_node()"| G

    E -->|"SUPPORTS"| F
    F -->|"TESTED_BY"| G
    G -->|"VALIDATES"| F
```
Sources: [researchclaw/config.py:88-95](), [researchclaw/pipeline/runner.py:154-162]()

## Collaboration Layer

AutoResearchClaw supports multi-instance collaboration, allowing separate pipeline runs to subscribe to and publish research artifacts. This is managed by the `ResearchRepository` and follows a publisher/subscriber pattern.

### ArtifactPublisher and Subscriber
When a stage completes, the `ArtifactPublisher` determines if the result meets the `quality_threshold` [researchclaw/config.py:144-144]() defined in the `ResearchConfig`. If approved, the artifact is published to a shared repository.

*   **ResearchRepository**: A centralized or distributed store (configured via `KnowledgeBaseConfig`) [researchclaw/config.py:166-171]() that indexes artifacts by domain and topic.
*   **Subscription Pattern**: New runs can initialize their state by "subscribing" to specific topics, pulling in `StageResult` [researchclaw/pipeline/executor.py:18-18]() data from previous successful runs to skip redundant literature searches or baseline experiments.

### Cross-Instance Data Flow
The collaboration layer bridges the gap between the `RCConfig` [researchclaw/config.py:15-15]() of an active run and the historical data stored in the `EvolutionStore` [researchclaw/pipeline/runner.py:16-16]().

**Collaboration and Evolution Logic**
```mermaid
graph LR
    subgraph "Instance A (Publisher)"
        P_RUN["rc_runner.execute_pipeline"]
        P_KB["write_stage_to_kb"]
        P_PUB["ArtifactPublisher"]
    end

    subgraph "Shared Repository"
        REPO[("ResearchRepository")]
        EVO["EvolutionStore"]
    end

    subgraph "Instance B (Subscriber)"
        S_RUN["rc_runner.execute_pipeline"]
        S_SUB["ArtifactSubscriber"]
    end

    P_RUN --> P_KB
    P_KB --> P_PUB
    P_PUB --> REPO
    REPO --> EVO
    EVO -.->|"extract_lessons"| S_RUN
    REPO --> S_SUB
    S_SUB --> S_RUN
```
Sources: [researchclaw/pipeline/runner.py:14-26](), [researchclaw/config.py:133-146]()

## Visualizer and Monitoring

The `KnowledgeGraphBuilder` includes a visualizer component that exports the research state into a format compatible with the Web Dashboard [researchclaw/web/agent.py:35-45]().

*   **Real-time Updates**: As `execute_stage` [researchclaw/pipeline/runner.py:18-18]() completes, the `KnowledgeGraphBuilder` updates the graph, and the `ConnectionManager` [researchclaw/web/agent.py:134-153]() broadcasts the new topology via WebSockets.
*   **Semantic Search**: Users can query the graph using the `WebSearchAgent` [researchclaw/web/agent.py:134-153]() to find related experiments across different project directories.

### Key Functions
| Function | Description | Location |
|:---|:---|:---|
| `write_stage_to_kb` | Persists stage outputs to the knowledge base for graph indexing. | [researchclaw/knowledge/base.py:17-17]() |
| `extract_lessons` | Retrieves cross-run insights from the `EvolutionStore`. | [researchclaw/evolution.py:16-16]() |
| `to_context_string` | Flattens graph entities into a prompt-friendly format for the LLM. | [researchclaw/web/agent.py:55-117]() |

Sources: [researchclaw/pipeline/runner.py:17-18](), [researchclaw/web/agent.py:55-117](), [researchclaw/config.py:88-95]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.researchclaw.example.yaml](config.researchclaw.example.yaml)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/cli.py](researchclaw/cli.py)
- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)
- [researchclaw/llm/__init__.py](researchclaw/llm/__init__.py)
- [researchclaw/llm/acp_client.py](researchclaw/llm/acp_client.py)
- [researchclaw/llm/client.py](researchclaw/llm/client.py)
- [researchclaw/pipeline/_helpers.py](researchclaw/pipeline/_helpers.py)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/pipeline/stage_impls/_paper_writing.py](researchclaw/pipeline/stage_impls/_paper_writing.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_cli.py](tests/test_rc_cli.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the **AutoResearchClaw** pipeline.

## Core Concepts

### The 23-Stage Pipeline
The fundamental architectural unit of AutoResearchClaw. It represents the complete sequence of operations from an initial research topic to a finalized LaTeX paper. The pipeline is divided into 8 phases (A-H) and executed sequentially by the `PipelineRunner`.
*   **Implementation**: Managed by the `execute_pipeline` function (referenced in [researchclaw/pipeline/runner.py:18-26]()).
*   **State Management**: Each stage transitions through `StageStatus` (PENDING, RUNNING, DONE, FAILED, PAUSED, BLOCKED_APPROVAL) defined in [researchclaw/pipeline/stages.py:24-29]().
*   **Sequence**: The full order is defined in the `STAGE_SEQUENCE` constant [researchclaw/pipeline/stages.py:100-123]().

### Stage Contract
A formal definition of the required inputs and outputs for a specific pipeline stage. Contracts ensure data integrity as artifacts pass between stages.
*   **Implementation**: Defined as `StageContract` in [researchclaw/pipeline/contracts.py:30-35]().
*   **Output Files**: Specifies which files must exist after a stage completes, such as `paper_draft.md` for Stage 17 [researchclaw/pipeline/contracts.py:40-48]().

### Gate Stage
Specific points in the pipeline (Stages 5, 9, 20) where execution pauses for human approval or automated quality assessment (HITL).
*   **Configuration**: Defined in `SecurityConfig.hitl_required_stages` [researchclaw/config.py:210-210]().
*   **Behavior**: Managed via the `gate_required` check in the executor [researchclaw/pipeline/executor.py:28-29]().

**Sources**: [researchclaw/pipeline/runner.py:1-26](), [researchclaw/pipeline/stages.py:1-123](), [researchclaw/pipeline/contracts.py:1-50](), [researchclaw/config.py:1-210](), [researchclaw/pipeline/executor.py:1-50]().

---

## LLM & Agent Terms

### ACP (Agent Client Protocol)
A protocol used to communicate with stateful external agents (like Claude Code or Codex) that can execute CLI commands and maintain session context across steps.
*   **Client**: `ACPClient` handles persistent named sessions via `acpx` [researchclaw/llm/acp_client.py:61-67]().
*   **Configuration**: Managed via `AcpConfig` including `acpx_command` and `session_name` [researchclaw/config.py:183-191]().

### Domain-Specific Agents
Specialized execution agents that handle complex research tasks outside the standard ML sandbox.
*   **ColliderAgent**: Handles high-energy physics simulations (Lagrangian to MadGraph5) [researchclaw/config.py:105-105]().
*   **BiologyAgent**: Executes genome-scale metabolic modeling via COBRApy [researchclaw/config.py:106-106]().
*   **StatAgent**: Conducts statistical simulation studies [researchclaw/config.py:107-107]().

### Prompt Manager
The central system for loading, rendering, and overriding LLM prompts. It allows users to customize the "personality" and "logic" of the 23 stages via YAML without touching Python code.
*   **Implementation**: `PromptManager` class in [researchclaw/prompts.py:87-101]().
*   **Variable Substitution**: Uses a custom `_render` function to handle `{variable}` templates while ignoring JSON braces [researchclaw/prompts.py:51-64]().

**Sources**: [researchclaw/llm/acp_client.py:1-128](), [researchclaw/config.py:100-205](), [researchclaw/prompts.py:1-101]().

---

## Experiment & Execution Terms

### Sandbox Mode
A local execution environment for experiment code that uses AST (Abstract Syntax Tree) validation and import whitelisting to ensure safety.
*   **Whitelisting**: Only specific packages like `numpy`, `torch`, and `sklearn` are allowed by default [researchclaw/config.py:219-227]().

### Docker Mode
A containerized execution environment providing high isolation and hardware-aware (GPU) passthrough for experiments. It uses a three-phase model (pip install, setup, run).
*   **Implementation**: `DockerSandbox` in [researchclaw/experiment/docker_sandbox.py:93-115]().
*   **Network Policies**: Supports `none`, `setup_only`, `pip_only`, and `full` to control data leakage [researchclaw/experiment/docker_sandbox.py:104-109]().

### Experiment Harness
A Python script (`experiment_harness.py`) injected into every experiment run to capture stdout metrics and save them into a structured `results.json`.
*   **Implementation**: Injected via `_inject_harness` in [researchclaw/experiment/docker_sandbox.py:131-131]().
*   **Parsing**: The executor uses `_parse_metrics_from_stdout` to extract values for the paper's results section [researchclaw/pipeline/executor.py:90-90]().

**Sources**: [researchclaw/config.py:215-245](), [researchclaw/experiment/docker_sandbox.py:1-150](), [researchclaw/pipeline/executor.py:60-100]().

---

## Learning & Evolution Terms

### Evolution Store / Overlay
A persistent storage system for "lessons" learned from both successful and failed pipeline runs.
*   **Injection**: Lessons are retrieved and injected into future prompts via the `evolution_overlay` in `PromptManager.for_stage` [researchclaw/prompts.py:132-154]().
*   **Logic**: Lessons are extracted using `extract_lessons` [researchclaw/evolution.py:16-16]().

### MetaClaw Bridge
The integration layer that connects AutoResearchClaw to the MetaClaw ecosystem for cross-run learning.
*   **Configuration**: `OpenClawBridgeConfig` settings [researchclaw/config.py:173-180]().
*   **Functionality**: Enables automated setup and session management via external AI assistants [README.md:10-11]().

**Sources**: [researchclaw/prompts.py:132-154](), [researchclaw/evolution.py:1-20](), [researchclaw/config.py:170-182](), [README.md:1-30]().

---

## Technical Architecture Diagrams

### From Natural Language to Code Entities
This diagram maps high-level research concepts to the specific implementation modules.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Topic"]
        B["Literature Search"]
        C["Experiment Execution"]
        D["Paper Writing"]
    end

    subgraph "Code Entity Space"
        A -->|Initializes| E["_execute_topic_init"]
        E -.->|Implemented in| E1["researchclaw/pipeline/stage_impls/_topic.py"]
        
        B -->|Orchestrated by| F["_execute_literature_collect"]
        F -.->|Found in| F1["researchclaw/pipeline/stage_impls/_literature.py"]
        
        C -->|Managed by| G["DockerSandbox / SshRemoteConfig"]
        G -.->|Defined in| G1["researchclaw/experiment/docker_sandbox.py"]
        G -.->|Configured in| G2["researchclaw/config.py"]
        
        D -->|Drafted by| H["_execute_paper_draft"]
        H -.->|Found in| H1["researchclaw/pipeline/stage_impls/_paper_writing.py"]
    end
```
**Sources**: [researchclaw/pipeline/executor.py:103-175](), [researchclaw/experiment/docker_sandbox.py:93-115](), [researchclaw/config.py:232-249]().

### Data Flow: Stage Execution & Artifacts
This diagram illustrates the internal sequence within the `PipelineRunner` and `PipelineExecutor`.

**Execution Flow Detail**
```mermaid
sequenceDiagram
    participant R as PipelineRunner
    participant E as PipelineExecutor
    participant PM as PromptManager
    participant LLM as LLMClient
    participant SB as DockerSandbox
    participant KB as KnowledgeBase

    R->>E: execute_stage(stage, config)
    E->>PM: for_stage(stage_name, topic, context)
    PM-->>E: RenderedPrompt
    
    alt is LLM-based Stage
        E->>LLM: chat(messages, json_mode=True)
        LLM-->>E: LLMResponse
    else is Experiment Stage
        E->>SB: run_project(project_dir, entry_point)
        SB-->>E: SandboxResult
    end
    
    E-->>R: StageResult
    R->>KB: write_stage_to_kb(run_dir, result)
    R->>R: _write_checkpoint(run_dir, stage)
```
**Sources**: [researchclaw/pipeline/runner.py:18-88](), [researchclaw/pipeline/executor.py:1-200](), [researchclaw/prompts.py:132-154](), [researchclaw/llm/client.py:179-207](), [researchclaw/experiment/docker_sandbox.py:135-144]().

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **ACP** | Agent Client Protocol | Communication with stateful CLI agents [researchclaw/config.py:183-191]() |
| **HITL** | Human-In-The-Loop | Required approvals for security stages [researchclaw/config.py:210-210]() |
| **S2** | Semantic Scholar | Literature data provider API [researchclaw/config.py:202-202]() |
| **AST** | Abstract Syntax Tree | Used for Python code safety validation [researchclaw/pipeline/executor.py:32-34]() |
| **SHM** | Shared Memory | Docker resource configuration for ML [researchclaw/config.py:245-245]() |
| **HEP** | High Energy Physics | Domain specialist agents for physics [researchclaw/pipeline/stage_impls/_review_publish.py:178-179]() |

**Sources**: [researchclaw/config.py:1-260](), [researchclaw/pipeline/executor.py:1-50](), [researchclaw/pipeline/stage_impls/_review_publish.py:170-180]().