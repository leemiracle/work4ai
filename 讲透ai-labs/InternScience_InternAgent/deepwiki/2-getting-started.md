<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide for installing InternAgent, configuring your environment, and executing your first autonomous research experiment. The page covers the complete setup workflow from environment creation through experimental execution.

For detailed installation instructions and dependency management, see [Installation](#2.1). For a step-by-step walkthrough of running experiments and interpreting results, see [Running Your First Experiment](#2.2).

---

## Prerequisites

InternAgent requires the following system prerequisites:

| Requirement | Specification |
|------------|---------------|
| Python | 3.11 |
| Package Manager | conda (Anaconda or Miniconda) |
| Operating System | Linux or macOS recommended |
| GPU | Optional but recommended for AutoTSF and other ML tasks |
| API Access | OpenAI, Anthropic, or other LLM provider API keys |

**Sources:** [README.md:153-164]()

---

## Installation Overview

The InternAgent installation process consists of three primary steps: environment creation, dependency installation, and API configuration. The following diagram illustrates the installation workflow and key files involved.

### Installation Workflow

```mermaid
graph TB
    Start["User initiates installation"]
    
    subgraph "Step 1: Environment Setup"
        CondaCreate["conda create -n InternAgent python=3.11"]
        CondaActivate["conda activate InternAgent"]
    end
    
    subgraph "Step 2: Dependency Installation"
        ReqFile["requirements.txt<br/>(149 packages)"]
        PipInstall["pip install -r requirements.txt"]
        AiderInstall["python -m pip install -U<br/>--upgrade-strategy only-if-needed<br/>aider-chat"]
    end
    
    subgraph "Step 3: API Configuration"
        EnvExample[".env.example<br/>(template file)"]
        EnvFile[".env<br/>(user-configured)"]
        MvCommand["mv .env.example .env"]
        EditEnv["Edit .env with API keys"]
    end
    
    Complete["Installation Complete<br/>Ready to run experiments"]
    
    Start --> CondaCreate
    CondaCreate --> CondaActivate
    CondaActivate --> PipInstall
    
    ReqFile --> PipInstall
    PipInstall --> AiderInstall
    
    AiderInstall --> MvCommand
    EnvExample --> MvCommand
    MvCommand --> EnvFile
    EnvFile --> EditEnv
    
    EditEnv --> Complete
```

**Key Components:**

- **`requirements.txt`**: Specifies all Python package dependencies including PyTorch, LiteLLM, OpenAI SDK, and scientific computing libraries
- **`aider-chat`**: Specialized coding agent tool installed separately with upgrade strategy
- **`.env.example`**: Template file containing required environment variable definitions
- **`.env`**: User-created configuration file with actual API keys (not tracked in git)

**Sources:** [README.md:153-169](), [requirements.txt:1-149]()

---

## Configuration Files and API Setup

InternAgent uses two primary configuration mechanisms: environment variables for API authentication and YAML configuration for research project settings.

### Configuration File Structure

```mermaid
graph LR
    subgraph "Environment Configuration"
        EnvExample[".env.example"]
        Env[".env"]
        APIKeys["API Keys:<br/>OPENAI_API_KEY<br/>ANTHROPIC_API_KEY<br/>etc."]
    end
    
    subgraph "Research Configuration"
        ConfigYAML["configs/config.yaml"]
        ProjectSettings["Project Settings:<br/>Task type<br/>Dataset paths<br/>Model parameters<br/>Agent settings"]
    end
    
    subgraph "Execution Scripts"
        RunPipeline["scripts/run_pipeline.sh"]
        RunSkipIdea["scripts/run_skip-idea.sh"]
    end
    
    EnvExample -->|"mv & edit"| Env
    Env --> APIKeys
    ConfigYAML --> ProjectSettings
    
    APIKeys --> RunPipeline
    APIKeys --> RunSkipIdea
    ProjectSettings --> RunPipeline
    ProjectSettings --> RunSkipIdea
```

**Configuration Components:**

| File | Purpose | Example Content |
|------|---------|-----------------|
| `.env` | API authentication credentials | `OPENAI_API_KEY=sk-...` |
| `configs/config.yaml` | Research project parameters | Task type, dataset paths, hyperparameters |

**Sources:** [README.md:165-176]()

---

## Execution Entry Points

InternAgent provides two primary execution modes: full pipeline execution and skip-idea execution. The choice depends on whether you want the system to generate research ideas autonomously or use pre-defined methodologies.

### Entry Point Architecture

```mermaid
graph TB
    User["User invokes script"]
    
    subgraph "Execution Entry Points"
        FullPipeline["scripts/run_pipeline.sh<br/>Full Research Pipeline"]
        SkipIdea["scripts/run_skip-idea.sh<br/>Direct Execution Mode"]
    end
    
    subgraph "Configuration Inputs"
        ConfigYAML["configs/config.yaml"]
        EnvFile[".env"]
    end
    
    subgraph "InternAgent Core"
        Phase1["Phase 1:<br/>Self-Evolving Idea Generation"]
        Phase2["Phase 2:<br/>Idea-to-Methodology Construction"]
        Phase3["Phase 3:<br/>Experimental Planning & Execution"]
    end
    
    subgraph "Task Implementation"
        TaskFolder["tasks/<br/>AutoTSF, AutoRYP, etc."]
        LauncherSh["launcher.sh"]
        ExperimentPy["experiment.py"]
    end
    
    subgraph "Output Artifacts"
        ResultsDir["results/<br/>Predictions & visualizations"]
        LogsDir["logs/<br/>Training logs & debug info"]
        FinalInfo["final_info.json<br/>Aggregated metrics"]
    end
    
    User --> FullPipeline
    User --> SkipIdea
    
    ConfigYAML --> FullPipeline
    ConfigYAML --> SkipIdea
    EnvFile --> FullPipeline
    EnvFile --> SkipIdea
    
    FullPipeline --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    
    SkipIdea -.->|"bypasses"| Phase1
    SkipIdea -.->|"bypasses"| Phase2
    SkipIdea --> Phase3
    
    Phase3 --> TaskFolder
    TaskFolder --> LauncherSh
    TaskFolder --> ExperimentPy
    
    LauncherSh --> ResultsDir
    ExperimentPy --> ResultsDir
    ExperimentPy --> LogsDir
    ExperimentPy --> FinalInfo
```

**Execution Modes:**

| Script | Description | Use Case |
|--------|-------------|----------|
| `scripts/run_pipeline.sh` | Full three-phase autonomous research cycle | Novel research exploration with idea generation |
| `scripts/run_skip-idea.sh` | Direct execution with predefined methodology | Reproduce results or test existing approaches |

**Sources:** [README.md:171-179]()

---

## Output Directory Structure

After executing experiments, InternAgent creates a structured output directory containing experimental results, logs, checkpoints, and metadata.

### Output Organization

```mermaid
graph TB
    subgraph "Project Root"
        Root["/"]
    end
    
    subgraph "Output Directories"
        Results["results/<br/>Experimental outputs"]
        Logs["logs/<br/>Execution logs"]
        Checkpoints["checkpoints/<br/>Model states (task-specific)"]
    end
    
    subgraph "results/ Contents"
        Predictions["Prediction files<br/>(CSV, NPY, etc.)"]
        Visualizations["Visualization plots<br/>(PNG, PDF)"]
        Metrics["final_info.json<br/>Aggregated metrics"]
    end
    
    subgraph "logs/ Contents"
        TrainingLogs["Training logs<br/>(TensorBoard compatible)"]
        AgentLogs["Agent interaction logs<br/>(idea generation, debugging)"]
        ErrorLogs["Error traces<br/>(exception details)"]
    end
    
    Root --> Results
    Root --> Logs
    Root --> Checkpoints
    
    Results --> Predictions
    Results --> Visualizations
    Results --> Metrics
    
    Logs --> TrainingLogs
    Logs --> AgentLogs
    Logs --> ErrorLogs
```

**Directory Purpose:**

| Directory | Contains | Example Files |
|-----------|----------|---------------|
| `results/` | Experimental outputs and predictions | `*.csv`, `*.npy`, `*.png`, `final_info.json` |
| `logs/` | Training logs and agent interaction traces | `*.log`, TensorBoard event files |
| `checkpoints/` | Saved model states (task-specific location) | `best_model.pth`, `checkpoint_epoch_*.pth` |

**Sources:** [README.md:176-177]()

---

## Visualization of Research Progress

InternAgent includes tools for visualizing the idea evolution process and tracking research progress through the three-phase cycle.

### Tree Visualization Tool

The system provides a visualization utility to inspect the idea generation and evolution process:

```mermaid
graph LR
    IdeaTree["Idea Evolution Tree<br/>(generated during Phase 1)"]
    VisScript["internagent/vis_tree.py"]
    Output["Visual representation<br/>of idea lineage"]
    
    IdeaTree --> VisScript
    VisScript --> Output
```

**Usage:**
- Located at `internagent/vis_tree.py`
- Generates visual representation of idea evolution
- Helps understand how the system refines research hypotheses

**Sources:** [README.md:179]()

---

## Task-Specific Environments

Each research task in the `tasks/` directory may have unique dependencies and dataset requirements. The AutoTSF task serves as a representative example.

### Task Environment Structure

```mermaid
graph TB
    subgraph "tasks/ Directory"
        TasksRoot["tasks/"]
        
        AutoTSF["AutoTSF/<br/>Time Series Forecasting"]
        AutoRYP["AutoRYP/<br/>Reaction Yield Prediction"]
        Auto2DCls["Auto2DCls/<br/>2D Image Classification"]
        OtherTasks["... (9 other tasks)"]
    end
    
    subgraph "Task-Specific Components"
        TaskEnv["Task environment<br/>(conda/virtualenv)"]
        TaskData["Dataset configuration<br/>(paths, preprocessing)"]
        TaskCode["Implementation code<br/>(models, experiments)"]
        TaskConfig["Task-specific config<br/>(hyperparameters)"]
    end
    
    TasksRoot --> AutoTSF
    TasksRoot --> AutoRYP
    TasksRoot --> Auto2DCls
    TasksRoot --> OtherTasks
    
    AutoTSF --> TaskEnv
    AutoTSF --> TaskData
    AutoTSF --> TaskCode
    AutoTSF --> TaskConfig
```

**Important Note:**
Each task folder contains specific training environment requirements and dataset configurations. Consult the README or configuration files within each task directory for setup instructions.

**Sources:** [README.md:181-182]()

---

## Quick Reference: Installation Commands

The following table summarizes the essential commands for setting up InternAgent:

| Step | Command | Purpose |
|------|---------|---------|
| 1. Create environment | `conda create -n InternAgent python=3.11` | Initialize Python 3.11 environment |
| 2. Activate environment | `conda activate InternAgent` | Switch to InternAgent environment |
| 3. Install dependencies | `pip install -r requirements.txt` | Install core Python packages |
| 4. Install aider | `python -m pip install -U --upgrade-strategy only-if-needed aider-chat` | Install coding agent tool |
| 5. Configure API keys | `mv .env.example .env` | Create environment configuration file |
| 6. Edit API keys | Edit `.env` with your credentials | Add authentication tokens |
| 7. Run full pipeline | `./scripts/run_pipeline.sh` | Execute complete research cycle |
| 8. Run direct execution | `./scripts/run_skip-idea.sh` | Execute with predefined methodology |

**Sources:** [README.md:153-174]()

---

## Next Steps

After completing the installation and configuration, you can proceed with:

- **[Installation](#2.1)**: Detailed dependency management, troubleshooting, and environment verification
- **[Running Your First Experiment](#2.2)**: Step-by-step guide to executing experiments and interpreting outputs
- **[System Architecture](#3)**: Understanding InternAgent's three-phase closed-loop research cycle
- **[AutoTSF: Time Series Forecasting](#5)**: Detailed case study of a complete research task implementation

For immediate experimentation, execute `./scripts/run_pipeline.sh` to start your first autonomous research project. The system will guide you through the three-phase cycle: idea generation, methodology construction, and experimental execution.

**Sources:** [README.md:171-182]()

---

