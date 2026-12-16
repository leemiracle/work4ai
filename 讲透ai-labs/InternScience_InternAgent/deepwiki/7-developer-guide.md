<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · page 7 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This guide provides technical documentation for developers who want to extend, modify, or contribute to the InternAgent codebase. It covers the system architecture from a development perspective, key extension points, and best practices for adding new research tasks or modifying existing components.

**What this guide covers:**
- High-level code organization and module responsibilities
- Extension points for adding new research tasks and agents
- Development workflows and integration patterns
- Configuration and environment setup for development

**For specific topics, see:**
- [Adding New Research Tasks](#7.1) - Step-by-step tutorial for extending InternAgent with new domains
- [Code Organization](#7.2) - Detailed breakdown of repository structure and module responsibilities
- [Getting Started](#2) - Installation and running your first experiment
- [System Architecture](#3) - Conceptual overview of InternAgent's three-phase research cycle

---

## System Architecture for Developers

### Component Overview

InternAgent is organized as a modular system where the core platform orchestrates specialized agents and research tasks. From a development perspective, the system has three primary layers:

```mermaid
graph TB
    subgraph "Entry Layer"
        RunPipeline["run_pipeline.sh<br/>Full Pipeline Entry"]
        RunSkipIdea["run_skip-idea.sh<br/>Direct Execution Entry"]
        ConfigYAML["configs/config.yaml<br/>Task Configuration"]
    end
    
    subgraph "Core Platform Layer"
        InternAgentCore["internagent/<br/>Core Platform Code"]
        VisTree["internagent/vis_tree.py<br/>Idea Evolution Visualization"]
        
        subgraph "Agent Modules"
            SurveyAgent["Survey Agent<br/>Literature & Code Retrieval"]
            CodingAgent["Coding Agent<br/>Implementation & Debugging"]
            IdeaAgent["Idea Innovation Agent<br/>Hypothesis Generation"]
            AssessAgent["Assessment Agent<br/>Evaluation & Validation"]
        end
        
        subgraph "Advanced Agents"
            FlowSearch["FlowSearch Agent<br/>Deep Research Capabilities"]
            AutoMLGen["AutoMLGen Agent<br/>ML Coding Specialization"]
        end
    end
    
    subgraph "Task Layer"
        TasksDir["tasks/<br/>Research Task Implementations"]
        
        AutoTSF["tasks/AutoTSF/<br/>Time Series Forecasting"]
        AutoRYP["tasks/AutoRYP/<br/>Reaction Yield Prediction"]
        Auto2DCls["tasks/Auto2DCls/<br/>Image Classification"]
        OtherTasks["tasks/{Task}/<br/>9 Other Tasks"]
    end
    
    subgraph "Output Layer"
        ResultsDir["results/<br/>Experiment Results"]
        LogsDir["logs/<br/>Execution Logs"]
        CheckpointsDir["checkpoints/<br/>Model States"]
    end
    
    RunPipeline --> InternAgentCore
    RunSkipIdea --> InternAgentCore
    ConfigYAML --> InternAgentCore
    
    InternAgentCore --> SurveyAgent
    InternAgentCore --> IdeaAgent
    InternAgentCore --> AssessAgent
    InternAgentCore --> CodingAgent
    
    CodingAgent --> FlowSearch
    CodingAgent --> AutoMLGen
    
    InternAgentCore --> TasksDir
    TasksDir --> AutoTSF
    TasksDir --> AutoRYP
    TasksDir --> Auto2DCls
    TasksDir --> OtherTasks
    
    AutoTSF --> ResultsDir
    AutoTSF --> LogsDir
    AutoTSF --> CheckpointsDir
```

**Sources:** [README.md:151-183]()

---

### Extension Points

InternAgent provides three primary extension points for developers:

| Extension Point | Purpose | Key Files/Directories | Details |
|-----------------|---------|----------------------|---------|
| **Research Tasks** | Add new scientific domains | `tasks/{TaskName}/` | Self-contained task implementations with data, models, and experiments |
| **Specialized Agents** | Add new agent capabilities | `internagent/` agent modules | Extend core agents for specific research workflows |
| **Methodology Specifications** | Define research approaches | `tasks/{TaskName}/prompt.json` | Declarative methodology definitions for idea-to-code translation |

**Sources:** [README.md:23](), [README.md:181-183]()

---

### Task Integration Workflow

The following diagram shows how a new research task integrates with InternAgent's execution pipeline:

```mermaid
graph LR
    subgraph "Configuration Phase"
        ConfigYAML["configs/config.yaml<br/>{task_name, data_path, etc.}"]
        EnvFile[".env<br/>{API_KEYS}"]
        TaskPrompt["tasks/{Task}/prompt.json<br/>Methodology Specification"]
    end
    
    subgraph "Entry Point Selection"
        FullPipeline["./scripts/run_pipeline.sh<br/>Idea → Execution"]
        SkipIdea["./scripts/run_skip-idea.sh<br/>Direct Execution"]
    end
    
    subgraph "Task Execution"
        TaskLauncher["tasks/{Task}/launcher.sh<br/>OR<br/>tasks/{Task}/experiment.py<br/>Task Entry Point"]
        
        TaskDataLoader["tasks/{Task}/data_provider/<br/>Dataset Loading"]
        TaskModel["tasks/{Task}/models/<br/>Model Implementation"]
        TaskExperiment["tasks/{Task}/exp/<br/>Training & Evaluation"]
    end
    
    subgraph "Output Generation"
        ResultsTask["results/{Task}/<br/>Predictions & Visualizations"]
        LogsTask["logs/{Task}/<br/>Training Logs"]
        FinalInfo["results/{Task}/final_info.json<br/>Aggregated Metrics"]
    end
    
    ConfigYAML --> FullPipeline
    ConfigYAML --> SkipIdea
    EnvFile --> FullPipeline
    EnvFile --> SkipIdea
    TaskPrompt --> FullPipeline
    
    FullPipeline --> TaskLauncher
    SkipIdea --> TaskLauncher
    
    TaskLauncher --> TaskDataLoader
    TaskLauncher --> TaskModel
    TaskLauncher --> TaskExperiment
    
    TaskExperiment --> ResultsTask
    TaskExperiment --> LogsTask
    TaskExperiment --> FinalInfo
```

**Sources:** [README.md:172-179](), [README.md:181-183]()

---

## Development Environment Setup

### Prerequisites

InternAgent requires Python 3.11 and CUDA-compatible GPU hardware for deep learning tasks. The system uses conda for environment management and pip for package installation.

**Required Tools:**
- Python 3.11
- Conda (Anaconda or Miniconda)
- Git
- CUDA 12.x (for GPU tasks)

**Sources:** [README.md:153-164]()

---

### Installation for Development

```bash
# Create and activate conda environment
conda create -n InternAgent python=3.11
conda activate InternAgent

# Install core dependencies
pip install -r requirements.txt

# Install aider for code generation
python -m pip install -U --upgrade-strategy only-if-needed aider-chat
```

**Key Dependencies:**

| Category | Packages | Purpose |
|----------|----------|---------|
| **LLM Integration** | `openai`, `anthropic`, `litellm` | API clients for language models |
| **Deep Learning** | `torch`, `nvidia-*` | PyTorch and CUDA libraries |
| **Code Tools** | `aider-chat`, `GitPython` | Code generation and version control |
| **Scientific Computing** | `numpy`, `scipy`, `matplotlib` | Numerical computation and visualization |
| **Configuration** | `python-dotenv`, `PyYAML` | Environment and configuration management |

**Sources:** [README.md:155-164](), [requirements.txt:1-149]()

---

### API Configuration

InternAgent requires API keys for language model providers. The system uses environment variables managed through a `.env` file:

```bash
# Copy example environment file
mv .env.example .env

# Edit .env and add your API keys
# OPENAI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here
# GOOGLE_API_KEY=your_key_here
```

The `.env` file is loaded by the platform and provides credentials to agent modules for LLM access.

**Sources:** [README.md:165-169]()

---

## Core Development Workflows

### Adding a New Research Task

To extend InternAgent with a new research domain, you need to create a self-contained task directory following the established pattern. The high-level workflow is:

1. **Create task directory structure** under `tasks/{TaskName}/`
2. **Implement data pipeline** with dataset loaders and preprocessing
3. **Define model architecture** appropriate for your domain
4. **Create experiment orchestration** scripts (training, evaluation, metrics)
5. **Write methodology specification** in `prompt.json`
6. **Add task launcher** (shell script or Python entry point)
7. **Configure task parameters** in `configs/config.yaml`

For detailed instructions with code examples, see [Adding New Research Tasks](#7.1).

**Example Task Structure:**

```
tasks/YourTask/
├── data_provider/
│   ├── __init__.py
│   ├── data_factory.py
│   └── data_loader.py
├── models/
│   └── your_model.py
├── exp/
│   └── exp_main.py
├── utils/
│   ├── metrics.py
│   └── tools.py
├── prompt.json
├── launcher.sh
└── experiment.py
```

**Sources:** [README.md:181-183](), inferred from AutoTSF task structure

---

### Modifying Existing Agents

The specialized agents (Survey, Coding, Idea Innovation, Assessment) are located in the `internagent/` directory. Each agent implements specific capabilities within the research pipeline:

**Agent Responsibilities:**

| Agent | Primary Function | Extension Use Cases |
|-------|------------------|---------------------|
| **Survey Agent** | Literature retrieval and code search | Add new paper databases, custom search strategies |
| **Idea Innovation Agent** | Hypothesis generation and evolution | Incorporate domain-specific idea templates |
| **Coding Agent** | Implementation and debugging | Add language support, custom debugging strategies |
| **Assessment Agent** | Result evaluation and validation | Define new evaluation criteria, quality metrics |

To modify an agent:
1. Locate the agent module in `internagent/`
2. Understand the agent's interface and data flow
3. Extend or override specific methods
4. Test with a simple research task
5. Document new capabilities in agent documentation

**Sources:** [README.md:49-51]()

---

### Testing and Validation

InternAgent supports two execution modes for testing during development:

**Full Pipeline Mode:**
```bash
./scripts/run_pipeline.sh
```
Executes the complete closed-loop: idea generation → methodology construction → experimental execution. Use this to test end-to-end integration.

**Skip-Idea Mode:**
```bash
./scripts/run_skip-idea.sh
```
Bypasses idea generation and directly executes pre-defined methodologies. Use this for faster iteration when developing task implementations or debugging experimental code.

**Validation Outputs:**
- `results/` - Predictions, visualizations, and aggregated metrics
- `logs/` - Detailed execution logs for debugging
- `checkpoints/` - Model states for resuming experiments

**Sources:** [README.md:172-179]()

---

## Code Organization Overview

InternAgent follows a layered architecture where core platform code is separated from task-specific implementations:

```mermaid
graph TB
    subgraph "Repository Root"
        Scripts["scripts/<br/>run_pipeline.sh<br/>run_skip-idea.sh"]
        Configs["configs/<br/>config.yaml"]
        EnvConfig[".env<br/>.env.example"]
        Requirements["requirements.txt"]
    end
    
    subgraph "Core Platform"
        InternAgentDir["internagent/<br/>Agent Implementations"]
        VisTree["internagent/vis_tree.py<br/>Visualization Tools"]
    end
    
    subgraph "Task Implementations"
        TasksRoot["tasks/"]
        
        subgraph "Example: AutoTSF"
            TSFData["tasks/AutoTSF/data_provider/<br/>Dataset loading"]
            TSFModels["tasks/AutoTSF/models/<br/>Model architecture"]
            TSFExp["tasks/AutoTSF/exp/<br/>Training logic"]
            TSFUtils["tasks/AutoTSF/utils/<br/>Metrics, tools"]
            TSFPrompt["tasks/AutoTSF/prompt.json"]
            TSFLauncher["tasks/AutoTSF/launcher.sh"]
            TSFExperiment["tasks/AutoTSF/experiment.py"]
        end
        
        TasksRoot --> TSFData
        TasksRoot --> TSFModels
        TasksRoot --> TSFExp
        TasksRoot --> TSFUtils
        TasksRoot --> TSFPrompt
        TasksRoot --> TSFLauncher
        TasksRoot --> TSFExperiment
    end
    
    subgraph "Outputs"
        Results["results/{Task}/<br/>Experiment outputs"]
        Logs["logs/{Task}/<br/>Execution logs"]
        Checkpoints["checkpoints/{Task}/<br/>Model weights"]
    end
    
    Scripts --> InternAgentDir
    Configs --> InternAgentDir
    EnvConfig --> InternAgentDir
    
    InternAgentDir --> TasksRoot
    
    TasksRoot --> Results
    TasksRoot --> Logs
    TasksRoot --> Checkpoints
```

**Key Directories:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `scripts/` | Entry point scripts for pipeline execution | `run_pipeline.sh`, `run_skip-idea.sh` |
| `configs/` | Task and system configuration | `config.yaml` |
| `internagent/` | Core agent implementations | Agent modules, `vis_tree.py` |
| `tasks/` | Individual research task implementations | Task-specific code organized by domain |
| `results/` | Experiment outputs and metrics | Task-specific result directories |
| `logs/` | Execution logs for debugging | Task-specific log directories |

For detailed module responsibilities and interfaces, see [Code Organization](#7.2).

**Sources:** [README.md:172-183]()

---

## Integration Points

### Agent Interface Patterns

Agents in InternAgent communicate through a data flow management system coordinated by the task scheduler. While specific agent interfaces are implemented in the `internagent/` module, the general pattern follows:

**Agent Communication Pattern:**
1. **Input:** Agent receives task specification and context from scheduler
2. **Processing:** Agent executes specialized logic (survey, code, evaluate)
3. **Output:** Agent returns results to data flow manager
4. **Feedback:** Results may trigger subsequent agents or iteration

**Human Interaction Points:**
- Idea Innovation Agent: Accepts human feedback for idea refinement
- Assessment Agent: Validates results with optional human input
- Configuration: Human-defined task parameters in `configs/config.yaml`

**Sources:** [README.md:33-51]()

---

### Task Interface Requirements

Each research task must implement a standardized interface to integrate with InternAgent:

**Required Components:**

| Component | Type | Purpose | Example (AutoTSF) |
|-----------|------|---------|-------------------|
| **Entry Point** | Shell script or Python | Task execution launcher | `launcher.sh`, `experiment.py` |
| **Methodology Spec** | JSON | Research approach definition | `prompt.json` |
| **Data Pipeline** | Python module | Dataset loading and preprocessing | `data_provider/` |
| **Model Implementation** | Python classes | Research methodology code | `models/` |
| **Experiment Logic** | Python module | Training and evaluation | `exp/exp_main.py` |
| **Output Format** | JSON + artifacts | Standardized results | `final_info.json` |

**Sources:** [README.md:181-183](), inferred from AutoTSF structure

---

### Configuration System

InternAgent uses a multi-level configuration system:

```mermaid
graph LR
    subgraph "Configuration Sources"
        SystemConfig["configs/config.yaml<br/>{Global settings}"]
        EnvVars[".env<br/>{API credentials}"]
        CLIArgs["Command-line arguments<br/>{Task overrides}"]
    end
    
    subgraph "Task Configuration"
        TaskPrompt["tasks/{Task}/prompt.json<br/>{Methodology definition}"]
        TaskParams["Task-specific parameters<br/>{data_path, model_args}"]
    end
    
    subgraph "Runtime Configuration"
        MergedConfig["Merged Configuration<br/>{Final parameters}"]
    end
    
    SystemConfig --> MergedConfig
    EnvVars --> MergedConfig
    CLIArgs --> MergedConfig
    TaskPrompt --> MergedConfig
    TaskParams --> MergedConfig
    
    MergedConfig --> TaskExec["Task Execution"]
```

**Configuration Priority (highest to lowest):**
1. Command-line arguments (immediate overrides)
2. Task-specific parameters (task defaults)
3. `configs/config.yaml` (global settings)
4. `.env` (environment variables)

**Sources:** [README.md:175](), [README.md:165-169]()

---

## Best Practices

### Code Conventions

When extending InternAgent, follow these conventions to maintain consistency:

**Directory Structure:**
- Keep task implementations self-contained in `tasks/{TaskName}/`
- Separate concerns: data pipeline, models, experiments, utilities
- Use standard Python package structure with `__init__.py` files

**Naming Conventions:**
- Task directories: `Auto{Domain}` (e.g., `AutoTSF`, `AutoRYP`)
- Dataset classes: `Dataset_{Type}` (e.g., `Dataset_ETT_hour`)
- Experiment classes: `Exp_{Purpose}` (e.g., `Exp_Main`)
- Utility modules: Descriptive names (e.g., `metrics.py`, `tools.py`)

**Documentation:**
- Include `prompt.json` with clear methodology description
- Document model architectures and hyperparameters
- Provide example configurations in launcher scripts

**Sources:** Inferred from AutoTSF implementation patterns

---

### Testing Strategy

**Development Testing:**
1. Use `./scripts/run_skip-idea.sh` to bypass idea generation during development
2. Test with small datasets first to validate implementation
3. Monitor `logs/` for execution errors and debugging information
4. Verify outputs in `results/` match expected format

**Integration Testing:**
1. Run full pipeline with `./scripts/run_pipeline.sh` 
2. Validate idea evolution with `internagent/vis_tree.py`
3. Check multi-horizon evaluation for time series tasks
4. Verify final metrics in `final_info.json`

**Performance Testing:**
1. Benchmark against baseline methods
2. Compare with existing InternAgent tasks (see [Performance and Benchmarks](#6))
3. Document improvements in task-specific documentation

**Sources:** [README.md:172-179]()

---

### Documentation Requirements

When contributing new tasks or agents:

**Required Documentation:**
1. **README in task directory** - Installation, data setup, usage examples
2. **Methodology specification** - `prompt.json` with clear research approach
3. **Code comments** - Docstrings for classes and functions
4. **Configuration examples** - Sample `launcher.sh` with parameter explanations
5. **Results interpretation** - Guide for understanding output metrics

**Optional but Recommended:**
1. Visualization scripts for results analysis
2. Comparison with baseline methods
3. Performance benchmarks and ablation studies
4. Integration examples with other InternAgent components

**Sources:** [README.md:181-183]()

---

## Next Steps

For detailed technical guides on specific development tasks:

- **[Adding New Research Tasks](#7.1)** - Step-by-step tutorial with code examples following the AutoTSF pattern
- **[Code Organization](#7.2)** - Comprehensive breakdown of repository structure and module responsibilities
- **[System Architecture](#3)** - Understanding InternAgent's three-phase closed-loop cycle
- **[AutoTSF Case Study](#5)** - Detailed example of a complete task implementation

For getting started with InternAgent as a user:
- **[Installation](#2.1)** - Detailed setup instructions
- **[Running Your First Experiment](#2.2)** - Quick start guide

**Sources:** Table of contents structure

---

